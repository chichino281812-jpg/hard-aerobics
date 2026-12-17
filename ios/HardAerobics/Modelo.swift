import AudioToolbox
import SwiftUI
import UIKit
import WebKit
import WidgetKit

/// La app es la web de hardaerobics.club dentro de un WKWebView, más lo que la web no puede hacer:
/// GPS con el teléfono bloqueado, Live Activity de la carrera y el widget «Hoy».
/// El contrato del puente está en desarrollo/APP-IOS.md.
@MainActor
final class Modelo: NSObject, ObservableObject, WKNavigationDelegate, WKUIDelegate, WKScriptMessageHandler {
    static let inicio = URL(string: "https://hardaerobics.club/")!
    static let propios: Set<String> = ["hardaerobics.club", "www.hardaerobics.club"]

    @Published var fondo: UIColor = UIColor(named: "Fondo") ?? .systemBackground
    @Published var error: String?

    let web: WKWebView
    private let ubicacion = Ubicacion()
    private let carrera = Carrera()
    private let audio = Audio()
    private var estadoGoogle: String?
    private var googlePendiente: String?
    private var observaFondo: NSKeyValueObservation?

    private var pendientes: [Punto] = []
    private var enVuelo = false
    private var enVueloDesde = Date.distantPast

    /// Se inyecta al empezar cada página. Avisa que es la app y presta a la web lo que el WKWebView no trae:
    /// mantener la pantalla encendida y vibrar.
    private static let guion = """
    (function () {
      if (window.HA_NATIVO) return;
      window.HA_NATIVO = { version: "1.0", ios: true };
      var h = window.webkit && window.webkit.messageHandlers && window.webkit.messageHandlers.ha;
      if (!h) return;
      function enviar(tipo, datos) { try { h.postMessage({ tipo: tipo, datos: datos || {} }); } catch (e) {} }
      var vivos = 0;
      var candado = {
        request: function () {
          var l = { released: false, type: "screen", onrelease: null, _f: [],
            addEventListener: function (t, f) { if (t === "release") l._f.push(f); },
            removeEventListener: function () {},
            release: function () {
              if (!l.released) {
                l.released = true;
                vivos = Math.max(0, vivos - 1);
                if (!vivos) enviar("pantalla", { despierta: false });
                l._f.forEach(function (f) { try { f(); } catch (e) {} });
              }
              return Promise.resolve();
            } };
          vivos++;
          enviar("pantalla", { despierta: true });
          return Promise.resolve(l);
        }
      };
      try { Object.defineProperty(Navigator.prototype, "wakeLock", { configurable: true, get: function () { return candado; } }); } catch (e) {}
      try { Object.defineProperty(Navigator.prototype, "vibrate", { configurable: true, value: function () { enviar("vibra", {}); return true; } }); } catch (e) {}
    })();
    """

    /// El sonido de Web Audio pasa a la app (Audio.swift). La página sigue usando AudioContext como siempre:
    /// aquí se le da un reloj que siempre corre y se desvía cada clip y cada tono hacia el puente.
    /// Los elementos <audio> (pistas completas, música, meditaciones) no se tocan.
    private static let guionAudio = """
    (function () {
      var h = window.webkit && window.webkit.messageHandlers && window.webkit.messageHandlers.ha;
      var AC = window.AudioContext || window.webkitAudioContext;
      if (!h || !AC || !window.AudioBufferSourceNode || !window.OscillatorNode || window.__haAudio) return;
      window.__haAudio = true;
      function enviar(tipo, datos) { try { h.postMessage({ tipo: tipo, datos: datos }); } catch (e) {} }
      function ahora() { return performance.now() / 1000; }
      function b64(ab) { var u = new Uint8Array(ab), s = "", i; for (i = 0; i < u.length; i += 0x8000) s += String.fromCharCode.apply(null, u.subarray(i, i + 0x8000)); return btoa(s); }
      var base = window.BaseAudioContext ? BaseAudioContext.prototype : AC.prototype;
      try {
        Object.defineProperty(base, "currentTime", { configurable: true, get: ahora });
        Object.defineProperty(base, "state", { configurable: true, get: function () { return "running"; } });
      } catch (e) {}
      AC.prototype.resume = function () { return Promise.resolve(); };
      var ids = new WeakMap(), nb = 0, nk = 0;
      var dec = base.decodeAudioData;
      base.decodeAudioData = function (ab, ok, mal) {
        var id = ++nb, copia = null;
        try { copia = ab.slice(0); } catch (e) {}
        return dec.call(this, ab, function (buf) {
          try { if (copia) { ids.set(buf, id); enviar("audio.buf", { id: id, b64: b64(copia) }); copia = null; } } catch (e) {}
          if (ok) ok(buf);
        }, function (e) { if (mal) mal(e); });
      };
      var BS = AudioBufferSourceNode.prototype, bsStart = BS.start, bsStop = BS.stop;
      BS.start = function (cuando) {
        var id = this.buffer && ids.get(this.buffer);
        if (!id) return bsStart.apply(this, arguments);
        this.__k = ++nk;
        enviar("audio.play", { id: id, en: Math.max(0, (cuando || 0) - ahora()), k: this.__k });
      };
      BS.stop = function () {
        if (this.__k) { enviar("audio.stop", { k: this.__k }); this.__k = 0; return; }
        try { return bsStop.apply(this, arguments); } catch (e) {}
      };
      var OS = OscillatorNode.prototype;
      OS.start = function (cuando) { this.__t0 = cuando > 0 ? cuando : ahora(); };
      OS.stop = function (cuando) {
        if (this.__k) { enviar("audio.stop", { k: this.__k }); this.__k = 0; return; }
        if (this.__t0 == null || !(cuando > this.__t0)) return;
        this.__k = ++nk;
        enviar("audio.tono", { f: this.frequency.value, en: Math.max(0, this.__t0 - ahora()), dur: cuando - this.__t0, k: this.__k });
      };
    })();
    """

    override init() {
        let conf = WKWebViewConfiguration()
        conf.allowsInlineMediaPlayback = true
        conf.mediaTypesRequiringUserActionForPlayback = []
        conf.websiteDataStore = .default()
        conf.applicationNameForUserAgent = "HardAerobicsApp/1.0"
        let contenido = WKUserContentController()
        contenido.addUserScript(WKUserScript(source: Self.guion, injectionTime: .atDocumentStart, forMainFrameOnly: true))
        contenido.addUserScript(WKUserScript(source: Self.guionAudio, injectionTime: .atDocumentStart, forMainFrameOnly: true))
        conf.userContentController = contenido
        web = WKWebView(frame: .zero, configuration: conf)
        super.init()

        contenido.add(self, name: "ha")
        web.navigationDelegate = self
        web.uiDelegate = self
        web.isOpaque = false
        web.backgroundColor = .clear
        web.scrollView.backgroundColor = .clear
        web.scrollView.contentInsetAdjustmentBehavior = .never
        web.allowsBackForwardNavigationGestures = false
        web.allowsLinkPreview = false
        #if DEBUG
        web.isInspectable = true
        #endif

        observaFondo = web.observe(\.underPageBackgroundColor, options: [.new]) { [weak self] _, _ in
            Task { @MainActor [weak self] in
                guard let self, let color = self.web.underPageBackgroundColor else { return }
                self.fondo = color
            }
        }

        ubicacion.alRecibir = { [weak self] puntos in self?.recibir(puntos) }
        ubicacion.alCambiarPermiso = { [weak self] ok in
            self?.web.evaluateJavaScript("window.HA_APP&&HA_APP.gps&&HA_APP.gps(\(ok ? "true" : "false"))", completionHandler: nil)
        }

        carrera.limpiarViejas()
        web.load(URLRequest(url: Self.inicio))
    }

    // MARK: - Ciclo de vida

    func enFrente(_ activa: Bool) {
        if activa { entregar() }
    }

    func abrir(_ url: URL) {
        guard url.scheme == "hardaerobics" else { return }
        if url.host == "google" {
            let partes = URLComponents(url: url, resolvingAgainstBaseURL: false)?.queryItems ?? []
            func valor(_ n: String) -> String { partes.first { $0.name == n }?.value ?? "" }
            guard let esperado = estadoGoogle, !esperado.isEmpty, valor("e") == esperado else { return }
            estadoGoogle = nil
            let token = valor("t"), nonce = valor("n")
            guard !token.isEmpty, !nonce.isEmpty,
                  let json = try? JSONSerialization.data(withJSONObject: [token, nonce]),
                  let lista = String(data: json, encoding: .utf8) else { return }
            googlePendiente = lista
            entregarGoogle()
            return
        }
        if url.host == "hoy", !carrera.activa, web.url?.path != "/" {
            web.load(URLRequest(url: Self.inicio))
        }
    }

    /// Entrar con Google: Google no deja abrir su ventana dentro de un WKWebView, así que se abre Safari
    /// en /entrar-app/. Esa página regresa a la app con hardaerobics://google y la credencial.
    private func entrarConGoogle() {
        let estado = UUID().uuidString.replacingOccurrences(of: "-", with: "")
        estadoGoogle = estado
        guard let url = URL(string: "https://hardaerobics.club/entrar-app/?e=" + estado) else { return }
        UIApplication.shared.open(url)
    }

    /// Le pasa la credencial de Google a la página. Si la página aún no carga, se reintenta al terminar de cargar.
    private func entregarGoogle() {
        guard let lista = googlePendiente else { return }
        web.evaluateJavaScript("(window.haCuenta&&haCuenta.google)?(haCuenta.google.apply(null,\(lista)),true):false") { [weak self] resultado, _ in
            if (resultado as? Bool) == true { self?.googlePendiente = nil }
        }
    }

    func reintentar() {
        error = nil
        if web.url == nil {
            web.load(URLRequest(url: Self.inicio))
        } else {
            web.reload()
        }
    }

    // MARK: - Mensajes de la web

    func userContentController(_ userContentController: WKUserContentController, didReceive message: WKScriptMessage) {
        guard message.name == "ha",
              message.frameInfo.isMainFrame,
              let host = message.frameInfo.request.url?.host?.lowercased(), Self.propios.contains(host),
              let cuerpo = message.body as? [String: Any],
              let tipo = cuerpo["tipo"] as? String else { return }
        let datos = (cuerpo["datos"] as? [String: Any]) ?? [:]

        switch tipo {
        case "hoy":
            let dias = ((datos["dias"] as? [[String: Any]]) ?? []).compactMap { d -> DiaHoy? in
                guard let fecha = d["fecha"] as? String, let titulo = d["titulo"] as? String else { return nil }
                return DiaHoy(fecha: fecha,
                              titulo: titulo,
                              detalle: (d["detalle"] as? String) ?? "",
                              semana: (d["semana"] as? String) ?? "",
                              tipo: (d["tipo"] as? String) ?? "",
                              hecho: (d["hecho"] as? Bool) ?? false)
            }
            if dias != AlmacenHoy.leer() {
                AlmacenHoy.guardar(dias)
                WidgetCenter.shared.reloadAllTimelines()
            }
        case "gps.iniciar":
            ubicacion.iniciar()
        case "gps.detener":
            ubicacion.detener()
            pendientes.removeAll()
        case "carrera.estado":
            carrera.estadoWeb(datos)
        case "carrera.fin":
            carrera.terminar(distancia: Carrera.numero(datos["distancia"]), tiempo: Carrera.numero(datos["tiempo"]))
        case "audio.buf":
            if let id = Self.entero(datos["id"]), let b64 = datos["b64"] as? String { audio.guardar(id: id, b64: b64) }
        case "audio.play":
            if let id = Self.entero(datos["id"]), let k = Self.entero(datos["k"]) {
                audio.tocar(id: id, en: Carrera.numero(datos["en"]) ?? 0, k: k)
            }
        case "audio.tono":
            if let k = Self.entero(datos["k"]), let f = Carrera.numero(datos["f"]), let dur = Carrera.numero(datos["dur"]) {
                audio.tono(frecuencia: f, duracion: dur, en: Carrera.numero(datos["en"]) ?? 0, k: k)
            }
        case "audio.stop":
            if let k = Self.entero(datos["k"]) { audio.parar(k: k) }
        case "google.entrar":
            entrarConGoogle()
        case "pantalla":
            UIApplication.shared.isIdleTimerDisabled = (datos["despierta"] as? Bool) ?? false
        case "vibra":
            AudioServicesPlaySystemSound(kSystemSoundID_Vibrate)
        default:
            break
        }
    }

    private static func entero(_ v: Any?) -> Int? {
        (v as? NSNumber)?.intValue
    }

    // MARK: - GPS hacia la web

    private func recibir(_ puntos: [Punto]) {
        pendientes.append(contentsOf: puntos)
        if pendientes.count > 30_000 { pendientes.removeFirst(pendientes.count - 30_000) }
        carrera.puntos(puntos)
        entregar()
    }

    /// Manda a la web las posiciones que aún no recibe. Si la web está dormida (teléfono bloqueado),
    /// se quedan guardadas y se entregan juntas cuando despierta. La web descarta repetidas por su hora.
    private func entregar() {
        guard !pendientes.isEmpty else { return }
        if enVuelo && Date().timeIntervalSince(enVueloDesde) < 15 { return }
        let lote = Array(pendientes.prefix(2000))
        guard let ultimo = lote.last else { return }
        let json = lote.map { p -> String in
            let alt = p.alt.map { String(format: "%.1f", $0) } ?? "null"
            let altAcc = p.altAcc.map { String(format: "%.1f", $0) } ?? "null"
            return String(format: "[%.6f,%.6f,%.1f,%@,%@,%.0f]", p.lat, p.lng, p.acc, alt, altAcc, p.t)
        }.joined(separator: ",")
        enVuelo = true
        enVueloDesde = Date()
        web.evaluateJavaScript("(window.HA_APP&&HA_APP.pos)?HA_APP.pos([\(json)]):null") { [weak self] resultado, fallo in
            guard let self else { return }
            self.enVuelo = false
            guard fallo == nil, let r = resultado as? [String: Any] else { return }
            self.pendientes.removeAll { $0.t <= ultimo.t }
            if let dist = Carrera.numero(r["dist"]) {
                self.carrera.entregado(distancia: dist, hasta: ultimo, restantes: self.pendientes)
            }
            if !self.pendientes.isEmpty { self.entregar() }
        }
    }

    // MARK: - Navegación

    func webView(_ webView: WKWebView, decidePolicyFor navigationAction: WKNavigationAction) async -> WKNavigationActionPolicy {
        guard let url = navigationAction.request.url else { return .allow }
        if let marco = navigationAction.targetFrame, !marco.isMainFrame { return .allow }
        let esquema = url.scheme?.lowercased() ?? ""
        if esquema == "about" || esquema == "blob" || esquema == "data" { return .allow }
        let propio = (esquema == "https" || esquema == "http") && Self.propios.contains(url.host?.lowercased() ?? "")
        if propio {
            if navigationAction.targetFrame == nil {        // enlace que pedía otra pestaña
                webView.load(navigationAction.request)
                return .cancel
            }
            return .allow
        }
        // Todo lo que no es de la app (YouTube, correo, mapas) se abre fuera.
        if navigationAction.navigationType == .linkActivated || navigationAction.targetFrame == nil {
            _ = await UIApplication.shared.open(url)
        }
        return .cancel
    }

    func webView(_ webView: WKWebView, createWebViewWith configuration: WKWebViewConfiguration, for navigationAction: WKNavigationAction, windowFeatures: WKWindowFeatures) -> WKWebView? {
        if let url = navigationAction.request.url {
            if Self.propios.contains(url.host?.lowercased() ?? "") {
                webView.load(navigationAction.request)
            } else {
                UIApplication.shared.open(url)
            }
        }
        return nil
    }

    func webView(_ webView: WKWebView, didCommit navigation: WKNavigation!) {
        UIApplication.shared.isIdleTimerDisabled = false
        audio.limpiar()
        let ruta = webView.url?.path ?? "/"
        if !ruta.hasPrefix("/correr") {
            ubicacion.detener()
            pendientes.removeAll()
            carrera.cancelar()
        }
    }

    func webView(_ webView: WKWebView, didFinish navigation: WKNavigation!) {
        error = nil
        entregar()
        entregarGoogle()
    }

    func webView(_ webView: WKWebView, didFailProvisionalNavigation navigation: WKNavigation!, withError error: Error) {
        fallo(error)
    }

    func webView(_ webView: WKWebView, didFail navigation: WKNavigation!, withError error: Error) {
        fallo(error)
    }

    func webViewWebContentProcessDidTerminate(_ webView: WKWebView) {
        enVuelo = false
        webView.reload()
    }

    private func fallo(_ e: Error) {
        let ns = e as NSError
        if ns.domain == NSURLErrorDomain && ns.code == NSURLErrorCancelled { return }
        if ns.domain == "WebKitErrorDomain" && ns.code == 102 { return }    // navegación que mandamos a Safari
        error = "Revisa tu conexión a internet. " + ns.localizedDescription
    }

    // MARK: - Permisos y diálogos

    func webView(_ webView: WKWebView, decideMediaCapturePermissionsFor origin: WKSecurityOrigin, initiatedBy frame: WKFrameInfo, type: WKMediaCaptureType) async -> WKPermissionDecision {
        Self.propios.contains(origin.host.lowercased()) ? .grant : .deny
    }

    func webView(_ webView: WKWebView, runJavaScriptAlertPanelWithMessage message: String, initiatedByFrame frame: WKFrameInfo) async {
        await withCheckedContinuation { (c: CheckedContinuation<Void, Never>) in
            let a = UIAlertController(title: nil, message: message, preferredStyle: .alert)
            a.addAction(UIAlertAction(title: "Aceptar", style: .default) { _ in c.resume() })
            if !presentar(a) { c.resume() }
        }
    }

    func webView(_ webView: WKWebView, runJavaScriptConfirmPanelWithMessage message: String, initiatedByFrame frame: WKFrameInfo) async -> Bool {
        await withCheckedContinuation { (c: CheckedContinuation<Bool, Never>) in
            let a = UIAlertController(title: nil, message: message, preferredStyle: .alert)
            a.addAction(UIAlertAction(title: "Cancelar", style: .cancel) { _ in c.resume(returning: false) })
            a.addAction(UIAlertAction(title: "Aceptar", style: .default) { _ in c.resume(returning: true) })
            if !presentar(a) { c.resume(returning: false) }
        }
    }

    func webView(_ webView: WKWebView, runJavaScriptTextInputPanelWithPrompt prompt: String, defaultText: String?, initiatedByFrame frame: WKFrameInfo) async -> String? {
        await withCheckedContinuation { (c: CheckedContinuation<String?, Never>) in
            let a = UIAlertController(title: nil, message: prompt, preferredStyle: .alert)
            a.addTextField { $0.text = defaultText }
            a.addAction(UIAlertAction(title: "Cancelar", style: .cancel) { _ in c.resume(returning: nil) })
            a.addAction(UIAlertAction(title: "Aceptar", style: .default) { [weak a] _ in c.resume(returning: a?.textFields?.first?.text ?? "") })
            if !presentar(a) { c.resume(returning: nil) }
        }
    }

    private func presentar(_ alerta: UIAlertController) -> Bool {
        guard var arriba = web.window?.rootViewController else { return false }
        while let siguiente = arriba.presentedViewController {
            if siguiente.isBeingDismissed { break }
            arriba = siguiente
        }
        arriba.present(alerta, animated: true)
        return true
    }
}
