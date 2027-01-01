"""Shared helpers for the static EN / ES / CA versions of the site.

English lives at the root (index.html, discover.html, blog/…), Spanish under es/ and Catalan under ca/,
with the same file names. Only the pages in localized() get language versions; everything else
(img/, js/, the Sol de Mar demo, invite.html, llms.txt…) stays at the root and is shared.
"""
import glob, os, posixpath, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LANGS = ["en", "es", "ca"]
MAIN = ["index.html", "discover.html", "desire.html", "book.html", "anticipate.html", "arrive.html", "return.html",
        "presence.html", "brand-experience.html", "complete-journey.html",
        "legal.html", "privacy.html"]
NAMES = {"en": "English", "es": "Español", "ca": "Català"}

def localized():
    """English source paths (relative to the repo root) that exist in every language."""
    blog = sorted(os.path.relpath(p, ROOT).replace(os.sep, "/") for p in glob.glob(os.path.join(ROOT, "blog", "*.html")))
    return MAIN + blog

def path_for(rel, lang):
    """Repo path of a page in a language."""
    return rel if lang == "en" else f"{lang}/{rel}"

def url_path(rel, lang):
    """Public path (no file name for index pages)."""
    p = path_for(rel, lang)
    return p[: -len("index.html")] if p.endswith("index.html") else p

def href(from_rel, from_lang, to_rel, to_lang):
    """Relative link from one localized page to another."""
    src_dir = posixpath.dirname(path_for(from_rel, from_lang)) or "."
    target = url_path(to_rel, to_lang) or "./"
    rel = posixpath.relpath(target.rstrip("/") or ".", src_dir)
    if target.endswith("/") or target == "./":
        rel = (rel + "/") if rel != "." else "./"
    return rel

SKIP = re.compile(r"^(?:[a-z]+:|//|#|/|\?|\$|\{)", re.I)

def _shift(value, src_rel, loc):
    """Path for an attribute value once the page moves one folder deeper (es/, ca/)."""
    if not value or SKIP.match(value) or "${" in value:
        return value
    path, sep, rest = re.match(r"([^#?]*)([#?]?)(.*)", value).groups()
    if not path:
        return value
    target = posixpath.normpath(posixpath.join(posixpath.dirname(src_rel), path))
    if target == ".":  # the home page, linked as ./ or ../
        target = "index.html"
    elif path.endswith("/"):
        target = target + "/index.html"
    if target in loc or (target + "/index.html") in loc:
        return value  # same structure inside es/ and ca/
    return "../" + value

def relocate(html, src_rel):
    """Rewrite relative URLs so a page copied into es/ or ca/ still reaches shared files."""
    loc = set(localized())
    html = re.sub(r'\b(href|src|poster|action)="([^"]*)"', lambda m: f'{m.group(1)}="{_shift(m.group(2), src_rel, loc)}"', html)
    def srcset(m):
        parts = []
        for item in m.group(2).split(","):
            bits = item.strip().split(" ", 1)
            bits[0] = _shift(bits[0], src_rel, loc)
            parts.append(" ".join(bits))
        return f'{m.group(1)}="{", ".join(parts)}"'
    html = re.sub(r'\b(srcset)="([^"]*)"', srcset, html)
    html = re.sub(r"url\((['\"]?)([\w./-]+)\1\)", lambda m: f"url({m.group(1)}{_shift(m.group(2), src_rel, loc)}{m.group(1)})", html)
    html = html.replace("'invite.html'", "'../invite.html'")
    return html

def switcher(rel, lang, attrs=' role="group" aria-label="Language"'):
    links = []
    for l in LANGS:
        cur = ' aria-current="true"' if l == lang else ""
        links.append(f'<a href="{href(rel, lang, rel, l)}" hreflang="{l}" lang="{l}" data-hl="{l}" title="{NAMES[l]}"{cur}>{l.upper()}</a>')
    return f'<div class="lang"{attrs}>' + "".join(links) + "</div>"

LANG_RE = re.compile(r'<div class="lang"([^>]*)>.*?</div>', re.S)
LANG_ANY = re.compile(r'<div ([^>]*?)class="lang"([^>]*)>', re.S)

def css_links(html):
    html = html.replace(".lang button[aria-pressed=true]", ".lang :is(button[aria-pressed=true],a[aria-current])")
    html = html.replace('.lang button[aria-pressed="true"]', ".lang :is(button[aria-pressed=true],a[aria-current])")
    html = html.replace(".lang button", ".lang :is(button,a)")
    base = "<style>.lang a{display:inline-flex;align-items:center;justify-content:center;text-decoration:none}</style>"
    if base not in html:
        html = html.replace("</head>", base + "\n</head>", 1)
    return html

def init_script(rel, lang):
    """EN (x-default) sends people who chose ES/CA, or whose browser is in ES/CA, to their version.
    ES/CA remember their language so the shared Sol de Mar demo opens in it."""
    if lang == "en":
        alts = {l: href(rel, "en", rel, l) for l in ("es", "ca")}
        js = ("(function(){try{var s=localStorage.getItem('enfora-lang');if(!s){var n=(navigator.language||'').toLowerCase();"
              "s=n.indexOf('ca')===0?'ca':n.indexOf('es')===0?'es':''}var a=" + str(alts).replace(" ", "") +
              ";if(a[s])location.replace(a[s]+location.hash)}catch(e){}})();")
    else:
        js = f"try{{localStorage.setItem('enfora-lang','{lang}');localStorage.setItem('soldemar-lang','{lang}')}}catch(e){{}}"
    click = ("document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('[data-hl]');"
             "if(a){try{localStorage.setItem('enfora-lang',a.dataset.hl);localStorage.setItem('soldemar-lang',a.dataset.hl)}catch(_){}}});")
    anchor = ("(function(){function t(h){try{return h&&h.length>1?document.getElementById(decodeURIComponent(h.slice(1))):null}catch(e){return null}}"
              "function fix(el){if(el)el.scrollIntoView({block:'start',behavior:'auto'})}"
              "if(location.hash){addEventListener('load',function(){var el=t(location.hash);fix(el);setTimeout(function(){fix(el)},500);setTimeout(function(){fix(el)},1300)})}"
              "document.addEventListener('click',function(e){if(e.defaultPrevented||e.button||e.metaKey||e.ctrlKey)return;var a=e.target.closest&&e.target.closest('a[href*=\"#\"]');if(!a)return;"
              "var u=new URL(a.href,location.href);if(u.pathname!==location.pathname)return;var el=t(u.hash);if(!el)return;"
              "e.preventDefault();history.pushState(null,'',u.hash);el.scrollIntoView({block:'start',behavior:'smooth'});"
              "setTimeout(function(){fix(el)},900);setTimeout(function(){fix(el)},1600)})})();")
    return f'<script id="i18n-init">{js}{click}{anchor}</script>'


FT = {"en": ("Frequently asked questions", "Contact", "Barcelona · Working remotely", "Footer", "Social", "Legal notice", "Privacy", "Cookies"),
      "es": ("Preguntas frecuentes", "Contacto", "Barcelona · Trabajamos en remoto", "Pie de página", "Redes", "Aviso legal", "Privacidad", "Cookies"),
      "ca": ("Preguntes freqüents", "Contacte", "Barcelona · Treballem en remot", "Peu de pàgina", "Xarxes", "Avís legal", "Privacitat", "Galetes")}

# One menu for the whole site (home, services, step pages, legal pages and Journal)
NAV = {"en": ("Services", "Selected work", "How we work", "Studio", "Journal", "Free website review", "Main", "Menu"),
       "es": ("Servicios", "Proyectos", "Cómo trabajamos", "Estudio", "Journal", "Revisión gratuita", "Principal", "Menú"),
       "ca": ("Serveis", "Projectes", "Com treballem", "Estudi", "Journal", "Revisió gratuïta", "Principal", "Menú")}
SERVICE_PAGES = {"discover.html", "desire.html", "book.html", "anticipate.html", "arrive.html", "return.html",
                 "presence.html", "brand-experience.html", "complete-journey.html"}

def nav_links(rel, lang):
    t = NAV[lang]
    h = "" if rel == "index.html" else href(rel, lang, "index.html", lang)
    cur = lambda on: ' aria-current="page"' if on else ""
    return (f'<a href="{h}#services"{cur(rel in SERVICE_PAGES)}>{t[0]}</a><a href="{h}#work">{t[1]}</a>'
            f'<a href="{h}#process">{t[2]}</a><a href="{h}#studio">{t[3]}</a>'
            f'<a href="{href(rel, lang, "blog/index.html", lang)}"{cur(rel == "blog/index.html")}>{t[4]}</a><a class="nav-cta" href="{h}#audit">{t[5]}</a>')

HEADER_CSS = """<style id="eh-css">.nav-cta{display:inline-flex!important;align-items:center;min-height:40px;padding:0 20px!important;border:1px solid currentColor;border-radius:999px;opacity:1!important;white-space:nowrap;transition:background .3s,color .3s}
.top#top nav a:not(.nav-cta){white-space:nowrap}.top#top .ln .lang{margin-left:0}
@media(min-width:861px) and (max-width:1180px){.top#top nav{gap:18px;letter-spacing:0;font-size:11.5px}.top#top .nav-cta{padding:0 14px!important}.top#top .lang a{min-width:28px}}
@media(max-width:860px){.top#top.open .ln a.nav-cta{font:400 12px var(--sans,"DM Mono",monospace)!important;letter-spacing:.06em;text-transform:uppercase;min-height:52px;padding:0 32px!important;margin-top:24px!important;background:var(--wine,#681E30);color:var(--cream,#F5E9DA);border-color:var(--wine,#681E30)}}
/* the header takes the colour of the section under it */
.top#top{background:var(--hbg,transparent);box-shadow:none;transition:background .3s,color .3s}.eh{position:fixed;inset:0 0 auto;z-index:20;background:var(--hbg,var(--cream,#F5E9DA));color:var(--wine,#681E30);transition:background .3s,color .3s}
.eh.dk{color:var(--cream,#F5E9DA)}.eh .lg-c,.eh.dk:not(.open) .lg-w{display:none}.eh.dk:not(.open) .lg-c{display:block}.eh.open{background:var(--cream,#F5E9DA);color:var(--wine,#681E30)}
.eh .wrap{display:flex;align-items:center;gap:32px;height:80px;max-width:none}.eh .wrap>a img{height:36px;width:auto}
.eh nav{display:flex;align-items:center;gap:28px;margin-left:auto;font:400 12px var(--sans,"DM Mono",monospace);letter-spacing:.04em;text-transform:uppercase}
.eh nav a{color:inherit;text-decoration:none;white-space:nowrap;padding:8px 0;opacity:.9}.eh nav a[aria-current]{opacity:1;text-decoration:underline;text-underline-offset:6px}.eh nav a:hover{opacity:1}
@media(hover:hover){.eh .nav-cta:hover{background:var(--wine,#681E30);color:var(--cream,#F5E9DA)!important}.eh.dk .nav-cta:hover,.top#top:not(.light) .nav-cta:hover{background:var(--cream,#F5E9DA);color:var(--wine,#681E30)!important}}
.eh .lang a{color:inherit;opacity:.75}.eh .lang a[aria-current]{opacity:1;text-decoration:underline;text-underline-offset:6px}
.eh .mnu{display:none;background:none;border:0;padding:0;color:inherit;width:44px;height:44px;cursor:pointer}
@media(min-width:861px) and (max-width:1180px){.eh .wrap{gap:18px}.eh nav{gap:18px;letter-spacing:0;font-size:11.5px}.eh .nav-cta{padding:0 14px!important}.eh .lang a{min-width:28px}}
@media(max-width:860px){.eh .wrap{justify-content:space-between}.eh .mnu{display:block}
.eh .mnu path{transition:transform .35s ease;transform-origin:12px 12px;stroke-linecap:round}.eh.open .mnu .m1{transform:translateY(5px) rotate(45deg) scaleX(.78)}.eh.open .mnu .m2{transform:translateY(-5px) rotate(-45deg) scaleX(.78)}
.eh:not(.open) nav,.eh:not(.open) .lang{display:none}.eh.open{bottom:0}
.eh.open nav{position:fixed;left:0;right:0;top:80px;bottom:0;flex-direction:column;align-items:flex-start;gap:0;margin:0;padding:24px var(--pad,24px) 104px;overflow-y:auto;background:var(--cream,#F5E9DA)}
.eh.open nav a:not(.nav-cta){font:400 40px/1.1 var(--serif,Georgia,serif);letter-spacing:0;text-transform:none;padding:7px 0;opacity:1}.eh.open nav a[aria-current]{font-style:italic;color:var(--rose,#A64C54);text-decoration:none}
.eh.open .nav-cta{min-height:52px;padding:0 32px!important;margin-top:24px;background:var(--wine,#681E30);color:var(--cream,#F5E9DA)!important;border-color:var(--wine,#681E30)}
.eh.open .lang{position:fixed;left:var(--pad,24px);bottom:calc(24px + env(safe-area-inset-bottom));z-index:1;gap:30px}.eh.open .lang a{font:400 26px var(--serif);text-transform:none;letter-spacing:.04em;min-width:0;padding:0}}</style>"""
MENU_JS = """<script id="eh-js">(()=>{const t=document.querySelector('.eh');if(!t)return;const b=t.querySelector('.mnu'),set=o=>{t.classList.toggle('open',o);b.setAttribute('aria-expanded',o);document.documentElement.style.overflow=o?'hidden':''};b.addEventListener('click',()=>set(!t.classList.contains('open')));t.querySelector('nav').addEventListener('click',e=>{if(e.target.closest('a'))set(false)});addEventListener('keydown',e=>{if(e.key==='Escape'&&t.classList.contains('open')){set(false);b.focus()}});matchMedia('(min-width:861px)').addEventListener('change',()=>set(false));addEventListener('pageshow',()=>set(false))})()</script>"""

COLOR_JS = """<script id="eh-color">(()=>{const h=document.querySelector('.eh,.top');if(!h)return;const clear=c=>!c||c==='transparent'||/^rgba\\(.*, ?0\\)$/.test(c),five=[...document.querySelectorAll('#five .pg')];
const under=()=>{const y=h.querySelector('.wrap').offsetHeight,f=document.getElementById('five');if(f){const r=f.getBoundingClientRect();if(r.top<=y&&r.bottom>y+2){const tb=parseFloat(getComputedStyle(f).getPropertyValue('--tb'))||0;let p=five[0];five.forEach((e,i)=>{if(e.getBoundingClientRect().top<=y+(i+1)*tb+2)p=e});for(let e=p;e;e=e.parentElement){const c=getComputedStyle(e).backgroundColor;if(!clear(c))return c}}}
for(const e of document.elementsFromPoint(innerWidth/2,y+2)){if(h.contains(e)||e.offsetWidth<innerWidth*.98||e.closest('figure,dialog,.ec'))continue;const c=getComputedStyle(e).backgroundColor;if(!clear(c))return c}return getComputedStyle(document.body).backgroundColor};
const paint=()=>{if(h.classList.contains('open'))return;const c=under(),m=(c.match(/[\\d.]+/g)||[255,255,255]).map(Number),dk=(.299*m[0]+.587*m[1]+.114*m[2])/255<.5;h.style.setProperty('--hbg',c);h.classList.toggle('dk',dk);h.classList.toggle('light',!dk)};
let r=0;const go=()=>{r=r||requestAnimationFrame(()=>{r=0;paint()})};addEventListener('scroll',go,{passive:true});addEventListener('resize',go);addEventListener('load',go);document.addEventListener('click',()=>{go();setTimeout(go,600)});paint()})()</script>"""

HOME_NAV_RE = re.compile(r'(<span class="ln" id="ln">).*?(<div class="lang")', re.S)
HEADER_RE = re.compile(r'<header class="(?:top|eh)">.*?</header>', re.S)

def header(rel, lang):
    t = NAV[lang]
    up = "../" * path_for(rel, lang).count("/")
    return (f'<header class="eh"><div class="wrap"><a href="{href(rel, lang, "index.html", lang)}" aria-label="Enfora Studio"><img class="lg-w" src="{up}img/logo.svg" alt="Enfora Studio" width="88" height="36"><img class="lg-c" src="{up}img/logo-cream.svg" alt="Enfora Studio" width="88" height="36"></a>'
            f'<nav aria-label="{t[6]}">{nav_links(rel, lang)}</nav>{switcher(rel, lang)}'
            f'<button class="mnu" type="button" aria-expanded="false" aria-label="{t[7]}"><svg width="24" height="24" viewBox="0 0 24 24" aria-hidden="true"><path class="m1" d="M0 7h24" stroke="currentColor" stroke-width="1.4"></path><path class="m2" d="M0 17h24" stroke="currentColor" stroke-width="1.4"></path></svg></button></div></header>')

def site_header(html, rel, lang):
    """The same menu on every page. The home keeps its own header, which changes colour as it scrolls. Idempotent."""
    html = re.sub(r'<style id="eh-css">.*?</style>\n?', "", html, flags=re.S)
    html = re.sub(r'<script id="eh-(?:js|color)">.*?</script>\n?', "", html, flags=re.S)
    html = html.replace("</head>", HEADER_CSS + "\n</head>", 1)
    html = html.replace("</body>", COLOR_JS + "\n</body>", 1)
    if rel == "index.html":
        return HOME_NAV_RE.sub(lambda m: m.group(1) + nav_links(rel, lang) + m.group(2), html, count=1)
    html = HEADER_RE.sub(lambda m: header(rel, lang), html, count=1)
    return html.replace("</body>", MENU_JS + "\n</body>", 1)

FOOTER_CSS = """<style id="ef-css">footer.ef{position:relative;z-index:2;background:var(--deep,#4A1422);color:var(--cream,#F5E9DA);padding:80px 0 48px;font:400 12px/1.6 var(--sans,"DM Mono",monospace)}
footer.ef .wrap{display:grid!important;grid-template-columns:1fr auto;gap:28px 48px!important;align-items:center;justify-content:normal;max-width:calc(var(--max,1200px) + 2*var(--pad,24px));margin:0 auto;padding:0 var(--pad,24px)}
footer.ef .wrap>img{height:36px;width:auto;margin:0}footer.ef nav.fs{grid-column:1;grid-row:2}footer.ef .lang{grid-column:2;grid-row:2;justify-self:end}
footer.ef nav{display:flex;flex-wrap:wrap;gap:32px;font-size:12px;text-transform:uppercase;letter-spacing:.04em}
footer.ef a{color:inherit;text-decoration:none;opacity:.85}footer.ef a:hover{opacity:1}
footer.ef .lang{color:var(--cream,#F5E9DA);margin:0 -8px 0 0!important}footer.ef .lang a{color:var(--cream,#F5E9DA);opacity:.55;font:500 12px var(--sans,"DM Mono",monospace);letter-spacing:.12em;min-width:36px;min-height:44px;text-transform:uppercase}footer.ef .lang a[aria-current]{opacity:1;text-decoration:underline;text-underline-offset:6px}
footer.ef nav a{text-transform:inherit;letter-spacing:inherit;font:inherit}
footer.ef nav.fj{grid-column:1/-1;gap:12px 28px;text-transform:none;letter-spacing:0;align-items:baseline}footer.ef .fj span{font:italic 400 20px/1.2 var(--serif,Georgia,serif);margin-right:8px}
footer.ef .copy{grid-column:1/-1;display:flex;justify-content:space-between;flex-wrap:wrap;gap:12px;border-top:1px solid rgba(245,233,218,.18);padding-top:24px;margin:0;font-size:13px;opacity:.7}
@media(max-width:860px){footer.ef .wrap{display:flex!important;flex-wrap:wrap;align-items:center;gap:0!important}
footer.ef .wrap>img{flex-basis:100%;max-width:max-content;margin-bottom:40px}
footer.ef nav.fn{flex-basis:100%;flex-direction:column;align-items:flex-start;gap:0!important;text-transform:none;letter-spacing:0;font:400 28px/1.15 var(--serif,Georgia,serif)}
footer.ef nav.fn a{padding:6px 0;opacity:1}
footer.ef nav.fs{flex-basis:100%;margin:32px 0 0;gap:0 24px!important;font-size:12px}footer.ef nav.fs a{padding:12px 0}
footer.ef nav.fj{flex-basis:100%;margin-top:24px;display:grid;grid-template-columns:repeat(3,max-content);gap:0 28px!important}footer.ef .fj span{grid-column:1/-1;margin:0 0 4px}footer.ef nav.fj a{padding:8px 0}
footer.ef .lang{margin:16px 0 0 -8px!important}
footer.ef .copy{flex-basis:100%;margin-top:24px;flex-direction:column;gap:4px!important;font-size:12px}}
footer.ef .copy a{opacity:1;text-decoration:underline;text-underline-offset:4px}footer.ef .copy{opacity:.85}
.top nav a:not([aria-current]){opacity:.78!important}.top .lang :is(button,a):not([aria-current]){opacity:.75!important}footer.ef .lang a:not([aria-current]){opacity:.8}[data-k="nx"]{opacity:1!important}</style>"""

# the six steps of the guest keep their own pages; the footer is the way in from any page
STEPS = ["discover", "desire", "book", "anticipate", "arrive", "return"]
JOURNEY = {"en": ("Your guest’s journey", "Discover", "Desire", "Book", "Anticipate", "Arrive", "Return"),
           "es": ("El viaje de tu huésped", "Descubre", "Desea", "Reserva", "Anticipa", "Llega", "Vuelve"),
           "ca": ("El viatge del teu hoste", "Descobreix", "Desitja", "Reserva", "Anticipa", "Arriba", "Torna")}

def footer(rel, lang):
    t, n = FT[lang], NAV[lang]
    journey = "".join(f'<a href="{href(rel, lang, s + ".html", lang)}">{x}</a>' for s, x in zip(STEPS, JOURNEY[lang][1:]))
    up = "../" * path_for(rel, lang).count("/")
    h = "" if rel == "index.html" else href(rel, lang, "index.html", lang)
    return (f'<footer class="ef"><div class="wrap"><img src="{up}img/logo-cream.svg" alt="Enfora Studio" width="88" height="36">'
            f'<nav class="fn" aria-label="{t[3]}"><a href="{h}#services">{n[0]}</a><a href="{h}#work">{n[1]}</a><a href="{h}#process">{n[2]}</a>'
            f'<a href="{h}#studio">{n[3]}</a><a href="{href(rel, lang, "blog/index.html", lang)}">{n[4]}</a><a href="{h}#audit">{t[1]}</a></nav>'
            f'<nav class="fs" aria-label="{t[4]}"><a href="{h}#faq">{t[0]}</a><a href="/livingreport/">Living Report</a><a href="https://www.instagram.com/enforastudio/">Instagram</a><a href="https://www.linkedin.com/in/martinasoles/">LinkedIn</a></nav>'
            f'<nav class="fj" aria-label="{JOURNEY[lang][0]}"><span aria-hidden="true">{JOURNEY[lang][0]}</span>{journey}</nav>'
            f'{switcher(rel, lang)}<div class="copy"><span>© 2027 Enfora Studio</span><span>{t[2]}</span><span class="lg"><a href="{href(rel, lang, 'legal.html', lang)}">{t[5]}</a> · <a href="{href(rel, lang, 'privacy.html', lang)}">{t[6]}</a> · <a href="#" data-consent-open>{t[7]}</a></span></div></div></footer>')

FOOTER_RE = re.compile(r"<footer\b.*?</footer>", re.S)

PRELOAD = ["instrument-serif-latin-400-normal", "instrument-serif-latin-400-italic", "dm-mono-latin-400-normal"]

def preload_fonts(html, rel, lang):
    """Preload the three faces seen above the fold, so text does not jump when fonts arrive."""
    html = re.sub(r'<link rel="preload" href="[^"]*fonts/files/[^"]*"[^>]*>\n?', "", html)
    up = "../" * path_for(rel, lang).count("/")
    tags = "".join(f'<link rel="preload" href="{up}fonts/files/{f}.woff2" as="font" type="font/woff2" crossorigin>\n' for f in PRELOAD)
    return re.sub(r'(<link href="[^"]*fonts/fonts\.css" rel="stylesheet">)', tags.replace("\\", "\\\\") + r"\1", html, count=1)

def finish(html, rel, lang):
    """Language switcher as links, CSS for them, <html lang>, init script. Idempotent."""
    html = LANG_ANY.sub(lambda m: '<div class="lang"' + (" " + m.group(1).strip() if m.group(1).strip() else "") + m.group(2) + ">", html)
    html = site_header(html, rel, lang)
    html = LANG_RE.sub(lambda m: switcher(rel, lang, m.group(1)), html)
    html = FOOTER_RE.sub(lambda m: footer(rel, lang), html, count=1)
    html = re.sub(r'<style id="ef-css">.*?</style>\n?', "", html, flags=re.S)
    html = html.replace("</head>", FOOTER_CSS + "\n</head>", 1)
    html = css_links(html)
    html = preload_fonts(html, rel, lang)
    # solid header: the translucent blur showed smudges of the photos underneath
    html = re.sub(r"color-mix\(in srgb,(var\(--[a-z]+\)) \d+%,transparent\);backdrop-filter:blur\(\d+px\);-webkit-backdrop-filter:blur\(\d+px\)", r"\1", html)
    html = re.sub(r'<html lang="[a-z-]+"', f'<html lang="{lang}"', html, count=1)
    html = re.sub(r'<script id="i18n-init">.*?</script>\n?', "", html, flags=re.S)
    html = re.sub(r'<script id="consent" [^>]*></script>\n?', "", html)
    up = "../" * path_for(rel, lang).count("/")
    html = html.replace("</head>", f'<script id="consent" src="{up}js/consent.js" data-privacy="{href(rel, lang, "privacy.html", lang)}" defer></script>\n</head>', 1)
    html = re.sub(r"(<meta charset=\"utf-8\">)", r"\1" + "\n" + init_script(rel, lang).replace("\\", "\\\\"), html, count=1)
    return html
