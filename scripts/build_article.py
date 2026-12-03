#!/usr/bin/env python3
"""Fill article-template.html from a metadata JSON and a body HTML file.

Usage: build_article.py META.json BODY.html OUT.html
META keys: title, description, slug, image_base (or image_local: true for a generated verse card), date_iso, hero_alt, hero_caption, kicker, deck,
           sermon_title, scripture, sermon_date, sermonaudio_url,
           books (optional list of {title, author, why, asin or query})
"""
import datetime
import html
import json
import sys

meta = json.load(open(sys.argv[1], encoding="utf-8"))
body = open(sys.argv[2], encoding="utf-8").read().strip()
tpl = open("article-template.html", encoding="utf-8").read()

# Amazon Associates tracking ID: set once Matthew has one (leave blank until then).
AMAZON_TAG = ""
OWN_BOOK = {"title": "The Overlooked Spiritual Discipline: Fasting", "author": "Matthew Schaefer",
            "why": "My own book on a discipline most of us skip, and what Scripture says it is for.",
            "query": "The Overlooked Spiritual Discipline Fasting Matthew Schaefer"}


def amazon_url(book):
    base = ("https://www.amazon.com/dp/" + book["asin"]) if book.get("asin") \
        else "https://www.amazon.com/s?k=" + book["query"].replace(" ", "+")
    if AMAZON_TAG:
        base += ("&" if "?" in base else "?") + "tag=" + AMAZON_TAG
    return base


def books_block(books):
    """End-of-article 'Books worth reading' block. books: list of {title, author, why, asin|query}."""
    items = list(books)
    if not any(b["title"] == OWN_BOOK["title"] for b in items):
        items.append(OWN_BOOK)
    lis = "".join(
        '<li><a href="{u}" target="_blank" rel="sponsored noopener noreferrer">{t}</a>'
        '<span class="book-by">{a}</span><span class="book-why">{w}</span></li>'.format(
            u=amazon_url(b), t=html.escape(b["title"]), a=html.escape(b["author"]), w=html.escape(b["why"]))
        for b in items)
    return ('<section class="books" aria-labelledby="books-h">\n'
            '    <h2 id="books-h">Books Worth Reading</h2>\n'
            '    <p class="books-intro">If this passage has stayed with you, these will take you further.</p>\n'
            '    <ul class="book-list">' + lis + '</ul>\n'
            '    <p class="affiliate">As an Amazon Associate I earn from qualifying purchases.</p>\n'
            '  </section>')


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
out = tpl.replace("{{ARTICLE_BODY_HTML}}", body).replace("{{BOOKS_BLOCK}}", books_block(meta.get("books", [])))
for k, v in vals.items():
    out = out.replace("{{" + k + "}}", v)
left = [x for x in __import__("re").findall(r"\{\{[A-Z_]+\}\}", out)]
if left:
    sys.exit(f"unfilled placeholders: {left}")
open(sys.argv[3], "w", encoding="utf-8").write(out)
print("wrote", sys.argv[3])
