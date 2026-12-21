#!/usr/bin/env python3
"""Build the static hub pages: home, topic pages, counseling, contact, partner, privacy.

Reads articles-data.json, pipeline/topics.json and pipeline/site-content.json.
Writes pages/{home,counseling,contact,partner,privacy}.html and
topics/<slug>.html (root-level files cannot be served by the catch-all Function,
so the Function maps /home, /contact, etc. to pages/). Safe to re-run; it never touches index.html
or articles/. Set SITE below when the site moves to the apex domain.
"""
import html, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.environ.get("SITE_URL", "https://www.wordandhope.com")
esc = html.escape

# Workbook direction (Dec 2026): Newsreader + IBM Plex Sans. Bump CSS_V when the stylesheets change.
CSS_V = "wb6"
FONTS = '<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600&family=Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,500;0,6..72,600;1,6..72,400;1,6..72,500&display=swap" rel="stylesheet">'

def topic_phrase(name):
    """Lowercase a topic name for inline prose while preserving proper nouns."""
    return name.lower().replace("christ", "Christ")

def load(p):
    return json.load(open(os.path.join(ROOT, p), encoding="utf-8"))

ARTICLES = {a["slug"]: a for a in load("articles-data.json")["articles"]}
TOPICS = load("pipeline/topics.json")
C = load("pipeline/site-content.json")
ALL_TOPICS = TOPICS["topics"]
SERIES = load("pipeline/series.json")

def ldjson(kind, name, path, extra_fields=None):
    d = {"@context": "https://schema.org", "@type": kind, "name": name, "url": SITE + path,
         "isPartOf": {"@type": "WebSite", "name": "Word and Hope", "url": SITE}}
    if extra_fields: d.update(extra_fields)
    return '<script type="application/ld+json">' + json.dumps(d) + '</script>'

def head(title, desc, path, extra=""):
    url = SITE + path
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Word and Hope">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{url}">
<meta name="twitter:card" content="summary">
<meta name="robots" content="index, follow">
<link rel="canonical" href="{url}">
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
{FONTS}
<link rel="stylesheet" href="/assets/base.css?v={CSS_V}">
<link rel="stylesheet" href="/assets/hub.css?v={CSS_V}">
{extra}
</head>
<body>
'''

HEADER = '''<a class="skip-link" href="#main">Skip to main content</a>
<header class="site">
  <div class="wrap site-head-row">
    <a class="brand" href="/" aria-label="Word and Hope home">Word and Hope</a>
    <nav class="primary" aria-label="Primary">
      <a href="/#topics">Topics</a>
      <a href="/library">Articles</a>
      <a href="/classics/">Classics</a>
      <a href="/printables">Printables</a>
      <a href="/topics/pastors">For Pastors</a>
      <a href="/counseling">Counseling</a>
      <a href="/contact">Contact</a>
    </nav>
  </div>
</header>
<main id="main">
'''

def footer():
    return f'''</main>
<footer class="site">
  <div class="wrap">
    <div class="foot-grid">
      <div>
        <p class="foot-brand">Word and Hope</p>
        <p class="foot-desc">Bible-based articles, printables, and pastoral answers from Matthew Schaefer, pastor at First Baptist Church of Wellston.</p>
        <p class="foot-contact"><a href="mailto:{C["site"]["email"]}">{C["site"]["email"]}</a></p>
      </div>
      <div>
        <h3 class="foot-h">Read</h3>
        <ul class="foot-list">
          <li><a href="/library">All articles</a></li>
          <li><a href="/classics/">Classics of the Faith</a></li>
          <li><a href="/printables">Free printables</a></li>
        </ul>
      </div>
      <div>
        <h3 class="foot-h">Books &amp; Ministry</h3>
        <ul class="foot-list">
          <li><a href="/anxiety-workbook/">Anxiety Workbook</a></li>
          <li><a href="/pastors-planner-2027/">Pastor&rsquo;s Planner 2027</a></li>
          <li><a href="/fasting-book/">The fasting book</a></li>
          <li><a href="/partner">Support this ministry</a></li>
        </ul>
      </div>
    </div>
    <div class="foot-bottom">
      <span>&copy; Word and Hope &middot; <a href="/privacy">Privacy</a> &middot; <a href="/terms">Terms</a> &middot; <a href="/cookies">Cookies</a> &middot; <a href="/refunds">Refunds</a></span>
      <span>Scripture quotations are from the ESV&reg;</span>
    </div>
  </div>
</footer>
</body>
</html>
'''

def card(a):
    return f'''<a class="acard" href="/{a["slug"]}.html">
  <span class="acard-img" style="background-image:url('{a["image"]}')" role="presentation"></span>
  <span class="acard-ref">{esc(a["scripture"])}</span>
  <span class="acard-title">{esc(a["title"])}</span>
  <span class="acard-excerpt">{esc(a["excerpt"])}</span>
</a>
'''

def series_card(key, parts):
    """One card for a whole series, linking to its first part."""
    first, s = parts[0], SERIES[key]
    return card(dict(first, title=s["title"], excerpt=s["excerpt"],
                     scripture=f'{len(parts)}-part series \u00b7 {first["scripture"]}'))

def latest_items(n=6):
    """Newest first, as dicts. A series takes one slot, however many parts it has."""
    items, seen = [], set()
    for a in sorted(ARTICLES.values(), key=lambda a: a["date"], reverse=True):
        key = a.get("series")
        if not key:
            items.append(a)
        elif key not in seen:
            seen.add(key)
            parts = sorted((x for x in ARTICLES.values() if x.get("series") == key), key=lambda x: x["series_part"])
            if len(parts) > 1:
                first, sr = parts[0], SERIES[key]
                items.append(dict(first, title=sr["title"], excerpt=sr["excerpt"],
                                  scripture=f'{len(parts)}-part series \u00b7 {first["scripture"]}'))
            else:
                items.append(a)
    return items[:n]

def latest_cards(n=6):
    return "".join(card(a) for a in latest_items(n))

def big(url, w=1400):
    """Same Unsplash photo, larger crop."""
    return url.replace("w=900", f"w={w}")

def topic_cards(topics, small=False):
    return f'<div class="tcards{" small" if small else ""}">' + "".join(
        f'<a class="tcard" href="/topics/{t["slug"]}">'
        f'<img src="{ARTICLES[t["articles"][0]]["image"]}" alt="" loading="lazy" width="900" height="600">'
        f'<span class="tcard-in">'
        f'<span class="tcard-name">{esc(t["name"])}</span>'
        f'<span class="tcard-short">{esc(t["short"])}</span></span></a>'
        for t in topics) + "</div>"

def write(path, content):
    full = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    open(full, "w", encoding="utf-8").write(content)

def paras(items):
    return "".join(f"<p>{esc(p)}</p>" for p in items)

def page(path, title, desc, body, extra=""):
    write(path + ".html" if not path.endswith(".html") else path,
          head(title, desc, "/" + path.replace(".html", "").replace("home", "").lstrip("/"), extra) + HEADER + body + footer())

# ---------------- Home ----------------
SIGNUP_V = "lib2"
# One MailerLite form and one welcome email serve every printable. The email links to the unlisted /free-library page.
LIB_ASK = "Enter your email and I will send you the link to my free printable library, which includes this one."

def signup_block(kicker="Free printable", title="Anxiety and Philippians 4",
                 desc="One sheet, front and back, with five short steps and room to write out your answers. " + LIB_ASK,
                 endpoint=None, uid="wh-email", also="", sid="free-printable", button="Email me the free library link"):
    ep = f' data-endpoint="{endpoint}"' if endpoint else ""
    cid = f"{uid}-consent"
    fid = f"{uid}-fine"
    return f'''<!-- wh-signup -->
<link rel="stylesheet" href="/assets/signup.css?v={CSS_V}">
<section class="wh-signup" id="{sid}"{ep}><div class="wh-in">
<div class="wh-copy">
<p class="wh-kicker">{kicker}</p>
<h2>{title}</h2>
<p>{desc}</p>
</div>
<div class="wh-act">
<form novalidate>
<div class="wh-fields"><label for="{uid}" class="sr-only">Email address</label><input id="{uid}" type="email" required placeholder="Your email address" autocomplete="email" aria-describedby="{fid}"><button type="submit">{button}</button></div>
<label class="wh-consent" for="{cid}"><input id="{cid}" type="checkbox" required><span>I agree to receive the requested free resources and occasional emails from Word and Hope, and I have read the <a href="/privacy">Privacy Policy</a>.</span></label>
</form>
<p class="wh-msg" role="status" aria-live="polite"></p>
<p class="wh-fine" id="{fid}">We collect only your email address. You will be asked to confirm it, and you can unsubscribe any time.</p>{also}
</div>
</div></section>
<script src="/assets/signup.js?v={SIGNUP_V}" defer></script>
<!-- /wh-signup -->
'''

MARRIAGE_ENDPOINT = "https://assets.mailerlite.com/jsonp/2843084/forms/206322052989191866/subscribe"

def marriage_signup(sid="free-printable"):
    return signup_block("Free printable", "Weekly Marriage Check-In",
        "One page for the two of you, about 15 to 20 minutes a week. " + LIB_ASK,
        None, "wh-email-marriage", sid=sid)

FASTING_ENDPOINT = "https://assets.mailerlite.com/jsonp/2843084/forms/206961548384536301/subscribe"

def fasting_signup(sid="free-printable"):
    return signup_block("Free printable", "A Simple First Fast",
        "A one-page guide to planning a fast from Matthew 6, with room to write. " + LIB_ASK,
        None, "wh-email-fasting", sid=sid,
        also='<p class="wh-also">More free printables: <a href="/printables">see them all</a></p>')

PLANNER_SAMPLE_ENDPOINT = "https://assets.mailerlite.com/jsonp/2843084/forms/207132074914612335/subscribe"

def planner_sample_signup(sid="free-sample"):
    """Free five-page sample of the Pastor's Planner 2027 (PDF from scripts/make_planner_sample.py)."""
    return signup_block("Free sample", "Try five pages first",
        "The cover, Home, the first week of January, and its Sermon Prep page, with the tabs linked the same way as the full planner. Import it into GoodNotes or Notability and tap around. Enter your email and I will send it to you.",
        PLANNER_SAMPLE_ENDPOINT, "wh-email-planner-sample", sid=sid, button="Email me the free sample").replace(
        '<section class="wh-signup"', '<section class="wh-signup" data-ok="Almost there. Check your email and confirm your address, and the sample will follow."', 1)

# One free printable per topic (besides anxiety and marriage above). PDFs come from scripts/make_printables.py.
TOPIC_PRINTABLES = {
    "sin-and-repentance": dict(slug="psalm-51-confession", title="Coming Back to God", kicker="For coming back",
        endpoint="https://assets.mailerlite.com/jsonp/2843084/forms/206941442126382211/subscribe",
        short="Confession with Psalm 51. One page to work through alone with your Bible open.",
        desc="A guided page for confession with Psalm 51: asking for mercy, naming sin plainly, asking to be washed, and asking for a clean heart, with room to write under each."),
    "prayer-and-worship": dict(slug="praying-the-psalms-for-a-week", title="Praying the Psalms for a Week", kicker="For your prayers",
        endpoint="https://assets.mailerlite.com/jsonp/2843084/forms/206941442684224800/subscribe",
        short="Seven psalms, one for each day, and two simple ways to pray them back to God.",
        desc="A psalm for each day of the week, from praise in Psalm 145 to numbering our days in Psalm 90, with two simple ways to pray them and a line to write what you prayed."),
    "envy-and-contentment": dict(slug="psalm-73-my-portion", title="My Portion", kicker="For envious days",
        endpoint="https://assets.mailerlite.com/jsonp/2843084/forms/206941443187541502/subscribe",
        short="Envy and contentment in Psalm 73. One page with room to write.",
        desc="A guided page through Psalm 73, from envying those who seem to have it easy to seeing that God himself is your portion, with room to write your answers."),
    "knowing-christ": dict(slug="philippians-3-gain-and-loss", title="Gain and Loss", kicker="For pressing on",
        endpoint="https://assets.mailerlite.com/jsonp/2843084/forms/206941443689809596/subscribe",
        short="Knowing Christ in Philippians 3. One page with room to write.",
        desc="A guided page through Philippians 3: list what you count as gain, set it next to the surpassing worth of knowing Christ, and write one step forward."),
}

def topic_signup(topic_slug, sid="free-printable"):
    p = TOPIC_PRINTABLES[topic_slug]
    return signup_block("Free printable", p["title"],
        p["short"] + " " + LIB_ASK,
        None, "wh-email-" + p["slug"], sid=sid,
        also='<p class="wh-also">More free printables: <a href="/printables">see them all</a></p>')

HOME_HERO = "https://images.unsplash.com/photo-1624753366058-882c02233174?auto=format&fit=crop&w=1200&q=80"

def build_home():
    items = latest_items(4)
    top, rest = items[0], items[1:]
    rows = "".join(f'<a class="row" href="/{a["slug"]}.html"><span>{esc(a["title"])}</span>'
                   f'<span class="row-ref">{esc(a["scripture"])}</span></a>' for a in rest)
    also = '<p class="wh-also">The library also has a marriage check-in, prayer, and fasting printables. <a href="/printables">See them all</a></p>'
    body = f'''<section class="page-hero">
  <div class="wrap">
    <div class="ph-text">
      <p class="kicker">Sermons, printables, pastoral answers</p>
      <h1>Start with what you are facing.</h1>
      <p class="deck">Bible-based help from Word and Hope</p>
      <p class="hero-actions"><a class="btn" href="#topics">Browse by topic</a> <a class="btn-link" href="/library">All articles</a></p>
    </div>
    <figure class="ph-photo"><img src="{HOME_HERO}" alt="An open Bible on a light wooden table beside a potted plant" width="1200" height="1500"></figure>
  </div>
</section>

<section class="block band-forest" id="topics">
  <div class="wrap">
    <p class="kicker">Browse by topic</p>
    {topic_cards(ALL_TOPICS)}
    <p class="more"><a href="/topics/pastors">For pastors</a> &nbsp;&middot;&nbsp; <a href="/library">All articles</a> &nbsp;&middot;&nbsp; <a href="/anxiety-workbook/">30-day anxiety workbook</a> &nbsp;&middot;&nbsp; <a href="/printables">Free printables</a></p>
  </div>
</section>

<section class="block">
  <div class="wrap feature" style="flex-direction:row-reverse">
    <div class="feature-media"><a href="/classics/confessions/a-restless-heart/" tabindex="-1" aria-hidden="true"><img src="/classics/home-feature.webp" alt="Illustrated panel from Augustine's Confessions web comic" loading="lazy" width="1200" height="900"></a></div>
    <div class="feature-text">
      <p class="kicker">Classics of the Faith</p>
      <h2 class="block-h">Augustine&rsquo;s <em>Confessions</em>, retold</h2>
      <p>Great Christian books in plain modern English. We are starting with Augustine&rsquo;s <em>Confessions</em> as an illustrated web comic, free to read.</p>
      <p class="hero-actions"><a class="btn" href="/classics/confessions/a-restless-heart/">Read Episode 1</a> <a class="btn-link" href="/classics/">Classics of the Faith</a></p>
    </div>
  </div>
</section>

<section class="block band-sage">
  <div class="wrap latest">
    <div class="latest-media">
      <p class="kicker">Latest</p>
      <a href="/{top["slug"]}.html" tabindex="-1" aria-hidden="true"><img src="{big(top["image"], 1200)}" alt="Featured photo for {esc(top["title"])}" loading="lazy" width="1200" height="900"></a>
    </div>
    <div class="latest-text">
      <p class="latest-ref">{esc(top["scripture"])}</p>
      <a class="latest-title" href="/{top["slug"]}.html">{esc(top["title"])}</a>
      <p class="latest-excerpt">{esc(top["excerpt"])}</p>
      <div class="rows">{rows}</div>
      <p class="more"><a href="/library">See all articles</a></p>
    </div>
  </div>
</section>

<section class="block">
  <div class="wrap feature">
    <div class="feature-media"><a href="/pastors-planner-2027/" tabindex="-1" aria-hidden="true"><img src="/pastors-planner-2027/img/hero.jpg" alt="The Pastor's Planner 2027 digital ministry planner displayed on a tablet" loading="lazy" width="1600" height="1600"></a></div>
    <div class="feature-text">
      <p class="kicker">For pastors</p>
      <h2 class="block-h">Planning a year of ministry?</h2>
      <p>The Pastor&rsquo;s Planner 2027 is a digital planner built for pastors, with sermon prep, pastoral care, and calendar pages in one linked PDF.</p>
      <p class="hero-actions"><a class="btn" href="/pastors-planner-2027/">See the Pastor&rsquo;s Planner</a> <a class="btn-link" href="/topics/pastors">Articles for pastors</a></p>
    </div>
  </div>
</section>

{signup_block(also=also)}

<div class="wrap closing">
  <p>I am Matthew Schaefer, pastor at First Baptist Church of Wellston. These articles grow out of sermons I have preached. If you need to talk with someone, I offer free online biblical counseling, supported by optional donations.</p>
  <p class="hero-actions" style="margin:0;font-size:inherit"><a class="btn-link" href="/counseling">About counseling</a> <a class="btn-link" href="/anxiety-workbook/">Anxiety workbook</a> <a class="btn-link" href="/fasting-book/">My book on fasting</a></p>
</div>
'''
    write("pages/home.html", head("Word and Hope | Bible-Based Help for Hard Days",
        "Plain, Scripture-centered articles on anxiety, discouragement, sin, prayer, and knowing Christ. Written by pastor Matthew Schaefer.", "/",
        ldjson("WebSite", "Word and Hope", "/", {"description": "Bible-based articles and biblical counseling from pastor Matthew Schaefer.",
            "publisher": {"@type": "Person", "name": "Matthew Schaefer", "jobTitle": "Pastor", "affiliation": {"@type": "Organization", "name": "First Baptist Church of Wellston"}}})) + HEADER + body + footer())

# ---------------- Topics ----------------
# Search-facing titles and descriptions (the on-page H1 keeps the topic name).
TOPIC_SEO = {
    "anxiety-and-waiting": ("Bible Help for Anxiety and Discouragement", "Bible-based help when you are anxious, discouraged, or waiting on God. Articles on the Psalms and Philippians 4 from pastor Matthew Schaefer."),
    "envy-and-contentment": ("Envy and Contentment: What the Bible Says", "What Scripture says about envy, comparison, and idols, and how contentment becomes possible. Articles from pastor Matthew Schaefer."),
    "sin-and-repentance": ("Help with Sin and Repentance", "Honest, hopeful help when you know you have done wrong. Bible articles on confession, repentance, and obedience."),
    "prayer-and-worship": ("Bible Teaching on Prayer and Worship", "How to pray the Psalms, give thanks, and worship God as he is. Plain Bible articles from pastor Matthew Schaefer."),
    "knowing-christ": ("Knowing Christ, Identity, and Pressing On", "Who you are in Christ and how to keep going. Articles from a Philippians sermon series by pastor Matthew Schaefer."),
    "marriage": ("Bible-Based Help for Marriage", "What God says about covenant faithfulness in marriage and about divorce. Articles from pastor Matthew Schaefer."),
    "pastors": ("Articles for Pastors and Preachers", "Articles for pastors on how Scripture speaks to those who lead, plus the Pastor's Planner 2027 for planning a year of ministry."),
}

TOPIC_RESOURCE_LINKS = {
    "anxiety-and-waiting": [
        ("/anxiety-workbook/", "30-Day Biblical Anxiety Workbook"),
        ("/anxiety-printable", "Free Anxiety & Philippians 4 printable"),
        ("/counseling", "Free online biblical counseling"),
    ],
    "envy-and-contentment": [
        ("/psalm-73-printable", "Free Psalm 73 printable (My Portion)"),
        ("/anxiety-workbook/", "30-Day Biblical Anxiety Workbook"),
        ("/printables", "All free printables"),
    ],
    "sin-and-repentance": [
        ("/psalm-51-printable", "Free Psalm 51 confession sheet"),
        ("/counseling", "Free online biblical counseling"),
        ("/printables", "All free printables"),
    ],
    "prayer-and-worship": [
        ("/praying-the-psalms-printable", "Free 7-day Praying the Psalms guide"),
        ("/fasting-printable", "Free guide to your first fast"),
        ("/fasting-book/", "The fasting book"),
    ],
    "knowing-christ": [
        ("/philippians-3-printable", "Free Philippians 3 printable (Gain and Loss)"),
        ("/classics/", "Classics of the Faith: Augustine's Confessions"),
        ("/printables", "All free printables"),
    ],
    "marriage": [
        ("/marriage-checkin", "Free Weekly Marriage Check-In printable"),
        ("/counseling", "Free online biblical counseling"),
        ("/printables", "All free printables"),
    ],
    "pastors": [
        ("/pastors-planner-2027/", "Pastor's Planner 2027"),
        ("/classics/", "Classics of the Faith"),
        ("/counseling", "About biblical counseling"),
    ],
}

def build_topic(t, planner=False):
    arts = [ARTICLES[s] for s in t["articles"]]
    # Newest first, but a series stays together (dated by its newest part) and reads Part 1 onward.
    newest = {}
    for a in ARTICLES.values():
        if a.get("series"):
            newest[a["series"]] = max(a["date"], newest.get(a["series"], ""))
    arts.sort(key=lambda a: a.get("series_part", 0))
    arts.sort(key=lambda a: (newest.get(a.get("series"), a["date"]), a.get("series", "")), reverse=True)
    others = [x for x in ALL_TOPICS if x["slug"] != t["slug"]]
    extra_box = ""
    if planner:
        extra_box = '''<div class="callout"><h2>Pastor&rsquo;s Planner 2027</h2>
<p>A digital ministry planner for pastors. You can try a free five-page sample before you buy.</p>
<p><a class="btn" href="/pastors-planner-2027/">See the planner</a> <a class="btn-link" href="/pastors-planner-2027/#free-sample">Get the free sample</a></p></div>'''
    elif t["slug"] == "anxiety-and-waiting":
        extra_box = '''<div class="callout"><h2>30-Day Biblical Anxiety Workbook</h2>
<p>Thirty guided days in Scripture for anxiety, discouragement, and waiting. Available as <em>Steadfast in the Valley</em> and <em>Rooted in Peace</em>, with both the GoodNotes / iPad PDF and Print-Ready PDF included.</p>
<p class="hero-actions" style="margin:14px 0 0"><a class="btn" href="/anxiety-workbook/">See the workbook</a> <a class="btn-link" href="/anxiety-printable">Try the free Philippians 4 printable</a> <a class="btn-link" href="/counseling">Biblical counseling</a></p></div>'''
    res_links = TOPIC_RESOURCE_LINKS.get(t["slug"], [])
    res_row = ""
    if res_links:
        links_html = " &nbsp;&middot;&nbsp; ".join(f'<a href="{href}">{esc(label)}</a>' for href, label in res_links)
        res_row = f'<p class="more">Related resources: {links_html}</p>'
    ld = json.dumps({"@context":"https://schema.org","@type":"CollectionPage","name":t["name"],
        "url":f'{SITE}/topics/{t["slug"]}',"isPartOf":{"@type":"WebSite","name":"Word and Hope"}})
    body = f'''<section class="page-hero short">
  <div class="wrap">
    <div class="ph-text">
      <p class="kicker"><a href="/#topics">Topics</a></p>
      <h1>{esc(t["name"])}</h1>
      <p class="deck">{esc(t["intro"])}</p>
    </div>
    <figure class="ph-photo"><img src="{big(arts[0]["image"], 1200)}" alt="Topic header photograph for {esc(t["name"])}" width="1200" height="900"></figure>
  </div>
</section>
{extra_box and '<div class="wrap">'+extra_box+'</div>'}
<section class="block" style="padding-top:0">
  <div class="wrap">
    <p class="kicker">Articles</p>
    <div class="agrid">{"".join(card(a) for a in arts)}</div>
    {res_row}
  </div>
</section>
{signup_block(also='<p class="wh-also">More free printables: <a href="/printables">see them all</a></p>') if t["slug"] == "anxiety-and-waiting" else (marriage_signup() if t["slug"] == "marriage" else (topic_signup(t["slug"]) if t["slug"] in TOPIC_PRINTABLES else ""))}
<section class="block band-forest">
  <div class="wrap">
    <p class="kicker">Other topics</p>
    {topic_cards(others, small=True)}
  </div>
</section>
'''
    write(f'topics/{t["slug"]}.html', head(TOPIC_SEO[t["slug"]][0] + " | Word and Hope", TOPIC_SEO[t["slug"]][1], f'/topics/{t["slug"]}',
        f'<script type="application/ld+json">{ld}</script>') + HEADER + body + footer())

# ---------------- Counseling / Contact / Partner / Legal Policies ----------------
COUNSELING_ISSUE_LINKS = {
    "Emotional and Mental Struggles": '<a href="/topics/anxiety-and-waiting">Anxiety &amp; waiting articles</a> &middot; <a href="/anxiety-workbook/">30-day workbook</a> &middot; <a href="/anxiety-printable">Free worksheet</a>',
    "Relational and Family Issues": '<a href="/topics/marriage">Marriage articles</a> &middot; <a href="/marriage-checkin">Weekly Marriage Check-In</a>',
    "Behavioral and Addiction Issues": '<a href="/topics/sin-and-repentance">Sin &amp; repentance articles</a> &middot; <a href="/psalm-51-printable">Psalm 51 sheet</a>',
    "Spiritual and Life Challenges": '<a href="/topics/knowing-christ">Knowing Christ</a> &middot; <a href="/topics/prayer-and-worship">Prayer &amp; worship</a>',
}

def build_counseling():
    c = C
    faq = "".join(f'<details><summary>{esc(f["q"])}</summary>{paras(f["a"])}</details>' for f in c["faqs"])
    def issue_card(i):
        links = COUNSELING_ISSUE_LINKS.get(i["label"], "")
        extra = f'<p class="fine" style="margin-top:10px">{links}</p>' if links else ""
        return f'<div class="issue"><h3>{esc(i["label"])}</h3><p>{esc(i["detail"])}</p>{extra}</div>'
    issues = "".join(issue_card(i) for i in c["issues"])
    expect = "".join(f'<div class="exp"><h3>{esc(i["label"])}</h3><p>{esc(i["detail"])}</p></div>'
                     for i in c["whatToExpect"]["items"])
    steps = "".join(f'<div class="step"><span class="step-n">{esc(x["step"])}</span><p>{esc(x["detail"])}</p></div>' for x in c["schedule"]["steps"])
    body = f'''<section class="page-hero">
  <div class="wrap">
    <div class="ph-text">
      <p class="kicker">Biblical counseling</p>
      <h1>There is hope.</h1>
      <p class="deck">{esc(c["hero"]["body"][0])}</p>
      <p class="hero-actions"><a class="btn" href="/contact">Reach out</a> <a class="btn-link" href="#availability">A note on availability</a></p>
    </div>
    <figure class="ph-photo"><img src="/assets/counseling-hero.jpg" alt="An open Bible turned to Matthew 5, the Sermon on the Mount, resting on a wooden desk" width="1200" height="1500"></figure>
  </div>
</section>

<section class="block">
  <div class="wrap split">
    <div><p class="kicker">The approach</p><h2 class="block-h left">{esc(c["whatIsBiblicalCounseling"]["heading"])}</h2></div>
    <div class="prose">{paras(c["whatIsBiblicalCounseling"]["paragraphs"])}</div>
  </div>
</section>

<section class="block band-sage">
  <div class="wrap">
    <p class="kicker">What it covers</p>
    <h2 class="block-h left">Struggles biblical counseling addresses</h2>
    <p class="lead">{esc(c["issuesIntro"])}</p>
    <div class="issues">{issues}</div>
    <div class="crisis-box" role="note" aria-label="Important pastoral care and emergency notice">
      <p><strong>Pastoral care, not clinical or emergency services.</strong> Biblical counseling at Word and Hope is Christ-centered pastoral guidance from Scripture. Matthew Schaefer is a pastor, not a state-licensed clinical counselor, psychologist, or medical doctor, and this ministry does not diagnose or treat medical or psychiatric conditions.</p>
      <p><strong>If you are in immediate crisis or considering self-harm:</strong> please call or text <strong>988</strong> (Suicide &amp; Crisis Lifeline, free and available 24/7 in the U.S. and Canada), call <strong>911</strong>, or go to the nearest emergency room. See our <a href="/terms">Terms &amp; Conditions</a> and <a href="/privacy">Privacy Policy</a> for full disclosures.</p>
    </div>
  </div>
</section>

<section class="block">
  <div class="wrap about">
    <img class="portrait" src="/assets/matthew.jpg" alt="Portrait of Matthew Schaefer" width="320" height="320" loading="lazy">
    <div class="prose">
      <p class="kicker">Your counselor</p>
      <h2 class="block-h left">{esc(c["counselor"]["name"])}</h2>
      {paras(c["counselor"]["bio"])}
      <blockquote class="verse"><p>{esc(c["counselor"]["quote"]["text"].strip('"'))}</p><cite>{esc(c["counselor"]["quote"]["reference"])}</cite></blockquote>
    </div>
  </div>
</section>

<section class="block band-forest">
  <div class="wrap">
    <p class="kicker">{esc(c["whatToExpect"]["heading"])}</p>
    <h2 class="block-h left">{esc(c["whatToExpect"]["subheading"])}</h2>
    <div class="exps">{expect}</div>
  </div>
</section>

<section class="block">
  <div class="wrap">
    <p class="kicker">The process</p>
    <h2 class="block-h left">{esc(c["schedule"]["heading"])}</h2>
    <div class="steps">{steps}</div>
  </div>
</section>

<section class="block band-sage">
  <div class="wrap split">
    <div><p class="kicker">Common questions</p><h2 class="block-h left">Questions people ask</h2></div>
    <div class="faq">{faq}</div>
  </div>
</section>

<section class="free-band">
  <div class="wrap narrow">
    <h2>{esc(c["partnerTeaser"]["heading"])}</h2>
    <p>{esc(c["partnerTeaser"]["body"])}</p>
    <p><a class="btn" href="/partner">{esc(c["partnerTeaser"]["cta"])}</a></p>
  </div>
</section>

<section class="block avail" id="availability">
  <div class="wrap narrow">
    <p class="kicker">A note on availability</p>
    <h2 class="block-h left">My time is limited</h2>
    <p>Between pastoring, seminary, and a family of six, my time for counseling is limited, and I take on only a small number of counselees at a time. I would rather give a few people my full attention than many people a little of it.</p>
    <p>If you are interested, send a short note about what you are facing. I will tell you plainly whether I have room, and if I do not, I will do my best to point you toward faithful help.</p>
    <p><a class="btn" href="/contact">Send a note</a></p>
    <p class="fine" style="margin-top:24px">While you wait, you can also explore the <a href="/printables">free Bible printables</a>, the <a href="/anxiety-workbook/">30-day anxiety workbook</a>, or <a href="/library">all sermon articles</a>.</p>
  </div>
</section>
'''
    write("pages/counseling.html", head("Biblical Counseling | Word and Hope",
        "Free biblical counseling with pastor Matthew Schaefer: what it is, what to expect, and how to reach out.", "/counseling",
        ldjson("Service", "Biblical Counseling", "/counseling", {"serviceType": "Biblical counseling", "description": "Online biblical counseling offered on a donation basis by pastor Matthew Schaefer.",
            "provider": {"@type": "Person", "name": "Matthew Schaefer", "jobTitle": "Pastor"}})) + HEADER + body + footer())

def build_contact():
    em = C["site"]["email"]
    body = f'''<div class="wrap narrow topic-head">
  <p class="kicker">Contact</p>
  <h1>Get in touch</h1>
  <p class="deck">Questions about an article, about counseling availability, or anything else.</p>
</div>
<section class="block"><div class="wrap narrow prose">
  <div class="crisis-box" role="note" aria-label="Emergency notice">
    <p><strong>Not for emergencies.</strong> This email form is not monitored 24/7 and cannot provide emergency medical or mental-health intervention. If you are in crisis, call or text <strong>988</strong> (Suicide &amp; Crisis Lifeline) or call <strong>911</strong>.</p>
  </div>
  <form id="contact-form" novalidate>
    <label for="contact-name">Your name<input id="contact-name" type="text" name="name" autocomplete="name" required aria-required="true"></label>
    <label for="contact-email">Your email<input id="contact-email" type="email" name="email" autocomplete="email" required aria-required="true"></label>
    <label for="contact-message">Your message<textarea id="contact-message" name="message" rows="6" required aria-required="true" aria-describedby="contact-hint"></textarea></label>
    <label class="form-consent" for="contact-consent"><input id="contact-consent" type="checkbox" name="consent" required aria-required="true"><span>I understand this form opens my email application (nothing is stored on this website) and is not for emergency or clinical care, and I have read the <a href="/privacy">Privacy Policy</a> and <a href="/terms">Terms &amp; Conditions</a>.</span></label>
    <p id="form-msg" role="status" aria-live="polite" class="form-msg"></p>
    <button class="btn" type="submit">Open email draft</button>
    <p class="fine" id="contact-hint">We collect only what you choose to send. This button opens your email application with your message ready to send. Nothing is stored on this site. You can also email <a href="mailto:{em}">{em}</a> directly.</p>
  </form>
  <p class="fine" style="margin-top:32px;border-top:1px solid var(--rule);padding-top:20px">Looking for something specific? Read about <a href="/counseling">biblical counseling</a>, browse <a href="/library">all articles</a>, see the <a href="/printables">free printables</a>, or check out the <a href="/anxiety-workbook/">30-day anxiety workbook</a>.</p>
</div></section>
<script>
document.getElementById('contact-form').addEventListener('submit', function(e){{
  e.preventDefault();
  var f=e.target, m=document.getElementById('form-msg');
  [f.name, f.email, f.message, f.consent].forEach(function(el){{ el.removeAttribute('aria-invalid'); }});
  if(!f.name.value.trim()){{ f.name.setAttribute('aria-invalid','true'); f.name.focus(); m.textContent='Please enter your name.'; return; }}
  if(!f.email.value.trim() || !/^[^\\s@]+@[^\\s@]+\\.[^\\s@]+$/.test(f.email.value.trim())){{ f.email.setAttribute('aria-invalid','true'); f.email.focus(); m.textContent='Please enter a valid email address.'; return; }}
  if(!f.message.value.trim()){{ f.message.setAttribute('aria-invalid','true'); f.message.focus(); m.textContent='Please enter a short message.'; return; }}
  if(!f.consent.checked){{ f.consent.setAttribute('aria-invalid','true'); f.consent.focus(); m.textContent='Please check the acknowledgment box before opening your email draft.'; return; }}
  var s=encodeURIComponent('Message from '+f.name.value.trim());
  var b=encodeURIComponent('Name: '+f.name.value.trim()+'\\nEmail: '+f.email.value.trim()+'\\n\\n'+f.message.value.trim());
  window.location.href='mailto:{em}?subject='+s+'&body='+b;
  m.textContent='Your email application should now be open with your message ready to send.';
}});
</script>
'''
    write("pages/contact.html", head("Contact Matthew Schaefer | Word and Hope", "Contact Matthew Schaefer, pastor and biblical counselor, with a question or to ask about free biblical counseling at Word and Hope.", "/contact", ldjson("ContactPage", "Contact Matthew Schaefer", "/contact")) + HEADER + body + footer())

def build_partner():
    p = C["partner"]
    def sec(s): return f'<h2>{esc(s["heading"])}</h2>' + paras(s["body"])
    amounts = "".join(f'<li><strong>{esc(a["amount"])}</strong> {esc(a["detail"])}</li>' for a in p["suggestedAmounts"])
    gen = "".join(f"<li>{esc(x)}</li>" for x in p["generosity"]["list"])
    body = f'''<div class="wrap narrow topic-head">
  <p class="kicker">Support</p>
  <h1>{esc(p["heading"])}</h1>
</div>
<section class="block"><div class="wrap narrow prose">
  {paras(p["intro"])}
  <p><strong>{esc(p["noOneTurnedAway"])}</strong></p>
  <div class="callout"><p>{esc(p["disclosure"])}</p></div>
  <h2>Suggested amounts</h2><ul class="plain-list">{amounts}</ul>
  {sec(p["doreanPrinciple"])}{sec(p["whyNoCharge"])}{sec(p["whyNotStandardRate"])}
  <h2>{esc(p["generosity"]["heading"])}</h2>{paras(p["generosity"]["body"])}<ul class="plain-list">{gen}</ul>
  <p class="more" style="margin-top:36px"><a href="/counseling">About biblical counseling</a> &nbsp;&middot;&nbsp; <a href="/refunds">Refund policy</a> &nbsp;&middot;&nbsp; <a href="/contact">Get in touch</a> &nbsp;&middot;&nbsp; <a href="/library">Browse all articles</a></p>
</div></section>
'''
    write("pages/partner.html", head("Support Word and Hope | Free Biblical Help Online", "Word and Hope offers biblical counseling and Bible articles on a donation basis. See how you can pray for and support this ministry.", "/partner", ldjson("WebPage", "Support Word and Hope", "/partner")) + HEADER + body + footer())

POLICY_UPDATED = "December 20, 2026"

def build_privacy():
    p = C["privacy"]
    em = C["site"]["email"]
    pts = "".join(f"<li>{esc(x)}</li>" for x in p["points"])
    body = f'''<div class="wrap narrow topic-head">
  <p class="kicker">Privacy &amp; Confidentiality</p>
  <h1>{esc(p["heading"])}</h1>
  <p class="fine">Last updated: {POLICY_UPDATED} &middot; Operated by Matthew Schaefer (Word and Hope), Wellston, Ohio, USA</p>
</div>
<section class="block"><div class="wrap narrow prose">
  <h2>1. Data minimization: what this website collects</h2>
  <p>Word and Hope is designed to collect as little personal data as possible. You can read every article, Bible study page, and web comic without creating an account or entering any personal information.</p>
  <ul class="plain-list">
    <li><strong>Email signups (free printables &amp; samples):</strong> When you voluntarily check the consent box and submit a signup form, we collect <em>only your email address</em> so we can send you the requested free library link, reading companions, or planner sample and occasional updates from Word and Hope. Email signups use double opt-in and are processed by MailerLite. You can unsubscribe in one click at the bottom of any email.</li>
    <li><strong>Contact page:</strong> The <a href="/contact">contact form</a> opens your own email application; this website does not store form submissions on a server. If you email <a href="mailto:{em}">{em}</a>, we keep your email correspondence only as long as needed to reply or provide requested pastoral care.</li>
    <li><strong>Purchases &amp; donations:</strong> Digital downloads are purchased through Etsy, and books are purchased through Amazon. We do not collect or see your credit card or payment details.</li>
  </ul>

  <h2>2. Hosting, third-party services, and tracking</h2>
  <p>This website does not run Google Analytics, advertising pixels, or behavioral tracking. See our <a href="/cookies">Cookie Policy</a> for details.</p>
  <ul class="plain-list">
    <li><strong>Cloudflare Pages:</strong> Hosts this website and processes standard technical connection data (such as IP address and request headers) to deliver pages securely and protect against abuse.</li>
    <li><strong>MailerLite:</strong> Processes email addresses submitted through our signup forms and manages confirmations and unsubscribes.</li>
    <li><strong>Google Fonts:</strong> Delivers typography stylesheets used on our pages, which sends a standard web request to Google servers.</li>
    <li><strong>Embedded media &amp; external links:</strong> The Pastor&rsquo;s Planner page includes a privacy-enhanced YouTube embed (<code>youtube-nocookie.com</code>) and a preview video hosted on Etsy&rsquo;s media CDN. Links to Etsy, Amazon, and SermonAudio take you to third-party sites governed by their own privacy policies.</li>
  </ul>

  <h2>3. Biblical counseling confidentiality &amp; legal exceptions</h2>
  <p>{esc(p["intro"])}</p>
  <p>{esc(p["subIntro"])}</p>
  <ol class="plain-list num">{pts}</ol>
  <p><strong>Legal reporting obligations:</strong> In addition to biblical principles, Matthew Schaefer complies with applicable Ohio and federal law, including mandatory reporting of known or suspected abuse or neglect of a child or vulnerable adult (such as Ohio Revised Code &sect; 2151.421), credible threats of imminent harm to yourself or others, or valid court orders.</p>
  <p><strong>Video session recordings:</strong> Online counseling sessions are recorded only with your prior written consent. You may decline recording at any time. If you consent to recording for pastoral review, recordings are stored securely, are never shared publicly, and will be deleted upon your written request.</p>
  <p>{esc(p["closing"])}</p>

  <h2>4. Your privacy rights &amp; data deletion</h2>
  <p>Regardless of where you live (including U.S. states with consumer privacy laws and the EU/UK), we never sell or rent your personal information. You may ask at any time to see what email or correspondence data we hold about you, correct it, or have it permanently deleted by emailing <a href="mailto:{em}">{em}</a>.</p>

  <h2>5. Children&rsquo;s privacy</h2>
  <p>This website is not directed to children under 13, and we do not knowingly collect personal information from anyone under 13. If you believe a child has submitted an email address here, please email <a href="mailto:{em}">{em}</a> and we will delete it promptly.</p>

  <p class="more" style="margin-top:36px"><a href="/terms">Terms &amp; Conditions</a> &nbsp;&middot;&nbsp; <a href="/cookies">Cookie Policy</a> &nbsp;&middot;&nbsp; <a href="/refunds">Refund Policy</a></p>
</div></section>
'''
    write("pages/privacy.html", head("Privacy Policy | Word and Hope", "How Word and Hope handles your email address, counseling confidentiality, third-party services, and your privacy rights.", "/privacy", ldjson("WebPage", "Privacy Policy", "/privacy")) + HEADER + body + footer())

def build_terms():
    em = C["site"]["email"]
    body = f'''<div class="wrap narrow topic-head">
  <p class="kicker">Legal</p>
  <h1>Terms &amp; Conditions</h1>
  <p class="fine">Last updated: {POLICY_UPDATED} &middot; Word and Hope (www.wordandhope.com)</p>
</div>
<section class="block"><div class="wrap narrow prose">
  <div class="crisis-box" role="note" aria-label="Emergency and non-medical notice">
    <p><strong>Not medical, psychiatric, or emergency care.</strong> All articles, workbooks, printables, books, and biblical counseling offered through Word and Hope are Christian pastoral and educational resources grounded in Scripture. Matthew Schaefer is a pastor, not a licensed physician, clinical psychologist, psychiatrist, or state-licensed professional counselor. Nothing on this site is medical advice, clinical psychotherapy, or a substitute for professional medical or mental-health care.</p>
    <p><strong>In an emergency:</strong> Call or text <strong>988</strong> (Suicide &amp; Crisis Lifeline), call <strong>911</strong>, or go to your nearest emergency room.</p>
  </div>

  <h2>1. Acceptance of these terms</h2>
  <p>By using www.wordandhope.com (&ldquo;Word and Hope&rdquo;), downloading free printables, or purchasing digital resources linked from this site, you agree to these Terms &amp; Conditions and our <a href="/privacy">Privacy Policy</a>.</p>

  <h2>2. Pastoral, educational, and health disclaimers</h2>
  <p>Content on this site reflects Christian biblical teaching for spiritual growth and personal reflection. Outcomes vary for every person, and no particular emotional, relational, or spiritual result is guaranteed.</p>
  <p><strong>Fasting notice:</strong> Articles, printables, and books on biblical fasting are for spiritual instruction only and are not medical advice. Please use wisdom regarding your own health and talk with a doctor if you have medical questions.</p>

  <h2>3. Intellectual property &amp; usage licenses</h2>
  <ul class="plain-list">
    <li><strong>Site writing &amp; Classics adaptations:</strong> Unless otherwise noted, all articles, guides, plain-English retellings, and original illustrations on Word and Hope are owned by Matthew Schaefer. You may quote brief excerpts with attribution and a link back to www.wordandhope.com.</li>
    <li><strong>Free printables:</strong> Free one-page worksheets in the Word and Hope printable library are licensed for personal and local church use (you may print and share copies freely without selling or modifying them).</li>
    <li><strong>Paid digital workbooks &amp; planners:</strong> Paid PDFs (including <em>The Pastor&rsquo;s Planner 2027</em>, <em>Steadfast in the Valley</em>, and <em>Rooted in Peace</em>) are licensed for <strong>individual personal use only</strong>. You may print copies for your own personal study, and you may not resell, redistribute, upload publicly, or share the digital files with others. Pastors, small groups, and counselors seeking multi-copy church licenses may email <a href="mailto:{em}">{em}</a>.</li>
    <li><strong>Scripture quotations:</strong> Scripture quotations are from the ESV&reg; Bible (The Holy Bible, English Standard Version&reg;), &copy; 2001 by Crossway, a publishing ministry of Good News Publishers. Used by permission. All rights reserved.</li>
  </ul>

  <h2>4. Affiliate links, Etsy sales, and donations</h2>
  <p><strong>Amazon Associates disclosure:</strong> As an Amazon Associate I earn from qualifying purchases. Links to recommended books on Amazon may earn a small commission at no extra cost to you.</p>
  <p><strong>Etsy purchases &amp; refunds:</strong> Digital workbooks and planners are sold and delivered through Etsy. See our <a href="/refunds">Refund Policy</a> for full details.</p>
  <p><strong>Donations:</strong> Counseling is offered free of charge on a voluntary donation basis. Matthew Schaefer and Word and Hope are not a registered 501(c)(3) nonprofit organization, so gifts are not tax-deductible and no tax receipts can be issued.</p>

  <h2>5. External links</h2>
  <p>This site links to external websites (such as Etsy, Amazon, SermonAudio, and YouTube). Word and Hope is not responsible for the content, availability, or privacy practices of external sites.</p>

  <h2>6. Disclaimer of warranties &amp; limitation of liability</h2>
  <p>This website and all resources are provided &ldquo;as is&rdquo; and &ldquo;as available,&rdquo; without warranties of any kind, express or implied. To the fullest extent permitted by law, Matthew Schaefer and Word and Hope are not liable for any indirect, incidental, consequential, or special damages arising from your use of this website or its resources.</p>

  <h2>7. Governing law &amp; contact</h2>
  <p>These terms are governed by the laws of the State of Ohio, United States, without regard to conflict-of-law rules. Questions about these terms may be sent to <a href="mailto:{em}">{em}</a>.</p>

  <p class="more" style="margin-top:36px"><a href="/privacy">Privacy Policy</a> &nbsp;&middot;&nbsp; <a href="/cookies">Cookie Policy</a> &nbsp;&middot;&nbsp; <a href="/refunds">Refund Policy</a></p>
</div></section>
'''
    write("pages/terms.html", head("Terms & Conditions | Word and Hope", "Terms of use, pastoral care and health disclaimers, digital product licenses, affiliate disclosures, and governing law for Word and Hope.", "/terms", ldjson("WebPage", "Terms & Conditions", "/terms")) + HEADER + body + footer())

def build_cookies():
    em = C["site"]["email"]
    body = f'''<div class="wrap narrow topic-head">
  <p class="kicker">Transparency</p>
  <h1>Cookie &amp; Storage Policy</h1>
  <p class="fine">Last updated: {POLICY_UPDATED} &middot; Word and Hope (www.wordandhope.com)</p>
</div>
<section class="block"><div class="wrap narrow prose">
  <h2>1. Short version: we do not track you</h2>
  <p>Word and Hope does <strong>not</strong> use Google Analytics, Meta/Facebook pixels, advertising networks, cross-site trackers, or first-party marketing cookies. Because we do not set non-essential tracking or advertising cookies, we do not display an intrusive cookie popup banner.</p>

  <h2>2. Browser storage used on this site</h2>
  <ul class="plain-list">
    <li><strong>Strictly functional local storage:</strong> Our Greek vocabulary practice game (<a href="/vocabula-fidei">Vocabula Fidei</a>) uses your browser&rsquo;s <code>localStorage</code> solely to save your own study progress on your device. That data never leaves your browser and is not sent to any server.</li>
  </ul>

  <h2>3. Third-party services and embedded media</h2>
  <p>A few pages load standard third-party resources that may process basic technical information (such as your IP address) under their own policies:</p>
  <ul class="plain-list">
    <li><strong>Cloudflare Pages:</strong> Serves our site and may apply strictly necessary security measures (such as bot/DDoS protection) to keep the site available.</li>
    <li><strong>Google Fonts:</strong> Serves the Newsreader and IBM Plex Sans fonts used across the site.</li>
    <li><strong>YouTube (privacy-enhanced mode):</strong> The <a href="/pastors-planner-2027/">Pastor&rsquo;s Planner 2027</a> page embeds a walkthrough video using <code>youtube-nocookie.com</code>. According to YouTube, privacy-enhanced mode does not set cookies until you choose to play the video.</li>
    <li><strong>Etsy media preview:</strong> The Pastor&rsquo;s Planner page includes a short MP4 navigation preview hosted on Etsy&rsquo;s media CDN.</li>
    <li><strong>External links:</strong> Clicking links to Etsy, Amazon, or SermonAudio leaves Word and Hope; those sites use their own cookies under their own policies.</li>
  </ul>

  <h2>4. Managing cookies &amp; local storage</h2>
  <p>You can block or clear cookies and browser storage at any time in your browser settings. Because Word and Hope relies on zero tracking cookies, every article, topic hub, and printable page will continue to work normally even with all cookies disabled.</p>
  <p>If you have questions about cookies or privacy on this site, email <a href="mailto:{em}">{em}</a>.</p>

  <p class="more" style="margin-top:36px"><a href="/privacy">Privacy Policy</a> &nbsp;&middot;&nbsp; <a href="/terms">Terms &amp; Conditions</a> &nbsp;&middot;&nbsp; <a href="/refunds">Refund Policy</a></p>
</div></section>
'''
    write("pages/cookies.html", head("Cookie Policy | Word and Hope", "How Word and Hope handles cookies, browser local storage, and third-party embeds (with zero analytics or ad tracking).", "/cookies", ldjson("WebPage", "Cookie Policy", "/cookies")) + HEADER + body + footer())

def build_refunds():
    em = C["site"]["email"]
    body = f'''<div class="wrap narrow topic-head">
  <p class="kicker">Purchases &amp; Support</p>
  <h1>Refund &amp; Returns Policy</h1>
  <p class="fine">Last updated: {POLICY_UPDATED} &middot; Word and Hope (www.wordandhope.com)</p>
</div>
<section class="block"><div class="wrap narrow prose">
  <h2>1. Instant digital PDF downloads (Etsy)</h2>
  <p>Digital products linked from Word and Hope (including <a href="/pastors-planner-2027/">The Pastor&rsquo;s Planner 2027</a> and the <a href="/anxiety-workbook/">30-Day Biblical Anxiety Workbook: Steadfast in the Valley &amp; Rooted in Peace</a>) are sold and delivered as instant digital downloads through Etsy.</p>
  <ul class="plain-list">
    <li><strong>All sales are final:</strong> Because digital files cannot be returned once downloaded, all digital download sales are final.</li>
    <li><strong>Damaged, unreadable, or missing files:</strong> If you have any trouble downloading your PDF, if a link or file does not open properly in your app, or if you accidentally purchased the same listing twice, email <a href="mailto:{em}">{em}</a> (or message Matthew through Etsy). I will fix the file, resend it directly, or refund accidental duplicate purchases.</li>
    <li><strong>Try before you buy:</strong> You can test the approach free before purchasing using our <a href="/anxiety-printable">free Anxiety &amp; Philippians 4 printable</a> or the <a href="/pastors-planner-2027/#free-sample">free five-page Pastor&rsquo;s Planner sample</a>.</li>
  </ul>

  <h2>2. Books purchased on Amazon</h2>
  <p>Physical and Kindle copies of <a href="/fasting-book/"><em>The Overlooked Spiritual Discipline: Fasting</em></a> are fulfilled by Amazon. Returns, exchanges, and refunds for Amazon purchases are handled directly through your Amazon account under Amazon&rsquo;s return policy.</p>

  <h2>3. Voluntary ministry donations</h2>
  <p><a href="/counseling">Biblical counseling</a> at Word and Hope is free with no required fee. Voluntary gifts made to <a href="/partner">support this ministry</a> are non-tax-deductible and generally non-refundable. If you made a gift in error or were charged twice by mistake, email <a href="mailto:{em}">{em}</a> within 30 days and I will make it right.</p>

  <p class="more" style="margin-top:36px"><a href="/terms">Terms &amp; Conditions</a> &nbsp;&middot;&nbsp; <a href="/privacy">Privacy Policy</a> &nbsp;&middot;&nbsp; <a href="/contact">Contact Matthew</a></p>
</div></section>
'''
    write("pages/refunds.html", head("Refund Policy | Word and Hope", "Refund and support policy for digital PDF downloads on Etsy, books on Amazon, and voluntary ministry donations at Word and Hope.", "/refunds", ldjson("WebPage", "Refund Policy", "/refunds")) + HEADER + body + footer())

def build_marriage_checkin():
    t, arts = topic_articles("marriage")
    body = f'''<div class="wrap narrow topic-head">
  <p class="kicker">Free printable</p>
  <h1>Weekly Marriage Check-In</h1>
  <p class="deck">A simple page to fill in together once a week: thankful, honest, and ready to serve each other, with a few Scripture passages to keep the conversation on solid ground.</p>
</div>
<section class="block"><div class="wrap narrow prose">
  <p><img src="/assets/marriage-checkin-photo.jpg" alt="A printed Weekly Marriage Check-In on a table between two coffee mugs" width="600" height="800" style="max-width:100%;height:auto;border:1px solid var(--rule);display:block;margin:0 auto 1.5rem"></p>
  <h2>What is on the page</h2>
  <ul class="plain-list">
    <li><strong>Thankful.</strong> Each of you names one specific thing you are grateful for in the other.</li>
    <li><strong>Honest.</strong> Where you fell short, what to ask forgiveness for, and one thing to talk about gently.</li>
    <li><strong>Forward.</strong> One way you will serve each other this week.</li>
    <li><strong>Our rhythms.</strong> A quick look at prayer, Scripture, time together, intimacy, money, home, and church.</li>
    <li><strong>This week.</strong> Plans, money decisions, and a time just for the two of you.</li>
    <li><strong>Pray together.</strong> Close by praying for each other out loud.</li>
  </ul>
  <p>It takes about 15 to 20 minutes. Pick the same time each week, put the phones away, and begin with a short prayer.</p>
</div></section>
{marriage_signup()}
<section class="block">
  <div class="wrap">
    <p class="kicker">Read more on marriage</p>
    <div class="agrid">{"".join(card(a) for a in arts)}</div>
    <p class="more"><a href="/topics/marriage">All articles on marriage</a> &nbsp;&middot;&nbsp; <a href="/printables">All free printables</a> &nbsp;&middot;&nbsp; <a href="/counseling">Biblical counseling</a></p>
  </div>
</section>
'''
    write("pages/marriage-checkin.html", head("Weekly Marriage Check-In (Free Printable) | Word and Hope", "A free one-page Weekly Marriage Check-In for Christian couples: thankful, honest, and forward, with Scripture and a short prayer time.", "/marriage-checkin", ldjson("WebPage", "Weekly Marriage Check-In", "/marriage-checkin")) + HEADER + body + footer())


# One landing page per printable, for Pinterest and other links that promise one sheet.
# The marriage check-in already has its own page at /marriage-checkin.

LANDING_PAGES = [
    dict(path="anxiety-printable", topic="anxiety-and-waiting", printable="Anxiety and Philippians 4",
        h1="Anxiety and Philippians 4: a free Bible study worksheet",
        deck="A guided worksheet through Philippians 4:6-9 for anxious days. Five short steps, room to write, and about 20 minutes with your Bible open.",
        preview="anxiety-and-philippians-4-photo.jpg", pages="One sheet, front and back.",
        more='<a href="/anxiety-workbook/">30-Day Anxiety Workbook</a> &nbsp;&middot;&nbsp; <a href="/counseling">Biblical counseling</a>',
        callout='''<div class="callout" style="margin-top:32px"><h2>Want to go deeper for 30 days?</h2>
<p>This one-page sheet uses the same five-step Philippians 4 framework built into the <em>Hard Day One-Pager</em> of my 30-day biblical counseling workbook, available as <em>Steadfast in the Valley</em> and <em>Rooted in Peace</em>.</p>
<p style="margin-top:14px"><a class="btn" href="/anxiety-workbook/">See the 30-Day Anxiety Workbook</a></p></div>''',
        points=[("Name it", "what is weighing on you, and what you are trying to control about it"),
                ("Lean in on thanksgiving", "turn vague worry into a specific ask, and complaints into thanks"),
                ("Receive a peace that does not wait", "the peace that guards you before anything changes"),
                ("Feed your mind what is true", "Philippians 4:8 as a filter for your thoughts"),
                ("Practice it", "one thing to put into practice this week")],
        signup=lambda: signup_block(also='<p class="wh-also">More free printables: <a href="/printables">see them all</a></p>')),
    dict(path="psalm-51-printable", topic="sin-and-repentance",
        h1="Psalm 51 prayer of repentance: a free guided page for confession",
        deck="Coming Back to God walks you through Psalm 51, the prayer David wrote after Nathan confronted him. One page to work through alone, slowly and honestly.",
        pages="One page.",
        more='<a href="/counseling">Biblical counseling</a>',
        points=[("Ask for mercy", "Psalm 51:1-2, starting with who God is"),
                ("Name it plainly", "Psalm 51:3-4, writing what you did with no excuse attached"),
                ("Ask to be washed", "Psalm 51:7, a short prayer of thanks that Christ has paid for it"),
                ("Ask for a new heart", "Psalm 51:10-12, and one step of obedience this week"),
                ("Make it right", "James 5:16, anyone you need to ask for forgiveness")]),
    dict(path="praying-the-psalms-printable", topic="prayer-and-worship",
        h1="How to pray the Psalms: a free 7-day prayer guide",
        deck="Praying the Psalms for a Week gives you one psalm for each day and two simple ways to pray it back to God. A few minutes a day, with a line to write what you prayed.",
        pages="One page.",
        more='<a href="/fasting-printable">A Simple First Fast</a> &nbsp;&middot;&nbsp; <a href="/fasting-book/">The fasting book</a>',
        points=[("Two ways to pray", "as it is written, or in your own words"),
                ("Sunday to Wednesday", "Psalm 145 adoration, Psalm 51 confession, Psalm 107 thanksgiving, Psalm 23 trust"),
                ("Thursday to Saturday", "Psalm 42 when you are downcast, Psalm 63 longing for God, Psalm 90 numbering our days"),
                ("Each day", "a short prompt and a line to write down what you prayed")]),
    dict(path="psalm-73-printable", topic="envy-and-contentment",
        h1="Psalm 73 Bible study on envy and contentment",
        deck="My Portion is a free guided page through Psalm 73, from envying people who seem to have it easy to seeing that God himself is your portion.",
        pages="One page.",
        more='<a href="/anxiety-workbook/">30-Day Anxiety Workbook</a>',
        points=[("Say what you see", "Psalm 73:2-3, whose life you have been measuring yours against"),
                ("Name the expectation", "Psalm 73:13, what you thought following God would get you"),
                ("Go into the sanctuary", "Psalm 73:16-17, bringing it to God first"),
                ("Look at your own heart", "Psalm 73:21-22, what envy has made you forget"),
                ("Claim your portion", "Psalm 73:23-26, what you have in God that no one can take")]),
    dict(path="philippians-3-printable", topic="knowing-christ",
        h1="Philippians 3 Bible study: counting everything loss to know Christ",
        deck="Gain and Loss is a free guided page through Philippians 3. List what you count as gain, set it next to the surpassing worth of knowing Christ, and write one step forward.",
        pages="One page.",
        more='<a href="/classics/">Classics of the Faith</a>',
        points=[("Count what you have", "Philippians 3:4-7, in two columns: what I count as gain, and what it is worth next to Christ"),
                ("Keep counting", "Philippians 3:8, which is hardest to let go of right now"),
                ("Know him", "Philippians 3:9-10, one way to know him better this week"),
                ("Press on", "Philippians 3:13-14, what to leave behind and one step forward")]),
    dict(path="fasting-printable", topic="prayer-and-worship", printable="A Simple First Fast",
        h1="How to start fasting: a free guide to your first fast",
        deck="A Simple First Fast is a free one-page guide for Christians who have never fasted. Settle why you are fasting, plan it, and turn hunger into prayer.",
        preview="a-simple-first-fast-preview.jpg", pages="One page.",
        articles=["jesus-assumes-you-will-fast"],
        more='<a href="/fasting-book/">The fasting book</a> &nbsp;&middot;&nbsp; <a href="/praying-the-psalms-printable">Praying the Psalms guide</a>',
        points=[("Start small", "skip one meal and give that time to God, with a word on health"),
                ("Know why you are fasting", "Matthew 9:15, what you are seeking from God"),
                ("Plan it", "when, what you will go without, what to do at meal times, and a verse to keep close"),
                ("When hunger comes, pray", "Matthew 4:4, a short prayer for every hunger pang"),
                ("Keep it between you and the Father", "Matthew 6:18"),
                ("Afterward", "Psalm 63:1, how God met you")],
        signup=lambda: fasting_signup()),
]

def landing_meta(lp):
    """Fill in the printable title, preview image and signup for a landing page."""
    tp = TOPIC_PRINTABLES.get(lp["topic"])
    title = lp.get("printable") or tp["title"]
    preview = lp.get("preview") or tp["slug"] + "-photo.jpg"
    signup = lp["signup"]() if "signup" in lp else topic_signup(lp["topic"])
    return title, preview, signup

def topic_articles(topic_slug, n=3):
    t = next(x for x in ALL_TOPICS if x["slug"] == topic_slug)
    arts = sorted((ARTICLES[s] for s in t["articles"]), key=lambda a: a["date"], reverse=True)
    return t, arts[:n]

def build_landing(lp):
    title, preview, signup = landing_meta(lp)
    t, arts = topic_articles(lp["topic"])
    if "articles" in lp:
        arts = [ARTICLES[a] for a in lp["articles"]] + [a for a in arts if a["slug"] not in lp["articles"]][:3 - len(lp["articles"])]
    extra = f' &nbsp;&middot;&nbsp; {lp["more"]}' if "more" in lp else ""
    callout = lp.get("callout", "")
    pts = "".join(f"<li><strong>{esc(a)}.</strong> {esc(b[0].upper() + b[1:])}.</li>" for a, b in lp["points"])
    body = f'''<div class="wrap narrow topic-head">
  <p class="kicker">Free printable</p>
  <h1>{esc(lp["h1"])}</h1>
  <p class="deck">{esc(lp["deck"])}</p>
</div>
{signup}
<section class="block">
  <div class="wrap printable">
    <div class="printable-media"><img src="/assets/{preview}" alt="A printed copy of the {esc(title)} printable on a desk" width="600" height="800"></div>
    <div class="printable-text prose">
      <p class="kicker">What is on the page</p>
      <h2 class="block-h">{esc(title)}</h2>
      <ul class="plain-list">{pts}</ul>
      <p>{esc(lp["pages"])} Free to print and share for personal and church use.</p>
      {callout}
    </div>
  </div>
</section>
<section class="block" style="padding-top:0">
  <div class="wrap">
    <p class="kicker">Read more on {esc(topic_phrase(t["name"]))}</p>
    <div class="agrid">{"".join(card(a) for a in arts)}</div>
    <p class="more"><a href="/topics/{t["slug"]}">All articles on {esc(topic_phrase(t["name"]))}</a> &nbsp;&middot;&nbsp; <a href="/printables">All free printables</a>{extra}</p>
  </div>
</section>
'''
    desc = lp["deck"] if len(lp["deck"]) <= 160 else lp["deck"][:lp["deck"].rfind(" ", 0, 157)] + "..."
    write(f"pages/{lp['path']}.html", head(f"{lp['h1']} | Word and Hope", desc, "/" + lp["path"],
        ldjson("WebPage", title, "/" + lp["path"])) + HEADER + body + footer())

def landing_link(topic_slug):
    lp = next((x for x in LANDING_PAGES if x["topic"] == topic_slug), None)
    return f'<p><a class="btn-link" href="/{lp["path"]}">See what is on the page</a></p>' if lp else ""

def printable_card(topic_slug):
    p = TOPIC_PRINTABLES[topic_slug]
    t = next(x for x in ALL_TOPICS if x["slug"] == topic_slug)
    lp = next((x for x in LANDING_PAGES if x["topic"] == topic_slug), None)
    img = f'<img src="/assets/{p["slug"]}-photo.jpg" alt="A printed copy of the {esc(p["title"])} printable on a desk" width="600" height="800" loading="lazy">'
    media = f'<a href="/{lp["path"]}">{img}</a>' if lp else img
    return f'''<section class="block">
  <div class="wrap printable">
    <div class="printable-media">{media}</div>
    <div class="printable-text">
      <p class="kicker">{p["kicker"]}</p>
      <h2 class="block-h">{esc(p["title"])}</h2>
      <p class="deck">{esc(p["desc"])} It goes with the articles on <a href="/topics/{topic_slug}">{esc(topic_phrase(t["name"]))}</a>.</p>
      {landing_link(topic_slug)}
    </div>
  </div>
</section>'''

def library_band(sid, title="Get every printable", kicker="Free printable library"):
    return signup_block(kicker, title,
        "Seven one-page sheets for your Bible study, plus the Reading Companions for Augustine's Confessions, all in one place. Enter your email once and I will send you the link. New printables are added to the same page.",
        sid=sid, uid="wh-email-" + sid, also='<p class="wh-also">Free to print and share for personal and church use.</p>')

def printable_row(img, alt, kicker, title, desc, href, loading=' loading="lazy"', w=600, h=800):
    return f'''<section class="block">
  <div class="wrap printable">
    <div class="printable-media"><a href="{href}"><img src="/assets/{img}" alt="{alt}" width="{w}" height="{h}"{loading}></a></div>
    <div class="printable-text">
      <p class="kicker">{kicker}</p>
      <h2 class="block-h">{title}</h2>
      <p class="deck">{desc}</p>
      <p><a class="btn-link" href="{href}">See what is on the page</a></p>
    </div>
  </div>
</section>'''

def build_printables():
    anxiety = printable_row("anxiety-and-philippians-4-photo.jpg", "A printed copy of the Anxiety and Philippians 4 printable on a desk",
        "For anxious days", "Anxiety and Philippians 4",
        'One sheet, front and back, with five short steps from Philippians 4:6-9 and room to write out your answers. It goes with the articles on <a href="/topics/anxiety-and-waiting">anxiety and waiting</a> and the <a href="/anxiety-workbook/">30-day anxiety workbook</a>.',
        "/anxiety-printable")
    marriage = printable_row("marriage-checkin-photo.jpg", "A printed Weekly Marriage Check-In on a table between two coffee mugs",
        "For couples", "Weekly Marriage Check-In",
        'A page to fill in together once a week: thankful, honest, and ready to serve each other, with Scripture to keep the conversation on solid ground. It goes with the articles on <a href="/topics/marriage">marriage</a>.',
        "/marriage-checkin")
    fasting = printable_row("a-simple-first-fast-preview.jpg", "The A Simple First Fast printable",
        "For fasting", "A Simple First Fast",
        'A one-page guide for planning a fast from Matthew 6: why you are fasting, when and how, what to do when hunger comes, and room to write afterward. It goes with the article <a href="/jesus-assumes-you-will-fast.html">Jesus Assumes You Will Fast</a> and <a href="/fasting-book/">my book on fasting</a>.',
        "/fasting-printable", w=600, h=776)
    more_band = '''<section class="block band-sage">
  <div class="wrap narrow">
    <p class="kicker">Go deeper</p>
    <h2 class="block-h">Longer workbooks, books, and classics</h2>
    <p class="lead">Looking for more than a single sheet? Explore the full workbooks and reading guides across Word and Hope.</p>
    <ul class="link-list">
      <li><a href="/anxiety-workbook/">30-Day Biblical Anxiety Workbook (Steadfast in the Valley &amp; Rooted in Peace)</a></li>
      <li><a href="/classics/">Classics of the Faith: Augustine&rsquo;s Confessions comic &amp; plain-English text</a></li>
      <li><a href="/pastors-planner-2027/">The Pastor&rsquo;s Planner 2027 (for GoodNotes &amp; PDF apps)</a></li>
      <li><a href="/fasting-book/">The Overlooked Spiritual Discipline: Fasting</a></li>
      <li><a href="/counseling">Free online biblical counseling</a></li>
    </ul>
  </div>
</section>'''
    body = f'''<div class="wrap topic-head">
  <p class="kicker">Free printables</p>
  <h1>Printables for the week</h1>
  <p class="deck">One-page sheets to use with your Bible open, one for each topic. They are all in one free library. Enter your email once and I will send you the link, and you can download every sheet.</p>
</div>
{library_band("printables-top")}
{anxiety}
{marriage}
{"".join(printable_card(k) for k in TOPIC_PRINTABLES)}
{fasting}
{library_band("printables-bottom", "Get the whole library")}
{more_band}'''
    write("pages/printables.html", head("Free Christian Printables | Word and Hope",
        "Free one-page Bible printables from pastor Matthew Schaefer on anxiety, marriage, confession, praying the Psalms, envy and contentment, knowing Christ, and fasting.", "/printables",
        ldjson("CollectionPage", "Free printables", "/printables")) + HEADER + body + footer())

# ---------------- Free library (unlisted, for subscribers) ----------------
LIBRARY_ITEMS = [
    ("On anxiety and knowing Christ", [
        ("Anxiety and Philippians 4", "One sheet, front and back, with five short steps from Philippians 4:6-9 and room to write.",
         "anxiety-and-philippians-4-worksheet.pdf", "anxiety-and-philippians-4-photo.jpg", "/anxiety-printable"),
        ("Gain and Loss", "Knowing Christ in Philippians 3. List what you count as gain and set it next to Christ. One page with room to write.",
         "philippians-3-gain-and-loss.pdf", "philippians-3-gain-and-loss-preview.jpg", "/philippians-3-printable")]),
    ("On the Psalms", [
        ("Coming Back to God", "Confession with Psalm 51. One page to work through alone with your Bible open.",
         "psalm-51-confession.pdf", "psalm-51-confession-preview.jpg", "/psalm-51-printable"),
        ("My Portion", "Envy and contentment in Psalm 73. One page with room to write.",
         "psalm-73-my-portion.pdf", "psalm-73-my-portion-preview.jpg", "/psalm-73-printable"),
        ("Praying the Psalms for a Week", "Seven psalms, one for each day, and two simple ways to pray them back to God.",
         "praying-the-psalms-for-a-week.pdf", "praying-the-psalms-for-a-week-preview.jpg", "/praying-the-psalms-printable")]),
    ("For your marriage", [
        ("Weekly Marriage Check-In", "One page for the two of you, about 15 to 20 minutes a week.",
         "weekly-marriage-check-in.pdf", "marriage-checkin-preview.jpg", "/marriage-checkin")]),
    ("On fasting", [
        ("A Simple First Fast", "A one-page guide to planning a fast from Matthew 6, with room to write.",
         "a-simple-first-fast.pdf", "a-simple-first-fast-preview.jpg", "/fasting-printable")]),
]

def build_free_library():
    secs = ""
    for heading, items in LIBRARY_ITEMS:
        cards = "".join(f'''<article class="lib-item">
  <a class="lib-img" href="/assets/{pdf}" aria-label="Download {esc(t)} (PDF)"><img src="/assets/{img}" alt="{esc(t)} printable" width="600" height="777" loading="lazy"></a>
  <h3>{esc(t)}</h3>
  <p>{esc(d)}</p>
  <p class="lib-links"><a class="btn" href="/assets/{pdf}">Download {esc(t)} PDF</a> <a class="btn-link" href="{about}">View sheet details</a></p>
</article>''' for t, d, pdf, img, about in items)
        secs += f'''<section class="block lib-sec"><div class="wrap"><p class="kicker">{esc(heading)}</p><div class="lib-grid">{cards}</div></div></section>\n'''
    comp = "".join(f'<li><a href="/classics/confessions/book-{n}-reading-companion.pdf">Book {n} Reading Companion (PDF)</a></li>' for n in range(1, 7))
    secs += f'''<section class="block lib-sec"><div class="wrap narrow"><p class="kicker">Augustine&rsquo;s Confessions</p>
<h2 class="block-h">Reading Companions</h2>
<p class="deck">Each one has a chapter map, key lines retold in plain English, deeper questions for a group or for yourself, a glossary, and a short reading plan. The comic and the text are free to read at <a href="/classics/">Classics of the Faith</a>.</p>
<ul class="plain-list lib-list">{comp}</ul></div></section>\n'''
    body = f'''<div class="wrap narrow topic-head">
  <p class="kicker">For subscribers</p>
  <h1>The free library</h1>
  <p class="deck">Thank you for joining Word and Hope. Everything on this page is yours to download, print, and share for personal and church use. New printables are added here, so bookmark this page.</p>
</div>
{secs}<section class="block lib-sec"><div class="wrap narrow prose"><p>Looking for a fuller 30-day study? See the <a href="/anxiety-workbook/">30-Day Biblical Anxiety Workbook</a> or the <a href="/pastors-planner-2027/">Pastor&rsquo;s Planner 2027</a>. If a link does not work, or you have a question, email me at <a href="mailto:{C["site"]["email"]}">{C["site"]["email"]}</a>. It comes straight to me.</p></div></section>
'''
    html = head("The free library | Word and Hope", "Free printables and reading guides for subscribers of Word and Hope.", "/free-library",
        '<link rel="stylesheet" href="/assets/free-library.css?v=lib1">') + HEADER + body + footer()
    html = html.replace('<meta name="robots" content="index, follow">', '<meta name="robots" content="noindex, nofollow">', 1)
    html = html.replace('<meta property="og:url"', '<meta property="og:url"', 1)
    write("pages/free-library.html", html)

def build_404():
    page = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Page Not Found | Word and Hope</title>
<meta name="description" content="This page doesn't exist. Nothing works perfectly this side of glory.">
<meta name="robots" content="noindex, follow">
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
{FONTS}
<link rel="stylesheet" href="/assets/base.css?v={CSS_V}">
<link rel="stylesheet" href="/assets/hub.css?v={CSS_V}">
</head>
<body>
''' + HEADER + f'''<section class="page-hero short">
  <div class="wrap">
    <div class="ph-text">
      <p class="kicker">Page not found</p>
      <h1>This link is broken.</h1>
      <p class="deck">Which, honestly, is on-brand for a world under the curse. Nothing works perfectly this side of glory.</p>
      <p class="hero-actions"><a class="btn" href="/">Go to the homepage</a> <a class="btn-link" href="/library">Browse all articles</a></p>
      <p class="fine" style="margin-top:32px">If you followed a link from elsewhere on the site, let me know at <a href="mailto:{C["site"]["email"]}">{C["site"]["email"]}</a>.</p>
    </div>
  </div>
</section>
<section class="block band-forest">
  <div class="wrap">
    <p class="kicker">Or start with a topic</p>
    {topic_cards(ALL_TOPICS, small=True)}
  </div>
</section>
''' + footer()
    write("404.html", page)

if __name__ == "__main__":
    build_home()
    for t in ALL_TOPICS: build_topic(t)
    build_topic(TOPICS["pastors"], planner=True)
    build_counseling(); build_contact(); build_partner(); build_privacy(); build_terms(); build_cookies(); build_refunds()
    build_marriage_checkin(); build_printables(); build_free_library(); build_404()
    for lp in LANDING_PAGES: build_landing(lp)
    print("built home, %d topic pages, counseling, contact, partner, privacy, terms, cookies, refunds, marriage check-in, printables" % (len(ALL_TOPICS) + 1))
