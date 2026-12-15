#!/usr/bin/env python3
"""In-body graphics for guide pages, built in code with Pillow (never AI). Writes PNGs into content/img/.

    python3 tools/page_graphics.py            # rebuild all
    python3 tools/page_graphics.py fl         # one of: fl, reta, peptides, glp1prices, hotflash, trtlabels, mhtlabels

Every number drawn here must also appear, with its source, in the page that uses the graphic.
"""
import os, sys
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import graphics as g

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "content", "img")
F = g.font


def fl_timeline(path):
    """Florida guide: state law vs federal DEA telemedicine timeline (dates from the Federal Register)."""
    w, h = 1600, 900
    im = Image.new("RGB", (w, h), (244, 239, 230))
    d = ImageDraw.Draw(im)
    teal, coral, ink = (29, 107, 103), (200, 85, 61), g.INK
    d.rectangle([0, 0, w, 150], fill=teal)
    d.text((70, 34), "TESTOSTERONE BY TELEHEALTH IN FLORIDA", font=F("Inter-Bold.ttf", 30), fill=(255, 255, 255))
    d.text((70, 80), "Two layers of rules, one timeline", font=F("Fraunces-SemiBold.ttf", 44), fill=(251, 248, 243))
    # state layer
    d.rounded_rectangle([70, 190, w - 70, 330], radius=22, fill=(255, 255, 255), outline=(214, 205, 190), width=2)
    d.text((100, 210), "FLORIDA LAW (s. 456.47 and s. 893.03)", font=F("Inter-Bold.ttf", 26), fill=teal)
    d.text((100, 252), "Testosterone = Schedule III. Telehealth may not be used for Schedule II (with exceptions).",
           font=F("Inter-Medium.ttf", 27), fill=ink)
    d.text((100, 290), "Schedule III-V are not barred by the statute. Same standard of care as an in-person visit.",
           font=F("Inter-Medium.ttf", 27), fill=ink)
    # federal timeline
    d.text((70, 352), "FEDERAL DEA RULES (Federal Register)", font=F("Inter-Bold.ttf", 26), fill=coral)
    y = 540
    x0, x1 = 130, w - 130
    d.line([x0, y, x1, y], fill=ink, width=6)
    pts = [("Through", "Dec 31, 2026", "4th temporary", "extension in effect"),
           ("Published", "Dec 2, 2026", "Final rule:", "91 FR 77660"),
           ("Effective", "Jan 1, 2027", "Bridge keeps current", "rules (21 CFR 1307.42)"),
           ("Expected", "By Jun 15, 2027", "DEA application", "portal opens"),
           ("Deadline", "Aug 15, 2027", "Bridge ends; apply by", "this date to keep going")]
    order = [1, 0, 2, 3, 4]  # chronological left to right: Dec 2, Dec 31, Jan 1, Jun 15, Aug 15
    n = len(order)
    for k, idx in enumerate(order):
        lab, date, l1, l2 = pts[idx]
        x = x0 + (x1 - x0) * k / (n - 1)
        col = coral if k == n - 1 else teal
        d.ellipse([x - 20, y - 20, x + 20, y + 20], fill=col, outline=(255, 255, 255), width=5)
        up = k % 2 == 0
        ty = y - 130 if up else y + 45
        for j, (txt, fnt, fill) in enumerate(((lab.upper(), F("Inter-Bold.ttf", 20), (110, 110, 110)),
                                               (date, F("Fraunces-SemiBold.ttf", 32), col),
                                               (l1, F("Inter-Medium.ttf", 22), ink), (l2, F("Inter-Medium.ttf", 22), ink))):
            tw = d.textlength(txt, font=fnt)
            d.text((min(max(x - tw / 2, 40), w - 40 - tw), ty + [0, 24, 66, 94][j]), txt, font=fnt, fill=fill)
    d.rounded_rectangle([70, 722, w - 70, 842], radius=22, fill=(22, 32, 46))
    d.text((100, 742), "New special registration for Schedule III-V (covers testosterone): Telemedicine Prescribing Registration.",
           font=F("Inter-Medium.ttf", 25), fill=(251, 248, 243))
    d.text((100, 786), "Seen in person by your prescriber? DEA says that isn't \"telemedicine\" under the rule.",
           font=F("Inter-Medium.ttf", 25), fill=(243, 180, 159))
    d.text((70, 858), "Status as of Dec 11, 2026. Sources: flsenate.gov; federalregister.gov. Education, not legal advice.",
           font=F("Inter-Medium.ttf", 20), fill=(110, 110, 110))
    im.save(path, optimize=True)


def reta_chart(path):
    """Retatrutide guide: two head-to-head trials, average % weight loss (bars), labeled by trial and week."""
    w, h = 1600, 900
    im = Image.new("RGB", (w, h), (20, 24, 38))
    d = ImageDraw.Draw(im)
    d.text((70, 50), "Head-to-head results, not one big race", font=F("Fraunces-SemiBold.ttf", 50), fill=(250, 246, 238))
    d.text((70, 120), "Average % body weight lost in two separate trials. Different people, doses and lengths: compare within a trial.",
           font=F("Inter-Medium.ttf", 25), fill=(190, 196, 210))
    groups = [("SURMOUNT-5 (72 weeks, peer reviewed)", [("Semaglutide (Wegovy)", 13.7, (120, 170, 230)), ("Tirzepatide (Zepbound)", 20.2, (110, 210, 180))]),
              ("TRIUMPH-5 (80 weeks, Lilly topline)", [("Tirzepatide (Zepbound)", 20.3, (110, 210, 180)), ("Retatrutide (investigational)", 25.7, (245, 150, 90))])]
    base, top = 715, 230
    scale = (base - top) / 30.0
    for t in range(0, 31, 10):
        yy = base - t * scale
        d.line([90, yy, w - 70, yy], fill=(50, 56, 74), width=2)
        d.text((40, yy - 14), f"{t}%", font=F("Inter-Medium.ttf", 22), fill=(150, 156, 170))
    bw, gap = 230, 60
    x = 190
    for gname, bars in groups:
        gx = x
        for name, val, col in bars:
            y = base - val * scale
            d.rounded_rectangle([x, y, x + bw, base], radius=14, fill=col)
            lab = f"-{val}%"
            f = F("Fraunces-SemiBold.ttf", 46)
            d.text((x + bw / 2 - d.textlength(lab, font=f) / 2, y - 62), lab, font=f, fill=(250, 246, 238))
            fn = F("Inter-Medium.ttf", 21)
            for j, part in enumerate(name.split(" (")):
                txt = part if j == 0 else "(" + part
                d.text((x + bw / 2 - d.textlength(txt, font=fn) / 2, base + 14 + j * 28), txt, font=fn, fill=(220, 224, 232))
            x += bw + 20
        gw = x - 20 - gx
        fg = F("Inter-Bold.ttf", 22)
        d.text((gx + gw / 2 - d.textlength(gname, font=fg) / 2, base + 80), gname, font=fg, fill=(245, 200, 120))
        x += gap + 120
    d.text((70, 862), "Sources: Aronne et al., NEJM 2025 (SURMOUNT-5); Eli Lilly TRIUMPH-5 release, Dec 7, 2026 (efficacy estimand).",
           font=F("Inter-Medium.ttf", 19), fill=(150, 156, 170))
    im.save(path, optimize=True)


def peptides_matrix(path):
    """Peptides hub: where popular peptides sit with FDA and HHS, as of Dec 11, 2026."""
    w, h = 1600, 980
    im = Image.new("RGB", (w, h), (247, 243, 252))
    d = ImageDraw.Draw(im)
    purple, ink = (106, 76, 156), g.INK
    d.text((70, 46), "Peptides: approved, tolerated or flagged?", font=F("Fraunces-SemiBold.ttf", 52), fill=purple)
    d.text((70, 118), "Where popular peptides sit with FDA and HHS, as of December 11, 2026", font=F("Inter-Medium.ttf", 27), fill=ink)
    cols = [("FDA-APPROVED DRUGS", "Reviewed for safety and effectiveness", (29, 107, 103),
             ["Semaglutide (Wegovy)", "Tirzepatide (Zepbound)", "Tesamorelin (Egrifta)", "Teriparatide (Forteo)"]),
            ("HHS OCT 30, 2026 POLICY", "Enforcement discretion for 503A, NOT approval", (196, 140, 40),
             ["BPC-157", "TB-500", "KPV", "MOTS-c", "Semax", "Epitalon"]),
            ("FDA CATEGORY 2 LIST", "FDA: may present significant safety risks", (200, 85, 61),
             ["Ibutamoren", "Kisspeptin-10", "Ipamorelin (503B list)", "GHRP-2, GHRP-6 (503B list)"]),
            ("CAN'T BE COMPOUNDED", "FDA: not allowed under federal law", (120, 40, 60),
             ["Retatrutide", "Cagrilintide"])]
    cw = (w - 140 - 3 * 24) / 4
    for i, (hd, sub, col, items) in enumerate(cols):
        x = 70 + i * (cw + 24)
        d.rounded_rectangle([x, 180, x + cw, 880], radius=24, fill=(255, 255, 255), outline=g.mix(col, (255, 255, 255), 0.6), width=3)
        d.rounded_rectangle([x, 180, x + cw, 300], radius=24, fill=col)
        d.rectangle([x, 270, x + cw, 300], fill=col)
        d.text((x + 22, 200), hd, font=F("Inter-Bold.ttf", 23), fill=(255, 255, 255))
        lines = g.wrap(d, sub, F("Inter-Medium.ttf", 20), cw - 44)
        for j, ln in enumerate(lines[:2]):
            d.text((x + 22, 236 + j * 26), ln, font=F("Inter-Medium.ttf", 20), fill=(255, 255, 255))
        for j, it in enumerate(items):
            yy = 330 + j * 88
            d.ellipse([x + 22, yy + 10, x + 40, yy + 28], fill=col)
            for k, ln in enumerate(g.wrap(d, it, F("Inter-Medium.ttf", 25), cw - 80)[:2]):
                d.text((x + 54, yy + k * 32), ln, font=F("Inter-Medium.ttf", 25), fill=ink)
    d.text((70, 905), "Sources: FDA Category 2 page; FDA 503A nominations list (May 14, 2026); HHS policy, 91 FR 68526; FDA GLP-1 concerns page.",
           font=F("Inter-Medium.ttf", 20), fill=(110, 110, 120))
    d.text((70, 937), "Education only. \"Tolerated\" is not \"approved\": compounded drugs aren't FDA-reviewed for safety or effectiveness.",
           font=F("Inter-Medium.ttf", 20), fill=(110, 110, 120))
    im.save(path, optimize=True)


def glp1_prices(path):
    """GLP-1 self-pay guide: manufacturer self-pay monthly price ranges, checked Dec 12, 2026 (range bars)."""
    w, h = 1600, 900
    im = Image.new("RGB", (w, h), (247, 242, 250))
    d = ImageDraw.Draw(im)
    plum, ink, muted = (92, 46, 110), g.INK, (110, 104, 120)
    D = "\x24"
    d.rectangle([0, 0, w, 160], fill=plum)
    d.text((70, 34), "GLP-1 SELF-PAY PRICES, AS OF DEC 12, 2026", font=F("Inter-Bold.ttf", 28), fill=(255, 255, 255))
    d.text((70, 78), "Manufacturer cash price per month, lowest to highest dose", font=F("Fraunces-SemiBold.ttf", 44), fill=(250, 244, 252))
    rows = [("Wegovy pill (semaglutide)", 149, 299, None, (120, 170, 230)),
            ("Foundayo (orforglipron)", 149, 299, 349, (110, 200, 170)),
            ("Wegovy injection (semaglutide)", 349, 399, None, (90, 140, 215)),
            ("Zepbound KwikPen (tirzepatide)", 299, 449, 699, (235, 150, 95))]
    x0, x1, lo, hi = 560, w - 250, 100, 750
    sx = lambda v: x0 + (v - lo) * (x1 - x0) / (hi - lo)
    for t in range(100, 751, 100):
        xx = sx(t)
        d.line([xx, 210, xx, 760], fill=(222, 214, 230), width=2)
        f = F("Inter-Medium.ttf", 22)
        s = D + str(t)
        d.text((xx - d.textlength(s, font=f) / 2, 768), s, font=f, fill=muted)
    y = 240
    for name, a, b, reg, col in rows:
        d.text((70, y + 18), name, font=F("Inter-Bold.ttf", 27), fill=ink)
        if reg:
            d.rounded_rectangle([sx(b), y + 22, sx(reg), y + 58], radius=12, outline=col, width=3)
            fr = F("Inter-Medium.ttf", 20)
            d.text((sx(reg) + 12, y + 28), "up to " + D + str(reg) + " if not", font=fr, fill=muted)
            d.text((sx(reg) + 12, y + 52), "refilled in 45 days", font=fr, fill=muted)
        d.rounded_rectangle([sx(a), y + 10, max(sx(b), sx(a) + 24), y + 70], radius=16, fill=col)
        fl = F("Fraunces-SemiBold.ttf", 30)
        lab = D + str(a) if a == b else D + str(a) + "-" + D + str(b)
        if d.textlength(lab, font=fl) + 28 <= sx(b) - sx(a):
            d.text((sx(a) + 14, y + 22), lab, font=fl, fill=(255, 255, 255))
        else:
            d.text((sx(b) + 16, y + 22), lab, font=fl, fill=ink)
        y += 130
    d.text((70, 820), "Self-pay only, from Lilly (LillyDirect) and Novo Nordisk (NovoCare) price pages checked Dec 12, 2026. Some lower prices",
           font=F("Inter-Medium.ttf", 20), fill=muted)
    d.text((70, 850), "are temporary or for new patients. Medicare GLP-1 Bridge: " + D + "50/month if eligible. Doses are set by your prescriber.",
           font=F("Inter-Medium.ttf", 20), fill=muted)
    im.save(path, optimize=True)


def _hdr(d, w, color, kicker, title, h=160):
    d.rectangle([0, 0, w, h], fill=color)
    d.text((70, 34), kicker, font=F("Inter-Bold.ttf", 28), fill=(255, 255, 255))
    d.text((70, 78), title, font=F("Fraunces-SemiBold.ttf", 44), fill=(252, 248, 244))


def hotflash_liver(path):
    """Hot flash medication guide: liver blood-test schedules and boxed-warning status from the FDA labels."""
    w, h = 1600, 900
    im = Image.new("RGB", (w, h), (250, 243, 246))
    d = ImageDraw.Draw(im)
    rose, ink, muted = (150, 52, 94), g.INK, (112, 100, 108)
    _hdr(d, w, rose, "HOT FLASH MEDICINES: LIVER CHECKS ON THE FDA LABELS", "When the labels schedule liver blood tests")
    x0, x1 = 520, w - 110
    sx = lambda m: x0 + m * (x1 - x0) / 9
    for m in range(0, 10):
        xx = sx(m)
        d.line([xx, 205, xx, 560], fill=(232, 218, 226), width=2)
        f = F("Inter-Medium.ttf", 22)
        s = "Start" if m == 0 else "Mo " + str(m)
        d.text((xx - d.textlength(s, font=f) / 2, 570), s, font=f, fill=muted)
    rows = [("Veozah (fezolinetant)", "Boxed warning: liver injury (Dec 2024)", [0, 1, 2, 3, 6, 9], (200, 70, 90), None),
            ("Lynkuet (elinzanetant)", "No boxed warning", [0, 3], (60, 120, 160), None),
            ("Brisdelle (paroxetine 7.5 mg)", "Boxed warning: SSRI suicidality", [], (130, 110, 170), "No routine liver tests on the label"),
            ("Hormone therapy (estrogen)", "Not used with liver disease", [], (170, 120, 60), "Liver disease is a contraindication, not a test schedule")]
    y = 215
    for name, sub, pts, col, note in rows:
        d.text((70, y + 6), name, font=F("Inter-Bold.ttf", 27), fill=ink)
        d.text((70, y + 44), sub, font=F("Inter-Medium.ttf", 21), fill=col)
        d.line([x0, y + 38, x1, y + 38], fill=(220, 205, 214), width=4)
        for m in pts:
            cx = sx(m)
            d.ellipse([cx - 19, y + 19, cx + 19, y + 57], fill=col)
        if note:
            f = F("Inter-Medium.ttf", 24)
            tw = d.textlength(note, font=f)
            d.rounded_rectangle([x0 + 10, y + 18, x0 + 40 + tw, y + 60], radius=14, fill=(255, 255, 255), outline=col, width=2)
            d.text((x0 + 25, y + 25), note, font=f, fill=ink)
        y += 88
    d.rounded_rectangle([70, 630, w - 70, 790], radius=22, fill=(255, 255, 255), outline=(226, 206, 216), width=2)
    d.text((100, 650), "Both nonhormonal NK pills: don't start if liver enzymes or bilirubin are 2x the upper limit of normal or higher.",
           font=F("Inter-Medium.ttf", 25), fill=ink)
    d.text((100, 692), "Veozah: liver injury was reported within about 40 days of starting in a postmarketing case.",
           font=F("Inter-Medium.ttf", 25), fill=ink)
    d.text((100, 734), "No head-to-head trial compares these medicines. Which fits is a call for you and your prescriber.",
           font=F("Inter-Bold.ttf", 25), fill=rose)
    d.text((70, 830), "Sources: DailyMed prescribing information for Veozah, Lynkuet and Brisdelle; Prempro and Climara Pro labels (contraindications).",
           font=F("Inter-Medium.ttf", 20), fill=muted)
    d.text((70, 858), "Education only, not dosing or medical advice.", font=F("Inter-Medium.ttf", 20), fill=muted)
    im.save(path, optimize=True)


def trt_labels(path):
    """TRT hub: 2025 testosterone label changes and the AUA hematocrit lines."""
    w, h = 1600, 900
    im = Image.new("RGB", (w, h), (238, 243, 249))
    d = ImageDraw.Draw(im)
    navy, coral, ink, muted = (37, 74, 112), (196, 84, 60), g.INK, (98, 108, 122)
    _hdr(d, w, navy, "TESTOSTERONE LABELS IN 2025, PLUS THE HEMATOCRIT LINES", "What changed, and what didn't")
    y = 300
    x0, x1 = 150, w - 150
    d.line([x0, y, x1, y], fill=ink, width=6)
    pts = [(x0 + 60, "Feb 28, 2025", "FDA class-wide change:", "CV boxed language out,", "BP warning added to all"),
           ((x0 + x1) / 2, "March 2025", "Jatenzo and Xyosted:", "BP boxed warnings", "removed from labels"),
           (x1 - 60, "July 2025", "Kyzatrex and Tlando:", "BP boxed warnings", "removed from labels")]
    for x, a, b, c, e in pts:
        d.ellipse([x - 18, y - 18, x + 18, y + 18], fill=coral)
        fb = F("Inter-Bold.ttf", 26)
        d.text((x - d.textlength(a, font=fb) / 2, y - 70), a, font=fb, fill=navy)
        for i, line in enumerate((b, c, e)):
            f = F("Inter-Bold.ttf" if i == 0 else "Inter-Medium.ttf", 23)
            d.text((x - d.textlength(line, font=f) / 2, y + 32 + i * 32), line, font=f, fill=ink)
    d.rounded_rectangle([70, 455, w - 70, 545], radius=18, fill=(255, 255, 255), outline=(200, 212, 226), width=2)
    d.text((100, 470), "Still on the labels: testosterone can raise blood pressure (a regular warning, not boxed).", font=F("Inter-Medium.ttf", 25), fill=ink)
    d.text((100, 505), "AndroGel 1.62% keeps its boxed warning: children exposed to the gel have been virilized.", font=F("Inter-Bold.ttf", 25), fill=coral)
    # hematocrit bar
    d.text((70, 580), "AUA HEMATOCRIT LINES", font=F("Inter-Bold.ttf", 26), fill=navy)
    bx0, bx1, by = 150, w - 150, 680
    lo, hi = 40, 60
    sx = lambda v: bx0 + (v - lo) * (bx1 - bx0) / (hi - lo)
    d.rounded_rectangle([bx0, by - 22, sx(50), by + 22], radius=12, fill=(150, 190, 175))
    d.rectangle([sx(50), by - 22, sx(54), by + 22], fill=(236, 190, 110))
    d.rounded_rectangle([sx(54), by - 22, bx1, by + 22], radius=12, fill=(214, 110, 90))
    for v in (40, 45, 50, 54, 60):
        f = F("Inter-Bold.ttf" if v in (50, 54) else "Inter-Medium.ttf", 24)
        s = str(v) + "%"
        d.text((sx(v) - d.textlength(s, font=f) / 2, by + 32), s, font=f, fill=ink)
    f = F("Inter-Medium.ttf", 22)
    d.text((sx(50) - 330, by - 66), "Over 50% before starting: consider holding off", font=f, fill=ink)
    d.text((sx(54) + 10, by + 70), "54% or higher on TRT: warrants action", font=f, fill=ink)
    d.text((70, 830), "Sources: FDA class-wide labeling statement (Feb 28, 2025); DailyMed labels for Jatenzo, Xyosted, Kyzatrex, Tlando, AndroGel 1.62%;",
           font=F("Inter-Medium.ttf", 20), fill=muted)
    d.text((70, 858), "AUA Testosterone Deficiency guideline. Education only: your prescriber sets the plan.", font=F("Inter-Medium.ttf", 20), fill=muted)
    im.save(path, optimize=True)


def mht_labels(path):
    """Menopause/HRT hub: which hormone therapy labels carry the new labeling vs the old boxed warning."""
    w, h = 1600, 900
    im = Image.new("RGB", (w, h), (247, 244, 238))
    d = ImageDraw.Draw(im)
    plum, green, red, ink, muted = (120, 52, 86), (44, 120, 96), (178, 64, 60), g.INK, (110, 104, 100)
    _hdr(d, w, plum, "HRT BOXED WARNING: PRODUCT BY PRODUCT", "The label rewrite is still rolling out")
    cw = (w - 70 * 2 - 40) // 2
    lx, rx, top = 70, 70 + cw + 40, 200
    d.rounded_rectangle([lx, top, lx + cw, 790], radius=24, fill=(255, 255, 255), outline=green, width=3)
    d.rounded_rectangle([rx, top, rx + cw, 790], radius=24, fill=(255, 255, 255), outline=red, width=3)
    d.text((lx + 30, top + 24), "NEW LABELING (9 PRODUCTS)", font=F("Inter-Bold.ttf", 28), fill=green)
    d.text((lx + 30, top + 66), "FDA list, content current as of Oct 30, 2026", font=F("Inter-Medium.ttf", 22), fill=muted)
    groups = [("Progestogen alone", "Prometrium"), ("Systemic estrogen alone", "Divigel, Cenestin, Enjuvia,"), ("", "Minivelle, Vivelle, Vivelle-Dot"),
              ("Vaginal estrogen", "Estring"), ("Estrogen + progestogen", "Bijuva")]
    yy = top + 120
    for a, b in groups:
        if a:
            d.text((lx + 30, yy), a, font=F("Inter-Bold.ttf", 23), fill=ink)
            yy += 34
        d.text((lx + 50, yy), b, font=F("Fraunces-SemiBold.ttf", 32), fill=ink)
        yy += 54
    d.text((rx + 30, top + 24), "STILL BOXED (CHECKED DEC 14, 2026)", font=F("Inter-Bold.ttf", 28), fill=red)
    d.text((rx + 30, top + 66), "Current DailyMed labels still show the full warning", font=F("Inter-Medium.ttf", 22), fill=muted)
    yy = top + 130
    for b in ("Prempro / Premphase", "Premarin vaginal cream", "Climara Pro"):
        d.text((rx + 50, yy), b, font=F("Fraunces-SemiBold.ttf", 36), fill=ink)
        yy += 70
    fq = F("Inter-Medium.ttf", 22)
    for i, line in enumerate(("Prempro's boxed warning covers cardiovascular", "disorders, breast cancer, endometrial cancer", "and probable dementia.")):
        d.text((rx + 30, yy + 20 + i * 32), line, font=fq, fill=ink)
    d.text((70, 820), "Other products weren't checked. Ask your pharmacist which label your exact product carries. Sources: FDA, Menopausal Hormone Therapies",
           font=F("Inter-Medium.ttf", 20), fill=muted)
    d.text((70, 848), "with Updated Prescribing Information; DailyMed labels for Prempro/Premphase, Premarin vaginal cream and Climara Pro.",
           font=F("Inter-Medium.ttf", 20), fill=muted)
    im.save(path, optimize=True)


JOBS = {"fl": ("fl-telehealth-timeline.png", fl_timeline), "reta": ("retatrutide-head-to-head.png", reta_chart),
        "peptides": ("peptides-fda-status.png", peptides_matrix),
        "glp1prices": ("glp1-self-pay-prices.png", glp1_prices),
        "hotflash": ("hot-flash-liver-tests.png", hotflash_liver), "trtlabels": ("trt-label-changes-2025.png", trt_labels),
        "mhtlabels": ("mht-boxed-warning-status.png", mht_labels)}

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for key in (sys.argv[1:] or JOBS):
        fn, fnc = JOBS[key]
        fnc(os.path.join(OUT, fn))
        print("wrote content/img/" + fn)
