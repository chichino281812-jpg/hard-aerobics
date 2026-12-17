import lines, json
def tag(n):
    if n.startswith("recta") or (n[0] == "q" and n[1:].isdigit()): return "[excited]"
    if n[0] == "g" or n.startswith("rest"): return "[confident]"
    return "[warmly]"
def prompt(k): return " [long pause] ".join(f"{tag(n)} {t}" for n, t in lines.B[k])
if __name__ == "__main__":
    tot = 0
    for k in sorted(lines.B, key=lambda s: int(s[1:])):
        p = prompt(k); tot += len(p); print("=== " + k); print(p)
    print("chars", tot)
