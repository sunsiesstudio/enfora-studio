#!/usr/bin/env python3
"""Full build of Enfora Studio. Run from anywhere: python3 tools/build.py

1. Journal (blog/, es/blog/, ca/blog/) from blog/posts/*.json
2. Spanish and Catalan versions of the main pages and the 2027 landing (es/, ca/)
3. SEO and GEO: titles, hreflang, canonical, JSON-LD, images, sitemap.xml, robots.txt, llms.txt

To move to the own domain, change SITE_URL in tools/seo.py and run this again.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def run():
    import build_legal, build_blog, build_i18n, home_journal, seo, content, demo_content, clean_urls
    content.apply()      # edits made in the admin (content/) go into the pages first
    demo_content.apply() # same for the demo hotels (content/demos/)
    build_legal.run()
    build_blog.main()
    build_i18n.run()
    home_journal.run()   # latest article and the Living Report on the home
    seo.run()
    clean_urls.run()     # no index.html in any link
    content.export()     # pages → content/, so the admin always shows what is live
    demo_content.export()
    content.theme()      # colours, fonts and sizes from content/theme.json
    redirects()

def redirects():
    """services.html became part of the home (1 Jan 2027): old links still arrive at the right place."""
    from i18n import LANGS, ROOT
    from seo import SITE_URL
    for lang in LANGS:
        home = "/" if lang == "en" else f"/{lang}/"
        page = (f'<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><title>Enfora Studio</title><link rel="canonical" href="{SITE_URL.rstrip("/")}{home}">'
                f'<meta name="robots" content="noindex"><meta http-equiv="refresh" content="0; url={home}#services">'
                f'<script>location.replace("{home}"+location.search+(/^#(faq|included|ways)$/.test(location.hash)?"#faq":"#services"))</script></head>'
                f'<body><p><a href="{home}#services">Enfora Studio</a></p></body></html>\n')
        with open(os.path.join(ROOT, "" if lang == "en" else lang, "services.html"), "w", encoding="utf-8") as f:
            f.write(page)
    # the six steps of the guest are one page now (1 Jan 2027); book.html stays as the page about direct booking
    for lang in LANGS:
        for step in ("discover", "desire", "anticipate", "arrive", "return"):
            to = ("/" if lang == "en" else f"/{lang}/") + "guest-journey"
            page = (f'<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><title>Enfora Studio</title><link rel="canonical" href="{SITE_URL.rstrip("/")}{to}.html">'
                    f'<meta name="robots" content="noindex"><meta http-equiv="refresh" content="0; url={to}#{step}">'
                    f'<script>location.replace("{to}"+location.search+"#{step}")</script></head><body><p><a href="{to}#{step}">Enfora Studio</a></p></body></html>\n')
            with open(os.path.join(ROOT, "" if lang == "en" else lang, step + ".html"), "w", encoding="utf-8") as f:
                f.write(page)

if __name__ == "__main__":
    run()
