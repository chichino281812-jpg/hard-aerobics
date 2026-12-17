import CoreLocation
import Foundation

/// Una posición del GPS, lista para mandarla a la web.
struct Punto: Sendable {
    let lat: Double
    let lng: Double
    let acc: Double
    let alt: Double?
    let altAcc: Double?
    let t: Double          // epoch en milisegundos
}

/// El GPS nativo. Sigue midiendo con el teléfono bloqueado.
@MainActor
final class Ubicacion: NSObject, CLLocationManagerDelegate {
    private let gestor = CLLocationManager()
    private(set) var activa = false
    private var esperandoPermiso = false

    var alRecibir: (([Punto]) -> Void)?
    /// true = midiendo, false = el permiso está negado.
    var alCambiarPermiso: ((Bool) -> Void)?

    override init() {
        super.init()
        gestor.delegate = self
        gestor.desiredAccuracy = kCLLocationAccuracyBestForNavigation
        gestor.distanceFilter = kCLDistanceFilterNone
        gestor.activityType = .fitness
        gestor.pausesLocationUpdatesAutomatically = false
    }

    func iniciar() {
        switch gestor.authorizationStatus {
        case .notDetermined:
            esperandoPermiso = true
            gestor.requestWhenInUseAuthorization()
        case .denied, .restricted:
            alCambiarPermiso?(false)
        default:
            arrancar()
        }
    }

    func detener() {
        esperandoPermiso = false
        guard activa else { return }
        activa = false
        gestor.stopUpdatingLocation()
        gestor.allowsBackgroundLocationUpdates = false
    }

    private func arrancar() {
        guard !activa else { return }
        activa = true
        gestor.allowsBackgroundLocationUpdates = true
        gestor.showsBackgroundLocationIndicator = true
        gestor.startUpdatingLocation()
        alCambiarPermiso?(true)
    }

    private func permiso(_ estado: CLAuthorizationStatus) {
        switch estado {
        case .authorizedAlways, .authorizedWhenInUse:
            if esperandoPermiso { esperandoPermiso = false; arrancar() }
        case .denied, .restricted:
            if esperandoPermiso || activa {
                esperandoPermiso = false
                detener()
                alCambiarPermiso?(false)
            }
        default:
            break
        }
    }

    nonisolated func locationManagerDidChangeAuthorization(_ manager: CLLocationManager) {
        let estado = manager.authorizationStatus
        Task { @MainActor [weak self] in self?.permiso(estado) }
    }

    nonisolated func locationManager(_ manager: CLLocationManager, didUpdateLocations locations: [CLLocation]) {
        let puntos = locations.compactMap { l -> Punto? in
            guard l.horizontalAccuracy >= 0 else { return nil }
            let conAltura = l.verticalAccuracy > 0
            return Punto(lat: l.coordinate.latitude,
                         lng: l.coordinate.longitude,
                         acc: l.horizontalAccuracy,
                         alt: conAltura ? l.altitude : nil,
                         altAcc: conAltura ? l.verticalAccuracy : nil,
                         t: (l.timestamp.timeIntervalSince1970 * 1000).rounded())
        }
        guard !puntos.isEmpty else { return }
        Task { @MainActor [weak self] in self?.alRecibir?(puntos) }
    }

    nonisolated func locationManager(_ manager: CLLocationManager, didFailWithError error: Error) {}
}
