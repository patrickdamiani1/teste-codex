"""Corta os efeitos sonoros reais do EP08 (gravações em domínio público, CC0, do FSD50K/Freesound) para assets/sfx.

Uso: python3 tools/sons_reais.py            baixa o que faltar em build/sons8/bruto e grava os cortes
Cada som: número no Freesound, trecho, filtros, tom (semitons), quanto do som do quarto entra e o pico final.
"""
import os, math, subprocess, wave
import numpy as np
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); BRUTO = os.path.join(ROOT, "build", "sons8", "bruto"); SFX = os.path.join(ROOT, "assets", "sfx"); SR = 48000
URL = "https://huggingface.co/datasets/Fhrozen/FSD50k/resolve/main/clips/dev/%d.wav"
# nome: (id, início, fim, corta graves até, corta agudos de, tom, quarto, pico, entrada, saída)
SONS = {
    "aves_fora1": (431748, 0.0, 27.0, 1700, 11000, 0, 0.0, 0.50, 0.30, 1.0), "aves_fora2": (431746, 0.0, 10.8, 1700, 11000, 0, 0.0, 0.50, 0.30, 0.6),
    "melro1": (397061, 3.15, 6.15, 1100, 10000, 0, 0.0, 0.50, 0.15, 0.25), "melro2": (397061, 7.95, 9.75, 1100, 10000, 0, 0.0, 0.50, 0.12, 0.25),
    "macaneta": (216881, 0.36, 0.80, 120, 9000, 0, 0.25, 0.55, 0.01, 0.10), "porta_range": (216881, 0.86, 2.05, 220, 6500, -2, 0.25, 0.50, 0.03, 0.30),
    "lencol_real": (14186, 1.05, 2.05, 180, 9000, 0, 0.10, 0.45, 0.12, 0.30), "pano_real": (13849, 0.45, 1.05, 200, 9000, 0, 0.10, 0.40, 0.08, 0.20),
    "bocejo_real": (317845, 0.28, 1.40, 120, 9000, 3, 0.15, 0.50, 0.04, 0.20), "sono": (268869, 1.10, 2.05, 250, 5000, 2, 0.05, 0.40, 0.10, 0.30),
    "ar_susto": (232472, 3.45, 4.00, 150, 11000, 0, 0.18, 0.55, 0.02, 0.10), "folego1": (430627, 0.08, 0.42, 150, 7000, 2, 0.12, 0.45, 0.04, 0.10), "folego2": (430627, 0.66, 0.99, 150, 7000, 2, 0.12, 0.45, 0.04, 0.08),
    "funga1": (157163, 0.86, 1.32, 200, 10000, 2, 0.10, 0.50, 0.05, 0.12), "funga2": (157163, 3.80, 4.14, 200, 10000, 2, 0.10, 0.50, 0.03, 0.10),
    "vidro_dedo": (148949, 0.62, 1.86, 250, 4200, -5, 0.12, 0.45, 0.08, 0.20), "vidro_toque": (51038, None, 0.16, 200, 6000, -3, 0.15, 0.50, 0.002, 0.08),
    "tenis_chia": (218537, 4.00, 4.24, 500, 7000, -3, 0.25, 0.45, 0.01, 0.06)}
# episódio 8 completo
EP08 = {
    "rosna": (393573, 1.72, 3.35, 90, 4500, -5, 0.08, 0.55, 0.05, 0.25),
    "chuva_chao": (398738, 1.5, 12.7, 120, 6500, 0, 0.0, 0.40, 0.30, 0.6), "chuva_grama": (398739, 2.0, 16.0, 120, 6500, 0, 0.0, 0.40, 0.30, 0.6), "chuva_calha": (394792, 9.0, 24.0, 160, 5500, 0, 0.0, 0.40, 0.30, 0.6), "gotas_chuva": (395415, 4.0, 14.5, 200, 7000, 0, 0.0, 0.45, 0.30, 0.6),
    "trovao1": (434352, 4.8, 11.8, 28, 1500, 0, 0.0, 0.60, 0.10, 2.0), "trovao2": (434352, 16.9, 23.5, 28, 2000, 0, 0.0, 0.60, 0.03, 2.0), "grilos": (363112, 1.0, 16.6, 1500, 6000, -3, 0.0, 0.40, 0.30, 0.6), "folhas_vento": (390849, 0.3, 8.6, 200, 5000, 0, 0.0, 0.40, 0.30, 0.6),
    "escola_fundo": (341509, 0.5, 17.0, 160, 4500, 0, 0.10, 0.50, 0.30, 0.6), "louca_fundo": (316643, 0.2, 15.2, 250, 4500, -2, 0.20, 0.45, 0.30, 0.6), "fonte_agua": (156969, 1.0, 13.0, 250, 6000, 0, 0.0, 0.40, 0.30, 0.6),
    "toc_porta": (413270, 1.03, 1.90, 60, 7000, -1, 0.10, 0.60, 0.002, 0.15), "porta_bate": (413274, 0.52, 1.35, 45, 7500, -2, 0.18, 0.75, 0.002, 0.25), "gato_bufa": (146961, 0.28, 1.62, 300, 8000, 0, 0.08, 0.45, 0.02, 0.15), "miado": (97892, 8.82, 9.95, 250, 7000, 0, 0.12, 0.45, 0.03, 0.12),
    "latido": (170015, 0.98, 1.62, 120, 7000, 2, 0.10, 0.55, 0.01, 0.12), "latidos": (418155, 6.42, 7.44, 120, 7000, 3, 0.10, 0.55, 0.01, 0.12), "fareja": (118965, 0.2, 1.95, 250, 7000, 0, 0.05, 0.40, 0.05, 0.15), "ofega": (235915, 8.2, 11.2, 250, 7000, 1, 0.04, 0.40, 0.10, 0.30),
    "bandeja_bate": (164581, 0.09, 0.62, 120, 6000, -4, 0.25, 0.65, 0.002, 0.20), "bandeja_roda": (417724, 0.3, 4.6, 250, 4200, -3, 0.20, 0.50, 0.005, 1.6), "talheres": (51105, 0.95, 1.75, 250, 5500, -2, 0.20, 0.50, 0.01, 0.25), "splat1": (166971, 0.02, 0.48, 70, 5500, -3, 0.12, 0.65, 0.002, 0.15), "splat2": (166972, 0.0, 0.32, 70, 5500, -3, 0.12, 0.60, 0.002, 0.12), "agua_bate": (166966, 0.05, 0.60, 100, 6500, -1, 0.06, 0.55, 0.002, 0.20),
    "turma_ri1": (416703, 1.0, 6.65, 150, 8000, 0, 0.15, 0.60, 0.08, 0.7), "turma_ri2": (403058, 0.12, 4.25, 150, 8000, 1, 0.12, 0.60, 0.04, 0.6), "turma_ri3": (242232, 0.1, 3.72, 150, 7000, 2, 0.10, 0.55, 0.08, 0.6), "turma_susto": (333412, 0.0, 2.1, 150, 7000, 2, 0.12, 0.50, 0.05, 0.5), "uau": (397317, 0.55, 2.15, 150, 7500, 0, 0.12, 0.55, 0.04, 0.35), "oba": (403057, 0.15, 3.95, 120, 7500, 2, 0.12, 0.60, 0.05, 0.6), "torcida": (340962, 5.5, 16.5, 150, 6500, 0, 0.08, 0.55, 0.30, 0.8),
    "fogo_acende": (181577, 1.60, 2.05, 60, 6000, -4, 0.08, 0.60, 0.01, 0.20), "chama": (181577, 3.0, 8.6, 120, 6000, -2, 0.0, 0.45, 0.15, 0.6), "fogao_liga": (426225, 0.36, 0.80, 200, 6500, -2, 0.10, 0.50, 0.002, 0.12), "geladeira_abre": (427089, 1.10, 1.95, 60, 7000, 0, 0.10, 0.50, 0.02, 0.20), "geladeira_fecha": (427089, 4.36, 4.75, 50, 6000, -1, 0.12, 0.60, 0.002, 0.15),
    "foto_clique": (404845, 0.92, 1.26, 150, 6500, -1, 0.08, 0.60, 0.003, 0.10), "saco_abre": (365554, 0.2, 1.35, 300, 6500, -1, 0.06, 0.45, 0.03, 0.20), "pipoca_come": (428938, 5.0, 6.35, 250, 6500, -1, 0.05, 0.45, 0.03, 0.15), "pipoca_estala": (398764, 0.0, 1.25, 250, 6500, -2, 0.05, 0.45, 0.01, 0.15), "lapis": (392153, 5.65, 7.05, 250, 6000, -1, 0.06, 0.45, 0.03, 0.15),
    "papel_amassa": (398897, 0.2, 1.15, 250, 7000, -1, 0.06, 0.45, 0.02, 0.15), "papel_abre": (332112, 0.1, 1.6, 200, 7000, -1, 0.06, 0.50, 0.03, 0.25), "papel_puxa": (82383, 0.08, 0.60, 250, 7000, -2, 0.06, 0.45, 0.005, 0.12), "zunido1": (389458, 0.06, 0.62, 200, 5000, -5, 0.05, 0.50, 0.04, 0.20), "zunido2": (395342, 0.06, 0.46, 150, 5000, -5, 0.05, 0.50, 0.04, 0.18), "zunido3": (395357, 0.02, 0.60, 120, 4500, -4, 0.05, 0.50, 0.05, 0.22),
    "cadeira_arrasta": (188204, 16.6, 17.5, 90, 4500, 0, 0.12, 0.45, 0.06, 0.20), "baque1": (133282, 0.17, 0.55, 40, 4000, -1, 0.10, 0.70, 0.002, 0.15), "baque2": (346692, 0.47, 0.95, 40, 4500, -1, 0.10, 0.70, 0.002, 0.18), "baque3": (346693, 0.80, 1.20, 40, 4500, 0, 0.10, 0.65, 0.002, 0.15), "baque4": (346694, 0.35, 1.00, 40, 4500, 0, 0.10, 0.65, 0.002, 0.20), "tranco": (349268, 0.29, 1.05, 50, 5500, -2, 0.12, 0.65, 0.002, 0.20), "cai_caixa": (149899, 0.36, 1.25, 45, 6000, 0, 0.12, 0.65, 0.002, 0.25), "brinquedos": (398507, 0.10, 0.55, 200, 6500, -2, 0.12, 0.50, 0.02, 0.12), "moedas": (391951, 1.60, 2.40, 250, 5000, -3, 0.10, 0.40, 0.01, 0.15),
    "portao_range": (399453, 0.15, 2.30, 120, 3200, -1, 0.10, 0.45, 0.15, 0.5), "portao_bate": (399449, 0.36, 1.35, 60, 4500, -1, 0.15, 0.60, 0.005, 0.30), "balanco_range": (394673, 4.75, 6.25, 250, 2600, -4, 0.06, 0.35, 0.15, 0.4), "bate_mao": (412157, 0.385, 0.62, 150, 7000, -1, 0.15, 0.65, 0.002, 0.10), "palma": (388544, 0.0, 0.32, 150, 7000, -1, 0.10, 0.60, 0.002, 0.12), "pano_voa": (280205, 2.35, 3.05, 120, 5000, 0, 0.06, 0.50, 0.03, 0.15), "gota_cai": (410335, 0.60, 0.86, 200, 5000, 0, 0.18, 0.50, 0.003, 0.08), "estalo": (164469, 3.64, 3.76, 200, 6000, -5, 0.12, 0.55, 0.002, 0.05), "suspiro": (427722, 1.24, 1.85, 120, 7000, 0, 0.10, 0.45, 0.03, 0.15)}
BATIDAS = {"poca": (404472, 0.26, 90, 6000, -1, 0.05, 6), "tique": (426221, 0.16, 300, 5000, -3, 0.18, 2), "soco_mao": (413292, 0.20, 60, 6000, -2, 0.10, 3)}
# episódio 9: mar, mergulho, bolhas e o bicho do fundo
EP09 = {
    "mar_praia": (425074, 0.0, 6.5, 70, 9000, 0, 0.0, 0.50, 0.25, 0.6), "gaivotas": (166703, 0.9, 7.2, 700, 7000, 0, 0.0, 0.45, 0.30, 0.6), "mergulho": (195877, 12.08, 15.4, 45, 9500, -1, 0.0, 0.85, 0.01, 1.1), "splash_limpo": (212143, 0.0, 1.75, 60, 9000, -3, 0.0, 0.80, 0.003, 0.5),
    "bolhas_sopro": (423959, 0.0, 3.0, 90, 6000, 0, 0.0, 0.70, 0.01, 0.6), "bolhas_tubo": (332658, 0.0, 9.0, 120, 5000, 1, 0.0, 0.60, 0.15, 0.6), "bolha1": (317654, 0.22, 0.62, 150, 6000, 3, 0.0, 0.50, 0.02, 0.12), "bolha2": (317656, 0.08, 0.62, 150, 6000, 2, 0.0, 0.50, 0.02, 0.12), "bolhas_finas": (217206, 0.3, 15.5, 200, 3500, -2, 0.0, 0.45, 0.30, 0.6),
    "bicho_fundo": (20208, 3.9, 8.2, 28, 1500, -4, 0.0, 0.70, 0.25, 1.2), "palpebra": (164632, 0.12, 0.98, 35, 2200, -7, 0.10, 0.70, 0.02, 0.25), "borracha": (128331, 0.65, 2.1, 160, 3800, -3, 0.0, 0.45, 0.05, 0.30)}
SONS |= EP08 | EP09
PASSOS = {"chinelo": (388518, 0.24, 90, 6500, 0, 0.22, 4), "tenis": (389658, 0.20, 70, 7500, 0, 0.18, 7)}          # vários passos soltos de cada gravação


def le(i):
    os.makedirs(BRUTO, exist_ok=True); f = os.path.join(BRUTO, f"{i}.wav")
    if not os.path.exists(f):
        subprocess.run(["curl", "-sSfL", "--retry", "3", "-o", f, URL % i], check=True)
    return np.frombuffer(subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", f, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).astype(float)


def filtra(x, g, a):
    X = np.fft.rfft(x, len(x) + SR // 2); f = np.fft.rfftfreq(len(x) + SR // 2, 1 / SR) + 1e-6; return np.fft.irfft(X / np.sqrt(1 + (g / f) ** 8) / np.sqrt(1 + (f / a) ** 6))[:len(x)]


def tom(x, st):
    """muda o tom junto com a velocidade, como uma fita: não deixa som de robô"""
    return x if not st else np.interp(np.arange(0, len(x) - 1, 2 ** (st / 12)), np.arange(len(x)), x)


def quarto(x, m):
    """as paredes devolvem um pouquinho do som (0,3 s)"""
    if not m:
        return x
    n = int(0.42 * SR); r = np.random.default_rng(4).standard_normal(n) * np.exp(-np.arange(n) / SR * 6.9 / 0.32); r = filtra(r, 200, 3800); r[:int(0.004 * SR)] = 0; r /= np.sqrt((r ** 2).sum()); N = len(x) + n; return np.r_[x, np.zeros(n)] + m * np.fft.irfft(np.fft.rfft(x, N) * np.fft.rfft(r, N), N)


def grava(nome, x, pico, ent, sai):
    a, b = int(ent * SR), int(sai * SR); x = x.copy(); x[:a] *= np.sin(np.linspace(0, math.pi / 2, a)) ** 2; x[-b:] *= np.cos(np.linspace(0, math.pi / 2, b)) ** 2; x *= pico / np.abs(x).max()
    with wave.open(os.path.join(SFX, nome + ".wav"), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype(np.int16).tobytes())
    print(f"{nome:12s} {len(x) / SR:5.2f} s")


def batidas(x, folga=0.16):
    """começo de cada passo"""
    k = SR // 200; e = np.sqrt((x[:len(x) // k * k].reshape(-1, k) ** 2).mean(1)); o = []
    for i in np.argsort(-e):
        if e[i] < e.max() * 0.22:
            break
        if all(abs(i - j) * k / SR > folga for j in o):
            o.append(i)
    r = []
    for i in sorted(o):
        while i > 0 and e[i - 1] > e[i] * 0.35 and e[i] > e.max() * 0.04:
            i -= 1
        r.append(i * k)
    return r


if __name__ == "__main__":
    import sys
    so = set(sys.argv[1:])                  # nomes para cortar só alguns
    for nome, (i, a, b, g, ag, st, q, pico, ent, sai) in SONS.items():
        if so and nome not in so:
            continue
        x = filtra(le(i), g, ag)
        if a is None:                       # um toque só: o mais forte da gravação
            a = max(0, max(batidas(x), key=lambda j: np.abs(x[j:j + 4000]).max()) - 60) / SR; b = a + b
        y = tom(x[int(a * SR):int(b * SR)], st)
        if nome in EP08 and q:              # o corte acaba macio antes do eco do quarto
            k = min(int(0.12 * SR), len(y) // 4); y = y.copy(); y[-k:] *= np.cos(np.linspace(0, math.pi / 2, k)) ** 2
        grava(nome, quarto(y, q), pico, ent, sai + (0.25 if q else 0))
    for nome, (i, d, g, ag, st, q, n) in (PASSOS | BATIDAS).items():
        if so and nome not in so:
            continue
        x = filtra(le(i), g, ag); bs = [b for b in batidas(x) if b + d * SR < len(x)]; bs = sorted(sorted(bs, key=lambda j: -np.abs(x[j:j + 6000]).max())[:n]); print(nome, "passos em", [round(b / SR, 2) for b in bs])
        for k, b in enumerate(bs):
            grava(f"{nome}{k + 1}", quarto(tom(x[max(0, b - 200):b + int(d * SR)], st), q), 0.55, 0.003, 0.22)
