"""Amazon books block shared by build_article.py and add_books.py.

Picks live in pipeline/books.json (drawn from the ACBC approved reading list and
the biblicalcounseling.com recommended books page). Links use Amazon search with
the Associates tracking ID, so they work without product IDs.
"""
import html
import json
import os

# Amazon Associates tracking ID: set once Matthew has one (leave blank until then).
AMAZON_TAG = "schaefer0e-20"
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



_DATA = json.load(open(os.path.join(os.path.dirname(__file__), "..", "pipeline", "books.json"), encoding="utf-8"))


def books_for(slug, tags=""):
    """Picks for an article: slug override first, then the first matching tag, then the default set."""
    if slug in _DATA["by_slug"]:
        return _DATA["by_slug"][slug]
    for t in [x.strip() for x in tags.split(",") if x.strip()]:
        if t in _DATA["by_tag"]:
            return _DATA["by_tag"][t]
    return _DATA["default"]
