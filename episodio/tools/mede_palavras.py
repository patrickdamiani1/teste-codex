"""Mede palavra por palavra (tom, subida e descida, rouquidão natural, brilho, movimento do som) e compara com as palavras das gravações de verdade do dono do canal.
Serve para achar palavra com som de robô: tom parado, som liso demais, consoante sumida ou palavra corrida.

  PRAAT/bin/python tools/mede_palavras.py real SAIDA.json                 mede as 7 gravações (build/minha7)
  PRAAT/bin/python tools/mede_palavras.py nova PASTA_TC SAIDA.json i/n    mede as falas cortadas por tools/voz10.py
"""
import glob, json, os, re, sys
import numpy as np, parselmouth as pm
sys.path[:0] = ["tools"]
import limpa_fundo as LF
SR = 24000
MEL = None


def mel(n=512, b=40):
    global MEL
    if MEL is None:
        h = lambda f: 2595 * np.log10(1 + f / 700); g = np.interp(np.linspace(h(80), h(11000), b + 2), h(np.fft.rfftfreq(n, 1 / SR)), np.arange(n // 2 + 1)); MEL = np.zeros((b, n // 2 + 1)); k = np.arange(n // 2 + 1)
        for i in range(b): MEL[i] = np.maximum(0, np.minimum((k - g[i]) / max(1e-6, g[i + 1] - g[i]), (g[i + 2] - k) / max(1e-6, g[i + 2] - g[i + 1])))
        MEL /= MEL.sum(1, keepdims=True) + 1e-9
    return MEL


def trilhas(x):
    """tom (Hz, 0 = sem voz), harmonia (dB) e espectro em faixas de ouvido, tudo a cada 10 ms"""
    s = pm.Sound(np.concatenate([np.zeros(960), x, np.zeros(1200)]).astype(float), SR); f = s.to_pitch_ac(time_step=0.01, pitch_floor=70, pitch_ceiling=450, very_accurate=False); h = s.to_harmonicity_cc(0.01, 70); t = np.arange(len(x) // 240) * 0.01 + 0.005 + 0.04
    F = np.nan_to_num(np.array([f.get_value_at_time(q) for q in t])); H = np.array([h.get_value(q) for q in t]); z = np.concatenate([np.zeros(256), x, np.zeros(512)]); w = np.hanning(512); Z = np.stack([z[int((q - 0.04) * SR):int((q - 0.04) * SR) + 512] * w for q in t]); P = np.abs(np.fft.rfft(Z, axis=1)) ** 2; return F, H, 10 * np.log10(P @ mel().T + 1e-10), P


def palavra(F, H, L, P, a, b, w, med):
    i, j = max(0, int(a * 100)), min(len(F), int(b * 100) + 1); n = sum(c.isalpha() for c in w)
    if j - i < 5 or not n: return None
    f, l = F[i:j], L[i:j]; e = l.max(1); viva = e > np.percentile(L.max(1), 95) - 30; v = (f > 0) & viva
    if v.sum() < 4: return None
    st = 12 * np.log2(np.where(f > 0, f, 1) / med); d = np.diff(st)[(f[1:] > 0) & (f[:-1] > 0)]; d = d[np.abs(d) < 3]; q = l - l.mean(1, keepdims=True); fr = np.fft.rfftfreq(512, 1 / SR); p = P[i:j][viva].sum(0); B = lambda x0, x1: p[(fr >= x0) & (fr < x1)].sum() + 1e-12; hv = H[i:j][v]; hv = hv[hv > -100]
    par = np.convolve(np.abs(d) < 0.12, np.ones(6), "valid").max() / 6 if len(d) >= 6 else 0.0
    return dict(ritmo=(viva.sum() * 0.01) / n, tom=float(np.median(st[v])), sobe=float(np.percentile(st[v], 92) - np.percentile(st[v], 8)), micro=float(np.mean(np.abs(d))) if len(d) else 0.0, parado=float(par), harm=float(hv.mean()) if len(hv) else 0.0, mexe=float(np.abs(np.diff(q, axis=0))[viva[1:]].mean()) if viva[1:].any() else 0.0, medio=float(10 * np.log10(B(2500, 5000) / B(150, 2500))), agudo=float(10 * np.log10(B(5000, 11000) / B(150, 2500))), voz=float(v.sum() / max(1, viva.sum())))


if __name__ == "__main__":
    if sys.argv[1] == "real":
        R = []
        for k, g in zip(range(1, 8), (19, 20, 21, 23, 27, 28, 29)):
            p = f"build/minha7/limpa/r{k}.wav"; x = LF.le(p, SR); T = trilhas(x); m = np.median(T[0][T[0] > 0])
            for s in json.load(open(f"build/minha7/t{g}.json")):
                for a, b, w, pr in s["w"]:
                    q = palavra(*T, a, b, w, m)
                    if q: R.append(dict(q, w=w.strip(), g=k, a=a, b=b, pr=pr, hz=float(m)))
        json.dump(R, open(sys.argv[2], "w"), ensure_ascii=False); print(len(R), "palavras de verdade")
    else:
        pasta, sai, (i, n) = sys.argv[2], sys.argv[3], map(int, sys.argv[4].split("/")); D = {}; O = json.load(open(sai)) if os.path.exists(sai) else {}
        for f in sorted(glob.glob(f"{pasta}/info_*.json")): D.update(json.load(open(f)))
        K = sorted({k.split("|")[0] for k in D})[i::n]; hz = float(os.environ.get("TOM", 0))
        for nm in K:
            Q = [(k, v) for k, v in D.items() if k.split("|")[0] == nm and v.get("ws")]; X = {k: LF.le(f"{pasta}/{k.split('|')[1]}@{nm}.wav", SR) for k, _ in Q if k not in O}
            if not X: continue
            T = {k: trilhas(x) for k, x in X.items()}; m = hz or np.median(np.concatenate([t[0][t[0] > 0] for t in T.values()] or [np.array([120.0])]))
            for k, v in Q:
                if k in T: O[k] = dict(hz=float(np.median(T[k][0][T[k][0] > 0])) if (T[k][0] > 0).any() else 0.0, ws=[dict(palavra(*T[k], a, bb, w, m) or {}, w=w, a=a, b=bb, pr=pr) for a, bb, w, pr in v["ws"]])
        json.dump(O, open(sai, "w"), ensure_ascii=False); print(len(O), "falas medidas")
