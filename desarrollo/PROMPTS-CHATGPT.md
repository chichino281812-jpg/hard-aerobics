# Prompts para seguir Hard Aerobics con ChatGPT

## 1. La web (hardaerobics.club) con Codex de ChatGPT

En ChatGPT → Codex, conecta GitHub y elige el repositorio `chichino281812-jpg/hard-aerobics`. Codex lee solo el `AGENTS.md` de la raíz. Para empezar, pega esto:

> Vas a seguir el desarrollo de Hard Aerobics, mi app de entrenamiento (https://hardaerobics.club). Antes de cambiar nada, lee completo `AGENTS.md` y `desarrollo/APP-IOS.md`. Respeta las reglas de versiones (`?v=`) y de caché de Cloudflare, el diseño (Archivo, sin mayúsculas forzadas, naranja solo para acción y verde ácido para lo hecho) y el español de México con lenguaje neutro para otras personas. Primero dime en 5 líneas qué entendiste de la app y qué tarea propones primero; no publiques nada sin que yo te diga.

## 2. La app de iPhone con ChatGPT en Xcode

1. Abre Xcode → File → New → Project → iOS → App.
   - Nombre: «Hard Aerobics».
   - Interface: SwiftUI.
   - Organization Identifier: `club.hardaerobics`.
   - Guárdalo en la carpeta `HARD AEROBICS/app-ios` de tu Mac.
2. En Signing & Capabilities, elige tu Team (tu Apple ID).
3. Abre el chat de ChatGPT en Xcode y pega esto, seguido de todo el texto de `desarrollo/APP-IOS.md`:

> Quiero convertir mi web app Hard Aerobics (https://hardaerobics.club) en una app nativa de iPhone, siguiendo este plan. Hazlo por pasos y dime qué probar en mi iPhone después de cada uno:
> 1) WKWebView a pantalla completa que carga https://hardaerobics.club, con sesión guardada, audio en línea, permiso de cámara para /tecnica/ y enlaces externos en Safari.
> 2) Puente `ha` (WKScriptMessageHandler) y App Group `group.club.hardaerobics`.
> 3) Extensión de widgets: widget «Hoy» para pantalla bloqueada y de inicio.
> 4) GPS nativo en segundo plano con el contrato `gps.iniciar` / `HA_APP.pos`.
> 5) Live Activity de la carrera.
> Agrega los textos de permisos, los modos de fondo (audio y location) y NSSupportsLiveActivities al Info.plist. Aquí está el plan completo: [pega APP-IOS.md]

4. Conecta tu iPhone, elígelo arriba y dale ▶ (Run). La primera vez, en el iPhone ve a Ajustes → General → VPN y gestión de dispositivos y confía en tu Apple ID. Activa también el Modo de desarrollador en Ajustes → Privacidad y seguridad.

**Los cambios del lado web** que pide el plan (el puente en `correr/index.html` y el mensaje `hoy` en `index.html`) se hacen en el repositorio con Codex (sección 1).

## 3. Lo que no se migra solo

- **Llaves:** `ANTHROPIC_API_KEY` y `ELEVENLABS_API_KEY` van en Supabase → Edge Functions → Secrets. Si quieres que la IA de la app sea de OpenAI, Codex puede cambiar las funciones en `desarrollo/funciones/` para que usen tu llave de OpenAI.
- **Accesos que tienes que dar tú:**
  - GitHub, para el código.
  - Supabase, para datos y funciones.
  - Cloudflare, para el dominio.
  - ElevenLabs, para la voz.
- **Las notas del proyecto en Claude** (decisiones, fases y registros) siguen en el proyecto «Hard Aerobics» de claude.ai. Lo técnico ya está en `AGENTS.md`. Tus registros de entrenamiento viven en Supabase y no se pierden.
