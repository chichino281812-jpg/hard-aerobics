import ActivityKit
import SwiftUI
import WidgetKit

/// La carrera en la pantalla bloqueada y en la Dynamic Island.
struct CarreraLiveActivity: Widget {
    var body: some WidgetConfiguration {
        ActivityConfiguration(for: CarreraAttributes.self) { contexto in
            VistaBloqueo(sesion: contexto.attributes.sesion, e: contexto.state)
                .activityBackgroundTint(HA.negro)
                .activitySystemActionForegroundColor(.white)
                .widgetURL(URL(string: "hardaerobics://correr"))
        } dynamicIsland: { contexto in
            let e = contexto.state
            return DynamicIsland {
                DynamicIslandExpandedRegion(.leading) {
                    VStack(alignment: .leading, spacing: 0) {
                        Text(HA.km(e.distancia))
                            .font(.system(size: 28, weight: .semibold))
                            .fontWidth(.expanded)
                            .monospacedDigit()
                            .foregroundStyle(.white)
                        Text("km").font(.system(size: 12)).foregroundStyle(HA.gris)
                    }
                    .padding(.leading, 4)
                }
                DynamicIslandExpandedRegion(.trailing) {
                    VStack(alignment: .trailing, spacing: 0) {
                        Reloj(e: e)
                            .font(.system(size: 28, weight: .semibold))
                            .fontWidth(.expanded)
                            .foregroundStyle(.white)
                        Text("tiempo").font(.system(size: 12)).foregroundStyle(HA.gris)
                    }
                    .padding(.trailing, 4)
                }
                DynamicIslandExpandedRegion(.bottom) {
                    Pie(e: e).padding(.horizontal, 4)
                }
            } compactLeading: {
                Text(HA.km(e.distancia))
                    .font(.system(size: 14, weight: .semibold))
                    .monospacedDigit()
                    .foregroundStyle(e.terminada ? HA.verde : HA.naranja)
            } compactTrailing: {
                Reloj(e: e)
                    .font(.system(size: 14, weight: .semibold))
                    .foregroundStyle(.white)
                    .frame(maxWidth: 56)
            } minimal: {
                Logo(color: e.terminada ? HA.verde : HA.naranja).padding(3)
            }
            .keylineTint(HA.naranja)
            .widgetURL(URL(string: "hardaerobics://correr"))
        }
    }
}

/// El tiempo corrido: avanza solo mientras corre y se queda fijo en pausa o al terminar.
struct Reloj: View {
    let e: CarreraAttributes.ContentState

    var body: some View {
        if e.pausada || e.terminada {
            Text(HA.reloj(e.transcurrido)).monospacedDigit()
        } else {
            Text(e.inicio, style: .timer)
                .monospacedDigit()
                .multilineTextAlignment(.trailing)
        }
    }
}

/// Fase actual, cuánto le falta y el ritmo.
struct Pie: View {
    let e: CarreraAttributes.ContentState

    var body: some View {
        HStack(alignment: .firstTextBaseline, spacing: 8) {
            Text(e.terminada ? "Carrera terminada" : e.pausada ? "En pausa" : e.fase)
                .font(.system(size: 15, weight: .semibold))
                .foregroundStyle(e.terminada ? HA.verde : e.pausada ? HA.gris : HA.naranja)
                .lineLimit(1)
            if !e.pausada, !e.terminada, let fin = e.terminaEn, fin > Date() {
                Text(timerInterval: Date()...fin, countsDown: true)
                    .font(.system(size: 15, weight: .medium))
                    .monospacedDigit()
                    .foregroundStyle(.white)
                    .frame(maxWidth: 64, alignment: .leading)
            }
            Spacer(minLength: 0)
            if !e.terminada {
                Text(HA.ritmo(e.ritmo) + " /km")
                    .font(.system(size: 15, weight: .medium))
                    .monospacedDigit()
                    .foregroundStyle(HA.papel)
            }
        }
    }
}

struct VistaBloqueo: View {
    let sesion: String
    let e: CarreraAttributes.ContentState

    var body: some View {
        VStack(alignment: .leading, spacing: 10) {
            HStack(spacing: 8) {
                Logo(color: e.terminada ? HA.verde : HA.naranja).frame(width: 18, height: 18)
                Text(sesion)
                    .font(.system(size: 13, weight: .medium))
                    .foregroundStyle(HA.gris)
                    .lineLimit(1)
                Spacer(minLength: 0)
                if !e.terminada, !e.pausada, !e.siguiente.isEmpty {
                    Text("Sigue: " + e.siguiente)
                        .font(.system(size: 12))
                        .foregroundStyle(HA.gris)
                        .lineLimit(1)
                }
            }
            HStack(alignment: .lastTextBaseline, spacing: 6) {
                Text(HA.km(e.distancia))
                    .font(.system(size: 40, weight: .semibold))
                    .fontWidth(.expanded)
                    .monospacedDigit()
                    .foregroundStyle(.white)
                Text("km")
                    .font(.system(size: 15, weight: .medium))
                    .foregroundStyle(HA.gris)
                Spacer(minLength: 8)
                Reloj(e: e)
                    .font(.system(size: 28, weight: .semibold))
                    .fontWidth(.expanded)
                    .foregroundStyle(.white)
                    .frame(maxWidth: 150, alignment: .trailing)
            }
            Pie(e: e)
        }
        .padding(16)
    }
}
