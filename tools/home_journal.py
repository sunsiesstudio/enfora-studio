"""The short block of the home with the latest Journal article and the Living Report.
Runs on every build, after the three languages are written, so a new article shows up on its day by itself."""
import datetime, glob, html, json, os, re
from i18n import LANGS, ROOT, href, path_for

T = {"en": ("The latest from the <em>Journal</em>", "Read the article", "All articles", "Every day we follow what is changing in hotels and write about it here.", "Read the report"),
     "es": ("Lo último del <em>Journal</em>", "Leer el artículo", "Todos los artículos", "Cada día seguimos lo que cambia en los hoteles y lo contamos aquí, en&nbsp;inglés.", "Leer el informe"),
     "ca": ("L’últim del <em>Journal</em>", "Llegir l’article", "Tots els articles", "Cada dia seguim el que canvia als hotels i ho expliquem aquí, en&nbsp;anglès.", "Llegir l’informe")}

def latest():
    today = os.environ.get("BUILD_DATE") or datetime.date.today().isoformat()
    posts = [json.load(open(f, encoding="utf-8")) for f in glob.glob(os.path.join(ROOT, "blog", "posts", "*.json"))]
    posts = [p for p in posts if p["date"] <= today and p["cat"] != "case" and not p.get("archived") and not p.get("draft")]
    return max(posts, key=lambda p: (p["date"], p.get("order", 0)), default=None)

def block(p, lang):
    t, up = T[lang], "" if lang == "en" else "../"
    s = f'<section class="read" id="read" aria-labelledby="readT"><div class="wrap"><h2 id="readT">{t[0]}</h2>'
    if p:
        url = href("index.html", lang, f'blog/{p["slug"]}.html', lang)
        img = os.path.splitext(re.sub("^/?(img/)?", "", p["img"]))[0]
        small = f"{img}-800.webp"
        src = small if os.path.exists(os.path.join(ROOT, "img", small)) else f"{img}.webp"
        s += (f'<div class="jn"><a href="{url}" tabindex="-1" aria-hidden="true"><img src="{up}img/{src}" srcset="{up}img/{src} 800w, {up}img/{img}.webp 1600w" sizes="(max-width: 860px) 88vw, 50vw" width="1200" height="800" alt="" loading="lazy"></a>'
              f'<div><h3><a href="{url}">{p[lang]["title"]}</a></h3><p>{p[lang]["dek"]}</p><div class="go"><a href="{url}">{t[1]}</a><a href="{href("index.html", lang, "blog/index.html", lang)}">{t[2]}</a></div></div></div>')
    s += (f'<a class="lrb" href="/livingreport/"><img src="{up}img/lb-bell-800.webp" width="600" height="800" alt="" loading="lazy"><div class="tx"><h3 lang="en">The Living Report of Hospitality</h3><p>{t[3]}</p></div><span class="b">{t[4]}</span></a>')
    return s + "</div></section>"

def run():
    p = latest()
    for lang in LANGS:
        f = os.path.join(ROOT, path_for("index.html", lang))
        s = open(f, encoding="utf-8").read()
        s, n = re.subn(r"<!--read:start-->.*?<!--read:end-->", lambda m: "<!--read:start-->" + block(p, lang) + "<!--read:end-->", s, flags=re.S)
        assert n == 1, f
        open(f, "w", encoding="utf-8").write(s)
