/*!
 * Enfora booking bar · v1
 * A small, dependency-free booking search that sends guests to the hotel's own booking engine
 * with dates and guests already filled in (a "deep link"). Bookings stay in the hotel's engine.
 *
 * Usage:
 *   <form class="ebk" data-engine="mews" data-id="YOUR-CONFIGURATION-ID" data-lang="es"></form>
 *   <script src="js/booking-bar.js" defer></script>
 *
 * Engines with a documented deep-link format:
 *   mews       https://app.mews.com/distributor/{id}?mewsStart=…&mewsEnd=…&mewsAdultCount=…&mewsChildCount=…
 *              (docs.mews.com › Booking Engine Guide › Deeplinks)
 *   cloudbeds  https://hotels.cloudbeds.com/reservation/{id}/?checkin=…&checkout=…&adults=…&kids=…
 *              (Cloudbeds Help Center › redirect guests to a room type / rate plan)
 * Any other engine (Mirai, Amenitiz, SiteMinder, SynXis, Roiback, D-EDGE…):
 *   data-engine="template" data-template="https://…?arrival={checkin}&departure={checkout}&adults={adults}&children={children}"
 *   data-date-format="YYYY-MM-DD" | "DD/MM/YYYY" | "DD-MM-YYYY" | "MM/DD/YYYY"
 *   Ask the engine provider for its deep-link parameters and paste them with these placeholders:
 *   {checkin} {checkout} {adults} {children} {nights} {lang} {currency} {room} {promo} {id}
 *
 * Enquiry modes (no booking engine needed; good for villas and small houses):
 *   data-engine="whatsapp" data-id="+34600000000"   opens WhatsApp with a ready message
 *   data-engine="email"    data-id="hola@hotel.com" opens an email with a ready message
 *   data-hotel="Sol de Mar" is used in the greeting and subject.
 * Direct-booking perk: data-perk="Booking here: breakfast included" shows a line under the bar.
 * Optional attributes: data-label="…" (button text) data-currency="EUR" data-room="…" data-promo="…" data-max-adults="6"
 *   data-max-children="4" data-children="false" data-target="_self" data-preview (shows the URL instead of leaving)
 * Theming: CSS variables --ebk-bg, --ebk-fg, --ebk-accent, --ebk-accent-fg, --ebk-line, --ebk-radius (button), --ebk-box-radius (box), --ebk-font
 * Measurement: pushes {event:'booking_search', …} to window.dataLayer and fires a 'ebk:search' DOM event.
 */
(function () {
  "use strict";

  var T = {
    en: { in: "Arrival", out: "Departure", ad: "Adults", ch: "Children", go: "Check availability", err: "Choose a departure after your arrival.", nights: function (n) { return n + (n === 1 ? " night" : " nights"); },
      wa: "Ask on WhatsApp", ask: "Ask for availability", subj: function (h) { return "Availability" + (h ? " · " + h : ""); },
      msg: function (h, i, o, n, a, c) { return "Hello" + (h ? " " + h : "") + ", do you have availability from " + i + " to " + o + " (" + n + (n === 1 ? " night" : " nights") + ") for " + a + (a == 1 ? " adult" : " adults") + (c > 0 ? " and " + c + (c == 1 ? " child" : " children") : "") + "? Thank you." } },
    es: { in: "Llegada", out: "Salida", ad: "Adultos", ch: "Niños", go: "Ver disponibilidad", err: "Elige una salida posterior a la llegada.", nights: function (n) { return n + (n === 1 ? " noche" : " noches"); },
      wa: "Consultar por WhatsApp", ask: "Pedir disponibilidad", subj: function (h) { return "Disponibilidad" + (h ? " · " + h : ""); },
      msg: function (h, i, o, n, a, c) { return "Hola" + (h ? " " + h : "") + ", ¿tenéis disponibilidad del " + i + " al " + o + " (" + n + (n === 1 ? " noche" : " noches") + ") para " + a + (a == 1 ? " adulto" : " adultos") + (c > 0 ? " y " + c + (c == 1 ? " niño" : " niños") : "") + "? Gracias." } },
    ca: { in: "Arribada", out: "Sortida", ad: "Adults", ch: "Nens", go: "Veure disponibilitat", err: "Tria una sortida posterior a l'arribada.", nights: function (n) { return n + (n === 1 ? " nit" : " nits"); },
      wa: "Consultar per WhatsApp", ask: "Demanar disponibilitat", subj: function (h) { return "Disponibilitat" + (h ? " · " + h : ""); },
      msg: function (h, i, o, n, a, c) { return "Hola" + (h ? " " + h : "") + ", teniu disponibilitat del " + i + " al " + o + " (" + n + (n === 1 ? " nit" : " nits") + ") per a " + a + (a == 1 ? " adult" : " adults") + (c > 0 ? " i " + c + (c == 1 ? " nen" : " nens") : "") + "? Gràcies." } }
  };
  var LOCALE = { en: "en-GB", es: "es-ES", ca: "ca-ES" };

  var ENGINES = {
    mews: function (o) {
      var q = { mewsStart: o.checkin, mewsEnd: o.checkout, mewsAdultCount: o.adults, mewsChildCount: o.children, language: LOCALE[o.lang] || "en-GB" };
      if (o.currency) q.currency = o.currency;
      if (o.room) { q.mewsRoom = o.room; q.mewsRoute = "rates"; }
      return "https://app.mews.com/distributor/" + encodeURIComponent(o.id) + "?" + qs(q);
    },
    cloudbeds: function (o) {
      var q = { checkin: o.checkin, checkout: o.checkout, adults: o.adults, kids: o.children };
      if (o.currency) q.currency = o.currency.toLowerCase();
      return "https://hotels.cloudbeds.com/reservation/" + encodeURIComponent(o.id) + "/?" + qs(q) + (o.room ? "#room_type=" + encodeURIComponent(o.room) : "");
    },
    whatsapp: function (o) {
      return "https://wa.me/" + String(o.id).replace(/\D/g, "") + "?text=" + encodeURIComponent(o.message);
    },
    email: function (o) {
      return "mailto:" + o.id + "?subject=" + encodeURIComponent(o.subject) + "&body=" + encodeURIComponent(o.message);
    },
    template: function (o) {
      return (o.template || "").replace(/\{(\w+)\}/g, function (_, k) { return o[k] != null ? encodeURIComponent(o[k]).replace(/%2F/g, "/") : ""; });
    }
  };

  function qs(o) {
    return Object.keys(o).filter(function (k) { return o[k] !== "" && o[k] != null; })
      .map(function (k) { return encodeURIComponent(k) + "=" + encodeURIComponent(o[k]); }).join("&");
  }
  function iso(d) { return d.getFullYear() + "-" + pad(d.getMonth() + 1) + "-" + pad(d.getDate()); }
  function pad(n) { return (n < 10 ? "0" : "") + n; }
  function parse(s) { var p = s.split("-"); return new Date(+p[0], +p[1] - 1, +p[2]); }
  function fmt(s, f) {
    if (!f || f === "YYYY-MM-DD") return s;
    var p = s.split("-");
    return f.replace("YYYY", p[0]).replace("MM", p[1]).replace("DD", p[2]);
  }
  function opts(from, to, sel) {
    var h = "";
    for (var i = from; i <= to; i++) h += '<option value="' + i + '"' + (i === sel ? " selected" : "") + ">" + i + "</option>";
    return h;
  }

  var CSS = ".ebk{--_bg:var(--ebk-bg,#fff);--_fg:var(--ebk-fg,#2a221d);--_ac:var(--ebk-accent,#8a2a2e);--_acf:var(--ebk-accent-fg,#fff);--_ln:var(--ebk-line,rgba(42,34,29,.18));--_r:var(--ebk-radius,999px);" +
    "display:grid;grid-template-columns:repeat(2,minmax(0,1fr)) repeat(2,minmax(0,.7fr)) auto;gap:0;align-items:stretch;background:var(--_bg);color:var(--_fg);border:1px solid var(--_ln);border-radius:var(--ebk-box-radius,16px);font-family:var(--ebk-font,inherit);overflow:hidden}" +
    ".ebk label{display:flex;flex-direction:column;justify-content:center;gap:2px;padding:12px 18px;border-right:1px solid var(--_ln);min-width:0;font-size:11px;letter-spacing:.12em;text-transform:uppercase;opacity:1}" +
    ".ebk input,.ebk select{appearance:none;-webkit-appearance:none;border:0;background:none;color:inherit;font:inherit;font-size:16px;letter-spacing:0;text-transform:none;padding:4px 0;min-height:32px;width:100%;min-width:0}" +
    ".ebk input:focus-visible,.ebk select:focus-visible,.ebk button:focus-visible{outline:2px solid var(--_ac);outline-offset:2px}" +
    ".ebk button{margin:8px;border:0;border-radius:var(--_r);background:var(--_ac);color:var(--_acf);font:inherit;font-size:12px;letter-spacing:.14em;text-transform:uppercase;padding:0 24px;min-height:48px;cursor:pointer;white-space:nowrap}" +
    ".ebk .ebk-n{grid-column:1/-1;padding:0 18px 10px;font-size:13px;opacity:.7;min-height:1em}.ebk .ebk-e{color:var(--_ac);opacity:1}" +
    ".ebk .ebk-p{grid-column:1/-1;margin:0;padding:12px 18px 0;font-size:14px;display:flex;gap:8px;align-items:baseline}.ebk .ebk-p::before{content:'✓';color:var(--_ac);font-weight:600}" +
    ".ebk .ebk-u{grid-column:1/-1;padding:0 18px 12px;font:12px/1.5 ui-monospace,monospace;word-break:break-all;opacity:.8}" +
    "@media(max-width:720px){.ebk{grid-template-columns:1fr 1fr;border-radius:16px}.ebk label{border-right:0;border-bottom:1px solid var(--_ln)}.ebk label:nth-of-type(odd){border-right:1px solid var(--_ln)}.ebk button{grid-column:1/-1}}" +
    ".ebk.no-ch{grid-template-columns:repeat(2,minmax(0,1fr)) minmax(0,.7fr) auto}" +
    "@media(max-width:720px){.ebk.no-ch{grid-template-columns:1fr 1fr}.ebk.no-ch label:nth-of-type(3){grid-column:1/-1;border-right:0}}";

  function init(f) {
    if (f.dataset.ready) return;
    f.dataset.ready = "1";
    var d = f.dataset, lang = (d.lang || document.documentElement.lang || "en").slice(0, 2);
    var t = T[lang] || T.en, kids = d.children !== "false";
    var today = new Date(); today.setHours(0, 0, 0, 0);
    var a = new Date(today); a.setDate(a.getDate() + 14);
    var b = new Date(a); b.setDate(b.getDate() + 3);
    var uid = "ebk" + Math.random().toString(36).slice(2, 7);
    if (!kids) f.classList.add("no-ch");
    f.setAttribute("novalidate", "");
    f.innerHTML =
      '<label for="' + uid + 'i">' + t.in + '<input id="' + uid + 'i" type="date" required min="' + iso(today) + '" value="' + iso(a) + '"></label>' +
      '<label for="' + uid + 'o">' + t.out + '<input id="' + uid + 'o" type="date" required min="' + iso(today) + '" value="' + iso(b) + '"></label>' +
      '<label for="' + uid + 'a">' + t.ad + '<select id="' + uid + 'a">' + opts(1, +(d.maxAdults || 6), 2) + "</select></label>" +
      (kids ? '<label for="' + uid + 'c">' + t.ch + '<select id="' + uid + 'c">' + opts(0, +(d.maxChildren || 4), 0) + "</select></label>" : "") +
      '<button type="submit">' + (d.label || (d.engine === "whatsapp" ? t.wa : d.engine === "email" ? t.ask : t.go)) + '</button>' +
      (d.perk ? '<p class="ebk-p"></p>' : "") + '<p class="ebk-n" aria-live="polite"></p>' + (d.preview != null ? '<p class="ebk-u"></p>' : "");
    var $ = function (s) { return f.querySelector(s); };
    var ci = $("#" + uid + "i"), co = $("#" + uid + "o"), note = $(".ebk-n");
    function state() {
      var n = Math.round((parse(co.value) - parse(ci.value)) / 864e5);
      return { n: n, ok: ci.value && co.value && n > 0 };
    }
    function upd() {
      var s = state();
      note.classList.toggle("ebk-e", !s.ok);
      note.textContent = s.ok ? t.nights(s.n) : t.err;
      if (d.preview != null) $(".ebk-u").textContent = s.ok ? build() : "";
    }
    function build() {
      var s = state(), o = {
        id: d.id || "", lang: lang, currency: d.currency || "", room: d.room || "", promo: d.promo || "",
        checkin: fmt(ci.value, d.dateFormat), checkout: fmt(co.value, d.dateFormat),
        adults: $("#" + uid + "a").value, children: kids ? $("#" + uid + "c").value : 0, nights: s.n, template: d.template
      };
      var long = function (v) { return parse(v).toLocaleDateString(LOCALE[lang] || "en-GB", { day: "numeric", month: "long" }); };
      o.subject = t.subj(d.hotel || "");
      o.message = t.msg(d.hotel || "", long(ci.value), long(co.value), s.n, +o.adults, +o.children);
      var e = ENGINES[d.engine] || ENGINES.template;
      return e(o);
    }
    ci.addEventListener("change", function () {
      co.min = ci.value;
      if (!state().ok) { var x = parse(ci.value); x.setDate(x.getDate() + 1); co.value = iso(x); }
      upd();
    });
    co.addEventListener("change", upd);
    f.addEventListener("change", upd);
    f.addEventListener("submit", function (e) {
      e.preventDefault();
      var s = state();
      if (!s.ok) { upd(); co.focus(); return; }
      var url = build();
      var detail = { engine: d.engine || "template", checkin: ci.value, checkout: co.value, nights: s.n, adults: +$("#" + uid + "a").value, children: kids ? +$("#" + uid + "c").value : 0, url: url };
      (window.dataLayer = window.dataLayer || []).push(Object.assign({ event: "booking_search" }, detail));
      f.dispatchEvent(new CustomEvent("ebk:search", { bubbles: true, detail: detail }));
      if (d.preview != null) { upd(); return; }
      if (d.engine === "email") { location.href = url; return; }
      if (d.target === "_blank" || d.engine === "whatsapp") window.open(url, "_blank", "noopener"); else location.href = url;
    });
    if (d.perk) $(".ebk-p").textContent = d.perk;
    upd();
  }

  function boot() {
    if (!document.getElementById("ebk-css")) {
      var st = document.createElement("style"); st.id = "ebk-css"; st.textContent = CSS; document.head.appendChild(st);
    }
    [].forEach.call(document.querySelectorAll("form.ebk"), init);
  }
  window.EnforaBooking = { init: init, engines: ENGINES, boot: boot };
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", boot); else boot();
})();
