# Analítica del Booking Bar

Documento técnico interno. Preparado para activarse en producción cuando exista la configuración definitiva de Google Tag Manager y GA4 de cada alojamiento.

## Qué hace el componente

El Booking Bar solo añade eventos a `window.dataLayer`. No carga Google Tag Manager, no instala cookies y no envía nada por su cuenta: si la web no tiene GTM, los eventos no van a ninguna parte. Cada evento también se emite como evento DOM `ebk:<nombre>` en el formulario.

## Eventos

| Evento | Cuándo se envía | Duplicados |
|---|---|---|
| `booking_bar_view` | Cuando al menos el 50 % del buscador entra en pantalla | Una vez por carga de página |
| `booking_bar_start` | Primera interacción (foco o cambio en cualquier campo) | Una vez por carga |
| `booking_search` | Búsqueda válida enviada a un motor | Una por envío; el botón se bloquea 2,5 s para evitar dobles clics |
| `booking_redirect` | Justo antes de salir hacia el motor | Una por envío. Incluye `destination_host` |
| `booking_error` | Error de validación (`validation_past`, `validation_order`, `validation_long`, `validation_age`) o de configuración (`configuration`) | Uno por intento |
| `whatsapp_inquiry` | Envío en modo WhatsApp | Una por envío |
| `email_inquiry` | Envío en modo email | Una por envío |

## Parámetros

`booking_engine`, `component_id` (`data-ebk-id`), `component_location` (`data-placement`), `nights`, `lead_time_days` (días entre hoy y la llegada), `adults`, `children`, `rooms`, `language`, `currency`, `page_path` y, si están en la URL de la página, `utm_source`, `utm_medium`, `utm_campaign`, `utm_content`, `utm_term`, `gclid`, `gbraid`, `wbraid`.

**No se envían datos personales**: ni nombres, ni emails, ni teléfonos (tampoco el del alojamiento en modo WhatsApp), ni la URL completa del motor. Los valores de campaña que contienen `@` se descartan.

## Configuración en Google Tag Manager

1. Variables de capa de datos para cada parámetro de la lista.
2. Un activador "Evento personalizado" por evento (o uno con la expresión regular `^(booking_|whatsapp_inquiry|email_inquiry)`).
3. Una etiqueta "Evento de GA4" que reenvíe el nombre del evento y los parámetros.
4. En GA4, registrar como dimensiones personalizadas los parámetros que se quieran analizar (`booking_engine`, `component_location`, `lead_time_days`…).
5. Marcar `booking_search` (o `booking_redirect`) como evento clave **de intención**. No es una reserva.

## Consentimiento de cookies

- Con Consent Mode v2, GTM decide qué se envía según el consentimiento. El Booking Bar no necesita cambios.
- Sin consentimiento de analítica, los eventos se quedan en `dataLayer` o se envían sin cookies según la configuración del modo de consentimiento.
- El botón fijo de móvil se puede subir por encima del banner de cookies con `--ebk-sticky-offset`.

## Medición entre dominios (web → motor)

El motor suele estar en otro dominio (`app.mews.com`, `hotels.cloudbeds.com`, `be.synxis.com`, el dominio de Mirai…). Para que GA4 no pierda la sesión:

1. **El motor debe admitir la misma propiedad de GA4 o un contenedor de GTM.** Mews permite configurar un contenedor GTM en la configuración del Booking Engine; Cloudbeds y SynXis tienen sus propias opciones de seguimiento. Confirmar con cada proveedor qué admite y si acepta el parámetro `_gl`.
2. En GA4, Administrar › Flujos de datos › Configurar dominios: añadir el dominio de la web y el del motor.
3. El Booking Bar navega con JavaScript, así que el enlazador automático de GA4 (que decora clics en enlaces y envíos de formularios) puede no actuar. Para eso existe un gancho:

```js
window.EnforaBooking = window.EnforaBooking || {};
window.EnforaBooking.decorate = function (url) {
  // Devolver la URL con el parámetro de enlace entre dominios, si la configuración de GA4 lo ofrece.
  return url;
};
```

El gancho solo acepta URLs `https` y nunca se aplica a WhatsApp ni a email. Hay que implementarlo según la versión de GA4/GTM en uso y probarlo con el modo de vista previa de GTM.
4. Añadir el dominio del motor a la lista de exclusión de referencias para que el regreso tras el pago no cuente como una visita nueva.

## Atribución de campañas por proveedor

| Proveedor | Qué hacer |
|---|---|
| Mews | Configurar el contenedor GTM en Mews Operations › Booking Engine. Confirmar con Mews cómo conserva las UTM. |
| Cloudbeds | Revisar las opciones de Google Analytics del motor y si conserva `_gl` y UTM. |
| SynXis | Usar `SRC` para la subfuente (`data-src`) y confirmar con Sabre la configuración de GA4. |
| Motores por plantilla | Preguntar al proveedor si acepta `_gl`, UTM y su propio contenedor. |

## Eventos que dependen del motor externo

`room_select`, `begin_checkout` y `purchase` ocurren dentro del motor, no en la web de Enfora. Solo existen si el proveedor los envía a la misma propiedad de GA4. **El Booking Bar no los simula ni marca reservas completadas.** Cualquier informe de reservas debe salir del motor o de GA4 cuando el proveedor envíe `purchase` verificado.

## Antes de activar en producción

- [ ] Contenedor GTM y propiedad GA4 definitivos del alojamiento
- [ ] Banner de consentimiento y Consent Mode v2 configurados
- [ ] Etiquetas y activadores creados y probados en vista previa
- [ ] Dominios cruzados configurados y probados con el motor real
- [ ] `booking_search` marcado como evento clave de intención, no como reserva
