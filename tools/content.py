#!/usr/bin/env python3
"""Editable content for the admin panel (admin/, Sveltia CMS).

content/pages/<page>.json  texts (by data-k key, EN/ES/CA) and images (by data-ci id) of each main page
content/theme.json         colours, fonts and type sizes shared by the whole site

  python3 tools/content.py export   # read the current pages into content/ (first time, or to resync)
  python3 tools/content.py apply    # write content/ back into the English pages and the ES/CA dictionaries
  python3 tools/content.py theme    # inject content/theme.json into every built page (run after build)

tools/build.py runs apply before the build and theme after it. The GitHub Action runs build.py on every
change made from the admin, so edits go live by themselves.
"""
import glob, html as H, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from i18n import ROOT

PAGES = {
    "index.html": "Home",
    "services.html": "Servicios",
    "discover.html": "Descubrir",
    "desire.html": "Desear",
    "book.html": "Reservar",
    "anticipate.html": "Anticipar",
    "arrive.html": "Llegar",
    "return.html": "Volver",
    "presence.html": "Presencia digital",
    "brand-experience.html": "Marca y experiencia digital",
    "complete-journey.html": "El viaje completo",
}
CDIR = os.path.join(ROOT, "content", "pages")
BDIR = os.path.join(ROOT, "content", ".base")  # last state written back from the pages; only differences get applied
MARK_A, MARK_B = "/*cms:start*/", "/*cms:end*/"

def name(rel): return rel[:-5]
def read(p): return open(p, encoding="utf-8").read()
def write(p, s): open(p, "w", encoding="utf-8").write(s)

def el_re(key):
    # element carrying data-k="key": captures opening tag, inner html, closing tag (no same-name nesting)
    return re.compile(r'(<(\w+)\b[^>]*\sdata-k="' + re.escape(key) + r'"[^>]*>)(.*?)(</\2>)', re.S)

def body_of(s):
    i = s.find("<body"); return s[i:]

def tag_images(s):
    """Give every content image (img/*.webp|jpg) a stable data-ci id, once."""
    n = [0]
    used = set(re.findall(r'data-ci="(\w+)"', s))
    def f(m):
        tag = m.group(0)
        if "data-ci=" in tag or not re.search(r'src="img/[^"]+\.(?:webp|jpg)"', tag):
            return tag
        while True:
            n[0] += 1
            cid = f"i{n[0]}"
            if cid not in used: break
        used.add(cid)
        return tag.replace("<img ", f'<img data-ci="{cid}" ', 1)
    i = s.find("<body")
    return s[:i] + re.sub(r"<img [^>]*>", f, s[i:])

def export():
    from build_i18n import dictionaries
    dicts = dictionaries()
    os.makedirs(CDIR, exist_ok=True)
    for rel, label in PAGES.items():
        p = os.path.join(ROOT, rel)
        s = tag_images(read(p)); write(p, s)
        b = body_of(s)
        keys = []
        for k in re.findall(r'\sdata-k="([\w-]+)"', b):
            if k not in keys: keys.append(k)
        texts = []
        for k in keys:
            m = el_re(k).search(b)
            if not m: continue
            en = m.group(3).strip()
            texts.append({"key": k, "en": en, "es": dicts[rel]["es"].get(k, en), "ca": dicts[rel]["ca"].get(k, en)})
        images = []
        for tag in re.findall(r'<img [^>]*data-ci="\w+"[^>]*>', b):
            cid = re.search(r'data-ci="(\w+)"', tag).group(1)
            src = re.search(r'src="([^"]+)"', tag).group(1)
            alt = H.unescape((re.search(r'alt="([^"]*)"', tag) or [None, ""])[1])
            images.append({"id": cid, "src": src, "alt": alt})
        out = json.dumps({"title": label, "file": rel, "texts": texts, "images": images}, ensure_ascii=False, indent=2) + "\n"
        write(os.path.join(CDIR, name(rel) + ".json"), out)
        os.makedirs(BDIR, exist_ok=True); write(os.path.join(BDIR, name(rel) + ".json"), out)
    print(f"content: exported {len(PAGES)} pages")

def variants(src):
    """For an uploaded image, make the web versions (webp + 800 px) and return (src, srcset, w, h)."""
    from PIL import Image
    path = os.path.join(ROOT, src)
    if not os.path.exists(path): return src, None, None, None
    base, ext = os.path.splitext(src)
    im = Image.open(path); im = im.convert("RGB") if im.mode not in ("RGB",) else im
    if im.width > 1600:
        im = im.resize((1600, round(im.height * 1600 / im.width)), Image.LANCZOS)
    w, h = im.size
    webp = base + ".webp"
    if ext.lower() != ".webp" or not os.path.exists(os.path.join(ROOT, webp)):
        im.save(os.path.join(ROOT, webp), quality=82)
    if w > 900:
        im.resize((800, round(h * 800 / w)), Image.LANCZOS).save(os.path.join(ROOT, base + "-800.webp"), quality=80)
        return webp, f"{base}-800.webp 800w, {webp} {w}w", w, h
    return webp, None, w, h

def blog_images():
    """Journal covers uploaded in the admin: make the .jpg / .webp / -800.webp set the Journal expects."""
    from PIL import Image
    for f in glob.glob(os.path.join(ROOT, "blog", "posts", "*.json")):
        p = json.load(open(f, encoding="utf-8")); img = (p.get("img") or "").lstrip("/")
        if img.startswith("img/"): img = img[4:]
        if not img.startswith("uploads/"):
            continue
        base, ext = os.path.splitext(img)
        src = os.path.join(ROOT, "img", img)
        jpg = os.path.join(ROOT, "img", base + ".jpg")
        if os.path.exists(src) and not os.path.exists(os.path.join(ROOT, "img", base + "-800.webp")):
            im = Image.open(src).convert("RGB")
            if im.width > 1800: im = im.resize((1800, round(im.height * 1800 / im.width)), Image.LANCZOS)
            if not os.path.exists(jpg): im.save(jpg, quality=86)
            im.save(os.path.join(ROOT, "img", base + ".webp"), quality=84)
            im.resize((800, round(im.height * 800 / im.width)), Image.LANCZOS).save(os.path.join(ROOT, "img", base + "-800.webp"), quality=80)
        if p.get("img") != base + ".jpg":
            p["img"] = base + ".jpg"
            write(f, json.dumps(p, ensure_ascii=False, indent=2) + "\n")

def apply():
    blog_images()
    changed = 0
    for rel in PAGES:
        cp = os.path.join(CDIR, name(rel) + ".json")
        if not os.path.exists(cp): continue
        c = json.load(open(cp, encoding="utf-8"))
        bp = os.path.join(BDIR, name(rel) + ".json")
        base = json.load(open(bp, encoding="utf-8")) if os.path.exists(bp) else {"texts": [], "images": []}
        bt = {t["key"]: t for t in base.get("texts", [])}
        bi = {i["id"]: i for i in base.get("images", [])}
        c["texts"] = [t for t in c.get("texts", []) if bt.get(t["key"]) != t]
        c["images"] = [i for i in c.get("images", []) if bi.get(i["id"]) != i]
        p = os.path.join(ROOT, rel); s = read(p); orig = s
        i = s.find("<body"); head, b = s[:i], s[i:]
        for t in c.get("texts", []):
            rx = el_re(t["key"])
            new = (t.get("en") or "").strip()
            b = rx.sub(lambda m: m.group(1) + new + m.group(4) if m.group(3).strip() != new else m.group(0), b)
        for im in c.get("images", []):
            rx = re.compile(r'<img [^>]*data-ci="' + re.escape(im["id"]) + r'"[^>]*>')
            m = rx.search(b)
            if not m: continue
            tag = m.group(0); src = (im.get("src") or "").lstrip("/")
            cur = re.search(r'src="([^"]+)"', tag).group(1)
            if src and os.path.splitext(src)[0] != os.path.splitext(cur)[0]:
                nsrc, srcset, w, h = variants(src) if src.startswith("img/uploads/") else (src, None, None, None)
                tag2 = re.sub(r'src="[^"]*"', f'src="{nsrc}"', tag, count=1)
                tag2 = re.sub(r'\ssrcset="[^"]*"', "", tag2)
                if srcset: tag2 = tag2.replace(f'src="{nsrc}"', f'src="{nsrc}" srcset="{srcset}"', 1)
                if w: tag2 = re.sub(r'width="\d+"', f'width="{w}"', tag2); tag2 = re.sub(r'height="\d+"', f'height="{h}"', tag2)
                b = b.replace(tag, tag2); tag = tag2
            alt = im.get("alt")
            if alt is not None:
                tag2 = re.sub(r'alt="[^"]*"', 'alt="' + H.escape(alt, quote=True) + '"', tag, count=1)
                b = b.replace(tag, tag2); tag = tag2
            pos = im.get("pos")
            if pos and re.fullmatch(r"\d{1,3}% \d{1,3}%", pos):
                # framing chosen in the admin: which part of the photo stays visible when it is cropped
                st = re.search(r'\sstyle="([^"]*)"', tag)
                rest = re.sub(r"object-position:[^;]*;?", "", st.group(1)).strip() if st else ""
                newst = (rest + (";" if rest and not rest.endswith(";") else "") + "object-position:" + pos)
                tag2 = re.sub(r'\sstyle="[^"]*"', f' style="{newst}"', tag, count=1) if st else tag.replace("<img ", f'<img style="{newst}" ', 1)
                b = b.replace(tag, tag2); tag = tag2
        # sections hidden from the admin (content JSON "hidden": [section ids])
        hidden = set(json.load(open(cp, encoding="utf-8")).get("hidden") or [])
        b = re.sub(r'(<section\b[^>]*?)\sdata-off(?:="")?', r"\1", b)
        for sid in hidden:
            b = re.sub(r'(<section\b[^>]*\sid="' + re.escape(sid) + r'")', r"\1 data-off", b, count=1)
        if "cms-off" not in head:
            head = head.replace("</head>", '<style id="cms-off">[data-off]{display:none!important}</style>\n</head>', 1)
        # ES / CA: one override block, applied last
        old = re.search(re.escape(MARK_A) + r"Object.assign\(ES,(.*?)\);Object.assign\(CA,(.*?)\);" + re.escape(MARK_B), b, re.S)
        es, ca = (json.loads(old.group(1)), json.loads(old.group(2))) if old else ({}, {})
        es.update({t["key"]: t["es"] for t in c.get("texts", []) if t.get("es") and t["es"] != bt.get(t["key"], {}).get("es")})
        ca.update({t["key"]: t["ca"] for t in c.get("texts", []) if t.get("ca") and t["ca"] != bt.get(t["key"], {}).get("ca")})
        if not es and not ca and not old:
            s = head + b
            if s != orig: write(p, s); changed += 1
            continue
        block = MARK_A + "Object.assign(ES," + json.dumps(es, ensure_ascii=False) + ");Object.assign(CA," + json.dumps(ca, ensure_ascii=False) + ");" + MARK_B
        b = re.sub(re.escape(MARK_A) + r".*?" + re.escape(MARK_B) + r"\n?", "", b, flags=re.S)
        if "\nfunction setLang(l){" in b:
            b = b.replace("\nfunction setLang(l){", "\n" + block + "\nfunction setLang(l){", 1)
        s = head + b
        if s != orig: write(p, s); changed += 1
    print(f"content: applied ({changed} pages changed)")

FONTS = {
    "Instrument Serif": '"Instrument Serif",Georgia,serif',
    "Cormorant Garamond": '"Cormorant Garamond",Georgia,serif',
    "Gilda Display": '"Gilda Display",Georgia,serif',
    "DM Mono": '"DM Mono",ui-monospace,monospace',
    "Karla": 'Karla,system-ui,sans-serif',
}

# Google Fonts offered in the admin (Branding). The build downloads them once into fonts/g/ and serves
# them from the site itself, so visitors never load anything from Google.
GOOGLE = {
    # titles
    "Playfair Display": "serif", "DM Serif Display": "serif", "Fraunces": "serif", "Libre Caslon Display": "serif",
    "Bodoni Moda": "serif", "EB Garamond": "serif", "Italiana": "serif", "Marcellus": "serif", "Newsreader": "serif",
    "Cormorant": "serif", "Young Serif": "serif", "Gloock": "serif",
    # text
    "Inter": "sans", "DM Sans": "sans", "Work Sans": "sans", "Manrope": "sans", "Jost": "sans", "Outfit": "sans",
    "Figtree": "sans", "IBM Plex Mono": "mono", "Space Mono": "mono", "JetBrains Mono": "mono", "Lora": "serif", "Source Serif 4": "serif",
}
FALLBACK = {"serif": "Georgia,serif", "sans": "system-ui,sans-serif", "mono": "ui-monospace,monospace"}

def gfont(name):
    """Self-host a Google font (latin subset) and return its @font-face css, or '' if it can't be fetched."""
    import urllib.request
    slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    cache = os.path.join(ROOT, "fonts", "g", slug + ".css")
    if os.path.exists(cache): return read(cache)
    ua = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"}
    fam = name.replace(" ", "+")
    css = ""
    for spec in (":ital,wght@0,300;0,400;0,500;1,400", ":ital,wght@0,400;1,400", ":wght@300;400;500", ""):
        try:
            css = urllib.request.urlopen(urllib.request.Request(f"https://fonts.googleapis.com/css2?family={fam}{spec}&display=swap", headers=ua), timeout=20).read().decode()
            break
        except Exception:
            continue
    if not css: return ""
    blocks = re.findall(r"/\* latin \*/\s*(@font-face\s*{.*?})", css, re.S) or re.findall(r"(@font-face\s*{.*?})", css, re.S)
    os.makedirs(os.path.join(ROOT, "fonts", "g", slug), exist_ok=True)
    out = []
    for i, b in enumerate(blocks):
        m = re.search(r"url\((https://[^)]+)\)", b)
        if not m: continue
        fn = f"{i}.woff2"
        data = urllib.request.urlopen(urllib.request.Request(m.group(1), headers=ua), timeout=30).read()
        open(os.path.join(ROOT, "fonts", "g", slug, fn), "wb").write(data)
        out.append(b.replace(m.group(1), f"/fonts/g/{slug}/{fn}"))
    res = "\n".join(out)
    if res: write(cache, res)
    return res

def font_var(name, role):
    if name in FONTS: return FONTS[name], ""
    if name in GOOGLE:
        face = gfont(name)
        if face: return f'"{name}",' + FALLBACK[GOOGLE[name]], face
    return None, ""

def theme():
    tp = os.path.join(ROOT, "content", "theme.json")
    if not os.path.exists(tp): return
    t = json.load(open(tp, encoding="utf-8"))
    css = []
    for k, v in (t.get("colors") or {}).items():
        if v: css.append(f"--{k}:{v}")
    f = t.get("fonts") or {}
    faces = ""
    for role in ("serif", "sans"):
        val, face = font_var(f.get(role), role)
        if val: css.append(f"--{role}:" + val); faces += face
    for k, v in (t.get("sizes") or {}).items():
        if v: css.append(f"--{k}:{v}")
    # touch-action: a quick double tap must not zoom the page on iPhone (pinch zoom still works)
    style = '<style id="cms-theme">' + faces.replace("\n", "") + ':root{' + ";".join(css) + "}html{touch-action:manipulation}</style>"
    files = []
    for lang in ("", "es/", "ca/"):
        files += [os.path.join(ROOT, lang + r) for r in PAGES]
        files += glob.glob(os.path.join(ROOT, lang + "blog", "*.html"))
        files += [os.path.join(ROOT, lang + r) for r in ("legal.html", "privacy.html")]
    n = 0
    for p in files:
        if not os.path.exists(p): continue
        s = read(p)
        s2 = re.sub(r'<style id="cms-theme">.*?</style>', style, s, flags=re.S) if 'id="cms-theme"' in s else s.replace("</head>", style + "\n</head>", 1)
        if s2 != s: write(p, s2); n += 1
    print(f"content: theme on {n} pages")

if __name__ == "__main__":
    {"export": export, "apply": apply, "theme": theme}[sys.argv[1]]()
