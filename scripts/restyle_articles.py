#!/usr/bin/env python3
"""Give article pages the same look as the hub pages (Workbook direction, Dec 2026).

Copies the shared header and footer from pages/home.html (run scripts/build_pages.py first),
swaps in the current fonts and stylesheet links, points the back link at the library, and
re-renders any free-printable signup block from build_pages.py so it matches the hub pages.
Safe to run again. Also applied to article-template.html so new articles come out the same way.

Usage: restyle_articles.py [file ...]   (default: article-template.html and articles/*.html)
"""
import glob, re, sys

sys.path.insert(0, "scripts")
from build_pages import CSS_V, FONTS, MARRIAGE_ENDPOINT, FASTING_ENDPOINT, signup_block, marriage_signup, fasting_signup  # noqa: E402

home = open("pages/home.html", encoding="utf-8").read()
HEADER = re.search(r'<a class="skip-link"[^>]*>.*?</a>\s*<header class="site">.*?</header>', home, re.S).group(0)
FOOTER = re.search(r'<footer class="site">.*?</footer>', home, re.S).group(0)
CSS = f'''<link rel="stylesheet" href="/assets/base.css?v={CSS_V}">
<link rel="stylesheet" href="/assets/hub.css?v={CSS_V}">
<link rel="stylesheet" href="/assets/article.css?v={CSS_V}">'''


def restyle(s):
    s, n = re.subn(r'<link href="https://fonts\.googleapis\.com/css2[^"]*" rel="stylesheet">', lambda m: FONTS, s, count=1)
    assert n == 1, "no font link"
    s, n = re.subn(r'(?:<link rel="stylesheet" href="/assets/(?:base|hub|article)\.css[^"]*">\s*)+',
                   lambda m: CSS + "\n", s, count=1)
    assert n == 1, "no stylesheet links"
    s, n = re.subn(r'(?:<a class="skip-link"[^>]*>.*?</a>\s*)?<header class="site">.*?</header>', lambda m: HEADER, s, count=1, flags=re.S)
    assert n == 1, "no header"
    s = re.sub(r'<main(?:\s+id="main")?>', '<main id="main">', s, count=1)
    s, n = re.subn(r'<footer class="site">.*?</footer>', lambda m: FOOTER, s, count=1, flags=re.S)
    assert n == 1, "no footer"
    s = re.sub(r'(<div class="top-back-link">\s*<a href=")/(">)&larr; All Articles', r'\1/library\2&larr; All articles', s)

    def signup(m):
        block = m.group(0)
        if "Weekly Marriage Check-In" in block:
            return marriage_signup().rstrip("\n")
        if "A Simple First Fast" in block:
            return fasting_signup().rstrip("\n")
        return signup_block().rstrip("\n")
    s = re.sub(r"<!-- wh-signup -->.*?<!-- /wh-signup -->", signup, s, flags=re.S)
    return s


if __name__ == "__main__":
    files = sys.argv[1:] or ["article-template.html"] + sorted(glob.glob("articles/*.html"))
    for f in files:
        s = open(f, encoding="utf-8").read()
        t = restyle(s)
        if t != s:
            open(f, "w", encoding="utf-8").write(t)
            print("restyled", f)
