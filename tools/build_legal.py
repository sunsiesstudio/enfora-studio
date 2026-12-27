"""Legal notice (aviso legal) and privacy & cookies pages, in EN with ES/CA dictionaries.

The English pages are written to legal.html and privacy.html; build_i18n then makes es/ and ca/.
Fill OWNER below when the details are ready; empty values show as "pending".
The texts can be edited in the admin: once content/pages/legal.json and privacy.json exist, they are what
gets published, and the texts below are only the starting point (keep the number of paragraphs the same).

Not legal advice: have a lawyer or a gestoría review the final text.

Run via: python3 tools/build.py
"""
import json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

OWNER = {
    "name": "Martina Solés Caldés",
    "nif": "39437615K",          # NIF/DNI of the owner
    "address": "C/ Mercancies, 16, 07300 Inca (Illes Balears)",  # postal address for legal notices
    "email": "hola@enforastudio.com",  # contact email
}
FORM_PROVIDER = "Formspree"   # service that receives the contact form
UPDATED = {"en": "14 December 2026", "es": "14 de diciembre de 2026", "ca": "14 de desembre de 2026"}
PENDING = {"en": "[pending]", "es": "[pendiente]", "ca": "[pendent]"}


def v(key, lang):
    return OWNER[key] or PENDING[lang]


def mail(lang):
    e = OWNER["email"]
    return f'<a href="mailto:{e}">{e}</a>' if e else PENDING[lang]


def legal(lang):
    n, nif, addr, em = OWNER["name"], v("nif", lang), v("address", lang), mail(lang)
    return {
     "en": [
      ("h1", "Legal notice"),
      ("upd", f"Last updated: {UPDATED['en']}"),
      ("h2", "Who we are"),
      ("p", f"This website belongs to {n}, who works under the trade name Enfora Studio. NIF: {nif}. Address: {addr}. Email: {em}."),
      ("p", "Enfora Studio designs brand, websites and guest experience for boutique hotels, villas, spas and wedding venues."),
      ("h2", "Use of this website"),
      ("p", "By using this website you agree to use it lawfully and not to damage it or make it harder for others to use. The information here describes our services in general terms; the scope, timing and price of each project are agreed in a written proposal."),
      ("h2", "Intellectual property"),
      ("p", "Texts, designs, images, code and the Enfora Studio brand belong to Enfora Studio or are used with permission. You can share links to any page; please ask us before reusing content."),
      ("p", "Sol de Mar is a concept project: a fictional hotel created by Enfora Studio to show its work. Any resemblance to a real business is unintended."),
      ("h2", "Links and liability"),
      ("p", "We take care to keep this website accurate and available, but we cannot guarantee that it is free of errors or interruptions. Links to other websites are provided for convenience; we are not responsible for their content."),
      ("h2", "Applicable law"),
      ("p", "This notice is governed by Spanish law. Any dispute will be handled by the courts that the law designates; where the law allows a choice, the courts of Barcelona."),
     ],
     "es": [
      ("h1", "Aviso legal"),
      ("upd", f"Última actualización: {UPDATED['es']}"),
      ("h2", "Quiénes somos"),
      ("p", f"Esta web pertenece a {n}, que trabaja con el nombre comercial Enfora Studio. NIF: {nif}. Domicilio: {addr}. Email: {em}."),
      ("p", "Enfora Studio diseña marca, web y experiencia del huésped para hoteles boutique, villas, spas y espacios para bodas."),
      ("h2", "Uso de la web"),
      ("p", "Al usar esta web te comprometes a hacerlo de forma lícita y a no dañarla ni dificultar que otras personas la usen. La información describe nuestros servicios de forma general; el alcance, los plazos y el precio de cada proyecto se acuerdan en una propuesta por escrito."),
      ("h2", "Propiedad intelectual"),
      ("p", "Los textos, diseños, imágenes, código y la marca Enfora Studio pertenecen a Enfora Studio o se usan con permiso. Puedes compartir enlaces a cualquier página; si quieres reutilizar contenido, pregúntanos antes."),
      ("p", "Sol de Mar es un proyecto conceptual: un hotel ficticio creado por Enfora Studio para mostrar su trabajo. Cualquier parecido con un negocio real es casual."),
      ("h2", "Enlaces y responsabilidad"),
      ("p", "Cuidamos que la web sea correcta y esté disponible, pero no podemos garantizar que no tenga errores ni interrupciones. Los enlaces a otras webs se ofrecen por comodidad; no somos responsables de su contenido."),
      ("h2", "Ley aplicable"),
      ("p", "Este aviso se rige por la ley española. Cualquier conflicto se resolverá en los juzgados que indique la ley; cuando la ley permita elegir, en los de Barcelona."),
     ],
     "ca": [
      ("h1", "Avís legal"),
      ("upd", f"Darrera actualització: {UPDATED['ca']}"),
      ("h2", "Qui som"),
      ("p", f"Aquest web pertany a {n}, que treballa amb el nom comercial Enfora Studio. NIF: {nif}. Domicili: {addr}. Correu: {em}."),
      ("p", "Enfora Studio dissenya marca, web i experiència de l'hoste per a hotels boutique, vil·les, spas i espais per a casaments."),
      ("h2", "Ús del web"),
      ("p", "En fer servir aquest web et comprometes a fer-ho de manera lícita i a no malmetre'l ni dificultar que altres persones l'utilitzin. La informació descriu els nostres serveis de manera general; l'abast, els terminis i el preu de cada projecte s'acorden en una proposta per escrit."),
      ("h2", "Propietat intel·lectual"),
      ("p", "Els textos, dissenys, imatges, codi i la marca Enfora Studio pertanyen a Enfora Studio o s'utilitzen amb permís. Pots compartir enllaços a qualsevol pàgina; si vols reutilitzar contingut, pregunta'ns abans."),
      ("p", "Sol de Mar és un projecte conceptual: un hotel fictici creat per Enfora Studio per mostrar la seva feina. Qualsevol semblança amb un negoci real és casual."),
      ("h2", "Enllaços i responsabilitat"),
      ("p", "Tenim cura que el web sigui correcte i estigui disponible, però no podem garantir que no tingui errors ni interrupcions. Els enllaços a altres webs s'ofereixen per comoditat; no som responsables del seu contingut."),
      ("h2", "Llei aplicable"),
      ("p", "Aquest avís es regeix per la llei espanyola. Qualsevol conflicte es resoldrà als jutjats que indiqui la llei; quan la llei permeti triar, als de Barcelona."),
     ],
    }[lang]


def privacy(lang):
    n, em = OWNER["name"], mail(lang)
    fp = FORM_PROVIDER
    return {
     "en": [
      ("h1", "Privacy and cookies"),
      ("upd", f"Last updated: {UPDATED['en']}"),
      ("h2", "Who looks after your data"),
      ("p", f"{n} (Enfora Studio). NIF: {v('nif','en')}. Email: {em}."),
      ("h2", "What we collect"),
      ("p", "Only what you send us through the contact form: your name, email, the name of your place, its website, the services you are interested in and your message. We also receive the language and the page you wrote from."),
      ("p", "Only if you accept analytics in the banner: how the site is used (pages visited, clicks, scrolling, device and approximate location), through Google Analytics and Microsoft Clarity. Clarity records anonymised sessions and masks what you type in forms."),
      ("h2", "What we use it for"),
      ("p", "To reply to you and, if you ask for it, to prepare a proposal. Analytics data is only used to improve the website. We do not send newsletters or advertising, and we never sell your data."),
      ("h2", "Legal basis"),
      ("p", "Your consent when you send the form, and the steps you ask us to take before a possible contract (article 6.1.a and 6.1.b of the GDPR). For analytics, your consent in the cookie banner, which you can withdraw at any time."),
      ("h2", "How long we keep it"),
      ("p", "While we are in conversation and, if we do not end up working together, up to 12 months. If we do work together, for as long as the law requires us to keep project and invoicing records. Analytics data is kept for up to 14 months."),
      ("h2", "Who else handles it"),
      ("p", f"{fp}, the service that receives the contact form; GitHub, which hosts this website and may keep technical logs such as IP addresses for security; and, if you accept analytics, Google (Tag Manager and Analytics) and Microsoft (Clarity). They may process data in the United States, with the safeguards the GDPR requires, such as the EU-US Data Privacy Framework or standard contractual clauses."),
      ("h2", "Your rights"),
      ("p", f"You can ask to access, correct or delete your data, object to or limit its use, or take it with you. Write to {em}. If you think we have not handled it properly, you can complain to the Spanish Data Protection Agency (<a href=\"https://www.aepd.es\">aepd.es</a>)."),
      ("h2", "Cookies"),
      ("p", "This website only uses analytics cookies if you accept them in the banner: Google Analytics (_ga and _ga_*, up to 2 years) and Microsoft Clarity (_clck, 1 year; _clsk, 1 day). If you reject them, nothing is loaded. You can change your choice at any time from Cookies at the bottom of every page."),
      ("p", "Your browser also remembers the language you choose and your cookie choice (in its local storage), which the site needs to work. Fonts are served from this website, without connecting to other companies."),
      ("p", "The Sol de Mar demo does not send what you type anywhere: no booking is made and no data reaches us."),
     ],
     "es": [
      ("h1", "Privacidad y cookies"),
      ("upd", f"Última actualización: {UPDATED['es']}"),
      ("h2", "Quién cuida tus datos"),
      ("p", f"{n} (Enfora Studio). NIF: {v('nif','es')}. Email: {em}."),
      ("h2", "Qué datos recogemos"),
      ("p", "Solo lo que nos envías con el formulario de contacto: tu nombre, tu email, el nombre de tu alojamiento, su web, los servicios que te interesan y tu mensaje. También recibimos el idioma y la página desde la que escribes."),
      ("p", "Solo si aceptas la analítica en el aviso: cómo se usa la web (páginas visitadas, clics, desplazamiento, dispositivo y ubicación aproximada), con Google Analytics y Microsoft Clarity. Clarity graba sesiones anónimas y oculta lo que escribes en los formularios."),
      ("h2", "Para qué los usamos"),
      ("p", "Para responderte y, si nos lo pides, preparar una propuesta. Los datos de analítica solo se usan para mejorar la web. No enviamos boletines ni publicidad y nunca vendemos tus datos."),
      ("h2", "Base legal"),
      ("p", "Tu consentimiento al enviar el formulario y los pasos que nos pides antes de un posible contrato (artículo 6.1.a y 6.1.b del RGPD). Para la analítica, tu consentimiento en el aviso de cookies, que puedes retirar cuando quieras."),
      ("h2", "Cuánto tiempo los guardamos"),
      ("p", "Mientras dure la conversación y, si al final no trabajamos juntos, hasta 12 meses. Si trabajamos juntos, el tiempo que la ley nos obligue a guardar los datos del proyecto y la facturación. Los datos de analítica se guardan hasta 14 meses."),
      ("h2", "Quién más los trata"),
      ("p", f"{fp}, el servicio que recibe el formulario de contacto; GitHub, que aloja esta web y puede guardar registros técnicos, como la dirección IP, por seguridad; y, si aceptas la analítica, Google (Tag Manager y Analytics) y Microsoft (Clarity). Pueden tratar datos en Estados Unidos, con las garantías que exige el RGPD, como el Marco de Privacidad de Datos UE-EE. UU. o las cláusulas contractuales tipo."),
      ("h2", "Tus derechos"),
      ("p", f"Puedes pedir acceder a tus datos, corregirlos o borrarlos, oponerte a su uso o limitarlo, o llevártelos. Escríbenos a {em}. Si crees que no los hemos tratado bien, puedes reclamar ante la Agencia Española de Protección de Datos (<a href=\"https://www.aepd.es\">aepd.es</a>)."),
      ("h2", "Cookies"),
      ("p", "Esta web solo usa cookies de analítica si las aceptas en el aviso: Google Analytics (_ga y _ga_*, hasta 2 años) y Microsoft Clarity (_clck, 1 año; _clsk, 1 día). Si las rechazas, no se carga nada. Puedes cambiar tu elección cuando quieras desde Cookies, al pie de cada página."),
      ("p", "Tu navegador también recuerda el idioma que eliges y tu elección sobre cookies (en su almacenamiento local), algo necesario para que la web funcione. Las tipografías se sirven desde esta misma web, sin conectar con otras empresas."),
      ("p", "El hotel de muestra Sol de Mar no envía a ningún sitio lo que escribes: no se hace ninguna reserva y no nos llega ningún dato."),
     ],
     "ca": [
      ("h1", "Privacitat i galetes"),
      ("upd", f"Darrera actualització: {UPDATED['ca']}"),
      ("h2", "Qui té cura de les teves dades"),
      ("p", f"{n} (Enfora Studio). NIF: {v('nif','ca')}. Correu: {em}."),
      ("h2", "Quines dades recollim"),
      ("p", "Només el que ens envies amb el formulari de contacte: el teu nom, el teu correu, el nom del teu allotjament, el seu web, els serveis que t'interessen i el teu missatge. També rebem l'idioma i la pàgina des de la qual escrius."),
      ("p", "Només si acceptes l'analítica a l'avís: com es fa servir el web (pàgines visitades, clics, desplaçament, dispositiu i ubicació aproximada), amb Google Analytics i Microsoft Clarity. Clarity enregistra sessions anònimes i amaga el que escrius als formularis."),
      ("h2", "Per a què les fem servir"),
      ("p", "Per respondre't i, si ens ho demanes, preparar una proposta. Les dades d'analítica només es fan servir per millorar el web. No enviem butlletins ni publicitat i mai venem les teves dades."),
      ("h2", "Base legal"),
      ("p", "El teu consentiment en enviar el formulari i els passos que ens demanes abans d'un possible contracte (article 6.1.a i 6.1.b del RGPD). Per a l'analítica, el teu consentiment a l'avís de galetes, que pots retirar quan vulguis."),
      ("h2", "Quant de temps les guardem"),
      ("p", "Mentre duri la conversa i, si al final no treballem junts, fins a 12 mesos. Si treballem junts, el temps que la llei ens obligui a guardar les dades del projecte i la facturació. Les dades d'analítica es guarden fins a 14 mesos."),
      ("h2", "Qui més les tracta"),
      ("p", f"{fp}, el servei que rep el formulari de contacte; GitHub, que allotja aquest web i pot guardar registres tècnics, com l'adreça IP, per seguretat; i, si acceptes l'analítica, Google (Tag Manager i Analytics) i Microsoft (Clarity). Poden tractar dades als Estats Units, amb les garanties que exigeix el RGPD, com el Marc de Privacitat de Dades UE-EUA o les clàusules contractuals tipus."),
      ("h2", "Els teus drets"),
      ("p", f"Pots demanar accedir a les teves dades, corregir-les o esborrar-les, oposar-te al seu ús o limitar-lo, o endur-te-les. Escriu-nos a {em}. Si creus que no les hem tractat bé, pots reclamar davant l'Agència Espanyola de Protecció de Dades (<a href=\"https://www.aepd.es\">aepd.es</a>)."),
      ("h2", "Galetes"),
      ("p", "Aquest web només fa servir galetes d'analítica si les acceptes a l'avís: Google Analytics (_ga i _ga_*, fins a 2 anys) i Microsoft Clarity (_clck, 1 any; _clsk, 1 dia). Si les rebutges, no es carrega res. Pots canviar la teva elecció quan vulguis des de Galetes, al peu de cada pàgina."),
      ("p", "El teu navegador també recorda l'idioma que tries i la teva elecció sobre galetes (al seu emmagatzematge local), una cosa necessària perquè el web funcioni. Les tipografies se serveixen des d'aquest mateix web, sense connectar amb altres empreses."),
      ("p", "L’hotel de mostra Sol de Mar no envia enlloc el que escrius: no es fa cap reserva i no ens arriba cap dada."),
     ],
    }[lang]


CSS = """<style>.legal{padding:96px 0 var(--sec,96px)}@media(max-width:860px){.legal{padding-top:56px}}.legal .wrap{max-width:760px}
.legal h1{font:400 clamp(44px,7vw,80px)/1 var(--serif);margin:0 0 16px;color:var(--wine)}
.legal .upd{font:400 12px/1.6 var(--sans);letter-spacing:.12em;text-transform:uppercase;opacity:.75;margin:0 0 48px}
.legal h2{font:400 28px/1.2 var(--serif);margin:48px 0 12px;color:var(--wine)}
.legal p{font-size:17px;line-height:1.65;margin:0 0 16px;max-width:65ch}.legal a{color:var(--wine)}</style>"""


def with_edits(kind, en, es, ca):
    """Texts edited in the admin (content/pages/<kind>.json) win over the ones in this file.
    The first time there is no json yet, so it is written from the texts here."""
    path = os.path.join(ROOT, "content", "pages", kind + ".json")
    key = lambda i: f"{kind[:2]}{i}"
    if not os.path.exists(path):
        texts = [{"key": key(i), "en": en[i][1], "es": es[i][1], "ca": ca[i][1]} for i in range(len(en))]
        title = {"legal": "Aviso legal", "privacy": "Privacidad y cookies"}[kind]
        with open(path, "w", encoding="utf-8") as f:
            f.write(json.dumps({"title": title, "file": kind + ".html", "texts": texts, "images": []}, ensure_ascii=False, indent=2) + "\n")
        return en, es, ca
    with open(path, encoding="utf-8") as f:
        saved = {t["key"]: t for t in json.load(f).get("texts", [])}
    def pick(rows, lang):
        return [(tag, (saved.get(key(i), {}).get(lang) or "").strip() or txt) for i, (tag, txt) in enumerate(rows)]
    return pick(en, "en"), pick(es, "es"), pick(ca, "ca")


def page(kind):
    src = open(os.path.join(ROOT, "discover.html"), encoding="utf-8").read()
    head_end = src.find("<main>")
    main_end = src.find("</main>") + 7
    k = src.find("<script>\nconst ES=")
    e = src.find("</script>", k) + 9
    head = src[:head_end]
    head = re.sub(r'<script type="application/ld\+json">.*?</script>\n?', "", head, flags=re.S)
    head = head.replace(' aria-current=page', '')
    head = re.sub(r"<title>.*?</title>", "<title>Enfora Studio</title>", head, flags=re.S)
    fn = legal if kind == "legal" else privacy
    cookies = [i for i, (tag, txt) in enumerate(fn("en")) if tag == "h2" and txt == "Cookies"]  # #cookies is linked from the banner
    en, es, ca = with_edits(kind, fn("en"), fn("es"), fn("ca"))
    body, dES, dCA = [], {}, {}
    for i, (tag, txt) in enumerate(en):
        key = f"{kind[:2]}{i}"
        dES[key], dCA[key] = es[i][1], ca[i][1]
        if tag == "upd":
            body.append(f'<p class="upd" data-k="{key}">{txt}</p>')
        else:
            idattr = ' id="cookies"' if i in cookies else ""
            body.append(f'<{tag}{idattr} data-k="{key}">{txt}</{tag}>')
    dES.update({"ndiscover": "Descubrir", "ndesire": "Desear", "nbook": "Reservar", "nanticipate": "Anticipar", "narrive": "Llegar", "nreturn": "Volver"})
    dCA.update({"ndiscover": "Descobrir", "ndesire": "Desitjar", "nbook": "Reservar", "nanticipate": "Anticipar", "narrive": "Arribar", "nreturn": "Tornar"})
    main = f'<main>\n<section class="legal"><div class="wrap">\n' + "\n".join(body) + "\n</div></section>\n</main>"
    tail_between = src[main_end:k]
    script = ("<script>\nconst ES=" + json.dumps(dES, ensure_ascii=False) + ";const CA=" + json.dumps(dCA, ensure_ascii=False) + ";\n"
              "const EN={};const els=[...document.querySelectorAll('[data-k]')];els.forEach(e=>EN[e.dataset.k]=e.innerHTML);\n"
              "function setLang(l){const d=l==='es'?ES:l==='ca'?CA:EN;els.forEach(e=>{const v=d[e.dataset.k];if(v!=null)e.innerHTML=v});document.documentElement.lang=l;try{localStorage.setItem('enfora-lang',l);localStorage.setItem('soldemar-lang',l)}catch(_){}}\n"
              "const hdr=document.querySelector('.top');addEventListener('scroll',()=>hdr.classList.toggle('solid',scrollY>40),{passive:true});\n"
              "</script>")
    html = head.replace("</head>", CSS + "\n</head>", 1) + main + tail_between + script + "\n</body>\n</html>\n"
    out = os.path.join(ROOT, kind + ".html")
    open(out, "w", encoding="utf-8").write(html)


def run():
    for kind in ("legal", "privacy"):
        page(kind)
    print("legal: legal.html, privacy.html")


if __name__ == "__main__":
    run()
