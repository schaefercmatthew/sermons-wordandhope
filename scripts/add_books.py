#!/usr/bin/env python3
"""Insert (or refresh) the Books Worth Reading block in every article.

Picks come from pipeline/books.json by slug, then by the article's first matching tag,
then the default set. Safe to re-run: an existing block is replaced.
"""
import glob, json, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
from books import books_block, books_for

arts = {a["slug"]: a for a in json.load(open("articles-data.json", encoding="utf-8"))["articles"]}
BLOCK = re.compile(r'<section class="books".*?</section>\n*\s*', re.S)
for f in sorted(glob.glob("articles/*.html")):
    slug = os.path.basename(f)[:-5]
    a = arts.get(slug, {})
    block = books_block(books_for(slug, a.get("tags", "")))
    s = open(f, encoding="utf-8").read()
    s = BLOCK.sub("", s)
    if '<!-- wh-related -->' in s:
        s = s.replace('<!-- wh-related -->', block + '\n\n<!-- wh-related -->', 1)
    elif '<section class="author">' in s:
        s = s.replace('<section class="author">', block + '\n\n  <section class="author">', 1)
    else:
        print("no anchor:", f); continue
    open(f, "w", encoding="utf-8").write(s)
print("done")
