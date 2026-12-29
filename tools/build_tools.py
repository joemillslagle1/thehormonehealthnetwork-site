#!/usr/bin/env python3
"""Builds the two client-side tools for thehormonehealthnetwork.com:

    /tools/                 small hub
    /tools/trt-options/     "Which TRT option fits me?" tap-through education guide
    /tools/lab-ranges/      searchable lab-range lookup (30 markers)

Self-contained. Reuses the site's own head()/header()/footer()/crumbs helpers from tools/build.py (read-only import),
so the pages match the live site exactly. Nothing here touches git, docs/ or the publisher.

Preview (what the screenshots use):
    python3 build_tools.py --preview            # writes ./preview-site/
Integration (later, by a human/agent with Joe's OK): see integration/README_INTEGRATION.md
"""
import argparse, datetime as dt, hashlib, html, json, os, re, shutil, sys
from zoneinfo import ZoneInfo

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
E = html.escape
TOKEN_RUN = re.compile(r"\s*((?:\{[A-Z0-9_]+\})+)")
TOKEN = re.compile(r"\{([A-Z0-9_]+)\}")


def load_data():
    d = os.path.join(HERE, "data") if os.path.isdir(os.path.join(HERE, "data")) else os.path.join(HERE, "tools_data")
    sys.path.insert(0, d)
    import refs, trt_content, labs_content  # noqa
    return refs, trt_content, labs_content


class Cites:
    """Numbered citations for one page (or one lab card)."""
    def __init__(self, refs):
        self.refs, self.order = refs, []

    def num(self, key):
        if key not in self.refs:
            raise KeyError(f"unknown ref {key}")
        if key not in self.order:
            self.order.append(key)
        return self.order.index(key) + 1

    def fmt(self, text, prefix=""):
        """Escape text and turn {KEY}{KEY2} runs into <sup class=cite>[n, m]</sup> links."""
        def run(m):
            keys = TOKEN.findall(m.group(1))
            nums = sorted({self.num(k) for k in keys})
            links = ", ".join(f'<a href="#{prefix}ref-{n}">{n}</a>' for n in nums)
            return f'<sup class="cite" aria-label="Sources {", ".join(map(str, nums))}">[{links}]</sup>'
        return TOKEN_RUN.sub(run, E(text, quote=False))

    def plain(self, text):
        return re.sub(r"\s+", " ", TOKEN_RUN.sub("", text)).strip()

    def sources_li(self, prefix=""):
        out = []
        for i, k in enumerate(self.order, 1):
            title, urls, _ = self.refs[k]
            links = " ".join(f'<a href="{E(u)}" rel="noopener" target="_blank">{"Open source" if len(urls) == 1 else f"Link {j}"}</a>' for j, u in enumerate(urls, 1))
            out.append(f'<li id="{prefix}ref-{i}"><span>{E(title)}</span> {links}</li>')
        return "".join(out)


def small_icon(B, name):
    return f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{B.ICONS[name]}</svg>'


def inject(page, css_v, js_v, script):
    page = page.replace("</head>", f'<link rel="stylesheet" href="/assets/tools.css?v={css_v}">\n</head>', 1)
    page = page.replace("<body>", '<body>\n<script>document.documentElement.classList.add("tools-js")</script>', 1)
    page = page.replace("</body>", f'<script src="/assets/{script}?v={js_v}" defer></script>\n</body>', 1)
    return page


def article_links(c, B, slugs):
    live = {a["slug"]: a for a in c.articles}
    return [live[s] for s in slugs if s in live]


def tool_ld(B, title, desc, path, extra=None):
    ld = [{"@context": "https://schema.org", "@type": "WebPage", "name": title, "description": desc, "url": B.SITE_URL + path,
           "isAccessibleForFree": True, "inLanguage": "en-US", "publisher": B.org_ld(),
           "audience": {"@type": "PeopleAudience", "audienceType": "General public"}},
          B.crumbs_ld([("Home", "/"), ("Tools", "/tools/"), (title, path)])]
    return ld


META_DESC = {
    "/tools/trt-options/": "Answer seven quick questions for an educational rundown of TRT options (injections, gels, oral, pellets) with the labs checked and questions for your doctor.",
    "/tools/lab-ranges/": "Look up 30 common hormone, thyroid and health lab markers: what each measures, reference ranges with sources, what moves the number and how to prep.",
    "/tools/": "Free, private tools from The Hormone Health Network: a tap-through TRT options guide and a lab-range lookup for hormone, thyroid and health markers.",
}


def shell(c, B, title, desc, path, crumbs_title, main_html, css_v, js_v, script=None):
    ov = B.SEO_OV.get(path, {})
    meta = ov.get("description") or META_DESC.get(path, desc)  # seo_overrides.json wins; B.head() applies the same title/desc override
    if ov.get("h1"):
        main_html = re.sub(r"<h1>.*?</h1>", lambda m: f"<h1>{E(ov['h1'])}</h1>", main_html, count=1, flags=re.S)
    if ov.get("answer"):
        main_html = re.sub(r"(</h1>)", lambda m: m.group(1) + B.answer_html(path), main_html, count=1)
    if ov.get("links"):
        main_html += f'<div class="wrap tool-wrap">{B.popular_html(c, path, "Related guides")}</div>'
    head = B.head(c, title, meta, path, "/img/og-default.jpg", extra_ld=tool_ld(B, crumbs_title, desc, path))
    sub = B.subscribe_section()
    page = f"""{head}
{B.header(c, 'labs-testing')}
<main id="main">{main_html}{sub}</main>
{B.footer(c)}"""
    page = B.unlink_missing(page, c)
    return inject(page, css_v, js_v, script) if script else page.replace("</head>", f'<link rel="stylesheet" href="/assets/tools.css?v={css_v}">\n</head>', 1)


# ======================================================================================================= TRT tool
def build_trt(c, B, refs, T, css_v, js_v):
    cs = Cites(refs)
    f = cs.fmt
    qs = T.QUESTIONS
    n_q = len(qs)

    # ---- static option cards (always in the HTML; JS adds the "matches your answers" chips)
    opts_html = []
    for o in T.OPTIONS:
        how = "".join(f"<li>{f(x)}</li>" for x in o["how"])
        pros = "".join(f"<li>{f(x)}</li>" for x in o["pros"])
        cons = "".join(f"<li>{f(x)}</li>" for x in o["cons"])
        opts_html.append(f"""<article class="opt" id="opt-{o['id']}" data-opt="{o['id']}">
 <header class="opt-head"><span class="opt-ico">{small_icon(B, o['icon'])}</span><div><h3>{E(o['name'])}</h3><p class="opt-tag">{E(o['tag'])}</p></div></header>
 <div class="opt-fit" aria-live="polite"></div>
 <div class="opt-cols">
  <div class="opt-good"><h4>Upsides noted in sources</h4><ul>{pros}</ul></div>
  <div class="opt-bad"><h4>Tradeoffs and cautions</h4><ul>{cons}</ul></div>
 </div>
 <dl class="opt-facts"><div><dt>FDA status</dt><dd>{f(o['fda'])}</dd></div><div><dt>Effect on sperm and fertility</dt><dd>{f(o['fertility'])}</dd></div></dl>
 <details class="opt-how"><summary>How it works and typical dosing</summary><ul>{how}</ul></details>
</article>""")

    flags_html = "".join(
        f'<label class="flag"><input type="checkbox" value="{k}"><span>{E(lbl)}</span></label>' for k, lbl, _ in T.FLAGS)

    labs_b = "".join(f"<li><strong>{E(t)}.</strong> {f(d)}</li>" for t, d in T.LABS["before"])
    labs_a = "".join(f"<li><strong>{E(t)}.</strong> {f(d)}</li>" for t, d in T.LABS["after"])
    safety = "".join(
        f'<details class="acc" open><summary>{E(h)}</summary><p>{f(p)}</p></details>' for h, p in
        (T.SAFETY["diagnosis"], T.SAFETY["against"], T.SAFETY["traverse"]))
    qd = "".join(f"<li>{f(q)}</li>" if False else f"<li>{E(q)}{f(src)}</li>" for q, src in T.QUESTIONS_FOR_DOCTOR)
    q_plain = [q for q, _ in T.QUESTIONS_FOR_DOCTOR]

    rel = article_links(c, B, T.RELATED)
    rel_html = ""
    if rel:
        rel_html = f'<section class="tool-sec"><h2>Keep reading</h2><div class="grid cols">{"".join(B.card(c, a) for a in rel[:6])}</div></section>'

    # ---- JSON for the JS (same citation numbering; rendered after the static content)
    data = {
        "questions": [{"id": q["id"], "short": q["short"], "q": q["q"], "why": q["why"], "a": [{"v": v, "l": l} for v, l in q["a"]]} for q in qs],
        "flags": {k: {"label": lbl, "note": f(note)} for k, lbl, note in T.FLAGS},
        "fit": {oid: {qid: {av: {"k": kind, "t": f(txt)} for av, (kind, txt) in ans.items()} for qid, ans in qa.items()} for oid, qa in T.FIT.items()},
        "callouts": {k: {"h": h, "t": f(t)} for k, (h, t) in T.CALLOUTS.items()},
        "optNames": {o["id"]: o["name"] for o in T.OPTIONS},
        "questionsForDoctor": q_plain,
    }
    data_json = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")

    also = f(T.ALSO_NOTE)
    start_q = qs[0]
    main = f"""
<div class="wrap tool-wrap">
 {B.crumbs_html([("Home", "/"), ("Tools", "/tools/"), ("Which TRT option fits me?", "/tools/trt-options/")])}
 <header class="tool-head">
  <p class="eyebrow">Interactive guide</p>
  <h1>Which TRT option fits me?</h1>
  <p class="dek">{E(T.INTRO)}</p>
  <p class="tool-note" role="note">Education, not medical advice or a recommendation. <a href="/medical-disclaimer/">Disclaimer</a></p>
 </header>

 <section id="trt-app" class="tool" aria-labelledby="trt-app-h" data-n="{n_q}">
  <h2 id="trt-app-h" class="skip">Question guide</h2>
  <div class="tool-start" data-view="start">
   <div class="start-card">
    <span class="start-ico">{small_icon(B, 'vial')}</span>
    <p class="start-lead"><strong>Seven quick taps, about two minutes.</strong> No sign-up, nothing saved.</p>
    <ul class="start-points"><li>Fertility plans</li><li>Needle comfort</li><li>Daily vs weekly</li><li>Budget</li><li>Lab monitoring</li></ul>
    <button class="btn accent big" type="button" data-act="start">Start the guide</button>
    <a class="skip-link" href="#all-options" data-act="skip">Skip the questions and read everything</a>
   </div>
  </div>
  <div class="tool-flow" data-view="flow" hidden>
   <div class="progress" role="progressbar" aria-valuemin="0" aria-valuemax="{n_q}" aria-valuenow="0" aria-label="Progress"><span></span></div>
   <p class="step-label" aria-live="polite"></p>
   <h2 class="q-text" tabindex="-1"></h2>
   <p class="q-why muted"></p>
   <div class="answers" role="group"></div>
   <div class="flow-nav"><button class="btn alt" type="button" data-act="back">← Back</button></div>
  </div>
  <div class="tool-flags" data-view="flags" hidden>
   <div class="progress done"><span style="width:100%"></span></div>
   <p class="step-label">Last one, optional</p>
   <h2 class="q-text" tabindex="-1">Does anything here apply to you?</h2>
   <p class="q-why muted">Tap all that apply, or none. We'll show what the guidelines and FDA labels say about each.</p>
   <div class="flag-list">{flags_html}</div>
   <div class="flow-nav"><button class="btn alt" type="button" data-act="back">← Back</button><button class="btn accent" type="button" data-act="finish">Show my rundown →</button></div>
  </div>
 </section>

 <div id="results" class="tool-results" data-view="results">
  <div class="results-top" hidden>
   <p class="eyebrow">Your educational rundown</p>
   <h2>Here's how the options line up with your taps</h2>
   <p class="muted">The order below is fixed and is <strong>not a ranking</strong>. Green notes mean something you tapped lines up with that option. Orange notes are heads-ups worth raising. Neither means you should or shouldn't use anything.</p>
   <div class="tap-chips" id="tap-chips"></div>
   <div id="callouts"></div>
   <div class="results-actions"><button class="btn alt" type="button" data-act="restart">Start over</button><a class="btn alt" href="#doctor-qs">Questions for your doctor ↓</a></div>
  </div>

  <section class="tool-sec" id="all-options">
   <h2 class="all-h">The options at a glance</h2>
   <p class="muted all-sub">Every option below is shown with its upsides, tradeoffs, FDA status and effect on fertility, as described in the sources numbered in brackets.</p>
   <div class="opt-list">{''.join(opts_html)}</div>
   <p class="muted also">{also}</p>
   <p class="muted">We name drugs by their generic names only. This guide doesn't compare brands, and it takes no side between branded, generic or compounded products; FDA's own description of what "compounded" means is cited above.</p>
  </section>

  <section class="tool-sec">
   <h2>Safety context</h2>
   {safety}
  </section>

  <section class="tool-sec">
   <h2>Labs that are typically checked</h2>
   <h3 class="sub">Before starting</h3>
   <ul class="labs">{labs_b}</ul>
   <h3 class="sub">After starting</h3>
   <ul class="labs">{labs_a}</ul>
   <p class="muted">{E(T.LABS['link_note'])} <a class="btn alt small" href="/tools/lab-ranges/">Open the lab-range lookup →</a></p>
  </section>

  <section class="tool-sec" id="doctor-qs">
   <h2>Questions to ask your doctor</h2>
   <ol class="doc-qs">{qd}</ol>
   <div class="results-actions"><button class="btn" type="button" data-act="copyq">Copy these questions</button><span class="copy-note" role="status" aria-live="polite"></span></div>
  </section>

  {rel_html}

  <section class="tool-sec sources" id="sources" aria-labelledby="src-h">
   <h2 id="src-h">Sources</h2>
   <ol class="src-list">@@SOURCES@@</ol>
   <p class="muted">Guidelines and FDA labels change. Check the dates on the pages you open, and look for newer versions.</p>
  </section>
  <div class="disclaimer tool-disc" role="note"><strong>Educational only, not medical advice.</strong>This guide can't tell you what you need, doesn't pick a product for you, and isn't a substitute for a licensed clinician who knows your history and your labs. Don't start, stop or change any medication based on what you read here. <a href="/medical-disclaimer/">Full medical disclaimer</a>.</div>
 </div>
</div>
<script type="application/json" id="trt-data">{data_json}</script>
"""
    main = main.replace("@@SOURCES@@", cs.sources_li())
    path = "/tools/trt-options/"
    return path, shell(c, B, "Which TRT Option Fits Me? A Tap-Through Guide", T.DESCRIPTION, path, "Which TRT option fits me?", main, css_v, js_v, "tools-trt.js"), len(cs.order)


# ======================================================================================================= Lab tool
KIND_LABEL = {"ref": ("Commonly cited range", "k-ref"), "dp": ("Guideline decision point", "k-dp"),
              "op": ("Opinion / debated / research only", "k-op"), "none": ("No numeric range given", "k-none")}


def build_labs(c, B, refs, L, css_v, js_v):
    cats = dict(L.CATS)
    cards = []
    for m in L.M:
        cs = Cites(refs)
        f = lambda t: cs.fmt(t, prefix=m["id"] + "-")
        meas = f(m["measures"])
        rng = "".join(
            f'<li class="rg {KIND_LABEL[k][1]}"><span class="rg-k">{KIND_LABEL[k][0]}</span><span class="rg-t">{f(t)}</span></li>' for k, t in m["ranges"])
        moves = "".join(f"<li>{f(x)}</li>" for x in m["moves"])
        prep = "".join(f"<li>{f(x)}</li>" for x in m["prep"]) or "<li>No draw-prep tips in our sources. Follow your lab's instructions.</li>"
        vary = f(m["vary"])
        arts = article_links(c, B, m["articles"])
        art_html = "".join(f'<li><a href="{a["url"]}">{E(a["title"])}</a></li>' for a in arts)
        art_block = f'<div class="lab-sec"><h4>Read more on our site</h4><ul class="link-list">{art_html}</ul></div>' if arts else ""
        src = cs.sources_li(prefix=m["id"] + "-")
        plain = " ".join([m["name"], m["aka"], cs.plain(m["measures"]), " ".join(cs.plain(x) for x in m["moves"]),
                          " ".join(cs.plain(t) for _, t in m["ranges"])]).lower()
        cards.append(f"""<li class="lab-item" data-cat="{m['cat']}" data-sex="{m['sex']}" data-name="{E(m['name'].lower())}" data-text="{E(plain, quote=True)}">
<details class="lab" id="m-{m['id']}">
 <summary><span class="lab-title"><strong>{E(m['name'])}</strong><small>{E(m['aka'])}</small></span><span class="lab-cat">{E(cats[m['cat']])}</span><span class="chev" aria-hidden="true">{B.UI['chev']}</span></summary>
 <div class="lab-body">
  <div class="lab-sec"><h4>What it measures</h4><p>{meas}</p></div>
  <div class="lab-sec"><h4>Commonly cited ranges</h4><ul class="ranges">{rng}</ul>
   <p class="vary"><strong>Ranges vary.</strong> {vary} <span class="muted">{E(L.GENERAL_VARY)}</span></p></div>
  <div class="lab-sec"><h4>What can move it</h4><ul>{moves}</ul></div>
  <div class="lab-sec"><h4>Draw-prep tips</h4><ul>{prep}</ul></div>
  {art_block}
  <div class="lab-sec lab-src"><h4>Sources</h4><ol>{src}</ol></div>
 </div>
</details></li>""")

    cat_chips = '<button type="button" class="chip is-on" data-cat="all" aria-pressed="true">All</button>' + "".join(
        f'<button type="button" class="chip" data-cat="{k}" aria-pressed="false">{E(v)}</button>' for k, v in L.CATS)
    n = len(L.M)
    left = "".join(f"<li><strong>{E(a)}.</strong> {E(b)}</li>" for a, b in L.LEFT_OUT)
    main = f"""
<div class="wrap tool-wrap">
 {B.crumbs_html([("Home", "/"), ("Tools", "/tools/"), ("Lab range lookup", "/tools/lab-ranges/")])}
 <header class="tool-head">
  <p class="eyebrow">Interactive lookup</p>
  <h1>Lab range lookup</h1>
  <p class="dek">{E(L.INTRO)}</p>
  <p class="tool-note" role="note">{E(L.DISCLAIMER_SHORT)} <a href="/medical-disclaimer/">Disclaimer</a></p>
 </header>

 <section class="lab-tool" aria-label="Lab marker lookup">
  <form class="searchbar lab-search" role="search" onsubmit="return false"><label class="skip" for="lab-q">Search markers</label>
   <input id="lab-q" type="search" placeholder="Search: testosterone, TSH, ferritin, LDL…" autocomplete="off" enterkeyhint="search"></form>
  <div class="lab-filters" aria-label="Filters">
   <div class="chip-row" role="group" aria-label="Category">{cat_chips}</div>
   <div class="seg-wrap"><span class="seg-l">Ranges for</span><div class="seg" role="group" aria-label="Show ranges for">
    <button type="button" class="seg-b is-on" data-sex="all" aria-pressed="true">All</button>
    <button type="button" class="seg-b" data-sex="m" aria-pressed="false">Men</button>
    <button type="button" class="seg-b" data-sex="f" aria-pressed="false">Women</button>
   </div></div>
  </div>
  <p id="lab-count" class="lab-count" role="status" aria-live="polite">{n} markers</p>
  <ul class="lab-list" id="lab-list">{''.join(cards)}</ul>
  <p id="lab-empty" class="lab-empty" hidden>No markers match that. Try a shorter word, or clear the filters.</p>
  <noscript><p class="muted">Search and filters need JavaScript. All {n} markers are listed above.</p></noscript>
 </section>

 <section class="tool-sec">
  <h2>How we picked these numbers</h2>
  <ul class="plain">
   <li>Every range has a named source: NIH MedlinePlus, clinical guidelines, FDA labels and government health agencies. Click the bracketed numbers on a card to see the source.</li>
   <li>We don't publish "optimal" ranges. Where people debate cut-offs, the card says so and labels it opinion or research only, with a source.</li>
   <li>When our sources disagree (vitamin B12 is a good example), we show the different cut-offs side by side instead of picking a winner.</li>
  </ul>
  <h3 class="sub">What we left out and why</h3>
  <ul class="plain">{left}</ul>
  <p class="muted">Want help thinking through your TRT options? Try the <a href="/tools/trt-options/">Which TRT option fits me?</a> guide. Found a range on your report and not sure what it means? Here's <a href="/labs-testing/how-to-read-hormone-blood-test-results/">how to read hormone blood test results</a>.</p>
 </section>
 <div class="disclaimer tool-disc" role="note"><strong>Educational only, not medical advice.</strong>Reference ranges are population statistics. Whether your number matters depends on you. Talk to a licensed clinician about your results and don't change any medication based on this page. <a href="/medical-disclaimer/">Full medical disclaimer</a>.</div>
</div>
"""
    path = "/tools/lab-ranges/"
    return path, shell(c, B, "Lab Range Lookup: 30 Common Hormone, Thyroid & Health Markers", L.DESCRIPTION, path, "Lab range lookup", main, css_v, js_v, "tools-labs.js"), n


# ======================================================================================================= hub
def build_hub(c, B, css_v, js_v, n_markers):
    main = f"""
<div class="wrap tool-wrap">
 {B.crumbs_html([("Home", "/"), ("Tools", "/tools/")])}
 <header class="tool-head"><p class="eyebrow">Free tools</p><h1>Tools</h1>
  <p class="dek">Two free, private tools. They run entirely in your browser: no sign-up, no tracking, nothing leaves your phone.</p></header>
 <div class="hub-grid">
  <a class="hub-card" href="/tools/trt-options/">{small_icon(B, 'chain')}<h2>Which TRT option fits me?</h2>
   <p>Tap through seven quick questions, then get an educational rundown of injections, gels, oral capsules, pellets and fertility-friendly alternatives, with the labs usually checked and questions to ask your doctor.</p><span class="hub-go">Start the guide →</span></a>
  <a class="hub-card" href="/tools/lab-ranges/">{small_icon(B, 'vial')}<h2>Lab range lookup</h2>
   <p>Search {n_markers} common markers. See what each measures, ranges with their sources, what can move the number and how to prep for the draw.</p><span class="hub-go">Open the lookup →</span></a>
 </div>
 <div class="disclaimer tool-disc" role="note"><strong>Educational only, not medical advice.</strong>These tools explain what published guidelines, FDA labels and government sources say. They don't diagnose or recommend treatment. <a href="/medical-disclaimer/">Full medical disclaimer</a>.</div>
</div>"""
    path = "/tools/"
    desc = "Free, private tools from The Hormone Health Network: a TRT options guide and a lab-range lookup."
    return path, shell(c, B, "Tools", desc, path, "Tools", main, css_v, js_v), 0


# ======================================================================================================= entry
TOOL_SEARCH = [  # (url, title, description) for the site search index
    ("/tools/trt-options/", "Which TRT option fits me? A tap-through guide",
     "Tap through seven quick questions for an educational rundown of TRT injections, gels, oral capsules, pellets and fertility-friendly alternatives, with labs and questions for your doctor."),
    ("/tools/lab-ranges/", "Lab range lookup: 30 common hormone, thyroid and health markers",
     "Search testosterone, TSH, A1C, ApoB, ferritin and more. Cited reference ranges, what can move each number and draw-prep tips."),
]

# Dated entries so the site RSS feed can include new tools in the weekly digest.
# Use the date the tool first goes live; older tools drop out of "new this week."
TOOL_FEED = [
    {"title": "Which TRT option fits me? A tap-through guide",
     "url": "/tools/trt-options/",
     "date": dt.date(2026, 12, 6),
     "category": "Tools",
     "dek": "Tap through seven quick questions for an educational rundown of TRT injections, gels, oral capsules, pellets and fertility-friendly alternatives, with labs and questions for your doctor.",
     "image": "/img/og-default.jpg"},
    {"title": "Lab range lookup: 30 common hormone, thyroid and health markers",
     "url": "/tools/lab-ranges/",
     "date": dt.date(2026, 12, 6),
     "category": "Tools",
     "dek": "Search testosterone, TSH, A1C, ApoB, ferritin and more. Cited reference ranges, what can move each number and draw-prep tips.",
     "image": "/img/og-default.jpg"},
]


def build_tools(c, B, out_dir, assets_dir=None):
    """c = build.py Ctx (needs topics, topic_map, articles, today, city_count, state_count, css_v, js_v).
    Writes the three pages under out_dir. Returns list of (path, title) for sitemap / search-index use."""
    refsmod, T, L = load_data()
    refs = refsmod.REFS
    adir = assets_dir or os.path.join(HERE, "assets")
    css_v = hashlib.md5(open(os.path.join(adir, "tools.css"), "rb").read()).hexdigest()[:8]
    jsv = lambda n: hashlib.md5(open(os.path.join(adir, n), "rb").read()).hexdigest()[:8]
    results = []
    stats = {}
    for fn in (lambda: build_trt(c, B, refs, T, css_v, jsv("tools-trt.js")), lambda: build_labs(c, B, refs, L, css_v, jsv("tools-labs.js"))):
        path, page, k = fn()
        results.append((path, page))
        stats[path] = k
    hub = build_hub(c, B, css_v, "", len(L.M))
    results.insert(0, (hub[0], hub[1]))
    pages = []
    for path, page in results:
        full = os.path.join(out_dir, path.strip("/"), "index.html")
        os.makedirs(os.path.dirname(full), exist_ok=True)
        open(full, "w", encoding="utf-8").write(page)
        pages.append(path)
    return pages, stats


def make_ctx(B, today=None):
    import types
    c = types.SimpleNamespace()
    c.today = today or dt.datetime.now(ZoneInfo("America/New_York")).date()
    c.topics, c.topic_map = B.load_topics()
    c.articles = B.load_articles(c.topic_map, False, c.today)
    c.groups = B.load_groups()
    c.city_count = len({g["city"] for g in c.groups})
    c.state_count = len({g["state"] for g in c.groups})
    c.css_v = hashlib.md5(open(os.path.join(B.ASSETS, "site.css"), "rb").read()).hexdigest()[:8]
    c.js_v = hashlib.md5(open(os.path.join(B.ASSETS, "site.js"), "rb").read()).hexdigest()[:8]
    return c


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--preview", action="store_true", help="build into ./preview-site (copies site assets, symlinks images)")
    ap.add_argument("--site", default="/workspace/hhn-site", help="site repo (read-only use)")
    ap.add_argument("--date", help="treat YYYY-MM-DD as today (so scheduled articles link up)")
    a = ap.parse_args()
    sys.path.insert(0, os.path.join(a.site, "tools"))
    import build as B  # read-only import of the site generator
    c = make_ctx(B, dt.date.fromisoformat(a.date) if a.date else None)
    out = os.path.join(HERE, "preview-site")
    if a.preview:
        os.makedirs(out, exist_ok=True)
        for sub in ("tools",):
            shutil.rmtree(os.path.join(out, sub), ignore_errors=True)
        ad = os.path.join(out, "assets")
        shutil.rmtree(ad, ignore_errors=True)
        shutil.copytree(B.ASSETS, ad, ignore=shutil.ignore_patterns("img"))
        for fn in ("tools.css", "tools-trt.js", "tools-labs.js"):
            shutil.copy(os.path.join(HERE, "assets", fn), ad)
        link = os.path.join(out, "img")
        if not os.path.lexists(link):
            os.symlink(os.path.join(a.site, "docs", "img"), link)
    pages, stats = build_tools(c, B, out)
    print("built:", pages, "| citations per page:", stats, "| articles live:", len(c.articles), "| today:", c.today)
