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
<link href="https://fonts.googleapis.com/css2?family=Marcellus&family=PT+Serif:ital,wght@0,400;0,700;1,400&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/base.css">
<link rel="stylesheet" href="/assets/hub.css">
{extra}
</head>
<body>
'''

HEADER = '''<header class="site">
  <div class="wrap site-head-row">
    <a class="brand" href="/" aria-label="Word and Hope home">
      <img src="/assets/logo-dark.png" alt="Word and Hope" width="778" height="476">
    </a>
    <nav class="primary" aria-label="Primary">
      <a href="/topics/anxiety-and-waiting">Topics</a>
      <a href="/library">All Articles</a>
      <a href="/topics/pastors">For Pastors</a>
      <a href="/counseling">Counseling</a>
      <a href="/contact" class="nav-cta">Contact</a>
    </nav>
  </div>
</header>
<main>
'''

def footer():
    t = "".join(f'<li><a href="/topics/{x["slug"]}">{esc(x["name"])}</a></li>' for x in ALL_TOPICS)
    return f'''</main>
<footer class="site">
  <div class="wrap">
    <div class="foot-grid">
      <div>
        <img class="foot-logo" src="/assets/logo-dark.png" alt="Word and Hope" width="778" height="476">
        <p class="foot-desc">Bible-based articles and resources from Matthew Schaefer, pastor at First Baptist Church of Wellston.</p>
        <p class="foot-contact"><a href="mailto:{C["site"]["email"]}">{C["site"]["email"]}</a></p>
      </div>
      <div>
        <h3 class="foot-h">Topics</h3>
        <ul class="foot-list">{t}<li><a href="/topics/pastors">For Pastors</a></li></ul>
      </div>
      <div>
        <h3 class="foot-h">More</h3>
        <ul class="foot-list">
          <li><a href="/library">All articles</a></li>
          <li><a href="/pastors-planner-2027/">Pastor&rsquo;s Planner 2027</a></li>
          <li><a href="/counseling">Counseling</a></li>
          <li><a href="/partner">Support this ministry</a></li>
          <li><a href="/privacy">Privacy policy</a></li>
          <li><a href="/contact">Contact</a></li>
        </ul>
      </div>
    </div>
    <div class="foot-bottom"><span>&copy; Word and Hope</span><span>Matthew Schaefer</span></div>
  </div>
</footer>
</body>
</html>
'''

def card(a):
    return f'''<a class="acard" href="/{a["slug"]}.html">
  <span class="acard-img" style="background-image:url('{a["image"]}')"></span>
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

def latest_cards(n=6):
    """Newest first. A series takes one slot, however many parts it has."""
    cards, seen = [], set()
    for a in sorted(ARTICLES.values(), key=lambda a: a["date"], reverse=True):
        key = a.get("series")
        if not key:
            cards.append(card(a))
        elif key not in seen:
            seen.add(key)
            parts = sorted((x for x in ARTICLES.values() if x.get("series") == key), key=lambda x: x["series_part"])
            cards.append(series_card(key, parts) if len(parts) > 1 else card(a))
    return "".join(cards[:n])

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
def signup_block(kicker="Free printable", title="Anxiety and Philippians 4",
                 desc="One sheet, front and back, with five short steps and room to write out your answers. Enter your email and I will send it to you.",
                 endpoint=None, uid="wh-email"):
    ep = f' data-endpoint="{endpoint}"' if endpoint else ""
    return f'''<!-- wh-signup -->
<link rel="stylesheet" href="/assets/signup.css">
<section class="wh-signup" id="free-printable"{ep}><div class="wh-in">
<p class="wh-kicker">{kicker}</p>
<h2>{title}</h2>
<p>{desc}</p>
<form><label for="{uid}" style="position:absolute;left:-9999px">Email address</label><input id="{uid}" type="email" required placeholder="Your email address" autocomplete="email"><button type="submit">Send me the printable</button></form>
<p class="wh-msg" role="status" aria-live="polite"></p>
<p class="wh-fine">You will be asked to confirm your email. Unsubscribe any time.</p>
</div></section>
<script src="/assets/signup.js" defer></script>
<!-- /wh-signup -->
'''

MARRIAGE_ENDPOINT = "https://assets.mailerlite.com/jsonp/2843084/forms/206322052989191866/subscribe"

def marriage_signup():
    return signup_block("Free printable", "Weekly Marriage Check-In",
        "One page for the two of you, about 15 to 20 minutes a week. Enter your email and I will send it to you.",
        MARRIAGE_ENDPOINT, "wh-email-marriage")

def build_home():
    doors = "".join(
        f'<a class="door" href="/topics/{t["slug"]}" style="background-image:url(\'{ARTICLES[t["articles"][0]]["image"]}\')">'
        f'<span class="door-in"><span class="door-count">{len(t["articles"])} articles</span>'
        f'<span class="door-name">{esc(t["name"])}</span>'
        f'<span class="door-short">{esc(t["short"])}</span></span></a>'
        for t in ALL_TOPICS)
    body = f'''<section class="hero-home" style="background-image:url('https://images.unsplash.com/photo-1624753366058-882c02233174?auto=format&fit=crop&w=2000&q=80')">
  <div class="hero-in wrap">
    <p class="kicker">Word and Hope</p>
    <h1>Bible-based help for hard days.</h1>
    <p class="deck">Plain, Scripture-centered articles for people who are anxious, discouraged, struggling with sin, or trying to follow Christ in the middle of real life. Written by a pastor, free to read.</p>
    <p class="hero-actions"><a class="btn" href="/topics/anxiety-and-waiting">Start with anxiety and waiting</a> <a class="btn-link" href="#topics">Browse all topics</a></p>
  </div>
</section>

<section class="block" id="topics">
  <div class="wrap">
    <h2 class="block-h">Find what you are facing</h2>
    <div class="doors">{doors}</div>
  </div>
</section>

<section class="verse-band">
  <div class="wrap narrow">
    <p class="vb-text">&ldquo;Do not be anxious about anything, but in everything by prayer and supplication with thanksgiving let your requests be made known to God.&rdquo;</p>
    <p class="vb-ref">Philippians 4:6</p>
  </div>
</section>

<section class="block band-red">
  <div class="wrap two">
    <div>
      <p class="kicker">For pastors</p>
      <h2 class="block-h left">Planning a year of ministry?</h2>
      <p>The Pastor&rsquo;s Planner 2027 is a digital planner built for pastors, with sermon planning, pastoral care, and calendar pages. A free sample is on its page.</p>
      <p><a class="btn" href="/pastors-planner-2027/">See the Pastor&rsquo;s Planner</a> <a class="btn-link" href="/topics/pastors">Articles for pastors</a></p>
    </div>
  </div>
</section>

<section class="block">
  <div class="wrap">
    <h2 class="block-h">Latest articles</h2>
    <div class="agrid">{latest_cards()}</div>
    <p class="more"><a href="/library">See all {len(ARTICLES)} articles</a></p>
  </div>
</section>

{signup_block()}

<section class="block band-dark">
  <div class="wrap about">
    <img src="/assets/matthew.jpg" alt="Matthew Schaefer" width="200" height="200" loading="lazy">
    <div>
      <h2 class="block-h left">About Matthew</h2>
      <p>Matthew Schaefer is a pastor at First Baptist Church of Wellston in Ohio, a husband, and a father of four. He holds a degree in Bible and Pastoral Studies and is completing his M.Div. at Covenant Baptist Theological Seminary. These articles grow out of sermons he has preached. He is also the author of <em>The Overlooked Spiritual Discipline: Fasting</em>.</p>
      <p><a href="/counseling">About biblical counseling and availability</a></p>
    </div>
  </div>
</section>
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
    related = "".join(f'<li><a href="/topics/{x["slug"]}">{esc(x["name"])}</a></li>' for x in others)
    extra_box = ""
    if planner:
        extra_box = '''<div class="callout"><h2>Pastor&rsquo;s Planner 2027</h2>
<p>A digital ministry planner for pastors, with a free sample.</p>
<p><a class="btn" href="/pastors-planner-2027/">See the planner</a></p></div>'''
    ld = json.dumps({"@context":"https://schema.org","@type":"CollectionPage","name":t["name"],
        "url":f'{SITE}/topics/{t["slug"]}',"isPartOf":{"@type":"WebSite","name":"Word and Hope"}})
    body = f'''<div class="topic-banner" style="background-image:url('{arts[0]["image"].replace("w=900","w=2000")}')">
  <div class="wrap narrow topic-head">
    <p class="kicker"><a href="/">Word and Hope</a> / Topic</p>
    <h1>{esc(t["name"])}</h1>
    <p class="deck">{esc(t["intro"])}</p>
  </div>
</div>
{extra_box and '<div class="wrap narrow">'+extra_box+'</div>'}
<section class="block">
  <div class="wrap"><div class="agrid">{"".join(card(a) for a in arts)}</div></div>
</section>
{signup_block() if t["slug"] == "anxiety-and-waiting" else (marriage_signup() if t["slug"] == "marriage" else "")}
<section class="block alt">
  <div class="wrap narrow"><h2 class="block-h left">Other topics</h2><ul class="plain-list">{related}</ul></div>
</section>
'''
    write(f'topics/{t["slug"]}.html', head(TOPIC_SEO[t["slug"]][0] + " | Word and Hope", TOPIC_SEO[t["slug"]][1], f'/topics/{t["slug"]}',
        f'<script type="application/ld+json">{ld}</script>') + HEADER + body + footer())

# ---------------- Counseling / Contact / Partner / Privacy ----------------
def build_counseling():
    c = C
    faq = "".join(f'<details><summary>{esc(f["q"])}</summary>{paras(f["a"])}</details>' for f in c["faqs"])
    issues = "".join(f'<div class="issue"><h3>{esc(i["label"])}</h3><p>{esc(i["detail"])}</p></div>' for i in c["issues"])
    expect = "".join(f'<div class="exp"><span class="exp-n">{n:02d}</span><h3>{esc(i["label"])}</h3><p>{esc(i["detail"])}</p></div>'
                     for n, i in enumerate(c["whatToExpect"]["items"], 1))
    steps = "".join(f'<div class="step"><span class="step-n">{esc(x["step"])}</span><p>{esc(x["detail"])}</p></div>' for x in c["schedule"]["steps"])
    body = f'''<section class="cx-hero" style="background-image:url('/assets/counseling-hero.jpg')">
  <div class="wrap cx-hero-in">
    <p class="kicker">Biblical counseling</p>
    <h1>There is hope.</h1>
    <p class="deck">{esc(c["hero"]["body"][0])}</p>
    <p class="hero-actions"><a class="btn" href="/contact">Reach out</a> <a class="btn-link" href="#availability">A note on availability</a></p>
  </div>
</section>

<section class="block">
  <div class="wrap split">
    <div><p class="kicker">The approach</p><h2 class="block-h left">{esc(c["whatIsBiblicalCounseling"]["heading"])}</h2></div>
    <div class="prose">{paras(c["whatIsBiblicalCounseling"]["paragraphs"])}</div>
  </div>
</section>

<section class="block alt">
  <div class="wrap">
    <p class="kicker">What it covers</p>
    <h2 class="block-h left">Struggles biblical counseling addresses</h2>
    <p class="lead">{esc(c["issuesIntro"])}</p>
    <div class="issues">{issues}</div>
  </div>
</section>

<section class="block">
  <div class="wrap about">
    <img class="portrait" src="/assets/matthew.jpg" alt="Matthew Schaefer" width="320" height="320" loading="lazy">
    <div class="prose">
      <p class="kicker">Your counselor</p>
      <h2 class="block-h left">{esc(c["counselor"]["name"])}</h2>
      {paras(c["counselor"]["bio"])}
      <blockquote class="verse"><p>{esc(c["counselor"]["quote"]["text"].strip('"'))}</p><cite>{esc(c["counselor"]["quote"]["reference"])}</cite></blockquote>
    </div>
  </div>
</section>

<section class="block band-dark">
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

<section class="block alt">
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
  <form id="contact-form" novalidate>
    <label>Your name<input type="text" name="name" required></label>
    <label>Your email<input type="email" name="email" required></label>
    <label>Your message<textarea name="message" rows="6" required></textarea></label>
    <p id="form-msg" role="status" class="form-msg"></p>
    <button class="btn" type="submit">Send message</button>
    <p class="fine">This form opens your email application with your message ready to send. Nothing is stored on this site. You can also email <a href="mailto:{em}">{em}</a> directly.</p>
  </form>
</div></section>
<script>
document.getElementById('contact-form').addEventListener('submit', function(e){{
  e.preventDefault();
  var f=e.target, m=document.getElementById('form-msg');
  if(!f.name.value||!f.email.value||!f.message.value){{ m.textContent='Please fill in your name, email, and a short message.'; return; }}
  var s=encodeURIComponent('Message from '+f.name.value);
  var b=encodeURIComponent('Name: '+f.name.value+'\\nEmail: '+f.email.value+'\\n\\n'+f.message.value);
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
</div></section>
'''
    write("pages/partner.html", head("Support Word and Hope | Free Biblical Help Online", "Word and Hope offers biblical counseling and Bible articles on a donation basis. See how you can pray for and support this ministry.", "/partner", ldjson("WebPage", "Support Word and Hope", "/partner")) + HEADER + body + footer())

def build_privacy():
    p = C["privacy"]
    pts = "".join(f"<li>{esc(x)}</li>" for x in p["points"])
    body = f'''<div class="wrap narrow topic-head"><p class="kicker">Confidentiality</p><h1>{esc(p["heading"])}</h1></div>
<section class="block"><div class="wrap narrow prose">
  <p>{esc(p["intro"])}</p><p>{esc(p["subIntro"])}</p><ol class="plain-list num">{pts}</ol><p>{esc(p["closing"])}</p>
</div></section>
'''
    write("pages/privacy.html", head("Privacy Policy | Word and Hope", "How Word and Hope handles your email address, counseling information, and site data, and what stays confidential.", "/privacy", ldjson("WebPage", "Privacy Policy", "/privacy")) + HEADER + body + footer())

def build_marriage_checkin():
    body = f'''<div class="wrap narrow topic-head">
  <p class="kicker">Free printable</p>
  <h1>Weekly Marriage Check-In</h1>
  <p class="deck">A simple page to fill in together once a week: thankful, honest, and ready to serve each other, with a few Scripture passages to keep the conversation on solid ground.</p>
</div>
<section class="block"><div class="wrap narrow prose">
  <p><img src="/assets/marriage-checkin-preview.jpg" alt="Preview of the Weekly Marriage Check-In printable" width="600" height="776" style="max-width:100%;height:auto;border:1px solid #d9e0e4;display:block;margin:0 auto 1.5rem"></p>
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
'''
    write("pages/marriage-checkin.html", head("Weekly Marriage Check-In (Free Printable) | Word and Hope", "A free one-page Weekly Marriage Check-In for Christian couples: thankful, honest, and forward, with Scripture and a short prayer time.", "/marriage-checkin", ldjson("WebPage", "Weekly Marriage Check-In", "/marriage-checkin")) + HEADER + body + footer())

if __name__ == "__main__":
    build_home()
    for t in ALL_TOPICS: build_topic(t)
    build_topic(TOPICS["pastors"], planner=True)
    build_counseling(); build_contact(); build_partner(); build_privacy(); build_marriage_checkin()
    print("built home, %d topic pages, counseling, contact, partner, privacy" % (len(ALL_TOPICS) + 1))
