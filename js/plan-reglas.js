/* Hard Aerobics: lo que Mi plan sabe de cada persona y el plan base por reglas.
   - evaluar(perfil): nivel 1 a 3, grupo de edad, si va sin impacto y los avisos de salud.
   - generar(perfil): un plan de 4 semanas con las rutinas de la biblioteca, sin IA. Se usa
     cuando la IA no está conectada o falla, y tiene la misma forma que el plan de la IA. */
(function () {
  "use strict";
  var B = window.HA_BIB, EX = {}, RUT = {};
  B.ex.forEach(function (x) { EX[x.id] = x; });
  B.rut.forEach(function (r) { RUT[r.id] = r; });
  var FREE = ["ninguno", "tapete", "pared", "silla", "escalon", "mesa", "toalla"];
  var TIPO = { casa: "fuerza", calistenia: "fuerza", hiit: "cardio", bici: "cardio", correr: "cardio", natacion: "cardio", box: "cardio", yoga: "flex", movilidad: "flex", pilates: "flex", ballet: "flex" };
  var OBJN = { grasa: "perder grasa", musculo: "ganar músculo", fuerza: "ganar fuerza", condicion: "mejorar tu condición", flexibilidad: "ganar flexibilidad y movilidad", salud: "sentirte mejor y moverte con salud", tecnica: "mejorar en tu disciplina" };

  function evaluar(p) {
    var e = Number(p.edad) || 30, grupo = e < 18 ? "menor" : e < 50 ? "adulto" : e < 65 ? "50" : "65";
    var parq = !!(p.salud && Object.keys(p.salud).some(function (k) { return k !== "emb" && p.salud[k]; }));
    var emb = !!(p.salud && p.salud.emb);
    var a = Number(p.aero) || 0, f = Number(p.fuerza) || 0, x = Number(p.exp) || 0;
    var la = a <= 1 ? 1 : a <= 3 ? 2 : 3, lf = f <= 1 ? 1 : f === 2 ? 2 : 3, lx = x <= 1 ? 1 : x === 2 ? 2 : 3;
    var nivel = Math.max(1, Math.min(3, Math.round((la + lf + lx) / 3)));
    if (parq || emb) nivel = 1;
    if (grupo === "65") nivel = Math.min(nivel, x >= 2 ? 2 : 1);
    if (grupo === "menor") nivel = Math.min(nivel, 2);
    var imc = p.kg && p.cm ? p.kg / Math.pow(p.cm / 100, 2) : 0;
    var bajo = grupo === "65" || parq || emb || imc >= 35 || a <= 1;
    var avisos = [];
    if (parq) avisos.push("Contestaste que sí a una o más preguntas de salud. Antes de empezar, consulta con tu médico y enséñale este plan. Mientras, el plan va en nivel suave y sin impacto.");
    if (emb) avisos.push("En el embarazo y en los meses después del parto, el ejercicio va con el visto bueno de tu médico. El plan va suave, sin impacto y sin ejercicios boca arriba prolongados; deja de hacer cualquier cosa que moleste.");
    if (p.lesion) avisos.push("Mencionaste una lesión o molestia: evita lo que duela y usa la variante fácil. Si el dolor sigue, consulta a un fisioterapeuta.");
    if (grupo === "menor") avisos.push("Como eres menor de 18, el plan evita cargas máximas y se enfoca en técnica, condición y salud. Entrena con supervisión de un adulto o un entrenador cuando uses pesas.");
    if (grupo === "65") avisos.push("A partir de los 65 se suma equilibrio y fuerza de piernas cada semana. Entrena cerca de una pared o silla firme.");
    var obj = p.obj;
    if (grupo === "menor" && obj === "grasa") obj = "condicion";
    return { nivel: nivel, grupo: grupo, bajo: bajo, parq: parq, emb: emb, avisos: avisos, obj: obj };
  }

  function puede(p, r, ev) {
    var have = FREE.concat(p.eq || []);
    if (r.d === "natacion" && r.fmt === "sesion" && !p.nada25) return false;
    if (r.d === "bici" && !(have.indexOf("bici") >= 0 || have.indexOf("rodillo") >= 0)) return false;
    if (r.id === "bici-casa" && have.indexOf("rodillo") < 0) return false;
    if (r.nv > ev.nivel) return false;
    return r.items.every(function (it) { var x = EX[it[0]]; return !x || x.eq.some(function (e) { return have.indexOf(e) >= 0; }); });
  }
  function bloquesDe(r, ev) {
    var b = { nombre: r.n, formato: r.fmt, items: r.items.map(function (it) {
      var o = typeof it[1] === "number" ? { id: it[0], seg: it[1] } : { id: it[0], dosis: it[1] };
      if (ev.bajo && EX[it[0]] && EX[it[0]].imp === 2) o.nota = "Sin salto: usa la variante fácil";
      return o;
    }) };
    ["rondas", "trabajo", "descanso"].forEach(function (k) { if (r[k]) b[k] = r[k]; });
    if (r.notas) b.nota = r.notas;
    if (r.musica) b.musica = true;
    if (ev.bajo && b.rondas && b.rondas > 3) b.rondas = 3;
    return b;
  }

  function generar(p) {
    var ev = evaluar(p), N = Math.max(2, Math.min(6, Number(p.dias) || 3)), mins = Number(p.min) || 30;
    var pick = (p.disc || []).filter(function (d) { return TIPO[d]; });
    var avisos = ev.avisos.slice();
    if (pick.indexOf("natacion") >= 0 && !p.nada25) { avisos.push("Para la natación primero necesitas nadar 25 m sin ayuda: toma clases con instructor. Mientras, tus días de alberca van en casa."); pick = pick.filter(function (d) { return d !== "natacion"; }); }
    if (!pick.length) pick = ["casa", "movilidad"];
    var q = { fuerza: 0, cardio: 0, flex: 0 }, o = ev.obj;
    if (o === "musculo" || o === "fuerza") { q.fuerza = Math.ceil(N * 0.6); q.cardio = 1; }
    else if (o === "grasa") { q.fuerza = Math.ceil(N * 0.4); q.cardio = Math.ceil(N * 0.4); }
    else if (o === "condicion") { q.cardio = Math.ceil(N * 0.6); q.fuerza = 1; }
    else if (o === "flexibilidad") { q.flex = Math.ceil(N * 0.6); q.fuerza = 1; }
    else if (o === "tecnica") { q[TIPO[pick[0]]] = Math.max(1, N - 2); }
    else { q.fuerza = Math.ceil(N / 3); q.cardio = Math.ceil(N / 3); }
    var slots = [];
    ["fuerza", "cardio", "flex"].forEach(function (t) { for (var i = 0; i < q[t] && slots.length < N; i++) slots.push(t); });
    while (slots.length < N) slots.push(slots.length % 2 ? "flex" : "fuerza");
    if (o === "tecnica") slots = slots.map(function (t, i) { return i % 2 === 0 ? TIPO[pick[0]] : t; });
    /* alternate kinds so two hard days are not stuck together */
    var order = [], pools = { fuerza: [], cardio: [], flex: [] };
    slots.forEach(function (t) { pools[t].push(t); });
    while (order.length < N) ["fuerza", "cardio", "fuerza", "flex"].forEach(function (t) { if (order.length < N && pools[t].length) order.push(pools[t].pop()); else if (order.length < N && !pools[t].length) { var k = ["fuerza", "cardio", "flex"].filter(function (z) { return pools[z].length; })[0]; if (k) order.push(pools[k].pop()); } });
    var DEF = { fuerza: ["casa", "calistenia"], cardio: ["hiit", "casa", "correr"], flex: ["movilidad", "yoga"] };
    var used = {}, dias = [];
    order.forEach(function (t, i) {
      var mine = pick.filter(function (d) { return TIPO[d] === t; });
      var ds = (o === "tecnica" && TIPO[pick[0]] === t ? [pick[0]] : mine).concat(DEF[t]);
      var r = null;
      for (var k = 0; k < ds.length && !r; k++) {
        var c = B.rut.filter(function (x) { return x.d === ds[k] && puede(p, x, ev); });
        if (t === "cardio" && ev.bajo) c = c.filter(function (x) { return x.items.every(function (it) { var e = EX[it[0]]; return !e || e.imp < 2 || e.mod; }); });
        if (o) c.sort(function (a, b) { return (b.obj.indexOf(o) >= 0) - (a.obj.indexOf(o) >= 0) || (used[a.id] || 0) - (used[b.id] || 0) || b.nv - a.nv; });
        r = c[0] || null;
      }
      if (!r) r = RUT["casa-full-1"];
      used[r.id] = (used[r.id] || 0) + 1;
      var bl = [bloquesDe(r, ev)];
      if (r.min < mins - 12 && t !== "flex") bl.push(bloquesDe(RUT["mov-recuperacion"], ev));
      if (ev.grupo === "65" && t === "fuerza") bl.push(bloquesDe(RUT["mov-mayores"], ev));
      dias.push({ titulo: r.n, d: r.d, min: Math.min(mins + 10, r.min + (bl.length > 1 ? 12 : 0)), calentamiento: t === "flex" ? "2 min de respiración tranquila." : "5 a 8 min: movilidad diaria o caminar y trotar suave.",
        bloques: bl, cierre: t === "flex" ? "Termina con 2 min en relajación final." : "Estira 3 a 5 min o escucha la meditación de recuperación." });
    });
    var nm = p.nombre ? p.nombre.split(" ")[0] + ", " : "";
    return { v: 1, fuente: "reglas", creado: new Date().toISOString().slice(0, 10), nivel: ev.nivel, semanas: 4,
      resumen: nm + "este plan es para " + (OBJN[ev.obj] || "entrenar con constancia") + ", con " + N + " días por semana. Va en nivel " + ["", "básico", "intermedio", "avanzado"][ev.nivel] + (ev.bajo ? ", sin impacto" : "") + ".",
      avisos: avisos, dias: dias,
      progresion: ["Aprende los ejercicios. Termina cada serie con 2 o 3 repeticiones en reserva.",
        "Suma 1 o 2 repeticiones por serie, o 5 a 10 s en lo que va por tiempo.",
        "Suma una ronda o una serie en el bloque principal. Es la semana más fuerte.",
        "Descarga: una ronda o una serie menos y sin apretar. Al terminar, pide tu siguiente plan."] };
  }

  /* the blocks of a day as they go in week k (1 to 4): week 3 adds a round, week 4 takes one off */
  function semana(bloques, k) {
    return bloques.map(function (b, i) {
      var c = JSON.parse(JSON.stringify(b));
      if (c.rondas && c.formato === "circuito" && i === 0) { if (k === 3) c.rondas += 1; if (k === 4) c.rondas = Math.max(1, c.rondas - 1); }
      return c;
    });
  }

  window.HA_REGLAS = { evaluar: evaluar, generar: generar, semana: semana, TIPO: TIPO, OBJN: OBJN };
})();
