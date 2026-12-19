#!/usr/bin/env python3
"""Build /classics/, /classics/confessions/ and the three episode pages from classics/confessions/<slug>/panels.json.
Run from the repo root. Safe to run twice."""
import json, html, re
SITE="https://www.wordandhope.com"
e=html.escape
CF="classics/confessions"
head_css=open("pastors-planner-2027/index.html",encoding="utf-8").read()
css=re.search(r"<style>(.*?)</style>",head_css,re.S).group(1)
EXTRA="""
.panels{max-width:800px;margin:0 auto;padding:0}
.panels figure{margin:0}
.panels img{width:100%;height:auto;display:block}
.tx{max-width:720px;margin:0 auto;padding:0 20px}
.tx details{border-top:1px solid var(--rule);padding:14px 0}
.tx summary{font-family:var(--sans);cursor:pointer;font-weight:600}
.tx p{margin:.5em 0}
.tx .n{font-family:var(--sans);font-size:14px;color:var(--muted)}
.card{border:1px solid var(--rule);background:#fff8;padding:20px 24px;margin:20px 0}
.questions li{margin:.6em 0}
.crumbs{font-family:var(--sans);font-size:14px;color:var(--muted);margin:18px 0 0}
nav.epnav{display:flex;justify-content:space-between;gap:10px;max-width:800px;margin:0 auto;padding:12px 20px}
nav.epnav a{flex:0 0 auto;width:150px;min-height:44px;box-sizing:border-box;margin:0;display:flex;align-items:center;justify-content:center;padding:8px 12px;text-decoration:none;font-family:var(--sans);font-size:14px;font-weight:600;letter-spacing:0;border:1px solid var(--forest);line-height:1.2;white-space:nowrap}
nav.epnav a.prev{background:transparent;color:var(--forest)}
nav.epnav a.prev:hover{background:var(--card);color:var(--forest)}
nav.epnav a.next{background:var(--forest);color:#f1eee6;margin-left:auto}
nav.epnav a.next:hover{background:#12241f;color:#f1eee6}
nav.epnav span.gap{flex:1 1 0}
.endnote{text-align:center;margin:28px 0 0}
@media (max-width:420px){nav.epnav{padding:10px 12px}}
"""
def page(path,title,desc,body,og,ld,extra_head=""):
    canon=f"{SITE}/{path}"
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{canon}">
<meta name="robots" content="index, follow, max-image-preview:large">
<meta property="og:site_name" content="Word and Hope">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:type" content="website">
<meta property="og:url" content="{canon}">
<meta property="og:image" content="{og}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{e(title)}">
<meta name="twitter:description" content="{e(desc)}">
<meta name="twitter:image" content="{og}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600&family=Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,500;0,6..72,600;1,6..72,400;1,6..72,500&display=swap" rel="stylesheet">
<script type="application/ld+json">{json.dumps(ld,indent=1)}</script>
<style>{css}{EXTRA}</style>
</head>
<body>
<header class="site"><div class="wide"><a class="brand" href="/">Word and Hope</a>
<nav><a href="/library">Articles</a><a href="/classics/" aria-current="page">Classics of the Faith</a><a href="/counseling">Counseling</a></nav></div></header>
<main>
{body}
</main>
<footer class="site"><div class="wide">
<div><h3>Word and Hope</h3><p>Free Biblical Counseling<br><a href="mailto:matthew@wordandhope.com">matthew@wordandhope.com</a></p></div>
<div><h3>Explore</h3><ul><li><a href="/library">Sermon Articles</a></li><li><a href="/classics/">Classics of the Faith</a></li><li><a href="/counseling">Counseling</a></li><li><a href="/contact">Contact</a></li></ul></div>
<div style="max-width:320px"><p class="small">&copy; 2026 Word and Hope. Retold from Augustine, <em>Confessions</em> (public domain).</p></div>
</div></footer>
</body></html>
'''
OG=f"{SITE}/{CF}/a-restless-heart/img/p05-1200.webp"
def w(p,s):
    import os; os.makedirs(os.path.dirname(p),exist_ok=True); open(p,"w",encoding="utf-8").write(s)


EPS=[("a-restless-heart",1,"A Restless Heart","Praise, a puzzle, a ruined house, and a baby who glared.","Chapters 1 to 8"),
("the-boy-who-prayed-not-to-be-beaten",2,"The Boy Who Prayed Not to Be Beaten","School, play, a sickbed, and two languages.","Chapters 9 to 15"),
("smoke-and-wind",3,"Smoke and Wind","Applause, custom, boyhood sins, and a prayer of thanks.","Chapters 16 to 20")]
EPS2=[("sixteen",1,"Sixteen","Idle days, thorns of desire, a mother's warning, and a road at night.","Chapters 1 to 3"),
("for-no-reason",2,"For No Reason","A pear tree, a gang of friends, and one question: why did I do it?","Chapters 4 to 10")]
EPS3=[("in-love-with-loving",1,"In Love with Loving","Carthage, the theater, and a gang he could not quite join.","Chapters 1 to 3"),
("on-fire",2,"On Fire","A book by Cicero, a Bible that looked too plain, and a sect that fed him the sun and moon.","Chapters 4 to 6"),
("the-son-of-these-tears",3,"The Son of These Tears","Clever arguments, a mother's dream, and a bishop's promise.","Chapters 7 to 12")]
BK={1:EPS,2:EPS2,3:EPS3}
GUIDE=f"/{CF}/book-1-reading-companion.pdf"
ENDPOINT="https://assets.mailerlite.com/jsonp/2843084/forms/207059235892102653/subscribe"
def signup(ep=None):
    return f'''<link rel="stylesheet" href="/assets/signup.css?v=wb2">
<section class="wh-signup" id="downloads" data-endpoint="{ENDPOINT}"><div class="wh-in">
<div class="wh-copy"><p class="wh-kicker">Free downloads</p>
<h2>Get the printable guides</h2>
<p>Reading the comic is free and always will be. If you want the PDFs, enter your email and I will send you the Reading Companion for each book we have finished. They have a chapter map, key lines retold, deeper questions for a group or for yourself, a glossary, and a short reading plan. When the plain-English translation of the book is finished, I will send that too.</p></div>
<div class="wh-act"><form><label for="wh-email-conf" style="position:absolute;left:-9999px">Email address</label><input id="wh-email-conf" type="email" required placeholder="Your email address" autocomplete="email"><button type="submit">Send me the downloads</button></form>
<p class="wh-msg" role="status" aria-live="polite"></p>
<p class="wh-fine">You will be asked to confirm your email. Unsubscribe any time.</p></div>
</div></section>
<script src="/assets/signup.js?v=wb2" defer></script>'''
def fig(slug,p,first):
    f=p["file"]; E=f"/{CF}/{slug}/img"
    load='fetchpriority="high"' if first else 'loading="lazy"'
    return f'<figure><img src="{E}/{f}-1200.webp" srcset="{E}/{f}-640.webp 640w, {E}/{f}-1200.webp 1200w" sizes="(max-width:800px) 100vw, 800px" width="{p["w"]}" height="{p["h"]}" alt="{e(p["alt"])}" {load}></figure>'
def transcript(panels):
    tx=[]
    for p in panels:
        bits=[f'<span class="n">Panel {p["n"]}.</span> {e(p["alt"])}']
        for t in p.get("text",[]): bits.append(e(t))
        if p.get("narrator"): bits.append(f'Narrator: {e(p["narrator"])}')
        if p.get("augustine"): bits.append(f'Augustine: {e(p["augustine"])}')
        if p.get("hand"): bits.append(f'Handwritten line: {e(p["hand"])}')
        for b in p.get("bubbles",[]): bits.append(f'Speech: {e(b)}')
        tx.append("<p>"+"<br>".join(bits)+"</p>")
    return "".join(tx)
# Every episode across every book, in reading order. Prev/next links come from this list,
# so a new book added to BK links in automatically.
ALL=[(bn,slug,ep,name) for bn,EL in sorted(BK.items()) for slug,ep,name,sub,chap in EL]
def ep_label(bn,ep,name): return f"Book {bn}, Episode {ep}: {name}"
def epnav(slug,where):
    i=[a[1] for a in ALL].index(slug)
    bits=[]
    if i>0:
        b,s2,ep,name=ALL[i-1]
        bits.append(f'<a class="prev" href="/{CF}/{s2}/" rel="prev" title="{e(ep_label(b,ep,name))}">&lsaquo; Last episode</a>')
    else: bits.append('<span class="gap"></span>')
    if i<len(ALL)-1:
        b,s2,ep,name=ALL[i+1]
        bits.append(f'<a class="next" href="/{CF}/{s2}/" rel="next" title="{e(ep_label(b,ep,name))}">Next episode &rsaquo;</a>')
    return f'<nav class="epnav" aria-label="Episodes ({where})">{"".join(bits)}</nav>'
def build_book(bn,EL):
    N=len(EL)
    for i,(slug,ep,name,sub,chap) in enumerate(EL):
        panels=json.load(open(f"{CF}/{slug}/panels.json"))["panels"]
        figs="\n".join(fig(slug,p,k==0) for k,p in enumerate(panels))
        OGE=f"{SITE}/{CF}/{slug}/img/p02-1200.webp"
        endnote=""
        if ep==N:
            endnote=f'<p class="endnote">That is the end of Book {bn}.' + ("" if bn+1 in BK else f' Book {bn+1} is coming soon.') + '</p>'
        lab=f"Episode {ep}" if bn==1 else f"Book {bn}, Episode {ep}"
        body=f'''<div class="wrap"><p class="crumbs"><a href="/classics/">Classics of the Faith</a> &rsaquo; <a href="/classics/confessions/">Confessions</a> &rsaquo; {lab}</p>
<section class="hero" style="padding:28px 0 20px"><p class="kicker">Episode {ep} of {N} &middot; Book {bn}, {chap.lower()}</p>
<h1>{e(name)}: Augustine&rsquo;s Confessions as a Web Comic</h1>
<p class="sub">Augustine&rsquo;s <em>Confessions</em>, Book {bn}, retold in plain modern English. Scroll down to read.</p></section></div>
{epnav(slug,"top")}
<div class="panels">{figs}</div>
<div class="wrap">{endnote}</div>
{epnav(slug,"bottom")}
<div class="wrap">
<h2>About this series</h2>
<p>Classics of the Faith retells the great books of the Christian tradition as short illustrated episodes. The art is made with AI image tools and directed by me, and the lettering is set by hand. The story follows the original text. <a href="/classics/confessions/">See the whole series</a>.</p></div>
{signup(ep)}
<div class="tx"><details><summary>Read this episode as text</summary><p class="n">A text version of every panel, for screen readers and for anyone who prefers to read.</p>{transcript(panels)}</details></div>'''
        ld={"@context":"https://schema.org","@type":"ComicStory","name":f"{name} (Confessions, Book {bn}, Episode {ep})","description":f"Augustine's Confessions, Book {bn}, {chap.lower()}, retold in plain modern English as an illustrated web comic.","url":f"{SITE}/{CF}/{slug}/","image":OGE,"author":{"@type":"Person","name":"Matthew Schaefer"},"publisher":{"@type":"Organization","name":"Word and Hope","url":SITE},"datePublished":{1:"2026-12-16",2:"2026-12-17"}.get(bn,"2026-12-19"),"inLanguage":"en","isPartOf":{"@type":"CreativeWorkSeries","name":"Confessions","url":f"{SITE}/{CF}/"},"about":{"@type":"Book","name":"Confessions","author":{"@type":"Person","name":"Augustine of Hippo"}}}
        w(f"{CF}/{slug}/index.html",page(f"{CF}/{slug}/",f"{name}: Augustine's Confessions as a Web Comic | Word and Hope",f"Episode {ep} of {N}. Augustine's Confessions, Book {bn}, {chap.lower()}, retold in plain modern English as a short illustrated web comic. Free to read, with a printable reading companion.",body,OGE,ld))
for bn,EL in BK.items(): build_book(bn,EL)

# --- series page
cards="".join(f'<h2>Book {bn}</h2>'+"".join(f'<h3>Episode {ep}: {e(name)}</h3><p>{e(sub)} {chap}.</p><p><a class="cta" href="/{CF}/{slug}/">Read Episode {ep}</a></p>' for slug,ep,name,sub,chap in EL) for bn,EL in BK.items())
t1=json.load(open(f"{CF}/a-restless-heart/panels.json"))["panels"][0]
sb=f'''<div class="wrap"><p class="crumbs"><a href="/classics/">Classics of the Faith</a> &rsaquo; Confessions</p>
<section class="hero" style="padding:28px 0 20px"><p class="kicker">Series &middot; Books 1 to 3</p><h1>Augustine&rsquo;s Confessions, as a Web Comic</h1>
<p class="sub">The first Western autobiography, retold in plain modern English as an illustrated web comic.</p></section>
<img src="/{CF}/a-restless-heart/img/p01-1200.webp" width="1200" height="{t1["h"]}" alt="{e(t1["alt"])}" style="max-width:min(520px,100%);margin:0 auto 24px">
<h2>Who was Augustine?</h2>
<p>Augustine (354 to 430) grew up in North Africa, became a teacher, and later a bishop. He is one of the most influential thinkers in Christian history. Around the year 397 he wrote the <em>Confessions</em>, often called the first Western autobiography.</p>
{cards}
<div class="card"><p><strong>Free downloads.</strong> Each Reading Companion goes deeper than the comic, with a chapter map, deeper questions, a glossary and a short reading plan. Reading is free. Enter your email under any episode and I will send you the PDFs.</p></div>
<h2>Coming next</h2>
<p>Book 4 follows Augustine as a young teacher, and the friend he lost.</p></div>'''
sld={"@context":"https://schema.org","@type":"CreativeWorkSeries","name":"Confessions: a web comic","url":f"{SITE}/{CF}/","author":{"@type":"Person","name":"Matthew Schaefer"},"inLanguage":"en"}
w(f"{CF}/index.html",page(f"{CF}/","Augustine's Confessions as a Web Comic | Word and Hope","A plain-English web comic of Augustine's Confessions, Books 1 to 3, free to read with a printable reading companion.",sb,OG,sld))

# --- hub: the front door for Classics of the Faith
BOOKS=[dict(n=1,work="Confessions",title="Book 1: A Restless Heart",blurb="Augustine looks back at his birth, his school years and his first sins, and prays through all of it.",
 eps=[(slug,ep,name,chap) for slug,ep,name,sub,chap in EPS],
 text="In progress. The plain-English text of Book 1 will be posted here for free reading.",
 guide="Book 1 Reading Companion, a 12-page printable for all three episodes."),
dict(n=2,work="Confessions",title="Book 2: The Pear Tree",blurb="Augustine at sixteen, a night in an orchard, and the question he cannot stop asking: why did I do it?",
 eps=[(slug,ep,name,chap) for slug,ep,name,sub,chap in EPS2],
 text="In progress. The plain-English text of Book 2 will be posted here for free reading.",
 guide="Book 2 Reading Companion, a 9-page printable for both episodes."),
dict(n=3,work="Confessions",title="Book 3: Carthage",blurb="Augustine at eighteen in the big city: the theater, a book that set him on fire, a sect that caught him, and a mother who would not stop praying.",
 eps=[(slug,ep,name,chap) for slug,ep,name,sub,chap in EPS3],
 text="In progress. The plain-English text of Book 3 will be posted here for free reading.",
 guide="Book 3 Reading Companion, an 11-page printable for all three episodes.")]
def book_card(b):
    eps="".join(f'<li><a href="/{CF}/{slug}/">Episode {ep}: {e(name)}</a> <span class="n">{e(chap)}</span></li>' for slug,ep,name,chap in b["eps"])
    return f'''<div class="card"><h2 style="margin-top:0">{e(b["title"])}</h2><p>{e(b["blurb"])}</p>
<h3>Read the comic <span class="n">Free</span></h3><ul>{eps}</ul>
<h3>Read the plain-English text <span class="n">Free</span></h3><p>{e(b["text"])}</p>
<h3>Reading guide <span class="n">PDF, sent by email</span></h3><p>{e(b["guide"])} <a href="#downloads">Get it by email</a>.</p></div>'''
hb=f'''<div class="wrap"><section class="hero" style="padding:40px 0 20px"><h1>Classics of the Faith</h1>
<p class="sub">Great Christian books in plain modern English, as web comics, readable text and study guides. Start with Augustine&rsquo;s <em>Confessions</em>.</p></section>
<h2>How it works</h2>
<p>Everything you read here is free, with no email needed: the comics and the text. If you want the PDF downloads (the reading guides, and later the translated book), enter your email once <a href="#downloads">below</a> and I will send them all.</p>
<h2>Augustine, Confessions</h2>
{"".join(book_card(b) for b in BOOKS)}
<p><a href="/{CF}/">About the Confessions series</a></p></div>
{signup()}'''
hld={"@context":"https://schema.org","@type":"CollectionPage","name":"Classics of the Faith","url":f"{SITE}/classics/"}
w("classics/index.html",page("classics/","Classics of the Faith | Word and Hope","Christian classics in plain modern English: web comics, readable text and study guides. Reading is free. Email unlocks the PDF downloads.",hb,OG,hld))
print("built")
