/* Hard Aerobics: tarjeta en la pantalla bloqueada (Media Session).
   Mientras suena la guía o la música, iOS y Android muestran esta tarjeta con el logo, la sesión,
   la fase y los botones. Una página web no puede poner widgets; esto es lo que sí se puede. */
(function () {
  "use strict";
  var ok = !!(navigator.mediaSession && window.MediaMetadata), last = "", acts = {};
  function art() {
    var b = new URL(document.currentScript ? document.currentScript.src : location.href, location.href);
    return [192, 512].map(function (n) { return { src: new URL("../icon-" + n + ".png", b).href, sizes: n + "x" + n, type: "image/png" }; });
  }
  var ART = (function () { try { return art(); } catch (e) { return []; } })();
  function set(title, sub, album, playing) {
    if (!ok) return;
    try {
      var key = title + "|" + sub + "|" + album;
      if (key !== last) { navigator.mediaSession.metadata = new window.MediaMetadata({ title: title, artist: sub || "Hard Aerobics", album: album || "Hard Aerobics", artwork: ART }); last = key; }
      navigator.mediaSession.playbackState = playing === false ? "paused" : "playing";
    } catch (e) {}
  }
  // handlers: { play, pause, next, prev, stop } — los que no vengan se quitan de la tarjeta
  function on(h) {
    if (!ok) return;
    [["play", "play"], ["pause", "pause"], ["nexttrack", "next"], ["previoustrack", "prev"], ["stop", "stop"]].forEach(function (p) {
      var fn = h && h[p[1]];
      if (acts[p[0]] === fn) return;
      acts[p[0]] = fn;
      try { navigator.mediaSession.setActionHandler(p[0], fn ? function () { fn(); } : null); } catch (e) {}
    });
  }
  function clear() {
    if (!ok) return;
    on({});
    try { navigator.mediaSession.metadata = null; navigator.mediaSession.playbackState = "none"; } catch (e) {}
    last = "";
  }
  window.HA_LOCK = { set: set, on: on, clear: clear, ok: ok };
})();
