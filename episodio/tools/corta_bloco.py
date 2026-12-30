"""EP09: escuta cada parágrafo falado (tools/voz_minha.py), tira o fundo (tools/limpa_fundo.py), acha onde cada fala começa e termina e corta fala por fala.

Uso: python3 tools/corta_bloco.py PASTA_DA_REDE PASTA_DOS_BLOCOS SAIDA i/n       (grava SAIDA/<fala>__<bloco>_<jeito>_<semente>.wav e SAIDA/info_i.json)
"""
import difflib, glob, json, os, re, sys, unicodedata
import numpy as np
sys.path[:0] = ["src", "tools"]
import limpa_fundo as LF
SR = 48000
NUM = {"1998": "mil novecentos e noventa e oito", "5": "cinco", "3": "tres", "40": "quarenta", "50": "cinquenta", "28": "vinte e oito", "10": "dez", "18": "dezoito", "18000": "dezoito mil", "2": "dois", "1": "um", "8": "oito", "3000001": "tres milhoes e um", "3.000.001": "tres milhoes e um", "18.000": "dezoito mil"}


def limpo(t):
    t = " ".join(NUM.get(w.strip(".,!?…:;"), w) for w in t.lower().replace("-", " ").split()); return re.sub(r"[^a-z]", "", unicodedata.normalize("NFD", t).encode("ascii", "ignore").decode())


def energia(x, passo=0.01):
    k = int(SR * passo); n = len(x) // k; return 10 * np.log10((x[:n * k].reshape(n, k) ** 2).mean(1) + 1e-12)


def alinha(falas, ws):
    """falas = textos na ordem; ws = palavras ouvidas (começo, fim, palavra). Devolve [(começo, fim, acerto)] de cada fala"""
    E, dono, H, th = "", [], "", []
    for i, f in enumerate(falas): q = limpo(f); E += q; dono += [i] * len(q)
    for a, b, w in ws:
        q = limpo(w)
        for j in range(len(q)): H += q[j]; th.append(a + (b - a) * (j + 0.5) / len(q))
    dono = np.array(dono); R = []; M = [(m.a + d, m.b + d) for m in difflib.SequenceMatcher(None, E, H, autojunk=False).get_matching_blocks() for d in range(m.size)]
    for i in range(len(falas)):
        q = [(e, h) for e, h in M if dono[e] == i]; ini = int(np.argmax(dono == i)); n = int((dono == i).sum())
        if not q: R.append((None, None, 0.0)); continue
        c = 0.065; h0, h1 = q[0][1], q[-1][1]; R.append((th[h0] - (q[0][0] - ini) * c, th[h1] + (ini + n - 1 - q[-1][0]) * c, 2 * len(q) / (n + h1 - h0 + 1)))
    return R


def cortes(x, R):
    """pontos de corte no silêncio entre uma fala e a outra"""
    e = np.convolve(energia(x), np.ones(3) / 3, "same"); alto = np.percentile(e, 95); C = [0.0]
    for (_, b, _), (a, _, _) in zip(R[:-1], R[1:]):
        if a is None or b is None: C.append(None); continue
        i, j = max(0, int((min(a, b) - 0.22) * 100)), min(len(e) - 1, int((max(a, b) + 0.22) * 100)); q = e[i:j] < alto - 30; m, k, best = 0, None, None
        for t in range(len(q) + 1):
            if t < len(q) and q[t]: k = t if k is None else k
            elif k is not None:
                if t - k > m: m, best = t - k, (k, t)
                k = None
        C.append((i + (best[0] * 0.45 + best[1] * 0.55)) / 100 if best else (i + int(np.argmin(e[i:j]))) / 100)
    return C + [len(x) / SR]


def apara(x):
    e = np.convolve(energia(x), np.ones(3) / 3, "same"); v = np.flatnonzero(e > np.percentile(e, 95) - 38)
    if not len(v): return x
    a, b = max(0, int((v[0] * 0.01 - 0.05) * SR)), min(len(x), int((v[-1] * 0.01 + 0.13) * SR)); x = x[a:b].copy(); n, m = int(0.008 * SR), int(0.06 * SR); x[:n] *= np.linspace(0, 1, n); x[-m:] *= np.cos(np.linspace(0, np.pi / 2, m)) ** 2; return x


def buracos(x, texto):
    """paradas dentro da fala: (quantas a mais do que a pontuação pede, a maior, parte do tempo em silêncio)"""
    e = np.convolve(energia(x), np.ones(3) / 3, "same"); q = e < np.percentile(e, 95) - 30; r, k = [], None
    for t in range(8, len(q) - 12):
        if q[t]: k = t if k is None else k
        elif k is not None:
            if t - k >= 9: r.append((t - k) / 100)
            k = None
    pede = len(re.findall(r"[,.:!?…]+(?=\s)", texto)); return max(0, len(r) - pede), max(r or [0]), float(q.mean())


if __name__ == "__main__":
    from ep9_blocos import BLOCOS, TX
    from faster_whisper import WhisperModel
    pasta, ent, sai, (i, n) = *sys.argv[1:4], map(int, sys.argv[4].split("/")); os.makedirs(sai, exist_ok=True); J = f"{sai}/info_{i}.json"; D = json.load(open(J)) if os.path.exists(J) else {}; B = {b[0]: b for b in BLOCOS}; feitos = {k.split("|")[0] for f in glob.glob(f"{sai}/info_*.json") for k in json.load(open(f))}
    m = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=int(os.environ.get("FIOS", 1))); P = [p for p in sorted(glob.glob(f"{ent}/*__*.wav")) if os.path.basename(p).split("__")[0] in B][i::n]
    for p in P:
        nm = os.path.basename(p)[:-4]; b, r = nm.split("__"); jt, *_, sd = r.split("_")
        if nm in feitos: continue
        x, snr = LF.limpa(LF.le(p), pasta); y = x[:len(x) // 3 * 3].reshape(-1, 3).mean(1).astype(np.float32); T = [TX[c] for c in B[b][2]]; ws = [(w.start, w.end, w.word) for s in m.transcribe(y, language="pt", word_timestamps=True, condition_on_previous_text=False, initial_prompt=" ".join(T))[0] for w in s.words]; R = alinha(T, ws); C = cortes(x, R)
        for k, c in enumerate(B[b][2]):
            if C[k] is None or C[k + 1] is None or R[k][0] is None or C[k + 1] - C[k] < 0.15: D[f"{nm}|{c}"] = dict(ok=0.0); continue
            z = apara(x[int(C[k] * SR):int(C[k + 1] * SR)]); LF.grava(f"{sai}/{c}__{b}_{jt}_{sd}.wav", z); q = buracos(z, TX[c]); D[f"{nm}|{c}"] = dict(ok=round(R[k][2], 2), dur=round(len(z) / SR, 2), buracos=q[0], maior=q[1], vazio=round(q[2], 2), clareza=round(float(np.median(snr)), 1), ouviu="".join(w for a, bb, w in ws if a >= C[k] - 0.1 and bb <= C[k + 1] + 0.1).strip())
        json.dump(D, open(J, "w"), ensure_ascii=False)
    print("pronto", i, len(P), flush=True)
