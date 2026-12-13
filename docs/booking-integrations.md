# Registro de integraciones del Booking Bar

Documento técnico interno. Última comprobación: 13 de diciembre de 2026.

El Booking Bar (`js/booking-bar.js`) no hace reservas: lleva al huésped al motor del alojamiento con fechas y ocupación ya puestas. Disponibilidad, precios, pagos y reservas siguen siempre en el sistema del proveedor.

## Cómo leer los estados

- **Documentado**: hay documentación oficial del proveedor (o un documento técnico del propio proveedor) con el formato del enlace.
- **Implementado**: el Booking Bar genera ese formato y está cubierto por las pruebas automáticas (`/booking-bar/`, pruebas de URL).
- **Verificado**: probado de principio a fin con un alojamiento real y su motor en producción, comprobando que el motor abre con las fechas y la ocupación correctas. **Ninguna integración está verificada todavía.**

## Resumen

| Proveedor | Tipo de integración | Documentado | Implementado | Verificado | Última comprobación |
|---|---|---|---|---|---|
| Mews | Nativa (`data-engine="mews"`) | Sí | Sí | No | 13/12/2026 |
| Cloudbeds | Nativa (`data-engine="cloudbeds"`) | Sí | Sí | No | 13/12/2026 |
| SynXis (Sabre) | Nativa (`data-engine="synxis"`) | Sí | Sí | No | 13/12/2026 |
| Mirai | Plantilla | No hay formato público | Plantilla | No | 13/12/2026 |
| Amenitiz | Plantilla | No hay formato público de fechas | Plantilla | No | 13/12/2026 |
| Roiback | Plantilla | No hay formato público | Plantilla | No | 13/12/2026 |
| SiteMinder | Plantilla | Parcial, sin fechas ni ocupación | Plantilla | No | 13/12/2026 |
| D-EDGE | Plantilla | No hay formato oficial público | Plantilla | No | 13/12/2026 |
| Paraty Tech | Plantilla | No hay formato público | Plantilla | No | 13/12/2026 |
| Neobookings | Plantilla | No hay formato público | Plantilla | No | 13/12/2026 |
| WhatsApp | Consulta (`wa.me`) | Sí | Sí | No | 13/12/2026 |
| Email | Consulta (`mailto:`) | Sí | Sí | No | 13/12/2026 |

## Detalle por proveedor

### Mews

- **URL**: `https://app.mews.com/distributor/{configurationId}`
- **Parámetros soportados por el Booking Bar**: `mewsStart`, `mewsEnd` (fechas), `mewsAdultCount`, `mewsChildCount`, `language` (`es-ES`, `en-GB`…), `currency`, `mewsVoucherCode` (promo), `mewsRoom` + `mewsRoute=rates` (habitación).
- **Formato de fechas**: `YYYY-MM-DD`.
- **Limitaciones**: la documentación no tiene parámetro de edades de niños ni de varias habitaciones, así que el Booking Bar no los ofrece con Mews. `mewsRoom` necesita el GUID de la habitación.
- **Documentación oficial**: https://docs.mews.com/booking-engine-guide/booking-engine-standalone/deeplinks

### Cloudbeds

- **URL**: `https://hotels.cloudbeds.com/reservation/{code}/`
- **Parámetros soportados**: `checkin`, `checkout`, `adults`, `kids`, `currency` (en minúsculas) en la consulta; `room_type` (abreviatura) y `promo` (nombre privado del plan) tras `#`.
- **Formato de fechas**: `YYYY-MM-DD`.
- **Limitaciones**: sin edades. La ayuda menciona `rooms` en algún ejemplo, pero no queda claro dónde va (consulta o `#`), así que no se envía. `promo` debe coincidir exactamente con el nombre del plan. El idioma aparece solo como segmento `/en/` en un ejemplo, sin explicar: no se envía.
- **Documentación oficial**: https://myfrontdesk.cloudbeds.com/hc/en-us/articles/115004684433

### SynXis (Sabre)

- **URL**: `https://be.synxis.com/` o el dominio propio del hotel (`data-base`, solo https).
- **Parámetros soportados**: `Hotel`, `Chain`, `arrive`, `depart`, `adult`, `child` (se omite si es 0, como pide la guía), `Rooms` con valores por habitación separados por comas (`adult=2,1&child=1,0`), `Currency`, `Promo`, `Room`, `SRC` (subfuente para atribución).
- **Formato de fechas**: `MM/DD/YYYY` (el de los ejemplos de la guía sin `locale`).
- **Limitaciones**: la guía oficial indica que, si se pasa `locale`, las fechas deben ir en el formato de ese idioma; no lo enviamos para evitar errores. Las edades de los niños (`childages`) solo aparecen en integraciones de terceros, no en la guía oficial: no se envían. Hay que confirmar con el hotel si usa chain o solo hotel.
- **Documentación**: guía "SynXis Booking Engine Linking Instructions" de Sabre (copia pública: https://preferrednet.net/media/1291639/synxis-be-linking-designer.pdf). La página de ayuda oficial `be-cms.synxis.com/help/Tasks/Create_a_SynXis_Booking_Engine_URL_Manually.htm` existe pero no se pudo leer de forma automática.

### Mirai, Amenitiz, Roiback, Paraty Tech, Neobookings

- **Tipo**: plantilla personalizada (`data-engine="template"`).
- **Estado**: no se ha encontrado documentación pública oficial del formato de enlace profundo. No se inventan parámetros.
- **Qué hacer**: pedir al proveedor (o al hotel, que puede pedirlo a su gestor de cuenta) el formato exacto, el formato de fecha, si acepta edades y varias habitaciones, e idioma y moneda. Con eso se rellena la plantilla en el configurador.
- **Notas**: Amenitiz documenta la URL del motor (`https://{hotel}.amenitiz.io/booking/room`) y su uso en iframe, no parámetros de fechas. Roiback menciona deeplinks a resultados en su blog, sin formato.

### SiteMinder

- **Tipo**: plantilla.
- **Estado**: hay documentación de APIs de canal, pero no un formato público de enlace al motor con fechas y ocupación. Confirmar con soporte.

### D-EDGE

- **Tipo**: plantilla.
- **Estado**: existen implementaciones públicas de terceros con un formato `/redirect/{grupo}/{hotel}/{locale}/RoomSelection?arrivalDate=…&departureDate=…&selectedAdultCount=…&selectedChildCount=…`, pero no documentación oficial. Usarlo solo si D-EDGE o el hotel lo confirman.

### WhatsApp y email

- Para villas y casas sin motor. Generan un mensaje con fechas, noches, ocupación, edades y habitaciones en el idioma del buscador. El número o el email son del alojamiento; no se envían a la analítica.

## Placeholders de la plantilla

`{checkin}` `{checkout}` `{nights}` `{adults}` `{children}` `{rooms}` `{childages}` (separadas por comas) `{lang}` (`es`) `{locale}` (`es-ES`) `{currency}` `{room}` `{promo}` `{id}`

Fechas según `data-date-format`: `YYYY-MM-DD`, `DD/MM/YYYY`, `DD-MM-YYYY`, `MM/DD/YYYY`, `DD.MM.YYYY`.

## Seguridad

- Las plantillas y los dominios propios solo se aceptan con `https://`. Cualquier otro protocolo (`javascript:`, `data:`, `http:`) se rechaza y el buscador muestra un mensaje de contacto.
- Todos los valores se codifican con `encodeURIComponent`. Los identificadores de Mews y Cloudbeds solo admiten letras, números y `._~-`; los de SynXis, solo números.
- Las fechas se tratan como texto `YYYY-MM-DD`, sin zonas horarias. "Hoy" es la fecha local del huésped.

## Cómo verificar una integración con un alojamiento real

1. Configurar el buscador en `/booking-bar/` con los datos del hotel.
2. Probar las combinaciones de prueba (fin de semana, familia con edades, varias habitaciones, estancia larga, cambio de hora).
3. Abrir cada enlace en el motor real y comprobar fechas, ocupación, idioma, moneda y promo.
4. Anotar resultado, fecha y alojamiento en este registro y cambiar "Verificado" a "Sí (alojamiento, fecha)".
