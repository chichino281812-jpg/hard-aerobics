import SwiftUI
import WidgetKit

/// Widget «Hoy»: la sesión del día. Lee lo último que la web le pasó a la app.
struct EntradaHoy: TimelineEntry {
    let date: Date
    let dia: DiaHoy?
    let hayDatos: Bool
}

struct ProveedorHoy: TimelineProvider {
    private static let ejemplo = DiaHoy(fecha: "", titulo: "Pierna y potencia", detalle: "6 ejercicios · 60 min",
                                        semana: "Semana 3", tipo: "fuerza", hecho: false)

    func placeholder(in context: Context) -> EntradaHoy {
        EntradaHoy(date: Date(), dia: Self.ejemplo, hayDatos: true)
    }

    func getSnapshot(in context: Context, completion: @escaping (EntradaHoy) -> Void) {
        if context.isPreview {
            completion(EntradaHoy(date: Date(), dia: Self.ejemplo, hayDatos: true))
        } else {
            completion(entrada(Date(), AlmacenHoy.leer()))
        }
    }

    func getTimeline(in context: Context, completion: @escaping (Timeline<EntradaHoy>) -> Void) {
        let dias = AlmacenHoy.leer()
        let cal = Calendar.current
        let hoy = cal.startOfDay(for: Date())
        var entradas = [entrada(Date(), dias)]
        for i in 1...6 {
            if let d = cal.date(byAdding: .day, value: i, to: hoy) { entradas.append(entrada(d, dias)) }
        }
        completion(Timeline(entries: entradas, policy: .atEnd))
    }

    private func entrada(_ fecha: Date, _ dias: [DiaHoy]) -> EntradaHoy {
        EntradaHoy(date: fecha, dia: AlmacenHoy.dia(fecha, en: dias), hayDatos: !dias.isEmpty)
    }
}

struct HoyWidget: Widget {
    var body: some WidgetConfiguration {
        StaticConfiguration(kind: "HoyWidget", provider: ProveedorHoy()) { entrada in
            VistaHoy(entrada: entrada)
                .widgetURL(URL(string: "hardaerobics://hoy"))
        }
        .configurationDisplayName("Hoy")
        .description("Tu sesión de hoy en Hard Aerobics.")
        .supportedFamilies([.systemSmall, .systemMedium, .accessoryRectangular, .accessoryInline, .accessoryCircular])
    }
}

struct VistaHoy: View {
    @Environment(\.widgetFamily) private var familia
    let entrada: EntradaHoy

    private var titulo: String {
        if let d = entrada.dia { return d.titulo }
        return entrada.hayDatos ? "Sin sesión" : "Hard Aerobics"
    }

    private var detalle: String {
        if let d = entrada.dia { return d.hecho ? "Hecho" : d.detalle }
        return "Abre la app para ver tu día"
    }

    private var arriba: String {
        guard let d = entrada.dia, !d.semana.isEmpty else { return "Hoy" }
        return "Hoy · " + d.semana
    }

    private var hecho: Bool { entrada.dia?.hecho ?? false }
    private var acento: Color { hecho ? HA.verde : HA.naranja }

    var body: some View {
        switch familia {
        case .accessoryInline:
            Text("HA · " + titulo + (hecho ? " ✓" : ""))
                .containerBackground(for: .widget) { Color.clear }
        case .accessoryCircular:
            ZStack {
                AccessoryWidgetBackground()
                if hecho {
                    Image(systemName: "checkmark").font(.system(size: 22, weight: .bold))
                } else {
                    Logo(color: .white).padding(11)
                }
            }
            .containerBackground(for: .widget) { Color.clear }
        case .accessoryRectangular:
            HStack(spacing: 0) {
                VStack(alignment: .leading, spacing: 1) {
                    Text(arriba)
                        .font(.system(size: 12, weight: .medium))
                        .opacity(0.75)
                    Text(titulo)
                        .font(.system(size: 16, weight: .semibold))
                        .fontWidth(.expanded)
                        .minimumScaleFactor(0.7)
                    Text(detalle)
                        .font(.system(size: 12))
                        .opacity(0.75)
                }
                .lineLimit(1)
                Spacer(minLength: 0)
            }
            .containerBackground(for: .widget) { Color.clear }
        case .systemMedium:
            HStack(alignment: .top, spacing: 14) {
                texto(grande: 22)
                Spacer(minLength: 0)
                marca.frame(width: 40, height: 40)
            }
            .containerBackground(for: .widget) { HA.negro }
        default:
            VStack(alignment: .leading, spacing: 0) {
                marca.frame(width: 26, height: 26)
                Spacer(minLength: 6)
                texto(grande: 17)
            }
            .frame(maxWidth: .infinity, alignment: .leading)
            .containerBackground(for: .widget) { HA.negro }
        }
    }

    @ViewBuilder private var marca: some View {
        if hecho {
            Image(systemName: "checkmark.circle.fill").resizable().foregroundStyle(HA.verde)
        } else {
            Logo()
        }
    }

    private func texto(grande: CGFloat) -> some View {
        VStack(alignment: .leading, spacing: 4) {
            Text(arriba)
                .font(.system(size: 12, weight: .medium))
                .foregroundStyle(acento)
                .lineLimit(1)
            Text(titulo)
                .font(.system(size: grande, weight: .semibold))
                .fontWidth(.expanded)
                .foregroundStyle(HA.papel)
                .lineLimit(2)
                .minimumScaleFactor(0.75)
            Text(detalle)
                .font(.system(size: 12))
                .foregroundStyle(HA.gris)
                .lineLimit(2)
        }
    }
}
