import json, os, sys, subprocess
from PIL import Image, ImageFilter, ImageEnhance
sys.path.insert(0, os.path.dirname(__file__))
from lib_core import EQUIPO
import lib_a, lib_b, lib_c, lib_d
GROUPS = {"casa": lib_a.CASA, "hiit": lib_a.HIIT, "calistenia": lib_a.CALISTENIA, "pilates": lib_b.PILATES, "yoga": lib_b.YOGA,
          "movilidad": lib_b.MOVILIDAD, "ballet": lib_c.BALLET, "natacion": lib_c.NATACION, "bici": lib_c.BICI, "box": lib_c.BOX, "correr": lib_c.CORRER}
FE = {x["id"]: x for x in json.load(open("/home/claude/work/fedb/exercises.json"))}
EX = []; seen = {}
for d, items in GROUPS.items():
    for x in items:
        assert x["id"] not in seen, ("dup", x["id"]); seen[x["id"]] = d
        x["d"] = d; EX.append(x)
bad = []
for x in EX:
    if x.get("img") and x["img"] not in FE: bad.append(x["img"]); del x["img"]
print("missing fedb:", bad)
for r in lib_d.RUTINAS:
    for it in r["items"]:
        assert it[0] in seen, (r["id"], it[0])
# images
DST = "/home/claude/app/img/lib"; os.makedirs(DST, exist_ok=True); SRC = "/home/claude/work/fedb/raw"; os.makedirs(SRC, exist_ok=True)
for x in EX:
    f = x.get("img")
    if not f: continue
    key = f.lower().replace("_", "-")
    x["img"] = key
    for i in (0, 1):
        out = f"{DST}/{key}-{i}.jpg"
        if os.path.exists(out): continue
        raw = f"{SRC}/{f}-{i}.jpg"
        if not os.path.exists(raw):
            r = subprocess.run(["curl", "-sS", "-f", "-o", raw, f"https://raw.githubusercontent.com/yuhonas/free-exercise-db/main/exercises/{f}/{i}.jpg"])
            if r.returncode: print("dl fail", f, i); continue
        im = Image.open(raw).convert("L"); W, H = im.size
        if H / W > 0.8:
            bg = im.resize((480, int(480 * H / W))); top = (bg.size[1] - 320) // 2
            bg = ImageEnhance.Brightness(bg.crop((0, top, 480, top + 320)).filter(ImageFilter.GaussianBlur(14))).enhance(0.55)
            fg = im.resize((int(320 * W / H), 320), Image.LANCZOS); bg.paste(fg, ((480 - fg.size[0]) // 2, 0)); im = bg
        else:
            im = im.resize((480, 320), Image.LANCZOS)
        im.convert("RGB").save(out, quality=80, optimize=True)
    if not all(os.path.exists(f"{DST}/{key}-{i}.jpg") for i in (0, 1)): del x["img"]
used = {x["img"] for x in EX if x.get("img")}
for fn in os.listdir(DST):
    if fn.rsplit("-", 1)[0] not in used: os.remove(f"{DST}/{fn}")
data = {"disc": lib_d.DISC, "eq": EQUIPO, "ex": EX, "rut": lib_d.RUTINAS}
js = "/* Hard Aerobics: biblioteca de ejercicios y rutinas. Generado por work/lib/build_lib.py; no editar a mano. */\nwindow.HA_BIB = " + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";\n"
open("/home/claude/app/js/biblioteca.js", "w").write(js)
from collections import Counter
print("ejercicios", len(EX), dict(Counter(x["d"] for x in EX)))
print("con foto", sum(1 for x in EX if x.get("img")), "rutinas", len(lib_d.RUTINAS), "KB", len(js) // 1024)
# programas
import lib_e
ids = set(seen); pids = set()
for p in lib_e.PROGRAMAS:
    assert p["id"] not in pids, p["id"]; pids.add(p["id"])
    assert p["d"] in GROUPS, p["id"]
    assert p["dias"] == max(len(w["s"]) for w in p["sem"]), (p["id"], [len(w["s"]) for w in p["sem"]])
    assert p["sem"][0]["s"][0].get("prueba") and any(s.get("prueba") for s in p["sem"][-1]["s"]), ("pruebas", p["id"])
    for wi, w in enumerate(p["sem"]):
        for s in w["s"]:
            assert s["b"], (p["id"], wi, s["t"])
            for b in s["b"]:
                assert b["formato"] in ("series", "circuito", "flujo", "sesion"), (p["id"], b["formato"])
                for i in b["items"]:
                    assert i["id"] in ids, (p["id"], wi, i["id"])
js2 = "/* Hard Aerobics: programas de varias semanas. Generado por work/lib/build_lib.py; no editar a mano. */\nwindow.HA_PROG = " + json.dumps(lib_e.PROGRAMAS, ensure_ascii=False, separators=(",", ":")) + ";\n"
open("/home/claude/app/js/programas.js", "w").write(js2)
import gzip
print("programas", len(lib_e.PROGRAMAS), "sesiones", sum(len(w["s"]) for p in lib_e.PROGRAMAS for w in p["sem"]), "KB", len(js2) // 1024, "gz KB", len(gzip.compress(js2.encode())) // 1024)
for p in lib_e.PROGRAMAS: print(" ", p["id"], p["d"], "nv", p["nv"], len(p["sem"]), "sem x", p["dias"])
