import numpy as np, subprocess, os, json, sys
SR = 24000
CL = os.environ.get("OUT", "clips")
DST = "/home/claude/site/audio"
SCHED_ONLY = bool(os.environ.get("SCHED_ONLY"))
SCHED = {}
os.makedirs(DST, exist_ok=True)
VOICE_GAIN = 1.55
def clip(name): return np.load(f"{CL}/{name}.npy") * VOICE_GAIN
def tone(freq, dur, amp=0.42):
    t = np.arange(int(dur*SR))/SR
    y = np.sin(2*np.pi*freq*t) + 0.35*np.sin(2*np.pi*2*freq*t) + 0.15*np.sin(2*np.pi*3*freq*t)
    y *= amp/1.5
    a = int(0.008*SR); r = int(0.05*SR)
    y[:a] *= np.linspace(0,1,a); y[-r:] *= np.linspace(1,0,r)
    return y
def seq(parts):  # [(offset, array)]
    n = max(int(o*SR)+len(a) for o,a in parts); y = np.zeros(n)
    for o,a in parts: y[int(o*SR):int(o*SR)+len(a)] += a
    return y
BEEP = tone(880, 0.2)
MIN = seq([(0, tone(660, 0.22)), (0.34, tone(660, 0.22))])
FAST = seq([(0, tone(1175, 0.22)), (0.28, tone(1175, 0.55))])
EASY = tone(587, 0.75)
DONE = seq([(0, tone(784, 0.2)), (0.25, tone(988, 0.2)), (0.5, tone(1175, 0.6))])
class Track:
    def __init__(self): self.ev = []; self.voice = []
    def add(self, t, arr, label=""):
        self.ev.append((t, arr, label))
    def say(self, t, name):
        a = clip(name)
        # never talk over another voice clip: push later if it would overlap
        for (t0, d0, n0) in sorted(self.voice):
            if t < t0 + d0 + 0.4 and t + len(a)/SR + 0.4 > t0: t = t0 + d0 + 0.6
        self.voice.append((t, len(a)/SR, name)); self.ev.append((t, a, name)); return t
    def render(self, tail=1.0):
        n = int((max(t + len(a)/SR for t,a,_ in self.ev) + tail)*SR)
        y = np.zeros(n, dtype=np.float32)
        for t,a,_ in self.ev: i = int(t*SR); y[i:i+len(a)] += a
        return np.tanh(y*1.1)/np.tanh(1.1)*0.95 if np.max(np.abs(y)) > 0.9 else y
def countdown(T, end):
    for k in (3,2,1): T.add(end-k, BEEP, "@beep")
def save(name, y, meta, T=None):
    if T is not None: SCHED[name] = [[round(t, 2), lab] for t, a, lab in sorted(T.ev, key=lambda e: e[0]) if lab]
    if SCHED_ONLY: meta[name] = round(len(y)/SR, 2); return 0
    path = f"{DST}/{name}.mp4"
    p = subprocess.run(["ffmpeg","-v","error","-y","-f","s16le","-ar",str(SR),"-ac","1","-i","-","-c:a","aac","-b:a","40k","-movflags","+faststart",path], input=(np.clip(y,-1,1)*32767).astype(np.int16).tobytes())
    assert p.returncode == 0
    meta[name] = round(len(y)/SR, 2)
    return os.path.getsize(path)
def marks(T, E, kind):
    """time marks during an easy block of E seconds starting at 0"""
    half = E/2
    for m, nm in ((600,"llevas10"),(1200,"llevas20"),(1800,"llevas30"),(2400,"llevas40")):
        if m < E - 330 and abs(m - half) > 90: T.say(m, nm)
    T.say(half, "mitad")
    if E >= 900: T.say(E - 300, "faltan5")
def phrases(T, E, pool, start=210, step=265, stop_before=400):
    busy = sorted((t, t+d) for t,d,_ in T.voice)
    t = start; i = 0
    while t < E - stop_before and i < len(pool):
        a = clip(pool[i]); d = len(a)/SR
        tt = t
        while any(tt < b + 20 and tt + d + 20 > a0 for a0, b in busy): tt += 15
        if tt < E - stop_before + 60:
            T.say(tt, pool[i]); busy.append((tt, tt+d)); i += 1
        t += step
    return i
meta = {}; sizes = {}; log = {}
def run_track(name, E, rectas, intro, pool, rec=75):
    T = Track(); E = E*60
    T.add(0, EASY, "@easy"); T.say(1.0, intro); T.say(60, "ritmo")
    marks(T, E, "run")
    T.add(E-60, MIN, "@min")
    T.say(E-59.1, "falta1_rectas" if rectas else "falta1")
    used = phrases(T, E, pool, stop_before=330 if not rectas else 360)
    if not rectas: T.say(E-170, "p30")
    countdown(T, E)
    t = E
    for i in range(1, rectas+1):
        T.add(t, FAST, "@fast"); T.say(t+0.85, f"recta{i}")
        countdown(T, t+20)
        t += 20
        if i < rectas:
            T.add(t, EASY, "@easy"); T.say(t+0.9, "suave")
            T.say(t+rec-9.5, "prep"); countdown(T, t+rec)
            t += rec
    T.add(t, DONE, "@done"); T.say(t+1.4, "fin")
    y = T.render(); sizes[name] = save(name, y, meta, T)
    log[name] = {"plan": t, "voice": [(round(a,1), n) for a,d,n in sorted(T.voice)], "phr_used": used, "pool": len(pool)}
run_track("w1-mar", 30, 0, "intro_t30", ["p03","p05","p07","p14","p27"])
run_track("w1-jue", 40, 6, "intro_j40", ["p01","p02","p05","p07","p10","p12","p15","p19"])
run_track("w2-mar", 35, 0, "intro_t35", ["p01","p04","p07","p09","p12","p15"])
run_track("w2-jue", 45, 6, "intro_j45", ["p02","p05","p08","p10","p13","p18","p21","p24","p28"])
run_track("w3-mar", 35, 0, "intro_t35", ["p03","p06","p11","p14","p19","p22"])
run_track("w4-mar", 30, 0, "intro_t30", ["p17","p25","p29","p21","p24"])
# 400 m day
T = Track(); E = 900
T.add(0, EASY, "@easy"); T.say(1.0, "intro_400"); T.say(60, "ritmo"); T.say(600, "llevas10")
phrases(T, E, ["p16","p20","p26"], start=200, step=200, stop_before=120)
T.add(E-60, MIN, "@min"); T.say(E-59.1, "falta1_400"); countdown(T, E)
T.add(E, FAST, "@fast"); T.say(E+0.85, "q1")
sizes["w3-jue-warm"] = save("w3-jue-warm", T.render(), meta, T); log["w3-jue-warm"] = [(round(a,1), n) for a,d,n in sorted(T.voice)]
for i in range(1, 6):
    T = Track(); T.add(0, EASY, "@easy"); T.say(0.9, "rec400"); T.say(80.5, "prep"); countdown(T, 90)
    T.add(90, FAST, "@fast"); T.say(90.85, f"q{i+1}")
    sizes[f"rec{i}"] = save(f"rec{i}", T.render(), meta, T)
T = Track(); E = 600
T.add(0, EASY, "@easy"); T.say(0.9, "cierre"); T.say(180, "p23"); T.say(300, "faltan5"); T.say(420, "p27")
T.add(E-60, MIN, "@min"); T.say(E-59.1, "falta1"); countdown(T, E); T.add(E, DONE, "@done"); T.say(E+1.4, "fin")
sizes["w3-jue-cool"] = save("w3-jue-cool", T.render(), meta, T)
# sound test: voice, wait, beeps, voice
T = Track(); T.add(0, EASY, "@easy"); T.say(1.0, "test1"); countdown(T, 20); T.add(20, FAST, "@fast"); T.say(21.0, "test2")
sizes["prueba"] = save("prueba", T.render(), meta, T)
json.dump(SCHED, open("/home/claude/work/voz/sched.json", "w"), ensure_ascii=False)
if SCHED_ONLY: sys.exit(0)
# gym rests: LEAD seconds of silence first so "+30 s" can seek back
LEAD = 90
G = [f"g{i:02d}" for i in range(1, 17)]
def rest(name, N, phrase=None, voice="rest1"):
    T = Track(); T.add(0, np.zeros(10))
    if phrase: T.say(LEAD + 1.5, phrase)
    countdown(T, LEAD + N); T.add(LEAD + N, FAST, "@fast"); T.say(LEAD + N + 0.9, voice)
    sizes[name] = save(name, T.render(), meta)
for N in (150, 90, 45):
    rest(f"rest-{N}", N, None, "rest2" if N == 150 else "rest1")
for N in (150, 90):
    for g in G: rest(f"rest-{N}-{g}", N, g, "rest2" if N == 150 else "rest1")
gdur = {g: round(len(clip(g))/SR, 1) for g in G}
json.dump({"dur": meta, "lead": LEAD, "gdur": gdur}, open("/home/claude/work/voz/tracks.json", "w"), indent=0)
json.dump(log, open("/home/claude/work/voz/tracks.log.json", "w"), ensure_ascii=False, indent=1)
print("files", len(sizes), "total MB", round(sum(sizes.values())/1e6, 2))
for k in ["w1-jue","w2-mar","w2-jue","w3-jue-warm","rec1","w3-jue-cool","prueba","rest-150","rest-90-g01"]: print(k, sizes[k], meta[k])
