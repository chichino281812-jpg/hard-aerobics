# App de iPhone de Hard Aerobics

La app nativa ya existe: está en `ios/`. Carga `https://hardaerobics.club` en un `WKWebView` y suma lo que una página web no puede hacer. Todo lo que se cambie en la web aparece en la app sin volver a compilar.

Estado al 17 de diciembre de 2026: está instalada en el iPhone del dueño con su equipo personal de Apple (cuenta gratuita). Compila sin avisos y abre; faltan las pruebas de uso real (carrera bloqueada, widget, sonido y Google).

## Qué hace la app que la web no puede

| Función | Cómo |
|---|---|
| Widget «Hoy» en la pantalla bloqueada y en la de inicio | WidgetKit, con los días que manda la web |
| La carrera en la pantalla bloqueada y en la Dynamic Island | Live Activity (ActivityKit) |
| GPS con el teléfono bloqueado | `CLLocationManager` con ubicación en segundo plano |
| Sonido en modo silencio, encima de la música y con el teléfono bloqueado | La app toca los clips y tonos de Web Audio (`Audio.swift`) |
| Entrar con Google | Safari en `/entrar-app/` y regreso a la app con `hardaerobics://google` |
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
| `HardAerobics/Audio.swift` | Toca los clips y tonos que la web manda por el puente. |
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
| `audio.buf` | `{ id, b64 }` | Guarda un clip (AAC o MP3 tal como se descargó). | El guion de audio, en cada `decodeAudioData`. |
| `audio.play` | `{ id, en, k }` | Toca el clip `id` dentro de `en` segundos. `k` identifica esa reproducción. | El guion de audio, en `AudioBufferSourceNode.start`. |
| `audio.tono` | `{ f, en, dur, k }` | Toca un tono triangular de `f` Hz y `dur` segundos. | El guion de audio, en `OscillatorNode.stop`. |
| `audio.stop` | `{ k }` | Cancela o calla esa reproducción. | El guion de audio, en `stop()`. |
| `google.entrar` | `{}` | Abre Safari en `/entrar-app/?e=<estado>`. | `js/cuenta.js`, botón «Continuar con Google» dentro de la app. |

### App → web (`evaluateJavaScript`)

- `HA_APP.pos([[lat, lng, acc, alt, altAcc, t], …])`: posiciones en orden, con `t` en epoch ms.
  - Responde `{ dist, ritmo }`: los metros que la página lleva contados. Con esa respuesta la app borra lo entregado.
  - Si la página no responde (dormida con el teléfono bloqueado, o recargando), la app guarda los puntos y los manda juntos después.
  - La página descarta los repetidos por su hora (`natT`), y a cada punto atrasado le da el momento en que se tomó, para que los parciales por km salgan bien.
- `HA_APP.gps(false)`: el permiso de ubicación está negado.

- `haCuenta.google(token, nonce)`: la credencial de Google que trajo `hardaerobics://google?e=&t=&n=`. La app solo la acepta si `e` es el estado que ella generó.

### El sonido

- En un `WKWebView`, Web Audio se calla con el interruptor de silencio y no puede sonar encima de otra app sin obedecerlo. Por eso la app lo toca ella.
- La página no cambia. `Modelo.guionAudio` se inyecta al empezar cada página y:
  - le da a `AudioContext` un reloj que siempre corre (`currentTime`) y el estado `running`;
  - desvía al puente cada clip decodificado, cada `start` de un clip y cada tono de oscilador. El Web Audio real ya no suena.
- `Audio.swift` usa la categoría `playback` con `mixWithOthers` y `duckOthers`: suena en silencio, baja la música mientras habla y la suelta al terminar.
- Como la guía se programa completa por adelantado, la app tiene todos los avisos de la fase aunque la página se duerma. Los avisos por km sí dependen de que la página esté despierta.
- Los elementos `<audio>` (modo «Solo la guía», música y meditaciones) siguen sonando por la web.
- Prueba sin iPhone: `desarrollo/pruebas/audiotest.py`.

### Quién calcula qué

- **La web es la fuente de verdad:** distancia, parciales, ruta y registro. La app no guarda carreras.
- **La app completa lo que falta:** mientras la página no ha recibido puntos, la Live Activity muestra la distancia de la web más lo que la app midió después, con las mismas reglas (precisión de 35 m o mejor, ruido y saltos de más de 8.5 m/s).
- **Fases:** si la página está dormida, la app cambia de fase sola con `plan`. Cuando la página despierta, su siguiente `carrera.estado` manda.

## Pendiente

- **Primera prueba real:** entrar con la cuenta, cámara de `/tecnica/`, una carrera con el teléfono bloqueado, el widget y la Live Activity.
- **Avisos por km con el teléfono bloqueado.** La guía de fases ya la toca la app. Los avisos por km los decide la página: si iOS la duerme al bloquear, no suenan hasta volver. Si pasa, calcularlos en nativo.
- **Entrar con Google por Safari.** Funciona con el cliente web de Google que ya existe. La credencial vuelve por un esquema de URL propio; para la App Store conviene pasar a `ASWebAuthenticationSession` o a enlaces universales.
- **Memoria.** El 17 de diciembre iOS cerró la app una vez por memoria mientras Xcode la depuraba. Recién abierta usa unos 16 MB. Falta ver en qué pantalla crece.
- **Widget para las demás personas.** Hoy solo `index.html` (el plan del dueño) manda `hoy`. Falta mandarlo desde `/mi-plan/`.
- **Ícono:** es `icon-512.png` ampliado a 1024. Mejor exportarlo a 1024 desde el original.
- **App Store o TestFlight:** piden el Apple Developer Program (99 USD al año).
