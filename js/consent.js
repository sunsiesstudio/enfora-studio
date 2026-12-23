/* Enfora consent + Google Tag Manager loader.
 * Nothing that uses cookies loads until the visitor accepts. GTM (and the tags inside it:
 * Google Analytics, Microsoft Clarity) only loads after "Accept".
 * Choice is kept for 6 months in localStorage under "enfora-consent".
 * Reopen the banner from any link with data-consent-open, or window.EnforaConsent.open().
 */
/* On refresh, every page starts again from the top. Going back still returns to where you were. */
(function () {
  try {
    var n = performance.getEntriesByType("navigation")[0];
    if (!n || n.type !== "reload") return;
    var h = history, root = document.documentElement, done = false, top = function () { if (done) return; var b = root.style.scrollBehavior; root.style.scrollBehavior = "auto"; window.scrollTo(0, 0); root.style.scrollBehavior = b; };
    h.scrollRestoration = "manual";
    if (location.hash) h.replaceState(h.state, "", location.pathname + location.search);
    top();
    ["wheel", "touchstart", "keydown"].forEach(function (e) { window.addEventListener(e, function () { done = true; }, { passive: true, once: true }); });
    window.addEventListener("load", function () { top(); setTimeout(top, 60); });
    window.addEventListener("pagehide", function () { h.scrollRestoration = "auto"; });
  } catch (e) {}
})();

(function () {
  var GTM_ID = "GTM-K49VFR63";
  var KEY = "enfora-consent", DAYS = 182;
  var T = {
    en: { t: "Cookies", p: "We use analytics cookies to understand how the site is used.", y: "Accept", n: "Reject", m: "Learn more", h: "privacy.html" },
    es: { t: "Cookies", p: "Usamos cookies de analítica para entender cómo se usa la web.", y: "Aceptar", n: "Rechazar", m: "Más información", h: "privacy.html" },
    ca: { t: "Galetes", p: "Fem servir galetes d'analítica per entendre com es fa servir el web.", y: "Acceptar", n: "Rebutjar", m: "Més informació", h: "privacy.html" }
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
    // Microsoft Clarity, only after consent
    var CL = "zt1o4vw0qd";
    window.clarity = window.clarity || function () { (window.clarity.q = window.clarity.q || []).push(arguments); };
    var c = document.createElement("script"); c.async = true;
    c.src = "https://www.clarity.ms/tag/" + CL;
    document.head.appendChild(c);
    window.clarity("consent");
  }

  var css = "#ec{position:fixed;z-index:9999;left:16px;right:16px;bottom:16px;max-width:400px;margin-left:auto;background:#F5E9DA;color:#2A221D;border:1px solid rgba(42,34,29,.16);border-radius:16px;padding:16px 16px 14px;box-shadow:0 18px 50px -20px rgba(42,34,29,.45);font:400 13px/1.55 'DM Mono',ui-monospace,monospace}" +
    "#ec h2{font:400 22px/1.15 'Instrument Serif',Georgia,serif;color:#681E30;margin:0 0 8px}#ec p{margin:0 0 12px}#ec a{color:#681E30}" +
    "#ec .ec-b{display:flex;gap:10px;flex-wrap:wrap}#ec button{flex:1 1 120px;min-height:44px;border-radius:999px;font:500 11px/1 'DM Mono',ui-monospace,monospace;letter-spacing:.14em;text-transform:uppercase;cursor:pointer;border:1px solid #681E30}" +
    "#ec .ec-y{background:#681E30;color:#F5E9DA}#ec .ec-n{background:transparent;color:#681E30}#ec button:focus-visible{outline:2px solid #681E30;outline-offset:2px}" +
    "@media(min-width:861px){#ec{max-width:calc(100vw - 48px);width:max-content;left:50%;right:auto;transform:translateX(-50%);display:flex;align-items:center;gap:24px;padding:10px 10px 10px 24px;border-radius:999px}#ec p{margin:0;flex:1 1 auto;max-width:none}#ec .ec-b{flex:0 0 auto}#ec .ec-b{flex-wrap:nowrap}#ec button{flex:0 0 auto;min-height:40px;padding:0 22px}}";

  function open() {
    if (document.getElementById("ec")) return;
    var t = T[lang];
    if (!document.getElementById("ec-css")) { var st = document.createElement("style"); st.id = "ec-css"; st.textContent = css; document.head.appendChild(st); }
    var d = document.createElement("div"); d.id = "ec"; d.setAttribute("role", "dialog"); d.setAttribute("aria-live", "polite"); 
    d.setAttribute("aria-label", t.t);
    d.innerHTML = "<p>" + t.p + ' <a href="' + privacy + '#cookies">' + t.m + '</a></p><div class="ec-b"><button type="button" class="ec-n">' + t.n + '</button><button type="button" class="ec-y">' + t.y + "</button></div>";
    d.querySelector(".ec-y").onclick = function () { write("granted"); d.remove(); loadGTM(); };
    d.querySelector(".ec-n").onclick = function () {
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
