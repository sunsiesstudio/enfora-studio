#!/usr/bin/env python3
"""Build The Living Report of Hospitality (enforastudio.com/livingreport/).

Run from anywhere:
    python3 tools/build_livingbook.py          build the report and seal newly published revisions
    python3 tools/build_livingbook.py --check  verify only (used in pull requests): fails if a published
                                               revision was edited or deleted; writes nothing

Content lives in content/livingbook/ (see docs/living-book.md):
    book.json                         title, birth date, permanent table of contents
    sources.json                      source registry
    revisions/<chapter>/<date>.json   one file per revision; only status "published" is rendered
    evidence/*.json                   research log (not rendered)
    ledger.json                       sha256 of every published revision; published files are immutable
"""
import datetime, glob, hashlib, html, json, os, re, shutil, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try:
    from seo import SITE_URL
except Exception:
    SITE_URL = "https://enforastudio.com/"

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "content", "livingbook")
OUTNAME = "livingreport"
OUT = os.path.join(ROOT, OUTNAME)
BASE = "/" + OUTNAME + "/"
ROMAN = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII"]
KIND = {
    "fact": "Fact", "fact-pending": "Fact · sources pending", "interpretation": "Interpretation",
    "hypothesis": "Hypothesis", "prediction": "Prediction", "observation": "Observation",
}
CHART_COLORS = {"wine": "#681E30", "blue": "#2F5468", "olive": "#5C6233", "terra": "#9E4829"}

e = lambda s: html.escape(str(s or ""), quote=True)


# ───────────────────────── data ─────────────────────────

def load():
    book = json.load(open(os.path.join(SRC, "book.json"), encoding="utf-8"))
    sources = {s["id"]: s for s in json.load(open(os.path.join(SRC, "sources.json"), encoding="utf-8"))["sources"]}
    revs = {}
    for c in book["chapters"]:
        items = []
        for p in sorted(glob.glob(os.path.join(SRC, "revisions", c["slug"], "*.json"))):
            r = json.load(open(p, encoding="utf-8"))
            r["_path"] = os.path.relpath(p, ROOT).replace(os.sep, "/")
            if r.get("chapter") != c["slug"]:
                sys.exit(f"living report: {r['_path']} says chapter {r.get('chapter')!r}")
            if r.get("status") == "published":
                items.append(r)
        # a second revision on the same day is <date>-2.json: it comes after <date>.json
        items.sort(key=lambda r: (r["date"], len(r["_path"]), r["_path"]))
        for i, r in enumerate(items):
            r["_n"] = i + 1
            r["_prev"] = items[i - 1] if i else None
        revs[c["slug"]] = items
    return book, sources, revs


def ledger(revs, check):
    """Published revisions are immutable: once sealed, their bytes may never change or disappear."""
    path = os.path.join(SRC, "ledger.json")
    led = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else {}
    errors, added = [], []
    current = {}
    for items in revs.values():
        for r in items:
            current[r["_path"]] = hashlib.sha256(open(os.path.join(ROOT, r["_path"]), "rb").read()).hexdigest()
    for p, h in led.items():
        if p not in current:
            errors.append(f"{p} was published and has been removed or unpublished")
        elif current[p] != h:
            errors.append(f"{p} was published and has been edited (published revisions are immutable: add a new revision instead)")
    for p, h in current.items():
        if p not in led:
            added.append(p)
            led[p] = h
    if errors:
        sys.exit("living report: history check failed\n  " + "\n  ".join(errors))
    if added and not check:
        json.dump(dict(sorted(led.items())), open(path, "w", encoding="utf-8"), indent=2)
        open(path, "a").write("\n")
    return added


def at(items, day):
    """Revision of a chapter in force on a given day."""
    found = None
    for r in items:
        if r["date"] <= day:
            found = r
    return found


def fmt(d, short=False):
    d = datetime.date.fromisoformat(d)
    return d.strftime("%-d %b %Y") if short else d.strftime("%-d %B %Y")


# ───────────────────────── blocks ─────────────────────────

def img(src, small, w, h, alt, sizes, eager=False):
    src, small = src.lstrip("/"), (small or "").lstrip("/") or None
    s = "/" + src
    ss = f' srcset="/{small} 800w, {s} {w}w"' if small else ""
    load = 'fetchpriority="high"' if eager else 'loading="lazy" decoding="async"'
    return f'<img src="{s}"{ss} sizes="{sizes}" width="{w}" height="{h}" alt="{e(alt)}" {load}>'


def kind(k):
    return f'<span class="kind k-{e(k)}">{e(KIND.get(k, k))}</span>' if k else ""


def chart(b):
    W, H, L, R, T, B = 640, 300, 40, 16, 20, 34
    xs = [p[0] for s in b["series"] for p in s["points"]]
    ys = [p[1] for s in b["series"] for p in s["points"]]
    x0, x1, y1 = min(xs), max(xs), max(ys) * 1.15 or 1
    X = lambda x: L + (x - x0) / ((x1 - x0) or 1) * (W - L - R)
    Y = lambda y: H - B - y / y1 * (H - T - B)
    grid = "".join(
        f'<line x1="{L}" x2="{W-R}" y1="{Y(v):.1f}" y2="{Y(v):.1f}"/><text x="{L-8}" y="{Y(v)+4:.1f}" text-anchor="end">{v:g}</text>'
        for v in [y1 / 1.15 * f for f in (0, .5, 1)])
    years = "".join(f'<text x="{X(x):.1f}" y="{H-10}" text-anchor="middle">{x}</text>' for x in sorted(set(xs)))
    lines, legend = "", ""
    for s in b["series"]:
        c = CHART_COLORS.get(s.get("color"), s.get("color", "#681E30"))
        pts = " ".join(f"{X(x):.1f},{Y(y):.1f}" for x, y in s["points"])
        lx, ly = s["points"][-1]
        lines += f'<polyline points="{pts}" fill="none" stroke="{c}" stroke-width="2"/>'
        lines += "".join(f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="2.5" fill="{c}"/>' for x, y in s["points"])
        legend += f'<li><span style="background:{c}"></span>{e(s["name"])}</li>'
    rows = "".join(
        f'<tr><th scope="row">{e(s["name"])}</th>' + "".join(f"<td>{y:g}</td>" for _, y in s["points"]) + "</tr>"
        for s in b["series"])
    head = "".join(f'<th scope="col">{x}</th>' for x, _ in b["series"][0]["points"])
    tag = '<p class="demo-tag">Demonstration figure · not data</p>' if b.get("demo") else ""
    return (f'<figure class="blk chart wide">{tag}<figcaption><span class="cap-t">{e(b["title"])}</span>'
            f'<span class="cap-s">{e(b.get("subtitle"))}</span></figcaption>'
            f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="{e(b["title"])}. Line chart; values in the table below.">'
            f'<g class="grid">{grid}</g><g class="axis">{years}</g>{lines}</svg>'
            f'<ul class="legend">{legend}</ul>'
            f'<details class="data"><summary>Show the figures</summary><table><thead><tr><th></th>{head}</tr></thead><tbody>{rows}</tbody></table></details></figure>')


def block(b, sources, ch):
    t = b["type"]
    if t == "text":
        aside = ""
        if b.get("margin"):
            m = b["margin"]
            aside = f'<aside class="side"><span class="side-l">{e(m.get("label", "Note"))}</span>{m["text"]}</aside>'
        cls = " dropcap" if b.get("dropcap") else ""
        prose = re.sub(r"<p>(Sources?: )", r'<p class="src-line">\1', b["html"])
        return f'<div class="blk text{cls}"><div class="main prose">{prose}</div>{aside}</div>'
    if t == "heading":
        return f'<h2 class="blk sec" id="{e(b["id"])}"><span class="num">{e(b.get("numeral"))}</span><span>{e(b["title"])}</span></h2>'
    if t == "figure":
        size = b.get("size", "full")
        sizes = "100vw" if size == "full" else "(max-width: 900px) 100vw, 640px"
        return (f'<figure class="blk fig {e(size)}">{img(b["src"], b.get("src_small"), b["width"], b["height"], b["alt"], sizes)}'
                '</figure>')
    if t == "quote":
        return (f'<figure class="blk quote"><blockquote><p>{e(b["text"])}</p></blockquote>'
                f'<figcaption>{e(b.get("cite"))} {kind(b.get("kind"))}</figcaption></figure>')
    if t == "previously":
        return (f'<section class="blk previously" aria-labelledby="pv-{e(ch)}"><div class="main">'
                f'<h3 id="pv-{e(ch)}" class="lbl-i">Previously, we believed…</h3>'
                f'<p class="pv-was"><span class="pv-d">Until {fmt(b["since"])}</span><span class="pv-x">{e(b["before"])}</span></p>'
                f'<p class="pv-now"><span class="pv-d">Now</span>{e(b["now"])}</p>'
                f'<p class="pv-why">{e(b.get("why"))}</p></div></section>')
    if t == "compare":
        head = "".join(f'<th scope="col">{e(c)}</th>' for c in b["columns"])
        rows = "".join("<tr>" + f'<th scope="row">{e(r[0])}</th>' + "".join(f"<td>{e(x)}</td>" for x in r[1:]) + "</tr>" for r in b["rows"])
        return (f'<figure class="blk compare wide"><div class="tbl" tabindex="0" role="region" aria-label="{e(b.get("caption"))}">'
                f'<table><thead><tr>{head}</tr></thead><tbody>{rows}</tbody></table></div>'
                f'<figcaption>{e(b.get("caption"))} {kind(b.get("kind"))}</figcaption></figure>')
    if t == "stats":
        items = "".join(f'<li><span class="st-v">{e(i["value"])}</span><span class="st-l">{e(i["label"])}</span>'
                        f'<span class="st-n">{e(i.get("note"))}</span></li>' for i in b["items"])
        tag = '<p class="demo-tag">Figures pending · no data yet</p>' if b.get("demo") else ""
        return f'<section class="blk stats wide" aria-label="{e(b.get("title"))}"><h3 class="lbl">{e(b.get("title"))}</h3>{tag}<ul>{items}</ul></section>'
    if t == "chart":
        return chart(b)
    if t == "case":
        facts = "".join(f"<dt>{e(k)}</dt><dd>{e(v)}</dd>" for k, v in b.get("facts", []))
        tag = '<p class="demo-tag">Concept study · not a real hotel</p>' if b.get("demo") else ""
        return (f'<section class="blk case wide" aria-label="Case study: {e(b["name"])}">'
                f'<figure>{img(b["src"], b.get("src_small"), b["width"], b["height"], b["alt"], "(max-width: 900px) 100vw, 380px")}</figure>'
                f'<div class="case-t"><span class="lbl">Case study</span>{tag}<h3>{e(b["name"])}</h3><p class="case-p">{e(b.get("place"))}</p>'
                f'<div class="prose">{b["html"]}</div><dl>{facts}</dl></div></section>')
    if t == "signals":
        li = "".join(f'<li><span class="sg-n">{i+1:02d}</span><span class="sg-t">{e(s["text"])}'
                     + (f'<span class="sg-s">' + (f'<a href="{e(sources[s["source"]]["url"])}" rel="noopener">{e(sources[s["source"]]["publisher"])}</a>' if sources[s["source"]].get("url") else e(sources[s["source"]]["publisher"]))
                        + (f' · {fmt(sources[s["source"]]["published"], True)}' if sources[s["source"]].get("published") and re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(sources[s["source"]]["published"])) else "") + "</span>" if s.get("source") in sources else "")
                     + "</span></li>" for i, s in enumerate(b["items"]))
        tag = '<p class="demo-tag">Example signals · not yet verified</p>' if b.get("demo") else ""
        return f'<section class="blk signals wide" aria-labelledby="sg-{e(ch)}"><h3 class="lbl" id="sg-{e(ch)}">Signals from the world</h3>{tag}<ol>{li}</ol></section>'
    if t in ("know", "observing", "questions"):
        title = {"know": "What we know", "observing": "What we are observing", "questions": "Open questions"}[t]
        if t == "questions":
            li = "".join(f"<li>{e(q)}</li>" for q in b["items"])
        else:
            li = "".join(f'<li>{kind(i.get("kind"))}<span>{e(i["text"])}</span>'
                         + (f'<span class="it-n">{e(i["note"])}</span>' if i.get("note") else "") + "</li>" for i in b["items"])
        return f'<section class="blk ledger l-{t} wide" aria-labelledby="{t}-{e(ch)}"><h3 class="lbl-i" id="{t}-{e(ch)}">{title}</h3><ul>{li}</ul></section>'
    if t == "sources":
        li = ""
        for sid in b.get("ids", []):
            s = sources.get(sid)
            if not s:
                continue
            link = f'<a href="{e(s["url"])}" rel="noopener">{e(s["title"])}</a>' if s.get("url") else e(s["title"])
            status = {"verified": f'Consulted {fmt(s["accessed"])}' if s.get("accessed") else "Verified",
                      "cited": f'Consulted {fmt(s["accessed"])}' if s.get("accessed") else "Consulted",
                      "to-consult": "To consult · not yet cited"}.get(s.get("status"), s.get("status"))
            li += f'<li><span class="src-p">{e(s["publisher"])}</span> {link}<span class="src-s">{e(status)}</span></li>'
        return f'<section class="blk sources wide" aria-labelledby="src-{e(ch)}"><h3 class="lbl" id="src-{e(ch)}">Sources &amp; references</h3><ol>{li}</ol></section>'
    return ""


def render_blocks(r, sources):
    prev = {b["id"]: b for b in (r["_prev"] or {}).get("blocks", [])} if r.get("_prev") else {}
    changed = {c["block"]: c for c in r.get("changes", [])}
    out = []
    for b in r["blocks"]:
        h = block(b, sources, r["chapter"])
        c = changed.get(b["id"])
        if c:
            was = ""
            old = prev.get(b["id"])
            if old and json.dumps(old, sort_keys=True) != json.dumps(b, sort_keys=True):
                was = f'<div class="was" hidden><span class="was-l">As it read on {fmt(r["_prev"]["date"])}</span>{block(old, sources, r["chapter"]+"-was")}</div>'
            label = {"added": "Added", "revised": "Revised", "removed": "Removed"}.get(c["kind"], c["kind"].title())
            h = (f'<div class="chg chg-{e(c["kind"])}" data-chg><p class="chg-m" hidden><span>{label} on {fmt(r["date"])}</span> {e(c["why"])}</p>{h}{was}</div>')
        out.append((b["type"], h))
    # What we know / observing / open questions / sources close the chapter together
    STATE = ("know", "observing", "questions", "sources")
    body, state = [h for t, h in out if t not in STATE], [(t, h) for t, h in out if t in STATE]
    if state:
        cols = "".join(h for t, h in state if t != "sources")
        src = "".join(h for t, h in state if t == "sources")
        body.append(f'<section class="blk state wide" aria-labelledby="st-{e(r["chapter"])}">'
                    f'<h2 class="state-h" id="st-{e(r["chapter"])}">The state of the question</h2>'
                    f'<div class="state-cols">{cols}</div>{src}</section>')
    out = body
    if r.get("_prev"):
        ids = {b["id"] for b in r["blocks"]}
        for b in r["_prev"]["blocks"]:
            if b["id"] not in ids and b["type"] not in ("heading",):
                out.append(f'<div class="chg chg-removed" data-chg hidden><p class="chg-m"><span>Removed on {fmt(r["date"])}</span></p>'
                           f'<div class="was"><span class="was-l">As it read on {fmt(r["_prev"]["date"])}</span>{block(b, sources, r["chapter"]+"-was")}</div></div>')
    return "".join(out)

def title_at(c, day=None):
    """A chapter's title on a given day. Earlier titles live in book.json as
    "titles": [{"until": "YYYY-MM-DD", "title": "..."}] (oldest first), so past editions keep the title they had."""
    for t in c.get("titles", []):
        if day and day <= t["until"]:
            return t["title"]
    return c["title"]


def formerly(c, day=None):
    """Earlier titles of a chapter, as of a day, for a discreet 'Formerly' line."""
    return [t for t in c.get("titles", []) if not day or t["until"] < day]


def visible(book, revs, day=None):
    """Chapters that existed on a given day (current edition: all that have been written)."""
    out = []
    for c in book["chapters"]:
        r = at(revs[c["slug"]], day) if day else (revs[c["slug"]][-1] if revs[c["slug"]] else None)
        if r:
            out.append((c, r))
    return out


def closed(c, day=None):
    k = c.get("closed")
    return k if k and k.get("date") and (not day or k["date"] <= day) else None


def accent(c):
    """Chapter colour for lines and figures on cream; light chapters fall back to wine."""
    return c["color"] if c["tone"] == "dark" else "#221613"


# ───────────────────────── page chrome ─────────────────────────

def head(book, title, desc, url, image=None, noindex=False):
    img_url = SITE_URL + (image or book["cover"]["src"])
    robots = '<meta name="robots" content="noindex, follow">' if noindex else ""
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{e(url)}">
{robots}
<meta property="og:type" content="book">
<meta property="og:site_name" content="{e(book["title"])}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{e(url)}">
<meta property="og:image" content="{e(img_url)}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#F5E9DA">
<link rel="icon" href="/favicon.ico" sizes="48x48"><link rel="icon" type="image/png" sizes="32x32" href="/img/icon-32.png"><link rel="apple-touch-icon" href="/apple-touch-icon.png"><link rel="manifest" href="/site.webmanifest">
<link rel="preload" href="/endins/fonts/tight.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/fonts/fonts.css">
<link rel="stylesheet" href="{BASE}assets/book.css?v={ver("book.css")}">
<script src="{BASE}assets/book.js?v={ver("book.js")}" defer></script>
</head>"""


def ver(name):
    """Short content hash, so browsers fetch an asset again whenever it changes."""
    return hashlib.sha256(open(os.path.join(OUT, "assets", name), "rb").read()).hexdigest()[:8]


def demo_strip(book):
    return f'<p class="demo-strip">{e(book["demo_note"])}</p>' if book.get("demo") else ""


def topbar(book, base, asof):
    arch = f'<a href="{BASE}archive/"{" aria-current=page" if asof else ""}>Read as it was</a>'
    return (f'<header class="bar"><a class="bar-t" href="{base}">{e(book["title"])}</a>'
            f'<nav aria-label="Book"><a href="{base}#contents">Contents</a>{arch}'
            f'<a class="bar-pub" href="{e(book["publisher_url"])}">{e(book["publisher"])}</a></nav></header>')


def asof_banner(day, slug=None, latest=None):
    cur = BASE + (f"{slug}/" if slug else "")
    return (f'<div class="asof" role="note"><span class="asof-s">Archive</span>'
            f'<p>You are reading the report as it was on <strong>{fmt(day)}</strong>.</p>'
            f'<a href="{cur}">Return to the current edition</a></div>')


def footer(book, base):
    return (f'<footer class="foot"><div class="foot-t"><p class="foot-tag">{e(book["tagline"])}</p>'
            f'<p>Published by <a href="{e(book["publisher_url"])}">{e(book["publisher"])}</a></p></div>'
            f'<p class="foot-word" aria-hidden="true">Living Report</p></footer>')


def page(headhtml, body, data):
    return f'{headhtml}\n<body data-book=\'{e(json.dumps(data))}\'>\n<a class="skip" href="#main">Skip to content</a>\n{body}\n</body>\n</html>\n'


# ───────────────────────── pages ─────────────────────────

def latest_signals(vis, sources, base, limit=6):
    """The newest signals across the report, so the cover shows the research moving."""
    items = []
    for c, r in vis:
        for b in r["blocks"]:
            if b["type"] == "signals" and not b.get("demo"):
                for i, s in enumerate(b["items"]):
                    items.append((r["date"], -i, c, s))
    items.sort(key=lambda x: (x[0], x[1]), reverse=True)
    if not items:
        return ""  # nothing to show yet
    li = ""
    for d, _, c, s in items[:limit]:
        src = sources.get(s.get("source")) or {}
        link = (f'<a href="{e(src["url"])}" rel="noopener">{e(src.get("publisher") or "Source")}</a>' if src.get("url") else e(src.get("publisher", "")))
        li += (f'<li style="--c:{c["color"]}" class="ls-{c["tone"]}"><span class="ls-m"><span class="ls-c">{c["n"]}</span>'
               f'<time datetime="{d}">{fmt(d, True)}</time></span><span class="ls-t">{e(s["text"])}</span>'
               f'<span class="ls-s">{link}{" · " if link else ""}<a href="{base}{c["slug"]}/">{e(c["title"])}</a></span></li>')
    return (f'<section class="latest" aria-labelledby="ls-h"><h2 class="lbl" id="ls-h">Latest signals</h2><ol>{li}</ol></section>')


def cover(book, revs, editions, day=None, sources=None):
    """Cover + contents. day=None is the current edition; otherwise the report as it was on that day."""
    sources = sources or {}
    base = BASE if not day else f"{BASE}as-of/{day}/"
    vis = visible(book, revs, day)
    last = max((r["date"] for _, r in vis), default=book["born"])
    rows = ""
    for c, r in vis:
        im = c["image"]
        k = closed(c, day)
        when = (f'<span class="ix-d">Closed on {fmt(k["date"], True)}</span>' if k else
                f'<span class="ix-d" data-rel="{r["date"]}" data-today="{day or ""}">Revised {fmt(r["date"], True)}</span>')
        href = f'{base}{c["slug"]}/'
        rows += (f'<li class="ix ix-{c["tone"]}" style="--c:{c["color"]}"><a href="{href}">'
                 f'<span class="ix-n">{c["n"]}</span>'
                 f'<span class="ix-i">{img(im.get("src_small") or im["src"], None, 600, 800, "", "170px")}</span>'
                 f'<span class="ix-t"><span class="ix-h">{e(title_at(c, day))}</span><span class="ix-p">{e(c["dek"])}</span></span>'
                 f'{when}<span class="ix-a" aria-hidden="true">→</span></a></li>')
    cv = book["cover"]
    first = f'{base}{vis[0][0]["slug"]}/' if vis else base
    n_ch = len(vis)
    words = ["No", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine", "Ten", "Eleven", "Twelve"]
    n_txt = (words[n_ch] if n_ch < len(words) else str(n_ch)) + (" chapter" if n_ch == 1 else " chapters")
    alive_to = f' data-until="{day}"' if day else ""
    body = f"""{demo_strip(book)}
{asof_banner(day) if day else ""}
<main id="main" class="spread">
 <section class="leaf cover" aria-labelledby="book-title">
  <p class="pub">{e(book["publisher"])}</p>
  <h1 id="book-title"><span class="t-lead">{e(book["title_lead"])}</span><span class="t-main">{e(book["title_main"])}</span></h1>
  <p class="sub">{e(book["subtitle"])}</p>
  <figure class="cover-img">{img(cv["src"], cv.get("src_small"), cv["width"], cv["height"], cv["alt"], "(max-width: 900px) 100vw, 46vw", eager=True)}
   <p class="cover-stamp"><span class="stamp"><span>Last revised</span><time datetime="{last}">{fmt(last, True)}</time></span></p></figure>
  <dl class="vitals">
   <div><dt>Born on</dt><dd><time datetime="{book["born"]}">{fmt(book["born"], True)}</time></dd></div>
   <div><dt>Alive for</dt><dd data-born="{book["born"]}"{alive_to}>{(lambda n: f"{n} day" + ("" if n == 1 else "s"))((datetime.date.fromisoformat(day) if day else datetime.date.today()).toordinal() - datetime.date.fromisoformat(book["born"]).toordinal() + 1)}</dd></div>
  </dl>
 </section>
 <section class="leaf contents" id="contents" aria-labelledby="contents-h">
  <div class="contents-top"><h2 id="contents-h" class="lbl">Contents</h2>
   <p class="contents-n">{n_txt}, revised as the world changes.</p></div>
  <ol class="ix-list">{rows}</ol>
  {latest_signals(vis, sources, base)}
  <div class="contents-foot">
   <a class="arch-link" href="{BASE}archive/"><span class="lbl">Read as it was</span><span>Open the report on any past date, and see what has changed and why.</span></a>
  </div>
 </section>
</main>
{footer(book, base)}"""
    url = SITE_URL.rstrip("/") + base
    title = book["title"] + (f" · as of {fmt(day)}" if day else "")
    return page(head(book, title, book["subtitle"] + " " + book["tagline"], url, noindex=bool(day)), body,
                {"editions": editions, "born": book["born"], "day": day, "chapter": None})


def chapter_page(book, c, r, revs, sources, editions, day=None):
    base = BASE if not day else f"{BASE}as-of/{day}/"
    vis = [x for x, _ in visible(book, revs, day)]
    idx = [x["slug"] for x in vis].index(c["slug"])
    prv = vis[idx - 1] if idx else None
    nxt = vis[idx + 1] if idx + 1 < len(vis) else None
    t_now = title_at(c, day)
    was = formerly(c, day)
    fmr = (f'<p class="formerly">Formerly titled ' + ", then ".join(f'<em>{e(t["title"])}</em>' for t in was)
           + f' (until {fmt(was[-1]["until"], True)})</p>') if was else ""
    k = closed(c, day)
    kn = (f'<p class="closed-note"><strong>This chapter was closed on {fmt(k["date"])}.</strong> {e(k.get("note", ""))}</p>') if k else ""
    # one line in the chapter; the whole history lives on its own page (history_page)
    revline = (f'<a class="revline" href="{BASE}{c["slug"]}/history/"><span>{"Updated" if r["_n"] > 1 else "Published"} '
               f'<time datetime="{r["date"]}">{fmt(r["date"], True)}</time></span><span class="rl-go">What changed</span></a>')
    # photographs are presentation: the chapter's plate in book.json wins over the one a revision was written with
    hero = c.get("image") or r.get("hero")
    pager = '<nav class="pager" aria-label="Chapters">'
    pager += (f'<a class="pg-p" href="{base}{prv["slug"]}/"><span class="lbl">Chapter {prv["n"]}</span>{e(title_at(prv, day))}</a>' if prv else "<span></span>")
    pager += (f'<a class="pg-n" href="{base}{nxt["slug"]}/"><span class="lbl">Chapter {nxt["n"]}</span>{e(title_at(nxt, day))}</a>' if nxt else
              f'<a class="pg-n" href="{base}#contents"><span class="lbl">The end, for now</span>Back to the contents</a>')
    pager += "</nav>"
    body = f"""{demo_strip(book)}
{topbar(book, base, bool(day))}
{asof_banner(day, c["slug"]) if day else ""}
<main id="main" class="chapter t-{c["tone"]}" style="--c:{c["color"]};--ca:{accent(c)}">
 <header class="opening op-{c["tone"]}">
  <div class="op-t">
   <p class="cap"><span>The Living Report</span><span>Chapter</span><span>{c["n"]}</span></p>
   <h1>{e(t_now)}</h1>
   {fmr}
   <p class="op-e">{e(r.get("eyebrow"))}</p>
   <p class="op-d">{e(r.get("dek") or c["dek"])}</p>
  </div>
  <figure class="op-i">{img(hero["src"], hero.get("src_small"), hero["width"], hero["height"], hero["alt"], "(max-width: 900px) 100vw, 50vw", eager=True)}</figure>
  <span class="stamp op-stamp"><span>Last revised</span><time datetime="{r["date"]}">{fmt(r["date"], True)}</time></span>
 </header>
 <section class="revnote" aria-label="Last update">
  {revline}
 </section>
 <article class="reading" aria-label="{e(t_now)}">
  {kn}
  {render_blocks(r, sources)}
 </article>
 {pager}
</main>
{footer(book, base)}"""
    url = SITE_URL.rstrip("/") + base + c["slug"] + "/"
    title = f'{t_now} · {book["title"]}' + (f" · as of {fmt(day)}" if day else "")
    return page(head(book, title, r.get("dek") or c["dek"], url, hero["src"], noindex=bool(day)), body,
                {"editions": editions, "born": book["born"], "day": day, "chapter": c["slug"]})


def history_page(book, c, items, sources, editions):
    """Every revision of one chapter: what changed, how it read then, and the changes marked in the text."""
    here = f'{BASE}{c["slug"]}/'
    rows = ""
    for x in reversed(items):
        last = x is items[-1]
        links = ""
        if at(items, x["date"]) is x:  # with two revisions on one day, only the last one has a page of its own
            url = here if last else f'{BASE}as-of/{x["date"]}/{c["slug"]}/'
            if x.get("_prev") and 'class="chg' in render_blocks(x, sources):
                links += f'<a href="{url}#changes">See the changes marked in the text</a>'
            links += f'<a href="{url}">{"Read the chapter" if last else "Read it as it was"}</a>'
        rows += (f'<li class="rg"><div class="rg-d"><time datetime="{x["date"]}">{fmt(x["date"])}</time></div>'
                 f'<div class="hs"><span class="rg-k">{"First edition" if x["_n"] == 1 else "Revision " + str(x["_n"])}</span>'
                 f'<p>{e(x["summary"])}</p>{links and "<div class=hs-l>" + links + "</div>"}</div></li>')
    stage = ('<p class="ar-d">This chapter is being written. Its argument will grow as evidence arrives.</p>'
             if items[-1].get("stage") == "in-progress" else "")
    body = f"""{demo_strip(book)}
{topbar(book, BASE, False)}
<main id="main" class="archive">
 <header class="ar-h">
  <p class="lbl"><a href="{here}">Chapter {c["n"]} · {e(title_at(c))}</a></p>
  <h1>What changed</h1>
  {stage}
 </header>
 <section class="register" aria-label="Revisions of this chapter"><ol>{rows}</ol></section>
</main>
{footer(book, BASE)}"""
    return page(head(book, f'What changed · {title_at(c)} · {book["title"]}', f'Every revision of the chapter {title_at(c)}, and how it read at the time.',
                     SITE_URL.rstrip("/") + here + "history/"), body,
                {"editions": editions, "born": book["born"], "day": None, "chapter": c["slug"]})


def archive_page(book, revs, editions):
    ch = {c["slug"]: c for c in book["chapters"]}
    by_day = {}
    for slug, items in revs.items():
        for r in items:
            by_day.setdefault(r["date"], []).append(r)
    latest = editions[-1] if editions else book["born"]
    reg = ""
    for d in sorted(by_day, reverse=True):
        ent = ""
        for r in sorted(by_day[d], key=lambda r: ch[r["chapter"]]["n"]):
            c = ch[r["chapter"]]
            link = f'{BASE}{c["slug"]}/' if r is revs[c["slug"]][-1] else f'{BASE}as-of/{d}/{c["slug"]}/'
            kindtxt = "First edition" if r["_n"] == 1 else f"Revision {r['_n']}"
            ent += (f'<li style="--c:{c["color"]}" class="rg-e rg-{c["tone"]}"><span class="rg-n">{c["n"]}</span>'
                    f'<span class="rg-b"><a href="{link}">{e(title_at(c, d))}</a><span class="rg-k">{kindtxt}</span>'
                    f'<span class="rg-s">{e(r["summary"])}</span></span></li>')
        book_link = BASE if d == latest else f"{BASE}as-of/{d}/"
        reg += (f'<li class="rg"><div class="rg-d"><time datetime="{d}">{fmt(d)}</time>'
                f'<a href="{book_link}">Open the report as it was</a></div><ol>{ent}</ol></li>')
    beliefs = ""
    for slug, items in revs.items():
        for r in items:
            for b in r["blocks"]:
                if b["type"] == "previously" and r is items[-1]:
                    c = ch[slug]
                    beliefs += (f'<li style="--c:{c["color"]};--ca:{accent(c)}"><span class="lbl">Chapter {c["n"]} · {e(title_at(c))}</span>'
                                f'<p class="pv-was"><span class="pv-x">{e(b["before"])}</span></p><p class="pv-now">{e(b["now"])}</p>'
                                f'<a href="{BASE}{slug}/">Read the chapter</a></li>')
    body = f"""{demo_strip(book)}
{topbar(book, BASE, True)}
<main id="main" class="archive">
 <header class="ar-h">
  <p class="lbl">The archive</p>
  <h1>Read as it was</h1>
  <p class="ar-d">Every published revision of this report is kept exactly as it was. Choose a date to read the report as it stood that day, or follow the register to see what changed and why.</p>
  <form class="tm" data-timemachine>
   <label for="tm-d">Open the report on</label>
   <input id="tm-d" name="d" type="date" min="{book["born"]}" max="{datetime.date.today().isoformat()}" value="{editions[0] if editions else book["born"]}" required>
   <button type="submit">Open</button>
   <p class="tm-msg" role="status" aria-live="polite"></p>
  </form>
 </header>
 {f'<section class="beliefs" aria-labelledby="bl-h"><h2 id="bl-h" class="lbl">Conclusions that have changed</h2><ol>{beliefs}</ol></section>' if beliefs else ""}
 <section class="register" aria-labelledby="rg-h"><h2 id="rg-h" class="lbl">The register of revisions</h2><ol>{reg}</ol></section>
</main>
{footer(book, BASE)}"""
    return page(head(book, f'Read as it was · {book["title"]}', "Every published revision of The Living Report of Hospitality, kept as it was.",
                     SITE_URL.rstrip("/") + BASE + "archive/"), body,
                {"editions": editions, "born": book["born"], "day": None, "chapter": None})


# ───────────────────────── build ─────────────────────────

def write(rel, text):
    p = os.path.join(OUT, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf-8").write(text)


def run(check=False):
    book, sources, revs = load()
    added = ledger(revs, check)
    if check:
        print(f"living report: history intact ({sum(len(v) for v in revs.values())} published revisions, {len(added)} new)")
        return
    editions = sorted({r["date"] for items in revs.values() for r in items})
    # generated pages are rebuilt from scratch; assets/ is hand-written and kept
    for name in os.listdir(OUT) if os.path.isdir(OUT) else []:
        if name != "assets":
            p = os.path.join(OUT, name)
            shutil.rmtree(p) if os.path.isdir(p) else os.remove(p)
    write("index.html", cover(book, revs, editions, sources=sources))
    urls = [BASE]
    for c in book["chapters"]:
        if revs[c["slug"]]:
            write(f'{c["slug"]}/index.html', chapter_page(book, c, revs[c["slug"]][-1], revs, sources, editions))
            write(f'{c["slug"]}/history/index.html', history_page(book, c, revs[c["slug"]], sources, editions))
            urls += [f'{BASE}{c["slug"]}/', f'{BASE}{c["slug"]}/history/']
    write("archive/index.html", archive_page(book, revs, editions))
    urls.append(BASE + "archive/")
    for d in editions[:-1]:
        write(f"as-of/{d}/index.html", cover(book, revs, editions, d, sources))
        for c in book["chapters"]:
            r = at(revs[c["slug"]], d)
            if r:
                write(f'as-of/{d}/{c["slug"]}/index.html', chapter_page(book, c, r, revs, sources, editions, d))
    today = datetime.date.today().isoformat()
    sm = "".join(f"<url><loc>{SITE_URL.rstrip('/')}{u}</loc><lastmod>{editions[-1] if editions else today}</lastmod></url>" for u in urls)
    write("sitemap.xml", f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{sm}</urlset>\n')
    n = sum(1 for _ in glob.glob(os.path.join(OUT, "**", "index.html"), recursive=True))
    redirects()
    print(f"living report: {n} pages, {len(editions)} editions" + (f", sealed {len(added)} revision(s)" if added else ""))


OLD_PATHS = ["thelivingbookofhospitality", "livingbook"]  # earlier addresses of the report; their links keep working


def redirects():
    """Mirror every page at the report's old addresses as a redirect to its current one."""
    for old in OLD_PATHS:
        root = os.path.join(ROOT, old)
        shutil.rmtree(root, ignore_errors=True)
        for p in glob.glob(os.path.join(OUT, "**", "index.html"), recursive=True):
            rel = os.path.relpath(os.path.dirname(p), OUT).replace(os.sep, "/")
            to = BASE + ("" if rel == "." else rel + "/")
            url = SITE_URL.rstrip("/") + to
            d = os.path.join(root, "" if rel == "." else rel)
            os.makedirs(d, exist_ok=True)
            open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(
                f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>The Living Report of Hospitality</title>'
                f'<link rel="canonical" href="{url}"><meta name="robots" content="noindex">'
                f'<meta http-equiv="refresh" content="0; url={to}">'
                f'<script>location.replace("{to}" + location.search + location.hash)</script></head>'
                f'<body><p>The report has moved to <a href="{to}">{url}</a>.</p></body></html>\n')


if __name__ == "__main__":
    run(check="--check" in sys.argv)
