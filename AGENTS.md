# Hard Aerobics: guía para agentes de código

Léelo completo antes de tocar el código. Este archivo es para cualquier asistente que siga el desarrollo (ChatGPT, Codex, Claude u otro).

Fecha de esta guía: 17 de diciembre de 2026. Hasta aquí lo desarrolló Claude con Hugo, el dueño.

## Qué es

- **Hard Aerobics** es una app de entrenamiento y también una marca de ropa deportiva.
- Vive en **https://hardaerobics.club**.
- Idioma: español de México, tuteando. Para otras personas, el texto va en lenguaje neutro («Te doy la bienvenida», no «Bienvenido»).
- **La raíz (`index.html`) es el plan personal del dueño:** fuerza y carrera por fases.
  - El dueño entra con `chichino281812@gmail.com`.
  - Cualquier otra cuenta que abra la raíz se va a `/mi-plan/` (script al inicio de `index.html`, constante `DUENO`).
- **Para todos los demás:**
  - `/biblioteca/`: pública.
  - `/mi-plan/`: con cuenta.
  - `/tecnica/`.
  - `/correr/`.

## Arquitectura

- **Sitio estático:** HTML, CSS y JavaScript sin frameworks y sin paso de compilación. Cada página trae su script dentro.
- **Hosting:**
  - GitHub Pages, repositorio `chichino281812-jpg/hard-aerobics`, rama `main`, raíz, con `CNAME` hardaerobics.club y `.nojekyll`.
  - Enfrente está **Cloudflare** (plan Free, SSL Full), que se puso porque los datos de Telcel no llegaban a GitHub Pages.
- **Supabase** (proyecto `xhtirbsqivfyzzsfpiyq`, us-east-1):
  - **Auth:** correo con contraseña, y Google con `signInWithIdToken` y nonce.
    - «Confirm email» está activado.
    - Falta SMTP propio, así que el correo de confirmación solo llega al equipo.
  - **Datos:** una sola tabla `public.docs` con las columnas `user_id uuid`, `path text`, `data jsonb` y `updated_at`.
    - Llave primaria `(user_id, path)`.
    - **RLS**: cada quien solo ve y escribe lo suyo.
  - **`js/cuenta.js`** imita la base de datos de Claude:
    - `db.doc("data/users/<x>/plan/…")` se guarda con path `plan/…`, y `db.collection(...)` funciona igual.
    - También da `haCuenta.fn(nombre, body)` para llamar Edge Functions.
    - La página puede pedir sesión (`data-gate`) o no (`data-gate="off"`).
  - **Edge Functions** en Deno, con su fuente en `desarrollo/funciones/`:
    - `plan-ia`: arma el plan de Mi plan con Claude Sonnet y una herramienta forzada `guardar_plan`. Solo usa ids del catálogo, que lee de `https://hardaerobics.club/js/biblioteca.js`.
    - `coach-vivo`:
      - Modo `km`: Claude Haiku escribe una frase y ElevenLabs Flash la dice con la voz de Cristina.
      - Modo `serie`: reporte de técnica.
    - Las dos tienen `verify_jwt` activado, límite diario por persona y CORS solo para hardaerobics.club y localhost:8790.
    - **Secretos pendientes** (los pone el dueño en Supabase → Edge Functions → Secrets): `ANTHROPIC_API_KEY` y `ELEVENLABS_API_KEY`.
      - Sin ellos, las funciones responden `sin_llave` o `sin_voz` y la app usa su respaldo: plan por reglas y frases grabadas.
      - Si se cambia de proveedor de IA, se cambia dentro de estas funciones; la app no sabe qué modelo hay detrás.
- **Voz:** ElevenLabs, voz **Cristina Campos** (`CaJslL1xziwefCeTNzHv`), modelo `eleven_v4`. Todo el audio está pregrabado en `audio/` y `clips/`.

## Mapa de archivos

| Ruta | Qué es |
|---|---|
| `index.html` | Plan del dueño. Pestañas Hoy, Plan, Libre, Avance y Guía. Fases (`PHASES`), ejercicios (`EX`), guía de voz de carreras, cronómetro de gym y registros. |
| `correr/index.html` | Carrera con GPS. Fases con voz, avisos por km, coach que reacciona (`coachPick`), coach con IA opcional (`coachIA`), prueba de 5 km con cierre automático, mapa y métricas. |
| `biblioteca/` | Biblioteca pública: 214 ejercicios, 37 rutinas, 11 disciplinas, 16 programas, meditaciones y música. |
| `mi-plan/` | Cuestionario de 7 pasos (edad, objetivo, base, equipo y salud), plan de 4 semanas (IA o reglas), programas con pruebas inicial y final. |
| `tecnica/` | Coach de técnica con cámara: MediaPipe Pose en el teléfono, conteo de reps, calificación por rep, voz en vivo y reporte. El video no sale del teléfono. |
| `js/cuenta.js` | Sesión y datos en Supabase (ver arriba). |
| `js/carreras.js` | Carreras guiadas: fases, tiempos y audio. |
| `js/ruta.js` | Mapa (Leaflet de cdnjs) y métricas de la ruta GPS. |
| `js/biblioteca.js`, `js/programas.js` | **Generados.** No se editan a mano: ver `desarrollo/biblioteca/`. |
| `js/sesion.js` | Bloques de rutina, temporizador a pantalla completa, música y meditaciones (`window.HA`). |
| `js/programa.js` | Piezas de los programas (`window.HA_P`). |
| `js/plan-reglas.js` | Plan por reglas, el respaldo cuando no hay IA (`window.HA_REGLAS`). |
| `js/pose-coach.js` | Análisis de repeticiones a partir de 33 puntos. Se prueba en Node (`window.HA_POSE`). |
| `js/lock.js` | Tarjeta de la pantalla bloqueada con Media Session (`window.HA_LOCK`). |
| `css/ha.css` | Estilos de las páginas nuevas. `index.html` y `correr/` traen sus propios estilos. |
| `audio/`, `clips/`, `clips/coach/` | Pistas y clips de voz. |
| `img/`, `img/lib/` | Fotos de ejercicios en blanco y negro (de free-exercise-db, dominio público). |
| `vendor/mediapipe/` | MediaPipe Tasks Vision auto-hospedado: bundle, wasm y modelo `pose_landmarker_full.task`. Licencia Apache 2.0. |
| `ios/` | App de iPhone en Xcode: la web en un `WKWebView`, más widget «Hoy», Live Activity y GPS en segundo plano. Ver `desarrollo/APP-IOS.md`. |
| `entrar-app/` | Página que la app abre en Safari para entrar con Google y volver a la app. |
| `desarrollo/` | Scripts para generar datos y voz, fuente de las funciones y pruebas. No forman parte de la app. |

## Datos de cada persona (`public.docs`, path)

- **Plan del dueño:** `plan/dias`, `plan/log`, `plan/carreras`, `plan/rutas`, `plan/peso`, `plan/medidas`, `plan/pruebas`, `plan/notas`, `plan/libres` y `plan/perfil`.
- **Mi plan:**
  - `plan/miplan/actual`: el plan.
  - `plan/miplan/perfil`: las respuestas del cuestionario.
  - `plan/mihecho/<planId>_<sem>_<día>`: las marcas de hecho.
- **Programas:**
  - `plan/programa/actual`: `{id, inicio}`.
  - `plan/proghecho/<prog>_<sem>_<ses>`.
  - `plan/prueba/<prog>_<sem>_<ses>`: `{vals, fecha}`.
- **Técnica:** `plan/tecnica/<id>`, solo números, nunca video.
- **Límites de las funciones:** `plan/miplan/uso` y `plan/coach/uso`.

## Reglas de trabajo (importantes)

1. **Versiones y caché.** Cada `<script>` o `<link>` lleva `?v=MMDDx`, por ejemplo `?v=1210b`.
   - Al cambiar un archivo, sube su versión en todas las páginas que lo usan.
   - **Cloudflare guarda los 404 y las versiones viejas:** si pides una URL nueva antes de que GitHub Pages termine de publicar, queda guardada mal y hay que subir la versión otra vez.
   - Para saber si ya publicó, pide la página con un `?probe=<al azar>`.
   - Versiones actuales:
     - `cuenta.js` 1217c.
     - `lock.js`, `sesion.js`, `pose-coach.js` y `ha.css` 1210b.
     - `carreras.js` 1209b.
     - `biblioteca.js`, `programas.js`, `programa.js` y `plan-reglas.js` 1209a.
     - `ruta.js` 1208g.
2. **Rutas relativas** en todo el sitio: hay una dirección de respaldo en raw.githack.com.
3. **Publicar** = commit y push a `main`. GitHub Pages tarda alrededor de un minuto.
4. **Funciones:** `supabase functions deploy <nombre> --project-ref xhtirbsqivfyzzsfpiyq`. Nunca escribas llaves en el código.
5. **Diseño de la app:**
   - Minimal, una sola familia tipográfica (Archivo) y nada de serifas.
   - Sin mayúsculas forzadas: tipo oración.
   - Colores:
     - Claro: papel `#f2f1ed`, superficie `#ffffff`, tinta `#0a0a0a`, gris `#6b6963`, línea `#dddbd5`.
     - Oscuro: negro `#0a0a0a`, superficie `#171716`, tinta `#f2f1ed`, gris `#9c9a94`, línea `#2b2a28`.
   - Naranja `#ff5a00` solo para acción y carrera; verde ácido `#c6ff00` solo para lo hecho o en curso.
   - Fotos de ejercicios en blanco y negro.
   - Doodles de línea en `index.html` (`DOODLES`).
6. **Seguridad del contenido para otras personas:**
   - Cuestionario tipo PAR-Q.
   - Embarazo: suave y sin impacto.
   - Menores de 18: nada de metas de peso, y «perder grasa» pasa a «condición».
   - 65 años o más: bajo impacto.
   - No dar cifras de calorías ni dietas.
   - Sin diagnósticos médicos.
7. **Audio en iPhone (web):**
   - Un elemento `<audio>` pausa Spotify. Web Audio (`AudioContext`) se mezcla con la música, pero no suena con la pantalla bloqueada ni en modo silencio.
   - El GPS de una página solo mide con la pantalla encendida.
   - Por eso existe la app nativa: ver `desarrollo/APP-IOS.md`.
8. **Voz nueva:**
   - Se graba con Cristina Campos y `eleven_v4`, con indicaciones `[warmly]`, `[confident]` o `[excited]` y `[long pause]` entre líneas.
   - Se corta por silencio (−45 dB, pausa mínima de 0.8 s) y se verifica cada clip con transcripción (whisper).
   - Se iguala el volumen (RMS 0.143 en clips) y se guarda en AAC `.mp4`.
   - Scripts en `desarrollo/voz/`.

## Cómo probar

- **Servidor local:** `python3 -m http.server 8790 --bind 127.0.0.1` desde la raíz.
- **Pruebas** en `desarrollo/pruebas/`, con Playwright y Google Chrome:
  - Supabase falso (`apptest.FAKE_SB`).
  - Fecha falsa (`p2test.fake_date`).
  - GPS simulado (`gpsfeed2.GEO`).
  - Cámara falsa con `--use-fake-device-for-media-stream --use-file-for-fake-video-capture=video.mjpeg` (`livetest.py`).
- **App de iPhone:** cada cambio en `ios/` lo compila y lo abre en el simulador el flujo `.github/workflows/ios.yml`. El registro y una captura quedan en la rama `ci-ios`.
- **Lógica de técnica sin navegador:** `node desarrollo/tecnica/t.js` con puntos extraídos por `extract.py`.
- **Los scripts tienen rutas absolutas** del espacio de trabajo anterior (`/home/claude/...`): ajústalas a tu máquina.

## Generar datos

- **Biblioteca y programas:** edita `desarrollo/biblioteca/lib_*.py` y corre `build_lib.py`.
  - Valida ids, descarga y procesa fotos a `img/lib/`, y escribe `js/biblioteca.js` y `js/programas.js`.
  - Después sube su versión en las páginas.
- **Catálogo de la IA:** la función `plan-ia` lee el catálogo en vivo de `js/biblioteca.js`, así que no hay que tocarla al agregar ejercicios.

## Pendiente (para seguir)

- El dueño pone las llaves `ANTHROPIC_API_KEY` y `ELEVENLABS_API_KEY`, o cambia el proveedor dentro de las funciones.
- **App de iPhone (`ios/`)**: instalada en el iPhone del dueño; faltan las pruebas de uso real. Cómo instalarla, el contrato del puente y lo pendiente están en `desarrollo/APP-IOS.md`.
  - La web detecta la app con `window.webkit.messageHandlers.ha`. En el navegador todo sigue igual.
  - Prueba del puente sin iPhone: `desarrollo/pruebas/nattest.py`.
- SMTP propio en Supabase para que otras personas se registren con correo.
- Afinar los umbrales del coach de técnica con videos reales: sentadilla con barra, power clean y banca.
- Música «Para dormir» (la generación falló).
- Fase 3 del plan del dueño (fuerza, desde el 29 de marzo de 2027), armada con sus pruebas de la fase 2.
