#!/usr/bin/env python3
"""Serve docs/ locally and take preview screenshots with headless Chrome (Playwright).

    python3 tools/serve_and_shoot.py [--port 8765]
"""
import argparse, os, subprocess, sys, time, json, urllib.request
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, "docs")
PREVIEW = os.path.join(ROOT, "preview")
CHROME = "/usr/bin/google-chrome"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--article", default=None, help="article URL path for the mobile article shot")
    ap.add_argument("--topic", default="/ed-sexual-health/")
    args = ap.parse_args()
    os.makedirs(PREVIEW, exist_ok=True)
    srv = subprocess.Popen([sys.executable, "-m", "http.server", str(args.port), "--bind", "127.0.0.1"], cwd=SITE,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    base = f"http://127.0.0.1:{args.port}"
    try:
        for _ in range(50):
            try:
                urllib.request.urlopen(base + "/", timeout=1)
                break
            except Exception:
                time.sleep(0.1)
        article = args.article
        if not article:
            idx = json.load(open(os.path.join(SITE, "search-index.json")))
            article = next((a["u"] for a in idx if "tadalafil" in a["u"]), idx[0]["u"])
        shots = [
            ("home-desktop-1280.png", "/", 1280, 900, True),
            ("home-mobile-390.png", "/", 390, 844, True),
            ("topic-hub-desktop-1280.png", args.topic, 1280, 900, True),
            ("topic-hub-mobile-390.png", args.topic, 390, 844, True),
            ("article-mobile-390.png", article, 390, 844, True),
            ("article-desktop-1280.png", article, 1280, 900, False),
            ("groups-desktop-1280.png", "/groups/", 1280, 900, False),
            ("groups-mobile-390.png", "/groups/", 390, 844, False),
            ("search-mobile-390.png", "/search/?q=tadalafil", 390, 844, False),
        ]
        out = []
        with sync_playwright() as p:
            b = p.chromium.launch(executable_path=CHROME, args=["--no-sandbox"])
            for name, path, w, h, full in shots:
                ctx = b.new_context(viewport={"width": w, "height": h}, device_scale_factor=2 if w < 500 else 1,
                                    is_mobile=w < 500, has_touch=w < 500)
                pg = ctx.new_page()
                errors = []
                pg.on("pageerror", lambda e: errors.append(str(e)))
                pg.goto(base + path, wait_until="networkidle")
                pg.evaluate("""async () => { for (let y = 0; y < document.body.scrollHeight; y += 600) { window.scrollTo(0, y); await new Promise(r => setTimeout(r, 60)); } window.scrollTo(0, 0); }""")
                pg.wait_for_timeout(500)
                fp = os.path.join(PREVIEW, name)
                pg.screenshot(path=fp, full_page=full)
                out.append(fp)
                if errors:
                    print("JS errors on", path, errors)
                ctx.close()
            # mobile menu open
            ctx = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True, has_touch=True)
            pg = ctx.new_page()
            pg.goto(base + "/", wait_until="networkidle")
            pg.click(".menu-btn")
            pg.wait_for_timeout(200)
            fp = os.path.join(PREVIEW, "menu-mobile-390.png")
            pg.screenshot(path=fp)
            out.append(fp)
            ctx.close()
            b.close()
        print("\n".join(out))
    finally:
        srv.terminate()


if __name__ == "__main__":
    main()
