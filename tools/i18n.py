"""Shared helpers for the static EN / ES / CA versions of the site.

English lives at the root (index.html, discover.html, blog/…), Spanish under es/ and Catalan under ca/,
with the same file names. Only the pages in localized() get language versions; everything else
(img/, js/, the Sol de Mar demo, invite.html, llms.txt…) stays at the root and is shared.
"""
import glob, os, posixpath, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LANGS = ["en", "es", "ca"]
MAIN = ["index.html", "discover.html", "desire.html", "book.html", "anticipate.html", "arrive.html",
        "presence.html", "brand-experience.html", "complete-journey.html", "2027/index.html"]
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
    if target.endswith("/") or path.endswith("/"):
        target = target.rstrip("/") + "/index.html"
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
    return f'<script id="i18n-init">{js}{click}</script>'

def finish(html, rel, lang):
    """Language switcher as links, CSS for them, <html lang>, init script. Idempotent."""
    html = LANG_ANY.sub(lambda m: '<div class="lang"' + (" " + m.group(1).strip() if m.group(1).strip() else "") + m.group(2) + ">", html)
    html = LANG_RE.sub(lambda m: switcher(rel, lang, m.group(1)), html)
    html = css_links(html)
    html = re.sub(r'<html lang="[a-z-]+"', f'<html lang="{lang}"', html, count=1)
    html = re.sub(r'<script id="i18n-init">.*?</script>\n?', "", html, flags=re.S)
    html = re.sub(r"(<meta charset=\"utf-8\">)", r"\1" + "\n" + init_script(rel, lang).replace("\\", "\\\\"), html, count=1)
    return html
