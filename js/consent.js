/* Enfora consent + Google Tag Manager loader.
 * Nothing that uses cookies loads until the visitor accepts. GTM (and the tags inside it:
 * Google Analytics, Microsoft Clarity) only loads after "Accept".
 * Choice is kept for 6 months in localStorage under "enfora-consent".
 * Reopen the banner from any link with data-consent-open, or window.EnforaConsent.open().
 */
(function () {
  var GTM_ID = "GTM-K49VFR63";
  var KEY = "enfora-consent", DAYS = 182;
  var T = {
    en: { t: "We'd like to measure how the site is used", p: "With your permission we use Google Analytics and Microsoft Clarity (via Google Tag Manager) to see which pages work and where visitors get stuck. Nothing loads until you accept.", y: "Accept", n: "Reject", m: "Privacy", h: "privacy.html" },
    es: { t: "Nos gustaría medir cómo se usa la web", p: "Con tu permiso usamos Google Analytics y Microsoft Clarity (a través de Google Tag Manager) para ver qué páginas funcionan y dónde se atascan las visitas. No se carga nada hasta que aceptes.", y: "Aceptar", n: "Rechazar", m: "Privacidad", h: "privacy.html" },
    ca: { t: "Ens agradaria mesurar com es fa servir el web", p: "Amb el teu permís fem servir Google Analytics i Microsoft Clarity (a través de Google Tag Manager) per veure quines pàgines funcionen i on s'encallen les visites. No es carrega res fins que acceptis.", y: "Acceptar", n: "Rebutjar", m: "Privacitat", h: "privacy.html" }
  };
  var cs = document.currentScript;
  var lang = (document.documentElement.lang || "en").slice(0, 2);
  if (cs && cs.dataset.langKey) { try { lang = (localStorage.getItem(cs.dataset.langKey) || lang).slice(0, 2); } catch (e) {} }
  if (!T[lang]) lang = "en";
  var privacy = cs && cs.dataset.privacy ? cs.dataset.privacy
    : cs && cs.dataset.base != null ? cs.dataset.base + (lang === "en" ? "" : lang + "/") + "privacy.html" : T[lang].h;

  window.dataLayer = window.dataLayer || [];
  function gtag() { window.dataLayer.push(arguments); }
  gtag("consent", "default", { ad_storage: "denied", ad_user_data: "denied", ad_personalization: "denied", analytics_storage: "denied", wait_for_update: 500 });

  function read() {
    try {
      var v = JSON.parse(localStorage.getItem(KEY) || "null");
      if (v && v.t && (Date.now() - v.t) < DAYS * 864e5) return v.c;
    } catch (e) {}
    return null;
  }
  function write(c) { try { localStorage.setItem(KEY, JSON.stringify({ c: c, t: Date.now() })); } catch (e) {} }

  var loaded = false;
  function loadGTM() {
    if (loaded || !GTM_ID) return; loaded = true;
    gtag("consent", "update", { analytics_storage: "granted" });
    window.dataLayer.push({ "gtm.start": new Date().getTime(), event: "gtm.js" });
    var s = document.createElement("script"); s.async = true;
    s.src = "https://www.googletagmanager.com/gtm.js?id=" + GTM_ID;
    document.head.appendChild(s);
  }

  var css = "#ec{position:fixed;z-index:9999;left:16px;right:16px;bottom:16px;max-width:460px;margin-left:auto;background:#F5E9DA;color:#2A221D;border:1px solid rgba(42,34,29,.16);border-radius:16px;padding:20px 20px 18px;box-shadow:0 18px 50px -20px rgba(42,34,29,.45);font:400 13px/1.55 'DM Mono',ui-monospace,monospace}" +
    "#ec h2{font:400 22px/1.15 'Instrument Serif',Georgia,serif;color:#681E30;margin:0 0 8px}#ec p{margin:0 0 16px}#ec a{color:#681E30}" +
    "#ec .b{display:flex;gap:10px;flex-wrap:wrap}#ec button{flex:1 1 140px;min-height:44px;border-radius:999px;font:500 11px/1 'DM Mono',ui-monospace,monospace;letter-spacing:.14em;text-transform:uppercase;cursor:pointer;border:1px solid #681E30}" +
    "#ec .y{background:#681E30;color:#F5E9DA}#ec .n{background:transparent;color:#681E30}#ec button:focus-visible{outline:2px solid #681E30;outline-offset:2px}";

  function open() {
    if (document.getElementById("ec")) return;
    var t = T[lang];
    if (!document.getElementById("ec-css")) { var st = document.createElement("style"); st.id = "ec-css"; st.textContent = css; document.head.appendChild(st); }
    var d = document.createElement("div"); d.id = "ec"; d.setAttribute("role", "dialog"); d.setAttribute("aria-live", "polite"); d.setAttribute("aria-labelledby", "ec-t");
    d.innerHTML = '<h2 id="ec-t">' + t.t + "</h2><p>" + t.p + ' <a href="' + privacy + '">' + t.m + '</a></p><div class="b"><button type="button" class="n">' + t.n + '</button><button type="button" class="y">' + t.y + "</button></div>";
    d.querySelector(".y").onclick = function () { write("granted"); d.remove(); loadGTM(); };
    d.querySelector(".n").onclick = function () {
      var was = read() === "granted"; write("denied"); d.remove();
      if (was) { gtag("consent", "update", { analytics_storage: "denied" }); location.reload(); }
    };
    document.body.appendChild(d);
  }

  window.EnforaConsent = { open: open, state: read };
  document.addEventListener("click", function (e) {
    var a = e.target.closest && e.target.closest("[data-consent-open]");
    if (a) { e.preventDefault(); var x = document.getElementById("ec"); if (x) x.remove(); open(); }
  });

  var c = read();
  if (c === "granted") loadGTM();
  else if (c !== "denied") {
    if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", open); else open();
  }
})();
