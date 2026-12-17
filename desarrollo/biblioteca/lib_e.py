# Programas: planes de varias semanas que progresan, con prueba al inicio y al final.
# Cada sesión lleva "bloques" en el mismo formato que Mi plan, para reusar renderBlocks y el temporizador.
from lib_d import RUTINAS

RUT = {r["id"]: r for r in RUTINAS}
PROGRAMAS = []


def it(i, v):
    return {"id": i, "seg": v} if isinstance(v, int) else {"id": i, "dosis": v}


def B(nombre, formato, items, rondas=None, trabajo=None, descanso=None, nota=None, musica=None, pausa=None):
    b = {"nombre": nombre, "formato": formato, "items": [it(*x) for x in items]}
    for k, v in (("rondas", rondas), ("trabajo", trabajo), ("descanso", descanso), ("nota", nota), ("musica", musica), ("pausa", pausa)):
        if v:
            b[k] = v
    return b


def R(rid, **mod):
    """Bloques de una rutina de la biblioteca, con cambios (rondas, trabajo, descanso, nota)."""
    r = RUT[rid]
    b = B(r["n"], r["fmt"], r["items"], r.get("rondas"), r.get("trabajo"), r.get("descanso"), r.get("notas"), r.get("musica"))
    b.update({k: v for k, v in mod.items() if v is not None})
    return b


def S(t, mins, *bloques, nota=None, prueba=False, med=None, r=None):
    s = {"t": t, "min": mins, "b": list(bloques)}
    if nota: s["nota"] = nota
    if prueba: s["prueba"] = True
    if med: s["med"] = med
    if r: s["r"] = r
    return s


def W(foco, *sesiones):
    return {"f": foco, "s": list(sesiones)}


def prog(id, d, n, nv, dias, meta, para, pruebas, semanas, req=None, eq=None, edad=None, desc=None):
    p = {"id": id, "d": d, "n": n, "nv": nv, "dias": dias, "meta": meta, "para": para, "pruebas": pruebas, "sem": semanas}
    if req: p["req"] = req
    if eq: p["eq"] = eq
    if edad: p["edad"] = edad
    if desc: p["desc"] = desc
    PROGRAMAS.append(p)


def T(id, t, u, mejor, c):
    return {"id": id, "t": t, "u": u, "mejor": mejor, "c": c}


CAL_CORRER = "Calienta 5 min caminando rápido y enfría 5 min caminando."

# ---------------------------------------------------------------- correr
def corre(dosis, nota=CAL_CORRER):
    return B("Trote con caminata", "sesion", [["caminar-trotar", dosis]], nota=nota)

prog("correr-0-5k", "correr", "De 0 a 5 km", 1, 3,
     "Correr 5 km, o 30 minutos, sin parar.",
     "Si hoy caminas 20 a 30 minutos sin problema y quieres correr tu primer 5 km.",
     [T("trote", "Minutos trotando sin parar", "min", "mas", "Calienta 5 min caminando. Trota a ritmo de conversación hasta que necesites caminar y anota los minutos.")],
     [W("Aprende a alternar trote y caminata",
        S("Prueba inicial y primer trote", 30, corre("Prueba, luego 15 min caminando rápido"), prueba=True),
        S("Trote con caminata", 30, corre("8 × (1 min trotando + 1 min 30 s caminando)")),
        S("Trote con caminata", 30, corre("8 × (1 min trotando + 1 min 30 s caminando)"))),
      W("Tramos un poco más largos",
        *[S("Trote con caminata", 30, corre("6 × (1 min 30 s trotando + 2 min caminando)")) for _ in range(3)]),
      W("Tus primeros 3 minutos seguidos",
        *[S("Trote con caminata", 30, corre("2 × (1 min 30 s trotando, 1 min 30 s caminando, 3 min trotando, 3 min caminando)")) for _ in range(3)]),
      W("Llegas a 5 minutos seguidos",
        *[S("Trote con caminata", 32, corre("3 min trotando, 1 min 30 s caminando, 5 min trotando, 2 min 30 s caminando, 3 min trotando, 1 min 30 s caminando, 5 min trotando")) for _ in range(3)]),
      W("La semana del salto",
        S("Trote con caminata", 34, corre("3 × (5 min trotando + 3 min caminando)")),
        S("Trote con caminata", 34, corre("3 × (5 min trotando + 3 min caminando)")),
        S("Dos tramos de 8 min", 31, corre("8 min trotando, 5 min caminando, 8 min trotando"))),
      W("Tus primeros 20 minutos",
        S("Trote con caminata", 34, corre("5 min trotando, 3 min caminando, 8 min trotando, 3 min caminando, 5 min trotando")),
        S("Dos tramos de 10 min", 33, corre("2 × (10 min trotando + 3 min caminando)")),
        S("20 min sin parar", 30, corre("20 min trotando sin parar, muy suave"))),
      W("25 minutos seguidos",
        *[S("25 min sin parar", 35, corre("25 min trotando sin parar")) for _ in range(3)]),
      W("Prueba final",
        S("28 min sin parar", 38, corre("28 min trotando sin parar")),
        S("30 min suaves", 40, corre("30 min trotando muy suave")),
        S("Prueba final: tu 5 km", 45, corre("Corre 5 km o 30 min sin parar, lo que llegue primero"), prueba=True))])

prog("correr-5-10k", "correr", "De 5 a 10 km", 2, 3,
     "Correr 10 km seguidos a ritmo cómodo.",
     "Si ya corres 5 km o 30 minutos sin parar.",
     [T("km", "Kilómetros seguidos a ritmo de conversación", "km", "mas", "Corre suave, pudiendo hablar, hasta que necesites parar o lleguen los 70 min. Anota los km.")],
     [W("Base: un día fácil, uno de calidad y uno largo",
        S("Prueba inicial", 60, B("Prueba", "sesion", [["trote-facil", "Corre suave hasta donde llegues"]]), prueba=True),
        S("Rectas", 30, B("Fácil con rectas", "sesion", [["trote-facil", "20 min"], ["rectas", "6 × 20 s"]])),
        S("Larga", 45, B("Larga", "sesion", [["larga-correr", "6 km muy suave"]]))),
      W("Cambios de ritmo",
        S("Fácil", 30, B("Fácil", "sesion", [["trote-facil", "30 min"]])),
        S("Fartlek", 35, B("Fartlek", "sesion", [["fartlek-correr", "6 × (1 min fuerte + 2 min suave)"]])),
        S("Larga", 48, B("Larga", "sesion", [["larga-correr", "6.5 km"]]))),
      W("Ritmo sostenido",
        S("Fácil", 35, B("Fácil", "sesion", [["trote-facil", "35 min"]])),
        S("Tempo", 40, B("Tempo", "sesion", [["tempo-correr", "2 × 8 min a ritmo fuerte y parejo, 3 min suave entre tramos"]])),
        S("Larga", 52, B("Larga", "sesion", [["larga-correr", "7 km"]]))),
      W("Descarga: menos volumen para asimilar",
        S("Fácil", 30, B("Fácil", "sesion", [["trote-facil", "30 min"]])),
        S("Rectas", 30, B("Fácil con rectas", "sesion", [["trote-facil", "20 min"], ["rectas", "6 × 20 s"]])),
        S("Larga", 45, B("Larga", "sesion", [["larga-correr", "6 km"]]))),
      W("Sube la larga",
        S("Fácil", 35, B("Fácil", "sesion", [["trote-facil", "35 min"]])),
        S("Fartlek", 40, B("Fartlek", "sesion", [["fartlek-correr", "8 × (1 min fuerte + 1 min 30 s suave)"]])),
        S("Larga", 58, B("Larga", "sesion", [["larga-correr", "8 km"]]))),
      W("Más tiempo a ritmo",
        S("Fácil", 40, B("Fácil", "sesion", [["trote-facil", "40 min"]])),
        S("Tempo", 45, B("Tempo", "sesion", [["tempo-correr", "2 × 10 min a ritmo fuerte, 3 min suave entre tramos"]])),
        S("Larga", 65, B("Larga", "sesion", [["larga-correr", "9 km"]]))),
      W("La larga llega a 10",
        S("Fácil", 35, B("Fácil", "sesion", [["trote-facil", "35 min"]])),
        S("Fartlek", 40, B("Fartlek", "sesion", [["fartlek-correr", "6 × (2 min fuerte + 2 min suave)"]])),
        S("Larga", 72, B("Larga", "sesion", [["larga-correr", "10 km, sin ver el reloj"]]))),
      W("Afloja y prueba",
        S("Fácil", 30, B("Fácil", "sesion", [["trote-facil", "30 min"]])),
        S("Rectas", 25, B("Fácil con rectas", "sesion", [["trote-facil", "15 min"], ["rectas", "4 × 20 s"]])),
        S("Prueba final: 10 km", 75, B("Prueba", "sesion", [["larga-correr", "10 km a ritmo de conversación"]]), prueba=True))])

# ---------------------------------------------------------------- calistenia
def dom(colg, esc, aus, neg, extra=None, hol="3 × 20 s"):
    items = [["colgarse", colg]] if colg else []
    if esc: items.append(["escapular", esc])
    items += [["remo-australiano", aus], ["dominada-negativa", neg]]
    if extra: items.append(extra)
    items.append(["hollow", hol])
    return B("Fuerza para jalar", "series", items, nota="Descansa 90 s entre series. Si algo duele en el hombro, para.")

prog("cal-dominada", "calistenia", "Tu primera dominada", 2, 3,
     "Hacer una dominada completa, sin balanceo.",
     "Si tienes una barra y todavía no te sale ninguna dominada, o te sale una a medias.",
     [T("colg", "Segundos colgado del tubo", "s", "mas", "Brazos estirados y hombros activos. Para el reloj al soltarte."),
      T("neg", "Segundos bajando en una negativa", "s", "mas", "Sube con un salto o una silla hasta la barbilla sobre el tubo y baja lo más lento que puedas."),
      T("dom", "Dominadas seguidas", "rep", "mas", "Desde brazos estirados, sin balanceo, barbilla arriba del tubo. 0 también cuenta.")],
     [W("Agarre y hombros",
        S("Prueba inicial", 20, B("Calienta", "series", [["circulos-brazos", "10 por lado"], ["escapular", "2 × 5"]]), prueba=True),
        S("Día de jalón", 35, dom("3 × 20 s", "3 × 6", "3 × 6-8", "3 × 2 (3 s bajando)")),
        S("Día de jalón", 35, dom("3 × 20 s", "3 × 6", "3 × 6-8", "3 × 2 (3 s bajando)"))),
      W("Más tiempo bajando",
        *[S("Día de jalón", 35, dom("3 × 25 s", "3 × 8", "3 × 8-10", "3 × 3 (4 s bajando)", hol="3 × 25 s")) for _ in range(3)]),
      W("Volumen",
        *[S("Día de jalón", 40, dom("3 × 30 s", "3 × 10", "4 × 8", "4 × 3 (5 s bajando)", hol="3 × 30 s")) for _ in range(3)]),
      W("Descarga",
        *[S("Día de jalón ligero", 25, dom("2 × 30 s", None, "3 × 8", "3 × 2 (5 s bajando)", hol="2 × 30 s")) for _ in range(3)]),
      W("Primeros intentos",
        *[S("Día de jalón", 40, dom("3 × 40 s", None, "4 × 10", "4 × 4 (6 s bajando)", ["dominada-supina", "3 intentos, ayúdate con un salto"], "3 × 30 s")) for _ in range(3)]),
      W("Supinas",
        *[S("Día de jalón", 40, dom("2 × 45 s", None, "4 × 12", "4 × 5 (6 s bajando)", ["dominada-supina", "4 × 1-2"], "3 × 35 s")) for _ in range(3)]),
      W("Dominadas de verdad",
        *[S("Día de jalón", 40, B("Fuerza para jalar", "series", [["dominada", "5 × 1 (2 min de descanso; si no sale, negativa de 8 s)"], ["dominada-negativa", "3 × 4 (8 s bajando)"], ["remo-australiano", "3 × 12"], ["hollow", "3 × 40 s"]])) for _ in range(3)]),
      W("Prueba final",
        S("Día de jalón", 35, B("Fuerza para jalar", "series", [["dominada", "4 × 1-2"], ["dominada-negativa", "3 × 3 (8 s)"], ["remo-australiano", "3 × 10"]])),
        S("Día ligero", 20, B("Ligero", "series", [["colgarse", "2 × 30 s"], ["escapular", "2 × 8"], ["remo-australiano", "2 × 8"]])),
        S("Prueba final", 25, B("Calienta", "series", [["circulos-brazos", "10 por lado"], ["escapular", "2 × 5"], ["colgarse", "1 × 15 s"]]), prueba=True))],
     eq=["barra"])

def lag(principal, extra, plancha):
    items = [principal] + ([extra] if extra else []) + [["superman", "3 × 12"], ["plancha", plancha]]
    return B("Empuje y core", "series", items, nota="Descansa 60 a 90 s entre series. Cuerpo recto de cabeza a talones en todas.")

prog("cal-lagartijas", "calistenia", "De 0 a 20 lagartijas", 1, 3,
     "Hacer 20 lagartijas seguidas, o el doble de las que hacías al empezar.",
     "Si hoy no te sale ninguna lagartija o solo unas cuantas.",
     [T("lag", "Lagartijas seguidas", "rep", "mas", "Pecho a un puño del piso, cuerpo recto. Si todavía no sale ninguna, hazla con las manos en una mesa y anótalo."),
      T("pla", "Segundos de plancha", "s", "mas", "Antebrazos en el piso, cuerpo recto. Para cuando la cadera se caiga.")],
     [W("Manos en alto",
        S("Prueba inicial", 15, B("Calienta", "series", [["circulos-brazos", "10 por lado"], ["lagartija-inclinada", "1 × 5"]]), prueba=True),
        S("Empuje", 25, lag(["lagartija-inclinada", "4 × 8"], None, "3 × 20 s")),
        S("Empuje", 25, lag(["lagartija-inclinada", "4 × 8"], None, "3 × 20 s"))),
      W("Más repeticiones",
        *[S("Empuje", 25, lag(["lagartija-inclinada", "4 × 12"], None, "3 × 25 s")) for _ in range(3)]),
      W("Bajas las manos",
        *[S("Empuje", 30, lag(["lagartija-rodillas", "4 × 8"], ["lagartija-inclinada", "2 × 12"], "3 × 30 s")) for _ in range(3)]),
      W("Primeras completas",
        *[S("Empuje", 30, lag(["lagartija-rodillas", "4 × 12"], ["lagartija", "3 × 2"], "3 × 35 s")) for _ in range(3)]),
      W("Series cortas",
        *[S("Empuje", 30, lag(["lagartija", "5 × 3-4"], ["lagartija-rodillas", "2 × 12"], "3 × 40 s")) for _ in range(3)]),
      W("Series más largas",
        *[S("Empuje", 30, lag(["lagartija", "5 × 5-6"], ["fondos-silla", "3 × 8"], "3 × 45 s")) for _ in range(3)]),
      W("Volumen",
        *[S("Empuje", 30, lag(["lagartija", "4 × 8"], ["fondos-silla", "3 × 10"], "3 × 50 s")) for _ in range(3)]),
      W("Prueba final",
        S("Empuje", 30, lag(["lagartija", "3 × 10"], None, "3 × 45 s")),
        S("Ligero", 20, lag(["lagartija", "2 × 6"], None, "2 × 30 s")),
        S("Prueba final", 15, B("Calienta", "series", [["circulos-brazos", "10 por lado"], ["lagartija-inclinada", "1 × 5"]]), prueba=True))])

# ---------------------------------------------------------------- en casa
def casaA(r, d):
    return B("Día A: pierna y empuje", "circuito", [["sentadilla", d[0]], ["lagartija-inclinada", d[1]], ["zancada-atras", d[2]], ["fondos-silla", d[3]], ["plancha", d[4]]],
             rondas=r, nota="Sin descanso entre ejercicios; 1 min entre rondas.")
def casaB(r, d):
    return B("Día B: cadera, espalda y core", "circuito", [["puente-gluteo", d[0]], ["remo-invertido-mesa", d[1]], ["subida-escalon", d[2]], ["superman", d[3]], ["bicho-muerto", d[4]]],
             rondas=r, nota="Sin descanso entre ejercicios; 1 min entre rondas. Sin mesa firme, cambia el remo por superman.")
def casaA2(s):
    return B("Día A: pierna y empuje", "series", [["bulgara-silla", s + " × 8 por pierna"], ["lagartija", s + " × 6-10 (o con rodillas)"], ["zancada-caminando", s + " × 10 por pierna"], ["fondos-silla", s + " × 10-12"], ["plancha-lateral", "3 × 25 s por lado"]],
             nota="Descansa 60 a 90 s entre series. Termina cada serie con 1 o 2 repeticiones en reserva.")
def casaB2(s):
    return B("Día B: cadera, espalda y core", "series", [["puente-una-pierna", s + " × 10 por pierna"], ["remo-invertido-mesa", s + " × 8-10"], ["sentadilla-pared", s + " × 45 s"], ["superman", s + " × 12"], ["bicho-muerto", "3 × 10 por lado"]],
             nota="Descansa 60 a 90 s entre series.")

A1 = ("10", "8", "8 por pierna", "8", "20 s"); B1 = ("12", "6", "8 por pierna", "10", "8 por lado")
A3 = ("15", "12", "10 por pierna", "12", "30 s"); B3 = ("15", "8", "10 por pierna", "12", "10 por lado")

prog("casa-fuerza-8", "casa", "Fuerza en casa: 8 semanas", 1, 3,
     "Más fuerza en todo el cuerpo sin ir al gimnasio.",
     "Si empiezas o regresas a entrenar y quieres hacerlo en casa, sin equipo.",
     [T("sent", "Sentadillas en 1 minuto", "rep", "mas", "Cadera a la altura de las rodillas o un poco abajo. Cuenta solo las bien hechas."),
      T("pla", "Segundos de plancha", "s", "mas", "Antebrazos en el piso, cuerpo recto. Para cuando la cadera se caiga.")],
     [W("Aprende los movimientos: 2 rondas",
        S("Prueba inicial y día A", 30, casaA(2, A1), prueba=True), S("Día B", 25, casaB(2, B1)), S("Día A", 25, casaA(2, A1))),
      W("3 rondas",
        S("Día B", 30, casaB(3, B1)), S("Día A", 30, casaA(3, A1)), S("Día B", 30, casaB(3, B1))),
      W("Más repeticiones",
        S("Día A", 35, casaA(3, A3)), S("Día B", 35, casaB(3, B3)), S("Día A", 35, casaA(3, A3))),
      W("4 rondas",
        S("Día B", 40, casaB(4, B3)), S("Día A", 40, casaA(4, A3)), S("Día B", 40, casaB(4, B3))),
      W("Variantes más difíciles",
        S("Día A", 40, casaA2("3")), S("Día B", 40, casaB2("3")), S("Día A", 40, casaA2("3"))),
      W("Series y control",
        S("Día B", 40, casaB2("3")), S("Día A", 40, casaA2("3")), S("Día B", 40, casaB2("3"))),
      W("Una serie más",
        S("Día A", 45, casaA2("4")), S("Día B", 45, casaB2("4")), S("Día A", 45, casaA2("4"))),
      W("Descarga y prueba final",
        S("Día B ligero", 30, casaB2("2")), S("Día A ligero", 30, casaA2("2")), S("Prueba final", 20, B("Calienta", "circuito", [["sentadilla", "10"], ["perro-pajaro", "6 por lado"], ["marcha-rodillas", "45 s"]], rondas=1), prueba=True))])

def quema(trab, desc, rondas):
    return B("Cardio a intervalos", "circuito", [["jumping-jacks", trab], ["sentadilla", trab], ["escaladores", trab], ["zancada-atras", trab], ["marcha-rodillas", trab], ["lagartija-inclinada", trab]],
             rondas=rondas, trabajo=trab, descanso=desc, nota="Sin salto: cambia jumping jacks por step jacks.")
def caminata(m):
    return B("Caminata rápida", "sesion", [["caminar-trotar", str(m) + " min caminando rápido: puedes hablar, pero no cantar"]])

prog("casa-quema-6", "casa", "Quema y condición: 6 semanas", 1, 4,
     "Aguantar más, moverte más y ganar fuerza al mismo tiempo.",
     "Si quieres mejorar tu condición o bajar grasa con poco tiempo y sin equipo.",
     [T("amrap", "Rondas en 8 minutos", "rondas", "mas", "Repite sin parar: 10 sentadillas, 8 lagartijas inclinadas y 20 escaladores. Cuenta las rondas completas en 8 min.")],
     [W("Arranca suave",
        S("Prueba inicial y fuerza", 30, R("casa-full-1", rondas=2), prueba=True), S("Intervalos", 20, quema(20, 40, 2)), S("Caminata", 30, caminata(30)), S("Core", 15, R("casa-core", rondas=2))),
      W("Una ronda más",
        S("Fuerza", 30, R("casa-full-1", rondas=3)), S("Intervalos", 22, quema(30, 30, 2)), S("Caminata", 35, caminata(35)), S("Core", 15, R("casa-core", rondas=3))),
      W("Más trabajo, menos pausa",
        S("Fuerza", 30, R("casa-full-1", rondas=3)), S("Intervalos", 25, quema(30, 30, 3)), S("Caminata", 40, caminata(40)), S("Quemar", 25, R("casa-quemar", rondas=3))),
      W("Descarga",
        S("Fuerza", 25, R("casa-full-1", rondas=2)), S("Intervalos", 20, quema(20, 40, 2)), S("Caminata", 30, caminata(30)), S("Core", 15, R("casa-core", rondas=2))),
      W("Sube la intensidad",
        S("Fuerza", 35, R("casa-full-1", rondas=4)), S("Intervalos", 25, quema(40, 20, 3)), S("Caminata", 45, caminata(45)), S("Quemar", 30, R("casa-quemar", rondas=4))),
      W("Prueba final",
        S("Fuerza", 35, R("casa-full-1", rondas=4)), S("Intervalos", 25, quema(40, 20, 3)), S("Caminata", 45, caminata(45)),
        S("Prueba final", 20, B("Calienta", "circuito", [["marcha-rodillas", 60], ["sentadilla", "10"], ["circulos-brazos", "10 por lado"]], rondas=1), prueba=True))])

# ---------------------------------------------------------------- HIIT
def hiitA(t, d, r):
    return B("Circuito", "circuito", [["jumping-jacks", t], ["sentadilla-salto", t], ["escaladores", t], ["zancada-atras", t], ["plancha-saltos", t], ["lagartija-toque-hombro", t]], rondas=r, trabajo=t, descanso=d)
def hiitB(t, d, r):
    return B("Piernas y potencia", "circuito", [["patinador", t], ["sentadilla", t], ["caminata-oso", t], ["lagartija", t], ["sprint-lugar", t]], rondas=r, trabajo=t, descanso=d)
def hiitC(n):
    return B("Tabatas", "circuito", [["sentadilla-salto", 20], ["escaladores", 20], ["patinador", 20], ["burpee", 20]], rondas=n * 2, trabajo=20, descanso=10, pausa=10,
             nota="Cada 2 rondas son un tabata de 4 min: 20 s de trabajo y 10 s de descanso. Si lo necesitas, pausa el reloj 1 min entre tabatas.")

prog("hiit-6", "hiit", "HIIT progresivo: 6 semanas", 2, 3,
     "Más condición y potencia: aguantar intervalos más largos con menos descanso.",
     "Si ya entrenas o tienes buena base y quieres subir la intensidad.",
     [T("burp", "Burpees en 2 minutos", "rep", "mas", "Puedes hacerlos sin salto o sin lagartija; anota la versión y repite la misma al final.")],
     [W("20 s de trabajo, 40 s de descanso",
        S("Prueba inicial", 20, B("Calienta", "circuito", [["jumping-jacks", 40], ["sentadilla", 40], ["escaladores", 30]], rondas=1), prueba=True), S("Circuito", 25, hiitA(20, 40, 3)), S("Piernas y potencia", 25, hiitB(20, 40, 3))),
      W("30 / 30",
        S("Circuito", 25, hiitA(30, 30, 3)), S("Piernas y potencia", 25, hiitB(30, 30, 3)), S("Tabata", 15, hiitC(1))),
      W("Una ronda más",
        S("Circuito", 30, hiitA(30, 30, 4)), S("Piernas y potencia", 30, hiitB(30, 30, 4)), S("Tabatas", 20, hiitC(2))),
      W("Descarga",
        S("Circuito", 20, hiitA(20, 40, 3)), S("Piernas y potencia", 20, hiitB(20, 40, 3)), S("Movilidad", 12, R("mov-recuperacion")))
      ,
      W("40 / 20",
        S("Circuito", 30, hiitA(40, 20, 3)), S("Piernas y potencia", 30, hiitB(40, 20, 3)), S("Tabatas", 25, hiitC(3))),
      W("Prueba final",
        S("Circuito", 35, hiitA(40, 20, 4)), S("Tabatas", 25, hiitC(3)),
        S("Prueba final", 20, B("Calienta", "circuito", [["jumping-jacks", 40], ["sentadilla", 40], ["escaladores", 30]], rondas=1), prueba=True))])

# ---------------------------------------------------------------- pilates
P1 = [["cien", 60], ["una-pierna", 60], ["circulo-pierna", 60], ["rodar-pelota", 45], ["puente-hombros", 60], ["patada-lateral-serie", 90], ["cisne", 45], ["estirar-columna", 45]]
P2 = P1 + [["sierra", 60]]
P3 = [["cien", 60], ["roll-up", 60], ["una-pierna", 60], ["doble-pierna", 60], ["criss-cross", 60], ["circulo-pierna", 60], ["rodar-pelota", 45], ["puente-hombros", 60], ["sierra", 60], ["cisne", 45], ["patada-lateral-serie", 90], ["estirar-columna", 45]]
P4 = P3 + [["tijera-pilates", 60], ["nadar-pilates", 45], ["plancha-pierna", 60]]
P5 = P4 + [["teaser", 45]]
def pil(items, extra=None):
    bl = [B("Flujo de pilates", "flujo", items, musica=True, nota="Respira largo y mueve despacio. La calidad gana a la cantidad.")]
    if extra: bl.append(extra)
    return bl

prog("pilates-core-6", "pilates", "Core de pilates: 6 semanas", 1, 3,
     "Un core más fuerte y una espalda que se siente mejor.",
     "Si quieres empezar pilates en tapete o fortalecer el abdomen sin impacto.",
     [T("pla", "Segundos de plancha", "s", "mas", "Antebrazos en el piso, cuerpo recto. Para cuando la cadera se caiga."),
      T("rollup", "Roll-ups seguidos sin impulso", "rep", "mas", "Acostado, brazos arriba: sube vértebra por vértebra sin aventar las piernas. 0 también cuenta.")],
     [W("Lo básico",
        S("Prueba inicial y flujo", 20, *pil(P1), prueba=True), S("Flujo", 15, *pil(P1)), S("Flujo", 15, *pil(P1))),
      W("Más control",
        *[S("Flujo", 18, *pil(P2, B("Plancha", "series", [["plancha", "3 × 25 s"]]))) for _ in range(3)]),
      W("Nuevos ejercicios",
        *[S("Flujo", 22, *pil(P3)) for _ in range(3)]),
      W("Serie completa",
        *[S("Flujo", 26, *pil(P4)) for _ in range(3)]),
      W("Más tiempo de trabajo",
        *[S("Flujo", 28, *pil([[i, s + 15] for i, s in P4], B("Plancha", "series", [["plancha", "3 × 40 s"]]))) for _ in range(3)]),
      W("Teaser y prueba final",
        S("Flujo", 30, *pil(P5)), S("Flujo", 30, *pil(P5)), S("Prueba final", 15, *pil(P1[:4]), prueba=True))])

# ---------------------------------------------------------------- yoga
prog("yoga-4", "yoga", "Yoga en 4 semanas", 1, 4,
     "Más flexibilidad y equilibrio, y una práctica propia de 20 a 30 minutos.",
     "Si nunca has hecho yoga o quieres retomarlo con calma. Incluye meditaciones guiadas.",
     [T("pinza", "Centímetros de tus dedos al piso", "cm", "menos", "De pie, rodillas estiradas sin forzar, baja con la espalda suelta. Si tocas el piso, 0; si pasas, número negativo."),
      T("arbol", "Segundos en árbol (pierna más débil)", "s", "mas", "Pie en la pantorrilla o el muslo, nunca en la rodilla. Hasta 60 s.")],
     [W("Despierta el cuerpo",
        S("Prueba inicial y despertar", 20, R("yoga-despertar"), prueba=True, med="m1"),
        S("Para dormir", 15, R("yoga-dormir"), med="m3"),
        S("Movilidad y respiración", 15, R("mov-diaria"), med="m1"),
        S("Despertar", 15, R("yoga-despertar"), med="m5")),
      W("Abre la cadera",
        S("Para corredores (y para todos)", 20, R("yoga-corredores"), med="m4"),
        S("Despertar", 15, R("yoga-despertar")),
        S("Para dormir", 15, R("yoga-dormir"), med="m3"),
        S("Escaneo y estiramiento", 20, R("mov-recuperacion"), med="m2")),
      W("Más fuerza en las posturas",
        S("Fuerza", 30, R("yoga-fuerza"), med="m5"),
        S("Para corredores (y para todos)", 20, R("yoga-corredores")),
        S("Fuerza", 30, R("yoga-fuerza")),
        S("Para dormir", 15, R("yoga-dormir"), med="m3")),
      W("Tu práctica propia y prueba final",
        S("Fuerza", 30, R("yoga-fuerza"), med="m5"),
        S("Despertar y corredores", 35, R("yoga-despertar"), R("yoga-corredores")),
        S("Escaneo corporal", 20, R("mov-recuperacion"), med="m2"),
        S("Prueba final", 20, R("yoga-despertar"), prueba=True, med="m1"))])

# ---------------------------------------------------------------- movilidad
def flex(s):
    return B("Flexibilidad", "flujo", [["gato-vaca", 45], ["perro-abajo", s], ["isquios", s], ["isquios", s], ["pinza-pie", s], ["flexor-cadera", s], ["flexor-cadera", s], ["pantorrilla", s], ["pinza-sentado", s], ["mariposa", s]],
             musica=True, nota="Estira hasta sentir tensión, nunca dolor. Exhala largo para soltar más.")

prog("mov-flex-6", "movilidad", "Toca tus pies: 6 semanas", 1, 4,
     "Tocar el piso con las rodillas estiradas y moverte sin rigidez.",
     "Si te sientes rígido, pasas muchas horas sentado o no llegas ni a las espinillas.",
     [T("pinza", "Centímetros de tus dedos al piso", "cm", "menos", "De pie, rodillas estiradas sin forzar, baja con la espalda suelta. Si tocas el piso, 0; si pasas, número negativo.")],
     [W("30 s por estiramiento",
        S("Prueba inicial y flexibilidad", 12, flex(30), prueba=True), S("Movilidad diaria", 10, R("mov-diaria")), S("Flexibilidad", 10, flex(30)), S("Movilidad diaria", 10, R("mov-diaria"))),
      W("45 s",
        S("Flexibilidad", 12, flex(45)), S("Movilidad diaria", 10, R("mov-diaria")), S("Flexibilidad", 12, flex(45)), S("Recuperación", 12, R("mov-recuperacion"))),
      W("60 s",
        S("Flexibilidad", 15, flex(60)), S("Movilidad diaria", 10, R("mov-diaria")), S("Flexibilidad", 15, flex(60)), S("Yoga para corredores", 20, R("yoga-corredores"))),
      W("Suma la cadera",
        S("Flexibilidad", 15, flex(60)), S("Recuperación", 12, R("mov-recuperacion")), S("Flexibilidad", 15, flex(60)), S("Yoga para corredores", 20, R("yoga-corredores"))),
      W("75 s",
        S("Flexibilidad", 18, flex(75)), S("Movilidad diaria", 10, R("mov-diaria")), S("Flexibilidad", 18, flex(75)), S("Yoga para corredores", 20, R("yoga-corredores"))),
      W("90 s y prueba final",
        S("Flexibilidad", 20, flex(90)), S("Movilidad diaria", 10, R("mov-diaria")), S("Flexibilidad", 20, flex(90)), S("Prueba final", 12, flex(30), prueba=True))])

# ---------------------------------------------------------------- ballet
def barra(fase):
    base = [["plie", "2 × 8 (primera y segunda posición)"], ["tendu", "8 por lado, al frente, al lado y atrás"], ["degage", "8 por lado"], ["releve", "2 × 12"]]
    if fase >= 2: base += [["rond-jambe", "8 por lado, en dehors y en dedans"], ["fondu", "4 por lado"], ["passe-balance", "4 × 8 s por lado"]]
    if fase >= 3: base += [["developpe", "4 por lado"], ["grand-battement", "8 por lado"], ["arabesque", "3 × 8 s por lado"]]
    base += [["port-de-bras", "2 hacia adelante y 2 hacia atrás"], ["estiramiento-bailarina", "60 s"]]
    return B("Barra en casa", "series", base, nota="Usa el respaldo de una silla firme como barra. Rodillas sobre los dedos de los pies; el en dehors sale de la cadera, no de la rodilla.")
def fuerzaB(s):
    return B("Fuerza de bailarina", "series", [["pies-liga", s + " × 12 por pie"], ["releve", s + " × 15"], ["puente-una-pierna", s + " × 10 por lado"], ["abduccion-lateral", s + " × 12 por lado"], ["core-bailarina", s + " × 10"], ["perro-pajaro", s + " × 8 por lado"]],
             nota="Descansa 45 s entre series. Pies y tobillos fuertes son la base de las puntas y los saltos.")
def centro(fase):
    items = [["passe-balance", "4 × 10 s por lado, sin apoyo"], ["port-de-bras", "2 series"]]
    if fase >= 2: items += [["arabesque", "3 × 8 s por lado"], ["pirueta-prep", "6 por lado"]]
    if fase >= 3: items += [["saute", "2 × 8 en primera"], ["echappe", "2 × 8"]]
    if fase >= 4: items += [["changement", "2 × 8"]]
    return B("Centro", "series", items, nota="Despeja muebles. Para los saltos usa piso firme y aterriza suave, rodando el pie.")

prog("ballet-8", "ballet", "Ballet en casa: 8 semanas", 1, 3,
     "Más fuerza en pies y tobillos, mejor equilibrio y una barra completa.",
     "Para bailarinas y bailarines que entrenan en casa, o si quieres empezar desde cero.",
     [T("relev", "Relevés en un pie (pierna más débil)", "rep", "mas", "Con una mano en la silla, sube a media punta y baja lento. Cuenta hasta que pierdas altura."),
      T("passe", "Segundos en passé en relevé sin apoyo", "s", "mas", "Sube a media punta en passé y suelta la silla. Para el reloj al bajar el talón.")],
     [W("Colocación",
        S("Prueba inicial y barra", 30, barra(1), prueba=True), S("Fuerza de bailarina", 25, fuerzaB("2")), S("Barra", 30, barra(1))),
      W("Barra y pies",
        S("Barra", 30, barra(1)), S("Fuerza de bailarina", 25, fuerzaB("2")), S("Barra y centro", 35, barra(1), centro(1))),
      W("Rond de jambe, fondu y balance",
        S("Barra", 35, barra(2)), S("Fuerza de bailarina", 30, fuerzaB("3")), S("Barra y centro", 40, barra(2), centro(1))),
      W("Equilibrio",
        S("Barra", 35, barra(2)), S("Fuerza de bailarina", 30, fuerzaB("3")), S("Barra y centro", 40, barra(2), centro(2))),
      W("Extensiones",
        S("Barra", 40, barra(3)), S("Fuerza de bailarina", 30, fuerzaB("3")), S("Barra y centro", 45, barra(3), centro(2))),
      W("Arabesque y preparación de pirueta",
        S("Barra", 40, barra(3)), S("Fuerza de bailarina", 30, fuerzaB("3")), S("Barra y centro", 45, barra(3), centro(2))),
      W("Petit allegro",
        S("Barra", 40, barra(3)), S("Fuerza de bailarina", 30, fuerzaB("3")), S("Barra y centro", 50, barra(3), centro(3))),
      W("Clase completa y prueba final",
        S("Clase completa", 55, barra(3), centro(4)), S("Fuerza de bailarina", 25, fuerzaB("2")), S("Prueba final", 25, barra(1), prueba=True))],
     eq=["silla"])

# ---------------------------------------------------------------- natación
TEC = [["patada-tabla", "4 × 25 m"], ["alcance", "4 × 25 m"], ["dedos-agua", "4 × 25 m"]]
def nado(principal, tec=TEC, nota="Calienta 100 m suaves, como puedas. Respira cada 2 o 3 brazadas."):
    return B("Alberca", "sesion", tec + principal + [["espalda", "2 × 25 m muy suave para soltar"]], nota=nota)

prog("nat-1000", "natacion", "Nada 1,000 m seguidos", 1, 3,
     "Nadar 1,000 m de crol sin parar.",
     "Si ya nadas 25 m sin ayuda y quieres aguantar más.",
     [T("met", "Metros de crol sin parar", "m", "mas", "Después de calentar, nada crol a ritmo cómodo hasta que necesites parar. Cuenta los largos.")],
     [W("Largos cortos con pausa",
        S("Prueba inicial y técnica", 35, nado([["crol", "Prueba, luego 4 × 25 m suaves"]]), prueba=True),
        S("Alberca", 35, nado([["crol", "10 × 25 m / 30 s de descanso"]])), S("Técnica", 35, nado([["crol", "8 × 25 m / 30 s"], ["streamline", "6 deslizamientos"]]))),
      W("Menos pausa",
        S("Alberca", 35, nado([["crol", "12 × 25 m / 20 s"]])), S("Alberca", 35, nado([["crol", "4 × 50 m / 40 s"]])), S("Técnica", 35, nado([["crol", "8 × 25 m / 20 s"], ["patada-lado", "4 × 25 m"]]))),
      W("Tramos de 50",
        S("Alberca", 40, nado([["crol", "8 × 50 m / 30 s"]])), S("Alberca", 40, nado([["crol", "6 × 50 m / 20 s"]])), S("Técnica", 35, nado([["crol", "6 × 50 m / 30 s"], ["respiracion-3", "4 × 25 m"]]))),
      W("Tramos de 75 y 100",
        S("Alberca", 40, nado([["crol", "6 × 75 m / 30 s"]])), S("Alberca", 40, nado([["crol", "4 × 100 m / 40 s"]])), S("Técnica", 35, nado([["crol", "4 × 75 m / 30 s"], ["respiracion-3", "4 × 25 m"]]))),
      W("Cinco de 100",
        S("Alberca", 45, nado([["crol", "5 × 100 m / 30 s"]])), S("Alberca", 45, nado([["crol", "5 × 100 m / 20 s"]])), S("Técnica", 40, nado([["crol", "4 × 100 m / 30 s"], ["pull-buoy", "4 × 50 m"]]))),
      W("Tramos de 200 y 300",
        S("Alberca", 45, nado([["crol", "3 × 200 m / 45 s"]])), S("Alberca", 45, nado([["crol", "2 × 300 m / 60 s"]])), S("Técnica", 40, nado([["crol", "4 × 150 m / 30 s"]]))),
      W("Medio kilómetro",
        S("Alberca", 50, nado([["crol", "2 × 400 m / 60 s"]])), S("Alberca", 50, nado([["crol", "600 m seguidos, suave"]])), S("Técnica", 40, nado([["crol", "3 × 200 m / 30 s"]]))),
      W("Prueba final",
        S("Alberca", 50, nado([["crol", "800 m seguidos, suave"]])), S("Técnica ligera", 30, nado([["crol", "4 × 100 m / 30 s"]])),
        S("Prueba final: 1,000 m", 50, nado([["crol", "1,000 m seguidos a ritmo cómodo"]], tec=[["patada-tabla", "2 × 25 m"], ["alcance", "2 × 25 m"]]), prueba=True))],
     req="Alberca y nadar 25 m sin ayuda.", eq=["alberca"])

def seco(s):
    return B("Fuerza en seco", "series", [["rotacion-externa", s + " × 15 por lado"], ["y-t-w", s + " × 8"], ["remo-liga", s + " × 15"], ["aperturas-liga", s + " × 15"], ["plancha", s + " × 40 s"], ["superman", s + " × 12"], ["sentadilla", s + " × 15"]],
             nota="Descansa 45 s entre series. Hombros fuertes y estables, menos lesiones en el agua.")

prog("nat-fuerte-6", "natacion", "Nada más fuerte y más rápido", 2, 3,
     "Bajar tu tiempo en 100 m de crol.",
     "Si ya nadas 400 m seguidos y quieres velocidad y fuerza.",
     [T("t100", "Tiempo en 100 m crol", "s", "menos", "Calienta 200 m. Nada 100 m a tope parejo y anota los segundos.")],
     [W("Base",
        S("Prueba inicial", 40, nado([["crol", "Prueba de 100 m, luego 4 × 50 m suaves"]]), prueba=True),
        S("Fuerza en seco", 30, seco("2")),
        S("Resistencia", 45, nado([["crol", "8 × 50 m / 20 s"], ["pull-buoy", "4 × 50 m"]]))),
      W("Más series",
        S("Velocidad", 45, nado([["punos", "4 × 25 m"], ["crol", "8 × 25 m rápido / 30 s"], ["pull-buoy", "4 × 100 m / 20 s"]])),
        S("Fuerza en seco", 30, seco("3")),
        S("Resistencia", 50, nado([["crol", "10 × 50 m / 20 s"], ["pull-buoy", "4 × 100 m"]]))),
      W("Menos descanso",
        S("Velocidad", 45, nado([["punos", "4 × 25 m"], ["crol", "10 × 25 m rápido / 25 s"], ["continuo-400", "400 m seguidos"]])),
        S("Fuerza en seco", 30, seco("3")),
        S("Resistencia", 50, nado([["crol", "12 × 50 m / 15 s"], ["pull-buoy", "3 × 200 m"]]))),
      W("Descarga",
        S("Técnica", 35, nado([["crol", "6 × 50 m / 30 s"]])),
        S("Fuerza en seco", 20, seco("2")),
        S("Resistencia suave", 40, nado([["continuo-400", "400 m suaves"]]))),
      W("Más rápido",
        S("Velocidad", 50, nado([["punos", "4 × 25 m"], ["crol", "6 × 50 m rápido / 40 s"], ["pull-buoy", "4 × 100 m"]])),
        S("Fuerza en seco", 30, seco("3")),
        S("Pirámide", 50, nado([["piramide", "50, 100, 150, 200, 150, 100, 50 m / 20 s"]]))),
      W("Prueba final",
        S("Velocidad", 45, nado([["crol", "8 × 25 m rápido / 30 s"], ["pull-buoy", "3 × 100 m"]])),
        S("Fuerza en seco ligera", 20, seco("2")),
        S("Prueba final: 100 m", 40, nado([["crol", "Prueba de 100 m a tope, luego 200 m suaves"]]), prueba=True))],
     req="Alberca y nadar 400 m seguidos.", eq=["alberca"])

# ---------------------------------------------------------------- bici
def bici(*items):
    return B("Rodada", "sesion", list(items), nota="Lleva agua, casco y luces si sales de noche.")

prog("bici-base-8", "bici", "Base en bici: 8 semanas", 1, 3,
     "Rodar 2 horas cómodo y tener más fuerza en las subidas.",
     "Si tienes bici o bici fija y quieres aguantar rodadas largas.",
     [T("km20", "Kilómetros en 20 min a esfuerzo fuerte y parejo", "km", "mas", "Después de 15 min suaves, pedalea 20 min lo más fuerte que puedas mantener parejo, en plano o en el rodillo. Anota los km.")],
     [W("Ajusta la bici y rueda suave",
        S("Ajuste y prueba inicial", 50, bici(["ajuste-bici", "10 min"], ["zona2-bici", "15 min y luego la prueba"]), prueba=True),
        S("Cadencia", 30, bici(["zona2-bici", "10 min"], ["cadencia", "5 × 1 min rápido / 2 min normal"], ["zona2-bici", "5 min"])),
        S("Larga", 45, bici(["larga-bici", "45 min en zona 2"]))),
      W("Más minutos",
        S("Zona 2", 35, bici(["zona2-bici", "35 min"])), S("Cadencia", 35, bici(["zona2-bici", "10 min"], ["cadencia", "6 × 1 min / 2 min"], ["pierna-unica", "4 × 30 s por pierna"])), S("Larga", 60, bici(["larga-bici", "60 min"]))),
      W("Primer trabajo de ritmo",
        S("Zona 2", 40, bici(["zona2-bici", "40 min"])), S("Tempo", 45, bici(["zona2-bici", "15 min"], ["tempo-bici", "2 × 8 min / 4 min suave"], ["zona2-bici", "5 min"])), S("Larga", 70, bici(["larga-bici", "70 min"]))),
      W("Descarga",
        S("Zona 2", 30, bici(["zona2-bici", "30 min"])), S("Cadencia", 30, bici(["cadencia", "5 × 1 min / 2 min"])), S("Larga", 50, bici(["larga-bici", "50 min"]))),
      W("Subidas",
        S("Zona 2", 45, bici(["zona2-bici", "45 min"])), S("Cuestas", 50, bici(["zona2-bici", "15 min"], ["cuestas", "5 × 2 min subiendo / bajada suave"], ["zona2-bici", "10 min"])), S("Larga", 80, bici(["larga-bici", "80 min"]))),
      W("Intervalos de 4 minutos",
        S("Zona 2", 45, bici(["zona2-bici", "45 min"])), S("4 × 4", 50, bici(["zona2-bici", "15 min"], ["intervalos-4x4", "4 × 4 min fuerte / 3 min suave"], ["zona2-bici", "5 min"])), S("Larga", 95, bici(["larga-bici", "95 min"]))),
      W("Casi 2 horas",
        S("Zona 2", 50, bici(["zona2-bici", "50 min"])), S("Tempo", 55, bici(["zona2-bici", "15 min"], ["tempo-bici", "2 × 12 min / 4 min suave"], ["zona2-bici", "10 min"])), S("Larga", 110, bici(["larga-bici", "110 min"]))),
      W("Prueba final",
        S("Zona 2 suave", 35, bici(["zona2-bici", "35 min"])),
        S("Prueba final", 50, bici(["zona2-bici", "15 min y luego la prueba de 20 min"]), prueba=True),
        S("Tu rodada de 2 horas", 120, bici(["larga-bici", "120 min cómodos"])))],
     eq=["bici", "rodillo"])

# ---------------------------------------------------------------- box
def tecnica(items, nota="Descansa 30 s entre series. Guardia arriba siempre: las manos regresan a la cara."):
    return B("Técnica", "series", items, nota=nota)
def rounds(n, s):
    return B("Rounds de sombra", "circuito", [["sombra", s]], rondas=n, trabajo=s, pausa=60, nota="Mezcla los combos que llevas. 1 min de descanso entre rounds.")
T1 = [["guardia", "3 × 30 s"], ["pies-box", "3 × 1 min"], ["jab", "3 × 20 por lado"], ["recto", "3 × 20"], ["combo-1-2", "3 × 15"], ["combo-1-1-2", "3 × 10"]]
T2 = [["pies-box", "2 × 1 min"], ["gancho-adelante", "3 × 12"], ["esquiva", "3 × 10 por lado"], ["combo-1-2-3", "3 × 10"], ["combo-1-2", "2 × 20"]]
T3 = [["gancho-atras", "3 × 12"], ["uppercut-atras", "3 × 12"], ["agacharse", "3 × 10"], ["combo-2-3-2", "3 × 10"], ["combo-1-2-3", "2 × 12"]]

prog("box-8", "box", "Fundamentos de box: 8 semanas", 1, 3,
     "Guardia, desplazamiento y combos limpios, con condición para aguantar varios rounds.",
     "Si quieres aprender box sin contacto, en casa o con costal.",
     [T("c12", "Combos 1-2 en 30 segundos", "rep", "mas", "Frente a un espejo, guardia arriba y manos de regreso a la cara. Cuenta solo los bien hechos."),
      T("rounds", "Rounds de 2 min de sombra a buen ritmo", "rondas", "mas", "1 min de descanso entre rounds. Para cuando bajes la guardia o el ritmo.")],
     [W("Guardia, pies, jab y recto",
        S("Prueba inicial y técnica", 30, tecnica(T1), prueba=True), S("Sombra", 20, tecnica(T1[:3]), rounds(3, 120)), S("Técnica", 30, tecnica(T1))),
      W("Combos básicos",
        S("Técnica", 30, tecnica(T1)), S("Sombra y cardio", 30, rounds(3, 120), R("box-cardio", rondas=2)), S("Técnica", 30, tecnica(T1))),
      W("Ganchos y esquivas",
        S("Técnica", 35, tecnica(T2)), S("Sombra", 25, rounds(4, 120)), S("Técnica y cardio", 35, tecnica(T2), R("box-cardio", rondas=2))),
      W("Todo junto",
        S("Técnica", 35, tecnica(T1[2:] + T2[1:4])), S("Sombra y cardio", 35, rounds(4, 120), R("box-cardio", rondas=3)), S("Técnica", 35, tecnica(T2))),
      W("Uppercuts y agacharse",
        S("Técnica", 35, tecnica(T3)), S("Rounds de 3 min", 30, rounds(4, 180)), S("Técnica y cardio", 40, tecnica(T3), R("box-cardio", rondas=3))),
      W("Rounds de 3 min",
        S("Técnica", 35, tecnica(T3)), S("Rounds", 30, rounds(5, 180)), S("Costal o sombra", 40, B("Costal (o sombra si no tienes)", "sesion", [["costal", "5 rounds de 3 min / 1 min"]]), R("box-cardio", rondas=2))),
      W("Como una clase",
        S("Técnica completa", 40, tecnica(T1[2:] + T2[1:] + T3)), S("Rounds", 35, rounds(6, 180)), S("Cardio de box", 35, R("box-cardio", rondas=4))),
      W("Prueba final",
        S("Técnica", 35, tecnica(T3 + T2[:2])), S("Rounds ligeros", 25, rounds(4, 120)),
        S("Prueba final", 25, tecnica(T1[:3]), prueba=True))])

# ---------------------------------------------------------------- 50+
def mayores(f):
    s = "2" if f == 1 else "3"
    items = [["sentarse-levantarse", s + " × 8-10" if f < 3 else s + " × 12"], ["equilibrio-pie", s + " × 20 s por lado" if f < 3 else s + " × 30 s por lado, mirando a un punto"],
             ["lagartija-inclinada", s + " × 8" if f == 1 else s + " × 12"], ["talones-pie", s + " × 12" if f == 1 else s + " × 15"], ["talon-punta", "2 × 10 pasos"]]
    if f >= 2: items += [["subida-escalon", s + " × 8 por pierna, con apoyo"], ["puente-gluteo", s + " × 12"]]
    if f >= 3: items += [["zancada-atras", "2 × 6 por pierna, con apoyo"], ["perro-pajaro", "2 × 8 por lado"]]
    items += [["gato-vaca-silla", "6 lentos"]]
    return B("Fuerza y equilibrio", "series", items, nota="Ten una silla o pared cerca para apoyarte. Descansa lo que necesites entre series.")

prog("mayores-50", "movilidad", "Fuerza y equilibrio 50+", 1, 3,
     "Levantarte con facilidad, subir escaleras con confianza y menos riesgo de caídas.",
     "Para personas de 50 años o más, o para cualquiera que empieza con poca base.",
     [T("silla30", "Veces que te levantas de una silla en 30 s", "rep", "mas", "Brazos cruzados en el pecho, silla contra la pared. Siéntate y levántate completo."),
      T("unpie", "Segundos en un pie (lado más débil, hasta 30)", "s", "mas", "Junto a una pared o silla por seguridad.")],
     [W("Empieza con apoyo",
        S("Prueba inicial y fuerza", 25, mayores(1), prueba=True), S("Movilidad", 20, R("mov-mayores")), S("Fuerza y equilibrio", 25, mayores(1))),
      W("Más confianza",
        S("Fuerza y equilibrio", 25, mayores(1)), S("Yoga en silla", 15, R("yoga-silla")), S("Fuerza y equilibrio", 25, mayores(1))),
      W("Suma escalón y puente",
        S("Fuerza y equilibrio", 30, mayores(2)), S("Movilidad", 20, R("mov-mayores")), S("Fuerza y equilibrio", 30, mayores(2))),
      W("Tres series",
        S("Fuerza y equilibrio", 30, mayores(2)), S("Yoga en silla", 15, R("yoga-silla")), S("Fuerza y equilibrio", 30, mayores(2))),
      W("Más retos de equilibrio",
        S("Fuerza y equilibrio", 35, mayores(3)), S("Movilidad", 20, R("mov-mayores")), S("Fuerza y equilibrio", 35, mayores(3))),
      W("Prueba final",
        S("Fuerza y equilibrio", 35, mayores(3)), S("Yoga en silla", 15, R("yoga-silla")), S("Prueba final", 20, mayores(1), prueba=True))],
     edad=[50, 100])
