# Hard Aerobics en tu iPhone

Esta carpeta es el proyecto de Xcode de la app. Es tu Hard Aerobics de siempre, más el widget «Hoy», la carrera en la pantalla bloqueada y el GPS con el teléfono bloqueado.

## Instalarla (unos 5 minutos)

1. Abre **`HardAerobics.xcodeproj`** con doble clic. Se abre Xcode.
2. En la columna izquierda, haz clic en **HardAerobics** (el ícono azul de hasta arriba).
3. En el centro, elige el target **HardAerobics** y la pestaña **Signing & Capabilities**. En **Team**, elige tu Apple ID (el mismo que usaste con la otra app).
4. Haz lo mismo con el target **HardAerobicsWidgets**: mismo Team.
5. Conecta tu iPhone con el cable. Arriba, en el centro de la ventana, elige tu iPhone como destino.
6. Dale **▶**. La primera compilación tarda un par de minutos.
7. Si el iPhone dice que el desarrollador no es de confianza: Ajustes › General › VPN y gestión de dispositivos › tu Apple ID › Confiar. Luego abre la app.

Con la cuenta gratuita la app dura 7 días. Para renovarla, conecta el iPhone y dale ▶ otra vez. No pierdes nada: tus registros viven en tu cuenta.

## Entrar

Entra con tu **correo y contraseña**. Dentro de la app no aparece el botón de Google, porque Google no permite su ventana de entrada en este tipo de app.

## Qué probar

1. **Sesión guardada.** Entra, cierra la app por completo y ábrela otra vez: debe seguir tu sesión.
2. **Widget «Hoy».**
   - Abre la app una vez en la pestaña Hoy.
   - Pantalla bloqueada: mantén presionado › Personalizar › Pantalla bloqueada › Agregar widgets › Hard Aerobics.
   - Pantalla de inicio: mantén presionado un espacio vacío › Editar › Agregar widget › Hard Aerobics.
3. **Carrera con el teléfono bloqueado.**
   - Abre una carrera, toca «Activar GPS» y acepta el permiso de ubicación («Al usar la app»).
   - Empieza, bloquea el teléfono y camina o corre al menos 5 minutos.
   - En la pantalla bloqueada debe verse la carrera: kilómetros, tiempo, fase y ritmo.
   - Al desbloquear, la distancia de la app debe incluir lo que recorriste con el teléfono bloqueado.
4. **Voz con el teléfono bloqueado.** Fíjate si los avisos de fase y de cada kilómetro suenan con el teléfono bloqueado. Es lo que menos seguro está: si no suenan, se pasa esa parte a nativo.
5. **Técnica con cámara.** Abre Técnica, elige un ejercicio y acepta el permiso de cámara.
6. **Enlaces.** Un enlace a YouTube debe abrirse fuera de la app.

Anota lo que falle y con qué pasos. Con eso se corrige.

## Si Xcode marca un error al firmar

- **«Failed to register bundle identifier»:** el identificador ya lo usa otra cuenta. En Signing & Capabilities cambia `club.hardaerobics.app` por otro, por ejemplo `club.hardaerobics.hugo`, y en el target de widgets pon el mismo más `.widgets`.
- **Error con «App Groups»:** en los dos targets, en la sección App Groups, desmarca y vuelve a marcar `group.club.hardaerobics`. Si no deja, crea uno con otro nombre y avisa para cambiarlo en el código (`Compartido/Compartido.swift`).
- **«Maximum number of apps»:** la cuenta gratuita deja 3 apps instaladas por iPhone. Borra una de prueba.

Lo técnico (el puente entre la web y la app) está en `desarrollo/APP-IOS.md` del repositorio.
