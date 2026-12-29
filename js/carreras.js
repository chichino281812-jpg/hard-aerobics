/* Hard Aerobics: las carreras de la semana de fiestas y de la fase 2, y el armado de fases y
   pistas de audio que comparten el plan y /correr/.
   Una carrera se describe con un objeto `run`:
     easy: min de trote fácil · rectas: n al final (20 s con 75 s de trote)
     warm / cool: min de calentamiento y de cierre
     fart: n cambios de `on` s fuerte con `off` s suave
     tempo: [min, min…] bloques a ritmo de tempo con `trec` s de trote entre ellos
     reps: n repeticiones de `dist` m (400 u 800) que se cierran a mano, con `rec` s de trote
     test: prueba de 5 km (se cierra a mano o sola con el GPS)
     trk: nombre de las pistas, cuando otra sesión ya tiene las mismas */
(function () {
  "use strict";
  var EST = { 400: 105, 800: 225 };

  function plan(r) {
    var P = [], i, n;
    if (!r) return P;
    if (r.warm) P.push({ n: "Trote suave para calentar", sub: "Suelto, sin prisa", s: r.warm * 60, k: "easy" });
    if (r.easy) P.push({ n: "Trote fácil", sub: "De corrido, a ritmo de conversación", s: r.easy * 60, k: "easy" });
    for (i = 1; i <= (r.rectas || 0); i++) {
      P.push({ n: "Recta " + i + " de " + r.rectas, sub: "Rápida y suelta, 8 de 10", s: 20, k: "fast" });
      if (i < r.rectas) P.push({ n: "Trote suave", sub: "Recupera para la recta " + (i + 1), s: 75, k: "rec" });
    }
    n = r.fart || 0;
    for (i = 1; i <= n; i++) {
      P.push({ n: "Cambio " + i + " de " + n, sub: "Fuerte, 7 u 8 de 10", s: r.on, k: "fast" });
      if (i < n) P.push({ n: "Trote suave", sub: "Recupera para el cambio " + (i + 1), s: r.off, k: "rec" });
    }
    (r.tempo || []).forEach(function (t, j, all) {
      P.push({ n: all.length > 1 ? "Tempo " + (j + 1) + " de " + all.length : "Tempo", sub: "Cómodo pero fuerte, 7 de 10", s: t * 60, k: "fast" });
      if (j < all.length - 1) P.push({ n: "Trote suave", sub: "Recupera para el segundo bloque", s: r.trec || 120, k: "rec" });
    });
    var d = r.dist || 400;
    for (i = 1; i <= (r.reps || 0); i++) {
      P.push({ n: d + " m · " + i + " de " + r.reps, sub: "Esfuerzo 8 de 10", s: 0, k: "fast", manual: true, lap: d + " m", btn: "Terminé el " + d, est: EST[d] || 105 });
      if (i < r.reps) P.push({ n: "Trote de recuperación", sub: "Recupera para el " + d + " número " + (i + 1), s: r.rec, k: "rec" });
    }
    if (r.test) P.push({ n: "Prueba de 5 km", sub: "Fuerte y parejo hasta el final", s: 0, k: "fast", manual: true, lap: "5 km", btn: "Terminé los 5 km", est: 1650, auto: 5000 });
    if (r.cool) P.push({ n: "Trote suave para cerrar", sub: "Baja las pulsaciones", s: r.cool * 60, k: "easy" });
    return P;
  }

  /* segments: timed phases share one audio file; a rep or the 5 km test is closed by hand */
  function segs(id, r) {
    var P = plan(r), out = [], k = 0, g = 0;
    if (!r) return out;
    var base = r.trk || id, rp = r.dist === 800 ? base + "-r" : "rec";
    if (!P.some(function (p) { return p.manual; })) {
      var seg = { track: base, ph: P, dur: 0, st: [] };
      P.forEach(function (p) { p.g = g++; seg.st.push(seg.dur); seg.dur += p.s; });
      return [seg];
    }
    P.forEach(function (p, i) {
      p.g = g++;
      if (p.manual) out.push({ manual: true, ph: [p] });
      else out.push({ track: i === 0 ? base + "-warm" : i === P.length - 1 ? base + "-cool" : rp + (++k), ph: [p], dur: p.s, st: [0] });
    });
    return out;
  }
  function manualOf(r) { var m = plan(r).filter(function (p) { return p.manual; })[0]; return m || null; }
  function minutes(r) {
    var t = 0;
    plan(r).forEach(function (p) { t += p.manual ? p.est : p.s; });
    return Math.round(t / 60);
  }
  function fastName(r) { return r.fart ? "Cambios" : r.tempo ? "Tempo" : "Rectas"; }

  /* the session card text: what it is, step by step, and how it should feel */
  function easyRun(min, note) {
    return { big: min + " min", run: { easy: min },
      steps: [min + " min de trote continuo: sin parar y sin intervalos.", "Ritmo de conversación todo el tiempo: puedes decir frases completas sin jadear.", "Si te falta el aire, baja el ritmo antes que caminar."],
      how: "Ritmo de conversación, 4 a 5 de 10." + (note ? " " + note : "") };
  }
  function rectasRun(min, n, note) {
    var r = { easy: min, rectas: n };
    return { big: min + " min + " + n + " rectas", run: r,
      steps: ["Primero: " + min + " min de trote fácil, de corrido. Aquí no van sprints.",
        "Después, ya terminado el trote: " + n + " rectas. Una recta son 20 s corriendo rápido (8 de 10, sin llegar al sprint) en un tramo plano.",
        "Entre recta y recta: 1:15 de trote muy suave para recuperar.",
        "En total son unos " + minutes(r) + " min."],
      how: note || "Las rectas no son sprint máximo: acelera progresivo y mantén la zancada relajada." };
  }
  function fartRun(n, on, off) {
    var r = { warm: 10, fart: n, on: on, off: off, cool: 10 }, fm = on / 60, sm = off / 60;
    return { big: "Fartlek " + n + "×" + fm + " min", run: r,
      steps: ["Primero: 10 min de trote suave para calentar.",
        "Después: " + n + " cambios. Cada cambio es " + fm + " min fuerte (7 u 8 de 10) y " + sm + " min de trote suave. La voz te avisa cada uno.",
        "Al final: 10 min de trote suave para cerrar.",
        "En total son unos " + minutes(r) + " min."],
      how: "Fuerte no es sprint: es un ritmo que podrías sostener unos 10 minutos. Los últimos cambios deben salir igual que los primeros." };
  }
  function tempoRun(blocks) {
    var r = { warm: 10, tempo: blocks, trec: 120, cool: 10 }, two = blocks.length > 1;
    return { big: two ? "Tempo " + blocks.length + "×" + blocks[0] + " min" : "Tempo " + blocks[0] + " min", run: r,
      steps: ["Primero: 10 min de trote suave para calentar.",
        two ? "Después: " + blocks.length + " bloques de " + blocks[0] + " min a ritmo de tempo, con 2 min de trote suave entre ellos." : "Después: " + blocks[0] + " min seguidos a ritmo de tempo.",
        "Ritmo de tempo es cómodo pero fuerte, 7 de 10: puedes decir unas cuantas palabras, pero no platicar.",
        "Al final: 10 min de trote suave para cerrar. En total son unos " + minutes(r) + " min."],
      how: "Parejo de principio a fin. Si a la mitad ya no puedes sostenerlo, empezaste demasiado rápido." };
  }
  function repsRun(n, d, rec, trk) {
    var r = { warm: 15, reps: n, dist: d, rec: rec, cool: 10 };
    if (trk) r.trk = trk;
    var vueltas = d === 400 ? "una vuelta a la pista" : "dos vueltas a la pista";
    return { big: n + "×" + d + " m en pista", run: r,
      steps: ["Primero: 15 min de trote suave para calentar.",
        "Después: " + n + " repeticiones de " + d + " m (" + vueltas + ") a esfuerzo 8 de 10. Tocas el botón al terminar cada una.",
        "Entre repeticiones: " + (rec >= 120 ? rec / 60 + " min" : "1:30") + " de trote suave. La voz te avisa cuándo sale la siguiente.",
        "Al final: 10 min de trote suave para cerrar."],
      how: d === 400 ? "Fuerte pero controlado. El último 400 debe salir igual que el primero; si no, empezaste demasiado rápido." : "Todas deben salir parecidas. Mejor terminar con ganas de una más que quedarte sin piernas en la segunda." };
  }
  function testRun() {
    return { big: "5 km cronometrados", run: { warm: 10, test: true, cool: 5, trk: "p5k" },
      steps: ["Primero: 10 min de trote suave para calentar.",
        "Después: 5 km lo más rápido que puedas sostener parejo. Con GPS, la prueba se cierra sola al llegar a 5 km; sin GPS, tocas el botón al llegar.",
        "Al final: 5 min de trote suave para cerrar.",
        "Anota tu tiempo en Avance, en Pruebas."],
      how: "En pista o en ruta plana. Sal un poco más lento de lo que crees: los últimos 2 km son los que cuentan." };
  }

  var LIST = [];
  function add(id, f, w, easy) {
    easy = !w.run.test && (easy || /-mar$/.test(id));
    w.id = id; w.f = f;
    w.name = w.run.test ? "Prueba de 5 km" : easy ? "Carrera fácil" : "Carrera principal";
    w.mk = w.run.test ? "5 km" : easy ? "Fácil" : "Principal";
    LIST.push(w);
  }
  /* fiestas, como quedó el 29 dic: semana normal de cuatro días. Lunes carrera fácil y después las tres de fuerza.
     Las pruebas pasaron a la semana 2 de la fase 2: fuerza y salto el lunes 11 de enero, los 5 km el jueves 14.
     La carrera fácil usa las pistas de la semana 3 de la fase 1, que también era de 35 min. */
  var fzLun = easyRun(35, "Vienes de vacaciones: suelto, solo para soltar las piernas.");
  fzLun.run.trk = "w3-mar";
  add("fz-lun", "2026-12-28", fzLun, true);
  add("f2w1-mar", "2027-01-05", easyRun(35, "Primera carrera después de fiestas: sin prisa."));
  add("f2w1-jue", "2027-01-07", rectasRun(40, 6));
  add("f2w2-mar", "2027-01-12", easyRun(35, "Suelto: el jueves es la prueba de 5 km."));
  add("f2w2-jue", "2027-01-14", testRun());
  add("f2w3-mar", "2027-01-19", easyRun(40, "Guarda piernas para la pista del jueves."));
  add("f2w3-jue", "2027-01-21", repsRun(6, 400, 90, "w3-jue"));
  add("f2w4-mar", "2027-01-26", easyRun(30, "Semana de descarga: suelto."));
  add("f2w4-jue", "2027-01-28", rectasRun(30, 4, "Semana de descarga: termina con ganas de más."));
  add("f2w5-mar", "2027-02-02", easyRun(35));
  add("f2w5-jue", "2027-02-04", tempoRun([15]));
  add("f2w6-mar", "2027-02-09", easyRun(40));
  add("f2w6-jue", "2027-02-11", fartRun(10, 60, 60));
  add("f2w7-mar", "2027-02-16", easyRun(40, "Guarda piernas para los 800 del jueves."));
  add("f2w7-jue", "2027-02-18", repsRun(4, 800, 120));
  add("f2w8-mar", "2027-02-23", easyRun(30, "Semana de descarga: suelto."));
  add("f2w8-jue", "2027-02-25", rectasRun(30, 4, "Semana de descarga: termina con ganas de más."));
  add("f2w9-mar", "2027-03-02", easyRun(40));
  add("f2w9-jue", "2027-03-04", tempoRun([10, 10]));
  add("f2w10-mar", "2027-03-09", easyRun(40));
  add("f2w10-jue", "2027-03-11", fartRun(6, 120, 60));
  add("f2w11-mar", "2027-03-16", easyRun(45, "La carrera fácil más larga de la fase."));
  add("f2w11-jue", "2027-03-18", repsRun(5, 800, 120));
  add("f2w12-mar", "2027-03-23", easyRun(30, "Semana de pruebas: suelto, para llegar fresco al jueves."));
  add("f2w12-jue", "2027-03-25", testRun());
  var BY = {};
  LIST.forEach(function (w) { BY[w.id] = w; });

  window.HA_CARRERAS = { plan: plan, segs: segs, manualOf: manualOf, minutes: minutes, fastName: fastName, list: LIST, by: BY };
})();
