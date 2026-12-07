#!/usr/bin/env python3
"""Turn a weekly Facebook batch into site articles (and put the article link in the captions).

    python3 tools/batch_to_articles.py status   [BATCH|latest|all]
    python3 tools/batch_to_articles.py scaffold BATCH [--apply]            # create draft article stubs + briefs
    python3 tools/batch_to_articles.py link     BATCH [--apply] [--include-approved]
    python3 tools/batch_to_articles.py release  BATCH [--apply]            # un-draft articles once the batch is APPROVED
    python3 tools/batch_to_articles.py url POST_ID                          # print the article URL for a post

BATCH is a directory name under /workspace/fb_preview (e.g. batch_2026-12-12), a full path, or "latest".
Everything is a dry run unless --apply is given. Nothing here touches Facebook.

How posts are matched to articles (first hit wins):
  1. article front matter  `post: <post id>`      (post id = caption file name without .txt)
  2. content/post_map.json {"<post id>": "<article file name>"}   (legacy / manual overrides)
  3. article `hero:` file name == post graphic name (slideN suffix ignored)
See AUTOMATION.md for the whole pipeline.
"""
import argparse, datetime as dt, glob, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from build import parse_front_matter, slugify  # noqa: E402

WS = os.environ.get("HHN_WORKSPACE", "/workspace")
BATCHES = os.path.join(WS, "fb_preview")
DRAFTS = os.environ.get("HHN_DRAFTS", os.path.join(WS, "drafts"))
APPROVED = os.environ.get("HHN_APPROVED", os.path.join(WS, "approved_posts"))
ARTICLES = os.path.join(ROOT, "content", "articles")
BRIEFS = os.path.join(ROOT, "notes", "briefs")
POST_MAP = os.path.join(ROOT, "content", "post_map.json")
SITE = "https://thehormonehealthnetwork.com"
LINK_LABEL = "Full breakdown:"

# keyword -> topic guess (first match wins; the writer must confirm)
TOPIC_HINTS = [
    ("hair-loss", r"minoxidil|finasteride|hair"),
    ("ed-sexual-health", r"tadalafil|sildenafil|\bED\b|erectile|libido|sex life"),
    ("glp1-weight-loss", r"glp-?1|semaglutide|tirzepatide|retatrutide|orforglipron|ozempic|wegovy|zepbound|obesity|weight loss"),
    ("peptides", r"peptide|ghk|bpc|tesamorelin|teriparatide|sermorelin"),
    ("testosterone-trt", r"testosterone|\bTRT\b|low t\b"),
    ("menopause-hrt", r"menopaus|hot flash|estradiol|estrogen|\bHRT\b|\bMHT\b|perimenopaus|veozah|fezolinetant"),
    ("thyroid-metabolism", r"thyroid|levothyroxine|biotin|metformin|berberine|insulin"),
    ("longevity", r"longevity|rapamycin|senoly|\bNAD\b|NMN|aging|lifespan|grip|vo2"),
    ("sleep-energy-recovery", r"sleep|bedtime|sauna|modafinil|fatigue"),
    ("labs-testing", r"\blabs?\b|blood test|bloodwork"),
    ("strength-nutrition", r"protein|lifting|strength|creatine|muscle"),
    ("vitamins-iv-supplements", r"vitamin|supplement|probiotic|\bIV\b"),
    ("skin-aesthetics", r"skin|collagen|botox"),
]


def read(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


def resolve_batch(arg):
    if arg in (None, "latest"):
        cands = sorted(d for d in glob.glob(os.path.join(BATCHES, "batch_*")) if os.path.isfile(os.path.join(d, "INDEX.md")))
        if not cands:
            sys.exit("no batch_*/INDEX.md found")
        return cands[-1]
    p = arg if os.path.isabs(arg) else os.path.join(BATCHES, arg)
    if not os.path.isfile(os.path.join(p, "INDEX.md")):
        sys.exit(f"no INDEX.md in {p}")
    return p


def parse_batch(bdir):
    """Return (status, posts). status: APPROVED / DRAFT."""
    text = read(os.path.join(bdir, "INDEX.md"))
    first = text.splitlines()[0]
    status = "APPROVED" if re.search(r"APPROVED", first) else "DRAFT"
    posts, day = [], None
    sections = re.split(r"(?m)^(?=#{2,3} )", text)
    for sec in sections:
        m = re.match(r"## .*?\((\d{4}-\d{2}-\d{2})", sec)
        if m:
            day = m.group(1)
            continue
        m = re.match(r"### (NEWS|EDUCATIONAL): (.+)", sec)
        if not m or not day:
            continue
        def field(name):
            mm = re.search(rf"(?m)^- {name}:\s*(.+)$", sec)
            return mm.group(1).strip() if mm else ""
        draft = field("Draft[^:]*")
        if not draft:
            continue
        pid = os.path.splitext(os.path.basename(draft))[0]
        posts.append({
            "id": pid, "date": day, "kind": m.group(1).lower(), "headline": m.group(2).strip(),
            "source": field("Source"), "verified": field("Verified"), "drugs": field("Drugs featured"),
            "graphics": [g.strip() for g in field("Graphic\\(s\\)").split(", /") if g.strip()],
            "draft_path": draft, "builder": field("Builder"),
        })
    # graphics split fix: re-add leading slash lost by the ', /' split
    for p in posts:
        p["graphics"] = [g if g.startswith("/") else "/" + g for g in p["graphics"]]
    return status, posts


def load_articles():
    arts = []
    for fn in sorted(os.listdir(ARTICLES)):
        if fn.endswith(".md"):
            meta, body = parse_front_matter(read(os.path.join(ARTICLES, fn)), fn)
            meta["_file"], meta["_body"] = fn, body
            arts.append(meta)
    return arts


def find_article(post, arts, pmap):
    for a in arts:
        if a.get("post") == post["id"]:
            return a
    if post["id"] in pmap:
        for a in arts:
            if a["_file"] == pmap[post["id"]]:
                return a
    stems = {re.sub(r"_slide\d+$", "", os.path.splitext(os.path.basename(g))[0]) for g in post["graphics"]}
    for a in arts:
        h = a.get("hero") or ""
        if h and h != "auto" and re.sub(r"_slide\d+$", "", os.path.splitext(os.path.basename(h))[0]) in stems:
            return a
    return None


def is_scaffold(a):
    return "TODO" in a["_body"] or any("TODO" in str(v) for v in a.values() if isinstance(v, (str, list)) and not str(v).startswith("TODO-OK"))


def article_url(a):
    return f"{SITE}/{a['topic']}/{a['slug']}/"


def suggest_topic(post, caption):
    hay = post["headline"] + " " + caption[:600]
    for slug, rx in TOPIC_HINTS:
        if re.search(rx, hay, re.I):
            return slug
    return "longevity"


def suggest_slug(post):
    s = re.sub(r"^\d{4}-\d{2}-\d{2}_", "", post["id"])
    s = re.sub(r"_(news|slide\d+)$", "", s)
    return slugify(s)


def caption_text(post):
    for d in (APPROVED, DRAFTS):
        p = os.path.join(d, post["id"] + ".txt")
        if os.path.isfile(p):
            return read(p)
    return ""


def pubmed_urls(text):
    return list(dict.fromkeys(re.findall(r"https?://pubmed\.ncbi\.nlm\.nih\.gov/\d+/?", text)))


def cmd_status(args):
    pmap = json.load(open(POST_MAP)) if os.path.isfile(POST_MAP) else {}
    arts = load_articles()
    if args.batch == "all":
        bdirs = sorted(glob.glob(os.path.join(BATCHES, "batch_*", "INDEX.md")))
        bdirs = [os.path.dirname(b) for b in bdirs]
    else:
        bdirs = [resolve_batch(args.batch)]
    missing = 0
    for bdir in bdirs:
        status, posts = parse_batch(bdir)
        print(f"\n{os.path.basename(bdir)}  [{status}]  {len(posts)} posts")
        for p in posts:
            a = find_article(p, arts, pmap)
            if a:
                st = "DRAFT" if str(a.get("draft", "")).lower() == "true" else ("SCAFFOLD" if is_scaffold(a) else "ready")
                linked = "link-in-caption" if LINK_LABEL in caption_text(p) else "no-link"
                print(f"  {p['date']} {p['id']:<48} -> {a['_file']} [{st}, {linked}]")
            else:
                missing += 1
                print(f"  {p['date']} {p['id']:<48} -> NO ARTICLE")
    print(f"\n{missing} post(s) without an article.")
    return missing


def cmd_scaffold(args):
    bdir = resolve_batch(args.batch)
    status, posts = parse_batch(bdir)
    pmap = json.load(open(POST_MAP)) if os.path.isfile(POST_MAP) else {}
    arts = load_articles()
    slugs = {a["slug"] for a in arts}
    made = 0
    os.makedirs(BRIEFS, exist_ok=True)
    for p in posts:
        if find_article(p, arts, pmap):
            print(f"skip   {p['id']} (already has an article)")
            continue
        cap = caption_text(p)
        topic, slug = suggest_topic(p, cap), suggest_slug(p)
        if slug in slugs:
            print(f"skip   {p['id']} (slug '{slug}' already used: duplicate topic?)")
            continue
        slugs.add(slug)
        fn = f"{p['date']}-{slug}.md"
        hero = os.path.relpath(p["graphics"][0], WS) if p["graphics"] else "auto"
        srcs = []
        for u in dict.fromkeys(pubmed_urls(cap) + re.findall(r"https?://\S+", p["source"])):
            srcs.append(f"- TODO label (Author et al., Journal Year: Title) | {u.rstrip('.,')}")
        fm = f"""---
title: TODO headline in Title Case
seo_title: TODO 60 characters or fewer, main keyword first
description: TODO about 150 characters (110-165), plain sentence
slug: {slug}
date: {p['date']}
topic: {topic}
kind: {'News' if p['kind'] == 'news' else 'Explainer'}
post: {p['id']}
batch: {os.path.basename(bdir)}
draft: true
hero: {hero}
hero_alt: TODO describe the graphic for screen readers
dek: TODO one or two sentence summary shown under the headline
keywords: TODO
takeaways:
- TODO takeaway one
- TODO takeaway two
- TODO takeaway three
sources:
{chr(10).join(srcs) if srcs else '- TODO label | TODO url'}
---
TODO write the article body here (see AUTOMATION.md, step 3). Delete this line.
"""
        brief = f"""# Brief: {p['id']}
- Go-live / post date: {p['date']}   Kind: {p['kind']}   Batch: {os.path.basename(bdir)} ({status})
- Headline (INDEX): {p['headline']}
- Source (INDEX): {p['source']}
- Verified note (INDEX): {p['verified']}
- Drugs featured: {p['drugs']}
- Graphics: {', '.join(p['graphics'])}
- Caption file: {os.path.join(DRAFTS if not os.path.isfile(os.path.join(APPROVED, p['id'] + '.txt')) else APPROVED, p['id'] + '.txt')}
- Suggested topic: {topic}   Suggested slug: {slug}   Article URL if unchanged: {SITE}/{topic}/{slug}/

## Caption as drafted
{cap}
"""
        print(f"{'create' if args.apply else 'would create'} content/articles/{fn}   topic={topic}")
        if args.apply:
            open(os.path.join(ARTICLES, fn), "w", encoding="utf-8").write(fm)
            open(os.path.join(BRIEFS, p["id"] + ".md"), "w", encoding="utf-8").write(brief)
        made += 1
    print(f"{made} scaffold(s) {'written' if args.apply else 'planned (dry run, add --apply)'}")


def cmd_link(args):
    bdir = resolve_batch(args.batch)
    status, posts = parse_batch(bdir)
    pmap = json.load(open(POST_MAP)) if os.path.isfile(POST_MAP) else {}
    arts = load_articles()
    for p in posts:
        a = find_article(p, arts, pmap)
        if not a:
            print(f"NO-ARTICLE {p['id']}")
            continue
        if is_scaffold(a):
            print(f"NOT-READY  {p['id']}: article still has TODO placeholders")
            continue
        if a["date"] > p["date"]:
            print(f"WARN       {p['id']}: article dated {a['date']} is AFTER the post date {p['date']}; fix the date")
            continue
        line = f"{LINK_LABEL} {article_url(a)}"
        targets = [os.path.join(DRAFTS, p["id"] + ".txt")]
        ap = os.path.join(APPROVED, p["id"] + ".txt")
        if os.path.isfile(ap):
            if not args.include_approved:
                print(f"APPROVED   {p['id']}: approved caption left untouched (editing approved text needs Joe's OK; --include-approved)")
                continue
            targets.append(ap)
        for t in targets:
            if not os.path.isfile(t):
                print(f"MISSING    {t}")
                continue
            txt = read(t)
            if LINK_LABEL in txt:
                cur = re.search(rf"{re.escape(LINK_LABEL)}\s*(\S+)", txt).group(1)
                print(f"OK         {p['id']}: already linked ({cur}){' MISMATCH!' if cur != article_url(a) else ''}")
                continue
            lines = txt.rstrip("\n").split("\n")
            idx = max((i for i, l in enumerate(lines) if l.startswith("Source:")), default=None)
            if idx is None:
                lines += [line]
            else:
                lines.insert(idx, line)
            print(f"{'LINK' if args.apply else 'would link'}       {os.path.basename(t)} <- {line}")
            if args.apply:
                open(t, "w", encoding="utf-8").write("\n".join(lines) + "\n")


def cmd_release(args):
    bdir = resolve_batch(args.batch)
    status, posts = parse_batch(bdir)
    if status != "APPROVED":
        sys.exit(f"{os.path.basename(bdir)} is not APPROVED yet (first INDEX line must say APPROVED). Nothing released.")
    pmap = json.load(open(POST_MAP)) if os.path.isfile(POST_MAP) else {}
    for p in posts:
        a = find_article(p, load_articles(), pmap)
        if not a:
            print(f"NO-ARTICLE {p['id']}")
        elif str(a.get("draft", "")).lower() != "true":
            print(f"already    {a['_file']}")
        elif is_scaffold(a):
            print(f"NOT-READY  {a['_file']} still has TODO placeholders")
        else:
            print(f"{'release' if args.apply else 'would release'}    {a['_file']}")
            if args.apply:
                path = os.path.join(ARTICLES, a["_file"])
                t = re.sub(r"(?m)^draft:\s*true\s*\n", "", read(path), count=1)
                open(path, "w", encoding="utf-8").write(t)


def cmd_url(args):
    pmap = json.load(open(POST_MAP)) if os.path.isfile(POST_MAP) else {}
    for a in load_articles():
        if a.get("post") == args.post or pmap.get(args.post) == a["_file"]:
            print(article_url(a))
            return
    sys.exit("no article for that post id")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("status"); s.add_argument("batch", nargs="?", default="latest"); s.set_defaults(f=cmd_status)
    for name, f in (("scaffold", cmd_scaffold), ("link", cmd_link), ("release", cmd_release)):
        s = sub.add_parser(name); s.add_argument("batch", nargs="?", default="latest")
        s.add_argument("--apply", action="store_true")
        if name == "link":
            s.add_argument("--include-approved", action="store_true")
        s.set_defaults(f=f)
    s = sub.add_parser("url"); s.add_argument("post"); s.set_defaults(f=cmd_url)
    args = ap.parse_args()
    args.f(args)


if __name__ == "__main__":
    main()
