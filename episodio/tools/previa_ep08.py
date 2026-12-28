"""Monta out/previa_ep08.mp4: o novo estilo, todo em 3D, com o personagem sem nome visto de fora.

Uso (ambiente bpy, que tem o OpenCV): VOZ_DIR=build/voz_ep08_previa python tools/previa_ep08.py bocas|som|junta [pasta]
  bocas -> build/pov/bocas.json: quanto a boca abre a cada centésimo (o 3D lê esse arquivo)
  som   -> build/e8.wav: vozes, sons e música
  junta -> pega os quadros de build/pov/<pasta>/<cena>/ (padrão: final), dá o acabamento e monta o vídeo
"""
import sys, os, json, math, subprocess
import numpy as np
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "src"))
from ep8_tempos import FPS, DUR, CENAS, INICIO, TOTAL, FALAS
B = os.path.join(ROOT, "build"); POV = os.path.join(B, "pov"); SR = 48000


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


def lencol():
    n = int(0.55 * SR); t = np.arange(n) / SR; return (faixa(n, 500, 3200, 8) * np.exp(-((t - 0.17) / 0.12) ** 2) * (0.7 + 0.3 * np.sin(2 * np.pi * 17 * t)) * 0.6).astype(np.float32)


def sopro():
    """ele some da foto"""
    n = int(1.5 * SR); t = np.arange(n) / SR; return (faixa(n, 900, 5200, 5) * np.sin(np.pi * np.clip(t / 1.5, 0, 1)) ** 2 * 0.5).astype(np.float32)


SONS = [("dorme", 0.90, "fof", 0.16), ("senta", 0.0, "lencol", 0.55), ("senta", 0.18, "stretch", 0.10),
        ("foto", 0.0, "whoosh_down", 0.12), ("foto", 1.00, "sopro", 0.42), ("foto", 2.05, "vazio", 0.28), ("reage", 0.70, "step", 0.20), ("reage", 0.98, "step", 0.26),
        ("entra", 0.05, "creak", 0.30), ("entra", 0.62, "tok", 0.16), ("entra", 0.42, "step", 0.22), ("entra", 0.83, "step", 0.22), ("entra", 1.24, "step", 0.20),
        ("quem", 1.75, "coracao", 0.70), ("susto", 0.0, "boom", 0.42), ("susto", 0.45, "coracao", 0.85), ("susto", 0.72, "lencol", 0.5), ("corre", 0.0, "whoosh_up", 0.22)] + \
       [("corre", 0.05 + k * 0.2212, "step", 0.46) for k in range(6)] + \
       [("espelho", 0.05, "step", 0.40), ("espelho", 0.22, "step", 0.30), ("espelho", 0.40, "vazio", 0.22), ("rosto", 0.0, "whoosh_down", 0.10), ("rosto", 0.35, "coracao", 0.45), ("rosto", 1.45, "coracao", 0.38), ("rosto", 2.32, "drip", 0.10),
        ("dedo", 0.45, "dedo_no_vidro", 0.50), ("dedo", 1.72, "tok", 0.14), ("dedo", 2.45, "vazio", 0.20)]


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
    import audio
    for f in (dedo_no_vidro, coracao, lencol, sopro):
        audio.SFX[f.__name__] = f
    S = Trecho(0, TOTAL); S.music_events = [(INICIO["quem"] + 0.35, 2.1)]                    # a música para no "quem é você?"
    fim = 0.0
    for l in S.lines:
        a = l["t0"]; b = a + l["line"].dur; print(f"  {a:5.2f} -> {b:5.2f}  {l['line'].who}: {l['line'].text}" + ("   <-- EM CIMA DA ANTERIOR" if a < fim else "")); fim = b
    audio.mix([dict(seq=S, offset=0.0, music_ch=7)], TOTAL, out_full=B + "/e8_raw.wav", out_me=B + "/e8_me.wav"); audio.loudnorm(B + "/e8_raw.wav", B + "/e8.wav"); print("som pronto")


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


if __name__ == "__main__":
    a = sys.argv[1:]
    if "bocas" in a:
        bocas()
    if "som" in a:
        som()
    if "junta" in a:
        junta(*a[a.index("junta") + 1:])
