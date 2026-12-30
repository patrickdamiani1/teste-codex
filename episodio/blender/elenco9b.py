"""Gente, bichos e objetos novos do EP09 completo: Otávio, Beto, seu Nilo, seu Tonico, dona Flora, o padeiro, o caranguejo barbeiro, a baleia, o peixe-lanterna e as coisas perdidas.

Tudo olha para -Y, com Z para cima. Onde diz "1 =", é a medida que vale 1 na unidade do desenho; quem chama escolhe o tamanho.
"""
import math
import numpy as np
import boneco as G
import elenco8 as E
import elenco9 as X
from boneco import A, LINHA, NEUTRO, TINTA, Cabeca, Corpo, Tubo, bola, fio, folha, giro, lin, mix, passo, rosto, sapato, uni
from elenco8 import calota, mecha, pt


nad = X.nadadeira


class Sub:
    """desenha uma peça pronta em outro lugar, giro e tamanho, dentro do mesmo boneco"""
    lagrimas = None

    def __init__(s, B, M=np.eye(3), o=(0, 0, 0), k=1.0):
        s.B, s.M, s.o, s.k = B, np.asarray(M, float), np.asarray(o, float), float(k)

    def q(s, P):
        return np.asarray(P, float) @ s.M.T * s.k + s.o

    def poe(s, P, cor, linha=LINHA, amb=1.0, chapado=False, pele=False):
        s.B.poe(s.q(P), cor, linha * s.k, amb, chapado, pele)

    def tinta(s, pts, larg, up, cor=TINTA, achata=0.45, n=16, m=8, cap=4):
        s.B.tinta(s.q(pts), np.asarray(larg, float) * s.k, np.asarray(up, float) @ s.M.T, cor, achata, n, m, cap)

    def parte(s, nome):
        pass


def aro(c, R, r, M=np.eye(3), n=40, m=10, a0=0.0, a1=2 * math.pi):
    """argola de raio R (plano x, y da matriz M) e grossura r"""
    f = abs(a1 - a0) > 6.2; a = np.linspace(a0, a1, n + 1); P = np.stack([np.cos(a) * R, np.sin(a) * R, 0 * a], 1) @ np.asarray(M).T + np.asarray(c, float); return Tubo(P, r, n * 2, m, 0 if f else 4, np.asarray(M) @ A(0, 0, 1)).P


# ---------------------------------------------------------------- chapéus, barba, dentes e pés
def quepe(B, K, cor, cor2, faixa="#1B2560", emblema="#FFC83A", z=0.62, r=0.86, alto=0.52, tomba=0.0, Q=None, aba=True, **k):
    """quepe (capitão ou fiscal): faixa, copa larga e viseira; K = cabeça onde ele fica (ou Q = função que leva ao lugar)"""
    R = giro(0, 0, tomba); P = Q or (lambda p: pt(K, np.asarray(p, float) @ R.T + A(0, 0, z))); f = lambda *S: Corpo(S, 18, 56, 2.0, 4, tampa=0.05).P
    B.poe(P(f((0.14, r * 1.00, r * 0.97, 0, 0.02), (0.30, r * 1.16, r * 1.13, 0, 0.0), (0.42 + 0.3 * (alto - 0.52), r * 1.26, r * 1.22, 0, -0.02), (alto, r * 1.10, r * 1.06, 0, 0.0))), cor); B.poe(P(f((-0.06, r * 1.0, r * 0.97, 0, 0.02), (0.05, r * 1.02, r * 0.99, 0, 0.02), (0.16, r * 1.03, r * 1.0, 0, 0.02))), faixa)
    a = np.linspace(-1, 1, 41) * math.pi; B.poe(Tubo(P(np.stack([np.sin(a) * r * 1.03, -np.cos(a) * r * 1.0 + 0.02, np.full(41, 0.155)], 1)), 0.030, 60, 8, 0).P, emblema, 0.014)
    if aba:
        b = np.linspace(-1, 1, 15) * 1.18; o = np.stack([np.sin(b) * r * 1.0, -np.cos(b) * r * 0.99 + 0.02, np.full(15, -0.03)], 1); g = []
        for q in np.linspace(0, 1, 7):
            w = np.cos(b * 0.98) ** 0.65; g.append(o + np.stack([np.sin(b) * 0.05 * q, -0.40 * q * w, -0.15 * q ** 1.6 * w], 1))
        g = np.array(g); B.poe(P(np.concatenate([g, (g + A(0, 0, 0.045))[:, ::-1]], 1)), cor2)
    c = A(0, -r * 1.02, 0.22); B.poe(P(bola(c, (0.125, 0.045, 0.125), 10, 18)), emblema, 0.018); return P


def capitao(B, K, c1="#FFFFFF", c2="#232B62", **k):
    """o chapéu do seu Nilo, com a âncora dourada"""
    P = quepe(B, K, c1, c2, "#2F3FA0", "#FFC83A", **k); ancora(B, P, A(0, -0.93 * k.get("r", 0.86) / 0.80, 0.235), 0.16); return P


def ancora(B, P, c, k, cor="#2F3FA0"):
    q = lambda L: P(np.asarray(c) + A(*[(x, 0, z) for x, z in L]) * k); n = uni(P(np.asarray(c) + A(0, -1, 0)) - P(np.asarray(c))); B.tinta(q([(0, 0.42), (0, -0.50)]), 0.15 * k, n, cor, n=6, m=6); B.tinta(q([(-0.26, 0.18), (0.26, 0.18)]), 0.13 * k, n, cor, n=5, m=6); B.tinta(q([(-0.46, -0.16), (-0.30, -0.44), (0, -0.55), (0.30, -0.44), (0.46, -0.16)]), 0.14 * k, n, cor, n=14, m=6)


def gorro(B, K, cor, cor2, **k):
    """gorro de lã de pescador, com a dobra"""
    calota(B, K, cor, mix(cor, "#FFFFFF", 0.25), ((-1, 0, 1), (86, 70, 55)), 0.16); a = np.linspace(0, 2 * np.pi, 41); s_ = np.sin(-a); z = 0.44 + 0.10 * s_; r = np.sqrt(np.maximum(0, 1 - (z / 1.02) ** 2)) + 0.13; P = np.stack([np.cos(a) * r, np.sin(a) * r * 0.97, z], 1); B.poe(Tubo(pt(K, P), 0.150, 72, 14, 0, pt(K, P) - K.c, 0.62).P, cor2)
    for i in range(20):
        b = a[2 * i]; p = P[2 * i]; q = uni(p * A(1, 1, 0.2)); B.tinta(pt(K, A(p + A(0, 0, -0.11) + q * 0.075, p + q * 0.110, p + A(0, 0, 0.11) + q * 0.075)), 0.026, K.M @ q, mix(cor2, TINTA, 0.45), n=6, m=5, cap=2)


def palha(B, K, cor="#F2C15A", cor2="#FF5D7E", flor=True, **k):
    """chapéu de palha de aba larga com flores"""
    f = lambda *S: Corpo(S, 18, 56, 2.0, 4, tampa=0.06).P; P = lambda p: pt(K, np.asarray(p, float) @ giro(0, -7, 0).T + A(0, 0.03, 0.56)); r = np.linspace(0.78, 1.66, 8)[:, None]; a = np.linspace(0, 2 * np.pi, 64, endpoint=False)[None]; z = 0.02 - 0.16 * passo(r, 0.95, 1.7) + 0.05 * np.sin(3 * a + 1) * passo(r, 1.0, 1.7); g = np.stack([r * np.cos(a), r * np.sin(a) * 0.97, z], -1); B.poe(P(np.concatenate([g, (g + A(0, 0, 0.05))[::-1]])), cor); B.poe(P(f((0.0, 0.86, 0.84, 0, 0), (0.24, 0.82, 0.80, 0, 0), (0.50, 0.68, 0.66, 0, 0))), mix(cor, "#FFFFFF", 0.12)); b = np.linspace(0, 2 * np.pi, 41); B.poe(Tubo(P(np.stack([np.cos(b) * 0.88, np.sin(b) * 0.86, np.full(41, 0.11)], 1)), 0.085, 60, 10, 0, A(0, 0, 1)).P, cor2)
    for x, c in ((-0.52, "#FFFFFF"), (-0.24, "#FFD23A"), (0.06, "#FF8FC0")) if flor else ():
        y = -math.sqrt(max(0.0, 0.92 ** 2 - x * x)); florzinha(B, P, A(x, y, 0.17), 0.15, c, uni(A(x, y, 0.35)))


def florzinha(B, P, c, k, cor="#FF8FC0", n=(0, -1, 0), miolo="#FFC83A"):
    n = uni(A(*n)); u = uni(np.cross(n, (0.1, 0.2, 1))); v = np.cross(n, u)
    for i in range(5):
        a = i * 2 * math.pi / 5; d = u * math.cos(a) + v * math.sin(a); B.poe(P(Tubo([np.asarray(c) + d * 0.35 * k, np.asarray(c) + d * 0.95 * k], [0.42 * k, 0.50 * k], 6, 10, 4, n, 0.35).P), cor, 0.012)
    B.poe(P(bola(np.asarray(c) + n * 0.10 * k, 0.40 * k, 8, 12)), miolo, 0.012)


def barba(B, K, cor="#F4F1FA", cor2="#FFFFFF", big=True, longa=1.0):
    """barba cheia, em gomos, e bigode"""
    for u, v, r, h in ((0.86, -0.30, 0.20, 0.02), (0.76, -0.54, 0.24, 0.05), (0.56, -0.74, 0.27, 0.10), (0.30, -0.88, 0.29, 0.14)):
        for s in (-1, 1):
            p, n = K.em(s * u, v, h); B.poe(bola(p - A(0, 0, 0.05 * longa), r, 14, 20), cor, 0.026)
    p, n = K.em(0, -0.92, 0.16); B.poe(Tubo([p, p - K.M @ A(0, 0.02, 0.26 * longa), p - K.M @ A(0, -0.04, 0.50 * longa)], [0.31, 0.27, 0.07], 14, 20, 6).P, cor, 0.026)
    if big:
        for s in (-1, 1):
            p, n = K.em(np.array([0.0, s * 0.18, s * 0.40, s * 0.58]), np.array([-0.415, -0.385, -0.44, -0.40]), 0.060); B.poe(Tubo(p, [0.10, 0.135, 0.105, 0.02], 18, 12, 5, n, 0.8).P, cor2, 0.022)


def dentes(B, K, v=-0.52, w=0.44, h=0.17, c=1.0, n=8, abre=0.0, brilho=0.0):
    """sorriso de dentadura: duas fileiras de dentões por cima da boca; abre = quanto os dentes se afastam"""
    a = np.linspace(-1, 1, 21); curva = lambda x: c * 0.16 * x * x; q = 0.05 + h * (1 + abre); t = np.concatenate([a, a[::-1]]); s = np.concatenate([np.ones(21), -np.ones(21)]); U = np.stack([(w + 0.05) * t, v + curva(t) + s * q * np.sqrt(np.maximum(0.12, 1 - np.abs(t) ** 4))], 1); K.mancha(B, U, "#8E1E44", 0.020, 5)
    for s in (1, -1):
        for i in range(n):
            x0, x1 = -1 + 2 * i / n, -1 + 2 * (i + 1) / n; x = np.array([x0 + 0.02, x1 - 0.02]); z0 = v + s * h * abre * 0.5 + s * 0.008; al = h * (1 - 0.25 * abs((x0 + x1) / 2) ** 3); L = [(x[0] * w, z0 + curva(x[0])), (x.mean() * w, z0 + curva(x.mean())), (x[1] * w, z0 + curva(x[1])), (x[1] * w, z0 + s * al * 0.8 + curva(x[1])), (x.mean() * w, z0 + s * al + curva(x.mean())), (x[0] * w, z0 + s * al * 0.8 + curva(x[0]))]; K.mancha(B, np.asarray(L), "#FFFFFF", 0.036, 2)
    U = np.vstack([U, U[:1]]); K.traco(B, U, 0.050, TINTA, 0.036, 60, 8)


def pe_descalco(B, p, k=1.0, giro_=0.0, cor="#E9B48E", pe=0.0):
    M = giro(giro_, pe, 0); o = np.asarray(p, float); Q = lambda P: np.asarray(P, float) @ M.T * k + o; U = bola((0, -0.10, 0.10), (0.215, 0.40, 0.175), 18, 28); U[..., 2] = np.maximum(U[..., 2], 0.012); B.poe(Q(U), cor, pele=True)
    for i, (x, r) in enumerate(((-0.150, 0.066), (-0.060, 0.070), (0.030, 0.070), (0.115, 0.066), (0.185, 0.056))):
        B.poe(Q(bola((x, -0.50 + 0.10 * abs(x), 0.065), (r, r * 1.15, r * 0.95), 8, 12)), cor, 0.014, pele=True)


def pe_chinelo(cor="#2F8FE8", tira="#FFC83A"):
    def f(B, p, k=1.0, giro_=0.0, pele="#E9B48E", pe=0.0):
        M = giro(giro_, pe, 0); o = np.asarray(p, float); Q = lambda P: np.asarray(P, float) @ M.T * k + o; pe_descalco(B, o + M @ A(0, 0, 0.075) * k, k, giro_, pele, pe); chinelo(B, Q, cor, tira)
    return f


def chinelo(B, Q=lambda p: np.asarray(p, float), cor="#2F8FE8", tira="#FFC83A", solto=False):
    """chinelo de dedo, sola em z = 0 a 0.08, bico para -Y"""
    a = np.linspace(0, 2 * np.pi, 48, endpoint=False); s_ = np.sin(a); x = np.cos(a) * (0.235 + 0.035 * -s_ - 0.040 * np.cos(2 * a + np.pi) * (s_ > 0)); y = s_ * 0.52 - 0.10; L = [np.stack([x * q, (y + 0.10) * q - 0.10, np.full(48, z)], 1) for q, z in ((1e-3, 0.0), (0.93, 0.0), (1.0, 0.02), (1.0, 0.065), (0.94, 0.085), (1e-3, 0.085))]; B.poe(Q(np.array(L)), cor); L = [np.stack([x * q, (y + 0.10) * q - 0.10, np.full(48, z)], 1) for q, z in ((0.90, 0.084), (0.86, 0.092), (1e-3, 0.092))]; B.poe(Q(np.array(L)), mix(cor, "#FFFFFF", 0.45), 0)
    h = 0.10 if solto else 0.20
    for s in (-1, 1):
        B.poe(Q(Tubo([(-0.02, -0.42, 0.09), (-0.02 + 0.06 * s, -0.36, 0.09 + h * 0.8), (0.17 * s, -0.12, 0.10 + h), (0.225 * s, 0.10, 0.075)], [0.030, 0.036, 0.040, 0.036], 20, 10, 4, A(0, 0, 1), 0.7).P), tira, 0.016)


def rente(B, K, c, c2, **k):
    """cabelo bem curtinho, que cabe embaixo do chapéu"""
    calota(B, K, c, c2, ((-1, -0.25, 0.10, 1), (128, 112, 74, 50)), 0.045)


def cachos(B, K, c, c2, **k):
    """cachinhos brancos só dos lados e atrás (cabem embaixo do chapéu)"""
    for s in (-1, 1):
        for y, z, r in ((-0.34, 0.16, 0.20), (-0.20, -0.14, 0.24), (0.10, 0.10, 0.27), (0.16, -0.30, 0.25), (0.50, 0.08, 0.28), (0.56, -0.32, 0.26), (0.88, 0.0, 0.26), (0.84, -0.36, 0.24)):
            q = math.sqrt(max(0.0, 1 - y * y - z * z)); B.poe(pt(K, bola((s * q * 0.98, y, z), r, 14, 18)), c2 if (y * 10) % 2 < 1 else c)


PESCA = dict(
    nilo=dict(tipo="adulto", pele=E.CLARA, iris="#3C7FD0", cabelo=(E.cab_careca, "#F4F1FA", "#FFFFFF"), chapeu=(gorro, "#F0503F", "#FF7A5E"), roupa="camisa", cor="#FFFDF6", cor2="#2F63C8", listras="#5C8FE8", calca="#35457F", sapato="#FFC83A", sola="#E8A81F", barba="#F4F1FA"),
    nilo_jovem=dict(tipo="adulto", pele=E.CLARA, iris="#3C7FD0", cabelo=(rente, "#5A3A2A", "#8A5C40"), chapeu=(capitao, "#FFFFFF", "#232B62"), roupa="camisa", cor="#2F4FA8", cor2="#FFC83A", calca="#FFFDF6", sapato="#2B2550", sola="#8A86B8", botoes=True, barba="#6A4430"),
    tonico=dict(tipo="adulto", pele=E.MORENA, iris="#6A3A20", cabelo=(rente, "#5C5470", "#8A829C"), chapeu=(E.bone, "#3DBB6E", "#FFE07A"), roupa="camisa", cor="#FFB13A", cor2="#FF7A3A", listras="#FFD27A", bolso=True, calca="#3E9FD8", sapato="#2F8FE8", bigode="#5C5470", manga="curta", pes=(pe_descalco, pe_chinelo())),
    flora=dict(tipo="adulto", pele=E.PARDA, iris="#7A4A2A", cabelo=(cachos, "#EDE9F6", "#FFFFFF"), chapeu=(palha, "#F2C15A", "#FF5D7E"), roupa="vestido", cor="#8E63D8", cor2="#FFD23A", bolinhas="#FFC6E4", avental_h="#7FD6A0", sapato="#FF5D7E", cilios=True, brinco="#FF5D7E", manga="curta"),
    padeiro=dict(tipo="adulto", pele=E.BEGE, iris="#6A3A20", cabelo=(rente, "#3A2430", "#5E4450"), chapeu=(E.touca, "#FFFFFF", "#FFE3B0"), roupa="camisa", cor="#FFFDF6", cor2="#FF8A5E", calca="#6E86C8", sapato="#5A3A2E", sola="#E8D8C8", avental="#FFE3B0", bigode="#3A2430", manga="curta"),
)
PESCA["tonico2"] = dict(PESCA["tonico"], pes=(pe_chinelo(), pe_chinelo()))
E.FICHAS.update(PESCA)


def com_barba(cor):
    return lambda a, C, Kb: (a.parte("cabeca"), barba(a, Kb, cor, mix(cor, "#FFFFFF", 0.35 if cor.upper() > "#C" else 0.10)))


# ---------------------------------------------------------------- Beto, o fiscal
def beto(B, e=None, infla=0.0, t=0.0, bate=1.0, quepe_=True, dente=0.0, voa=0.0):
    """1 = raio do corpo (murcho)"""
    K = X.baiacu(B, e, infla, t, bate)
    if quepe_:
        quepe(B, K, "#2F63C8", "#1B2560", "#1B2560", "#FFC83A", z=0.80 + 0.24 * infla + voa, r=0.56, alto=0.44, tomba=-7 + 14 * voa)
    if dente > 0:
        dentes(B, K, -0.40, 0.56 * dente, 0.21 * dente, 1.0, 8, 0.10)
    return K


def sardinha(B, e=None, t=0.0, bone=False, i=0):
    """sardinha em pé, com cara de quem vai trabalhar; 1 = raio do rosto (rosto no zero, cauda para baixo)"""
    e = dict(NEUTRO, **(e or {})); e["t"] = t; K = Cabeca((0, 0, 0), e, (0.80, 0.66, 0.92)); w = 0.10 * math.sin(3.1 * t + i); T = Tubo([(0, 0.02, 0.92), (0, 0.02, 0.60), (0, 0.02, 0.0), (0.02 * w, 0.05, -0.9), (w * 0.6, 0.06, -1.9), (w, 0.08, -2.7)], [0.10, 0.60, 0.80, 0.74, 0.46, 0.16], 40, 40, 6, A(0, 1, 0), 0.84); P = T.P; f = passo(-(P[..., 1] - 0.03) / 0.5, 0.05, 0.75)[..., None]; B.poe(P, lin("#5F8FD8") * (1 - f) + lin("#F2F7FF") * f)
    for s in (-1, 1):
        B.poe(nad((s * 0.10 + w, 0.08, -2.62), (s * 0.62 + w * 1.5, 0.10, -3.25), [0.12, 0.26, 0.08], A(0, 1, 0), 0.25), "#5F8FD8"); B.poe(nad((s * 0.72, 0.0, -0.75), (s * 1.20, -0.02, -1.15 + 0.12 * math.sin(5 * t + i + s)), [0.10, 0.20, 0.07], A(0, 1, 0), 0.25), "#5F8FD8")
    rosto(B, K, 0.35, 0.10, 0.17, 0.21, "#2F63C8", (0.13, 0.40, 0.085), -0.42)
    if bone:
        quepe(B, K, "#F0503F", "#8E2436", "#8E2436", "#FFC83A", z=0.66, r=0.60, alto=0.46, tomba=-6)
    return K


# ---------------------------------------------------------------- Otávio, o polvo gigante (1 = raio da cabeça)
ROXO, ROXO2, ROXO3, VENTOSA = "#8468E0", "#6A50C8", "#A992F2", "#FFB3D9"


def tentaculo(B, pts, r=(0.30, 0.25, 0.17, 0.05), vent=1, n=46, cor=ROXO, lado=1, m=20, linha=LINHA, up=None):
    """pts = caminho da base à ponta; as ventosas ficam do lado de dentro da curva (ou no lado up)"""
    T = Tubo(pts, r, n, m, 6, up); u = np.linspace(0, 1, T.P.shape[0])[:, None, None]; B.poe(T.P, lin(ROXO2) * (1 - passo(u, 0, 0.35)) + lin(cor) * passo(u, 0, 0.35) * np.ones((1, m, 1)), linha)
    if vent:
        L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(T.C, axis=0), axis=1))]); x, i = L[-1] * 0.10, 0
        while x < L[-1] * 0.94:
            t = np.interp(x, L, np.linspace(0, 1, n)); R = np.interp(t, np.linspace(0, 1, n), T.R); j = min(n - 2, max(1, int(t * (n - 1)))); d = T.T[j]; c = (T.C[min(n - 1, j + 4)] + T.C[max(0, j - 4)]) / 2 - T.C[j]
            q = uni(np.asarray(up, float)) if up is not None else uni(c) if np.linalg.norm(c) > 1e-3 else A(0, -1, 0.2); q = uni(q - (q @ d) * d); w = np.cross(d, q); s = 0.36 * (-1) ** i; nn = uni(q + w * s); p = T.C[j] + nn * R * 0.96; k = R * 0.42; M = np.stack([uni(np.cross(nn, d)), nn, d], 1); P = bola((0, 0, 0), (k, k * 0.42, k), 7, 12) @ M.T + p; B.poe(P, VENTOSA, linha * 0.45); x += max(0.05, R * 0.62); i += 1
    return T


def solta(i, t, amp=1.0, desce=1.0, abre=1.0):
    """caminho de um tentáculo solto na água (i de 0 a 7), balançando devagar"""
    a = math.pi / 8 + i * math.pi / 4; d = A(math.sin(a), -math.cos(a), 0); q = [d * 0.40 + A(0, 0.04, -0.76), d * 0.86 * abre + A(0, 0, -1.06)]; w = lambda j: 0.16 * amp * math.sin(t * 1.6 - j * 0.85 + i * 1.7); l = np.cross(d, (0, 0, 1))
    for j in range(1, 6):
        q.append(d * (0.92 + 0.40 * j * (1 - 0.055 * j)) * abre + l * w(j) * j * 0.55 + A(0, 0, -1.00 - 0.34 * j * desce + 0.055 * j * j * (1.4 - desce) + w(j + 1) * 0.8 * j * 0.4))
    return q


class CabPolvo(Cabeca):
    """a cabeça sobe e cai para trás, como um balão; tudo o que gruda nela acompanha"""
    alto, treme_ = 0.74, 0.0

    def incha(s, p):
        d = uni(p); f = passo(d @ uni(A(0, 0.42, 1)), -0.05, 0.98); p = p * (1 + (s.alto + s.treme_) * f)[..., None]; p = np.array(p); p[..., 1] += 0.16 * f; return p


def otavio(B, e=None, t=0.0, tent=None, pup=None, oculos=True, viseira=True, gravata=True, bebe=False, sem=(), corpo=True, lente=None, dado=None):
    """polvo atendente; tent = {i: [pontos]} para os tentáculos que a cena comanda (os outros balançam sozinhos). Devolve (K, {i: Tubo})"""
    e = dict(NEUTRO, **(e or {})); e["t"] = t; pup = 1.30 + 0.45 * min(1.0, e["agua"]) if pup is None else pup; r = A(1.0, 0.94, 0.90) if not bebe else A(1.0, 0.96, 0.92); K = CabPolvo((0, 0, 0), e, r); K.alto = 0.74 if not bebe else 0.42; K.treme_ = 0.012 * math.sin(t * 2.1); P = bola((0, 0, 0), r, 62, 88); d = uni(P); P = K.incha(P); z = d[..., 2]
    C = lin(ROXO) + (lin(ROXO3) - lin(ROXO)) * passo(-z, 0.05, 0.9)[..., None]; g = np.random.default_rng(5)
    for v, w in (((0.55, 0.10, 0.80), 0.955), ((-0.50, 0.30, 0.78), 0.965), ((0.10, 0.62, 0.80), 0.95), ((-0.16, -0.12, 0.98), 0.984), ((0.86, 0.44, 0.40), 0.97), ((-0.90, 0.30, 0.42), 0.975), ((0.30, -0.24, 0.92), 0.99), ((0.36, 0.90, 0.30), 0.96), ((-0.40, 0.86, 0.36), 0.96)):
        k = passo(d @ uni(A(*v)), w, w + 0.012)[..., None]; C = C * (1 - k) + lin(ROXO2) * k
    if corpo:
        B.poe(P @ K.M.T + K.c, C)
    S = 1 - e["palp"]; fe = e["feliz"] > 0.5; ab = 0.0 if fe else float(np.clip(0.86 * S * min(1.15, e["olho"]), 0, 1)); ang = e["palp_ang"] * 1.6; re = 0.335 if not bebe else 0.36; olhos = []
    for s in (-1, 1):                                            # os mesmos olhos do gigante da prévia
        p, n = K.em(s * 0.43, 0.17, -0.10); M = K.M @ giro(s * 12, 4, -s * ang); U = Sub(B, M, p, re); X.olhao(U, ab, e["gx"] * 0.9, e["gy"] * 0.9, pup, t, (ROXO2, ROXO3, ROXO), True); olhos.append((p, M))
        if fe:
            a = np.linspace(-1, 1, 9) * 1.15; B.tinta(U.q(np.stack([0.80 * np.sin(a), -1.16 + 0.16 * np.abs(np.sin(a)) ** 2 * 1.6, 0.42 * np.cos(a) - 0.16], 1)), [0.05, 0.085, 0.085, 0.085, 0.05], M @ A(0, -1, 0), n=22, m=8)
    if e["agua"] > 0.05 and not fe:                              # lágrima: a água junta na pálpebra de baixo e escorre
        ag = min(1.0, e["agua"])
        for s, (p, M) in zip((-1, 1), olhos):
            a = np.linspace(-1, 1, 11) * 0.92; U = Sub(B, M, p, re); B.poe(Tubo(U.q(np.stack([0.86 * np.sin(a), -1.13 * np.cos(a * 0.75), -0.70 * ab * np.cos(a * 1.25) + 0.05], 1)), np.array([0.02, 0.06, 0.09, 0.06, 0.02]) * (0.35 + 0.65 * ag) * re * 1.35, 24, 10, 3).P, "#CFF1FF", 0.0, chapado=True)
            for j in range(2 if ag > 0.45 else 0):
                u = ((t * 0.62 + 0.5 * j + 0.23 * (s > 0)) % 1.0); q, n = K.em(s * (0.50 + 0.03 * u), -0.13 - 0.52 * u * u, 0.03); z_ = min(1, u * 6) * min(1, (1 - u) * 5) * ag; B.poe(bola(q, (0.050 * z_ + 1e-4, 0.040 * z_ + 1e-4, 0.075 * z_ + 1e-4), 10, 14), "#BFEBFF", 0.010)
    rosto(B, K, 0.43, 0.17, 1e-3, 1e-3, ROXO, (0.42, 0.48, 0.115), -0.42)
    for s in (-1, 1):
        K.mancha(B, G.oval(s * 0.74, -0.26, 0.13, 0.085, 22), "#FF8FC8", 0.005, 3)
    if oculos and not bebe:                                      # oclinhos na ponta do nariz
        for s in (-1, 1):
            p, n = K.em(s * 0.30, -0.13, 0.30); M = K.M @ giro(s * 6, -8) @ A([1, 0, 0], [0, 0, 1], [0, -1, 0]).T; B.poe(aro(p, 0.205, 0.028, M, 30, 8), "#FFC83A", 0.014)
        p, _ = K.em(np.array([-0.10, 0, 0.10]), np.array([-0.13, -0.09, -0.13]), 0.32); B.poe(Tubo(p, 0.026, 10, 8, 3).P, "#FFC83A", 0.014)
    if viseira and not bebe:                                     # viseira verde de atendente
        h = 0.70; f = lambda a, h_, q=0.0: K.incha(np.stack([np.sin(a) * r[0] * np.sqrt(1 - h_ * h_), -np.cos(a) * r[1] * np.sqrt(1 - h_ * h_), r[2] * h_ + 0 * a], -1)) * (1 + q); a = np.linspace(-1, 1, 17) * 1.12; o = f(a, h, 0.02); w = np.cos(a * 0.98)[:, None] ** 0.55; L = np.array([o + (A(0, -0.70, 0) * w * q + np.stack([np.sin(a) * 0.12 * q, 0 * a, 0.20 * q * w[:, 0] - 0.16 * q * q], 1)) for q in np.linspace(0, 1, 7)]); B.poe(pt(K, np.concatenate([L, (L + A(0, 0, 0.05))[:, ::-1]], 1)), "#46E6B0", 0.026, chapado=True); b = np.linspace(-1, 1, 61) * math.pi; o = f(b, h, 0.012); B.poe(Tubo(pt(K, o), 0.062, 90, 10, 0, pt(K, o) - K.c, 0.6).P, "#1F8F78")
    if corpo:
        B.poe(bola((0, 0.02, -0.80), (0.74, 0.70, 0.36), 18, 40), ROXO2)
    if gravata and not bebe:
        c = K.c + A(0, -0.86, -0.80); [B.poe(Tubo([c, c + A(s * 0.17, 0.0, 0.06), c + A(s * 0.32, 0.03, 0.0)], [0.05, 0.14, 0.16], 10, 14, 4, A(0, -1, 0), 0.55).P, "#F0503F", 0.024) for s in (-1, 1)]; B.poe(bola(c - A(0, 0.03, 0), 0.085, 10, 14), "#FFC83A", 0.020)
    T = {}; R = (0.27, 0.24, 0.17, 0.045) if not bebe else (0.30, 0.25, 0.17, 0.06)
    for i in range(8):
        if i in sem:
            continue
        q = (tent or {}).get(i); kw = {}
        if isinstance(q, dict):
            kw = {k_: v for k_, v in q.items() if k_ != "p"}; q = q["p"]
        T[i] = tentaculo(B, q if q is not None else solta(i, t) if not bebe else [p * A(0.92, 0.92, 0.72) for p in solta(i, t * 1.6, 0.8, 0.55, 0.62)[:5]], kw.pop("r", R), vent=kw.pop("vent", 1), **kw)
    return K, T


# ---------------------------------------------------------------- caranguejo barbeiro (1 = meia largura do casco)
def caranguejo(B, e=None, t=0.0, garra=(None, None), corta=0.0, pente=False, avental=True):
    """garra = (esquerda, direita): pontos da pinça no espaço local; corta = abre e fecha a tesoura"""
    e = dict(NEUTRO, **(e or {})); e["t"] = t; V, V2 = "#FF5A3C", "#FF9A6E"; K = Cabeca((0, 0, 0), e, (1.0, 0.74, 0.62)); P = bola((0, 0, 0), K.r, 34, 56); w = passo(-P[..., 2], 0.05, 0.35)[..., None]; C = lin(V) * (1 - w) + lin("#FFD9A8") * w; d = uni(P)
    for v in ((0.4, 0.1, 0.9), (-0.35, 0.3, 0.88), (0.05, 0.5, 0.86), (0.75, 0.2, 0.62), (-0.78, 0.1, 0.6)):
        k = passo(d @ uni(A(*v)), 0.965, 0.985)[..., None]; C = C * (1 - k) + lin("#D93A2A") * k
    B.poe(P @ K.M.T, C)
    for s in (-1, 1):                                            # olhos em cima de hastes
        a, b = pt(K, (s * 0.26, -0.42, 0.42)), pt(K, (s * 0.31, -0.52, 0.98 + 0.03 * math.sin(t * 2 + s))); B.poe(Tubo([a, b], [0.075, 0.065], 8, 12, 3).P, V); X_ = Cabeca(b + A(0, 0, 0.10), dict(e, yaw=e["yaw"], pitch=e["pitch"]), (0.215, 0.205, 0.225)); B.poe(bola((0, 0, 0), X_.r, 16, 22) @ X_.M.T + X_.c, "#FFFFFF"); p = e["palp"]; gx, gy = e["gx"] * 0.055 - s * 0.03, e["gy"] * 0.05
        if e["feliz"] > 0.5 or p > 0.9:
            q = np.linspace(-1, 1, 7) * 1.2; X_.traco(B, np.stack([0.115 * np.sin(q), (0.09 if e["feliz"] > 0.5 else -0.05) * np.cos(q) - 0.02], 1), 0.050, h=0.006, n=12, m=8)
        else:
            X_.mancha(B, G.oval(gx, gy, 0.088, 0.115 * e["olho"], 18, corta=p if p > 0.05 else None), "#1B0A48", 0.006, 3); X_.mancha(B, G.oval(gx - 0.03, gy + 0.045, 0.030, 0.034, 10), "#FFFFFF", 0.012, 2)
        y = e["sy_e"] if s < 0 else e["sy_d"]; g = math.radians(-(e["sa_e"] if s < 0 else e["sa_d"]) * s); q = A((-0.17 * math.cos(g), -0.17 * math.sin(g)), (0, 0.02), (0.17 * math.cos(g), 0.17 * math.sin(g))); c = X_.c + A(0, -0.10, 0.31 + 0.10 * y); B.poe(Tubo([c + A(x_, 0, z_) for x_, z_ in q], [0.036, 0.046, 0.036], 10, 8, 3).P, TINTA, 0, chapado=True)
        for i in range(3):                                       # perninhas
            f = t * 6 + i * 2.1 + s; q = A(s * (0.72 - 0.10 * i), -0.10 + 0.24 * i, -0.34); m_ = q + A(s * 0.42, 0.04 + 0.05 * i, 0.10 + 0.03 * math.sin(f)); z = q + A(s * 0.62, 0.02 + 0.10 * i, -0.52 + 0.05 * max(0, math.sin(f))); B.poe(Tubo([q, m_, z], [0.085, 0.075, 0.025], 12, 10, 3).P, V)
        g_ = garra[0 if s < 0 else 1]; g_ = A(*g_) if g_ is not None else A(s * 1.34, -0.50, 0.34 + 0.05 * math.sin(t * 2.4 + s)); o = A(s * 0.78, -0.30, 0.02); m_ = (o + g_) / 2 + A(s * 0.30, 0.02, -0.16); B.poe(Tubo([o, m_, g_], [0.10, 0.115, 0.10], 16, 14, 4).P, V); d_ = uni(A(-s * 0.10, -0.12, 1.0)); ab = 20 + 30 * (0.5 + 0.5 * math.sin(t * 16)) * corta if corta else 44
        c = g_ + d_ * 0.24; B.poe(bola(c, (0.33, 0.22, 0.30), 18, 26), V); R = lambda a_: A(math.sin(math.radians(a_)), -0.10, math.cos(math.radians(a_)))
        for l, w_ in ((-1, 0.17), (1, 0.13)):                    # os dois dedos da pinça, bem separados
            q0 = c + R(l * 40) * 0.20; q1 = q0 + R(l * (ab + 14)) * 0.30; q2 = q1 + R(l * (ab - 38)) * 0.24; q3 = q2 + R(l * (ab - 92)) * 0.12; B.poe(Tubo([q0, q1, q2, q3], [w_, w_ * 1.05, w_ * 0.75, 0.02], 20, 14, 5, A(0, -1, 0), 0.72).P, V if l < 0 else V2)
    a = np.linspace(-1, 1, 9); red = e["abre"]
    if red > 0.03:
        q = np.linspace(0, 2 * np.pi, 24, endpoint=False); K.mancha(B, np.stack([0.17 * np.cos(q), -0.16 + red * 0.8 * np.sin(q)], 1), "#4A1036", 0.012, 4)
    else:
        K.traco(B, np.stack([0.20 * a, -0.17 + 0.07 * a * a * (1 if e["boca_c"] >= 0 else -1)], 1), 0.040, h=0.010)
    for s in (-1, 1):                                            # bigodinho
        p, n = K.em(np.array([0.02 * s, s * 0.16, s * 0.34, s * 0.46]), np.array([-0.05, -0.04, -0.09, 0.02]), 0.035); B.poe(Tubo(p, [0.050, 0.070, 0.050, 0.012], 14, 10, 4, n, 0.8).P, "#4A2030", 0.016)
    if avental:
        x = np.linspace(-0.52, 0.52, 9); z = np.linspace(-0.30, -0.56, 6); L = np.array([[K.em(x_ * (1 - 0.10 * (z_ + 0.30)), z_, 0.02)[0] for x_ in x] for z_ in z]); B.poe(np.concatenate([L, (L + A(0, 0.03, 0))[:, ::-1]], 1), "#FFFFFF", 0.018)
    return K


# ---------------------------------------------------------------- caracol, baleia, peixe-lanterna, galinha
def caracol(B, e=None, t=0.0):
    """1 = raio da concha"""
    e = dict(NEUTRO, **(e or {})); e["t"] = t; P = Tubo([(0, 1.35, 0.10), (0, 0.5, 0.18), (0, -0.7, 0.20), (0, -1.35, 0.42)], [0.06, 0.34, 0.36, 0.30], 26, 20, 6).P; P[..., 2] = np.maximum(P[..., 2], 0.0); B.poe(P, "#FFD39A"); c = A(0, 0.42, 0.98); P = bola((0, 0, 0), (0.56, 0.98, 0.94), 28, 44); an = np.arctan2(P[..., 2], P[..., 1]); ra = np.hypot(P[..., 1] / 0.98, P[..., 2] / 0.94); w = passo(np.sin(an + ra * 9.0), -0.25, 0.10)[..., None]; B.poe(P + c, lin("#FF8A5E") * (1 - w) + lin("#FFC24A") * w)
    for s in (-1, 1):
        q = np.linspace(0.5, 4.6 * math.pi, 46); r_ = 0.90 * q / (4.6 * math.pi); y, z = r_ * np.cos(q) * 0.98, r_ * np.sin(q) * 0.94; x = 0.56 * np.sqrt(np.maximum(0, 1 - r_ ** 2)); n_ = np.stack([s * np.maximum(0.2, x), y * 0.3, z * 0.3], 1); B.tinta(c + np.stack([s * (x + 0.01), y, z], 1), 0.055, n_, TINTA, n=80, m=6)
    K = Cabeca((0, -1.50, 0.62), e, (0.42, 0.42, 0.42)); B.poe(bola((0, 0, 0), K.r, 20, 28) @ K.M.T + K.c, "#FFD39A")
    for s in (-1, 1):
        a, b = pt(K, (s * 0.18, -0.04, 0.34)), pt(K, (s * 0.26, -0.10, 0.78 + 0.03 * math.sin(t * 3 + s))); B.poe(Tubo([a, b], [0.055, 0.045], 8, 10, 3).P, "#FFD39A", 0.024); B.poe(bola(b, 0.115, 12, 16), "#FFFFFF", 0.024); B.poe(bola(b + K.M @ A(0.01 * s, -0.075, 0.0), (0.055, 0.045, 0.065), 8, 12), "#1B0A48", 0, chapado=True)
    a = np.linspace(-1, 1, 7); K.traco(B, np.stack([0.15 * a, -0.10 + 0.05 * a * a], 1), 0.036, h=0.006); return K


def baleia(B, e=None, t=0.0, f=0.0, abre=0.0):
    """1 = meia altura do corpo; comprida para +Y; dá para ficar em pé em cima da cabeça (z = 1.0, y = 0.2)"""
    e = dict(NEUTRO, **(e or {})); e["t"] = t; n, m = 60, 64; y = np.linspace(0, 1, n); perf = np.sqrt(np.clip(1 - ((y - 0.30) / 0.30) ** 2, 0, 1)) * (y < 0.30) + (y >= 0.30) * (1 - passo(y, 0.30, 1.02) * 0.93); perf[0] = 0.0; Y = -1.35 + 5.2 * y; zc = 0.55 * passo(y, 0.45, 1.0) + 0.22 * math.sin(f) * passo(y, 0.5, 1.0); a = np.linspace(0, 2 * np.pi, m, endpoint=False); P = np.stack([1.12 * perf[:, None] * np.cos(a), Y[:, None] * np.ones(m), perf[:, None] * np.sin(a) * (1.0 - 0.08 * (np.sin(a) < 0)) + zc[:, None]], -1); s_ = np.sin(a)[None] * np.ones((n, 1)); li = -0.22 + 0.55 * passo(y, 0.25, 0.75)[:, None] * -1; w = passo(li - s_, 0, 0.05); est = (np.sin(a[None] * 26) > 0.72) * passo(y, 0.10, 0.18)[:, None] * (1 - passo(y, 0.45, 0.55))[:, None]; C = lin("#3F8FE0") * (1 - w[..., None]) + (lin("#F4FAFF") * (1 - 0.35 * est[..., None]) + lin("#8FB8E8") * 0.35 * est[..., None]) * w[..., None]; B.poe(P[:, ::-1], C[:, ::-1])
    for s in (-1, 1):
        q = 0.32 * math.sin(f - 0.8 + 0.2 * s); B.poe(Tubo([(s * 0.95, 0.35, -0.42), (s * 1.55, 0.80, -0.72 + q * 0.5), (s * 1.95, 1.35, -0.86 + q)], [0.26, 0.36, 0.05], 18, 16, 5, A(0, 0.2, 1), 0.28).P, "#2F78C8"); zt = 0.77 + 0.40 * math.sin(f - 0.6); B.poe(Tubo([(0, 3.70, 0.55 + 0.22 * math.sin(f)), (s * 0.62, 4.20, zt), (s * 1.10, 4.62, zt + 0.10 * math.sin(f - 1.0))], [0.20, 0.34, 0.04], 16, 16, 5, A(0, 0, 1), 0.30).P, "#2F78C8")
    K = Cabeca((0, 0.10, 0), dict(e, yaw=0, pitch=0, rol=0), (1.12, 1.45, 0.98)); fe = e["feliz"] > 0.5; p = max(e["palp"], 0.0)
    for s in (-1, 1):                                            # olhos dos lados da frente
        if fe or p > 0.9:
            q = np.linspace(-1, 1, 9) * 1.2; K.traco(B, np.stack([s * 0.70 + 0.12 * np.sin(q), 0.13 + (0.10 if fe else -0.07) * np.cos(q)], 1), 0.050, h=0.01, n=14, m=8)
        else:
            K.mancha(B, G.oval(s * 0.70, 0.14, 0.135, 0.155, 24), "#FFFFFF", 0.008, 3); K.mancha(B, G.oval(s * 0.70 + e["gx"] * 0.045, 0.14 + e["gy"] * 0.04, 0.088, 0.112 * e["olho"], 20, corta=p if p > 0.05 else None), "#1B0A48", 0.014, 3); K.mancha(B, G.oval(s * 0.70 - 0.03, 0.19, 0.030, 0.034, 10), "#FFFFFF", 0.022, 2)
        K.mancha(B, G.oval(s * 0.80, -0.14, 0.11, 0.065, 20), "#FF9DB8", 0.010, 3)
    a = np.linspace(-1, 1, 15); ab = max(0.0, e["abre"]) + abre
    if ab > 0.04:
        U = np.concatenate([np.stack([0.60 * a, -0.17 + 0.17 * a * a], 1), np.stack([0.60 * a[::-1], -0.19 + 0.17 * a[::-1] ** 2 - 1.2 * ab * (1 - a[::-1] ** 2)], 1)]); K.mancha(B, U, "#4A1036", 0.012, 5); K.traco(B, np.vstack([U, U[:1]]), 0.045, h=0.020, n=60, m=8)
    else:
        K.traco(B, np.stack([0.62 * a, -0.18 + 0.18 * a * a], 1), 0.050, h=0.012, n=40, m=8)
    B.poe(Tubo([(0, 0.45, 0.93), (0, 0.45, 1.02)], [0.16, 0.15], 6, 24, 0).P, "#2F78C8", 0.020); B.poe(bola((0, 0.45, 1.005), (0.115, 0.115, 0.02), 6, 20), "#1B2A78", 0, chapado=True); return K


def lanterna(B, e=None, t=0.0, acesa=1.0):
    """peixe-lanterna gordinho; 1 = raio do corpo. Devolve o lugar da lâmpada"""
    e = dict(NEUTRO, **(e or {})); e["t"] = t; K = Cabeca((0, 0, 0), e, (0.98, 1.05, 0.92)); P = bola((0, 0, 0), K.r, 34, 50); C = lin("#3E4E9E") + (lin("#7FA0E8") - lin("#3E4E9E")) * passo(-P[..., 2], 0.0, 0.7)[..., None]; B.poe(P @ K.M.T, C)
    for s in (-1, 1):
        q = 0.25 * math.sin(t * 7 + s); B.poe(pt(K, X.nadadeira((s * 0.90, 0.15, -0.05), (s * 1.42, 0.45, 0.05 + q), [0.10, 0.22, 0.10], A(0, 0, 1), 0.22)), "#2F9BC8"); B.poe(pt(K, X.nadadeira((0, 0.95, 0), (0.15 * math.sin(t * 6), 1.55, 0.36 * s), [0.12, 0.24, 0.12], A(1, 0, 0), 0.22)), "#2F9BC8")
    e2 = dict(e); rosto(B, K, 0.36, 0.20, 0.19, 0.22, "#2F9E78", (0.12, 0.34, 0.075), -0.9, False); a = np.linspace(-1, 1, 21); w, v = 0.66, -0.36; U = np.concatenate([np.stack([w * a, v + 0.24 * a * a], 1), np.stack([w * a[::-1], v - 0.20 + 0.44 * a[::-1] ** 2], 1)]); K.mancha(B, U, "#2B0E3A", 0.012, 4)
    for i in range(7):                                           # dentinhos
        x = -0.75 + 0.25 * i; c = v + 0.24 * x * x; K.mancha(B, A((w * x - 0.055, c), (w * x + 0.055, c), (w * x, c - 0.13)), "#FFFFFF", 0.022, 2)
    K.traco(B, np.vstack([U, U[:1]]), 0.040, h=0.022, n=60, m=8); q = [pt(K, v) for v in ((0, -0.30, 0.86), (0, -0.55, 1.42), (0.05 * math.sin(t * 2.3), -1.10, 1.60), (0.08 * math.sin(t * 2.3), -1.52, 1.24 + 0.05 * math.sin(t * 3)))]; B.poe(Tubo(q, [0.050, 0.036, 0.030, 0.034], 26, 10, 3).P, "#2F3C88", 0.022); L = q[-1]; B.poe(bola(L, 0.20, 16, 20), mix("#5A6478", "#FFF7B8", acesa), 0.030, chapado=acesa > 0.5); return K, L


def galinha(B, e=None, t=0.0):
    """1 = raio do corpo; sentada (z = 0 embaixo)"""
    e = dict(NEUTRO, **(e or {})); e["t"] = t; B.poe(Tubo([(0, 1.05, 1.15), (0, 0.35, 0.72), (0, -0.45, 0.70), (0, -0.72, 1.35), (0, -0.74, 1.70)], [0.22, 0.72, 0.66, 0.42, 0.36], 34, 28, 7).P, "#FFFFFF"); K = Cabeca((0, -0.76, 1.78), e, (0.40, 0.40, 0.40)); B.poe(bola((0, 0, 0), K.r, 20, 28) @ K.M.T + K.c, "#FFFFFF"); B.poe(pt(K, Tubo([(0, -0.36, -0.03), (0, -0.62, -0.08)], [0.10, 0.02], 8, 12, 3).P), "#FFA52B", 0.022); B.poe(pt(K, bola((0, -0.36, -0.24), (0.065, 0.06, 0.11), 8, 12)), "#F0503F", 0.018)
    for y, r in ((-0.20, 0.10), (-0.02, 0.13), (0.16, 0.10)):
        B.poe(pt(K, bola((0, y, 0.40), (0.07, r, 0.14), 8, 12)), "#F0503F", 0.018)
    for s in (-1, 1):
        K.mancha(B, G.oval(s * 0.19, 0.05, 0.055, 0.070, 14), "#1B0A48", 0.01, 2); K.mancha(B, G.oval(s * 0.19 - 0.015, 0.075, 0.018, 0.020, 8), "#FFFFFF", 0.018, 1); B.poe(Tubo([(s * 0.58, -0.20, 0.92), (s * 0.72, 0.30, 0.74), (s * 0.50, 0.86, 0.95)], [0.20, 0.34, 0.05], 16, 16, 5, A(s, 0, 0), 0.32).P, "#F0ECFA")
    return K


# ---------------------------------------------------------------- objetos
def pao(B, Q=lambda p: np.asarray(p, float), mordida=False):
    """sanduíche triangular de queijo, 1 = lado; deitado no plano x, y"""
    V = A((-0.50, 0.29), (0.50, 0.29), (0.0, -0.58)); L = []
    for i in range(3):
        a, b, c = V[i - 1], V[i], V[(i + 1) % 3]; d0, d1 = uni(a - b), uni(c - b)
        for u in np.linspace(0, 1, 6):
            L.append(b + d0 * 0.10 * (1 - u) ** 2 + d1 * 0.10 * u ** 2)
    L = np.array(L); pr = lambda z0, z1, k=1.0: np.array([np.column_stack([L * q, np.full(len(L), z)]) for q, z in ((1e-3, z0), (0.96 * k, z0), (1.0 * k, z0 + 0.02), (1.0 * k, z1 - 0.02), (0.96 * k, z1), (1e-3, z1))])
    for z0, z1, c, k in ((-0.17, -0.04, "#FFE9C0", 1.0), (0.04, 0.17, "#FFE9C0", 1.0)):
        P = pr(z0, z1, k); C = np.where((np.linalg.norm(P[..., :2], axis=-1) > 0.0)[..., None], lin(c), lin(c)); C[2:4] = lin("#E0A35C"); B.poe(Q(P), C)
    q = np.array([np.column_stack([L * k_, np.full(len(L), z)]) for k_, z in ((1e-3, -0.05), (1.05, -0.05), (1.07, 0.0), (1.05, 0.05), (1e-3, 0.05))]); q[1:4, :, 2] -= 0.035 * (np.sin(np.arange(len(L)) * 1.1) > 0.3); B.poe(Q(q), "#FFC22E", 0.020)


def dentadura(B, Q=lambda p: np.asarray(p, float), abre=0.0):
    """dentadura completa (1 = largura); os dentes olham para -Y; abre em graus"""
    a = np.linspace(-1, 1, 15) * 1.75; ar = np.stack([np.sin(a) * 0.46, -np.cos(a) * 0.46 + 0.10, 0 * a], 1)
    for s in (1, -1):
        g = math.radians(abre) * s * 0.5; R = lambda P: np.asarray(P, float) @ A([1, 0, 0], [0, math.cos(g), math.sin(g)], [0, -math.sin(g), math.cos(g)]).T; f = lambda P: Q(R(np.asarray(P, float) - A(0, 0.5, 0)) + A(0, 0.5, 0)); B.poe(f(Tubo(ar + A(0, 0, 0.225 * s), 0.115, 46, 14, 5, A(0, 0, 1), 0.95).P), "#FF7FA0", 0.024)
        for i in range(10):
            b = (-1 + 2 * (i + 0.5) / 10) * 1.55; c = A(math.sin(b) * 0.485, -math.cos(b) * 0.485 + 0.10, 0.105 * s); d = A(math.sin(b), -math.cos(b), 0); w = A(math.cos(b), math.sin(b), 0); M = np.stack([w, d, A(0, 0, 1)], 1); B.poe(f(Corpo([(-0.095, 0.070, 0.055, 0, 0), (0.0, 0.074, 0.062, 0, 0), (0.095, 0.070, 0.055, 0, 0)], 6, 20, 4, 3, tampa=0.03).P @ M.T + c), "#FFFFFF", 0.014)


def garrafa(B, Q=lambda p: np.asarray(p, float), carta=True, rolha=True):
    """garrafa em pé com a carta enrolada dentro; 1 = altura"""
    P = Tubo([(0, 0, 0.03), (0, 0, 0.30), (0, 0, 0.56), (0, 0, 0.70), (0, 0, 0.94)], [0.150, 0.165, 0.160, 0.066, 0.060], 40, 32, 5, capr=(0.35, 0.3)).P; B.poe(Q(P), "#9FE8CF"); B.poe(Q(Tubo([(0, 0, 0.90), (0, 0, 0.955)], 0.075, 5, 20, 3).P), "#6FCFB0", 0.018)
    if carta:                                                    # a carta aparece pelo vidro
        a = np.linspace(-1.0, 1.0, 9); z = np.linspace(0.12, 0.52, 6); g = np.array([[(0.176 * math.sin(x), -0.176 * math.cos(x), h) for x in a] for h in z]); B.poe(Q(folha(g)), "#FFF3D0", 0.012, chapado=True)
        for h in (0.22, 0.30, 0.38):
            q = np.linspace(-0.62, 0.62, 5); B.tinta(Q(np.stack([0.182 * np.sin(q), -0.182 * np.cos(q), np.full(5, h)], 1)), 0.016 * np.linalg.norm(Q((0, 0, 1)) - Q((0, 0, 0))), Q((0, -1, 0)) - Q((0, 0, 0)), "#B79A6A", n=8, m=5, cap=2)
    q = np.array([[(0.172 * math.sin(x), -0.172 * math.cos(x), h) for x in (-1.30, -1.18)] for h in (0.12, 0.30, 0.50)]); B.poe(Q(folha(q)), "#FFFFFF", 0, chapado=True)
    if rolha:
        B.poe(Q(Tubo([(0, 0, 0.93), (0, 0, 1.02)], [0.052, 0.062], 6, 18, 4).P), "#D9A05A", 0.016)


def boia_pato(B, Q=lambda p: np.asarray(p, float), R=0.62, r=0.25, cor="#FFD23A", t=0.0):
    """boia de patinho em volta da cintura (centro em 0, plano x, y; a cabeça do pato na frente)"""
    a = np.linspace(0, 2 * np.pi, 41); T = Tubo(np.stack([np.cos(a) * R * 1.16, np.sin(a) * R, 0 * a], 1), r, 70, 22, 0, A(0, 0, 1)); u = np.arange(T.P.shape[0]) / T.P.shape[0]; w = ((u * 8) % 1 < 0.28)[:, None, None]; B.poe(Q(T.P), np.where(w, lin("#FFFFFF"), lin(cor)) * np.ones((1, 22, 1))); h = A(0, -R - r * 0.72, r * 0.9 + 0.02 * math.sin(3 * t)); B.poe(Q(Tubo([(0, -R - r * 0.1, 0.05), h], [r * 0.72, r * 0.62], 10, 18, 4).P), cor); c = h + A(0, -0.03, r * 0.95); B.poe(Q(bola(c, r * 1.02, 20, 28)), cor); B.poe(Q(Tubo([c + A(0, -r * 0.8, -r * 0.18), c + A(0, -r * 1.55, -r * 0.25)], [r * 0.42, r * 0.30], 8, 16, 5, A(0, 0, 1), 0.42).P), "#FF8A2B", 0.022)
    for s in (-1, 1):
        B.poe(Q(bola(c + A(s * r * 0.44, -r * 0.84, r * 0.24), (r * 0.15, r * 0.09, r * 0.20), 8, 12)), "#1B0A48", 0, chapado=True)


def lupa(B, Q=lambda p: np.asarray(p, float), R=1.0):
    """lupa: o aro no plano x, z e o cabo para baixo (o vidro entra como figura)"""
    B.poe(Q(aro((0, 0, 0), R, 0.105 * R, A([1, 0, 0], [0, 0, 1], [0, -1, 0]).T, 48, 14)), "#FFC83A"); B.poe(Q(Tubo([(0, 0, -R * 1.08), (0, 0, -R * 1.30)], 0.10 * R, 6, 16, 3).P), "#D89A2A"); B.poe(Q(Tubo([(0, 0, -R * 1.30), (0, 0, -R * 2.25)], [0.125 * R, 0.155 * R], 14, 18, 5).P), "#A8553A")


def maca(B, Q=lambda p: np.asarray(p, float), mordida=False):
    P = bola((0, 0, 0), (0.50, 0.50, 0.46), 24, 32); q = np.hypot(P[..., 0], P[..., 1]); P[..., 2] -= 0.13 * np.exp(-(q / 0.17) ** 2) * np.sign(P[..., 2]); B.poe(Q(P), "#F0403A"); B.poe(Q(Tubo([(0, 0, 0.30), (0.03, 0, 0.56)], [0.030, 0.036], 6, 8, 3).P), "#7A4A2A", 0.016); B.poe(Q(Tubo([(0.03, 0, 0.48), (0.20, -0.03, 0.60), (0.34, -0.05, 0.56)], [0.02, 0.085, 0.01], 10, 10, 3, A(0, 0, 1), 0.3).P), "#5FC04A", 0.016)
    if mordida:
        u = np.linspace(0, 2 * np.pi, 60, endpoint=False); ra = 0.27 * (1 + 0.10 * np.abs(np.sin(u * 3.5))); f = lambda k, h: np.stack([0.06 + ra * k * np.cos(u), -np.sqrt(np.maximum(0.02, 0.25 - (0.06 + ra * k * np.cos(u)) ** 2 - (ra * k * np.sin(u)) ** 2)) - h, 0.03 + ra * k * np.sin(u)], 1); B.poe(Q(np.array([f(k, 0.012) for k in (1e-3, 0.4, 0.75, 1.0)])[::-1]), "#FFF3C4", 0, chapado=True); L = f(1.0, 0.015); B.tinta(Q(np.vstack([L, L[:1]])), 0.035 * np.linalg.norm(Q((0, 0, 1)) - Q((0, 0, 0))), Q((0, -1, 0)) - Q((0, 0, 0)), TINTA, n=90, m=6)
        for x in (0.0, 0.13):
            B.poe(Q(bola((x, -0.50, 0.03), (0.022, 0.012, 0.045), 6, 10)), "#7A3A1E", 0, chapado=True)


def bola_praia(B, Q=lambda p: np.asarray(p, float)):
    P = bola((0, 0, 0), 1.0, 28, 48); a = (np.arctan2(P[..., 1], P[..., 0]) / (2 * np.pi) * 6) % 6; c = [lin(x) for x in ("#F0503F", "#FFFFFF", "#2F8FE8", "#FFFFFF", "#FFD23A", "#FFFFFF")]; C = np.array(c)[a.astype(int) % 6]; C[np.abs(P[..., 2]) > 0.94] = lin("#FFFFFF"); B.poe(Q(P), C)


def chuveiro(B, t=0.0, h=2.35):
    """chuveiro de praia: cano, crivo (em metros, base em 0)"""
    B.poe(Tubo([(0, 0, 0), (0, 0, h - 0.25), (0, -0.10, h - 0.05), (0, -0.42, h)], 0.045, 40, 14, 4).P, "#9FD8F0", 0.010); B.poe(Tubo([(0, -0.44, h + 0.01), (0, -0.46, h - 0.13)], [0.05, 0.165], 8, 24, 3).P, "#6FB8E0", 0.010); B.poe(Tubo([(-0.10, -0.03, 1.05), (0.10, -0.03, 1.05)], 0.030, 6, 12, 3).P, "#F0503F", 0.008); B.poe(Corpo([(-0.02, 0.34, 0.34, 0, 0), (0.05, 0.32, 0.32, 0, 0)], 4, 32, 2, 3, tampa=0.02).P, "#E8E0F4", 0.010)


def agua_chuveiro(B, o, t, n=34, h=1.0, seed=3, R=0.17):
    g = np.random.default_rng(seed)
    for i in range(n):
        z = g.random(4); u = (t * 2.6 + z[0]) % 1.0; a = 6.283 * z[1]; r = R * math.sqrt(z[2]); p = A(*o) + A(r * math.cos(a) * (1 + 0.5 * u), r * math.sin(a) * (1 + 0.5 * u), -h * u ** 1.15); B.poe(Tubo([p, p - A(0, 0, 0.10)], [0.007, 0.013], 4, 7, 2).P, "#BFF0FF" if i % 3 else "#FFFFFF", 0.004, chapado=True)


def folego_bola(B, r=1.0):
    """miolo dourado e opaco usado bem no meio da bolha do fôlego"""
    q = np.linspace(0, 4.0 * math.pi, 40); R = 0.62 * (1 - q / (4.6 * math.pi)); B.poe(Tubo(np.stack([R * np.cos(q), 0.02 * q, R * np.sin(q)], 1) * r, [0.10 * r, 0.085 * r, 0.06 * r, 0.03 * r], 60, 10, 4).P, "#FFFFFF", 0, chapado=True)


def pote(B, Q=lambda p: np.asarray(p, float)):
    """tampa e fundo do pote do fôlego (o vidro entra como figura); 1 = altura"""
    B.poe(Q(Corpo([(0.0, 0.34, 0.34, 0, 0), (0.05, 0.36, 0.36, 0, 0)], 4, 40, 2, 3, tampa=0.02).P), "#D89A2A"); B.poe(Q(Corpo([(0.93, 0.33, 0.33, 0, 0), (1.06, 0.34, 0.34, 0, 0), (1.12, 0.30, 0.30, 0, 0)], 8, 40, 2, 4, tampa=0.05).P), "#FFC83A")


def carimbo(B, Q=lambda p: np.asarray(p, float)):
    B.poe(Q(Corpo([(0.0, 0.42, 0.26, 0, 0), (0.18, 0.42, 0.26, 0, 0)], 5, 40, 5, 3, tampa=0.03).P), "#F0503F"); B.poe(Q(Tubo([(0, 0, 0.18), (0, 0, 0.50)], [0.10, 0.08], 8, 16, 3).P), "#A8553A"); B.poe(Q(bola((0, 0, 0.66), 0.20, 14, 20)), "#C9763A")


def plaquinha(B, Q, w=1.0, h=0.62, cor="#FFF1C2", borda="#F29A3C"):
    """etiqueta de papelão com furinho, no plano x, z, frente para -Y"""
    L = A((-0.5, 0.5), (0.36, 0.5), (0.5, 0.30), (0.5, -0.5), (-0.5, -0.5)) * A(w, h); P = np.array([np.column_stack([L[:, 0] * q, np.full(5, y), L[:, 1] * q]) for q, y in ((1e-3, -0.03), (1.0, -0.03), (1.0, 0.03), (1e-3, 0.03))]); B.poe(Q(P), cor, 0.020)


def leque_dedos():
    return None
