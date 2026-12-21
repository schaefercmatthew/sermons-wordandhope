#!/usr/bin/env python3
"""Fill article-template.html from a metadata JSON and a body HTML file.

Usage: build_article.py META.json BODY.html OUT.html
META keys: title, description, slug, image_base (or image_local: true for a generated verse card), date_iso, hero_alt, hero_caption, kicker, deck,
           sermon_title, scripture, sermon_date, sermonaudio_url,
           books (optional list of {title, author, why, asin})
           inline_images (list of {image_base, alt, caption?}); the body places each with a <!--IMG:1--> marker (1-based)
"""
import datetime
import html
import json
import sys


meta = json.load(open(sys.argv[1], encoding="utf-8"))
body = open(sys.argv[2], encoding="utf-8").read().strip()
tpl = open("article-template.html", encoding="utf-8").read()

from books import books_block, books_for  # noqa: E402

esc = lambda s: html.escape(s, quote=True)
vals = {
    "ARTICLE_TITLE": esc(meta["title"]),
    "ARTICLE_DESCRIPTION": esc(meta["description"]),
    "ARTICLE_SLUG": meta["slug"],
    "HERO_IMAGE_URL": ("https://www.wordandhope.com/assets/heroes/" + meta["slug"] + ".png") if meta.get("image_local")
                      else meta["image_base"] + "?auto=format&fit=crop&w=1600&q=80",
    "DATE_ISO": meta["date_iso"],
    "HERO_IMAGE_ALT": esc(meta["hero_alt"]),
    "HERO_CAPTION": meta["hero_caption"],
    "KICKER": meta["kicker"],
    "DECK": esc(meta["deck"]),
    "SERMON_TITLE": esc(meta["sermon_title"]),
    "SCRIPTURE_REFERENCE": esc(meta["scripture"]),
    "SERMON_DATE": esc(meta["sermon_date"]),
    "SERMONAUDIO_URL": meta["sermonaudio_url"],
    "CURRENT_YEAR": str(datetime.date.today().year),
}
import re as _re
for _n, _im in enumerate(meta.get("inline_images", []), 1):
    _cap = f"\n<figcaption>{_im['caption']}</figcaption>" if _im.get("caption") else ""
    _fig = (f'<figure class="inline-img">\n<img src="{_im["image_base"]}?auto=format&fit=crop&w=900&q=80" '
            f'alt="{esc(_im["alt"])}" loading="lazy">{_cap}\n</figure>')
    if f"<!--IMG:{_n}-->" not in body:
        sys.exit(f"body has no <!--IMG:{_n}--> marker for inline_images[{_n-1}]")
    body = body.replace(f"<!--IMG:{_n}-->", _fig)
if _re.search(r"<!--IMG:\d+-->", body):
    sys.exit("body has an <!--IMG:n--> marker with no matching inline_images entry")
out = tpl.replace("{{ARTICLE_BODY_HTML}}", body).replace("{{BOOKS_BLOCK}}", books_block(meta["books"] if meta.get("books") else books_for(meta["slug"], ", ".join(meta["tags"]) if isinstance(meta.get("tags"), list) else meta.get("tags", ""))))
for k, v in vals.items():
    out = out.replace("{{" + k + "}}", v)
if not meta.get("sermonaudio_url"):
    # Not drawn from a recorded sermon: drop the "Rather Listen?" box instead of showing an empty one.
    out = __import__("re").sub(r'\n\s*<hr class="rule">\s*<section>\s*<h2>Rather Listen\?</h2>.*?</section>', "", out, count=1, flags=__import__("re").S)
left = [x for x in __import__("re").findall(r"\{\{[A-Z_]+\}\}", out)]
if left:
    sys.exit(f"unfilled placeholders: {left}")
open(sys.argv[3], "w", encoding="utf-8").write(out)
print("wrote", sys.argv[3])
