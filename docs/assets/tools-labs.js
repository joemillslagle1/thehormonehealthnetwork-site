/* Lab-range lookup: search + filter + collapsible cards. No network, no storage. Without JS every card is a native <details>. */
(function () {
  "use strict";
  var list = document.getElementById("lab-list");
  if (!list) return;
  var items = Array.prototype.slice.call(list.querySelectorAll(".lab-item"));
  var q = document.getElementById("lab-q"), count = document.getElementById("lab-count"), empty = document.getElementById("lab-empty");
  var cat = "all", sex = "all", total = items.length, tmr;

  function norm(s) { return s.toLowerCase().replace(/[^a-z0-9+() ]+/g, " ").replace(/\s+/g, " ").trim(); }
  var haystack = items.map(function (li) { return norm(li.dataset.name + " " + li.dataset.text); });

  function apply() {
    var terms = norm(q.value).split(" ").filter(Boolean), shown = 0;
    items.forEach(function (li, i) {
      var ok = (cat === "all" || li.dataset.cat === cat) && (sex === "all" || li.dataset.sex === "both" || li.dataset.sex === sex);
      if (ok && terms.length) ok = terms.every(function (t) { return haystack[i].indexOf(t) !== -1; });
      li.hidden = !ok; if (ok) shown++;
    });
    count.textContent = shown === total ? total + " markers" : shown + " of " + total + " markers";
    empty.hidden = shown !== 0;
    // when the search narrows to one card, open it for the reader
    if (terms.length) { var vis = items.filter(function (li) { return !li.hidden; }); if (vis.length === 1) vis[0].querySelector("details").open = true; }
  }
  q.addEventListener("input", function () { clearTimeout(tmr); tmr = setTimeout(apply, 80); });
  document.querySelector(".chip-row").addEventListener("click", function (e) {
    var b = e.target.closest(".chip"); if (!b) return; cat = b.dataset.cat;
    this.querySelectorAll(".chip").forEach(function (x) { var on = x === b; x.classList.toggle("is-on", on); x.setAttribute("aria-pressed", on); });
    apply();
  });
  document.querySelector(".seg").addEventListener("click", function (e) {
    var b = e.target.closest(".seg-b"); if (!b) return; sex = b.dataset.sex;
    this.querySelectorAll(".seg-b").forEach(function (x) { var on = x === b; x.classList.toggle("is-on", on); x.setAttribute("aria-pressed", on); });
    apply();
  });
  // accordion feel: opening one card closes the others (mobile-friendly), unless a search is active
  list.addEventListener("toggle", function (e) {
    var d = e.target; if (!d.open || q.value.trim()) return;
    list.querySelectorAll("details[open]").forEach(function (o) { if (o !== d) o.open = false; });
  }, true);
  // deep link: /tools/lab-ranges/#m-ldl
  function deep() {
    var m = location.hash.match(/^#m-([a-z0-9-]+)/); if (!m) return;
    var d = document.getElementById("m-" + m[1]); if (!d) return;
    var li = d.closest(".lab-item"); li.hidden = false; d.open = true; setTimeout(function () { d.scrollIntoView({ block: "start" }); }, 50);
  }
  deep(); window.addEventListener("hashchange", deep);
  var pre = new URLSearchParams(location.search).get("q"); if (pre) { q.value = pre; apply(); }
})();
