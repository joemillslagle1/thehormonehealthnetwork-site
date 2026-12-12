#!/usr/bin/env python3
"""Link checker for The Hormone Health Network site.

  python3 tools/check_links.py              # content cross-links + built site internal links
  python3 tools/check_links.py --external   # also checks every Sources URL (slow, needs network)

Checks:
  1. Every internal Markdown link in content/articles/*.md points at a real article
     (any date, so scheduled posts count), topic hub, or page.
  2. Every href/src in docs/**/*.html that starts with "/" resolves to a file in docs/.
  3. Every URL in docs/search-index.json resolves.
  4. (--external) Every source URL answers with HTTP < 400 (403/429 from bot-blocking
     sites are reported as warnings, not failures).
"""
import json, re, subprocess, sys
from pathlib import Path
from urllib.parse import urlparse, unquote

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "docs"
if "--site" in sys.argv:  # check a preview build, e.g. python3 tools/build.py --drafts --out /tmp/p && check_links.py --site /tmp/p
    SITE = Path(sys.argv[sys.argv.index("--site") + 1]).resolve()
CONTENT = ROOT / "content"
errors, warnings = [], []

def front(path):
    t = path.read_text()
    m = re.match(r"---\n(.*?)\n---\n", t, re.S)
    meta = {}
    for line in (m.group(1).splitlines() if m else []):
        if re.match(r"^[a-z_]+:", line):
            k, v = line.split(":", 1); meta[k.strip()] = v.strip()
    return meta, t

# 1. content cross-links
topics = {t["slug"] for t in json.loads((CONTENT / "topics.json").read_text())}
valid = {"/", "/articles/", "/topics/", "/groups/", "/search/", "/tools/", "/tools/trt-options/", "/tools/lab-ranges/"}
valid |= {f"/{t}/" for t in topics}
valid |= {f"/{p.stem}/" for p in (CONTENT / "pages").glob("*.md")}
states = [p for p in (CONTENT / "states").glob("*.md") if not p.name.startswith("_")] if (CONTENT / "states").is_dir() else []
arts = list((CONTENT / "articles").glob("*.md")) + list((CONTENT / "pillars").glob("*.md")) + states
for p in arts:
    meta, _ = front(p)
    if p.parent.name == "states":
        valid.add(f"/{meta['slug']}/hormone-therapy/")  # state guide (tools/build.py load_states)
        continue
    if p.parent.name == "pillars":
        continue  # a pillar lives at its topic hub URL, already valid
    valid.add(f"/{meta['topic']}/{meta['slug']}/")
sources = set()
for p in arts:
    meta, t = front(p)
    for link in re.findall(r"\]\((/[^)\s]*)\)", t):
        if link.split("#")[0] not in valid:
            errors.append(f"content {p.name}: broken internal link {link}")
    for u in re.findall(r"\|\s*(https?://\S+)\s*$", t, re.M):
        sources.add(u)

# 2. built site
def resolve(url):
    path = unquote(urlparse(url).path)
    f = SITE / path.lstrip("/")
    if path.endswith("/"): f = f / "index.html"
    return f.exists() or (f.with_suffix(".html")).exists()

pages = list(SITE.rglob("*.html"))
checked = 0
for p in pages:
    html = p.read_text(errors="ignore")
    for attr, url in re.findall(r'(href|src|srcset)="([^"]+)"', html):
        for u in ([x.strip().split(" ")[0] for x in url.split(",")] if attr == "srcset" else [url]):
            if u.startswith("/") and not u.startswith("//"):
                checked += 1
                if not resolve(u):
                    errors.append(f"site {p.relative_to(SITE)}: missing {u}")

# 3. search index
idx = json.loads((SITE / "search-index.json").read_text())
for item in idx:
    if not resolve(item["u"]):
        errors.append(f"search-index: missing {item["u"]}")

print(f"Content: {len(arts)} articles, internal links checked against {len(valid)} valid URLs")
print(f"Site: {len(pages)} HTML files, {checked} internal href/src checked; search index {len(idx)} entries")

# 4. external
if "--external" in sys.argv:
    print(f"Checking {len(sources)} external source URLs...")
    for u in sorted(sources):
        r = subprocess.run(["curl", "-s", "-o", "/dev/null", "-w", "%{http_code}", "-L", "--max-time", "25",
                            "-A", "Mozilla/5.0 (X11; Linux x86_64) Chrome/120", u], capture_output=True, text=True)
        code = r.stdout.strip()
        if code in ("403", "429", "000") or (code.isdigit() and int(code) in (401, 405)):
            warnings.append(f"{code} (likely bot-blocking/timeout, verify in a browser) {u}")
        elif not code.isdigit() or int(code) >= 400:
            errors.append(f"external {code}: {u}")

for w in warnings: print("WARN ", w)
for e in errors: print("ERROR", e)
print("OK, no broken links" if not errors else f"{len(errors)} broken link(s)")
sys.exit(1 if errors else 0)
