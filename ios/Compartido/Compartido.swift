import ActivityKit
import Foundation
import SwiftUI

/// Lo que comparten la app y la extensión de widgets.
enum HA {
    static let grupo = "group.club.hardaerobics"
    static let claveHoy = "hoy.v1"
    static let naranja = Color(red: 1.0, green: 0.353, blue: 0.0)
    static let verde = Color(red: 0.776, green: 1.0, blue: 0.0)
    static let negro = Color(red: 0.039, green: 0.039, blue: 0.039)
    static let papel = Color(red: 0.949, green: 0.945, blue: 0.929)
    static let gris = Color(red: 0.612, green: 0.604, blue: 0.58)

    /// 1234 m → "1.23"
    static func km(_ metros: Double) -> String {
        String(format: "%.2f", max(0, metros) / 1000)
    }

    /// 332 s → "5:32", 3725 s → "1:02:05"
    static func reloj(_ segundos: Double) -> String {
        let s = Int(max(0, segundos).rounded(.down))
        if s >= 3600 { return String(format: "%d:%02d:%02d", s / 3600, (s % 3600) / 60, s % 60) }
        return String(format: "%d:%02d", s / 60, s % 60)
    }

    /// Ritmo en segundos por km → "5:32". Cero o fuera de rango → "–:––".
    static func ritmo(_ segPorKm: Double) -> String {
        guard segPorKm >= 120, segPorKm <= 1800 else { return "–:––" }
        return reloj(segPorKm.rounded())
    }
}

/// Un día del plan, tal como lo manda la web con el mensaje `hoy`.
struct DiaHoy: Codable, Hashable {
    var fecha: String      // yyyy-MM-dd, hora local
    var titulo: String
    var detalle: String
    var semana: String
    var tipo: String       // carrera, fuerza, prueba o descanso
    var hecho: Bool
}

enum AlmacenHoy {
    private static var caja: UserDefaults? { UserDefaults(suiteName: HA.grupo) }

    static func guardar(_ dias: [DiaHoy]) {
        guard let datos = try? JSONEncoder().encode(dias) else { return }
        caja?.set(datos, forKey: HA.claveHoy)
    }

    static func leer() -> [DiaHoy] {
        guard let datos = caja?.data(forKey: HA.claveHoy),
              let dias = try? JSONDecoder().decode([DiaHoy].self, from: datos) else { return [] }
        return dias
    }

    static func clave(_ fecha: Date) -> String {
        let c = Calendar.current.dateComponents([.year, .month, .day], from: fecha)
        return String(format: "%04d-%02d-%02d", c.year ?? 0, c.month ?? 0, c.day ?? 0)
    }

    static func dia(_ fecha: Date, en dias: [DiaHoy]) -> DiaHoy? {
        let k = clave(fecha)
        return dias.first { $0.fecha == k }
    }
}

/// La Live Activity de la carrera.
struct CarreraAttributes: ActivityAttributes {
    struct ContentState: Codable, Hashable {
        var fase: String
        var siguiente: String
        var distancia: Double      // metros
        var ritmo: Double          // segundos por km; 0 = sin dato
        var inicio: Date           // ahora menos el tiempo corrido: base del reloj
        var transcurrido: Double   // segundos, para cuando está en pausa o terminada
        var terminaEn: Date?       // fin de la fase actual
        var pausada: Bool
        var terminada: Bool
    }

    var sesion: String
}

/// El eclipse de la marca: un círculo con un hueco arriba a la derecha.
struct Eclipse: Shape {
    func path(in r: CGRect) -> Path {
        var p = Path()
        let d = min(r.width, r.height)
        let c = CGRect(x: r.midX - d / 2, y: r.midY - d / 2, width: d, height: d)
        p.addEllipse(in: c)
        let h = d * 0.5
        p.addEllipse(in: CGRect(x: c.midX - h / 2 + d * 0.13, y: c.midY - h / 2 - d * 0.10, width: h, height: h))
        return p
    }
}

struct Logo: View {
    var color: Color = HA.naranja
    var body: some View {
        Eclipse().fill(color, style: FillStyle(eoFill: true)).aspectRatio(1, contentMode: .fit)
    }
}
