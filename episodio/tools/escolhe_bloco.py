"""EP09: escolhe a melhor gravação de cada fala (parágrafos já cortados e limpos por tools/corta_bloco.py), encurta só as pausas compridas demais, acerta o volume e guarda em build/voz_ep09/.

Uso: python3 tools/escolhe_bloco.py PASTA_DAS_FALAS [--so código,código]      (as 23 falas com gravação de verdade saem de build/minha7/limpa)
Não muda o tom, a velocidade nem o timbre: é a voz do dono do canal do jeito que foi gravada.
"""
import glob, json, os, re, sys
import numpy as np
sys.path[:0] = ["src", "tools"]
import limpa_fundo as LF
from corta_bloco import SR, apara, energia
from ep9_blocos import BLOCOS, TX
from ep9_falas import COMO, FALAS
SAI = "build/voz_ep09"; ALVO = -19.0                              # volume (dBFS) das partes faladas, igual ao da amostra aprovada


def pausas(x, texto):
    """limite de cada pausa de dentro da fala: 0,50 s no fim de frase, 0,55 s nas reticências, 0,30 s na vírgula e 0,14 s fora de pontuação"""
    e = np.convolve(energia(x), np.ones(3) / 3, "same"); q = e < np.percentile(e, 95) - 30; P = []; k = None
    for t in range(6, len(q) - 12):
        if q[t]: k = t if k is None else k
        elif k is not None:
            if t - k >= 9: P.append((k, t))
            k = None
    sin = re.findall(r"(\.\.\.|[,.:!?;])(?=\s)", texto); lim = {",": 0.30, ":": 0.36, ";": 0.36, "...": 0.55}; grandes = sorted(sorted(P, key=lambda p: p[0] - p[1])[:len(sin)]); L = {p: 0.14 for p in P}
    for p, s in zip(grandes, sin): L[p] = lim.get(s, 0.50)
    y, m = [], 0; f = SR // 200
    for a, b in P:
        h = L[(a, b)]
        if (b - a) / 100 > h + 0.02:
            i, j = int((a / 100 + h * 0.55) * SR), int((b / 100 - h * 0.45) * SR); y.append(x[m:i]); m = j
    y.append(x[m:]); o = y[0].copy()
    for z in y[1:]:
        n = min(f, len(o), len(z)); r = np.linspace(0, 1, n); o = np.concatenate([o[:-n], o[-n:] * (1 - r) + z[:n] * r, z[n:]])
    return o


def nivela(x, alvo=ALVO):
    e = energia(x); v = e > np.percentile(e, 95) - 24; y = x[:len(v) * 480].reshape(-1, 480)[v]; x = x * 10 ** (alvo / 20) / np.sqrt((y ** 2).mean() + 1e-12); a = np.abs(x); t = 0.70
    return np.where(a > t, np.sign(x) * (t + (0.93 - t) * np.tanh((a - t) / (0.93 - t))), x)


def bordas(x):
    """1 = começo ou fim cortado no meio do som"""
    e = energia(x); r = np.percentile(e, 95); return float(e[:4].max() > r - 9) + float(e[-5:-1].max() > r - 16)


def nota(v, x, c):
    n = sum(ch.isalpha() for ch in TX[c]); r = n / max(0.3, v["dur"] - 0.18 - max(0, v["maior"] - 0.3)); return 7 * min(1, v["ok"]) - 0.40 * v["buracos"] - 0.7 * max(0, v["maior"] - 0.5) - 0.7 * bordas(x) - 0.10 * max(0, abs(r - 13.5) - 2.5) + 0.012 * min(40, v["clareza"])


def real(ps):
    o = []
    for g, a, b in ps:
        x = LF.le(f"build/minha7/limpa/{g}.wav"); e = energia(x); i0, i1 = max(0, int((a - 0.14) * 100)), int((b - 0.03) * 100); i = i0 + int(np.argmin(e[i0:int((a + 0.03) * 100)])) if a > 0.2 else 0; j = i1 + int(np.argmin(e[i1:int((b + 0.17) * 100)])); o.append(apara(x[i * SR // 100:(j + 1) * SR // 100]))          # corta no ponto mais quieto perto dos limites
    y = o[0]
    for z in o[1:]: y = np.concatenate([y[:-int(0.05 * SR)], np.zeros(int(0.10 * SR)), z])
    return y


if __name__ == "__main__":
    pasta = sys.argv[1]; so = set(sys.argv[sys.argv.index("--so") + 1].split(",")) if "--so" in sys.argv else None; D = {}; os.makedirs(SAI, exist_ok=True); E = {}
    for f in sorted(glob.glob(f"{pasta}/info_*.json")): D.update(json.load(open(f)))
    FORCA = json.load(open("build/ep9/forca_bloco.json")) if os.path.exists("build/ep9/forca_bloco.json") else {}
    for b in BLOCOS:
        T = {}
        for k, v in D.items():
            nm, c = k.split("|")
            if nm.split("__")[0] == b[0] and v.get("ok", 0) > 0.6:
                jt, *_, sd = nm.split("__")[1].split("_"); p = f"{pasta}/{c}__{b[0]}_{jt}_{sd}.wav"
                if os.path.exists(p): x = LF.le(p); T.setdefault(c, {})[sd] = (nota(v, x, c), v, p)
        soma = {}
        for c, q in T.items():
            for sd, w in q.items(): soma[sd] = soma.get(sd, 0) + w[0]
        melhor = max(soma, key=soma.get)
        for c, q in T.items():
            sd = str(FORCA[c]) if c in FORCA else max(q, key=lambda s: q[s][0] + 0.35 * (s == melhor)); n, v, p = q[sd]; E[c] = dict(arq=p, nota=round(n, 2), ok=v["ok"], buracos=v["buracos"], maior=v["maior"], ouviu=v["ouviu"], borda=bordas(LF.le(p)))
    tot = 0
    for c in dict.fromkeys(list(TX) + [f[0] for f in FALAS]):
        if so and c not in so: continue
        h = COMO.get(c)
        if isinstance(h, tuple): x = real(h[1]); E[c] = dict(arq="real")
        elif c in E: x = pausas(LF.le(E[c]["arq"]), TX[c])
        else: print("SEM GRAVAÇÃO:", c); continue
        x = nivela(x); LF.grava(f"{SAI}/{c}.wav", x); E[c]["dur"] = round(len(x) / SR, 2); tot += E[c]["dur"]
    json.dump(E, open(f"{SAI}/escolha.json", "w"), ensure_ascii=False, indent=1); print(len(E), "falas,", round(tot, 1), "s")
