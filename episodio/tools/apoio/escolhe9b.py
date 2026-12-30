"""EP09: escolhe a melhor tomada de cada fala, faz o acabamento e guarda em build/voz_ep09/<codigo>.wav (todos com a voz do dono do canal, sem mudar o tom)
   escolhe9b.py [i/n] [códigos…]      (sem código: tudo que já tem tomada conferida e ainda não foi guardado; --refaz para refazer)"""
import json, os, sys, glob, re, difflib, unicodedata, fcntl; sys.path[:0] = ["tools", "build", "src"]
import numpy as np
from banco_voz import le, nivel, SR, grava, corta, junta
from acabamento_voz import casa, ar, pontas
from escolhe7 import pausas, real
from ep9_falas import FALAS, TEXTO, COMO, QUEM
D = "build/voz_ep09"; os.makedirs(D, exist_ok=True); T, V, M = {}, {}, {}
for d, a in ((T, "texto"), (V, "voz"), (M, "tom")):
    for f in glob.glob(f"build/ep9/m_{a}_*.json"): d.update(json.load(open(f)))
FORCA = {}                                                      # escolhas feitas na mão: codigo -> pedaço do nome da tomada
try: FORCA = json.load(open("build/ep9/forca9.json"))
except FileNotFoundError: pass
N = lambda t: re.sub(r"[^\w ]", "", unicodedata.normalize("NFD", t.lower()).encode("ascii", "ignore").decode()).strip()
NUM = [("dezoito mil", "18 mil"), ("mil novecentos e noventa e oito", "1998"), ("tres milhoes e um", "3 milhoes e 1"), ("tres milhoes e uma", "3 milhoes e uma"), ("cinquenta", "50"), ("quarenta", "40"), ("vinte e oito", "28"), ("dezoito", "18"), ("dois pes", "2 pes"), ("cinco da tarde", "5 da tarde"), ("numero um", "numero 1"), ("numero dois", "numero 2"), ("numero tres", "numero 3"), ("nota dez", "nota 10"), ("dez", "10"), ("nove", "9"), ("oito", "8"), ("mil", "1000"), ("noventa", "90"), ("trinta", "30"), ("vinte", "20"), ("cem", "100"), ("para o ", "pro "), ("para a ", "pra "), ("para ", "pra "), ("tres", "3"), ("dois", "2"), ("duas", "2"), ("cinco", "5"), ("quatro", "4"), ("sete", "7")]
def nu(t):
    t = N(t)
    for a, b in NUM: t = re.sub(rf"\b{a}\b" if not a.endswith(" ") else rf"\b{a}", b, t)
    return t
def certo(p, c): return max(T[p][0], difflib.SequenceMatcher(None, nu(TEXTO[c]), nu(T[p][3])).ratio())
def nota(p, c):
    v, m = V.get(p, [0.6])[0], M.get(p, {}); s = m.get("silabas_s", 5); return 3.0 * certo(p, c) + 1.0 * v - 0.05 * max(0, abs(s - 5.2) - 1.0) - 0.012 * max(0, m.get("faixa_st", 9) - 15) - 0.02 * max(0, 6 - m.get("faixa_st", 9))
def pega(p, mx):
    ref = os.path.basename(p).split("__")[1].rsplit("_", 4)[0]; x = le(p); f = T[p][2]; k = SR // 100; e = nivel(x); q = e > np.percentile(e, 95) - 34; j = min(len(q) - 1, int(f * 100))
    while j < len(q) - 1 and j < int((f + 0.30) * 100) and q[j]: j += 1
    x = x[:min(len(x), (j + 14) * k)]; r = real(ref); return pausas(pontas(ar(casa(x, r), r)), mx)
def nivela(x, alvo=-20.5):
    e = nivel(x); v = e > np.percentile(e, 95) - 22; k = SR // 100; y = np.concatenate([x[i * k:(i + 1) * k] for i in np.flatnonzero(v)]); g = 10 ** ((alvo - 20 * np.log10(np.sqrt((y ** 2).mean()) + 1e-9)) / 20); x = x * g; t = 0.80; a = np.abs(x); return np.where(a > t, np.sign(x) * (t + (0.97 - t) * np.tanh((a - t) / (0.97 - t))), x)
R = {}
def pedaco(a, i, f, folga=0.14):
    R.setdefault(a, le(f"build/minha7/{a}.wav")); return corta(R[a], i, f, 0.42, folga)
GANHO = dict(tudoperde=-0.5, faltou=-0.5, carta1=-0.5, carta2=-0.5, carta3=-0.5, pramim=-1.0)
if __name__ == "__main__":
    a = sys.argv[1:]; refaz = "--refaz" in a; a = [x for x in a if x != "--refaz"]; parte = (0, 1); E_ = {}; tot = 0
    if a and "/" in a[0]: i, n = a.pop(0).split("/"); parte = (int(i), int(n))
    for ix, f in enumerate(FALAS):
        c, h = f[0], COMO[f[0]]
        if (a and c not in a) or ix % parte[1] != parte[0] or (os.path.exists(f"{D}/{c}.wav") and not refaz and not a): continue
        if isinstance(h, tuple):
            ps = [pedaco(*p) for p in h[1]]; x = pontas(ps[0] if len(ps) == 1 else junta(ps, 0.0)); n = "real"
        else:
            L = [p for p in glob.glob(f"build/ep9/t9/{c}__*.wav") if p in T and FORCA.get(c, "") in p]
            if not L: continue
            L.sort(key=lambda p: -nota(p, c)); p = L[0]; n = os.path.basename(p)[:-4]; x = pega(p, 0.55 if "..." in TEXTO[c] else 0.42)
        x = nivela(x) * 10 ** (GANHO.get(c, 0) / 20); grava(f"{D}/{c}.wav", x); d = len(x) / SR; tot += d; E_[c] = dict(arq=n, dur=round(d, 3)); print(f"{c:13s} {d:5.2f}  {n.replace('_0.5_0.5_0.75', '')[:34]:34s} {'' if n == 'real' else '%.2f %.2f %s' % (certo(p, c), V.get(p, [0])[0], T[p][3][:84])}")
    print("%d falas, %.1f s" % (len(E_), tot)); J = f"{D}/escolha.json"; tr = open(J + ".tranca", "w"); fcntl.flock(tr, fcntl.LOCK_EX); o = json.load(open(J)) if os.path.exists(J) else {}; o.update(E_); json.dump(o, open(J, "w"), ensure_ascii=False, indent=1)
