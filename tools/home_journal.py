"""The short block of the home with the latest Journal articles, in a row that scrolls sideways, and the Living Report.
Runs on every build, after the three languages are written, so a new article shows up on its day by itself."""
import datetime, glob, html, json, os, re
from i18n import LANGS, ROOT, href, path_for

T = {"en": ("The latest from the <em>Journal</em>", "All articles", "Every day we follow what is changing in hotels and write about it here.", "Read the report"),
     "es": ("Lo último del <em>Journal</em>", "Todos los artículos", "Cada día seguimos lo que cambia en los hoteles y lo contamos aquí, en&nbsp;inglés.", "Leer el informe"),
     "ca": ("L’últim del <em>Journal</em>", "Tots els articles", "Cada dia seguim el que canvia als hotels i ho expliquem aquí, en&nbsp;anglès.", "Llegir l’informe")}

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
    s += (f'<a class="lrb" href="/livingreport/"><img src="{up}img/lb-bell-800.webp" width="600" height="800" alt="" loading="lazy"><div class="tx"><h3 lang="en">The Living Report of Hospitality</h3><p>{t[2]}</p></div><span class="b">{t[3]}</span></a>')
    return s + "</div></section>"

def run():
    p = latest()
    for lang in LANGS:
        f = os.path.join(ROOT, path_for("index.html", lang))
        s = open(f, encoding="utf-8").read()
        s, n = re.subn(r"<!--read:start-->.*?<!--read:end-->", lambda m: "<!--read:start-->" + block(p, lang) + "<!--read:end-->", s, flags=re.S)
        assert n == 1, f
        open(f, "w", encoding="utf-8").write(s)
