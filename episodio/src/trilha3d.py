"""Música do estilo 3D (EP08 em diante): piano de parede, harpa, violoncelos e violas gravados de verdade, bem baixinha.

As notas soltas são gravações em domínio público (CC0) do FSD50K/Freesound: piano "Manthey" (Meg) e orquestra VSCO 2 CE (Samulis).
A composição é nossa. Tema do menino: fá#, mi, ré, si. No fim ele fica sem a última nota, como a pergunta que ninguém responde.
"""
import os, subprocess
import numpy as np
SR = 48000; BRUTO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "build", "sons8", "bruto")
URL = "https://huggingface.co/datasets/Fhrozen/FSD50k/resolve/main/clips/dev/%d.wav"
# instrumento: {nota gravada: número no Freesound}, corta agudos de, ataque, soltura, é nota longa?
INST = {
    "piano": ({42.05: 83131, 51.05: 83127, 54.05: 83132, 57.05: 83116, 60.05: 83122, 66.05: 83133, 75.0: 83129, 81.05: 83118, 84.0: 83124}, 2300, 0.006, 0.45, False),
    "harpa": ({37.95: 373564, 44.95: 373555, 48.0: 373562, 52.0: 373567, 54.95: 373572, 58.9: 373559, 61.9: 373565, 65.0: 373570, 68.9: 373556, 71.9: 373563}, 3200, 0.002, 0.5, False),
    "cello": ({35.95: 372817, 40.0: 372821, 47.0: 372815, 50.05: 372819, 53.0: 372824}, 3000, 0.35, 0.7, True),
    "viola": ({50.0: 374444, 65.0: 374462, 71.95: 374443}, 3400, 0.45, 0.8, True),
    "treme": ({47.05: 372842, 50.1: 372845, 52.75: 372849, 57.05: 372853, 59.95: 372844}, 2600, 0.40, 0.5, True),
    "salta": ({39.95: 372769, 47.1: 372776, 50.0: 372767, 53.1: 372771, 56.95: 372762}, 3200, 0.002, 0.10, False),
    "belisca": ({36.0: 372713, 43.0: 372747, 50.0: 372715, 53.1: 372745, 57.0: 372710, 59.95: 372714}, 2800, 0.002, 0.25, False)}
_guarda = {}


def _amostra(i, ag, longa):
    if i not in _guarda:
        os.makedirs(BRUTO, exist_ok=True); f = os.path.join(BRUTO, f"{i}.wav")
        if not os.path.exists(f):
            subprocess.run(["curl", "-sSfL", "--retry", "4", "--retry-delay", "3", "-o", f, URL % i], check=True)
        x = np.frombuffer(subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", f, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).astype(float)
        X = np.fft.rfft(x, len(x) + SR // 4); q = np.fft.rfftfreq(len(x) + SR // 4, 1 / SR) + 1e-6; x = np.fft.irfft(X / np.sqrt(1 + (45 / q) ** 6) / np.sqrt(1 + (q / ag) ** 4))[:len(x)]
        k = SR // 200; e = np.abs(x[:len(x) // k * k]).reshape(-1, k).max(1); a = max(0, int(np.argmax(e > e.max() * (0.30 if longa else 0.12))) * k - (0 if longa else k)); x = x[a:]
        p = x[SR // 2:4 * SR] if longa else x[:int(0.5 * SR)]; _guarda[i] = x * 0.1 / np.sqrt((p ** 2).mean())
    return _guarda[i]


def nota(inst, m, dur):
    """uma nota do instrumento, a partir da gravação mais próxima"""
    T, ag, ent, sai, longa = INST[inst]; b = min(T, key=lambda q: abs(q - m)); x = _amostra(T[b], ag, longa); r = 2 ** ((m - b) / 12); n = min(int((dur + sai) * SR), int((len(x) - 2) / r)); y = np.interp(np.arange(n) * r, np.arange(len(x)), x)
    a, s = max(2, int(ent * SR)), min(int(sai * SR), n // 2); y[:a] *= np.sin(np.linspace(0, np.pi / 2, a)) ** 2; y[-s:] *= np.cos(np.linspace(0, np.pi / 2, s)) ** 2; return y


def sala(st, forca=0.42, dura=1.9):
    """a sala onde a música toca: um eco macio, sem brilho"""
    n = int(dura * SR); o = np.zeros((len(st), 2)); N = len(st) + n; f = np.fft.rfftfreq(N, 1 / SR) + 1e-6
    for c in range(2):
        r = np.random.default_rng(31 + c).standard_normal(n) * np.exp(-np.arange(n) / SR * 6.9 / dura); r[:int(0.018 * SR)] = 0; R = np.fft.rfft(r, N) / np.sqrt(1 + (200 / f) ** 4) / np.sqrt(1 + (f / 2600) ** 4); r = np.fft.irfft(R, N); R /= np.sqrt((r ** 2).sum())
        o[:, c] = np.fft.irfft(np.fft.rfft(st[:, c], N) * R, N)[:len(st)]
    return st + forca * o


def toca(partitura, total, corta=()):
    """partitura: (hora, instrumento, nota MIDI, duração, força, lado); corta: (de, até) em que a música some de repente"""
    n = int(total * SR); st = np.zeros((n, 2))
    for t, inst, m, d, g, lado in partitura:
        x = nota(inst, m, d) * g; i = int(t * SR); x = x[:max(0, n - i)]; w = (lado + 1) * np.pi / 4; st[i:i + len(x), 0] += x * np.cos(w); st[i:i + len(x), 1] += x * np.sin(w)
    st = sala(st); t = np.arange(n) / SR
    for a, b in corta:
        st *= (1 - np.clip((t - a) / 0.14, 0, 1) * np.clip((b - t) / 0.03, 0, 1))[:, None]
    return st


def previa(S, total):
    """a música da prévia do EP08; S = começo de cada cena"""
    C = 0.375; P = []; T = lambda c, d=0.0: S[c] + d                                             # C = uma colcheia (80 batidas por minuto)
    def harpa(t0, notas, g=0.50): P.extend((t0 + k * C + 0.006 * (k % 3), "harpa", m, 1.6, g * (1.12 if k % 4 == 0 else 0.9) * (0.66 if m < 60 else 1), 0.30) for k, m in enumerate(notas) if m)
    def piano(*ns): P.extend((t, "piano", m, d, g, -0.12 + (m - 64) * 0.006) for t, m, d, g in ns)
    def cama(t, d, notas, g=0.34): P.extend((t, "cello" if m < 55 else "viola", m, d, g, 0.22 if m < 55 else -0.30) for m in notas)
    # manhã: tudo calmo, e o tema do menino começa
    harpa(0.05, [50, 57, 64, 66, 69, 66, 64, 57]); cama(0.0, 2.9, (50, 62, 66)); piano((0.80, 78, 1.2, 0.62), (1.93, 76, 1.0, 0.54), (T("foto", 0.05), 74, 0.9, 0.56))
    harpa(T("foto", 0.05), [43, 50, 59], 0.46); cama(T("foto"), 1.0, (43, 59), 0.32)
    # some da foto: o acorde escurece
    cama(T("foto", 0.92), 1.45, (43, 58, 62), 0.36); piano((T("foto", 1.10), 70, 1.6, 0.46), (T("foto", 1.85), 69, 1.4, 0.38))
    # passos no corredor: só um fio de violoncelo
    P.append((T("reage", -0.05), "treme", 50, 1.0, 0.24, 0.2))
    # a mãe abre a porta: a manhã volta
    harpa(T("entra", 0.05), [50, 57, 66, 69, 74, 69, 66], 0.46); cama(T("entra"), 2.5, (50, 57, 66)); piano((T("entra", 0.80), 78, 1.1, 0.50), (T("entra", 1.55), 76, 1.0, 0.46), (T("entra", 2.30), 74, 0.7, 0.44))
    # ela não lembra: acorde que não combina, crescendo devagar
    P.extend([(T("quem", 0.10), "treme", 46, 2.0, 0.30, 0.2), (T("quem", 0.45), "viola", 64, 1.7, 0.26, -0.3), (T("quem", 0.55), "piano", 58, 1.6, 0.36, -0.1)])
    # corrida: os violoncelos no mesmo passo dele
    P.extend((T("corre", 0.05 + k * 0.2212), "salta", m, 0.2, 0.60, 0.15) for k, m in enumerate((47, 47, 50, 47, 52, 54)))
    # espelho: para tudo
    P.append((T("espelho"), "belisca", 47, 0.8, 0.50, 0.1)); cama(T("espelho", 0.02), 1.7, (47, 54, 62), 0.34); piano((T("espelho", 0.62), 66, 1.2, 0.46), (T("espelho", 1.25), 73, 1.1, 0.42))
    # o rosto: o tema inteiro, triste e devagar
    cama(T("rosto"), 2.4, (43, 50, 59), 0.32); piano((T("rosto", 0.02), 43, 2.2, 0.44), (T("rosto", 0.12), 78, 1.0, 0.54), (T("rosto", 0.12), 66, 1.0, 0.34), (T("rosto", 0.87), 76, 1.0, 0.50), (T("rosto", 0.87), 64, 1.0, 0.32), (T("rosto", 1.62), 74, 1.0, 0.50), (T("rosto", 1.62), 62, 1.0, 0.32), (T("rosto", 2.25), 71, 1.0, 0.44))
    # o dedo no vidro: o tema para no meio, sem resposta
    cama(T("dedo"), 1.7, (52, 59, 67), 0.30); piano((T("dedo", 0.02), 40, 2.0, 0.40), (T("dedo", 0.40), 59, 1.4, 0.34), (T("dedo", 0.78), 78, 1.2, 0.48), (T("dedo", 1.62), 76, 1.6, 0.46)); cama(T("dedo", 1.75), 1.6, (45, 62, 64), 0.30); piano((T("dedo", 1.80), 45, 1.6, 0.34), (T("dedo", 2.42), 69, 1.4, 0.36))
    o = toca(P, total, corta=((T("susto", -0.05), T("corre")),)); t = np.arange(len(o)) / SR; return o * np.interp(t, [0, 0.25, total - 0.8, total], [0, 1, 1, 0])[:, None]


def forca(st):
    """volume percebido (LUFS, norma BS.1770, com as pausas de fora)"""
    st = np.asarray(st, float).reshape(len(st), -1); X = np.fft.rfft(st, axis=0); f = np.fft.rfftfreq(len(st), 1 / SR) + 1e-6; s = (f / 1500) ** 2; K = 1 / (1 + (38 / f) ** 2) * (1 + (10 ** 0.2 - 1) * s / (1 + s))
    y = np.fft.irfft(X * K[:, None], len(st), axis=0); k = SR // 10; b = (y[:len(y) // k * k] ** 2).reshape(-1, k, y.shape[1]).mean(1).sum(1) * (2 if y.shape[1] == 1 else 1); b = np.convolve(b, np.ones(4) / 4, "valid"); L = -0.691 + 10 * np.log10(b + 1e-12); q = b[L > -70]
    g = -0.691 + 10 * np.log10(q.mean()) - 10; return -0.691 + 10 * np.log10(b[(L > -70) & (L > g)].mean())
