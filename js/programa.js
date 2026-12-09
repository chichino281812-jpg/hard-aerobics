/* Hard Aerobics: piezas compartidas de los Programas (varias semanas que progresan) para Biblioteca y Mi plan.
   Datos en js/programas.js (window.HA_PROG). Necesita js/sesion.js (window.HA). */
(function () {
  "use strict";
  var H = window.HA, el = H.el, P = window.HA_PROG || [], BY = {};
  P.forEach(function (p) { BY[p.id] = p; });
  var NIVEL = ["", "Básico", "Intermedio", "Avanzado"];
  var UNI = { rep: "", s: "s", min: "min", km: "km", m: "m", cm: "cm", rondas: "rondas" };
  var MED = {}; H.MEDIT.forEach(function (m) { MED[m.id] = m; });
  var FREE = ["ninguno", "tapete", "pared", "silla", "escalon", "mesa", "toalla"];

  function key(p, w, i) { return p.id + "_" + w + "_" + i; }
  function total(p) { var n = 0; p.sem.forEach(function (w) { n += w.s.length; }); return n; }
  function semTxt(p) { return p.sem.length + " semanas · " + p.dias + " días por semana"; }
  function pruebaKeys(p) {
    var a = null, b = null;
    p.sem.forEach(function (w, wi) { w.s.forEach(function (s, i) { if (s.prueba) { if (!a) a = key(p, wi + 1, i); else b = key(p, wi + 1, i); } }); });
    return { ini: a, fin: b };
  }
  function next(p, done) {
    for (var w = 0; w < p.sem.length; w++) for (var i = 0; i < p.sem[w].s.length; i++) if (!done[key(p, w + 1, i)]) return { w: w + 1, i: i };
    return null;
  }
  function hechos(p, done) { var n = 0; p.sem.forEach(function (w, wi) { w.s.forEach(function (s, i) { if (done[key(p, wi + 1, i)]) n++; }); }); return n; }

  function row(p, onClick, sub) {
    var b = el("button", "row"); b.type = "button";
    b.appendChild(el("span", "th noimg", p.sem.length + " sem"));
    var tx = el("span", "tx"); tx.appendChild(el("b", "", p.n));
    var sp = el("span"); sp.appendChild(H.lvl(p.nv)); sp.appendChild(document.createTextNode(sub || ((H.DISC[p.d] ? H.DISC[p.d].n : p.d) + " · " + p.dias + " días por semana")));
    tx.appendChild(sp); b.appendChild(tx); b.appendChild(el("i", "", "›"));
    b.addEventListener("click", onClick);
    return b;
  }

  function header(p, s) {
    s.appendChild(el("h2", "vt", p.n));
    var m = el("p", "meta"); var lv = el("span"); lv.appendChild(H.lvl(p.nv)); lv.appendChild(document.createTextNode(NIVEL[p.nv])); m.appendChild(lv);
    m.appendChild(el("span", "", semTxt(p))); m.appendChild(el("span", "", H.DISC[p.d] ? H.DISC[p.d].n : p.d));
    s.appendChild(m);
    var g = el("p", "lead"); g.appendChild(el("b", "", "Meta: ")); g.appendChild(document.createTextNode(p.meta)); s.appendChild(g);
    s.appendChild(el("p", "note", p.para));
    if (p.req) { var w = el("div", "warn"); w.appendChild(el("b", "", "Necesitas")); w.appendChild(el("span", "", p.req)); s.appendChild(w); }
    else if (p.eq) { s.appendChild(el("p", "note", "Necesitas: " + p.eq.map(function (e) { return (H.B.eq[e] || e).toLowerCase(); }).join(" o ") + ".")); }
  }

  function fmt(v, u) { if (v == null || v === "") return "—"; var n = Number(v); return (Math.round(n * 10) / 10).toString().replace(".", ",") + (UNI[u] ? " " + UNI[u] : ""); }
  function pruebas(p, res) {
    var box = el("div", "days"), k = pruebaKeys(p), a = res && res[k.ini] && res[k.ini].vals, b = res && res[k.fin] && res[k.fin].vals;
    p.pruebas.forEach(function (t) {
      var c = el("div", "blk");
      c.appendChild(el("b", "", t.t));
      c.appendChild(el("span", "note", t.c));
      if (a && a[t.id] != null) {
        var line = el("p", "meta");
        line.appendChild(el("span", "", "Al empezar: " + fmt(a[t.id], t.u)));
        if (b && b[t.id] != null) {
          line.appendChild(el("span", "", "Al terminar: " + fmt(b[t.id], t.u)));
          var d = Number(b[t.id]) - Number(a[t.id]), better = t.mejor === "menos" ? d < 0 : d > 0;
          var pct = Number(a[t.id]) ? Math.round(Math.abs(d) / Math.abs(Number(a[t.id])) * 100) : null;
          var r = el("p", better ? "note ok" : "note", d === 0 ? "Igual que al empezar." : (better ? "Mejoraste " : "Cambio: ") + fmt(Math.abs(d), t.u) + (pct != null && better ? " (" + pct + " %)" : "") + ".");
          c.appendChild(line); c.appendChild(r);
        } else c.appendChild(line);
      }
      box.appendChild(c);
    });
    return box;
  }

  function weeks(p, opt) {
    opt = opt || {};
    var done = opt.done || {}, nx = opt.next, wk = opt.wk || 1, w = p.sem[wk - 1];
    var box = el("div", "q");
    var tabs = el("div", "chips");
    p.sem.forEach(function (x, wi) {
      var all = x.s.every(function (s, i) { return done[key(p, wi + 1, i)]; });
      var b = el("button", "chip", "Semana " + (wi + 1) + (all ? " ✓" : "")); b.type = "button"; b.setAttribute("aria-pressed", String(wk === wi + 1));
      b.addEventListener("click", function () { opt.onWeek(wi + 1); });
      tabs.appendChild(b);
    });
    box.appendChild(tabs);
    box.appendChild(el("p", "note", w.f));
    var days = el("div", "days");
    w.s.forEach(function (s, i) {
      var k = key(p, wk, i), isDone = !!done[k], isNext = nx && nx.w === wk && nx.i === i;
      var b = el("button", "day" + (isDone ? " done" : "") + (isNext ? " next" : "")); b.type = "button";
      b.appendChild(el("span", "ck", isDone ? "✓" : String(i + 1)));
      var tx = el("span", "tx"); tx.appendChild(el("b", "", s.t));
      tx.appendChild(el("span", "", (s.prueba ? "Prueba · " : "") + s.min + " min" + (s.med ? " · con meditación" : "")));
      b.appendChild(tx); b.appendChild(el("i", "", "›"));
      b.addEventListener("click", function () { opt.onOpen(wk, i); });
      days.appendChild(b);
    });
    box.appendChild(days);
    return box;
  }

  function pruebaForm(p, opt) {
    var c = el("div", "blk"), vals = {}, prev = opt.prev || {};
    Object.keys(opt.vals || {}).forEach(function (k) { vals[k] = opt.vals[k]; });
    c.appendChild(el("b", "", opt.final ? "Prueba final" : "Prueba inicial"));
    c.appendChild(el("span", "note", opt.final ? "Haz las mismas pruebas que al empezar, en las mismas condiciones, y compara." : "Hazla después de calentar. No pasa nada si el número es bajo: es tu punto de partida."));
    p.pruebas.forEach(function (t) {
      var q = el("div", "q"), id = "pr-" + t.id;
      var l = el("label", "", t.t); l.htmlFor = id; q.appendChild(l);
      q.appendChild(el("span", "note", t.c + (opt.final && prev[t.id] != null ? " Al empezar: " + fmt(prev[t.id], t.u) + "." : "")));
      var i = el("input", "inp"); i.id = id; i.type = "number"; i.inputMode = "decimal"; i.step = "any"; i.placeholder = UNI[t.u] || "número";
      if (vals[t.id] != null) i.value = vals[t.id];
      i.addEventListener("input", function () { var v = i.value.replace(",", "."); vals[t.id] = v === "" || isNaN(Number(v)) ? null : Number(v); });
      q.appendChild(i); c.appendChild(q);
    });
    var msg = el("p", opt.saved ? "note ok" : "note", opt.saved ? "Resultados guardados." : "");
    var b = el("button", "btn primary", "Guardar resultados"); b.type = "button";
    b.addEventListener("click", function () {
      var any = p.pruebas.some(function (t) { return vals[t.id] != null; });
      if (!any) { msg.className = "note bad"; msg.textContent = "Escribe al menos un resultado."; return; }
      msg.className = "note"; msg.textContent = "Guardando…";
      Promise.resolve(opt.onSave(vals)).then(function () { msg.className = "note ok"; msg.textContent = "Guardado."; }, function () { msg.className = "note bad"; msg.textContent = "No se pudo guardar. Revisa tu conexión."; });
    });
    c.appendChild(b); c.appendChild(msg);
    return c;
  }

  // Contenido de una sesión: meditación, música y bloques con el temporizador.
  function sesion(p, w, i, opt, into) {
    opt = opt || {};
    var s = p.sem[w - 1].s[i];
    if (s.med && MED[s.med]) { var sm = el("section", "sec"); sm.appendChild(el("p", "kicker", "Meditación de hoy (antes o después)")); sm.appendChild(H.medPlayer(MED[s.med])); into.appendChild(sm); }
    var sb = el("section", "sec");
    var hasMusic = s.b.some(function (b) { return b.musica; }), mus = hasMusic ? (/dormir/i.test(s.t) ? "calma" : "flujo") : null;
    if (hasMusic) { var mp = el("div"); var drawM = function (c) { mus = c; mp.textContent = ""; mp.appendChild(H.musicPicker(c, drawM)); }; drawM(mus); sb.appendChild(mp); }
    var blocks = el("div", "days");
    H.renderBlocks(blocks, s.b, { get musica() { return mus; }, onDone: opt.onDone });
    sb.appendChild(blocks);
    sb.appendChild(el("p", "note", "Toca cualquier ejercicio para ver cómo se hace y su variante fácil." + (s.prueba ? "" : " Si una semana se siente muy difícil, repítela antes de seguir.")));
    into.appendChild(sb);
  }

  // Programas que le quedan a un perfil de Mi plan, del más afín al menos.
  var OBJ = { grasa: ["casa-quema-6", "correr-0-5k", "hiit-6", "bici-base-8", "box-8"], musculo: ["casa-fuerza-8", "cal-lagartijas", "cal-dominada"], fuerza: ["cal-dominada", "cal-lagartijas", "casa-fuerza-8"],
    condicion: ["correr-0-5k", "correr-5-10k", "nat-1000", "bici-base-8", "box-8", "hiit-6"], flexibilidad: ["mov-flex-6", "yoga-4", "pilates-core-6"], salud: ["yoga-4", "casa-fuerza-8", "correr-0-5k", "pilates-core-6"], tecnica: [] };
  function recomendar(perfil, ev) {
    perfil = perfil || {}; ev = ev || { nivel: 1, bajo: false, grupo: "adulto" };
    var have = FREE.concat(perfil.eq || []), disc = perfil.disc || [], pref = OBJ[ev.obj || perfil.obj] || [];
    return P.filter(function (p) {
      if (p.nv > (ev.nivel || 1)) return false;
      if (p.eq && !p.eq.some(function (e) { return have.indexOf(e) >= 0; })) return false;
      if (p.d === "natacion" && !perfil.nada25) return false;
      if (p.id === "nat-fuerte-6" && (perfil.aero || 0) < 3) return false;
      if ((ev.bajo || ev.grupo === "65") && (p.id === "hiit-6" || p.id === "correr-5-10k")) return false;
      if (p.edad && (perfil.edad || 0) < p.edad[0]) return false;
      if (p.id === "correr-5-10k" && (perfil.aero || 0) < 3) return false;
      if (p.id === "correr-0-5k" && (perfil.aero || 0) >= 4) return false;
      return true;
    }).map(function (p) {
      var sc = 0;
      if (disc.indexOf(p.d) >= 0 || (p.d === "movilidad" && disc.indexOf("yoga") >= 0)) sc += 3;
      var k = pref.indexOf(p.id); if (k >= 0) sc += 3 - k * 0.3;
      if (p.edad && (perfil.edad || 0) >= p.edad[0]) sc += 4;
      if (p.nv === (ev.nivel || 1)) sc += 0.5;
      return { p: p, sc: sc };
    }).sort(function (a, b) { return b.sc - a.sc; }).map(function (x) { return x.p; });
  }

  window.HA_P = { list: P, byId: BY, key: key, total: total, next: next, hechos: hechos, pruebaKeys: pruebaKeys, semTxt: semTxt,
    row: row, header: header, pruebas: pruebas, weeks: weeks, pruebaForm: pruebaForm, sesion: sesion, recomendar: recomendar, NIVEL: NIVEL };
})();
