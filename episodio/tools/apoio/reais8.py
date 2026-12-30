"""corta os pedaços das gravações de verdade usados no episódio e confere o texto"""
import sys, os, json, difflib, re, unicodedata; sys.path[:0] = ["src", "tools"]
import numpy as np
from ep8_falas import FALAS
from banco_voz import le, corta, junta, grava, nivel, SR
from acabamento_voz import pontas
R = {}
import subprocess
L = lambda p: np.frombuffer(subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-i', p, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True).stdout, np.float32)
def pedaco(a, i, f, limite=0.42, folga=0.14, duro=(False, False)):
    if a not in R: R[a] = le(f"build/minha7/{a}.wav")
    if not any(duro): return corta(R[a], i, f, limite, folga)
    k = SR // 1000; i2, f2 = i if duro[0] else i - folga, f if duro[1] else f + folga; x = R[a][int(i2 * SR):int(f2 * SR)].copy(); n = 12 * k; x[:n] *= np.linspace(0, 1, n); x[-n:] *= np.linspace(1, 0, n); pad = np.zeros(int(0.2 * SR)) + 1e-6; y = np.concatenate([pad, x, pad]); return corta(y, 0.2 + (0 if duro[0] else folga), 0.2 + len(x) / SR - (0 if duro[1] else folga), limite, 0.0 if all(duro) else folga)
DURO = {("igual", 0): (True, False), ("aindaestou", 0): (True, True)}
so = set(sys.argv[2:]); out = {}
for c, q, t, h in FALAS:
    if not isinstance(h, tuple) or (so and c not in so): continue
    ps = [pedaco(*p, duro=DURO.get((c, i), (False, False))) for i, p in enumerate(h[1])]
    x = ps[0] if len(ps) == 1 else junta(ps, 0.30 if c == "aindaestou" else 0.0)
    x = pontas(x); grava(f"build/ep8/reais/{c}.wav", x); out[c] = t; print(c, "%.2f" % (len(x) / SR), flush=True)
if sys.argv[1] == "confere":
    from faster_whisper import WhisperModel
    N = lambda t: re.sub(r"[^\w ]", "", unicodedata.normalize("NFD", t.lower().replace("para o ", "pro ").replace("para a ", "pra ").replace("para ", "pra ")).encode("ascii", "ignore").decode()).strip()
    m = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=2)
    for c, t in out.items():
        ws = [w for s in m.transcribe(L(f"build/ep8/reais/{c}.wav"), language="pt", word_timestamps=True)[0] for w in s.words]; y = "".join(w.word for w in ws)
        print("%.2f" % difflib.SequenceMatcher(None, N(t), N(y)).ratio(), c, "|", t, "|", y, flush=True)
