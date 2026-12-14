"""Guest email templates (booking confirmation, pre-arrival, arrival day).

Email-safe HTML: 600px tables, inline styles, web-safe fonts, JPG images on absolute URLs.
Placeholders use {{double_braces}} so they can be mapped to each engine/PMS merge tags
(Mews, Cloudbeds, Mirai, Amenitiz… each has its own names for the same fields).

Output:
  emails/{en,es,ca}/{confirmation,pre-arrival,arrival}.html   templates with placeholders
  emails/index.html                                            preview page (noindex) with sample data

Run: python3 tools/build_emails.py
"""
import html, os, re, sys

sys.path.insert(0, os.path.dirname(__file__))
from seo import SITE_URL

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "emails")
IMG = SITE_URL + "sol-de-mar/img/"

# Brand (Sol de Mar example). For a client, change these and rebuild.
B = {
    "name": "Sol de Mar",
    "place": "Costa Brava",
    "paper": "#F6EFE3", "sand": "#ECE2D2", "ink": "#2A221D", "mute": "#7A6C61",
    "accent": "#8A2A2E", "sea": "#24475A",
    "serif": "Georgia, 'Times New Roman', serif",
    "sans": "Helvetica, Arial, sans-serif",
}

FIELDS = ["guest_name", "booking_ref", "checkin", "checkout", "nights", "guests", "room", "total",
          "portal_url", "manage_url", "checkin_time", "checkout_time", "address", "maps_url",
          "phone", "whatsapp_url", "hotel_email"]

SAMPLE = {
    "en": {"guest_name": "Laura", "booking_ref": "SDM-2961", "checkin": "Sun 27 December", "checkout": "Wed 30 December",
           "nights": "3", "guests": "2 adults", "room": "Arches Suite", "total": "1,470 €", "checkin_time": "from 3 pm",
           "checkout_time": "until 12 noon"},
    "es": {"guest_name": "Laura", "booking_ref": "SDM-2961", "checkin": "dom 27 de diciembre", "checkout": "mié 30 de diciembre",
           "nights": "3", "guests": "2 adultos", "room": "Suite de los Arcos", "total": "1.470 €", "checkin_time": "desde las 15:00",
           "checkout_time": "hasta las 12:00"},
    "ca": {"guest_name": "Laura", "booking_ref": "SDM-2961", "checkin": "dg 27 de desembre", "checkout": "dc 30 de desembre",
           "nights": "3", "guests": "2 adults", "room": "Suite dels Arcs", "total": "1.470 €", "checkin_time": "a partir de les 15:00",
           "checkout_time": "fins a les 12:00"},
}
for l in SAMPLE:
    SAMPLE[l].update({"portal_url": SITE_URL + "sol-de-mar/my-stay.html", "manage_url": SITE_URL + "sol-de-mar/my-stay.html",
                      "address": "Cala de les Oliveres, Costa Brava", "maps_url": "https://maps.google.com/?q=Costa+Brava",
                      "phone": "+34 972 000 000", "whatsapp_url": "https://wa.me/34600000000", "hotel_email": "hola@soldemar.example"})

T = {
 "en": {
  "labels": {"ref": "Reference", "in": "Arrival", "out": "Departure", "nights": "Nights", "guests": "Guests", "room": "Room", "total": "Total",
             "help": "Anything you need, just reply to this email or write to us on WhatsApp.", "wa": "WhatsApp", "map": "How to get here",
             "foot": "You receive this email because you booked a stay with us."},
  "confirmation": {
    "subject": "Your stay at {hotel} is booked · {{booking_ref}}",
    "pre": "{{checkin}} to {{checkout}} · {{room}}",
    "kicker": "Booking confirmed", "title": "See you soon, <em>{{guest_name}}.</em>",
    "intro": "Your room is waiting for you. Here are the details of your stay; keep this email, it has everything you need.",
    "cta": "Manage your stay", "img": "house-sunset.jpg",
    "after": "A few days before you arrive we'll write again with how to get here and a few ideas for your days by the sea."},
  "pre-arrival": {
    "subject": "Seven days to go · {hotel}",
    "pre": "How to get here, check-in and a few plans for your days",
    "kicker": "In a week", "title": "The sea is <em>almost ready.</em>",
    "intro": "Hi {{guest_name}}, there's a week to go. To make your arrival easy, you can do your check-in now and tell us anything we should know.",
    "cta": "Check in online", "img": "dinner-sunset.jpg",
    "after": "In your guest page you'll also find the spa, dinner on the terrace and boat trips to the coves, so you can book them before you arrive."},
  "arrival": {
    "subject": "Welcome to {hotel}",
    "pre": "Your room is ready from {{checkin_time}}",
    "kicker": "Today", "title": "Welcome <em>home.</em>",
    "intro": "Hi {{guest_name}}, today's the day. Your room will be ready {{checkin_time}}. If you arrive earlier, leave your bags with us and go down to the cove.",
    "cta": "Open your guest page", "img": "suite-sunset.jpg",
    "after": "Check-out is {{checkout_time}}. We're here for anything you need."},
 },
 "es": {
  "labels": {"ref": "Referencia", "in": "Llegada", "out": "Salida", "nights": "Noches", "guests": "Huéspedes", "room": "Habitación", "total": "Total",
             "help": "Para cualquier cosa, responde a este email o escríbenos por WhatsApp.", "wa": "WhatsApp", "map": "Cómo llegar",
             "foot": "Recibes este email porque has reservado una estancia con nosotros."},
  "confirmation": {
    "subject": "Tu estancia en {hotel} está reservada · {{booking_ref}}",
    "pre": "Del {{checkin}} al {{checkout}} · {{room}}",
    "kicker": "Reserva confirmada", "title": "Hasta pronto, <em>{{guest_name}}.</em>",
    "intro": "Tu habitación te espera. Aquí tienes los detalles de tu estancia; guarda este email, tiene todo lo que necesitas.",
    "cta": "Gestionar tu estancia", "img": "house-sunset.jpg",
    "after": "Unos días antes de tu llegada te escribiremos con cómo llegar y algunas ideas para tus días junto al mar."},
  "pre-arrival": {
    "subject": "Faltan siete días · {hotel}",
    "pre": "Cómo llegar, el check-in y algunos planes para tus días",
    "kicker": "En una semana", "title": "El mar ya <em>casi está.</em>",
    "intro": "Hola, {{guest_name}}: falta una semana. Para que llegar sea fácil, puedes hacer ya el check-in y contarnos lo que debamos saber.",
    "cta": "Hacer el check-in", "img": "dinner-sunset.jpg",
    "after": "En tu página de huésped también tienes el spa, la cena en la terraza y las salidas en barco a las calas, para reservarlos antes de llegar."},
  "arrival": {
    "subject": "Te damos la bienvenida a {hotel}",
    "pre": "Tu habitación está lista {{checkin_time}}",
    "kicker": "Hoy", "title": "Ya estás <em>en casa.</em>",
    "intro": "Hola, {{guest_name}}: hoy es el día. Tu habitación estará lista {{checkin_time}}. Si llegas antes, déjanos las maletas y baja a la cala.",
    "cta": "Abrir tu página de huésped", "img": "suite-sunset.jpg",
    "after": "La salida es {{checkout_time}}. Estamos aquí para lo que necesites."},
 },
 "ca": {
  "labels": {"ref": "Referència", "in": "Arribada", "out": "Sortida", "nights": "Nits", "guests": "Hostes", "room": "Habitació", "total": "Total",
             "help": "Per a qualsevol cosa, respon aquest correu o escriu-nos per WhatsApp.", "wa": "WhatsApp", "map": "Com arribar-hi",
             "foot": "Reps aquest correu perquè has reservat una estada amb nosaltres."},
  "confirmation": {
    "subject": "La teva estada a {hotel} està reservada · {{booking_ref}}",
    "pre": "Del {{checkin}} al {{checkout}} · {{room}}",
    "kicker": "Reserva confirmada", "title": "Fins aviat, <em>{{guest_name}}.</em>",
    "intro": "La teva habitació t'espera. Aquí tens els detalls de la teva estada; guarda aquest correu, hi ha tot el que necessites.",
    "cta": "Gestionar la teva estada", "img": "house-sunset.jpg",
    "after": "Uns dies abans d'arribar t'escriurem amb com arribar-hi i algunes idees per als teus dies vora el mar."},
  "pre-arrival": {
    "subject": "Falten set dies · {hotel}",
    "pre": "Com arribar-hi, el check-in i alguns plans per als teus dies",
    "kicker": "D'aquí a una setmana", "title": "El mar ja <em>gairebé hi és.</em>",
    "intro": "Hola, {{guest_name}}: falta una setmana. Perquè arribar sigui fàcil, ja pots fer el check-in i explicar-nos el que hàgim de saber.",
    "cta": "Fer el check-in", "img": "dinner-sunset.jpg",
    "after": "A la teva pàgina d'hoste també tens l'spa, el sopar a la terrassa i les sortides en barca a les cales, per reservar-los abans d'arribar."},
  "arrival": {
    "subject": "Et donem la benvinguda a {hotel}",
    "pre": "La teva habitació és a punt {{checkin_time}}",
    "kicker": "Avui", "title": "Ja ets <em>a casa.</em>",
    "intro": "Hola, {{guest_name}}: avui és el dia. La teva habitació serà a punt {{checkin_time}}. Si arribes abans, deixa'ns les maletes i baixa a la cala.",
    "cta": "Obrir la teva pàgina d'hoste", "img": "suite-sunset.jpg",
    "after": "La sortida és {{checkout_time}}. Som aquí per al que necessitis."},
 },
}
KINDS = ["confirmation", "pre-arrival", "arrival"]


def em(s):
    return s.replace("<em>", f'<em style="font-style:italic;color:{B["accent"]}">')


def row(label, val):
    return (f'<tr><td style="padding:12px 0;border-bottom:1px solid {B["sand"]};font:12px/1.4 {B["sans"]};letter-spacing:.12em;'
            f'text-transform:uppercase;color:{B["mute"]}">{label}</td>'
            f'<td align="right" style="padding:12px 0;border-bottom:1px solid {B["sand"]};font:17px/1.4 {B["serif"]};color:{B["ink"]}">{val}</td></tr>')


def render(lang, kind):
    L, K = T[lang]["labels"], T[lang][kind]
    hotel = B["name"]
    subject = K["subject"].replace("{hotel}", hotel)
    details = ""
    if kind == "confirmation":
        details = (row(L["ref"], "{{booking_ref}}") + row(L["in"], "{{checkin}}") + row(L["out"], "{{checkout}}") +
                   row(L["nights"], "{{nights}}") + row(L["guests"], "{{guests}}") + row(L["room"], "{{room}}") + row(L["total"], "{{total}}"))
    else:
        details = row(L["in"], "{{checkin}}") + row(L["out"], "{{checkout}}") + row(L["room"], "{{room}}")
    cta_url = "{{manage_url}}" if kind == "confirmation" else "{{portal_url}}"
    return f"""<!doctype html>
<html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="x-apple-disable-message-reformatting"><meta name="color-scheme" content="light"><title>{html.escape(subject)}</title>
<style>@media(max-width:620px){{.w{{width:100%!important}}.p{{padding-left:24px!important;padding-right:24px!important}}.h{{font-size:32px!important}}}}</style>
</head>
<body style="margin:0;padding:0;background:{B["sand"]}">
<div style="display:none;max-height:0;overflow:hidden;opacity:0">{K["pre"]}</div>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="background:{B["sand"]}"><tr><td align="center" style="padding:24px 12px">
<table role="presentation" class="w" width="600" cellpadding="0" cellspacing="0" border="0" style="width:600px;max-width:600px;background:{B["paper"]}">
 <tr><td class="p" align="center" style="padding:32px 48px 24px;font:22px/1 {B["serif"]};letter-spacing:.32em;text-transform:uppercase;color:{B["sea"]}">{hotel}</td></tr>
 <tr><td><img src="{IMG}{K["img"]}" width="600" alt="{hotel}, {B["place"]}" style="display:block;width:100%;max-width:600px;height:auto;border:0"></td></tr>
 <tr><td class="p" style="padding:40px 48px 8px">
  <p style="margin:0 0 16px;font:12px/1.4 {B["sans"]};letter-spacing:.2em;text-transform:uppercase;color:{B["accent"]}">{K["kicker"]}</p>
  <h1 class="h" style="margin:0 0 20px;font:400 38px/1.15 {B["serif"]};color:{B["ink"]}">{em(K["title"])}</h1>
  <p style="margin:0;font:17px/1.6 {B["serif"]};color:{B["ink"]}">{K["intro"]}</p>
 </td></tr>
 <tr><td class="p" style="padding:24px 48px 8px"><table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">{details}</table></td></tr>
 <tr><td class="p" style="padding:32px 48px 8px">
  <table role="presentation" cellpadding="0" cellspacing="0" border="0"><tr><td style="background:{B["accent"]};border-radius:999px">
  <a href="{cta_url}" style="display:inline-block;padding:16px 32px;font:13px/1 {B["sans"]};letter-spacing:.16em;text-transform:uppercase;color:#ffffff;text-decoration:none">{K["cta"]}</a>
  </td></tr></table>
 </td></tr>
 <tr><td class="p" style="padding:24px 48px 40px"><p style="margin:0;font:16px/1.6 {B["serif"]};color:{B["ink"]}">{K["after"]}</p></td></tr>
 <tr><td class="p" style="padding:28px 48px;background:{B["sea"]}">
  <p style="margin:0 0 12px;font:15px/1.6 {B["serif"]};color:{B["paper"]}">{L["help"]}</p>
  <p style="margin:0;font:13px/1.6 {B["sans"]};color:{B["paper"]}">
   <a href="{{{{whatsapp_url}}}}" style="color:{B["paper"]}">{L["wa"]}</a> &nbsp;·&nbsp; <a href="tel:{{{{phone}}}}" style="color:{B["paper"]}">{{{{phone}}}}</a> &nbsp;·&nbsp; <a href="{{{{maps_url}}}}" style="color:{B["paper"]}">{L["map"]}</a>
  </p>
 </td></tr>
 <tr><td class="p" align="center" style="padding:24px 48px;font:12px/1.6 {B["sans"]};color:{B["mute"]}">{hotel} · {{{{address}}}}<br>{L["foot"]}</td></tr>
</table>
</td></tr></table>
</body></html>
"""


def fill(s, data):
    return re.sub(r"\{\{(\w+)\}\}", lambda m: html.escape(data.get(m.group(1), m.group(0))), s)


def run():
    for lang in T:
        os.makedirs(os.path.join(OUT, lang), exist_ok=True)
        for kind in KINDS:
            with open(os.path.join(OUT, lang, kind + ".html"), "w") as f:
                f.write(render(lang, kind))
    names = {"es": ["Confirmación", "Siete días antes", "El día de llegada"]}
    tabs = "".join(f'<button type="button" data-l="{l}" aria-pressed="{str(l=="es").lower()}">{l.upper()}</button>' for l in T)
    cards = ""
    for lang in T:
        for i, kind in enumerate(KINDS):
            src = fill(render(lang, kind), SAMPLE[lang])
            # in the preview, links open the real page (not inside the small frame)
            src = src.replace("<head>", '<head><base target="_top">', 1) if "<head>" in src else '<base target="_top">' + src
            subj = T[lang][kind]["subject"].replace("{hotel}", B["name"])
            subj = fill(subj, SAMPLE[lang])
            cards += (f'<figure data-lang="{lang}"{"" if lang=="es" else " hidden"}><figcaption><b>{names["es"][i]}</b><span>{html.escape(subj)}</span>'
                      f'<a href="{lang}/{kind}.html">Plantilla</a></figcaption>'
                      f'<iframe title="{html.escape(subj)}" loading="lazy" srcdoc="{html.escape(src, quote=True)}"></iframe></figure>')
    fields = "".join(f"<code>{{{{{x}}}}}</code> " for x in FIELDS)
    page = f"""<!doctype html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex, nofollow"><title>Emails del huésped · Enfora</title>
<style>
:root{{--ink:#2E1F1A;--paper:#F5E9DA;--wine:#681E30;--line:rgba(46,31,26,.16)}}
body{{margin:0;background:var(--paper);color:var(--ink);font:16px/1.6 Georgia,serif}}
main{{max-width:1240px;margin:0 auto;padding:48px 16px 80px}}
h1{{font-weight:400;font-size:clamp(32px,5vw,48px);line-height:1.1;margin:0 0 16px}}h1 em{{color:#A64C54}}
p{{max-width:680px}}.tabs{{display:flex;gap:8px;margin:32px 0}}
.tabs button{{font:12px/1 Helvetica,Arial,sans-serif;letter-spacing:.14em;border:1px solid var(--line);background:#fff;border-radius:999px;padding:10px 16px;cursor:pointer;color:var(--ink)}}
.tabs button[aria-pressed=true]{{background:var(--wine);color:#fff;border-color:var(--wine)}}
.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(340px,1fr));gap:24px}}
figure{{margin:0;background:#fff;border:1px solid var(--line);border-radius:16px;overflow:hidden}}figure[hidden]{{display:none}}
figcaption{{display:grid;gap:2px;padding:16px 18px;font:14px/1.4 Helvetica,Arial,sans-serif;border-bottom:1px solid var(--line)}}
figcaption span{{color:#7A6C61}}figcaption a{{color:var(--wine);font-size:13px}}
iframe{{display:block;width:100%;height:760px;border:0;background:#ECE2D2}}
code{{font-size:13px;background:#fff;border:1px solid var(--line);border-radius:6px;padding:1px 6px;line-height:2.2}}
</style></head><body><main>
<h1>Emails del huésped, <em>con la marca del hotel.</em></h1>
<p>Tres emails para el momento Anticipar: la confirmación, siete días antes y el día de llegada. Son plantillas HTML seguras para email (tablas, estilos en línea, ancho de 600 px) y se pegan en el motor o el PMS del hotel, que es quien las envía. Aquí van con la marca de Sol de Mar, un proyecto conceptual.</p>
<div class="tabs">{tabs}</div>
<div class="grid">{cards}</div>
<h2 style="font-weight:400;margin-top:56px">Campos</h2>
<p>Cada motor llama distinto a los mismos datos. Al instalarlas, se cambia cada campo por la etiqueta del motor del hotel (por ejemplo, el nombre del huésped o la fecha de llegada).</p>
<p>{fields}</p>
</main>
<script>document.querySelectorAll('.tabs button').forEach(function(b){{b.addEventListener('click',function(){{document.querySelectorAll('.tabs button').forEach(function(x){{x.setAttribute('aria-pressed',x===b)}});document.querySelectorAll('figure').forEach(function(f){{f.hidden=f.dataset.lang!==b.dataset.l}});try{{localStorage.setItem('soldemar-lang',b.dataset.l);localStorage.setItem('enfora-lang',b.dataset.l)}}catch(e){{}}}})}});try{{localStorage.setItem('soldemar-lang','es')}}catch(e){{}}</script>
</body></html>
"""
    with open(os.path.join(OUT, "index.html"), "w") as f:
        f.write(page)
    print("emails:", len(T) * len(KINDS), "templates")


if __name__ == "__main__":
    run()
