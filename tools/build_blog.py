#!/usr/bin/env python3
"""Build the Enfora Journal: blog/index.html, blog/<slug>.html and blog/feed.xml
from blog/posts/*.json. Run from the repo root: python3 tools/build_blog.py

Post JSON: {slug, date (YYYY-MM-DD), cat, img (file in img/), read (minutes), order (optional, same-day sort),
            en|es|ca: {title, dek, body (HTML: p, h2, ul/li, b, a)}}
"""
import json, glob, os, html, datetime, sys
import markdown
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from seo import SITE_URL
from i18n import relocate, finish, path_for, url_path
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = SITE_URL
CUR = "en"  # language being rendered
L = ["en", "es", "ca"]
CAT = {"geo": ("GEO", "GEO", "GEO"), "ai": ("AI", "IA", "IA"), "brand": ("Brand", "Marca", "Marca"),
       "studio": ("Studio", "Estudio", "Estudi"), "ux": ("UX/UI", "UX/UI", "UX/UI"),
       "trends": ("Trends", "Tendencias", "Tendències"), "booking": ("Booking", "Reserva", "Reserva"),
       "weddings": ("Weddings", "Bodas", "Casaments"), "spas": ("Spas", "Spas", "Spas"), "villas": ("Villas", "Villas", "Viles"),
       "arrival": ("Arrival", "Llegada", "Arribada"), "pre-arrival": ("Before arrival", "Antes de llegar", "Abans d'arribar"),
       "case": ("Case study", "Caso de estudio", "Cas d'estudi"), "accessibility": ("Accessibility", "Accesibilidad", "Accessibilitat"), "season": ("Season", "Temporada", "Temporada")}
MON = {"en": "January February March April May June July August September October November December".split(),
       "es": "enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre".split(),
       "ca": "gener febrer març abril maig juny juliol agost setembre octubre novembre desembre".split()}
UI = {
 "journal": ("Journal", "Journal", "Journal"),
 "jlead": ("Websites, brand and direct booking, <em>for independent hotels.</em>", "Webs, marca y reserva directa, <em>para hoteles independientes.</em>", "Webs, marca i reserva directa, <em>per a hotels independents.</em>"),
 "jint": ("UX/UI, brand, GEO, AI and what is changing for boutique hotels, villas, spas and wedding venues. A new article every few days.",
          "UX/UI, marca, GEO, IA y lo que está cambiando para hoteles boutique, villas, spas y espacios de boda. Un artículo nuevo cada pocos días.",
          "UX/UI, marca, GEO, IA i el que està canviant per a hotels boutique, vil·les, spas i espais de casament. Un article nou cada pocs dies."),
 "min": ("min read", "min de lectura", "min de lectura"),
 "read": ("Read", "Leer", "Llegir"),
 "more": ("More from the Journal", "Más del Journal", "Més del Journal"),
 "all": ("All articles", "Todos los artículos", "Tots els articles"),
 "ch": ("How does a guest <em>see your website?</em>", "¿Cómo ve tu web <em>un huésped?</em>", "Com veu el teu web <em>un hoste?</em>"),
 "cb": ("Request a free website review", "Pide tu revisión gratuita", "Demana la revisió gratuïta"),
 "nS": ("Services", "Servicios", "Serveis"), "nW": ("Demo projects", "Hoteles de muestra", "Hotels de mostra"), "nC": ("Contact", "Contacto", "Contacte"), "nA": ("Studio", "Estudio", "Estudi"), "nAud": ("Free review", "Revisión gratuita", "Revisió gratuïta"),
 "home": ("Enfora Studio", "Enfora Studio", "Enfora Studio"),
}
def u(k, l): return UI[k][L.index(l)]
# Banner that closes an article (posts with "promo": true): one line, one button, our work.
PROMO = {
 "en": ("Websites and brands for boutique hotels", "Free review"),
 "es": ("Webs y marcas para hoteles boutique", "Revisión gratuita"),
 "ca": ("Webs i marques per a hotels boutique", "Revisió gratuïta"),
}
def promo(l):
    t, c = PROMO[l]
    return (f'<a class="banner" href="../index.html#audit"><span class="bt"><span class="bh">{t}</span><span class="bb">{c}</span></span>'
            f'<img src="../img/undone-devices.webp" srcset="../img/undone-devices-900.webp 900w, ../img/undone-devices.webp 1600w" sizes="(max-width: 900px) 100vw, 480px" alt="" loading="lazy"></a>')
def cat(c, l): return CAT.get(c, (c, c, c))[L.index(l)]
def fdate(d, l):
    y, m, dd = map(int, d.split("-"))
    if l == "en": return f"{dd} {MON['en'][m-1]} {y}"
    if l == "es": return f"{dd} de {MON['es'][m-1]} de {y}"
    mm = MON['ca'][m-1]; return f"{dd} {'d’' if mm[0] in 'aeiou' else 'de '}{mm} de {y}"
def multi(fn, tag="span", cls=""):
    """Same content in 3 languages; only the active one shows."""
    c = f' class="{cls}"' if cls else ""
    return f'<{tag}{c}>{fn(CUR)}</{tag}>'

CSS = """:root{--cream:#F5E9DA;--wine:#681E30;--deep:#4A1422;--rose:#A64C54;--taupe:#6F625A;--ink:#2E1F1A;--line:rgba(104,30,48,.18);--serif:"Instrument Serif",Georgia,serif;--sans:"DM Mono",ui-monospace,monospace;--pad:clamp(24px,6vw,96px);--sec:clamp(88px,11vw,160px);--max:1200px}
*{box-sizing:border-box;min-width:0}[hidden]{display:none!important}
body{margin:0;background:var(--cream);color:var(--ink);font:300 15px/1.8 var(--sans);-webkit-font-smoothing:antialiased;overflow-x:clip}
h1,h2,h3{font-family:var(--serif);font-weight:400;margin:0;color:var(--wine);text-wrap:balance}
em{font-style:italic}p{margin:0;text-wrap:pretty}img{display:block;max-width:100%}a{color:inherit}
.wrap{max-width:calc(var(--max) + 2*var(--pad));margin:0 auto;padding:0 var(--pad)}
.lbl{display:block;font:400 12px/1.4 var(--sans);letter-spacing:.08em;text-transform:uppercase;color:var(--taupe)}
:focus-visible{outline:2px solid currentColor;outline-offset:3px}
.top{position:fixed;inset:0 0 auto;z-index:20;background:color-mix(in srgb,var(--cream) 94%,transparent);backdrop-filter:blur(12px);-webkit-backdrop-filter:blur(12px);border-bottom:1px solid var(--line)}
.top .wrap{display:flex;align-items:center;gap:32px;height:80px;max-width:none}.top img{height:34px;width:auto}
.top nav{display:flex;gap:24px;margin-left:auto;font:400 12px var(--sans);letter-spacing:.06em;text-transform:uppercase}
.top nav a{text-decoration:none;color:var(--wine);opacity:.6;padding:8px 0;white-space:nowrap}.top nav a[aria-current]{opacity:1;text-decoration:underline;text-underline-offset:6px}
.lang{display:flex}.lang button{background:none;border:0;color:var(--wine);font:500 12px var(--sans);letter-spacing:.12em;min-width:36px;min-height:44px;opacity:.5;cursor:pointer}.lang button[aria-pressed=true]{opacity:1}
.mnu,.top nav a.mo{display:none}
.jh{padding:calc(80px + var(--sec)*.7) 0 var(--sec)}
.jh h1{font-style:italic;font-size:clamp(72px,10vw,160px);line-height:.85;letter-spacing:-.03em;margin:20px 0 32px}
.jh .gl{font:400 clamp(26px,2.6vw,38px)/1.15 var(--serif);color:var(--wine);max-width:34ch;margin-bottom:0}.jh .gl em{color:var(--rose)}
.jh .intro{max-width:52ch;font-size:14.5px}
.grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:72px 40px;padding-bottom:var(--sec)}
.card{display:block;text-decoration:none}
.card figure{margin:0 0 24px;overflow:hidden;aspect-ratio:4/3}.card img{width:100%;height:100%;object-fit:cover;transition:transform 1.4s ease}.card:hover img{transform:scale(1.03)}
.card .meta{display:flex;flex-direction:column;gap:6px;margin-bottom:12px}.meta .cat{color:#96404A}
.card h2{font-size:clamp(28px,2.4vw,36px);line-height:1.05;margin-bottom:14px}
.card p{font-size:14px;max-width:52ch;color:#5a4a43}
.card .go{display:inline-flex;align-items:center;gap:10px;margin-top:20px;min-height:44px;padding:0 22px;border:1px solid currentColor;border-radius:999px;transition:background .3s,color .3s;font:400 12px var(--sans);letter-spacing:.06em;text-transform:uppercase;color:var(--wine)}
.card .go::after{content:"→";font-size:14px}@media(hover:hover){.card:hover .go{background:var(--wine);color:var(--cream);border-color:var(--wine)}}
.grid .card:first-child{grid-column:1/-1;display:grid;grid-template-columns:minmax(0,7fr) minmax(0,5fr);gap:56px;align-items:end}
.grid .card:first-child figure{margin:0;aspect-ratio:16/10}.grid .card:first-child h2{font-size:clamp(38px,4vw,64px)}
.ah{padding:calc(80px + var(--sec)*.6) 0 56px}
.ah .wrap{max-width:calc(880px + 2*var(--pad))}
.ah .meta{display:flex;flex-direction:column;gap:6px;margin-bottom:28px}
.ah h1{font-size:clamp(44px,6vw,88px);line-height:.98;letter-spacing:-.015em;margin-bottom:28px}
.ah .dek{font:400 clamp(21px,2vw,27px)/1.35 var(--serif);color:var(--ink);max-width:40ch}
.hero-img{margin:0 auto;max-width:calc(var(--max) + 2*var(--pad));padding:0 var(--pad)}.hero-img img{width:100%;aspect-ratio:16/9;object-fit:cover}
.body{max-width:calc(680px + 2*var(--pad));margin:0 auto;padding:var(--sec) var(--pad)}
.body p{margin:0 0 1.4em;font-size:15.5px}
.body h2{font-size:clamp(30px,3vw,42px);line-height:1.05;margin:1.8em 0 .7em}
.body ul{margin:0 0 1.6em;padding:0;list-style:none}
.body li{position:relative;padding:14px 0 14px 28px;border-top:1px solid var(--line);font-size:15px}.body li:last-child{border-bottom:1px solid var(--line)}
.body li::before{content:"";position:absolute;left:0;top:28px;width:12px;height:1px;background:var(--rose)}
.body dl.brief{margin:2.4em 0 0;padding:0;border-top:1px solid var(--line)}.body dl.brief>div{display:grid;grid-template-columns:170px minmax(0,1fr);gap:20px;padding:16px 0;border-bottom:1px solid var(--line)}.body dl.brief dt{font:400 13px/1.7 var(--sans);color:var(--taupe)}.body dl.brief dd{margin:0;font-size:15px;line-height:1.7}@media(max-width:700px){.body dl.brief>div{grid-template-columns:1fr;gap:2px}}.body p.tag{font:400 13px/1.6 var(--sans);color:var(--taupe);margin:0 0 1.6em}
.top nav a{flex:0 0 auto;white-space:nowrap}
.body b{font-weight:500;color:var(--wine)}
.body p.src{font:400 13px/1.7 var(--sans);opacity:.85;margin-top:3em;padding-top:1.5em;border-top:1px solid var(--line)}
.body figure.in{display:block;aspect-ratio:auto;overflow:visible;margin:2.8em 0}
.body figure.in img{width:100%;aspect-ratio:3/2;object-fit:cover}
.body figure.in figcaption{margin-top:12px;font:400 12px/1.5 var(--sans);color:var(--taupe)}
@media(min-width:900px){.body figure.in{margin:3.2em -96px}.body figure.in figcaption{padding-left:96px}}
@media(max-width:899px){.body figure.in{margin:2.4em calc(-1*var(--pad))}.body figure.in figcaption{padding:0 var(--pad)}}
.body figure.in>a{display:block;text-decoration:none;color:inherit}
.body figure.in figcaption a{color:var(--wine);text-underline-offset:4px;white-space:nowrap}
.body .stage{position:relative;display:flex;justify-content:center;align-items:center;gap:clamp(10px,2.4vw,24px);padding:clamp(28px,5vw,56px) clamp(16px,4vw,48px);background:var(--ph) center/cover no-repeat;overflow:hidden}
.body .stage::before{content:"";position:absolute;inset:0;background:rgba(30,14,10,.28)}
.body .stage img{position:relative;aspect-ratio:auto!important;box-shadow:0 26px 44px -18px rgba(20,8,6,.7)}
.body .stage.phs img{width:min(30%,190px)!important;aspect-ratio:780/1688!important;object-fit:cover;object-position:top;border:3px solid #1d1a18;border-radius:16px}
.body .stage.win img{width:88%!important;border-radius:6px}
.body figure.in>a:hover .stage img{transform:translateY(-3px)}.body .stage img{transition:transform .4s}
.body .pal{display:grid;grid-template-columns:repeat(6,1fr);margin:2em 0}
.body .pal div{min-height:150px;padding:12px;display:flex;flex-direction:column;justify-content:flex-end;font:400 11px/1.4 var(--sans)}
.body .pal b{display:block;font:400 18px/1.1 var(--serif);color:inherit;font-weight:400}
@media(max-width:600px){.body .pal{grid-template-columns:repeat(3,1fr)}.body .pal div{min-height:110px}}
.body .go-row{display:flex;flex-wrap:wrap;gap:12px;margin:1em 0 2em}
.body .go-row a{display:inline-flex;align-items:center;min-height:44px;padding:0 22px;border:1px solid var(--wine);border-radius:999px;font:400 12px var(--sans);letter-spacing:.08em;text-transform:uppercase;text-decoration:none;color:var(--wine)}
.body .go-row a::after{content:" →";margin-left:8px}
.body .banner{display:grid;grid-template-columns:minmax(0,5fr) minmax(0,6fr);align-items:center;gap:32px;margin:3.2em -96px 0;padding:48px 40px 48px 56px;background:#EFB7AE;color:var(--wine);text-decoration:none}
.body .bh{display:block;font:400 clamp(32px,3vw,42px)/1.05 var(--serif);text-wrap:balance}
.body .bb{display:inline-flex;align-items:center;justify-content:center;min-height:52px;margin-top:28px;padding:0 32px;border-radius:999px;background:var(--wine);color:var(--cream);font:400 12px var(--sans);letter-spacing:.06em;text-transform:uppercase;white-space:nowrap}
.body .banner img{width:100%;height:auto}@media(hover:hover){.body .banner:hover .bb{background:var(--deep)}}
@media(max-width:899px){.body .banner{grid-template-columns:minmax(0,1fr) 46%;gap:14px;margin:2.4em calc(-1*var(--pad)) 0;padding:28px 0 28px var(--pad);overflow:hidden}.body .bh{font-size:clamp(23px,6.4vw,34px)}.body .bb{min-height:44px;margin-top:16px;padding:0 16px;font-size:11px;letter-spacing:.04em}.body .banner img{width:122%;max-width:none;margin-left:-4%}}
.more{background:#EFE1CF;padding:var(--sec) 0}.more>.wrap>.lbl{margin-bottom:48px}
.more .grid{grid-template-columns:repeat(3,minmax(0,1fr));padding:0;gap:48px}.more .grid .card:first-child{display:block;grid-column:auto}.more .grid .card:first-child figure{aspect-ratio:4/3;margin:0 0 24px}.more .grid .card:first-child h2,.more .card h2{font-size:clamp(26px,2.2vw,32px)}
.all{display:inline-flex;align-items:center;min-height:44px;padding:0 22px;border:1px solid currentColor;border-radius:999px;text-decoration:none;margin-top:56px;font:400 12px var(--sans);letter-spacing:.06em;text-transform:uppercase;color:var(--wine)}
.cta{background:var(--wine);color:var(--cream);padding:var(--sec) 0;text-align:center}
.cta h2{color:var(--cream);font-size:clamp(44px,6vw,96px);line-height:.95;margin-bottom:40px}.cta h2 em{color:#EFB7AE}
.btn{display:inline-flex;align-items:center;min-height:52px;padding:0 48px;border-radius:999px;background:#EFB7AE;color:var(--deep);font:400 12px var(--sans);letter-spacing:.06em;text-transform:uppercase;text-decoration:none}
footer{background:var(--deep);color:var(--cream);padding:40px 0;font-size:12.5px}
footer .wrap{display:flex;justify-content:space-between;align-items:center;gap:16px;flex-wrap:wrap}footer a{text-transform:uppercase;letter-spacing:.06em}footer .lang button{color:var(--cream)}
@media(max-width:860px){
 .top .wrap{gap:12px;justify-content:space-between}.top img{height:36px}
 .mnu{display:block;background:none;border:0;padding:0;color:var(--wine);width:44px;height:44px;cursor:pointer}
 .mnu path{transition:transform .35s ease;transform-origin:12px 12px;stroke-linecap:round}
 .top.open .mnu .m1{transform:translateY(5px) rotate(45deg) scaleX(.78)}.top.open .mnu .m2{transform:translateY(-5px) rotate(-45deg) scaleX(.78)}
 .top:not(.open) nav,.top:not(.open) .lang{display:none}
 .top.open{bottom:0;background:var(--cream);backdrop-filter:none;-webkit-backdrop-filter:none;border-bottom:0}
 .top.open nav{position:fixed;left:0;right:0;top:80px;bottom:0;flex-direction:column;gap:0;margin:0;padding:24px var(--pad) 104px;overflow-y:auto;background:var(--cream)}
 .top.open nav a,.top.open nav a:not([aria-current]){display:block;font:400 40px/1.1 var(--serif);letter-spacing:0;text-transform:none;padding:7px 0}
 .top.open nav a[aria-current]{font-style:italic;color:var(--rose);text-decoration:none}
 .top.open .lang{position:fixed;left:var(--pad);bottom:calc(24px + env(safe-area-inset-bottom));z-index:1;margin:0;gap:30px}
 .top.open .lang :is(a,button){font-size:26px;letter-spacing:.04em;min-width:0;padding:0}
 .lang{margin-left:auto}.jh{padding:124px 0 48px}.jh h1{margin:12px 0 20px}.ah{padding-top:128px}
 .grid,.more .grid{grid-template-columns:1fr;gap:0}.grid .card{padding:48px 0;border-top:1px solid var(--line)}.grid .card:first-child{padding-top:0;border-top:0}.grid .card:first-child{display:block}.grid .card:first-child figure{margin:0 0 24px;aspect-ratio:4/3}
 .hero-img{padding:0}.hero-img img{aspect-ratio:4/3}.hero-img.w img{aspect-ratio:auto;height:auto}
}"""

def wide(img):
    """Landscape pictures are shown whole on phones, so screenshots are never cut at the sides."""
    from PIL import Image
    w, h = Image.open(os.path.join(ROOT, "img", img)).size
    return " w" if w / h >= 1.4 else ""

def head(title, desc, url, img, extra="", date=None):
    return f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="article">{f'<meta property="article:published_time" content="{date}">' if date else ""}<meta property="og:title" content="{html.escape(title)}"><meta property="og:description" content="{html.escape(desc)}"><meta property="og:url" content="{url}"><meta property="og:image" content="{BASE}img/{img}"><meta name="twitter:card" content="summary_large_image">
<link rel="alternate" type="application/rss+xml" title="Enfora Journal" href="{BASE}blog/feed.xml">
<link rel="icon" href="/favicon.ico" sizes="48x48"><link rel="icon" type="image/png" sizes="32x32" href="/img/icon-32.png"><link rel="apple-touch-icon" href="/apple-touch-icon.png"><link rel="manifest" href="/site.webmanifest">
<link href="../fonts/fonts.css" rel="stylesheet">
{extra}<style>{CSS}</style></head><body>"""

LANGBTN = '<div class="lang" role="group" aria-label="Language"><button type="button" data-lang="en" aria-pressed="true">EN</button><button type="button" data-lang="es" aria-pressed="false">ES</button><button type="button" data-lang="ca" aria-pressed="false">CA</button></div>'
# phones: the same menu button and full-screen menu as the home and the service pages
MENU = """<button class="mnu" type="button" aria-expanded="false" aria-label="Menu"><svg width="24" height="24" viewbox="0 0 24 24" aria-hidden="true"><path class="m1" d="M0 7h24" stroke="currentColor" stroke-width="1.4"></path><path class="m2" d="M0 17h24" stroke="currentColor" stroke-width="1.4"></path></svg></button>"""
MENUJS = """<script>(()=>{const t=document.querySelector('.top'),b=t.querySelector('.mnu'),set=o=>{t.classList.toggle('open',o);b.setAttribute('aria-expanded',o);document.documentElement.style.overflow=o?'hidden':''};b.addEventListener('click',()=>set(!t.classList.contains('open')));addEventListener('keydown',e=>{if(e.key==='Escape'&&t.classList.contains('open')){set(false);b.focus()}});matchMedia('(min-width:861px)').addEventListener('change',()=>set(false));addEventListener('pageshow',()=>set(false))})()</script>"""
def header(cur):
    a = ' aria-current="page"' if cur else ""
    return f"""<header class="top"><div class="wrap"><a href="../index.html" aria-label="Enfora Studio, home"><img src="../img/logo.svg" alt="Enfora Studio" width="88" height="36"></a>
<nav aria-label="Main"><a href="../index.html#ways">{multi(lambda l:u('nS',l))}</a><a href="../index.html#work">{multi(lambda l:u('nW',l))}</a><a class="mo" href="../index.html#studio">{multi(lambda l:u('nA',l))}</a><a href="index.html"{a}>{multi(lambda l:u('journal',l))}</a><a href="/livingreport/"><span>Living Report</span></a><a class="mo" href="../index.html#audit">{multi(lambda l:u('nAud',l))}</a><a href="../index.html#contact">{multi(lambda l:u('nC',l))}</a></nav>
{LANGBTN}{MENU}</div></header>"""
def foot():
    return f"""<section class="cta"><div class="wrap"><h2>{multi(lambda l:u('ch',l))}</h2><a class="btn" href="../index.html#audit">{multi(lambda l:u('cb',l))}</a></div></section>
<footer><div class="wrap"><a href="../index.html">Enfora Studio</a>{LANGBTN}<span>© 2026 Enfora Studio · Barcelona</span></div></footer>
{MENUJS}</body></html>"""

def card(p):
    def inner(l):
        t = p[l]
        return (f'<span class="meta"><span class="lbl cat">{cat(p["cat"],l)}</span><span class="lbl">{fdate(p["date"],l)} · {p["read"]} {u("min",l)}</span></span>'
                f'<h2>{t["title"]}</h2><p>{t["dek"]}</p><span class="go">{u("read",l)}</span>')
    return f'<a class="card" href="{p["slug"]}.html"><figure><img src="../img/{p["img"].replace('.jpg','-800.webp')}" alt="" loading="lazy"></figure><div>{multi(inner, "div")}</div></a>'

HOTELS = [
 ("undone", "Undone", "Norfolk", "#EBDD9C", "undone-devices", ("Bow-tied curtains, a quiet lake and weddings on the lawn.", "Cortinas con lazo, un lago tranquilo y bodas en el jardín.", "Cortines amb llaç, un llac tranquil i casaments al jardí."), "undone/index.html"),
 ("sol-de-mar", "Sol de Mar", "Begur", "#E6D6C3", "svc-web", ("A stone house by the sea, with a spa and weddings on the cliff.", "Una casa de piedra frente al mar, con spa y bodas en el acantilado.", "Una casa de pedra davant del mar, amb spa i casaments al penya-segat."), "sol-de-mar/index.html"),
 ("endins", "Endins", "Barcelona", "#C9DCCB", "endins-devices", ("A green door in Gràcia, eight rooms, a spa and a cat.", "Una puerta verde en Gràcia, ocho habitaciones, un spa y un gato.", "Una porta verda a Gràcia, vuit habitacions, un spa i un gat."), "endins/index.html"),
]
CASES = [("complete-journey", ("The whole project", "El proyecto completo", "El projecte complet")), ("website", ("Website and booking", "La web y la reserva", "La web i la reserva")), ("identity", ("Identity", "La identidad", "La identitat")), ("before-arrival", ("Invitation and portal", "La invitación y el portal", "La invitació i el portal")), ("in-the-room", ("In the room", "En la habitación", "A l’habitació"))]
HUI = {"h": ("The three hotels", "Los tres hoteles", "Els tres hotels"), "p": ("Fictional hotels, designed to show how we work. Everything in them can be opened and tried.", "Son hoteles ficticios, diseñados para enseñar cómo trabajamos. Puedes abrir y probar cada parte.", "Són hotels ficticis, dissenyats per ensenyar com treballem. Pots obrir i provar cada part."),
       "web": ("Visit the website", "Visitar la web", "Visitar la web"), "how": ("How we made it", "Cómo lo hicimos", "Com ho vam fer"), "art": ("Articles", "Artículos", "Articles")}
HCSS = """<style>.hs{padding-bottom:var(--sec)}.hs .sh{margin-bottom:56px}.hs h2.t,.arts h2.t{font-size:clamp(40px,4.6vw,72px);line-height:1}.hs .sh p{margin-top:18px;max-width:46ch}
.ht{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:40px}.ho{scroll-margin-top:110px;display:flex;flex-direction:column}.ho .im{display:flex;align-items:center;aspect-ratio:4/3;overflow:hidden;margin-bottom:24px}.ho .im img{width:100%;height:auto}.ho .im.full img{height:100%;object-fit:cover}
.ho h3{font-size:clamp(34px,3vw,46px);line-height:1}.ho .lbl{margin-top:8px}.ho .d{margin:14px 0 22px;max-width:34ch}
.ho .vw{align-self:flex-start;display:inline-flex;align-items:center;gap:10px;min-height:48px;padding:0 26px;border-radius:999px;background:var(--wine);color:var(--cream);text-decoration:none;font:400 12px var(--sans);letter-spacing:.06em;text-transform:uppercase}.ho .vw::after{content:"→";font-size:14px}@media(hover:hover){.ho .vw:hover{background:var(--deep)}}
.ho h4{font:400 12px/1.4 var(--sans);letter-spacing:.08em;text-transform:uppercase;color:var(--taupe);margin:34px 0 8px}.ho ul{list-style:none;margin:0;padding:0}.ho li a{display:flex;justify-content:space-between;align-items:center;gap:16px;min-height:50px;border-top:1px solid var(--line);text-decoration:none;font:400 20px/1.2 var(--serif);color:var(--wine)}.ho li:last-child a{border-bottom:1px solid var(--line)}.ho li a::after{content:"→";font:400 14px var(--sans)}@media(hover:hover){.ho li a:hover{color:var(--rose)}}
.arts{scroll-margin-top:110px}.arts h2.t{margin-bottom:48px}.jmp{display:flex;flex-wrap:wrap;gap:10px;margin-top:32px}.jmp a{display:inline-flex;align-items:center;min-height:44px;padding:0 20px;border:1px solid var(--line);border-radius:999px;text-decoration:none;color:var(--wine);font:400 13px var(--sans)}@media(hover:hover){.jmp a:hover{background:var(--wine);color:var(--cream)}}
@media(max-width:860px){.ht{grid-template-columns:minmax(0,1fr);gap:96px}.ho{scroll-margin-top:130px}.hs .sh{margin-bottom:44px}}</style>"""
def hotels(posts):
    i = L.index(CUR); t = lambda k: HUI[k][i]; have = {p["slug"] for p in posts}; out = ""
    for slug, name, place, bg, img, desc, site in HOTELS:
        cs = "".join(f'<li><a href="case-{slug}-{k}.html">{n[i]}</a></li>' for k, n in CASES if f"case-{slug}-{k}" in have)
        how = f'<h4>{t("how")}</h4><ul>{cs}</ul>' if cs else ""  # cases appear as they are published
        out += f'<article class="ho" id="{slug}"><a class="im{" full" if img == "svc-web" else ""}" href="../{site}" style="background:{bg}" aria-label="{name}"><img src="../img/{img}{"-800" if img == "svc-web" else ""}.webp" alt=""></a><h3>{name}</h3><span class="lbl">{place}</span><p class="d">{desc[i]}</p><a class="vw" href="../{site}">{t("web")}</a>{how}</article>'
    return f'{HCSS}<section class="hs"><div class="wrap"><div class="sh"><h2 class="t">{t("h")}</h2><p>{t("p")}</p></div><div class="ht">{out}</div></div></section>'

def write(rel, html_en_paths, lang):
    """html is written with paths relative to blog/; move it into es/ or ca/ when needed."""
    h = html_en_paths if lang == "en" else relocate(html_en_paths, rel)
    h = finish(h, rel, lang)
    out = os.path.join(ROOT, path_for(rel, lang))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, "w", encoding="utf-8").write(h)

from build_i18n import localize_images

def main():
    global CUR
    posts = [json.load(open(f)) for f in glob.glob(os.path.join(ROOT, "blog/posts/*.json"))]
    posts = [p for p in posts if not p.get("draft")]  # drafts from the admin stay hidden
    for p in posts:  # bodies may be HTML or Markdown (written in the admin); Markdown leaves HTML untouched
        for l in L:
            if p.get("promo"): p[l]["body"] += "\n" + promo(l)
            p[l]["body"] = markdown.markdown(p[l]["body"], extensions=["md_in_html"]).replace("<strong>", "<b>").replace("</strong>", "</b>")
            if p["img"].startswith("/"): p["img"] = p["img"].lstrip("/")
            if p["img"].startswith("img/"): p["img"] = p["img"][4:]
    today = os.environ.get("BUILD_DATE") or datetime.date.today().isoformat()
    # Future-dated posts wait for their day. With "linked": true the page itself stays online meanwhile, without a date,
    # so links from the service pages keep working; it is not listed in the Journal, the feed or "More from the Journal".
    # "archived": true (the admin's Archivar button) does the same with no date to come back.
    listed = lambda p: p["date"] <= today and not p.get("archived")
    waiting = [p for p in posts if not listed(p) and p.get("linked")]
    posts = [p for p in posts if listed(p)]
    posts.sort(key=lambda p: (p["date"], p.get("order", 0)), reverse=True)
    for lang in L:
        CUR = lang
        # index
        url = BASE + url_path("blog/index.html", lang)
        s = head(f'{u("journal", lang)} · Enfora Studio', UI_JDESC[lang], url, posts[0]["img"] if posts else "wedding-sunset.jpg")
        s += header(True)
        s += f'<main><section class="jh"><div class="wrap"><span class="lbl">Enfora Studio</span><h1>{multi(lambda l:u("journal",l))}</h1><p class="gl">{multi(lambda l:u("jlead",l))}</p><nav class="jmp" aria-label="Journal"><a href="#articles">{HUI["art"][L.index(lang)]}</a>{"".join(f'<a href="#{h[0]}">{h[1]}</a>' for h in HOTELS)}</nav></div></section>'
        s += f'<section class="arts" id="articles"><div class="wrap"><h2 class="t">{HUI["art"][L.index(lang)]}</h2><div class="grid">' + "".join(card(p) for p in posts if p["cat"] != "case") + "</div></div></section>"
        s += hotels(posts)
        s += "</main>"
        s += foot()
        write("blog/index.html", s, lang)
        # posts
        for p in posts + waiting:
            shown = listed(p)
            e = p[lang]; rel = f"blog/{p['slug']}.html"; url = BASE + url_path(rel, lang)
            s = head(f'{e["title"]} · Enfora Journal', e["dek"], url, p["img"], date=p["date"] if shown else None)
            s += header(False)
            s += '<main><article><header class="ah"><div class="wrap">'
            s += multi(lambda l: f'<span class="lbl cat">{cat(p["cat"],l)}</span><span class="lbl">{fdate(p["date"],l) + " · " if shown else ""}{p["read"]} {u("min",l)}</span>', "div", "meta")
            s += multi(lambda l: p[l]["title"], "h1") + multi(lambda l: p[l]["dek"], "p", "dek")
            s += f'</div></header><figure class="hero-img{wide(p["img"])}"><img src="../img/{p["img"].replace('.jpg','.webp')}" alt="" fetchpriority="high"></figure>'
            s += multi(lambda l: p[l]["body"] if l == "en" else localize_images(p[l]["body"], l), "div", "body") + "</article>"
            fam = next((h[0] for h in HOTELS if p["slug"].startswith("case-" + h[0])), None)
            others = [q for q in posts if q is not p and (q["slug"].startswith(f"case-{fam}-") if fam else q["cat"] != "case")][:3]
            if others:
                s += f'<section class="more"><div class="wrap"><span class="lbl">{multi(lambda l:u("more",l))}</span><div class="grid">' + "".join(card(q) for q in others) + f'</div><a class="all" href="index.html">{multi(lambda l:u("all",l))} →</a></div></section>'
            s += "</main>" + foot()
            write(rel, s, lang)
    CUR = "en"
    # feed (English)
    items = "".join(f"<item><title>{html.escape(p['en']['title'])}</title><link>{BASE}blog/{p['slug']}.html</link><guid>{BASE}blog/{p['slug']}.html</guid><pubDate>{datetime.datetime.fromisoformat(p['date']).strftime('%a, %d %b %Y 08:00:00 +0000')}</pubDate><description>{html.escape(p['en']['dek'])}</description></item>" for p in posts)
    open(os.path.join(ROOT, "blog", "feed.xml"), "w").write(f'<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel><title>Enfora Journal</title><link>{BASE}blog/</link><description>Notes on design, brand and guests for extraordinary places.</description>{items}</channel></rss>')
    print(f"blog: {len(posts)} posts × {len(L)} languages")

UI_JDESC = {"en": "Notes on UX/UI, brand, SEO, GEO and AI for boutique hotels, villas, spas and wedding venues, with case studies of the Sol de Mar concept.",
            "es": "Notas sobre UX/UI, marca, SEO, GEO e IA para hoteles boutique, villas, spas y espacios de boda, con casos de estudio del concepto Sol de Mar.",
            "ca": "Notes sobre UX/UI, marca, SEO, GEO i IA per a hotels boutique, vil·les, spas i espais de casament, amb casos d'estudi del concepte Sol de Mar."}

def _seo():
    import sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import seo
    seo.run()

if __name__ == "__main__":
    # full build: blog, language versions of the main pages, then SEO
    import build
    build.run()
