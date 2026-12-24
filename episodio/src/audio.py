"""Áudio original do episódio: efeitos sintetizados, trilha por capítulo e mixagem.

Tudo é gerado por síntese (numpy), sem amostras externas.
"""
import os, math, subprocess, json, functools
import numpy as np

SR = 48000
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _t(d):
    return np.arange(int(d * SR)) / SR


def env_ad(n, a=0.005, d=0.2):
    t = np.arange(n) / SR
    e = np.minimum(1, t / max(a, 1e-4)) * np.exp(-np.maximum(0, t - a) / max(d, 1e-4))
    return e


def noise(n, seed=0):
    return np.random.default_rng(seed).standard_normal(n)


def lp(x, fc):
    """Passa-baixas de 1 polo (fc pode ser vetor)."""
    fc = np.broadcast_to(np.asarray(fc, dtype=float), x.shape)
    a = np.exp(-2 * np.pi * fc / SR)
    y = np.empty_like(x)
    acc = 0.0
    for i in range(len(x)):
        acc = (1 - a[i]) * x[i] + a[i] * acc
        y[i] = acc
    return y


def lp_fast(x, fc):
    # aproximação vetorizada: média móvel em cascata
    k = max(1, int(SR / (fc * 2.2)))
    ker = np.ones(k) / k
    y = np.convolve(x, ker, mode="same")
    return np.convolve(y, ker, mode="same")


def hp_fast(x, fc):
    return x - lp_fast(x, fc)


def sweep(f0, f1, d, shape="exp"):
    n = int(d * SR)
    if shape == "exp":
        f = f0 * (f1 / f0) ** (np.arange(n) / n)
    else:
        f = np.linspace(f0, f1, n)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph), f


# ------------------------------------------------------------------ efeitos
def sfx_whoosh_up():
    d = 0.7
    n = int(d * SR)
    x = noise(n, 1)
    # ruído filtrado com brilho subindo + tom subindo (assinatura do "cair pra cima")
    out = np.zeros(n)
    for lo, hi, g in ((300, 2500, 0.5), (600, 5000, 0.35)):
        seg = int(n / 8)
        for i in range(8):
            fc = lo * (hi / lo) ** (i / 7)
            a, b = i * seg, min(n, (i + 1) * seg + seg)
            out[a:b] += lp_fast(x[a:b], fc) * g * np.hanning(b - a)
    tone, _ = sweep(320, 1500, d)
    e = np.sin(np.pi * np.arange(n) / n) ** 1.5
    return (out * 0.9 + tone * 0.18) * e


def sfx_whoosh_down():
    x = sfx_whoosh_up()[::-1].copy()
    return x * 0.8


def sfx_clank():
    t = _t(0.5)
    x = sum(np.sin(2 * np.pi * f * t) * a for f, a in ((880, 1), (1320, 0.6), (2210, 0.4), (3100, 0.2)))
    return x * env_ad(len(t), 0.001, 0.09) * 0.5 + noise(len(t), 2) * env_ad(len(t), 0.001, 0.01) * 0.3


def sfx_tok():
    t = _t(0.25)
    f = 380 * np.exp(-t * 18) + 220
    x = np.sin(2 * np.pi * np.cumsum(f) / SR)
    return x * env_ad(len(t), 0.001, 0.05) * 0.8 + lp_fast(noise(len(t), 3), 2500) * env_ad(len(t), 0.001, 0.008)


def sfx_tink():
    t = _t(0.6)
    x = np.sin(2 * np.pi * 2400 * t) + 0.5 * np.sin(2 * np.pi * 3610 * t)
    return x * env_ad(len(t), 0.001, 0.15) * 0.35


def sfx_fof():
    n = int(0.35 * SR)
    x = lp_fast(noise(n, 4), 700)
    t = _t(0.35)
    thump = np.sin(2 * np.pi * (140 * np.exp(-t * 10) + 60) * t)
    return (x * 2.5 + thump * 0.6) * env_ad(n, 0.004, 0.07)


def sfx_thud():
    t = _t(0.5)
    f = 110 * np.exp(-t * 8) + 45
    x = np.sin(2 * np.pi * np.cumsum(f) / SR)
    return x * env_ad(len(t), 0.002, 0.18) + lp_fast(noise(len(t), 5), 400) * env_ad(len(t), 0.001, 0.05) * 2


def sfx_boom():
    t = _t(1.4)
    f = 70 * np.exp(-t * 3) + 32
    x = np.sin(2 * np.pi * np.cumsum(f) / SR)
    return (x * env_ad(len(t), 0.003, 0.5) + lp_fast(noise(len(t), 6), 250) * env_ad(len(t), 0.002, 0.25) * 3) * 0.9


def sfx_rugido():
    """rugido do monstro de pedra: garganta grave, rouca, com pedras rolando"""
    d = 1.15; t = _t(d); n = len(t)
    f = 78 + 46 * np.sin(np.pi * np.clip(t / d, 0, 1)) + 7 * np.sin(2 * np.pi * 23 * t)
    ph = np.cumsum(f) / SR
    x = np.tanh(3.2 * (2 * (ph % 1) - 1) + 1.6 * np.sin(2 * np.pi * ph * 0.5)) * 0.6
    x = lp_fast(x, 1100) + 0.9 * lp_fast(noise(n, 41), 700) * (0.6 + 0.4 * np.sin(2 * np.pi * 31 * t))
    return x * np.clip(t / 0.1, 0, 1) * np.clip((d - t) / 0.35, 0, 1) * 0.9


def sfx_slap():
    n = int(0.2 * SR)
    x = hp_fast(noise(n, 7), 900)
    return x * env_ad(n, 0.0005, 0.025) * 0.9


def sfx_plim():
    t = _t(1.2)
    x = sum(np.sin(2 * np.pi * f * t) * a * np.exp(-t * dcy) for f, a, dcy in
            ((1568, 1, 3), (2349, 0.6, 4), (3136, 0.4, 5), (4699, 0.2, 7)))
    return x * np.minimum(1, t / 0.002) * 0.35


def sfx_sininho():
    """um sino pequeno e macio, duas batidas calmas (sem chiado agudo)"""
    x = np.zeros(int(1.9 * SR))
    for t0, f, g in ((0.0, 784, 1.0), (0.42, 659, 0.7)):
        t = _t(1.4); y = (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t * 3) + 0.12 * np.sin(2 * np.pi * 3.0 * f * t) * np.exp(-t * 7)) * np.exp(-t * 3.2) * np.minimum(1, t / 0.004)
        a = int(t0 * SR); x[a:a + len(y)] += y * g
    return x * 0.3


def sfx_ding():
    t = _t(1.0)
    return (np.sin(2 * np.pi * 1046 * t) + 0.4 * np.sin(2 * np.pi * 2093 * t)) * np.exp(-t * 4) * 0.3


def sfx_tik():
    t = _t(0.12)
    return np.sin(2 * np.pi * 1700 * t) * env_ad(len(t), 0.0005, 0.02) * 0.5


def sfx_pop():
    t = _t(0.15)
    f = 900 * np.exp(-t * 40) + 200
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env_ad(len(t), 0.0005, 0.03)


def sfx_rip():
    n = int(0.9 * SR)
    x = noise(n, 8)
    # rasgo: rajadas de ruído com cliques irregulares
    rng = np.random.default_rng(9)
    clicks = np.zeros(n)
    idx = np.cumsum(rng.integers(60, 600, size=4000))
    idx = idx[idx < n]
    clicks[idx] = rng.uniform(0.5, 1, size=len(idx))
    clicks = np.convolve(clicks, np.hanning(40), mode="same")
    y = hp_fast(x, 1200) * clicks * 0.8 + lp_fast(x, 3000) * 0.3
    e = np.minimum(1, np.arange(n) / (0.02 * SR)) * np.exp(-np.arange(n) / (0.5 * SR))
    return y * e


def sfx_creak():
    d = 1.6
    t = _t(d)
    f = 95 + 25 * np.sin(2 * np.pi * 0.7 * t) + 10 * np.sin(2 * np.pi * 3.1 * t)
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sign(np.sin(ph)) * 0.5 + np.sin(ph * 2) * 0.3
    x = lp_fast(x, 1800)
    am = 0.6 + 0.4 * np.sin(2 * np.pi * 9 * t) ** 2
    return x * am * np.sin(np.pi * t / d) * 0.5


def sfx_whistle():
    d = 1.1
    t = _t(d)
    f = 2900 + 120 * np.sin(2 * np.pi * 32 * t)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.25 * hp_fast(noise(len(t), 10), 4000)
    e = np.minimum(1, t / 0.02) * np.minimum(1, (d - t) / 0.08)
    return x * e * 0.45


def sfx_alarm():
    """Campainha de despertador (1 s, repetida em loop pelo mixer)."""
    t = _t(1.0)
    gate = (np.sin(2 * np.pi * 14 * t) > 0).astype(float)
    gate = np.convolve(gate, np.ones(60) / 60, mode="same")
    x = np.sin(2 * np.pi * 1350 * t) + 0.6 * np.sin(2 * np.pi * 2900 * t) + 0.3 * np.sign(np.sin(2 * np.pi * 1350 * t))
    on = (t < 0.75).astype(float)
    return x * gate * on * 0.22


def sfx_crowd_cheer():
    d = 3.5
    n = int(d * SR)
    x = np.zeros(n)
    rng = np.random.default_rng(11)
    for k in range(30):
        f0 = rng.uniform(180, 420)
        t = _t(d)
        vib = f0 * (1 + 0.04 * np.sin(2 * np.pi * rng.uniform(3, 6) * t))
        v = np.sin(2 * np.pi * np.cumsum(vib) / SR) + 0.4 * np.sin(4 * np.pi * np.cumsum(vib) / SR)
        st = rng.uniform(0, 0.4)
        e = np.clip((t - st) / 0.3, 0, 1) * np.exp(-np.maximum(0, t - st - 1.0) / 1.2)
        x += v * e * rng.uniform(0.3, 1)
    x = lp_fast(x, 2500) / 30
    claps = np.zeros(n)
    idx = rng.integers(0, n - 2000, size=260)
    claps[idx] = rng.uniform(0.3, 1, size=len(idx))
    cl = np.convolve(claps, hp_fast(noise(800, 12), 1500) * np.hanning(800), mode="same")
    tt = _t(d)
    return x * 1.2 + cl * 0.25 * np.exp(-tt / 2.2)


def sfx_crowd_gasp():
    d = 1.2
    n = int(d * SR)
    t = _t(d)
    x = lp_fast(noise(n, 13), 1800) * 1.5
    e = np.clip(t / 0.15, 0, 1) * np.exp(-np.maximum(0, t - 0.25) / 0.3)
    return x * e


def sfx_crowd_murmur():
    d = 4.0
    n = int(d * SR)
    t = _t(d)
    x = lp_fast(noise(n, 14), 900) * 1.2
    am = 0.7 + 0.3 * np.sin(2 * np.pi * 0.8 * t) * np.sin(2 * np.pi * 1.9 * t)
    return x * am * 0.5


def sfx_step():
    t = _t(0.12)
    return lp_fast(noise(len(t), 15), 900) * env_ad(len(t), 0.001, 0.025) * 1.2


def sfx_splash():
    n = int(0.6 * SR)
    x = hp_fast(noise(n, 16), 600)
    t = _t(0.6)
    bl = np.sin(2 * np.pi * (600 + 900 * np.exp(-t * 6)) * t) * 0.2
    return (x * 0.5 + bl) * env_ad(n, 0.002, 0.15)


def sfx_drip():
    t = _t(0.15)
    f = 900 + 1500 * t / 0.15
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env_ad(len(t), 0.001, 0.03) * 0.4


def sfx_patter():
    """Chuva de flocos de cereal batendo no teto."""
    d = 1.6
    n = int(d * SR)
    rng = np.random.default_rng(17)
    x = np.zeros(n)
    tk = sfx_tik()
    for k in range(70):
        i = int(rng.uniform(0, d - 0.15) * SR * (0.4 + 0.6 * rng.uniform()))
        g = rng.uniform(0.2, 0.7)
        x[i:i + len(tk)] += tk * g * (1 if rng.uniform() > 0.5 else 0.7)
    return x * 0.7


def sfx_pour():
    d = 1.4
    n = int(d * SR)
    t = _t(d)
    x = lp_fast(noise(n, 18), 1400) * (0.8 + 0.2 * np.sin(2 * np.pi * 11 * t))
    return x * np.clip(t / 0.08, 0, 1) * np.clip((d - t) / 0.2, 0, 1) * 0.8


def sfx_toaster():
    t = _t(0.4)
    spring = np.sin(2 * np.pi * (500 + 300 * np.sin(2 * np.pi * 25 * t)) * t) * np.exp(-t * 10) * 0.3
    return spring + sfx_tok()[:len(t)] * 0.8 if len(sfx_tok()) >= len(t) else spring


def sfx_door():
    t = _t(0.6)
    sq = np.sin(2 * np.pi * np.cumsum(500 + 200 * np.sin(2 * np.pi * 2 * t)) / SR) * 0.08 * np.sin(np.pi * t / 0.6)
    return sq + np.pad(sfx_tok(), (int(0.45 * SR), 0))[:len(t)] * 0.6


def sfx_toim():
    """Elástico voltando: TOIM."""
    t = _t(0.6)
    f = 260 + 140 * np.exp(-t * 6) * np.sin(2 * np.pi * 18 * t)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env_ad(len(t), 0.002, 0.2) * 0.7


def sfx_stretch():
    d = 0.9
    s, _ = sweep(180, 520, d, "lin")
    t = _t(d)
    return s * 0.25 * np.clip(t / 0.1, 0, 1) * (0.6 + 0.4 * np.sin(2 * np.pi * 30 * t))


def sfx_twang():
    t = _t(0.8)
    f = 160 + 90 * np.exp(-t * 4)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.5 * np.sin(4 * np.pi * np.cumsum(f) / SR)
    return x * env_ad(len(t), 0.001, 0.25) * 0.6


def sfx_zip():
    s, _ = sweep(500, 4000, 0.35)
    return s * env_ad(len(s), 0.002, 0.12) * 0.35


def sfx_sting_up():
    """Pequena vinheta musical subindo (piada)."""
    out = np.zeros(int(0.9 * SR))
    for i, f in enumerate((523, 659, 784, 1046)):
        t = _t(0.5)
        x = (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t)) * np.exp(-t * 7)
        a = int(i * 0.09 * SR)
        out[a:a + len(x)] += x[:len(out) - a] * 0.25
    return out


def sfx_sting_sad():
    out = np.zeros(int(1.3 * SR))
    for i, f in enumerate((392, 370, 349, 330)):
        t = _t(0.6)
        x = (np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * 2 * f * t)) * np.exp(-t * 4)
        a = int(i * 0.22 * SR)
        out[a:a + len(x)] += x[:len(out) - a] * 0.22
    return out


def sfx_para_tempo():
    """o tempo parando: clique, som caindo e um eco grave"""
    t = _t(1.8)
    f = 60 + 760 * np.exp(-t * 3.2)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 2.0) * 0.55
    x += np.sin(2 * np.pi * 48 * t) * np.exp(-t * 1.6) * 0.5
    x[:len(_t(0.12))] += sfx_tik() * 1.4
    return x * np.minimum(1, (1.8 - t) / 0.2)


def _media(x, k):
    """média móvel centrada: igual a np.convolve(x, ones(k)/k, "same"), mas em tempo linear"""
    c = np.concatenate(([0.0], np.cumsum(x, dtype=np.float64)))
    j = np.arange(len(x)) + (k - 1) // 2 + 1
    return ((c[np.minimum(j, len(x))] - c[np.maximum(j - k, 0)]) / k)


def sfx_vazio():
    """silêncio do mundo parado: um ar bem baixinho e notas distantes (8 s)"""
    d = 8.0
    t = _t(d)
    x = lp_fast(noise(len(t), 31), 420) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.17 * t)) * 0.35
    for f, a, ph in ((220, 0.10, 0), (329.6, 0.08, 1.3), (493.9, 0.05, 2.1)):
        x += np.sin(2 * np.pi * f * t) * a * (0.5 + 0.5 * np.sin(2 * np.pi * 0.21 * t + ph))
    return x * np.clip(t / 1.2, 0, 1) * np.clip((d - t) / 1.5, 0, 1)


def sfx_alarm_stop():
    return np.zeros(10)


SFX_REAL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "sfx")
SFX = {k[4:]: v for k, v in globals().items() if k.startswith("sfx_") and callable(v)}


@functools.lru_cache(maxsize=None)
def get_sfx(name):
    real = os.path.join(SFX_REAL, name + ".wav")      # gravações reais (CC0), já no volume certo
    if os.path.exists(real):
        import wave
        with wave.open(real) as w:
            return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    x = SFX[name]().astype(np.float32)
    m = np.max(np.abs(x)) + 1e-9
    return x / m * min(1.0, m) if m > 1 else x


# ------------------------------------------------------------------ trilha
NOTE = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}


def mtof(m):
    return 440 * 2 ** ((m - 69) / 12)


def pluck(f, d, bright=0.5, seed=0):
    """Karplus-Strong (cordas dedilhadas, tipo ukulele/violão)."""
    n = int(d * SR)
    N = max(2, int(SR / f))
    rng = np.random.default_rng(seed)
    buf = rng.uniform(-1, 1, N)
    buf = lp_fast(buf, 2000 + 6000 * bright) if N > 8 else buf
    out = np.empty(n)
    b = buf.copy()
    i = 0
    damp = 0.996
    # vetorizado por blocos de N
    pos = 0
    while pos < n:
        m = min(N, n - pos)
        out[pos:pos + m] = b[:m]
        nb = damp * 0.5 * (b + np.roll(b, -1))
        b = nb
        pos += m
    return out * np.minimum(1, np.arange(n) / 30)


def mallet(f, d, decay=3.5):
    t = _t(d)
    x = np.sin(2 * np.pi * f * t) + 0.25 * np.sin(2 * np.pi * 4.0 * f * t) * np.exp(-t * 12)
    return x * np.exp(-t * decay) * np.minimum(1, t / 0.003)


def bell(f, d):
    t = _t(d)
    x = sum(np.sin(2 * np.pi * f * r * t) * a * np.exp(-t * dc) for r, a, dc in
            ((1, 1, 2.2), (2.0, 0.5, 3), (3.01, 0.3, 4.5), (4.2, 0.15, 6)))
    return x * np.minimum(1, t / 0.002)


def bass(f, d):
    t = _t(d)
    x = np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t)
    return x * np.minimum(1, t / 0.01) * np.exp(-t * 2.5)


def pad(f, d):
    t = _t(d)
    x = sum(np.sin(2 * np.pi * f * (1 + dt) * t) for dt in (-0.004, 0, 0.005)) / 3
    x += 0.3 * np.sin(2 * np.pi * 2 * f * t)
    return x * np.clip(t / 0.4, 0, 1) * np.clip((d - t) / 0.4, 0, 1)


def shaker(d):
    n = int(d * SR)
    return hp_fast(noise(n, 21), 5000) * env_ad(n, 0.003, 0.03)


def wood(d=0.1):
    t = _t(d)
    return np.sin(2 * np.pi * 1200 * t) * np.exp(-t * 60)


def kick(d=0.3):
    t = _t(d)
    f = 120 * np.exp(-t * 30) + 45
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9)


CHAPTERS = {
    9: dict(root=60, bpm=146, tema="heroi", lead="mallet", energy=1.0, minor=False),   # EP07: tema do Super Tião
    8: dict(root=67, bpm=138, tema="jingle", lead="mallet", energy=0.8, minor=False),   # Natal: "Jingle Bells" sem parar
    # tom (MIDI raiz), bpm, progressão (graus), instrumento principal, energia
    0: dict(root=60, bpm=108, prog=[0, 5, 3, 4], lead="mallet", energy=0.5, minor=False),
    1: dict(root=62, bpm=112, prog=[0, 3, 4, 0], lead="pluck", energy=0.6, minor=False),
    2: dict(root=65, bpm=118, prog=[0, 5, 1, 4], lead="mallet", energy=0.7, minor=False),
    3: dict(root=67, bpm=104, prog=[0, 4, 5, 3], lead="pluck", energy=0.6, minor=False),
    4: dict(root=64, bpm=122, prog=[0, 5, 3, 4], lead="pluck", energy=0.8, minor=False),
    5: dict(root=62, bpm=96, prog=[0, 5, 3, 4], lead="bell", energy=0.7, minor=False),
    6: dict(root=60, bpm=126, prog=[0, 3, 4, 4], lead="bell", energy=1.0, minor=False),   # clímax
    7: dict(root=57, bpm=84, prog=[5, 3, 0, 4], lead="pluck", energy=0.35, minor=False),  # entardecer
}

MAJ = [0, 2, 4, 5, 7, 9, 11]


def chord(root, degree):
    sc = [root + MAJ[i % 7] + 12 * (i // 7) for i in range(16)]
    return [sc[degree], sc[degree + 2], sc[degree + 4]]


# "Jingle Bells" (J. Pierpont, 1857, domínio público): (semitons acima da tônica, tempos), um compasso por linha
JINGLE = [
    [(4, 1), (4, 1), (4, 2)], [(4, 1), (4, 1), (4, 2)], [(4, 1), (7, 1), (0, 1.5), (2, .5)], [(4, 4)],
    [(5, 1), (5, 1), (5, 1.5), (5, .5)], [(5, 1), (4, 1), (4, 1), (4, .5), (4, .5)], [(4, 1), (2, 1), (2, 1), (4, 1)], [(2, 2), (7, 2)],
    [(4, 1), (4, 1), (4, 2)], [(4, 1), (4, 1), (4, 2)], [(4, 1), (7, 1), (0, 1.5), (2, .5)], [(4, 4)],
    [(5, 1), (5, 1), (5, 1.5), (5, .5)], [(5, 1), (4, 1), (4, 1), (4, .5), (4, .5)], [(7, 1), (7, 1), (5, 1), (2, 1)], [(0, 4)],
]
JINGLE_AC = [0, 0, 0, 0, 3, 0, 4, 4, 0, 0, 0, 0, 3, 0, 4, 0]


def musica_tema(c, dur, suaves=()):
    """'Jingle Bells' tocada em volta contínua, sem pausa, com marimba, violãozinho, baixo e percussão leve. Arranjo próprio."""
    voltas = max(1, round(dur * c["bpm"] / 60 / 64))
    beat = dur / (voltas * 64)
    if not 0.38 < beat < 0.5:                 # trecho que não cabe em voltas inteiras: usa o andamento normal
        beat = 60 / c["bpm"]
    n = int((dur + 4) * SR); L = np.zeros(n); R = np.zeros(n); raiz = c["root"]; tons = {}

    def add(x, t, g=1.0, pan=0.0):
        a = int(t * SR)
        if a < n:
            m = min(len(x), n - a)
            L[a:a + m] += x[:m] * g * (1 - pan) * 0.7; R[a:a + m] += x[:m] * g * (1 + pan) * 0.7

    def som(f, *k):                           # guarda as notas repetidas
        q = (f.__name__,) + k
        if q not in tons:
            tons[q] = f(*k)
        return tons[q]
    for b in range(int(dur / (beat * 4)) + 1):
        t0 = b * beat * 4; volta = b // 16; ch = chord(raiz, JINGLE_AC[b % 16])
        suave = any(a <= t0 + beat < z for a, z in suaves); jeito = volta % 4
        add(som(bass, mtof(ch[0] - 24), beat * 1.8), t0, 0.32 if suave else 0.5); add(som(bass, mtof(ch[2] - 24), beat * 1.8), t0 + beat * 2, 0.26 if suave else 0.42)
        for i, m in enumerate(ch):
            add(som(pad, mtof(m), beat * 4), t0, 0.11 if suave else 0.07 if jeito == 2 else 0.05, pan=(i - 1) * 0.3)
            for k in (1, 3):
                add(som(pluck, mtof(m), beat * 0.9, 0.35, i), t0 + k * beat + i * 0.01, 0.14, pan=(i - 1) * 0.4)
        for k in range(0 if suave else 4):
            add(som(kick) if k % 2 == 0 else som(wood), t0 + k * beat, 0.16 if k % 2 == 0 else 0.07, pan=0 if k % 2 == 0 else -0.3)
            add(som(shaker, 0.08), t0 + (k + 0.5) * beat, 0.035, pan=0.35)
        t = t0
        for st, tempos in JINGLE[b % 16]:
            d = max(0.6, tempos * beat * 1.2)
            gm, gp = (0.42, 0.1) if suave else ((0.42, 0.24), (0.42, 0.24), (0.2, 0.42), (0.5, 0.12))[jeito]      # cada volta tem um jeito
            add(som(mallet, mtof(raiz + st), d * (1.5 if suave else 1)), t, gm, pan=0.08); add(som(pluck, mtof(raiz + st), d, 0.6, 7), t, gp, pan=-0.12)
            if jeito == 1 and not suave:      # numa volta a melodia ganha a oitava de cima, baixinha; noutra, a de baixo
                add(som(mallet, mtof(raiz + st + 12), 0.5), t, 0.09, pan=0.25)
            if jeito == 3 and not suave:
                add(som(pluck, mtof(raiz + st - 12), d, 0.4, 5), t, 0.2, pan=0.25)
            t += tempos * beat
    st = np.stack([L, R], axis=1)[: int(dur * SR)]
    st[: int(0.03 * SR)] *= np.linspace(0, 1, int(0.03 * SR))[:, None]
    f = int(0.5 * SR); st[-f:] *= np.linspace(1, 0, f)[:, None]
    return (st * 0.15 / (np.sqrt((st ** 2).mean()) + 1e-9)).astype(np.float32)


def metal(f, d, forte=1.0):
    """naipe de metais de mentirinha: serra filtrada, com ataque macio"""
    t = _t(d)
    x = sum(2 * ((f * (1 + dt) * t + p) % 1) - 1 for dt, p in ((-0.003, 0.1), (0.0, 0.45), (0.0035, 0.8))) / 3
    x = lp_fast(x, 900 + 1500 * forte)
    return x * np.clip(t / 0.025, 0, 1) * np.clip((d - t) / 0.07, 0, 1) * (0.75 + 0.25 * np.exp(-t * 6))


def musica_heroi(c, dur):
    """tema original de super-herói: marcha rápida com metais, baixo galopando e caixa, sem parar"""
    beat = 60 / c["bpm"]; bar = 4 * beat; n = int((dur + 3) * SR)
    L = np.zeros(n); R = np.zeros(n); r = c["root"]

    def add(x, t, g=1.0, pan=0.0):
        a = int(t * SR)
        if a < n:
            m = min(len(x), n - a); L[a:a + m] += x[:m] * g * (1 - pan) * 0.7; R[a:a + m] += x[:m] * g * (1 + pan) * 0.7
    # (nota em semitons, duração em tempos), 8 compassos
    mel = [(0, 1.5), (7, .5), (7, 2), (9, .75), (7, .25), (5, 1), (4, 2), (5, 1.5), (9, .5), (12, 2), (11, 1), (9, 1), (7, 2),
           (0, 1.5), (7, .5), (12, 2), (14, .75), (12, .25), (11, 1), (9, 2), (5, 1), (9, 1), (7, 1), (11, 1), (12, 3), (7, .5), (7, .5)]
    ac = [(0, 4, 7), (-3, 0, 4), (5, 9, 12), (7, 11, 14), (0, 4, 7), (-3, 0, 4), (5, 7, 11), (0, 4, 7)]
    rn = np.random.default_rng(5); caixa = hp_fast(rn.uniform(-1, 1, int(0.12 * SR)), 1500) * np.exp(-_t(0.12)[:int(0.12 * SR)] * 34)
    for b in range(int(dur / bar) + 2):
        t0 = b * bar; ch = ac[b % 8]
        for k in range(8):
            add(bass(mtof(r + ch[0] - 24 + (7 if k in (3, 7) else 0)), beat * 0.6), t0 + k * beat / 2, 0.42)
        for k in range(4):
            add(kick(), t0 + k * beat, 0.42 if k % 2 == 0 else 0.2); add(caixa, t0 + k * beat, 0.2 if k % 2 else 0.05, 0.15)
        add(caixa, t0 + 3.5 * beat, 0.11, 0.15); add(caixa, t0 + 3.75 * beat, 0.11, 0.15)
        for i, q in enumerate(ch):
            for h in (0, 1.5, 3):
                add(metal(mtof(r + q), beat * (1.3 if h < 3 else 0.8), 0.3), t0 + h * beat, 0.07, (i - 1) * 0.45)
            add(pad(mtof(r + q + 12), bar + 0.2), t0, 0.05, (1 - i) * 0.4)
    t = 0.0; i = 0
    while t < dur:
        q, d = mel[i % len(mel)]; add(metal(mtof(r + 12 + q), d * beat * 0.94, 0.9), t, 0.2, 0.1); add(metal(mtof(r + q), d * beat * 0.94, 0.4), t, 0.1, -0.15); t += d * beat; i += 1
    st = np.stack([L, R], axis=1)[: int(dur * SR)]
    f = int(min(1.0, dur / 6) * SR); st[-f:] *= np.linspace(1, 0.25, f)[:, None]
    return (st * 0.15 / (np.sqrt((st ** 2).mean()) + 1e-9)).astype(np.float32)


def music(chapter, dur, seed=0, variant=0):
    """Trilha instrumental leve e original para um capítulo, com 'dur' segundos."""
    c = CHAPTERS[chapter]
    if c.get("tema") == "heroi":
        return musica_heroi(c, dur)
    if c.get("tema"):
        return musica_tema(c, dur)
    rng = np.random.default_rng(1000 + chapter * 17 + seed)
    bpm = c["bpm"]
    beat = 60 / bpm
    bar = beat * 4
    n = int((dur + 3) * SR)
    L = np.zeros(n); R = np.zeros(n)

    def add(x, t, g=1.0, pan=0.0):
        a = int(t * SR)
        if a >= n:
            return
        m = min(len(x), n - a)
        L[a:a + m] += x[:m] * g * (1 - pan) * 0.7
        R[a:a + m] += x[:m] * g * (1 + pan) * 0.7

    # motivo melódico do capítulo (8 colcheias por compasso, repetido com variação)
    motif = [int(rng.choice([0, 1, 2, 2, 3, 4, 4, 5, 6, 7])) for _ in range(8)]
    rests = [rng.uniform() < 0.3 for _ in range(8)]
    nbars = int(dur / bar) + 2
    for b in range(nbars):
        t0 = b * bar
        deg = c["prog"][b % len(c["prog"])]
        ch = chord(c["root"], deg)
        # baixo
        add(bass(mtof(ch[0] - 24), beat * 1.8), t0, 0.5)
        add(bass(mtof(ch[0] - 24), beat * 1.8), t0 + beat * 2, 0.42)
        # acordes dedilhados / bateria leve
        for k in range(4):
            if c["lead"] == "bell":
                if k == 0:
                    for i, m in enumerate(ch):
                        add(pad(mtof(m), bar), t0, 0.08, pan=(i - 1) * 0.3)
            else:
                for i, m in enumerate(ch):
                    add(pluck(mtof(m), beat * 1.5, 0.3, seed=b * 10 + k * 3 + i), t0 + k * beat + i * 0.012, 0.13,
                        pan=(i - 1) * 0.35)
            add(shaker(0.1), t0 + k * beat + beat / 2, 0.06 * c["energy"], pan=0.4)
            if k in (1, 3):
                add(wood(), t0 + k * beat, 0.08 * c["energy"], pan=-0.3)
            if c["energy"] >= 0.8 and k in (0, 2):
                add(kick(), t0 + k * beat, 0.25 * c["energy"])
        # melodia (compassos alternados, para respirar)
        if b % 4 in (0, 1, 2) and b > 0:
            sc = [c["root"] + 12 + MAJ[i % 7] + 12 * (i // 7) for i in range(14)]
            for i in range(8):
                if rests[i] or (b % 4 == 2 and i > 4):
                    continue
                m = sc[(motif[i] + (deg if b % 2 else 0)) % 12]
                t = t0 + i * beat / 2
                if c["lead"] == "mallet":
                    add(mallet(mtof(m), 0.6), t, 0.16, pan=0.2)
                elif c["lead"] == "bell":
                    add(bell(mtof(m), 1.2), t, 0.11, pan=0.25)
                else:
                    add(pluck(mtof(m), 0.7, 0.7, seed=i + b), t, 0.2, pan=0.15)
    st = np.stack([L, R], axis=1)[: int(dur * SR)]
    # fade in/out suaves
    f = int(min(1.5, dur / 4) * SR)
    st[:f] *= np.linspace(0, 1, f)[:, None]
    st[-f:] *= np.linspace(1, 0, f)[:, None]
    return st.astype(np.float32)


# ------------------------------------------------------------------ mixagem
def mix(timeline, total, voice_gain=1.0, out_full=None, out_me=None, out_voice=None):
    """timeline: lista de dicts com offset, seq. Gera WAVs estéreo 48 kHz."""
    n = int(total * SR) + SR
    voice = np.zeros(n, np.float32)
    fx = np.zeros((n, 2), np.float32)
    mus = np.zeros((n, 2), np.float32)
    duck_hush = np.ones(n, np.float32)

    # música por capítulo: segmentos contínuos
    segs = []
    for item in timeline:
        ch = item.get("music_ch")
        if ch is None:
            continue
        if segs and segs[-1][0] == ch and abs(segs[-1][2] - item["offset"]) < 0.05:
            segs[-1][2] = item["offset"] + item["seq"].duration
        else:
            segs.append([ch, item["offset"], item["offset"] + item["seq"].duration])
    suaves = [(it["offset"] + max(0, z[0]), it["offset"] + min(it["seq"].duration, z[1])) for it in timeline for z in [getattr(it["seq"], "suave", None)] if z]
    for i, (ch, a, b) in enumerate(segs):
        m = musica_tema(CHAPTERS[ch], b - a + 0.6, [(p - a, q - a) for p, q in suaves]) if CHAPTERS[ch].get("tema") else music(ch, b - a + 0.6, seed=i)
        s = int(a * SR)
        e = min(n, s + len(m))
        mus[s:e] += m[: e - s]

    for item in timeline:
        S, off = item["seq"], item["offset"]
        for ln in S.lines:
            d = ln["line"].data
            s = int((off + ln["t0"]) * SR)
            e = min(n, s + len(d))
            voice[s:e] += d[: e - s] * voice_gain
        for _, t, d, _, g, _ in S.risos:
            s = int((off + t) * SR)
            e = min(n, s + len(d))
            voice[s:e] += d[: e - s] * g * voice_gain
        # efeitos (alarm em loop até alarm_stop)
        evs = sorted(S.sfx_events)
        stops = [t for t, nm, g in evs if nm == "alarm_stop"]
        for t, nm, g in evs:
            if nm == "alarm_stop" or g <= 0:
                continue
            x = get_sfx(nm)
            if nm == "alarm":
                tend = min([s_ for s_ in stops if s_ > t] or [S.duration])
                reps = int(math.ceil((tend - t) / 1.0))
                x = np.tile(x, reps)[: int((tend - t) * SR)]
                x = x * np.minimum(1, (len(x) - np.arange(len(x))) / 400)
            pan = math.sin(hash((nm, round(t, 2))) % 100) * 0.25
            s = int((off + t) * SR)
            e = min(n, s + len(x))
            fx[s:e, 0] += x[: e - s] * g * (1 - pan) * 0.8
            fx[s:e, 1] += x[: e - s] * g * (1 + pan) * 0.8
        for t, d in S.music_events:
            s = int((off + t) * SR)
            e = min(n, s + int(d * SR))
            ramp = int(0.08 * SR)
            duck_hush[s:e] = 0.0
            duck_hush[max(0, s - ramp):s] = np.minimum(duck_hush[max(0, s - ramp):s], np.linspace(1, 0, s - max(0, s - ramp)))
            r2 = min(n, e + int(0.3 * SR))
            duck_hush[e:r2] = np.minimum(duck_hush[e:r2], np.linspace(0, 1, r2 - e))

    # ducking da música sob as falas
    env = np.abs(voice)
    k = int(0.03 * SR)
    env = _media(env, k)
    speech = (env > 0.01).astype(np.float32)
    k2 = int(0.25 * SR)
    speech = _media(speech, k2)
    fala = np.clip(speech * 1.5, 0, 1)
    tema = any(CHAPTERS[q[0]].get("tema") for q in segs)       # música conhecida: continua sempre audível sob a fala
    duck = 1 - (0.65 if tema else 0.68) * fala
    fx *= (1 - 0.45 * fala)[:, None]      # os efeitos também abrem espaço para a voz
    mus_g = (duck * duck_hush)[:, None] * 0.55
    music_bus = mus * mus_g
    f, z = int(0.6 * SR), int(total * SR)  # a música termina suave no fim do vídeo
    music_bus[z - f:z] *= np.linspace(1, 0, f)[:, None]
    full = music_bus + fx * 0.75 + voice[:, None] * 1.0
    me = music_bus + fx * 0.75
    full = full[: int(total * SR)]
    me = me[: int(total * SR)]

    def write(x, path):
        import wave
        x = np.clip(x, -1, 1)
        with wave.open(path, "wb") as w:
            w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
            w.writeframes((x * 32767).astype(np.int16).tobytes())

    if out_full:
        write(full, out_full)
    if out_me:
        write(me, out_me)
    if out_voice:
        write(np.stack([voice, voice], 1)[: int(total * SR)], out_voice)


def loudnorm(inp, out, target=-14.0, tp=-1.5):
    """Normalização em duas passagens para -14 LUFS."""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", inp, "-af",
                        f"loudnorm=I={target}:TP={tp}:LRA=11:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True)
    txt = r.stderr[r.stderr.rfind("{"):]
    m = json.loads(txt[: txt.find("}") + 1])
    af = (f"loudnorm=I={target}:TP={tp}:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
          f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", inp, "-af", af + ",aresample=48000", "-ar", "48000", out],
                   check=True)
    return m
