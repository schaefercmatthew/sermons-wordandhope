"""Build the free five-page sample of The Pastor's Planner 2027.

Usage: python3 scripts/make_planner_sample.py
Writes assets/pastors-planner-2027-sample.pdf and assets/pastors-planner-2027-sample-preview.jpg.
Needs node with playwright (Chromium), pdfinfo and pdftoppm.

Pages: 1 cover, 2 home, 3 week 1 (Jan 3-9), 4 sermon prep for week 1, 5 the full planner.
Every tab is a working link. Tabs for pages that are only in the full planner go to page 5.
"""
import os
import subprocess
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ETSY = "https://www.etsy.com/listing/4581257320/pastors-planner-2027-digital-ministry"
SITE = "https://www.wordandhope.com/pastors-planner-2027/"
FONTS = ("https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700"
         "&family=Merriweather:wght@400;700;900"
         "&family=Source+Serif+4:ital,opsz,wght@0,8..60,400;1,8..60,400;1,8..60,500&display=swap")

W, H = 834, 1112  # iPad portrait points (3:4)

CSS = f"""
@page{{size:{W}px {H}px;margin:0}}
*{{box-sizing:border-box}}
html,body{{margin:0;padding:0}}
body{{font-family:'Source Serif 4',Georgia,serif;color:#2b1a14;-webkit-print-color-adjust:exact;print-color-adjust:exact}}
a{{color:inherit;text-decoration:none}}
.page{{width:{W}px;height:{H}px;position:relative;overflow:hidden;background:#f3ead8;page-break-after:always;padding:26px}}
.page:last-child{{page-break-after:auto}}
.frame{{position:absolute;inset:14px;border:1px solid #c9b17e;pointer-events:none}}
.inner{{position:relative;height:100%;display:flex;flex-direction:column}}
/* tabs */
.tabs{{display:grid;grid-template-columns:repeat(5,1fr);gap:8px}}
.tab{{display:flex;flex-direction:column;align-items:center;justify-content:center;height:42px;border-radius:4px;color:#f3ead8;font-family:'Merriweather',serif;font-weight:700;font-size:13px;line-height:1.1}}
.tab small{{font-family:'Inter',sans-serif;font-weight:500;font-size:7.5px;letter-spacing:.12em;opacity:.75;margin-top:3px}}
.home{{background:#3a2118}} .q1{{background:#5f6f58}} .q2{{background:#8c7d47}} .q3{{background:#7f4c3c}} .q4{{background:#4a6068}}
.months{{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin-top:8px}}
.mo{{height:30px;display:flex;align-items:center;justify-content:center;border-radius:4px;background:#e6dabd;border:1px solid #b9a273;font-family:'Merriweather',serif;font-weight:700;font-size:11px;letter-spacing:.06em;color:#3a2118}}
.mo.on{{background:#5e262b;border-color:#5e262b;color:#f3ead8}}
.lbl{{font-family:'Inter',sans-serif;font-weight:600;font-size:8.5px;letter-spacing:.12em;text-transform:uppercase;color:#5e262b}}
.box{{background:#e6dabd;border:1.5px solid #4a2a20;border-radius:6px;padding:10px 12px}}
.soft{{background:#e6dabd;border:1px solid #b9a273;border-radius:5px;padding:9px 12px}}
.rule{{border-bottom:1px solid #b9a273;margin-top:5px}}
.foot{{margin-top:auto;padding-top:8px;display:flex;justify-content:space-between;font-family:'Inter',sans-serif;font-size:8px;letter-spacing:.12em;text-transform:uppercase;color:#7a6650}}
.quote{{display:flex;justify-content:space-between;gap:16px;align-items:baseline;font-style:italic;font-size:12.5px;line-height:1.4;padding:8px 2px 9px;border-bottom:1px dashed #9a8466}}
.quote span:last-child{{font-style:normal;font-family:'Inter',sans-serif;font-size:8.5px;letter-spacing:.1em;white-space:nowrap;color:#5e262b}}
h1{{font-family:'Merriweather',serif;font-weight:900;font-size:24px;letter-spacing:.01em;margin:0;text-transform:uppercase}}
.navlink{{font-family:'Inter',sans-serif;font-weight:600;font-size:9.5px;letter-spacing:.12em;text-transform:uppercase;color:#5e262b;border:1px solid #5e262b;border-radius:4px;padding:6px 10px;white-space:nowrap}}
/* cover */
.cover{{background:#3d2219;padding:0}}
.cover .frame{{border-color:#a88a55}}
.cover .card{{position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);width:470px;border:1px solid #6e3a2c;padding:44px 40px 40px;text-align:center;color:#c9aa6e}}
.cover .eyebrow{{font-family:'Inter',sans-serif;font-weight:600;font-size:10px;letter-spacing:.22em;text-transform:uppercase}}
.cover .orn{{display:flex;align-items:center;gap:12px;margin:16px 0 22px;color:#c9aa6e;font-size:13px}}
.cover .orn:before,.cover .orn:after{{content:"";flex:1;border-top:1px solid #a88a55}}
.cover .t{{font-family:'Merriweather',serif;font-weight:900;font-size:40px;line-height:1.15;color:#c9aa6e;margin:0}}
.cover .yr{{font-family:'Merriweather',serif;font-size:20px;letter-spacing:.2em;margin:16px 0 26px}}
.cover .v{{font-style:italic;font-size:14px;line-height:1.5;color:#d8c49b}}
.cover .badge{{display:inline-block;margin-top:30px;border:1px solid #c9aa6e;padding:7px 14px;font-family:'Inter',sans-serif;font-weight:600;font-size:10px;letter-spacing:.2em;text-transform:uppercase}}
.cover .open{{position:absolute;left:0;right:0;bottom:58px;text-align:center}}
.cover .open a{{display:inline-block;background:#c9aa6e;color:#3d2219;font-family:'Inter',sans-serif;font-weight:700;font-size:11px;letter-spacing:.16em;text-transform:uppercase;padding:12px 22px;border-radius:4px}}
/* home */
.hgrid{{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-top:14px}}
.hbtn{{display:block;border-radius:6px;padding:14px 16px;border:1.5px solid #4a2a20;background:#e6dabd}}
.hbtn b{{display:block;font-family:'Merriweather',serif;font-size:15px;margin-bottom:3px}}
.hbtn span{{font-size:12px;color:#5a4636;font-style:italic}}
.hbtn.live{{background:#5e262b;border-color:#5e262b;color:#f3ead8}}
.hbtn.live span{{color:#e6d3b5}}
.hbtn.locked{{border-style:dashed;border-color:#9a8466;background:transparent}}
.hbtn.locked b{{color:#6b5644}}
.tag{{font-family:'Inter',sans-serif;font-weight:600;font-size:8px;letter-spacing:.12em;text-transform:uppercase;color:#a88a55;float:right;margin-top:3px}}
.hbtn.live .tag{{color:#e6c98a}}
/* week */
.dates{{background:#3a2118;color:#f3ead8;border-radius:5px;padding:11px 16px;display:flex;justify-content:space-between;align-items:center;margin-top:8px}}
.dates h1{{font-size:20px;text-transform:none}}
.dates a{{font-family:'Inter',sans-serif;font-weight:600;font-size:9px;letter-spacing:.12em;text-transform:uppercase;color:#e6c98a;border:1px solid #a88a55;border-radius:4px;padding:6px 10px}}
.days{{display:flex;flex-direction:column;gap:7px;flex:1;margin-top:8px}}
.day{{flex:1;display:flex;border:1.5px solid #4a2a20;border-radius:6px;overflow:hidden;background:#e6dabd}}
.day .d{{width:64px;background:#3a2118;color:#f3ead8;padding:9px 10px;font-family:'Merriweather',serif;font-weight:700;font-size:13px}}
.day .d small{{display:block;font-family:'Inter',sans-serif;font-weight:400;font-size:9px;color:#c9aa6e;margin-top:3px}}
.day.sun .d{{background:#5e262b}}
.day.sun{{border-color:#5e262b}}
/* prep */
.three{{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin-top:10px}}
.three .box{{height:62px}}
.main{{margin-top:10px;height:108px;background:#efe4cc}}
.hint{{font-style:italic;font-size:11px;color:#6b5644;margin-top:3px}}
.pgrid{{flex:1;display:grid;grid-template-columns:1fr 1fr;grid-template-rows:1fr 1fr;gap:10px;margin-top:10px}}
.pgrid .app{{grid-column:2;grid-row:1 / span 2}}
/* full planner */
.full h1{{font-size:26px;margin-top:22px}}
.full p{{font-size:15px;line-height:1.55;margin:10px 0}}
.full ul{{list-style:none;padding:0;margin:14px 0 0}}
.full li{{font-size:14.5px;line-height:1.45;padding:9px 0 9px 22px;border-bottom:1px solid #cdb98f;position:relative}}
.full li:before{{content:"";position:absolute;left:4px;top:18px;width:10px;height:1px;background:#5e262b}}
.full li b{{font-family:'Merriweather',serif;font-size:13.5px}}
.buy{{display:block;text-align:center;background:#3a2118;color:#f3ead8;border-radius:6px;padding:16px;margin-top:22px;font-family:'Inter',sans-serif;font-weight:700;font-size:13px;letter-spacing:.14em;text-transform:uppercase}}
.buy small{{display:block;font-weight:400;letter-spacing:.04em;text-transform:none;font-size:11.5px;color:#d8c49b;margin-top:5px}}
.sub2{{text-align:center;font-family:'Inter',sans-serif;font-size:11px;color:#5a4636;margin-top:12px}}
.sub2 a{{text-decoration:underline}}
"""

LOCKED = "#full"


def tabs(month=None):
    q = [("q1", "Q1", "JAN&ndash;MAR"), ("q2", "Q2", "APR&ndash;JUN"), ("q3", "Q3", "JUL&ndash;SEP"), ("q4", "Q4", "OCT&ndash;DEC")]
    out = '<div class="tabs"><a class="tab home" href="#home">&#8962; HOME</a>'
    out += "".join(f'<a class="tab {c}" href="{LOCKED}">{t}<small>{s}</small></a>' for c, t, s in q)
    out += "</div>"
    if month:
        out += ('<div class="months"><a class="mo on" href="#week1">JAN</a>'
                f'<a class="mo" href="{LOCKED}">FEB</a><a class="mo" href="{LOCKED}">MAR</a></div>')
    return out


def foot(right):
    return f'<div class="foot"><span>The Pastor&rsquo;s Planner &middot; 2027 &middot; Free sample</span><span>{right}</span></div>'


def cover():
    return f'''<section class="page cover" id="cover"><div class="frame"></div>
<div class="card">
  <div class="eyebrow">A Pastoral Study Ledger</div>
  <div class="orn">&#10013;</div>
  <p class="t">THE PASTOR&rsquo;S<br>PLANNER</p>
  <div class="yr">2027</div>
  <div class="v">&ldquo;Keep a close watch on yourself and on the teaching. Persist in this, for by so doing you will save both yourself and your hearers.&rdquo;<br>1 Timothy 4:16 (ESV)</div>
  <div class="badge">Free sample &middot; 5 pages</div>
</div>
<div class="open"><a href="#home">Tap to open</a></div>
</section>'''


def home():
    return f'''<section class="page" id="home"><div class="frame"></div><div class="inner">
{tabs()}
<div style="margin-top:22px;display:flex;justify-content:space-between;align-items:flex-end">
  <div><div class="lbl">Home &middot; Sample edition</div><h1 style="margin-top:6px">Welcome</h1></div>
  <a class="navlink" href="#cover">Cover</a>
</div>
<div class="quote"><span>&ldquo;Keep a close watch on yourself and on the teaching.&rdquo;</span><span>1 TIMOTHY 4:16 (ESV)</span></div>
<p style="font-size:14px;line-height:1.55;margin:14px 0 0">This sample holds a few real pages from the 2027 planner so you can try it in your own app before you buy. Tap a dark button to open a page. Every tab at the top of a page is a link. The dashed buttons and the tabs for other months and quarters go to a page that describes the full planner.</p>
<div class="lbl" style="margin-top:22px">In this sample</div>
<div class="hgrid">
  <a class="hbtn live" href="#week1"><span class="tag">Open</span><b>Week 1</b><span>January 3&ndash;9, 2027</span></a>
  <a class="hbtn live" href="#prep1"><span class="tag">Open</span><b>Sermon Prep</b><span>The page that faces week 1</span></a>
</div>
<div class="lbl" style="margin-top:22px">In the full planner</div>
<div class="hgrid">
  <a class="hbtn locked" href="{LOCKED}"><span class="tag">Full planner</span><b>Annual Dashboard</b><span>Word of the Year and ministry goals</span></a>
  <a class="hbtn locked" href="{LOCKED}"><span class="tag">Full planner</span><b>Year Plan</b><span>Six areas of life to keep watch on</span></a>
  <a class="hbtn locked" href="{LOCKED}"><span class="tag">Full planner</span><b>Week Index</b><span>All 52 weeks on one page</span></a>
  <a class="hbtn locked" href="{LOCKED}"><span class="tag">Full planner</span><b>Monthly Openers</b><span>Twelve, with a preaching plan</span></a>
  <a class="hbtn locked" href="{LOCKED}"><span class="tag">Full planner</span><b>Pastoral Care Log</b><span>Visits and follow-ups</span></a>
  <a class="hbtn locked" href="{LOCKED}"><span class="tag">Full planner</span><b>Standing Prayer List</b><span>For your people and yourself</span></a>
  <a class="hbtn locked" href="{LOCKED}"><span class="tag">Full planner</span><b>Spiritual Health</b><span>Quarterly check-ins</span></a>
  <a class="hbtn locked" href="{LOCKED}"><span class="tag">Full planner</span><b>Calling and Charge</b><span>For the weeks you want to quit</span></a>
</div>
{foot("Home")}
</div></section>'''


def week():
    days = [("SUN", "Jan 3"), ("MON", "4"), ("TUE", "5"), ("WED", "6"), ("THU", "7"), ("FRI", "8"), ("SAT", "9")]
    rows = "".join(f'<div class="day{" sun" if i == 0 else ""}"><div class="d">{d}<small>{n}</small></div></div>'
                   for i, (d, n) in enumerate(days))
    return f'''<section class="page" id="week1"><div class="frame"></div><div class="inner">
{tabs(month=True)}
<div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-top:8px">
  <div class="soft"><span class="lbl">Word of the year &middot;</span></div>
  <div class="soft"><span class="lbl">Month focus &middot;</span></div>
</div>
<div class="dates"><h1>Jan 3&ndash;9, 2027</h1><a href="#prep1">Sermon prep &rarr;</a></div>
<div class="quote"><span>&ldquo;Preach the word; be ready in season and out of season; reprove, rebuke, and exhort, with complete patience and teaching.&rdquo;</span><span>2 TIMOTHY 4:2 (ESV)</span></div>
<div class="soft" style="margin-top:8px;height:58px"><span class="lbl">Top 3 this week</span></div>
<div class="days">{rows}</div>
{foot("Week 1 &middot; Jan 3&ndash;9 &middot; This week")}
</div></section>'''


def prep():
    return f'''<section class="page" id="prep1"><div class="frame"></div><div class="inner">
{tabs(month=True)}
<div style="margin-top:14px;display:flex;justify-content:space-between;align-items:flex-end">
  <div><div class="lbl" style="color:#5a4636">Sermon preparation &middot; Christ-centered</div><h1 style="margin-top:6px">Sermon Prep</h1></div>
  <a class="navlink" href="#week1">&larr; Back to week 1</a>
</div>
<div class="quote"><span>&ldquo;There is nothing more notable or glorious in the church than the ministry of the gospel.&rdquo;</span><span>JOHN CALVIN</span></div>
<div class="three">
  <div class="box"><div class="lbl">Text</div><div class="rule"></div></div>
  <div class="box"><div class="lbl">Series</div><div class="rule"></div></div>
  <div class="box"><div class="lbl">Pastor</div><div class="rule"></div></div>
</div>
<div class="box main"><div class="lbl">Main point</div><div class="hint">What I want the listener to walk away with</div></div>
<div class="pgrid">
  <div class="box"><div class="lbl">Outline</div><div class="rule"></div></div>
  <div class="box app"><div class="lbl">Application</div><div class="rule"></div></div>
  <div class="box"><div class="lbl">Illustrations</div><div class="rule"></div></div>
</div>
{foot("Week 1 &middot; Jan 3&ndash;9 &middot; Sermon prep")}
</div></section>'''


def full():
    return f'''<section class="page full" id="full"><div class="frame"></div><div class="inner">
{tabs()}
<div class="lbl" style="margin-top:26px">The full planner</div>
<h1>That page is in the full planner</h1>
<p>Thank you for trying the sample. The full Pastor&rsquo;s Planner 2027 is one PDF of 154 pages, dated for 2027, and linked the same way these pages are. From Home you can reach any month in one tap and any week in two.</p>
<ul>
  <li><b>52 weekly spreads,</b> each with a verse, a Top 3, and a facing Sermon Prep page</li>
  <li><b>12 monthly openers</b> to reflect, set intentions, and track your preaching plan</li>
  <li><b>An annual dashboard and year plan</b> for Word, Prayer, Flock, Family, Body, and Finances</li>
  <li><b>A Week Index</b> with all 52 weeks on one page</li>
  <li><b>A Pastoral Care Log</b> and a <b>Standing Prayer List</b></li>
  <li><b>Quarterly spiritual health check-ins</b></li>
  <li><b>A Declaration of Calling and a Charge to Myself</b></li>
</ul>
<a class="buy" href="{ETSY}">Get the 2027 planner on Etsy<small>Instant digital download &middot; GoodNotes, Notability, and PDF apps</small></a>
<div class="sub2">More about the planner at <a href="{SITE}">wordandhope.com/pastors-planner-2027</a><br>Questions? Write to <a href="mailto:matthew@wordandhope.com">matthew@wordandhope.com</a></div>
<div style="display:flex;justify-content:center;gap:10px;margin-top:22px">
  <a class="navlink" href="#home">&#8962; Back to Home</a><a class="navlink" href="#week1">Week 1</a><a class="navlink" href="#prep1">Sermon prep</a>
</div>
{foot("The full planner")}
</div></section>'''


def document():
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8">
<title>The Pastor's Planner 2027: Free Sample</title>
<link href="{FONTS}" rel="stylesheet"><style>{CSS}</style></head>
<body>{cover()}{home()}{week()}{prep()}{full()}</body></html>'''


PRINT_JS = r"""
const {chromium}=require('playwright');
(async()=>{const [src,out,w,h]=process.argv.slice(2);
const b=await chromium.launch();const p=await b.newPage();
await p.goto('file://'+src,{waitUntil:'networkidle'});await p.evaluate(()=>document.fonts.ready);
const bad=await p.evaluate(()=>[...document.querySelectorAll('.inner')].filter(e=>e.scrollHeight>e.clientHeight+1).map(e=>e.parentElement.id));
if(bad.length){console.error('OVERFLOW '+bad.join(','));process.exitCode=1;}
await p.pdf({path:out,width:w+'px',height:h+'px',printBackground:true,preferCSSPageSize:true});await b.close();})();
"""


def explicit_links(pdf):
    """Chromium writes internal links as named destinations. Some note apps only follow
    explicit page links, so point each one straight at its page."""
    from pypdf import PdfReader, PdfWriter
    from pypdf.generic import ArrayObject, NameObject
    w = PdfWriter(clone_from=PdfReader(pdf))
    pages = {}
    for name, dest in w._get_named_destinations().items():
        pages[name] = dest.page
    n = 0
    for page in w.pages:
        for a in page.get("/Annots") or []:
            a = a.get_object()
            dest = a.get("/Dest")
            if dest is not None and not isinstance(dest, ArrayObject):
                a[NameObject("/Dest")] = ArrayObject([pages[str(dest)], NameObject("/Fit")])
                n += 1
    w.write(pdf)
    print("internal links:", n)


def build():
    tmp = tempfile.mkdtemp()
    src = os.path.join(tmp, "sample.html")
    with open(src, "w") as f:
        f.write(document())
    js = os.path.join(tmp, "print.js")
    with open(js, "w") as f:
        f.write(PRINT_JS)
    pdf = os.path.join(ROOT, "assets", "pastors-planner-2027-sample.pdf")
    subprocess.run(["node", js, src, pdf, str(W), str(H)], check=True)
    explicit_links(pdf)
    info = subprocess.run(["pdfinfo", pdf], capture_output=True, text=True).stdout
    print([l for l in info.splitlines() if l.startswith(("Pages", "Page size"))])
    base = os.path.join(ROOT, "assets", "pastors-planner-2027-sample-preview")
    subprocess.run(["pdftoppm", "-jpeg", "-jpegopt", "quality=82", "-scale-to-x", "600", "-scale-to-y", "-1",
                    "-singlefile", "-f", "3", pdf, base], check=True)


if __name__ == "__main__":
    build()
