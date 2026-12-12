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
  topics.json          topic hubs (slug, name, color, icon, intro). "hidden_until_content": true hides a topic until it has an article or pillar
  pillars/<topic>.md   long guide rendered on a topic hub page above the article cards (e.g. content/pillars/hormones.md for /hormones/)
  img/                 images used inside article bodies: ![alt](name.png "Caption") becomes /img/guides/name.webp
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
seo_title: Short <title> for Google, 60 characters or fewer, main keyword first (defaults to title; the build appends " | Hormone Health Network" only if it still fits)
description: Meta description, about 150 characters (110-155). Required; the build prints a warning when it is missing or off length
slug: url-slug
date: 2026-12-14
topic: testosterone-trt            # primary hub slug from topics.json
also: labs-testing, ed-sexual-health   # optional cross-listed hubs
kind: News                         # News | Explainer | Guide
featured: true                     # optional, puts it in the home Featured block
hero: fb_preview/batch_x/2026-12-14_post.png   # path relative to the parent of this repo, or "auto"
hero_alt: Describe the graphic for screen readers
dek: One or two sentence summary shown under the headline (the meta description is the separate description field)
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

## Bylines, dates and SEO lint

Every article and pillar shows the brand byline "Hormone Health Network Editorial Team" (links to /editorial-policy/), the Published date and, when `updated:` is set, an Updated date. Article schema uses the same Organization author. Don't put a personal name in a byline. Set `updated: YYYY-MM-DD` only for meaningful changes.

`python3 tools/build.py` ends with an "SEO lint" block: pages whose `<title>` is over 60 characters or whose meta description is outside 110-155 characters. Fix those before publishing.

Preview staged work without touching `docs/`: `cp -r docs /tmp/p && python3 tools/build.py --drafts --date YYYY-MM-DD --out /tmp/p && python3 tools/check_links.py --site /tmp/p`.

### SEO overrides, direct answers and consolidated pages

* **`content/seo_overrides.json`** holds SEO fields for pages with no front matter of their own (home, `/topics/`, `/articles/`, `/groups/`, topic hubs without a pillar, `/tools/*`). Keys are URL paths; fields are `seo_title`, `description`, `h1`, `answer` (direct-answer sentence shown under the H1, skipped on a hub when its intro already says it), `links` (`[anchor, url]` pairs, shown as a "Popular guides" chip row) and `no_suffix` (drop the " | Hormone Health Network" suffix). `build.py` applies `seo_title`/`description` to any path through `head()`.
* **Direct answers in articles and pillars** are a first paragraph that starts with `**Short answer:**` (the finding, not the study design). Keep the FAQ as an H2 containing "FAQ" or "Frequently asked" with `**Question?**` lines or `###` questions: the build turns it into FAQPage schema. Articles and pillars also emit `MedicalWebPage` schema (a second type next to `Article`).
* **Merging two pages:** put the unique content into the stronger page, then add `redirect_to: /topic/slug/` to the weaker article's front matter. The build writes a stub at the old URL (HTTP 200, meta refresh, canonical to the new page, `noindex`) and leaves it out of the sitemap, listings, search index and feed. Update internal links to the new URL; `check_links.py` fails on links to a stub's target only if the target is missing.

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

## State hormone therapy guides (`/<state>/hormone-therapy/`)

One page per US state, starting with Florida (`content/states/florida.md` -> `/florida/hormone-therapy/`). To add a state:

1. Copy `content/states/_TEMPLATE.md` to `content/states/<state-slug>.md` and fill it from the Research bot's pack in `/workspace/seo-aeo-briefs/thehormonehealthnetwork/data-packs/states/<state>.md`. `state:` must be a code in `STATE_NAMES` in `tools/build.py`.
2. Keep the line `{{federal_dea_box}}`: it pulls in `content/states/_federal_dea_box.md`, the shared, dated federal DEA telemedicine status box (and its sources). Update that one file when the federal rule changes (re-check after Jan 1, 2027, by Jun 15, 2027 and before Aug 15, 2027) and every state page picks it up.
3. Keep the line `[[LOCAL_GROUPS]]`: the build replaces it with that state's Facebook groups from the `/groups/` data. `/groups/` also links each state block to its guide automatically.
4. Clinic prices are dated published examples, never averages, and go in a plain-text source line (no links to clinics). Leave out anything the pack marks UNVERIFIED.
5. The page gets MedicalWebPage + FAQPage + BreadcrumbList schema, a sitemap entry and a search entry. Run `python3 tools/verify_sources.py content/states/<file>.md`.

In-body charts for guides are built in code by `tools/page_graphics.py` (writes PNGs to `content/img/`).

FAQ schema: any article, pillar or state guide with an H2 containing "FAQ" or "Frequently asked" followed by `**Question?**` lines gets FAQPage JSON-LD automatically.

## Weekly batch -> articles pipeline

See **AUTOMATION.md** (scaffold, write, verify, link captions, release, daily publish via cloud agent bundle).

## Publishing

GitHub repo `joemillslagle1/thehormonehealthnetwork-site`. Pages serves `docs/` from `main`, and Rio handles DNS. `docs/CNAME` contains `thehormonehealthnetwork.com`. `docs/.nojekyll` is present so Pages publishes the files as built.

## Licenses

Fraunces and Inter are under the SIL Open Font License 1.1. They're subset and self-hosted in `assets/fonts/` (web) and `tools/fonts/` (graphics). All site graphics are made in code with Pillow or come from the existing post graphics.
