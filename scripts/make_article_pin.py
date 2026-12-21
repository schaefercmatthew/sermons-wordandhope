#!/usr/bin/env python3
"""Draw a 1000x1500 Pinterest pin for an article from pipeline/pinterest/article-pins.json.

  make_article_pin.py N OUT.png     (or: make_article_pin.py all OUT_DIR)

Uses the site's own fonts and Matthew's own photos in assets/. No network, no AI images.
"""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = os.path.join(ROOT, "scripts", "fonts")
W, H, M = 1000, 1500, 84
# background, headline, body, accent
PAL = [("#f2eee6", "#1f2f2a", "#33413c", "#9a4a2c"), ("#25382f", "#fbf7ee", "#e6e4d9", "#e0b978"),
       ("#7c3423", "#fdf6ec", "#f6e4d6", "#f0c894"), ("#2c3a4c", "#fbf7ee", "#dde2ea", "#e0b978")]

def font(name, size): return ImageFont.truetype(os.path.join(F, name), size)
HEAD, BODY = "Marcellus-Regular.ttf", "PT_Serif-Web-Regular.ttf"

def wrap(d, text, f, width):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= width or not cur: cur = t
        else: lines.append(cur); cur = w
    return lines + [cur]

def fit(d, text, name, width, sizes, max_lines):
    for s in sizes:
        f = font(name, s); ls = wrap(d, text, f, width)
        if len(ls) <= max_lines and all(d.textlength(x, font=f) <= width for x in ls):
            # Balance the lines so no single word is left dangling.
            w = width
            while w > width * .5 and len(wrap(d, text, f, w - 10)) == len(ls): w -= 10
            return f, wrap(d, text, f, w), s
    raise SystemExit(f"headline does not fit: {text}")

def draw(p, out):
    bg, hc, bc, ac = PAL[(p["n"] - 1) % len(PAL)]
    im = Image.new("RGB", (W, H), bg); d = ImageDraw.Draw(im); y = 96
    if p.get("photo"):
        ph = 600
        ph_im = Image.open(os.path.join(ROOT, "assets", p["photo"])).convert("RGB")
        x0, y0, x1, y1 = p["crop"]; h = (x1 - x0) * ph / W
        im.paste(ph_im.crop((x0, y0, x1, int(y0 + h))).resize((W, ph), Image.LANCZOS), (0, 0)); y = ph + 58
    f, ls, s = fit(d, p["headline"], HEAD, W - 2 * M, range(100 if not p.get("photo") else 80, 51, -2), 5 if not p.get("photo") else 3)
    pts = p["points"]; short = len(pts) > 5
    bottom = H - 130
    for ps in range(50, 33, -2):
        bf = font(BODY, ps); rows = [wrap(d, t, bf, (W - 2 * M - 74) if not short else 340) for t in pts]
        lh = int(ps * 1.28); gap = int(ps * .62)
        n = rows if not short else rows[:(len(rows) + 1) // 2]
        need = sum(len(r) * lh + gap for r in n)
        head_h = len(ls) * int(s * 1.16) + 82
        if y + head_h + need <= bottom: break
    else: raise SystemExit(f"points do not fit: {p['slug']}")
    y += max(0, min(90, (bottom - (y + head_h + need)) // 3))
    for l in ls: d.text((M, y), l, font=f, fill=hc); y += int(s * 1.16)
    y += 28; d.line((M, y, M + 120, y), fill=ac, width=5); y += 54
    extra = min(34, max(0, (bottom - y - need)) // max(1, len(n)))
    top = y
    for i, r in enumerate(rows):
        x = M
        if short:
            half = (len(rows) + 1) // 2
            if i == half: y = top
            if i >= half: x = W // 2 + 10
        d.text((x, y), str(i + 1), font=font(HEAD, ps + 6), fill=ac)
        for l in r: d.text((x + 66, y), l, font=bf, fill=bc); y += lh
        y += gap + extra
    foot = font(BODY, 32); t = "wordandhope.com"
    d.text((M, H - 92), "Read the article", font=foot, fill=ac)
    d.text((W - M - d.textlength(t, font=foot), H - 92), t, font=foot, fill=bc)
    im.save(out)

if __name__ == "__main__":
    pins = json.load(open(os.path.join(ROOT, "pipeline", "pinterest", "article-pins.json"), encoding="utf-8"))["pins"]
    which, out = sys.argv[1], sys.argv[2]
    if which == "all":
        os.makedirs(out, exist_ok=True)
        for p in pins: draw(p, os.path.join(out, f"{p['n']:02d}-{p['slug'][:40]}.png"))
    else: draw(next(p for p in pins if p["n"] == int(which)), out)
