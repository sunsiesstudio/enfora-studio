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


# ---------- Phase 2: head metadata and images ----------
PAGE_META = {
 "index.html": ("Enfora Studio · Web design and branding for boutique hotels",
   "Barcelona studio designing websites, brands and guest experiences for boutique hotels, villas, spas and wedding venues, so more guests book direct."),
 "discover.html": ("Hotel website design, SEO and GEO · Enfora Studio",
   "Websites for boutique hotels, villas and spas that guests and AI assistants can find and understand: design, build, SEO, GEO and content."),
 "desire.html": ("Hotel branding and visual identity · Enfora Studio",
   "Brand strategy and visual identity for boutique hotels, villas and spas: what makes your place singular, turned into a voice and an image."),
 "book.html": ("Direct booking design for hotels · Enfora Studio",
   "Booking journeys that make booking direct as easy as on an OTA, connected to your booking engine. Fewer commissions, and guests stay yours."),
 "anticipate.html": ("Pre-arrival guest experience for hotels · Enfora Studio",
   "Digital invitations, pre-arrival emails and a guest portal that turn the weeks before arrival into anticipation, extras and online check-in."),
 "arrive.html": ("Hotel stationery, signage and amenities · Enfora Studio",
   "Welcome cards, key sleeves, signage and amenities designed so the room continues the story your website started."),
 "presence.html": ("New hotel website and direct bookings · Enfora Studio",
   "Digital Presence: a new website for your hotel, villa or spa, visibility in Google and AI assistants, and an easier path to direct bookings."),
 "brand-experience.html": ("Hotel brand and digital experience · Enfora Studio",
   "Brand & Digital Experience: positioning, identity, website, booking and pre-arrival messages for hotels that have changed or are repositioning."),
 "complete-journey.html": ("Guest journey design for hotel openings · Enfora Studio",
   "The Complete Journey: brand, website, booking, pre-arrival and in-room pieces as one story, for hotel openings, renovations and repositionings."),
 "blog/index.html": ("Journal: design, brand and AI for hotels · Enfora Studio",
   "Notes on UX/UI, brand, SEO, GEO and AI for boutique hotels, villas, spas and wedding venues, with case studies of the Sol de Mar concept."),
}
OG_IMG = {"index.html": "wedding-sunset.jpg", "discover.html": "svc-web.jpg", "desire.html": "svc-brand.jpg", "book.html": "svc-phone.jpg",
          "anticipate.html": "svc-invite.jpg", "arrive.html": "svc-experience.jpg", "presence.html": "svc-web.jpg",
          "brand-experience.html": "svc-brand.jpg", "complete-journey.html": "svc-experience.jpg", "blog/index.html": "card-table.jpg"}

def set_meta_tag(html, attr, key, val):
    tag = f'<meta {attr}="{key}" content="{val}">'
    pat = re.compile(rf'<meta {attr}="{re.escape(key)}" content="[^"]*">')
    return pat.sub(tag, html, count=1) if pat.search(html) else html.replace("</title>", "</title>\n" + tag, 1)

def head_meta(rel, html):
    if rel not in PAGE_META:
        return html
    t, d = PAGE_META[rel]
    url = SITE_URL + ("" if rel == "index.html" else rel.replace("index.html", ""))
    html = re.sub(r"<title>.*?</title>", f"<title>{t}</title>", html, count=1, flags=re.S)
    html = set_meta_tag(html, "name", "description", d)
    can = f'<link rel="canonical" href="{url}">'
    html = re.sub(r'<link rel="canonical" href="[^"]*">', can, html, count=1) if 'rel="canonical"' in html else html.replace("</title>", "</title>\n" + can, 1)
    img = SITE_URL + "img/" + OG_IMG.get(rel, "wedding-sunset.jpg")
    for k, v in [("og:type", "website"), ("og:site_name", "Enfora Studio"), ("og:title", t), ("og:description", d), ("og:url", url), ("og:image", img)]:
        html = set_meta_tag(html, "property", k, v)
    html = set_meta_tag(html, "name", "twitter:card", "summary_large_image")
    return html

ALT = {
 "bench-sea": "Stone bench with cushions on a terrace facing the sea",
 "card-table": "Welcome card and envelopes on a stone table with burgundy flowers",
 "house-sunset": "Stone house with bougainvillea and a pool at sunset",
 "logo": "Enfora Studio", "logo-cream": "Enfora Studio",
 "wedding-sunset": "Candlelit table with burgundy flowers beside an infinity pool at sunset",
 "svc-web": "Hotel website on a desktop screen and a phone",
 "svc-brand": "Stationery, colour swatches and typography for a hotel brand",
 "svc-phone": "Booking a stay on a phone",
 "svc-care": "Laptop and phone showing a hotel website on a stone ledge",
 "svc-experience": "Welcome book, sealed envelope, key card and amenities in a hotel room",
 "svc-invite": "Three phones showing a digital guest invitation over a sea cove at sunset",
 "sdm-desk": "Sol de Mar website home page (concept project)",
 "sdm-mob": "Sol de Mar website on a phone (concept project)",
 "mk-d-suites": "Sol de Mar suites page on desktop (concept project)",
 "mk-m-suites": "Sol de Mar suites page on a phone (concept project)",
 "mk-m-xp": "Sol de Mar experiences page on a phone (concept project)",
 "mk-book-d": "Sol de Mar booking flow, choosing a suite (concept project)",
 "mk-logo-sea": "Sol de Mar logo on sea blue, a concept brand by Enfora Studio",
 "mk-logo-cream": "Sol de Mar logo on cream paper (concept brand)",
 "mk-sun-wine": "Sol de Mar sun symbol on terracotta (concept brand)",
 "mk-portal-w": "Sol de Mar guest portal on desktop (concept project)",
 "mk-room": "Welcome card and key sleeve waiting in the room (Sol de Mar concept)",
 "mk-arr-m": "In-room welcome card shown on a phone (Sol de Mar concept)",
 "envelopes": "Envelopes sealed with burgundy wax on a wooden table",
 "blog-ia-desk": "Hotel front desk with a tablet and a brass bell",
 "blog-ia-2": "Handwritten card with a sprig of rosemary on a linen pillow",
 "blog-geo-1": "Hands holding a phone on a terrace above the sea at dusk",
 "blog-geo-2": "Stone villa entrance with an olive tree and an engraved plaque",
 "blog-marca-1": "Envelope with a burgundy wax seal and a fountain pen on travertine",
 "blog-marca-2": "Leather key tag, menu card and folded linen napkin on stone",
 "blog-trabajo-1": "Open suitcase on a luggage rack in a hotel room facing the sea",
 "blog-trabajo-2": "Designer's desk with a moodboard, fabric swatches and a laptop",
}
PREFIX_ALT = [("mk-inv", "Sol de Mar digital invitation on a phone (concept project)"), ("mk-g-", "Sol de Mar invitation: the days ahead (concept project)"),
              ("mk-book", "Sol de Mar booking on a phone (concept project)"), ("mk-p-", "Sol de Mar guest portal on a phone (concept project)"),
              ("mk-portal", "Sol de Mar guest portal (concept project)")]

_dims = {}
def dims(page, src):
    if src.startswith(("http", "data:")):
        return None
    path = os.path.normpath(os.path.join(ROOT, os.path.dirname(page), src.split("?")[0]))
    if path in _dims:
        return _dims[path]
    r = None
    try:
        if path.endswith(".svg"):
            m = re.search(r'viewBox="[\d.]+ [\d.]+ ([\d.]+) ([\d.]+)"', open(path, encoding="utf-8").read())
            r = (round(float(m.group(1))), round(float(m.group(2)))) if m else None
        else:
            from PIL import Image
            with Image.open(path) as im:
                r = im.size
    except Exception:
        r = None
    _dims[path] = r
    return r

def alt_for(src):
    n = os.path.basename(src).rsplit(".", 1)[0]
    n = re.sub(r"-800$", "", n)
    if n in ALT:
        return ALT[n]
    for pre, a in PREFIX_ALT:
        if n.startswith(pre):
            return a
    return None

HERO_RE = re.compile(r'<(section|div) class="(hero|arch)[ "]')

def images(rel, html):
    m = HERO_RE.search(html)
    hero_src = None
    if m:
        im = re.search(r'<img[^>]*src="([^"]+)"', html[m.start():])
        hero_src = im.group(1) if im else None
    if not hero_src:
        im = re.search(r'<img[^>]*fetchpriority="high"[^>]*>', html) or re.search(r'<figure class="hero-img"><img[^>]*>', html)
        if im:
            hero_src = re.search(r'src="([^"]+)"', im.group(0)).group(1)
    seen = {"hero": False}
    def fix(mm):
        tag = mm.group(0)
        src = re.search(r'src="([^"]+)"', tag)
        if not src:
            return tag
        src = src.group(1)
        if 'alt=""' in tag or "alt=" not in tag:
            a = alt_for(src)
            if a:
                tag = tag.replace('alt=""', f'alt="{a}"') if 'alt=""' in tag else tag.replace("<img", f'<img alt="{a}"', 1)
        if "width=" not in tag:
            d = dims(rel, src)
            if d:
                tag = tag.replace("<img", f'<img width="{d[0]}" height="{d[1]}"', 1)
        is_svg = src.endswith(".svg")
        if src == hero_src and not seen["hero"]:
            seen["hero"] = True
            tag = re.sub(r'\s*loading="lazy"', "", tag)
            if "fetchpriority" not in tag:
                tag = tag.replace("<img", '<img fetchpriority="high"', 1)
        else:
            tag = re.sub(r'\s*fetchpriority="high"', "", tag)
            if not is_svg and "loading=" not in tag:
                tag = tag.replace("<img", '<img loading="lazy"', 1)
        return tag
    html = re.sub(r"<img\b[^>]*>", fix, html)
    if "img{height:auto}" not in html:
        html = html.replace("</head>", "<style>img{height:auto}</style>\n</head>", 1)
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
            html = head_meta(rel, html)
            html = images(rel, html)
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
