import sys, subprocess, numpy as np, json
from faster_whisper import WhisperModel
_m = None
def load(path, sr=16000):
    raw = subprocess.run(["ffmpeg","-v","error","-i",path,"-ac","1","-ar",str(sr),"-f","s16le","-"],capture_output=True,check=True).stdout
    return np.frombuffer(raw, dtype=np.int16).astype(np.float32)/32768.0
def words(path):
    global _m
    if _m is None: _m = WhisperModel("small", device="cpu", compute_type="int8")
    segs, info = _m.transcribe(load(path), language="es", word_timestamps=True, vad_filter=False, condition_on_previous_text=False)
    out=[]
    for s in segs:
        for w in s.words: out.append((w.word.strip(), round(w.start,2), round(w.end,2)))
    return out
if __name__=="__main__":
    ws = words(sys.argv[1])
    print(" ".join(f"{w}@{a}" for w,a,b in ws))
