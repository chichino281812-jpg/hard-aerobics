# Voz de Cristina para el coach de técnica (reps y correcciones) y el coach de carrera que reacciona.
NUM = ["Una", "Dos", "Tres", "Cuatro", "Cinco", "Seis", "Siete", "Ocho", "Nueve", "Diez", "Once", "Doce", "Trece", "Catorce", "Quince", "Dieciséis", "Diecisiete", "Dieciocho", "Diecinueve", "Veinte"]
B = {}
B["reps"] = [("n%02d" % (i + 1), t + ".") for i, t in enumerate(NUM)]
B["tec"] = [
    ("c-profundo", "Baja más. Más profundo."),
    ("c-pecho", "Pecho arriba."),
    ("c-cadera", "Sube con el pecho, no con la cadera."),
    ("c-talones", "Talones pegados al piso."),
    ("c-bloquea", "Termina arriba. Estira completo."),
    ("c-bloquea-cadera", "Aprieta glúteos y bloquea la cadera."),
    ("c-barra-cerca", "La barra pegada al cuerpo."),
    ("c-recto", "Sube la barra derecha."),
    ("c-controla", "Controla la bajada."),
    ("c-rango", "Rango completo."),
    ("c-linea", "Cuerpo en línea. Cadera firme."),
    ("c-codos", "Codos quietos."),
    ("c-impulso", "Sin impulso. Con control."),
    ("c-barbilla", "Barbilla arriba de la barra."),
    ("c-extiende", "Estira los brazos abajo."),
    ("c-abdomen", "Aprieta el abdomen. No arquees."),
    ("b-buena1", "¡Buena!"),
    ("b-buena2", "¡Eso es!"),
    ("b-buena3", "Así. Perfecta."),
    ("v-lenta", "Se está frenando la barra. Una o dos más y ya."),
    ("v-para", "Perdiste mucha velocidad. Hasta ahí. Buena serie."),
    ("s-listo", "Listo, ya te veo. Empieza cuando quieras."),
    ("s-fin", "Serie terminada. Mira tu reporte."),
    ("s-nove", "No te veo completo. Aléjate un poco de la cámara."),
]
B["run"] = [
    ("r-rapido", "Vas más rápido de lo que toca hoy. Suelta un poco y guarda para el final."),
    ("r-enritmo", "Vas en el ritmo justo. Así."),
    ("r-lento", "Vas un poco lento. Aprieta tantito."),
    ("r-mejorkm", "Este kilómetro fue más rápido que el anterior."),
    ("r-peorkm", "Este fue más lento que el anterior. Sin bronca, mantén."),
    ("r-igualkm", "Mismo ritmo que el kilómetro pasado. Muy parejo."),
    ("r-mejorult", "Vas mejor que en tu última carrera."),
    ("r-igualult", "Vas parejo con tu última carrera."),
    ("r-peorult", "Vas atrás de tu última carrera. Todavía hay tiempo."),
    ("r-mitad", "Ya vas a la mitad."),
    ("r-medio", "Te falta medio kilómetro."),
    ("r-ultimo", "Último kilómetro. Vacíate."),
    ("r-record", "Vas para tu mejor tiempo. No aflojes."),
    ("r-m1", "Hombros sueltos. Respira profundo."),
    ("r-m2", "Brazos atrás. Zancada corta y rápida."),
    ("r-m3", "Esto es lo que te hace fuerte."),
    ("r-m4", "Mira al frente y mantén la postura."),
    ("r-m5", "Cada paso cuenta. Sigue."),
    ("r-m6", "Tu cuerpo puede más de lo que crees."),
    ("r-m7", "Corre ligero, como si el piso quemara."),
]
def tag(k, n):
    if k == "reps" or n.startswith("b-") or n in ("r-ultimo", "r-record"): return "[excited]"
    if k == "run" and n.startswith("r-m"): return "[confident]"
    return "[confident]"
def items(k): return B[k]
def prompt(k): return " [long pause] ".join(f"{tag(k, n)} {t}" for n, t in B[k])
if __name__ == "__main__":
    import json
    P = {k: prompt(k) for k in B}
    json.dump(P, open("prompts.json", "w"), ensure_ascii=False, indent=1)
    for k, v in P.items(): print(k, len(B[k]), len(v))
