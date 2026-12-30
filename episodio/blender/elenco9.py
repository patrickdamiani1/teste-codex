"""Bichos e objetos do mar (EP09), no mesmo traço dos personagens do EP08.

Tudo olha para -Y, com Z para cima, como os bonecos; f e t são a fase do movimento e a hora. Quem chama escolhe o tamanho.
"""
import math
import numpy as np
import boneco as G
from boneco import A, NEUTRO, TINTA, Cabeca, Tubo, bola, fio, giro, lin, mix, passo, rosto, uni
from elenco8 import olhos, pt


def base(d, cima=(0, 0, 1)):
    """matriz de quem nada na direção d (a frente do bicho é -Y)"""
    y = -uni(d); z = np.asarray(cima, float); z = uni(z - (z @ y) * y); return np.stack([np.cross(y, z), y, z], 1)


def nadadeira(a, b, r, up, achata=0.16, n=10, m=12):
    return Tubo([a, (np.asarray(a, float) + np.asarray(b, float)) / 2, b], r, n, m, 4, up, achata).P


# ---------------------------------------------------------------- peixinhos
PEIXES = dict(
    amarelo=("#FFD23A", "#FFF3B0", "#2F8FE8", "faixa"), laranja=("#FF8A2B", "#FFFFFF", "#FF6A1F", "palhaco"), azul=("#2F9BF0", "#BDEBFF", "#FFD23A", "liso"),
    rosa=("#FF6FA5", "#FFD3E4", "#9A6BE8", "faixa"), verde=("#3FCF8E", "#D9FFE9", "#FF8A2B", "liso"))
PRATA = dict(sardinha=("#8FB4E0", "#F2F8FF", "#5E7FC0", "liso"))          # só para o ônibus (não entra no sorteio dos cardumes)


def peixinho(B, o, M, k, tipo="amarelo", f=0.0, linha=0.012, olho=1.0):
    """peixe gordinho de 1 de comprimento (vezes k); balança o rabo na fase f"""
    c1, c2, c3, est = PEIXES.get(tipo) or PRATA[tipo]; o = np.asarray(o, float); L = linha

    def Q(P):                                                     # o corpo faz um "s" quando nada
        P = np.array(P, float); y = P[..., 1]; P[..., 0] = P[..., 0] + 0.30 * np.maximum(0, y + 0.30) ** 1.5 * np.sin(f - 2.6 * y); return P @ M.T * k + o
    P = bola((0, 0, 0), (0.19, 0.50, 0.31), 12, 16); P = np.stack([P[..., 0], P[..., 1], P[..., 2]], -1); fu = 1 - 0.55 * passo(P[..., 1], 0.05, 0.50); P[..., 0] *= fu; P[..., 2] *= fu; y, z = P[..., 1], P[..., 2]
    C = lin(c1) + (lin(c2) - lin(c1)) * passo(-z, 0.03, 0.22)[..., None]
    if est == "faixa":
        w = passo(0.11 - np.abs(y - 0.04), 0, 0.05)[..., None]; C = C * (1 - w) + lin(c3) * w
    elif est == "palhaco":
        w = np.maximum(passo(0.075 - np.abs(y + 0.17), 0, 0.03), passo(0.075 - np.abs(y - 0.14), 0, 0.03))[..., None]; C = lin(c1) * (1 - w) + lin(c2) * w
    B.poe(Q(P), C, L)
    for s in (-1, 1):                                            # rabo e barbatanas
        B.poe(Q(nadadeira((0, 0.42, 0), (0, 0.74, 0.27 * s), [0.05, 0.13, 0.10], A(1, 0, 0), 0.22, 7, 10)), c3, L)
        q = 0.16 * math.sin(f * 1.7 + s); B.poe(Q(nadadeira((0.15 * s, -0.05, -0.08), (0.34 * s, 0.13, -0.15 + q), [0.04, 0.085, 0.05], A(0, 0, 1), 0.25, 6, 8)), c3, L)
    B.poe(Q(nadadeira((0, -0.12, 0.24), (0, 0.30, 0.31), [0.06, 0.13, 0.04], A(1, 0, 0), 0.22, 7, 10)), c3, L)
    for s in (-1, 1):
        e = A(0.125 * s, -0.30, 0.07); B.poe(Q(bola(e, (0.055, 0.085, 0.085), 8, 12)), "#FFFFFF", L * 0.8); B.poe(Q(bola(e + A(0.030 * s, -0.018, 0), (0.040, 0.055 * olho, 0.060 * olho), 7, 10)), "#1B0A48", 0, chapado=True); B.poe(Q(bola(e + A(0.064 * s, -0.036, 0.025), 0.016, 5, 7)), "#FFFFFF", 0, chapado=True)
    a = np.linspace(-1, 1, 5); q = np.stack([0.085 * a, -0.455 + 0.05 * a * a, -0.075 + 0.025 * a * a], 1); B.tinta(Q(q), 0.028 * k, M @ A(0, -1, 0), n=8, m=6)


def cardume(B, pontos, direcoes, tams, tipos, t, linha=0.012, olho=1.0):
    for i, (p, d, k, c) in enumerate(zip(pontos, direcoes, tams, tipos)):
        peixinho(B, p, base(d), k, c, t * (11 + 3 * math.sin(i * 2.1)) + i * 1.9, linha * (0.7 + 0.6 * min(1.6, k / 0.4)), olho)


# ---------------------------------------------------------------- tartaruga (1 = meia largura do casco)
def tartaruga(B, e=None, f=0.0, t=0.0):
    e = dict(NEUTRO, **(e or {})); e["t"] = t; PE, PE2 = "#8FD96B", "#5FB04A"; q = math.sin(f); q2 = math.sin(f - 0.9)
    P = bola((0, 0.05, 0.06), (1.0, 1.18, 0.66), 34, 64); P[..., 2] = np.where(P[..., 2] < 0.06, 0.06 + (P[..., 2] - 0.06) * 0.42, P[..., 2]); d = uni((P - A(0, 0.05, 0.06)) / A(1.0, 1.18, 0.66)); c = [A(0, 0, 1)] + [A(math.sin(a) * 0.72, math.cos(a) * 0.72, 0.70) for a in np.arange(6) * math.pi / 3 + 0.52] + [A(math.sin(a), math.cos(a), 0.12) for a in np.arange(12) * math.pi / 6]
    q_ = np.sort(np.stack([np.arccos(np.clip(d @ uni(x), -1, 1)) for x in c], -1), -1); li = 1 - passo(q_[..., 1] - q_[..., 0], 0.03, 0.11); C = lin("#3FBF74") + (lin("#8BE08A") - lin("#3FBF74")) * passo(0.42 - q_[..., 0], 0, 0.42)[..., None]; C = C * (1 - li[..., None]) + lin("#1F7F58") * li[..., None]; w = passo(0.10 - P[..., 2], 0, 0.06)[..., None]; B.poe(P, C * (1 - w) + lin("#FFE3A0") * w)
    a = np.linspace(0, 2 * np.pi, 33); B.poe(Tubo(np.stack([1.02 * np.sin(a), 0.05 + 1.20 * np.cos(a), np.full(33, 0.06)], 1), 0.095, 60, 12, 0).P, "#F2C15A")
    for s in (-1, 1):                                            # nadadeiras: as da frente batem como asas
        o = A(0.72 * s, -0.72, 0.0); p = A(2.05 * s, 0.30 - 0.30 * q2, 0.78 * q); m = (o + p) / 2 + A(0.18 * s, -0.42, 0.10 * q2); T = Tubo([o, m, p], [0.20, 0.34, 0.27, 0.08], 26, 20, 6, A(0, 0, 1), 0.26); B.poe(T.P, PE)
        for j, (u, g) in enumerate(((0.30, 70), (0.45, 100), (0.58, 75), (0.72, 95))):
            x, n = T.pele(u, g, 0.004); x, n, d = x[0], n[0], T.T[int(u * 25)] * 0.05; B.tinta(np.stack([x - d, x + d]), 0.15 - 0.02 * j, n, PE2, 0.18, 6, 10)
        o = A(0.60 * s, 0.92, 0.0); p = A(1.02 * s, 1.72, -0.28 * q); B.poe(Tubo([o, (o + p) / 2 + A(0.08 * s, 0, 0), p], [0.17, 0.24, 0.10], 16, 16, 5, A(0, 0, 1), 0.30).P, PE)
    B.poe(Tubo([(0, 1.15, 0.0), (0, 1.52, -0.04)], [0.12, 0.03], 8, 12, 4).P, PE); hc = A(0, -1.78, 0.34 + 0.05 * math.sin(f * 0.5)); B.poe(Tubo([(0, -0.90, 0.02), (0, -1.30, 0.10), hc + A(0, 0.20, -0.10)], [0.30, 0.27, 0.27], 14, 20, 5).P, PE)
    K = Cabeca(hc, e, (0.48, 0.56, 0.46)); B.poe(bola((0, 0, 0), K.r, 26, 38) @ K.M.T + K.c, PE); olhos(B, K, dict(e, abre=0.0), 0.23, 0.08, 0.10, 0.135, "#7A4A20"); a = np.linspace(-1, 1, 9); K.traco(B, np.stack([0.20 * a, -0.17 + 0.07 * a * a], 1), 0.036, h=0.006)
    for s in (-1, 1):
        K.mancha(B, G.oval(s * 0.33, -0.10, 0.065, 0.040, 16), "#FF9A8A", 0.004, 2)
    return K


# ---------------------------------------------------------------- baiacu (1 = raio do corpo)
_g = np.arange(130) + 0.5; ESPINHOS = np.stack([np.cos(_g * 2.39996) * np.sqrt(1 - (1 - 2 * _g / 130) ** 2), np.sin(_g * 2.39996) * np.sqrt(1 - (1 - 2 * _g / 130) ** 2), 1 - 2 * _g / 130], 1)


def baiacu(B, e=None, infla=0.0, t=0.0, bate=1.0):
    """peixe redondo que estufa: infla de 0 a 1 faz os espinhos saírem (o tamanho muda por fora, em quem chama)"""
    e = dict(NEUTRO, **(e or {})); e["t"] = t; r = A(1.0, 1.06 - 0.06 * infla, 0.86 + 0.14 * infla); K = Cabeca((0, 0, 0), e, r); P = bola((0, 0, 0), r, 44, 64); z = P[..., 2] / r[2]; C = lin("#FFB52E") + (lin("#FFF4D6") - lin("#FFB52E")) * passo(-z, -0.02, 0.42)[..., None]; d = uni(P)
    for v in ((0.62, 0.30, 0.80), (-0.55, 0.45, 0.78), (0.05, 0.85, 0.65), (0.90, 0.45, 0.28), (-0.92, 0.36, 0.30), (0.35, -0.32, 0.98), (-0.40, -0.22, 0.98), (0.42, 0.98, 0.22), (-0.45, 0.95, 0.20), (0.02, 0.20, 1.0)):
        w = passo(d @ uni(A(*v)), 0.965, 0.985)[..., None]; C = C * (1 - w) + lin("#D9742A") * w
    B.poe(P @ K.M.T + K.c, C); h = 0.05 + 0.30 * infla
    for v in ESPINHOS:                                           # espinhos (o rosto fica livre)
        if v[1] < -0.30 and abs(v[0]) < 0.74 and -0.72 < v[2] < 0.60:
            continue
        p = v * r; B.poe(pt(K, Tubo([p * 0.97, p * 1.0 + v * h * 0.5, p + v * h], [0.050 + 0.030 * infla, 0.034 + 0.016 * infla, 0.004], 6, 8, 2).P), "#FFF1C2" if v[2] < 0.1 else "#FFD36A", 0.018)
    for s in (-1, 1):                                            # barbatanas pequenas, batendo depressa
        q = math.sin(t * 15 * bate + s) * 0.34; B.poe(pt(K, nadadeira((0.90 * s, 0.10, -0.06), (1.42 * s, 0.30 + q * 0.5, 0.02 + q), [0.10, 0.22, 0.16], A(0, 0, 1), 0.20, 10, 14)), "#FF8A2B"); B.poe(pt(K, nadadeira((0, 0.92, 0), (0.18 * math.sin(t * 8), 1.52, 0.30 * s), [0.12, 0.22, 0.15], A(1, 0, 0), 0.22, 10, 14)), "#FF8A2B")
    rosto(B, K, 0.42, 0.06, 0.205, 0.245, "#2F8F6A", (0.12, 0.40, 0.085), -0.42, False)
    for s in (-1, 1):
        K.mancha(B, G.oval(s * 0.70, -0.32, 0.13, 0.085, 22), "#FF8F7A", 0.005, 3)
    return K


# ---------------------------------------------------------------- água-viva, gaivota, alga, coroa de água
def agua_viva(B, t=0.0, cor="#FF8FE0", cor2="#FFD9F6"):
    """1 = raio do guarda-chuva; abre e fecha devagar"""
    p = 0.5 + 0.5 * math.sin(t * 2.2); R = 0.82 + 0.20 * p; H = 0.92 - 0.16 * p; n, m = 14, 40; f = np.linspace(0.02, 1.0, n)[:, None] * 1.62; a = np.linspace(0, 2 * np.pi, m, endpoint=False)[None]; r = R * np.sin(f) * (1 + 0.05 * passo(f, 1.2, 1.6) * np.cos(8 * a)); P = np.stack([r * np.cos(a), r * np.sin(a), H * np.cos(f) * np.ones_like(a)], -1); u = passo(f, 0.2, 1.5)[..., None]; B.poe(P, lin(cor2) * (1 - u) + lin(cor) * u * np.ones((n, m, 1)), 0.03); B.poe(P[::-1] * A(0.93, 0.93, 0.80), cor, 0)
    for i in range(9):
        a = i * 0.698; x, y = 0.62 * R * math.cos(a), 0.62 * R * math.sin(a); q = [(x * (1 - 0.10 * j) + 0.12 * math.sin(t * 2.2 - j * 0.9 + i), y * (1 - 0.10 * j) + 0.12 * math.cos(t * 2.0 - j * 0.8 + i), -0.02 - 0.42 * j) for j in range(5)]; B.poe(Tubo(q, [0.055, 0.050, 0.030, 0.014], 20, 8, 3).P, cor2 if i % 3 else cor, 0.018)


def pousada(B, t=0.0):
    """gaivota em pé, de asas fechadas; pés em z = 0"""
    v = 14 * math.sin(t * 1.1) + 10 * math.sin(t * 2.7); M = giro(v, 0, 5 * math.sin(t * 1.9)); q = lambda P: np.asarray(P, float) @ M.T + A(0, -0.40, 0.92); B.poe(Tubo([(0, -0.38, 0.86), (0, -0.30, 0.52), (0, 0.10, 0.36), (0, 0.72, 0.42)], [0.13, 0.22, 0.24, 0.03], 24, 20, 6).P, "#FFFFFF", 0.022); B.poe(q(bola((0, 0, 0), 0.185, 16, 22)), "#FFFFFF", 0.022); B.poe(q(Tubo([(0, -0.14, -0.02), (0, -0.34, -0.03), (0, -0.44, -0.09)], [0.060, 0.050, 0.014], 10, 12, 3).P), "#FFA52B", 0.016)
    for s in (-1, 1):
        B.poe(q(bola((s * 0.115, -0.125, 0.045), 0.036, 8, 10)), "#1B0A48", 0, chapado=True); B.poe(Tubo([(s * 0.20, -0.16, 0.50), (s * 0.25, 0.20, 0.44), (s * 0.08, 0.86, 0.44)], [0.10, 0.17, 0.02], 18, 16, 5, A(s, 0, 0), 0.34).P, "#9FB0D2", 0.020); B.poe(Tubo([(s * 0.10, 0.0, 0.18), (s * 0.10, -0.02, 0.0)], 0.022, 5, 8, 2).P, "#FFA52B", 0.012); B.poe(Tubo([(s * 0.10, 0.03, 0.02), (s * 0.11, -0.16, 0.02)], [0.030, 0.055], 6, 10, 3, A(0, 0, 1), 0.35).P, "#FFA52B", 0.012)


def gaivota(B, f=0.0):
    """1 = comprimento do corpo; asas batendo na fase f"""
    B.poe(Tubo([(0, -0.52, 0.10), (0, -0.20, 0.02), (0, 0.25, 0.0), (0, 0.62, 0.06)], [0.10, 0.17, 0.15, 0.04], 18, 16, 5).P, "#FFFFFF", 0.022); B.poe(bola((0, -0.58, 0.16), 0.135, 14, 18), "#FFFFFF", 0.022); B.poe(Tubo([(0, -0.68, 0.15), (0, -0.90, 0.11)], [0.050, 0.012], 6, 10, 3).P, "#FFA52B", 0.016); z = 0.55 * math.sin(f)
    for s in (-1, 1):
        a, b, c = (s * 0.10, -0.12, 0.08), (s * 0.72, -0.20, 0.16 + z * 0.75), (s * 1.42, 0.16, 0.10 + z * 0.55); T = Tubo([a, b, c], [0.15, 0.20, 0.03], 18, 14, 4, A(0, 0, 1), 0.22); C = lin("#FFFFFF") + (lin("#8FA3C8") - lin("#FFFFFF")) * passo(np.linspace(0, 1, T.P.shape[0]), 0.62, 0.80)[:, None, None] * np.ones((1, T.P.shape[1], 1)); B.poe(T.P, C, 0.022); B.poe(bola((s * 0.085, -0.64, 0.20), 0.026, 6, 8), "#1B0A48", 0, chapado=True)


def alga(B, o, h, t, cor="#4FC46A", w=0.10, fase=0.0, m=9):
    """fita de alga que dança com a correnteza"""
    o = np.asarray(o, float); q = [o + A(0.16 * h * (j / m) ** 1.3 * math.sin(t * 1.25 + fase - j * 0.75), 0.10 * h * (j / m) ** 1.3 * math.cos(t * 0.95 + fase - j * 0.6), h * j / m) for j in range(m + 1)]; r = [w * (0.75 + 0.35 * math.sin(j * 1.9 + fase)) * (1 - (j / m) ** 4) + 0.004 for j in range(m + 1)]; a = fase * 1.7; B.poe(Tubo(q, r, 30, 10, 3, A(math.sin(a), math.cos(a), 0), 0.22).P, cor, 0.010)


def coroa(B, u, n=10, seed=2):
    """coroa de água do mergulho: u = segundos depois de bater; 1 = um metro"""
    g = np.random.default_rng(seed); m = 260; th = np.linspace(0, 2 * np.pi, m, endpoint=False); jit = 0.75 + 0.45 * g.random(n); c = (np.arange(n) + 0.30 * (g.random(n) - 0.5)) * 2 * np.pi / n; d = np.abs((th[:, None] - c[None] + np.pi) % (2 * np.pi) - np.pi); pico = (jit[None] * np.exp(-(d / 0.150) ** 2)).max(1)
    alt = max(0.02, 1.35 * (1 - ((u - 0.36) / 0.42) ** 2)) if u < 0.78 else 0.02; ra = 0.32 + 1.00 * u ** 0.7; k = np.linspace(0, 1, 16)[:, None]; H = alt * (0.36 + 0.78 * pico)[None]; curva = 0.50 * (0.45 + 0.75 * u); R = ra + curva * k ** 2.0 * (0.7 + 0.5 * pico)[None]
    f = lambda q: (np.stack([(R + q) * np.cos(th)[None], (R + q) * np.sin(th)[None], -0.06 + H * np.sin(k * 1.35) / math.sin(1.35)], -1)); e = 0.050 * (1 - k ** 3) + 0.020; C = lin("#2FA8DE") + (lin("#9BEBFA") - lin("#2FA8DE")) * passo(k, 0.05, 0.62)[..., None]; w = passo(k + 0.10 * pico[None], 0.70, 0.98)[..., None]; C = (C * (1 - w) + lin("#FFFFFF") * w) * np.ones((1, m, 1)); B.poe(np.concatenate([f(e), f(-e)[::-1]]), np.concatenate([C, C[::-1]]), 0.016)
    for i in range(n):                                           # uma gota na ponta de cada bico
        z = alt * (0.36 + 0.78 * jit[i]); r = ra + curva * (0.7 + 0.5 * jit[i]); q = A(math.cos(c[i]), math.sin(c[i]), 0) * (r + 0.05) + A(0, 0, z + 0.02); B.poe(bola(q, 0.055 + 0.035 * jit[i], 12, 14), "#E9FBFF", 0.016)


# ---------------------------------------------------------------- vara de pescar (em metros, no mundo)
def vara(B, mao, ponta, boia, curva=0.0, solta=False):
    """vara do punho até a ponta (curva = quanto a ponta desce), linha e boia"""
    a, b = np.asarray(mao, float), np.asarray(ponta, float); d = uni(b - a); q = [a - d * 0.22, a + d * 0.10] + [a + (b - a) * u - A(0, 0, curva * u ** 2.6) for u in (0.3, 0.5, 0.7, 0.85, 1.0)]; T = Tubo(q, [0.022, 0.020, 0.014, 0.010, 0.006], 40, 12, 4); B.poe(T.P, "#C9763A", 0.008); B.poe(Tubo(q[:2], [0.030, 0.028], 6, 14, 3).P, "#4A3B78", 0.008); c = a + d * 0.13 - A(0, 0, 0.045); B.poe(Tubo([c - A(0.028, 0, 0), c + A(0.028, 0, 0)], 0.040, 6, 18, 3).P, "#F0503F", 0.008); fim = T.C[-1]
    if boia is None:
        return fim
    p = np.asarray(boia, float); m = (fim + p) / 2 - A(0, 0, 0.0 if solta else 0.22 * max(0.0, 1 - curva * 2.2)); B.poe(Tubo([fim, m, p + A(0, 0, 0.12)], 0.0045, 26, 6, 0).P, "#FFFFFF", 0.004, chapado=True); P = bola(p, (0.062, 0.062, 0.070), 14, 18); C = np.where((P[..., 2] > p[2] + 0.004)[..., None], lin("#F0403A"), lin("#FFFFFF")); B.poe(P, C, 0.008); B.poe(Tubo([p + A(0, 0, 0.06), p + A(0, 0, 0.13)], 0.010, 5, 8, 2).P, "#FFD23A", 0.006); return fim


# ---------------------------------------------------------------- o olho gigante (1 = raio do olho)
def olhao(B, abre=1.0, gx=0.0, gy=0.0, pupila=0.5, t=0.0, pal=("#5A4BB0", "#8C7BE0", "#1B2A78"), leve=False):
    """olho de monstro com pálpebras grossas; abre de 0 a 1; pupila = largura da fenda; gx, gy = para onde olha"""
    M = giro(gx * 26, gy * 20); n, m = (34, 56) if leve else (64, 96); f = (np.linspace(0, 1, n) ** 0.85)[:, None] * (1.32 if leve else 2.0); a = np.linspace(0, 2 * np.pi, m, endpoint=False)[None]; D = np.stack([np.sin(f) * np.cos(a), -np.cos(f) * np.ones_like(a), np.sin(f) * np.sin(a)], -1); u, v = D[..., 0], D[..., 2]; r = f * np.ones_like(a)
    raia = 0.5 + 0.5 * np.sin(a * 21 + 2.2 * np.sin(a * 5)) * np.ones_like(f); ir = passo(r, 0.16, 0.74); C = lin("#FFF06A") + (lin("#FF8A1E") - lin("#FFF06A")) * passo(ir + 0.22 * (raia - 0.5), 0.10, 0.62)[..., None]; w = passo(ir + 0.12 * (raia - 0.5), 0.62, 0.98)[..., None]; C = C * (1 - w) + lin("#B8330E") * w; w = passo(r, 0.735, 0.765)[..., None]; C = C * (1 - w) + lin("#3A0F2E") * w; w = passo(r, 0.80, 0.84)[..., None]; bra = lin("#FFF3CF") * (1 - 0.35 * passo(r, 0.9, 1.5))[..., None]; ve = passo(np.abs(np.sin(a * 6.5 + 1.8 * np.sin(r * 5 + a * 2))) * np.ones_like(f), 0.975, 0.995)[..., None] * 0.7; bra = bra * (1 - ve) + lin("#E0523A") * ve; C = C * (1 - w) + bra * w
    if leve:                                                     # o globo encolhe onde a pálpebra cobre, para nunca atravessar
        W_ = D @ M.T; q = np.where(W_[..., 2] > 0, 0.86, 0.74) * abre; W_ = W_ * (1 - 0.24 * passo(np.abs(W_[..., 2]) - q, 0.03, 0.30))[..., None]
    B.poe(W_ if leve else D @ M.T, C, 0, chapado=True); lw = 0.070 + 0.25 * pupila; h_ = np.linspace(-1, 1, 41)[:, None]; la = np.linspace(-1, 1, 11)[None]
    for q, c, h in ((1.22, "#7A1F12", 1.006), (1.0, "#12062A", 1.010)):       # fenda: borda queimada e o preto
        if leve and abre < 0.10:
            continue
        U, V = la * (lw * q + 0.012 * (q > 1)) * (1 - np.abs(h_) ** 2.1), h_ * (min(0.57, 0.62 * abre) if leve else 0.57) * (1 + 0.05 * (q > 1)) * np.ones_like(la); B.poe(np.stack([U, -np.sqrt(np.maximum(0, 1 - U * U - V * V)), V], -1) @ M.T * h, c, 0, chapado=True)
    for (x, z, q) in ((-0.30, 0.36, 0.115), (0.24, -0.20, 0.050)):
        d = uni(A(x, -1, z)); T = np.stack([np.cross(d, A(0, 0, 1)), np.cross(d, A(1, 0, 0))], 0); th = np.linspace(0, 2 * np.pi, 24, endpoint=False); ro = np.linspace(0, 1, 4)[:, None]; P = d * 1.012 + (ro * np.cos(th))[..., None] * uni(T[0]) * q + (ro * np.sin(th))[..., None] * uni(T[1]) * q * 1.25; B.poe(P, "#FFFFFF", 0, chapado=True)
    PE, PE2 = lin(pal[0]), lin(pal[1]); s_ = 1 - abre
    for s in (1, -1):                                            # pálpebras: cascas que se encontram nos cantos, em forma de amêndoa
        h = (0.86 if s > 0 else 0.74) * abre * s - 0.07 * s_; az = np.linspace(-1, 1, 72) * math.radians(104); x = np.minimum(np.abs(np.sin(az)), 1) + (np.abs(az) > math.pi / 2) * 2; b = np.zeros(72)
        for _ in range(8):
            b = np.arcsin(np.clip(h * np.maximum(0, 1 - (np.cos(b) * x / 0.99) ** 2), -0.98, 0.98))
        b = b[None]; el = np.linspace(0, 1, 26)[:, None]; E = b + (s * math.radians(84 if leve else 112) - b) * el; R_ = 1.075 + 0.10 * np.exp(-el * 9) + 0.030 * np.sin(E * 9 + 0.6 * np.sin(az * 6)[None]) * (1 - np.exp(-el * 6)); R_ = R_ - (0.16 * passo(el, 0.35, 1.0) if leve else 0); P = np.stack([R_ * np.cos(E) * np.sin(az)[None], -R_ * np.cos(E) * np.cos(az)[None], R_ * np.sin(E)], -1); w = np.exp(-el * 4.2)[..., None]; w2 = passo(el, 0.18, 0.75)[..., None]; B.poe(P if s > 0 else P[::-1], (PE * (1 - w) + PE2 * w) * (1 - w2) + lin(pal[2]) * w2 * np.ones((26, 72, 1)), 0.020); L = np.stack([1.10 * np.cos(b[0]) * np.sin(az), -1.10 * np.cos(b[0]) * np.cos(az), 1.10 * np.sin(b[0])], -1); B.poe(Tubo(L[6:-6:4], [0.03, 0.070, 0.082, 0.070, 0.03], 64, 12, 5).P, "#3B2C86", 0.022)
