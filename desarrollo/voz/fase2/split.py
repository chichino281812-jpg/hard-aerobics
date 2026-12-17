import sys, numpy as np, subprocess, os
sys.path.insert(0, "/home/claude/work/f2voz")
import lines_f2 as L
SR = 24000
def load(path):
    raw = subprocess.run(["ffmpeg","-v","error","-i",path,"-ac","1","-ar",str(SR),"-f","s16le","-"],capture_output=True,check=True).stdout
    return np.frombuffer(raw, dtype=np.int16).astype(np.float32)/32768.0
def segments(x, thr_db=-45.0, min_gap=0.8, min_speech=0.12):
    hop = SR//100; n = len(x)//hop
    rms = np.sqrt(np.mean(x[:n*hop].reshape(n,hop)**2,axis=1)+1e-12)
    sm = np.convolve(20*np.log10(rms), np.ones(5)/5, mode="same"); sp = sm > thr_db
    runs=[]; i=0
    while i<n:
        if sp[i]:
            j=i
            while j<n and sp[j]: j+=1
            if (j-i)*hop/SR >= min_speech: runs.append([i,j])
            i=j
        else: i+=1
    segs=[]
    for r in runs:
        if segs and (r[0]-segs[-1][1])*hop/SR < min_gap: segs[-1][1]=r[1]
        else: segs.append(list(r))
    return [(a*hop, b*hop) for a,b in segs]
def norm(y, target):
    sp = y[np.abs(y) > 0.02]
    g = target / max(1e-4, float(np.sqrt(np.mean(sp**2)))) if len(sp) else 1.0
    return np.clip(y * g, -0.98, 0.98)
def cut(k, write=True, gap=0.8):
    x = load(f"dl/{k}.mp3"); segs = segments(x, min_gap=gap); items = L.B[k]
    ok = len(segs) == len(items)
    print(k, len(items), len(segs), "OK" if ok else "MISMATCH", [round((b-a)/SR,2) for a,b in segs])
    if not ok or not write: return ok
    os.makedirs("clips", exist_ok=True)
    for (name, tag, text), (a, b) in zip(items, segs):
        a2 = a; hop = SR//100   # walk back over soft onsets (a quiet "k" or "p") the threshold missed
        while a2 - hop > 0 and a - a2 < int(0.5*SR) and 20*np.log10(np.sqrt(np.mean(x[a2-hop:a2]**2))+1e-9) > -66: a2 -= hop
        a2 = max(0, a2 - int(0.05*SR)); b2 = min(len(x), b + int(0.18*SR))
        y = x[a2:b2].copy(); f = int(0.02*SR); y[:f] *= np.linspace(0,1,f); y[-f:] *= np.linspace(1,0,f)
        np.save(f"/home/claude/work/voz/clips_cc/{name}.npy", norm(y, 0.098).astype(np.float32))
        pcm = (norm(y, 0.143)*32767).astype(np.int16).tobytes()
        subprocess.run(["ffmpeg","-v","error","-y","-f","s16le","-ar",str(SR),"-ac","1","-i","-","-ar","48000","-c:a","aac","-b:a","64k","-movflags","+faststart",f"clips/{name}.mp4"], input=pcm, check=True)
    return ok
if __name__ == "__main__":
    write = os.environ.get("WRITE") == "1"
    for k in sys.argv[1:]: cut(k, write)
