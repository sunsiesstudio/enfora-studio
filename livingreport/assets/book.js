/* The Living Report of Hospitality · small enhancements. Every page works without this file. */
(function () {
  "use strict";
  var BASE = "/livingbook/";
  var data = {};
  try { data = JSON.parse(document.body.getAttribute("data-book") || "{}"); } catch (e) {}
  var DAY = 864e5;

  function utcDay(iso) { var p = iso.split("-"); return Date.UTC(+p[0], +p[1] - 1, +p[2]); }
  function todayUTC() {
    // the report lives in Europe; count days on the reader's own calendar
    var n = new Date();
    return Date.UTC(n.getFullYear(), n.getMonth(), n.getDate());
  }
  function isoToday() { return new Date(todayUTC()).toISOString().slice(0, 10); }

  // Alive for: always computed, never typed by hand
  document.querySelectorAll("[data-born]").forEach(function (el) {
    var until = el.getAttribute("data-until");
    // the day of birth counts as day one
    var days = Math.round(((until ? utcDay(until) : todayUTC()) - utcDay(el.getAttribute("data-born"))) / DAY) + 1;
    el.textContent = days + (days === 1 ? " day" : " days");
  });

  // Revised today / yesterday / n days ago (only for the current edition)
  document.querySelectorAll("[data-rel]").forEach(function (el) {
    if (el.getAttribute("data-today")) return;
    var d = Math.round((todayUTC() - utcDay(el.getAttribute("data-rel"))) / DAY);
    if (d < 0 || d > 30) return;
    el.textContent = d === 0 ? "Revised today" : d === 1 ? "Revised yesterday" : "Revised " + d + " days ago";
  });

  // …/#changes, linked from the chapter's history, marks what changed in the text; the line at the top hides it again
  var line = document.querySelector(".revline");
  function marks(on) {
    document.body.classList.toggle("show-changes", on);
    if (line) {
      line.classList.toggle("on", on);
      line.querySelector(".rl-go").textContent = on ? "Hide changes" : "What changed";
    }
  }
  function fromHash() {
    if (location.hash !== "#changes") return;
    marks(true);
    var first = document.querySelector(".chg");
    if (first) first.scrollIntoView({ block: "start" });
  }
  if (line) line.addEventListener("click", function (ev) {
    if (!line.classList.contains("on")) return;
    ev.preventDefault();
    marks(false);
    history.replaceState(null, "", location.pathname + location.search);
  });
  addEventListener("hashchange", fromHash);
  addEventListener("load", fromHash);

  // Read as it was: open the report on any date
  var form = document.querySelector("[data-timemachine]");
  if (form) {
    var input = form.querySelector("input");
    var msg = form.querySelector(".tm-msg");
    input.max = isoToday();
    form.addEventListener("submit", function (ev) {
      ev.preventDefault();
      var d = input.value, ed = (data.editions || []).slice().sort();
      if (!d) return;
      if (d < data.born) { msg.textContent = "The report was not yet born on that date. It was first published on " + data.born + "."; input.focus(); return; }
      var pick = null;
      ed.forEach(function (x) { if (x <= d) pick = x; });
      var latest = ed[ed.length - 1];
      var target = !pick || pick === latest ? BASE : BASE + "as-of/" + pick + "/";
      if (data.chapter) target += data.chapter + "/";
      location.href = target;
    });
  }
})();
