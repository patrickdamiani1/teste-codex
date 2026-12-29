"""Som e montagem da prévia do EP09 (python3 do sistema, a partir de episodio/).

  python3 tools/previa9.py bocas          build/ep9/voz/*.wav -> build/ep9/voz/bocas.json (o 3D lê para mexer a boca)
  python3 tools/previa9.py som            vozes + efeitos gravados de verdade + mar + música bem baixinha -> build/ep9/som.wav
  python3 tools/previa9.py junta [saida]  cola os pedaços de build/ep9/clipes sem recomprimir e põe o som -> out/<saida>.mp4
Todas as falas são a voz do dono do canal, sem mudar o tom.
"""
import json, math, os, subprocess, sys, wave
import numpy as np
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); sys.path[:0] = [os.path.join(ROOT, "src"), os.path.join(ROOT, "tools")]
import ep9_previa as R
B = os.path.join(ROOT, "build", "ep9"); SR = 48000; N = int(round(R.TOTAL * SR)); T = lambda p, d=0.0: R.INICIO[p] + d; D = {p["id"]: (p["q1"] - p["q0"]) / R.FPS for p in R.PLANOS}
AVES, MUSICA = -24.0, -19.0                                              # quanto fica abaixo da voz (LU): gaivotas e música bem baixinhas
ESTOURA, ABRE = T("prende", 3.20), T("olho", 0.14)                       # ele solta o ar; o olho abre (iguais aos de blender/previa9.py)


def le(f):
    with wave.open(f) as w:
        x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768; assert w.getframerate() == SR and w.getnchannels() == 1, f; return x


def filtra(x, g=None, a=None):
    n = (len(x) + SR // 2 + 4799) // 4800 * 4800; X = np.fft.rfft(x, n, axis=0); f = np.fft.rfftfreq(n, 1 / SR) + 1e-6; H = np.ones_like(f)
    if g:
        H = H / np.sqrt(1 + (g / f) ** 4)
    if a:
        H = H / np.sqrt(1 + (f / a) ** 4)
    return np.fft.irfft(X * (H if x.ndim == 1 else H[:, None]), n, axis=0)[:len(x)].astype(np.float32)


def media(x, d):
    """média móvel de d segundos, sem atraso"""
    k = int(d * SR) // 2; c = np.concatenate([[0.0], np.cumsum(np.asarray(x, float))]); i = np.arange(len(x)); a, b = np.maximum(0, i - k), np.minimum(len(x), i + k + 1); return ((c[b] - c[a]) / (b - a)).astype(np.float32)


def poe(y, t, x, g=1.0, pan=0.0):
    i = int(round(t * SR)); a = max(0, -i); i = max(0, i); x = x[a:a + max(0, len(y) - i)]
    if y.ndim == 1:
        y[i:i + len(x)] += x * g
    else:
        w = (pan + 1) * math.pi / 4; y[i:i + len(x), 0] += x * g * math.cos(w); y[i:i + len(x), 1] += x * g * math.sin(w)


seg = lambda d: np.arange(int(d * SR)) / SR
rampa = lambda *p: np.interp(np.arange(N) / SR, [a for a, _ in p], [b for _, b in p]).astype(np.float32)


def faixa(n, f0, f1, seed=0):
    X = np.fft.rfft(np.random.default_rng(seed).standard_normal(n)); f = np.fft.rfftfreq(n, 1 / SR); X *= np.exp(-0.5 * (np.log((f + 1) / math.sqrt(f0 * f1)) / math.log(f1 / f0) * 2.2) ** 2); x = np.fft.irfft(X, n); return (x / np.abs(x).max()).astype(np.float32)


def carretilha(d=0.62):
    """a linha disparando: estalinhos cada vez mais juntos"""
    y = np.zeros(int(d * SR) + 900, np.float32); g = np.random.default_rng(3); t = 0.0
    while t < d - 0.02:
        n = 700; u = np.arange(n) / SR; c = (np.sin(2 * np.pi * 1450 * u) + 0.6 * np.sin(2 * np.pi * 2380 * u + 1)) * np.exp(-u / 0.0022); poe(y, t, (c * (0.75 + 0.25 * g.random())).astype(np.float32), 0.5); t += 1 / (38 + 62 * min(1, t / 0.35))
    return y


def bracada(d=0.62, seed=1):
    """água passando pelo corpo: sopro grave que cresce e some"""
    t = seg(d); return (faixa(len(t), 160, 950, seed) * np.sin(np.pi * t / d) ** 2).astype(np.float32)


def grave(d=1.6, f=52):
    t = seg(d); return (np.sin(2 * np.pi * (f * t + 26 * 0.05 * (1 - np.exp(-t / 0.05)))) * np.exp(-t / (d * 0.33)) * np.minimum(1, t / 0.006)).astype(np.float32)


def coracao():
    n = int(0.62 * SR); x = np.zeros(n, np.float32)
    for a, g in ((0.0, 1.0), (0.23, 0.72)):
        i = int(a * SR); t = np.arange(n - i) / SR; x[i:] += (g * np.sin(2 * np.pi * (46 * t + 26 * 0.03 * (1 - np.exp(-t / 0.03)))) * np.exp(-t / 0.075) * np.minimum(1, t / 0.004)).astype(np.float32)
    return x


def sfx(nome):
    return {"carretilha": carretilha, "bracada": bracada, "bracada2": lambda: bracada(0.5, 2), "grave": grave, "coracao": coracao}[nome]() if nome in ("carretilha", "bracada", "bracada2", "grave", "coracao") else le(os.path.join(ROOT, "assets", "sfx", nome + ".wav"))


# (hora, som, volume, lado, corta agudos de, tom em semitons, dura até, começa em)
def tabela():
    o = []; e = lambda t, nome, g, pan=0.0, a=None, tom=0.0, ate=None, de=0.0: o.append((t, nome, g, pan, a, tom, ate, de))
    # píer: a boia mexe
    e(T("pier", 2.42), "gota_cai", 0.40, -0.5); e(T("pier", 2.77), "gota_cai", 0.50, -0.5, None, -2)
    # puxão, susto da gaivota, voo e mergulho
    e(T("puxa", 0.05), "bolha2", 0.60, -0.4, None, -3); e(T("puxa", 0.10), "carretilha", 0.30, -0.2); e(T("puxa", 0.36), "pano_voa", 0.34, 0.5, 5000, 4, 0.55); e(T("puxa", 0.30), "balanco_range", 0.30, 0.1, 2600, -2, 0.5)
    e(T("puxa", 0.72), "zunido1", 0.50, -0.1); e(T("puxa", 1.15), "mergulho", 1.05, 0.0); e(T("puxa", 1.16), "splash_limpo", 0.70, 0.0); e(T("puxa", 1.16), "grave", 0.55)
    # embaixo d'água: bolhas da queda, bolhinhas que escapam e o ar que estoura
    e(T("prende", 0.0), "bolhas_sopro", 0.85, 0.0, 2600, -3, 1.3, 0.2)
    for t, g, st in ((1.30, 0.34, 2), (1.42, 0.24, 5), (1.95, 0.36, 1), (2.08, 0.28, 4), (2.18, 0.22, 7), (2.50, 0.38, 0), (2.60, 0.30, 3), (2.72, 0.26, 6), (2.85, 0.42, -1), (2.93, 0.34, 2), (3.02, 0.30, 5)):
        e(T("prende", t), "bolha1" if st % 2 else "bolha2", g, 0.1, None, st)
    e(T("prende", 2.45), "borracha", 0.26, 0.0, 3000, 3, 0.75)
    for k in range(4):
        e(T("prende", 1.20 + 0.52 * k), "coracao", 0.45 + 0.12 * k)
    e(ESTOURA, "bolhas_sopro", 1.25, 0.0, None, 1, 1.5); e(ESTOURA, "bolhas_tubo", 0.80, 0.0, None, 0, 1.6); e(ESTOURA, "agua_bate", 0.55, 0.0, 4000, -4)
    e(T("ue", 0.52), "bolha1", 0.34, 0.1, None, 4); e(T("ue", 0.98), "bolha2", 0.26, 0.1, None, 7)
    # conseguiu: gira no meio dos peixes
    e(T("consegui", 0.05), "bracada", 0.55, 0.2); e(T("consegui", 0.62), "bracada", 0.80, -0.2, None, 2); e(T("consegui", 1.02), "bracada2", 0.60, 0.3); e(T("consegui", 0.45), "bolhas_tubo", 0.34, 0.0, 3600, 2, 1.5, 3.0)
    # nadando: uma braçada por vez e a espuma dos pés
    for k, t in enumerate((0.02, 0.62, 1.10, 1.58, 2.05)):
        e(T("nada", t), "bracada" if k % 2 else "bracada2", 0.55, (-0.35, 0.35)[k % 2], 900, k % 3)
    e(T("nada", -0.05), "bolhas_tubo", 0.30, 0.1, 2600, 1, 2.75, 0.5)
    # baiacu chega e estufa
    e(T("baiacu", 0.0), "bracada2", 0.65, -0.5, None, 4); e(T("baiacu", 1.22), "borracha", 0.60, -0.4, None, -4, 0.7, 0.35); e(T("baiacu", 1.24), "grave", 0.40, -0.3); e(T("baiacu", 1.26), "bolhas_sopro", 0.50, -0.3, 4500, 3, 0.8); e(T("baiacu", 1.27), "bracada2", 0.55, 0.4, None, -2)
    # todo mundo foge
    for k, (t, p) in enumerate(((0.18, 0.5), (0.24, -0.6), (0.31, 0.7), (0.38, -0.4), (0.46, 0.6), (0.55, -0.7))):
        e(T("foge", t), "bracada2", 0.46, p, 1500, 4 + k % 4)
    e(T("foge", 0.12), "bolhas_tubo", 0.30, 0.0, 2600, 2, 0.8, 1.0); e(T("foge", 0.50), "grave", 0.45, 0.0, None, -4)
    # no fundo
    e(T("fundo", 0.10), "bracada", 0.50, -0.3, 700, -4); e(T("fundo", 1.55), "bracada", 0.45, -0.1, 700, -5); e(T("fundo", 1.9), "bolha2", 0.24, 0.2, 2200, -2); e(T("fundo", 2.05), "bolha1", 0.20, 0.25, 2200, 1); e(T("fundo", 0.9), "bicho_fundo", 0.20, 0.5, 500, -5, 2.0)
    for t in (T("fundo", 2.35), T("alguem", 0.10), T("alguem", 0.78)):
        e(t, "coracao", 0.55)
    # o olho
    e(ABRE - 0.06, "palpebra", 0.80, 0.1, 1800, -2); e(ABRE, "grave", 0.72); e(ABRE + 0.06, "bicho_fundo", 0.62, 0.15, 900, -2, 2.1, 0.7); e(T("olho", 0.34), "bolhas_sopro", 0.40, -0.4, 4200, 4, 0.5); e(T("olho", 1.05), "coracao", 0.60); e(T("olho", 1.60), "coracao", 0.65); e(T("olho", 2.20), "palpebra", 0.70, 0.1, 1200, -4, 0.35)
    return o


def efeitos():
    y = np.zeros((N, 2), np.float32)
    for t, nome, g, pan, a, tom, ate, de in tabela():
        x = sfx(nome)[int(de * SR):]; x = np.interp(np.arange(0, len(x) - 1, 2 ** (tom / 12)), np.arange(len(x)), x).astype(np.float32) if tom else x.copy()
        if ate:
            x = x[:int(ate * SR)].copy(); k = min(len(x) // 2, int(0.22 * SR)); x[-k:] *= np.cos(np.linspace(0, math.pi / 2, k)) ** 2
        if de:
            k = int(0.012 * SR); x[:k] *= np.linspace(0, 1, k)
        poe(y, t, filtra(x, None, a) if a else x, g, pan)
    return y


def lugares():
    """o ar de cada lugar: ondas na praia; água fechada no recife; escuro e fundo no abismo"""
    y = np.zeros((N, 2), np.float32); m = le(ROOT + "/assets/sfx/mar_praia.wav"); f = le(ROOT + "/assets/sfx/bolhas_finas.wav"); a, b, c = T("prende") - 0.10, T("fundo"), T("foge", 0.6)
    praia = rampa((0, 0), (0.12, 1), (a - 0.05, 1), (a + 0.03, 0)); recife = rampa((a, 0), (a + 0.10, 1), (c, 1), (b, 0.35), (R.TOTAL - 0.35, 0.35), (R.TOTAL - 0.05, 0)); fundo = rampa((c, 0), (b, 1), (R.TOTAL - 0.35, 1), (R.TOTAL - 0.03, 0))
    for ch in range(2):
        w = np.zeros(N, np.float32); poe(w, -0.35 * ch, m, 0.42); y[:, ch] += w * praia; w = np.zeros(N, np.float32); poe(w, T("prende") - 0.3, f[int(0.4 * ch * SR):], 0.16); poe(w, T("prende") + 14.0, f[int((0.8 + 0.4 * ch) * SR):], 0.16); y[:, ch] += filtra(w, None, 1500) * recife
        agua = faixa(N, 70, 260, 41 + ch) * (0.8 + 0.2 * np.sin(2 * np.pi * 0.23 * np.arange(N) / SR + ch)); y[:, ch] += agua.astype(np.float32) * 0.085 * recife + faixa(N, 34, 120, 51 + ch) * 0.16 * fundo
    return y


def voz():
    import trilha3d as M
    X = {c: le(os.path.join(B, "voz", c + ".wav")) for c in R.FALAS}; L = {c: M.forca(np.concatenate([x, np.zeros(SR // 5, np.float32)])) for c, x in X.items()}; V = float(np.median(list(L.values()))); y = np.zeros(N, np.float32); eco = np.zeros((N, 2), np.float32)
    for c, x in X.items():
        g = 10 ** (float(np.clip(V + dict(consegui=0.8, eita=0.5, alguem=-1.0).get(c, 0.0) - L[c], -4, 4)) / 20); g = min(g, 0.95 / np.abs(x).max()); poe(y, R.FALA[c][0], x, g)
        if c == "alguem":                                        # lá no fundo a pergunta volta
            for k, (d, v, p) in enumerate(((0.30, 0.22, -0.6), (0.60, 0.13, 0.6), (0.92, 0.07, -0.4))):
                poe(eco, R.FALA[c][0] + d, filtra(x, 200, 1900 - 350 * k), g * v, p)
    print("volume das falas (LUFS):", {c: round(v, 1) for c, v in L.items()}); return y, eco


def grava(f, x):
    with wave.open(f, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())


def nivela(y, alvo=-14.0, teto=-1.9):
    """volume do YouTube (-14 LUFS) com um limitador que olha 6 ms à frente: segura só os picos, sem mexer na voz"""
    import trilha3d as M
    c, k, g = 10 ** (teto / 20), int(0.006 * SR), 10 ** ((alvo - M.forca(y)) / 20)
    for _ in range(3):
        x = y * g; p = np.abs(x).max(1); m = p.copy()
        for q in (1, 2, 4, 8, 16, 32, 64, 128):                          # o maior pico nos próximos e nos últimos 5 ms
            m = np.maximum(m, np.maximum(np.roll(m, -q), np.roll(m, q)))
        r = np.minimum(1, c / np.maximum(m, 1e-9)); r = np.minimum(media(r, 0.0105), media(r, 0.06) + 1e-9) if r.min() < 1 else r; z = x * r[:, None]; g *= 10 ** ((alvo - M.forca(z)) / 20)
    return np.clip(z, -c, c).astype(np.float32)


def som():
    import trilha3d as M, trilha9
    v, eco = voz(); V = M.forca(v); fala = media(np.clip(media(np.abs(v) > 0.02, 0.22) * 2.2, 0, 1), 0.10)[:, None]; niv = lambda x, abaixo: x * 10 ** ((V + abaixo - M.forca(x)) / 20)
    fx = efeitos() * 0.56 * (1 - 0.66 * fala); mus = niv(trilha9.previa9(R.INICIO, D, R.TOTAL, ESTOURA, ABRE)[:N], MUSICA) * 10 ** (-4 / 20 * fala); g = le(ROOT + "/assets/sfx/gaivotas.wav"); av = np.zeros((N, 2), np.float32); poe(av, 0.10, g, 1.0, -0.45); av *= rampa((0, 0), (0.2, 1), (T("puxa", 1.1), 1), (T("puxa", 1.35), 0))[:, None]; av = av * 10 ** ((V + AVES - M.forca(av[:int(4.4 * SR)])) / 20) * (1 - 0.35 * fala)
    amb = lugares() * 0.80 * (1 - 0.40 * fala); y = v[:, None] + eco + fx + mus + av + amb; y *= rampa((0, 0), (0.02, 1), (R.TOTAL - 0.10, 1), (R.TOTAL - 0.005, 0))[:, None]; pico = np.abs(y).max()
    for nome, x in (("bruto", y), ("sem_voz", y - v[:, None])):
        grava(f"{B}/som_{nome}.wav", x / max(1.0, pico * 1.02))
    z = nivela(y); grava(B + "/som.wav", z); print(f"voz {V:.1f} LUFS; efeitos {M.forca(fx) - V:+.1f}; ambiente {M.forca(amb) - V:+.1f}; música {M.forca(mus) - V:+.1f}; gaivotas {M.forca(av[:int(4.4 * SR)]) - V:+.1f}; final {M.forca(z):.1f} LUFS, pico {20 * math.log10(np.abs(z).max()):.1f} dB")


def junta(saida="previa_ep09_respirar_debaixo_dagua.mp4"):
    L = []
    for p in R.PLANOS:
        n = p["q1"] - p["q0"]; L += [os.path.join(B, "clipes", f"{p['id']}_{a:04d}.mp4") for a in range(0, n, 24)]
    falta = [os.path.basename(f) for f in L if not os.path.exists(f)]; assert not falta, falta; t = B + "/lista.txt"; open(t, "w").write("".join(f"file '{f}'\n" for f in L)); m = B + "/mudo.mp4"; o = os.path.join(ROOT, "out", saida)
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", t, "-c", "copy", "-video_track_timescale", "30000", m], check=True); n = int(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-count_packets", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", m], capture_output=True, text=True).stdout.strip().strip(",")); assert n == R.QUADROS, (n, R.QUADROS)
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", m, "-i", B + "/som.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-t", f"{R.TOTAL:.4f}", "-movflags", "+faststart", o], check=True); print(o, f"{os.path.getsize(o) / 1e6:.1f} MB, {n} quadros, {R.TOTAL:.2f} s")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "bocas":
        from fala8 import boca
        json.dump({c: boca(le(os.path.join(B, "voz", c + ".wav")), SR) for c in R.FALAS}, open(os.path.join(B, "voz", "bocas.json"), "w")); print("bocas prontas")
    elif a[0] == "som":
        som()
    else:
        junta(*a[1:])
