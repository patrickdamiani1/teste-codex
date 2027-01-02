"""EP10: dos parágrafos gravados com a voz do dono do canal (tools/voz_minha.py) até as falas prontas, uma por arquivo.

  python tools/voz10.py corta  FALAS REDE TB TC i/n        escuta cada parágrafo, limpa o fundo e corta fala por fala (com o tempo de cada palavra)
  python tools/voz10.py escolhe FALAS TC SAIDA             fica com a melhor gravação de cada fala
  python tools/voz10.py reapara FALAS TC                   tira chiado, resto de outra fala e som inventado das beiradas
  python tools/voz10.py entrega FALAS SAIDA PASTA [NOME]   faz os .flac e os zips (NOME_1.zip, NOME_2.zip...)
  FALAS = pasta com ep10_falas.py e ep10_blocos.py (só entram as falas que estão nos blocos do pedido); REDE = pasta do DeepFilterNet; TB = parágrafos; TC = falas cortadas

Não muda o tom, a velocidade, o timbre nem o volume: é a voz do jeito que saiu, com o fundo limpo.
"""
import glob, json, os, sys
import numpy as np
sys.path[:0] = ["src", "tools"]
import limpa_fundo as LF
import corta_bloco as CB
SR, ANTES, DEPOIS = 48000, 0.05, 0.10


def bordas(x, piso=38):
    """onde a voz começa e termina de verdade (s)"""
    e = np.convolve(CB.energia(x), np.ones(3) / 3, "same"); v = np.flatnonzero(e > np.percentile(e, 95) - piso)
    return (v[0] * 0.01, (v[-1] + 1) * 0.01) if len(v) else (0.0, len(x) / SR)


def recorta(x, i, j, a, b):
    """tira x[a..b] com 0,05 s antes e 0,10 s depois, sem passar dos cortes i e j (que ficam no silêncio entre as falas)"""
    p, q = a - ANTES, b + DEPOIS; i0, i1 = max(i, p), min(j, q); y = x[int(i0 * SR):int(i1 * SR)].copy(); n, m = int(0.012 * SR), int(0.05 * SR); y[:n] *= np.sin(np.linspace(0, np.pi / 2, n)) ** 2; y[-m:] *= np.cos(np.linspace(0, np.pi / 2, m)) ** 2
    return np.concatenate([np.zeros(int(round((i0 - p) * SR))), y, np.zeros(int(round((q - i1) * SR)))]), p


def corta(falas, rede, ent, sai, parte):
    sys.path.insert(0, falas); from ep10_blocos import BLOCOS, TEXTO as TX; from faster_whisper import WhisperModel
    i, n = map(int, parte.split("/")); os.makedirs(sai, exist_ok=True); J = f"{sai}/info_{i}.json"; D = json.load(open(J)) if os.path.exists(J) else {}; B = {b[0]: b[2] for b in BLOCOS}; lim = float(os.environ.get("LIMITE", 0)) or None
    m = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=int(os.environ.get("FIOS", 1)))
    for p in sorted(glob.glob(f"{ent}/*__*.wav"))[i::n] if n > 1 else sorted(glob.glob(f"{ent}/*__*.wav")):
        nm = os.path.basename(p)[:-4]; b = nm.split("__")[0]
        if b not in B or any(k.startswith(nm + "|") for k in D): continue
        z = LF.le(p); x, snr = LF.limpa(z, rede, lim); y = x[:len(x) // 3 * 3].reshape(-1, 3).mean(1).astype(np.float32); T = [TX[c] for c in B[b]]
        for dica in (" ".join(T), None, "Conversa em português do Brasil."):  # com a dica do texto quem escuta às vezes se perde: aí escuta de novo sem ela
            ws = [(w.start, w.end, w.word, w.probability) for s in m.transcribe(y, language="pt", word_timestamps=True, condition_on_previous_text=False, initial_prompt=dica)[0] for w in s.words]; R = CB.alinha(T, [w[:3] for w in ws])
            if min(r[2] for r in R) > 0.6: break
        C = CB.cortes(x, R)
        for k, c in enumerate(B[b]):
            if C[k] is None or C[k + 1] is None or R[k][0] is None or C[k + 1] - C[k] < 0.15: D[f"{nm}|{c}"] = dict(ok=0.0); continue
            q = x[int(C[k] * SR):int(C[k + 1] * SR)]; a, f = bordas(q); o, t0 = recorta(x, C[k], C[k + 1], C[k] + a, C[k] + f); LF.grava(f"{sai}/{c}@{nm}.wav", o); u = CB.buracos(o, TX[c])
            D[f"{nm}|{c}"] = dict(ok=round(R[k][2], 2), dur=round(len(o) / SR, 2), buracos=u[0], maior=u[1], vazio=round(u[2], 2), clareza=round(float(np.median(snr)), 1), t0=round(t0, 3), ws=[[round(aa - t0, 2), round(bb - t0, 2), w.strip(), round(pr, 2)] for aa, bb, w, pr in ws if aa >= C[k] - 0.12 and bb <= C[k + 1] + 0.12])
        json.dump(D, open(J, "w"), ensure_ascii=False)
    print("pronto", parte, len(D), flush=True)


def tem_voz(x):
    """tem som de voz (que se repete) neste pedaço?  Serve para separar voz de chiado e de estalo"""
    y = x[:len(x) // 4 * 4].reshape(-1, 4).mean(1); n = 480; m = 0
    for i in range(0, max(1, len(y) - n), 120):
        q = y[i:i + n]; q = q - q.mean()
        if len(q) < n or (q ** 2).sum() < 1e-6: continue
        a = np.correlate(q, q, "full")[len(q) - 1:]; a = a / a[0] * n / np.maximum(1, n - np.arange(n)); m += a[24:170].max() > 0.6
    return m


def pedacos(x):
    """pedaços com som, separados por mais de 0,06 s de silêncio (s)"""
    e = np.convolve(CB.energia(x), np.ones(3) / 3, "same"); v = np.flatnonzero(e > np.percentile(e, 95) - 46); P = []
    for t in v:
        if P and t - P[-1][1] <= 6: P[-1][1] = t
        else: P.append([t, t])
    return [(a * 0.01, (b + 1) * 0.01) for a, b in P]


def sem_sobra(x, ws, texto):
    """começo e fim da fala de verdade: tira chiado, estalo, resto de outra fala ou som inventado antes da primeira e depois da última palavra do texto"""
    import difflib; P = pedacos(x); A = CB.limpo(texto); H, dono = "", []
    for i, w in enumerate(ws): q = CB.limpo(w[2]); H += q; dono += [i] * len(q)
    n = np.zeros(len(ws)); [n.__setitem__(dono[m.b + d], n[dono[m.b + d]] + 1) for m in difflib.SequenceMatcher(None, A, H, autojunk=False).get_matching_blocks() for d in range(m.size)]
    certa = [w for i, w in enumerate(ws) if n[i] >= 0.5 * max(1, dono.count(i)) and dono.count(i)]
    if not P or not certa: return (P[0][0], P[-1][1]) if P else (0.0, len(x) / SR)
    ult = min(certa[-1][1], certa[-1][0] + 0.085 * len(CB.limpo(certa[-1][2])) + 0.35)          # onde a última palavra pode terminar (quem escuta às vezes estica a palavra até o barulho)
    pri = max(certa[0][0], certa[0][1] - 0.085 * len(CB.limpo(certa[0][2])) - 0.35)
    pico = lambda s: 10 * np.log10(max((x[int(s[0] * SR):int(s[1] * SR)] ** 2).mean(), 1e-12)); alto = max(map(pico, P))
    k = max([i for i in range(1, len(P)) if P[i][0] - P[i - 1][1] >= 0.09 and P[i - 1][1] <= pri + 0.06] or [0]); P = P[k:]                  # começo: o que vem antes da primeira palavra
    while len(P) > 1:
        (a, b), (c, _) = P[0], P[1]
        vz = tem_voz(x[int(a * SR):int(b * SR)])
        if c - b >= 0.07 and ((b - a < 0.40 and vz < 3) or (b - a < 0.22 and pico(P[0]) < alto - 22)): P.pop(0)
        else: break
    k = min([i for i in range(1, len(P)) if P[i][0] - P[i - 1][1] >= 0.16 and P[i][0] >= ult - 0.04] or [len(P)]); P = P[:k]                 # fim: o que vem depois da última
    while len(P) > 1:
        (_, b), (c, d) = P[-2], P[-1]
        if c - b >= 0.16 and d - c < 0.20 and tem_voz(x[int(c * SR):int(d * SR)]) < 3 and pico(P[-1]) < alto - 18: P.pop()
        else: break
    a, b = P[0][0], P[-1][1]; e = np.convolve(CB.energia(x), np.ones(3) / 3, "same"); v = np.flatnonzero(e > np.percentile(e, 95) - 36) * 0.01; v = v[(v >= a - 0.005) & (v <= b)]
    if len(v): a, b = max(a, v[0] - 0.05), min(b, v[-1] + 0.21)            # som bem fraquinho antes e depois: só um pouco
    if A[0] in "aeioumnlvbdgjz":                                          # fala que começa com som de voz: chiado grudado antes dela é sobra
        q = x[int(a * SR):int(min(b, a + 0.30) * SR)]; n = 480; F = np.abs(np.fft.rfft(q[:len(q) // n * n].reshape(-1, n) * np.hanning(n), axis=1)) ** 2; f = np.fft.rfftfreq(n, 1 / SR); g, h = 10 * np.log10(F[:, (f > 80) & (f < 1200)].sum(1) + 1e-9), 10 * np.log10(F[:, f > 3000].sum(1) + 1e-9); v = np.flatnonzero((g > g.max() - 22) & (g > h))
        if len(v) and 2 <= v[0] <= 16 and h[:v[0]].max() > g.max() - 34 and np.all(h[:min(4, v[0])] > g[:min(4, v[0])] + 3): a += v[0] * 0.01 - 0.008
    return a, b


def reapara(falas, tc):
    """passa sem_sobra nas falas já cortadas (uma vez só em cada uma)"""
    sys.path.insert(0, falas); from ep10_blocos import TEXTO as TX; m = 0
    for J in sorted(glob.glob(f"{tc}/info_*.json")):
        D = json.load(open(J))
        for k, v in D.items():
            if v.get("limpa") or not v.get("ws"): continue
            nm, c = k.split("|"); p = f"{tc}/{c}@{nm}.wav"; x = LF.le(p); a, b = sem_sobra(x, v["ws"], TX[c]); v["limpa"] = 1
            if a > ANTES + 0.04 or b < len(x) / SR - DEPOIS - 0.04:
                o, t0 = recorta(x, 0.0, len(x) / SR, a, b); LF.grava(p, o); u = CB.buracos(o, TX[c]); v.update(dur=round(len(o) / SR, 2), buracos=u[0], maior=u[1], vazio=round(u[2], 2), ws=[[round(q[0] - t0, 2), round(q[1] - t0, 2), *q[2:]] for q in v["ws"] if q[1] - t0 > 0.04 and q[0] - t0 < len(o) / SR - 0.1], tirou=[round(float(a - ANTES), 2), round(float(len(x) / SR - DEPOIS - b), 2)]); m += 1; q = f"{os.path.dirname(tc.rstrip('/'))}/n/{c}@{nm}.ok"; os.path.exists(q) and os.remove(q)
        json.dump(D, open(J, "w"), ensure_ascii=False)
    print(m, "falas aparadas")


def robo(tc, c, nm, v):
    """nota de voz de gente em cada palavra (tools/robo.py): [(palavra, nota)], a mediana e a pior parte da fala"""
    p = f"{os.path.dirname(tc.rstrip('/'))}/n/{c}@{nm}.ok"; J = json.load(open(p)).get("tudo", []) if os.path.exists(p) else []
    if not J: return [], None, None
    t, s = np.array([q[0] for q in J]) + 0.2, np.array([q[1] for q in J]); O = []
    for a, b, w, _ in v["ws"]:
        m = (t >= a - 0.12) & (t <= b + 0.12)
        if m.any(): O.append((w, float(s[m].mean())))
    return O, float(np.median(s)), float(np.percentile(s, 15))


def corte_seco(x):
    """1 = começo ou fim no meio do som"""
    e = CB.energia(x); r = np.percentile(e, 95); return float(e[5:8].max() > r - 6) * 0.5 + float(e[-12:-9].max() > r - 14)


def nota(tc, c, nm, v, x, texto):
    W, med, pior = robo(tc, c, nm, v); n = sum(ch.isalpha() for ch in texto); r = n / max(0.25, v["dur"] - 0.15 - max(0, v["maior"] - 0.3)); mn = min([q[1] for q in W] or [0.0]); pb = min([q[3] for q in v["ws"]] or [0.0]); med = med if med is not None else 0.5; pior = pior if pior is not None else 0.0
    return dict(nota=7 * min(1, v["ok"]) + 0.55 * min(med, 3) + 0.45 * min(pior, 2) + 0.50 * min(mn, 1.0) - 0.30 * v["buracos"] - 0.7 * max(0, v["maior"] - 0.6) - 0.6 * corte_seco(x) - 0.12 * max(0, abs(r - 13.5) - 2.5) + 0.5 * pb, med=round(med, 2), pior=round(pior, 2), fraca=min(W, key=lambda q: q[1]) if W else ("?", 0.0), ritmo=round(r, 1), prob=pb, corte=corte_seco(x), palavras=W)


def escolhe(falas, tc, sai):
    """melhor gravação de cada fala; as pausas compridas demais ficam do tamanho das pausas da voz aprovada"""
    sys.path.insert(0, falas); from ep10_blocos import BLOCOS, TEXTO as TX; from escolhe_bloco import pausas; NOVAS = list(dict.fromkeys(c for b in BLOCOS for c in b[2])); D = {}; E = {}; os.makedirs(sai, exist_ok=True)
    for f in sorted(glob.glob(f"{tc}/info_*.json")): D.update(json.load(open(f)))
    F = json.load(open(f"{os.path.dirname(tc.rstrip('/'))}/forca.json")) if os.path.exists(f"{os.path.dirname(tc.rstrip('/'))}/forca.json") else {}
    for k, v in D.items():
        nm, c = k.split("|"); p = f"{tc}/{c}@{nm}.wav"
        if v.get("ok", 0) > 0.6 and os.path.exists(p): E.setdefault(c, []).append(dict(nota(tc, c, nm, v, LF.le(p), TX[c]), arq=p, nm=nm, ok=v["ok"], dur=v["dur"], buracos=v["buracos"], maior=v["maior"], ouviu=" ".join(q[2] for q in v["ws"])))
    for c in E: E[c].sort(key=lambda q: (q["nm"] == F.get(c), q["nota"]), reverse=True)
    json.dump(E, open(f"{sai}/escolha.json", "w"), ensure_ascii=False, indent=1); falta = [c for c in NOVAS if c not in E]
    for c in NOVAS:
        if c in E: LF.grava(f"{sai}/{c}.wav", pausas(LF.le(E[c][0]["arq"]), TX[c]))
    print(len(E), "falas escolhidas; sem gravação:", falta)


def entrega(falas, ent, sai, prefixo="vozes_ep10", teto=4.8, depois=""):
    """uma fala por arquivo (<código>.flac, 48 kHz, mono, 16 bits, volume do jeito que saiu), em zips de até 5 MB; as de `depois` (a,b,c) vão para o fim da fila, no último zip"""
    import subprocess, zipfile; sys.path.insert(0, falas); from ep10_blocos import BLOCOS; NOVAS = list(dict.fromkeys(c for b in BLOCOS for c in b[2])); NOVAS.sort(key=lambda c: c in depois.split(",")); os.makedirs(sai, exist_ok=True); Z = []; soma = 0
    for c in NOVAS:
        q = f"{sai}/{c}.flac"; subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", f"{ent}/{c}.wav", "-map_metadata", "-1", "-ac", "1", "-ar", str(SR), "-sample_fmt", "s16", "-c:a", "flac", "-compression_level", "12", q], check=True); n = os.path.getsize(q) + 200
        if not Z or soma + n > float(teto) * 1e6: Z.append([]); soma = 0
        Z[-1].append(q); soma += n
    for i, L in enumerate(Z, 1):
        with zipfile.ZipFile(f"{sai}/{prefixo}_{i}.zip", "w", zipfile.ZIP_STORED) as z: [z.write(q, os.path.basename(q)) for q in L]
        print(f"{prefixo}_{i}.zip", len(L), "falas", round(os.path.getsize(f"{sai}/{prefixo}_{i}.zip") / 1e6, 2), "MB")


if __name__ == "__main__":
    dict(corta=corta, reapara=reapara, escolhe=escolhe, entrega=entrega)[sys.argv[1]](*sys.argv[2:])
