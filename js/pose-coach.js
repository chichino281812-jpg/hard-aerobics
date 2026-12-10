/* Hard Aerobics: coach de técnica. Cuenta repeticiones y califica cada una a partir de los 33 puntos
   del cuerpo de MediaPipe Pose. No depende del navegador: se prueba en Node con puntos ya extraídos.
   Coordenadas de entrada: x, y normalizadas (0 a 1) y visibilidad; aquí se pasan a "alturas de cuadro". */
(function (root) {
  "use strict";
  var P = { nariz: 0, hi: 11, hd: 12, ci: 13, cd: 14, mi: 15, md: 16, ki: 23, kd: 24, ri: 25, rd: 26, ti: 27, td: 28, tli: 29, tld: 30, pi: 31, pd: 32 };
  // Lado izquierdo (i) y derecho (d): hombro, codo, muñeca, cadera, rodilla, tobillo, talón, punta.
  var SIDE = { i: [11, 13, 15, 23, 25, 27, 29, 31], d: [12, 14, 16, 24, 26, 28, 30, 32] };

  // Correcciones: texto, clip de voz y cuánto resta a la calificación.
  var F = {
    profundo: { t: "Falta profundidad", tip: "Baja hasta que la cadera quede a la altura de la rodilla o un poco abajo.", v: "c-profundo", w: 20 },
    pecho: { t: "El pecho se va al frente", tip: "Pecho arriba y abdomen firme; mira al frente.", v: "c-pecho", w: 12 },
    cadera: { t: "Sube primero la cadera", tip: "Empuja el piso y sube pecho y cadera al mismo tiempo.", v: "c-cadera", w: 12 },
    talones: { t: "Se levantan los talones", tip: "Reparte el peso en todo el pie, con los talones pegados al piso.", v: "c-talones", w: 8 },
    bloquea: { t: "No terminas arriba", tip: "Estira por completo al final de cada repetición.", v: "c-bloquea", w: 12 },
    bloquea_cadera: { t: "No bloqueas la cadera", tip: "Al final aprieta glúteos hasta quedar derecho, sin echarte atrás.", v: "c-bloquea-cadera", w: 12 },
    barra_cerca: { t: "La barra se aleja del cuerpo", tip: "Mantén la barra pegada a las piernas todo el recorrido.", v: "c-barra-cerca", w: 14 },
    recto: { t: "La barra no sube derecha", tip: "Sube en línea recta sobre la mitad del pie, o sobre los hombros en el press.", v: "c-recto", w: 8 },
    controla: { t: "Bajada muy rápida", tip: "Baja en 1 a 2 segundos, con control.", v: "c-controla", w: 6 },
    rango: { t: "Rango incompleto", tip: "Recorrido completo en cada repetición, igual que la primera.", v: "c-rango", w: 18 },
    linea: { t: "Cuerpo fuera de línea", tip: "Hombros, cadera y tobillos en línea recta; ni cadera hundida ni levantada.", v: "c-linea", w: 12 },
    codos: { t: "Se mueven los codos", tip: "Codos pegados al cuerpo y quietos; solo se mueve el antebrazo.", v: "c-codos", w: 10 },
    impulso: { t: "Usas impulso", tip: "Sin columpiarte: sube con control y sin balanceo.", v: "c-impulso", w: 12 },
    barbilla: { t: "La barbilla no pasa la barra", tip: "Sube hasta que la barbilla quede arriba de la barra.", v: "c-barbilla", w: 18 },
    extiende: { t: "No estiras abajo", tip: "Abajo estira los brazos por completo antes de la siguiente.", v: "c-extiende", w: 12 },
    abdomen: { t: "Arqueas la espalda", tip: "Aprieta abdomen y glúteos; no eches la cadera al frente.", v: "c-abdomen", w: 10 }
  };

  /* Ejercicios.
     sig: señal en grados; dir -1 = al empezar la señal baja (sentadilla), +1 = sube (dominada en codo baja → usa -1).
     conc: "2" si la parte con fuerza es la segunda mitad (sentadilla, banca), "1" si es la primera (dominada, press, curl).
     bar: punto que hace de barra para velocidad y trayectoria. */
  var EJ = {
    sentadilla: { n: "Sentadilla", sig: "rodilla", dir: -1, conc: "2", rom: 35, bar: "hombro", vista: "De lado, a la altura de la cadera, a 2 o 3 m. Que se vea todo el cuerpo, de la cabeza a los pies." },
    zancada: { n: "Zancada o búlgara", sig: "rodilla", dir: -1, conc: "2", rom: 30, bar: "cadera", vista: "De lado, a la altura de la cadera. Que se vean las dos piernas." },
    bisagra: { n: "Peso muerto o rumano", sig: "cadera", dir: -1, conc: "2", rom: 30, bar: "muneca", vista: "De lado, a la altura de la cadera, a 2 o 3 m. Que se vea la barra y todo el cuerpo." },
    hipthrust: { n: "Hip thrust o puente", sig: "cadera", dir: 1, conc: "1", rom: 25, bar: "cadera", vista: "De lado, a la altura de la banca o del piso." },
    banca: { n: "Press de banca", sig: "codo", dir: -1, conc: "2", rom: 35, bar: "muneca", vista: "De lado, a la altura de la banca, a unos 2 m. Que se vean el brazo y la barra." },
    lagartija: { n: "Lagartijas", sig: "codo", dir: -1, conc: "2", rom: 30, bar: "hombro", vista: "De lado, en el piso, a 2 m. Que se vea todo el cuerpo." },
    press: { n: "Press militar o push press", sig: "codo", dir: 1, conc: "1", rom: 35, bar: "muneca", vista: "De lado, a la altura del pecho, a 2 o 3 m. Que se vea la barra arriba de la cabeza." },
    olimpico: { n: "Power clean o snatch", sig: "barra", dir: 1, conc: "1", rom: 40, bar: "muneca", vista: "De lado, a la altura de la cadera, a 3 m. Que se vea todo el recorrido de la barra." },
    dominada: { n: "Dominadas", sig: "codo", dir: -1, conc: "1", rom: 40, bar: "hombro", vista: "De frente o de lado, a 2 o 3 m. Que se vean la barra y tus pies." },
    curl: { n: "Curl de bíceps", sig: "codo", dir: -1, conc: "1", rom: 45, bar: "muneca", vista: "De lado, a la altura del pecho. Que se vean el brazo y la cadera." },
    remo: { n: "Remo con barra o mancuerna", sig: "codo", dir: -1, conc: "1", rom: 30, bar: "muneca", vista: "De lado, a la altura de la cadera." }
  };

  function ang(a, b, c) {
    var v1x = a[0] - b[0], v1y = a[1] - b[1], v2x = c[0] - b[0], v2y = c[1] - b[1];
    var d = Math.sqrt((v1x * v1x + v1y * v1y) * (v2x * v2x + v2y * v2y)); if (!d) return NaN;
    return Math.acos(Math.max(-1, Math.min(1, (v1x * v2x + v1y * v2y) / d))) * 180 / Math.PI;
  }
  function dist(a, b) { var x = a[0] - b[0], y = a[1] - b[1]; return Math.sqrt(x * x + y * y); }
  // Inclinación de una línea respecto a la vertical, en grados (0 = derecha).
  function tilt(top, bottom) { return Math.atan2(Math.abs(top[0] - bottom[0]), Math.abs(bottom[1] - top[1])) * 180 / Math.PI; }

  /* ----- un análisis: se alimenta cuadro por cuadro (en vivo o de un video) ----- */
  function Analisis(ejId, opt) {
    opt = opt || {};
    this.ej = EJ[ejId] ? ejId : "sentadilla"; this.E = EJ[this.ej];
    this.aspect = opt.aspect || 9 / 16; // ancho/alto del cuadro
    this.altura = (opt.estatura || 172) / 100; // metros
    this.frames = []; this.reps = []; this.st = "?"; this.vis = { i: 0, d: 0 };
    this.onRep = opt.onRep || null; this.escala = 0; this.escN = 0;
    this.sm = null; this.cur = null;
  }
  Analisis.prototype.pt = function (lm, k) { var p = lm[k]; return [p[0] * this.aspect, p[1], p[2]]; };
  Analisis.prototype.side = function () { return this.vis.i >= this.vis.d ? "i" : "d"; };
  // Metros por unidad de cuadro: sale de la estatura y del largo de piernas o brazos visible.
  Analisis.prototype.calib = function (lm, s) {
    var S = SIDE[s], hip = this.pt(lm, S[3]), kn = this.pt(lm, S[4]), an = this.pt(lm, S[5]), sh = this.pt(lm, S[0]), el = this.pt(lm, S[1]), wr = this.pt(lm, S[2]);
    var u = 0;
    if (kn[2] > 0.6 && an[2] > 0.6 && hip[2] > 0.6) u = (dist(hip, kn) + dist(kn, an)) / (0.49 * this.altura);
    else if (sh[2] > 0.6 && el[2] > 0.6 && wr[2] > 0.6) u = (dist(sh, el) + dist(el, wr)) / (0.33 * this.altura);
    if (u > 0) { this.escala = (this.escala * this.escN + u) / (this.escN + 1); this.escN = Math.min(this.escN + 1, 300); }
  };
  Analisis.prototype.m = function (units) { return this.escala ? units / this.escala : 0; };

  Analisis.prototype.feat = function (lm) {
    var S = SIDE[this.side()], pt = this.pt.bind(this), sh = pt(lm, S[0]), el = pt(lm, S[1]), wr = pt(lm, S[2]), hip = pt(lm, S[3]), kn = pt(lm, S[4]), an = pt(lm, S[5]), he = pt(lm, S[6]), ft = pt(lm, S[7]);
    var o = { sh: sh, el: el, wr: wr, hip: hip, kn: kn, an: an, he: he, ft: ft, nose: pt(lm, 0) };
    // muñecas: promedio de las dos si se ven (barra)
    var wi = pt(lm, 15), wd = pt(lm, 16);
    o.bar = wi[2] > 0.5 && wd[2] > 0.5 ? [(wi[0] + wd[0]) / 2, (wi[1] + wd[1]) / 2, 1] : wr;
    o.rodilla = ang(hip, kn, an);
    if (this.ej === "zancada") { var k2 = ang(pt(lm, 23), pt(lm, 25), pt(lm, 27)), k3 = ang(pt(lm, 24), pt(lm, 26), pt(lm, 28)); o.rodilla = Math.min(k2, k3); }
    o.cadera = ang(sh, hip, kn);
    o.codo = ang(sh, el, wr);
    if (this.ej === "dominada" || this.ej === "curl") { var c1 = ang(pt(lm, 11), pt(lm, 13), pt(lm, 15)), c2 = ang(pt(lm, 12), pt(lm, 14), pt(lm, 16)); if (!isNaN(c1) && !isNaN(c2)) o.codo = (c1 + c2) / 2; }
    o.torso = tilt(sh, hip);
    o.linea = ang(sh, hip, an);
    // altura de la barra sobre la cadera, en grados "falsos" para el olímpico: (cadera - muñeca) / largo del torso × 100
    var torsoLen = dist(sh, hip) || 0.3;
    o.barra = (hip[1] - o.bar[1]) / torsoLen * 100;
    o.barPt = this.E.bar === "hombro" ? sh : this.E.bar === "cadera" ? hip : o.bar;
    return o;
  };

  Analisis.prototype.push = function (t, lm) {
    if (!lm) return;
    var vi = 0, vd = 0; SIDE.i.forEach(function (k) { vi += lm[k][2]; }); SIDE.d.forEach(function (k) { vd += lm[k][2]; });
    this.vis.i = this.vis.i * 0.95 + vi * 0.05; this.vis.d = this.vis.d * 0.95 + vd * 0.05;
    this.calib(lm, this.side());
    var f = this.feat(lm), raw = f[this.E.sig];
    if (isNaN(raw)) return;
    // suavizado por tiempo: igual a 30 o a 8 cuadros por segundo
    var dt = this.lastT == null ? 33 : Math.max(1, t - this.lastT), al = 1 - Math.exp(-dt / 60);
    this.sm = this.sm == null ? raw : this.sm + (raw - this.sm) * al; this.lastT = t;
    f.t = t; f.s = this.sm; f.y = this.E.dir === -1 ? this.sm : -this.sm;
    this.frames.push(f);
    this.step(f);
  };

  /* Detector con histéresis sobre y (empieza arriba, baja, regresa). */
  Analisis.prototype.step = function (f) {
    var E = this.E, D = E.rom * 0.45, n = this.frames.length - 1;
    if (this.st === "?") {
      if (this.top == null) { this.top = f.y; this.topI = n; this.low = f.y; this.lowI = n; }
      if (f.y > this.top) { this.top = f.y; this.topI = n; }
      if (f.y < this.low) { this.low = f.y; this.lowI = n; }
      if (f.y < this.top - D) { this.st = "baja"; this.cur = { i0: this.topI, top: this.top }; this.low = f.y; this.lowI = n; }
      else if (f.y > this.low + D) { this.st = "sube"; this.cur = { i0: this.lowI, top: null, sinBajada: true, bot: this.low, ib: this.lowI }; this.max = f.y; this.maxI = n; }
      return;
    }
    if (this.st === "arriba") {
      if (f.y > this.top) { this.top = f.y; this.topI = n; }
      if (f.y < this.top - D) { this.st = "baja"; this.cur = { i0: this.topI, top: this.top }; this.low = f.y; this.lowI = n; }
      return;
    }
    if (this.st === "baja") {
      if (f.y < this.low) { this.low = f.y; this.lowI = n; }
      var top = this.cur.top;
      if (f.y > this.low + Math.max(D, (top - this.low) * 0.55)) {
        if (top - this.low >= E.rom) { this.cur.bot = this.low; this.cur.ib = this.lowI; this.st = "sube"; this.max = f.y; this.maxI = n; }
        else { this.st = "arriba"; this.top = f.y; this.topI = n; this.cur = null; } // movimiento chico: no cuenta
      }
      return;
    }
    if (this.st === "sube") {
      if (f.y > this.max) { this.max = f.y; this.maxI = n; }
      var lim = this.cur.bot + Math.max(D, ((this.cur.top == null ? this.max : this.cur.top) - this.cur.bot) * 0.5);
      // termina cuando deja de subir un rato o empieza a bajar de nuevo
      var quieto = this.max > lim && n - this.maxI >= 2 && f.t - this.frames[this.maxI].t >= 250, otra = this.max > lim && f.y < this.max - D;
      if (quieto || otra) {
        this.cur.i1 = this.maxI; this.cur.fin = this.max;
        this.cerrar(this.cur);
        this.cur = null;
        if (otra) { this.st = "baja"; this.cur = { i0: this.maxI, top: this.max }; this.low = f.y; this.lowI = n; }
        else { this.st = "arriba"; this.top = this.max; this.topI = this.maxI; }
      }
    }
  };

  // Fin de la serie (o del video): cierra la repetición que iba subiendo.
  Analisis.prototype.fin = function () {
    if (this.st === "sube" && this.cur) {
      var lim = this.cur.bot + Math.max(this.E.rom * 0.45, ((this.cur.top == null ? this.max : this.cur.top) - this.cur.bot) * 0.5);
      if (this.max > lim) { this.cur.i1 = this.maxI; this.cur.fin = this.max; this.cerrar(this.cur); }
    }
    this.cur = null; this.st = "arriba";
    return this.resumen();
  };

  /* Métricas y correcciones de una repetición. */
  Analisis.prototype.cerrar = function (r) {
    var fr = this.frames, E = this.E, self = this;
    // recorta los ratos quieto arriba: el inicio es el último cuadro cerca de arriba antes de moverse, y el final el primero que llega
    var topV = r.top == null ? fr[r.i0].y : r.top, rng = Math.abs((r.top == null ? r.fin : r.top) - r.bot) || 1, tol = rng * 0.06;
    var i0 = r.i0; while (i0 < r.ib && fr[i0 + 1].y >= topV - tol) i0++;
    var i1 = r.i1; while (i1 > r.ib && fr[i1 - 1].y >= r.fin - tol) i1--;
    r.i0 = i0; r.i1 = i1;
    var a = fr[r.i0], b = fr[r.ib], c = fr[r.i1];
    var seg = function (i, j) { return fr.slice(Math.min(i, j), Math.max(i, j) + 1); };
    var ecc = E.conc === "2" ? seg(r.i0, r.ib) : seg(r.ib, r.i1), con = E.conc === "2" ? seg(r.ib, r.i1) : seg(r.i0, r.ib);
    if (r.sinBajada && E.conc === "2") ecc = [];
    var tEcc = ecc.length ? (ecc[ecc.length - 1].t - ecc[0].t) / 1000 : 0, tCon = (con[con.length - 1].t - con[0].t) / 1000;
    if (tCon < 0.2) return; // movimiento sin subida real (por ejemplo, al colgarse de la barra): no cuenta
    var bar0 = con[0].barPt, bar1 = con[con.length - 1].barPt;
    var dispM = this.m(Math.abs(bar1[1] - bar0[1]));
    var vel = tCon > 0.05 && dispM ? dispM / tCon : 0;
    var desv = 0; con.forEach(function (f) { desv = Math.max(desv, Math.abs(f.barPt[0] - bar0[0])); });
    var rep = { n: this.reps.length + 1, t0: a.t, t1: c.t, tEcc: +tEcc.toFixed(2), tCon: +tCon.toFixed(2), vel: +vel.toFixed(2), rom: +Math.abs((r.top == null ? r.fin : r.top) - r.bot).toFixed(0),
      desvCm: Math.round(this.m(desv) * 100), fallas: [], datos: {} };
    var add = function (k) { if (rep.fallas.indexOf(k) < 0) rep.fallas.push(k); };
    var ext = E.dir === -1 ? Math.max(a.s, c.s) : Math.min(a.s, c.s); // posición de inicio/fin
    var fin = E.conc === "2" ? c.s : (E.dir === -1 ? a.s : c.s);
    var bs = b.s;
    if (this.ej === "sentadilla" || this.ej === "zancada") {
      var prof = this.m(b.hip[1] - b.kn[1]); // + = cadera abajo de la rodilla
      rep.datos.profundidad = Math.round(prof * 100);
      rep.datos.rodilla = Math.round(bs);
      if (prof < -0.05 && bs > 95) add("profundo");
      if (this.ej === "sentadilla") {
        rep.datos.torso = Math.round(b.torso);
        if (b.torso > 55) add("pecho");
        var k = Math.max(2, Math.floor(con.length * 0.4)), x = con[Math.min(k, con.length - 1)];
        if (x.torso - b.torso > 10 && x.rodilla - b.rodilla > 15) add("cadera");
        // talón que sube respecto a la punta del pie (no cuenta si se mueve todo el cuerpo o la cámara)
        var d0 = a.he[1] - a.ft[1], sube = [];
        seg(r.i0, r.i1).forEach(function (f) { if (f.he[2] > 0.7 && f.ft[2] > 0.7) sube.push(d0 - (f.he[1] - f.ft[1])); });
        sube.sort(function (x, y) { return y - x; });   // la segunda más alta: un cuadro raro no cuenta
        if (a.he[2] > 0.7 && sube.length > 3 && this.m(sube[1]) > 0.04) add("talones");
      }
      if (c.s < 155) add("bloquea");
    } else if (this.ej === "bisagra") {
      rep.datos.cadera = Math.round(c.s);
      if (c.s < 160) add("bloquea_cadera");
      var lejos = 0; con.forEach(function (f) { lejos = Math.max(lejos, Math.abs(f.bar[0] - f.an[0])); });
      rep.datos.barraPie = Math.round(this.m(lejos) * 100);
      if (this.m(lejos) > 0.14) add("barra_cerca");
    } else if (this.ej === "hipthrust") {
      rep.datos.cadera = Math.round(bs);
      if (bs < 160) add("bloquea_cadera");
    } else if (this.ej === "banca" || this.ej === "lagartija") {
      rep.datos.codo = Math.round(bs);
      if (bs > 100) add("rango");
      if (c.s < 150) add("bloquea");
      if (this.ej === "lagartija") { rep.datos.linea = Math.round(b.linea); if (b.linea < 155) add("linea"); }
    } else if (this.ej === "press") {
      rep.datos.codo = Math.round(bs);
      if (bs < 160 || b.bar[1] > b.nose[1]) add("bloquea");
      if (rep.desvCm > 12) add("recto");
      if (b.torso > 15) add("abdomen");
    } else if (this.ej === "olimpico") {
      var lj = 0; con.forEach(function (f) { lj = Math.max(lj, Math.abs(f.bar[0] - con[0].bar[0])); });
      rep.datos.loopCm = Math.round(this.m(lj) * 100);
      if (this.m(lj) > 0.15) add("barra_cerca");
      var pv = 0; for (var i = 1; i < con.length; i++) { var dt = (con[i].t - con[i - 1].t) / 1000; if (dt > 0) pv = Math.max(pv, this.m(con[i - 1].bar[1] - con[i].bar[1]) / dt); }
      rep.datos.picoVel = +pv.toFixed(2);
    } else if (this.ej === "dominada") {
      rep.datos.codoArriba = Math.round(bs);
      var nose = b.nose[1], wy = b.bar[1];
      if (nose > wy + 0.01) add("barbilla");
      if (ext < 145) add("extiende");
      var hx = seg(r.i0, r.i1).map(function (f) { return f.hip[0]; });
      if (this.m(Math.max.apply(null, hx) - Math.min.apply(null, hx)) > 0.18) add("impulso");
    } else if (this.ej === "curl" || this.ej === "remo") {
      rep.datos.codoArriba = Math.round(bs);
      if (this.ej === "curl") {
        if (bs > 65) add("rango");
        if (ext < 140) add("extiende");
        var ex = seg(r.i0, r.i1).map(function (f) { return f.el[0] - f.sh[0]; });
        if (this.m(Math.max.apply(null, ex) - Math.min.apply(null, ex)) > 0.09) add("codos");
        var tx = seg(r.i0, r.i1).map(function (f) { return f.torso; });
        if (Math.max.apply(null, tx) - Math.min.apply(null, tx) > 12) add("impulso");
      }
    }
    if (E.conc === "2" && ecc.length && tEcc < 0.45 && this.ej !== "olimpico") add("controla");
    // rango contra la mejor repetición
    // rango contra la mediana de las repeticiones anteriores (una primera rara no castiga a las demás)
    if (this.reps.length >= 3) {
      var roms = this.reps.map(function (x) { return x.rom; }).sort(function (x, y) { return x - y; }), med = roms[Math.floor(roms.length / 2)];
      if (rep.rom < med * 0.75 && rep.fallas.indexOf("profundo") < 0 && rep.fallas.indexOf("rango") < 0) add("rango");
    }
    var sc = 100; rep.fallas.forEach(function (k) { sc -= F[k].w; });
    rep.score = Math.max(30, sc);
    this.reps.push(rep);
    // pérdida de velocidad contra la mejor de las primeras
    var vb = 0; this.reps.slice(0, 3).forEach(function (x) { vb = Math.max(vb, x.vel); });
    rep.perdida = vb && rep.vel ? Math.max(0, Math.round((1 - rep.vel / vb) * 100)) : 0;
    if (this.onRep) this.onRep(rep, self);
  };

  Analisis.prototype.resumen = function () {
    var R = this.reps, n = R.length; if (!n) return { reps: 0 };
    var prom = Math.round(R.reduce(function (s, r) { return s + r.score; }, 0) / n);
    var cuenta = {}; R.forEach(function (r) { r.fallas.forEach(function (k) { cuenta[k] = (cuenta[k] || 0) + 1; }); });
    var top = Object.keys(cuenta).sort(function (a, b) { return cuenta[b] - cuenta[a] || F[b].w - F[a].w; });
    var vels = R.map(function (r) { return r.vel; }).filter(Boolean);
    return { reps: n, prom: prom, letra: letra(prom), mejor: R.slice().sort(function (a, b) { return b.score - a.score; })[0].n,
      perdida: R[n - 1].perdida, velMax: vels.length ? Math.max.apply(null, vels) : 0, velUlt: R[n - 1].vel,
      tCon: +(R.reduce(function (s, r) { return s + r.tCon; }, 0) / n).toFixed(2), fallas: top.map(function (k) { return { k: k, n: cuenta[k], t: F[k].t, tip: F[k].tip }; }) };
  };
  function letra(s) { return s >= 90 ? "A" : s >= 80 ? "B" : s >= 70 ? "C" : "D"; }

  var api = { EJ: EJ, F: F, P: P, Analisis: Analisis, letra: letra };
  if (typeof module !== "undefined" && module.exports) module.exports = api; else root.HA_POSE = api;
})(this);
