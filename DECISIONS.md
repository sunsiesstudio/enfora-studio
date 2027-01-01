# Enfora Studio · Decisiones

Registro de lo ya decidido, para no volver a plantearlo. Lo interno (precios, márgenes, colaboraciones privadas) está en Notion.

## Posicionamiento y servicios

- **12 dic 2026** · Enfora es "an independent brand and digital experience studio for extraordinary places". Tagline: "From the first impression to the moment of arrival."
- **12 dic 2026** · Los servicios se organizan en cinco momentos del huésped: Discover, Desire, Book, Anticipate y Arrive, más Enfora Care y Enfora Partner. Sustituyen a Bespoke Websites, Digital Experiences y Website Care, y a los universos STAY, UNWIND y CELEBRATE.
- **12 dic 2026** · Para quién: hoteles boutique, villas, spas y espacios de boda. Empezamos por Costa Brava y Empordà; Baleares más adelante.
- **12 dic 2026** · AI-native, pero sin ponerlo de titular: se menciona en Discover y en la visibilidad en asistentes de IA.
- **12 dic 2026** · La experiencia en el motor de reservas y el Guest Portal de Guestline es la ventaja principal en Book y Anticipate.
- **12 dic 2026** · Portal del huésped dentro de la web del hotel como parte de Anticipate. Integración con PMS caso por caso. No construimos PMS ni plataforma propia por ahora.
- **12 dic 2026** · Los precios no aparecen en la web.
- **23 dic 2026** · Los momentos pasan a ser seis: se añade Return / Volver / Tornar, lo que pasa después de la estancia. Tagline nuevo: "From the first impression to the next stay." Sustituye al del 12 de diciembre.
- **23 dic 2026** · La web habla primero a hoteles boutique independientes. CTA principal en todas las páginas: "Pide tu revisión gratuita"; secundario: "Cuéntanos tu proyecto".
- **23 dic 2026** · El proceso son cuatro pasos (Entender, Definir, Crear, Lanzar). El primero no se llama Descubrir para no confundirlo con el primer momento.

## Diseño

- **12 dic 2026** · Tipografía: Instrument Serif para títulos y DM Mono para texto y etiquetas.
- **12 dic 2026** · Paleta: vino, granate profundo, crema, rosa empolvado, rosa viejo, mantequilla y terracota.
- **12 dic 2026** · Fotos siempre rectas: sin arcos, círculos ni formas.
- **12 dic 2026** · Poco texto y mucho aire. Cada servicio se explica a fondo en su propia página.
- **12 dic 2026** · La invitación es tipo historia (avanza sola y se toca para pasar). Descartado el sobre con sello.
- **12 dic 2026** · Sin la sección Stay / Unwind / Celebrate en la home: no aporta al cliente.
- **12 dic 2026** · Web en inglés, castellano y catalán.

## Portfolio

- **12 dic 2026** · Sol de Mar es el proyecto conceptual principal y siempre se identifica como concepto.
- **12 dic 2026** · Demos de spa y bodas solo después de las primeras reuniones, y en versión de una página.

## Captación

- **12 dic 2026** · Nada de correos en frío ni contactos automáticos. Contacto personal, con un análisis en vídeo como primer gesto.
- **12 dic 2026** · Instagram 2 posts por semana y LinkedIn 1 por semana desde el perfil personal. Sin Pinterest, TikTok, publicidad ni blog en esta fase.
- **12 dic 2026** · Objetivo 2027: 30.000 € de facturación. Es un objetivo, no una previsión.

## Técnica

- **12 dic 2026** · Web estática en GitHub Pages (repo `sunsiesstudio/enfora-studio`) hasta tener dominio y clientes.
- **12 dic 2026** · El repo es público: los documentos internos viven en Notion.

## 13 dic 2026 · Infraestructura de reserva directa
- Enfora no es proveedor de motores ni SaaS: el Booking Bar lleva al motor del hotel y no gestiona pagos, disponibilidad ni reservas.
- Integraciones nativas solo con documentación oficial (Mews, Cloudbeds, SynXis). El resto, por plantilla con el formato que confirme el proveedor. No se inventan parámetros.
- Ninguna integración se marca como verificada hasta probarla con un alojamiento real.
- La analítica solo envía eventos de intención; `purchase` y similares dependen del motor.
- La calculadora vive en la página Book, sin pedir email y con cifras ilustrativas.
- Precios, oferta comercial, guía de Google y emails a proveedores: en Notion, no en este repo.

## Peticiones durante la estancia (Sol de Mar, demo)
- En Mi estancia el huésped pide servicios (lavandería, toallas, desayuno en la habitación, salida tardía, traslado…) sin llamar. La demo enseña cómo le llegaría a recepción por WhatsApp y email, pero no envía nada.
- Para un hotel real hay dos niveles: básico (se abre el WhatsApp o el email del huésped con el mensaje ya escrito, sin coste) y pro (llega solo a recepción mediante un servicio externo). El pro solo se hace cuando un cliente real lo pida, porque supone coste y datos de huéspedes.

## Admin / CMS (Dec 2026)
- enforastudio.com/admin runs Sveltia CMS (admin/config.yml), GitHub backend, login with a GitHub token.
- Editable from the admin: Journal posts (blog/posts/*.json, body in Markdown or HTML), texts and photos of the 9 main pages (content/pages/*.json, keys = data-k, photos = data-ci), and brand colours/fonts/sizes (content/theme.json → `<style id="cms-theme">`).
- tools/build.py: content.apply() first (only what changed vs content/.base), then the usual build, then content.export() (pages → content/) and content.theme().
- Admin-edited ES/CA texts live in a `/*cms:start*/…/*cms:end*/` block before `function setLang`; it wins over the page dictionary. If you edit a text by hand that is in that block, change it there too (or in content/pages).
- .github/workflows/admin-build.yml rebuilds and commits after every admin save (paths content/, blog/posts/, img/uploads/).
- Brand colours set in theme.json override the per-page CSS vars; change colours there, not in each page.

## 21 dic 2026 · The Living Book of Hospitality
- Vive en `enforastudio.com/livingbook/`, dentro de este repo y con la identidad de Enfora (Instrument Serif, DM Mono, vino y crema). Cada capítulo tiene su color, como las pestañas del recorrido.
- Estático, con contenido en JSON y generador en Python. Sin Astro, base de datos ni backend.
- Una revisión publicada no se edita ni se borra: se añade otra. Aprobación por pull request.
- La IA podrá proponer revisiones por PR, nunca publicarlas sola.


## 31 dic 2026 · Marca, web y reserva
- La oferta se explica en tres partes: marca, web y reserva. Sustituye a los seis momentos en la home, que pasan a `services.html` y conservan sus páginas.
- `services.html` es la única página nueva: ahí viven qué incluye un proyecto y las preguntas frecuentes, para que la home sea corta.
- El proceso tiene cinco pasos (descubrir, definir, diseñar, desarrollar y lanzar) y se adapta a cada proyecto. La web no promete plazos.
- El menú y el pie son iguales en todas las páginas y salen de `tools/i18n.py` (`NAV`, `FT`).
- La revisión gratuita tiene su propio formulario corto en la home (web, nombre y email) y llega con el tema "Free website review".

- 31 dic (noche): un solo formulario, el de la revisión gratuita (`#audit`; `#contact` sigue llevando ahí). La cabecera toma el color de la sección que tiene debajo (`COLOR_JS` en `tools/i18n.py`).
- 1 ene 2027: los servicios vuelven a la home, plegados dentro de Marca, Web y Reserva, con cinco preguntas frecuentes antes del formulario. `services.html` solo redirige (`redirects()` en `tools/build.py`). Los seis momentos del huésped tienen su sección en la portada, dentro de «Cómo trabajamos», como «Nuestro método, el viaje del huésped», con Undone como ejemplo, y una sola página, `guest-journey.html`, a la que redirigen las páginas antiguas de cada paso. `book.html` queda como página de reserva directa, con la calculadora. Los últimos artículos del Journal, en una fila que se desliza, y el Living Report salen juntos después del formulario, antes del pie (`tools/home_journal.py`).
