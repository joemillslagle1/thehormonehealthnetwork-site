/* The Hormone Health Network — tiny vanilla JS: menus, search, group filter. */
(function () {
  "use strict";
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };

  // Mobile drawer
  var menuBtn = $(".menu-btn"), drawer = $("#drawer");
  if (menuBtn && drawer) {
    menuBtn.addEventListener("click", function () {
      var open = menuBtn.getAttribute("aria-expanded") === "true";
      menuBtn.setAttribute("aria-expanded", String(!open));
      menuBtn.setAttribute("aria-label", open ? "Open menu" : "Close menu");
      drawer.hidden = open;
      menuBtn.innerHTML = open ? menuBtn.dataset.open : menuBtn.dataset.close;
    });
  }
  // Desktop topics mega menu
  var topicsBtn = $(".has-menu > button"), mega = $("#topics-menu");
  if (topicsBtn && mega) {
    var setMega = function (open) { topicsBtn.setAttribute("aria-expanded", String(open)); mega.hidden = !open; };
    topicsBtn.addEventListener("click", function (e) { e.stopPropagation(); setMega(mega.hidden); });
    document.addEventListener("click", function (e) { if (!mega.hidden && !mega.contains(e.target)) setMega(false); });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape") { setMega(false); } });
  }
  // Copy link
  $$("[data-copy]").forEach(function (b) {
    b.addEventListener("click", function () {
      if (navigator.clipboard) navigator.clipboard.writeText(location.href).then(function () { b.textContent = "Link copied"; });
    });
  });

  function norm(s) { return (s || "").toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/[^a-z0-9+\- ]/g, " "); }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
  function hi(text, terms) {
    var out = esc(text);
    terms.forEach(function (t) {
      if (t.length < 2) return;
      out = out.replace(new RegExp("(" + t.replace(/[.*+?^${}()|[\]\\]/g, "\\$&") + ")", "ig"), "<mark>$1</mark>");
    });
    return out;
  }

  // Search page
  var sForm = $("#search-form"), sOut = $("#search-results"), sStatus = $("#search-status");
  if (sForm && sOut) {
    var input = $("input", sForm), index = null;
    var params = new URLSearchParams(location.search);
    input.value = params.get("q") || "";
    var run = function () {
      var q = norm(input.value).trim();
      var terms = q.split(/\s+/).filter(Boolean);
      if (!terms.length) { sOut.innerHTML = ""; sStatus.textContent = "Type a topic, drug or question, like \u201ctadalafil\u201d, \u201chot flashes\u201d or \u201cthyroid labs\u201d."; return; }
      var res = [];
      index.forEach(function (a) {
        var score = 0, ok = true;
        terms.forEach(function (t) {
          var s = 0;
          if (a._t.indexOf(t) > -1) s += 8;
          if (a._c.indexOf(t) > -1) s += 4;
          if (a._d.indexOf(t) > -1) s += 3;
          if (a._k.indexOf(t) > -1) s += 1;
          if (!s) ok = false;
          score += s;
        });
        if (ok) res.push([score, a]);
      });
      res.sort(function (x, y) { return y[0] - x[0] || (y[1].p > x[1].p ? 1 : -1); });
      sStatus.textContent = res.length ? res.length + (res.length === 1 ? " article" : " articles") + " found" : "No matches yet. Try a broader word, or browse the topics below.";
      sOut.innerHTML = res.slice(0, 40).map(function (r) {
        var a = r[1];
        return '<li><a href="' + a.u + '"><span class="tag" style="--t-color:' + a.col + '">' + esc(a.c) + '</span><span class="r-title">' + hi(a.t, terms) + '</span><span class="r-dek">' + hi(a.d, terms) + "</span></a></li>";
      }).join("");
    };
    fetch("/search-index.json").then(function (r) { return r.json(); }).then(function (data) {
      index = data.map(function (a) { a._t = norm(a.t); a._c = norm(a.c); a._d = norm(a.d); a._k = norm(a.k); return a; });
      run();
    });
    input.addEventListener("input", function () {
      if (!index) return;
      var u = new URL(location.href); u.searchParams.set("q", input.value); history.replaceState(null, "", u);
      run();
    });
    sForm.addEventListener("submit", function (e) { e.preventDefault(); if (index) run(); });
    input.focus();
  }

  // Groups filter
  var gInput = $("#group-filter");
  if (gInput) {
    var chips = $$(".state-chips button"), blocks = $$(".state-block"), current = "all";
    var none = $(".no-results"), count = $("#group-count");
    var apply = function () {
      var q = norm(gInput.value).trim(), shown = 0;
      blocks.forEach(function (b) {
        var any = false;
        var stateOk = current === "all" || b.dataset.state === current;
        $$(".city", b).forEach(function (c) {
          var ok = stateOk && (!q || c.dataset.search.indexOf(q) > -1);
          c.hidden = !ok; if (ok) { any = true; shown++; }
        });
        b.hidden = !any;
      });
      none.style.display = shown ? "none" : "block";
      if (count) count.textContent = shown + (shown === 1 ? " city" : " cities");
    };
    gInput.addEventListener("input", apply);
    chips.forEach(function (c) {
      c.addEventListener("click", function () {
        current = c.dataset.state;
        chips.forEach(function (x) { x.setAttribute("aria-pressed", String(x === c)); });
        apply();
      });
    });
    apply();
  }
})();
