#!/usr/bin/env python3
"""Add and refresh structured internal links on every sermon article page.

Idempotent (safe to re-run whenever new articles or topics are added):
1. Adds/updates the top breadcrumb linking to /library and the article's topic hub.
2. Adds/updates a <!-- wh-related --> block before the author card with:
   - A topic-matched next-step resource box (workbook, printable, fasting book,
     pastor's planner, classics, or counseling).
   - 4 related articles from the same series/topic (rotated deterministically
     so link equity is distributed evenly across all articles in a topic).
   - A direct link to the topic hub and /library.
3. Ensures the author bio card includes natural links to /counseling,
   /printables, and /contact.

Usage: python3 scripts/link_articles.py [articles/slug.html ...]
"""
import glob
import html
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
esc = html.escape

ARTICLES_LIST = json.load(open(os.path.join(ROOT, "articles-data.json"), encoding="utf-8"))["articles"]
ARTICLES = {a["slug"]: a for a in ARTICLES_LIST}
TOPICS_DATA = json.load(open(os.path.join(ROOT, "pipeline/topics.json"), encoding="utf-8"))
ALL_TOPICS = TOPICS_DATA["topics"] + [TOPICS_DATA["pastors"]]

# Map each article slug -> its primary topic dict
SLUG_TO_TOPIC = {}
for t in ALL_TOPICS:
    for s in t["articles"]:
        SLUG_TO_TOPIC.setdefault(s, t)

# Topic-matched next-step resource callouts (zero em-dashes, plain pastoral voice)
TOPIC_NEXT_STEPS = {
    "anxiety-and-waiting": {
        "kicker": "Next step for anxious days",
        "heading": "Walk through 30 days in Scripture",
        "body": "If you want a steady daily guide for anxiety, discouragement, and waiting, see the 30-Day Biblical Anxiety Workbook (Steadfast in the Valley and Rooted in Peace). You can also start free with the one-page Philippians 4 worksheet.",
        "primary": ("/anxiety-workbook/", "See the 30-day workbook"),
        "secondary": [
            ("/anxiety-printable", "Free Philippians 4 printable"),
            ("/counseling", "Biblical counseling"),
        ],
    },
    "envy-and-contentment": {
        "kicker": "Free Bible study sheet",
        "heading": "My Portion: a one-page guide through Psalm 73",
        "body": "Work through envy and contentment with your Bible open using the free Psalm 73 printable, or go deeper over a full month with the 30-day workbook.",
        "primary": ("/psalm-73-printable", "Get the free Psalm 73 sheet"),
        "secondary": [
            ("/anxiety-workbook/", "30-day workbook"),
            ("/printables", "All free printables"),
        ],
    },
    "sin-and-repentance": {
        "kicker": "Free confession guide",
        "heading": "Coming Back to God: praying through Psalm 51",
        "body": "If you need a quiet page to confess sin honestly and return to Christ, start with the free Psalm 51 printable. If you want someone to walk with you personally, online biblical counseling is free on a donation basis.",
        "primary": ("/psalm-51-printable", "Get the free Psalm 51 sheet"),
        "secondary": [
            ("/counseling", "About biblical counseling"),
            ("/printables", "All free printables"),
        ],
    },
    "prayer-and-worship": {
        "kicker": "Free prayer guide",
        "heading": "Praying the Psalms for a Week",
        "body": "Put this into practice with seven psalms, one for each day of the week, and two simple ways to pray them back to God.",
        "primary": ("/praying-the-psalms-printable", "Get the 7-day Psalms guide"),
        "secondary": [
            ("/fasting-printable", "Free fasting guide"),
            ("/fasting-book/", "The fasting book"),
        ],
    },
    "knowing-christ": {
        "kicker": "Free Bible study sheet",
        "heading": "Gain and Loss: knowing Christ in Philippians 3",
        "body": "Set what you count as gain next to the surpassing worth of knowing Christ on one printable page, or read Augustine's Confessions retold in plain English.",
        "primary": ("/philippians-3-printable", "Get the Philippians 3 sheet"),
        "secondary": [
            ("/classics/", "Classics of the Faith"),
            ("/printables", "All free printables"),
        ],
    },
    "marriage": {
        "kicker": "Free printable for couples",
        "heading": "Weekly Marriage Check-In",
        "body": "A one-page sheet for husbands and wives to sit down together once a week for 15 to 20 minutes: thankful, honest, and ready to serve each other.",
        "primary": ("/marriage-checkin", "See the Weekly Marriage Check-In"),
        "secondary": [
            ("/counseling", "Biblical counseling"),
            ("/printables", "All free printables"),
        ],
    },
    "pastors": {
        "kicker": "For pastors",
        "heading": "The Pastor's Planner 2027",
        "body": "A 154-page linked digital planner for GoodNotes and PDF apps with facing sermon prep pages, a pastoral care log, a prayer list, and quarterly check-ins.",
        "primary": ("/pastors-planner-2027/", "See the Pastor's Planner"),
        "secondary": [
            ("/pastors-planner-2027/#free-sample", "Try a free sample"),
            ("/topics/pastors", "All articles for pastors"),
        ],
    },
}

SLUG_OVERRIDES = {
    "jesus-assumes-you-will-fast": {
        "kicker": "Go deeper on fasting",
        "heading": "The Overlooked Spiritual Discipline: Fasting",
        "body": "Ready to put Matthew 6 into practice? Grab the free one-page guide to planning your first fast, or read my short biblical primer on fasting.",
        "primary": ("/fasting-book/", "See the fasting book"),
        "secondary": [
            ("/fasting-printable", "Free guide to your first fast"),
            ("/topics/prayer-and-worship", "Prayer & worship articles"),
        ],
    },
}

AUTHOR_BIO_EXTRA = (
    ' He also offers free online <a href="/counseling">biblical counseling</a> on a donation basis, '
    'along with <a href="/printables">free Bible printables</a> and <a href="/contact">pastoral answers</a>.'
)


def pick_related(slug, topic, count=4):
    """Choose up to `count` closely related articles, balancing inbound links across the topic."""
    current = ARTICLES.get(slug, {})
    picked = []
    seen = {slug}

    # 1. If in a named series, link the next part first, then adjacent/other series parts.
    series_key = current.get("series")
    if series_key:
        parts = sorted(
            (a for a in ARTICLES_LIST if a.get("series") == series_key),
            key=lambda a: a.get("series_part", 0),
        )
        cur_part = current.get("series_part", 0)
        ordered = [a for a in parts if a.get("series_part", 0) > cur_part] + [
            a for a in parts if a.get("series_part", 0) < cur_part
        ]
        for a in ordered:
            if a["slug"] not in seen and len(picked) < count:
                picked.append(a)
                seen.add(a["slug"])

    # 2. Fill remaining slots by rotating through the topic's article list starting right after `slug`,
    #    so every article in the topic gets balanced inbound links.
    t_slugs = topic["articles"]
    if slug in t_slugs:
        idx = t_slugs.index(slug)
        rotated = t_slugs[idx + 1 :] + t_slugs[:idx]
    else:
        rotated = list(t_slugs)

    for s in rotated:
        if s not in seen and s in ARTICLES and len(picked) < count:
            picked.append(ARTICLES[s])
            seen.add(s)

    # 3. For small topics (like Marriage or Pastors with 2-3 articles), top up with complementary articles.
    if len(picked) < count:
        fallback_topic_map = {
            "marriage": "sin-and-repentance",
            "pastors": "knowing-christ",
        }
        fb_slug = fallback_topic_map.get(topic["slug"], "anxiety-and-waiting")
        fb_topic = next((t for t in ALL_TOPICS if t["slug"] == fb_slug), None)
        if fb_topic:
            for s in fb_topic["articles"]:
                if s not in seen and s in ARTICLES and len(picked) < count:
                    picked.append(ARTICLES[s])
                    seen.add(s)

    return picked


def topic_phrase(name):
    return name.lower().replace("christ", "Christ")


def build_related_html(slug, topic):
    step = SLUG_OVERRIDES.get(slug) or TOPIC_NEXT_STEPS[topic["slug"]]
    p_href, p_label = step["primary"]
    sec_html = ""
    if step["secondary"]:
        s_href, s_label = step["secondary"][0]
        sec_html = f' <a class="btn-link" href="{s_href}">{esc(s_label)}</a>'
    related = pick_related(slug, topic, count=3)
    rows = "".join(
        f'<a class="row" href="/{a["slug"]}.html">'
        f'<span>{esc(a["title"])}</span>'
        f'<span class="row-ref">{esc(a["scripture"])}</span></a>\n'
        for a in related
    )
    return f'''<!-- wh-related -->
<section class="related-block" aria-label="Related resources and articles">
  <p class="kicker">Keep reading</p>
  <h2 class="related-title">More on {esc(topic_phrase(topic["name"]))}</h2>
  <div class="rows">
{rows}  </div>
  <div class="next-resource">
    <p class="next-resource-copy"><strong>{esc(step["heading"])}.</strong> {esc(step["body"])}</p>
    <div class="next-resource-links">
      <a class="btn" href="{p_href}">{esc(p_label)}</a>{sec_html}
    </div>
  </div>
  <p class="more"><a href="/topics/{topic["slug"]}">All articles on {esc(topic_phrase(topic["name"]))}</a> &nbsp;&middot;&nbsp; <a href="/library">All articles</a></p>
</section>
<!-- /wh-related -->'''


def link_article(filepath):
    slug = os.path.splitext(os.path.basename(filepath))[0]
    topic = SLUG_TO_TOPIC.get(slug)
    if not topic:
        return False

    src = open(filepath, encoding="utf-8").read()
    out = src

    # 1. Top breadcrumb: replace existing top-back-link or insert right after <main>
    crumb = (
        f'<div class="top-back-link">'
        f'<a href="/library">&larr; All articles</a>'
        f'<span class="crumb-sep">&middot;</span>'
        f'<a href="/topics/{topic["slug"]}">{esc(topic["name"])}</a>'
        f'</div>'
    )
    if re.search(r'<div class="top-back-link">.*?</div>', out, re.S):
        out = re.sub(r'<div class="top-back-link">.*?</div>', crumb, out, count=1, flags=re.S)
    else:
        out = re.sub(r'(<main(?:\s+id="main")?>\s*)', r'\1' + crumb + '\n\n  ', out, count=1)

    # 2. Related articles & next-step resource block right before <section class="author">
    rel_block = build_related_html(slug, topic)
    if "<!-- wh-related -->" in out:
        out = re.sub(r'<!-- wh-related -->.*?<!-- /wh-related -->', lambda m: rel_block, out, count=1, flags=re.S)
    else:
        out = re.sub(r'(\s*<section class="author">)', "\n\n" + rel_block + r'\1', out, count=1)

    # 3. Enrich author bio card cleanly once
    if '/counseling">biblical counseling</a>' not in out:
        out = re.sub(
            r'(<p class="bio">)(.*?)(</p>)',
            lambda m: m.group(1) + m.group(2).rstrip() + AUTHOR_BIO_EXTRA + m.group(3),
            out,
            count=1,
            flags=re.S,
        )

    if out != src:
        open(filepath, "w", encoding="utf-8").write(out)
        return True
    return False


if __name__ == "__main__":
    targets = sys.argv[1:] or sorted(glob.glob(os.path.join(ROOT, "articles/*.html")))
    changed = 0
    for f in targets:
        if link_article(f):
            changed += 1
    print(f"Updated internal links in {changed}/{len(targets)} articles.")
