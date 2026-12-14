#!/usr/bin/env python3
"""Verify that article source links point at the study they claim to.

    python3 tools/verify_sources.py                       # every article
    python3 tools/verify_sources.py --post 2026-12-05_grip_strength   # one post's article (+ its caption)
    python3 tools/verify_sources.py --batch batch_2026-12-12          # all articles of a batch (+ captions)
    python3 tools/verify_sources.py content/articles/FILE.md ...      # specific files

For every PubMed URL (in `sources:`, in the article body, and in the matching Facebook caption) it asks NCBI
E-utilities for the real record, then compares: the first-author surname and the year written in the source label
must match PubMed. It prints title / first author / journal / year so a human (or the routine agent) can confirm
the study really matches the claims. Exit code 1 on any mismatch, TODO label, dead URL or caption/article PMID drift.
Non-PubMed URLs are fetched with curl semantics (HTTP < 400 OK; 403/429 from bot-blocking sites = warning).
PubMed pages themselves return a bot check to curl, which is why E-utilities is used instead.
"""
import json, os, re, sys, time, urllib.parse, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from build import parse_front_matter  # noqa: E402
import batch_to_articles as b2a  # noqa: E402

UA = {"User-Agent": "Mozilla/5.0 (HHN link verifier)"}
EU = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?db=pubmed&retmode=json&id="
PM = re.compile(r"pubmed\.ncbi\.nlm\.nih\.gov/(\d+)")
_cache = {}


def pubmed(pmid):
    if pmid in _cache:
        return _cache[pmid]
    for _ in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(EU + pmid, headers=UA), timeout=25) as r:
                d = json.load(r)["result"].get(pmid)
            time.sleep(0.4)
            _cache[pmid] = d if d and "error" not in d else None
            return _cache[pmid]
        except Exception:
            time.sleep(1.5)
    _cache[pmid] = None
    return None


BROWSER_UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) Chrome/120"}


def status(url, headers=UA):
    try:
        req = urllib.request.Request(url, headers=headers, method="GET")
        with urllib.request.urlopen(req, timeout=25) as r:
            return r.status
    except urllib.error.HTTPError as e:
        # some sites (e.g. nia.nih.gov) answer 405/403 to the tool UA but 200 to a browser UA: retry once
        if e.code in (403, 405) and headers is UA:
            return status(url, BROWSER_UA)
        return e.code
    except Exception as e:
        return str(e)[:60]


def check_article(path, problems, warns):
    fn = os.path.basename(path)
    meta, body = parse_front_matter(open(path, encoding="utf-8").read(), fn)
    print(f"\n{fn}")
    if "TODO" in body or any("TODO" in str(v) for v in meta.values()):
        problems.append(f"{fn}: TODO placeholder left in article")
    srcs = []
    for s in meta.get("sources") or []:
        label, _, url = s.rpartition("|")
        srcs.append((label.strip(), url.strip()))
    if not srcs:
        problems.append(f"{fn}: no sources")
    body_urls = re.findall(r"\]\((https?://[^)\s]+)\)", body)
    for label, url in srcs:
        m = PM.search(url)
        if m:
            d = pubmed(m.group(1))
            if not d:
                problems.append(f"{fn}: PMID {m.group(1)} not found in PubMed ({url})")
                continue
            auth = d["authors"][0]["name"] if d.get("authors") else "?"
            year = (d.get("pubdate") or "")[:4]
            sur = auth.split()[0].lower()
            lab = label.lower()
            tw = [w for w in re.findall(r"[a-z]{5,}", d["title"].lower())]
            ok_a = sur in lab or sur[:5] in lab or sum(w in lab for w in tw) >= 2  # org-authored labels
            ok_y = year in label or (d.get("epubdate") or "")[:4] in label
            flag = "OK " if ok_a and ok_y else "MISMATCH"
            print(f"  [{flag}] {m.group(1)}: {auth} et al., {d.get('source')} {year}: {d['title'][:110]}")
            if flag != "OK ":
                problems.append(f"{fn}: label '{label[:60]}' does not match PubMed {m.group(1)} ({auth}, {year})")
        else:
            code = status(url)
            tag = "OK " if isinstance(code, int) and code < 400 else ("WARN" if (code in (403, 429, 503, 202, 203) or not isinstance(code, int)) else "DEAD")
            print(f"  [{tag}] {code} {url[:100]}")
            if tag == "DEAD":
                problems.append(f"{fn}: dead source {url} ({code})")
            elif tag == "WARN":
                warns.append(f"{fn}: {code} from {url} (bot-blocking? open it by hand)")
    for u in dict.fromkeys(body_urls):
        if PM.search(u) and not any(u.rstrip('/') == su.rstrip('/') for _, su in srcs):
            warns.append(f"{fn}: body links to {u} which is not listed in sources")
    return meta, srcs


def post_ids():
    """article file name -> post id, over every batch."""
    import glob
    arts = b2a.load_articles()
    pmap = json.load(open(b2a.POST_MAP)) if os.path.isfile(b2a.POST_MAP) else {}
    out = {}
    for ix in sorted(glob.glob(os.path.join(b2a.BATCHES, "batch_*", "INDEX.md"))):
        for p in b2a.parse_batch(os.path.dirname(ix))[1]:
            a = b2a.find_article(p, arts, pmap)
            if a:
                out[a["_file"]] = p["id"]
    return out


def check_caption(meta, srcs, problems, pid=None):
    pid = pid or meta.get("post")
    if not pid:
        return
    for d in (b2a.APPROVED, b2a.DRAFTS):
        p = os.path.join(d, pid + ".txt")
        if os.path.isfile(p):
            cap = open(p, encoding="utf-8").read()
            cap_ids = set(PM.findall(cap))
            art_ids = {m.group(1) for _, u in srcs for m in [PM.search(u)] if m}
            if cap_ids and not cap_ids <= art_ids:
                problems.append(f"{pid}: caption cites PMID {sorted(cap_ids - art_ids)} that the article does not list ({art_ids})")
            elif cap_ids:
                print(f"  caption PMIDs {sorted(cap_ids)} match article sources")
            for pm in cap_ids:
                dd = pubmed(pm)
                if not dd:
                    problems.append(f"{pid}: caption PMID {pm} not found in PubMed")
            return


def main():
    args = sys.argv[1:]
    files = []
    if "--post" in args or "--batch" in args:
        arts = b2a.load_articles()
        pmap = json.load(open(b2a.POST_MAP)) if os.path.isfile(b2a.POST_MAP) else {}
        if "--post" in args:
            pid = args[args.index("--post") + 1]
            files = [os.path.join(b2a.ARTICLES, a["_file"]) for a in arts if a.get("post") == pid or pmap.get(pid) == a["_file"]]
            if not files:  # fall back to date/hero match
                _, posts = b2a.parse_batch(b2a.resolve_batch("latest"))
        else:
            _, posts = b2a.parse_batch(b2a.resolve_batch(args[args.index("--batch") + 1]))
            for p in posts:
                a = b2a.find_article(p, arts, pmap)
                if a:
                    files.append(os.path.join(b2a.ARTICLES, a["_file"]))
    elif [a for a in args if a.endswith(".md")]:
        files = [a for a in args if a.endswith(".md")]
    else:
        files = [os.path.join(b2a.ARTICLES, f) for f in sorted(os.listdir(b2a.ARTICLES)) if f.endswith(".md")]
    problems, warns = [], []
    pids = post_ids()
    for f in files:
        meta, srcs = check_article(f, problems, warns)
        check_caption(meta, srcs, problems, pids.get(os.path.basename(f)))
    print(f"\n{len(files)} article(s) checked.")
    for w in warns:
        print("WARN:", w)
    for p in problems:
        print("PROBLEM:", p)
    print("RESULT:", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
