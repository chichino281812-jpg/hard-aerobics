# Disciplinas y rutinas armadas de la biblioteca.
# Rutina: id, disciplina, nombre, nivel, minutos, objetivos, formato, items y notas.
#   formato "series": items [id, dosis] con descanso entre series.
#   formato "circuito": items [id, segundos o dosis]; rondas, trabajo y descanso en segundos.
#   formato "flujo": items [id, segundos], uno tras otro con temporizador (yoga, pilates, movilidad).
#   formato "sesion": una sola sesión de alberca, bici o carrera descrita por sus items.
DISC = [
 {"id": "casa", "n": "En casa", "s": "Fuerza y cardio sin gimnasio, para cualquier nivel.", "doodle": "gym"},
 {"id": "hiit", "n": "HIIT y funcional", "s": "Circuitos cortos e intensos para quemar y ganar condición.", "doodle": "bolt"},
 {"id": "calistenia", "n": "Calistenia", "s": "Fuerza con tu propio peso: barra, paralelas y progresiones.", "doodle": "gym"},
 {"id": "pilates", "n": "Pilates", "s": "Control del centro, postura y fuerza profunda en tapete.", "doodle": "rest"},
 {"id": "yoga", "n": "Yoga", "s": "Posturas, flujos, respiración y meditaciones con música.", "doodle": "rest"},
 {"id": "movilidad", "n": "Movilidad y estiramiento", "s": "Para recuperar, moverte mejor y mantener el equilibrio con los años.", "doodle": "rest"},
 {"id": "ballet", "n": "Ballet en casa", "s": "Barra con una silla, equilibrios y fuerza para bailarinas.", "doodle": "rest"},
 {"id": "natacion", "n": "Natación", "s": "Técnica, resistencia y fuerza fuera del agua.", "doodle": "run", "req": "Necesitas nadar al menos 25 m seguidos sin ayuda. Si no, empieza con clases con instructor."},
 {"id": "bici", "n": "Bicicleta", "s": "Base aeróbica, intervalos y técnica, en ruta o en bici fija.", "doodle": "run"},
 {"id": "box", "n": "Box", "s": "Técnica, sombra, costal y cardio de boxeador. Sin contacto.", "doodle": "bolt"},
 {"id": "correr", "n": "Correr", "s": "De caminar y trotar a series en pista, con la app de GPS.", "doodle": "run"},
]

R = []
def rut(id, d, n, nv, mins, obj, fmt, items, notas="", **kw):
    r = {"id": id, "d": d, "n": n, "nv": nv, "min": mins, "obj": obj, "fmt": fmt, "items": items}
    if notas: r["notas"] = notas
    r.update(kw); R.append(r)

# En casa
rut("casa-full-1", "casa", "Cuerpo completo para empezar", 1, 25, ["musculo", "grasa", "salud"], "circuito",
    [["sentadilla", "12"], ["lagartija-inclinada", "10"], ["puente-gluteo", "15"], ["remo-una-mano", "12 por lado"], ["plancha", "20 s"], ["marcha-rodillas", "45 s"]],
    "3 rondas. Descansa 1 min entre rondas.", rondas=3)
rut("casa-full-2", "casa", "Cuerpo completo con mancuernas", 2, 40, ["musculo", "fuerza"], "series",
    [["sentadilla-goblet", "4×10-12"], ["press-piso", "4×10-12"], ["rumano-mancuernas", "3×10-12"], ["remo-mancuernas", "4×10-12"], ["zancada-atras", "3×10 por pierna"], ["press-hombro-mancuernas", "3×10-12"], ["plancha-lateral", "3×30 s por lado"]],
    "Descansa 60 a 90 s entre series. Termina cada serie con 1 o 2 repeticiones en reserva.")
rut("casa-gluteo", "casa", "Pierna y glúteo", 2, 35, ["musculo", "grasa"], "series",
    [["sentadilla-sumo", "4×12-15"], ["bulgara-silla", "3×10 por pierna"], ["puente-una-pierna", "3×10 por pierna"], ["patada-gluteo", "3×15 por pierna"], ["caminata-monstruo", "3×12 pasos por lado"], ["abduccion-lateral", "3×15 por lado"]],
    "Descansa 45 a 60 s entre series.")
rut("casa-torso", "casa", "Torso y brazos", 2, 30, ["musculo"], "series",
    [["lagartija", "4×8-12"], ["remo-mancuernas", "4×10-12"], ["press-hombro-mancuernas", "3×10-12"], ["aperturas-liga", "3×15"], ["fondos-silla", "3×10-12"], ["curl-mancuernas", "3×10-12"]],
    "Si no tienes mancuernas: mochila con libros o garrafones.")
rut("casa-quemar", "casa", "Quemar sin impacto", 1, 25, ["grasa", "salud"], "circuito",
    [["step-jacks", 40], ["sentadilla", 40], ["marcha-rodillas", 40], ["lagartija-inclinada", 40], ["perro-pajaro", 40], ["sentadilla-pared", 40]],
    "40 s de trabajo y 20 s de descanso. 3 a 4 rondas. Sin saltos: cuida rodillas y vecinos.", rondas=4, trabajo=40, descanso=20)
rut("casa-core", "casa", "Core 15 minutos", 1, 15, ["salud", "musculo"], "circuito",
    [["plancha", 30], ["bicho-muerto", 30], ["plancha-lateral", 30], ["crunch-inverso", 30], ["superman", 30]],
    "30 s de trabajo y 15 s de descanso. 3 rondas.", rondas=3, trabajo=30, descanso=15)
# HIIT
rut("hiit-tabata", "hiit", "Tabata de 20 minutos", 2, 20, ["grasa", "condicion"], "circuito",
    [["sentadilla-salto", 20], ["escaladores", 20], ["patinador", 20], ["burpee", 20]],
    "Cada ejercicio es un Tabata: 8 vueltas de 20 s fuerte y 10 s de descanso. 1 min de pausa entre ejercicios. Calienta 5 min antes.", rondas=8, trabajo=20, descanso=10)
rut("hiit-40-20", "hiit", "Circuito 40/20", 1, 25, ["grasa", "condicion"], "circuito",
    [["jumping-jacks", 40], ["sentadilla", 40], ["escaladores", 40], ["zancada-atras", 40], ["plancha-saltos", 40], ["lagartija-toque-hombro", 40]],
    "40 s de trabajo y 20 s de descanso, 4 rondas. Si hay impacto que no te va, cambia por la variante fácil.", rondas=4, trabajo=40, descanso=20)
rut("hiit-kb", "hiit", "Kettlebell funcional", 2, 30, ["grasa", "fuerza", "condicion"], "circuito",
    [["kb-swing", "15"], ["thruster", "10"], ["remo-una-mano", "10 por lado"], ["caminata-oso", "20 s"], ["slam-balon", "10"]],
    "5 rondas con 90 s de descanso. Si no tienes kettlebell, usa una mancuerna.", rondas=5)
# Calistenia
rut("cal-base", "calistenia", "Base de calistenia", 1, 35, ["fuerza", "musculo"], "series",
    [["colgarse", "3×20-30 s"], ["dominada-negativa", "4×3-5"], ["lagartija", "4×6-10"], ["remo-australiano", "3×8-10"], ["fondos-silla", "3×10"], ["hollow", "3×20 s"]],
    "Descansa 90 s entre series.")
rut("cal-int", "calistenia", "Calistenia intermedia", 2, 45, ["fuerza", "musculo"], "series",
    [["dominada", "5×4-8"], ["fondos-paralelas", "4×6-10"], ["pike", "4×6-10"], ["remo-australiano", "4×10-12"], ["pistol-asistida", "3×5 por pierna"], ["elevacion-piernas-colgado", "3×8-12"], ["l-sit", "4×10 s"]],
    "Descansa 2 min en dominadas y fondos.")
# Pilates
rut("pil-15", "pilates", "Pilates básico de 15 minutos", 1, 15, ["salud", "flexibilidad", "musculo"], "flujo",
    [["cien", 60], ["una-pierna", 60], ["circulo-pierna", 60], ["rodar-pelota", 45], ["puente-hombros", 60], ["patada-lateral-serie", 90], ["cisne", 45], ["sierra", 60], ["estirar-columna", 60]],
    "Movimiento lento y con la respiración. La calidad gana a la cantidad.")
rut("pil-30", "pilates", "Pilates de 30 minutos", 2, 30, ["musculo", "flexibilidad"], "flujo",
    [["cien", 75], ["roll-up", 60], ["circulo-pierna", 60], ["rodar-pelota", 45], ["una-pierna", 60], ["doble-pierna", 60], ["tijera-pilates", 60], ["criss-cross", 60], ["estirar-columna", 60], ["sierra", 60], ["cisne", 45], ["patada-lateral-serie", 120], ["teaser", 45], ["nadar-pilates", 30], ["plancha-pierna", 60], ["puente-hombros", 60]],
    "Si alguno duele en la espalda baja, usa la variante fácil.")
# Yoga
rut("yoga-despertar", "yoga", "Yoga para despertar", 1, 15, ["flexibilidad", "salud"], "flujo",
    [["respiracion-cuadrada", 120], ["gato-vaca", 60], ["perro-abajo", 45], ["lagarto", 60], ["lagarto", 60], ["pinza-pie", 45], ["montana", 30], ["guerrero-2", 45], ["guerrero-2", 45], ["arbol", 45], ["arbol", 45], ["savasana", 120]],
    "Las posturas por lado se repiten: la segunda vez es del otro lado.", musica=True)
rut("yoga-fuerza", "yoga", "Flujo de fuerza", 2, 30, ["musculo", "flexibilidad"], "flujo",
    [["saludo-sol-a", 240], ["silla-yoga", 45], ["guerrero-1", 45], ["guerrero-1", 45], ["guerrero-2", 45], ["angulo-lateral", 45], ["guerrero-2", 45], ["angulo-lateral", 45], ["triangulo", 45], ["triangulo", 45], ["guerrero-3", 30], ["guerrero-3", 30], ["plancha-yoga", 45], ["barco", 45], ["puente-yoga", 45], ["paloma", 60], ["paloma", 60], ["torsion-supina", 60], ["savasana", 180]],
    "Una respiración por movimiento en los saludos.", musica=True)
rut("yoga-dormir", "yoga", "Yoga para dormir", 1, 15, ["flexibilidad", "salud"], "flujo",
    [["nino", 90], ["gato-vaca", 60], ["mariposa", 90], ["pinza-sentado", 90], ["torsion-supina", 60], ["torsion-supina", 60], ["bebe-feliz", 60], ["piernas-pared", 180], ["respiracion-alterna", 120]],
    "Luz baja y sin pantalla al terminar.", musica=True)
rut("yoga-corredores", "yoga", "Yoga para corredores", 1, 20, ["flexibilidad", "salud"], "flujo",
    [["perro-abajo", 60], ["lagarto", 60], ["lagarto", 60], ["pinza-pie", 45], ["guirnalda", 45], ["paloma", 75], ["paloma", 75], ["pinza-sentado", 75], ["torsion-sentado", 45], ["torsion-sentado", 45], ["piernas-pared", 120], ["savasana", 120]],
    "Ideal el día después de una carrera larga o de pierna.", musica=True)
rut("yoga-silla", "yoga", "Yoga en silla", 1, 15, ["salud", "flexibilidad"], "flujo",
    [["respiracion-cuadrada", 90], ["gato-vaca-silla", 60], ["rotacion-torso", 45], ["cuello-lateral", 40], ["circulos-tobillo", 45], ["sentarse-levantarse", 60], ["equilibrio-pie", 45], ["equilibrio-pie", 45], ["respiracion-alterna", 90]],
    "Para personas mayores, con poca movilidad o en la oficina.", musica=True)
# Movilidad
rut("mov-diaria", "movilidad", "Movilidad diaria de 10 minutos", 1, 10, ["salud", "flexibilidad"], "flujo",
    [["circulos-brazos", 40], ["circulos-cadera", 40], ["gato-vaca", 45], ["hilo-aguja", 60], ["mejor-estiramiento", 75], ["90-90", 60], ["flexor-cadera", 60], ["pantorrilla", 60], ["circulos-tobillo", 40]],
    "Sirve como calentamiento o en días de descanso.")
rut("mov-mayores", "movilidad", "Equilibrio y fuerza para mayores", 1, 20, ["salud"], "flujo",
    [["circulos-tobillo", 45], ["sentarse-levantarse", 60], ["equilibrio-pie", 45], ["equilibrio-pie", 45], ["talon-punta", 60], ["talones-pie", 60], ["lagartija-inclinada", 60], ["remo-liga", 60], ["gato-vaca-silla", 60], ["isquios", 60], ["pantorrilla", 60]],
    "Siempre cerca de una pared o silla firme. Recomendado 2 a 3 veces por semana.")
rut("mov-recuperacion", "movilidad", "Recuperación después de entrenar", 1, 12, ["salud", "flexibilidad"], "flujo",
    [["nino", 60], ["flexor-cadera", 60], ["flexor-cadera", 60], ["isquios", 45], ["isquios", 45], ["cuadriceps", 40], ["cuadriceps", 40], ["pecho-puerta", 40], ["pecho-puerta", 40], ["torsion-supina", 60], ["savasana", 90]],
    "Estira sin dolor: tensión moderada y respiración lenta.")
# Ballet
rut("ballet-barra", "ballet", "Barra en casa", 1, 30, ["tecnica", "flexibilidad", "musculo"], "series",
    [["plie", "2×8 por posición"], ["tendu", "2×8 en cruz"], ["degage", "2×8 en cruz"], ["rond-jambe", "2×8 por sentido"], ["fondu", "2×4 en cruz"], ["releve", "3×12"], ["developpe", "2×4 en cruz"], ["grand-battement", "2×8 en cruz"], ["port-de-bras", "2×4"], ["estiramiento-bailarina", "30 s por estiramiento"]],
    "Silla firme como barra, piso que no resbale y calcetas o zapatillas. Rotación desde la cadera, nunca desde las rodillas.")
rut("ballet-centro", "ballet", "Equilibrios y saltos", 2, 25, ["tecnica", "condicion"], "series",
    [["passe-balance", "4×5-10 s por lado"], ["arabesque", "3×10 s por lado"], ["pirueta-prep", "4×3 por lado"], ["echappe", "2×8"], ["saute", "2×8"], ["changement", "2×8"]],
    "Calienta con la barra antes. Los saltos solo en piso con algo de amortiguación.")
rut("ballet-fuerza", "ballet", "Fuerza para bailarinas", 1, 25, ["musculo", "tecnica"], "series",
    [["pies-liga", "2×10 por pie"], ["releve", "3×15"], ["puente-una-pierna", "3×10 por pierna"], ["abduccion-lateral", "3×15 por lado"], ["core-bailarina", "2×10"], ["plancha-lateral", "3×20 s por lado"], ["perro-pajaro", "3×10 por lado"]],
    "Complementa las clases: pies, tobillos, cadera y centro.")
# Natación
rut("nat-tecnica", "natacion", "Técnica de crol", 1, 40, ["tecnica", "condicion"], "sesion",
    [["crol", "200 m suave de calentamiento"], ["patada-tabla", "4×25 m"], ["alcance", "4×25 m"], ["dedos-agua", "4×25 m"], ["streamline", "6 empujes"], ["crol", "4×50 m técnica limpia, 30 s de descanso"], ["espalda", "100 m suave"]],
    "Unos 800 m. Descansa lo que necesites entre ejercicios.")
rut("nat-resistencia", "natacion", "Resistencia", 2, 45, ["condicion", "grasa"], "sesion",
    [["crol", "300 m de calentamiento combinando estilos"], ["serie-50", "8×50 m / 20 s"], ["pull-buoy", "4×50 m"], ["piramide", "50-100-150-100-50"], ["espalda", "100 m suave"]],
    "Unos 1,600 m.")
rut("nat-velocidad", "natacion", "Velocidad y fuerza en el agua", 3, 50, ["condicion", "fuerza"], "sesion",
    [["crol", "400 m de calentamiento"], ["punos", "4×25 m"], ["velocidad-25", "6×25 m / 40 s"], ["pull-buoy", "4×100 m / 20 s"], ["patada-lado", "4×25 m"], ["continuo-400", "400 m suave"]],
    "Unos 1,900 m.")
rut("nat-seco", "natacion", "Fuerza fuera del agua para nadar", 1, 25, ["fuerza", "salud"], "series",
    [["rotacion-externa", "2×15 por brazo"], ["y-t-w", "2×8 cada letra"], ["aperturas-liga", "3×15"], ["remo-liga", "3×12"], ["plancha", "3×30 s"], ["superman", "3×10"], ["sentadilla-salto", "3×6"]],
    "Protege los hombros y da potencia para las salidas y vueltas.")
# Bici
rut("bici-base", "bici", "Rodada base", 1, 45, ["condicion", "grasa", "salud"], "sesion",
    [["ajuste-bici", "Revisa sillín, casco y luces"], ["zona2-bici", "45 min a ritmo de conversación"]],
    "Si vas en ruta, por calles tranquilas o ciclovía.")
rut("bici-intervalos", "bici", "Intervalos en bici", 2, 50, ["condicion", "grasa"], "sesion",
    [["zona2-bici", "10 min de calentamiento"], ["intervalos-4x4", "4×4 min fuerte / 3 min suave"], ["zona2-bici", "10 min de enfriamiento"]])
rut("bici-casa", "bici", "Bici fija en casa", 2, 35, ["grasa", "condicion"], "sesion",
    [["zona2-bici", "8 min de calentamiento"], ["cadencia", "6×1 min / 1 min"], ["sprints-bici", "6×20 s / 2 min"], ["pierna-unica", "4×30 s por pierna"], ["zona2-bici", "5 min suave"]])
# Box
rut("box-basico", "box", "Box en casa para empezar", 1, 30, ["tecnica", "condicion", "grasa"], "series",
    [["guardia", "2×1 min"], ["pies-box", "3×1 min"], ["jab", "3×20"], ["recto", "3×20"], ["combo-1-2", "3×20"], ["combo-1-1-2", "3×15"], ["sombra", "3 rounds de 2 min"], ["giro-ruso", "3×20 toques"]],
    "Frente a un espejo. Golpes sueltos: nunca estires el codo de golpe.")
rut("box-costal", "box", "Costal", 2, 40, ["condicion", "grasa", "fuerza"], "series",
    [["cuerda-box", "3 rounds de 2 min"], ["vendaje", "Vendas y guantes"], ["combo-1-2-3", "3×15"], ["combo-2-3-2", "3×12"], ["costal", "5 rounds de 3 min / 1 min"], ["plancha", "3×40 s"]],
    "Si no hay costal, los rounds van de sombra.")
rut("box-cardio", "box", "Cardio de boxeador", 2, 30, ["grasa", "condicion"], "circuito",
    [["sombra", 60], ["escaladores", 40], ["combo-1-2", 40], ["esquiva", 40], ["agacharse", 40], ["sentadilla-salto", 30]],
    "4 rondas con 20 s de descanso entre ejercicios.", rondas=4, trabajo=40, descanso=20)
# Correr
rut("correr-inicio", "correr", "De cero a trotar", 1, 30, ["condicion", "grasa", "salud"], "sesion",
    [["caminar-trotar", "8×(1 min trote / 2 min caminando)"]],
    "Semana a semana: más trote y menos caminata hasta 20 min seguidos.")
rut("correr-base", "correr", "Trote fácil con rectas", 2, 40, ["condicion"], "sesion",
    [["tecnica-correr", "2×20 m cada uno"], ["trote-facil", "30 min"], ["rectas", "6×20 s"]],
    "Ábrela en la app de GPS para medir ritmo y distancia.")
rut("correr-calidad", "correr", "Fartlek", 2, 40, ["condicion", "grasa"], "sesion",
    [["fartlek-correr", "10 min suave, 8×(1 min fuerte / 1 min suave), 10 min suave"]])

RUTINAS = R
