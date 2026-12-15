"""Build the one-page topic printables (PDF + preview JPG) in the Workbook style.

Usage: python3 scripts/make_printables.py [slug ...]
Writes assets/<slug>.pdf and assets/<slug>-preview.jpg.
Needs node with playwright (Chromium) and pdftoppm.
"""
import html
import os
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTS = ("https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600"
         "&family=Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,500;0,6..72,600;1,6..72,400;1,6..72,500&display=swap")

CSS = """
@page{size:Letter;margin:0}
*{box-sizing:border-box}
html,body{margin:0;padding:0}
body{font-family:'Newsreader',Georgia,serif;color:#1c2b27;background:#fff;-webkit-print-color-adjust:exact;print-color-adjust:exact}
.sheet{width:8.5in;height:11in;padding:0.42in 0.6in 0.36in;display:flex;flex-direction:column;position:relative}
.sheet:before{content:"";position:absolute;left:0;right:0;top:0;height:0.16in;background:#1f3a34}
.top{display:flex;justify-content:space-between;align-items:baseline;font-family:'IBM Plex Sans',sans-serif;font-size:8.5pt;letter-spacing:.12em;text-transform:uppercase;color:#5b6a64;border-bottom:1px solid #cdc6b6;padding-bottom:5pt}
.top .mark{color:#1f3a34;font-family:'Newsreader',serif;font-size:12.5pt;letter-spacing:0;text-transform:none;font-weight:600}
h1{font-size:26pt;line-height:1.05;margin:9pt 0 1pt;color:#1f3a34;font-weight:500}
.sub{font-style:italic;color:#5b6a64;font-size:10.5pt;margin:0 0 9pt}
.verse{background:#dfe5da;border-left:3pt solid #a8532f;padding:6pt 11pt;font-style:italic;font-size:11pt;line-height:1.4;margin:0 0 9pt}
.verse b{font-style:normal;font-family:'IBM Plex Sans',sans-serif;font-size:8.5pt;font-weight:600;color:#1f3a34;letter-spacing:.04em;white-space:nowrap}
.intro{font-size:10.5pt;line-height:1.4;margin:0 0 4pt}
.sec{margin-top:5pt}
h2{font-size:14pt;color:#1f3a34;margin:0 0 1pt;font-weight:600;display:flex;align-items:baseline;gap:8pt}
h2 .ref{font-family:'IBM Plex Sans',sans-serif;font-size:8pt;font-weight:500;color:#a8532f;letter-spacing:.06em;text-transform:uppercase}
.q{font-size:9.5pt;font-style:italic;color:#3a4a45;margin:0 0 2pt;line-height:1.35}
.p{font-size:10pt;line-height:1.4;margin:0 0 1pt}
.ask{font-family:'IBM Plex Sans',sans-serif;font-size:9.6pt;font-weight:500;color:#1c2b27;margin:2pt 0 0;line-height:1.35}
.lines{margin-top:2pt}
.lines span{display:block;height:18pt;border-bottom:1px solid #a9b5a3}
.two{display:grid;grid-template-columns:1fr 1fr;gap:12pt}
.box{border:1px solid #cdc6b6;background:#fff;padding:6pt 9pt}
.box h3{margin:0 0 2pt;font-family:'IBM Plex Sans',sans-serif;font-size:8.5pt;letter-spacing:.08em;text-transform:uppercase;color:#a8532f;font-weight:600}
.box p{margin:0;font-size:9pt;line-height:1.3}
.day{display:grid;grid-template-columns:1.15in 1fr;gap:10pt;border-top:1px solid #cdc6b6;padding:4pt 0 1pt}
.day .d{font-family:'IBM Plex Sans',sans-serif;font-size:8.5pt;text-transform:uppercase;letter-spacing:.08em;color:#5b6a64;line-height:1.3}
.day .d strong{display:block;font-family:'Newsreader',serif;text-transform:none;letter-spacing:0;font-size:12.5pt;color:#1f3a34;font-weight:600}
.day .d em{display:block;font-family:'Newsreader',serif;text-transform:none;letter-spacing:0;font-size:9.5pt;color:#a8532f}
.day .lines span{height:17.5pt}
.cols{display:grid;grid-template-columns:1fr 1fr;gap:14pt}
.colh{font-family:'IBM Plex Sans',sans-serif;font-size:8.5pt;letter-spacing:.08em;text-transform:uppercase;color:#a8532f;font-weight:600;border-bottom:1.5pt solid #1f3a34;padding-bottom:2pt}
.fields{display:grid;grid-template-columns:1fr 1fr;gap:3pt 14pt;margin-top:3pt}
.fields label{display:block;font-family:'IBM Plex Sans',sans-serif;font-size:8pt;letter-spacing:.08em;text-transform:uppercase;color:#a8532f;font-weight:600;margin-top:3pt}
.fields .lines span{height:17pt}
.close{margin-top:auto;padding-top:5pt}
.pre{font-size:10pt;text-align:center;margin:0 0 3pt;color:#3a4a45}
.closing{font-size:10.5pt;line-height:1.4;font-style:italic;text-align:center;color:#1f3a34;margin:0 0 7pt}
.foot{display:flex;justify-content:space-between;font-family:'IBM Plex Sans',sans-serif;font-size:7.5pt;color:#5b6a64;border-top:1px solid #cdc6b6;padding-top:4pt}
"""


def e(s):
    return html.escape(s, quote=False)


def lines(n):
    return '<div class="lines">' + "<span></span>" * n + "</div>"


def section(title, ref, quote, text, ask, n):
    q = f'<p class="q">&ldquo;{e(quote)}&rdquo;</p>' if quote else ""
    t = f'<p class="p">{e(text)}</p>' if text else ""
    return (f'<div class="sec"><h2>{e(title)}<span class="ref">{e(ref)}</span></h2>{q}{t}'
            f'<p class="ask">{e(ask)}</p>{lines(n)}</div>')


def sheet(title, sub, topic, topic_path, verse, verse_ref, intro, body, closing, closing_ref, pre=""):
    return f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>{e(title)}</title>
<link rel="stylesheet" href="{FONTS}"><style>{CSS}</style></head><body><div class="sheet">
<div class="top"><span class="mark">Word and Hope</span><span>Free printable &middot; {e(topic)}</span></div>
<h1>{e(title)}</h1>
<p class="sub">{e(sub)}</p>
<div class="verse">&ldquo;{e(verse)}&rdquo; <b>{e(verse_ref)}</b></div>
<p class="intro">{e(intro)}</p>
{body}
<div class="close">{'<p class="pre">'+e(pre)+'</p>' if pre else ''}<p class="closing">&ldquo;{e(closing)}&rdquo; <span style="font-style:normal;font-family:'IBM Plex Sans',sans-serif;font-size:8pt;color:#a8532f;letter-spacing:.05em">{e(closing_ref)}</span></p>
<div class="foot"><span>Free to print and share for personal and church use.</span><span>More on this topic: wordandhope.com{e(topic_path)}</span></div></div>
</div></body></html>"""


# ---------------------------------------------------------------- content

def confession():
    body = "".join([
        section("Ask for mercy", "Psalm 51:1-2",
                "Have mercy on me, O God, according to your steadfast love; according to your abundant mercy blot out my transgressions.",
                "David starts with who God is before he says what he did.",
                "What do you know about God's steadfast love that gives you courage to come to him now?", 2),
        section("Name it plainly", "Psalm 51:3-4",
                "For I know my transgressions, and my sin is ever before me. Against you, you only, have I sinned.",
                "David uses three words: transgression, crossing a line on purpose; iniquity, a heart bent crooked; and sin, missing the mark. He does not soften it, and he sees that it is first against God.",
                "Write what you did in plain words, with no excuse attached.", 3),
        section("Ask to be washed", "Psalm 51:7",
                "Purge me with hyssop, and I shall be clean; wash me, and I shall be whiter than snow.",
                "You cannot clean this yourself, and you do not have to. “If we confess our sins, he is faithful and just to forgive us” (1 John 1:9).",
                "Write a short prayer asking God to wash you, and thank him that Christ has paid for this sin.", 2),
        section("Ask for a new heart", "Psalm 51:10-12",
                "Create in me a clean heart, O God, and renew a right spirit within me.",
                "Forgiveness is not the end of it. David asks for a clean heart and a willing spirit so that he will walk differently.",
                "What desire sits underneath this sin? What is one step of obedience you will take this week?", 2),
        section("Make it right", "James 5:16",
                "Therefore, confess your sins to one another and pray for one another, that you may be healed.",
                "Sin against God often hurts people too. David's confession was sung before the congregation.",
                "Is there someone you need to ask for forgiveness, or someone who should pray with you? Who, and when?", 2),
    ])
    return sheet("Coming Back to God", "Confession with Psalm 51. A guided page by Matthew Schaefer",
                 "Sin and Repentance", "/topics/sin-and-repentance",
                 "A broken and contrite heart, O God, you will not despise.", "Psalm 51:17",
                 "David wrote this psalm after Nathan the prophet confronted him. He did not hide or argue. He came back to God and asked for mercy. Sit down alone with Psalm 51 open, go slowly, and be honest. No one else needs to read this page.",
                 body,
                 "Restore to me the joy of your salvation, and uphold me with a willing spirit.", "Psalm 51:12")


def psalms_week():
    days = [
        ("Sunday", "Psalm 145", "Adoration", "Pray verses 1 to 9 as written. Then name one thing about God's greatness you have seen this week."),
        ("Monday", "Psalm 51", "Confession", "Pray verses 1 to 12. Tell God plainly what you need to confess, and thank him that he does not despise a contrite heart."),
        ("Tuesday", "Psalm 107", "Thanksgiving", "Read it as a list of rescues. Write down one way God has rescued you, and thank the Giver, not only the gift."),
        ("Wednesday", "Psalm 23", "Trust", "Pray it line by line in your own words. Where do you need the Shepherd to lead you right now?"),
        ("Thursday", "Psalm 42", "When you are downcast", "Pray verse 5 to your own soul. What have you been telling yourself, and what does hope in God say back?"),
        ("Friday", "Psalm 63", "Longing for God", "Pray verses 1 to 8. What would it look like today to believe that his steadfast love is better than life?"),
        ("Saturday", "Psalm 90", "Numbering our days", "Pray verse 12. What would a heart of wisdom do with the week ahead?"),
    ]
    rows = "".join(
        f'<div class="day"><div class="d">{d}<strong>{ps}</strong><em>{e(theme)}</em></div>'
        f'<div><p class="p">{e(txt)}</p>{lines(2)}</div></div>' for d, ps, theme, txt in days)
    body = f"""<div class="two" style="margin:2pt 0 8pt">
<div class="box"><h3>As it is written</h3><p>Pray the psalm almost word for word, changing only the pronouns so you are speaking to God. On days you have no words of your own, you are praying words he has already given.</p></div>
<div class="box"><h3>In your own words</h3><p>Pray the psalm's themes in your own words. Bring in your own life and other Scripture. This is slower, and it makes the same truths personal.</p></div>
</div>{rows}"""
    return sheet("Praying the Psalms for a Week", "Seven psalms, two ways to pray them. A guided page by Matthew Schaefer",
                 "Prayer and Worship", "/topics/prayer-and-worship",
                 "I will extol you, my God and King, and bless your name forever and ever.", "Psalm 145:1",
                 "A child learns to talk by hearing a parent's words and saying them back, and we learn to pray the same way. Take a few minutes each day, start with praise, and write down one line you prayed.",
                 body,
                 "Lord, teach us to pray.", "Luke 11:1",
                 pre="This week, also find a time to pray with others, even if all you do is listen.")


def portion():
    body = "".join([
        section("Say what you see", "Psalm 73:2-3",
                "But as for me, my feet had almost stumbled... For I was envious of the arrogant when I saw the prosperity of the wicked.",
                "Asaph is honest, and much of what he sees is true. Envy grows when we measure our life against someone else's.",
                "Whose life, or what in it, have you been measuring yours against lately?", 2),
        section("Name the expectation", "Psalm 73:13",
                "All in vain have I kept my heart clean and washed my hands in innocence.",
                "Underneath envy is often a belief that God owes us a good life for our obedience.",
                "What did you expect following God would get you? Where do you feel he has not come through?", 2),
        section("Go into the sanctuary", "Psalm 73:16-17",
                "Until I went into the sanctuary of God; then I discerned their end.",
                "Nothing changed about the wicked. Asaph's view changed when he came before God, among God's people, with God's word open.",
                "Bring this to God before you bring it to anyone else. What does his word say about how this story ends?", 2),
        section("Look at your own heart", "Psalm 73:21-22",
                "When my soul was embittered, when I was pricked in heart, I was brutish and ignorant; I was like a beast toward you.",
                "Envy made Asaph like a goat with its head stuck through the fence, reaching for the grass on the other side and forgetting the farmer who fed it.",
                "What has envy made you forget about what God has already given you?", 2),
        section("Claim your portion", "Psalm 73:23-26",
                "Nevertheless, I am continually with you; you hold my right hand... God is the strength of my heart and my portion forever.",
                "Asaph does not get out by making his list of blessings longer. He sees that God himself is his portion, and has been holding him all along.",
                "Write what you have in God that the people you envy cannot take and do not have.", 3),
    ])
    return sheet("My Portion", "Envy and contentment in Psalm 73. A guided page by Matthew Schaefer",
                 "Envy and Contentment", "/topics/envy-and-contentment",
                 "Whom have I in heaven but you? And there is nothing on earth that I desire besides you.", "Psalm 73:25",
                 "When envy makes you doubt that God is good, you do not first need better circumstances. You need God. Read Psalm 73 slowly, then work through it with a pen.",
                 body,
                 "But for me it is good to be near God; I have made the Lord GOD my refuge.", "Psalm 73:28")


def gain_loss():
    col = lambda h: f'<div><div class="colh">{h}</div>{lines(5)}</div>'
    body = "".join([
        section("Count what you have", "Philippians 3:4-7",
                "But whatever gain I had, I counted as loss for the sake of Christ.",
                "Paul had a long list: pedigree, training, a blameless record. List what you lean on to feel secure or worth something. Some of it may be good things, like family, work, reputation, or a record of serving.",
                "", 0),
        f'<div class="cols" style="margin-top:3pt">{col("What I count as gain")}{col("What it is worth next to Christ")}</div>',
        section("Keep counting", "Philippians 3:8",
                "I count everything as loss because of the surpassing worth of knowing Christ Jesus my Lord.",
                "Paul says “I count,” present tense, thirty years after the Damascus road. This is a decision he keeps making. John Chrysostom put it this way: \u201cWhen the sun hath appeared, it is lost to sit by a candle.\u201d",
                "Which of these is hardest to count as loss right now, and why?", 2),
        section("Know him", "Philippians 3:9-10",
                "And be found in him, not having a righteousness of my own that comes from the law, but that which comes through faith in Christ.",
                "This is knowing Christ, not only knowing about him.",
                "What will you do this week to know him better: in his word, in prayer, among his people?", 2),
        section("Press on", "Philippians 3:13-14",
                "One thing I do: forgetting what lies behind and straining forward to what lies ahead, I press on.",
                "You are not there yet, and neither was Paul. Christ Jesus has made you his own (3:12).",
                "What do you need to leave behind, and what is one step forward?", 2),
    ])
    return sheet("Gain and Loss", "Knowing Christ in Philippians 3. A guided page by Matthew Schaefer",
                 "Knowing Christ", "/topics/knowing-christ",
                 "That I may know him and the power of his resurrection, and may share his sufferings, becoming like him in his death.", "Philippians 3:10",
                 "Paul had built a fortune of religious privilege, and when he met Christ he saw that all of it was loss next to knowing him. This page helps you do the same counting. Read Philippians 3:1-14 first.",
                 body,
                 "I press on to make it my own, because Christ Jesus has made me his own.", "Philippians 3:12")


def fasting():
    fields = [("When I will fast", "Day, and from which meal to which meal"),
              ("What I will go without", "One meal, two, or a full day"),
              ("What I will do at meal times", "Read, pray, take a walk with God"),
              ("Scripture I will keep close", "A verse or a passage")]
    grid = "".join(f'<div><label>{e(a)}</label><p class="q" style="margin:0">{e(b)}</p>{lines(1)}</div>' for a, b in fields)
    body = "".join([
        f"""<div class="two" style="margin:3pt 0 4pt">
<div class="box"><h3>Start small</h3><p>If you have never fasted, skip one meal and spend that time with God. Drink water. Longer fasts can come later.</p></div>
<div class="box"><h3>A word on health</h3><p>If you are pregnant or nursing, have diabetes, take medicine with food, or have a history of disordered eating, talk with your doctor before you fast from food.</p></div>
</div>""",
        section("Know why you are fasting", "Matthew 9:15",
                "The days will come when the bridegroom is taken away from them, and then they will fast.",
                "Fasting is not a diet, and it does not earn God's favor. It is a way of saying that we want him more than food while we wait for Christ to return.",
                "What are you seeking from God, or bringing to him, in this fast?", 2),
        f'<div class="sec"><h2>Plan it<span class="ref">Before you begin</span></h2><div class="fields">{grid}</div></div>',
        section("When hunger comes, pray", "Matthew 4:4",
                "Man shall not live by bread alone, but by every word that comes from the mouth of God.",
                "Let every hunger pang remind you to turn to God.",
                "Write a short prayer you can pray each time you feel hungry.", 2),
        section("Keep it between you and the Father", "Matthew 6:18",
                "",
                "You do not have to hide it from the people you eat with, but you do not need to announce it either.",
                "", 0),
        section("Afterward", "Psalm 63:1",
                "O God, you are my God; earnestly I seek you; my soul thirsts for you.",
                "",
                "What did you notice about your own heart? How did God meet you? Would you fast again?", 2),
    ])
    return sheet("A Simple First Fast", "Planning a fast with Matthew 6. A guided page by Matthew Schaefer",
                 "Fasting", "/articles/jesus-assumes-you-will-fast.html",
                 "But when you fast, anoint your head and wash your face, that your fasting may not be seen by others but by your Father who is in secret. And your Father who sees in secret will reward you.", "Matthew 6:17-18",
                 "Jesus said \u201cwhen you fast,\u201d not \u201cif.\u201d Fasting means going without food for a time and giving that time and that hunger to God in prayer. Use this page to plan one fast, then come back to it when the fast is over.",
                 body,
                 "I am the bread of life; whoever comes to me shall not hunger.", "John 6:35",
                 pre="Go further with the primer The Overlooked Spiritual Discipline: Fasting. wordandhope.com/fasting-book")


SHEETS = {
    "psalm-51-confession": confession,
    "praying-the-psalms-for-a-week": psalms_week,
    "psalm-73-my-portion": portion,
    "philippians-3-gain-and-loss": gain_loss,
    "a-simple-first-fast": fasting,
}

PRINT_JS = r"""
const {chromium}=require('playwright');
(async()=>{const [src,out]=process.argv.slice(2);
const b=await chromium.launch();const p=await b.newPage();
await p.goto('file://'+src,{waitUntil:'networkidle'});await p.evaluate(()=>document.fonts.ready);
const h=await p.evaluate(()=>document.querySelector('.sheet').scrollHeight);
if(h>1057){console.error('OVERFLOW '+h);}
await p.pdf({path:out,format:'Letter',printBackground:true,preferCSSPageSize:true});await b.close();})();
"""


def build(slug):
    tmp = tempfile.mkdtemp()
    src = os.path.join(tmp, slug + ".html")
    with open(src, "w") as f:
        f.write(SHEETS[slug]())
    js = os.path.join(tmp, "print.js")
    with open(js, "w") as f:
        f.write(PRINT_JS)
    pdf = os.path.join(ROOT, "assets", slug + ".pdf")
    subprocess.run(["node", js, src, pdf], check=True)
    pages = subprocess.run(["pdfinfo", pdf], capture_output=True, text=True).stdout
    print(slug, [l for l in pages.splitlines() if l.startswith("Pages")])
    base = os.path.join(ROOT, "assets", slug + "-preview")
    subprocess.run(["pdftoppm", "-jpeg", "-jpegopt", "quality=82", "-scale-to-x", "600", "-scale-to-y", "-1",
                    "-singlefile", "-f", "1", pdf, base], check=True)


if __name__ == "__main__":
    for s in sys.argv[1:] or SHEETS:
        build(s)
