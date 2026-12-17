# App nativa de iPhone para Hard Aerobics (plan para Xcode)

Objetivo: instalar Hard Aerobics en el iPhone desde Xcode y sumar lo que una página web no puede hacer. Sin rehacer la app.

## Qué falta hoy y por qué hace falta la app nativa

| Lo que pide el dueño | En la web | En la app nativa |
|---|---|---|
| Widget en la pantalla bloqueada | No se puede | WidgetKit: `accessoryRectangular`, `accessoryInline` y `accessoryCircular` |
| Ver la carrera con el teléfono bloqueado | Solo la tarjeta de reproducción | Live Activity: pantalla bloqueada y Dynamic Island |
| GPS con la pantalla bloqueada | Se detiene | `CLLocationManager` con `allowsBackgroundLocationUpdates` |
| Voz con el teléfono bloqueado y encima de Spotify | Limitado | `AVAudioSession` en `.playback` con `.mixWithOthers` y `.duckOthers` |

## Arquitectura recomendada: híbrida

La app nativa carga `https://hardaerobics.club` en un `WKWebView` y agrega piezas nativas. Todo lo que se cambie en la web aparece en la app sin volver a compilar.

**Targets:**

1. **HardAerobics** (app SwiftUI, iOS 17 o más):
   - `ContentView` con `WKWebView` a pantalla completa, sin barras, respetando el área segura (la web ya maneja `env(safe-area-inset-*)`).
   - `WKWebViewConfiguration`:
     - `allowsInlineMediaPlayback = true`.
     - `mediaTypesRequiringUserActionForPlayback = []`.
     - `websiteDataStore = .default()`, para que la sesión de Supabase se guarde.
   - `WKUIDelegate.webView(_:requestMediaCapturePermissionFor:...)` regresa `.grant` para la cámara de `/tecnica/`.
   - Enlaces externos (YouTube, Google) se abren en Safari; todo lo de `hardaerobics.club` se queda en la app.
   - Puente `WKScriptMessageHandler` llamado `ha` (contrato abajo).
   - Ubicación nativa para la carrera (abajo).
   - `ActivityKit` para la Live Activity.
   - App Group `group.club.hardaerobics` para pasarle datos al widget.
2. **HardAerobicsWidgets** (extensión WidgetKit):
   - Widget «Hoy»: Pantalla de inicio (small y medium) y pantalla bloqueada (rectangular, inline y circular).
   - Configuración de la Live Activity de la carrera.

**Info.plist:**
- `NSCameraUsageDescription`: «Para revisar tu técnica: el video se procesa en tu teléfono y no se sube.»
- `NSLocationWhenInUseUsageDescription` y `NSLocationAlwaysAndWhenInUseUsageDescription`: «Para medir tu carrera aunque bloquees el teléfono.»
- `UIBackgroundModes`: `audio` y `location`.
- `NSSupportsLiveActivities`: YES.

**Identificadores sugeridos:** `club.hardaerobics.app` y `club.hardaerobics.app.widgets`. El equipo de firma es el Apple ID del dueño:
- Gratis: se reinstala cada 7 días.
- Developer Program (99 USD al año): TestFlight y App Store.

## Contrato del puente web ↔ nativo

### Detección en la web

```js
var NATIVO = !!(window.webkit && window.webkit.messageHandlers && window.webkit.messageHandlers.ha);
function aNativo(tipo, datos) { if (NATIVO) window.webkit.messageHandlers.ha.postMessage({ tipo: tipo, datos: datos || {} }); }
```

La app nativa también puede inyectar al cargar: `window.HA_NATIVO = { version: "1.0" }`.

### Mensajes web → nativo (`postMessage({tipo, datos})`)

| tipo | datos | Qué hace la app |
|---|---|---|
| `hoy` | `{ fecha, titulo, detalle, fase, semana, proxima, hecho }` | Lo guarda en el App Group y recarga el widget (`WidgetCenter.shared.reloadAllTimelines()`). Lo manda `index.html` al pintar «Hoy». |
| `gps.iniciar` | `{}` | Arranca `CLLocationManager`: `bestForNavigation`, `distanceFilter` 5 m, `activityType = .fitness`, segundo plano activo. |
| `gps.detener` | `{}` | Lo detiene. |
| `carrera.iniciar` | `{ sesion, fase, inicio, meta }` | Inicia la Live Activity. `inicio` en epoch ms; `meta` en metros o `null`. |
| `carrera.fase` | `{ fase, siguiente, terminaEn }` | Actualiza la Live Activity. `terminaEn` es epoch ms del fin de la fase, o `null`. |
| `carrera.pausa` / `carrera.seguir` | `{}` | Actualiza el estado. Si está en pausa, el reloj se congela. |
| `carrera.fin` | `{ distancia, tiempo }` | Termina la Live Activity con el resumen (`dismissalPolicy: .after(5 min)`). |
| `voz.modo` | `{ mezclar: true/false }` | Ajusta `AVAudioSession`: `.mixWithOthers` si mezcla, o si no reproducción normal. |

### Mensajes nativo → web (`evaluateJavaScript`)

- `window.HA_APP && HA_APP.pos([{lat, lng, acc, alt, t}])`: lista de posiciones en orden, con `t` en epoch ms.
  - Con la app al frente se manda cada posición.
  - En segundo plano se guardan, y al volver al frente se mandan todas de una vez.
- `window.HA_APP && HA_APP.estado({ enFrente: true/false })`.

### Cambios en la web (los hace quien siga el desarrollo)

**`correr/index.html`:**
- Si `NATIVO`, en vez de `navigator.geolocation.watchPosition` manda `gps.iniciar` y define `HA_APP.pos`. Esta función convierte cada punto a `{ coords: { latitude, longitude, accuracy, altitude }, timestamp: t }` y llama a `onPos`.
  - Hay que revisar que `onPos` use `timestamp` y no la hora actual, para que las posiciones guardadas en segundo plano se acomoden bien.
- Mandar `carrera.iniciar`, `carrera.fase`, `carrera.pausa`, `carrera.seguir` y `carrera.fin` desde `build()`, `pause()`, `resume()` y `finish()`.

**`index.html`:** mandar `hoy` cuando se pinta la pestaña Hoy. Datos: nombre de la sesión de hoy, fase y semana, y si ya está hecha.

En el navegador normal todo sigue igual.

## Live Activity de la carrera

- `ActivityAttributes`:
  - Fijos: `sesion` y `meta`.
  - `ContentState`: `fase`, `siguiente`, `distancia` (m), `ritmo` (s/km del último km), `inicio` (Date), `terminaEn` (Date?) y `pausada`.
- **Quién la actualiza:** la app nativa, en cada posición o cada km, aunque el JavaScript esté dormido, porque es la app nativa la que calcula la distancia:
  - Fórmula de haversine.
  - Ignora puntos con precisión peor que 25 m.
  - Ignora saltos de más de 12 m/s.
- **Vista en pantalla bloqueada:**
  - Arriba, el logo con el eclipse naranja y el nombre de la sesión.
  - En grande: distancia en km y tiempo corriendo `Text(timerInterval:)`.
  - Abajo: fase actual, cuánto falta de la fase y ritmo del último km.
- **Dynamic Island:**
  - Compacta: km a la izquierda y tiempo a la derecha.
  - Expandida: fase y ritmo.
- **Colores de la marca:** negro `#0a0a0a`, naranja `#ff5a00` para la carrera y verde ácido `#c6ff00` para lo completado. Tipografía del sistema en peso semibold y ancho expandido, el equivalente a Archivo ancha.

## Widget «Hoy»

- Lee del App Group lo último que mandó la web con `hoy`.
- **Pantalla bloqueada, rectangular:**
  - Arriba: «Hoy · Semana 3».
  - Nombre de la sesión en grande, por ejemplo «Pierna y potencia».
  - Abajo: detalle corto, por ejemplo «Power clean · Sentadilla · Rumano».
  - Si ya está hecha, una palomita.
- **Pantalla bloqueada, inline:** «HA · Pierna y potencia».
- **Pantalla bloqueada, circular:** el eclipse con el número del día de la semana.
- **Pantalla de inicio:** lo mismo, con el logo y el fondo negro.
- Al tocarlo abre la app en `/` con el deep link `hardaerobics://hoy`.
- Si no hay datos, dice «Abre Hard Aerobics para ver tu día».

## Orden sugerido para construirla

1. App con `WKWebView` cargando la web. Entrar con la cuenta y comprobar que la sesión se guarda y que la cámara de `/tecnica/` funciona.
2. Puente `ha`, y el mensaje `hoy` con el widget.
3. GPS nativo en `/correr/`. Comprobar con una carrera real bloqueando el teléfono.
4. Live Activity.
5. Ícono de la app: `icon-512.png` del sitio, mejor en 1024 × 1024.

## Notas

- La web ya tiene la tarjeta de reproducción (`js/lock.js`). En la app sigue funcionando, pero la Live Activity es mejor.
- Las voces y audios ya están en la web (`audio/`, `clips/`). La app no necesita copiarlos.
- Si se quiere que la voz de los km suene con el teléfono bloqueado aunque el JavaScript esté dormido, se puede mover esa parte a nativo después: con `AVAudioPlayer` y los mismos clips de `clips/` (km01–km30, rm03–rm15, rs01–rs59 y coach/r-*).
