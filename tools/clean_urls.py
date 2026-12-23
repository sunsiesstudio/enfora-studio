"""Links without the file name: undone/index.html#book → undone/#book, index.html → ./

Runs at the end of the build over every published page (and the demos' scripts).
It also adds a tiny script to each index page, so old links that still end in index.html
show the clean address. Idempotent.
"""
import glob, os, re
from i18n import ROOT

SKIP = ("admin/", "tools/", "content/", "docs/", "node_modules/", ".git/")
LINK = re.compile(r"""(\b(?:href|action|data-href)=(\\?["']))((?:(?!\2)[^\s"'])*?)index\.html((?:[#?](?:(?!\2)[^"'])*)?)(?=\2)""")
TAG = '<script id="clean-url">/index\\.html$/.test(location.pathname)&&/^http/.test(location.protocol)&&history.replaceState(history.state,"",location.pathname.replace(/index\\.html$/,"")+location.search+location.hash)</script>'
TAG_RE = re.compile(r'<script id="clean-url">.*?</script>\n?', re.S)

def clean(html):
    return LINK.sub(lambda m: m.group(1) + (m.group(3) or "./") + m.group(4), html)

def run():
    n = 0
    for p in glob.glob(os.path.join(ROOT, "**", "*.html"), recursive=True):
        rel = os.path.relpath(p, ROOT).replace(os.sep, "/")
        if rel.startswith(SKIP):
            continue
        s = old = open(p, encoding="utf-8").read()
        s = clean(s)
        if rel.endswith("index.html") and "<head" in s and 'http-equiv="refresh"' not in s:
            s = TAG_RE.sub("", s)
            s = re.sub(r'(<meta charset="?utf-8"?\s*/?>)\s*', lambda m: m.group(1) + "\n" + TAG + "\n", s, count=1, flags=re.I)
        if s != old:
            n += 1
            open(p, "w", encoding="utf-8").write(s)
    print(f"clean urls: {n} pages")

if __name__ == "__main__":
    run()
