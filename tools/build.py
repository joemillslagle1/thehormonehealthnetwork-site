#!/usr/bin/env python3
"""Static site generator for The Hormone Health Network.

    python3 tools/build.py            # build docs/ (articles dated today or earlier)
    python3 tools/build.py --all      # also include future-dated (scheduled) articles

Content lives in content/ (Markdown with a simple front-matter block).
Output goes to docs/ (the GitHub Pages publish root, served from main).
"""
import argparse, datetime as dt, hashlib, html, json, math, os, re, shutil, sys
from email.utils import format_datetime
import markdown
from zoneinfo import ZoneInfo

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import graphics  # noqa: E402

CONTENT = os.path.join(ROOT, "content")
ASSETS = os.path.join(ROOT, "assets")
OUT = os.path.join(ROOT, "docs")
WORKSPACE = os.path.dirname(ROOT)
GROUPS_MD = os.path.join(WORKSPACE, "fb_covers", "group_urls.md")
SITE_URL = "https://thehormonehealthnetwork.com"
SITE_NAME = "The Hormone Health Network"
BYLINE = "Hormone Health Network Editorial Team"  # brand byline; never a personal name
TITLE_SUFFIX = " | Hormone Health Network"
GEN = os.path.join(ASSETS, "img", "generated")  # auto hero cache (redirected for --drafts previews)
DOMAIN = "thehormonehealthnetwork.com"
FB_PAGE = "https://www.facebook.com/profile.php?id=61596656152270"
E = html.escape

# Per-URL SEO overrides for pages that have no front matter of their own (home, hubs, tools, listings).
# content/seo_overrides.json: {"/path/": {"seo_title", "description", "h1", "answer", "links": [[anchor, url]], "no_suffix": bool}}
SEO_OV = {}
REDIRECTS = []  # (old_url, new_url) filled by load_articles for articles with `redirect_to:` front matter


MED_AUDIENCE = {"@type": "PeopleAudience", "audienceType": "General public"}


def load_seo_overrides():
    p = os.path.join(CONTENT, "seo_overrides.json")
    SEO_OV.clear()
    if os.path.exists(p):
        with open(p, encoding="utf-8") as f:
            SEO_OV.update(json.load(f))


def answer_html(path, covered_by=None):
    """The direct-answer sentence for a page. covered_by: text already on the page; skip the sentence when it repeats that."""
    a = SEO_OV.get(path, {}).get("answer")
    if a and covered_by:
        tok = lambda x: set(re.findall(r"[a-z0-9]{3,}", x.lower()))
        if len(tok(a) & tok(covered_by)) / max(1, len(tok(a))) > 0.6:
            return ""
    return f'<p class="answer-line">{E(smart(a))}</p>' if a else ""


def popular_html(c, path, heading="Popular guides"):
    links = [(a_, u) for a_, u in SEO_OV.get(path, {}).get("links", []) if u != path]
    if not links:
        return ""
    chips = "".join(f'<a href="{E(u)}">{E(a_)}</a>' for a_, u in links)
    return unlink_missing(f'<div class="popular"><h2>{E(heading)}</h2><div class="chips">{chips}</div></div>', c)


def load_start_here():
    """Start-here paths shown near the top of selected hubs (content/start_here.json)."""
    p = os.path.join(CONTENT, "start_here.json")
    if not os.path.exists(p):
        return {}
    with open(p, encoding="utf-8") as f:
        return json.load(f)


START_HERE = {}


def start_here_html(c, topic):
    """Numbered 'start here' list for a hub. Links to articles not in this build become plain text (unlink_missing)."""
    cfg = START_HERE.get(topic)
    if not cfg:
        return ""
    lis = []
    for it in cfg.get("items", []):
        links = " · ".join(f'<a href="{E(u)}">{E(t_)}</a>' for t_, u in it["links"])
        lis.append(f'<li><b>{E(it["label"])}:</b> {links}</li>')
    more = ""
    if cfg.get("more"):
        more = '<p class="start-here-more">' + " · ".join(f'<a href="{E(u)}">{E(t_)}</a>' for t_, u in cfg["more"]) + "</p>"
    hid = "start-here-" + topic
    htm = (f'<nav class="start-here" aria-labelledby="{hid}"><h2 id="{hid}">{E(cfg["heading"])}</h2>'
           f'<ol>{"".join(lis)}</ol>{more}</nav>')
    return unlink_missing(htm, c)


def h1_text(path, default):
    return SEO_OV.get(path, {}).get("h1") or default

# Known corrections to group_urls.md (see README)
GROUP_URL_OVERRIDES = {
    "Seattle HRT": "https://www.facebook.com/groups/30274123732189899",
}

CITY_STATE = {
    "FL": ["Sarasota", "Tampa", "St Pete", "Ft Myers", "Naples", "Lakewood Ranch", "Miami", "Jacksonville", "Orlando",
           "Jupiter", "Palm Beach", "Boca Raton", "Fort Lauderdale", "Winter Park", "Lakeland", "Ocala", "The Villages",
           "Gainesville", "St Augustine", "Daytona Beach", "Melbourne", "Port St Lucie", "Tallahassee", "Pensacola",
           "Destin", "Panama City", "Bradenton", "Venice", "North Port", "Port Charlotte", "Cape Coral", "Bonita Springs",
           "Clearwater", "Brandon"],
    "SC": ["Greenville SC", "Charleston", "Clemson - Seneca"], "CA": ["Los Angeles", "San Diego"], "TX": ["Dallas", "Houston"],
    "NY": ["New York", "Buffalo"], "PA": ["Philadelphia", "Pittsburgh"], "IL": ["Chicago", "Peoria"],
    "OH": ["Cincinnati", "Columbus OH"], "GA": ["Atlanta", "Augusta GA"], "NC": ["Charlotte", "Raleigh"],
    "MI": ["Detroit", "Grand Rapids"], "NJ": ["Newark NJ", "Jersey City"], "VA": ["Richmond VA", "Virginia Beach"],
    "WA": ["Seattle", "Vancouver WA"], "AZ": ["Phoenix", "Tucson"], "TN": ["Nashville", "Memphis"],
    "MA": ["Boston", "Worcester"], "IN": ["Indianapolis", "Fort Wayne"], "MO": ["St Louis", "Kansas City MO"],
    "MD": ["Bethesda", "Baltimore"], "CO": ["Denver", "Colorado Springs"],
    "WI": ["Milwaukee", "Madison WI"], "MN": ["Minneapolis", "Duluth"],
    "AL": ["Birmingham", "Huntsville"],
    "LA": ["New Orleans", "Baton Rouge"],
    "KY": ["Louisville", "Lexington KY"],
    "OR": ["Portland OR", "Salem OR"],
    "OK": ["Oklahoma City", "Tulsa"],
    "CT": ["Hartford", "Bridgeport"], "UT": ["Salt Lake City", "Provo"], "NV": ["Las Vegas", "Reno"],
    "IA": ["Des Moines", "Davenport"], "AR": ["Little Rock", "Fayetteville AR"],
    "KS": ["Kansas City KS", "Wichita"], "MS": ["Jackson MS", "Gulfport"], "NM": ["Albuquerque", "Las Cruces"],
    "ID": ["Boise", "Coeur d'Alene"], "NE": ["Omaha", "Lincoln"],
}
STATE_NAMES = {"FL": "Florida", "SC": "South Carolina", "CA": "California", "TX": "Texas", "NY": "New York",
               "PA": "Pennsylvania", "IL": "Illinois", "OH": "Ohio", "GA": "Georgia", "NC": "North Carolina",
               "MI": "Michigan", "NJ": "New Jersey", "VA": "Virginia", "WA": "Washington", "AZ": "Arizona",
               "TN": "Tennessee", "MA": "Massachusetts", "IN": "Indiana", "MO": "Missouri", "MD": "Maryland",
               "CO": "Colorado", "WI": "Wisconsin", "MN": "Minnesota", "AL": "Alabama",
               "LA": "Louisiana", "KY": "Kentucky", "OR": "Oregon", "OK": "Oklahoma",
               "CT": "Connecticut", "UT": "Utah", "NV": "Nevada", "IA": "Iowa", "AR": "Arkansas",
               "KS": "Kansas", "MS": "Mississippi", "NM": "New Mexico", "ID": "Idaho", "NE": "Nebraska"}

ICONS = {  # 24x24 stroke icons, drawn by hand
    "mars": '<circle cx="10" cy="14" r="5.5"/><path d="M14 10l6-6M15 4h5v5"/>',
    "venus": '<circle cx="12" cy="9" r="5.5"/><path d="M12 14.5V21M9 18h6"/>',
    "heartpulse": '<path d="M12 20s-7.5-4.6-7.5-10.2A4.3 4.3 0 0 1 12 7.3a4.3 4.3 0 0 1 7.5 2.5C19.5 15.4 12 20 12 20z"/><path d="M6 12h3l1.5-2.5 2 5 1.5-2.5h4"/>',
    "scale": '<rect x="3.5" y="3.5" width="17" height="17" rx="4"/><path d="M8 9.5a5 5 0 0 1 8 0"/><path d="M12 12l1.6-2.6"/>',
    "chain": '<circle cx="5.5" cy="12" r="2.5"/><circle cx="12" cy="7" r="2.5"/><circle cx="18.5" cy="12" r="2.5"/><circle cx="12" cy="17.5" r="2.5"/><path d="M7.5 10.5l2.4-2M14 8.5l2.5 2M16.6 13.6l-2.6 2.4M10 16l-2.5-2.4"/>',
    "hourglass": '<path d="M7 3.5h10M7 20.5h10M8 3.5c0 4.5 8 4.5 8 8.5s-8 4-8 8.5M16 3.5c0 4.5-8 4.5-8 8.5s8 4 8 8.5"/>',
    "hair": '<path d="M5 20c0-6 2-9 2-14M10 20c0-6 2-9 2-15M15 20c0-6 2-9 2-14M19.5 20c0-5 1-7 1-10"/>',
    "butterfly": '<path d="M12 7v12"/><path d="M12 9c-1.5-3-6.5-4.5-8-2.5S5 13 9 13c-3 .5-4 4-2 5s4.5-1.5 5-4"/><path d="M12 9c1.5-3 6.5-4.5 8-2.5S19 13 15 13c3 .5 4 4 2 5s-4.5-1.5-5-4"/>',
    "moon": '<path d="M19.5 14.5A8 8 0 0 1 9.5 4.5a8 8 0 1 0 10 10z"/><path d="M16 4v3M14.5 5.5h3"/>',
    "sparkle": '<path d="M12 3c.8 4.6 2.4 6.2 7 7-4.6.8-6.2 2.4-7 7-.8-4.6-2.4-6.2-7-7 4.6-.8 6.2-2.4 7-7z"/><path d="M19 16.5c.3 1.6.9 2.2 2.5 2.5-1.6.3-2.2.9-2.5 2.5-.3-1.6-.9-2.2-2.5-2.5 1.6-.3 2.2-.9 2.5-2.5z"/>',
    "capsule": '<rect x="2.8" y="8.2" width="18.4" height="7.6" rx="3.8" transform="rotate(-40 12 12)"/><path d="M9.2 9.2l5.6 5.6"/>',
    "vial": '<path d="M9 3.5h6M10 3.5v12a2 2 0 0 0 4 0v-12"/><path d="M10 11h4"/><path d="M5 20.5h14"/>',
    "drop": '<path d="M12 3.5s6 6.2 6 10.5a6 6 0 0 1-12 0c0-4.3 6-10.5 6-10.5z"/><path d="M9 14.5a3 3 0 0 0 3 3"/>',
    "orbit": '<circle cx="12" cy="12" r="3"/><ellipse cx="12" cy="12" rx="9" ry="4" transform="rotate(-30 12 12)"/><path d="M12 3v2M12 19v2"/>',
    "clipboard": '<rect x="5" y="4.5" width="14" height="16" rx="2"/><path d="M9 4.5h6v2.5H9zM8.5 12h7M8.5 16h5"/>',
    "wave": '<path d="M3 12h3l2.5-6 3.5 12 3-9 1.5 3H21"/>',
    "cycle": '<path d="M19 12a7 7 0 0 1-12.2 4.7M5 12a7 7 0 0 1 12.2-4.7"/><path d="M17.5 3.5v4h-4M6.5 20.5v-4h4"/>',
    "dumbbell": '<path d="M6.5 7v10M17.5 7v10M3.5 9.5v5M20.5 9.5v5M6.5 12h11"/>',
}
UI = {
    "search": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/></svg>',
    "menu": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg>',
    "close": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg>',
    "chev": '<svg viewBox="0 0 12 12" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M3 4.5l3 3 3-3"/></svg>',
    "ext": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M14 4h6v6M20 4l-9 9M18 14v5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1h5"/></svg>',
    "check": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M8 12.5l2.6 2.5L16 9.5"/></svg>',
}


def icon(name):
    return ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" '
            'stroke-linejoin="round" aria-hidden="true">' + ICONS[name] + '</svg>')


def ti(topic, extra=""):
    return f'<span class="ti" style="--t-color:{topic["color"]};--t-tint:{topic["tint"]}" {extra}>{icon(topic["icon"])}</span>'


# ---------------------------------------------------------------- content
def parse_front_matter(text, path):
    if not text.startswith("---"):
        raise ValueError(f"{path}: missing front matter")
    _, fm, body = text.split("---", 2)
    meta, key = {}, None
    for line in fm.strip("\n").splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if line.startswith("- ") or line.startswith("  - "):
            meta.setdefault(key, [])
            meta[key].append(line.split("- ", 1)[1].strip())
            continue
        k, _, v = line.partition(":")
        key = k.strip()
        v = v.strip()
        if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'":
            v = v[1:-1].strip()  # "quoted" front-matter values: strip the YAML-style wrapper
        meta[key] = v if v else []
    return meta, body.strip()


def smart(s):
    s = re.sub(r'(^|[\s(\[])"', '\\1\u201c', s)
    s = s.replace('"', '\u201d')
    s = re.sub(r"(\w)'", "\\1\u2019", s)
    s = re.sub(r"(^|\s)'", "\\1\u2018", s)
    return s.replace("'", "\u2019")


def slugify(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def load_topics():
    with open(os.path.join(CONTENT, "topics.json")) as f:
        topics = json.load(f)
    return topics, {t["slug"]: t for t in topics}


def load_articles(topic_map, include_future, today, drafts=False):
    arts = []
    REDIRECTS.clear()
    adir = os.path.join(CONTENT, "articles")
    for fn in sorted(os.listdir(adir)):
        if not fn.endswith(".md"):
            continue
        p = os.path.join(adir, fn)
        with open(p, encoding="utf-8") as f:
            meta, body = parse_front_matter(f.read(), p)
        for req in ("title", "slug", "date", "topic", "dek", "hero_alt"):
            if not meta.get(req):
                raise ValueError(f"{fn}: missing {req}")
        if meta["topic"] not in topic_map:
            raise ValueError(f"{fn}: unknown topic {meta['topic']}")
        d = dt.date.fromisoformat(meta["date"])
        is_draft = str(meta.get("draft", "")).lower() == "true"
        if is_draft and not drafts:
            # Staged (tools/batch_to_articles.py or notes/seo staging) but not released yet.
            print(f"  [draft, not built] {fn}")
            continue
        if d > today and not include_future and not is_draft:
            continue
        if meta.get("redirect_to"):
            # Consolidated into another page: no card, sitemap or search entry; build.py writes a stub at the old URL.
            REDIRECTS.append((f"/{meta['topic']}/{meta['slug']}/", meta["redirect_to"]))
            continue
        if not is_draft:
            for fld in ("title", "seo_title", "description", "dek"):
                if "TODO" in (meta.get(fld) or ""):
                    raise ValueError(f"{fn}: {fld} still says TODO")
        also = [s.strip() for s in (meta.get("also") or "").split(",") if s.strip()] if isinstance(meta.get("also"), str) else []
        for s in also:
            if s not in topic_map:
                raise ValueError(f"{fn}: unknown also-topic {s}")
        sources = []
        for s in meta.get("sources") or []:
            label, _, url = s.rpartition("|")
            sources.append((label.strip() or url.strip(), url.strip()))
        if not sources:
            raise ValueError(f"{fn}: no sources")
        words = len(re.findall(r"\w+", body))
        arts.append({
            "file": fn, "title": smart(meta["title"]), "seo_title": smart(meta.get("seo_title") or meta["title"]),
            "description": smart(meta.get("description") or ""), "draft": is_draft,
            "_dek": smart(meta["dek"]),
            "slug": meta["slug"], "date": d, "updated": dt.date.fromisoformat(meta["updated"]) if meta.get("updated") else d, "reviewed": dt.date.fromisoformat(meta["reviewed"]) if meta.get("reviewed") else None,
            "topic": meta["topic"], "also": also, "dek": smart(meta["dek"]), "kind": meta.get("kind") or "Explainer",
            "hero": meta.get("hero") or "auto", "hero_alt": meta["hero_alt"], "featured": meta.get("featured") == "true",
            "takeaways": [smart(x) for x in meta.get("takeaways") or []], "sources": sources, "body": body, "words": words,
            "minutes": max(2, math.ceil(words / 220)), "keywords": meta.get("keywords") or "",
            "url": f"/{meta['topic']}/{meta['slug']}/",
        })
    for a in arts:
        if not a["description"]:  # fallback so a missing field never ships a broken tag; lint flags it
            dk = a["_dek"]
            a["description"] = dk if len(dk) <= 160 else dk[:157].rsplit(" ", 1)[0] + "…"
    arts.sort(key=lambda a: (a["date"], a["file"]), reverse=True)
    seen = set()
    for a in arts:
        if a["url"] in seen:
            raise ValueError("duplicate url " + a["url"])
        seen.add(a["url"])
    return arts


def load_pillars(topic_map, today, include_future, drafts=False):
    """content/pillars/<topic>.md = the long guide that sits on top of a topic hub (e.g. /hormones/)."""
    out = {}
    pdir = os.path.join(CONTENT, "pillars")
    if not os.path.isdir(pdir):
        return out
    for fn in sorted(os.listdir(pdir)):
        if not fn.endswith(".md"):
            continue
        p = os.path.join(pdir, fn)
        with open(p, encoding="utf-8") as f:
            meta, body = parse_front_matter(f.read(), p)
        for req in ("title", "slug", "date", "topic", "dek", "description"):
            if not meta.get(req):
                raise ValueError(f"{fn}: missing {req}")
        topic = meta["topic"]
        if topic not in topic_map or meta["slug"] != topic:
            raise ValueError(f"{fn}: pillar slug must equal its topic slug")
        is_draft = str(meta.get("draft", "")).lower() == "true"
        d = dt.date.fromisoformat(meta["date"])
        if is_draft and not drafts:
            print(f"  [draft, not built] pillars/{fn}")
            continue
        if d > today and not include_future and not is_draft:
            continue
        sources = []
        for s_ in meta.get("sources") or []:
            label, _, url = s_.rpartition("|")
            sources.append((label.strip() or url.strip(), url.strip()))
        if not sources:
            raise ValueError(f"{fn}: no sources")
        words = len(re.findall(r"\w+", body))
        out[topic] = {"file": fn, "title": smart(meta["title"]), "seo_title": smart(meta.get("seo_title") or meta["title"]),
                      "description": smart(meta["description"]), "dek": smart(meta["dek"]), "date": d,
                      "updated": dt.date.fromisoformat(meta["updated"]) if meta.get("updated") else d, "reviewed": dt.date.fromisoformat(meta["reviewed"]) if meta.get("reviewed") else None,
                      "kind": meta.get("kind") or "Guide", "takeaways": [smart(x) for x in meta.get("takeaways") or []],
                      "sources": sources, "body": body, "words": words, "minutes": max(2, math.ceil(words / 220)),
                      "draft": is_draft, "url": f"/{topic}/", "keywords": meta.get("keywords") or ""}
    return out


def load_pages():
    pages = []
    pdir = os.path.join(CONTENT, "pages")
    for fn in sorted(os.listdir(pdir)):
        if fn.endswith(".md"):
            with open(os.path.join(pdir, fn), encoding="utf-8") as f:
                meta, body = parse_front_matter(f.read(), fn)
            meta["body"] = body
            pages.append(meta)
    return pages


STATES_DIR = os.path.join(CONTENT, "states")


def load_states(today, include_future, drafts=False):
    """content/states/<state>.md = a state hormone therapy guide at /<slug>/hormone-therapy/.

    Files starting with "_" are not pages: _TEMPLATE.md is the copy-me starter and _federal_dea_box.md is the shared,
    dated federal DEA telemedicine box that every state guide pulls in with the {{federal_dea_box}} line.
    [[LOCAL_GROUPS]] on its own line becomes the list of that state's Facebook groups (from /groups/ data).
    """
    out = []
    if not os.path.isdir(STATES_DIR):
        return out
    shared = {}
    for fn in sorted(os.listdir(STATES_DIR)):
        if fn.startswith("_") and fn.endswith(".md") and fn != "_TEMPLATE.md":
            with open(os.path.join(STATES_DIR, fn), encoding="utf-8") as f:
                txt = f.read()
            if txt.startswith("---"):
                meta_, txt = parse_front_matter(txt, fn)
                shared[fn[1:-3] + "_sources"] = meta_.get("sources") or []
            shared[fn[1:-3]] = txt.strip()
    for fn in sorted(os.listdir(STATES_DIR)):
        if not fn.endswith(".md") or fn.startswith("_"):
            continue
        p = os.path.join(STATES_DIR, fn)
        with open(p, encoding="utf-8") as f:
            meta, body = parse_front_matter(f.read(), p)
        for req in ("title", "seo_title", "description", "slug", "state", "date", "dek"):
            if not meta.get(req):
                raise ValueError(f"states/{fn}: missing {req}")
        if meta["state"] not in STATE_NAMES:
            raise ValueError(f"states/{fn}: unknown state code {meta['state']} (add it to STATE_NAMES)")
        is_draft = str(meta.get("draft", "")).lower() == "true"
        d = dt.date.fromisoformat(meta["date"])
        if is_draft and not drafts:
            print(f"  [draft, not built] states/{fn}")
            continue
        if d > today and not include_future and not is_draft:
            continue
        extra_src = []
        def inc(m):
            key = m.group(1)
            if key not in shared:
                raise ValueError(f"states/{fn}: no shared block content/states/_{key}.md")
            extra_src.extend(shared.get(key + "_sources", []))
            return shared[key]
        body = re.sub(r"^\{\{(\w+)\}\}[ \t]*$", inc, body, flags=re.M)
        sources = []
        for s_ in (meta.get("sources") or []) + extra_src:
            label, _, url = s_.rpartition("|")
            if (label.strip(), url.strip()) not in sources:
                sources.append((label.strip() or url.strip(), url.strip()))
        if not sources:
            raise ValueError(f"states/{fn}: no sources")
        words = len(re.findall(r"\w+", body))
        out.append({"file": fn, "title": smart(meta["title"]), "seo_title": smart(meta["seo_title"]),
                    "description": smart(meta["description"]), "dek": smart(meta["dek"]), "state": meta["state"],
                    "state_name": STATE_NAMES[meta["state"]], "slug": meta["slug"], "date": d,
                    "updated": dt.date.fromisoformat(meta["updated"]) if meta.get("updated") else d, "reviewed": dt.date.fromisoformat(meta["reviewed"]) if meta.get("reviewed") else None,
                    "kind": meta.get("kind") or "State guide", "takeaways": [smart(x) for x in meta.get("takeaways") or []],
                    "sources": sources, "body": body, "words": words, "minutes": max(2, math.ceil(words / 220)),
                    "keywords": meta.get("keywords") or "", "draft": is_draft, "url": f"/{meta['slug']}/hormone-therapy/"})
    return out


def load_groups():
    city_state = {c: s for s, cs in CITY_STATE.items() for c in cs}
    groups = []
    with open(GROUPS_MD, encoding="utf-8") as f:
        for line in f:
            m = re.match(r"\s*-\s*(.+?):\s*(https://www\.facebook\.com/groups/\d+)/?\s*(?:\[[^\]]*\])?\s*$", line)
            if not m:
                continue
            name, url = m.group(1).strip(), m.group(2)
            url = GROUP_URL_OVERRIDES.get(name, url)
            city = re.split(r"\s+(?:Hormones\b|HRT\b|Health Optimization\b)", name)[0].strip()
            state = city_state.get(city)
            if not state:
                m2 = re.search(r"\s([A-Z]{2})$", city)
                if m2 and m2.group(1) in STATE_NAMES:
                    state = m2.group(1)
                else:
                    print(f"WARNING: no state for city '{city}' (group '{name}'); left off /groups/. Add it to CITY_STATE in tools/build.py")
                    continue
            groups.append({"name": name, "url": url + "/", "city": city, "state": state})
    return groups


def city_label(city):
    return re.sub(r"\s+(SC|OH|GA|NJ|VA|WA|MO|KY|OR|AR)$", "", city).replace("St Pete", "St. Pete").replace("Ft Myers", "Fort Myers") \
        .replace("St Augustine", "St. Augustine").replace("Port St Lucie", "Port St. Lucie").replace("St Louis", "St. Louis")


# ---------------------------------------------------------------- templates
class Ctx:
    pass


def fmt_date(d):
    return d.strftime("%B %-d, %Y")


def title_tag(title):
    """<title> text: keep it ~60 characters. Add the short brand suffix only when it still fits."""
    if title.endswith(SITE_NAME) or title.endswith("Hormone Health Network"):
        return title
    cand = title + TITLE_SUFFIX
    return cand if len(cand) <= 60 else title


def head(c, title, desc, path, og_image, og_type="website", extra_ld=None, noindex=False):
    ov = SEO_OV.get(path)
    if ov:
        title = ov.get("seo_title") or title
        desc = ov.get("description") or desc
    full_title = title if (ov and ov.get("no_suffix")) else title_tag(title)
    if not noindex:
        c.seo_rows.append((path, full_title, desc))
    canon = SITE_URL + path
    ld = "".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in (extra_ld or []))
    img = SITE_URL + og_image
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(full_title)}</title>
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{canon}">
{'<meta name="robots" content="noindex">' if noindex else '<meta name="robots" content="index, follow, max-image-preview:large">'}
<meta name="theme-color" content="#fbf8f3">
<meta property="og:site_name" content="{SITE_NAME}">
<meta property="og:type" content="{og_type}">
<meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="{canon}">
<meta property="og:image" content="{img}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:locale" content="en_US">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{E(title)}">
<meta name="twitter:description" content="{E(desc)}">
<meta name="twitter:image" content="{img}">
<link rel="icon" href="/img/favicon.svg" type="image/svg+xml">
<link rel="icon" href="/img/favicon-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="/img/apple-touch-icon.png">
<link rel="alternate" type="application/rss+xml" title="{SITE_NAME}" href="{SITE_URL}/feed.xml">
<link rel="preload" href="/assets/fonts/fraunces.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/fonts/inter.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/site.css?v={c.css_v}">
{ld}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
"""


def header(c, current_topic=None):
    mega = "".join(
        f'<a href="/{t["slug"]}/">{ti(t)}<span><b>{E(t["name"])}</b><small>{E(t["short"])}</small></span></a>' for t in c.topics)
    drawer_topics = "".join(f'<li><a href="/{t["slug"]}/">{ti(t)}{E(t["name"])}</a></li>' for t in c.topics)
    rail = "".join(
        f'<li><a href="/{t["slug"]}/"{" aria-current=\"page\"" if t["slug"] == current_topic else ""}>{E(t["name"])}</a></li>'
        for t in c.topics)
    mark = graphics.mark_svg(attrs='aria-hidden="true" focusable="false"')
    return f"""<header class="site-header">
 <div class="wrap header-inner">
  <a class="brand" href="/" aria-label="{SITE_NAME}, home">{mark}<span class="brand-text"><span class="brand-the">The</span>Hormone Health Network</span></a>
  <nav class="main-nav" aria-label="Main">
   <ul>
    <li class="has-menu"><button type="button" aria-expanded="false" aria-controls="topics-menu">Topics{UI["chev"]}</button>
     <div id="topics-menu" class="mega" hidden>{mega}</div></li>
    <li><a href="/labs-testing/">Labs &amp; Testing</a></li>
    <li><a href="/tools/">Tools</a></li>
    <li><a href="/articles/">Latest</a></li>
    <li><a href="/groups/">Find your group</a></li>
    <li><a href="/about/">About</a></li>
   </ul>
  </nav>
  <a class="icon-btn" href="/search/" aria-label="Search articles">{UI["search"]}</a>
  <button class="icon-btn menu-btn" type="button" aria-expanded="false" aria-controls="drawer" aria-label="Open menu" data-open='{UI["menu"]}' data-close='{UI["close"]}'>{UI["menu"]}</button>
 </div>
 <div id="drawer" class="drawer" hidden>
  <div class="wrap">
   <form class="searchbar" action="/search/" method="get" role="search"><label class="skip" for="drawer-q">Search</label><input id="drawer-q" name="q" type="search" placeholder="Search TRT, HRT, GLP-1s…" autocomplete="off"><button type="submit">Search</button></form>
   <h2>Topics</h2>
   <ul class="drawer-topics">{drawer_topics}</ul>
   <h2>More</h2>
   <ul><li><a href="/articles/">Latest articles</a></li><li><a href="/tools/">Tools</a></li><li><a href="/groups/">Find your local group</a></li><li><a href="/about/">About us</a></li><li><a href="/editorial-policy/">Editorial policy</a></li><li><a href="/medical-disclaimer/">Medical disclaimer</a></li><li><a href="/contact/">Contact</a></li></ul>
  </div>
 </div>
</header>
<nav class="topic-rail" aria-label="Topics"><ul>{rail}</ul></nav>
"""


def footer(c):
    tl = "".join(f'<li><a href="/{t["slug"]}/">{E(t["name"])}</a></li>' for t in c.topics)
    mark = graphics.mark_svg(bg="#fbf8f3", fg="#16202e", ac="#c8553d", attrs='aria-hidden="true" focusable="false"')
    return f"""<footer class="site-footer">
 <div class="wrap">
  <div class="foot-grid">
   <div class="foot-brand"><a class="brand" href="/">{mark}<span class="brand-text"><span class="brand-the">The</span>Hormone Health Network</span></a>
    <p>Straight-talk, source-backed education on hormones, HRT, TRT, ED, GLP-1s, peptides and healthy aging.</p></div>
   <div><h2>Explore</h2><ul><li><a href="/articles/">Latest articles</a></li><li><a href="/topics/">All topics</a></li><li><a href="/search/">Search</a></li><li><a href="/tools/">Free tools</a></li><li><a href="/groups/">Find your local group</a></li><li><a href="{FB_PAGE}" rel="noopener" target="_blank">Facebook Page</a></li><li><a href="/feed.xml">RSS feed</a></li></ul></div>
   <div><h2>Topics</h2><ul class="cols-2">{tl}</ul></div>
   <div><h2>About</h2><ul><li><a href="/about/">About us</a></li><li><a href="/editorial-policy/">Editorial policy</a></li><li><a href="/medical-disclaimer/">Medical disclaimer</a></li><li><a href="/privacy/">Privacy policy</a></li><li><a href="/contact/">Contact</a></li></ul></div>
  </div>
  <div class="foot-legal">
   <p>The content on this site is for educational purposes only and is not medical advice, diagnosis or treatment. Always talk with a licensed healthcare provider before starting, stopping or changing any medication, supplement or therapy. <a href="/medical-disclaimer/">Read the full disclaimer</a>.</p>
   <p>&copy; {c.today.year} {SITE_NAME}. All rights reserved.</p>
  </div>
 </div>
</footer>
<script src="/assets/site.js?v={c.js_v}" defer></script>
<script data-goatcounter="https://hormonehealthnetwork.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>
</body>
</html>
"""


def card(c, a, variant=""):
    t = c.topic_map[a["topic"]]
    cls = "card" + (" " + variant if variant else "")
    lazy = 'loading="lazy" decoding="async"' if variant != "feature" else 'fetchpriority="high"'
    p = "" if variant == "row" else f'<p>{E(a["dek"])}</p>'
    return f"""<article class="{cls}" style="--t-color:{t['color']}">
 <div class="thumb"><img src="/img/articles/{a['slug']}-card.webp" alt="" width="800" height="450" {lazy}></div>
 <div class="body">
  <a class="tag" href="/{t['slug']}/">{E(t['name'])}</a>
  <h3><a href="{a['url']}">{E(a['title'])}</a></h3>
  {p}
  <div class="meta"><span class="kind">{E(a['kind'])}</span><time datetime="{a['date'].isoformat()}">{a['date'].strftime('%b %-d, %Y')}</time><span>{a['minutes']} min read</span></div>
 </div>
</article>"""


def org_ld():
    return {"@type": "Organization", "@id": SITE_URL + "/#org", "name": SITE_NAME, "url": SITE_URL + "/",
            "logo": {"@type": "ImageObject", "url": SITE_URL + "/img/logo-mark-512.png", "width": 512, "height": 512},
            "publishingPrinciples": SITE_URL + "/editorial-policy/", "sameAs": [FB_PAGE]}


def crumbs_ld(items):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": SITE_URL + u} for i, (n, u) in enumerate(items)]}


def crumbs_html(items):
    parts = []
    for i, (n, u) in enumerate(items):
        if i == len(items) - 1:
            parts.append(f'<span aria-current="page">{E(n)}</span>')
        else:
            parts.append(f'<a href="{u}">{E(n)}</a><span aria-hidden="true">›</span>')
    return '<nav class="crumbs" aria-label="Breadcrumb">' + "".join(parts) + "</nav>"


def write(path, content):
    full = os.path.join(OUT, path.strip("/"), "index.html") if path.endswith("/") else os.path.join(OUT, path.strip("/"))
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(content)
    return full


def unlink_missing(htm, c):
    """Turn links to articles that aren't in this build (e.g. still scheduled) into plain text."""
    built = {a["url"] for a in c.articles} | {old for old, _ in REDIRECTS}
    def fix(m):
        href = m.group(1)
        parts = href.strip("/").split("/")
        if len(parts) == 1 and parts[0] in c.topic_map and parts[0] not in {t["slug"] for t in c.topics}:
            return m.group(2)
        if len(parts) == 2 and parts[0] in c.topic_map and href not in built:
            return m.group(2)
        return m.group(0)
    return re.sub(r'<a href="(/[^"#?]*)">(.*?)</a>', fix, htm)


def md(text):
    html_ = markdown.markdown(text, extensions=["extra", "smarty", "sane_lists", "toc"],
                              extension_configs={"toc": {"permalink": False}})
    return inline_images(html_)


def inline_images(html_):
    """![alt](name.png "Caption") -> responsive WebP figure. Source images live in content/img/."""
    from PIL import Image
    src_dir = os.path.join(CONTENT, "img")
    out_dir = os.path.join(OUT, "img", "guides")

    def one(m):
        tag = m.group(1)
        attrs = dict(re.findall(r'(\w+)="([^"]*)"', tag))
        src = attrs.get("src", "")
        if src.startswith(("/", "http")) or not src:
            return m.group(0)
        sp = os.path.join(src_dir, src)
        if not os.path.exists(sp):
            raise FileNotFoundError(f"inline image not found: content/img/{src}")
        stem = os.path.splitext(src)[0]
        dp = os.path.join(out_dir, stem + ".webp")
        os.makedirs(out_dir, exist_ok=True)
        with Image.open(sp) as im:
            im = im.convert("RGB")
            if im.width > 1600:
                im = im.resize((1600, round(im.height * 1600 / im.width)), Image.LANCZOS)
            if newer(sp, dp):
                im.save(dp, "WEBP", quality=86, method=6)
            w, h = im.size
        cap = attrs.get("title", "")
        fig = (f'<figure class="inline-fig"><img src="/img/guides/{stem}.webp" alt="{attrs.get("alt", "")}" '
               f'width="{w}" height="{h}" loading="lazy" decoding="async">'
               + (f"<figcaption>{cap}</figcaption>" if cap else "") + "</figure>")
        return fig
    html_ = re.sub(r"<p>(<img [^>]*>)</p>", r"\1", html_)
    return re.sub(r"(<img [^>]*>)", one, html_)


# ---------------------------------------------------------------- pages
def faq_ld(body):
    """FAQPage JSON-LD from a body's FAQ section: an H2 containing "FAQ" or "Frequently asked", followed by
    **Question?** lines (answer on the next lines) or ### Question? subheads. Returns None when there is none."""
    m = re.search(r"^## [^\n]*(?:FAQ|Frequently asked)[^\n]*\n(.*?)(?=^## |\Z)", body, re.M | re.S | re.I)
    if not m:
        return None
    sec, qa = m.group(1), []
    parts = re.split(r"^(?:\*\*(.+?\?)\*\*[ \t]*|### (.+?\?)[ \t]*$)", sec, flags=re.M)
    for i in range(1, len(parts) - 2, 3):
        q = (parts[i] or parts[i + 1] or "").strip()
        a = parts[i + 2].strip()
        a = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", a)
        a = re.sub(r"[*_`]|^\s*[-|]\s*", "", a, flags=re.M)
        a = re.sub(r"\s+", " ", a).strip()
        if q and a:
            qa.append({"@type": "Question", "name": smart(q),
                       "acceptedAnswer": {"@type": "Answer", "text": smart(a)}})
    if len(qa) < 2:
        return None
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": qa}


def build_home(c):
    arts = c.articles
    feats = [a for a in arts if a["featured"]] or arts[:1]
    feature = feats[0]
    side = [a for a in arts if a is not feature][:4]
    latest = [a for a in arts if a is not feature and a not in side][:9]
    tiles = "".join(
        f'<a class="tile" href="/{t["slug"]}/" style="--t-color:{t["color"]};--t-tint:{t["tint"]}">{ti(t)}'
        f'<strong>{E(t["name"])}</strong><span class="tile-desc">{E(t["short"])}</span>'
        f'<span class="count">{c.counts[t["slug"]]} article{"s" if c.counts[t["slug"]] != 1 else ""} →</span></a>'
        for t in c.topics)
    tiles += ('<a class="tile tile-dark" href="/groups/">'
              '<span class="ti" style="--t-color:#16202e;--t-tint:#fff">' + icon("heartpulse") + '</span>'
              f'<strong>Find your local group</strong><span class="tile-desc">Free hormone &amp; wellness groups in {c.city_count} cities.</span>'
              '<span class="count">Browse cities →</span></a>')
    pills = "".join(f'<a href="/search/?q={q}">{E(l)}</a>' for q, l in (
        ("tadalafil", "Tadalafil"), ("tirzepatide", "Tirzepatide"), ("hot+flashes", "Hot flashes"),
        ("thyroid", "Thyroid labs"), ("calcium+score", "Calcium score"), ("rapamycin", "Rapamycin"), ("minoxidil", "Minoxidil")))
    ld = [{"@context": "https://schema.org", "@graph": [
        {"@type": "WebSite", "@id": SITE_URL + "/#website", "url": SITE_URL + "/", "name": SITE_NAME,
         "publisher": {"@id": SITE_URL + "/#org"},
         "potentialAction": {"@type": "SearchAction", "target": SITE_URL + "/search/?q={search_term_string}",
                             "query-input": "required name=search_term_string"}}, org_ld()]}]
    desc = ("Clear, source-backed hormone information: testosterone and TRT, menopause and HRT, ED, GLP-1s, peptides, "
            "thyroid, lab testing and longevity. No hype.")
    art = '<svg class="hero-art" viewBox="0 0 400 400" aria-hidden="true"><g fill="none" stroke="#1d6b67" stroke-width="1.4">' + \
        "".join(f'<circle cx="200" cy="200" r="{r}" opacity="{0.5 - i*0.06:.2f}"/>' for i, r in enumerate(range(40, 200, 26))) + \
        '</g><path d="M0 250 C 60 200, 110 200, 160 250 S 260 300, 310 250 S 380 200, 400 220" fill="none" stroke="#e0785f" stroke-width="3"/></svg>'
    body = f"""{head(c, SITE_NAME + ': Hormone Information, Explained', desc, '/', '/img/og-default.jpg', extra_ld=ld)}
{header(c)}
<main id="main">
<section class="hero"><div class="wrap">{art}
 <p class="eyebrow">Evidence-based hormone &amp; wellness education</p>
 <h1>Hormone health, explained <em>without the hype.</em></h1>
 <p class="lede">TRT, HRT, ED, GLP-1s, peptides, lab testing and longevity, broken down in plain English with the sources to back it up.</p>
 {answer_html("/")}
 <form class="searchbar" action="/search/" method="get" role="search"><label class="skip" for="hero-q">Search articles</label><input id="hero-q" name="q" type="search" placeholder="Search any topic, drug or question" autocomplete="off"><button type="submit">Search</button></form>
 <div class="hero-pills" aria-label="Popular searches">{pills}</div>
 {popular_html(c, "/")}
 <ul class="trust">
  <li>{UI["check"]}<span><b>Every article cites its sources</b>, linked so you can read them yourself.</span></li>
  <li>{UI["check"]}<span><b>Studies, not slogans.</b> We say when it's mice, a small trial or company data.</span></li>
  <li>{UI["check"]}<span><b>Education, not prescriptions.</b> Decisions belong with you and a licensed provider.</span></li>
 </ul>
</div></section>
<section class="section band"><div class="wrap">
 <div class="section-head"><h2>Featured</h2><a href="/articles/">All articles →</a></div>
 <div class="featured-wrap">{card(c, feature, "feature")}<div class="side-list">{''.join(card(c, a, "row") for a in side)}</div></div>
</div></section>
<section class="section"><div class="wrap">
 <div class="section-head"><h2>Explore by topic</h2><a href="/topics/">All topics →</a></div>
 <div class="tiles">{tiles}</div>
</div></section>
<section class="section"><div class="wrap">
 <div class="section-head"><h2>Latest articles</h2><a href="/articles/">See everything →</a></div>
 <div class="grid cols">{''.join(card(c, a) for a in latest)}</div>
</div></section>
{subscribe_section()}
<section class="section"><div class="wrap">{cta_box(c)}</div></section>
</main>
{footer(c)}"""
    write("/", body)


def cta_box(c, heading="Find your people, locally", page_link=False):
    page = (f'<a class="btn alt" href="{FB_PAGE}" rel="noopener" target="_blank">Follow us on Facebook</a>' if page_link else "")
    return f"""<div class="cta"><div><p class="eyebrow" style="color:#f3b49f">Free local communities</p><h2>{E(heading)}</h2>
 <p>Join a free local group to talk hormones, HRT, weight loss and wellness with people in your area. {c.city_count} cities across {c.state_count} states and counting.</p></div>
 <div class="cta-actions"><a class="btn" href="/groups/">Find your local group →</a>{page}</div></div>"""


# Paste the provider's embeddable sign-up form HTML here once the account exists.
# Until then subscribe_box() returns "" so the 5:30 AM publisher will not show a
# non-working form. Email-only is enough; turn on double opt-in in the dashboard.
SUBSCRIBE_EMBED = ""


def subscribe_box():
    """Weekly-roundup sign-up box. Used on the homepage, the end of every article,
    and the /tools/ pages. Stays empty until SUBSCRIBE_EMBED is filled."""
    if not SUBSCRIBE_EMBED.strip():
        return ""
    return f"""<div class="subscribe">
  <p class="eyebrow">Free weekly roundup</p>
  <h2>Get new articles and tools in your inbox</h2>
  <p>One email a week with links to that week's guides and any new tools. You can unsubscribe anytime.</p>
  <div class="subscribe-form">
  {SUBSCRIBE_EMBED}
  </div>
</div>"""


def subscribe_section(narrow=False):
    box = subscribe_box()
    if not box:
        return ""
    wrap = "wrap article-subscribe" if narrow else "wrap"
    return f'<section class="section"><div class="{wrap}">{box}</div></section>'


def build_topic(c, t):
    arts = [a for a in c.articles if a["topic"] == t["slug"]]
    extra = [a for a in c.articles if t["slug"] in a["also"] and a not in arts]
    items = arts + extra
    others = "".join(f'<a href="/{o["slug"]}/">{E(o["name"])}</a>' for o in c.topics if o is not t)
    if items:
        listing = f'<div class="grid cols">{"".join(card(c, a) for a in items)}</div>'
    else:
        listing = '<div class="empty"><p><b>New articles are on the way.</b></p><p>Search the site or browse the related topics below in the meantime.</p></div>'
    soon = ""
    if len(items) < 3:
        soon = '<p class="muted" style="margin-top:18px">More guides for this topic are coming soon.</p>'
    ld = [crumbs_ld([("Home", "/"), (t["name"], f"/{t['slug']}/")]),
          {"@context": "https://schema.org", "@type": "CollectionPage", "name": t["name"], "url": f"{SITE_URL}/{t['slug']}/",
           "description": t["intro"][:300], "isPartOf": {"@id": SITE_URL + "/#website"},
           "hasPart": [{"@type": "Article", "headline": a["title"], "url": SITE_URL + a["url"]} for a in items[:30]]}]
    desc = t["intro"].split(". ")[0][:150].rstrip(".") + ". " + t["short"]
    if len(desc) < 120:
        desc = t["intro"][:157].rsplit(" ", 1)[0] + "…"
    pil = c.pillars.get(t["slug"])
    if pil:
        return build_pillar(c, t, pil, items, others)
    body = f"""{head(c, t['name'] + ': Research, Guides & News', desc[:160], f"/{t['slug']}/", f"/img/og/{t['slug']}.jpg", extra_ld=ld)}
{header(c, t['slug'])}
<main id="main">
<section class="hub-head" style="--t-color:{t['color']};--t-tint:{t['tint']}"><div class="wrap">
 {crumbs_html([("Home", "/"), (t["name"], f"/{t['slug']}/")])}
 {ti(t)}
 <h1>{E(h1_text(f"/{t['slug']}/", t['name']))}</h1>
 <p>{E(t['intro'])}</p>
 {answer_html(f"/{t['slug']}/", t["intro"])}
 {popular_html(c, f"/{t['slug']}/")}
 {start_here_html(c, t['slug'])}
</div></section>
<section class="section"><div class="wrap">
 <div class="section-head"><h2>{len(items)} article{'s' if len(items) != 1 else ''}</h2></div>
 {listing}{soon}
</div></section>
<section class="section"><div class="wrap"><h2>Explore more topics</h2><div class="chips">{others}</div></div></section>
<section class="section"><div class="wrap">{cta_box(c)}</div></section>
</main>
{footer(c)}"""
    write(f"/{t['slug']}/", body)


def build_pillar(c, t, pil, items, others):
    """A topic hub with a long pillar guide on top (content/pillars/<topic>.md), article cards below."""
    body_html = unlink_missing(md(pil["body"]), c)
    tk = "".join(f"<li>{md(x)[3:-4]}</li>" for x in pil["takeaways"])
    srcs = "".join(f'<li><a href="{E(u)}" rel="noopener" target="_blank">{E(l)}</a></li>' for l, u in pil["sources"])
    path = f"/{t['slug']}/"
    ld = [{"@context": "https://schema.org", "@type": ["Article", "MedicalWebPage"], "audience": MED_AUDIENCE, "about": {"@type": "Thing", "name": t["name"]}, "headline": pil["title"][:110], "description": pil["description"],
           "image": [SITE_URL + f"/img/og/{t['slug']}.jpg"], "datePublished": pil["date"].isoformat(),
           "dateModified": pil["updated"].isoformat(), "author": author_ld(), "publisher": org_ld(),
           "mainEntityOfPage": {"@type": "WebPage", "@id": SITE_URL + path}, "articleSection": t["name"],
           "wordCount": pil["words"], "inLanguage": "en-US", "citation": [u for _, u in pil["sources"]]},
          crumbs_ld([("Home", "/"), (t["name"], path)])]
    fq = faq_ld(pil["body"])
    if fq:
        ld.append(fq)
    if items:
        ld.append({"@context": "https://schema.org", "@type": "CollectionPage", "name": t["name"], "url": SITE_URL + path,
                   "isPartOf": {"@id": SITE_URL + "/#website"},
                   "hasPart": [{"@type": "Article", "headline": a["title"], "url": SITE_URL + a["url"]} for a in items[:30]]})
    listing = (f'<section class="section"><div class="wrap"><div class="section-head"><h2>{len(items)} guide{"s" if len(items) != 1 else ""} in {E(t["name"])}</h2></div>'
               f'<div class="grid cols">{"".join(card(c, a) for a in items)}</div></div></section>') if items else ""
    body = f"""{head(c, pil['seo_title'], pil['description'], path, f"/img/og/{t['slug']}.jpg", og_type='article', extra_ld=ld)}
{header(c, t['slug'])}
<main id="main" style="--t-color:{t['color']}">
<article>
<header class="article-head"><div class="wrap">
 {crumbs_html([("Home", "/"), (t["name"], path)])}
 <a class="tag" href="{path}">{E(t['name'])}</a>
 <h1>{E(pil['title'])}</h1>
 <p class="dek">{E(pil['dek'])}</p>
 {byline_html(pil)}
 {start_here_html(c, t['slug'])}
</div></header>
<div class="article-body">
 <aside class="takeaways" aria-labelledby="kt"><h2 id="kt">Key takeaways</h2><ul>{tk}</ul></aside>
 {body_html}
 <section class="sources" aria-labelledby="src"><h2 id="src">Sources</h2><ol>{srcs}</ol></section>
 <div class="disclaimer" role="note"><strong>Educational only, not medical advice.</strong>This guide is for general education and isn't a substitute for advice from your own doctor or a licensed provider who knows your history. Don't start, stop or change any medication, hormone, peptide or supplement based on what you read here. <a href="/medical-disclaimer/">Full medical disclaimer</a>.</div>
</div>
</article>
{listing}
<section class="section"><div class="wrap"><h2>Explore more topics</h2><div class="chips">{others}</div></div></section>
<section class="section"><div class="wrap">{cta_box(c)}</div></section>
</main>
{footer(c)}"""
    write(path, body)


def build_topics_index(c):
    tiles = "".join(
        f'<a class="tile" href="/{t["slug"]}/" style="--t-color:{t["color"]};--t-tint:{t["tint"]}">{ti(t)}'
        f'<strong>{E(t["name"])}</strong><span class="tile-desc">{E(t["short"])}</span>'
        f'<span class="count">{c.counts[t["slug"]]} articles →</span></a>' for t in c.topics)
    body = f"""{head(c, 'Hormone Health Topics: TRT, HRT, GLP-1s, Peptides & More', 'Browse every topic we cover: testosterone, menopause and HRT, ED, GLP-1s, peptides, longevity, hair loss, thyroid, sleep, skin, supplements, labs and fitness.', '/topics/', '/img/og-default.jpg', extra_ld=[crumbs_ld([("Home", "/"), ("Topics", "/topics/")])])}
{header(c)}
<main id="main"><section class="section"><div class="wrap">
{crumbs_html([("Home", "/"), ("Topics", "/topics/")])}
<h1>{E(h1_text("/topics/", "All topics"))}</h1><p class="muted" style="max-width:60ch">If a wellness clinic offers it, we aim to cover it, with sources you can check.</p>
{answer_html("/topics/")}
<div class="tiles" style="margin-top:22px">{tiles}</div>{popular_html(c, "/topics/")}</div></section></main>
{footer(c)}"""
    write("/topics/", body)


def build_latest(c):
    body = f"""{head(c, 'Latest Articles', 'Every article from The Hormone Health Network, newest first: hormone, HRT, TRT, GLP-1, peptide and longevity research explained.', '/articles/', '/img/og-default.jpg', extra_ld=[crumbs_ld([("Home", "/"), ("Latest", "/articles/")])])}
{header(c)}
<main id="main"><section class="section"><div class="wrap">
{crumbs_html([("Home", "/"), ("Latest articles", "/articles/")])}
<h1>{E(h1_text("/articles/", "Latest articles"))}</h1><p class="muted">{len(c.articles)} articles, newest first.</p>
{answer_html("/articles/")}{popular_html(c, "/articles/", "Also useful")}
<div class="grid cols" style="margin-top:20px">{''.join(card(c, a) for a in c.articles)}</div></div></section></main>
{footer(c)}"""
    write("/articles/", body)


def related_for(c, a, n=3):
    same = [x for x in c.articles if x is not a and x["topic"] == a["topic"]]
    near = [x for x in c.articles if x is not a and x not in same and (a["topic"] in x["also"] or x["topic"] in a["also"] or set(a["also"]) & set(x["also"]))]
    rest = [x for x in c.articles if x is not a and x not in same and x not in near]
    return (same + near + rest)[:n]


REVIEWED_KINDS = {"Guide", "State guide"}


def byline_html(item, extra=""):
    pub = f'<span>Published <time datetime="{item["date"].isoformat()}">{fmt_date(item["date"])}</time></span>'
    if item.get("kind") in REVIEWED_KINDS:
        # Guides, pillars and state guides: one visible "Last reviewed" date (the later of reviewed: and updated:).
        rv = max(item["updated"], item.get("reviewed") or item["updated"])
        upd = (f'<span class="dot">•</span><span>Last reviewed <a href="/editorial-policy/#how-we-write-and-fact-check">'
               f'<time datetime="{rv.isoformat()}">{fmt_date(rv)}</time></a></span>')
    else:
        upd = (f'<span class="dot">•</span><span>Updated <time datetime="{item["updated"].isoformat()}">{fmt_date(item["updated"])}</time></span>'
               if item["updated"] > item["date"] else "")
    return (f'<div class="byline"><span>By <a href="/editorial-policy/" rel="author">{BYLINE}</a></span><span class="dot">•</span>{pub}{upd}'
            f'<span class="dot">•</span><span>{item["minutes"]} min read</span><span class="dot">•</span><span class="kind">{E(item["kind"])}</span>{extra}</div>')


def author_ld():
    return {"@type": "Organization", "name": BYLINE, "url": SITE_URL + "/editorial-policy/"}


def build_article(c, a):
    t = c.topic_map[a["topic"]]
    body_html = unlink_missing(md(a["body"]), c)
    tk = "".join(f"<li>{md(x)[3:-4]}</li>" for x in a["takeaways"])
    srcs = "".join(
        f'<li><a href="{E(u)}" rel="noopener" target="_blank">{E(l)}</a></li>' for l, u in a["sources"])
    rel = related_for(c, a)
    also = "".join(f'<a href="/{s}/">{E(c.topic_map[s]["name"])}</a>' for s in a["also"])
    w, h = c.hero_sizes[a["slug"]]
    url = SITE_URL + a["url"]
    ld = [{"@context": "https://schema.org", "@type": ["Article", "MedicalWebPage"], "audience": MED_AUDIENCE, "about": {"@type": "Thing", "name": t["name"]}, "headline": a["title"][:110], "description": a["description"],
           "image": [SITE_URL + f"/img/articles/{a['slug']}-og.jpg", SITE_URL + f"/img/articles/{a['slug']}.webp"],
           "datePublished": a["date"].isoformat(), "dateModified": a["updated"].isoformat(),
           "author": author_ld(),
           "publisher": org_ld(), "mainEntityOfPage": {"@type": "WebPage", "@id": url},
           "articleSection": t["name"], "wordCount": a["words"], "inLanguage": "en-US",
           "citation": [u for _, u in a["sources"]]},
          crumbs_ld([("Home", "/"), (t["name"], f"/{t['slug']}/"), (a["title"], a["url"])])]
    fq = faq_ld(a["body"])
    if fq:
        ld.append(fq)
    share_txt = E(a["title"])
    desc = a["description"]
    page = f"""{head(c, a['seo_title'], desc, a['url'], f"/img/articles/{a['slug']}-og.jpg", og_type='article', extra_ld=ld)}
{header(c, t['slug'])}
<main id="main" style="--t-color:{t['color']}">
<article>
<header class="article-head"><div class="wrap">
 {crumbs_html([("Home", "/"), (t["name"], f"/{t['slug']}/"), (a["title"], a["url"])])}
 <a class="tag" href="/{t['slug']}/">{E(t['name'])}</a>
 <h1>{E(a['title'])}</h1>
 <p class="dek">{E(a['dek'])}</p>
 {byline_html(a)}
</div></header>
<figure class="hero-fig"><img src="/img/articles/{a['slug']}.webp" alt="{E(a['hero_alt'])}" width="{w}" height="{h}" fetchpriority="high"></figure>
<div class="article-body">
 <aside class="takeaways" aria-labelledby="kt"><h2 id="kt">Key takeaways</h2><ul>{tk}</ul></aside>
 {body_html}
 <section class="sources" aria-labelledby="src"><h2 id="src">Sources</h2><ol>{srcs}</ol></section>
 <div class="disclaimer" role="note"><strong>Educational only, not medical advice.</strong>This article is for general education and isn't a substitute for advice from your own doctor or a licensed provider who knows your history. Don't start, stop or change any medication, hormone, peptide or supplement based on what you read here. <a href="/medical-disclaimer/">Full medical disclaimer</a>.</div>
</div>
<div class="article-foot">
 <div class="share"><span>Share:</span><a href="https://www.facebook.com/sharer/sharer.php?u={url}" rel="noopener" target="_blank">Facebook</a><a href="https://x.com/intent/post?url={url}&amp;text={share_txt}" rel="noopener" target="_blank">X</a><a href="mailto:?subject={share_txt}&amp;body={url}">Email</a><button type="button" data-copy>Copy link</button></div>
 {'<p class="muted" style="font-size:.9rem">Also filed under: </p><div class="chips">' + also + '</div>' if also else ''}
</div>
</article>
{subscribe_section(narrow=True)}
<section class="section"><div class="wrap">{cta_box(c, "Talk about this with people near you", page_link=True)}</div></section>
<section class="section"><div class="wrap"><div class="section-head"><h2>Keep reading</h2><a href="/{t['slug']}/">More in {E(t['name'])} →</a></div>
<div class="grid cols">{''.join(card(c, x) for x in rel)}</div></div></section>
</main>
{footer(c)}"""
    write(a["url"], page)


def build_groups(c):
    by_state = {}
    for g in c.groups:
        by_state.setdefault(g["state"], {}).setdefault(g["city"], []).append(g)
    order = sorted(by_state, key=lambda s: (s != "FL", STATE_NAMES[s]))
    chips = '<button type="button" data-state="all" aria-pressed="true">All states</button>' + "".join(
        f'<button type="button" data-state="{s}" aria-pressed="false">{STATE_NAMES[s]}</button>' for s in order)
    blocks = []
    for s in order:
        cities = by_state[s]
        cards = []
        for city in sorted(cities, key=lambda x: city_label(x)):
            gl = "".join(f'<li><a href="{E(g["url"])}" rel="noopener" target="_blank">{E(g["name"])}{UI["ext"]}</a></li>' for g in cities[city])
            search = (city_label(city) + " " + city + " " + STATE_NAMES[s] + " " + s + " " + " ".join(g["name"] for g in cities[city])).lower()
            cards.append(f'<div class="city" data-search="{E(re.sub(r"[^a-z0-9 ]", " ", search))}"><h3>{E(city_label(city))}, {s}</h3><ul>{gl}</ul></div>')
        guide = next((g for g in c.states if g["state"] == s), None)
        glink = (f'<p class="state-guide"><a href="{guide["url"]}">{E(guide["state_name"])} hormone therapy guide: cost, telehealth rules and who can prescribe →</a></p>'
                 if guide else "")
        blocks.append(f'<section class="state-block" data-state="{s}"><h2>{STATE_NAMES[s]} <small>{len(cities)} cit{"ies" if len(cities) != 1 else "y"}</small></h2>{glink}<div class="cities">{"".join(cards)}</div></section>')
    desc = (f"Find a free local hormone, HRT, weight loss and wellness group near you. {c.city_count} cities across "
            f"{c.state_count} states, from Florida to Washington.")
    body = f"""{head(c, 'Local Hormone Health Groups: Free HRT Groups by City', desc, '/groups/', '/img/og/groups.jpg', extra_ld=[crumbs_ld([("Home", "/"), ("Find your local group", "/groups/")])])}
{header(c)}
<main id="main"><section class="section"><div class="wrap">
{crumbs_html([("Home", "/"), ("Find your local group", "/groups/")])}
<p class="eyebrow">Free local communities</p>
<h1>{E(h1_text("/groups/", "Find your local group"))}</h1>
{answer_html("/groups/")}
<p style="max-width:62ch;color:var(--ink-2)">Our free Facebook groups are where people swap questions, share experiences and keep up with new research on hormones, HRT, TRT, weight loss and wellness. Pick your city below. Most cities have two groups: <b>Hormones - Weight Loss - Wellness</b> for everyone, and <b>HRT</b> for hormone therapy talk.</p>
<div class="groups-tools">
 <div class="searchbar"><label class="skip" for="group-filter">Filter by city or state</label><input id="group-filter" type="search" placeholder="Type your city or state…" autocomplete="off"><span id="group-count" class="muted" style="padding:0 12px;font-size:.85rem;white-space:nowrap"></span></div>
 <div class="state-chips" role="group" aria-label="Filter by state">{chips}</div>
</div>
{''.join(blocks)}
<div class="empty no-results"><p><b>No group in that city yet.</b></p><p>New cities are added regularly. Try a nearby city or state.</p></div>
<p class="muted" style="font-size:.85rem;margin-top:24px">Groups are hosted on Facebook and open in a new tab. Group discussions are peer conversation, not medical advice.</p>
{popular_html(c, "/groups/", "Read before you join")}
</div></section></main>
{footer(c)}"""
    write("/groups/", body)


def state_groups_html(c, s):
    by_city = {}
    for g in c.groups:
        if g["state"] == s["state"]:
            by_city.setdefault(city_label(g["city"]), []).append(g)
    if not by_city:
        return (f'<p>We don\'t have a local group in {E(s["state_name"])} yet. '
                f'<a href="/groups/">See every city we cover</a>.</p>')
    cards = []
    for city in sorted(by_city):
        gl = "".join(f'<li><a href="{E(g["url"])}" rel="noopener" target="_blank">{E(g["name"])}{UI["ext"]}</a></li>' for g in by_city[city])
        cards.append(f'<div class="city"><h3>{E(city)}</h3><ul>{gl}</ul></div>')
    n = sum(len(v) for v in by_city.values())
    return (f'<p>{n} free groups in {len(by_city)} {E(s["state_name"])} cities. They\'re peer conversation, not medical advice, '
            f'and they open on Facebook in a new tab.</p><div class="cities state-cities">{"".join(cards)}</div>')


def build_state(c, s):
    """State hormone therapy guide (content/states/<state>.md) at /<state-slug>/hormone-therapy/."""
    body_html = md(s["body"])
    body_html = re.sub(r"<p>\[\[LOCAL_GROUPS\]\]</p>", lambda m: state_groups_html(c, s), body_html)
    body_html = unlink_missing(body_html, c)
    tk = "".join(f"<li>{md(x)[3:-4]}</li>" for x in s["takeaways"])
    srcs = "".join(f'<li><a href="{E(u)}" rel="noopener" target="_blank">{E(l)}</a></li>' for l, u in s["sources"])
    path = s["url"]
    crumbs = [("Home", "/"), ("Local groups", "/groups/"), (f'{s["state_name"]} hormone therapy', path)]
    og = f"/img/og/state-{s['slug']}.jpg"
    ld = [{"@context": "https://schema.org", "@type": "MedicalWebPage", "name": s["title"][:110], "headline": s["title"][:110],
           "description": s["description"], "url": SITE_URL + path, "image": [SITE_URL + og],
           "datePublished": s["date"].isoformat(), "dateModified": s["updated"].isoformat(),
           "author": author_ld(), "publisher": org_ld(), "inLanguage": "en-US",
           "audience": {"@type": "PeopleAudience", "audienceType": "Patient"},
           "about": [{"@type": "MedicalTherapy", "name": "Hormone replacement therapy"},
                     {"@type": "MedicalTherapy", "name": "Testosterone replacement therapy"}],
           "spatialCoverage": {"@type": "State", "name": s["state_name"], "containedInPlace": {"@type": "Country", "name": "United States"}},
           "citation": [u for _, u in s["sources"]]},
          crumbs_ld(crumbs)]
    fq = faq_ld(s["body"])
    if fq:
        ld.append(fq)
    page = f"""{head(c, s['seo_title'], s['description'], path, og, og_type='article', extra_ld=ld)}
{header(c)}
<main id="main" style="--t-color:#1d6b67">
<article>
<header class="article-head"><div class="wrap">
 {crumbs_html(crumbs)}
 <a class="tag" href="/groups/">{E(s['state_name'])} state guide</a>
 <h1>{E(s['title'])}</h1>
 <p class="dek">{E(s['dek'])}</p>
 {byline_html(s)}
</div></header>
<div class="article-body">
 <aside class="takeaways" aria-labelledby="kt"><h2 id="kt">Key takeaways</h2><ul>{tk}</ul></aside>
 {body_html}
 <section class="sources" aria-labelledby="src"><h2 id="src">Sources</h2><ol>{srcs}</ol></section>
 <div class="disclaimer" role="note"><strong>Educational only, not legal or medical advice.</strong>This guide summarizes public laws, rules and published prices as of the date shown. Laws and prices change, and nothing here replaces advice from a licensed provider or an attorney. <a href="/medical-disclaimer/">Full medical disclaimer</a>.</div>
</div>
</article>
<section class="section"><div class="wrap">{cta_box(c, f"Find your people in {s['state_name']}")}</div></section>
</main>
{footer(c)}"""
    write(path, page)


def build_search(c):
    chips = "".join(f'<a href="/{t["slug"]}/">{E(t["name"])}</a>' for t in c.topics)
    body = f"""{head(c, 'Search', 'Search every article on The Hormone Health Network.', '/search/', '/img/og-default.jpg', noindex=True)}
{header(c)}
<main id="main"><section class="section"><div class="wrap" style="max-width:820px">
<h1>Search</h1>
<form id="search-form" class="searchbar" role="search" action="/search/" method="get"><label class="skip" for="q">Search articles</label><input id="q" name="q" type="search" placeholder="Try “tadalafil”, “hot flashes”, “thyroid labs”" autocomplete="off"><button type="submit">Search</button></form>
<p id="search-status" class="muted" role="status" aria-live="polite" style="margin-top:14px"></p>
<ul id="search-results" class="search-results"></ul>
<noscript><p>Search needs JavaScript. You can browse by topic instead.</p></noscript>
<h2 style="margin-top:36px;font-size:1.2rem">Browse topics</h2><div class="chips">{chips}</div>
</div></section></main>
{footer(c)}"""
    write("/search/", body)


def build_pages(c):
    for p in c.pages:
        path = f"/{p['slug']}/"
        bodyhtml = unlink_missing(md(p["body"]), c)
        page = f"""{head(c, p.get('seo_title') or p['title'], p['description'], path, '/img/og-default.jpg', extra_ld=[crumbs_ld([("Home", "/"), (p["title"], path)])])}
{header(c)}
<main id="main"><div class="prose">
{crumbs_html([("Home", "/"), (p["title"], path)])}
<h1>{E(h1_text(path, p['title']))}</h1>
{bodyhtml}
</div>
<section class="section"><div class="wrap">{cta_box(c)}</div></section></main>
{footer(c)}"""
        write(path, page)


def build_redirects(c):
    """Stub pages for consolidated articles (`redirect_to:` front matter). Static hosting has no server redirects, so the
    old URL stays a real 200 page with an instant meta refresh, a canonical to the new page, and a plain link.
    Not in the sitemap, listings, search index or feed."""
    for old, new in REDIRECTS:
        dest = new if new.startswith("http") else SITE_URL + new
        page = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<title>This page moved | Hormone Health Network</title>
<meta name="robots" content="noindex, follow">
<link rel="canonical" href="{E(dest)}">
<meta http-equiv="refresh" content="0; url={E(new)}">
<meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="stylesheet" href="/assets/site.css?v={c.css_v}">
</head><body><main id="main"><div class="prose" style="padding-top:60px;text-align:center">
<h1>This guide moved</h1>
<p>We merged it into a single, fuller guide. <a href="{E(new)}">Continue to the updated guide →</a></p>
</div></main></body></html>
"""
        write(old, page)


def build_404(c):
    page = f"""{head(c, 'Page not found', 'That page could not be found.', '/404.html', '/img/og-default.jpg', noindex=True)}
{header(c)}
<main id="main"><div class="prose" style="text-align:center;padding-top:60px">
<p class="eyebrow">404</p><h1>We couldn't find that page.</h1><p>It may have moved. Try a search or start from the home page.</p>
<form class="searchbar" action="/search/" method="get" role="search" style="margin:20px auto;max-width:480px"><label class="skip" for="nf-q">Search</label><input id="nf-q" name="q" type="search" placeholder="Search articles"><button type="submit">Search</button></form>
<p><a class="btn" href="/">Go to the home page</a></p></div></main>
{footer(c)}"""
    with open(os.path.join(OUT, "404.html"), "w", encoding="utf-8") as f:
        f.write(page)


def build_meta_files(c):
    urls = [("/", c.today), ("/topics/", c.today), ("/articles/", c.today), ("/groups/", c.today)]
    urls += [(f"/{t['slug']}/", c.pillars[t["slug"]]["updated"] if t["slug"] in c.pillars else c.today) for t in c.topics]
    urls += [(a["url"], a["updated"]) for a in c.articles]
    urls += [(f"/{p['slug']}/", c.today) for p in c.pages]
    urls += [(p, c.today) for p in getattr(c, "tool_pages", [])]
    urls += [(s["url"], s["updated"]) for s in c.states]
    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u, d in urls:
        sm.append(f"<url><loc>{SITE_URL}{u}</loc><lastmod>{d.isoformat()}</lastmod></url>")
    sm.append("</urlset>")
    open(os.path.join(OUT, "sitemap.xml"), "w").write("\n".join(sm) + "\n")
    open(os.path.join(OUT, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\nDisallow: /search/\n\nSitemap: {SITE_URL}/sitemap.xml\n")
    open(os.path.join(OUT, "CNAME"), "w").write(DOMAIN + "\n")
    open(os.path.join(OUT, ".nojekyll"), "w").write("")
    # search index
    idx = []
    for a in c.articles:
        t = c.topic_map[a["topic"]]
        plain = re.sub(r"[#*_>\[\]()`]|https?://\S+", " ", a["body"])
        kw = " ".join([a["keywords"] if isinstance(a["keywords"], str) else "", " ".join(c.topic_map[s]["name"] for s in a["also"]),
                       " ".join(a["takeaways"]), plain])
        kw = re.sub(r"\s+", " ", kw)[:2500]
        idx.append({"t": a["title"], "d": a["dek"], "u": a["url"], "c": t["name"], "col": t["color"], "k": kw,
                    "p": a["date"].isoformat()})
    for tslug, pil in c.pillars.items():
        t = c.topic_map[tslug]
        idx.append({"t": pil["title"], "d": pil["dek"], "u": pil["url"], "c": t["name"], "col": t["color"],
                    "k": re.sub(r"\s+", " ", " ".join(pil["takeaways"]) + " " + pil["keywords"] + " " + re.sub(r"[#*_>\[\]()`|]|https?://\S+", " ", pil["body"]))[:2500],
                    "p": pil["date"].isoformat()})
    for s in c.states:
        idx.append({"t": s["title"], "d": s["dek"], "u": s["url"], "c": s["state_name"] + " guide", "col": "#1d6b67",
                    "k": re.sub(r"\s+", " ", " ".join(s["takeaways"]) + " " + s["keywords"] + " " + re.sub(r"[#*_>\[\]()`|{}]|https?://\S+", " ", s["body"]))[:2500],
                    "p": s["date"].isoformat()})
    for u, t_, d_ in getattr(c, "tool_search", []):
        idx.append({"t": t_, "d": d_, "u": u, "c": "Tools", "col": "#1d6b67", "k": d_, "p": c.today.isoformat()})
    with open(os.path.join(OUT, "search-index.json"), "w", encoding="utf-8") as f:
        json.dump(idx, f, ensure_ascii=False, separators=(",", ":"))
    # RSS: newest 20 articles and tools, with hero images for email digests
    et = ZoneInfo("America/New_York")
    nine = dt.time(9, 0)

    def rss_item(title, url, day, category, dek, image_path):
        pub = format_datetime(dt.datetime.combine(day, nine, tzinfo=et))
        img = SITE_URL + image_path
        local = os.path.join(OUT, image_path.lstrip("/"))
        length = os.path.getsize(local) if os.path.isfile(local) else 0
        mime = "image/jpeg" if image_path.lower().endswith((".jpg", ".jpeg")) else "image/webp"
        return (f"<item><title>{E(title)}</title><link>{SITE_URL}{url}</link>"
                f'<guid isPermaLink="true">{SITE_URL}{url}</guid>'
                f"<pubDate>{pub}</pubDate><category>{E(category)}</category>"
                f"<description>{E(dek)}</description>"
                f'<enclosure url="{E(img)}" type="{mime}" length="{length}"/>'
                f'<media:content url="{E(img)}" medium="image" type="{mime}"/></item>')

    entries = []
    for a in c.articles:
        entries.append((a["date"], rss_item(
            a["title"], a["url"], a["date"], c.topic_map[a["topic"]]["name"], a["dek"],
            f"/img/articles/{a['slug']}-og.jpg")))
    import build_tools
    for t_ in getattr(build_tools, "TOOL_FEED", []):
        if t_["date"] <= c.today:
            entries.append((t_["date"], rss_item(
                t_["title"], t_["url"], t_["date"], t_["category"], t_["dek"], t_["image"])))
    entries.sort(key=lambda x: x[0], reverse=True)
    items = [xml for _, xml in entries[:20]]
    built = format_datetime(dt.datetime.now(et))
    rss = (f'<?xml version="1.0" encoding="UTF-8"?>'
           f'<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom" xmlns:media="http://search.yahoo.com/mrss/">'
           f"<channel><title>{SITE_NAME}</title><link>{SITE_URL}/</link>"
           f'<atom:link href="{SITE_URL}/feed.xml" rel="self" type="application/rss+xml"/>'
           f"<description>Source-backed education on hormones, HRT, TRT, ED, GLP-1s, peptides and longevity.</description>"
           f"<language>en-us</language><lastBuildDate>{built}</lastBuildDate>"
           f"{''.join(items)}</channel></rss>")
    open(os.path.join(OUT, "feed.xml"), "w", encoding="utf-8").write(rss)


# ---------------------------------------------------------------- images
def newer(src, dst):
    return not os.path.exists(dst) or os.path.getmtime(src) > os.path.getmtime(dst)


def build_images(c):
    img = os.path.join(OUT, "img")
    adir = os.path.join(img, "articles")
    ogdir = os.path.join(img, "og")
    gen = GEN
    for d in (adir, ogdir, gen):
        os.makedirs(d, exist_ok=True)
    graphics.make_logo_assets(img)
    ink = (22, 32, 46)
    graphics.social_card(os.path.join(img, "og-default.jpg"), "Hormone health, explained without the hype",
                         "Evidence-based education", (29, 107, 103), ink, seed=3,
                         subtitle="TRT · HRT · ED · GLP-1s · Peptides · Longevity")
    graphics.social_card(os.path.join(ogdir, "groups.jpg"), "Find your local hormone & HRT group", "Free local communities",
                         (179, 74, 52), ink, seed=9, subtitle=f"{c.city_count} cities across {c.state_count} states")
    for i, t in enumerate(c.topics):
        graphics.social_card(os.path.join(ogdir, f"{t['slug']}.jpg"), t["name"], "Topic hub", graphics.hex2rgb(t["color"]),
                             graphics.mix(graphics.hex2rgb(t["color"]), ink, 0.6), seed=i + 11, subtitle=t["short"])
    for i, s in enumerate(c.states):
        graphics.social_card(os.path.join(ogdir, f"state-{s['slug']}.jpg"), s["title"], f"{s['state_name']} state guide",
                             (29, 107, 103), graphics.mix((29, 107, 103), ink, 0.6), seed=i + 41,
                             subtitle="Cost · Telehealth rules · Who can prescribe")
    c.hero_sizes = {}
    for a in c.articles:
        t = c.topic_map[a["topic"]]
        if a["hero"] == "auto":
            src = os.path.join(gen, a["slug"] + ".jpg")
            fm_src = os.path.join(CONTENT, "articles", a["file"])
            if newer(fm_src, src):
                graphics.fallback_hero(src, a["title"], t["name"], t["color"], t["tint"],
                                       int(hashlib.md5(a["slug"].encode()).hexdigest()[:6], 16))
        else:
            src = os.path.join(WORKSPACE, a["hero"])
            if not os.path.exists(src):
                raise FileNotFoundError(f"{a['file']}: hero not found {src}")
        hero = os.path.join(adir, a["slug"] + ".webp")
        if newer(src, hero):
            graphics.web_hero(src, hero)
        from PIL import Image
        with Image.open(hero) as im:
            c.hero_sizes[a["slug"]] = im.size
        cardp = os.path.join(adir, a["slug"] + "-card.webp")
        if newer(src, cardp):
            graphics.contain_on_backdrop(src, (800, 450), cardp, "WEBP", 78)
        ogp = os.path.join(adir, a["slug"] + "-og.jpg")
        if newer(src, ogp):
            graphics.contain_on_backdrop(src, (1200, 630), ogp, "JPEG", 82)
    # prune images for articles not in this build
    keep = {a["slug"] for a in c.articles}
    for fn in os.listdir(adir):
        base = re.sub(r"(-card\.webp|-og\.jpg|\.webp)$", "", fn)
        if base not in keep:
            os.remove(os.path.join(adir, fn))


def seo_lint(c):
    """Print title / meta-description length problems. Warnings only; the 5:30 routine should fix, not ignore."""
    long_t = [(p, len(t), t) for p, t, d in c.seo_rows if len(t) > 60]
    bad_d = [(p, len(d)) for p, t, d in c.seo_rows if not (110 <= len(d) <= 155)]
    lens = sorted(len(t) for p, t, d in c.seo_rows)
    print(f"SEO lint: {len(lens)} indexable pages; <title> median {lens[len(lens)//2]}, max {lens[-1]}; "
          f"{len(long_t)} titles over 60 chars; {len(bad_d)} descriptions outside 110-155 chars")
    for p, n, t in long_t[:40]:
        print(f"  TITLE {n}: {p}  {t}")
    for p, n in bad_d[:40]:
        print(f"  DESC {n}: {p}")


# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--all", action="store_true", help="include future-dated articles")
    ap.add_argument("--date", help="treat this YYYY-MM-DD as today (for previews)")
    ap.add_argument("--drafts", action="store_true", help="also build draft: true articles/pillars (preview only; use with --out)")
    ap.add_argument("--out", help="build into this folder instead of docs/ (previews; copy docs/ there first so images are cached)")
    args = ap.parse_args()
    global OUT, GEN
    if args.drafts and not args.out:
        sys.exit("--drafts needs --out <scratch folder> so drafts can never land in docs/")
    if args.out:
        OUT = os.path.abspath(args.out)
        GEN = os.path.join(OUT, "_gen")
    load_seo_overrides()
    START_HERE.clear()
    START_HERE.update(load_start_here())
    c = Ctx()
    c.seo_rows = []
    c.today = dt.date.fromisoformat(args.date) if args.date else dt.datetime.now(ZoneInfo("America/New_York")).date()
    all_topics, c.topic_map = load_topics()
    c.articles = load_articles(c.topic_map, args.all, c.today, drafts=args.drafts)
    c.pillars = load_pillars(c.topic_map, c.today, args.all, drafts=args.drafts)
    # A topic flagged "hidden_until_content" only exists once it has an article or a published pillar.
    live = {a["topic"] for a in c.articles} | {s for a in c.articles for s in a["also"]} | set(c.pillars)
    c.topics = [t for t in all_topics if not t.get("hidden_until_content") or t["slug"] in live]
    c.pages = load_pages()
    c.groups = load_groups()
    c.states = load_states(c.today, args.all, drafts=args.drafts)
    c.city_count = len({g["city"] for g in c.groups})
    c.state_count = len({g["state"] for g in c.groups})
    c.counts = {t["slug"]: sum(1 for a in c.articles if a["topic"] == t["slug"] or t["slug"] in a["also"]) for t in c.topics}

    os.makedirs(OUT, exist_ok=True)
    for fn in os.listdir(OUT):  # clean everything except the image cache
        if fn == "img":
            continue
        p = os.path.join(OUT, fn)
        shutil.rmtree(p) if os.path.isdir(p) else os.remove(p)
    shutil.copytree(ASSETS, os.path.join(OUT, "assets"), ignore=shutil.ignore_patterns("img"))
    c.css_v = hashlib.md5(open(os.path.join(ASSETS, "site.css"), "rb").read()).hexdigest()[:8]
    c.js_v = hashlib.md5(open(os.path.join(ASSETS, "site.js"), "rb").read()).hexdigest()[:8]

    build_images(c)
    build_home(c)
    for t in c.topics:
        build_topic(c, t)
    build_topics_index(c)
    build_latest(c)
    for a in c.articles:
        build_article(c, a)
    build_groups(c)
    for s in c.states:
        build_state(c, s)
    build_search(c)
    build_pages(c)
    import build_tools  # interactive tools: tools/build_tools.py + tools/tools_data/ + assets/tools*.{css,js}
    c.tool_pages, _ = build_tools.build_tools(c, sys.modules[__name__], OUT, ASSETS)
    c.tool_search = build_tools.TOOL_SEARCH
    build_redirects(c)
    build_404(c)
    build_meta_files(c)
    seo_lint(c)

    print(f"Built {len(c.articles)} articles, {len(c.topics)} topics, {len(c.pages)} pages, {len(c.states)} state guides, "
          f"{len(c.groups)} groups in {c.city_count} cities -> {OUT}")
    for t in c.topics:
        prim = sum(1 for a in c.articles if a["topic"] == t["slug"])
        print(f"  {t['name']}: {prim} primary, {c.counts[t['slug']]} incl. cross-listed")


if __name__ == "__main__":
    main()
