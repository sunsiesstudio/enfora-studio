#!/usr/bin/env python3
"""Generate the static Spanish (es/) and Catalan (ca/) versions of the main pages and the 2027 landing.

The English files at the root are the source. Each page keeps its translations in inline dictionaries
(ES, CA) applied to [data-k] elements; this script applies them on the server, so every language has
its own indexable URL. Needs Playwright (to read the dictionaries) and BeautifulSoup.
Run through tools/build.py.
"""
import json, os, sys
from bs4 import BeautifulSoup
from bs4.formatter import HTMLFormatter

class Keep(HTMLFormatter):
    """Serialize without sorting attributes or adding '/>' to void tags."""
    def attributes(self, tag):
        return list(tag.attrs.items()) if tag.attrs else []
KEEP = Keep(void_element_close_prefix="")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from i18n import ROOT, MAIN, relocate, finish, path_for

def dictionaries():
    from playwright.sync_api import sync_playwright
    out = {}
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page()
        pg.route("**/*", lambda r: r.abort() if r.request.resource_type in ("image", "font", "media", "stylesheet") or not r.request.url.startswith("file:") else r.continue_())
        for rel in MAIN:
            pg.goto("file://" + os.path.join(ROOT, rel))
            out[rel] = pg.evaluate("JSON.stringify({es: typeof ES!=='undefined'?ES:{}, ca: typeof CA!=='undefined'?CA:{}})")
        b.close()
    return {k: json.loads(v) for k, v in out.items()}

def apply(html, d):
    """Translate [data-k] elements in the body only, so the <head> keeps its exact markup."""
    i = html.find("<body")
    head, body = html[:i], html[i:]
    soup = BeautifulSoup(body, "html.parser")
    for el in soup.select("[data-k]"):
        v = d.get(el["data-k"])
        if v is None:
            continue
        el.clear()
        el.append(BeautifulSoup(str(v), "html.parser"))
    return head + soup.decode(formatter=KEEP)

# Mockups with on-screen text that have Spanish and Catalan versions: img/<name>-<lang>[-<width>].webp
# (screens regenerated from the Sol de Mar demo in each language)
LOCALIZED_IMAGES = ("svc-web", "mk-book0", "mk-book1", "mk-book2", "mk-book-d", "mk-m-xp", "mk-arr-m",
                    "mk-inv0", "mk-inv1", "mk-inv2", "mk-inv6", "mk-mail0", "mk-mail1", "mk-mail2",
                    "mk-room-w", "mk-portal-w", "svc-invite", "svc-invite-t", "blog-geo-1", "mk-keysleeve", "svc-phone-x")

def localize_images(html, lang):
    import re
    names = "|".join(re.escape(n) for n in LOCALIZED_IMAGES)
    return re.sub(r"img/(" + names + r")((?:-\d+)?\.(?:webp|jpg))",
                  lambda m: f"img/{m.group(1)}-{lang}{m.group(2)}", html)

def run():
    dicts = dictionaries()
    for rel in MAIN:
        src_path = os.path.join(ROOT, rel)
        src = open(src_path, encoding="utf-8").read()
        # English: same file, switcher as links
        open(src_path, "w", encoding="utf-8").write(finish(src, rel, "en"))
        for lang in ("es", "ca"):
            html = apply(src, dicts[rel][lang])
            html = localize_images(html, lang)
            html = relocate(html, rel)
            html = finish(html, rel, lang)
            out = os.path.join(ROOT, path_for(rel, lang))
            os.makedirs(os.path.dirname(out), exist_ok=True)
            open(out, "w", encoding="utf-8").write(html)
    print(f"i18n: {len(MAIN)} pages × 3 languages")

if __name__ == "__main__":
    run()
