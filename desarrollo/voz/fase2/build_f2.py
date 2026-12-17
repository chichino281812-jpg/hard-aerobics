# Pistas de audio de la semana de fiestas y la fase 2, con la voz de Cristina Campos.
# Reusa las piezas de work/voz/build_sched.py (Track, tonos, marcas, frases) y escribe:
#   app/audio/<pista>.mp4 y f2voz/sched_f2.json (horario de cada pista para /correr/).
import os, json, sys
os.environ["OUT"] = "/home/claude/work/voz/clips_cc"
src = open("/home/claude/work/voz/build_sched.py").read()
exec(src[:src.index("meta = {}; sizes = {}; log = {}")])
DST = "/home/claude/app/audio"
SCHED_ONLY = bool(os.environ.get("SCHED_ONLY"))
meta = {}; sizes = {}; log = {}

def save2(name, T):
    global SCHED
    y = T.render()
    SCHED[name] = [[round(t, 2), lab] for t, a, lab in sorted(T.ev, key=lambda e: e[0]) if lab]
    meta[name] = round(len(y) / SR, 2)
    log[name] = [(round(a, 1), n) for a, d, n in sorted(T.voice)]
    if SCHED_ONLY: return
    path = f"{DST}/{name}.mp4"
    p = subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(SR), "-ac", "1", "-i", "-", "-c:a", "aac", "-b:a", "40k", "-movflags", "+faststart", path],
                       input=(np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes())
    assert p.returncode == 0
    sizes[name] = os.path.getsize(path)

# phrases: the 12 new ones spread among the old ones; p23 and p30 are kept for their own moments
NEW = ["p31", "p38", "p33", "p36", "p32", "p41", "p35", "p37", "p34", "p40", "p42", "p39"]
OLD = [f"p{i:02d}" for i in range(1, 30) if i != 23]
ROT = []
for i in range(max(len(NEW), len(OLD))):
    if i < len(OLD): ROT.append(OLD[(i * 7) % len(OLD)])
    if i < len(NEW): ROT.append(NEW[i])
seen = set(); ROT = [p for p in ROT if not (p in seen or seen.add(p))]
pos = [0]
def pool(n=14):
    return [ROT[(pos[0] + i) % len(ROT)] for i in range(n)]
def used(k): pos[0] += k

def say_say(T, t, names):
    for n in names: t = T.say(t, n) + len(clip(n)) / SR + 0.3
    return t
def warm_block(T, E, intro, falta, start_phr=150):
    T.add(0, EASY, "@easy"); T.say(1.0, intro); T.say(60, "ritmo")
    if E >= 900: T.say(600, "llevas10")
    k = phrases(T, E, pool(), start=start_phr, step=220, stop_before=110); used(k)
    T.add(E - 60, MIN, "@min"); T.say(E - 59.1, falta); countdown(T, E)
def cool_block(T, t0, E, lines):
    T.add(t0, EASY, "@easy"); say_say(T, t0 + 0.9, lines)
    if E >= 480:
        p = pool(2); T.say(t0 + 150, p[0]); used(1)
        T.say(t0 + E - 300, "faltan5")
        if E >= 600: T.say(t0 + 420, p[1]); used(1)
    T.add(t0 + E - 60, MIN, "@min"); T.say(t0 + E - 59.1, "falta1"); countdown(T, t0 + E)
    T.add(t0 + E, DONE, "@done"); T.say(t0 + E + 1.4, "fin")

INTRO_EASY = {30: "intro_t30", 35: "intro_t35", 40: "intro_t40", 45: "intro_t45"}
INTRO_RECT = {40: "intro_j40", 30: "intro_j30"}
def easy(name, mins, rectas=0, rec=75):
    T = Track(); E = mins * 60
    T.add(0, EASY, "@easy"); T.say(1.0, INTRO_RECT[mins] if rectas else INTRO_EASY[mins]); T.say(60, "ritmo")
    marks(T, E, "run")
    T.add(E - 60, MIN, "@min")
    T.say(E - 59.1, "falta1_rectas" if rectas else "falta1")
    k = phrases(T, E, pool(), stop_before=330 if not rectas else 360); used(k)
    if not rectas: T.say(E - 170, "p30")
    countdown(T, E)
    t = E
    for i in range(1, rectas + 1):
        T.add(t, FAST, "@fast"); T.say(t + 0.85, "recta_ult" if (i == rectas and rectas != 6) else f"recta{i}")
        countdown(T, t + 20); t += 20
        if i < rectas:
            T.add(t, EASY, "@easy"); T.say(t + 0.9, "suave")
            T.say(t + rec - 9.5, "prep"); countdown(T, t + rec); t += rec
    T.add(t, DONE, "@done"); T.say(t + 1.4, "fin")
    save2(name, T)

FART_INTRO = {(8, 60): "intro_f8", (10, 60): "intro_f10", (6, 120): "intro_f6"}
def fartlek(name, n, on, off):
    T = Track(); W = 600
    warm_block(T, W, FART_INTRO[(n, on)], "falta1_fartlek")
    t = W
    for i in range(1, n + 1):
        T.add(t, FAST, "@fast"); T.say(t + 0.85, "f_ult" if i == n else f"f{i}")
        if on >= 120: T.say(t + on / 2, "f_mitad")
        countdown(T, t + on); t += on
        if i < n:
            T.add(t, EASY, "@easy"); T.say(t + 0.9, "suave")
            if off >= 30: T.say(t + off - 9.5, "prep")
            countdown(T, t + off); t += off
    cool_block(T, t, 600, ["cierre_f", "cierre10"])
    save2(name, T)

def tempo(name, blocks, trec=120):
    T = Track(); W = 600
    warm_block(T, W, "intro_tempo15" if len(blocks) == 1 else "intro_tempo2x10", "falta1_tempo")
    t = W
    for j, b in enumerate(blocks):
        L = b * 60
        T.add(t, FAST, "@fast"); T.say(t + 0.85, "tempo_go" if j == 0 else "tempo_go2")
        T.say(t + L / 2, "tempo_mitad")
        T.add(t + L - 60, MIN, "@min"); T.say(t + L - 59.1, "tempo_falta1")
        countdown(T, t + L); t += L
        if j < len(blocks) - 1:
            T.add(t, EASY, "@easy"); say_say(T, t + 0.9, ["tempo_fin", "tempo_rec"])
            T.say(t + trec - 9.5, "prep"); countdown(T, t + trec); t += trec
    cool_block(T, t, 600, ["tempo_fin", "cierre10"])
    save2(name, T)

def reps800(base, n, rec=120):
    T = Track(); E = 900
    T.add(0, EASY, "@easy"); T.say(1.0, "intro_800_4" if n == 4 else "intro_800_5"); T.say(60, "ritmo"); T.say(600, "llevas10")
    k = phrases(T, E, pool(), start=200, step=200, stop_before=120); used(k)
    T.add(E - 60, MIN, "@min"); T.say(E - 59.1, "falta1_800"); countdown(T, E)
    T.add(E, FAST, "@fast"); T.say(E + 0.85, "o1")
    save2(base + "-warm", T)
    for k in range(1, n):
        T = Track(); T.add(0, EASY, "@easy"); T.say(0.9, "rec800"); T.say(rec - 9.5, "prep"); countdown(T, rec)
        T.add(rec, FAST, "@fast"); T.say(rec + 0.85, "o_ult" if k + 1 == n else f"o{k + 1}")
        save2(f"{base}-r{k}", T)
    T = Track(); cool_block(T, 0, 600, ["cierre800"]); save2(base + "-cool", T)

def test5k():
    T = Track(); E = 600
    T.add(0, EASY, "@easy"); T.say(1.0, "intro_5k"); T.say(60, "ritmo"); T.say(240, "p39")
    T.add(E - 60, MIN, "@min"); T.say(E - 59.1, "falta1_5k"); countdown(T, E)
    T.add(E, FAST, "@fast"); T.say(E + 0.85, "go5k")
    save2("p5k-warm", T)
    T = Track(); cool_block(T, 0, 300, ["cierre5k"]); save2("p5k-cool", T)

test5k()
easy("f2w1-mar", 35); easy("f2w1-jue", 40, 6)
easy("f2w2-mar", 35); fartlek("f2w2-jue", 8, 60, 60)
easy("f2w3-mar", 40)                       # jueves 3: 6x400, pistas de la fase 1 (w3-jue)
easy("f2w4-mar", 30); easy("f2w4-jue", 30, 4)
easy("f2w5-mar", 35); tempo("f2w5-jue", [15])
easy("f2w6-mar", 40); fartlek("f2w6-jue", 10, 60, 60)
easy("f2w7-mar", 40); reps800("f2w7-jue", 4)
easy("f2w8-mar", 30); easy("f2w8-jue", 30, 4)
easy("f2w9-mar", 40); tempo("f2w9-jue", [10, 10])
easy("f2w10-mar", 40); fartlek("f2w10-jue", 6, 120, 60)
easy("f2w11-mar", 45); reps800("f2w11-jue", 5)
easy("f2w12-mar", 30)                      # jueves 12: prueba de 5 km (p5k)
json.dump(SCHED, open("/home/claude/work/f2voz/sched_f2.json", "w"), separators=(",", ":"))
json.dump(log, open("/home/claude/work/f2voz/tracks_f2.log.json", "w"), ensure_ascii=False, indent=0)
print("tracks", len(SCHED), "MB", round(sum(sizes.values()) / 1e6, 2))
for k in sorted(meta): print(k, meta[k])
