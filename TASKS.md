# Enfora Studio · Tareas

Fuente de referencia de las tareas para lanzar Enfora y conseguir los primeros clientes. Se actualiza cada vez que completamos algo.

> Este repositorio es público. Aquí no van precios, márgenes, datos de prospectos ni colaboraciones privadas: eso vive en Notion (Enfora Studio → Estrategia interna, Business plan, CRM).

Última revisión: 13 dic 2026

## Cómo leer esto

- **Estado:** Pendiente · En progreso · Pendiente de revisión · Bloqueada · Completada · Futuro
- **Prioridad:** P1 ayuda a vender ya · P2 necesaria pronto · P3 puede esperar
- **Responsable:** Martina · Claude · Ambos
- **Tiempo:** sesiones de unas 2 h
- Las fechas son objetivos, no compromisos. Ver [ROADMAP.md](ROADMAP.md) para los sprints y [DECISIONS.md](DECISIONS.md) para lo ya decidido.

## Resumen

| Área | Completadas | Abiertas | Futuro |
|---|---|---|---|
| 1. Identidad visual | 3 | 3 | 0 |
| 2. Web de Enfora | 7 | 5 | 0 |
| 3. Portfolio conceptual | 6 | 0 | 2 |
| 4. Infraestructura | 0 | 5 | 1 |
| 5. Servicios y modelo económico | 1 | 5 | 0 |
| 6. CRM y captación | 0 | 7 | 1 |
| 7. Redes | 0 | 6 | 0 |
| 8. Colaboraciones | 0 | 2 | 0 |
| 9. Operativa | 0 | 3 | 0 |

---

## 1. Identidad visual

| ID | Tarea | Prio | Estado | Resp. | Depende | Tiempo | Fecha | Hecho cuando |
|---|---|---|---|---|---|---|---|---|
| MAR-01 | Logo, monograma y emblema organizados en `img/` (vino y crema, SVG) | P2 | Completada | Ambos | | | 12 dic | Los SVG están en el repo y se usan en la web |
| MAR-02 | Paleta, tipografías (Instrument Serif + DM Mono) y dirección de arte consolidadas | P1 | Completada | Ambos | | | 12 dic | Documentadas en Notion → Estrategia de marca |
| MAR-03 | Documentos de marca (público) y estrategia interna (privado) separados | P1 | Completada | Claude | | | 12 dic | Dos páginas en Notion; el repo solo tiene lo público |
| MAR-04 | Revisar el banco de imágenes y descartar las que parezcan artificiales o poco premium | P1 | Pendiente | Martina | | 2 | 20 dic | Lista de fotos aprobadas y descartadas; las descartadas fuera de la web |
| MAR-05 | Organizar el banco de imágenes por tipo de lugar (hotel, spa, bodas) para futuras demos | P3 | Pendiente | Ambos | MAR-04 | 1 | 31 ene | Carpetas por tipo con las fotos aprobadas |
| MAR-06 | Mantener al día los documentos de marca y estrategia | P2 | En progreso | Ambos | | continuo | | Se revisan al cerrar cada sprint |

## 2. Web de Enfora

| ID | Tarea | Prio | Estado | Resp. | Depende | Tiempo | Fecha | Hecho cuando |
|---|---|---|---|---|---|---|---|---|
| WEB-01 | Rehacer la web con storytelling (la idea, los cinco momentos, invitación, Sol de Mar, estudio) | P1 | Completada | Ambos | | | 12 dic | Publicada en GitHub Pages |
| WEB-02 | Versión en inglés, castellano y catalán | P1 | Completada | Claude | | | 12 dic | Selector EN/ES/CA en home, servicios y 2027 |
| WEB-03 | Una página por servicio con mockups (Discover, Desire, Book, Anticipate, Arrive) | P1 | Completada | Claude | | | 12 dic | 5 páginas enlazadas desde la home |
| WEB-04 | Demo interactiva de la invitación en la home | P1 | Completada | Claude | | | 12 dic | Invitación tipo historia dentro del móvil |
| WEB-05 | Proyecto conceptual Sol de Mar en la home, marcado como concepto | P1 | Completada | Claude | | | 12 dic | Sección con mockup real y enlace |
| WEB-06 | Landing de campaña 2027 con CTA de auditoría | P1 | Completada | Claude | | | 12 dic | `/2027` publicada y enlazada desde la home |
| WEB-07 | Datos estructurados, `llms.txt` y `robots.txt` para buscadores y asistentes de IA | P1 | Completada | Claude | | | 12 dic | Presentes en el repo |
| WEB-08 | Comprar dominio y conectarlo a GitHub Pages | P1 | Pendiente | Martina (compra) · Claude (configuración) | | 1 | 16 dic | La web carga en el dominio con HTTPS |
| WEB-09 | Formulario de contacto real (Formspree o similar, sin backend propio) | P1 | Pendiente | Claude | WEB-08 | 1 | 18 dic | Un mensaje de prueba llega al email de Enfora, en home y 2027 |
| WEB-10 | Privacidad: aviso legal, política de privacidad y texto del formulario | P1 | Pendiente | Ambos | WEB-09 | 1 | 18 dic | Páginas enlazadas en el pie y casilla en el formulario |
| WEB-11 | Analítica respetuosa sin cookies (Plausible, Umami o Clarity con aviso) y `sitemap.xml` | P2 | Pendiente | Claude | WEB-08 | 1 | 20 dic | Visitas visibles en el panel y sitemap enviado a Search Console |
| WEB-12 | Revisión de rendimiento, accesibilidad y responsive (Lighthouse, teclado, contraste, imágenes pesadas) | P2 | Pendiente | Claude | | 2 | 9 ene | Lighthouse ≥ 90 en móvil en las 4 métricas y lista de arreglos cerrada |

## 3. Portfolio conceptual

| ID | Tarea | Prio | Estado | Resp. | Depende | Tiempo | Fecha | Hecho cuando |
|---|---|---|---|---|---|---|---|---|
| POR-01 | Web del hotel boutique Sol de Mar | P1 | Completada | Claude | | | 12 dic | Publicada en `/sol-de-mar` |
| POR-02 | Reserva directa simulada | P1 | Completada | Claude | | | 12 dic | Flujo completo de fechas a confirmación |
| POR-03 | Invitación digital personalizada con los datos de la reserva | P1 | Completada | Claude | | | 12 dic | Se abre al terminar la reserva |
| POR-04 | Tarjeta de bienvenida y funda de llave con QR | P1 | Completada | Claude | | | 12 dic | Visibles en "See your arrival" |
| POR-05 | Portal del huésped (ver y cambiar la reserva, extras, check-in, cancelar) | P1 | Completada | Claude | | | 12 dic | `/sol-de-mar/my-stay.html` |
| POR-06 | Mockups editoriales de escritorio y móvil | P1 | Completada | Claude | | | 12 dic | Usados en la home y en las páginas de servicio |
| POR-07 | Demo de spa boutique (una página) | P3 | Futuro | Ambos | Primeras reuniones | 4 | | Se decide tras ver qué piden los primeros prospectos |
| POR-08 | Demo de finca de bodas (una página) | P3 | Futuro | Ambos | Primeras reuniones | 4 | | Igual que POR-07 |

## 4. Infraestructura tecnológica

| ID | Tarea | Prio | Estado | Resp. | Depende | Tiempo | Fecha | Hecho cuando |
|---|---|---|---|---|---|---|---|---|
| TEC-01 | Investigar los motores de reserva más usados en Costa Brava y Empordà y cómo se integran | P2 | Pendiente | Claude | CRM-03 | 2 | 16 ene | Tabla con motor, tipo de integración y límites, alimentada con los datos del CRM |
| TEC-02 | Investigar alojamiento y CMS con costes reales para clientes (estático, CMS ligero) | P2 | Pendiente | Claude | | 2 | 16 ene | Comparativa con coste mensual y quién edita qué |
| TEC-03 | Arquitectura reutilizable: plantilla base y componentes sin limitar la creatividad | P2 | Pendiente | Claude | TEC-02 | 3 | 30 ene | Repo plantilla listo para clonar en un cliente |
| TEC-04 | Definir cómo se implementa la invitación básica (datos, envío, plantilla) | P2 | Pendiente | Ambos | TEC-01 | 2 | 30 ene | Documento con el flujo y qué es básico y qué avanzado |
| TEC-05 | Seguridad, privacidad y mantenimiento para clientes (copias, actualizaciones, RGPD) | P2 | Pendiente | Claude | TEC-02 | 1 | 13 feb | Checklist de Enfora Care |
| TEC-06 | Integraciones con PMS para el portal del huésped | P3 | Futuro | Ambos | Primer cliente | | | Solo cuando un cliente lo pida. No construimos PMS ni plataforma propia |

## 5. Servicios y modelo económico

| ID | Tarea | Prio | Estado | Resp. | Depende | Tiempo | Fecha | Hecho cuando |
|---|---|---|---|---|---|---|---|---|
| NEG-01 | Precios internos orientativos | P1 | Completada | Martina | | | 12 dic | En Notion → Estrategia interna |
| NEG-02 | Alcance de cada servicio: qué incluye y qué se cobra aparte (cinco momentos, Care, Partner) | P1 | Pendiente | Ambos | | 2 | 9 ene | Una ficha por servicio en Notion (interno) |
| NEG-03 | Plantilla de propuesta | P1 | Pendiente | Ambos | NEG-02 | 2 | 16 ene | Plantilla lista para duplicar |
| NEG-04 | Contrato y condiciones comerciales (pagos, revisiones, plazos, propiedad) | P1 | Pendiente | Martina (revisión) · Claude (borrador) | NEG-02 | 2 | 23 ene | Borrador revisado; idealmente lo mira una gestoría o abogado |
| NEG-05 | Calcular horas, costes y margen por tipo de proyecto | P2 | Pendiente | Ambos | NEG-02 | 1 | 23 ene | Hoja con horas estimadas y margen por servicio |
| NEG-06 | Proceso de entrega y paso a mantenimiento | P2 | Pendiente | Claude | OPS-01 | 1 | 30 ene | Checklist de entrega |

## 6. CRM y captación

Sin correos en frío ni contactos automáticos. Contacto personal y con algo de valor delante (el análisis en vídeo).

| ID | Tarea | Prio | Estado | Resp. | Depende | Tiempo | Fecha | Hecho cuando |
|---|---|---|---|---|---|---|---|---|
| CRM-01 | Crear el CRM en Notion (privado) con los campos acordados y las etapas: oportunidad visual, prospecto cualificado, en conversación, propuesta, cliente, descartado | P1 | Hecho | Claude | | 1 | 15 dic | Base de datos creada y probada con 1 ficha |
| CRM-02 | Plantilla de diagnóstico de experiencia digital (los cinco momentos) | P1 | Hecho | Ambos | | 2 | 18 dic | Plantilla en Notion con 3-4 mejoras concretas por lugar |
| CRM-03 | Investigar 30-40 establecimientos en Costa Brava y Empordà (experiencia física extraordinaria, presencia digital mejorable) | P1 | Pendiente | Ambos | CRM-01 | 6 | 15 ene | 30+ fichas completas en el CRM |
| CRM-04 | Elegir los 10 mejores prospectos cualificados | P1 | Pendiente | Martina | CRM-03 | 1 | 16 ene | 10 fichas en "prospecto cualificado" |
| CRM-05 | Análisis personalizados en vídeo (Loom o similar, 3-5 min) | P1 | Pendiente | Martina | CRM-02, CRM-04 | 5 | 6 feb | 10 vídeos grabados y enviados de forma personal |
| CRM-06 | Conversaciones comerciales | P1 | Pendiente | Martina | CRM-05 | continuo | 12 mar | 15 conversaciones registradas en el CRM |
| CRM-07 | Propuestas a quien tenga interés real | P1 | Pendiente | Ambos | NEG-03, CRM-06 | continuo | 12 mar | Propuestas enviadas y registradas |
| CRM-08 | Ampliar a Baleares | P3 | Futuro | Ambos | CRM-03 | | | Tras validar en Costa Brava y Empordà |
| CRM-09 | Plantilla de propuesta comercial (página privada + PDF) | P1 | Hecho | Claude | | 2 | 12 dic | Plantilla con ejemplo Sol de Mar, fuera del repo público |
| CRM-10 | Área de cliente propia (client.enforastudio.com): estado del proyecto, facturas, mensajes | P3 | Futuro | Ambos | 20 lugares contactados, dominio | | | No empezar hasta haber contactado al menos a 20 clientes potenciales. Construirlo con un cliente real |

## 7. Redes

Sin Pinterest, TikTok ni publicidad en esta fase. El blog (Journal) vive en la web.

| ID | Tarea | Prio | Estado | Resp. | Depende | Tiempo | Fecha | Hecho cuando |
|---|---|---|---|---|---|---|---|---|
| RED-01 | Perfil de Instagram @enforastudio (bio, enlace, destacados) | P2 | Pendiente | Martina | WEB-08 | 1 | 22 dic | Perfil completo y coherente con la web |
| RED-02 | Banco de contenidos reutilizables (Sol de Mar, invitación, portal, mockups, reflexiones de hospitality) | P2 | Pendiente | Claude | | 2 | 9 ene | 15-20 piezas preparadas en una carpeta |
| RED-03 | Calendario editorial mensual (2 posts IG + 1 LinkedIn por semana) | P2 | Pendiente | Ambos | RED-02 | 1 | 9 ene | Calendario de enero en Notion |
| RED-04 | LinkedIn: actualizar perfil personal | P2 | Pendiente | Martina | | 1 | 9 ene | Perfil cuenta Enfora y la experiencia en Guestline |
| RED-05 | Publicar según calendario | P2 | Pendiente | Martina | RED-03 | continuo | | Ritmo sostenido 4 semanas seguidas |
| RED-06 | Crear la página de empresa de Enfora Studio en LinkedIn (logo, portada, descripción, web, servicios) | P2 | Pendiente | Martina (crear) · Claude (textos e imágenes) | | 1 | 20 dic | Página publicada, enlazada desde el perfil de Martina y desde el pie de la web |

## 8. Colaboraciones

| ID | Tarea | Prio | Estado | Resp. | Depende | Tiempo | Fecha | Hecho cuando |
|---|---|---|---|---|---|---|---|---|
| COL-01 | Lista de posibles colaboradores: fotógrafos de hotel y arquitectura, wedding planners, estudios de branding, consultores hoteleros, interioristas de hospitality | P3 | Pendiente | Claude | | 2 | 6 feb | 15-20 nombres en Notion con por qué encajan |
| COL-02 | Retomar contacto con la red anterior del sector hotelero | P2 | Pendiente | Martina | RED-04 | 1 | 23 ene | 5-10 mensajes personales enviados |

## 9. Operativa del estudio

| ID | Tarea | Prio | Estado | Resp. | Depende | Tiempo | Fecha | Hecho cuando |
|---|---|---|---|---|---|---|---|---|
| OPS-01 | Proceso de trabajo de principio a fin: conversación, diagnóstico, propuesta, contrato, investigación, dirección creativa, diseño, desarrollo, revisiones, publicación, entrega, mantenimiento | P2 | Pendiente | Claude | NEG-02 | 1 | 16 ene | Documento interno en Notion |
| OPS-02 | Plantillas: email de bienvenida al cliente, cuestionario inicial, checklist de lanzamiento | P2 | Pendiente | Claude | OPS-01 | 2 | 30 ene | Plantillas en Notion |
| OPS-03 | Registro de horas y costes por proyecto | P2 | Pendiente | Ambos | | 1 | 30 ene | Hoja lista antes del primer proyecto |

---

## Objetivos de los primeros 90 días (hasta el 12 mar 2027)

| Objetivo | Estado |
|---|---|
| Web de Enfora publicada | Completada (falta dominio) |
| Proyecto conceptual excepcional | Completada |
| Invitación digital funcional | Completada |
| 30-40 prospectos identificados | Pendiente |
| 15 conversaciones comerciales | Pendiente |
| 1-2 proyectos remunerados | Pendiente |
| Medir horas, costes, margen y demanda real | Pendiente |

Objetivo económico 2027: 30.000 € de facturación. Es un objetivo, no una previsión.
