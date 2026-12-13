/*!
 * Enfora Booking Bar · v2
 * A small, dependency-free booking search. It sends guests to the hotel's own booking engine with dates and
 * guests already filled in (a "deep link"). Availability, prices, payment and the booking itself stay in the
 * engine. Enfora never handles cards, rates or reservations.
 *
 * Minimal usage (with a no-JavaScript fallback link inside the form):
 *   <form class="ebk" data-engine="mews" data-id="CONFIGURATION-ID" data-lang="es">
 *     <a class="ebk-fallback" href="https://app.mews.com/distributor/CONFIGURATION-ID">Reservar</a>
 *   </form>
 *   <script src="js/booking-bar.js" defer></script>
 *
 * Engines (full parameter notes and sources in docs/booking-integrations.md):
 *   mews       data-id = Booking Engine configuration ID. Documented: docs.mews.com › Booking Engine Standalone › Deeplinks
 *   cloudbeds  data-id = Booking Engine code.             Documented: Cloudbeds Help Center (article 115004684433)
 *   synxis     data-hotel-id + data-chain-id.             Documented: SynXis Booking Engine linking instructions (Sabre)
 *   template   data-template = an https URL with placeholders (any other engine: Mirai, Amenitiz, Roiback, SiteMinder,
 *              D-EDGE, Paraty, Neobookings…). Placeholders: {checkin} {checkout} {nights} {adults} {children} {rooms}
 *              {childages} {lang} {locale} {currency} {room} {promo} {id}
 *              data-date-format = YYYY-MM-DD | DD/MM/YYYY | DD-MM-YYYY | MM/DD/YYYY | DD.MM.YYYY
 *   whatsapp   data-id = +34600000000   (enquiry with a ready message, no engine needed)
 *   email      data-id = hola@hotel.com (enquiry with a ready message, no engine needed)
 *
 * Optional attributes
 *   data-lang        en | es | ca | fr | de | it (default: <html lang>)
 *   data-currency    ISO code, e.g. EUR          data-promo  promo / voucher code   data-room  room code
 *   data-children    "false" hides children       data-child-ages "true" asks the age of each child (where useful)
 *   data-rooms       "true" lets guests book several rooms (only for engines that accept it, see ENGINES.*.rooms)
 *   data-max-rooms   default 4                    data-max-adults default 6 (per room)  data-max-children default 4
 *   data-max-nights  default 30                   data-min-ahead  days from today for the default arrival (default 14)
 *   data-perk        a line under the bar, e.g. "Booking here: breakfast included"
 *   data-label       button text                  data-target "_blank" opens the engine in a new tab
 *   data-hotel       property name for enquiry messages
 *   data-sticky      "mobile" adds a fixed "Check availability" button on small screens while the bar is off screen.
 *                    Offset it above a cookie banner with the CSS variable --ebk-sticky-offset (e.g. 72px).
 *   data-ebk-id      component id for analytics (default: engine-name + index)
 *   data-placement   where the bar sits, for analytics (e.g. "hero", "rooms", "footer")
 *   data-preview     shows the generated URL instead of leaving (used by the configurator)
 *
 * Theming: CSS variables --ebk-bg --ebk-fg --ebk-accent --ebk-accent-fg --ebk-line --ebk-radius (button)
 *   --ebk-box-radius --ebk-font --ebk-label-size --ebk-focus --ebk-error --ebk-sticky-offset
 *
 * Measurement: pushes GA4-style events to window.dataLayer (see docs/booking-analytics.md):
 *   booking_bar_view · booking_bar_start · booking_search · booking_redirect · booking_error
 *   whatsapp_inquiry · email_inquiry. No personal data is sent. Each event also fires a DOM event "ebk:<name>".
 *   window.EnforaBooking.decorate = function (url) { return url } lets the site add a cross-domain linker before leaving.
 */
(function () {
  "use strict";

  /* ---------- Text ---------- */
  function plural(n, one, many) { return n + " " + (n === 1 ? one : many); }
  var T = {
    en: { loc: "en-GB", in: "Arrival", out: "Departure", ad: "Adults", ch: "Children", rm: "Rooms", room: "Room", age: "Age of child", guests: "Guests", done: "Done",
      go: "Check availability", wa: "Ask on WhatsApp", ask: "Ask for availability",
      n: function (x) { return plural(x, "night", "nights"); }, a: function (x) { return plural(x, "adult", "adults"); }, c: function (x) { return plural(x, "child", "children"); }, r: function (x) { return plural(x, "room", "rooms"); },
      e_past: "Choose an arrival from today onwards.", e_order: "Choose a departure after your arrival.", e_long: function (m) { return "Stays of up to " + m + " nights can be booked online."; }, e_age: "Tell us the age of each child.", e_cfg: "Booking is not available right now. Please contact us.",
      subj: function (h) { return "Availability" + (h ? " · " + h : ""); },
      msg: function (h, i, o, n, occ) { return "Hello" + (h ? " " + h : "") + ", do you have availability from " + i + " to " + o + " (" + n + ") for " + occ + "? Thank you."; },
      ages: function (l) { return " (ages " + l + ")"; } },
    es: { loc: "es-ES", in: "Llegada", out: "Salida", ad: "Adultos", ch: "Niños", rm: "Habitaciones", room: "Habitación", age: "Edad del niño", guests: "Huéspedes", done: "Listo",
      go: "Ver disponibilidad", wa: "Consultar por WhatsApp", ask: "Pedir disponibilidad",
      n: function (x) { return plural(x, "noche", "noches"); }, a: function (x) { return plural(x, "adulto", "adultos"); }, c: function (x) { return plural(x, "niño", "niños"); }, r: function (x) { return plural(x, "habitación", "habitaciones"); },
      e_past: "Elige una llegada a partir de hoy.", e_order: "Elige una salida posterior a la llegada.", e_long: function (m) { return "Online se pueden reservar estancias de hasta " + m + " noches."; }, e_age: "Indica la edad de cada niño.", e_cfg: "Ahora mismo no se puede reservar online. Escríbenos.",
      subj: function (h) { return "Disponibilidad" + (h ? " · " + h : ""); },
      msg: function (h, i, o, n, occ) { return "Hola" + (h ? " " + h : "") + ", ¿tenéis disponibilidad del " + i + " al " + o + " (" + n + ") para " + occ + "? Gracias."; },
      ages: function (l) { return " (edades: " + l + ")"; } },
    ca: { loc: "ca-ES", in: "Arribada", out: "Sortida", ad: "Adults", ch: "Nens", rm: "Habitacions", room: "Habitació", age: "Edat del nen", guests: "Hostes", done: "Fet",
      go: "Veure disponibilitat", wa: "Consultar per WhatsApp", ask: "Demanar disponibilitat",
      n: function (x) { return plural(x, "nit", "nits"); }, a: function (x) { return plural(x, "adult", "adults"); }, c: function (x) { return plural(x, "nen", "nens"); }, r: function (x) { return plural(x, "habitació", "habitacions"); },
      e_past: "Tria una arribada a partir d'avui.", e_order: "Tria una sortida posterior a l'arribada.", e_long: function (m) { return "En línia es poden reservar estades de fins a " + m + " nits."; }, e_age: "Indica l'edat de cada nen.", e_cfg: "Ara mateix no es pot reservar en línia. Escriu-nos.",
      subj: function (h) { return "Disponibilitat" + (h ? " · " + h : ""); },
      msg: function (h, i, o, n, occ) { return "Hola" + (h ? " " + h : "") + ", teniu disponibilitat del " + i + " al " + o + " (" + n + ") per a " + occ + "? Gràcies."; },
      ages: function (l) { return " (edats: " + l + ")"; } },
    fr: { loc: "fr-FR", in: "Arrivée", out: "Départ", ad: "Adultes", ch: "Enfants", rm: "Chambres", room: "Chambre", age: "Âge de l'enfant", guests: "Voyageurs", done: "Valider",
      go: "Voir les disponibilités", wa: "Demander sur WhatsApp", ask: "Demander les disponibilités",
      n: function (x) { return plural(x, "nuit", "nuits"); }, a: function (x) { return plural(x, "adulte", "adultes"); }, c: function (x) { return plural(x, "enfant", "enfants"); }, r: function (x) { return plural(x, "chambre", "chambres"); },
      e_past: "Choisissez une arrivée à partir d'aujourd'hui.", e_order: "Choisissez un départ après votre arrivée.", e_long: function (m) { return "Les séjours jusqu'à " + m + " nuits se réservent en ligne."; }, e_age: "Indiquez l'âge de chaque enfant.", e_cfg: "La réservation en ligne n'est pas disponible pour le moment. Contactez-nous.",
      subj: function (h) { return "Disponibilités" + (h ? " · " + h : ""); },
      msg: function (h, i, o, n, occ) { return "Bonjour" + (h ? " " + h : "") + ", avez-vous des disponibilités du " + i + " au " + o + " (" + n + ") pour " + occ + " ? Merci."; },
      ages: function (l) { return " (âges : " + l + ")"; } },
    de: { loc: "de-DE", in: "Anreise", out: "Abreise", ad: "Erwachsene", ch: "Kinder", rm: "Zimmer", room: "Zimmer", age: "Alter des Kindes", guests: "Gäste", done: "Fertig",
      go: "Verfügbarkeit prüfen", wa: "Per WhatsApp anfragen", ask: "Verfügbarkeit anfragen",
      n: function (x) { return plural(x, "Nacht", "Nächte"); }, a: function (x) { return plural(x, "Erwachsener", "Erwachsene"); }, c: function (x) { return plural(x, "Kind", "Kinder"); }, r: function (x) { return plural(x, "Zimmer", "Zimmer"); },
      e_past: "Wählen Sie eine Anreise ab heute.", e_order: "Wählen Sie eine Abreise nach der Anreise.", e_long: function (m) { return "Online buchbar sind Aufenthalte bis zu " + m + " Nächten."; }, e_age: "Bitte geben Sie das Alter jedes Kindes an.", e_cfg: "Online-Buchung ist gerade nicht möglich. Bitte kontaktieren Sie uns.",
      subj: function (h) { return "Verfügbarkeit" + (h ? " · " + h : ""); },
      msg: function (h, i, o, n, occ) { return "Hallo" + (h ? " " + h : "") + ", haben Sie vom " + i + " bis " + o + " (" + n + ") für " + occ + " noch etwas frei? Vielen Dank."; },
      ages: function (l) { return " (Alter: " + l + ")"; } },
    it: { loc: "it-IT", in: "Arrivo", out: "Partenza", ad: "Adulti", ch: "Bambini", rm: "Camere", room: "Camera", age: "Età del bambino", guests: "Ospiti", done: "Fatto",
      go: "Verifica disponibilità", wa: "Chiedi su WhatsApp", ask: "Chiedi disponibilità",
      n: function (x) { return plural(x, "notte", "notti"); }, a: function (x) { return plural(x, "adulto", "adulti"); }, c: function (x) { return plural(x, "bambino", "bambini"); }, r: function (x) { return plural(x, "camera", "camere"); },
      e_past: "Scegli un arrivo da oggi in poi.", e_order: "Scegli una partenza successiva all'arrivo.", e_long: function (m) { return "Online si prenotano soggiorni fino a " + m + " notti."; }, e_age: "Indica l'età di ogni bambino.", e_cfg: "La prenotazione online non è disponibile al momento. Contattaci.",
      subj: function (h) { return "Disponibilità" + (h ? " · " + h : ""); },
      msg: function (h, i, o, n, occ) { return "Buongiorno" + (h ? " " + h : "") + ", avete disponibilità dal " + i + " al " + o + " (" + n + ") per " + occ + "? Grazie."; },
      ages: function (l) { return " (età: " + l + ")"; } }
  };

  /* ---------- Dates as plain YYYY-MM-DD strings (no time zones involved) ---------- */
  var RE_DATE = /^(\d{4})-(\d{2})-(\d{2})$/;
  function pad(n) { return (n < 10 ? "0" : "") + n; }
  function todayStr() { var d = new Date(); return d.getFullYear() + "-" + pad(d.getMonth() + 1) + "-" + pad(d.getDate()); }
  function utc(s) { var m = RE_DATE.exec(s || ""); return m ? Date.UTC(+m[1], +m[2] - 1, +m[3]) : NaN; }
  function addDays(s, n) { var d = new Date(utc(s) + n * 864e5); return d.getUTCFullYear() + "-" + pad(d.getUTCMonth() + 1) + "-" + pad(d.getUTCDate()); }
  function diffDays(a, b) { return Math.round((utc(b) - utc(a)) / 864e5); }
  function validDate(s) { var t = utc(s); if (isNaN(t)) return false; var d = new Date(t); return addDays(s, 0) === s && d.getUTCFullYear() > 2000; }
  function fmt(s, f) {
    var m = RE_DATE.exec(s); if (!m) return "";
    if (!f || f === "YYYY-MM-DD") return s;
    return f.replace("YYYY", m[1]).replace("MM", m[2]).replace("DD", m[3]);
  }
  function longDate(s, loc) { return new Date(utc(s)).toLocaleDateString(loc, { day: "numeric", month: "long", timeZone: "UTC" }); }

  /* ---------- Safe URL building ---------- */
  var SAFE_ID = /^[A-Za-z0-9._~-]{1,128}$/;
  function qs(o) {
    return Object.keys(o).filter(function (k) { return o[k] !== "" && o[k] != null; })
      .map(function (k) { return encodeURIComponent(k) + "=" + encodeURIComponent(o[k]); }).join("&");
  }
  function safeHttps(url, sameOriginOk) {
    try {
      var u = new URL(url);
      if (u.username || u.password) return "";
      if (u.protocol === "https:") return u.href;
      /* A page on the same site (e.g. a demo) is allowed even on http/file while testing */
      if (sameOriginOk && (u.protocol === "http:" || u.protocol === "file:") && u.protocol === location.protocol && u.host === location.host) return u.href;
      return "";
    } catch (e) { return ""; }
  }
  function sum(a) { return a.reduce(function (x, y) { return x + y; }, 0); }

  /* ---------- Engines ----------
     Each engine: build(o) returns a URL (or "" when the configuration is invalid),
     rooms: accepts several rooms, ages: accepts child ages, status: see docs/booking-integrations.md */
  var ENGINES = {
    mews: {
      rooms: false, ages: false, status: "documented",
      build: function (o) {
        if (!SAFE_ID.test(o.id)) return "";
        var q = { mewsStart: o.checkin, mewsEnd: o.checkout, mewsAdultCount: o.adults, mewsChildCount: o.children, language: o.locale };
        if (o.currency) q.currency = o.currency;
        if (o.promo) q.mewsVoucherCode = o.promo;
        if (o.room) { q.mewsRoom = o.room; q.mewsRoute = "rates"; }
        return "https://app.mews.com/distributor/" + encodeURIComponent(o.id) + "?" + qs(q);
      }
    },
    cloudbeds: {
      rooms: false, ages: false, status: "documented",
      build: function (o) {
        if (!SAFE_ID.test(o.id)) return "";
        var q = { checkin: o.checkin, checkout: o.checkout, adults: o.adults, kids: o.children };
        if (o.currency) q.currency = o.currency.toLowerCase();
        var h = [];
        if (o.room) h.push("room_type=" + encodeURIComponent(o.room));
        if (o.promo) h.push("promo=" + encodeURIComponent(o.promo));
        return "https://hotels.cloudbeds.com/reservation/" + encodeURIComponent(o.id) + "/?" + qs(q) + (h.length ? "#" + h.join("&") : "");
      }
    },
    synxis: {
      rooms: true, ages: false, status: "documented",
      build: function (o) {
        if (!/^\d{1,10}$/.test(o.hotelId) || (o.chainId && !/^\d{1,10}$/.test(o.chainId))) return "";
        var base = safeHttps(o.base || "https://be.synxis.com/");
        if (!base) return "";
        var q = { Hotel: o.hotelId, Chain: o.chainId, arrive: fmt(o.checkin, "MM/DD/YYYY"), depart: fmt(o.checkout, "MM/DD/YYYY") };
        if (o.rooms.length > 1) {
          q.Rooms = o.rooms.length;
          q.adult = o.rooms.map(function (r) { return r.a; }).join(",");
          if (o.children > 0) q.child = o.rooms.map(function (r) { return r.c; }).join(",");
        } else {
          q.adult = o.adults;
          if (o.children > 0) q.child = o.children; /* SynXis: omit child when it is 0 */
        }
        if (o.currency) q.Currency = o.currency;
        if (o.promo) q.Promo = o.promo;
        if (o.room) q.Room = o.room;
        if (o.src) q.SRC = o.src;
        return base.replace(/\?.*$/, "") + "?" + qs(q).replace(/(arrive|depart)=(\d\d)%2F(\d\d)%2F/g, "$1=$2/$3/");
      }
    },
    template: {
      rooms: true, ages: true, status: "template",
      build: function (o) {
        var t = o.template || "";
        if (!/^(https:\/\/|http:\/\/|file:\/\/)/i.test(t)) return "";
        var url = t.replace(/\{(\w+)\}/g, function (_, k) {
          var v = o.vars[k];
          if (v == null) return "";
          var e = encodeURIComponent(v);
          return (k === "checkin" || k === "checkout") ? e.replace(/%2F/gi, "/") : e;
        });
        return safeHttps(url, true);
      }
    },
    whatsapp: {
      rooms: true, ages: true, status: "enquiry",
      build: function (o) { var n = String(o.id).replace(/\D/g, ""); return n.length >= 8 ? "https://wa.me/" + n + "?text=" + encodeURIComponent(o.message) : ""; }
    },
    email: {
      rooms: true, ages: true, status: "enquiry",
      build: function (o) { return /^[^\s@<>"]+@[^\s@<>"]+\.[a-z]{2,}$/i.test(o.id) ? "mailto:" + o.id + "?subject=" + encodeURIComponent(o.subject) + "&body=" + encodeURIComponent(o.message) : ""; }
    }
  };

  /* ---------- Analytics ---------- */
  var CAMPAIGN = ["utm_source", "utm_medium", "utm_campaign", "utm_content", "utm_term", "gclid", "gbraid", "wbraid"];
  function campaign() {
    var out = {}, p;
    try { p = new URLSearchParams(location.search); } catch (e) { return out; }
    CAMPAIGN.forEach(function (k) { var v = p.get(k); if (v && v.length < 120 && !/@/.test(v)) out[k] = v; });
    return out;
  }
  function push(f, name, extra) {
    var base = f.__ebk ? f.__ebk.base() : {};
    var ev = Object.assign({ event: name }, base, extra || {});
    (window.dataLayer = window.dataLayer || []).push(ev);
    try { f.dispatchEvent(new CustomEvent("ebk:" + name, { bubbles: true, detail: ev })); } catch (e) {}
  }

  /* ---------- Styles ---------- */
  var CSS =
    ".ebk{--_bg:var(--ebk-bg,#fff);--_fg:var(--ebk-fg,#2a221d);--_ac:var(--ebk-accent,#8a2a2e);--_acf:var(--ebk-accent-fg,#fff);--_ln:var(--ebk-line,rgba(42,34,29,.18));--_r:var(--ebk-radius,999px);--_er:var(--ebk-error,#a3242f);--_fo:var(--ebk-focus,var(--_ac));" +
    "position:relative;display:grid;grid-template-columns:repeat(2,minmax(0,1fr)) repeat(var(--_g,2),minmax(0,.7fr)) auto;align-items:stretch;background:var(--_bg);color:var(--_fg);border:1px solid var(--_ln);border-radius:var(--ebk-box-radius,16px);font-family:var(--ebk-font,inherit)}" +
    ".ebk *{box-sizing:border-box}" +
    ".ebk.ebk-adv{grid-template-columns:repeat(2,minmax(0,1fr)) minmax(0,1.2fr) auto}" +
    ".ebk .ebk-f{display:flex;flex-direction:column;justify-content:center;gap:2px;padding:12px 18px;border-right:1px solid var(--_ln);min-width:0;font-size:var(--ebk-label-size,11px);letter-spacing:.12em;text-transform:uppercase}" +
    ".ebk input,.ebk select{appearance:none;-webkit-appearance:none;border:0;border-radius:6px;background:none;color:inherit;font:inherit;font-size:16px;letter-spacing:0;text-transform:none;padding:4px 0;min-height:36px;width:100%;min-width:0}" +
    ".ebk select{background-image:linear-gradient(45deg,transparent 50%,currentColor 50%),linear-gradient(135deg,currentColor 50%,transparent 50%);background-position:calc(100% - 9px) 55%,calc(100% - 5px) 55%;background-size:4px 4px;background-repeat:no-repeat;padding-right:18px}" +
    ".ebk [aria-invalid=true]{color:var(--_er);text-decoration:underline wavy var(--_er);text-underline-offset:4px}" +
    ".ebk input:focus-visible,.ebk select:focus-visible,.ebk button:focus-visible,.ebk-sticky:focus-visible{outline:2px solid var(--_fo);outline-offset:2px}" +
    ".ebk .ebk-go{margin:8px;border:0;border-radius:var(--_r);background:var(--_ac);color:var(--_acf);font:inherit;font-size:12px;letter-spacing:.14em;text-transform:uppercase;padding:0 24px;min-height:48px;cursor:pointer;white-space:nowrap}" +
    ".ebk .ebk-go[disabled]{opacity:.6;cursor:progress}" +
    ".ebk .ebk-gb{appearance:none;border:0;background:none;color:inherit;font:inherit;font-size:16px;letter-spacing:0;text-transform:none;text-align:left;padding:4px 18px 4px 0;min-height:36px;cursor:pointer;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}" +
    ".ebk .ebk-pn{position:absolute;z-index:20;top:calc(100% + 8px);right:0;width:min(360px,100%);max-height:70vh;overflow:auto;background:var(--_bg);color:var(--_fg);border:1px solid var(--_ln);border-radius:var(--ebk-box-radius,16px);padding:16px 18px;box-shadow:0 18px 40px -20px rgba(0,0,0,.35)}" +
    ".ebk .ebk-pn[hidden]{display:none}" +
    ".ebk .ebk-rm{border:0;margin:0 0 12px;padding:0 0 12px;border-bottom:1px solid var(--_ln);display:grid;grid-template-columns:1fr 1fr;gap:8px 16px}" +
    ".ebk .ebk-rm legend{padding:0;margin-bottom:6px;font-size:12px;letter-spacing:.12em;text-transform:uppercase;opacity:.7}" +
    ".ebk .ebk-rm label{display:flex;flex-direction:column;font-size:12px;opacity:.9}" +
    ".ebk .ebk-rm select{border-bottom:1px solid var(--_ln);border-radius:0}" +
    ".ebk .ebk-pf{display:flex;justify-content:space-between;align-items:center;gap:12px}" +
    ".ebk .ebk-pf button{border:1px solid var(--_ln);background:none;color:inherit;border-radius:var(--_r);min-height:44px;padding:0 18px;font:inherit;font-size:12px;letter-spacing:.12em;text-transform:uppercase;cursor:pointer}" +
    ".ebk .ebk-n{grid-column:1/-1;margin:0;padding:0 18px 10px;font-size:13px;opacity:.75;min-height:1.4em}.ebk .ebk-n.ebk-e{color:var(--_er);opacity:1}" +
    ".ebk .ebk-p{grid-column:1/-1;margin:0;padding:12px 18px 0;font-size:14px;display:flex;gap:8px;align-items:baseline}.ebk .ebk-p::before{content:'✓';color:var(--_ac);font-weight:600}" +
    ".ebk .ebk-u{grid-column:1/-1;margin:0;padding:0 18px 12px;font:12px/1.5 ui-monospace,monospace;word-break:break-all;opacity:.8}" +
    ".ebk .ebk-sr{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}" +
    "@media(max-width:720px){.ebk,.ebk.ebk-adv{grid-template-columns:1fr 1fr}.ebk .ebk-f{border-right:0;border-bottom:1px solid var(--_ln)}.ebk .ebk-f.ebk-l{border-right:1px solid var(--_ln)}.ebk .ebk-f.ebk-w{grid-column:1/-1}.ebk .ebk-go{grid-column:1/-1}.ebk .ebk-pn{left:0;right:0;width:auto}}" +
    ".ebk-sticky{position:fixed;z-index:60;left:12px;right:12px;bottom:calc(12px + var(--ebk-sticky-offset,0px) + env(safe-area-inset-bottom,0px));min-height:52px;border:0;border-radius:var(--ebk-radius,999px);background:var(--ebk-accent,#8a2a2e);color:var(--ebk-accent-fg,#fff);font:inherit;font-family:var(--ebk-font,inherit);font-size:12px;letter-spacing:.14em;text-transform:uppercase;box-shadow:0 10px 30px -12px rgba(0,0,0,.45);cursor:pointer;transition:transform .3s,opacity .3s}" +
    ".ebk-sticky[hidden]{display:block;transform:translateY(140%);opacity:0;pointer-events:none;visibility:hidden}" +
    ".ebk-spacer{height:calc(76px + var(--ebk-sticky-offset,0px))}" +
    "@media(min-width:721px){.ebk-sticky,.ebk-spacer{display:none!important}}" +
    "@media(prefers-reduced-motion:reduce){.ebk-sticky{transition:none}}";

  function options(from, to, sel, labelFn) {
    var h = "";
    for (var i = from; i <= to; i++) h += '<option value="' + i + '"' + (i === sel ? " selected" : "") + ">" + (labelFn ? labelFn(i) : i) + "</option>";
    return h;
  }
  function esc(s) { return String(s).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; }); }

  var count = 0;

  function init(f) {
    if (f.__ebk) return f.__ebk;
    count++;
    var d = f.dataset;
    var lang = (d.lang || document.documentElement.lang || "en").slice(0, 2).toLowerCase();
    var t = T[lang] || T.en; if (!T[lang]) lang = "en";
    var engName = ENGINES[d.engine] ? d.engine : "template";
    var eng = ENGINES[engName];
    var enquiry = engName === "whatsapp" || engName === "email";
    var kids = d.children !== "false";
    var ages = kids && d.childAges === "true" && eng.ages;
    var multi = d.rooms === "true" && eng.rooms;
    var advanced = multi || ages;
    var maxA = Math.max(1, +(d.maxAdults || 6)), maxC = Math.max(0, +(d.maxChildren || 4)), maxR = Math.max(1, +(d.maxRooms || 4)), maxN = Math.max(1, +(d.maxNights || 30));
    var uid = "ebk" + count + Math.random().toString(36).slice(2, 6);
    var compId = d.ebkId || (engName + "-" + count);
    var today = todayStr();
    var a0 = addDays(today, Math.max(0, +(d.minAhead || 14)));
    var state = { checkin: a0, checkout: addDays(a0, 3), rooms: [{ a: 2, c: 0, ages: [] }], started: false, seen: false, busy: false };

    f.classList.add("ebk");
    f.setAttribute("novalidate", "");
    f.setAttribute("role", "search");
    if (!f.getAttribute("aria-label")) f.setAttribute("aria-label", t.go);
    f.style.setProperty("--_g", advanced ? 1 : (kids ? 2 : 1));
    if (advanced) f.classList.add("ebk-adv");

    var guestsHTML = advanced
      ? '<div class="ebk-f ebk-w"><span id="' + uid + 'gl">' + t.guests + '</span><button type="button" class="ebk-gb" id="' + uid + 'g" aria-haspopup="true" aria-expanded="false" aria-controls="' + uid + 'p" aria-labelledby="' + uid + 'gl ' + uid + 'g"></button></div>'
      : '<label class="ebk-f ' + (kids ? "ebk-l" : "ebk-w") + '" for="' + uid + 'a">' + t.ad + '<select id="' + uid + 'a">' + options(1, maxA, 2) + "</select></label>" +
        (kids ? '<label class="ebk-f" for="' + uid + 'c">' + t.ch + '<select id="' + uid + 'c">' + options(0, maxC, 0) + "</select></label>" : "");

    f.innerHTML =
      '<label class="ebk-f ebk-l" for="' + uid + 'i">' + t.in + '<input id="' + uid + 'i" type="date" required min="' + today + '" value="' + state.checkin + '" aria-describedby="' + uid + 'n"></label>' +
      '<label class="ebk-f" for="' + uid + 'o">' + t.out + '<input id="' + uid + 'o" type="date" required min="' + addDays(today, 1) + '" value="' + state.checkout + '" aria-describedby="' + uid + 'n"></label>' +
      guestsHTML +
      '<button type="submit" class="ebk-go">' + esc(d.label || (engName === "whatsapp" ? t.wa : engName === "email" ? t.ask : t.go)) + "</button>" +
      (advanced ? '<div class="ebk-pn" id="' + uid + 'p" role="group" aria-label="' + esc(t.guests) + '" hidden></div>' : "") +
      (d.perk ? '<p class="ebk-p"></p>' : "") +
      '<p class="ebk-n" id="' + uid + 'n" aria-live="polite"></p>' +
      (d.preview != null ? '<p class="ebk-u"></p>' : "");

    var $ = function (s) { return f.querySelector(s); };
    var ci = $("#" + uid + "i"), co = $("#" + uid + "o"), note = $("#" + uid + "n"), go = $(".ebk-go");
    var panel = advanced ? $("#" + uid + "p") : null, gBtn = advanced ? $("#" + uid + "g") : null;
    if (d.perk) $(".ebk-p").textContent = d.perk;

    /* ----- Occupancy ----- */
    function totals() {
      var r = state.rooms;
      var ag = [];
      if (ages) r.forEach(function (x) { for (var j = 0; j < x.c; j++) ag.push(x.ages[j] == null ? null : x.ages[j]); });
      return { adults: sum(r.map(function (x) { return x.a; })), children: kids ? sum(r.map(function (x) { return x.c; })) : 0, rooms: r.length, ages: ag };
    }
    function occText(tt) { return t.a(tt.adults) + (tt.children ? " · " + t.c(tt.children) : "") + (multi ? " · " + t.r(tt.rooms) : ""); }
    function renderPanel() {
      if (!panel) return;
      var h = "";
      if (multi) h += '<label class="ebk-rm" style="grid-template-columns:1fr;border:0;padding:0;margin-bottom:12px"><span style="font-size:12px;letter-spacing:.12em;text-transform:uppercase;opacity:.7">' + t.rm + '</span><select data-k="rooms">' + options(1, maxR, state.rooms.length) + "</select></label>";
      state.rooms.forEach(function (r, i) {
        h += '<fieldset class="ebk-rm"><legend>' + (multi ? t.room + " " + (i + 1) : t.guests) + "</legend>" +
          '<label>' + t.ad + '<select data-k="a" data-r="' + i + '">' + options(1, maxA, r.a) + "</select></label>" +
          (kids ? '<label>' + t.ch + '<select data-k="c" data-r="' + i + '">' + options(0, maxC, r.c) + "</select></label>" : "");
        if (ages) for (var j = 0; j < r.c; j++) {
          var v = r.ages[j];
          h += '<label>' + t.age + " " + (j + 1) + '<select data-k="age" data-r="' + i + '" data-j="' + j + '"><option value=""' + (v == null ? " selected" : "") + ">—</option>" + options(0, 17, v == null ? -1 : v) + "</select></label>";
        }
        h += "</fieldset>";
      });
      h += '<div class="ebk-pf"><span>' + esc(occText(totals())) + '</span><button type="button" data-k="done">' + t.done + "</button></div>";
      panel.innerHTML = h;
    }
    function openPanel(open) {
      if (!panel) return;
      panel.hidden = !open; gBtn.setAttribute("aria-expanded", open ? "true" : "false");
      if (open) { renderPanel(); var first = panel.querySelector("select"); if (first) first.focus(); }
    }
    if (panel) {
      gBtn.addEventListener("click", function () { openPanel(panel.hidden); });
      panel.addEventListener("change", function (e) {
        var el = e.target, k = el.getAttribute("data-k"), i = +el.getAttribute("data-r");
        if (k === "rooms") {
          var n = +el.value;
          while (state.rooms.length < n) state.rooms.push({ a: 1, c: 0, ages: [] });
          state.rooms.length = n;
        } else if (k === "a") state.rooms[i].a = +el.value;
        else if (k === "c") { state.rooms[i].c = +el.value; state.rooms[i].ages.length = Math.min(state.rooms[i].ages.length, +el.value); }
        else if (k === "age") state.rooms[i].ages[+el.getAttribute("data-j")] = el.value === "" ? undefined : +el.value;
        var focusSel = '[data-k="' + k + '"]' + (k === "rooms" ? "" : '[data-r="' + i + '"]') + (k === "age" ? '[data-j="' + el.getAttribute("data-j") + '"]' : "");
        renderPanel(); var back = panel.querySelector(focusSel); if (back) back.focus();
        upd();
      });
      panel.addEventListener("click", function (e) { if (e.target.getAttribute("data-k") === "done") { openPanel(false); gBtn.focus(); } });
      panel.addEventListener("keydown", function (e) { if (e.key === "Escape") { e.preventDefault(); openPanel(false); gBtn.focus(); } });
      document.addEventListener("click", function (e) { if (!panel.hidden && !f.contains(e.target)) openPanel(false); });
      f.addEventListener("focusout", function (e) { if (!panel.hidden && e.relatedTarget && !f.contains(e.relatedTarget)) openPanel(false); });
    }

    /* ----- Validation ----- */
    function check() {
      var tt = totals(), n = diffDays(state.checkin, state.checkout), err = "", field = null;
      if (!validDate(state.checkin) || state.checkin < today) { err = "past"; field = ci; }
      else if (!validDate(state.checkout) || n <= 0) { err = "order"; field = co; }
      else if (n > maxN) { err = "long"; field = co; }
      else if (ages && tt.ages.some(function (x) { return x == null; })) { err = "age"; field = gBtn; }
      return { ok: !err, err: err, field: field, nights: n, totals: tt };
    }
    function message(err) { return err === "past" ? t.e_past : err === "order" ? t.e_order : err === "long" ? t.e_long(maxN) : err === "age" ? t.e_age : err === "cfg" ? t.e_cfg : ""; }

    /* ----- URL ----- */
    function params(s) {
      var tt = s.totals, loc = t.loc;
      var o = {
        id: (d.id || "").trim(), hotelId: (d.hotelId || "").trim(), chainId: (d.chainId || "").trim(), base: d.base || "",
        lang: lang, locale: loc, currency: (d.currency || "").toUpperCase().replace(/[^A-Z]/g, "").slice(0, 3),
        room: d.room || "", promo: d.promo || "", src: d.src || "", template: d.template || "",
        checkin: state.checkin, checkout: state.checkout, nights: s.nights,
        adults: tt.adults, children: tt.children, rooms: state.rooms.map(function (r) { return { a: r.a, c: kids ? r.c : 0 }; }), ages: tt.ages
      };
      o.vars = { checkin: fmt(o.checkin, d.dateFormat), checkout: fmt(o.checkout, d.dateFormat), nights: o.nights, adults: o.adults, children: o.children, rooms: tt.rooms,
        childages: tt.ages.join(","), lang: lang, locale: loc, currency: o.currency, room: o.room, promo: o.promo, id: o.id };
      if (enquiry) {
        var occ = t.a(tt.adults) + (tt.children ? ", " + t.c(tt.children) + (tt.ages.length ? t.ages(tt.ages.join(", ")) : "") : "") + (tt.rooms > 1 ? ", " + t.r(tt.rooms) : "");
        o.subject = t.subj(d.hotel || "");
        o.message = t.msg(d.hotel || "", longDate(o.checkin, loc), longDate(o.checkout, loc), t.n(o.nights), occ);
      }
      return o;
    }
    function build(s) {
      var url = eng.build(params(s)) || "";
      var dec = window.EnforaBooking && window.EnforaBooking.decorate;
      if (url && typeof dec === "function" && !enquiry) { try { var u2 = dec(url); if (safeHttps(u2)) url = u2; } catch (e) {} }
      return url;
    }

    /* ----- UI state ----- */
    function mark(s) {
      [ci, co, gBtn].forEach(function (el) { if (el) el.removeAttribute("aria-invalid"); });
      if (!s.ok && s.field) s.field.setAttribute("aria-invalid", "true");
    }
    function upd(showErrors) {
      var s = check();
      if (gBtn) gBtn.textContent = occText(s.totals);
      var showErr = !s.ok && (showErrors || s.err === "order" || s.err === "past" || s.err === "long");
      note.classList.toggle("ebk-e", showErr);
      note.textContent = s.ok ? t.n(s.nights) : (showErr ? message(s.err) : "");
      if (showErr) mark(s); else mark({ ok: true });
      if (d.preview != null) $(".ebk-u").textContent = s.ok ? (build(s) || "—") : "";
      return s;
    }

    function start() { if (!state.started) { state.started = true; push(f, "booking_bar_start"); } }
    ci.addEventListener("change", function () {
      state.checkin = ci.value;
      if (validDate(ci.value)) {
        co.min = addDays(ci.value, 1);
        if (!(diffDays(state.checkin, state.checkout) > 0)) { state.checkout = addDays(ci.value, 1); co.value = state.checkout; }
      }
      upd();
    });
    co.addEventListener("change", function () { state.checkout = co.value; upd(); });
    if (!advanced) {
      var sa = $("#" + uid + "a"), sc = kids ? $("#" + uid + "c") : null;
      sa.addEventListener("change", function () { state.rooms[0].a = +sa.value; upd(); });
      if (sc) sc.addEventListener("change", function () { state.rooms[0].c = +sc.value; upd(); });
    }
    f.addEventListener("focusin", start);
    f.addEventListener("input", start);

    f.addEventListener("submit", function (e) {
      e.preventDefault();
      if (state.busy) return;
      start();
      var s = upd(true);
      if (!s.ok) {
        push(f, "booking_error", { error_type: "validation_" + s.err });
        if (s.err === "age") openPanel(true); else if (s.field) s.field.focus();
        return;
      }
      var url = build(s);
      if (!url) {
        note.classList.add("ebk-e"); note.textContent = t.e_cfg;
        push(f, "booking_error", { error_type: "configuration" });
        return;
      }
      if (enquiry) push(f, engName === "whatsapp" ? "whatsapp_inquiry" : "email_inquiry");
      else push(f, "booking_search");
      if (d.preview != null) return;
      state.busy = true; go.disabled = true;
      setTimeout(function () { state.busy = false; go.disabled = false; }, 2500);
      if (!enquiry) push(f, "booking_redirect", { destination_host: (function () { try { return new URL(url).host; } catch (x) { return ""; } })() });
      if (engName === "email") { location.href = url; return; }
      if (d.target === "_blank" || engName === "whatsapp") { var w = window.open(url, "_blank", "noopener"); if (!w) location.href = url; }
      else location.href = url;
    });

    /* ----- Analytics base (no personal data) ----- */
    var api = {
      form: f, engine: engName, id: compId,
      base: function () {
        var s = check(), tt = s.totals;
        return Object.assign({
          booking_engine: engName, component_id: compId, component_location: d.placement || "",
          nights: s.nights > 0 ? s.nights : undefined, lead_time_days: validDate(state.checkin) ? diffDays(today, state.checkin) : undefined,
          adults: tt.adults, children: tt.children, rooms: tt.rooms, language: lang, currency: (d.currency || "").toUpperCase() || undefined,
          page_path: location.pathname
        }, campaign());
      },
      set: function (o) {
        if (o.checkin) { state.checkin = o.checkin; ci.value = o.checkin; }
        if (o.checkout) { state.checkout = o.checkout; co.value = o.checkout; }
        if (o.rooms) state.rooms = o.rooms.map(function (r) { return { a: r.a || 1, c: kids ? (r.c || 0) : 0, ages: (r.ages || []).slice() }; }).slice(0, advanced ? maxR : 1);
        if (!advanced) { $("#" + uid + "a").value = state.rooms[0].a; if (kids) $("#" + uid + "c").value = state.rooms[0].c; }
        renderPanel(); return upd(true);
      },
      url: function () { var s = check(); return s.ok ? build(s) : ""; },
      check: check
    };
    f.__ebk = api;

    /* booking_bar_view: once, when at least half of the bar is really visible */
    if ("IntersectionObserver" in window) {
      var io = new IntersectionObserver(function (es) {
        es.forEach(function (en) { if (en.isIntersecting && !state.seen) { state.seen = true; push(f, "booking_bar_view"); io.disconnect(); } });
      }, { threshold: 0.5 });
      io.observe(f);
    }

    /* Sticky mobile button */
    if (d.sticky === "mobile" && d.preview == null) {
      var sb = document.createElement("button");
      sb.type = "button"; sb.className = "ebk-sticky"; sb.hidden = true; sb.textContent = d.label || t.go;
      var sp = document.createElement("div"); sp.className = "ebk-spacer"; sp.setAttribute("aria-hidden", "true"); sp.hidden = true;
      ["--ebk-accent", "--ebk-accent-fg", "--ebk-radius", "--ebk-font", "--ebk-sticky-offset"].forEach(function (v) { var x = getComputedStyle(f).getPropertyValue(v); if (x) sb.style.setProperty(v, x.trim()); });
      document.body.appendChild(sp); document.body.appendChild(sb);
      sb.addEventListener("click", function () { f.scrollIntoView({ behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth", block: "center" }); setTimeout(function () { ci.focus({ preventScroll: true }); }, 400); });
      if ("IntersectionObserver" in window) {
        new IntersectionObserver(function (es) { es.forEach(function (en) { var off = !en.isIntersecting && en.boundingClientRect.top < 0; sb.hidden = !off; sp.hidden = !off; }); }).observe(f);
      }
    }

    upd();
    return api;
  }

  function boot() {
    if (!document.getElementById("ebk-css")) {
      var st = document.createElement("style"); st.id = "ebk-css"; st.textContent = CSS; document.head.appendChild(st);
    }
    [].forEach.call(document.querySelectorAll("form.ebk"), init);
  }

  var prev = window.EnforaBooking || {};
  var exp = window.EnforaBooking = { version: "2.0.0", init: init, boot: boot, engines: ENGINES, languages: Object.keys(T), decorate: prev.decorate,
    _test: { fmt: fmt, addDays: addDays, diffDays: diffDays, validDate: validDate, safeHttps: safeHttps } };
  Object.defineProperty(exp, "decorate", { get: function () { return prev.decorate; }, set: function (fn) { prev.decorate = fn; }, enumerable: true });
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", boot); else boot();
})();
