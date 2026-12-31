"""Ouve o som pronto do EP09 (voz + efeitos + música) fala por fala e compara com o roteiro.  python3 tools/apoio/ouve_ep09.py SOM.wav [parte/partes] [linhas de processador]"""
import re, sys, unicodedata, wave, difflib
import numpy as np
sys.path[:0] = ["src", "tools"]
import ep9_linha as L, ep9_previa as PV, som9 as S9
from ep9_falas import TEXTO
from faster_whisper import WhisperModel
w = wave.open(sys.argv[1]); k, n = map(int, (sys.argv[2] if len(sys.argv) > 2 else "0/1").split("/")); T = int(sys.argv[3]) if len(sys.argv) > 3 else 1
x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32).reshape(-1, w.getnchannels()).mean(1) / 32768; m_ = len(x) // 3 * 3; x = x[:m_].reshape(-1, 3).mean(1)
F = L.linha()[1]; Q = [(c, a, a + PV.FALAS[c.rstrip("_")][2], PV.FALAS[c.rstrip("_")][1]) for c, a in S9.ABERTURA] + [(c, a, b, TEXTO[c]) for c, (a, b) in F.items()]
G, i = [], 0                                                     # junta falas vizinhas em trechos de até 22 s: o ouvido entende melhor e vai mais rápido
while i < len(Q):
    j = i
    while j + 1 < len(Q) and Q[j + 1][2] - Q[i][1] < 22:
        j += 1
    G.append(Q[i:j + 1]); i = j + 1
li = lambda t: re.sub(r"[^a-z0-9 ]+", " ", unicodedata.normalize("NFD", t.lower()).encode("ascii", "ignore").decode()).split()
m = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=T); tot = ruim = 0
for g in G[k::n]:
    a, b = max(0, g[0][1] - 0.2), g[-1][2] + 0.3; y = np.concatenate([np.zeros(4800, np.float32), x[int(a * 16000):int(b * 16000)], np.zeros(8000, np.float32)]); s, _ = m.transcribe(y, language="pt", beam_size=3, condition_on_previous_text=False); o = " ".join(q.text.strip() for q in s); A, B = li(" ".join(q[3] for q in g)), li(o)
    sm = difflib.SequenceMatcher(None, A, B, False); e = [f"[{' '.join(A[i1:i2])} -> {' '.join(B[j1:j2])}]" for t, i1, i2, j1, j2 in sm.get_opcodes() if t != "equal"]; r = sum(max(i2 - i1, j2 - j1) for t, i1, i2, j1, j2 in sm.get_opcodes() if t != "equal"); tot += len(A); ruim += r
    print(f"{a:6.1f}-{b:6.1f} {len(A):3d} palavras, {r:2d} diferentes {' '.join(e)}", flush=True)
print("TOTAL", k, tot, "palavras;", ruim, "diferentes", f"({100 * ruim / max(1, tot):.1f}%)")
