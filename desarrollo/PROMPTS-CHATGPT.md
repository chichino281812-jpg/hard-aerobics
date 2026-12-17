# Prompts para seguir Hard Aerobics con ChatGPT

## 1. La web (hardaerobics.club) con Codex de ChatGPT

En ChatGPT → Codex, conecta GitHub y elige el repositorio `chichino281812-jpg/hard-aerobics`. Codex lee solo el `AGENTS.md` de la raíz. Para empezar, pega esto:

> Vas a seguir el desarrollo de Hard Aerobics, mi app de entrenamiento (https://hardaerobics.club). Antes de cambiar nada, lee completo `AGENTS.md` y `desarrollo/APP-IOS.md`. Respeta las reglas de versiones (`?v=`) y de caché de Cloudflare, el diseño (Archivo, sin mayúsculas forzadas, naranja solo para acción y verde ácido para lo hecho) y el español de México con lenguaje neutro para otras personas. Primero dime en 5 líneas qué entendiste de la app y qué tarea propones primero; no publiques nada sin que yo te diga.

## 2. La app de iPhone con ChatGPT en Xcode

La app ya está hecha: es el proyecto `ios/HardAerobics.xcodeproj` del repositorio. Los pasos para instalarla están en `desarrollo/APP-IOS.md`.

Para seguirla con ChatGPT, abre ese proyecto en Xcode, abre el chat de ChatGPT y pega esto:

> Este proyecto es la app de iPhone de Hard Aerobics: carga https://hardaerobics.club en un WKWebView y agrega el widget «Hoy», la Live Activity de la carrera y el GPS en segundo plano. Lee `Modelo.swift`, `Carrera.swift`, `Ubicacion.swift` y `Compartido.swift`, y el contrato del puente web ↔ app que te pego abajo. No cambies los nombres de los mensajes del puente: la web ya los usa. Primero dime en 5 líneas qué entendiste; después te digo qué cambiar. [pega `desarrollo/APP-IOS.md`]

**Los cambios del lado web** (el puente en `correr/index.html` y el mensaje `hoy` en `index.html`) ya están publicados. Si cambias el contrato, cámbialo en los dos lados y en `desarrollo/APP-IOS.md`.

## 3. Lo que no se migra solo

- **Llaves:** `ANTHROPIC_API_KEY` y `ELEVENLABS_API_KEY` van en Supabase → Edge Functions → Secrets. Si quieres que la IA de la app sea de OpenAI, Codex puede cambiar las funciones en `desarrollo/funciones/` para que usen tu llave de OpenAI.
- **Accesos que tienes que dar tú:**
  - GitHub, para el código.
  - Supabase, para datos y funciones.
  - Cloudflare, para el dominio.
  - ElevenLabs, para la voz.
- **Las notas del proyecto en Claude** (decisiones, fases y registros) siguen en el proyecto «Hard Aerobics» de claude.ai. Lo técnico ya está en `AGENTS.md`. Tus registros de entrenamiento viven en Supabase y no se pierden.
