#!/usr/bin/env python3
"""Put the Weekly Marriage Check-In signup above the books block on the marriage articles. Safe to run twice."""
import re, sys
sys.path.insert(0, "scripts")
from build_pages import marriage_signup

SLUGS = ["malachi-2-10-16", "the-seventh-commandment", "love-respect-and-being-alone"]
for s in SLUGS:
    p = f"articles/{s}.html"
    h = open(p, encoding="utf-8").read()
    h = re.sub(r"<!-- wh-signup -->.*?<!-- /wh-signup -->\n?", "", h, flags=re.S)
    assert '<section class="books"' in h, s
    h = h.replace('<section class="books"', marriage_signup().replace("wh-email-marriage", "wh-email-marriage") + '\n<section class="books"', 1)
    open(p, "w", encoding="utf-8").write(h)
    print("updated", p)
