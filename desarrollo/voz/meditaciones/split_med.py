import sys, numpy as np, subprocess, os, json, re, unicodedata, difflib
sys.path.insert(0, "/home/claude/work"); sys.path.insert(0, "/home/claude/work/medit")
import wh, med_lines
class lines: B = {k: med_lines.items(k) for k in list(med_lines.M) + ["ciclo"]}
SR = 24000
SRC = os.environ.get("SRC", "/home/claude/dl/veda"); OUT = os.environ.get("OUT", "clips")
def load(path, sr=SR):
    raw = subprocess.run(["ffmpeg","-v","error","-i",path,"-ac","1","-ar",str(sr),"-f","s16le","-"],capture_output=True,check=True).stdout
    return np.frombuffer(raw, dtype=np.int16).astype(np.float32)/32768.0
def norm(w):
    w = unicodedata.normalize("NFD", w.lower()); w = "".join(c for c in w if unicodedata.category(c) != "Mn")
    w = re.sub(r"[^a-z0-9]", "", w)
    return NUM.get(w, w)
NUM = {"diez":"10","veinte":"20","treinta":"30","cuarenta":"40","quince":"15","noventa":"90","cuatrocientos":"400","uno":"1","dos":"2","tres":"3","cuatro":"4","cinco":"5","seis":"6","ocho":"8"}
HOP = SR//200  # 5 ms
def env(x):
    n = len(x)//HOP
    rms = np.sqrt(np.mean(x[:n*HOP].reshape(n,HOP)**2,axis=1)+1e-12)
    db = 20*np.log10(rms)
    k = 8
    return np.convolve(db, np.ones(k)/k, mode="same")
os.makedirs(OUT, exist_ok=True)
report = {}; bad = []
only = sys.argv[1:] or list(lines.B)
if os.path.exists(OUT + "/report.json"): report = json.load(open(OUT + "/report.json"))
for k in only:
    items = lines.B[k]
    path = f"{SRC}/{k}.mp3"
    ws = [w for w in wh.words(path) if norm(w[0])]
    exp = []; 
    for li, (name, text) in enumerate(items):
        for t in text.split():
            if norm(t): exp.append((norm(t), li))
    sm = difflib.SequenceMatcher(None, [norm(w[0]) for w in ws], [e[0] for e in exp], autojunk=False)
    line_of = [None]*len(ws)
    for blk in sm.get_matching_blocks():
        for d in range(blk.size): line_of[blk.a+d] = exp[blk.b+d][1]
    # first/last matched whisper index per line
    first = {}; last = {}
    for i, l in enumerate(line_of):
        if l is None: continue
        first.setdefault(l, i); last[l] = i
    if len(first) != len(items):
        print(k, "ALIGN FAIL: lines matched", sorted(first)); bad.append(k); continue
    x = load(path); e = env(x); T = len(x)/SR
    # boundary between consecutive lines: biggest time gap among words in (last[l], first[l+1]]
    cuts = []; startw = {0: 0}
    for l in range(len(items)-1):
        a, b = last[l], first[l+1]
        best = None
        for i in range(a, b):
            gap = ws[i+1][1] - ws[i][2]
            if best is None or gap > best[0]: best = (gap, i)
        i = best[1]
        startw[l+1] = i + 1
        lo, hi = ws[i][2], max(ws[i+1][2], ws[i][2] + 0.3)   # search from end of last word to END of next word (start stamps run early)
        cuts.append((lo, hi))
    def quietest(lo, hi, win=0.4):
        a = int(lo*SR/HOP); b = min(int(hi*SR/HOP), len(e)-1); w = int(win*SR/HOP)
        if b - a <= w: return (a+b)//2
        c = np.convolve(e[a:b], np.ones(w)/w, mode="valid")
        return a + int(np.argmin(c)) + w//2
    mids = [quietest(lo, hi) for lo, hi in cuts]
    edges = [0] + mids + [len(e)-1]
    wtext = {}
    for i, l in enumerate(line_of): pass
    for li, (name, text) in enumerate(items):
        a, b = edges[li], edges[li+1]
        seg = e[a:b]
        floor = np.percentile(seg, 5); peak = np.percentile(seg, 95)
        thr = peak - 14
        fr = lambda t: int(t*SR/HOP)
        w_first, w_last = ws[startw[li]], ws[last[li]]
        quiet = e < thr
        def run_quiet(i, n):   # n consecutive quiet frames starting at i
            return i + n <= len(quiet) and quiet[i:i+n].all()
        N = 24  # 120 ms
        # end: first sustained silence after the last matched word (search from a bit before its end)
        j = max(a, fr(w_last[2]) - 12); end = b
        while j < b:
            if run_quiet(j, 50): end = j; break
            j += 1
        # start: last sustained silence before the first matched word ends
        j = min(end, fr(w_first[2])) - N; start = a
        while j > a:
            if run_quiet(j, N): start = j + N; break
            j -= 1
        # drop leading quiet frames
        while start < end and quiet[start]: start += 1
        a2 = max(a*HOP, start*HOP - int(0.10*SR)); b2 = min(b*HOP, len(x), end*HOP + int(0.22*SR))
        y = x[a2:b2].copy()
        act = y[np.abs(y) > 10**((peak-20)/20)]
        rms = np.sqrt(np.mean(act**2)) if len(act) else 0.05
        g = 10**(-21/20) / rms
        y = y * g
        pk = np.max(np.abs(y))
        if pk > 0.9: y = y * (0.9/pk)
        f = int(0.025*SR); y[:f] *= np.linspace(0,1,f); y[-f:] *= np.linspace(1,0,f)
        np.save(f"{OUT}/{name}.npy", y)
        heard = " ".join(w[0] for w in ws if a2/SR - 0.6 <= w[1] and w[2] <= b2/SR + 0.3)
        report[name] = {"text": text, "dur": round(len(y)/SR,2), "at": [round(a2/SR,2), round(b2/SR,2)], "floor": round(float(floor)), "peak": round(float(peak))}
        print(f"{name:14s} {a2/SR:6.2f}-{b2/SR:6.2f} ({len(y)/SR:5.2f}s) cps {len(text)/(len(y)/SR):4.1f} floor {floor:4.0f} peak {peak:4.0f} gain {20*np.log10(g):4.1f}")
json.dump(report, open(OUT + "/report.json","w"), ensure_ascii=False, indent=1)
print("bad:", bad)
