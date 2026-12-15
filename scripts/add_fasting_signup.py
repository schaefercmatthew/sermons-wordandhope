#!/usr/bin/env python3
"""Put the A Simple First Fast signup above the books block on the fasting articles. Safe to run twice."""
import re, sys
sys.path.insert(0, "scripts")
from build_pages import fasting_signup

SLUGS = ["jesus-assumes-you-will-fast"]
for s in SLUGS:
    p = f"articles/{s}.html"
    h = open(p, encoding="utf-8").read()
    h = re.sub(r"<!-- wh-signup -->.*?<!-- /wh-signup -->\n?", "", h, flags=re.S)
    assert '<section class="books"' in h, s
    h = h.replace('<section class="books"', fasting_signup() + '\n<section class="books"', 1)
    open(p, "w", encoding="utf-8").write(h)
    print("updated", p)
