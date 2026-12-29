"""Monta out/previa_ep08.mp4: o novo estilo, todo em 3D, com o personagem sem nome visto de fora.

Uso (ambiente bpy, que tem o OpenCV): VOZ_DIR=build/voz_ep08_previa python tools/previa_ep08.py bocas|som|junta [pasta] [arquivo]|troca [arquivo]
  bocas -> build/pov/bocas.json: quanto a boca abre a cada centésimo (o 3D lê esse arquivo)
  som   -> build/e8.wav: vozes, efeitos sonoros e música bem baixinha (src/trilha3d.py)
  junta -> pega os quadros de build/pov/<pasta>/<cena>/ (padrão: final), dá o acabamento e monta o vídeo
  troca -> põe o build/e8.wav novo no vídeo que já está pronto (a imagem não muda em nada; leva segundos)
"""
import sys, os, json, math, subprocess
import numpy as np
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "src"))
from ep8_tempos import FPS, DUR, CENAS, INICIO, TOTAL, FALAS
B = os.path.join(ROOT, "build"); POV = os.environ.get("POV_DIR") or os.path.join(B, "pov"); SR = 48000


def bocas():
    from voices import Line
    o = {}
    for c, t0, quem, txt in FALAS:
        if quem == "narr":
            continue
        ab, vo = Line(quem, txt).envelope(); v = o.setdefault(c, [[0.0, 0.5] for _ in range(int(DUR[c] * 100) + 2)]); larg = np.array([{"o": 0.0, "a": 0.5, "e": 1.0}[x] for x in vo]); larg = np.convolve(np.pad(larg, 4, "edge"), np.ones(9) / 9, "valid")
        for i, (a, w) in enumerate(zip(ab, larg)):
            k = int(t0 * 100) + i
            if k < len(v):
                v[k] = [round(float(a), 3), round(float(w), 3)]
    json.dump(o, open(os.path.join(POV, "bocas.json"), "w")); print("bocas:", {c: round(max(x[0] for x in v), 2) for c, v in o.items()})


# ---------------------------------------------------------------- sons
def faixa(n, f0, f1, seed=0):
    X = np.fft.rfft(np.random.default_rng(seed).standard_normal(n)); f = np.fft.rfftfreq(n, 1 / SR); X *= np.exp(-0.5 * (np.log((f + 1) / math.sqrt(f0 * f1)) / math.log(f1 / f0) * 2.2) ** 2); x = np.fft.irfft(X, n); return x / np.abs(x).max()


def dedo_no_vidro():
    """o dedo deslizando no vidro embaçado, no ritmo do traço"""
    d = 1.15; n = int(d * SR); t = np.arange(n) / SR; e = np.sin(np.pi * np.clip(t / d, 0, 1)) ** 0.6 * (0.55 + 0.45 * np.sin(2 * np.pi * 3.1 * t + 0.6) ** 2); f = 520 + 160 * np.sin(2 * np.pi * 0.9 * t); chia = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.10
    return ((faixa(n, 700, 2400, 3) * 0.55 + chia) * e).astype(np.float32)


def coracao():
    n = int(0.62 * SR); x = np.zeros(n)
    for a, g in ((0.0, 1.0), (0.23, 0.72)):
        i = int(a * SR); t = np.arange(n - i) / SR; x[i:] += g * np.sin(2 * np.pi * (46 * t + 26 * 0.03 * (1 - np.exp(-t / 0.03)))) * np.exp(-t / 0.075) * np.minimum(1, t / 0.004)
    return (x * 0.9).astype(np.float32)


def sopro():
    """ele some da foto"""
    n = int(1.5 * SR); t = np.arange(n) / SR; return (faixa(n, 900, 5200, 5) * np.sin(np.pi * np.clip(t / 1.5, 0, 1)) ** 2 * 0.5).astype(np.float32)


# efeitos sonoros: quase tudo é gravação real (assets/sfx, cortada por tools/sons_reais.py)
SONS = [("dorme", 0.00, "sono", 0.30), ("senta", -0.06, "lencol_real", 0.50), ("senta", 0.42, "bocejo_real", 0.12), ("senta", 0.55, "pano_real", 0.34),
        ("foto", 0.02, "pano_real", 0.22), ("foto", 0.98, "sopro", 0.36), ("reage", 0.62, "longe", 0.50), ("reage", 0.92, "longe2", 0.56),
        ("entra", -0.16, "macaneta", 0.62), ("entra", 0.08, "porta_range", 0.52), ("entra", 0.42, "chinelo1", 0.50), ("entra", 0.83, "chinelo2", 0.46), ("entra", 1.24, "chinelo3", 0.42),
        ("quem", 1.75, "coracao", 0.70), ("susto", 0.0, "boom", 0.30), ("susto", 0.03, "ar_susto", 0.62), ("susto", 0.45, "coracao", 0.85), ("susto", 0.66, "lencol_real", 0.60)] + \
       [("corre", 0.05 + k * 0.2212, f"tenis{k % 7 + 1}", 1.05) for k in range(6)] + [("corre", 0.10, "pano_real", 0.26), ("corre", 0.72, "pano_real", 0.24)] + \
       [("espelho", 0.05, "tenis3", 0.90), ("espelho", 0.24, "tenis5", 0.66), ("espelho", 0.25, "tenis_chia", 0.13), ("espelho", 0.58, "folego1", 0.26), ("espelho", 1.02, "pano_real", 0.22), ("espelho", 1.22, "folego2", 0.24),
        ("rosto", 0.35, "coracao", 0.42), ("rosto", 1.20, "coracao", 0.36), ("rosto", 1.72, "funga1", 0.42), ("rosto", 2.05, "coracao", 0.30),
        ("dedo", -0.10, "pano_real", 0.20), ("dedo", 0.42, "vidro_dedo", 0.30), ("dedo", 0.45, "dedo_no_vidro", 0.22), ("dedo", 1.72, "vidro_toque", 0.30), ("dedo", 2.42, "funga2", 0.34)]


def longe(nome="chinelo1"):
    """passo no corredor, abafado pela porta fechada"""
    import audio
    return audio.lp_fast(audio.get_sfx(nome), 520) * 1.6


PASSAROS, MUSICA = -23.0, -19.0          # quanto cada um fica abaixo da voz (LU): bem baixinho, só para sentir


def passarinhos():
    """a manhã lá fora, longe, pela janela da esquerda; tudo se cala quando ele some da foto e quando a mãe não o reconhece"""
    import audio
    n = int(TOTAL * SR); t = np.arange(n) / SR; o = np.zeros((n, 2)); T = lambda c, d=0.0: INICIO[c] + d
    def poe(nome, t0, g, lado, de=0.0):
        x = audio.get_sfx(nome)[int(de * SR):]; i = int(t0 * SR); x = x[:n - i]; o[i:i + len(x), 0] += x * g * math.cos((lado + 1) * math.pi / 4); o[i:i + len(x), 1] += x * g * math.sin((lado + 1) * math.pi / 4)
    poe("aves_fora1", 0.0, 0.50, -0.45); poe("aves_fora2", 0.0, 0.34, 0.35); poe("aves_fora2", 10.2, 0.30, 0.35)
    for nome, t0, g in (("melro1", T("dorme"), 0.42), ("melro2", T("senta", 1.0), 0.40), ("melro1", T("entra", 0.55), 0.34), ("melro2", T("entra", 2.35), 0.40), ("melro1", T("rosto", 0.55), 0.24), ("melro2", T("dedo", 1.75), 0.34)):
        poe(nome, t0, g, -0.25)
    g = np.interp(t, [0, 0.20, T("foto", 0.95), T("foto", 1.20), T("reage", 0.75), T("entra", 0.45), T("quem", 1.70), T("quem", 1.95), T("espelho", 0.9), T("rosto", 0.6), TOTAL - 0.7, TOTAL], [0.2, 1, 1, 0, 0, 0.95, 0.95, 0, 0, 0.6, 0.75, 0]); o = o * g[:, None]
    return np.stack([audio.lp_fast(o[:, c], 4800) for c in range(2)], 1)


def ar_do_quarto():
    """um ar bem fraquinho: nunca fica um silêncio de arquivo"""
    n = int(TOTAL * SR); return np.stack([faixa(n, 140, 900, 21), faixa(n, 140, 900, 22)], 1) * 0.010 * np.interp(np.arange(n) / SR, [0, 0.3, TOTAL - 0.5, TOTAL], [0, 1, 1, 0])[:, None]


class Trecho:
    def __init__(s, a, b):
        from voices import Line
        s.duration = b - a; s.lines, s.risos, s.sfx_events, s.music_events = [], [], [], []
        for c, t0, quem, txt in FALAS:
            t = INICIO[c] + t0
            if a <= t < b:
                s.lines.append(dict(line=Line(quem, txt), t0=t - a))
        s.sfx_events = [(INICIO[c] + t - a, n, g) for c, t, n, g in SONS if a <= INICIO[c] + t < b]


def som():
    import audio, wave, trilha3d
    for f in (dedo_no_vidro, coracao, sopro, longe):
        audio.SFX[f.__name__] = f
    audio.SFX["longe2"] = lambda: longe("chinelo4"); S = Trecho(0, TOTAL); fim = 0.0
    for l in S.lines:
        a = l["t0"]; b = a + l["line"].dur; print(f"  {a:5.2f} -> {b:5.2f}  {l['line'].who}: {l['line'].text}" + ("   <-- EM CIMA DA ANTERIOR" if a < fim else "")); fim = b
    audio.mix([dict(seq=S, offset=0.0, music_ch=None)], TOTAL, out_full=B + "/e8_raw.wav", out_me=B + "/e8_me.wav", out_voice=B + "/e8_voz.wav")
    L = lambda f: np.frombuffer(wave.open(B + f).readframes(int(TOTAL * SR)), np.int16).reshape(-1, 2).astype(np.float32) / 32768
    voz = L("/e8_voz.wav"); V = trilha3d.forca(voz); fala = np.clip(np.convolve(np.abs(voz[:, 0]) > 0.02, np.ones(SR // 4) / (SR // 4), "same") * 1.5, 0, 1)[:, None]
    nivela = lambda x, abaixo: x[:len(voz)] * 10 ** ((V + abaixo - trilha3d.forca(x)) / 20)
    fundo = nivela(passarinhos(), PASSAROS) * (1 - 0.35 * fala) + nivela(trilha3d.previa(INICIO, TOTAL), MUSICA) * 10 ** (-4 / 20 * fala) + ar_do_quarto()[:len(voz)]          # os dois abrem espaço para a voz
    for f in ("/e8_raw.wav", "/e8_me.wav"):
        x = np.clip(L(f) + fundo, -1, 1); w = wave.open(B + f, "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype(np.int16).tobytes()); w.close()
    audio.loudnorm(B + "/e8_raw.wav", B + "/e8.wav"); print("som pronto")


# ---------------------------------------------------------------- acabamento
def acabamento(im, k, n, vin):
    """luz que vaza de leve dos brilhos, cantos só um tiquinho mais escuros e a saída para o preto; nada de embaçar"""
    import cv2
    x = im.astype(np.float32) / 255; p = cv2.resize(x, None, fx=0.25, fy=0.25, interpolation=cv2.INTER_AREA); y = p @ np.array([0.114, 0.587, 0.299], np.float32); br = p * np.clip((y - 0.72) / 0.28, 0, 1)[..., None] ** 1.5; br = cv2.GaussianBlur(br, (0, 0), 14); br = cv2.resize(br, (x.shape[1], x.shape[0]), interpolation=cv2.INTER_LINEAR)
    x = 1 - (1 - x) * (1 - br * 0.16); x = x * vin; e = min(1.0, (k + 1) / 4) * min(1.0, max(0.0, (n - 1 - k) / 10)); return (np.clip(x * e, 0, 1) * 255 + 0.5).astype(np.uint8)


def junta(pasta="final", saida="previa_ep08.mp4", res=(1920, 1080)):
    import cv2
    from concurrent.futures import ThreadPoolExecutor
    cv2.setNumThreads(1); w, h = res; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); r = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2) / math.sqrt(2); vin = (1 - 0.07 * np.clip((r - 0.45) / 0.55, 0, 1) ** 2)[..., None]
    qs = [os.path.join(POV, pasta, c, f"{i:04d}.png") for c in CENAS for i in range(int(round(DUR[c] * FPS)))]; falta = [q for q in qs if not os.path.exists(q)]
    if falta:
        sys.exit(f"faltam {len(falta)} quadros: {falta[:3]}")
    out = os.path.join(ROOT, "out", saida); p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}", "-r", str(FPS), "-i", "-", "-i", B + "/e8.wav", "-map", "0:v", "-map", "1:a", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "slow", "-crf", "15",
                          "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "aac", "-b:a", "256k", "-t", f"{len(qs) / FPS:.3f}", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    def um(a):
        k, q = a; im = cv2.imread(q); im = im if im.shape[1] == w else cv2.resize(im, (w, h), interpolation=cv2.INTER_LANCZOS4); return acabamento(im, k, len(qs), vin)
    with ThreadPoolExecutor(4) as ex:
        for i in range(0, len(qs), 32):
            for f in ex.map(um, list(enumerate(qs))[i:i + 32]):
                p.stdin.write(f.tobytes())
    p.stdin.close(); p.wait(); print(f"pronto {len(qs) / FPS:.1f}s", out)


def troca(saida="previa_ep08.mp4"):
    out = os.path.join(ROOT, "out", saida); novo = out[:-4] + "_novo.mp4"
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", out, "-i", B + "/e8.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-t", f"{TOTAL:.3f}", "-movflags", "+faststart", novo], check=True)
    os.replace(novo, out); print("som trocado", out)


if __name__ == "__main__":
    a = sys.argv[1:]
    if "bocas" in a:
        bocas()
    if "som" in a:
        som()
    if "junta" in a:
        junta(*a[a.index("junta") + 1:])
    if "troca" in a:
        troca(*a[a.index("troca") + 1:])
