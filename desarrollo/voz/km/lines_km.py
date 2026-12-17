U = ["cero","uno","dos","tres","cuatro","cinco","seis","siete","ocho","nueve","diez","once","doce","trece","catorce","quince","dieciséis","diecisiete","dieciocho","diecinueve","veinte","veintiuno","veintidós","veintitrés","veinticuatro","veinticinco","veintiséis","veintisiete","veintiocho","veintinueve"]
T = {3:"treinta",4:"cuarenta",5:"cincuenta"}
def num(n):
    if n < 30: return U[n]
    t, u = divmod(n, 10)
    return T[t] + ("" if u == 0 else " y " + U[u])
def apoc(s):   # "uno" -> "un" before a masculine noun
    if s == "uno": return "un"
    if s == "veintiuno": return "veintiún"
    if s.endswith(" y uno"): return s[:-3] + "un"
    return s
L = []
for k in range(1, 31): L.append((f"km{k:02d}", f"Kilómetro {num(k)}."))
for m in range(3, 16): L.append((f"rm{m:02d}", f"Ritmo: {num(m)} minutos,"))
for s in range(1, 60): L.append((f"rs{s:02d}", f"{apoc(num(s))} segundo{'s' if s != 1 else ''}."))
B = {}
size = 12
for i in range(0, len(L), size): B[f"k{i // size + 1}"] = L[i:i + size]
def prompt(k): return " [long pause] ".join(("[warmly] " if j == 0 else "") + t for j, (n, t) in enumerate(B[k]))
if __name__ == "__main__":
    tot = 0
    for k in B:
        p = prompt(k); tot += len(p); print(k, len(B[k]), p[:160])
    print(len(L), "lines", tot, "chars")
    print([t for n, t in L if n in ("rs01","rs21","rs31","rs41","rs51","rs42","rm05","km21")])
