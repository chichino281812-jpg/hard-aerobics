/* Hard Aerobics: cuenta y datos.
   Las páginas de la app se escribieron para la base de datos de Claude (window.claude.use("db")
   y use("user")). Este archivo da esa misma forma sobre Supabase: una tabla `docs` con una fila
   por documento (ruta + JSON), protegida para que cada persona solo lea y escriba lo suyo.
   Se entra con correo y contraseña (el correo se confirma una vez); la sesión se queda guardada
   en el teléfono. Con data-gate="off" la página no pide entrar: usa la cuenta solo si ya hay sesión. */
(function () {
  "use strict";
  var SB_URL = "https://xhtirbsqivfyzzsfpiyq.supabase.co", SB_KEY = "sb_publishable_pVsYaMPAp4-U5un5A92EUw_4aWeI7bZ";
  var me = document.currentScript;
  var GATE = !(me && me.getAttribute("data-gate") === "off");
  /* Google sign-in: the web client from the Google Cloud project "Hard Aerobics". Empty = button hidden. */
  var GOOGLE_CLIENT_ID = "1064322679022-treuuirtak02adhq20rar6oafev3v3vj.apps.googleusercontent.com";
  /* Inside the iPhone app the page lives in a WKWebView, where Google does not allow its sign-in window.
     There our own button asks the app to open Safari at /entrar-app/, and the app brings the credential
     back through haCuenta.google (see desarrollo/APP-IOS.md). */
  var NAT = (function () { try { return window.webkit.messageHandlers.ha || null; } catch (e) { return null; } })();
  var APP_ROOT = (function () { try { return new URL("../", document.currentScript.src).href; } catch (e) { return location.origin + "/"; } })();
  var sb = window.supabase.createClient(SB_URL, SB_KEY, {
    /* lock: run auth steps directly. The browser lock Supabase uses by default can stay stuck on iPhone
       when the page comes back from the background, and then nothing loads. */
    auth: { persistSession: true, autoRefreshToken: true, detectSessionInUrl: true, storageKey: "ha-auth", lock: function (name, timeout, fn) { return fn(); } }
  });

  var session = null, waiters = [], checked = false;
  function setSession(s) {
    session = s || null;
    if (session) { var w = waiters; waiters = []; w.forEach(function (f) { f(); }); }
  }
  function whenReady() { return session ? Promise.resolve() : new Promise(function (ok) { waiters.push(ok); }); }

  /* ---------- documents ---------- */
  function rel(p) { var m = /^data\/users\/[^/]+\/(.+)$/.exec(p); return m ? m[1] : p; }
  function likeEsc(s) { return s.replace(/[\\%_]/g, function (c) { return "\\" + c; }); }
  var cache = {}, listeners = {};
  function emit(coll) {
    var m = cache[coll] || {};
    var docs = Object.keys(m).map(function (id) { var v = m[id]; return { id: id, data: function () { return v; } }; });
    (listeners[coll] || []).forEach(function (l) { try { l.fn({ docs: docs, metadata: { fromCache: false } }); } catch (e) { if (window.console) console.error(e); } });
  }
  /* a request that hangs (weak signal, the phone waking up) is cut at 15 s and tried again, up to three times */
  function wait(ms) { return new Promise(function (ok) { setTimeout(ok, ms); }); }
  function query(make, tries) {
    tries = tries || 0;
    var ac = typeof AbortController === "function" ? new AbortController() : null, tm = null;
    var q = make();
    if (ac && q.abortSignal) q = q.abortSignal(ac.signal);
    var cut = new Promise(function (ok, no) { tm = setTimeout(function () { if (ac) ac.abort(); no(new Error("timeout")); }, 15000); });
    return Promise.race([Promise.resolve(q), cut]).then(function (r) {
      clearTimeout(tm);
      if (r && r.error) throw r.error;
      return r;
    }, function (e) { clearTimeout(tm); throw e; }).catch(function (e) {
      if (tries >= 2 || (e && e.status >= 400 && e.status < 500)) throw e;
      return wait(tries ? 3000 : 1000).then(function () { return query(make, tries + 1); });
    });
  }
  function load(coll) {
    var out = {}, from = 0, size = 1000;
    function page() {
      return query(function () { return sb.from("docs").select("path,data").like("path", likeEsc(coll) + "/%").order("path").range(from, from + size - 1); }).then(function (r) {
        r.data.forEach(function (row) {
          var id = row.path.slice(coll.length + 1);
          if (id && id.indexOf("/") < 0) out[id] = row.data;
        });
        if (r.data.length === size) { from += size; return page(); }
      });
    }
    return page().then(function () { cache[coll] = out; emit(coll); });
  }
  function fail(coll, e) { (listeners[coll] || []).forEach(function (l) { if (l.err) try { l.err(e); } catch (x) {} }); }
  function refreshAll() {
    return Promise.all(Object.keys(listeners).map(function (c) { return load(c).catch(function (e) { fail(c, e); throw e; }); }));
  }
  function quietRefresh() { if (session) refreshAll().catch(function () {}); }
  document.addEventListener("visibilitychange", function () { if (!document.hidden) quietRefresh(); });
  window.addEventListener("online", quietRefresh);
  window.addEventListener("pageshow", function (e) { if (e.persisted) quietRefresh(); });

  var db = {
    collection: function (p) {
      var coll = rel(p);
      return {
        onSnapshot: function (fn, err) {
          var l = { fn: fn, err: err };
          (listeners[coll] = listeners[coll] || []).push(l);
          if (cache[coll]) emit(coll); else load(coll).catch(function (e) { fail(coll, e); });
          return function () { listeners[coll] = (listeners[coll] || []).filter(function (x) { return x !== l; }); };
        },
        get: function () {
          return load(coll).then(function () {
            var m = cache[coll] || {};
            return { docs: Object.keys(m).map(function (id) { var v = m[id]; return { id: id, data: function () { return v; } }; }) };
          });
        }
      };
    },
    doc: function (p) {
      var path = rel(p), i = path.lastIndexOf("/"), coll = path.slice(0, i), id = path.slice(i + 1);
      return {
        set: function (data) {
          var clean = JSON.parse(JSON.stringify(data == null ? {} : data));
          return sb.from("docs").upsert({ user_id: session.user.id, path: path, data: clean, updated_at: new Date().toISOString() }, { onConflict: "user_id,path" }).then(function (r) {
            if (r.error) throw r.error;
            (cache[coll] = cache[coll] || {})[id] = clean;
            emit(coll);
          });
        },
        delete: function () {
          return sb.from("docs").delete().eq("path", path).then(function (r) {
            if (r.error) throw r.error;
            if (cache[coll]) { delete cache[coll][id]; emit(coll); }
          });
        },
        get: function () {
          return sb.from("docs").select("data").eq("path", path).maybeSingle().then(function (r) {
            if (r.error) throw r.error;
            var v = r.data ? r.data.data : null;
            return { id: id, exists: !!r.data, data: function () { return v; } };
          });
        }
      };
    }
  };

  var user = {
    id: function () { return Promise.resolve(session ? session.user.id : null); },
    me: function () { return Promise.resolve(session ? { id: session.user.id, email: session.user.email } : null); },
    isOwner: function () { return Promise.resolve(true); },
    canEdit: function () { return Promise.resolve(true); },
    profiles: function (ids) {
      var o = {}, md = (session && session.user.user_metadata) || {};
      (ids || []).forEach(function (i) { o[i] = { id: i, name: i === (session && session.user.id) ? String(md.full_name || md.name || "") : "" }; });
      return Promise.resolve(o);
    }
  };

  window.claude = {
    use: function (name) {
      if (!GATE && checked && !session) return Promise.resolve(null);
      return whenReady().then(function () { return name === "db" ? db : name === "user" ? user : null; });
    }
  };
  window.haCuenta = {
    reload: function () { return session ? refreshAll() : Promise.reject(new Error("sin sesión")); },
    ready: function () { return !!session; },
    email: function () { return session ? session.user.email : ""; },
    whenChecked: function () { return checkedP; },
    db: db,
    /* calls a Supabase Edge Function with this person's session (Mi plan uses it for the AI plan) */
    fn: function (name, body) { return sb.functions.invoke(name, { body: body }).then(function (r) { if (r.error) { var e = r.error; return (e.context && e.context.json ? e.context.json() : Promise.reject(e)).then(function (j) { var x = new Error((j && j.error) || e.message); x.code = j && j.error; throw x; }, function () { throw e; }); } return r.data; }); },
    salir: function () { return sb.auth.signOut().then(function () { location.reload(); }); },
    /* the iPhone app calls this with the Google credential and the nonce that /entrar-app/ used */
    google: function (token, nonce) { return googleEnter(token, nonce); }
  };

  var checkedP = sb.auth.getSession().then(function (r) {
    checked = true;
    setSession(r.data && r.data.session);
    if (!session && GATE) showGate();
    if (!session && !GATE) { var w = waiters; waiters = []; }
    return !!session;
  });
  sb.auth.onAuthStateChange(function (ev, s) {
    if (ev === "SIGNED_OUT") { session = null; return; }
    if (ev === "PASSWORD_RECOVERY") { setSession(s); showGate(true); return; }
    if (s && !(gate && mode === "new")) { setSession(s); hideGate(); }
  });

  /* ---------- sign-in screen ---------- */
  var gate = null, mode = "in";
  function hideGate() { if (gate) { gate.remove(); gate = null; document.documentElement.classList.remove("ha-locked"); } }
  /* "Continuar con Google": Google's own button gives an ID token, Supabase checks it against GOOGLE_CLIENT_ID.
     No client secret is involved, and Google shows hardaerobics.club as the site asking. */
  var gsiP = null;
  function gsi() {
    if (window.google && google.accounts && google.accounts.id) return Promise.resolve(google.accounts.id);
    if (gsiP) return gsiP;
    gsiP = new Promise(function (ok, no) {
      var s = document.createElement("script");
      s.src = "https://accounts.google.com/gsi/client"; s.async = true;
      s.onload = function () { if (window.google && google.accounts && google.accounts.id) ok(google.accounts.id); else { gsiP = null; no(new Error("gsi")); } };
      s.onerror = function () { gsiP = null; no(new Error("gsi")); };
      document.head.appendChild(s);
    });
    return gsiP;
  }
  function hex(buf) { return Array.prototype.map.call(new Uint8Array(buf), function (b) { return (b + 256).toString(16).slice(1); }).join(""); }
  var gateSay = null;
  function googleEnter(token, nonce) {
    function say(t, k) { if (gateSay) gateSay(t, k); }
    say("Entrando con Google…");
    return sb.auth.signInWithIdToken({ provider: "google", token: token, nonce: nonce }).then(function (r) {
      if (r.error) {
        var m = String(r.error.message || "").toLowerCase();
        say(m.indexOf("not enabled") >= 0 || m.indexOf("unsupported") >= 0 ? "La entrada con Google todavía no está activada. Por ahora entra con tu correo." : "No se pudo entrar con Google: " + (r.error.message || "inténtalo otra vez") + ".", "bad");
        return false;
      }
      if (r.data && r.data.session) setSession(r.data.session);
      hideGate();
      if (GATE && !document.querySelector(".wrap")) location.reload();
      return true;
    }, function () { say("No se pudo entrar con Google. Revisa tu conexión e inténtalo otra vez.", "bad"); return false; });
  }
  function appGoogleButton(box, say) {
    var b = document.createElement("button");
    b.type = "button"; b.className = "ha-gapp"; b.textContent = "Continuar con Google";
    b.addEventListener("click", function () {
      say("Se abre Safari para que elijas tu cuenta de Google. Al terminar vuelves aquí.");
      try { NAT.postMessage({ tipo: "google.entrar", datos: {} }); } catch (e) { say("No se pudo abrir Google. Entra con tu correo.", "bad"); }
    });
    box.textContent = "";
    box.appendChild(b);
  }
  function googleButton(box, say) {
    var raw = "";
    function arm(id) {
      var r = new Uint8Array(24); crypto.getRandomValues(r); raw = hex(r.buffer);
      return crypto.subtle.digest("SHA-256", new TextEncoder().encode(raw)).then(function (h) {
        id.initialize({ client_id: GOOGLE_CLIENT_ID, callback: onCred, nonce: hex(h), ux_mode: "popup", itp_support: true, use_fedcm_for_button: true, context: "signin" });
        box.textContent = "";
        var dark = window.matchMedia && matchMedia("(prefers-color-scheme: dark)").matches;
        id.renderButton(box, { type: "standard", theme: dark ? "filled_black" : "outline", size: "large", shape: "pill", text: "continue_with", logo_alignment: "left", width: Math.min(400, Math.max(240, box.clientWidth || 320)), locale: "es-419" });
      });
    }
    function onCred(resp) {
      if (!resp || !resp.credential) { say("Google no regresó tu cuenta. Inténtalo otra vez.", "bad"); return; }
      say("Entrando con Google…");
      sb.auth.signInWithIdToken({ provider: "google", token: resp.credential, nonce: raw }).then(function (r) {
        if (r.error) {
          var m = String(r.error.message || "").toLowerCase();
          say(m.indexOf("not enabled") >= 0 || m.indexOf("unsupported") >= 0 ? "La entrada con Google todavía no está activada. Por ahora entra con tu correo." : "No se pudo entrar con Google: " + (r.error.message || "inténtalo otra vez") + ".", "bad");
          gsi().then(arm).catch(function () {});
          return;
        }
        if (r.data && r.data.session) setSession(r.data.session);
        hideGate();
        if (GATE && !document.querySelector(".wrap")) location.reload();
      });
    }
    gsi().then(arm).catch(function () { box.parentNode && (box.parentNode.hidden = true); });
  }
  function showGate(recovery) {
    if (gate) gate.remove();
    if (!document.getElementById("ha-gate-css")) {
      var css = document.createElement("style");
      css.id = "ha-gate-css";
      css.textContent =
        "html.ha-locked body > *:not(.ha-gate){visibility:hidden}" +
        ".ha-gate{position:fixed;inset:0;z-index:50;background:var(--bg,#f2f1ed);color:var(--ink,#0a0a0a);overflow:auto;display:flex;justify-content:center}" +
        ".ha-in{width:100%;max-width:440px;padding:calc(40px + env(safe-area-inset-top,0px)) 24px 40px;display:flex;flex-direction:column;gap:20px}" +
        ".ha-in .logo{width:min(90%,330px);height:auto;color:var(--ink,#0a0a0a);overflow:visible;display:block}" +
        ".ha-in h2{font-family:var(--font-wide,Archivo,Arial,sans-serif);font-stretch:125%;font-weight:600;font-size:30px;line-height:1.02;letter-spacing:-0.04em;margin:18px 0 0}" +
        ".ha-in p{margin:0;font-size:15.5px;line-height:1.45;color:var(--muted,#6b6963)}" +
        ".ha-in form{display:flex;flex-direction:column;gap:12px}" +
        ".ha-in label{font-size:14px;color:var(--muted,#6b6963);display:flex;flex-direction:column;gap:6px}" +
        ".ha-in input{font:inherit;font-size:17px;font-weight:600;color:var(--ink,#0a0a0a);background:var(--surface,#fff);border:1px solid transparent;border-radius:14px;padding:12px 16px;min-height:54px}" +
        ".ha-in input:focus{border-color:var(--ink,#0a0a0a);outline:0}" +
        ".ha-go{font:inherit;font-size:17px;font-weight:600;text-align:left;min-height:72px;margin-top:6px;padding:8px 8px 8px 26px;border:0;border-radius:999px;background:var(--ink,#0a0a0a);color:var(--bg,#f2f1ed);cursor:pointer;display:flex;align-items:center;justify-content:space-between;gap:14px}" +
        ".ha-go::after{content:'';flex:none;width:56px;height:56px;border-radius:50%;background:radial-gradient(circle at 63% 40%,var(--ink,#0a0a0a) 0 30%,transparent 33%),#ff5a00;box-shadow:0 0 20px 1px rgba(255,90,0,.7)}" +
        ".ha-go:disabled{opacity:.5}" +
        ".ha-links{display:flex;flex-wrap:wrap;gap:4px 22px}" +
        ".ha-link{font:inherit;font-size:15px;font-weight:600;color:var(--ink,#0a0a0a);background:none;border:0;padding:0;text-decoration:underline;text-underline-offset:3px;cursor:pointer;min-height:40px}" +
        ".ha-google{display:flex;flex-direction:column;gap:14px;align-items:stretch}.ha-google[hidden]{display:none}.ha-gbtn{min-height:44px;display:flex;justify-content:center}" +
        ".ha-gapp{font:inherit;font-size:16px;font-weight:600;width:100%;min-height:54px;border-radius:999px;border:1px solid var(--ink,#0a0a0a);background:var(--surface,#fff);color:var(--ink,#0a0a0a);cursor:pointer}" +
        ".ha-or{display:flex;align-items:center;gap:12px;font-size:13.5px;color:var(--muted,#6b6963)}.ha-or::before,.ha-or::after{content:'';flex:1;height:1px;background:var(--line,#dddbd5)}" +
        ".ha-legal{font-size:13px!important;color:var(--muted,#6b6963)}.ha-legal a{color:inherit;text-underline-offset:3px}" +
        ".ha-msg{font-size:14.5px;line-height:1.45;color:var(--muted,#6b6963)}.ha-msg.bad{color:var(--bad,#b3261e);font-weight:600}.ha-msg.ok{color:var(--ink,#0a0a0a);font-weight:600}";
      document.head.appendChild(css);
    }
    document.documentElement.classList.add("ha-locked");
    gate = document.createElement("div");
    gate.className = "ha-gate";
    var inner = document.createElement("div");
    inner.className = "ha-in";
    gate.appendChild(inner);
    var logo = document.querySelector(".logo");
    if (logo) inner.appendChild(logo.cloneNode(true));
    function el(t, c, x) { var n = document.createElement(t); if (c) n.className = c; if (x != null) n.textContent = x; return n; }
    var h = el("h2"), lead = el("p");
    var f = el("form"), lE = el("label", "", "Correo"), em = el("input"), lP = el("label", "", "Contraseña"), pw = el("input");
    em.type = "email"; em.id = "ha-email"; em.name = "email"; em.autocomplete = "username"; em.inputMode = "email"; em.placeholder = "tu@correo.com";
    try { em.value = localStorage.getItem("ha-email") || ""; } catch (e) {}
    pw.type = "password"; pw.id = "ha-pass"; pw.name = "password"; pw.minLength = 8;
    lE.appendChild(em); lP.appendChild(pw);
    var go = el("button", "ha-go"); go.type = "submit";
    f.appendChild(lE); f.appendChild(lP); f.appendChild(go);
    var links = el("div", "ha-links"), swap = el("button", "ha-link"), forgot = el("button", "ha-link", "Olvidé mi contraseña");
    swap.type = "button"; forgot.type = "button";
    links.appendChild(swap); links.appendChild(forgot);
    var msg = el("p", "ha-msg", ""); msg.hidden = true;
    function say(t, kind) { msg.textContent = t; msg.hidden = !t; msg.className = "ha-msg" + (kind ? " " + kind : ""); }
    var gbox = el("div", "ha-google"), gbtn = el("div", "ha-gbtn");
    gbox.appendChild(gbtn);
    gbox.appendChild(el("div", "ha-or", "o con tu correo"));
    gbox.hidden = true;
    gateSay = say;
    if (NAT) appGoogleButton(gbtn, say); else if (GOOGLE_CLIENT_ID) googleButton(gbtn, say);
    function paint() {
      gbox.hidden = mode === "new" || !GOOGLE_CLIENT_ID;
      lE.hidden = mode === "new";
      forgot.hidden = mode !== "in";
      swap.hidden = mode === "new";
      if (mode === "in") {
        h.textContent = "Entra a tu cuenta";
        lead.textContent = "Tu plan, tus registros y tus carreras, en cualquier teléfono.";
        pw.autocomplete = "current-password"; go.textContent = "Entrar"; swap.textContent = "Crear cuenta";
      } else if (mode === "up") {
        h.textContent = "Crea tu cuenta";
        lead.textContent = "Usa una contraseña de 8 caracteres o más. Te llegará un correo para confirmar, una sola vez.";
        pw.autocomplete = "new-password"; go.textContent = "Crear cuenta"; swap.textContent = "Ya tengo cuenta";
      } else {
        h.textContent = "Nueva contraseña";
        lead.textContent = "Escribe la contraseña nueva para tu cuenta.";
        pw.autocomplete = "new-password"; go.textContent = "Guardar contraseña";
      }
    }
    swap.addEventListener("click", function () { mode = mode === "in" ? "up" : "in"; say(""); paint(); });
    forgot.addEventListener("click", function () {
      var v = em.value.trim().toLowerCase();
      if (!v) { say("Escribe tu correo arriba y vuelve a tocar «Olvidé mi contraseña».", "bad"); em.focus(); return; }
      say("Mandando…");
      sb.auth.resetPasswordForEmail(v, { redirectTo: APP_ROOT }).then(function (r) {
        if (r.error) { say(r.error.status === 429 ? "Pediste muchos correos seguidos. Espera unos minutos." : "No se pudo mandar el correo. Inténtalo más tarde.", "bad"); return; }
        say("Te mandamos un correo con un link para poner una contraseña nueva. Ábrelo desde este teléfono.", "ok");
      });
    });
    f.addEventListener("submit", function (e) {
      e.preventDefault();
      var v = em.value.trim().toLowerCase(), p = pw.value;
      if (mode !== "new" && !v) { say("Escribe tu correo.", "bad"); return; }
      if (p.length < 8) { say("La contraseña necesita 8 caracteres o más.", "bad"); return; }
      try { localStorage.setItem("ha-email", v); } catch (x) {}
      go.disabled = true;
      var job;
      if (mode === "in") { say("Entrando…"); job = sb.auth.signInWithPassword({ email: v, password: p }); }
      else if (mode === "up") { say("Creando tu cuenta…"); job = sb.auth.signUp({ email: v, password: p, options: { emailRedirectTo: APP_ROOT } }); }
      else { say("Guardando…"); job = sb.auth.updateUser({ password: p }); }
      job.then(function (r) {
        go.disabled = false;
        var err = r.error;
        if (err) {
          var m = String(err.message || "").toLowerCase();
          if (m.indexOf("not confirmed") >= 0) say("Todavía no confirmas tu correo. Abre el correo que te mandamos y toca el link; luego entra aquí.", "bad");
          else if (m.indexOf("invalid login") >= 0) say("El correo o la contraseña no coinciden.", "bad");
          else if (m.indexOf("already registered") >= 0) { mode = "in"; paint(); say("Ese correo ya tiene cuenta. Entra con tu contraseña.", "bad"); }
          else if (m.indexOf("not authorized") >= 0) say("Por ahora solo se puede crear cuenta con el correo dueño del proyecto.", "bad");
          else if (err.status === 429) say("Demasiados intentos seguidos. Espera unos minutos.", "bad");
          else say("Algo falló: " + (err.message || "inténtalo otra vez") + ".", "bad");
          return;
        }
        if (mode === "up" && !(r.data && r.data.session)) {
          mode = "in"; paint();
          say("Listo. Te mandamos un correo a " + v + ": ábrelo y toca el link para confirmar. Después entra aquí con tu contraseña.", "ok");
          return;
        }
        if (mode === "new") mode = "in";
        if (r.data && r.data.session) setSession(r.data.session);
        hideGate();
        if (GATE && !document.querySelector(".wrap")) location.reload();
      });
    });
    mode = recovery ? "new" : mode;
    paint();
    var legal = el("p", "ha-legal");
    legal.appendChild(document.createTextNode("Al entrar aceptas los "));
    var aT = el("a", "", "términos de uso"); aT.href = APP_ROOT + "terminos.html";
    var aP = el("a", "", "aviso de privacidad"); aP.href = APP_ROOT + "privacidad.html";
    legal.appendChild(aT); legal.appendChild(document.createTextNode(" y el ")); legal.appendChild(aP); legal.appendChild(document.createTextNode("."));
    inner.appendChild(h); inner.appendChild(lead); inner.appendChild(gbox); inner.appendChild(f); inner.appendChild(links); inner.appendChild(msg); inner.appendChild(legal);
    document.body.appendChild(gate);
  }
})();
