"""Os outros personagens do EP08, no mesmo traço do personagem principal (blender/boneco.py).

  pessoa(B, FICHAS["amigo"], pose, expressao, t)   crianças e adultos, a partir de uma ficha de aparência
  cachorro, gato, estrela, botao...                bichos, a estrela e os botões de like e de inscrição
Medidas em raios de cabeça; olham para -Y; pés em z = 0. Braços são descritos a partir do ombro, então a mesma pose serve para todos.
"""
import math
import numpy as np
import boneco as G
from boneco import A, Corpo, Tubo, bola, braco, fio, giro, lin, mao, mix, passo, punho, rosto, sapato, uni, Cabeca, LINHA, NEUTRO, TINTA

BRANCA, CLARA, BEGE, MORENA, PARDA, NEGRA = "#FFFFFF", "#FFE3D0", "#F6CBA6", "#D79A6C", "#B9784E", "#7D4A34"
OMBRO = dict(ele=A(0.58, 0.06, 3.04), crianca=A(0.52, 0.03, 3.06), adulto=A(0.57, 0.0, 3.76), mae=A(0.56, 0.0, 3.76))


# ---------------------------------------------------------------- cabelos (K = cabeça; u para a direita, v para cima)
def pt(K, p):
    return np.asarray(p, float) @ K.M.T + K.c


def calota(B, K, cor, cor2, lim, esp=0.085, n=24, m=76, brilho=0.8):
    """cabelo rente à cabeça; lim = ((nuca -1 ... testa 1), (até que ângulo desce, em graus a partir do topo))"""
    th = np.linspace(0, 2 * np.pi, m, endpoint=False); fr = np.cos(th + np.pi / 2); L = np.radians(np.interp(fr, *lim)); k = np.linspace(0, 1, n)[:, None]; f = k * L[None]; r = 1 + esp * (1 - k ** 7) + 0.004
    P = np.stack([np.sin(f) * np.cos(th) * K.r[0] * r, np.sin(f) * np.sin(th) * K.r[1] * r, np.cos(f) * K.r[2] * r], -1); g = passo(np.cos(f - 0.55), 0.955, 1.0) * passo(fr, -0.2, 0.4); B.poe(pt(K, P), lin(cor) + (lin(cor2) - lin(cor)) * (g * brilho)[..., None])


def mecha(B, K, uv, r, cor, h=0.05, n=20, m=12, achata=0.62, linha=0.024):
    """mecha de franja deitada na testa"""
    uv = fio(np.asarray(uv, float), n); p, nn = K.em(uv[:, 0], uv[:, 1], h); B.poe(Tubo(p, r, n, m, 5, nn, achata).P, cor, linha)


def bolas(B, K, L, cor, cor2=None):
    """cachos: bolinhas (x, y, z, raio) em volta da cabeça"""
    for i, (x, y, z, r) in enumerate(L):
        B.poe(pt(K, bola((x, y, z), r, 14, 20)), cor if not cor2 or i % 3 else cor2)


CURTO = ((-1, -0.3, 0.15, 0.5, 0.8, 1.0), (116, 104, 88, 74, 52, 44))
LIMPO = ((-1, -0.35, 0.10, 0.45, 0.72, 0.93, 1.0), (132, 128, 118, 96, 66, 50, 44))
CHANEL = ((-1, -0.2, 0.18, 0.42, 0.62, 0.85, 1.0), (134, 132, 124, 98, 64, 48, 44))


def cab_curto(B, K, c, c2, lado=1, **k):
    calota(B, K, c, c2, CURTO, 0.10)
    for i, (u0, u1, v1, r) in enumerate(((-0.62, -0.86, 0.22, 0.13), (-0.34, -0.56, 0.36, 0.15), (-0.02, -0.18, 0.40, 0.16), (0.30, 0.26, 0.42, 0.15), (0.58, 0.66, 0.32, 0.13))):
        mecha(B, K, [(lado * u0 * 0.7, 0.82), (lado * (u0 + u1) / 2, 0.66), (lado * u1, v1)], [r, r * 1.05, r * 0.30], c, 0.06)


def cab_espetado(B, K, c, c2, **k):
    calota(B, K, c, c2, CURTO, 0.09)
    for i in range(7):
        a = -0.95 + 0.317 * i; p = [(math.sin(a) * 0.72, -0.40, math.cos(a) * 0.86), (math.sin(a) * 0.92, -0.46, math.cos(a) * 1.10), (math.sin(a) * 1.02 + 0.10, -0.42, math.cos(a) * 1.30 + 0.04)]; B.poe(Tubo(pt(K, p), [0.21, 0.16, 0.025], 14, 16, 4).P, c)
    for i in range(5):
        a = -0.8 + 0.4 * i; p = [(math.sin(a) * 0.70, 0.20, math.cos(a) * 0.88), (math.sin(a) * 0.86, 0.26, math.cos(a) * 1.12), (math.sin(a) * 0.98 + 0.12, 0.34, math.cos(a) * 1.30)]; B.poe(Tubo(pt(K, p), [0.22, 0.17, 0.03], 14, 16, 4).P, c)


def cab_cacheado(B, K, c, c2, vol=1.0, **k):
    calota(B, K, c, c2, ((-1, -0.3, 0.15, 0.5, 0.8, 1.0), (118, 108, 92, 70, 50, 42)), 0.08); g = np.random.default_rng(5); L = []
    for a, q, r in [(0, 0, 0.36)] + [(i * 60 + 20, 34, 0.33) for i in range(6)] + [(i * 36, 64, 0.29) for i in range(10)] + [(i * 30 + 15, 92, 0.26) for i in range(12) if abs(((i * 30 + 15) - 270 + 180) % 360 - 180) > 52]:
        f, t = math.radians(q), math.radians(a); d = 1.02 + 0.05 * g.random(); L.append((math.sin(f) * math.cos(t) * d, math.sin(f) * math.sin(t) * d, math.cos(f) * d + 0.04, r * vol))
    bolas(B, K, L, c, c2)


def cab_maria(B, K, c, c2, t=0.0, bal=0.0, laco="#FF5D7E", **k):
    """duas marias-chiquinhas"""
    calota(B, K, c, c2, LIMPO)
    for s in (-1, 1):
        w = 0.10 * math.sin(t * 5 + s) * bal; B.poe(pt(K, bola((s * 0.98, 0.10, 0.42), 0.15, 12, 18)), laco); B.poe(Tubo(pt(K, [(s * 1.02, 0.10, 0.42), (s * 1.34, 0.12, 0.40 + w), (s * (1.46 + w), 0.12, 0.02), (s * (1.36 + w), 0.10, -0.36)]), [0.13, 0.27, 0.27, 0.06], 22, 18, 5).P, c); mecha(B, K, [(s * 0.04, 0.86), (s * 0.34, 0.62), (s * 0.72, 0.30)], [0.10, 0.15, 0.05], c)


def cab_longo(B, K, c, c2, t=0.0, bal=0.0, franja=True, comp=1.0, **k):
    calota(B, K, c, c2, CHANEL, 0.11); B.poe(Tubo(pt(K, [(0, 0.55, 0.55), (0, 0.92, 0.0), (0.04 * math.sin(t * 2), 0.86, -0.75 * comp), (0.05 * math.sin(t * 2), 0.80, -1.35 * comp)]), [0.62, 0.72, 0.66, 0.30], 20, 26, 6, A(0, 1, 0) @ K.M.T, 0.55).P, c)
    for s in (-1, 1):
        w = 0.05 * math.sin(t * 2.4 + s) + 0.05 * bal * s; B.poe(Tubo(pt(K, [(s * 0.84, -0.40, 0.46), (s * 1.02, -0.30, 0.0), (s * (1.02 + w), -0.24, -0.60 * comp), (s * (0.90 + w), -0.22, -1.08 * comp)]), [0.15, 0.21, 0.20, 0.05], 24, 16, 5).P, c)
    for u0, u1, v1, r in ((-0.10, -0.52, 0.40, 0.15), (0.10, 0.30, 0.46, 0.15), (0.24, 0.74, 0.30, 0.13)) if franja else ():
        mecha(B, K, [(u0, 0.86), ((u0 + u1) / 2, 0.68), (u1, v1)], [r, r * 1.05, r * 0.3], c)


def cab_rabo(B, K, c, c2, t=0.0, bal=0.0, laco="#2BB7A9", **k):
    calota(B, K, c, c2, LIMPO); w = 0.12 * math.sin(t * 5) * bal; B.poe(pt(K, bola((0, 0.88, 0.62), 0.17, 12, 18)), laco); B.poe(Tubo(pt(K, [(0, 0.94, 0.64), (w, 1.36, 0.62), (w * 1.6, 1.52, 0.10), (w * 2, 1.40, -0.50)]), [0.16, 0.30, 0.28, 0.05], 22, 18, 5).P, c); mecha(B, K, [(-0.05, 0.86), (-0.40, 0.62), (-0.76, 0.28)], [0.10, 0.15, 0.04], c); mecha(B, K, [(0.02, 0.86), (0.34, 0.66), (0.70, 0.34)], [0.10, 0.14, 0.04], c)


def cab_chanel(B, K, c, c2, **k):
    calota(B, K, c, c2, CHANEL, 0.13)
    for i in range(7):
        u = -0.66 + 0.22 * i; mecha(B, K, [(u * 0.5, 0.86), (u * 0.85, 0.66), (u, 0.36 - 0.10 * abs(u))], [0.11, 0.14, 0.09], c)
    for s in (-1, 1):
        B.poe(Tubo(pt(K, [(s * 0.86, -0.30, 0.40), (s * 1.02, -0.22, -0.05), (s * 0.98, -0.30, -0.52)]), [0.17, 0.22, 0.12], 16, 16, 5).P, c)


def cab_coque(B, K, c, c2, alto=0.0, r=0.42, laco=None, **k):
    calota(B, K, c, c2, LIMPO); o = A(0, 0.22, 1.22 + alto); B.poe(pt(K, bola(o, (r * 1.08, r, r * 0.94), 20, 30)), lin(c))
    for j, (r0, z) in enumerate(((0.92, -0.18), (0.80, 0.42))):
        a = np.linspace(-2.9, 0.1, 9) + j * 0.5; q = uni(np.stack([np.cos(a) * r0, np.sin(a) * r0, z + 0.2 * np.sin(a * 1.5)], 1)) * r * 1.03; B.tinta(pt(K, q + o), [0.012, 0.030, 0.030, 0.012], q @ K.M.T, mix(c, "#1B0A48", 0.55), n=18, m=6, cap=2)
    if laco:
        B.poe(pt(K, bola(o - A(0, 0, r * 0.82), (r * 0.72, r * 0.72, 0.10), 10, 26)), laco)
    for s in (-1, 1):
        mecha(B, K, [(s * 0.04, 0.86), (s * 0.40, 0.66), (s * 0.80, 0.26)], [0.08, 0.14, 0.05], c)


def cab_careca(B, K, c, c2, **k):
    """só em volta: orelhas e nuca"""
    for s in (-1, 1):
        for y, z, r in ((-0.12, -0.02, 0.17), (0.18, 0.02, 0.21), (0.46, -0.02, 0.22), (0.74, -0.06, 0.22)):
            q = math.sqrt(max(0.0, 1 - y * y - z * z)); B.poe(pt(K, bola((s * q, y, z), r, 12, 16)), c)


def bone(B, K, cor, cor2, **k):
    """boné com aba"""
    calota(B, K, cor, mix(cor, "#FFFFFF", 0.35), ((-1, 0, 1), (90, 74, 56)), 0.13); a = np.linspace(-1, 1, 11) * 1.12; f = [(math.sin(x) * 0.98, -math.cos(x) * 0.93, 0.50 + 0.02 * math.cos(x)) for x in a]; P = []
    for q in np.linspace(0, 1, 7):
        P.append([(x * (1 + 0.06 * q), y - 0.52 * q * math.cos(b) ** 0.6 if abs(b) < 1.5 else y, z - 0.13 * q ** 2 + 0.03 * q) for (x, y, z), b in zip(f, a)])
    P = np.array(P, float); cima = P + A(0, 0, 0.045); B.poe(pt(K, np.concatenate([P, cima[:, ::-1]], 1)), cor2); B.poe(pt(K, bola((0, 0, 1.16), 0.08, 8, 12)), cor2); p, n = K.em(np.linspace(-0.16, 0.16, 3), np.full(3, 0.80), 0.16); B.tinta(p, [0.10, 0.24, 0.10], n, "#FFE9A8", n=10, m=10)


def touca(B, K, cor, cor2, **k):
    """touca fofa de cozinheira"""
    calota(B, K, cor, "#FFFFFF", ((-1, 0, 1), (92, 80, 58)), 0.10); B.poe(pt(K, bola((0, 0.06, 0.92), (0.96, 0.92, 0.52), 20, 40)), cor); a = np.linspace(0, 2 * np.pi, 41); p = np.stack([np.cos(a) * 0.93, np.sin(a) * 0.90 + 0.02, 0.58 + 0.10 * np.sin(-a)], 1); B.poe(Tubo(pt(K, p), 0.085, 60, 12, 0).P, cor2)


def chapeu_papel(B, K, cor, cor2, **k):
    """chapeuzinho de sorveteiro"""
    c = Corpo([(0.62, 0.62, 0.50, 0, 0), (0.80, 0.64, 0.50, 0, 0), (1.06, 0.66, 0.42, 0, 0), (1.34, 0.64, 0.22, 0, 0)], 16, 44, 2.2, 3); B.poe(pt(K, c.P), cor); f = Corpo([(0.60, 0.65, 0.53, 0, 0), (0.70, 0.67, 0.54, 0, 0), (0.86, 0.67, 0.53, 0, 0)], 8, 44, 2.2, 2); B.poe(pt(K, f.P), cor2)


def oculos(B, K, cor="#5A3BC4", sobe=0.0, r=0.27, lente="#E9F6FF"):
    """óculos redondos; sobe = 1 põe na testa"""
    v = -0.16 + 0.80 * sobe; h = 0.09
    for s in (-1, 1):
        a = np.linspace(0, 2 * np.pi, 25); u, z = s * 0.37 + r * np.cos(a), v + r * np.sin(a); p, n = K.em(u, z, h); B.poe(Tubo(p, 0.036, 40, 10, 0, n).P, cor, 0.014)
        if sobe > 0.5:
            K.mancha(B, np.stack([s * 0.37 + r * 0.92 * np.cos(a[:-1]), v + r * 0.92 * np.sin(a[:-1])], 1), lente, 0.075, 4, chapado=True)
        p, n = K.em(np.array([s * (0.37 + r), s * 0.86, s * 0.97]), np.array([v + 0.02, v + 0.05, v + 0.02]), 0.07); B.poe(Tubo(p, 0.030, 12, 8, 3, n).P, cor, 0.012)
    p, n = K.em(np.array([-0.37 + r, 0, 0.37 - r]), np.array([v, v + 0.05, v]), h + 0.01); B.poe(Tubo(p, 0.034, 10, 8, 3, n).P, cor, 0.012)


def bigode(B, K, cor, k=1.0):
    for s in (-1, 1):
        p, n = K.em(np.array([0.0, s * 0.17, s * 0.36, s * 0.50]) * k, np.array([-0.435, -0.40, -0.44, -0.36]), 0.045); B.poe(Tubo(p, [0.085, 0.115, 0.080, 0.018], 18, 12, 5, n, 0.8).P, cor, 0.022)


def orelhas(B, K, cor):
    for s in (-1, 1):
        B.poe(pt(K, bola((s * 1.0, 0.04, -0.14), (0.12, 0.11, 0.17), 12, 16)), cor, pele=True)


def nariz(B, K, cor, r=0.075):
    p, _ = K.em(0.0, -0.36, 0.02); B.poe(bola(p, r, 10, 14), mix(cor, "#E0506A", 0.20), 0.018, pele=True)


# ---------------------------------------------------------------- poses
# braço = (cotovelo a partir do ombro, pulso a partir do ombro, mão, palma, para onde a mão aponta); x positivo = para fora
BR = dict(
    baixo=((0.44, -0.04, -0.64), (0.44, -0.24, -1.26), "solta", None, None),
    solto=((0.40, 0.02, -0.68), (0.40, -0.14, -1.32), "solta", None, None),
    cintura=((0.88, 0.12, -0.62), (0.34, -0.40, -1.02), "punho", None, None),
    aponta=((0.42, -0.62, -0.30), (0.50, -1.36, 0.02), "aponta", (0, 0, -1), None),
    apontalado=((0.72, -0.10, -0.24), (1.42, -0.36, 0.10), "aponta", (0, -0.4, -1), None),
    apontacima=((0.60, -0.20, 0.10), (0.66, -0.42, 0.92), "aponta", (0, -1, 0), None),
    acena=((0.70, -0.12, -0.02), (0.92, -0.36, 0.76), "aberta", (0, -1, 0), None),
    cima=((0.66, 0.0, 0.42), (0.86, -0.10, 1.26), "aberta", (0, -1, 0), None),
    vitoria=((0.70, 0.0, 0.36), (0.80, -0.10, 1.22), "punho", (0, -1, 0), None),
    boca=((0.40, -0.62, -0.36), (-0.18, -1.12, 0.56), "aberta", (0, 1, 0), (-0.55, -0.05, 0.85)),
    rosto=((0.42, -0.70, 0.10), (-0.10, -1.16, 0.86), "aberta", (0, 1, 0), (-0.30, 0.0, 1.0)),
    bochecha=((0.52, -0.62, -0.02), (0.36, -0.94, 0.74), "aberta", (-0.35, 1, 0), (-0.15, 0.05, 1)),
    barriga=((0.50, -0.20, -0.66), (-0.16, -0.72, -1.00), "solta", (-0.3, 1, 0), (-1, -0.12, 0.1)),
    bandeja=((0.44, -0.22, -0.72), (0.20, -0.98, -0.72), "segura", (-0.2, 0, 1), (-0.1, -1, 0.05)),
    segura=((0.46, -0.34, -0.64), (0.14, -1.02, -0.42), "segura", (-1, -0.1, 0.15), (-0.1, -1, 0.25)),
    mostra=((0.44, -0.50, -0.40), (0.30, -1.22, 0.10), "segura", (-0.6, -0.5, 0.2), (-0.1, -0.7, 0.8)),
    coracao=((0.46, -0.38, -0.56), (-0.34, -0.72, -0.34), "aberta", (0, 1, 0), (-1, -0.05, 0.22)),
    queixo=((0.30, -0.66, -0.52), (-0.24, -1.00, 0.24), "punho", (-0.4, 1, 0), (-0.3, 0.1, 1)),
    soco0=((0.62, 0.62, -0.20), (0.52, -0.05, -0.02), "punho", (0, 0, -1), (-0.1, -1, 0)),
    soco1=((0.24, -0.66, 0.02), (-0.02, -1.50, 0.10), "punho", (0, 0, -1), (-0.1, -1, 0)),
    guarda=((0.44, -0.44, -0.40), (0.16, -0.94, 0.12), "punho", (-0.6, 0.6, 0), (-0.2, -0.4, 1)),
    abraco=((0.42, -0.58, -0.20), (-0.02, -1.24, -0.10), "aberta", (-0.3, 1, 0), (-0.85, -0.5, 0.1)),
    aberto=((0.78, -0.24, -0.22), (1.42, -0.62, 0.02), "aberta", (-0.3, -1, 0.1), None),
    ombros=((0.56, -0.12, -0.60), (1.02, -0.52, -0.28), "aberta", (0, -0.25, 1), (0.75, -0.55, 0.15)),
    coca=((0.92, 0.06, 0.40), (0.72, 0.10, 1.32), "solta", (-1, 0, 0.1), (-0.55, 0.0, 0.85)),
    assobio=((0.40, -0.66, -0.36), (-0.34, -1.12, 0.62), "aponta", (0, 1, 0), (-0.55, 0.15, 0.55)),
    costas=((0.44, 0.34, -0.60), (-0.08, 0.56, -1.02), "solta", (0, -1, 0), None),
    pede=((0.44, -0.42, -0.58), (0.36, -1.12, -0.36), "aberta", (0, 0, 1), (0, -1, 0.1)),
    reza=((0.40, -0.48, -0.52), (-0.36, -0.92, 0.02), "aberta", (-1, 0, 0), (-0.1, -0.1, 1)),
    olhamao=((0.44, -0.52, -0.52), (0.08, -1.06, 0.20), "aberta", (0.1, 1, 0.15), (-0.12, -0.05, 1)),
    corre_f=((0.42, -0.62, -0.50), (0.22, -1.22, -0.06), "punho", None, None),
    corre_t=((0.42, 0.64, -0.40), (0.30, 0.42, -1.02), "punho", None, None),
    asa=((0.90, 0.10, 0.10), (1.52, 0.02, 0.30), "aberta", (0, 0, -1), None),
    caneta=((0.44, -0.40, -0.62), (0.10, -1.06, -0.46), "segura", (-0.4, -0.2, -1), (-0.3, -1, -0.15)),
    telefone=((0.62, -0.42, -0.10), (0.52, -0.52, 0.80), "segura", (-1, 0, 0), (-0.35, -0.12, 1)),
    mesa=((0.52, -0.52, -0.62), (0.10, -1.20, -0.72), "solta", (0, 0, -1), (-0.6, -1, 0)),
    boina=((0.62, -0.50, 0.24), (0.34, -0.86, 1.06), "solta", (-0.3, 0.8, -0.3), (-0.5, 0.1, 0.9)),
)
PE = lambda py=0.0, pz=0.0: (py, pz)
SENTADO = lambda alt=1.60, abre=0.44, frente=1.05: tuple(dict(j=(s * abre, -frente, alt), p=(s * (abre + 0.01), -frente - 0.05, 0.0), a=0) for s in (-1, 1))
PENDURADO = lambda alt=1.60, f=0.0: tuple(dict(j=(s * 0.42, -1.00, alt), p=(s * 0.43, -1.12 - 0.40 * math.sin(f + (0.9 if s > 0 else 0)), alt - 1.32), a=18 * math.sin(f + (0.9 if s > 0 else 0))) for s in (-1, 1))


def anda(f, a=0.42, h=0.24):
    """pernas do andar na fase f"""
    return tuple((a * math.cos(f + q), h * max(0.0, -math.sin(f + q))) for q in (0.0, math.pi))


def corre_pernas(f, a=0.86, h=0.62):
    """pernas da corrida: joelho dobra na frente e atrás"""
    o = []
    for s, q in ((-1, 0.0), (1, math.pi)):
        c, d = math.cos(f + q), math.sin(f + q); y, z = a * c, h * max(0.0, -d) + 0.10 * max(0, c); jy = -0.10 - 0.52 * max(0.0, -d) - 0.18 * max(0, -c) + 0.22 * max(0, c); o.append(dict(j=(s * 0.40, jy, 1.00 + 0.26 * max(0, -d)), p=(s * 0.42, y, z), a=-46 * max(0, c) + 14 * max(0, -c) * (d > -0.3) - 26 * max(0, -d) * (c > 0), g=5 * s))
    return tuple(o)


def corre_bracos(f):
    """braços da corrida, ao contrário das pernas"""
    u = 0.5 + 0.5 * math.cos(f); return mistura_b(BR["corre_t"], BR["corre_f"], u), mistura_b(BR["corre_f"], BR["corre_t"], u)


def mistura_b(a, b, u):
    """mistura dois braços"""
    v = lambda x, y, z: None if x is None and y is None else tuple(uni(A(*(x if x is not None else z)) * (1 - u) + A(*(y if y is not None else z)) * u + 1e-4)); d = lambda q: uni(A(*q[1]) - A(*q[0])); da, db = (d(q) if q[4] is None else q[4] for q in (a, b))
    pa, pb = (q[3] if q[3] is not None else (-1.0, 0.35, 0.0) for q in (a, b))
    return (tuple(A(*a[0]) + (A(*b[0]) - A(*a[0])) * u), tuple(A(*a[1]) + (A(*b[1]) - A(*a[1])) * u), a[2] if u < 0.5 else b[2], v(pa, pb, pa), v(da, db, da))


# ---------------------------------------------------------------- expressões (só o que muda da neutra)
EX = dict(
    neutro=dict(boca_c=0.25), calmo=dict(palp=0.18, boca_c=0.35), sorri=dict(boca_c=0.9, boca_w=0.16, sy_e=0.25, sy_d=0.25), feliz=dict(boca_c=1.0, boca_w=0.18, feliz=1.0, sy_e=0.4, sy_d=0.4),
    alegre=dict(boca_c=0.7, boca_w=0.18, abre=0.15, sy_e=0.5, sy_d=0.5, olho=1.04), ri=dict(feliz=1.0, boca_c=0.7, boca_w=0.20, abre=0.20, sy_e=0.55, sy_d=0.55, pitch=10), rimuito=dict(feliz=1.0, boca_c=0.7, boca_w=0.22, abre=0.27, sy_e=0.7, sy_d=0.7, pitch=16),
    triste=dict(palp=0.16, palp_ang=-9, sa_e=17, sa_d=17, sy_e=0.15, sy_d=0.15, boca_c=-0.8, boca_w=0.11, pitch=-8, agua=0.4), arrasado=dict(palp=0.34, palp_ang=-10, sa_e=20, sa_d=20, boca_c=-1.0, boca_w=0.11, pitch=-18, agua=0.8, treme=0.5),
    chora=dict(palp=0.14, palp_ang=-10, sa_e=21, sa_d=21, sy_e=0.25, sy_d=0.25, boca_c=-1.0, boca_w=0.12, treme=1.0, agua=1.0), chorafeliz=dict(feliz=1.0, sa_e=16, sa_d=16, sy_e=0.45, sy_d=0.45, boca_c=0.9, boca_w=0.17, abre=0.10, agua=1.0),
    susto=dict(olho=1.20, sy_e=1.05, sy_d=1.05, sa_e=7, sa_d=7, abre=0.15, redonda=1.0, boca_w=0.115, boca_c=-0.3), pasmo=dict(olho=1.12, sy_e=0.8, sy_d=0.8, abre=0.06, redonda=1.0, boca_w=0.09, boca_c=-0.3), medo=dict(olho=1.10, sy_e=0.6, sy_d=0.6, sa_e=18, sa_d=18, boca_c=-0.6, boca_w=0.13, treme=1.0),
    duvida=dict(sy_e=0.85, sy_d=-0.20, sa_e=5, sa_d=-10, boca_w=0.09, boca_c=-0.3, torta=0.3, rol=-6), bravo=dict(sa_e=-17, sa_d=-17, sy_e=-0.35, sy_d=-0.35, palp=0.16, palp_ang=12, boca_c=-0.7, boca_w=0.13), firme=dict(sa_e=-12, sa_d=-12, sy_e=-0.15, sy_d=-0.15, palp=0.10, palp_ang=8, boca_c=-0.1, boca_w=0.11),
    malandro=dict(palp=0.42, palp_ang=4, sa_e=-6, sa_d=-2, sy_e=-0.05, sy_d=0.45, boca_w=0.14, boca_c=0.9, torta=0.45, boca_x=0.05, rol=4), sono=dict(palp=0.55, boca_w=0.09, boca_c=-0.2, pitch=-5), cansado=dict(palp=0.45, palp_ang=-6, sa_e=9, sa_d=9, boca_c=-0.5, boca_w=0.10, pitch=-6),
    pensa=dict(gx=0.8, gy=0.8, sy_e=0.5, sy_d=0.1, boca_w=0.08, boca_c=-0.2, torta=0.3, yaw=8, pitch=6), carinho=dict(palp=0.22, palp_ang=-5, sa_e=10, sa_d=10, sy_e=0.25, sy_d=0.25, boca_c=0.85, boca_w=0.14), vergonha=dict(palp=0.30, sa_e=15, sa_d=15, boca_c=-0.7, boca_w=0.12, pitch=-14, rubor=10), esforco=dict(palp=1.0, sa_e=-10, sa_d=-10, sy_e=-0.2, sy_d=-0.2, boca_w=0.14, boca_c=-0.4),
    alivio=dict(palp=0.30, sa_e=9, sa_d=9, sy_e=0.4, sy_d=0.4, boca_c=0.9, boca_w=0.15, abre=0.05), louco=dict(olho=1.15, sy_e=0.9, sy_d=0.4, boca_c=0.9, boca_w=0.21, abre=0.17), sem_graca=dict(palp=0.25, sy_e=0.4, sy_d=0.1, boca_w=0.13, boca_c=-0.2, torta=-0.35, gx=0.6), dorme=dict(palp=1.0, boca_w=0.08, boca_c=0.2, abre=0.03, redonda=1.0),
)


def expr(nome, **k):
    return dict(NEUTRO, **dict(EX[nome] if isinstance(nome, str) else nome, **k))


def mistura_e(a, b, u):
    return {k: (a[k] + (b[k] - a[k]) * u if k not in ("feliz",) else (a[k] if u < 0.5 else b[k])) for k in a}


# ---------------------------------------------------------------- gente
FICHAS = dict(
    amigo=dict(tipo="crianca", pele=PARDA, iris="#8A5230", cabelo=(cab_cacheado, "#2B1A24", "#4A2E3A"), roupa="camiseta", cor="#3DBB6E", cor2="#FFF6E4", calca="#7A5BD0", sapato="#FFC83A", sola="#FFFFFF", faixa="#FFF6E4", emblema="raio"),
    menina=dict(tipo="crianca", pele=CLARA, iris="#2F9E78", cabelo=(cab_maria, "#E8662E", "#FF9A54"), roupa="camiseta", cor="#FFFDF6", cor2="#2BB7A9", calca="#35308A", sapato="#FF5D7E", sola="#FFFFFF", cilios=True, emblema="escola", sardas=True),
    colega=dict(tipo="crianca", pele=BEGE, iris="#4A6BE0", cabelo=(cab_espetado, "#5A3520", "#8A5A38"), roupa="camiseta", cor="#FFFDF6", cor2="#2BB7A9", calca="#35308A", sapato="#4F8DE6", sola="#FFFFFF", emblema="escola"),
    c1=dict(tipo="crianca", pele=NEGRA, iris="#7A4A2A", cabelo=(cab_cacheado, "#241726", "#3E2A40"), roupa="camiseta", cor="#FFFDF6", cor2="#2BB7A9", calca="#35308A", sapato="#F0503F", sola="#FFFFFF", cilios=True, emblema="escola", tiara="#FFC83A"),
    c2=dict(tipo="crianca", pele=CLARA, iris="#3C7FD0", cabelo=(cab_curto, "#F2C14E", "#FFE08A"), roupa="camiseta", cor="#FFFDF6", cor2="#2BB7A9", calca="#35308A", sapato="#5DAE63", sola="#FFFFFF", emblema="escola"),
    c3=dict(tipo="crianca", pele=MORENA, iris="#6A3A20", cabelo=(cab_longo, "#3A2030", "#6A4050"), roupa="camiseta", cor="#FFFDF6", cor2="#2BB7A9", calca="#35308A", sapato="#8B6BE0", sola="#FFFFFF", cilios=True, emblema="escola"),
    c4=dict(tipo="crianca", pele=BEGE, iris="#3B8C5A", cabelo=(cab_chanel, "#2A2038", "#4C3C60"), roupa="camiseta", cor="#FFFDF6", cor2="#2BB7A9", calca="#35308A", sapato="#FF7FA6", sola="#FFFFFF", cilios=True, emblema="escola", oculos="#FF5D7E"),
    c5=dict(tipo="crianca", pele=PARDA, iris="#5A3418", cabelo=(cab_curto, "#2E1C20", "#54383C"), roupa="camiseta", cor="#FFFDF6", cor2="#2BB7A9", calca="#35308A", sapato="#FFC83A", sola="#FFFFFF", emblema="escola"),
    c6=dict(tipo="crianca", pele=CLARA, iris="#7A5AD0", cabelo=(cab_rabo, "#B5652A", "#E09A54"), roupa="camiseta", cor="#FFFDF6", cor2="#2BB7A9", calca="#35308A", sapato="#2BB7A9", sola="#FFFFFF", cilios=True, emblema="escola"),
    prof=dict(tipo="adulto", pele=NEGRA, iris="#7A4A2A", cabelo=(cab_coque, "#2A1A2A", "#4A3246"), roupa="vestido", cor="#7A5BD0", cor2="#FFC83A", sapato="#FF5D7E", cilios=True, labio=True, brinco="#FFC83A", botoes=True, oculos="#FFC83A"),
    avo=dict(tipo="adulto", pele=CLARA, iris="#5B7FD0", cabelo=(cab_coque, "#E3E0EE", "#FFFFFF"), roupa="vestido", cor="#E86AA0", cor2="#FFF4DF", sapato="#8B6BE0", cilios=True, xale="#8FE0D6", avental="#FFF4DF", chinelo=True, bolinhas="#FFD3E4"),
    zeca=dict(tipo="adulto", pele=MORENA, iris="#6A3A20", cabelo=(cab_careca, "#8A8598", "#B8B4C6"), chapeu=(bone, "#2F63C8", "#FFC83A"), roupa="camisa", cor="#4F8DE6", cor2="#2F63C8", calca="#2B3A78", sapato="#5A3A2E", sola="#E8D8C8", bigode="#6E6880", botoes=True, bolso=True),
    cantina=dict(tipo="adulto", pele=PARDA, iris="#6A3A20", cabelo=(cab_coque, "#3A2028", "#5A3840"), chapeu=(touca, "#FFFFFF", "#FF9DB8"), roupa="vestido", cor="#2BB7A9", cor2="#FFF6E4", sapato="#FF7FA6", cilios=True, avental="#FFFDF6", manga="curta"),
    sorveteiro=dict(tipo="adulto", pele=CLARA, iris="#3C7FD0", cabelo=(cab_curto, "#8A4A28", "#B87048"), chapeu=(chapeu_papel, "#FFFFFF", "#F0503F"), roupa="camisa", cor="#FFFDF6", cor2="#F0503F", listras="#FF8E9E", calca="#4F8DE6", sapato="#F0503F", sola="#FFFFFF", bigode="#8A4A28", avental_h="#FFFFFF", gravata="#F0503F", manga="curta"),
    vizinha=dict(tipo="adulto", pele=BEGE, iris="#3B8C5A", cabelo=(cab_longo, "#C2502E", "#F08A54"), roupa="vestido", cor="#3FA596", cor2="#FFE9A8", sapato="#F0503F", cilios=True, bolinhas="#8FE0D6", rolinhos="#FF9DB8", manga="curta"),
    vizinho=dict(tipo="adulto", pele=BRANCA, iris="#6A4BE0", cabelo=(cab_careca, "#5A3A2E", "#8A6048"), roupa="toalha", cor="#FF8E6E", cor2="#FFFFFF", toalha="#6CC5D9", sapato="#8B6BE0", chinelo=True, espuma=True, bigode="#5A3A2E"),
)


def ombro(tipo, s):
    o = OMBRO[tipo]; return o * A(s, 1, 1)


def braco_abs(tipo, s, b, k=1.0):
    """braço da tabela (a partir do ombro) -> cotovelo, pulso, mão, palma e direção no corpo"""
    o, m = ombro(tipo, s), A(s, 1, 1); v = lambda q: None if q is None else tuple(A(*q) * m); return tuple(o + A(*b[0]) * m * k), tuple(o + A(*b[1]) * m * k), b[2], v(b[3]), v(b[4])


def olho_corpo(M, z0, o0=1.45):
    q0 = A(0, 0, o0 + z0); return lambda p: (np.asarray(p, float) - A(0, 0, o0)) @ M.T + q0


def pessoa(B, F, be=BR["baixo"], bd=BR["baixo"], e=None, pernas=((0, 0), (0, 0)), sobe=0.0, inclina=0.0, tomba=0.0, t=0.0, bal=0.0, sem=(), oc_testa=0.0):
    """be, bd = braços esquerdo e direito (de quem vê), como em BR; inclina = tronco para a frente (rad); tomba = para o lado (graus)"""
    e = dict(NEUTRO, **(e or {})); e["t"] = t; cri = F["tipo"] == "crianca"; tp = F["tipo"]; pele = lin(F["pele"]); z0 = sobe; M = giro(0, 0, tomba) @ A([1, 0, 0], [0, math.cos(inclina), -math.sin(inclina)], [0, math.sin(inclina), math.cos(inclina)]); piv = 1.45 if cri else 1.0 if F["roupa"] == "vestido" else 1.9; Q = olho_corpo(M, z0, piv); o = A(0, 0, piv + z0) - M @ A(0, 0, piv); cor, cor2 = F["cor"], F["cor2"]; ves = F["roupa"] == "vestido"
    # pernas
    for s, L in zip((-1, 1), pernas or ()):
        if ves:
            if isinstance(L, dict):
                T, onde = G.perna(B, s, L, z0, pele, 0.32, 1.7, (0.24, 0.21, 0.17), 0.86)
            else:
                py, pz = L; quad, pe = A(s * 0.30, 0.02, 1.7 + z0), A(s * 0.32, py, 0.24 + pz); T = Tubo([quad, (quad + pe) / 2 + A(0, -0.12 * min(1, pz * 4), 0), pe], [0.24, 0.20, 0.17], 20, 22, 5); B.poe(T.P, pele, amb=0.35 + 0.65 * passo(np.linspace(0, 1, T.P.shape[0]), 0.25, 0.75)[:, None], pele=True); onde = ((s * 0.33, py - 0.02, pz), 0.86, 6 * s)
        elif F["roupa"] == "toalha":
            T, onde = G.perna(B, s, L, z0, pele, 0.36, 1.95, (0.27, 0.22, 0.17), 0.90)
        else:
            T, onde = G.perna(B, s, L, z0, F["calca"], 0.36 if cri else 0.38, 1.62 if cri else 1.95, (0.29, 0.28, 0.26) if cri else (0.33, 0.30, 0.27), 0.88 if cri else 0.98); x, n = T.pele(np.full(5, 0.93), np.linspace(-80, 80, 5), 0.004); B.tinta(x, 0.022, n, n=10, m=6, cap=2)
        if F.get("pes"):                                         # pé descalço ou de chinelo de dedo (EP09): uma função para cada pé
            F["pes"][0 if s < 0 else 1](B, *onde, pele, G.onde_pe(L)); continue
        sapato(B, *onde, F["sapato"], F.get("sola", "#FFFFFF"), G.onde_pe(L), F.get("chinelo", False))
    # tronco
    if cri:
        sec = [(1.30, 0.70, 0.50, 0, 0), (1.42, 0.72, 0.52, 0, 0), (1.85, 0.69, 0.49, 0, 0), (2.50, 0.65, 0.45, 0, 0), (3.02, 0.60, 0.41, 0, 0.01), (3.30, 0.46, 0.34, 0, 0.02), (3.46, 0.28, 0.25, 0, 0.02)]; gola, cz, py_ = 3.44, 4.62, 3.60
    elif ves:
        h = bal * 0.05; sec = [(0.98, 0.90, 0.66, h, 0), (1.12, 0.93, 0.69, h, 0), (1.9, 0.80, 0.60, h * 0.6, 0), (2.7, 0.64, 0.47, 0, 0), (3.02, 0.61, 0.45, 0, 0), (3.6, 0.67, 0.47, 0, 0), (3.98, 0.56, 0.41, 0, 0.02), (4.18, 0.32, 0.28, 0, 0.03)]; gola, cz, py_ = 4.16, 5.22, 4.30
    else:
        sec = [(1.66, 0.72, 0.56, 0, 0), (1.80, 0.79, 0.62, 0, -0.01), (2.35, 0.80, 0.64, 0, -0.03), (2.95, 0.74, 0.54, 0, -0.01), (3.55, 0.72, 0.48, 0, 0), (3.95, 0.58, 0.41, 0, 0.02), (4.17, 0.33, 0.29, 0, 0.03)]; gola, cz, py_ = 4.15, 5.22, 4.30
    C = Corpo(sec, 52, 64, M=M, o=o); z = np.linspace(0, 1, C.P.shape[0]); am = 1 - 0.55 * passo(z, 0.86, 0.97)[:, None]; tinta_ = lin(cor)
    if F.get("listras"):
        zz = C.P[..., 2:3]; tinta_ = np.where((np.floor((zz - z0) / 0.24) % 2) > 0.5, lin(F["listras"]), lin(cor))
    if F["roupa"] == "toalha":
        zz = (C.P - o) @ M; tinta_ = pele * np.ones((*C.P.shape[:2], 1))
    if F.get("faixa"):
        zz = ((C.P - o) @ M)[..., 2:3]; tinta_ = np.where((zz > 2.30) & (zz < 2.62), lin(F["faixa"]), lin(cor))
    B.poe(C.P, tinta_, amb=am, pele=F["roupa"] == "toalha")
    if cri or not ves:
        zb = sec[1][0]; w, f = sec[1][1], sec[1][2]; b_ = Corpo([(zb - 0.16, w - 0.03, f - 0.02, 0, 0), (zb - 0.10, w + 0.015, f + 0.015, 0, 0), (zb + 0.02, w + 0.015, f + 0.015, 0, 0)], 8, 64, M=M, o=o, fecha=2); B.poe(b_.P, cor2 if F["roupa"] != "toalha" else F["toalha"])
    else:
        h = bal * 0.05; b_ = Corpo([(0.93, 0.905, 0.665, h, 0), (1.02, 0.945, 0.70, h, 0), (1.12, 0.942, 0.70, h, 0)], 8, 64, M=M, o=o, fecha=3); B.poe(b_.P, cor2)
    B.poe(Tubo([Q((0, 0.02, py_ - 0.36)), Q((0, 0.0, py_ + 0.30))], [0.235, 0.215], 8, 24, 0).P, pele, amb=0.45, pele=True)                                         # pescoço
    a = np.linspace(0, 2 * np.pi, 33); r1, r2 = (0.30, 0.265) if cri else (0.33, 0.30)
    if F["roupa"] != "toalha":
        B.poe(Tubo(Q(np.stack([np.cos(a) * r1, np.sin(a) * r2 + 0.02, gola - 0.02 + 0.05 * np.sin(a)], 1)), 0.075, 44, 12, 0).P, cor2, 0.024)
    fr = lambda x, zz, h=0.004: C.frente(np.asarray(x, float), np.asarray(zz, float), h)
    if F.get("emblema") == "escola":
        p, n = fr(np.linspace(0.20, 0.42, 3), np.full(3, 2.78)); B.tinta(p, [0.14, 0.17, 0.14], n, cor2, n=8, m=12); p, n = fr(np.linspace(0.25, 0.37, 3), np.full(3, 2.79), 0.030); B.tinta(p, 0.030, n, "#FFFFFF", n=6, m=6, cap=2)
    if F.get("emblema") == "raio":
        p, n = fr([0.08, -0.12, 0.06, -0.08], [2.66, 2.44, 2.46, 2.22], 0.010); B.tinta(p, [0.10, 0.13, 0.13, 0.04], n, "#FFC83A", n=20, m=10)
    for x0 in (-1, 1):                                           # dobras da roupa
        p, n = fr(np.linspace(x0 * 0.56, x0 * 0.34, 4), (np.array([0.02, -0.01, -0.09, -0.12]) + (2.16 if cri else 2.62)), 0.003); B.tinta(p, [0.010, 0.026, 0.010], n, n=10, m=6, cap=2) if F["roupa"] != "toalha" else None
    if F.get("botoes"):
        zs = np.linspace(2.0, 3.9, 6) if not ves else np.linspace(3.2, 3.95, 4); p, n = fr(np.zeros(9), np.linspace(zs[0] - 0.2, 4.05, 9)); B.tinta(p, 0.022, n, n=16, m=6)
        for zz in zs:
            c, n = fr(0.07 if not ves else 0.0, zz, 0.02); B.poe(bola(c, 0.052, 8, 12), "#FFF6E4" if not ves else cor2, 0.012)
    if F.get("bolso"):
        for s in (-1, 1):
            u = fio(A((s * 0.20, 3.36), (s * 0.48, 3.36), (s * 0.48, 3.10), (s * 0.34, 3.02), (s * 0.20, 3.10), (s * 0.20, 3.36)), 24); p, n = fr(u[:, 0], u[:, 1]); B.tinta(p, 0.020, n, n=30, m=6)
        c, n = fr(0.34, 3.27, 0.02); B.poe(bola(c, (0.09, 0.03, 0.09), 8, 14), "#FFC83A", 0.012)
    if F.get("bolinhas"):
        for i in range(26):
            zz = 1.35 + 0.42 * (i // 5) + 0.05; x = (-0.56 + 0.28 * (i % 5) + 0.14 * ((i // 5) % 2)) * (1.05 - 0.05 * (i // 5)); c, n = fr(x, zz, 0.004); u_ = uni(np.cross(n, M @ A(0, 0, 1))); v_ = np.cross(u_, n); a_ = np.linspace(0, 2 * np.pi, 14, endpoint=False); P_ = np.stack([c + (np.cos(a_)[:, None] * u_ + np.sin(a_)[:, None] * v_) * r_ + n * 0.004 for r_ in (1e-4, 0.075)]); B.poe(P_, F["bolinhas"], 0, chapado=True)
    av = F.get("avental") or F.get("avental_h")
    if av:
        z1, z2, lw = (1.16, 2.92, 0.56) if ves else (1.72, 2.80, 0.62); g = np.stack([np.stack([x * lw * (1 - 0.14 * passo(np.linspace(0, 1, 12), 0.6, 1)), np.linspace(z1, z2, 12)], 1) for x in np.linspace(-1, 1, 11)], 1); p, _ = fr(g[..., 0], g[..., 1], 0.030); p2, _ = fr(g[..., 0], g[..., 1], 0.006); B.poe(np.concatenate([p, p2[:, ::-1]], 1), av, 0.024)
        if F.get("avental"):
            g = np.stack([np.stack([np.full(8, x * 0.32), np.linspace(2.98, 3.72, 8)], 1) for x in np.linspace(-1, 1, 9)], 1); p, _ = fr(g[..., 0], g[..., 1], 0.030); p2, _ = fr(g[..., 0], g[..., 1], 0.006); B.poe(np.concatenate([p, p2[:, ::-1]], 1), av, 0.024)
            for s in (-1, 1):
                p, n = fr(np.linspace(s * 0.28, s * 0.36, 4), np.linspace(3.70, 4.08, 4), 0.02); B.poe(Tubo(p, 0.050, 10, 10, 3, n, 0.5).P, av, 0.018)
        a_ = np.linspace(-np.pi, np.pi, 41); zc = 2.94 if ves else 2.82; W, D_ = (np.interp(zc, C.S[:, 0], C.S[:, i]) for i in (1, 2)); q = 2 / 2.35; p = np.stack([np.sign(np.cos(a_)) * np.abs(np.cos(a_)) ** q * (W + 0.02), np.sign(np.sin(a_)) * np.abs(np.sin(a_)) ** q * (D_ + 0.02), np.full(41, zc)], 1) @ M.T + o; B.poe(Tubo(p, 0.060, 60, 10, 0, A(0, 0, 1)).P, mix(av, cor2, 0.55) if not F.get("avental_h") else cor2, 0.022)
        u = fio(A((-0.24, 2.36), (0.24, 2.36), (0.22, 1.98), (0.0, 1.90), (-0.22, 1.98), (-0.24, 2.36)), 24) if ves else fio(A((-0.24, 2.44), (0.24, 2.44), (0.22, 2.12), (0.0, 2.05), (-0.22, 2.12), (-0.24, 2.44)), 24); p, n = fr(u[:, 0], u[:, 1], 0.036); B.tinta(p, 0.020, n, mix(av, "#3A1650", 0.55), n=30, m=6)
    if F["roupa"] == "toalha":
        S = [(1.50, 0.80, 0.63, 0, 0), (1.62, 0.84, 0.67, 0, 0), (2.3, 0.86, 0.69, 0, -0.02), (3.05, 0.79, 0.58, 0, -0.01), (3.14, 0.77, 0.56, 0, 0)]; T_ = Corpo(S, 24, 64, M=M, o=o, fecha=3); B.poe(T_.P, F["toalha"]); p, n = T_.frente(np.linspace(0.30, 0.16, 8), np.linspace(3.10, 1.56, 8), 0.004); B.tinta(p, 0.032, n, n=20, m=6)
        for zz in (1.80, 1.94):
            x = np.linspace(-0.80, 0.80, 21); p, n = T_.frente(x, np.full(21, zz), 0.004); B.tinta(p, 0.040, n, "#FFFFFF", n=36, m=6, achata=0.3)
        for x, zz, r in ((-0.36, 3.70, 0.15), (-0.18, 3.80, 0.11), (0.42, 3.42, 0.13), (0.30, 3.30, 0.09)):
            c, _ = fr(x, zz, 0.02); B.poe(bola(c, r, 10, 14), "#FFFFFF", 0.018)
    if F.get("gravata"):
        c, _ = fr(0, 4.02, 0.06); [B.poe(Tubo([c, c + M @ A(s * 0.16, 0, 0.05), c + M @ A(s * 0.27, 0.02, 0.0)], [0.05, 0.12, 0.13], 10, 12, 4, M @ A(0, -1, 0), 0.6).P, F["gravata"], 0.022) for s in (-1, 1)]; B.poe(bola(c, 0.070, 8, 12), F["gravata"], 0.018)
    # braços
    for s, b, nm in ((-1, be, "e"), (1, bd, "d")):
        if s in sem:
            continue
        el, pu, mo, pal, di = braco_abs(tp, s, b); O = ombro(tp, s); B.parte("braco_" + nm)
        if F["roupa"] == "toalha" or F.get("manga") == "curta" or cri:
            T = braco(B, Q(O), Q(el), Q(pu), [0.20, 0.195, 0.185, 0.165] if not cri else [0.19, 0.185, 0.175, 0.16], pele, dobras=(), macio=0.42)
            if F["roupa"] != "toalha":
                j = int(len(T.C) * (0.40 if cri else 0.38)); r_ = np.interp(np.linspace(0, 1, j), (0, 1), (0.30, 0.33) if cri else (0.30, 0.31)); m_ = Tubo(T.C[:j], [0.29, 0.30, 0.31], 14, 24, 6, T.N[0], 1.0, (1.0, 0.10)); B.poe(m_.P, cor if not F.get("listras") else cor); d_ = m_.T[-1]; B.poe(Tubo([m_.C[-1] - d_ * 0.05, m_.C[-1] + d_ * 0.03], 0.325, 4, 24, 4, m_.N[-1], 1.0, 0.3).P, cor2)
        else:
            T = braco(B, Q(O), Q(el), Q(pu), [0.28, 0.27, 0.27, 0.27], cor, macio=0.45); punho(B, T, cor2, 0.12, 1.08, 0)
        d = T.T[-1]; B.parte("mao_" + nm); mao(B, T.C[-1] + d * 0.05, d if di is None else M @ uni(A(*di)), M @ (A(-s, 0.35, 0) if pal is None else A(*pal)), 0.92 if cri else 0.95, 1 if s > 0 else -1, mo, pele); B.parte("corpo")
    if F.get("xale"):
        a_ = np.linspace(-np.pi * 0.98, np.pi * 0.98, 45) + np.pi / 2; k_ = np.linspace(0, 1, 8)[:, None]; W = 0.40 + 0.52 * k_ ** 0.8; D_ = 0.36 + 0.26 * k_ ** 0.8; P_ = np.stack([np.cos(a_) * W, np.sin(a_) * D_ + 0.03, 4.16 - 0.80 * k_ ** 1.4 + 0.0 * a_], -1); P_ = np.concatenate([P_ * A(1.0, 1.0, 1), (P_ * A(0.93, 0.93, 1) - A(0, 0, 0.03))[::-1]], 0); g = np.concatenate([P_], 0); Pf = np.concatenate([P_[:, :], P_[:, ::-1] * A(0.985, 0.985, 1)], 1); B.poe(Q(Pf), F["xale"], 0.026); c = Q((0, -0.62, 3.62)); B.poe(bola(c, 0.085, 10, 14), "#FFC83A", 0.018)
    # cabeça
    B.parte("cabeca"); K = Cabeca(Q((0, -0.03, cz)), e, (0.98, 0.95, 1.0)); B.poe(bola((0, 0, 0), K.r, 52, 76) @ K.M.T + K.c, pele, pele=True)
    if F["pele"] != BRANCA:
        orelhas(B, K, pele)
    rosto(B, K, 0.36, -0.14, 0.17 if F.get("cilios") else 0.165, 0.215, F.get("iris", "#6A4BE0"), (0.15, 0.46, 0.078 if F.get("cilios") else 0.095), -0.58, F.get("cilios", False))
    for s in (-1, 1) if F.get("sardas") else ():
        for u, v in ((0.60, -0.42), (0.70, -0.36), (0.66, -0.50)):
            K.mancha(B, G.oval(s * u, v, 0.022, 0.022, 10), "#E8936A", 0.004, 2)
    f, c1, c2 = F["cabelo"]; f(B, K, c1, c2, t=t, bal=bal)
    if F.get("tiara"):
        fa = np.linspace(-1.5, 1.5, 13); p = np.stack([np.sin(fa) * 1.18, np.full(13, -0.10), np.cos(fa) * 1.20], 1); B.poe(Tubo(pt(K, p), 0.09, 34, 12, 4, pt(K, p) - K.c, 0.6).P, F["tiara"], 0.022)
    if F.get("rolinhos"):
        for x, y, zz in ((0, -0.34, 1.10), (-0.42, -0.26, 1.00), (0.42, -0.26, 1.00), (0, 0.10, 1.20), (-0.50, 0.16, 1.04), (0.50, 0.16, 1.04)):
            B.poe(Tubo(pt(K, [(x - 0.19, y, zz - 0.04 * abs(x)), (x + 0.19, y, zz - 0.04 * abs(x))]), 0.155, 6, 18, 4, None, 1.0, 0.2).P, F["rolinhos"], 0.024)
    if F.get("chapeu"):
        h_, c1, c2 = F["chapeu"]; h_(B, K, c1, c2)
    if F.get("espuma"):
        for x, y, zz, r in ((0, -0.2, 1.06, 0.24), (-0.26, -0.1, 0.98, 0.20), (0.26, -0.1, 0.98, 0.20), (0.06, 0.12, 1.14, 0.22), (-0.10, -0.30, 1.16, 0.15)):
            B.poe(pt(K, bola((x, y, zz), r, 12, 16)), "#FFFFFF", 0.024)
    if F.get("bigode"):
        bigode(B, K, F["bigode"])
    if F.get("oculos"):
        oculos(B, K, F["oculos"], 0.0)
    if F.get("brinco"):
        for s in (-1, 1):
            B.poe(pt(K, bola((s * 1.05, -0.02, -0.40), 0.085, 10, 14)), F["brinco"], 0.016)
    if F is FICHAS["avo"]:
        oculos(B, K, "#5A3BC4", oc_testa)
    B.parte("corpo"); return C, K


# ---------------------------------------------------------------- cabelo de macarrão
def macarrao(B, K, t=0.0, bal=0.0, solta=0.0):
    """espaguete na cabeça, com molho e almôndegas; solta = 1 os fios de baixo balançam mais"""
    g = np.random.default_rng(8); fios = []
    for i in range(30):
        a = i * 2.399 + 0.3; fr = -math.sin(a); L = 1.05 + 0.55 * g.random() - (0.42 if fr > 0.55 else 0.0); a0 = a + g.uniform(-0.9, 0.9); q = np.linspace(0.12, L * (1.18 if fr < 0.3 else 1.0), 8); w = 0.05 * np.sin(q * 6 + i) + 0.035 * bal * np.sin(t * 7 + i) * q; az = a0 + (a - a0) * passo(q, 0, 0.8) + w; h = 1.055 + 0.055 * (i % 3) + 0.02 * np.sin(q * 5 + i * 2)
        p = np.stack([np.sin(q) * np.cos(az), np.sin(q) * np.sin(az), np.cos(q)], 1) * h[:, None]; cai = np.maximum(0, q - 1.40); p[:, 2] -= cai * 0.2; fios.append(p)
    for i, p in enumerate(fios):
        B.poe(Tubo(pt(K, p), 0.050, 26, 9, 4).P, ("#FFE28C", "#FFD766", "#FFEBA8")[i % 3], 0.020)
    for j, (x, y, z, r, c) in enumerate(((0.0, -0.10, 1.14, 0.30, "#E4452E"), (-0.30, -0.28, 1.05, 0.20, "#E4452E"), (0.34, -0.10, 1.06, 0.21, "#E4452E"), (0.05, 0.28, 1.12, 0.24, "#D93A26"))):
        B.poe(pt(K, bola((x, y, z), (r, r, r * 0.55), 12, 20)), c, 0.022)
    B.poe(pt(K, bola((-0.12, -0.18, 1.32), 0.19, 14, 20)), "#8A4A2C"); B.poe(pt(K, bola((0.26, 0.04, 1.29), 0.17, 14, 20)), "#94522F")
    p = A((0.10, -0.40, 1.24), (0.24, -0.52, 1.30), (0.38, -0.50, 1.27)); B.poe(Tubo(pt(K, p), [0.02, 0.10, 0.02], 10, 12, 3, K.M @ A(0, -0.3, 1), 0.3).P, "#4FA64F", 0.018)


# ---------------------------------------------------------------- bichos
def _cara_bicho(B, K, e, cor_nariz="#3A2030", sep=0.36, ez=0.06, rx=0.13, rz=0.165, foc=True, iris="#7A4A20", lingua=0.0):
    rosto(B, K, sep, ez, rx, rz, iris, (0.12, 0.26, 0.05), -0.62, False)


def bicho(B, tipo="cao", e=None, f=None, rabo=0.0, t=0.0, orelha=0.0, abaixa=0.0, senta=0.0, lingua=0.0, rosna=0.0, amp=0.34):
    """cachorro caramelo ou gato; f = fase do andar; rabo = quanto o rabo abana (-1 a 1); medidas em raios da cabeça dele"""
    e = dict(NEUTRO, **(e or {})); e["t"] = t; cao = tipo == "cao"; C1, C2, C3 = ("#E0A052", "#FFE6BE", "#B87430") if cao else ("#8A86A6", "#F4F0FA", "#6A6688"); alt = 1.30 if cao else 1.05; z0 = 0.04 * abs(math.sin(f)) if f is not None else 0.0; g = 0.55 * senta
    P = lambda y, z: (0.0, y, z + z0)
    # corpo: a frente fica em -y
    B.poe(Tubo([P(-0.52, alt + 0.10 - 0.20 * abaixa), P(0.10, alt - 0.10 * senta), P(0.82, alt - 0.52 * senta)], [0.50, 0.50, 0.46] if cao else [0.42, 0.43, 0.42], 22, 28, 7, A(0, 0, 1)).P, C1)
    B.poe(Tubo([P(-0.66, alt - 0.04 - 0.20 * abaixa), P(-0.10, alt - 0.24)], [0.36, 0.36], 10, 22, 6, A(0, 0, 1), 0.8).P, C2, 0.0)
    for i, (x, y) in enumerate(((-0.26, -0.55), (0.26, -0.55), (-0.27, 0.80), (0.27, 0.80))):
        q = (f or 0) + (0, math.pi, math.pi, 0)[i]; dy, dz = (amp * math.cos(q), 0.20 * max(0, -math.sin(q))) if f is not None else (0, 0); tr = i > 1; top = A(x, y + (0.05 if tr else 0), alt - 0.12 - 0.20 * abaixa * (not tr) + z0 - 0.42 * senta * tr); pe = A(x * 1.1, y + dy - 0.45 * senta * tr, 0.12 + dz); jo = (top + pe) / 2 + A(0, (0.10 if tr else -0.04) - 0.35 * senta * tr, 0); B.poe(Tubo([top, jo, pe], [0.23 if tr else 0.20, 0.17, 0.15], 16, 18, 5).P, C1); B.poe(bola(pe + A(0, -0.09, -0.02), (0.17, 0.22, 0.12), 12, 18), C2)
    a = rabo * 0.75; b = A(0, 1.16 - 0.10 * senta, alt + 0.16 - 0.62 * senta + z0)
    if cao:
        B.poe(Tubo([b, b + A(0.12 * a, 0.26, 0.30), b + A(0.50 * a, 0.26, 0.66), b + A(0.66 * a, 0.02, 0.86)], [0.13, 0.15, 0.13, 0.05], 18, 16, 5).P, C1); B.poe(Tubo([b + A(0.52 * a, 0.24, 0.68), b + A(0.66 * a, 0.02, 0.87)], [0.13, 0.055], 8, 14, 5).P, C2, 0.02)
    else:
        w = 0.25 * math.sin(t * 2.1); B.poe(Tubo([b, b + A(0.05, 0.30, 0.20), b + A(0.10 + w, 0.40, 0.72), b + A(0.32 + w * 1.6, 0.30, 1.10)], [0.11, 0.11, 0.105, 0.05], 22, 14, 5).P, C1)
    # coleira e cabeça
    hz = alt + 0.98 - 0.46 * abaixa + z0; hy = -0.98 - 0.10 * abaixa; B.poe(Tubo([(0, -0.58, alt + 0.16 - 0.2 * abaixa + z0), (0, hy + 0.12, hz - 0.46)], [0.36, 0.34], 8, 22, 5).P, C1); a_ = np.linspace(0, 2 * np.pi, 25); d = uni(A(0, hy + 0.12, hz - 0.46) - A(0, -0.58, alt + 0.16)); u_ = uni(np.cross(d, A(1, 0, 0))); m_ = A(0, -0.72, alt + 0.36 - 0.24 * abaixa + z0); B.poe(Tubo(m_ + np.cos(a_)[:, None] * A(1, 0, 0) * 0.385 + np.sin(a_)[:, None] * u_ * 0.385, 0.060, 40, 10, 0).P, "#F0503F" if cao else "#2BB7A9", 0.018); B.poe(bola(m_ - u_ * 0.44 + A(0, -0.06, -0.10), 0.10, 10, 14), "#FFC83A", 0.018)
    K = Cabeca((0, hy, hz), e, (0.80, 0.74, 0.74) if cao else (0.80, 0.72, 0.68)); B.poe(bola((0, 0, 0), K.r, 34, 52) @ K.M.T + K.c, C1)
    if cao:
        B.poe(pt(K, bola((0, -0.72, -0.20), (0.40, 0.36, 0.28), 20, 30)), C2)
        for s in (-1, 1):
            B.poe(Tubo(pt(K, [(s * 0.52, 0.02, 0.56), (s * 0.86, -0.06, 0.54 + 0.22 * orelha), (s * (0.98 + 0.06 * orelha), -0.10, 0.10 + 0.45 * orelha), (s * (0.90 + 0.18 * orelha), -0.12, -0.22 + 0.75 * orelha)]), [0.13, 0.22, 0.24, 0.10], 18, 16, 5, K.M @ A(0, -1, 0), 0.5).P, C3)
        B.poe(pt(K, bola((0, -1.05, -0.06), (0.150, 0.10, 0.11), 14, 20)), "#3A2030", 0.02); B.poe(pt(K, bola((-0.04, -1.13, -0.015), 0.030, 6, 8)), "#FFFFFF", 0, chapado=True)
        ab = max(e["abre"], 0.10 * lingua); an = np.linspace(-1, 1, 9)
        for s in (-1, 1):                                        # boca em "w"
            q = np.stack([s * (0.13 + 0.13 * an), np.full(9, 0.0), -0.24 - 0.07 * np.cos(an * 1.4) + 0.02 - 0.03 * rosna], 1); y = -0.72 - 0.36 * np.sqrt(np.maximum(0, 1 - (q[:, 0] / 0.40) ** 2 - ((q[:, 2] + 0.20) / 0.28) ** 2)) - 0.012; q[:, 1] = y; B.tinta(pt(K, q), 0.040, K.M @ A(0, -1, 0), n=14, m=8)
        if ab > 0.03 and not rosna:
            B.poe(pt(K, bola((0, -0.93, -0.36 - ab * 0.5), (0.13, 0.10, 0.05 + ab * 0.8), 12, 18)), "#4A1036", 0.02); B.poe(pt(K, bola((0, -0.985, -0.40 - ab * 0.8), (0.085, 0.07, 0.04 + ab * 0.7), 10, 14)), "#F07C8C", 0)
        if rosna:
            for x in (-0.20, -0.10, 0.0, 0.10, 0.20):
                B.poe(Tubo(pt(K, [(x, -1.055 + 0.6 * x * x, -0.25), (x, -1.06 + 0.6 * x * x, -0.34)]), [0.045, 0.008], 6, 8, 2).P, "#FFFFFF", 0.012)
        for s in (-1, 1):                                        # manchinha de sobrancelha
            pass
    else:
        for s in (-1, 1):
            B.poe(Tubo(pt(K, [(s * 0.46, 0.0, 0.44), (s * 0.58, -0.02, 0.74), (s * 0.64, -0.03, 1.00)]), [0.27, 0.19, 0.02], 12, 16, 3, K.M @ A(0, -1, 0), 0.55).P, C1); B.poe(Tubo(pt(K, [(s * 0.48, -0.13, 0.50), (s * 0.58, -0.10, 0.70), (s * 0.62, -0.07, 0.86)]), [0.15, 0.11, 0.015], 10, 12, 3, K.M @ A(0, -1, 0), 0.4).P, "#FFB3C6", 0)
        B.poe(pt(K, bola((0, -0.62, -0.20), (0.30, 0.18, 0.17), 14, 22)), C2, 0); B.poe(pt(K, bola((0, -0.79, -0.10), (0.070, 0.05, 0.050), 8, 12)), "#FF7F9E", 0.014)
        for s in (-1, 1):
            q = pt(K, [(s * 0.02, -0.80, -0.20), (s * 0.09, -0.785, -0.25), (s * 0.17, -0.76, -0.21)]); B.tinta(q, 0.030, K.M @ A(0, -1, 0), n=10, m=6)
            for j in (-1, 0, 1):
                B.poe(Tubo(pt(K, [(s * 0.34, -0.66, -0.18 + 0.04 * j), (s * 0.86, -0.72, -0.16 + 0.14 * j)]), [0.014, 0.004], 6, 6, 2).P, "#FFFFFF", 0, chapado=True)
        for x in (-0.16, 0.0, 0.16):
            p, n = K.em(np.full(3, x), np.array([0.60, 0.50, 0.40]) - 0.05 * abs(x) * 5, 0.004); B.tinta(p, [0.03, 0.06, 0.02], n, C3, n=8, m=6)
    es = dict(e, abre=0.0, boca_w=1e-3, boca_c=0.0, treme=0.0)
    olhos(B, K, es, 0.30 if cao else 0.34, 0.14 if cao else 0.06, 0.125 if cao else 0.15, 0.155 if cao else 0.165, "#6A3A18" if cao else "#4FA64F", rosna); return K


def olhos(B, K, e, sep, ez, rx, rz, iris, bravo=0.0):
    """só os olhos e as sobrancelhas (bichos têm a boca no focinho)"""
    esc, cl = lin("#1B0A48"), lin(iris)
    for s in (-1, 1):
        k = e["olho"]; p = float(np.clip(e["palp"], 0, 1)); some = p > 0.93 or e["feliz"] > 0.5; ox, oz = s * sep + e["gx"] * 0.04, ez + e["gy"] * 0.03; az = rz * k; z0 = 1e-4 if some else 1.0; ang = e["palp_ang"] * s
        K.mancha(B, G.oval(s * sep, ez, (rx + 0.035) * z0, (az + 0.035) * z0, corta=p, ang=ang), "#FFFFFF", 0.004, 3); K.mancha(B, G.oval(ox, oz, rx * z0, az * z0, corta=p, ang=ang), lambda g: esc + (cl - esc) * (passo(-(g[..., 1] - oz) / az, 0.1, 1.0) * 0.7)[..., None], 0.010, 5)
        for dx, dz, r in ((-0.32, 0.38, 0.045), (0.34, -0.15, 0.022)):
            v = not some and dz * az < az - 2 * az * p - 0.02; r_ = r if v else 1e-4; K.mancha(B, G.oval(ox + rx * dx, oz + az * dz, r_, r_ * 1.1, 12), "#FFFFFF", 0.018, 2)
        an = np.linspace(-1, 1, 7) * 1.25
        if some:
            q = 1 if e["feliz"] > 0.5 else -1; L = np.stack([s * sep + rx * 1.1 * np.sin(an) / math.sin(1.25), ez + q * (az * 0.5 * np.cos(an) - az * 0.3)], 1)
        else:
            L = np.stack([s * sep + rx * 1.12 * np.sin(an * 0.9), ez + az * 1.10 * np.cos(an * 0.9) - 2 * az * p], 1)
        K.traco(B, L, 0.040, h=0.012); sy, sa = (e["sy_e"], e["sa_e"]) if s < 0 else (e["sy_d"], e["sa_d"]); a = math.radians(-sa * s - 26 * bravo * -s); c, d = math.cos(a), math.sin(a); bz = ez + rz + 0.13 + 0.10 * sy - 0.05 * bravo; K.traco(B, [(s * sep + u * c, bz + u * d) for u in (-0.12, 0, 0.12)], [0.030, 0.050, 0.030], h=0.010)


# ---------------------------------------------------------------- a estrela
class CaraEstrela(Cabeca):
    """a frente da estrela serve de rosto"""
    def __init__(s, c, e, M):
        s.c, s.e, s.r, s.M = np.asarray(c, float), e, A(1.0, 0.5, 1.0), np.asarray(M)

    @staticmethod
    def raio(th):
        c = np.cos(5 * (th - np.pi / 2)); return 1.12 + 0.30 * c + 0.10 * c * np.abs(c)

    def y(s, u, v):
        q = np.hypot(u, v) / s.raio(np.arctan2(v, u)); return -0.50 * np.sqrt(np.maximum(0.0, 1 - np.minimum(q, 0.985) ** 2.2))

    def em(s, u, v, h=0.0):
        u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float)); d = 0.01; y = s.y(u, v); gx, gz = (s.y(u + d, v) - s.y(u - d, v)) / (2 * d), (s.y(u, v + d) - s.y(u, v - d)) / (2 * d); n = uni(np.stack([gx, -np.ones_like(gx), gz], -1)); p = np.stack([u, y, v], -1); return (p + n * np.asarray(h, float)[..., None]) @ s.M.T + s.c, n @ s.M.T


def estrela(B, e=None, be=BR["baixo"], bd=BR["baixo"], t=0.0, gira=0.0, pula=0.0, brilha=0.0, prancheta=False, caneta=False, oculinhos=False):
    """a estrela do pedido: gordinha, amarela, de luvas brancas; centro em z = 1.75"""
    e = dict(NEUTRO, **(e or {})); e["t"] = t; M = giro(e["yaw"] * 0.6, e["pitch"] * 0.5, e["rol"] + gira); c = A(0, 0, 1.75 + pula); K = CaraEstrela(c, e, M); n, m = 30, 110; f = np.linspace(0, np.pi, n)[:, None]; th = np.linspace(0, 2 * np.pi, m, endpoint=False)[None]; R = K.raio(th); s_ = np.sin(f) ** 0.80; P = np.stack([s_ * R * np.cos(th), -0.50 * np.sign(np.cos(f)) * np.abs(np.cos(f)) ** 0.9 * np.ones_like(th), s_ * R * np.sin(th)], -1); q = np.hypot(P[..., 0], P[..., 2]) / 1.6; cor = lin("#FFE96A") + (lin("#FFC21F") - lin("#FFE96A")) * passo(q, 0.25, 0.95)[..., None]; cor = cor + brilha * 0.35; B.poe(P[:, ::-1] @ M.T + c, np.minimum(cor[:, ::-1], 1.4))
    for s, b in ((-1, be), (1, bd)):                              # braços e luvas
        O = c + M @ A(s * 0.98, 0.0, -0.02); mm = A(s, 1, 1); el, pu = O + A(*b[0]) * mm * 0.62, O + A(*b[1]) * mm * 0.62; T = braco(B, O - A(s * 0.2, 0, 0), el, pu, [0.13, 0.12, 0.115, 0.11], "#FFC21F", dobras=(), macio=0.26, n=20, m=16); d = T.T[-1]; B.poe(Tubo([T.C[-1] - d * 0.02, T.C[-1] + d * 0.06], 0.15, 4, 18, 4, None, 1.0, 0.4).P, "#FFFFFF"); w = lambda q_: None if q_ is None else A(*q_) * mm; di, pal = w(b[4]), w(b[3]); mao(B, T.C[-1] + d * 0.05, d if di is None else di, A(-s, 0.35, 0) if pal is None else pal, 0.80, 1 if s > 0 else -1, b[2])
    for s in (-1, 1):
        x = s * 0.42; ba = 0.06 * math.sin(t * 3 + s); a_ = c + M @ A(x, 0, -0.98); p_ = a_ + A(s * 0.05, -0.04 + ba, -0.44); B.poe(Tubo([a_, (a_ + p_) / 2, p_], [0.14, 0.125, 0.12], 12, 16, 4).P, "#FFC21F"); sapato(B, p_ - A(0, 0.02, 0.24), 0.66, 8 * s, "#8B6BE0", "#FFFFFF", -14 + 40 * ba)
    rosto(B, K, 0.33, 0.10, 0.155, 0.205, "#8A5A10", (0.13, 0.34, 0.075), -0.30, False)
    for s in (-1, 1):
        K.mancha(B, G.oval(s * 0.62, -0.16, 0.13, 0.085, 22), "#FF9A5A", 0.005, 3)
    if prancheta:
        o = K.c + M @ A(0, 0, 0); hand = c + M @ A(-0.98, 0, -0.02) + A(*be[1]) * A(-1, 1, 1) * 0.62; pr = hand + A(0.30, -0.10, 0.22); R_ = giro(-14, 24, 4); q = lambda p: np.asarray(p, float) @ R_.T + pr; B.poe(q(Corpo([(-0.42, 0.32, 0.028, 0, 0), (0, 0.33, 0.030, 0, 0), (0.42, 0.32, 0.028, 0, 0)], 8, 40, 9, 2, tampa=0.01).P), "#8A5A34"); g = np.linspace(-1, 1, 4); Pp = np.stack(np.meshgrid(g * 0.37, g * 0.27, indexing="ij"), -1); Pp = np.stack([Pp[..., 1], np.full((4, 4), -0.040), Pp[..., 0] - 0.02], -1); B.poe(q(G.folha(Pp)), "#FFFDF6", 0, chapado=True); B.poe(q(Corpo([(0.36, 0.12, 0.05, 0, 0), (0.46, 0.10, 0.05, 0, 0)], 4, 24, 4, 2, tampa=0.01).P), "#C8CBD8", 0.018)
        for i in range(5):
            B.tinta(q(A((-0.20, -0.045, 0.24 - 0.12 * i), (0.20 - 0.10 * (i % 2), -0.045, 0.24 - 0.12 * i))), 0.026, R_ @ A(0, -1, 0), "#7A6BB0", n=6, m=6, cap=2)
    if caneta:
        hand = c + M @ A(0.98, 0, -0.02) + A(*bd[1]) * 0.62; d = uni(A(-0.45, -0.35, -0.55)); a_ = hand + A(-0.06, -0.12, 0.08); B.poe(Tubo([a_ - d * 0.34, a_ + d * 0.20], 0.045, 8, 14, 3).P, "#F0503F", 0.018); B.poe(Tubo([a_ + d * 0.20, a_ + d * 0.32], [0.045, 0.008], 6, 12, 2).P, "#FFE6C8", 0.014)
    return K


# ---------------------------------------------------------------- botões de like e de inscrição
def botao(B, larg, alt, prof, cor, cor2, amassa=0.0, fundo=0.0):
    """botão em pé, de frente para -Y, centro em (0, 0, 0); amassa = 0 a 1 quando leva o soco"""
    a = float(amassa); kx, ky = 1 + 0.10 * a, 1 - 0.55 * a; M = np.stack([A(1, 0, 0), A(0, 0, 1), A(0, -1, 0)], 1); r = Corpo([(-prof, larg * 0.99, alt * 0.99, 0, 0), (0.0, larg, alt, 0, 0), (prof * 0.72, larg * 0.97, alt * 0.96, 0, 0), (prof, larg * 0.90, alt * 0.88, 0, 0)], 26, 96, 3.4 if larg > alt * 1.3 else 2.0, 5, tampa=min(prof * 0.5, 0.18)); P = r.P * A(kx, kx, 1); P[..., 2] = np.where(P[..., 2] > -prof * 0.5, P[..., 2] * ky - fundo, P[..., 2]); B.poe(P @ M.T, cor)
    q = Corpo([(-prof * 1.5, larg * 1.10, alt * 1.12, 0, 0), (-prof * 0.7, larg * 1.12, alt * 1.15, 0, 0), (-prof * 0.35, larg * 1.08, alt * 1.10, 0, 0)], 12, 96, 3.4 if larg > alt * 1.3 else 2.0, 4, tampa=0.08); B.poe(q.P @ M.T, cor2); return -(prof * ky - fundo) - 0.012 * 1


def joinha(B, o, k=1.0, cor="#FFFFFF", M=np.eye(3)):
    """mão fazendo joinha, em relevo (plano x, z; frente -y)"""
    Q = lambda p: np.asarray(p, float) @ np.asarray(M).T * k + np.asarray(o, float); B.poe(Q(Tubo([(-0.10, 0, 0.12), (0.02, 0, 0.44), (0.12, 0, 0.78)], [0.23, 0.19, 0.15], 16, 20, 6, A(0, -1, 0), 0.6).P), cor); B.poe(Q(bola((0.06, 0, -0.18), (0.42, 0.15, 0.42), 18, 28)), cor)
    for i in range(4):
        z = 0.18 - 0.215 * i; B.poe(Q(Tubo([(0.02, -0.08, z), (0.48 - 0.04 * i, -0.09, z)], 0.115, 8, 16, 6, A(0, -1, 0), 0.9).P), cor)
    B.poe(Q(Corpo([(-0.66, 0.15, 0.16, -0.55, 0), (0.20, 0.15, 0.16, -0.55, 0)], 8, 32, 5, 3, tampa=0.05).P), "#FFC83A")


# ---------------------------------------------------------------- objetos
def bandeja(B, M=np.eye(3), o=(0, 0, 0), k=1.0, comida=True, cor="#4F8DE6"):
    """bandeja com prato de macarrão, suco e maçã; centro em (0, 0, 0)"""
    Q = lambda p: np.asarray(p, float) @ np.asarray(M).T * k + np.asarray(o, float); B.poe(Q(Corpo([(-0.04, 0.82, 0.56, 0, 0), (0.02, 0.88, 0.62, 0, 0), (0.08, 0.90, 0.64, 0, 0)], 8, 64, 6, 3, tampa=0.03).P), cor); B.poe(Q(Corpo([(0.06, 0.80, 0.54, 0, 0), (0.075, 0.80, 0.54, 0, 0)], 3, 48, 6, 2, tampa=0.005).P), mix(cor, "#1E0B50", 0.25), 0)
    B.poe(Q(Corpo([(0.08, 0.30, 0.30, -0.22, 0), (0.12, 0.46, 0.46, -0.22, 0), (0.17, 0.50, 0.50, -0.22, 0)], 8, 48, 2, 3, tampa=0.02).P), "#FFFFFF"); B.poe(Q(Tubo([(0.52, 0.12, 0.10), (0.52, 0.12, 0.52)], [0.13, 0.155], 8, 24, 3, None, 1.0, 0.1).P), "#FF9A3C"); B.poe(Q(bola((0.54, -0.28, 0.24), 0.16, 14, 20)), "#E4452E"); B.poe(Q(Tubo([(0.54, -0.28, 0.38), (0.57, -0.28, 0.50)], 0.022, 5, 8, 2).P), "#5A3A1E", 0.014)
    if comida:
        monte(B, lambda p: Q(np.asarray(p, float) + A(-0.22, 0, 0.16)), 1.0)


def monte(B, Q, k=1.0):
    """monte de macarrão com molho"""
    for i in range(16):
        a = i * 2.4; r = 0.33 * math.sqrt((i + 1) / 16); b = np.linspace(0, 4.4, 9) + i; z = 0.10 + 0.20 * (1 - r / 0.36) ; p = np.stack([r * math.cos(a) * 0.5 + (0.24 - 0.10 * (i % 3) * 0.5) * np.cos(b), r * math.sin(a) * 0.5 + (0.24 - 0.10 * (i % 3) * 0.5) * np.sin(b), z + 0.03 * np.sin(b * 2 + i)], 1); B.poe(Q(Tubo(p * k, 0.040 * k, 26, 8, 3).P), ("#FFE28C", "#FFD766", "#FFEBA8")[i % 3], 0.016)
    B.poe(Q(bola(A(0, 0, 0.34) * k, A(0.22, 0.22, 0.09) * k, 10, 20)), "#E4452E", 0.018); B.poe(Q(bola(A(-0.07, -0.05, 0.43) * k, 0.10 * k, 10, 14)), "#8A4A2C", 0.018); B.poe(Q(bola(A(0.09, 0.03, 0.42) * k, 0.09 * k, 10, 14)), "#94522F", 0.018)


def fios_voando(B, t, o, k=1.0, semente=3, n=26, abre=1.0):
    """macarrão no ar: cada fio gira e se espalha; o = centro da nuvem; t = tempo desde que voou"""
    g = np.random.default_rng(semente)
    for i in range(n):
        c = g.normal(0, 1, 3) * A(0.55, 0.4, 0.5) * abre * (0.35 + t); w = g.uniform(-5, 5, 2); R_ = giro(w[0] * 60 * t + i * 40, w[1] * 60 * t, i * 70); b = np.linspace(-1, 1, 7); p = np.stack([b * 0.34, 0.12 * np.sin(b * 3 + i + t * 6), 0.10 * np.cos(b * 2 + i)], 1) @ R_.T + c; B.poe(Tubo(np.asarray(o) + p * k, 0.045 * k, 14, 8, 3).P, ("#FFE28C", "#FFD766", "#FFEBA8")[i % 3], 0.018 * k)
    for i in range(5):
        c = g.normal(0, 1, 3) * A(0.6, 0.4, 0.5) * abre * (0.4 + t); B.poe(bola(np.asarray(o) + c * k, (0.10 + 0.06 * (i % 3)) * k, 10, 14), "#E4452E" if i > 1 else "#8A4A2C", 0.02 * k)


def pipoca(B, o, k=1.0, M=np.eye(3)):
    Q = lambda p: np.asarray(p, float) @ np.asarray(M).T * k + np.asarray(o, float); c = Corpo([(-0.42, 0.24, 0.20, 0, 0), (0.0, 0.29, 0.24, 0, 0), (0.36, 0.34, 0.28, 0, 0)], 20, 64, 3.2, 3, tampa=0.03); a = np.arctan2(c.P[..., 1], c.P[..., 0]); cor = np.where((np.floor((a + np.pi) / (2 * np.pi) * 14) % 2 > 0.5)[..., None], lin("#F0503F"), lin("#FFFDF6")); B.poe(Q(c.P), cor); g = np.random.default_rng(2)
    for i in range(22):
        a_ = i * 2.4; r = 0.27 * math.sqrt((i + 0.5) / 22); B.poe(Q(bola((r * math.cos(a_), r * math.sin(a_) * 0.8, 0.42 + 0.14 * (1 - r / 0.28) + 0.03 * g.random()), 0.085, 8, 12)), ("#FFF6D8", "#FFE9A8", "#FFFDF0")[i % 3], 0.014)


def papel(B, o, M=np.eye(3), w=0.42, h=0.56, linhas=6, cor="#FFFDF6", tinta="#7A6BB0", titulo=True, k=1.0):
    """folha (prova, dever, contrato) no plano x, z local, frente -y"""
    Q = lambda p: np.asarray(p, float) @ np.asarray(M).T * k + np.asarray(o, float); g = np.linspace(-1, 1, 6); P = np.stack(np.meshgrid(g * h, g * w, indexing="ij"), -1); P = np.stack([P[..., 1], 0.05 * (P[..., 0] / h) ** 2 - 0.0, P[..., 0]], -1); fr, tr = P, P + A(0, 0.018, 0); B.poe(Q(np.concatenate([fr, tr[:, ::-1]], 1)), cor, 0.020)
    n = np.asarray(M) @ A(0, -1, 0)
    for i in range(linhas):
        z = h * 0.62 - (h * 1.45) * i / linhas; x = w * (0.70 if i % 3 else 0.42 if i else 0.55); B.tinta(Q(A((-w * 0.72, -0.012 + 0.05 * (z / h) ** 2, z), (x, -0.012 + 0.05 * (z / h) ** 2, z))), (0.050 if i == 0 and titulo else 0.024) * k, n, tinta, n=6, m=6, cap=2)


def bolo(B, o, k=1.0, M=np.eye(3), fatia=False):
    Q = lambda p: np.asarray(p, float) @ np.asarray(M).T * k + np.asarray(o, float); B.poe(Q(Corpo([(-0.05, 0.62, 0.62, 0, 0), (0.0, 0.70, 0.70, 0, 0)], 4, 48, 2, 2, tampa=0.02).P), "#FFFFFF"); B.poe(Q(Corpo([(0.02, 0.52, 0.52, 0, 0), (0.20, 0.54, 0.54, 0, 0), (0.42, 0.52, 0.52, 0, 0)], 12, 56, 2, 4, tampa=0.08).P), "#E0A35C"); B.poe(Q(Corpo([(0.38, 0.535, 0.535, 0, 0), (0.46, 0.53, 0.53, 0, 0), (0.50, 0.48, 0.48, 0, 0)], 8, 56, 2, 4, tampa=0.05).P), "#7A3B22")
    for i in range(12):
        a = i * math.pi / 6; z = 0.30 - 0.10 * (i % 3 == 0) - 0.05 * (i % 2); B.poe(Q(Tubo([(0.545 * math.cos(a), 0.545 * math.sin(a), 0.42), (0.555 * math.cos(a), 0.555 * math.sin(a), z)], [0.10, 0.075], 7, 12, 5).P), "#7A3B22", 0.0)
    for i in range(7):
        a = i * 2 * math.pi / 7; B.poe(Q(bola((0.32 * math.cos(a), 0.32 * math.sin(a), 0.56), 0.075, 8, 12)), "#E4452E", 0.016)


def banana(B, o, k=1.0, M=np.eye(3), casca=False):
    Q = lambda p: np.asarray(p, float) @ np.asarray(M).T * k + np.asarray(o, float)
    if casca:                                                    # casca aberta no chão
        for i in range(4):
            a = i * math.pi / 2 + 0.5; c, s = math.cos(a), math.sin(a); B.poe(Q(Tubo([(0, 0, 0.22), (0.16 * c, 0.16 * s, 0.20), (0.40 * c, 0.40 * s, 0.07), (0.66 * c, 0.66 * s, 0.05)], [0.08, 0.12, 0.12, 0.03], 16, 12, 4, A(0, 0, 1), 0.45).P), "#FFD83A", 0.020)
        B.poe(Q(Tubo([(0, 0, 0.20), (0.02, 0.0, 0.40)], [0.075, 0.045], 6, 12, 3).P), "#C99A2E", 0.018); return
    B.poe(Q(Tubo([(0.0, 0, -0.52), (-0.16, 0, -0.28), (-0.20, 0, 0.05), (-0.10, 0, 0.36), (0.04, 0, 0.54)], [0.05, 0.135, 0.150, 0.130, 0.045], 24, 16, 5).P), "#FFD83A"); B.poe(Q(Tubo([(0.04, 0, 0.54), (0.08, 0, 0.66)], 0.045, 5, 10, 3).P), "#8A6A2A", 0.016)


def celular(B, o, M=np.eye(3), k=1.0, cor="#5A3BC4"):
    """celular no plano x, z, tela para -y (a imagem da tela entra como figura)"""
    Q = lambda p: np.asarray(p, float) @ np.asarray(M).T * k + np.asarray(o, float); B.poe(Q(Corpo([(-0.60, 0.30, 0.045, 0, 0), (0.0, 0.31, 0.050, 0, 0), (0.60, 0.30, 0.045, 0, 0)], 10, 56, 7, 4, tampa=0.05).P), cor); g = np.linspace(-1, 1, 4); P = np.stack(np.meshgrid(g * 0.54, g * 0.26, indexing="ij"), -1); B.poe(Q(G.folha(np.stack([P[..., 1], np.full((4, 4), -0.058), P[..., 0]], -1))), "#2B1A5A", 0, chapado=True)


def sorvete(B, o, k=1.0, M=np.eye(3)):
    Q = lambda p: np.asarray(p, float) @ np.asarray(M).T * k + np.asarray(o, float); B.poe(Q(Tubo([(0, 0, 0.0), (0, 0, -0.55)], [0.22, 0.02], 10, 20, 3).P), "#E0A35C"); B.poe(Q(bola((0, 0, 0.12), 0.26, 16, 24)), "#7A4326"); B.poe(Q(bola((0.02, 0, 0.42), 0.21, 14, 20)), "#8E5233"); B.poe(Q(bola((0.02, 0, 0.66), 0.065, 8, 12)), "#E4452E", 0.016)


def mochila(B, C, M, o, cor="#F0503F"):
    """mochila nas costas (use o corpo C)"""
    B.poe(Corpo([(1.75, 0.46, 0.30, 0, 0.72), (2.2, 0.52, 0.34, 0, 0.74), (2.9, 0.44, 0.28, 0, 0.66), (3.05, 0.30, 0.18, 0, 0.62)], 22, 44, 2.6, 4, M=M, o=o).P, cor)
