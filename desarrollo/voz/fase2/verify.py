import sys, re, unicodedata, difflib, json
sys.path.insert(0, "/home/claude/work"); sys.path.insert(0, "/home/claude/work/f2voz")
import wh, lines_f2 as L
def norm(s):
    s = unicodedata.normalize("NFD", s.lower()); s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9 ]", " ", s).split()
NUM = {"1":"uno","2":"dos","3":"tres","4":"cuatro","5":"cinco","6":"seis","7":"siete","8":"ocho","9":"nueve","10":"diez","15":"quince","30":"treinta","40":"cuarenta","45":"cuarenta y cinco","800":"ochocientos","400":"cuatrocientos","1954":"mil novecientos cincuenta y cuatro","1989":"mil novecientos ochenta y nueve","2003":"dos mil tres","10000":"diez mil"}
def words(s): return " ".join(NUM.get(w, w) for w in norm(s)).split()
out = []
for k in L.B:
    for name, tag, text in L.B[k]:
        got = " ".join(w for w, a, b in wh.words(f"clips/{name}.mp4"))
        r = difflib.SequenceMatcher(None, words(text), words(got)).ratio()
        out.append((round(r, 2), name, got))
        print(f"{r:.2f} {name} | {got}", flush=True)
json.dump(out, open("verify.json", "w"), ensure_ascii=False, indent=0)
