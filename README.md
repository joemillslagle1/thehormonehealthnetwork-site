# The Hormone Health Network: static site

Source for **thehormonehealthnetwork.com**. It's plain static HTML, CSS and JS built by a small Python generator. There's no framework and no database.

## Regenerate the site

```bash
python3 tools/build.py
```

That rebuilds everything in `docs/`, which is the publish root (GitHub Pages serves `/docs` from `main`). It writes pages, images, `sitemap.xml`, `robots.txt`, `feed.xml`, `search-index.json`, `CNAME` and `.nojekyll`.

Options:

| Flag | What it does |
|---|---|
| *(none)* | Builds articles dated **today or earlier** (America/New_York). Scheduled posts stay hidden, and links to them show as plain text until they go live. |
| `--all` | Includes future-dated (scheduled) articles. Use it for previewing only. |
| `--date YYYY-MM-DD` | Builds as if it were that date. For example, `--date 2026-12-11` publishes the whole current batch. |

Requirements: Python 3 with `markdown` and `Pillow` (both already on the box). The fonts used for graphics are in `tools/fonts/`.

## Folder layout

```
content/
  topics.json          13 topic hubs (slug, name, color, icon, intro)
  articles/*.md        one Markdown file per article (front matter + body)
  pages/*.md           about, medical-disclaimer, privacy, contact
assets/                site.css, site.js, fonts (woff2), generated hero graphics
tools/
  build.py             the generator
  graphics.py          logo, social cards, hero framing (Pillow, no AI)
  check_links.py       link checker
  serve_and_shoot.py   local server + Playwright screenshots
  fetchtext.py         helper: save a web page as plain text (for sourcing)
docs/                  BUILD OUTPUT, the publish root. Don't hand-edit.
preview/               screenshots
notes/                 sourcing notes, fetched source text, hero mapping
```

## Adding articles (weekly batches)

1. Create `content/articles/YYYY-MM-DD-short-name.md`:

```markdown
---
title: Headline in Title Case
seo_title: Optional longer title for Google (defaults to title)
slug: url-slug
date: 2026-12-14
topic: testosterone-trt            # primary hub slug from topics.json
also: labs-testing, ed-sexual-health   # optional cross-listed hubs
kind: News                         # News | Explainer | Guide
featured: true                     # optional, puts it in the home Featured block
hero: fb_preview/batch_x/2026-12-14_post.png   # path relative to the parent of this repo, or "auto"
hero_alt: Describe the graphic for screen readers
dek: One or two sentence summary (also used as the meta description)
keywords: words that help on-site search
takeaways:
- Key takeaway one
- Key takeaway two
sources:
- Author et al., Journal Year: Title | https://pubmed.ncbi.nlm.nih.gov/12345678/
---
Body in Markdown. Use ## for section headings. Link to other articles with
[text](/topic-slug/article-slug/).
```

2. `hero: auto` builds a branded title graphic in code. Otherwise the post graphic gets framed into a 16:9 hero, a card thumbnail and a 1200x630 social image.
3. Run the build, then the link checker. Commit and push `docs/` when you're ready.

Content rules: every claim needs a source in `sources:`. Don't invent studies, numbers or quotes. Stay politically neutral. Use the voice from the Facebook posts: casual, direct, upbeat.

## Check links and take screenshots

```bash
python3 tools/check_links.py              # content cross-links + every internal href/src + search index
python3 tools/check_links.py --external   # also curls every source URL (403s from bot-blocking sites are warnings)
python3 tools/serve_and_shoot.py          # serves docs/ on :8765, writes preview/*.png
python3 tools/serve_and_shoot.py --topic /hair-loss/ --article /ed-sexual-health/ed-treatment-options/
```

Local preview only: `cd docs && python3 -m http.server 8000`, then open http://localhost:8000.

## Local groups page

`/groups/` is built from `../fb_covers/group_urls.md` (the parent directory of this repo). Groups are grouped by state and city using the `CITY_STATE` map in `tools/build.py`. Add a city there if a new one shows up.

`GROUP_URL_OVERRIDES` in `build.py` fixes bad URLs in that file. Right now it overrides **Seattle HRT**, because the source file has `3027412373218989` and the override uses `30274123732189899`. **Confirm which one is right** before publishing.

## Weekly batch -> articles pipeline

See **AUTOMATION.md** (scaffold, write, verify, link captions, release, daily publish via cloud agent bundle).

## Publishing

GitHub repo `joemillslagle1/thehormonehealthnetwork-site`. Pages serves `docs/` from `main`, and Rio handles DNS. `docs/CNAME` contains `thehormonehealthnetwork.com`. `docs/.nojekyll` is present so Pages publishes the files as built.

## Licenses

Fraunces and Inter are under the SIL Open Font License 1.1. They're subset and self-hosted in `assets/fonts/` (web) and `tools/fonts/` (graphics). All site graphics are made in code with Pillow or come from the existing post graphics.
