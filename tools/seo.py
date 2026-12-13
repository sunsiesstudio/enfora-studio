#!/usr/bin/env python3
"""SEO / GEO for Enfora Studio.

Injects one JSON-LD @graph into every page, linking Enfora Studio (#organization),
Martina Solés (#founder) and the site (#website) with stable @ids, plus the
page's own node (Service, BlogPosting, Blog, WebPage, FAQPage).
Also keeps the Sol de Mar demo pages out of the index (fictional concept).

Run from the repo root after any content change: python3 tools/seo.py
(tools/build_blog.py calls it automatically.)

When the own domain is live, change SITE_URL here and re-run.
"""
import glob, json, os, re

SITE_URL = "https://sunsiesstudio.github.io/enfora-studio/"

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ORG, FOUNDER, WEBSITE = SITE_URL + "#organization", SITE_URL + "#founder", SITE_URL + "#website"
LANGS = ["en", "es", "ca"]

MOMENTS = [("discover", "Discover", "Website design and build, SEO, GEO (visibility in AI assistants) and content."),
           ("desire", "Desire", "Brand strategy, brand design and visual identity, storytelling and art direction."),
           ("book", "Book", "Direct booking journey, booking engine integration and conversion."),
           ("anticipate", "Anticipate", "Pre-arrival emails, digital invitations, guest guides, extras and guest portal."),
           ("arrive", "Arrive", "Stationery, signage, amenities and welcome pieces in the room.")]
WAYS = [("presence", "Digital Presence"), ("brand-experience", "Brand & Digital Experience"), ("complete-journey", "The Complete Journey")]

def org():
    return {
        "@type": "ProfessionalService", "@id": ORG, "name": "Enfora Studio", "alternateName": "Enfora",
        "url": SITE_URL, "logo": SITE_URL + "img/logo.svg", "image": SITE_URL + "img/wedding-sunset.jpg",
        "description": ("Enfora Studio is an independent brand and digital experience studio in Barcelona for boutique hotels, "
                        "villas, wedding venues, spas and retreats. It designs the whole guest journey: website and visibility "
                        "in search and AI assistants, brand, direct booking, pre-arrival communication and the pieces guests find in the room."),
        "slogan": "From the first impression to the moment of arrival.",
        "founder": {"@id": FOUNDER},
        "address": {"@type": "PostalAddress", "addressLocality": "Barcelona", "addressRegion": "Catalonia", "addressCountry": "ES"},
        "areaServed": ["Spain", "Europe"], "knowsLanguage": LANGS,
        "sameAs": ["https://www.instagram.com/enforastudio/"],
        "knowsAbout": ["boutique hotel web design", "hotel branding", "visual identity for hospitality", "direct booking optimisation",
                       "hotel SEO", "GEO (generative engine optimisation)", "visibility in AI assistants",
                       "pre-arrival guest communication", "digital guest invitations", "guest portals",
                       "wedding venue websites", "spa and wellness branding", "hospitality stationery and amenities"],
        "hasOfferCatalog": {"@type": "OfferCatalog", "name": "Services",
            "itemListElement": [{"@type": "Offer", "itemOffered": {"@id": f"{SITE_URL}{s}.html#service"}} for s, _ in WAYS + [(m[0], m[1]) for m in MOMENTS]]},
    }

def founder():
    return {
        "@type": "Person", "@id": FOUNDER, "name": "Martina Solés", "givenName": "Martina", "familyName": "Solés",
        "jobTitle": "Founder, Brand Designer & Strategist", "worksFor": {"@id": ORG},
        "image": SITE_URL + "img/martina-soles-4.jpg",
        "description": ("Founder of Enfora Studio. Previously Senior Product Designer at Guestline (Access Hospitality), "
                        "where she led guest experience design end to end: booking engine, guest portal and digital check-in. "
                        "Trained as a graphic designer, with a master's in Advanced Interaction focused on phygital experiences."),
        "knowsLanguage": LANGS, "homeLocation": {"@type": "Place", "name": "Barcelona, Spain"},
        "sameAs": ["https://www.linkedin.com/in/martinasoles/", "https://martinasoles.com"],
    }

def website():
    return {"@type": "WebSite", "@id": WEBSITE, "url": SITE_URL, "name": "Enfora Studio",
            "publisher": {"@id": ORG}, "inLanguage": LANGS}

def fictional():
    return {"@type": "CreativeWork", "@id": SITE_URL + "#sol-de-mar", "name": "Sol de Mar",
            "description": "Fictional boutique hotel brand on the Costa Brava. A conceptual project created by Enfora Studio; not a real hotel or client.",
            "creator": {"@id": ORG}, "genre": "Conceptual brand and digital experience project"}

LD_RE = re.compile(r'<script type="application/ld\+json"[^>]*>(.*?)</script>\n?', re.S)

def old_nodes(html):
    nodes = []
    for raw in LD_RE.findall(html):
        try:
            d = json.loads(raw)
        except ValueError:
            continue
        nodes += d.get("@graph", [d]) if isinstance(d, dict) else d
    return nodes

def find(nodes, *types):
    for n in nodes:
        t = n.get("@type"); t = t if isinstance(t, list) else [t]
        if any(x in t for x in types):
            return n
    return None

def meta(html, name):
    m = re.search(rf'<meta name="{name}" content="([^"]*)"', html)
    return m.group(1) if m else ""

def title(html):
    m = re.search(r"<title>(.*?)</title>", html, re.S)
    return m.group(1).strip() if m else ""

def page_nodes(rel, html):
    url = SITE_URL + ("" if rel == "index.html" else rel.replace("index.html", ""))
    old = old_nodes(html)
    base = [org(), founder(), website()]
    page = {"@type": "WebPage", "@id": url + "#webpage", "url": url, "name": title(html),
            "description": meta(html, "description"), "isPartOf": {"@id": WEBSITE}, "inLanguage": "en"}
    name = rel.rsplit("/", 1)[-1].replace(".html", "")
    if rel == "index.html":
        page["about"] = {"@id": ORG}; page["mentions"] = {"@id": SITE_URL + "#sol-de-mar"}
        nodes = base + [page, fictional()]
        faq = find(old, "FAQPage")
        if faq:
            for q in faq.get("mainEntity", []):
                a = q["acceptedAnswer"]["text"]
                if "English and Spanish" in a:
                    q["acceptedAnswer"]["text"] = "Yes. Enfora works remotely from Barcelona in English, Spanish and Catalan."
            faq.pop("@context", None); faq["@id"] = url + "#faq"; faq["isPartOf"] = {"@id": url + "#webpage"}
            nodes.append(faq)
        return nodes
    if "/" not in rel and name in [m[0] for m in MOMENTS] + [w[0] for w in WAYS]:
        sv = find(old, "Service") or {}
        svc = {"@type": "Service", "@id": f"{SITE_URL}{name}.html#service", "url": f"{SITE_URL}{name}.html",
               "name": sv.get("name") or title(html).split(" · ")[0], "description": sv.get("description") or meta(html, "description"),
               "serviceType": sv.get("name") or title(html).split(" · ")[0], "provider": {"@id": ORG},
               "areaServed": ["Spain", "Europe"], "availableLanguage": LANGS, "audience": {"@type": "BusinessAudience",
               "audienceType": "Boutique hotels, villas, wedding venues, spas and retreats"}}
        page["mainEntity"] = {"@id": svc["@id"]}
        nodes = base + [page, svc]
        faq = find(old, "FAQPage")
        if faq:
            faq.pop("@context", None); faq["@id"] = url + "#faq"; nodes.append(faq)
        return nodes
    if rel == "blog/index.html":
        return base + [{"@type": "Blog", "@id": url + "#blog", "url": url, "name": "Enfora Journal",
                        "description": meta(html, "description"), "publisher": {"@id": ORG}, "author": {"@id": FOUNDER},
                        "isPartOf": {"@id": WEBSITE}, "inLanguage": LANGS}]
    if rel.startswith("blog/"):
        bp = find(old, "BlogPosting", "Article") or {}
        post = {"@type": "BlogPosting", "@id": url + "#article", "url": url, "mainEntityOfPage": url,
                "headline": bp.get("headline") or title(html).split(" · ")[0], "description": bp.get("description") or meta(html, "description"),
                "datePublished": bp.get("datePublished"), "dateModified": bp.get("dateModified") or bp.get("datePublished"),
                "image": bp.get("image"), "inLanguage": LANGS,
                "author": {"@id": FOUNDER}, "publisher": {"@id": ORG}, "isPartOf": {"@id": SITE_URL + "blog/#blog"}}
        nodes = base + [post]
        if "case-sol-de-mar" in rel:
            post["about"] = {"@id": SITE_URL + "#sol-de-mar"}
            post["genre"] = "Case study (conceptual project)"
            nodes.append(fictional())
        return nodes
    return base + [page]

DEMO = {"sol-de-mar/index.html": "Sol de Mar website",
        "sol-de-mar/invite.html": "Sol de Mar guest invitation",
        "sol-de-mar/my-stay.html": "Sol de Mar guest portal",
        "sol-de-mar/brand.html": "Sol de Mar brand identity",
        "invite.html": "Sol de Mar guest invitation"}
DEMO_DESC = "{} — interactive demo of Sol de Mar, a fictional boutique hotel. Conceptual project by Enfora Studio, not a real hotel."

def demo(rel, html):
    """Fictional hotel pages: noindex, clear concept title and description, no structured data."""
    html = LD_RE.sub("", html)
    if 'name="robots"' in html:
        html = re.sub(r'<meta name="robots" content="[^"]*">', '<meta name="robots" content="noindex, follow">', html)
    else:
        html = html.replace("</title>", '</title>\n<meta name="robots" content="noindex, follow">', 1)
    t = DEMO[rel] + " · Concept by Enfora Studio"
    html = re.sub(r"<title>.*?</title>", f"<title>{t}</title>", html, count=1, flags=re.S)
    d = DEMO_DESC.format(DEMO[rel])
    if 'name="description"' in html:
        html = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{d}">', html, count=1)
    else:
        html = html.replace("</title>", f'</title>\n<meta name="description" content="{d}">', 1)
    return html

def run():
    pages = sorted(glob.glob(os.path.join(ROOT, "*.html")) + glob.glob(os.path.join(ROOT, "blog", "*.html"))
                   + glob.glob(os.path.join(ROOT, "2027", "*.html")) + glob.glob(os.path.join(ROOT, "sol-de-mar", "*.html")))
    for p in pages:
        rel = os.path.relpath(p, ROOT).replace(os.sep, "/")
        html = open(p, encoding="utf-8").read()
        if rel in DEMO:
            html = demo(rel, html)
        else:
            graph = {"@context": "https://schema.org", "@graph": page_nodes(rel, html)}
            tag = f'<script type="application/ld+json">{json.dumps(graph, ensure_ascii=False)}</script>\n'
            html = LD_RE.sub("", html)
            html = html.replace("</head>", tag + "</head>", 1)
        open(p, "w", encoding="utf-8").write(html)
    # sitemap: drop the noindexed demo
    sm = os.path.join(ROOT, "sitemap.xml")
    s = open(sm, encoding="utf-8").read()
    s = re.sub(r"<url><loc>[^<]*sol-de-mar/[^<]*</loc>.*?</url>\n?", "", s)
    open(sm, "w", encoding="utf-8").write(s)
    print(f"seo: {len(pages)} pages")

if __name__ == "__main__":
    run()
