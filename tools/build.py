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
    import build_legal, build_blog, build_i18n, seo, content, demo_content, clean_urls
    content.apply()      # edits made in the admin (content/) go into the pages first
    demo_content.apply() # same for the demo hotels (content/demos/)
    build_legal.run()
    build_blog.main()
    build_i18n.run()
    seo.run()
    clean_urls.run()     # no index.html in any link
    content.export()     # pages → content/, so the admin always shows what is live
    demo_content.export()
    content.theme()      # colours, fonts and sizes from content/theme.json

if __name__ == "__main__":
    run()
