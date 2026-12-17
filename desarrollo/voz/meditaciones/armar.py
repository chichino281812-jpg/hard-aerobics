# Arma las meditaciones (voz + pausas + cama musical) y las pistas de música en ciclo.
import sys, os, subprocess, numpy as np
sys.path.insert(0, "/home/claude/work/medit")
import med_lines
SR = 44100; VSR = 24000
OUTM = "/home/claude/app/audio/meditacion"; OUTU = "/home/claude/app/audio/musica"
os.makedirs(OUTM, exist_ok=True); os.makedirs(OUTU, exist_ok=True)
def load(path, ch=1):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", str(ch), "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, dtype=np.float32)
    return x.reshape(-1, ch) if ch > 1 else x
def clip(name):
    y = np.load(f"clips/{name}.npy")
    t = np.arange(int(len(y) * SR / VSR)) * VSR / SR
    return np.interp(t, np.arange(len(y)), y).astype(np.float32)
def rms(x): return float(np.sqrt(np.mean(x ** 2)))
def trim(x, thr_db=-50):
    m = np.abs(x) if x.ndim == 1 else np.abs(x).max(axis=1)
    idx = np.where(m > 10 ** (thr_db / 20))[0]
    return x[idx[0]: idx[-1] + 1] if len(idx) else x
def loopable(x, xf=4.0):
    """Cruza el final con el principio para que suene continuo en ciclo."""
    n = int(xf * SR); x = trim(x)
    head, body, tail = x[:n], x[n:-n], x[-n:]
    f = np.linspace(0, 1, n)[:, None] if x.ndim > 1 else np.linspace(0, 1, n)
    return np.concatenate([body, tail * (1 - f) + head * f])
def enc(x, path, br, ch):
    raw = np.clip(x, -1, 1).astype(np.float32).tobytes()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", str(ch), "-i", "-", "-codec:a", "libmp3lame", "-b:a", br, path], input=raw, check=True)
def bell(dur=2.5, f=528.0):
    t = np.arange(int(dur * SR)) / SR
    return (0.06 * np.sin(2 * np.pi * f * t) * np.exp(-t * 2.2) + 0.02 * np.sin(2 * np.pi * f * 2 * t) * np.exp(-t * 3.5)).astype(np.float32)

MUS = {}
for k in ("calma", "flujo", "dormir"):
    src = f"dl/musica-{k}.mp3"
    if not os.path.exists(src): print("falta", k); continue
    st = loopable(load(src, 2))
    st = st * (0.12 / rms(st))  # nivel parejo entre pistas
    pk = np.abs(st).max()
    if pk > 0.95: st *= 0.95 / pk
    enc(st, f"{OUTU}/{k}.mp3", "128k", 2)
    MUS[k] = st.mean(axis=1)
    print("música", k, round(len(st) / SR, 1), "s")

def track(key):
    parts = []
    def add(x): parts.append(x.astype(np.float32))
    def sil(s): add(np.zeros(int(s * SR), np.float32))
    cyc = {n: clip(n) for n, _, _ in med_lines.CICLO}
    add(np.zeros(int(2.5 * SR)))  # la música entra primero
    for name, text, pausa in med_lines.M[key]["lines"]:
        if name == "ciclo":
            for _ in range(3):
                for n, _, s in med_lines.CICLO:
                    c = cyc[n]; add(c); sil(max(0.6, s - len(c) / SR))
        elif name == "ciclo_mudo":
            for _ in range(4):
                for n, _, s in med_lines.CICLO:
                    b = bell(); seg = np.zeros(int(s * SR), np.float32); seg[:len(b)] += b[:len(seg)]; add(seg)
            sil(1.0)
        else:
            add(clip(name)); sil(pausa)
    v = np.concatenate(parts)
    bed_k = "dormir" if key == "m3" and "dormir" in MUS else "calma"
    bed = MUS[bed_k]
    tail = 20.0 if key == "m3" else 6.0
    n = len(v) + int(tail * SR)
    reps = int(np.ceil(n / len(bed))) + 1
    b = np.tile(bed, reps)[:n].copy()
    b *= 10 ** (-17 / 20)  # cama musical baja bajo la voz
    fi = int(3 * SR); b[:fi] *= np.linspace(0, 1, fi)
    fo = int(min(tail, 10) * SR); b[-fo:] *= np.linspace(1, 0, fo)
    out = b; out[:len(v)] += v
    pk = np.abs(out).max()
    if pk > 0.95: out *= 0.95 / pk
    enc(out, f"{OUTM}/{key}.mp3", "80k", 1)
    print("meditación", key, bed_k, round(n / SR / 60, 1), "min")
    return n / SR

for k in (sys.argv[1:] or list(med_lines.M)): track(k)
