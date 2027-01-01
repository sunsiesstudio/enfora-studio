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
import glob, json, os, re, sys, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from i18n import localized, url_path, path_for
from alt_i18n import ALT_TR

SITE_URL = "https://enforastudio.com/"

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ORG, FOUNDER, WEBSITE = SITE_URL + "#organization", SITE_URL + "#founder", SITE_URL + "#website"
LANGS = ["en", "es", "ca"]

MOMENTS = [("discover", "Discover", "Website design and build, SEO, GEO (visibility in AI assistants) and content."),
           ("desire", "Desire", "Brand strategy, brand design and visual identity, storytelling and art direction."),
           ("book", "Book", "Direct booking journey, booking engine integration and conversion."),
           ("anticipate", "Anticipate", "Pre-arrival emails, digital invitations, guest guides, extras and guest portal."),
           ("arrive", "Arrive", "Stationery, signage, amenities and welcome pieces in the room."),
           ("return", "Return", "Thank-you messages, review requests, offers for returning guests and emails through the year.")]
WAYS = [("presence", "Digital Presence"), ("brand-experience", "Brand & Digital Experience"), ("complete-journey", "The Complete Journey")]

def org():
    return {
        "@type": "ProfessionalService", "@id": ORG, "name": "Enfora Studio", "alternateName": "Enfora",
        "url": SITE_URL, "logo": SITE_URL + "img/logo.svg", "image": SITE_URL + "img/share-home.jpg",
        "description": ("Enfora Studio is an independent brand and digital experience studio in Barcelona for boutique hotels, "
                        "villas, wedding venues, spas and retreats. It designs the whole guest journey: website and visibility "
                        "in search and AI assistants, brand, direct booking, pre-arrival communication, the pieces guests find in the room and what they receive after the stay."),
        "slogan": "Your guests choose you long before they arrive.",
        "founder": {"@id": FOUNDER},
        "address": {"@type": "PostalAddress", "addressLocality": "Barcelona", "addressRegion": "Catalonia", "addressCountry": "ES"},
        "areaServed": ["Spain", "Europe"], "knowsLanguage": LANGS, "email": "hola@enforastudio.com",
        "sameAs": ["https://www.instagram.com/enforastudio/"],
        "knowsAbout": ["boutique hotel web design", "hotel branding", "visual identity for hospitality", "direct booking optimisation",
                       "hotel SEO", "GEO (generative engine optimisation)", "visibility in AI assistants",
                       "pre-arrival guest communication", "digital guest invitations", "guest portals",
                       "wedding venue websites", "spa and wellness branding", "hospitality stationery and amenities"],
        "hasOfferCatalog": {"@type": "OfferCatalog", "name": "Services",
            "itemListElement": [{"@type": "Offer", "itemOffered": {"@id": f"{SITE_URL}{s}.html#service"}} for s in [w[0] for w in WAYS] + ["book"]]
                + [{"@type": "Offer", "itemOffered": {"@type": "Service", "name": n, "description": d, "url": f"{SITE_URL}guest-journey.html#{s}"}} for s, n, d in MOMENTS if s != "book"]},
    }

def founder():
    return {
        "@type": "Person", "@id": FOUNDER, "name": "Martina Solés", "givenName": "Martina", "familyName": "Solés",
        "jobTitle": "Founder, Brand Designer & Strategist", "worksFor": {"@id": ORG},
        "image": SITE_URL + "img/martina-soles-5.jpg",
        "description": ("Founder of Enfora Studio. Senior Product Designer at Guestline for more than two years, "
                        "working on its direct booking engine, self-service portal, kiosks and EPOS management."),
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

def fictional_undone():
    return {"@type": "CreativeWork", "@id": SITE_URL + "#undone", "name": "Undone",
            "description": "Fictional small hotel on the Norfolk Broads. A conceptual project created by Enfora Studio; not a real hotel or client.",
            "creator": {"@id": ORG}, "genre": "Conceptual brand and digital experience project"}

def fictional_endins():
    return {"@type": "CreativeWork", "@id": SITE_URL + "#endins", "name": "Endins",
            "description": "Fictional small hotel in Gràcia, Barcelona. A conceptual project created by Enfora Studio; not a real hotel or client.",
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

def prop(html, name):
    m = re.search(rf'<meta property="{name}" content="([^"]*)"', html)
    return m.group(1) if m else None

def title(html):
    m = re.search(r"<title>(.*?)</title>", html, re.S)
    return m.group(1).strip() if m else ""

def split(rel):
    for l in ("es", "ca"):
        if rel.startswith(l + "/"):
            return l, rel[len(l) + 1:]
    return "en", rel

def visible_faq(html, faq):
    """Rebuild FAQPage from the questions shown on the page, so markup and text match the language."""
    qs = re.findall(r"<summary[^>]*>((?:(?!</summary>).)*)</summary>\s*<p[^>]*>(.*?)</p>", html, re.S)
    if not qs:
        return None
    strip = lambda t: re.sub(r"<[^>]+>", "", t).strip()
    faq["mainEntity"] = [{"@type": "Question", "name": strip(q), "acceptedAnswer": {"@type": "Answer", "text": strip(a)}} for q, a in qs]
    return faq

def page_nodes(rel, html):
    lang, rel = split(rel)
    url = SITE_URL + url_path(rel, lang)
    old = old_nodes(html)
    base = [org(), founder(), website()]
    page = {"@type": "WebPage", "@id": url + "#webpage", "url": url, "name": title(html),
            "description": meta(html, "description"), "isPartOf": {"@id": WEBSITE}, "inLanguage": lang}
    name = rel.rsplit("/", 1)[-1].replace(".html", "")
    if rel == "index.html":
        page["about"] = {"@id": ORG}; page["mentions"] = {"@id": SITE_URL + "#sol-de-mar"}
        nodes = base + [page, fictional()]
        faq = visible_faq(html, {"@type": "FAQPage", "@id": url + "#faq", "url": url, "inLanguage": lang, "isPartOf": {"@id": url + "#webpage"}})
        return nodes + ([faq] if faq else [])
    if "/" not in rel and name in ["book"] + [w[0] for w in WAYS]:
        sv = find(old, "Service") or {}
        svc = {"@type": "Service", "@id": url + "#service", "url": url, "inLanguage": lang,
               "name": sv.get("name") or title(html).split(" · ")[0], "description": sv.get("description") or meta(html, "description"),
               "serviceType": sv.get("name") or title(html).split(" · ")[0], "provider": {"@id": ORG},
               "areaServed": ["Spain", "Europe"], "availableLanguage": LANGS, "audience": {"@type": "BusinessAudience",
               "audienceType": "Boutique hotels, villas, wedding venues, spas and retreats"}}
        page["mainEntity"] = {"@id": svc["@id"]}
        nodes = base + [page, svc]
        faq = find(old, "FAQPage")
        if faq:
            faq.pop("@context", None); faq["@id"] = url + "#faq"
            faq = visible_faq(html, faq)  # always what the page shows, in every language
            if faq:
                nodes.append(faq)
        return nodes
    if rel == "blog/index.html":
        return base + [{"@type": "Blog", "@id": url + "#blog", "url": url, "name": "Enfora Journal",
                        "description": meta(html, "description"), "publisher": {"@id": ORG}, "author": {"@id": FOUNDER},
                        "isPartOf": {"@id": WEBSITE}, "inLanguage": lang}]
    if rel.startswith("blog/"):
        bp = find(old, "BlogPosting", "Article") or {}
        post = {"@type": "BlogPosting", "@id": url + "#article", "url": url, "mainEntityOfPage": url,
                "headline": bp.get("headline") or title(html).split(" · ")[0], "description": bp.get("description") or meta(html, "description"),
                "datePublished": bp.get("datePublished") or prop(html, "article:published_time"),
                "image": bp.get("image") or prop(html, "og:image"), "inLanguage": lang,
                "author": {"@id": FOUNDER}, "publisher": {"@id": ORG}, "isPartOf": {"@id": SITE_URL + url_path("blog/index.html", lang) + "#blog"}}
        post["dateModified"] = bp.get("dateModified") or post["datePublished"]
        if not post["datePublished"]:  # waiting for its day in the Journal
            del post["datePublished"], post["dateModified"]
        nodes = base + [post]
        # Questions in an article are the h3 headings that end in "?", each answered by the paragraph below
        faq = [(q, a) for q, a in re.findall(r"<h3>(.*?)</h3>\s*<p>(.*?)</p>", html, re.S) if q.strip().endswith("?")]
        if faq:
            strip = lambda t: re.sub(r"<[^>]+>", "", t).replace("&amp;", "&").strip()
            nodes.append({"@type": "FAQPage", "@id": url + "#faq", "url": url, "inLanguage": lang, "isPartOf": {"@id": url + "#article"},
                          "mainEntity": [{"@type": "Question", "name": strip(q), "acceptedAnswer": {"@type": "Answer", "text": strip(a)}} for q, a in faq]})
        if "case-sol-de-mar" in rel:
            post["about"] = {"@id": SITE_URL + "#sol-de-mar"}
            post["genre"] = "Case study (conceptual project)"
            nodes.append(fictional())
        if "case-undone" in rel:
            post["about"] = {"@id": SITE_URL + "#undone"}
            post["genre"] = "Case study (conceptual project)"
            nodes.append(fictional_undone())
        if "case-endins" in rel:
            post["about"] = {"@id": SITE_URL + "#endins"}
            post["genre"] = "Case study (conceptual project)"
            nodes.append(fictional_endins())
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
   "Hotel website design, branding and direct booking for independent boutique hotels, by a studio in Barcelona with hotel technology experience. Free website review."),
 "guest-journey.html": ("The guest journey, moment by moment · Enfora Studio",
   "From the first search to the next booking: what a hotel guest sees at each moment and what we design there, with Undone, a concept project, as the example."),
 "book.html": ("Direct booking and booking engine integration · Enfora Studio",
   "Booking journeys that make booking direct as easy as on an OTA, connected to your booking engine. Fewer commissions, and guests stay yours."),
 "presence.html": ("New hotel website and direct bookings · Enfora Studio",
   "Digital Presence: a new website for your hotel, villa or spa, visibility in Google and AI assistants, and an easier path to direct bookings."),
 "brand-experience.html": ("Hotel brand and digital experience · Enfora Studio",
   "Brand & Digital Experience: positioning, identity, website, booking and pre-arrival messages for hotels that have changed or are repositioning."),
 "complete-journey.html": ("Guest journey design for hotel openings · Enfora Studio",
   "The Complete Journey: brand, website, booking, pre-arrival and in-room pieces as one story, for hotel openings, renovations and repositionings."),
 "legal.html": ("Legal notice · Enfora Studio", "Who runs Enfora Studio, how this website may be used, intellectual property and applicable law."),
 "privacy.html": ("Privacy and cookies · Enfora Studio", "What data Enfora Studio collects through its contact form, what it is used for, how long it is kept and your rights. Analytics only with your consent."),
 "blog/index.html": ("Journal: design, brand and AI for hotels · Enfora Studio",
   "Notes on UX/UI, brand, SEO, GEO and AI for boutique hotels, villas, spas and wedding venues."),
}
OG_IMG = {"index.html": "share-home.jpg", "guest-journey.html": "share-journey.jpg", "book.html": "svc-phone.jpg",
          "presence.html": "svc-web.jpg",
          "brand-experience.html": "sdm-brand-board2.jpg", "complete-journey.html": "card-sdm.jpg", "blog/index.html": "card-table.jpg"}

def set_meta_tag(html, attr, key, val):
    tag = f'<meta {attr}="{key}" content="{val}">'
    pat = re.compile(rf'<meta {attr}="{re.escape(key)}" content="[^"]*">')
    return pat.sub(tag, html, count=1) if pat.search(html) else html.replace("</title>", "</title>\n" + tag, 1)

META_ES = {
 "index.html": ("Enfora Studio · Diseño web y branding para hoteles boutique",
   "Diseño web, branding y reserva directa para hoteles boutique independientes. Un estudio de Barcelona con experiencia en tecnología hotelera. Pide tu revisión gratuita."),
 "guest-journey.html": ("El viaje del huésped, momento a momento · Enfora Studio",
   "De la primera búsqueda a la siguiente reserva: qué ve el huésped en cada momento y qué diseñamos ahí, con Undone, un proyecto conceptual, como ejemplo."),
 "book.html": ("Reserva directa e integración del motor · Enfora Studio",
   "Recorridos de reserva que hacen que reservar directo sea tan fácil como en una OTA, conectados a tu motor. Menos comisiones y huéspedes propios."),
 "presence.html": ("Web nueva para hotel y reservas directas · Enfora Studio",
   "Presencia digital: una web nueva para tu hotel, villa o spa, visibilidad en Google y en asistentes de IA y un camino más fácil a la reserva directa."),
 "brand-experience.html": ("Marca y experiencia digital para hoteles · Enfora Studio",
   "Marca y experiencia digital: posicionamiento, identidad, web, reserva y mensajes antes de llegar para hoteles que han cambiado o se reposicionan."),
 "complete-journey.html": ("Diseño del viaje del huésped para aperturas · Enfora Studio",
   "El viaje completo: marca, web, reserva, antes de llegar y piezas en la habitación como una sola historia, para aperturas, reformas y reposicionamientos."),
 "blog/index.html": ("Journal: diseño, marca e IA para hoteles · Enfora Studio",
   "Notas sobre UX/UI, marca, SEO, GEO e IA para hoteles boutique, villas, spas y espacios de boda."),
 "legal.html": ("Aviso legal · Enfora Studio", "Quién está detrás de Enfora Studio, cómo se puede usar esta web, propiedad intelectual y ley aplicable."),
 "privacy.html": ("Privacidad y cookies · Enfora Studio", "Qué datos recoge Enfora Studio con su formulario de contacto, para qué los usa, cuánto tiempo los guarda y tus derechos. Analítica solo con tu permiso."),
}
META_CA = {
 "index.html": ("Enfora Studio · Disseny web i branding per a hotels boutique",
   "Disseny web, branding i reserva directa per a hotels boutique independents. Un estudi de Barcelona amb experiència en tecnologia hotelera. Demana la revisió gratuïta."),
 "guest-journey.html": ("El viatge de l’hoste, moment a moment · Enfora Studio",
   "De la primera cerca a la següent reserva: què veu l’hoste a cada moment i què hi dissenyem, amb Undone, un projecte conceptual, com a exemple."),
 "book.html": ("Reserva directa i integració del motor · Enfora Studio",
   "Recorreguts de reserva que fan que reservar directe sigui tan fàcil com en una OTA, connectats al teu motor. Menys comissions i hostes propis."),
 "presence.html": ("Web nova per a hotel i reserves directes · Enfora Studio",
   "Presència digital: una web nova per al teu hotel, vila o spa, visibilitat a Google i en assistents d'IA i un camí més fàcil a la reserva directa."),
 "brand-experience.html": ("Marca i experiència digital per a hotels · Enfora Studio",
   "Marca i experiència digital: posicionament, identitat, web, reserva i missatges abans d'arribar per a hotels que han canviat o es reposicionen."),
 "complete-journey.html": ("Disseny del viatge de l'hoste per a obertures · Enfora Studio",
   "El viatge complet: marca, web, reserva, abans d'arribar i peces a l'habitació com una sola història, per a obertures, reformes i reposicionaments."),
 "blog/index.html": ("Journal: disseny, marca i IA per a hotels · Enfora Studio",
   "Notes sobre UX/UI, marca, SEO, GEO i IA per a hotels boutique, vil·les, spas i espais de casament."),
 "legal.html": ("Avís legal · Enfora Studio", "Qui hi ha darrere d'Enfora Studio, com es pot fer servir aquest web, propietat intel·lectual i llei aplicable."),
 "privacy.html": ("Privacitat i galetes · Enfora Studio", "Quines dades recull Enfora Studio amb el formulari de contacte, per a què les fa servir, quant de temps les guarda i els teus drets. Analítica només amb el teu permís."),
}
META = {"en": PAGE_META, "es": META_ES, "ca": META_CA}
LOCALE = {"en": "en_GB", "es": "es_ES", "ca": "ca_ES"}
ALT_RE = re.compile(r'<link rel="alternate" hreflang="[^"]*" href="[^"]*">\n?')

def head_meta(rel, html):
    lang, base = split(rel)
    loc = localized()
    if base not in loc:
        return html
    url = SITE_URL + url_path(base, lang)
    if base in META[lang]:
        t, d = META[lang][base]
        html = re.sub(r"<title>.*?</title>", f"<title>{t}</title>", html, count=1, flags=re.S)
        html = set_meta_tag(html, "name", "description", d)
        img = SITE_URL + "img/" + OG_IMG.get(base, "share-home.jpg")
        for k, v in [("og:type", "website"), ("og:site_name", "Enfora Studio"), ("og:title", t), ("og:description", d), ("og:image", img)]:
            html = set_meta_tag(html, "property", k, v)
    html = set_meta_tag(html, "property", "og:url", url)
    html = set_meta_tag(html, "property", "og:locale", LOCALE[lang])
    html = set_meta_tag(html, "name", "twitter:card", "summary_large_image")
    can = f'<link rel="canonical" href="{url}">'
    html = re.sub(r'<link rel="canonical" href="[^"]*">', can, html, count=1) if 'rel="canonical"' in html else html.replace("</title>", "</title>\n" + can, 1)
    html = ALT_RE.sub("", html)
    alts = "".join(f'<link rel="alternate" hreflang="{l}" href="{SITE_URL + url_path(base, l)}">\n' for l in ("en", "es", "ca"))
    alts += f'<link rel="alternate" hreflang="x-default" href="{SITE_URL + url_path(base, "en")}">\n'
    html = html.replace(can, can + "\n" + alts.rstrip("\n"), 1)
    return html

ALT = {
 "sdm-ipad": "Sol de Mar guest portal on the front desk iPad (concept project)",
 "sdm-letter": "Sol de Mar welcome letter on the house paper, next to a wax-sealed envelope (concept project)",
 "bench-sea": "Stone bench with cushions on a terrace facing the sea",
 "blog-trabajo-prints": "Printed photographs of a small stone hotel laid out on a table: a bedroom, stairs, a breakfast table, a green door and a pool",
 "card-table": "Welcome card and envelopes on a stone table with burgundy flowers",
 "house-sunset": "Stone house with bougainvillea and a pool at sunset",
 "logo": "Enfora Studio", "logo-cream": "Enfora Studio",
 "wedding-sunset": "Candlelit table with burgundy flowers beside an infinity pool at sunset",
 "svc-web": "Hotel website on a desktop screen and a phone",
 "svc-brand-sdm": "Sol de Mar stationery, moodboard and fabric swatches (concept project)",
 "svc-brand-kit": "Sol de Mar brand pieces: book, menu, envelope, key card and key (concept project)",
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
 "mk-room-w": "Welcome card and key sleeve for the room, shown over a suite (Sol de Mar concept)",
 "mk-arr-m": "In-room welcome card shown on a phone (Sol de Mar concept)",
 "envelopes": "Envelopes sealed with burgundy wax on a wooden table",
 "ed-ask": "Phone on an unfolded map, asking an AI assistant for a hotel near the sea, next to a pair of sunglasses",
 "ed-search": "Phone on an unfolded map, searching Google for a hotel near the sea, next to a pair of sunglasses",
 "share-home": "Hands with a coffee and a phone about to book a room, on crumpled cream linen",
 "ed-tiles": "Patterned hydraulic tile floor in dark red, cream and blue",
 "calendar-2027-01": "January 2027 calendar for hoteliers, with handwritten notes, flags on the public holidays, a key, a suitcase and a brass bell",
 "cal-badge": "Trade fair badge with the photo and name of Martina Solés, from Enfora Studio, next to a Barcelona to Madrid train ticket and a brass lamp",
 "cal-baubles": "Open box of red and gold Christmas baubles on a hotel carpet",
 "cal-loungers": "Four folded green striped sun loungers and a closed parasol, stored against a white wall",
 "cal-hanger": "Cream door hanger on the brass doorknob of a wine-red hotel room door",
 "ed-seven": "Brass number 7 hanging crooked from one screw on a green hotel room door",
 "ed-ledger": "Open handwritten reservations ledger with a fountain pen and a brass bell",
 "ed-tape": "Tape measure stretched across a hotel bed made with white linen",
 "ed-bell": "Brass reception bell and a room key with a wine-red leather tag on white linen",
 "ed-tray": "Room service tray with a silver cloche, a flower and a key on a white bed",
 "ed-clock": "Brass travel clock and a glass of water beside an unmade bed",
 "ed-bedside": "Open book, glasses and a glass of water under a brass bedside lamp",
 "ed-door": "Wine-red door open onto a small hotel reception",
 "ed-postcard": "Handwritten postcard and a wax-sealed envelope on a white pillow",
 "ed-keys": "Wooden key board with rows of keys on wine-red leather tags",
 "ed-shoes": "Pair of leather shoes outside a green hotel room door",
 "ed-chairs": "Bentwood chairs turned upside down on a table with a white cloth, against a green wall",
 "ed-doors": "Three wine-red doors in a row in a hotel corridor with green carpet",
 "ed-trolley": "Wheel of a brass luggage trolley with a leather suitcase, on a checkered floor",
 "ed-lift": "Brass call button of an old hotel lift, with the door open and a red velvet stool inside",
 "ed-bed": "Unmade hotel bed seen from above, with two pillows and a yellow blanket",
 "ed-armchairs": "Two wine-red velvet armchairs with a small brass table and a lamp between them",
 "ed-layouts": "Five printed page layouts for a hotel website, pinned in a row on a grey board",
 "blog-trends-suitcase": "Wine-red suitcase with a 2027 tag on a patterned hotel carpet",
 "blog-trends-breakfast": "Breakfast for one on a white tablecloth, with a single cup of coffee",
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

def translate_alts(rel, html):
    """es/ and ca/ pages: alt texts and aria-labels in their own language."""
    lang, _ = split(rel)
    if lang == "en":
        return html
    i = 0 if lang == "es" else 1
    def im(m):
        n = f"{m.group(1)}-{lang}{m.group(2)}"
        return "img/" + n if os.path.exists(os.path.join(ROOT, "img", n)) else m.group(0)
    html = re.sub(r"img/([\w-]+?)((?:-(?:560|800|900))?\.(?:webp|jpg))", im, html)
    def tr(m):
        t = ALT_TR.get(m.group(2))
        return f'{m.group(1)}="{t[i]}"' if t else m.group(0)
    return re.sub(r'\b(alt|aria-label)="([^"]+)"', tr, html)

def hoist_styles(html):
    """Move <style> blocks that sit in the body into the end of <head>, in the same order.
    Styles parsed late made the first paint change once they arrived (layout shift on mobile)."""
    i = html.find("<body")
    if i < 0:
        return html
    head, body = html[:i], html[i:]
    parts = re.split(r"(<script\b.*?</script>)", body, flags=re.S)
    moved = []
    for k in range(0, len(parts), 2):
        def take(m):
            moved.append(m.group(0))
            return ""
        parts[k] = re.sub(r"<style\b[^>]*>.*?</style>\n?", take, parts[k], flags=re.S)
    if not moved:
        return html
    return head.replace("</head>", "\n".join(moved) + "\n</head>", 1) + "".join(parts)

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
        if "srcset=" not in tag and src.endswith(".webp") and "-800." not in src and "-560." not in src:
            base = src[:-5]
            loc = os.path.normpath(os.path.join(os.path.dirname(os.path.join(ROOT, rel)), base))
            d = dims(rel, src)
            if d and os.path.exists(loc + "-560.webp") and d[1] > d[0]:
                tag = tag.replace("<img", f'<img srcset="{base}-560.webp 560w, {src} {d[0]}w" sizes="(max-width: 860px) 50vw, 300px"', 1)
            elif d and os.path.exists(loc + "-800.webp") and d[0] > 800:
                tag = tag.replace("<img", f'<img srcset="{base}-800.webp 800w, {src} {d[0]}w" sizes="(max-width: 860px) 100vw, 60vw"', 1)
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

def sitemap():
    today = datetime.date.today().isoformat()
    rows = []
    for base in localized():
        alts = "".join(f'<xhtml:link rel="alternate" hreflang="{l}" href="{SITE_URL + url_path(base, l)}"/>' for l in ("en", "es", "ca"))
        alts += f'<xhtml:link rel="alternate" hreflang="x-default" href="{SITE_URL + url_path(base, "en")}"/>'
        for l in ("en", "es", "ca"):
            rows.append(f"<url><loc>{SITE_URL + url_path(base, l)}</loc><lastmod>{today}</lastmod>{alts}</url>")
    xml = ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
           'xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + "\n".join(rows) + "\n</urlset>\n")
    open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8").write(xml)
    return len(rows)

ROBOTS = """User-agent: *
Allow: /
Disallow: /admin/

# AI crawlers welcome
User-agent: GPTBot
Allow: /
User-agent: OAI-SearchBot
Allow: /
User-agent: ClaudeBot
Allow: /
User-agent: PerplexityBot
Allow: /
User-agent: Google-Extended
Allow: /

Sitemap: {SITE}sitemap.xml
Sitemap: {SITE}livingreport/sitemap.xml
"""

def run():
    pages = []
    for d in ("", "blog", "sol-de-mar", "es", "es/blog", "ca", "ca/blog"):
        pages += glob.glob(os.path.join(ROOT, d, "*.html"))
    for p in sorted(pages):
        rel = os.path.relpath(p, ROOT).replace(os.sep, "/")
        html = open(p, encoding="utf-8").read()
        if rel in DEMO:
            html = demo(rel, html)
        else:
            html = head_meta(rel, html)
            html = images(rel, html)
            html = hoist_styles(html)
            html = translate_alts(rel, html)
            graph = {"@context": "https://schema.org", "@graph": page_nodes(rel, html)}
            tag = f'<script type="application/ld+json">{json.dumps(graph, ensure_ascii=False)}</script>\n'
            html = LD_RE.sub("", html)
            html = html.replace("</head>", tag + "</head>", 1)
        open(p, "w", encoding="utf-8").write(html)
    n = sitemap()
    open(os.path.join(ROOT, "robots.txt"), "w", encoding="utf-8").write(ROBOTS.replace("{SITE}", SITE_URL))
    tpl = os.path.join(ROOT, "tools", "llms.template.md")
    if os.path.exists(tpl):
        open(os.path.join(ROOT, "llms.txt"), "w", encoding="utf-8").write(open(tpl, encoding="utf-8").read().replace("{SITE}", SITE_URL))
    print(f"seo: {len(pages)} pages, sitemap {n} URLs")

if __name__ == "__main__":
    run()
