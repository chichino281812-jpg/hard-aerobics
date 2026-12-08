/* Hard Aerobics: detalle de una carrera con GPS (mapa de la ruta, cifras, altura y parciales).
   Lo usan el plan y /correr/. Una carrera R: { t: segundos, d: metros, splits: [seg por km], rest: seg del tramo final,
   est: metros estimados en línea recta, trk: [[lat, lng, seg, altura|null, metros], ...] } */
(function () {
  var LEAF_JS = "https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min.js";
  var LEAF_CSS = "https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min.css";
  var CSS = [
    ".rx { display: flex; flex-direction: column; gap: 18px; min-width: 0; }",
    ".rx-map { position: relative; height: 300px; border-radius: 22px; overflow: hidden; background: var(--surface); box-shadow: inset 0 0 0 1px var(--line); isolation: isolate; }",
    ".rx-map > svg { position: absolute; inset: 0; width: 100%; height: 100%; }",
    ".rx-map .leaflet-container { position: absolute; inset: 0; background: var(--surface); font: inherit; }",
    ".rx-map .leaflet-tile-pane { filter: grayscale(1) contrast(1.04); }",
    "@media (prefers-color-scheme: dark) { .rx-map .leaflet-tile-pane { filter: grayscale(1) invert(1) contrast(0.92) brightness(0.9); } }",
    ".rx-map .leaflet-control-attribution { font-size: 10px; }",
    ".rx-kmi { display: flex; align-items: center; justify-content: center; width: 22px; height: 22px; border-radius: 50%; background: var(--slab); color: var(--on-slab); font: 700 11px/1 var(--font-body); font-variant-numeric: tabular-nums; box-shadow: 0 0 0 2px var(--on-slab); }",
    ".rx-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px; }",
    ".rx-grid div { background: var(--slab); color: var(--on-slab); border-radius: 18px; padding: 14px 12px 13px; display: flex; flex-direction: column; gap: 6px; min-width: 0; }",
    ".rx-grid b { font-family: var(--font-wide); font-stretch: 112%; font-weight: 500; font-size: 24px; line-height: 1; letter-spacing: -0.04em; font-variant-numeric: tabular-nums; white-space: nowrap; }",
    ".rx-grid div.hot b { color: var(--run); }",
    ".rx-grid span { font-size: 12px; opacity: 0.66; }",
    ".rx-sec { display: flex; flex-direction: column; gap: 10px; min-width: 0; }",
    ".rx-h { display: flex; justify-content: space-between; align-items: baseline; gap: 12px; font-size: 14px; font-weight: 500; color: var(--muted); }",
    ".rx-h b { color: var(--ink); font-weight: 600; font-variant-numeric: tabular-nums; }",
    ".rx-elev svg { display: block; width: 100%; height: 110px; }",
    ".rx-axis { display: flex; justify-content: space-between; font-size: 12px; color: var(--muted); font-variant-numeric: tabular-nums; }",
    ".rx-splits { list-style: none; margin: 0; padding: 0; display: flex; flex-direction: column; gap: 7px; }",
    ".rx-splits li { display: grid; grid-template-columns: 64px 1fr 64px; align-items: center; gap: 10px; font-size: 14px; font-variant-numeric: tabular-nums; }",
    ".rx-splits i { display: block; height: 12px; border-radius: 999px; background: var(--line); overflow: hidden; }",
    ".rx-splits s { display: block; height: 100%; border-radius: inherit; background: var(--ink); text-decoration: none; }",
    ".rx-splits li.best s { background: var(--run); }",
    ".rx-splits li.best span { color: var(--accent-text); font-weight: 600; }",
    ".rx-splits b { text-align: right; font-weight: 600; }",
    ".rx-note { font-size: 13px; color: var(--muted); max-width: 60ch; }"
  ].join("\n");

  function injectCss() {
    if (document.getElementById("rx-css")) return;
    var st = document.createElement("style");
    st.id = "rx-css";
    st.textContent = CSS;
    document.head.appendChild(st);
  }
  var leafP = null;
  function leaflet() {
    if (window.L && window.L.map) return Promise.resolve(window.L);
    if (leafP) return leafP;
    leafP = new Promise(function (ok, no) {
      var l = document.createElement("link");
      l.rel = "stylesheet"; l.href = LEAF_CSS;
      document.head.appendChild(l);
      var s = document.createElement("script");
      s.src = LEAF_JS;
      s.onload = function () { if (window.L && window.L.map) ok(window.L); else { leafP = null; no(new Error("leaflet")); } };
      s.onerror = function () { leafP = null; no(new Error("leaflet")); };
      document.head.appendChild(s);
    });
    return leafP;
  }

  function el(tag, cls, text) { var n = document.createElement(tag); if (cls) n.className = cls; if (text != null) n.textContent = text; return n; }
  function mmss(s) {
    s = Math.max(0, Math.round(s));
    var h = Math.floor(s / 3600), m = Math.floor(s % 3600 / 60), x = s % 60;
    return (h ? h + ":" + String(m + 100).slice(1) : m) + ":" + String(x + 100).slice(1);
  }
  function paceStr(spk) { return spk > 0 && isFinite(spk) && spk < 1800 ? mmss(spk) : "–:––"; }
  function cssVar(name, fb) { var v = getComputedStyle(document.documentElement).getPropertyValue(name); return (v && v.trim()) || fb; }
  function n0(x) { return Math.round(x).toLocaleString("es-MX"); }

  /* ---------- numbers ---------- */
  function altSeries(trk) {
    var pts = (trk || []).filter(function (p) { return p[3] != null && isFinite(p[3]); });
    if (pts.length < 5) return null;
    var sm = pts.map(function (p, i) {   // moving average over 5 points: GPS height jumps a few meters on its own
      var a = Math.max(0, i - 2), b = Math.min(pts.length - 1, i + 2), sum = 0;
      for (var k = a; k <= b; k++) sum += pts[k][3];
      return [p[4], sum / (b - a + 1)];
    });
    return sm;
  }
  function metrics(R) {
    var out = { d: R.d || 0, t: R.t || 0, pace: R.d > 60 ? R.t / R.d * 1000 : 0, best: 0, bestKm: 0, up: null, down: null, min: null, max: null };
    (R.splits || []).forEach(function (s, i) { if (s > 0 && (!out.best || s < out.best)) { out.best = s; out.bestKm = i + 1; } });
    var sm = altSeries(R.trk);
    if (sm) {
      var ref = sm[0][1], up = 0, down = 0, mn = Infinity, mx = -Infinity;
      sm.forEach(function (p) {
        var v = p[1];
        if (v < mn) mn = v;
        if (v > mx) mx = v;
        if (v - ref >= 3) { up += v - ref; ref = v; } else if (ref - v >= 3) { down += ref - v; ref = v; }
      });
      out.up = Math.round(up); out.down = Math.round(down); out.min = Math.round(mn); out.max = Math.round(mx);
    }
    return out;
  }

  /* ---------- route drawn without a map (always works, even offline) ---------- */
  function routeSvg(trk) {
    var NS = "http://www.w3.org/2000/svg", svg = document.createElementNS(NS, "svg");
    var la0 = trk[0][0], k = Math.cos(la0 * Math.PI / 180);
    var xs = trk.map(function (p) { return p[1] * k; }), ys = trk.map(function (p) { return -p[0]; });
    var x0 = Math.min.apply(null, xs), x1 = Math.max.apply(null, xs), y0 = Math.min.apply(null, ys), y1 = Math.max.apply(null, ys);
    var W = 600, H = 300, pad = 28, sc = Math.min((W - 2 * pad) / Math.max(x1 - x0, 1e-9), (H - 2 * pad) / Math.max(y1 - y0, 1e-9));
    var ox = (W - (x1 - x0) * sc) / 2, oy = (H - (y1 - y0) * sc) / 2;
    function P(i) { return [(xs[i] - x0) * sc + ox, (ys[i] - y0) * sc + oy]; }
    svg.setAttribute("viewBox", "0 0 " + W + " " + H);
    svg.setAttribute("preserveAspectRatio", "xMidYMid meet");
    svg.setAttribute("aria-hidden", "true");
    var d = trk.map(function (p, i) { var q = P(i); return (i ? "L" : "M") + q[0].toFixed(1) + " " + q[1].toFixed(1); }).join("");
    var pl = document.createElementNS(NS, "path");
    pl.setAttribute("d", d); pl.setAttribute("fill", "none"); pl.setAttribute("stroke", "var(--run)");
    pl.setAttribute("stroke-width", "5"); pl.setAttribute("stroke-linecap", "round"); pl.setAttribute("stroke-linejoin", "round");
    svg.appendChild(pl);
    [[0, "var(--ink)"], [trk.length - 1, "var(--run)"]].forEach(function (e) {
      var q = P(e[0]), c = document.createElementNS(NS, "circle");
      c.setAttribute("cx", q[0]); c.setAttribute("cy", q[1]); c.setAttribute("r", "8");
      c.setAttribute("fill", e[1]); c.setAttribute("stroke", "var(--surface)"); c.setAttribute("stroke-width", "3");
      svg.appendChild(c);
    });
    return svg;
  }
  function kmPoints(trk) {   // where each full kilometer falls on the route
    var out = [], next = 1000;
    for (var i = 1; i < trk.length; i++) {
      var a = trk[i - 1], b = trk[i];
      while (b[4] >= next && a[4] < next) {
        var f = (next - a[4]) / Math.max(1e-6, b[4] - a[4]);
        out.push([a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, next / 1000]);
        next += 1000;
      }
    }
    return out;
  }
  function drawMap(box, trk) {
    leaflet().then(function (L) {
      if (!box.isConnected) return;
      var host = el("div");
      box.appendChild(host);
      var map = L.map(host, { zoomControl: false, scrollWheelZoom: false, attributionControl: true });
      map.attributionControl.setPrefix(false);
      L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", { maxZoom: 19, attribution: "© OpenStreetMap" }).addTo(map);
      var ll = trk.map(function (p) { return [p[0], p[1]]; });
      var run = cssVar("--run", "#ff5a00"), ink = cssVar("--ink", "#0a0a0a"), surf = cssVar("--surface", "#ffffff");
      L.polyline(ll, { color: surf, weight: 9, opacity: 0.9, lineCap: "round", lineJoin: "round" }).addTo(map);
      var line = L.polyline(ll, { color: run, weight: 5, lineCap: "round", lineJoin: "round" }).addTo(map);
      kmPoints(trk).forEach(function (k) {
        L.marker([k[0], k[1]], { icon: L.divIcon({ className: "", html: '<span class="rx-kmi">' + k[2] + "</span>", iconSize: [22, 22], iconAnchor: [11, 11] }), keyboard: false, interactive: false }).addTo(map);
      });
      L.circleMarker(ll[0], { radius: 8, color: surf, weight: 3, fillColor: ink, fillOpacity: 1 }).addTo(map);
      L.circleMarker(ll[ll.length - 1], { radius: 8, color: surf, weight: 3, fillColor: run, fillOpacity: 1 }).addTo(map);
      map.fitBounds(line.getBounds(), { padding: [28, 28] });
      var svg = box.querySelector(":scope > svg");
      if (svg) svg.style.visibility = "hidden";
      setTimeout(function () { map.invalidateSize(); map.fitBounds(line.getBounds(), { padding: [28, 28] }); }, 200);
    }, function () { /* sin internet para el mapa: se queda la ruta dibujada */ });
  }

  function elevChart(sm) {
    var NS = "http://www.w3.org/2000/svg", svg = document.createElementNS(NS, "svg");
    var W = 600, H = 110, dMax = sm[sm.length - 1][0] || 1, lo = Infinity, hi = -Infinity;
    sm.forEach(function (p) { if (p[1] < lo) lo = p[1]; if (p[1] > hi) hi = p[1]; });
    var span = Math.max(hi - lo, 12), mid = (hi + lo) / 2;   // a flat run stays flat instead of filling the chart with noise
    lo = mid - span / 2; hi = mid + span / 2;
    function X(d) { return d / dMax * W; }
    function Y(a) { return 8 + (1 - (a - lo) / (hi - lo)) * (H - 16); }
    var top = sm.map(function (p, i) { return (i ? "L" : "M") + X(p[0]).toFixed(1) + " " + Y(p[1]).toFixed(1); }).join("");
    var area = document.createElementNS(NS, "path");
    area.setAttribute("d", top + "L" + W + " " + H + "L0 " + H + "Z");
    area.setAttribute("fill", "var(--run-soft)");
    svg.appendChild(area);
    var line = document.createElementNS(NS, "path");
    line.setAttribute("d", top); line.setAttribute("fill", "none"); line.setAttribute("stroke", "var(--run)");
    line.setAttribute("stroke-width", "2.5"); line.setAttribute("vector-effect", "non-scaling-stroke"); line.setAttribute("stroke-linejoin", "round");
    svg.appendChild(line);
    svg.setAttribute("viewBox", "0 0 " + W + " " + H);
    svg.setAttribute("preserveAspectRatio", "none");
    svg.setAttribute("aria-hidden", "true");
    return svg;
  }

  /* ---------- the whole detail ---------- */
  function render(box, R) {
    injectCss();
    box.textContent = "";
    var M = metrics(R), wrap = el("div", "rx");
    var trk = Array.isArray(R.trk) ? R.trk.filter(function (p) { return Array.isArray(p) && isFinite(p[0]) && isFinite(p[1]); }) : [];

    if (trk.length >= 2) {
      var mp = el("div", "rx-map");
      mp.setAttribute("role", "img");
      mp.setAttribute("aria-label", "Mapa de la ruta: " + (M.d / 1000).toFixed(2) + " km");
      mp.appendChild(routeSvg(trk));
      wrap.appendChild(mp);
      drawMap(mp, trk);
    }

    var g = el("div", "rx-grid");
    function cell(v, l, hot) { var c = el("div", hot ? "hot" : ""); c.appendChild(el("b", "", v)); c.appendChild(el("span", "", l)); g.appendChild(c); }
    cell((M.d / 1000).toFixed(2), "kilómetros", true);
    cell(mmss(M.t), "tiempo");
    cell(paceStr(M.pace), "ritmo medio /km");
    cell(M.best ? mmss(M.best) : "–:––", M.best ? "mejor km (km " + M.bestKm + ")" : "mejor km");
    cell(M.up != null ? "+" + n0(M.up) + " m" : "—", "subida");
    cell(M.max != null ? n0(M.max) + " m" : "—", "altura máx.");
    wrap.appendChild(g);

    var sm = altSeries(trk);
    if (sm) {
      var es = el("div", "rx-sec rx-elev"), h = el("div", "rx-h");
      h.appendChild(el("span", "", "Altura"));
      var hb = el("span", "");
      hb.appendChild(el("b", "", "+" + n0(M.up) + " m"));
      hb.appendChild(document.createTextNode(" · −" + n0(M.down) + " m · " + n0(M.min) + " a " + n0(M.max) + " m"));
      h.appendChild(hb);
      es.appendChild(h);
      es.appendChild(elevChart(sm));
      var ax = el("div", "rx-axis");
      ax.appendChild(el("span", "", "0 km"));
      ax.appendChild(el("span", "", (sm[sm.length - 1][0] / 1000).toFixed(1) + " km"));
      es.appendChild(ax);
      wrap.appendChild(es);
    }

    var sp = (R.splits || []).filter(function (x) { return x > 0; });
    var restD = (R.d || 0) - sp.length * 1000, rows = sp.map(function (s, i) { return { n: "Km " + (i + 1), p: s, t: s }; });
    if (restD > 50 && R.rest > 0) rows.push({ n: (restD / 1000).toFixed(2) + " km", p: R.rest / restD * 1000, t: R.rest });
    if (rows.length) {
      var ss = el("div", "rx-sec"), hh = el("div", "rx-h");
      hh.appendChild(el("span", "", "Ritmo por kilómetro"));
      ss.appendChild(hh);
      var lo2 = Math.min.apply(null, rows.map(function (r) { return r.p; })), hi2 = Math.max.apply(null, rows.map(function (r) { return r.p; }));
      var ol = el("ol", "rx-splits");
      rows.forEach(function (r, i) {
        var li = el("li", i < sp.length && sp[i] === M.best && sp.length > 1 ? "best" : "");
        li.appendChild(el("span", "", r.n));
        var bar = el("i"), fill = el("s");
        fill.style.width = (hi2 > lo2 ? 35 + 65 * (hi2 - r.p) / (hi2 - lo2) : 100).toFixed(1) + "%";
        bar.appendChild(fill);
        li.appendChild(bar);
        li.appendChild(el("b", "", paceStr(r.p)));
        ol.appendChild(li);
      });
      ss.appendChild(ol);
      ss.appendChild(el("p", "rx-note", "Ritmo de cada kilómetro, en minutos por km. La barra más larga es la más rápida."));
      wrap.appendChild(ss);
    }

    var notes = [];
    if (trk.length < 2) notes.push(R.d >= 60 ? "Esta carrera se guardó sin la ruta." : "No hubo señal de GPS suficiente para dibujar la ruta.");
    if (trk.length >= 2 && !sm) notes.push("Tu teléfono no dio la altura en esta carrera.");
    if (sm) notes.push("La altura viene del GPS del teléfono y puede variar unos metros.");
    if (R.est > 30) notes.push("Incluye " + n0(R.est) + " m calculados en línea recta, de ratos con la pantalla bloqueada o sin señal.");
    if (notes.length) wrap.appendChild(el("p", "rx-note", notes.join(" ")));
    box.appendChild(wrap);
    return M;
  }

  window.haRuta = { render: render, metrics: metrics, leaflet: leaflet };
})();
