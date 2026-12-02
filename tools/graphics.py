"""Code-built graphics for The Hormone Health Network site (Pillow only, no AI).

Logo, favicons, Open Graph images, fallback article heroes, and
web-optimized versions of the existing post graphics.
"""
import math, os, random
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, "fonts")
INK = (22, 32, 46)
PAPER = (251, 248, 243)
ACCENT = (200, 85, 61)
TEAL = (29, 107, 103)


def font(name, size):
    return ImageFont.truetype(os.path.join(FONTS, name), size)


def hex2rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def gradient(w, h, c1, c2, angle=35):
    """Diagonal linear gradient."""
    base = Image.new("RGB", (w, h), c1)
    px = base.load()
    rad = math.radians(angle)
    dx, dy = math.cos(rad), math.sin(rad)
    span = abs(w * dx) + abs(h * dy)
    # draw by rows of a small image then upscale for speed
    sw, sh = max(2, w // 8), max(2, h // 8)
    small = Image.new("RGB", (sw, sh))
    sp = small.load()
    for y in range(sh):
        for x in range(sw):
            t = ((x * 8) * dx + (y * 8) * dy) / span
            sp[x, y] = mix(c1, c2, max(0, min(1, t)))
    return small.resize((w, h), Image.BILINEAR)


def draw_mark(d, cx, cy, s, fg, accent):
    """The HHN mark: two rounded pillars (an H) joined by a sine 'signal' wave."""
    pw = s * 0.16
    ph = s * 0.86
    gap = s * 0.30
    r = pw / 2
    for sx in (-1, 1):
        x0 = cx + sx * gap - pw / 2
        d.rounded_rectangle([x0, cy - ph / 2, x0 + pw, cy + ph / 2], radius=r, fill=fg)
    # wave across the middle
    pts = []
    x_start, x_end = cx - gap, cx + gap
    for i in range(61):
        t = i / 60
        x = x_start + (x_end - x_start) * t
        y = cy - math.sin(t * 2 * math.pi) * s * 0.13
        pts.append((x, y))
    d.line(pts, fill=accent, width=max(2, int(s * 0.085)), joint="curve")
    for (x, y) in (pts[0], pts[-1]):
        rr = s * 0.045
        d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=accent)


MARK_SVG = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" {attrs}>'
    '<rect width="64" height="64" rx="16" fill="{bg}"/>'
    '<rect x="17.3" y="10" width="7.4" height="44" rx="3.7" fill="{fg}"/>'
    '<rect x="39.3" y="10" width="7.4" height="44" rx="3.7" fill="{fg}"/>'
    '<path d="M21 32 C25.7 22.5 28.3 22.5 32 32 S38.3 41.5 43 32" fill="none" stroke="{ac}" stroke-width="4.2" stroke-linecap="round"/>'
    '</svg>'
)


def mark_svg(bg="#16202e", fg="#fbf8f3", ac="#e0785f", attrs=""):
    return MARK_SVG.format(bg=bg, fg=fg, ac=ac, attrs=attrs)


def make_logo_assets(out_img):
    os.makedirs(out_img, exist_ok=True)
    # favicon svg
    with open(os.path.join(out_img, "favicon.svg"), "w") as f:
        f.write(mark_svg())
    # raster mark
    for size, name in ((512, "logo-mark-512.png"), (180, "apple-touch-icon.png"), (32, "favicon-32.png")):
        S = 512
        im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle([0, 0, S - 1, S - 1], radius=S * 0.25, fill=INK)
        draw_mark(d, S / 2, S / 2, S * 0.78, PAPER, (224, 120, 95))
        im.resize((size, size), Image.LANCZOS).save(os.path.join(out_img, name), optimize=True)
    # horizontal wordmark png (for schema publisher logo, social)
    W, H = 1500, 240
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([20, 20, 220, 220], radius=50, fill=INK)
    draw_mark(d, 120, 120, 156, PAPER, (224, 120, 95))
    d.text((260, 52), "THE", font=font("Inter-Bold.ttf", 34), fill=ACCENT)
    d.text((256, 88), "Hormone Health Network", font=font("Fraunces-SemiBold.ttf", 84), fill=INK)
    bbox = im.getbbox()
    im.crop((0, 0, min(W, bbox[2] + 30), H)).save(os.path.join(out_img, "logo-wordmark.png"), optimize=True)


def wrap(d, text, fnt, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=fnt) <= maxw:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def deco(d, w, h, color, seed):
    rnd = random.Random(seed)
    # soft concentric arcs and a wave: abstract "signal" motif
    cx, cy = w * (0.78 + rnd.random() * 0.1), h * (0.25 + rnd.random() * 0.3)
    for i in range(7):
        r = 90 + i * 70
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=color + (38 - i * 4,), width=3)
    pts = []
    amp = 26 + rnd.random() * 20
    ph = rnd.random() * 6
    for x in range(0, w + 10, 8):
        pts.append((x, h * 0.95 + math.sin(x / 70 + ph) * amp))
    d.line(pts, fill=color + (90,), width=5)


def social_card(path, title, kicker, c1, c2, seed=1, size=(1200, 630), subtitle=None):
    w, h = size
    bg = gradient(w, h, c1, c2).convert("RGBA")
    over = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    od = ImageDraw.Draw(over)
    deco(od, w, h, (255, 255, 255), seed)
    bg = Image.alpha_composite(bg, over)
    d = ImageDraw.Draw(bg)
    pad = int(w * 0.07)
    # brand row
    ms = int(h * 0.11)
    d.rounded_rectangle([pad, pad, pad + ms, pad + ms], radius=ms * 0.25, fill=PAPER)
    draw_mark(d, pad + ms / 2, pad + ms / 2, ms * 0.78, INK, ACCENT)
    d.text((pad + ms + 22, pad + ms * 0.12), "THE HORMONE HEALTH NETWORK", font=font("Inter-Bold.ttf", int(h * 0.036)), fill=PAPER)
    d.text((pad + ms + 22, pad + ms * 0.55), kicker.upper(), font=font("Inter-Medium.ttf", int(h * 0.032)), fill=(255, 255, 255, 210))
    # title
    size_t = int(h * 0.105)
    f = font("Fraunces-SemiBold.ttf", size_t)
    lines = wrap(d, title, f, w - pad * 2.2)
    while len(lines) > 4 and size_t > 30:
        size_t -= 4
        f = font("Fraunces-SemiBold.ttf", size_t)
        lines = wrap(d, title, f, w - pad * 2.2)
    lh = size_t * 1.12
    y = h - pad - lh * len(lines) - (h * 0.07 if subtitle else 0)
    for ln in lines:
        d.text((pad, y), ln, font=f, fill=PAPER)
        y += lh
    if subtitle:
        d.text((pad, y + h * 0.015), subtitle, font=font("Inter-Medium.ttf", int(h * 0.036)), fill=(255, 255, 255, 220))
    bg.convert("RGB").save(path, quality=86, optimize=True, progressive=True)


def contain_on_backdrop(src, size, path, fmt="WEBP", quality=80):
    """Fit any post graphic into a fixed frame over a blurred version of itself."""
    w, h = size
    im = Image.open(src).convert("RGB")
    back = im.copy()
    scale = max(w / back.width, h / back.height)
    back = back.resize((int(back.width * scale) + 1, int(back.height * scale) + 1), Image.LANCZOS)
    left, top = (back.width - w) // 2, (back.height - h) // 2
    back = back.crop((left, top, left + w, top + h)).filter(ImageFilter.GaussianBlur(28))
    back = Image.blend(back, Image.new("RGB", (w, h), (20, 26, 36)), 0.35)
    s = min(w / im.width, h / im.height)
    fg = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)
    back.paste(fg, ((w - fg.width) // 2, (h - fg.height) // 2))
    if fmt == "WEBP":
        back.save(path, "WEBP", quality=quality, method=6)
    else:
        back.save(path, "JPEG", quality=quality, optimize=True, progressive=True)


def web_hero(src, path, maxw=1200, quality=82):
    im = Image.open(src).convert("RGB")
    if im.width > maxw:
        im = im.resize((maxw, int(im.height * maxw / im.width)), Image.LANCZOS)
    im.save(path, "WEBP", quality=quality, method=6)
    return im.size


def fallback_hero(path, title, kicker, color, tint, seed):
    """Editorial hero for articles that don't have a post graphic."""
    c1 = hex2rgb(color)
    c2 = mix(c1, INK, 0.55)
    social_card(path, title, kicker, c1, c2, seed=seed, size=(1600, 900))
