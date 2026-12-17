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

    override init() {
        let conf = WKWebViewConfiguration()
        conf.allowsInlineMediaPlayback = true
        conf.mediaTypesRequiringUserActionForPlayback = []
        conf.websiteDataStore = .default()
        conf.applicationNameForUserAgent = "HardAerobicsApp/1.0"
        let contenido = WKUserContentController()
        contenido.addUserScript(WKUserScript(source: Self.guion, injectionTime: .atDocumentStart, forMainFrameOnly: true))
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
        if url.host == "hoy", !carrera.activa, web.url?.path != "/" {
            web.load(URLRequest(url: Self.inicio))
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
        case "pantalla":
            UIApplication.shared.isIdleTimerDisabled = (datos["despierta"] as? Bool) ?? false
        case "vibra":
            AudioServicesPlaySystemSound(kSystemSoundID_Vibrate)
        default:
            break
        }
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
