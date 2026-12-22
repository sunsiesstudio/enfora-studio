#!/usr/bin/env python3
"""Editable content for the demo hotels (Undone, Sol de Mar, Endins), edited on the page from the admin.

Each demo keeps its own way of translating; this file reads them into one shape and writes edits back:
  Undone      pages in English, ES/CA in the dictionary D of undone/lang.js (keyed by the English text)
  Sol de Mar  pages in English with data-k keys, ES/CA in the ES / CA objects of sol-de-mar/index.html
  Endins      pages in Catalan, ES/EN in data-es / data-en attributes

content/demos/<demo>/<page>.json   texts {key, en, es, ca} and images {id, src (from the site root), alt, pos}
content/.base/demos/...           last state written back; only what differs gets applied

  python3 tools/demo_content.py export   # pages → content/demos (also tags new texts and photos with data-k / data-ci)
  python3 tools/demo_content.py apply    # content/demos → pages
"""
import html as H, json, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from i18n import ROOT

DEMOS = {
    "undone": {"name": "Undone", "pages": ["index", "in-room", "my-stay", "invite"]},
    "sol-de-mar": {"name": "Sol de Mar", "pages": ["index"]},
    "endins": {"name": "Endins", "pages": ["index", "invitacio", "la-meva-estada", "a-lhabitacio", "vila", "rovira", "sol", "nord", "diamant", "llibertat", "revolucio", "virreina"]},
}
CDIR = os.path.join(ROOT, "content", "demos")
BDIR = os.path.join(ROOT, "content", ".base", "demos")
MA, MB = "/*cms:start*/", "/*cms:end*/"

def read(p): return open(p, encoding="utf-8").read()
def write(p, s): open(p, "w", encoding="utf-8").write(s)
def norm(x): return re.sub(r"\s+", " ", x).strip()

def match_end(s, i):
    """index just after the {…} or […] literal that starts at s[i] (skips strings)"""
    d = 0; q = None; k = i
    while k < len(s):
        c = s[k]
        if q:
            if c == "\\": k += 2; continue
            if c == q: q = None
        elif c in "\"'`": q = c
        elif c in "{[": d += 1
        elif c in "}]":
            d -= 1
            if d == 0: return k + 1
        k += 1
    raise ValueError("unbalanced literal")

def el_re(key):
    return re.compile(r'(<(\w+)\b[^>]*\sdata-k="' + re.escape(key) + r'"[^>]*>)(.*?)(</\2>)', re.S)

def split_body(s):
    i = s.find("<body"); return s[:i], s[i:]

def add_attr(tag, name, val):
    return re.sub(r"^<(\w+)", lambda m: f'<{m.group(1)} {name}="{val}"', tag, count=1)

def tag_images(b, prefix):
    used = set(re.findall(r'data-ci="(\w+)"', b)); n = [0]
    def f(m):
        tag = m.group(0)
        if "data-ci=" in tag or not re.search(r'\ssrc="(?:\.\./)?img/[^"]+\.(?:webp|jpe?g|png)"', tag): return tag
        while True:
            n[0] += 1; cid = f"{prefix}{n[0]}"
            if cid not in used: break
        used.add(cid); return add_attr(tag, "data-ci", cid)
    return re.sub(r"<img\b[^>]*>", f, b)

def root_src(demo, src):
    return os.path.normpath(os.path.join(demo, src)).replace(os.sep, "/")

# ---------- reading each demo's translations ----------
def undone_dict():
    s = read(os.path.join(ROOT, "undone", "lang.js")); i = s.find("var D=") + 6
    D = json.loads(s[i:match_end(s, i)])
    m = re.search(re.escape(MA) + r"Object\.assign\(D,(.*?)\);" + re.escape(MB), s, re.S)
    if m: D.update(json.loads(m.group(1)))
    return D

def sol_dicts(s):
    a = s.find("const ES="); c = s.find("const CA="); ce = match_end(s, c + len("const CA="))
    js = s[a:ce] + ";" + "\nconsole.log(JSON.stringify({ES,CA}))"
    out = json.loads(subprocess.run(["node", "-e", js], capture_output=True, text=True, check=True).stdout)
    m = re.search(re.escape(MA) + r"Object\.assign\(ES,(.*?)\);Object\.assign\(CA,(.*?)\);" + re.escape(MB), s, re.S)
    if m: out["ES"].update(json.loads(m.group(1))); out["CA"].update(json.loads(m.group(2)))
    return out

# ---------- export ----------
def export():
    D = undone_dict()
    n = 0
    for demo, cfg in DEMOS.items():
        os.makedirs(os.path.join(CDIR, demo), exist_ok=True); os.makedirs(os.path.join(BDIR, demo), exist_ok=True)
        for page in cfg["pages"]:
            p = os.path.join(ROOT, demo, page + ".html")
            if not os.path.exists(p): continue
            s = read(p); head, b = split_body(s)
            # give every translatable text a key, once
            if demo == "endins":
                used = set(re.findall(r'\sdata-k="([\w-]+)"', b)); k = [0]
                def tag_e(m):
                    tag = m.group(0)
                    if "data-k=" in tag: return tag
                    while True:
                        k[0] += 1; key = f"e{k[0]}"
                        if key not in used: break
                    used.add(key); return add_attr(tag, "data-k", key)
                b = re.sub(r'<\w+\b[^>]*\sdata-es="[^"]*"[^>]*>', tag_e, b)
            elif demo == "undone":
                used = set(re.findall(r'\sdata-k="([\w-]+)"', b)); k = [0]
                def tag_u(m):
                    tag, inner = m.group(1), m.group(3)
                    if "data-k=" in tag or "<" in inner or norm(H.unescape(inner)) not in D: return m.group(0)
                    while True:
                        k[0] += 1; key = f"u{k[0]}"
                        if key not in used: break
                    used.add(key); return add_attr(tag, "data-k", key) + inner + m.group(4)
                b = re.sub(r"(<(h1|h2|h3|h4|p|a|button|span|li|em|b|strong|small|dt|dd|figcaption|label|th|td|div)\b[^>]*>)([^<]{2,})(</\2>)", tag_u, b)
            b = tag_images(b, {"undone": "u", "sol-de-mar": "s", "endins": "e"}[demo])
            s2 = head + b
            if s2 != s: write(p, s2)
            sd = sol_dicts(s2) if demo == "sol-de-mar" else None
            texts, seen = [], set()
            for m in re.finditer(r'(<(\w+)\b[^>]*\sdata-k="([\w-]+)"[^>]*>)(.*?)(</\2>)', b, re.S):
                key = m.group(3)
                if key in seen: continue
                seen.add(key); inner = m.group(4).strip(); tag = m.group(1)
                if demo == "endins":
                    if "data-es=" not in tag: continue
                    attr = lambda a: H.unescape((re.search(r'\s' + a + r'="([^"]*)"', tag) or [None, ""])[1])
                    texts.append({"key": key, "ca": inner, "es": attr("data-es"), "en": attr("data-en") or inner})
                elif demo == "undone":
                    en = norm(H.unescape(inner)); tr = D.get(en, [en, en])
                    texts.append({"key": key, "en": inner, "es": tr[0], "ca": tr[1]})
                else:
                    texts.append({"key": key, "en": inner, "es": sd["ES"].get(key, inner), "ca": sd["CA"].get(key, inner)})
            images = []
            for tag in re.findall(r'<img\b[^>]*data-ci="\w+"[^>]*>', b):
                cid = re.search(r'data-ci="(\w+)"', tag).group(1)
                src = re.search(r'\ssrc="([^"]+)"', tag).group(1)
                alt = H.unescape((re.search(r'\salt="([^"]*)"', tag) or [None, ""])[1])
                images.append({"id": cid, "src": root_src(demo, src), "alt": alt})
            out = json.dumps({"title": cfg["name"] + " · " + page, "demo": demo, "file": f"{demo}/{page}.html", "texts": texts, "images": images}, ensure_ascii=False, indent=2) + "\n"
            write(os.path.join(CDIR, demo, page + ".json"), out); write(os.path.join(BDIR, demo, page + ".json"), out); n += 1
    print(f"demo content: exported {n} pages")

# ---------- apply ----------
def apply():
    from content import variants
    D_over, D_base = {}, undone_dict()
    changed = 0
    for demo, cfg in DEMOS.items():
        for page in cfg["pages"]:
            cp = os.path.join(CDIR, demo, page + ".json"); bp = os.path.join(BDIR, demo, page + ".json")
            p = os.path.join(ROOT, demo, page + ".html")
            if not (os.path.exists(cp) and os.path.exists(p)): continue
            c = json.load(open(cp, encoding="utf-8")); base = json.load(open(bp, encoding="utf-8")) if os.path.exists(bp) else {"texts": [], "images": []}
            bt = {t["key"]: t for t in base.get("texts", [])}; bi = {i["id"]: i for i in base.get("images", [])}
            texts = [t for t in c.get("texts", []) if bt.get(t["key"]) != t]
            imgs = [i for i in c.get("images", []) if bi.get(i["id"]) != i]
            if not texts and not imgs: continue
            s = read(p); orig = s; head, b = split_body(s)
            sol_es, sol_ca = {}, {}
            for t in texts:
                rx = el_re(t["key"]); old = bt.get(t["key"], {})
                if demo == "endins":
                    def f(m, t=t):
                        tag = m.group(1)
                        for a, l in (("data-es", "es"), ("data-en", "en")):
                            v = H.escape(t.get(l) or "", quote=True)
                            tag = re.sub(r'\s' + a + r'="[^"]*"', f' {a}="{v}"', tag, count=1) if f' {a}="' in tag else add_attr(tag, a, v)
                        return tag + (t.get("ca") or "") + m.group(4)
                    b = rx.sub(f, b)
                elif demo == "undone":
                    en = (t.get("en") or "").strip()
                    b = rx.sub(lambda m: m.group(1) + en + m.group(4), b)
                    k = norm(H.unescape(re.sub(r"<[^>]+>", "", en)))
                    if t.get("es") != old.get("es") or t.get("ca") != old.get("ca") or en != old.get("en"):
                        D_over[k] = [t.get("es") or k, t.get("ca") or k]
                else:
                    en = (t.get("en") or "").strip()
                    b = rx.sub(lambda m: m.group(1) + en + m.group(4), b)
                    if t.get("es") != old.get("es"): sol_es[t["key"]] = t.get("es")
                    if t.get("ca") != old.get("ca"): sol_ca[t["key"]] = t.get("ca")
            for im in imgs:
                rx = re.compile(r'<img\b[^>]*data-ci="' + re.escape(im["id"]) + r'"[^>]*>'); m = rx.search(b)
                if not m: continue
                tag = m.group(0); src = (im.get("src") or "").lstrip("/")
                cur = root_src(demo, re.search(r'\ssrc="([^"]+)"', tag).group(1))
                if src and os.path.splitext(src)[0] != os.path.splitext(cur)[0]:
                    nsrc, srcset, w, h = variants(src) if src.startswith("img/uploads/") else (src, None, None, None)
                    rel = lambda x: os.path.relpath(os.path.join(ROOT, x), os.path.join(ROOT, demo)).replace(os.sep, "/")
                    tag2 = re.sub(r'\ssrc="[^"]*"', f' src="{rel(nsrc)}"', tag, count=1); tag2 = re.sub(r'\ssrcset="[^"]*"', "", tag2)
                    if srcset: tag2 = tag2.replace(f' src="{rel(nsrc)}"', f' src="{rel(nsrc)}" srcset="' + ", ".join(rel(x.split()[0]) + " " + x.split()[1] for x in srcset.split(", ")) + '"', 1)
                    if w: tag2 = re.sub(r'\swidth="\d+"', f' width="{w}"', tag2); tag2 = re.sub(r'\sheight="\d+"', f' height="{h}"', tag2)
                    b = b.replace(tag, tag2); tag = tag2
                if im.get("alt") is not None:
                    tag2 = re.sub(r'\salt="[^"]*"', ' alt="' + H.escape(im["alt"], quote=True) + '"', tag, count=1); b = b.replace(tag, tag2); tag = tag2
                pos = im.get("pos")
                if pos and re.fullmatch(r"\d{1,3}% \d{1,3}%", pos):
                    st = re.search(r'\sstyle="([^"]*)"', tag); rest = re.sub(r"object-position:[^;]*;?", "", st.group(1)).strip() if st else ""
                    newst = rest + (";" if rest and not rest.endswith(";") else "") + "object-position:" + pos
                    tag2 = re.sub(r'\sstyle="[^"]*"', f' style="{newst}"', tag, count=1) if st else add_attr(tag, "style", newst)
                    b = b.replace(tag, tag2)
            if sol_es or sol_ca:
                old = re.search(re.escape(MA) + r"Object\.assign\(ES,(.*?)\);Object\.assign\(CA,(.*?)\);" + re.escape(MB), b, re.S)
                es, ca = (json.loads(old.group(1)), json.loads(old.group(2))) if old else ({}, {})
                es.update(sol_es); ca.update(sol_ca)
                blk = MA + "Object.assign(ES," + json.dumps(es, ensure_ascii=False) + ");Object.assign(CA," + json.dumps(ca, ensure_ascii=False) + ");" + MB
                if old: b = b.replace(old.group(0), blk)
                else:
                    c0 = b.find("const CA="); ce = match_end(b, c0 + len("const CA=")); semi = b.find(";", ce) + 1
                    b = b[:semi] + "\n" + blk + b[semi:]
            s = head + b
            if s != orig: write(p, s); changed += 1
    if D_over:
        lp = os.path.join(ROOT, "undone", "lang.js"); s = read(lp)
        old = re.search(re.escape(MA) + r"Object\.assign\(D,(.*?)\);" + re.escape(MB), s, re.S)
        prev = json.loads(old.group(1)) if old else {}
        prev.update(D_over)
        blk = MA + "Object.assign(D," + json.dumps(prev, ensure_ascii=False) + ");" + MB
        if old: s = s.replace(old.group(0), blk)
        else:
            i = s.find("var D=") + 6; e = match_end(s, i); semi = s.find(";", e) + 1
            s = s[:semi] + "\n" + blk + s[semi:]
        write(lp, s); changed += 1
    print(f"demo content: applied ({changed} files changed)")

if __name__ == "__main__":
    {"export": export, "apply": apply}[sys.argv[1] if len(sys.argv) > 1 else "export"]()
