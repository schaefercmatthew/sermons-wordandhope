"""Amazon books block shared by build_article.py and add_books.py.

Picks live in pipeline/books.json (drawn from the ACBC approved reading list and
the biblicalcounseling.com recommended books page). Every link goes to the exact book (verified on Amazon) with
the Associates tracking ID.
"""
import html
import json
import os

# Amazon Associates tracking ID.
AMAZON_TAG = "schaefer0e-20"
OWN_BOOK = {"title": "The Overlooked Spiritual Discipline: Fasting", "author": "Matthew Schaefer",
            "why": "My own book on a discipline most of us skip, and what Scripture says it is for.",
            "asin": "B09KNCWZH7"}


def amazon_url(book):
    """Link straight to the exact book. Every book must carry a verified ASIN."""
    url = "https://www.amazon.com/dp/" + book["asin"]
    return url + "?tag=" + AMAZON_TAG if AMAZON_TAG else url


def cover_url(book):
    """Small cover straight from Amazon's own image server (about 160px tall)."""
    return "https://m.media-amazon.com/images/P/" + book["asin"] + ".01._SL160_.jpg"


def books_block(books):
    """End-of-article 'Books Worth Reading' block: covers side by side, each linking to Amazon."""
    items = list(books)
    cells = "".join(
        '<li><a class="book-cover" href="{u}" target="_blank" rel="sponsored noopener noreferrer">'
        '<img src="{img}" alt="{alt}" width="107" height="160" loading="lazy"></a>'
        '<a class="book-title" href="{u}" target="_blank" rel="sponsored noopener noreferrer">{t}</a>'
        '<span class="book-by">{a}</span></li>'.format(
            u=amazon_url(b), img=cover_url(b), alt=html.escape("Cover of " + b["title"]),
            t=html.escape(b["title"]), a=html.escape(b["author"]))
        for b in items)
    return ('<section class="books" aria-labelledby="books-h">\n'
            '    <h2 id="books-h">Books Worth Reading</h2>\n'
            '    <p class="books-intro">If this passage has stayed with you, these will take you further.</p>\n'
            '    <ul class="book-grid">' + cells + '</ul>\n'
            '    <p class="affiliate">As an Amazon Associate I earn from qualifying purchases.</p>\n'
            '  </section>')


_DATA = json.load(open(os.path.join(os.path.dirname(__file__), "..", "pipeline", "books.json"), encoding="utf-8"))


def books_for(slug, tags=""):
    """Picks for an article: slug override first, then the first matching tag, then the default set.
    Only appends Matthew's fasting book when the article is about fasting or prayer."""
    if slug in _DATA["by_slug"]:
        picks = list(_DATA["by_slug"][slug])
    else:
        picks = None
        for t in [x.strip() for x in tags.split(",") if x.strip()]:
            if t in _DATA["by_tag"]:
                picks = list(_DATA["by_tag"][t])
                break
        if picks is None:
            picks = list(_DATA["default"])
    low = (slug + " " + tags).lower()
    if any(k in low for k in ("fast", "prayer", "praying")) and not any(b["title"] == OWN_BOOK["title"] for b in picks):
        picks.append(OWN_BOOK)
    return picks
