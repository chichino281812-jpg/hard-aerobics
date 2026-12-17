import sys, os, numpy as np, difflib, subprocess, unicodedata, re
sys.path.insert(0, "/home/claude/work"); import wh, coach_lines
def norm(s): s = unicodedata.normalize("NFD", s.lower()); s = "".join(c for c in s if unicodedata.category(c) != "Mn"); return re.sub(r"[^a-z ]", "", s).strip()
bad = []
for k, L in coach_lines.B.items():
    for n, t in L:
        y = np.load(f"clips/{n}.npy"); p = f"/tmp/v_{n}.wav"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", "24000", "-ac", "1", "-i", "-", p], input=np.concatenate([np.zeros(4800, np.float32), y, np.zeros(4800, np.float32)]).tobytes(), check=True)
        got = " ".join(w[0] for w in wh.words(p))
        r = difflib.SequenceMatcher(None, norm(got), norm(t)).ratio()
        if r < 0.75: bad.append((n, t, got, round(r, 2)))
print("checked", sum(len(L) for L in coach_lines.B.values()), "bad", len(bad))
for b in bad: print(b)
