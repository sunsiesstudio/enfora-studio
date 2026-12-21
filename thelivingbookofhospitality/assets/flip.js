/* The Living Book of Hospitality · book view
   Paginates a chapter into pages and turns them with a CSS 3D page flip.
   Only transforms are animated, so it stays smooth on phones. Without JS, or in "scroll view",
   the chapter is a normal scrolling page. */
(function () {
  "use strict";
  var main = document.querySelector("main.chapter");
  if (!main || !("transform" in document.documentElement.style)) return;

  var KEY = "lb-view";
  var reduce = matchMedia("(prefers-reduced-motion: reduce)");
  function pref() { try { return localStorage.getItem(KEY) || "book"; } catch (e) { return "book"; } }
  function setPref(v) { try { localStorage.setItem(KEY, v); } catch (e) {} }

  var opening = main.querySelector(".opening");
  var revnote = main.querySelector(".revnote");
  var reading = main.querySelector(".reading");
  var pager = main.querySelector(".pager");
  var prevHref = (pager.querySelector(".pg-p") || {}).href || null;
  var nextA = pager.querySelector(".pg-n");
  var nextHref = nextA ? nextA.href : null;
  var chapterLbl = (opening.querySelector(".op-t .lbl") || {}).textContent || "";
  var chapterTitle = (opening.querySelector("h1") || {}).textContent || "";
  var bookTitle = (document.querySelector(".bar-t") || {}).textContent || "";
  var tone = opening.classList.contains("op-dark") ? "dark" : "light";

  // ── view switch (always available) ──
  var sw = document.createElement("div");
  sw.className = "viewsw";
  sw.innerHTML = '<button type="button" data-v="book">Book</button><button type="button" data-v="scroll">Scroll</button>';
  main.insertBefore(sw, main.firstChild);
  sw.addEventListener("click", function (ev) {
    var v = ev.target.getAttribute && ev.target.getAttribute("data-v");
    if (!v) return;
    setPref(v);
    v === "book" ? enter() : leave();
  });
  function markSwitch(v) {
    sw.querySelectorAll("button").forEach(function (b) { b.setAttribute("aria-pressed", String(b.getAttribute("data-v") === v)); });
  }

  // ── units: the pieces a chapter is cut into ──
  var units = null;
  function collect() {
    units = [];
    var op = document.createElement("div");
    op.className = "u-op";
    op.appendChild(opening.querySelector(".op-t").cloneNode(true));
    var hero = document.createElement("div");
    hero.className = "u-hero";
    hero.appendChild(opening.querySelector(".op-i").cloneNode(true));
    var st = opening.querySelector(".op-stamp");
    if (st) hero.appendChild(st.cloneNode(true));
    units.push({ el: op, kind: "op" }, { el: hero, kind: "hero" });
    units.push({ el: revnote.cloneNode(true), kind: "flow" });
    var showing = document.body.classList.contains("show-changes");
    Array.prototype.forEach.call(reading.children, function (b) {
      // outside "what changed", a changed block reads like any other
      if (!showing && b.classList.contains("chg")) {
        if (b.classList.contains("chg-removed")) return;
        b = b.querySelector(":scope > .blk") || b;
      }
      // long text blocks are cut by paragraph so they can run across pages
      if (b.classList.contains("text")) {
        var ps = b.querySelectorAll(".prose > p");
        var side = b.querySelector(".side");
        ps.forEach(function (p, i) {
          var u = document.createElement("div");
          u.className = "blk text" + (i === 0 && b.classList.contains("dropcap") ? " dropcap" : "") + (i ? " u-cont" : "");
          var m = document.createElement("div");
          m.className = "main prose";
          m.appendChild(p.cloneNode(true));
          u.appendChild(m);
          units.push({ el: u, kind: "flow" });
          if (i === 0 && side) {
            var sn = document.createElement("div");
            sn.className = "blk text u-side";
            sn.appendChild(side.cloneNode(true));
            units.push({ el: sn, kind: "flow" });
          }
        });
      } else {
        units.push({ el: b.cloneNode(true), kind: "flow" });
      }
    });
    var end = document.createElement("div");
    end.className = "u-end";
    end.innerHTML = '<p class="lbl">End of ' + esc(chapterLbl.trim().toLowerCase()) + "</p>" +
      (nextA ? '<a class="end-next" href="' + nextA.getAttribute("href") + '">' + nextA.innerHTML + "</a>" : "") +
      '<p class="end-hint">Turn the page to continue.</p>';
    units.push({ el: end, kind: "end" });
    units.forEach(function (u, i) { u.el.setAttribute("data-u", i); });
  }
  function esc(s) { return s.replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }

  // ── book DOM ──
  var book, stage, slotL, slotR, live, counter, btnP, btnN, pages = [], spread = true, cur = 0, busy = false;
  function build() {
    book = document.createElement("section");
    book.className = "book";
    book.setAttribute("aria-roledescription", "book");
    book.setAttribute("aria-label", chapterTitle + ", pages");
    book.innerHTML =
      '<div class="bk-stage"><div class="bk-slot bk-l"></div><div class="bk-slot bk-r"></div></div>' +
      '<div class="bk-ctl"><button type="button" class="bk-p" aria-label="Previous page">←</button>' +
      '<span class="bk-c" aria-hidden="true"></span>' +
      '<button type="button" class="bk-n" aria-label="Next page">→</button></div>' +
      '<p class="vh" role="status" aria-live="polite"></p>';
    stage = book.querySelector(".bk-stage");
    slotL = book.querySelector(".bk-l");
    slotR = book.querySelector(".bk-r");
    counter = book.querySelector(".bk-c");
    live = book.querySelector("[role=status]");
    btnP = book.querySelector(".bk-p");
    btnN = book.querySelector(".bk-n");
    btnP.addEventListener("click", function () { turn(-1); });
    btnN.addEventListener("click", function () { turn(1); });
    stage.addEventListener("click", function (ev) {
      if (ev.target.closest("a, button, summary, details, input, select, table, .tbl")) return;
      var r = stage.getBoundingClientRect();
      turn(ev.clientX > r.left + r.width / 2 ? 1 : -1);
    });
    var x0 = null, y0 = 0;
    stage.addEventListener("touchstart", function (ev) { x0 = ev.touches[0].clientX; y0 = ev.touches[0].clientY; }, { passive: true });
    stage.addEventListener("touchend", function (ev) {
      if (x0 === null) return;
      var dx = ev.changedTouches[0].clientX - x0, dy = ev.changedTouches[0].clientY - y0;
      x0 = null;
      if (Math.abs(dx) > 40 && Math.abs(dx) > Math.abs(dy) * 1.3) turn(dx < 0 ? 1 : -1);
    }, { passive: true });
    main.insertBefore(book, revnote);
  }

  function onKey(ev) {
    if (!document.body.classList.contains("bookmode")) return;
    if (ev.target.closest && ev.target.closest("input, textarea, select")) return;
    var k = ev.key;
    if (k === "ArrowRight" || k === "PageDown") { ev.preventDefault(); turn(1); }
    else if (k === "ArrowLeft" || k === "PageUp") { ev.preventDefault(); turn(-1); }
    else if (k === "Home") { ev.preventDefault(); go(0); }
    else if (k === "End") { ev.preventDefault(); go(pages.length - 1); }
  }

  // ── pagination ──
  function size() {
    var vw = document.documentElement.clientWidth;
    spread = vw >= 900;
    var top = book.getBoundingClientRect().top + window.scrollY;
    // desktop: the whole spread fits under the header; phone: the page fills the screen
    var avail = spread ? Math.max(520, window.innerHeight - top - 78) : window.innerHeight - 84;
    var ph, pw;
    if (spread) {
      ph = Math.min(avail - 16, 900);
      pw = Math.min(Math.round(ph * 0.72), Math.floor((vw - 48) / 2));
      ph = Math.min(ph, Math.round(pw / 0.62));
    } else {
      pw = vw - 24;
      ph = Math.min(avail - 8, Math.round(pw * 1.75));
    }
    book.style.setProperty("--pw", pw + "px");
    book.style.setProperty("--ph", ph + "px");
    book.classList.toggle("bk-spread", spread);
    book.classList.toggle("bk-single", !spread);
  }

  function newPage(kind) {
    var p = document.createElement("div");
    p.className = "pg pg-" + kind + (kind === "op" ? " pg-" + tone : "");
    p.innerHTML = '<div class="pg-in"></div><div class="pg-f"><span class="pg-h"></span><span class="pg-no"></span></div>';
    if (kind === "op" || kind === "hero") p.style.setProperty("--c", main.style.getPropertyValue("--c"));
    return p;
  }

  function paginate() {
    size();
    pages = [];
    // measure inside a hidden page of the real size
    var meas = document.createElement("div");
    meas.className = "bk-measure " + (spread ? "bk-spread" : "bk-single");
    book.appendChild(meas);
    var page = null, inner = null;
    function open(kind) { page = newPage(kind); inner = page.querySelector(".pg-in"); meas.appendChild(page); pages.push(page); }
    units.forEach(function (u) {
      var el = u.el.cloneNode(true);
      if (u.kind === "op" || u.kind === "hero") { open(u.kind); inner.appendChild(el); return; }
      if (u.kind === "end" && spread && pages.length % 2 === 0) { /* end lands on a left page: fine */ }
      if (!page || page.classList.contains("pg-op") || page.classList.contains("pg-hero")) open("text");
      inner.appendChild(el);
      if (inner.scrollHeight > inner.clientHeight + 1 && inner.children.length > 1) {
        inner.removeChild(el);
        open("text");
        inner.appendChild(el);
      }
      if (inner.scrollHeight > inner.clientHeight + 1) page.classList.add("pg-tall");
    });
    if (spread && pages.length % 2) open("text");
    pages.forEach(function (p, i) {
      p.querySelector(".pg-h").textContent = i % 2 === 0 ? bookTitle : chapterLbl.trim() + " · " + chapterTitle;
      p.querySelector(".pg-no").textContent = (i > 1 && !p.classList.contains("pg-hero")) ? String(i + 1) : "";
      p.classList.add(i % 2 === 0 ? "pg-even" : "pg-odd");
      p.querySelectorAll("img").forEach(function (im) { im.loading = "eager"; });
    });
    book.removeChild(meas);
    pages.forEach(function (p) { if (p.parentNode) p.parentNode.removeChild(p); });
  }

  function unitAt(i) { var u = pages[i] && pages[i].querySelector("[data-u]"); return u ? +u.getAttribute("data-u") : 0; }
  function pageOfUnit(n) {
    for (var i = 0; i < pages.length; i++) {
      var els = pages[i].querySelectorAll("[data-u]");
      for (var j = 0; j < els.length; j++) if (+els[j].getAttribute("data-u") >= n) return i;
    }
    return 0;
  }
  function norm(i) { i = Math.max(0, Math.min(pages.length - 1, i)); return spread ? i - (i % 2) : i; }

  function place(slot, p) { slot.textContent = ""; if (p) slot.appendChild(p); }
  function render() {
    if (spread) { place(slotL, pages[cur]); place(slotR, pages[cur + 1]); }
    else { place(slotL, pages[cur]); place(slotR, null); }
    var last = spread ? cur + 2 >= pages.length : cur + 1 >= pages.length;
    btnP.setAttribute("aria-label", cur === 0 ? "Back to the contents" : "Previous page");
    btnN.setAttribute("aria-label", last ? (nextHref ? "Next chapter" : "Back to the contents") : "Next page");
    var a = cur + 1, b = spread ? Math.min(cur + 2, pages.length) : a;
    counter.textContent = (a === b ? a : a + "–" + b) + " / " + pages.length;
    live.textContent = "Page " + (a === b ? a : a + " and " + b) + " of " + pages.length;
    try { history.replaceState(null, "", location.pathname + location.search + (cur ? "#p" + (cur + 1) : "")); } catch (e) {}
  }

  function go(i) { if (busy) return; cur = norm(i); render(); }

  // ── the page turn ──
  function face(p, back) {
    var f = document.createElement("div");
    f.className = "lf-face" + (back ? " lf-back" : " lf-front");
    if (p) f.appendChild(p.cloneNode(true)); else f.classList.add("lf-blank");
    var sh = document.createElement("div"); sh.className = "lf-shade"; f.appendChild(sh);
    return f;
  }

  function turn(dir) {
    if (busy) return;
    var step = spread ? 2 : 1;
    var to = cur + dir * step;
    if (to < 0) { location.href = prevHref ? prevHref.replace(/#.*$/, "") + "#end" : "../"; return; }
    if (to >= pages.length) { location.href = nextHref || "../#contents"; return; }
    if (reduce.matches) { cur = to; render(); return; }
    busy = true;
    var leaf = document.createElement("div");
    var under = document.createElement("div");
    under.className = "lf-under";
    leaf.className = "bk-leaf " + (dir > 0 ? "lf-fwd" : "lf-bwd") + (spread ? "" : " lf-one");
    if (spread) {
      if (dir > 0) {
        leaf.appendChild(face(pages[cur + 1], false));
        leaf.appendChild(face(pages[cur + 2], true));
        place(slotR, pages[cur + 3] || null);
      } else {
        leaf.appendChild(face(pages[cur], false));
        leaf.appendChild(face(pages[cur - 1], true));
        place(slotL, pages[cur - 2]);
      }
    } else {
      if (dir > 0) {
        leaf.appendChild(face(pages[cur], false));
        leaf.appendChild(face(null, true));
        place(slotL, pages[cur + 1]);
      } else {
        leaf.appendChild(face(pages[cur - 1], false));
        leaf.appendChild(face(null, true));
        leaf.classList.add("lf-in");
      }
    }
    stage.appendChild(leaf);
    stage.appendChild(under);
    stage.classList.add("turning", dir > 0 ? "t-fwd" : "t-bwd");
    // next frame: start the turn
    requestAnimationFrame(function () { requestAnimationFrame(function () { leaf.classList.add("go"); under.classList.add("go"); }); });
    var done = false;
    function finish() {
      if (done) return; done = true;
      cur = to;
      stage.classList.remove("turning", "t-fwd", "t-bwd");
      render();
      leaf.remove(); under.remove();
      busy = false;
    }
    leaf.addEventListener("transitionend", function (ev) { if (ev.target === leaf) finish(); });
    setTimeout(finish, 1100);
  }

  // ── enter / leave ──
  var resizeT, anchor = 0;
  function layout(keepUnit) {
    paginate();
    cur = norm(keepUnit != null ? pageOfUnit(keepUnit) : cur);
    render();
  }
  function enter() {
    markSwitch("book");
    if (document.body.classList.contains("bookmode")) return;
    if (!units) collect();
    if (!book) build();
    document.body.classList.add("bookmode");
    var start = 0, m = /^#p(\d+)$/.exec(location.hash);
    if (m) start = +m[1] - 1;
    paginate();
    cur = norm(location.hash === "#end" ? pages.length - 1 : start);
    render();
    if (!spread) window.scrollTo(0, book.getBoundingClientRect().top + window.scrollY - 6);
  }
  function leave() {
    markSwitch("scroll");
    document.body.classList.remove("bookmode");
    try { history.replaceState(null, "", location.pathname + location.search); } catch (e) {}
  }

  window.addEventListener("resize", function () {
    if (!document.body.classList.contains("bookmode")) return;
    anchor = unitAt(cur);
    clearTimeout(resizeT);
    resizeT = setTimeout(function () { layout(anchor); }, 180);
  });
  document.addEventListener("keydown", onKey);
  document.addEventListener("lb:changes", function (ev) {
    if (!document.body.classList.contains("bookmode")) return;
    var first = 0;
    collect();
    if (ev.detail) units.some(function (u, i) { if (u.el.classList.contains("chg")) { first = i; return true; } });
    layout(ev.detail ? first : 2);
  });

  var ready = document.fonts && document.fonts.ready ? document.fonts.ready : Promise.resolve();
  if (pref() === "book") ready.then(enter); else markSwitch("scroll");
})();
