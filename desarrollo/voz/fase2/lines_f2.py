# Fase 2 (hipertrofia) y semana de fiestas: líneas nuevas de voz. Cristina Campos, eleven_v4.
W, X, C = "[warmly]", "[excited]", "[confident]"
B = {}
B["f1"] = [
 ("intro_t40", W, "Empezamos. Hoy son cuarenta minutos de trote fácil, de corrido y sin intervalos. Ritmo de conversación todo el tiempo."),
 ("intro_t45", W, "Empezamos. Hoy son cuarenta y cinco minutos de trote fácil, de corrido y sin intervalos. Ritmo de conversación todo el tiempo."),
 ("intro_j30", W, "Empezamos. Primero van treinta minutos de trote fácil, de corrido. Las cuatro rectas van hasta el final. Yo te aviso."),
 ("intro_f8", W, "Empezamos. Hoy toca fartlek: diez minutos de trote suave para calentar, luego ocho cambios de un minuto fuerte y un minuto suave, y diez minutos para cerrar. Yo te aviso en cada cambio."),
 ("intro_f10", W, "Empezamos. Hoy toca fartlek: diez minutos de trote suave para calentar, luego diez cambios de un minuto fuerte y un minuto suave, y diez minutos para cerrar. Yo te aviso en cada cambio."),
 ("intro_f6", W, "Empezamos. Hoy toca fartlek largo: diez minutos de trote suave para calentar, luego seis cambios de dos minutos fuerte y uno suave, y diez minutos para cerrar. Yo te aviso en cada cambio."),
 ("falta1_fartlek", W, "Falta un minuto de calentamiento. Luego empiezan los cambios. Fuerte es como siete u ocho de diez, sin llegar al sprint. En los suaves, trota despacio, pero no camines."),
 ("cierre_f", W, "Se acabaron los cambios. Bien hecho."),
 ("cierre10", W, "Ahora, diez minutos de trote suave para cerrar."),
]
B["f2"] = [
 ("f1", X, "Cambio uno. ¡Fuerte!"), ("f2", X, "Cambio dos. ¡Fuerte!"), ("f3", X, "Cambio tres. ¡Fuerte!"),
 ("f4", X, "Cambio cuatro. ¡Fuerte!"), ("f5", X, "Cambio cinco. ¡Fuerte!"), ("f6", X, "Cambio seis. ¡Fuerte!"),
 ("f7", X, "Cambio siete. ¡Fuerte!"), ("f8", X, "Cambio ocho. ¡Fuerte!"), ("f9", X, "Cambio nueve. ¡Fuerte!"),
 ("f_ult", X, "Último cambio. ¡Fuerte!"), ("recta_ult", X, "Última recta. ¡Rápido!"),
 ("f_mitad", C, "Vas a la mitad. Sostenlo."),
]
B["f3"] = [
 ("intro_tempo15", W, "Empezamos. Hoy toca tempo: diez minutos de trote suave para calentar, luego quince minutos a ritmo de tempo, y diez minutos para cerrar. Yo te aviso."),
 ("intro_tempo2x10", W, "Empezamos. Hoy toca tempo en dos bloques: diez minutos de trote suave, luego dos bloques de diez minutos a ritmo de tempo, con dos minutos suaves en medio, y diez minutos para cerrar."),
 ("falta1_tempo", W, "Falta un minuto de calentamiento. El tempo es cómodo pero fuerte, como siete de diez: puedes decir unas cuantas palabras, pero no platicar."),
 ("tempo_go", C, "Empieza el tempo. Encuentra tu ritmo y sostenlo parejo."),
 ("tempo_go2", C, "Segundo bloque de tempo. Mismo ritmo que el primero."),
 ("tempo_mitad", C, "Vas a la mitad del tempo. Parejo. No aceleres todavía."),
 ("tempo_falta1", C, "Falta un minuto de tempo. Sostenlo hasta el final."),
 ("tempo_fin", W, "Se acabó el tempo. Bien hecho."),
 ("tempo_rec", W, "Dos minutos de trote suave. Recupera, que viene el segundo bloque."),
]
B["f4"] = [
 ("intro_800_4", W, "Empezamos. Primero, quince minutos de trote suave para calentar. Después vienen cuatro repeticiones de ochocientos metros. Yo te aviso."),
 ("intro_800_5", W, "Empezamos. Primero, quince minutos de trote suave para calentar. Después vienen cinco repeticiones de ochocientos metros. Yo te aviso."),
 ("falta1_800", W, "Falta un minuto de calentamiento. Luego viene el primer ochocientos: dos vueltas a la pista, fuerte pero parejo, como ocho de diez. Cuando lo termines, toca el botón."),
 ("o1", X, "Ochocientos número uno. ¡Vamos!"), ("o2", X, "Ochocientos número dos. ¡Vamos!"),
 ("o3", X, "Ochocientos número tres. ¡Vamos!"), ("o4", X, "Ochocientos número cuatro. ¡Vamos!"),
 ("o_ult", X, "Último ochocientos. ¡Vamos!"),
 ("rec800", W, "Bien hecho. Dos minutos de trote suave."),
 ("cierre800", W, "Listo, se acabaron los ochocientos. Ahora, diez minutos de trote suave para cerrar."),
]
B["f5"] = [
 ("intro_5k", W, "Empezamos. Hoy es la prueba de cinco kilómetros. Primero, diez minutos de trote suave para calentar. Yo te aviso cuándo arranca."),
 ("falta1_5k", W, "Falta un minuto de calentamiento. Luego vienen los cinco kilómetros: un esfuerzo fuerte y parejo, que puedas sostener hasta el final. Si traes el GPS, la prueba se cierra sola al llegar a cinco kilómetros."),
 ("go5k", X, "Prueba de cinco kilómetros. ¡Vamos!"),
 ("cierre5k", W, "Prueba terminada. Anota tu tiempo en tus pruebas. Ahora, cinco minutos de trote suave para cerrar."),
 ("p38", W, "El músculo se construye en el gimnasio, pero el motor se construye aquí, a ritmo cómodo. Los dos te hacen atleta."),
 ("p39", W, "Respira unos segundos solo por la nariz. Si puedes, vas bien. Si no, bájale tantito."),
 ("p41", W, "Lo que haces cada semana pesa más que lo que haces un día. Esta carrera es una más en la cuenta. Súmala."),
]
B["f6"] = [
 ("p31", W, "Roger Bannister corrió la milla en menos de cuatro minutos en mil novecientos cincuenta y cuatro. Estudiaba medicina y entrenaba a la hora de la comida. No necesitas más tiempo. Necesitas usar bien el que tienes."),
 ("p32", W, "En mil novecientos ochenta y nueve, en Berlín, el mexicano Arturo Barrios rompió el récord mundial de diez mil metros. Así se construye: con paciencia, kilómetro por kilómetro."),
 ("p33", W, "Kipchoge dice que solo los disciplinados son libres. La disciplina de hoy es esta: terminar la carrera como la planeaste."),
 ("p34", W, "Séneca escribió que, mientras aplazamos, la vida se nos pasa. Hoy no aplazaste."),
 ("p35", W, "Marco Aurelio se decía al amanecer: me levanto a hacer el trabajo de un ser humano. Hoy tu trabajo es correr, y ya lo estás haciendo."),
]
B["f7"] = [
 ("p36", W, "Emil Zátopek decía: si quieres correr, corre una milla; si quieres vivir otra vida, corre un maratón. Hoy no es maratón, pero sí es otra versión de ti."),
 ("p37", W, "Lorena Ramírez, corredora rarámuri, ha ganado ultramaratones en huaraches y falda. El equipo ayuda. Las ganas hacen el resto."),
 ("p40", W, "Ana Gabriela Guevara, de Nogales, Sonora, fue campeona del mundo de cuatrocientos metros en París, en dos mil tres. Todo empieza con entrenamientos como este."),
 ("p42", W, "Steve Prefontaine decía que dar menos que tu mejor esfuerzo es desperdiciar el don. Hoy tu mejor esfuerzo es correr bien, no correr de más."),
]
def prompt(k): return " [long pause] ".join(f"{t} {x}" for _, t, x in B[k])
if __name__ == "__main__":
    import json
    out = {k: prompt(k) for k in B}
    json.dump(out, open("/home/claude/work/f2voz/prompts.json", "w"), ensure_ascii=False, indent=1)
    tot = sum(len(v) for v in out.values())
    for k, v in out.items(): print(k, len(B[k]), len(v))
    print("chars", tot, "lines", sum(len(v) for v in B.values()))
