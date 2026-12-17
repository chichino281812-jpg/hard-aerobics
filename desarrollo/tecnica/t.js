const C = require('/home/claude/app/js/pose-coach.js');
for (const [file, ej] of [['squat','sentadilla'],['pushup','lagartija'],['pullup','dominada']]) {
  const d = require('./' + file + '.json');
  const A = new C.Analisis(ej, { aspect: d.w / d.h, estatura: 170 });
  d.f.forEach(([t, lm]) => A.push(t, lm));
  const r = A.fin();
  console.log(file, ej, 'reps', r.reps, 'prom', r.prom, r.letra, 'perdida', r.perdida, 'escala', A.escala.toFixed(2));
  A.reps.forEach(x => console.log('  #' + x.n, (x.t0/1000).toFixed(1) + '-' + (x.t1/1000).toFixed(1) + 's', 'rom', x.rom, 'ecc', x.tEcc, 'con', x.tCon, 'vel', x.vel, 'perd', x.perdida, 'score', x.score, x.fallas.join(','), JSON.stringify(x.datos)));
  // signal summary
  const s = A.frames.map(f => Math.round(f.s)); console.log('  sig every 5:', s.filter((_, i) => i % 6 == 0).join(' '));
}
