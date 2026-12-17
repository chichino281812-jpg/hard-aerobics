import SwiftUI
import WebKit

@main
struct HardAerobicsApp: App {
    @StateObject private var modelo = Modelo()
    @Environment(\.scenePhase) private var fase

    var body: some Scene {
        WindowGroup {
            Pantalla(modelo: modelo)
                .onOpenURL { modelo.abrir($0) }
                .onChange(of: fase) { _, nueva in modelo.enFrente(nueva == .active) }
        }
    }
}

struct Pantalla: View {
    @ObservedObject var modelo: Modelo

    var body: some View {
        ZStack {
            Color(uiColor: modelo.fondo).ignoresSafeArea()
            VistaWeb(web: modelo.web)
                .ignoresSafeArea(.keyboard)
            if let aviso = modelo.error {
                VistaError(aviso: aviso) { modelo.reintentar() }
            }
        }
    }
}

struct VistaWeb: UIViewRepresentable {
    let web: WKWebView
    func makeUIView(context: Context) -> WKWebView { web }
    func updateUIView(_ uiView: WKWebView, context: Context) {}
}

struct VistaError: View {
    let aviso: String
    let reintentar: () -> Void

    var body: some View {
        ZStack {
            Color("Fondo").ignoresSafeArea()
            VStack(spacing: 20) {
                Logo().frame(width: 72, height: 72)
                Text("No se pudo abrir Hard Aerobics")
                    .font(.system(size: 20, weight: .semibold))
                    .fontWidth(.expanded)
                    .multilineTextAlignment(.center)
                Text(aviso)
                    .font(.system(size: 15))
                    .foregroundStyle(.secondary)
                    .multilineTextAlignment(.center)
                Button("Intentar otra vez", action: reintentar)
                    .font(.system(size: 17, weight: .semibold))
                    .padding(.horizontal, 24)
                    .padding(.vertical, 12)
                    .background(HA.naranja, in: Capsule())
                    .foregroundStyle(.black)
            }
            .padding(32)
        }
    }
}
