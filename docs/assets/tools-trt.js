/* "Which TRT option fits me?": tap-through guide. No network, no storage, no tracking. Progressive enhancement:
   without JS the whole page (all options, labs, questions, sources) is already readable. */
(function () {
  "use strict";
  var dataEl = document.getElementById("trt-data");
  var app = document.getElementById("trt-app");
  if (!dataEl || !app) return;
  var D = JSON.parse(dataEl.textContent);
  var results = document.getElementById("results");
  var views = { start: app.querySelector('[data-view="start"]'), flow: app.querySelector('[data-view="flow"]'), flags: app.querySelector('[data-view="flags"]') };
  var top = results.querySelector(".results-top");
  var N = D.questions.length, step = 0, answers = {}, flagSel = {};

  function show(name) {
    Object.keys(views).forEach(function (k) { views[k].hidden = k !== name; });
  }
  function el(tag, cls, html) { var e = document.createElement(tag); if (cls) e.className = cls; if (html != null) e.innerHTML = html; return e; }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }

  function renderQ() {
    var q = D.questions[step], f = views.flow;
    f.querySelector(".step-label").textContent = "Question " + (step + 1) + " of " + N;
    f.querySelector(".q-text").textContent = q.q;
    f.querySelector(".q-why").textContent = q.why;
    var bar = f.querySelector(".progress");
    bar.setAttribute("aria-valuenow", step);
    bar.firstElementChild.style.width = Math.round(step / N * 100) + "%";
    var box = f.querySelector(".answers");
    box.innerHTML = "";
    box.className = "answers" + (q.a.length === 2 ? " two" : "");
    q.a.forEach(function (a) {
      var b = el("button", "ans"); b.type = "button"; b.textContent = a.l; b.dataset.v = a.v;
      b.setAttribute("aria-pressed", answers[q.id] === a.v ? "true" : "false");
      b.addEventListener("click", function () {
        answers[q.id] = a.v;
        Array.prototype.forEach.call(box.children, function (x) { x.setAttribute("aria-pressed", x === b ? "true" : "false"); });
        setTimeout(next, 180);
      });
      box.appendChild(b);
    });
    f.querySelector('[data-act="back"]').textContent = step === 0 ? "← Back to start" : "← Back";
    f.querySelector(".q-text").focus({ preventScroll: true });
    window.scrollTo({ top: Math.max(0, app.getBoundingClientRect().top + window.scrollY - 80), behavior: "smooth" });
  }
  function next() {
    if (step < N - 1) { step++; renderQ(); } else { show("flags"); views.flags.querySelector(".q-text").focus({ preventScroll: true }); scrollApp(); }
  }
  function scrollApp() { window.scrollTo({ top: Math.max(0, app.getBoundingClientRect().top + window.scrollY - 80), behavior: "smooth" }); }
  function back() {
    if (!views.flags.hidden) { show("flow"); step = N - 1; renderQ(); return; }
    if (step === 0) { show("start"); return; }
    step--; renderQ();
  }

  function answerLabel(qid, v) {
    var q = D.questions.filter(function (x) { return x.id === qid; })[0];
    var a = q && q.a.filter(function (x) { return x.v === v; })[0];
    return a ? a.l : v;
  }

  function finish() {
    // flags
    flagSel = {};
    views.flags.querySelectorAll("input:checked").forEach(function (i) { flagSel[i.value] = true; });
    // chips of what was tapped
    var chips = document.getElementById("tap-chips"); chips.innerHTML = "";
    D.questions.forEach(function (q) { if (answers[q.id]) chips.appendChild(el("span", "", "<b>" + esc(q.short) + ":</b> " + esc(answerLabel(q.id, answers[q.id])))); });
    Object.keys(flagSel).forEach(function (k) { chips.appendChild(el("span", "", esc(D.flags[k].label))); });
    // callouts
    var co = document.getElementById("callouts"); co.innerHTML = "";
    Object.keys(D.callouts).forEach(function (key) {
      var p = key.split(":");
      if (answers[p[0]] === p[1]) co.appendChild(el("div", "callout", "<h3>" + esc(D.callouts[key].h) + "</h3><p>" + D.callouts[key].t + "</p>"));
    });
    Object.keys(flagSel).forEach(function (k) {
      co.appendChild(el("div", "callout flag-note", "<h3>You flagged: " + esc(D.flags[k].label) + "</h3><p>" + D.flags[k].note + "</p>"));
    });
    // per-option chips
    document.querySelectorAll(".opt").forEach(function (card) {
      var box = card.querySelector(".opt-fit"); box.innerHTML = "";
      var rules = D.fit[card.dataset.opt] || {};
      D.questions.forEach(function (q) {
        var r = rules[q.id] && rules[q.id][answers[q.id]];
        if (r) box.appendChild(el("div", "fit " + (r.k === "match" ? "fit-match" : "fit-note"),
          "<b>" + (r.k === "match" ? "Lines up with what you tapped" : "Heads-up") + "</b>" + r.t));
      });
    });
    show("flags"); views.flags.hidden = true;
    app.hidden = true;
    results.classList.add("is-on");
    top.hidden = false;
    top.scrollIntoView({ behavior: "smooth", block: "start" });
    var h = top.querySelector("h2"); h.setAttribute("tabindex", "-1"); h.focus({ preventScroll: true });
  }
  function restart() {
    answers = {}; flagSel = {}; step = 0;
    views.flags.querySelectorAll("input").forEach(function (i) { i.checked = false; });
    document.querySelectorAll(".opt-fit").forEach(function (b) { b.innerHTML = ""; });
    top.hidden = true; results.classList.remove("is-on");
    app.hidden = false; show("start");
    window.scrollTo({ top: 0, behavior: "smooth" });
  }
  function copyQ() {
    var t = "Questions for my doctor about testosterone options:\n\n" + D.questionsForDoctor.map(function (q, i) { return (i + 1) + ". " + q; }).join("\n");
    var note = document.querySelector(".copy-note");
    function ok() { note.textContent = "Copied. Paste it into a note or message."; setTimeout(function () { note.textContent = ""; }, 3500); }
    if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(t).then(ok, fallback); else fallback();
    function fallback() {
      var ta = document.createElement("textarea"); ta.value = t; ta.style.position = "fixed"; ta.style.opacity = "0"; document.body.appendChild(ta);
      ta.select(); try { document.execCommand("copy"); ok(); } catch (e) { note.textContent = "Couldn't copy. Select the list and copy it manually."; } document.body.removeChild(ta);
    }
  }

  document.addEventListener("click", function (e) {
    var b = e.target.closest("[data-act]"); if (!b) return;
    var a = b.dataset.act;
    if (a === "start") { show("flow"); step = 0; renderQ(); }
    else if (a === "back") back();
    else if (a === "finish") finish();
    else if (a === "restart") restart();
    else if (a === "copyq") copyQ();
    else if (a === "skip") { e.preventDefault(); results.classList.add("is-on"); var t = document.getElementById("all-options"); t.scrollIntoView({ behavior: "smooth" }); }
  });
  // deep links to a source/option should reveal the content
  if (location.hash && /^#(ref-|opt-|sources|doctor-qs|all-options)/.test(location.hash)) results.classList.add("is-on");
  window.addEventListener("hashchange", function () { if (/^#(ref-|opt-|sources|doctor-qs|all-options)/.test(location.hash)) results.classList.add("is-on"); });
})();
