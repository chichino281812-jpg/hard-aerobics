import ActivityKit
import Foundation

/// La Live Activity de la carrera.
/// La web manda el estado (fase, tiempo, pausa). La distancia la suma esta clase con el GPS nativo
/// mientras la web no ha recibido los puntos, para que la pantalla bloqueada siga al día.
@MainActor
final class Carrera {
    private var actividad: Activity<CarreraAttributes>?
    private var estado: CarreraAttributes.ContentState?
    private var sesion = ""
    private var plan: [(nombre: String, fin: Date?)] = []
    private var temporizador: Timer?

    private var distWeb = 0.0          // lo que ya contó la web
    private var extra = 0.0            // lo que falta por entregarle a la web
    private var ultimoExtra: Punto?
    private var ultimoRitmo: Punto?
    private var acumulado = 0.0        // distancia nativa, solo para el ritmo
    private var ventana: [(t: Double, d: Double)] = []
    private var ultimaPublicacion = Date.distantPast

    var activa: Bool { estado != nil }

    /// Al abrir la app: cierra actividades que hayan quedado de otra vez.
    func limpiarViejas() {
        for a in Activity<CarreraAttributes>.activities {
            Task { await a.end(nil, dismissalPolicy: .immediate) }
        }
    }

    // MARK: - Mensajes de la web

    func estadoWeb(_ d: [String: Any]) {
        let ahora = Date()
        let corrido = Self.numero(d["transcurrido"]) ?? 0
        let pausada = (d["pausada"] as? Bool) ?? false
        if let dist = Self.numero(d["distancia"]) { distWeb = dist }
        if pausada { ultimoExtra = nil; ultimoRitmo = nil }

        let e = CarreraAttributes.ContentState(
            fase: (d["fase"] as? String) ?? "",
            siguiente: (d["siguiente"] as? String) ?? "",
            distancia: distWeb + extra,
            ritmo: pausada ? 0 : ritmoActual(),
            inicio: ahora.addingTimeInterval(-corrido),
            transcurrido: corrido,
            terminaEn: Self.fecha(d["terminaEn"]),
            pausada: pausada,
            terminada: false)

        plan = ((d["plan"] as? [[String: Any]]) ?? []).compactMap { p in
            guard let n = p["n"] as? String else { return nil }
            return (nombre: n, fin: Self.fecha(p["fin"]))
        }

        let nombre = (d["sesion"] as? String) ?? "Carrera"
        if actividad == nil || nombre != sesion {
            iniciar(nombre, e)
        } else {
            publicar(e)
        }
        programar()
    }

    func terminar(distancia: Double?, tiempo: Double?) {
        temporizador?.invalidate()
        temporizador = nil
        plan = []
        let a = actividad
        var e = estado
        actividad = nil
        estado = nil
        reiniciarDistancia()
        guard let a, e != nil else { return }
        e?.terminada = true
        e?.pausada = true
        e?.terminaEn = nil
        e?.fase = "Carrera terminada"
        e?.siguiente = ""
        if let distancia { e?.distancia = distancia }
        if let tiempo { e?.transcurrido = tiempo }
        guard let cierre = e else { return }
        Task {
            await a.end(ActivityContent(state: cierre, staleDate: nil),
                        dismissalPolicy: .after(Date().addingTimeInterval(300)))
        }
    }

    /// Se salió de la página de la carrera sin terminar.
    func cancelar() {
        temporizador?.invalidate()
        temporizador = nil
        plan = []
        let a = actividad
        actividad = nil
        estado = nil
        reiniciarDistancia()
        if let a { Task { await a.end(nil, dismissalPolicy: .immediate) } }
    }

    // MARK: - GPS

    /// Puntos nuevos del GPS, todavía sin entregar a la web.
    func puntos(_ nuevos: [Punto]) {
        guard let e = estado, !e.pausada, !e.terminada else { return }
        for p in nuevos {
            extra += paso(p, desde: &ultimoExtra)
            let d = paso(p, desde: &ultimoRitmo)
            if d > 0 {
                acumulado += d
                ventana.append((t: p.t / 1000, d: acumulado))
            }
        }
        if ventana.count > 600 { ventana.removeFirst(ventana.count - 600) }
        if Date().timeIntervalSince(ultimaPublicacion) >= 4 { refrescar() }
    }

    /// La web ya recibió puntos y dice cuánto lleva. `restantes` son los que todavía no recibe.
    func entregado(distancia: Double, hasta: Punto, restantes: [Punto]) {
        guard let e = estado, !e.terminada else { return }
        distWeb = distancia
        extra = 0
        ultimoExtra = hasta
        if !e.pausada {
            for p in restantes { extra += paso(p, desde: &ultimoExtra) }
        }
        if Date().timeIntervalSince(ultimaPublicacion) >= 4 { refrescar() }
    }

    // MARK: - Interno

    private func iniciar(_ nombre: String, _ e: CarreraAttributes.ContentState) {
        if let vieja = actividad {
            Task { await vieja.end(nil, dismissalPolicy: .immediate) }
            actividad = nil
        }
        sesion = nombre
        estado = e
        ultimaPublicacion = Date()
        guard ActivityAuthorizationInfo().areActivitiesEnabled else { return }
        do {
            actividad = try Activity<CarreraAttributes>.request(
                attributes: CarreraAttributes(sesion: nombre),
                content: ActivityContent(state: e, staleDate: nil),
                pushType: nil)
        } catch {
            actividad = nil
        }
    }

    private func publicar(_ e: CarreraAttributes.ContentState) {
        estado = e
        ultimaPublicacion = Date()
        guard let a = actividad else { return }
        Task { await a.update(ActivityContent(state: e, staleDate: nil)) }
    }

    private func refrescar() {
        guard var e = estado else { return }
        e.distancia = distWeb + extra
        e.ritmo = e.pausada ? 0 : ritmoActual()
        publicar(e)
    }

    /// Si la web está dormida, la app cambia de fase sola con el plan que le dejó.
    private func programar() {
        temporizador?.invalidate()
        temporizador = nil
        guard let e = estado, !e.pausada, !e.terminada, let fin = e.terminaEn else { return }
        let t = Timer(fire: fin.addingTimeInterval(0.4), interval: 0, repeats: false) { [weak self] _ in
            Task { @MainActor [weak self] in self?.avanzar() }
        }
        RunLoop.main.add(t, forMode: .common)
        temporizador = t
    }

    private func avanzar() {
        guard var e = estado, !e.pausada, !e.terminada else { return }
        let ahora = Date()
        if let fin = e.terminaEn, fin > ahora { programar(); return }   // la web ya la actualizó
        while plan.count > 1, let fin = plan[0].fin, fin <= ahora { plan.removeFirst() }
        if let p = plan.first {
            plan.removeFirst()
            e.fase = p.nombre
            e.terminaEn = p.fin.flatMap { $0 > ahora ? $0 : nil }
            e.siguiente = plan.first?.nombre ?? ""
        } else {
            e.terminaEn = nil
        }
        e.distancia = distWeb + extra
        e.ritmo = ritmoActual()
        publicar(e)
        programar()
    }

    private func reiniciarDistancia() {
        distWeb = 0
        extra = 0
        acumulado = 0
        ultimoExtra = nil
        ultimoRitmo = nil
        ventana = []
    }

    /// Metros que suma este punto. Mismas reglas que la web: precisión, ruido y saltos imposibles.
    private func paso(_ p: Punto, desde ultimo: inout Punto?) -> Double {
        guard p.acc <= 35 else { return 0 }
        guard let u = ultimo else { ultimo = p; return 0 }
        let dt = (p.t - u.t) / 1000
        guard dt > 0 else { return 0 }
        let d = Self.metros(u, p)
        let ruido = max(4, min(p.acc, u.acc) * 0.4)
        if d < ruido {
            if dt > 12 { ultimo = p }
            return 0
        }
        if d / dt > 8.5 {
            if dt > 12 { ultimo = p }
            return 0
        }
        ultimo = p
        return d
    }

    /// Ritmo de los últimos 45 segundos, en segundos por km.
    private func ritmoActual() -> Double {
        guard let fin = ventana.last else { return 0 }
        if Date().timeIntervalSince1970 - fin.t > 10 { return 0 }
        guard let ini = ventana.last(where: { fin.t - $0.t >= 45 }) ?? ventana.first else { return 0 }
        let dd = fin.d - ini.d, dt = fin.t - ini.t
        return dd > 25 && dt > 8 ? dt / dd * 1000 : 0
    }

    private static func metros(_ a: Punto, _ b: Punto) -> Double {
        let R = 6_371_000.0, r = Double.pi / 180
        let dla = (b.lat - a.lat) * r, dlo = (b.lng - a.lng) * r
        let h = sin(dla / 2) * sin(dla / 2) + cos(a.lat * r) * cos(b.lat * r) * sin(dlo / 2) * sin(dlo / 2)
        return 2 * R * asin(min(1, sqrt(h)))
    }

    static func numero(_ v: Any?) -> Double? {
        guard let n = v as? NSNumber else { return nil }
        let d = n.doubleValue
        return d.isFinite ? d : nil
    }

    private static func fecha(_ v: Any?) -> Date? {
        guard let ms = numero(v), ms > 0 else { return nil }
        return Date(timeIntervalSince1970: ms / 1000)
    }
}
