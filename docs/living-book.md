# The Living Book of Hospitality

Publicación de Enfora Studio en `enforastudio.com/thelivingbookofhospitality/`. Un libro con índice fijo cuyos capítulos se revisan, nunca se republican. Cada revisión publicada se conserva tal cual y se puede leer desde la web (*Read as it was*).

Estado: **prototipo**. Todo el contenido, las fechas y el historial son de demostración (ver "Antes del lanzamiento").

## Arquitectura

Lo mismo que el resto de la web: estática, en GitHub Pages, sin base de datos ni backend.

- **Contenido** en JSON, en `content/livingbook/`.
- **Generador**: `tools/build_livingbook.py`. Python estándar, sin dependencias. Genera HTML estático en `thelivingbookofhospitality/`.
- **Vista libro**: `assets/flip.js` pagina cada capítulo en el navegador (doble página en desktop, una en móvil) y pasa las páginas con un giro 3D en CSS (solo `transform`, sin librerías). Flechas, teclado, clic en la página y deslizar con el dedo. `#p5` abre la página 5. Al pasar de la última página va al capítulo siguiente. El botón *Scroll* vuelve a la lectura continua (se recuerda en el navegador) y con *reduced motion* las páginas cambian sin animación.
- **Diseño**: `thelivingbookofhospitality/assets/book.css` y `book.js`. Se escriben a mano y el generador no los toca. El JS solo mejora la experiencia (contador, fechas relativas, comparar y viajar en el tiempo). Todas las páginas funcionan sin él.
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
thelivingbookofhospitality/
  assets/book.css, book.js        a mano
  index.html                      portada + índice (generado)
  <capítulo>/index.html           versión actual
  archive/index.html              Read as it was: selector de fecha, registro, conclusiones que cambiaron
  as-of/<fecha>/…                 el libro completo tal como estaba ese día (URL para compartir)
  sitemap.xml
```

Las URLs de los capítulos no cambian nunca. Las de `as-of/` son permanentes, se pueden compartir y llevan `noindex` para no duplicar el contenido en buscadores.

## Modelo de contenido

**Capítulo** (`book.json → chapters`): `n`, `slug` (la URL, que no se cambia), `title`, `dek`, `color` y `tone` (`dark`/`light`, como las pestañas del recorrido de la home) e `image`.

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
3. Al aprobar, cambiar a `status: "published"`, rellenar `approved_by` y fusionar el PR.
4. GitHub Actions reconstruye el libro, sella la revisión en `ledger.json` y publica. La versión anterior queda en `as-of/` y en el registro del archivo.

Una revisión publicada **no se edita nunca**: el workflow falla si alguien lo intenta. Las erratas o correcciones van en una revisión nueva, explicándolo en `changes`.

## Motor de investigación (siguiente fase)

Flujo previsto: Research → Evidence collection → Relevance assessment → Chapter matching → Proposed revision → Human approval → Publication → Archive.

Cómo conectarlo sin romper nada:

- Un workflow programado (`schedule`, por ejemplo diario) ejecuta un script `tools/research_livingbook.py` con la clave de API como **secreto de GitHub**, nunca en el frontend ni en el repo.
- El script lee las fuentes de `sources.json`, guarda cada hallazgo en `evidence/` y descarta duplicados por URL y título. También descarta fuentes que no estén en la lista de calidad y noticias sueltas que no confirma ninguna otra fuente.
- Compara cada evidencia con el capítulo actual y solo propone una revisión cuando cambia o enriquece de forma significativa lo que dice (`significance: high`, o varias evidencias medias que apuntan a lo mismo).
- La propuesta se abre como **pull request**, con `status: "proposed"`, las evidencias enlazadas y el porqué. Nunca publica por su cuenta. La investigación puede ser diaria y la publicación, cuando tú decidas.
- Reglas para el agente: no inventar cifras, estudios, citas ni referencias. Cada cifra va con su fuente, URL, fecha de publicación y fecha de consulta. Se sintetiza en la narrativa del capítulo, no se añaden noticias fechadas.

## Costes y dependencias

- Hosting, build y workflows: **0 €** (GitHub Pages y Actions dentro del plan gratuito).
- Sin Node, sin frameworks, sin base de datos y sin servicios externos.
- El único coste futuro es la API del motor de investigación. Para controlarlo: una ejecución al día, pocas fuentes y un límite de tokens en el script.
- Generar una copia del libro por cada fecha de edición es barato: cada edición son unos 50 KB de HTML.

## Antes del lanzamiento

1. Poner en `book.json` la fecha real de nacimiento (`born`) y `"demo": false`.
2. En un único commit deliberado, borrar las revisiones de demostración y `ledger.json` (el reinicio "antes de nacer"; es la única vez que se borra historia).
3. Escribir la primera edición real de cada capítulo con fuentes `verified`.
4. Sustituir las imágenes de la biblioteca de Enfora por fotografía propia o con licencia, si se quiere el registro documental o analógico del brief.

## Pendiente

- Bloque `map` (mapas): el sistema de bloques lo admite, pero falta el componente. Propuesta: SVG estático generado en el build a partir de un GeoJSON de costa simplificado, sin librerías ni teselas.
- Imagen Open Graph propia por capítulo, compuesta con título y color, en lugar de la foto de apertura.
