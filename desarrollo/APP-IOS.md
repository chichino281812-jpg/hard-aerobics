# App de iPhone de Hard Aerobics

La app nativa ya existe: está en `ios/`. Carga `https://hardaerobics.club` en un `WKWebView` y suma lo que una página web no puede hacer. Todo lo que se cambie en la web aparece en la app sin volver a compilar.

Estado al 17 de diciembre de 2026: el proyecto compila para el simulador (lo revisa el flujo `.github/workflows/ios.yml`). Falta la primera prueba en un iPhone real.

## Qué hace la app que la web no puede

| Función | Cómo |
|---|---|
| Widget «Hoy» en la pantalla bloqueada y en la de inicio | WidgetKit, con los días que manda la web |
| La carrera en la pantalla bloqueada y en la Dynamic Island | Live Activity (ActivityKit) |
| GPS con el teléfono bloqueado | `CLLocationManager` con ubicación en segundo plano |
| Pantalla encendida y vibración | La app presta `navigator.wakeLock` y `navigator.vibrate` a la web |

## Cómo instalarla en el iPhone (cuenta gratuita de Apple)

1. Abrir `ios/HardAerobics.xcodeproj` en Xcode 16 o más nuevo.
2. En el proyecto, pestaña **Signing & Capabilities**, elegir el **Team** (el Apple ID) en los dos targets: `HardAerobics` y `HardAerobicsWidgets`.
3. Conectar el iPhone, elegirlo arriba como destino y dar ▶.
4. La primera vez, en el iPhone: Ajustes › General › VPN y gestión de dispositivos › confiar en el desarrollador.
5. Con cuenta gratuita la instalación dura 7 días: se vuelve a dar ▶ para renovarla. Los datos no se pierden.

Si Xcode dice que el identificador ya está en uso, cambiar `club.hardaerobics.app` por otro (por ejemplo `club.hardaerobics.hugo`) en los dos targets: el del widget debe ser el de la app más `.widgets`. El App Group (`group.club.hardaerobics`) se cambia en los dos archivos `.entitlements` y en `Compartido/Compartido.swift`.

## Estructura de `ios/`

| Ruta | Qué es |
|---|---|
| `HardAerobics.xcodeproj` | Proyecto. Las carpetas están sincronizadas: un archivo nuevo dentro de una carpeta entra solo al target. |
| `HardAerobics/HardAerobicsApp.swift` | Entrada de la app, la pantalla con el `WKWebView` y la pantalla de error sin conexión. |
| `HardAerobics/Modelo.swift` | El `WKWebView`, el puente `ha`, la navegación (lo ajeno se abre en Safari), permisos de cámara y diálogos. |
| `HardAerobics/Ubicacion.swift` | GPS nativo. |
| `HardAerobics/Carrera.swift` | Live Activity: estado, distancia mientras la web duerme y cambio de fase con el plan. |
| `Compartido/Compartido.swift` | Lo que usan la app y los widgets: colores, formatos, `DiaHoy`, `CarreraAttributes` y el logo. |
| `HardAerobicsWidgets/HoyWidget.swift` | Widget «Hoy»: small, medium, rectangular, inline y circular. |
| `HardAerobicsWidgets/CarreraLiveActivity.swift` | Vistas de la Live Activity. |
| `Config/` | Los `Info.plist` parciales y los `.entitlements` (App Group). |

Identificadores: `club.hardaerobics.app`, `club.hardaerobics.app.widgets` y App Group `group.club.hardaerobics`. iOS 17 o más, solo iPhone, solo vertical.

## Contrato del puente web ↔ app

La app registra un `WKScriptMessageHandler` llamado `ha` y solo atiende mensajes del marco principal de `hardaerobics.club`.

### Detección en la web

```js
var NAT = (function () { try { return window.webkit.messageHandlers.ha || null; } catch (e) { return null; } })();
function nat(tipo, datos) { if (NAT) NAT.postMessage({ tipo: tipo, datos: datos || {} }); }
```

La app también inyecta `window.HA_NATIVO = { version: "1.0", ios: true }` al empezar cada página.

### Web → app (`postMessage({ tipo, datos })`)

| tipo | datos | Qué hace la app | Quién lo manda |
|---|---|---|---|
| `hoy` | `{ dias: [{ fecha, titulo, detalle, semana, tipo, hecho }] }` | Guarda los días en el App Group y recarga el widget. `fecha` es `aaaa-mm-dd`; `tipo` es `carrera`, `fuerza`, `prueba` o `descanso`. | `index.html`, `natHoy()` dentro de `renderHome()`: hoy y 13 días más. |
| `gps.iniciar` | `{}` | Pide permiso si hace falta y arranca el GPS, también en segundo plano. | `correr/index.html`, `gpsStart()`. |
| `gps.detener` | `{}` | Detiene el GPS y borra lo pendiente. | `gpsStop()`. |
| `carrera.estado` | `{ sesion, fase, siguiente, transcurrido, pausada, distancia, terminaEn, plan }` | Inicia la Live Activity o la actualiza. `transcurrido` en segundos, `distancia` en metros, `terminaEn` en epoch ms o `null`. `plan` son las fases que siguen: `[{ n, fin }]`, con `fin` en epoch ms o `null` si la fase se cierra a mano. | `natState()` dentro de `build()`: al empezar, al cambiar de fase, al pausar y al seguir. |
| `carrera.fin` | `{ distancia, tiempo }` | Cierra la Live Activity con el resumen; se queda 5 minutos. | `finish()`. |
| `pantalla` | `{ despierta }` | `isIdleTimerDisabled`. | El guion inyectado, cuando la web usa `navigator.wakeLock`. |
| `vibra` | `{}` | Vibra una vez. | El guion inyectado, cuando la web usa `navigator.vibrate`. |

### App → web (`evaluateJavaScript`)

- `HA_APP.pos([[lat, lng, acc, alt, altAcc, t], …])`: posiciones en orden, con `t` en epoch ms.
  - Responde `{ dist, ritmo }`: los metros que la página lleva contados. Con esa respuesta la app borra lo entregado.
  - Si la página no responde (dormida con el teléfono bloqueado, o recargando), la app guarda los puntos y los manda juntos después.
  - La página descarta los repetidos por su hora (`natT`), y a cada punto atrasado le da el momento en que se tomó, para que los parciales por km salgan bien.
- `HA_APP.gps(false)`: el permiso de ubicación está negado.

### Quién calcula qué

- **La web es la fuente de verdad:** distancia, parciales, ruta y registro. La app no guarda carreras.
- **La app completa lo que falta:** mientras la página no ha recibido puntos, la Live Activity muestra la distancia de la web más lo que la app midió después, con las mismas reglas (precisión de 35 m o mejor, ruido y saltos de más de 8.5 m/s).
- **Fases:** si la página está dormida, la app cambia de fase sola con `plan`. Cuando la página despierta, su siguiente `carrera.estado` manda.

## Pendiente

- **Primera prueba real:** entrar con la cuenta, cámara de `/tecnica/`, una carrera con el teléfono bloqueado, el widget y la Live Activity.
- **Voz con el teléfono bloqueado.** La voz sale de la página. Si iOS duerme la página al bloquear, los avisos por km no suenan hasta volver. Si pasa, mover esos avisos a nativo con `AVAudioPlayer` y los mismos clips de `clips/`.
- **Entrar con Google dentro de la app.** Google no permite su ventana de entrada en un `WKWebView`, así que dentro de la app el botón se oculta (`js/cuenta.js`) y se entra con correo y contraseña. Para ofrecerlo: `ASWebAuthenticationSession` y pasar la sesión a la página.
- **Widget para las demás personas.** Hoy solo `index.html` (el plan del dueño) manda `hoy`. Falta mandarlo desde `/mi-plan/`.
- **Ícono:** es `icon-512.png` ampliado a 1024. Mejor exportarlo a 1024 desde el original.
- **App Store o TestFlight:** piden el Apple Developer Program (99 USD al año).
