#!/usr/bin/env python3
"""Give article pages the same look as the hub pages (blue and gold, current logo).

Replaces each article's inline <style>, header, footer and author box with the
shared ones. Safe to run again: pages already on /assets/article.css are skipped.
Also applied to article-template.html so new articles come out the same way.

Usage: restyle_articles.py [file ...]   (default: article-template.html and articles/*.html)
"""
import glob, re, sys

home = open("pages/home.html", encoding="utf-8").read()
HEADER = re.search(r'<header class="site">.*?</header>', home, re.S).group(0)
FOOTER = re.search(r'<footer class="site">.*?</footer>', home, re.S).group(0)
AUTHOR = '''<section class="author">
    <div class="author-card">
      <img src="/assets/matthew.jpg" alt="Matthew Schaefer" width="84" height="84" loading="lazy">
      <div>
        <p class="name">Matthew Schaefer</p>
        <p class="role">Pastor, First Baptist Church of Wellston</p>
        <p class="bio">Matthew Schaefer serves as a pastor at First Baptist Church of Wellston, with a focus on preaching the Word, shepherding God's people, and helping believers grow in practical obedience to Christ. He is married and has four children, whom he and his wife homeschool.</p>
      </div>
    </div>
  </section>'''
LINKS = '''<link rel="stylesheet" href="/assets/base.css">
<link rel="stylesheet" href="/assets/hub.css">
<link rel="stylesheet" href="/assets/article.css?v=20261203c">'''

def restyle(s):
    if "/assets/article.css?v=20261203c" in s:
        return s
    s, n = re.subn(r"<style>.*?</style>", LINKS, s, count=1, flags=re.S)
    assert n == 1, "no <style> block"
    s, n = re.subn(r'<header class="site">.*?</header>', lambda m: HEADER, s, count=1, flags=re.S)
    assert n == 1, "no header"
    s = s.replace("<main>", "").replace("</main>", "")
    s = s.replace(HEADER, HEADER + "\n\n<main>", 1)
    s, n = re.subn(r'<footer class="site">.*?</footer>', lambda m: "</main>\n\n" + FOOTER, s, count=1, flags=re.S)
    assert n == 1, "no footer"
    s, n = re.subn(r'<section class="author">.*?</section>', lambda m: AUTHOR, s, count=1, flags=re.S)
    assert n == 1, "no author box"
    return s

if __name__ == "__main__":
    files = sys.argv[1:] or ["article-template.html"] + sorted(glob.glob("articles/*.html"))
    for f in files:
        s = open(f, encoding="utf-8").read()
        t = restyle(s)
        if t != s:
            open(f, "w", encoding="utf-8").write(t)
            print("restyled", f)
