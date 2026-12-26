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
.reader{max-width:680px;margin:0 auto;padding:0 20px}
.reader h2.ch{font-size:22px;margin:2.2em 0 .6em;scroll-margin-top:16px}
.reader p{line-height:1.7}
.reader sup{font-family:var(--sans);font-size:11px;line-height:0}
.reader sup a{text-decoration:none;padding:0 1px}
.reader .refs{font-family:var(--sans);font-size:14px;color:var(--muted);border-top:1px solid var(--rule);margin:1.2em 0 0;padding:8px 0 0}
.reader .refs ol{margin:4px 0 0;padding-left:22px}
.reader .refs li{margin:2px 0}
.reader .refs a{text-decoration:none}
.reader .epnote{font-family:var(--sans);font-size:14px;background:var(--card);border-left:3px solid var(--forest);padding:8px 12px}
.chlist{display:flex;flex-wrap:wrap;gap:6px;margin:10px 0 24px;padding:0;list-style:none}
.chlist a{display:inline-block;min-width:44px;min-height:36px;line-height:36px;text-align:center;border:1px solid var(--rule);font-family:var(--sans);font-size:14px;text-decoration:none}
.chlist a:hover{background:var(--card)}
.booklist{columns:2;padding-left:20px}
.booklist li{margin:.3em 0}
@media (max-width:520px){.booklist{columns:1}}
.book-card{display:grid;grid-template-columns:180px 1fr;gap:22px;align-items:start;border:1px solid var(--rule);background:#fff8;padding:20px 24px;margin:20px 0}
.book-card-thumb{display:block;overflow:hidden;border:1px solid var(--rule);background:var(--card)}
.book-card-thumb img{width:100%;height:auto;display:block}
.book-card-body h3{font-family:var(--serif);font-size:1.45rem;margin:0 0 6px;line-height:1.2}
.book-card-body p{margin:0 0 12px;font-size:16.5px;line-height:1.55}
.book-card-eps{list-style:none;margin:0 0 12px;padding:0;font-family:var(--sans);font-size:14.5px}
.book-card-eps li{padding:5px 0;border-bottom:1px solid var(--rule)}
.book-card-eps li:last-child{border-bottom:0}
.book-card-eps .n{color:var(--muted);font-size:13px;margin-left:6px}
.book-card-meta{font-family:var(--sans);font-size:13.5px;color:var(--muted);margin:0}
@media (max-width:620px){.book-card{grid-template-columns:1fr;gap:14px}.book-card-thumb{max-width:240px}}
.bookpills{display:flex;flex-wrap:wrap;gap:8px;list-style:none;margin:14px 0 16px;padding:0}
.bookpills a{display:inline-block;padding:7px 12px;border:1px solid var(--rule);background:#fff8;font-family:var(--sans);font-size:13.5px;text-decoration:none;color:var(--ink)}
.bookpills a:hover{border-color:var(--accent);color:var(--accent)}
.totop{font-family:var(--sans);font-size:13px;text-align:right;margin:.4em 0 0}
footer.site{padding:52px 0 32px}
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
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600&family=Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,500;0,6..72,600;1,6..72,400;1,6..72,500&display=swap" rel="stylesheet">
<script type="application/ld+json">{json.dumps(ld,indent=1)}</script>
<style>{css}{EXTRA}</style>
</head>
<body>
<a class="skip-link" href="#main">Skip to main content</a>
<header class="site">
  <div class="site-wrap site-head-row">
    <a class="brand" href="/" aria-label="Word and Hope home">Word and Hope</a>
    <button class="nav-toggle" type="button" aria-expanded="false" aria-controls="site-nav" aria-label="Toggle navigation menu" onclick="var n=document.getElementById('site-nav'),o=n.classList.toggle('is-open');this.setAttribute('aria-expanded',o)">Menu</button>
    <nav class="primary" id="site-nav" aria-label="Primary">
      <a href="/#topics">Topics</a>
      <a href="/library">Articles</a>
      <a href="/classics/" aria-current="page">Classics</a>
      <a href="/printables">Printables</a>
      <a href="/topics/pastors">For Pastors</a>
      <a href="/counseling">Counseling</a>
      <a href="/contact">Contact</a>
    </nav>
  </div>
</header>
<main id="main">
{body}
</main>
<footer class="site">
  <div class="site-wrap">
    <div class="foot-grid">
      <div>
        <p class="foot-brand">Word and Hope</p>
        <p class="foot-desc">Bible-based articles, printables, and pastoral answers from Matthew Schaefer, pastor at First Baptist Church of Wellston.</p>
        <p class="foot-contact"><a href="mailto:matthew@wordandhope.com">matthew@wordandhope.com</a></p>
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
      <span>Retold from Augustine, <em>Confessions</em> (public domain).</span>
    </div>
  </div>
</footer>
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
EPS4=[("not-a-fly",1,"Not a Fly","A teacher for hire, a refused sacrifice, and an old doctor's warning.","Chapters 1 to 3"),
("one-soul-in-two-bodies",2,"One Soul in Two Bodies","A friend baptized, a joke refused, and a grief with nowhere to rest.","Chapters 4 to 9"),
("back-turned-to-the-light",3,"Back Turned to the Light","A lost book on beauty, a hunger for praise, and a mind facing the wrong way.","Chapters 10 to 16")]
EPS5=[("a-stylish-waiter",1,"A Stylish Waiter","A famous Manichee teacher, a polished speech, and questions he could not answer.","Chapters 1 to 7"),
("the-night-ship",2,"The Night Ship","Rowdy students, a lie at the harbor, and a fever in Rome.","Chapters 8 to 9"),
("led-without-knowing-it",3,"Led Without Knowing It","Doubts in Rome, a job in Milan, and a bishop named Ambrose.","Chapters 10 to 14")]
EPS6=[("the-silent-reader",1,"The Silent Reader","His mother comes to Milan, a bishop reads without a sound, and the Bible starts to make sense.","Chapters 1 to 5"),
("the-beggar-and-the-arena",2,"The Beggar and the Arena","A happy beggar, a friend who could not look away, and an axe that was not his.","Chapters 6 to 10"),
("tomorrow",3,"Tomorrow","A plan for a shared life, a marriage arranged, and the woman he sent away.","Chapters 11 to 16")]
EPS7=[("the-sponge-and-the-sea",1,"The Sponge and the Sea","A God he could not picture, a question about evil, and two babies born under the same stars.","Chapters 1 to 8"),
("the-light-above",2,"The Light Above","A stack of borrowed books, a light above his mind, and an answer about evil.","Chapters 9 to 15"),
("the-homeland-from-the-hill",3,"The Homeland from the Hill","A climb, a fall, and the letters of Paul.","Chapters 16 to 21")]
EPS8=[("the-orators-last-speech",1,"The Orator’s Last Speech","A fine pearl, a famous teacher who stood up in front of everyone, and a chain made of habit.","Chapters 1 to 5"),
("what-are-we-doing",2,"What Are We Doing?","A visitor, a book on a gaming table, and two friends who left everything in an afternoon.","Chapters 6 to 8"),
("take-it-and-read",3,"Take It and Read","A garden, a fig tree, a child’s voice, and one sentence from Paul.","Chapters 8 to 12")]
BK={1:EPS,2:EPS2,3:EPS3,4:EPS4,5:EPS5,6:EPS6,7:EPS7,8:EPS8}
# --- the plain-English translation (Matthew's), one page per book
import sys; sys.path.insert(0,"scripts")
import confessions_text as CT
TEXT=CT.load()
TX=f"{CF}/text"
def first_ch(chap): return int(re.search(r"\d+",chap).group(0))
def text_url(bn,c=None): return f"/{TX}/book-{bn}/"+(f"#c{bn}-{c}" if c else "")
GUIDE=f"/{CF}/book-1-reading-companion.pdf"
ENDPOINT="https://assets.mailerlite.com/jsonp/2843084/forms/207059235892102653/subscribe"
def signup(ep=None):
    return f'''<link rel="stylesheet" href="/assets/signup.css?v=wb5">
<section class="wh-signup" id="downloads"><div class="wh-in">
<div class="wh-copy"><p class="wh-kicker">Free downloads</p>
<h2>Get the printable guides</h2>
<p>Reading the comic is free and always will be. If you want the PDFs, enter your email and I will send you the link to my free library. It has the Reading Companion for each book we have finished, with a chapter map, key lines retold, deeper questions for a group or for yourself, a glossary, and a short reading plan, along with my other printables.</p></div>
<div class="wh-act"><form novalidate>
<div class="wh-fields"><label for="wh-email-conf" class="sr-only">Email address</label><input id="wh-email-conf" type="email" required placeholder="Your email address" autocomplete="email" aria-describedby="wh-fine-conf"><button type="submit">Email me the free library link</button></div>
<label class="wh-consent" for="wh-email-conf-consent"><input id="wh-email-conf-consent" type="checkbox" required><span>I agree to receive the requested free guides and occasional emails from Word and Hope, and I have read the <a href="/privacy">Privacy Policy</a>.</span></label>
</form>
<p class="wh-msg" role="status" aria-live="polite"></p>
<p class="wh-fine" id="wh-fine-conf">We collect only your email address. You will be asked to confirm it, and you can unsubscribe any time.</p></div>
</div></section>
<script src="/assets/signup.js?v=lib2" defer></script>'''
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
<p class="endnote"><a href="{text_url(bn,first_ch(chap))}">Read chapter {first_ch(chap)}</a></p>
<h2>About this series</h2>
<p>Classics of the Faith retells the great books of the Christian tradition as short illustrated episodes. The art is made with AI image tools and directed by me, and the lettering is set by hand. The story follows the original text. <a href="/classics/confessions/">See the whole series</a>.</p></div>
{signup(ep)}
<div class="tx"><details><summary>Read this episode as text</summary><p class="n">A text version of every panel, for screen readers and for anyone who prefers to read.</p>{transcript(panels)}</details></div>'''
        ld={"@context":"https://schema.org","@type":"ComicStory","name":f"{name} (Confessions, Book {bn}, Episode {ep})","description":f"Augustine's Confessions, Book {bn}, {chap.lower()}, retold in plain modern English as an illustrated web comic.","url":f"{SITE}/{CF}/{slug}/","image":OGE,"author":{"@type":"Person","name":"Matthew Schaefer"},"publisher":{"@type":"Organization","name":"Word and Hope","url":SITE},"datePublished":{1:"2026-12-16",2:"2026-12-17"}.get(bn,{7:"2026-12-22",8:"2026-12-25"}.get(bn,"2026-12-19")),"inLanguage":"en","isPartOf":{"@type":"CreativeWorkSeries","name":"Confessions","url":f"{SITE}/{CF}/"},"about":{"@type":"Book","name":"Confessions","author":{"@type":"Person","name":"Augustine of Hippo"}}}
        w(f"{CF}/{slug}/index.html",page(f"{CF}/{slug}/",f"{name}: Augustine's Confessions as a Web Comic | Word and Hope",f"Episode {ep} of {N}. Augustine's Confessions, Book {bn}, {chap.lower()}, retold in plain modern English as a short illustrated web comic. Free to read, with a printable reading companion.",body,OGE,ld))
for bn,EL in BK.items(): build_book(bn,EL)

# --- the translation: /classics/confessions/text/ and one page per book
NB=max(TEXT)
def booknav(bn,where):
    bits=[]
    if bn>1: bits.append(f'<a class="prev" href="{text_url(bn-1)}" rel="prev" title="Book {bn-1}">&lsaquo; Book {bn-1}</a>')
    else: bits.append('<span class="gap"></span>')
    if bn<NB: bits.append(f'<a class="next" href="{text_url(bn+1)}" rel="next" title="Book {bn+1}">Book {bn+1} &rsaquo;</a>')
    return f'<nav class="epnav" aria-label="Books ({where})">{"".join(bits)}</nav>'
def booklist():
    return '<ol class="booklist">'+"".join(f'<li><a href="{text_url(b)}">Book {b}</a> <span class="n">{len(TEXT[b])} chapters</span></li>' for b in sorted(TEXT))+'</ol>'
for bn,chs in sorted(TEXT.items()):
    starts={first_ch(chap):(slug,ep,name,chap) for slug,ep,name,sub,chap in BK.get(bn,[])}
    toc='<ul class="chlist">'+"".join(f'<li><a href="#c{bn}-{c}" aria-label="Chapter {c}">{c}</a></li>' for c,_ in chs)+'</ul>'
    secs=[]
    for c,body in chs:
        paras,refs=CT.chapter_html(bn,c,body)
        note=""
        if c in starts:
            slug,ep,name,chap=starts[c]
            note=f'<p class="epnote">This part is also a <a href="/{CF}/{slug}/">web comic</a>.</p>'
        secs.append(f'<section><h2 class="ch" id="c{bn}-{c}">{bn}.{c}</h2>{note}\n{paras}\n{refs}<p class="totop"><a href="#chapters">Back to chapters</a></p></section>')
    comic=""
    if bn in BK:
        comic=f'<p>Book {bn} is also a <a href="/{CF}/{BK[bn][0][0]}/">web comic</a>.</p>'
    body=f'''<div class="wrap"><p class="crumbs"><a href="/classics/">Classics of the Faith</a> &rsaquo; <a href="/{CF}/">Confessions</a> &rsaquo; <a href="/{TX}/">Plain-English text</a> &rsaquo; Book {bn}</p>
<section class="hero" style="padding:28px 0 12px"><p class="kicker">Augustine, Confessions &middot; Book {bn} of {NB}</p>
<h1>Confessions, Book {bn}</h1>
<p class="sub">Augustine&rsquo;s <em>Confessions</em> in plain modern English, translated by Matthew Schaefer. Free to read.</p></section></div>
{booknav(bn,"top")}
<div class="reader">{comic}
<h2 id="chapters" style="font-size:18px">Chapters</h2>{toc}
{"".join(secs)}
</div>
{booknav(bn,"bottom")}
<div class="wrap"><p class="endnote"><a href="/{TX}/">All 13 books</a></p></div>
{signup()}'''
    ld={"@context":"https://schema.org","@type":"Chapter","name":f"Confessions, Book {bn}","url":f"{SITE}/{TX}/book-{bn}/","position":bn,"inLanguage":"en","translator":{"@type":"Person","name":"Matthew Schaefer"},"publisher":{"@type":"Organization","name":"Word and Hope","url":SITE},"isPartOf":{"@type":"Book","name":"Confessions","url":f"{SITE}/{TX}/","author":{"@type":"Person","name":"Augustine of Hippo"}}}
    w(f"{TX}/book-{bn}/index.html",page(f"{TX}/book-{bn}/",f"Confessions, Book {bn}, in Plain Modern English | Word and Hope",f"Augustine's Confessions, Book {bn}, in a plain modern English translation with Scripture references. {len(chs)} chapters, free to read online.",body,OG,ld))
tb=f'''<div class="wrap"><p class="crumbs"><a href="/classics/">Classics of the Faith</a> &rsaquo; <a href="/{CF}/">Confessions</a> &rsaquo; Plain-English text</p>
<section class="hero" style="padding:28px 0 20px"><p class="kicker">Augustine, Confessions &middot; All {NB} books</p><h1>Confessions in Plain Modern English</h1>
<p class="sub">The whole of Augustine&rsquo;s <em>Confessions</em>, translated into plain modern English by Matthew Schaefer, with Scripture references for each chapter. Free to read.</p></section>
<h2>The books</h2>
{booklist()}
<p>Books {min(BK)} to {max(BK)} are also a <a href="/{CF}/">web comic</a>. Each book page has a list of its chapters at the top, so you can jump straight to the one you want.</p></div>
{signup()}'''
tld={"@context":"https://schema.org","@type":"Book","name":"Confessions (plain modern English translation)","url":f"{SITE}/{TX}/","inLanguage":"en","author":{"@type":"Person","name":"Augustine of Hippo"},"translator":{"@type":"Person","name":"Matthew Schaefer"},"publisher":{"@type":"Organization","name":"Word and Hope","url":SITE}}
w(f"{TX}/index.html",page(f"{TX}/","Augustine's Confessions in Plain Modern English | Word and Hope","The whole of Augustine's Confessions, all 13 books, in a plain modern English translation with Scripture references. Free to read online.",tb,OG,tld))

# --- series page
cards="".join(f'<h2>Book {bn}</h2>'+"".join(f'<h3>Episode {ep}: {e(name)}</h3><p>{e(sub)} {chap}.</p><p><a class="cta" href="/{CF}/{slug}/">Read Episode {ep}</a></p>' for slug,ep,name,sub,chap in EL) for bn,EL in BK.items())
t1=json.load(open(f"{CF}/a-restless-heart/panels.json"))["panels"][0]
sb=f'''<div class="wrap"><p class="crumbs"><a href="/classics/">Classics of the Faith</a> &rsaquo; Confessions</p>
<section class="hero" style="padding:28px 0 20px"><p class="kicker">Series &middot; Books 1 to 8</p><h1>Augustine&rsquo;s Confessions, as a Web Comic</h1>
<p class="sub">The first Western autobiography, retold in plain modern English as an illustrated web comic.</p></section>
<img src="/{CF}/a-restless-heart/img/p01-1200.webp" width="1200" height="{t1["h"]}" alt="{e(t1["alt"])}" style="max-width:min(520px,100%);margin:0 auto 24px">
<h2>Who was Augustine?</h2>
<p>Augustine (354 to 430) grew up in North Africa, became a teacher, and later a bishop. He is one of the most influential thinkers in Christian history. Around the year 397 he wrote the <em>Confessions</em>, often called the first Western autobiography.</p>
{cards}
<h2>Read the whole book</h2>
<p>All 13 books of the <em>Confessions</em> in plain modern English, free to read: <a href="/{TX}/">see the contents</a>.</p>
{booklist()}
<div class="card"><p><strong>Free downloads.</strong> Each Reading Companion goes deeper than the comic, with a chapter map, deeper questions, a glossary and a short reading plan. Reading is free. Enter your email under any episode and I will send you the PDFs.</p></div>
<h2>Coming next</h2>
<p>Book 9 follows Augustine out of his teaching post and into the waters of baptism, and then to a window in Ostia, where he and his mother talk about the life to come.</p></div>'''
sld={"@context":"https://schema.org","@type":"CreativeWorkSeries","name":"Confessions: a web comic","url":f"{SITE}/{CF}/","author":{"@type":"Person","name":"Matthew Schaefer"},"inLanguage":"en"}
w(f"{CF}/index.html",page(f"{CF}/","Augustine's Confessions as a Web Comic | Word and Hope","A plain-English web comic of Augustine's Confessions, Books 1 to 8, free to read with a printable reading companion.",sb,OG,sld))

# --- hub: the front door for Classics of the Faith
BOOKS=[dict(n=1,work="Confessions",title="Book 1: A Restless Heart",blurb="Augustine looks back at his birth, his school years and his first sins, and prays through all of it.",
 eps=[(slug,ep,name,chap) for slug,ep,name,sub,chap in EPS],
 text=1,
 guide="Book 1 Reading Companion, a 12-page printable for all three episodes."),
dict(n=2,work="Confessions",title="Book 2: The Pear Tree",blurb="Augustine at sixteen, a night in an orchard, and the question he cannot stop asking: why did I do it?",
 eps=[(slug,ep,name,chap) for slug,ep,name,sub,chap in EPS2],
 text=2,
 guide="Book 2 Reading Companion, a 9-page printable for both episodes."),
dict(n=3,work="Confessions",title="Book 3: Carthage",blurb="Augustine at eighteen in the big city: the theater, a book that set him on fire, a sect that caught him, and a mother who would not stop praying.",
 eps=[(slug,ep,name,chap) for slug,ep,name,sub,chap in EPS3],
 text=3,
 guide="Book 3 Reading Companion, an 11-page printable for all three episodes."),
dict(n=4,work="Confessions",title="Book 4: The Friend He Lost",blurb="Augustine in his twenties: a teacher for hire, a partner he never married, a friend whose death broke his heart, and a brilliant mind facing away from the light.",
 eps=[(slug,ep,name,chap) for slug,ep,name,sub,chap in EPS4],
 text=4,
 guide="Book 4 Reading Companion, an 11-page printable for all three episodes."),
dict(n=5,work="Confessions",title="Book 5: The Road to Milan",blurb="Augustine at twenty-nine: a famous teacher with no answers, a night ship to Rome behind his mother's back, a fever, and a bishop in Milan.",
 eps=[(slug,ep,name,chap) for slug,ep,name,sub,chap in EPS5],
 text=5,
 guide="Book 5 Reading Companion, an 11-page printable for all three episodes."),
dict(n=6,work="Confessions",title="Book 6: Tomorrow",blurb="Augustine at thirty in Milan: his mother arrives, a bishop reads in silence, his friend Alypius is caught by the games, and the woman he loves is sent away.",
 eps=[(slug,ep,name,chap) for slug,ep,name,sub,chap in EPS6],
 text=6,
 guide="Book 6 Reading Companion, an 11-page printable for all three episodes."),
dict(n=7,work="Confessions",title="Book 7: Where Is Evil From?",blurb="Augustine at thirty-one: a God he cannot picture, a question about evil that will not let him rest, a stack of borrowed books, and the letters of Paul.",
 eps=[(slug,ep,name,chap) for slug,ep,name,sub,chap in EPS7],
 text=7,
 guide="Book 7 Reading Companion, an 11-page printable for all three episodes."),
dict(n=8,work="Confessions",title="Book 8: The Garden in Milan",blurb="Augustine at thirty-one: sure of the truth and unable to move, until three stories, a fig tree and a child’s voice bring him to the end of himself.",
 eps=[(slug,ep,name,chap) for slug,ep,name,sub,chap in EPS8],
 text=8,
 guide="Book 8 Reading Companion, an 11-page printable for all three episodes.")]
def book_card(b):
    first_slug = b["eps"][0][0]
    panels = json.load(open(f"{CF}/{first_slug}/panels.json"))["panels"]
    first_panel = panels[1] if len(panels) > 1 else panels[0]
    thumb = f'/{CF}/{first_slug}/img/{first_panel["file"]}-640.webp'
    eps="".join(f'<li><a href="/{CF}/{slug}/">Episode {ep}: {e(name)}</a> <span class="n">{e(chap)}</span></li>' for slug,ep,name,chap in b["eps"])
    return f'''<article class="book-card">
  <a class="book-card-thumb" href="/{CF}/{first_slug}/"><img src="{thumb}" alt="{e(first_panel["alt"])}" width="640" height="{int(640*first_panel["h"]/first_panel["w"])}" loading="lazy"></a>
  <div class="book-card-body">
    <h3>{e(b["title"])}</h3>
    <p>{e(b["blurb"])}</p>
    <ul class="book-card-eps">{eps}</ul>
    <p class="book-card-meta"><a href="{text_url(b["text"])}">Plain-English text ({len(TEXT[b["text"]])} ch.)</a> &nbsp;&middot;&nbsp; <a href="#downloads">Free Reading Companion PDF</a></p>
  </div>
</article>'''
book_pills='<ul class="bookpills">'+"".join(f'<li><a href="{text_url(b)}">Book {b}</a></li>' for b in sorted(TEXT))+'</ul>'
hb=f'''<div class="wrap"><section class="hero" style="padding:40px 0 20px"><h1>Classics of the Faith</h1>
<p class="sub">Great Christian books in plain modern English, as illustrated web comics, readable text, and printable study guides. Free to read, no email needed.</p></section>
<h2>Augustine, <em>Confessions</em></h2>
{"".join(book_card(b) for b in BOOKS)}
<div class="card"><h2 style="margin-top:0">All 13 books in plain modern English</h2><p>Read the complete translation with Scripture references, free online:</p>
{book_pills}<p class="small" style="margin:0"><a href="/{TX}/">Full contents</a> &nbsp;&middot;&nbsp; <a href="/{CF}/">About the Confessions series</a></p></div></div>
{signup()}'''
hld={"@context":"https://schema.org","@type":"CollectionPage","name":"Classics of the Faith","url":f"{SITE}/classics/"}
w("classics/index.html",page("classics/","Classics of the Faith | Word and Hope","Christian classics in plain modern English: web comics, readable text and study guides. Reading is free. Email unlocks the PDF downloads.",hb,OG,hld))
print("built")
