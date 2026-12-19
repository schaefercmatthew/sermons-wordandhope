"""Parse Matthew's plain-English translation of the Confessions (a Google Docs Markdown export,
kept in scripts/data/confessions_translation.md) into books and chapters, and render chapter HTML.

Format of the source:
  # **Confessions, Book N**     book heading
  # **N.C**                     chapter heading
  paragraphs, with Scripture markers as bare digits after a word or mark ("measure.1")
  *References:* 1\\. Psalm 145:3. \\| 2\\. James 4:6.   one line at the end of a chapter
To update the text: export the Doc as Markdown again, replace the data file, rebuild."""
import re, html

SRC = "scripts/data/confessions_translation.md"
CH_RE = re.compile(r'^# \*\*(\d+)\.(\d+)\*\*\s*$', re.M)
REF_RE = re.compile(r'^\*References:\*(.*)$', re.M)


def load(path=SRC):
    t = open(path, encoding="utf-8").read()
    parts = CH_RE.split(t)
    books = {}
    for i in range(1, len(parts), 3):
        b, c, body = int(parts[i]), int(parts[i + 1]), parts[i + 2]
        body = re.sub(r'^# \*\*Confessions, Book \d+\*\*\s*$', '', body, flags=re.M)
        books.setdefault(b, []).append((c, body.strip()))
    return books


def unescape_md(s):
    return re.sub(r'\\([!.|*\-()\[\]#_+`>~])', r'\1', s)


def inline(s):
    """Escape HTML, then turn **bold** and *italic* into tags."""
    s = re.sub(r'^\\\* ', '\u2022 ', s)  # a bullet line
    s = s.replace('\\*', '\x01')  # a literal asterisk, not italics
    s = html.escape(unescape_md(s), quote=False)
    s = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', s)
    s = re.sub(r'\*(.+?)\*', r'<em>\1</em>', s)
    return s.replace('\x01', '*')


def chapter_html(b, c, body):
    """Return (paragraphs_html, refs_html). Raises if a Scripture marker cannot be found."""
    m = REF_RE.search(body)
    refs, text = [], body
    if m:
        text = body[:m.start()]
        refs = [r.strip() for r in m.group(1).split('\\|') if r.strip()]
    fid = f"{b}-{c}"
    out, pos = [], 0
    marks = []
    for k, r in enumerate(refs, 1):
        mm = re.match(r'(\d+)\\\.\s*(.*)$', r)
        if not mm or int(mm.group(1)) != k:
            raise ValueError(f"{b}.{c}: bad reference {r!r}")
        hit = re.compile(r'(?<=[^\d\s\\#(\[])%d(?!\d|:|\\\.)' % k).search(text, pos)
        if not hit:
            raise ValueError(f"{b}.{c}: marker {k} not found")
        marks.append((hit.start(), hit.end(), k))
        pos = hit.end()
    # Swap markers for placeholders (from the end so offsets hold), then render.
    for s0, e0, k in reversed(marks):
        text = text[:s0] + f"\x00{k}\x00" + text[e0:]
    paras = [p for p in re.split(r'\n\s*\n', text.strip()) if p.strip()]
    for p in paras:
        lines = [inline(x.rstrip()) for x in p.split("\n")]
        h = "<br>".join(l for l in lines if l.strip())
        h = re.sub(r'\x00(\d+)\x00', lambda m: f'<sup><a href="#r{fid}-{m.group(1)}" id="m{fid}-{m.group(1)}" aria-label="Reference {m.group(1)}">{m.group(1)}</a></sup>', h)
        out.append(f"<p>{h}</p>")
    rl = ""
    if refs:
        items = "".join(
            f'<li id="r{fid}-{k}">{inline(re.match(r"\d+\\\.\s*(.*)$", r).group(1))} <a href="#m{fid}-{k}" aria-label="Back to the text">&#8617;</a></li>'
            for k, r in enumerate(refs, 1))
        rl = f'<div class="refs"><p class="n">Scripture references</p><ol>{items}</ol></div>'
    return "\n".join(out), rl
