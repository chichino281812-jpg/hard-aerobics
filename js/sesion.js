/* Hard Aerobics: piezas compartidas de Biblioteca y Mi plan. Fichas de ejercicio, bloques de una
   rutina, temporizador a pantalla completa con pitidos y música, y reproductor de meditaciones. */
(function () {
  "use strict";
  var B = window.HA_BIB || { disc: [], ex: [], rut: [], eq: {} };
  var EX = {}, RUT = {}, DISC = {};
  B.ex.forEach(function (x) { EX[x.id] = x; });
  B.rut.forEach(function (r) { RUT[r.id] = r; });
  B.disc.forEach(function (d) { DISC[d.id] = d; });
  var ROOT = (function () { try { return new URL("../", document.currentScript.src).href; } catch (e) { return "/"; } })();

  /* music beds and guided meditations, made with ElevenLabs (voice: Cristina Campos) */
  var MUSICA = [
    { id: "calma", n: "Calma", s: "Pads cálidos y piano suave", f: "audio/musica/calma.mp3" },
    { id: "flujo", n: "Flujo", s: "Hang drum y kalimba, pulso lento", f: "audio/musica/flujo.mp3" }
  ];
  var MEDIT = [
    { id: "m5", n: "Enfoque antes de entrenar", min: 2, s: "Llega presente, con intención y energía.", f: "audio/meditacion/m5.mp3" },
    { id: "m1", n: "Respiración para empezar", min: 5, s: "Respiración cuadrada guiada para bajar el ritmo.", f: "audio/meditacion/m1.mp3" },
    { id: "m4", n: "Recuperación después de entrenar", min: 4, s: "Baja las pulsaciones y reconoce el trabajo de hoy.", f: "audio/meditacion/m4.mp3" },
    { id: "m3", n: "Antes de dormir", min: 6, s: "Exhala más largo y deja ir el día.", f: "audio/meditacion/m3.mp3" },
    { id: "m2", n: "Escaneo corporal", min: 8, s: "Suelta la tensión de la cabeza a los pies.", f: "audio/meditacion/m2.mp3" }
  ];

  function el(tag, cls, text) { var n = document.createElement(tag); if (cls) n.className = cls; if (text != null) n.textContent = text; return n; }
  function mmss(s) { s = Math.max(0, Math.round(s)); return Math.floor(s / 60) + ":" + String(s % 60 + 100).slice(1); }
  function img(x, i) { return ROOT + "img/lib/" + x.img + "-" + i + ".jpg"; }
  function lvl(n) { var w = el("span", "lvl"); w.setAttribute("aria-label", "Nivel " + n + " de 3"); for (var i = 1; i <= 3; i++) w.appendChild(el("s", i <= n ? "on" : "")); return w; }
  var NIV = ["", "Básico", "Intermedio", "Avanzado"];
  function eqTxt(x) { return x.eq.map(function (e) { return (B.eq[e] || e).toLowerCase(); }).join(", "); }
  function yt(q) { return "https://www.youtube.com/results?search_query=" + encodeURIComponent(q); }

  function thumb(x) {
    var t = el("span", "th" + (x && x.img ? "" : " noimg"));
    if (x && x.img) t.style.backgroundImage = "url('" + img(x, 1) + "')";
    else t.textContent = x ? (DISC[x.d] ? DISC[x.d].n.split(" ")[0] : "") : "";
    return t;
  }
  function demo(x) {
    if (!x.img) {
      var d = el("div", "demo noimg");
      d.appendChild(document.createTextNode("Sin foto todavía. "));
      var a = el("a", "yt", "Ver video en YouTube"); a.href = yt(x.q || x.n); a.target = "_blank"; a.rel = "noopener";
      d.appendChild(a);
      return d;
    }
    var w = el("div", "demo");
    var a0 = el("img"); a0.src = img(x, 0); a0.alt = x.n + ": posición inicial y final"; a0.loading = "lazy";
    var a1 = el("img", "b"); a1.src = img(x, 1); a1.alt = ""; a1.loading = "lazy";
    w.appendChild(a0); w.appendChild(a1);
    return w;
  }
  function row(x, dose, onClick, sub) {
    var b = el("button", "row"); b.type = "button";
    b.appendChild(thumb(x));
    var tx = el("span", "tx");
    tx.appendChild(el("b", "", x ? x.n : "Ejercicio"));
    var s = el("span");
    if (sub !== false && x) { s.appendChild(lvl(x.nv)); s.appendChild(document.createTextNode(sub || eqTxt(x))); }
    tx.appendChild(s);
    b.appendChild(tx);
    if (dose) b.appendChild(el("span", "dose", dose)); else b.appendChild(el("i", "", "›"));
    b.addEventListener("click", function () { (onClick || openEx)(x && x.id); });
    return b;
  }

  /* ---------- sheet ---------- */
  var openSheet = null;
  function sheet(build) {
    closeSheet();
    var s = el("div", "sheet"), box = el("div");
    s.setAttribute("role", "dialog"); s.setAttribute("aria-modal", "true");
    var x = el("button", "x", "Cerrar"); x.type = "button"; x.addEventListener("click", closeSheet);
    box.appendChild(x);
    build(box);
    s.appendChild(box);
    s.addEventListener("click", function (e) { if (e.target === s) closeSheet(); });
    document.body.appendChild(s);
    document.body.style.overflow = "hidden";
    openSheet = s;
    x.focus();
  }
  function closeSheet() { if (openSheet) { openSheet.remove(); openSheet = null; document.body.style.overflow = ""; } }
  document.addEventListener("keydown", function (e) { if (e.key === "Escape") closeSheet(); });

  function exDetail(box, x) {
    box.appendChild(demo(x));
    var h = el("h2", "h2", x.n);
    box.appendChild(h);
    var m = el("p", "meta");
    var lv = el("span"); lv.appendChild(lvl(x.nv)); lv.appendChild(document.createTextNode(NIV[x.nv])); m.appendChild(lv);
    if (x.sk) m.appendChild(el("span", "", x.sk));
    m.appendChild(el("span", "", eqTxt(x)));
    if (x.b) m.appendChild(el("span", "", "Dosis base: " + x.b));
    if (x.imp === 2) m.appendChild(el("span", "", "Con impacto"));
    box.appendChild(m);
    var ol = el("ol", "cues");
    x.c.forEach(function (c) { ol.appendChild(el("li", "", c)); });
    box.appendChild(ol);
    if (x.mod) { var md = el("p", "mod"); md.appendChild(el("b", "", "Variante fácil: ")); md.appendChild(document.createTextNode(x.mod)); box.appendChild(md); }
    var a = el("a", "yt", "Buscar video en YouTube"); a.href = yt(x.q || x.n); a.target = "_blank"; a.rel = "noopener";
    box.appendChild(a);
  }
  function openEx(id) { var x = EX[id]; if (x) sheet(function (box) { exDetail(box, x); }); }

  /* ---------- routines as blocks ---------- */
  function rutinaBloques(r) {
    var b = { nombre: r.n, formato: r.fmt, items: r.items.map(function (it) { return typeof it[1] === "number" ? { id: it[0], seg: it[1] } : { id: it[0], dosis: it[1] }; }) };
    if (r.rondas) b.rondas = r.rondas;
    if (r.trabajo) b.trabajo = r.trabajo;
    if (r.descanso) b.descanso = r.descanso;
    if (r.notas) b.nota = r.notas;
    if (r.musica) b.musica = true;
    return [b];
  }
  function itemDose(b, it) {
    if (it.dosis) return it.dosis;
    var s = it.seg || b.trabajo;
    return s ? (s >= 60 && s % 60 === 0 ? s / 60 + " min" : s + " s") : "";
  }
  function blockInfo(b) {
    var p = [];
    if (b.rondas) p.push(b.rondas + (b.rondas === 1 ? " ronda" : " rondas"));
    if (b.trabajo) p.push(b.trabajo + " s de trabajo" + (b.descanso ? " / " + b.descanso + " s de descanso" : ""));
    if (b.formato === "flujo") { var t = 0; b.items.forEach(function (it) { t += it.seg || 0; }); if (t) p.push("unos " + Math.round(t / 60) + " min seguidos"); }
    return p.join(" · ");
  }
  function timed(b) { return b.formato === "flujo" || (b.formato === "circuito" && (b.trabajo || b.items.every(function (it) { return it.seg; }))); }
  function renderBlocks(box, bloques, opt) {
    opt = opt || {};
    bloques.forEach(function (b, bi) {
      var w = el("section", "blk");
      var h = el("div", "blk-h");
      h.appendChild(el("b", "", b.nombre || "Bloque " + (bi + 1)));
      h.appendChild(el("span", "", blockInfo(b)));
      w.appendChild(h);
      if (b.nota) w.appendChild(el("p", "note", b.nota));
      var list = el("div", "list");
      b.items.forEach(function (it) {
        var x = EX[it.id];
        if (!x) return;
        list.appendChild(row(x, itemDose(b, it) + (it.nota ? "" : ""), null, it.nota || undefined));
      });
      w.appendChild(list);
      if (timed(b)) {
        var go = el("button", "btn primary", b.formato === "flujo" ? "Empezar con temporizador" + (b.musica ? " y música" : "") : "Empezar el circuito");
        go.type = "button";
        go.addEventListener("click", function () { startTimer(stepsFor(b), { title: b.nombre, musica: b.musica ? (opt.musica === undefined ? "flujo" : opt.musica) : null, onDone: opt.onDone }); });
        var bt = el("div", "btns"); bt.appendChild(go); w.appendChild(bt);
      }
      box.appendChild(w);
    });
  }
  function stepsFor(b) {
    var out = [];
    if (b.formato === "flujo") {
      b.items.forEach(function (it, i) {
        if (i) out.push({ kind: "rest", secs: 5, name: "Cambio", next: it.id });
        out.push({ kind: "work", secs: it.seg || 45, id: it.id });
      });
      return out;
    }
    var R = b.rondas || 1;
    for (var r = 1; r <= R; r++) {
      b.items.forEach(function (it, i) {
        var s = it.seg || b.trabajo || null;
        out.push({ kind: "work", secs: s, id: it.id, dose: s ? null : it.dosis, ronda: r, rondas: R });
        var last = i === b.items.length - 1;
        if (!last && b.descanso) out.push({ kind: "rest", secs: b.descanso, name: "Descanso", next: b.items[i + 1].id });
      });
      if (r < R) out.push({ kind: "rest", secs: b.pausa || 60, name: "Pausa entre rondas", next: b.items[0].id });
    }
    return out;
  }

  /* ---------- tones, wake lock ---------- */
  var AC = null;
  function ac() { if (!AC) { var C = window.AudioContext || window.webkitAudioContext; if (C) try { AC = new C(); } catch (e) {} } if (AC && AC.state !== "running") try { AC.resume(); } catch (e) {} return AC; }
  function tone(f, d, when) {
    var a = ac(); if (!a) return;
    try { var o = a.createOscillator(), g = a.createGain(), t = a.currentTime + (when || 0); o.type = "triangle"; o.frequency.value = f; g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(0.5, t + 0.012); g.gain.setValueAtTime(0.5, t + d - 0.05); g.gain.exponentialRampToValueAtTime(0.0001, t + d); o.connect(g); g.connect(a.destination); o.start(t); o.stop(t + d + 0.02); } catch (e) {}
  }
  var wl = null;
  function wake(on) { try { if (on && navigator.wakeLock && !wl) navigator.wakeLock.request("screen").then(function (l) { wl = l; }, function () {}); if (!on && wl) { wl.release(); wl = null; } } catch (e) {} }

  /* ---------- music ---------- */
  var M = new Audio(); M.loop = true; M.preload = "none"; M.volume = 0.45;
  var musicOn = null;
  function music(id) {
    var m = MUSICA.filter(function (x) { return x.id === id; })[0];
    if (!m) { M.pause(); musicOn = null; return; }
    if (musicOn !== id) { M.src = ROOT + m.f; musicOn = id; }
    var p = M.play(); if (p && p.catch) p.catch(function () {});
  }
  function musicPicker(cur, onPick) {
    var w = el("div", "music");
    w.appendChild(el("span", "", "Música:"));
    var ch = el("div", "chips");
    [{ id: null, n: "Sin música" }].concat(MUSICA).forEach(function (m) {
      var b = el("button", "chip", m.n); b.type = "button";
      b.setAttribute("aria-pressed", String(cur === m.id));
      b.addEventListener("click", function () { onPick(m.id); });
      ch.appendChild(b);
    });
    w.appendChild(ch);
    return w;
  }

  /* ---------- full-screen timer ---------- */
  var T = null;
  function startTimer(steps, opt) {
    opt = opt || {};
    stopTimer(true);
    var box = el("div", "timer"); box.setAttribute("role", "dialog"); box.setAttribute("aria-label", "Temporizador");
    document.body.appendChild(box); document.body.style.overflow = "hidden";
    T = { steps: steps, i: 0, t0: Date.now(), acc: 0, paused: false, box: box, opt: opt, beeped: {}, mus: opt.musica || null, iv: null };
    ac(); wake(true);
    if (T.mus) music(T.mus);
    T.iv = setInterval(tick, 200);
    paint(); tone(880, 0.25);
  }
  function stepElapsed() { return T.acc + (T.paused ? 0 : (Date.now() - T.t0) / 1000); }
  function goStep(i) {
    if (!T) return;
    T.i = i; T.acc = 0; T.t0 = Date.now(); T.beeped = {};
    if (i >= T.steps.length) { finishTimer(); return; }
    var s = T.steps[i];
    tone(s.kind === "work" ? 1175 : 587, s.kind === "work" ? 0.4 : 0.6);
    paint();
  }
  function tick() {
    if (!T || T.paused) return;
    var s = T.steps[T.i]; if (!s) return;
    var e = stepElapsed();
    if (s.secs) {
      var left = s.secs - e, k = Math.ceil(left);
      if (k <= 3 && k >= 1 && !T.beeped[k]) { T.beeped[k] = 1; tone(880, 0.15); }
      if (left <= 0) { goStep(T.i + 1); return; }
    }
    var c = T.box.querySelector(".tm-clock"); if (c) c.textContent = mmss(s.secs ? s.secs - e : e);
    var bar = T.box.querySelector(".tm-bar i"); if (bar && s.secs) bar.style.width = Math.min(100, e / s.secs * 100) + "%";
  }
  function togglePause() {
    if (!T) return;
    if (T.paused) { T.paused = false; T.t0 = Date.now(); if (T.mus) music(T.mus); }
    else { T.acc = stepElapsed(); T.paused = true; M.pause(); }
    paint();
  }
  // tarjeta en la pantalla bloqueada (se ve mientras suena la música)
  function lockCard() {
    if (!window.HA_LOCK || !T) return;
    var s = T.steps[T.i], x = s && s.id ? EX[s.id] : null, nx = s && s.next ? EX[s.next] : null;
    var title = s ? (s.kind === "rest" ? (s.name || "Descanso") + (nx ? " · sigue " + nx.n : "") : (x ? x.n : "Ejercicio") + (s.dose ? " · " + s.dose : "")) : "";
    HA_LOCK.set(title, "Hard Aerobics · " + (T.opt.title || "Rutina"), (T.i + 1) + " de " + T.steps.length, !T.paused);
    HA_LOCK.on({ play: function () { if (T && T.paused) togglePause(); }, pause: function () { if (T && !T.paused) togglePause(); }, next: function () { goStep(T.i + 1); } });
  }
  function paint() {
    var b = T.box, s = T.steps[T.i]; b.textContent = "";
    lockCard();
    var top = el("div", "tm-top");
    var workN = T.steps.filter(function (x) { return x.kind === "work"; }).length, workI = T.steps.slice(0, T.i + 1).filter(function (x) { return x.kind === "work"; }).length;
    top.appendChild(el("span", "", (T.opt.title || "") + " · " + workI + " de " + workN));
    var close = el("button", "btn", "Salir"); close.type = "button"; close.addEventListener("click", function () { stopTimer(); });
    top.appendChild(close);
    b.appendChild(top);
    var x = s.id ? EX[s.id] : null, nx = s.next ? EX[s.next] : null;
    if (s.kind === "rest") {
      b.appendChild(el("p", "tm-name", s.name || "Descanso"));
      if (nx) { b.appendChild(el("p", "tm-next", "Sigue: " + nx.n)); b.appendChild(nx.img ? demo(nx) : cuesBox(nx)); }
    } else {
      b.appendChild(el("p", "tm-name", x ? x.n : ""));
      var sub = [];
      if (s.ronda && s.rondas > 1) sub.push("Ronda " + s.ronda + " de " + s.rondas);
      if (s.dose) sub.push(s.dose);
      if (x && x.sk) sub.push(x.sk);
      if (sub.length) b.appendChild(el("p", "tm-next", sub.join(" · ")));
      if (x && x.img) { b.appendChild(demo(x)); if (x.c && x.c[0]) b.appendChild(el("p", "tm-next", x.c[0])); }
      else if (x) b.appendChild(cuesBox(x));
    }
    b.appendChild(el("div", "tm-clock " + (s.kind === "rest" ? "rest" : "work"), mmss(s.secs || 0)));
    if (s.secs) { var bar = el("div", "tm-bar"); bar.appendChild(el("i")); b.appendChild(bar); }
    else b.appendChild(el("p", "tm-next", "Haz tus repeticiones y toca «Listo»."));
    var after = T.steps[T.i + 1];
    if (after && s.kind === "work") { var ax = after.id ? EX[after.id] : after.next ? EX[after.next] : null; b.appendChild(el("p", "tm-next", "Después: " + (after.kind === "rest" ? (after.name || "descanso") + (after.secs ? " " + after.secs + " s" : "") : ax ? ax.n : ""))); }
    var btns = el("div", "tm-btns");
    if (!s.secs) { var ok = el("button", "btn primary", "Listo"); ok.type = "button"; ok.addEventListener("click", function () { goStep(T.i + 1); }); btns.appendChild(ok); }
    var pz = el("button", "btn", T.paused ? "Seguir" : "Pausa"); pz.type = "button";
    pz.addEventListener("click", togglePause);
    btns.appendChild(pz);
    var sk = el("button", "btn", "Saltar"); sk.type = "button"; sk.addEventListener("click", function () { goStep(T.i + 1); });
    btns.appendChild(sk);
    b.appendChild(btns);
    tick();
  }
  // Sin foto, el temporizador muestra las claves de técnica en grande en vez de una caja vacía.
  function cuesBox(x) {
    var o = el("ol", "tm-cues");
    (x.c || []).slice(0, 3).forEach(function (c) { o.appendChild(el("li", "", c)); });
    return o;
  }
  function finishTimer() {
    var b = T.box, cb = T.opt.onDone; b.textContent = "";
    tone(784, 0.2); tone(988, 0.2, 0.25); tone(1175, 0.5, 0.5);
    b.appendChild(el("p", "tm-name", "¡Listo!"));
    b.appendChild(el("p", "tm-next", "Terminaste " + (T.opt.title || "la rutina") + "."));
    var btns = el("div", "tm-btns");
    var c = el("button", "btn primary", cb ? "Marcar como hecha" : "Cerrar"); c.type = "button";
    c.addEventListener("click", function () { stopTimer(); if (cb) cb(); });
    btns.appendChild(c);
    if (cb) { var c2 = el("button", "btn", "Solo cerrar"); c2.type = "button"; c2.addEventListener("click", function () { stopTimer(); }); btns.appendChild(c2); }
    b.appendChild(btns);
    clearInterval(T.iv);
  }
  function stopTimer(quiet) {
    if (!T) return;
    clearInterval(T.iv); T.box.remove(); T = null;
    document.body.style.overflow = ""; wake(false);
    if (window.HA_LOCK) HA_LOCK.clear();
    if (!quiet) { M.pause(); }
  }

  /* ---------- meditation player ---------- */
  var MA = new Audio(); MA.preload = "none";
  var medOn = null;
  function medPlayer(m) {
    var w = el("div", "player");
    var pp = el("button", "pp", "▶"); pp.type = "button"; pp.setAttribute("aria-label", "Reproducir " + m.n);
    var tx = el("div", "tx"); tx.appendChild(el("b", "", m.n)); tx.appendChild(el("span", "", m.min + " min · " + m.s));
    var bar = el("div", "bar"), bi = el("i"); bar.appendChild(bi); tx.appendChild(bar);
    w.appendChild(pp); w.appendChild(tx);
    function sync() {
      var me = medOn === m.id;
      pp.textContent = me && !MA.paused ? "❚❚" : "▶";
      bi.style.width = me && MA.duration ? (MA.currentTime / MA.duration * 100) + "%" : "0";
    }
    pp.addEventListener("click", function () {
      if (medOn !== m.id) { MA.src = ROOT + m.f; medOn = m.id; }
      if (MA.paused) { var p = MA.play(); if (p && p.catch) p.catch(function () {}); wake(true); } else MA.pause();
      sync();
    });
    ["timeupdate", "play", "pause", "ended"].forEach(function (ev) { MA.addEventListener(ev, sync); });
    return w;
  }

  window.HA = { B: B, EX: EX, RUT: RUT, DISC: DISC, NIV: NIV, MUSICA: MUSICA, MEDIT: MEDIT, ROOT: ROOT,
    el: el, mmss: mmss, lvl: lvl, thumb: thumb, demo: demo, row: row, yt: yt, eqTxt: eqTxt,
    sheet: sheet, closeSheet: closeSheet, openEx: openEx, exDetail: exDetail,
    rutinaBloques: rutinaBloques, renderBlocks: renderBlocks, stepsFor: stepsFor, startTimer: startTimer, stopTimer: stopTimer,
    music: music, musicPicker: musicPicker, medPlayer: medPlayer };
})();
