TIPOS = {"rep", "seg", "dist", "formato", "sesion", "postura", "combo"}
EQUIPO = {"ninguno": "Sin equipo", "tapete": "Tapete", "silla": "Silla", "pared": "Pared", "escalon": "Escalón", "mesa": "Mesa firme",
          "mancuernas": "Mancuernas", "kettlebell": "Kettlebell", "liga": "Liga", "toalla": "Toalla", "cuerda": "Cuerda", "balon": "Balón medicinal",
          "barra": "Barra de dominadas", "paralelas": "Paralelas", "bloque": "Bloque de yoga", "alberca": "Alberca", "tabla": "Tabla de natación",
          "pullbuoy": "Pull buoy", "aletas": "Aletas", "bici": "Bicicleta", "rodillo": "Bici fija o rodillo", "costal": "Costal", "guantes": "Guantes y vendas",
          "audifonos": "Audífonos"}

def X(id, n, nivel, tipo, pat, eq, cues, mod=None, img=None, q=None, imp=1, base=None, **kw):
    assert tipo in TIPOS, (id, tipo)
    for e in eq: assert e in EQUIPO, (id, e)
    d = {"id": id, "n": n, "nv": nivel, "t": tipo, "p": pat, "eq": eq, "c": cues, "imp": imp}
    if mod: d["mod"] = mod
    if img: d["img"] = img
    if q: d["q"] = q
    if base: d["b"] = base
    d.update(kw)
    return d
