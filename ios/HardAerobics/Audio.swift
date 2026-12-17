import AVFoundation
import Foundation

/// El sonido de la web, tocado por la app.
/// En un WKWebView el audio de Web Audio se calla con el interruptor de silencio y se corta al bloquear.
/// Aquí suena con el teléfono en silencio, baja la música de otras apps mientras habla y sigue con la pantalla bloqueada.
/// La web no cambia: un guion inyectado (ver Modelo.guionAudio) manda aquí cada clip y cada tono.
@MainActor
final class Audio: NSObject, AVAudioPlayerDelegate {
    private var clips: [Int: Data] = [:]
    private var pendientes: [Int: Timer] = [:]
    private var sonando: [Int: AVAudioPlayer] = [:]
    private var apagado: Timer?
    private var sesionLista = false

    // MARK: - Mensajes de la web

    /// Un clip ya descargado por la página, en su formato original (AAC o MP3).
    func guardar(id: Int, b64: String) {
        guard let datos = Data(base64Encoded: b64) else { return }
        clips[id] = datos
    }

    func tocar(id: Int, en: Double, k: Int) {
        guard let datos = clips[id] else { registro("clip \(id) no está"); return }
        programar(k: k, en: en) { [weak self] in self?.sonar(datos, k: k, tipo: nil) }
    }

    func tono(frecuencia: Double, duracion: Double, en: Double, k: Int) {
        guard frecuencia >= 60, frecuencia <= 6000, duracion > 0.02, duracion <= 5 else { return }
        let datos = Self.onda(frecuencia: frecuencia, duracion: duracion)
        programar(k: k, en: en) { [weak self] in self?.sonar(datos, k: k, tipo: AVFileType.wav.rawValue) }
    }

    func parar(k: Int) {
        pendientes.removeValue(forKey: k)?.invalidate()
        if let p = sonando.removeValue(forKey: k) {
            p.stop()
            revisar()
        }
    }

    /// Al cambiar de página: calla todo y olvida los clips.
    func limpiar() {
        pendientes.values.forEach { $0.invalidate() }
        pendientes = [:]
        sonando.values.forEach { $0.stop() }
        sonando = [:]
        clips = [:]
        revisar()
    }

    // MARK: - Interno

    private func programar(k: Int, en: Double, _ accion: @escaping @MainActor @Sendable () -> Void) {
        pendientes.removeValue(forKey: k)?.invalidate()
        if en < 0.03 {
            accion()
            return
        }
        apagado?.invalidate()
        let t = Timer(fire: Date().addingTimeInterval(en), interval: 0, repeats: false) { [weak self] _ in
            Task { @MainActor [weak self] in
                self?.pendientes.removeValue(forKey: k)
                accion()
            }
        }
        RunLoop.main.add(t, forMode: .common)
        pendientes[k] = t
    }

    private func sonar(_ datos: Data, k: Int, tipo: String?) {
        apagado?.invalidate()
        apagado = nil
        let sesion = AVAudioSession.sharedInstance()
        do {
            if !sesionLista {
                try sesion.setCategory(.playback, mode: .default, options: [.mixWithOthers, .duckOthers])
                sesionLista = true
            }
            try sesion.setActive(true)
            let p = try AVAudioPlayer(data: datos, fileTypeHint: tipo)
            p.delegate = self
            p.volume = 1
            let ok = p.play()
            if ok { sonando[k] = p }
            registro("suena k=\(k) ok=\(ok) dur=\(String(format: "%.2f", p.duration)) vol=\(sesion.outputVolume)")
        } catch {
            registro("no sonó k=\(k): \(error.localizedDescription)")
        }
        if sonando.isEmpty { revisar() }
    }

    /// Cuando ya no suena nada y no viene nada pronto, suelta el audio para que la música vuelva a su volumen.
    private func revisar() {
        guard sonando.isEmpty else { return }
        let pronto = pendientes.values.contains { $0.isValid && $0.fireDate.timeIntervalSinceNow < 1.5 }
        guard !pronto else { return }
        apagado?.invalidate()
        let t = Timer(fire: Date().addingTimeInterval(0.6), interval: 0, repeats: false) { [weak self] _ in
            Task { @MainActor [weak self] in
                guard let self, self.sonando.isEmpty else { return }
                try? AVAudioSession.sharedInstance().setActive(false, options: .notifyOthersOnDeactivation)
            }
        }
        RunLoop.main.add(t, forMode: .common)
        apagado = t
    }

    nonisolated func audioPlayerDidFinishPlaying(_ player: AVAudioPlayer, successfully flag: Bool) {
        Task { @MainActor [weak self] in
            guard let self else { return }
            for (k, p) in self.sonando where p === player { self.sonando[k] = nil }
            self.revisar()
        }
    }

    private func registro(_ texto: String) {
        #if DEBUG
        print("[audio] " + texto)
        #endif
    }

    /// Un tono de onda triangular con entrada y salida suaves, como los de la web. WAV mono de 16 bits.
    private static func onda(frecuencia: Double, duracion: Double) -> Data {
        let tasa = 44_100.0
        let n = Int(duracion * tasa)
        var pcm = Data(capacity: n * 2)
        let subida = 0.012, bajada = 0.05, pico = 0.6
        for i in 0..<n {
            let t = Double(i) / tasa
            let fase = (t * frecuencia).truncatingRemainder(dividingBy: 1)
            let triangulo = 4 * abs(fase - 0.5) - 1
            var gana = pico
            if t < subida { gana = pico * t / subida }
            let resto = duracion - t
            if resto < bajada { gana = min(gana, pico * max(0, resto) / bajada) }
            let muestra = Int16(max(-1, min(1, triangulo * gana)) * 32_767)
            withUnsafeBytes(of: muestra.littleEndian) { pcm.append(contentsOf: $0) }
        }
        var wav = Data()
        func u32(_ v: UInt32) { withUnsafeBytes(of: v.littleEndian) { wav.append(contentsOf: $0) } }
        func u16(_ v: UInt16) { withUnsafeBytes(of: v.littleEndian) { wav.append(contentsOf: $0) } }
        wav.append(contentsOf: Array("RIFF".utf8)); u32(UInt32(36 + pcm.count))
        wav.append(contentsOf: Array("WAVE".utf8))
        wav.append(contentsOf: Array("fmt ".utf8)); u32(16); u16(1); u16(1)
        u32(UInt32(tasa)); u32(UInt32(tasa) * 2); u16(2); u16(16)
        wav.append(contentsOf: Array("data".utf8)); u32(UInt32(pcm.count))
        wav.append(pcm)
        return wav
    }
}
