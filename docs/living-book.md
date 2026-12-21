# The Living Book of Hospitality

Publicación de Enfora Studio en `enforastudio.com/livingbook/`. Un libro con índice fijo cuyos capítulos se revisan, nunca se republican. Cada revisión publicada se conserva tal cual y se puede leer desde la web (*Read as it was*).

Estado: **prototipo**. Todo el contenido, las fechas y el historial son de demostración (ver "Antes del lanzamiento").

## Arquitectura

Lo mismo que el resto de la web: estática, en GitHub Pages, sin base de datos ni backend.

- **Contenido** en JSON, en `content/livingbook/`.
- **Generador**: `tools/build_livingbook.py`. Python estándar, sin dependencias. Genera HTML estático en `livingbook/`.
- **Diseño**: `livingbook/assets/book.css` y `book.js`. Se escriben a mano y el generador no los toca. El JS solo mejora la experiencia (contador, fechas relativas, comparar y viajar en el tiempo). Todas las páginas funcionan sin él.
- **Versionado**: Git y un registro de huellas (`ledger.json`) que impide editar o borrar una revisión publicada.
- **Aprobación editorial**: pull request. Revisar el PR es la revisión editorial y fusionarlo es la aprobación.
- **Automatización**: `.github/workflows/living-book.yml`. En cada PR comprueba el historial y, en `main`, reconstruye y sella.

No se usa Astro. El resto del sitio ya es estático con scripts en Python, y un segundo sistema de build solo añadiría dependencias (Node y paquetes) sin ventajas claras para este volumen.

```
content/livingbook/
  book.json                       título, fecha de nacimiento, índice permanente (6 capítulos, colores, imágenes)
  sources.json                    registro de fuentes (to-consult | verified)
  revisions/<capítulo>/<fecha>.json   una revisión por archivo
  evidence/*.json                 diario de investigación (no se publica)
  ledger.json                     sha256 de cada revisión publicada (lo escribe el generador)
tools/build_livingbook.py
livingbook/
  assets/book.css, book.js        a mano
  index.html                      portada + índice (generado)
  <capítulo>/index.html           versión actual
  archive/index.html              Read as it was: selector de fecha, registro, conclusiones que cambiaron
  as-of/<fecha>/…                 el libro completo tal como estaba ese día (URL para compartir)
  sitemap.xml
```

Las URLs de los capítulos no cambian nunca. Las de `as-of/` son permanentes, se pueden compartir y llevan `noindex` para no duplicar el contenido en buscadores.

## Modelo de contenido

**Capítulo** (`book.json → chapters`): `n`, `slug` (la URL, que no se cambia), `title`, `titles` (títulos anteriores), `closed`, `dek`, `color`, `tone` (`dark`/`light`) e `image`.

**Revisión** (`revisions/<slug>/<YYYY-MM-DD>.json`):

| Campo | Uso |
|---|---|
| `chapter`, `date` | identidad de la revisión |
| `status` | `proposed` → `published`. Solo se publica `published` |
| `approved_by` | quién la aprobó |
| `summary` | resumen de la revisión, en una frase |
| `changes[]` | `{block, kind: added/revised/removed, why, sources[]}`: qué cambió, por qué y con qué fuentes |
| `eyebrow`, `dek`, `hero` | apertura del capítulo |
| `stage` | `in-progress` muestra "This chapter is being written" |
| `blocks[]` | el contenido completo del capítulo en esa fecha |

Cada revisión guarda el capítulo **entero**, no solo los cambios. Así cualquier fecha se lee sin reconstruir nada y comparar dos revisiones es comparar bloques por su `id`. Por eso un bloque mantiene su `id` entre revisiones.

**Bloques** disponibles: `text` (con `margin` para notas al margen y `dropcap`), `heading`, `figure` (`full` o `inset`), `quote`, `previously` (Previously, we believed…), `compare` (tabla), `stats`, `chart` (líneas, SVG generado y tabla accesible), `case` (caso de estudio), `signals`, `know`, `observing`, `questions` y `sources`.

**Tipo de afirmación** (`kind`): `fact`, `fact-pending`, `interpretation`, `hypothesis`, `prediction` y `observation`. Cada tipo tiene su etiqueta visual, para separar hechos de interpretaciones.

**Demostración**: `demo: true` en un bloque `chart`, `stats`, `case` o `signals` muestra una etiqueta visible ("Demonstration figure · not data", etc.).

**Fuente** (`sources.json`): `id`, `publisher`, `title`, `url`, `type`, `status`, `published` y `accessed`. Solo una fuente `verified`, leída y fechada, puede justificar una afirmación. Las `to-consult` forman parte del plan de investigación y se muestran así.

**Evidencia** (`evidence/*.json`, ejemplo en `_example.json`): fuente, URL, fechas, resumen propio, capítulo, por qué importa, relevancia y afirmaciones con su cifra exacta. Estado: `new → assessed → matched → used | rejected`.

## Flujo editorial

1. Crear una rama y añadir `revisions/<capítulo>/<fecha-nueva>.json`. Se copia la revisión anterior, se cambian los bloques necesarios y se rellenan `summary` y `changes`. Hasta aprobarla, `status: "proposed"`.
2. Abrir el PR. La revisión se lee en el diff (bloque a bloque) y en local con `python3 tools/build_livingbook.py`, sirviendo el repo (`python3 -m http.server`).
3. Al aprobar, fusionar el PR (las propuestas del motor ya llevan `status: "published"`: el PR es la puerta).
4. GitHub Actions reconstruye el libro, sella la revisión en `ledger.json` y publica. La versión anterior queda en `as-of/` y en el registro del archivo.

Una revisión publicada **no se edita nunca**: el workflow falla si alguien lo intenta. Las erratas o correcciones van en una revisión nueva, explicándolo en `changes`.

## Editar desde el admin (enforastudio.com/admin)

Dos secciones en el admin, solo para el libro de Enfora (la configuración de los clientes es otra):

- **Living Book · capítulos**: un borrador por capítulo (`content/livingbook/drafts/`). Se editan la frase de apertura, la entradilla y los bloques: texto (con cursiva, negrita y enlaces), intertítulos, fotos, citas, *Previously, we believed…*, tabla, señales, *What we know*, *What we are observing*, *Open questions* y fuentes. Guardar sin marcar nada **no publica**: el borrador se queda esperando.
  Para publicar: escribir el **resumen de la revisión** (sale en la web), marcar **Publicar esta revisión al guardar** y guardar. En un par de minutos la Action `Living Book` crea la revisión con fecha de hoy, calcula qué bloques cambiaron (para «Show what changed»), vuelve a generar el libro y deja el borrador listo para la siguiente. Las revisiones anteriores no se tocan.
  Si mientras tanto se aprueba una propuesta del motor, el borrador se actualiza solo si no lo habías tocado; si lo estabas editando, se respeta tu borrador.
- **Living Book · índice**: subtítulo, lema, franja de prototipo (casilla para quitarla), foto de portada y la lista de capítulos (título, entradilla, color, foto). Al cambiar un título, el anterior se guarda solo en «Títulos anteriores». Para añadir un capítulo: al final de la lista, con el número siguiente y un slug nuevo; luego aparece su borrador en *capítulos*. Para cerrar uno: «Cerrado el» y una nota.

Script: `tools/livingbook_drafts.py` (se ejecuta antes de `build_livingbook.py`).

## Índice: capítulos nuevos, títulos y capítulos cerrados

Todo se hace en `content/livingbook/book.json`, y solo lo decide la editora (el motor diario puede sugerirlo en su PR, nunca lo cambia).

- **Capítulo nuevo**: se añade al final con el número siguiente (`"n": "07"`), un `slug` nuevo (será su URL para siempre), color, tono e imagen, y se escribe su primera edición en `revisions/<slug>/<fecha>.json`. Nace ese día: en fechas anteriores no aparece, ni en el índice ni en *Read as it was*.
- **Cambiar un título**: se cambia `title` y se añade el anterior a `titles`, con la fecha del último día en que estuvo vigente:
  `"titles": [{"until": "2027-03-01", "title": "The New Luxury"}]`
  La URL no cambia. El capítulo muestra «Formerly titled…» y las ediciones antiguas conservan el título que tenían. Conviene acompañarlo de una revisión que explique el porqué.
- **Cerrar un capítulo** (nunca se borra): `"closed": {"date": "2027-06-01", "note": "Continued in chapter 07."}`. Sigue legible, con una nota, y en el índice aparece como «Closed on…».
- No se reordenan ni se renumeran capítulos.

## Portada: Latest signals

La portada reúne las últimas señales (*Signals from the world*) de todos los capítulos, con fecha, fuente y capítulo, para que se vea que el libro se mueve. Se alimenta sola de las revisiones que apruebas. Mientras no haya ninguna, muestra un texto de espera.

## Cierre de cada capítulo

*What we know*, *What we are observing* y *Open questions* se agrupan al final en una sola sección, «The state of the question» (tres columnas en escritorio), seguida de las fuentes.

## Motor de investigación (activo)

`tools/research_livingbook.py` + `.github/workflows/living-book-research.yml`.

- **Cuándo**: cada día a las 06:17 (hora de Madrid en invierno). También se lanza a mano desde GitHub → Actions → *Living Book research* → *Run workflow*.
- **Qué hace**: investiga 2 capítulos al día, que van rotando, con Claude (`claude-sonnet-5-6`) y búsqueda web (máx. 5 búsquedas por capítulo). Guarda cada hallazgo en `evidence/` con URL, fecha, resumen y relevancia, añade la fuente a `sources.json` y descarta las URLs ya vistas.
- **Qué propone**: siempre actualiza *Signals from the world* con lo nuevo (máx. 5, enlazadas a la fuente). Solo toca conclusiones, hipótesis, preguntas o texto si la evidencia lo justifica, y entonces añade un *Previously, we believed…*. Nunca toca imágenes, gráficos ni casos de estudio. El HTML que escribe se limpia.
- **Cómo lo revisas**: abre un pull request «Living Book · propuesta del …», con un resumen en español, la lista de cambios y las fuentes. Desde la app de GitHub en el móvil: **Merge** publica la revisión y **Close** la descarta. Si un día no encuentra nada relevante, no abre nada.
- **Reglas del agente** (en el propio prompt): no inventar cifras, estudios, citas ni referencias; copiar las cifras exactas con unidad, año y alcance; sintetizar en la narrativa, no escribir noticias fechadas; una sola noticia nunca cambia una conclusión.
- **Para activarlo** hay que hacer dos cosas una sola vez:
  1. En GitHub → Settings → Secrets and variables → Actions, crear el secreto `ANTHROPIC_API_KEY` (la clave se crea en console.anthropic.com).
  2. En GitHub → Settings → Actions → General → Workflow permissions, marcar *Allow GitHub Actions to create and approve pull requests*.
  Sin la clave, el workflow se ejecuta y no hace nada.
- **Ajustes** (variables de entorno): `LB_MODEL`, `LB_CHAPTERS`, `LB_MAX_SEARCHES`.

## Costes y dependencias

- Hosting, build y workflows: **0 €** (GitHub Pages y Actions dentro del plan gratuito).
- Sin Node, sin frameworks, sin base de datos y sin servicios externos.
- El único coste es la API del motor de investigación: unos 10 búsquedas al día (10 $ por cada 1.000) más los tokens. Calcula del orden de 5–15 € al mes. Se controla con `LB_CHAPTERS` y `LB_MAX_SEARCHES`, y poniendo un límite de gasto en console.anthropic.com.
- Generar una copia del libro por cada fecha de edición es barato: cada edición son unos 50 KB de HTML.

## Antes del lanzamiento

1. Poner en `book.json` la fecha real de nacimiento (`born`) y `"demo": false`.
2. En un único commit deliberado, borrar las revisiones de demostración y `ledger.json` (el reinicio "antes de nacer"; es la única vez que se borra historia).
3. Escribir la primera edición real de cada capítulo con fuentes `verified`.
4. Sustituir las imágenes de la biblioteca de Enfora por fotografía propia o con licencia, si se quiere el registro documental o analógico del brief.

## Pendiente

- Bloque `map` (mapas): el sistema de bloques lo admite, pero falta el componente. Propuesta: SVG estático generado en el build a partir de un GeoJSON de costa simplificado, sin librerías ni teselas.
- Imagen Open Graph propia por capítulo, compuesta con título y color, en lugar de la foto de apertura.
