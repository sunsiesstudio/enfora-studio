"""The short block of the home with the latest Journal articles, in a row that scrolls sideways, and the Living Report.
Runs on every build, after the three languages are written, so a new article shows up on its day by itself."""
import datetime, glob, html, json, os, re
from i18n import LANGS, ROOT, href, path_for

T = {"en": ("The latest from the <em>Journal</em>", "All articles"),
     "es": ("Lo último del <em>Journal</em>", "Todos los artículos"),
     "ca": ("L’últim del <em>Journal</em>", "Tots els articles")}
# The report is in English, so its banner is too, in every language (Martina, 1 Jan 2027)
REPORT = ("The Living Report of", "Hospitality", "An ever-evolving exploration of the art of&nbsp;welcoming.", "Read the report")

# The free wallpaper of the month, in English in every language (Martina, 1 Jan 2027). For a new month: put its four files
# in calendar/ (<month>.webp, <month>-800.webp, enfora-<name>-phone.png, enfora-<name>-computer.png) and change these two.
CAL_MONTH, CAL_NAME = "2027-01", "January 2027"

def calendar():
    c, f = f"/calendar/{CAL_MONTH}", "/calendar/enfora-" + CAL_NAME.lower().replace(" ", "-")
    # the phone picture opens in the browser, so it can be saved to Photos; the other one downloads
    return (f'<div class="cal" id="calendar" lang="en"><div class="tx"><h3>The hotelier calendar</h3>'
            f'<p>{CAL_NAME}, a free wallpaper with public holidays across Europe, trade fairs and a few things to get&nbsp;done.</p></div>'
            f'<img src="{c}-800.webp" srcset="{c}-800.webp 800w, {c}.webp 1400w" sizes="(max-width: 860px) 92vw, 50vw" width="1400" height="1130" alt="{CAL_NAME} calendar with handwritten notes, flags on the public holidays and small hotel objects: a key, a bell, a suitcase" loading="lazy">'
            f'<div class="bs"><a href="{f}-phone.png" target="_blank" rel="noopener">For your phone</a><a href="{f}-computer.png" download>For your computer</a></div></div>')

def latest():
    today = os.environ.get("BUILD_DATE") or datetime.date.today().isoformat()
    posts = [json.load(open(f, encoding="utf-8")) for f in glob.glob(os.path.join(ROOT, "blog", "posts", "*.json"))]
    posts = [p for p in posts if p["date"] <= today and p["cat"] != "case" and not p.get("archived") and not p.get("draft")]
    return sorted(posts, key=lambda p: (p["date"], p.get("order", 0)), reverse=True)[:6]

def card(p, lang, up):
    url = href("index.html", lang, f'blog/{p["slug"]}.html', lang)
    img = os.path.splitext(re.sub("^/?(img/)?", "", p["img"]))[0]
    small = f"{img}-800.webp"
    src = small if os.path.exists(os.path.join(ROOT, "img", small)) else f"{img}.webp"
    return (f'<li><a href="{url}"><img src="{up}img/{src}" srcset="{up}img/{src} 800w, {up}img/{img}.webp 1600w" sizes="(max-width: 860px) 82vw, 45vw" width="1200" height="800" alt="" loading="lazy">'
            f'<h3>{p[lang]["title"]}</h3><p>{p[lang]["dek"]}</p></a></li>')

def block(posts, lang):
    t, up = T[lang], "" if lang == "en" else "../"
    s = f'<section class="read" id="read" aria-labelledby="readT"><div class="wrap"><h2 id="readT">{t[0]}</h2>'
    if posts:
        s += (f'<ul class="jn" style="--n:{min(len(posts), 3)}" tabindex="0" aria-labelledby="readT">' + "".join(card(p, lang, up) for p in posts) + "</ul>"
              f'<div class="go"><a href="{href("index.html", lang, "blog/index.html", lang)}">{t[1]}</a></div>')
    s += calendar()
    # the look of the report's own cover: its yellow, its photo and its type, everything on one left edge
    s += (f'<a class="lrb" href="/livingreport/" lang="en"><div class="tx"><h3><span>{REPORT[0]}</span> {REPORT[1]}</h3><p>{REPORT[2]}</p></div>'
          f'<img src="{up}img/lb-tray-800.webp" srcset="{up}img/lb-tray-800.webp 800w, {up}img/lb-tray.webp 864w" sizes="(max-width: 860px) 80vw, 45vw" width="864" height="1152" alt="" loading="lazy"><span class="b">{REPORT[3]}</span></a>')
    return s + "</div></section>"

def run():
    p = latest()
    for lang in LANGS:
        f = os.path.join(ROOT, path_for("index.html", lang))
        s = open(f, encoding="utf-8").read()
        s, n = re.subn(r"<!--read:start-->.*?<!--read:end-->", lambda m: "<!--read:start-->" + block(p, lang) + "<!--read:end-->", s, flags=re.S)
        assert n == 1, f
        open(f, "w", encoding="utf-8").write(s)
