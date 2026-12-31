# Enfora Studio

Website of Enfora Studio, an independent brand and digital experience studio for boutique hotels, villas, spas and wedding venues.

- `index.html`: home (marca, web y reserva; proyectos; cómo trabajamos; estudio; revisión gratuita)
- `services.html`: servicios por pilar, qué incluye un proyecto, por dónde empezar y preguntas frecuentes
- `discover.html`, `desire.html`, `book.html`, `anticipate.html`, `arrive.html`: service pages
- `invite.html`: invitation demo
- `2027/`: New Year campaign landing
- `sol-de-mar/`: concept hotel project
- `undone/`: second concept hotel (small hotel by a lake), with room pages and the same simulated booking
- `livingbook/`: The Living Book of Hospitality, a living editorial publication. Content in `content/livingbook/`, build with `python3 tools/build_livingbook.py`. See [docs/living-book.md](docs/living-book.md)
- `llms.txt`, `robots.txt`: readable by AI assistants

Static site, no build step. Works on GitHub Pages.

## Planificación

- [TASKS.md](TASKS.md): tareas, estado y responsables
- [ROADMAP.md](ROADMAP.md): sprints de los primeros 90 días
- [DECISIONS.md](DECISIONS.md): decisiones ya tomadas

Los documentos internos (precios, business plan, CRM) están en Notion, no en este repo.

## Journal (blog)
Artículos en `blog/posts/*.json` (en/es/ca). Para publicar: añadir el JSON y ejecutar `python3 tools/build_blog.py`, que genera `blog/index.html`, cada artículo y `blog/feed.xml`. Los artículos con fecha futura no salen hasta su día (al volver a ejecutar el script).

## Reserva directa
- `js/booking-bar.js`: Booking Bar v2 (Mews, Cloudbeds, SynXis, plantilla para otros motores, WhatsApp y email; 6 idiomas; analítica en `dataLayer`).
- `booking-bar/`: configurador interno (no indexado).
- `docs/booking-integrations.md`: registro de integraciones, parámetros, fuentes y estado de verificación.
- `docs/booking-analytics.md`: eventos, GTM/GA4, dominios cruzados y consentimiento.
- La calculadora de reserva directa está en `book.html` (y sus versiones `es/`, `ca/`).
