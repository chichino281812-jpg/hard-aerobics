import sys, os, re, unicodedata, json
sys.path.insert(0, "/home/claude/work")
import wh, lines_km as L
def norm(s):
    s = unicodedata.normalize("NFD", s.lower()); s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9 ]", " ", s).split()
want = dict(L.L)
W2N = {L.num(i): i for i in range(0, 60)}; W2N.update({"un": 1, "veintiun": 21})
def nums(words):
    out, i = [], 0
    ws = [w for w in words]
    while i < len(ws):
        w = ws[i]
        if w.isdigit(): out.append(int(w)); i += 1; continue
        # join "treinta y dos" style
        for span in (3, 1):
            cand = " ".join(ws[i:i + span])
            if cand in W2N_N: out.append(W2N_N[cand]); i += span; break
        else: i += 1
    return out
W2N_N = {" ".join(norm(k)): v for k, v in W2N.items()}
def check(n, got):
    g = norm(got); kind = n[:2]; val = int(n[2:])
    key = {"km": "kilometro", "rm": "minutos", "rs": "segundo"}[kind]
    has = any(w.startswith(key) for w in g)
    return has and nums(g) == [val]
names = sys.argv[1:] or sorted(n[:-4] for n in os.listdir("clips"))
bad = []
for n in names:
    got = " ".join(w for w, a, b in wh.words(f"clips/{n}.mp4"))
    ok = check(n, got)
    if not ok: bad.append((n, want[n], got))
    print(("OK " if ok else "XX ") + n + " | " + got)
print("BAD", json.dumps(bad, ensure_ascii=False))
