"""Prévia do EP09, "E se você pudesse respirar debaixo d'água?": os 11 planos (ambiente bpy, a partir de episodio/).

  python blender/previa9.py folha SAIDA.jpg pier prende:0.2,0.6 ... [--res 960] [--col 3]   -> folha de conferência (hora em fração do plano)
  python blender/previa9.py tira SAIDA.jpg prende [--n 12]                                   -> um plano em vários momentos
  python blender/previa9.py grava [planos] [--nucleos 4]                                     -> grava em build/ep9/clipes, dividindo os quadros entre os processadores
O texto e os tempos vêm de src/ep9_previa.py; o som é de tools/previa9.py.
"""
import json, math, os, subprocess, sys, time
os.environ.setdefault("LP_NUM_THREADS", "1")
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, os.path.join(os.path.dirname(AQUI), "src")]
import cv2
import numpy as np
cv2.setNumThreads(1)
import palco as PL
import mar9
PL.Palco = mar9.PalcoMar
import diretor as D
import elenco8 as E
import elenco9 as X
import ep9_previa as R9
from boneco import A, giro, lin, passo, uni
from cenarios9_info import ALTO, OLHO
from diretor import K, cena, ke, kb, mola, mv, piscada, rumo
from elenco8 import PENDURADO

D.CENA.clear(); D.PLANOS = R9.PLANOS; D.PLANO = {p["id"]: p for p in R9.PLANOS}; D.FALA = R9.FALA; D._FALAS_DE = {}
for _c, (_a, _b) in R9.FALA.items():
    D._FALAS_DE.setdefault(R9.FALAS[_c][0], []).append((_a, _b, _c))
_p = os.path.join(D.RAIZ, "build", "ep9", "voz", "bocas.json"); _p = _p if os.path.exists(_p) else os.path.join(D.RAIZ, "assets", "bocas_previa9.json"); D.BOCA = json.load(open(_p)) if os.path.exists(_p) else {}
D.LUZ.update(mar_pier=((0.42, -0.62, 0.66), (1.0, 1.0, 1.0)), mar_recife=((-0.22, -0.52, 0.82), (1.0, 1.01, 1.02)), mar_fundo=((-0.25, -0.60, 0.76), (0.70, 0.80, 1.08)))
E.BR.update(frente=((0.30, -0.06, 0.62), (0.16, -0.10, 1.36), "punho", (0, -1, 0), None), atras=((0.42, 0.06, -0.66), (0.40, 0.14, -1.34), "solta", None, None), estica=((0.34, -0.66, -0.14), (0.08, -1.32, 0.04), "segura", (-1, -0.1, 0.15), (-0.1, -1, 0.25)), nada=((0.72, -0.16, -0.10), (1.30, -0.10, 0.30), "aberta", (0, 0, -1), None))
CL = os.path.join(D.RAIZ, "build", "ep9", "clipes"); BOIA = (-0.92, -6.05); T0 = 7.0; KV = D.KV; MEIO = 2.6 * KV


def texturas9(P):
    n = 256; y, x = np.mgrid[0:n, 0:n].astype(np.float32); x, y = (x - n / 2 + 0.5) / (n / 2), (n / 2 - y - 0.5) / (n / 2); r = np.hypot(x, y); f = lambda v, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))
    aro = f(r, 0.70, 0.86) * (1 - f(r, 0.93, 0.965)); tinta = f(r, 0.90, 0.93) * (1 - f(r, 0.985, 1.0)); br = np.clip(1.25 - np.hypot((x + 0.36) / 0.24, (y - 0.40) / 0.17), 0, 1) ** 0.7; b2 = np.clip(1.2 - np.hypot((x - 0.42) / 0.11, (y + 0.42) / 0.09), 0, 1)
    al = np.clip(0.13 * (r < 0.95) + 0.55 * aro + 0.95 * br + 0.8 * b2 + 0.75 * tinta, 0, 1); cor = np.array([200, 244, 255], np.float32) * np.ones((n, n, 1), np.float32); w = np.clip(br + b2 + aro * 0.35, 0, 1)[..., None]; cor = cor * (1 - w) + 255 * w; w = tinta[..., None]; cor = cor * (1 - w) + np.array([28, 96, 160], np.float32) * w; P.imagem("bolha", np.dstack([cor, al * 255]).clip(0, 255).astype(np.uint8))
    v = (y + 1) / 2; P.imagem("raio_sol", np.dstack([np.full((n, n, 3), 255, np.uint8), (255 * np.exp(-(x / 0.42) ** 2) * (1 - f(np.abs(x), 0.80, 1.0)) * f(v, 0.02, 0.55) * (1 - f(v, 0.94, 1.0))).astype(np.uint8)]))


class Quadro9(D.Quadro):
    def __init__(s, F, pl, q):
        super().__init__(F, pl, q); s.kw["mar"] = dict(t=s.T + T0); s.acordado = False

    def vida(s, nome, e, quem, w=0.0, k=0.20, quieto=0.0):
        """igual ao do diretor, mas sem a piscada automática quando a cena pede olhos bem abertos (s.acordado)"""
        r = super().vida(nome, e, quem, w, k, quieto)
        if s.acordado:
            r["palp"] = e["palp"]
        return r

    def mar(s, **k):
        s.kw["mar"].update(k)

    def mundo(s, nome, fun, perto=4.0, **k):
        """desenho com medidas já em metros, no lugar certo do mundo"""
        a = s.ator(nome, (0, 0, 0), 1.0, **k); a.ppu = s.P.W / 2 / math.tan(math.radians(s.camera[2] / 2)) / perto; fun(a); a.fecha(); return a

    def jato(s, nasce, t, n, dura, seed=1, r=(0.012, 0.05), v=(0, 0, 0), abre=0.35, sobe=0.9, vida=2.0, a=1.0, teto=ALTO - 0.05):
        """bolhas que nascem em nasce(hora) durante `dura` segundos; t = tempo desde o começo; v = para onde o sopro empurra"""
        g = np.random.default_rng(seed); Z, D0 = g.random((n, 8)), uni(g.normal(0, 1, (n, 3)))
        for z, d in zip(Z, D0):
            b = z[0] * dura; i = t - b; fim = vida * (0.55 + 0.75 * z[1])
            if 0 < i < fim:
                q = r[0] + (r[1] - r[0]) * z[2] ** 2.2; k = 1 - math.exp(-3.0 * i); p = A(*nasce(b)) + (A(*v) * (0.45 + 0.9 * z[3]) + d * abre * (0.35 + 0.9 * z[4])) * k + A(0.030 * math.sin(6.5 * i + 6 * z[5]), 0.02 * math.cos(5.1 * i + 6 * z[6]), sobe * (0.65 + 0.7 * z[7]) * i)
                perto = passo((p - s.camera[0]) @ s.dir, 0.75, 1.15)      # colada na câmera ela ficaria enorme e borrada
                if p[2] < teto and perto > 0:
                    s.placa("bolha", p, 2 * q * min(1, i / 0.10) * (1 + 0.10 * math.sin(9 * i + 6 * z[5])), a=float(a * perto * min(1, (fim - i) / 0.25)))

    def raios(s, forca=1.0, cor="#C8FBFF", n=10, seed=3, x=(-8, 8), y=(-3, 12), z=4.6, h=9.5, tomba=-11):
        g = np.random.default_rng(seed)
        for i in range(n):
            p = A(g.uniform(*x), g.uniform(*y), z); w = g.uniform(0.7, 1.9); s.placa("raio_sol", p + A(0.25 * math.sin(s.T * 0.31 + i), 0, 0), w, h, rot=tomba + 3 * math.sin(i * 2.3), cor=cor, a=forca * (0.10 + 0.13 * g.random()) * (0.62 + 0.38 * math.sin(s.T * (0.7 + 0.5 * g.random()) + i * 1.7)), luz=True)

    def plancton(s, n=70, a=0.40, cor="#E8FFFF", tam=(0.010, 0.030), seed=8, R=4.2):
        g = np.random.default_rng(seed); c = s.camera[0] + s.dir * (R * 0.95); Z = g.random((n, 6))
        for z in Z:
            p = (z[:3] * 2 * R + A(0.10, 0.05, 0.07) * s.T * (0.5 + z[3]) - c + R) % (2 * R) + c - R; s.placa("brilho", p, tam[0] + (tam[1] - tam[0]) * z[4] ** 2, cor=cor, a=a * (0.55 + 0.45 * math.sin(s.T * 2 * (0.4 + z[5]) + 6 * z[3])), luz=True)

    def cardume(s, P, d, k, tipos, nome="cardume", perto=4.0, **q):
        s.mundo(nome, lambda B: X.cardume(B, P, d, k, tipos, s.T, **q), perto)

    def algas(s, L):
        """algas de perto, que se mexem: (x, y, z, altura, cor, fase)"""
        s.mundo("algas", lambda B: [X.alga(B, (x + 0.10 * math.cos(i * 2.2), y + 0.10 * math.sin(i * 2.2), z), h * (0.65 + 0.35 * ((i * 7) % 4) / 3), s.T, c, 0.075 + 0.012 * h, f + i * 0.9) for x, y, z, h, c, f in L for i in range(4)], 4.0)

    def fim(s):
        c = s.camera[0]; s.fi.sort(key=lambda f: -float((f["M"][:3, 3] - c) @ s.dir)); return super().fim()


class Filme9(D.Filme):
    def __init__(s, res=1920, ss=2):
        super().__init__(res, ss); texturas9(s.P)

    def quadro(s, nome, q):
        c = Quadro9(s, D.PLANO[nome], q); D.CENA[nome](c); return c.fim()


def mao_mundo(a, lado, b):
    """onde está o pulso do personagem (lado -1 ou 1) no mundo"""
    return a.o_ + a.k_ * (a.M @ A(*E.braco_abs("ele", lado, D.pose(b))[1]))


def olha(gira, incl, yaw, pitch, rol=0.0):
    """para onde a cabeça vira (yaw, pitch e rol do pescoço) quando o corpo está em (gira, incl) e o rosto deve apontar para yaw, pitch do mundo"""
    R = (giro(gira) @ giro(0, *incl)).T @ giro(yaw, pitch, rol); g = math.degrees; return dict(yaw=g(math.atan2(-R[0, 1], R[1, 1])), pitch=g(math.asin(max(-1, min(1, -R[2, 1])))), rol=g(math.atan2(-R[2, 0], R[2, 2])))


def vinco(a, C, Kb):
    """risquinhos em volta da boca quando as bochechas estão cheias"""
    k = Kb.e.get("bochecha", 0.0) * passo(Kb.e["palp"], 0.4, 1.0)              # só com os olhos fechados, para não parecer lágrima
    if k > 0.1:
        for l in (-1, 1):
            g = np.linspace(-0.85, 0.85, 9); Kb.traco(a, np.stack([l * (0.62 - 0.33 * np.cos(g)), -0.42 + 0.23 * np.sin(g)], 1), [0.004, 0.030 * k, 0.034 * k, 0.030 * k, 0.004], h=0.008)


def boiando(t, v=2.6, a=0.34):
    """pernas de quem boia em pé, pedalando devagar"""
    return tuple(dict(j=(s * 0.40, -0.17 - 0.45 * a * math.sin(t * v + q), 0.80 + 0.04 * math.sin(t * v + q)), p=(s * 0.44, 0.12 + a * math.sin(t * v + q + 0.9), 0.07 + 0.10 * max(0.0, math.sin(t * v + q + 0.9))), a=-26, g=9 * s) for s, q in ((-1, 0.0), (1, math.pi)))


def batendo(t, v=13.0, a=0.42):
    """pernas esticadas batendo, de quem nada deitado"""
    return tuple(dict(j=(s * 0.36, -0.10 - 0.16 * math.sin(t * v + q), 0.94), p=(s * 0.36, a * math.sin(t * v + q + 0.7), 0.02), a=-62, g=4 * s) for s, q in ((-1, 0.0), (1, math.pi)))


PRENDE = [dict(olho=1.14, sy_e=0.8, sy_d=0.8, boca_w=0.055, boca_c=-0.5, bochecha=1.0, gx=-0.5), dict(olho=1.12, sy_e=0.4, sy_d=0.75, sa_e=12, sa_d=12, boca_w=0.05, boca_c=-0.7, bochecha=1.06, gx=0.55, gy=0.15),
          dict(olho=1.10, sa_e=-17, sa_d=-17, sy_e=-0.25, sy_d=-0.25, boca_w=0.060, boca_c=-0.9, bochecha=1.16, treme=1.0), dict(palp=1.0, sa_e=-21, sa_d=-21, sy_e=-0.4, sy_d=-0.4, boca_w=0.060, boca_c=-0.9, bochecha=1.28, treme=1.0),
          dict(olho=1.28, sy_e=1.2, sy_d=1.2, sa_e=6, sa_d=6, abre=0.33, redonda=0.9, boca_w=0.20, bochecha=0.15)]
SOLTOU = 3.20                                                          # hora em que ele não aguenta mais (dentro do plano "prende")
G9 = np.random.default_rng(12); NOMES = list(X.PEIXES)
ALGAS = [(-2.5, -5.4, 0.0, 1.5, "#4FC46A", 0.0), (2.7, -4.7, 0.05, 1.7, "#3FB07A", 1.5), (-2.2, -8.0, 0.0, 1.1, "#6FD36A", 2.4), (2.3, -8.1, 0.0, 1.2, "#4FC46A", 3.6), (-3.1, 1.6, 0.0, 1.9, "#3FB07A", 4.0)]


# ---------------------------------------------------------------- 1. pescando no píer
def gaivotas(s, L):
    for i, (p, v, k) in enumerate(L):
        s.obj(f"gaivota{i}", lambda B: X.gaivota(B, s.T * 7.5 + i * 2.1), A(*p) + A(*v, 0) * s.t + A(0, 0, 0.12 * math.sin(s.T * 1.7 + i)), giro(rumo((0, 0, 0), (*v, 0)), 4, 7 * math.sin(s.T * 1.1 + i)), k)


POSTE = A(1.33, -4.75, 1.525)                                            # topo do poste da ponta, onde a gaivota fica


@cena
def pier(s):
    t = s.t; s.trav(((4.9, -11.4, 2.95), (0.45, -4.6, 1.55), 48), ((3.35, -9.75, 2.35), (0.02, -4.95, 1.20), 47)); toque = math.exp(-((t - 2.45) / 0.10) ** 2) + math.exp(-((t - 2.80) / 0.09) ** 2); bz = mar9.alto("mar_pier", *BOIA, s.T + T0) + 0.02 - 0.12 * toque; be, bd = mv("segura", (0.02, -0.16, 0.10)), mv("segura", (0.10, 0.10, -0.10))
    a = s.ele((0.10, -4.70, 0.578), 14, ke(t, (0, ("sorri", dict(gx=0.30, gy=-0.10, yaw=16, pitch=-2))), (1.1, ("feliz", dict(yaw=10, pitch=6, rol=5)), 0.25), (2.30, ("pasmo", dict(abre=0.0, gx=-0.45, gy=-0.55, yaw=-16, pitch=-12, boca_w=0.08)), 0.12)), be, bd, pernas=PENDURADO(1.60, t * 2.4), chao=0.95, som=0.5); m = mao_mundo(a, -1, be)
    s.mundo("vara", lambda B: X.vara(B, m, m + A(-0.42, -1.00, 1.02), (*BOIA, bz), 0.10 + 0.04 * math.sin(2 * t) + 0.14 * toque), 5.0); s.obj("pousada", lambda B: X.pousada(B, s.T), POSTE, giro(38), 0.36); gaivotas(s, [((-7.4, 9.0, 5.6), (1.7, 0.1), 0.50), ((-10.0, 14.0, 6.9), (1.5, -0.2), 0.50)])


# ---------------------------------------------------------------- 2. o peixe puxa e ele cai
def gotas(s, o, u, n=54, seed=4):
    g = np.random.default_rng(seed); Z = g.random((n, 6))

    def f(B):
        for z in Z:
            th, vr, vz = 6.283 * z[0], 0.6 + 2.6 * z[1], 2.4 + 3.8 * z[2]; v = A(vr * math.cos(th), vr * math.sin(th), vz - 9.8 * u); p = A(*o) + A(vr * math.cos(th), vr * math.sin(th), 0) * (u + 0.05) + A(0, 0, vz * u - 4.9 * u * u); r = 0.014 + 0.040 * z[3] ** 2
            if p[2] > 0:
                B.poe(X.bola((0, 0, 0), (r * 0.80, r * 0.80, r * 1.5), 10, 12) @ X.base(np.cross(uni(v), (0.3, 1, 0.1)) + 1e-3, uni(v)).T + p, "#FFFFFF" if z[4] > 0.5 else "#A9EEFB", 0.010)
    s.mundo("gotas", f, 3.5)


@cena
def puxa(s):
    s.acordado = True; t = s.t; ty, ts = 0.70, 1.16; q = (-0.52, -6.55); tr = 2.2 * math.exp(-max(0, t - ts) * 4) if t > ts else 0.8 * (t > 0.22); s.cam(K(t, (0, (3.4, -8.3, 1.85)), (0.66, (3.3, -8.2, 1.80)), (1.2, (3.05, -9.2, 1.75))), K(t, (0, (-0.10, -5.45, 1.16)), (0.66, (-0.12, -5.5, 1.14)), (1.14, (-0.36, -6.2, 0.70))), 50, 0, 1 + tr)
    pu = K(t, (0.04, 0.0), (0.24, 1.0)); bz = mar9.alto("mar_pier", *BOIA, s.T + T0) + 0.02 - 0.55 * pu; vi = 0.012 * math.sin(88 * t) * (0.2 < t < ty); u = K(t, (0.12, 0), (0.62, 1)); fl = 0.16 * math.sin(30 * t)
    e = ke(t, (0, ("pasmo", dict(abre=0.0, gx=-0.45, gy=-0.5, yaw=-14, pitch=-10, boca_w=0.08))), (0.12, ("susto", dict(olho=1.25, abre=0.05, gx=-0.3, gy=-0.3, yaw=-4)), 0.07), (0.62, ("susto", dict(olho=1.32, abre=0.42, redonda=0.55, boca_w=0.20, sy_e=1.1, sy_d=1.1, yaw=16)), 0.08))
    be = kb(t, (0, mv("segura", (0.02, -0.16, 0.10))), (0.10, "estica", 0.12), (ty, mv("cima", (0.10, 0, fl)), 0.10)); bd = kb(t, (0, mv("segura", (0.10, 0.10, -0.10))), (0.10, mv("estica", (0.05, 0.14, -0.12)), 0.12), (ty, mv("cima", (0.10, 0, -fl)), 0.10))
    if t < ty:
        kw = dict(o=(0.10, -4.70 - 0.13 * u + vi, 0.578), pernas=PENDURADO(1.60 + 0.12 * u, 1.2 + 9 * t * (t > 0.2)), incl=(-13 * u, 0), piv=(0, 0, 1.45), chao=0.95, som=0.45)
    else:
        v = min(1.35, (t - ty) / (ts - ty)); c = A(0.10 - 0.62 * v, -4.83 - 1.72 * v, 1.31 + 1.10 * v - 2.45 * v * v); inc = (-13 - 88 * v, 8 * v); e = dict(D.ex(e), **olha(14, inc, 44, -4 - 14 * v)); kw = dict(o=c - A(0, 0, MEIO), pernas=boiando(t, 26, 0.6), incl=inc, piv=(0, 0, 2.6), som=0)
    if t < ts + 0.14:
        a = s.ele(kw.pop("o"), 14, e, be, bd, quem="voce" if t < 0.80 else "ninguem", **kw); m = mao_mundo(a, -1, be)
    if t < ty:
        s.mundo("vara", lambda B: X.vara(B, m, m + A(-0.42, -1.00, 1.02 - 0.55 * pu), (*BOIA, bz), 0.10 + 0.62 * pu, True), 4.0)
    elif t < ts + 0.10:                                          # a vara escapa e vai para a água
        w = (t - ty) / 0.40; m = A(-0.35, -5.35, 1.30) + (A(*BOIA, -0.4) - A(-0.35, -5.35, 1.30)) * w ** 1.6 + A(0, 0, 0.35 * w * (1 - w)); g = math.radians(205 + 190 * w); d = (A(0.62, 0.78, 0) * math.cos(g) + A(0, 0, 1) * math.sin(g)) * 1.35; s.mundo("vara", lambda B: X.vara(B, m, m + d, None, 0.10), 4.0)
    if t > ts:
        u = t - ts; s.mar(pulo=(*q, u, 1.0)); s.obj("coroa", lambda B: X.coroa(B, u), (*q, 0.0), k=0.95); gotas(s, (*q, 0.05), u)
    elif 0.08 < t:
        s.mar(pulo=(*BOIA, 0.35 * (t - 0.08), 0.55))
    g = max(0.0, t - 0.34); s.obj("pousada" if g <= 0 else "gaivota_foge", (lambda B: X.pousada(B, s.T)) if g <= 0 else (lambda B: X.gaivota(B, 22 * g)), POSTE + A(0.55, 1.1, 1.35) * g * 1.7 + A(0, 0, 0.12 * (g > 0)), giro(38 if g <= 0 else 152, 18 * (g > 0)), 0.36)
    s.linhas(0.55 * K(t, (ty - 0.02, 0), (ty + 0.10, 1), (ts, 0)), 0.42, 0.45); s.clarao(K(t, (1.45, 0), (1.585, 0.92)), (206, 248, 255))


# ---------------------------------------------------------------- 3 e 4. prende a respiração, não aguenta... e respira
AQUI_ = A(0.12, -4.60, 0)                                              # onde ele fica boiando
BOCA_ = lambda z: AQUI_ + A(0.0, -0.33, z + 1.16)


def recife(s, forca=1.0, algas=True, raios=1.0):
    s.raios(forca * raios); s.plancton(60, 0.38 * forca)
    if algas:
        s.algas(ALGAS)


def livre(s, alvo, P, r=0.62):
    """afasta os peixes que passariam na frente do personagem (cone da câmera até ele)"""
    c = s.camera[0]; d = A(*alvo) - c; L = np.linalg.norm(d); d = d / L; o = []
    for p in P:
        v = A(*p) - c; z = v @ d; e = v - z * d; l = max(1e-6, np.linalg.norm(e)); q = r * (0.35 + 0.65 * max(0.0, z) / L); o.append(A(*p) + e / l * max(0.0, q - l) * passo(L + 0.55 - z, 0, 0.5))
    return o


def fundo_peixes(s, n=16, seed=5, c=(0.4, 2.5, 2.6), v=0.9, amp=(4.4, 2.0, 1.3), tam=(0.20, 0.34)):
    """peixes passeando lá atrás"""
    g = np.random.default_rng(seed); P, d, k, q = [], [], [], []
    for i in range(n):
        z = g.random(6); se = (-1, 1)[i % 2]; x = ((z[0] * 2 - 1) * amp[0] + se * v * (0.7 + 0.6 * z[3]) * s.T + 3 * amp[0]) % (2 * amp[0]) - amp[0]; P.append(A(*c) + A(x, (z[1] * 2 - 1) * amp[1], (z[2] * 2 - 1) * amp[2] + 0.10 * math.sin(s.T * 1.6 + i))); d.append((se, 0.25 * math.sin(s.T + i), 0.12 * math.cos(s.T * 1.6 + i))); k.append(tam[0] + (tam[1] - tam[0]) * z[4]); q.append(NOMES[int(z[5] * 5)])
    s.cardume(P, d, k, q, "peixes_fundo", 7.0)


@cena
def prende(s):
    s.acordado = True; t = s.t; z = K(t, (0, 2.85), (0.70, 2.15), (3.9, 2.10)) + 0.03 * math.sin(2.1 * t); solto = t > SOLTOU; tr = K(t, (1.1, 0), (3.0, 1)) if not solto else math.exp(-(t - SOLTOU) * 9); o = AQUI_ + A(0.013 * math.sin(83 * t), 0, z + 0.008 * math.sin(97 * t + 1)) * A(1, 1, 1) if False else AQUI_ + A(0.014 * tr * math.sin(83 * t), 0, z + 0.009 * tr * math.sin(97 * t + 1))
    s.cam(K(t, (0, (1.5, -9.7, 2.75)), (0.9, (1.15, -8.9, 2.85)), (3.0, (0.42, -6.62, 3.58)), (3.9, (0.42, -6.72, 3.58))), K(t, (0, (0.12, -4.6, 2.95)), (0.9, (0.12, -4.6, 2.92)), (3.0, (0.12, -4.6, 3.40))), 44, 0, 1 + 1.5 * tr)
    e = ke(t, (0, PRENDE[0]), (0.75, dict(PRENDE[0], gx=0.5), 0.2), (1.30, PRENDE[1], 0.2), (2.00, PRENDE[2], 0.25), (2.62, PRENDE[3], 0.12), (SOLTOU, PRENDE[4], 0.07), cor=K(t, (0.35, 0), (2.40, 1.0), (SOLTOU, 1.0), (3.85, 0.72)), roxo=K(t, (2.25, 0), (3.0, 1.0)))
    be, bd = kb(t, (0, "cima"), (0.30, "aberto", 0.35), (1.05, "guarda", 0.3), (SOLTOU, mv("aberto", (0.1, 0.1, 0.35)), 0.10)), kb(t, (0, "vitoria"), (0.38, "aberto", 0.35), (1.15, "guarda", 0.3), (SOLTOU, mv("aberto", (0.1, 0.1, 0.35)), 0.10))
    s.ele(o, 4 - 4 * passo(t, 0.5, 1.5), e, be, bd, pernas=boiando(t, 5.0, 0.34), sobe=0, som=0, inclina=0.05 * tr, extra=vinco); recife(s); fundo_peixes(s)
    s.jato(lambda b: AQUI_ + A(0, 0, 4.4 - 2.6 * b), t + 0.12, 120, 0.55, 1, (0.02, 0.12), (0, 0, -0.2), 0.95, 1.9, 1.9)
    for i, h in enumerate((1.30, 1.95, 2.50, 2.85)):
        s.jato(lambda b: BOCA_(z) + A(0.05, -0.02, 0), t - h, 5 + 2 * i, 0.25, 20 + i, (0.012, 0.035), (0.10, -0.12, 0.0), 0.12, 0.95, 1.5)
    if solto:
        sopro(s, t - SOLTOU, z)
    s.clarao(K(t, (0, 0.92), (0.16, 0)), (206, 248, 255))


def sopro(s, u, z):
    """todo o ar sai de uma vez, bem na direção da câmera"""
    s.jato(lambda b: BOCA_(z), u, 125, 0.42, 31, (0.014, 0.078), (0.16, -1.05, 0.05), 0.80, 0.95, 1.5)


@cena
def ue(s):
    s.acordado = True; t = s.t; z = 2.10 + 0.03 * math.sin(2.1 * t + 2); d = R9.PLANO_["prende"] / R9.FPS - SOLTOU; s.trav(((0.42, -6.72, 3.58), (0.12, -4.6, 3.40), 44), ((0.30, -6.98, 3.55), (0.12, -4.6, 3.33), 44))
    e = ke(t, (0, dict(PRENDE[3], bochecha=0.0, abre=0.0, treme=0.4)), (0.24, dict(palp=0.55, palp_ang=6, sa_e=-8, sa_d=8, boca_w=0.09, boca_c=-0.5), 0.10), (0.34, ("pasmo", dict(abre=0.0, olho=1.16, boca_w=0.075)), 0.08), (0.42, ("duvida", dict(gx=-0.5, gy=-0.35, yaw=-8, olho=1.10, pitch=-4)), 0.12), (0.92, ("pasmo", dict(abre=0.0, olho=1.18, boca_w=0.10, boca_c=0.5)), 0.12), cor=K(t, (0.0, 0.72), (0.42, 0.0)), roxo=K(t, (0, 0.8), (0.30, 0)))
    s.ele(AQUI_ + A(0, 0, z), 0, e, kb(t, (0, mv("aberto", (0.1, 0.1, 0.3))), (0.22, mv("aberto", (-0.35, 0.05, -0.45)), 0.3)), kb(t, (0, mv("aberto", (0.1, 0.1, 0.3))), (0.24, "bochecha", 0.22)), pernas=boiando(t + 9, 4.0, 0.3), som=0); recife(s); fundo_peixes(s); sopro(s, t + d, z); s.jato(lambda b: BOCA_(z), t - 0.50, 7, 0.4, 44, (0.012, 0.030), (0.10, -0.15, 0), 0.10, 0.9, 1.4)


# ---------------------------------------------------------------- 5. conseguiu!
@cena
def consegui(s):
    t = s.t; g = 360 * passo(t, 0.62, 1.42); z = 1.98 + 0.34 * passo(t, 0.05, 0.75) + 0.05 * math.sin(6 * t); s.trav(((1.35, -8.7, 2.45), (0.12, -4.6, 2.84), 50), ((0.25, -8.35, 2.80), (0.12, -4.6, 2.94), 49)); so = 0.10 * math.sin(13 * t)
    e = ke(t, (0, ("pasmo", dict(olho=1.2))), (0.10, ("alegre", dict(olho=1.15)), 0.10), (0.60, ("rimuito", dict(pitch=6)), 0.10)); s.ele(AQUI_ + A(0, 0, z), g, e, kb(t, (0, "aberto"), (0.10, mv("vitoria", (0.05, 0, so)), 0.16)), kb(t, (0, "bochecha"), (0.14, mv("vitoria", (0.05, 0, -so)), 0.16)), pernas=boiando(t, 8.0, 0.42), som=0, w=0.17); recife(s); fundo_peixes(s)
    n = 9; P, d, k, q = [], [], [], []
    for i in range(n):
        a = 2.3 * t + i * 2 * math.pi / n; r = 1.30 + 0.14 * math.sin(3 * i) + 1.4 * (1 - passo(t, -0.2, 0.7)); P.append(AQUI_ + A(r * math.cos(a), r * math.sin(a), z + 0.52 + 0.62 * math.sin(a) + 0.10 * math.sin(i * 2.4 + 3 * t))); d.append((-math.sin(a), math.cos(a), 0.45 * math.cos(a))); k.append(0.30 + 0.05 * (i % 3)); q.append(NOMES[i % 5])
    s.cardume(P, d, k, q, "roda", 3.6); s.jato(lambda b: AQUI_ + A(0.25 * math.sin(9 * b), 0, z + 0.3), t + 0.2, 60, 1.9, 51, (0.014, 0.060), (0, 0, 0), 0.75, 1.5, 1.5); s.faiscas(AQUI_ + A(0, -0.3, z + 0.9), 1.1, 16, t - 0.45, "#FFF6B0", 0.16, 6, 1.1)


# ---------------------------------------------------------------- 6. o mar inteiro
def rota(t):
    y = 3.5 - 3.2 * t; return A(0.30 + 0.34 * math.sin((y - 2.4) * 0.50), y, 1.74 + 0.62 * passo(abs(y - 2.4), 1.0, 5.0))


@cena
def nada(s):
    t = s.t; p = rota(t); v = rota(t + 0.05) - rota(t - 0.05); u = s.u; w = passo(t, 0.45, 1.75); s.cam(p + A(0.62 + 1.85 * w, -2.85 + 0.75 * w, 0.42 + 0.42 * w), p + A(-0.10, 0.46, -0.09), 58, 5 - 11 * u, 1.5)
    gi, inc = rumo((0, 0, 0), v), (-76 + 4 * math.sin(3 * t), 7 * math.sin(2.4 * t)); vi = K(t, (0.25, 0), (0.80, 1)); hd = olha(gi, inc, gi + 8 + 24 * vi, 4 + 7 * vi, -5 * vi); fa = (t * 1.05 + 0.12) % 1.0; bc = lambda q: kb(fa, (0, mv("cima", (0.02, 0, 0.05))), (0.30, "aberto", 0.26), (0.56, "atras", 0.22), (0.80, mv("cima", (0.02, 0, 0.05)), 0.30))
    s.ele(p - A(0, 0, MEIO), gi, ke(t, (0, ("alegre", dict(hd, abre=0.16, olho=1.1))), (1.10, ("rimuito", hd), 0.15)), bc(0), bc(1), pernas=batendo(t), incl=inc, piv=(0, 0, 2.6), som=0); recife(s, 1.0, True, 1.2)
    g = np.random.default_rng(17); P, d, k, q = [], [], [], []
    for i in range(34):
        z = g.random(6); a = 6.283 * z[0]; r = 0.72 + 1.25 * z[1]; dy = -1.0 + 5.2 * z[2]; y = p[1] + dy + 0.35 * math.sin(1.7 * t + 6 * z[3]); c = rota((3.5 - y) / 3.2); f = 1 - 0.36 * math.exp(-((y - 2.4) / 1.6) ** 2); P.append(c + A(r * math.cos(a) * 1.15, 0, r * math.sin(a) * 0.62 + 0.06 * math.sin(4 * t + i)) * f); d.append((0.12 * math.sin(2 * t + i), -1, 0.10 * math.cos(2.3 * t + i))); k.append(0.24 + 0.18 * z[4]); q.append(NOMES[int(z[5] * 5)])
    s.cardume(livre(s, p + A(0, 0.35, 0.05), P, 0.80), d, k, q, "cardume", 3.2); y = p[1] + 0.35; c = rota((3.5 - y) / 3.2); f = 1 - 0.20 * math.exp(-((y - 2.4) / 1.6) ** 2); s.obj("tartaruga", lambda B: X.tartaruga(B, D.ex(("feliz", dict(yaw=14, pitch=4))), t * 5.2, s.T), c + A(-0.36 * f, -0.66, -0.53 + 0.06 * math.sin(5.2 * t)), giro(4, 6 * math.sin(5.2 * t), 5), 0.36)
    s.jato(lambda b: rota(b) + A(0.0, 0.1, 0.05), t, 95, 2.6, 61, (0.014, 0.050), (0, 0.6, 0), 0.35, 0.75, 1.3); s.linhas(0.16, 0.5, 0.48, 40, 0.50)


# ---------------------------------------------------------------- 7. o baiacu
@cena
def baiacu(s):
    s.acordado = True; t = s.t; tp = 1.24; u = (t - tp) / 0.15; g = mola(u, 0.30); s.trav(((0.35, -7.85, 2.50), (0.02, -3.7, 2.26), 53), ((0.0, -7.65, 2.45), (0.02, -3.7, 2.26), 53)); rec = mola((t - tp - 0.03) / 0.16, 0.2); z = 1.42 + 0.03 * math.sin(2.3 * t)
    e = ke(t, (0, ("alegre", dict(abre=0.0, yaw=-6))), (0.16, ("pasmo", dict(yaw=-8, olho=1.12)), 0.10), (0.60, ("duvida", dict(yaw=-10, rol=8)), 0.15), (tp, ("susto", dict(yaw=-6, olho=1.26, pitch=5)), 0.06)); s.ele((0.98 + 0.20 * rec, -3.72, z + 0.05 * rec), -44, e, kb(t, (0, "aberto"), (0.5, "solto", 0.3), (tp, "cima", 0.12)), kb(t, (0, "aberto"), (0.45, "boca", 0.25), (tp, "cima", 0.12)), pernas=boiando(t, 5 + 6 * (t > tp), 0.34), som=0, incl=(9 * rec, 0), piv=(0, 0, 2.6))
    R = 0.31 + 0.20 * g; c = A(K(t, (0, -2.4), (0.35, -0.84)) - 0.05 * g, -3.95, 2.62 + 0.05 * math.sin(3.1 * t)); eb = s.vida("baiacu", D.ex(("bravo", dict(olho=1.08, boca_w=0.16)) if t > 0.5 else ("duvida", dict(rol=0))), "baiacu", 0.0, 0.26); eb["yaw"] += 0; s.obj("baiacu", lambda B: X.baiacu(B, eb, g, s.T), c, giro(40, 2 * math.sin(4 * t), 4 * math.sin(3 * t) + 9 * math.exp(-max(0, u) * 1.2) * math.sin(u * 7) * (u > 0)), R)
    recife(s); fundo_peixes(s)
    if t > tp:
        s.jato(lambda b: c, t - tp, 46, 0.12, 71, (0.014, 0.055), (0, -0.1, 0), 1.15, 0.8, 1.2); s.linhas(0.40 * math.exp(-(t - tp) * 5), 0.33, 0.42, 40, 0.30)


# ---------------------------------------------------------------- 8. todo mundo foge
@cena
def foge(s):
    t = s.t; lz = K(t, (0.10, 1.0), (1.05, 0.30)); s.trav(((0.35, -8.3, 2.35), (0.08, -3.8, 2.25), 48), ((0.15, -7.5, 2.40), (0.05, -3.8, 2.26), 48)); s.mar(luz=0.10 + 0.90 * lz, claro=lz); f = 0.16 + 0.84 * lz; s.kw["forca"] = (f * (0.50 + 0.50 * lz), f * (0.74 + 0.26 * lz), min(1, f * (1.30 - 0.30 * lz))); s.luz = A(*s.luz) * A(0.46 + 0.54 * lz, 0.52 + 0.48 * lz, 0.68 + 0.32 * lz); z = 1.42 + 0.03 * math.sin(2.3 * t)
    e = ke(t, (0, ("pasmo", dict(yaw=-24, gx=-0.6, olho=1.15))), (0.36, ("pasmo", dict(yaw=24, gx=0.6, olho=1.15)), 0.16), (0.80, ("medo", dict(yaw=0, gy=0.5, pitch=5)), 0.15)); s.ele((0.06, -3.8, z), 0, e, kb(t, (0, "aberto"), (0.70, "guarda", 0.2)), kb(t, (0, "aberto"), (0.74, "guarda", 0.2)), pernas=boiando(t, 4, 0.3), som=0)
    recife(s, 0.15 + 0.85 * lz); g = np.random.default_rng(23); P, d, k, q = [], [], [], []
    for i in range(30):
        z_ = g.random(7); se = (-1, 1)[i % 2]; a = A(se * (0.5 + 1.0 * z_[0]), -1.1 + 0.2 * z_[1], 0.05 + 0.5 * z_[2]); a = uni(a); v = 5.0 + 3.5 * z_[3]; u = max(0.0, t - 0.20 - 0.28 * z_[4]); u = u * u / (u + 0.10); P.append(A(se * (0.8 + 1.7 * z_[5]), -3.4 + 3.6 * z_[1], 1.5 + 1.9 * z_[6]) + a * v * u); d.append(a); k.append(0.26 + 0.14 * z_[4]); q.append(NOMES[i % 5])
    fica = [i for i, p in enumerate(P) if (p - s.camera[0]) @ s.dir > 0.5]; s.cardume([P[i] for i in fica], [d[i] for i in fica], [k[i] for i in fica], [q[i] for i in fica], "foge", 2.6)
    if t < 0.95:
        c = A(-1.35, -3.3, 1.5) + uni(A(-0.75, -1, 0.12)) * 3.6 * max(0, t - 0.22); s.obj("tartaruga", lambda B: X.tartaruga(B, D.ex(("susto", {})), t * 13, s.T), c, X.base((-0.75, -1, 0.12)), 0.36); c = A(1.15, -3.5, 2.75) + uni(A(0.8, -1, 0.1)) * 4.4 * max(0, t - 0.16); s.obj("baiacu", lambda B: X.baiacu(B, D.ex(("susto", {})), 0.0, s.T, 2.0), c, X.base((0.8, -1, 0.1)), 0.31)
    s.jato(lambda b: AQUI_ + A(1.6 * math.sin(40 * b), 0.6 - 3 * b, 2.2 + 0.7 * math.sin(23 * b)), t, 90, 0.7, 81, (0.014, 0.060), (0, -0.7, 0), 0.5, 0.8, 1.2); s.escuro(0.22 * (1 - lz) + K(t, (1.40, 0), (1.5, 0.75)), (4, 10, 40))


# ---------------------------------------------------------------- 9 a 11. lá no fundo
def abismo(s, forca=1.0):
    s.raios(0.55 * forca, "#7FB8FF", 8, 5, (-9, 10), (-2, 12), 9.0, 17, -9); s.plancton(80, 0.50, "#9FF2FF", (0.012, 0.036))


def aguas_vivas(s, L):
    for i, (p, k, c, c2) in enumerate(L):
        q = A(*p) + A(0.10 * math.sin(s.T * 0.6 + i), 0, 0.16 * s.t + 0.06 * math.sin(s.T * 2.2 + i)); s.obj(f"viva{i}", lambda B: X.agua_viva(B, s.T + i * 1.3, c, c2), q, giro(0, 6 * math.sin(s.T * 0.7 + i), 7 * math.cos(s.T * 0.6 + i)), k, luz=(1.0, 1.0, 1.1)); s.brilho(q + s.dir * 0.2, 4.2 * k, c, 0.42 + 0.08 * math.sin(s.T * 2.2 + i))


def rota_fundo(t):
    return K(t, (0, (-2.45, -5.5, 4.15)), (0.75, (-2.20, -5.4, 3.12)), (3.15, (-1.35, -5.0, 2.28)))


@cena
def fundo(s):
    t, u = s.t, s.u; s.acordado = t < 1.2; s.trav(((-3.5, -9.5, 2.75), (2.3, 4.0, 3.15), 60), ((-2.55, -8.4, 2.30), (2.1, 4.0, 2.85), 60)); c = rota_fundo(t); f = t * 3.6; w = 0.5 + 0.5 * math.sin(f); b = mv("nada", (-0.62 * w, 0.0, 0.62 * w - 0.55 * (1 - w)), (-0.2 * w, 0, 0.2 * w - 0.2 * (1 - w)))
    inc = (-58 + 26 * u, 6 * math.sin(1.7 * t)); s.ele(c - A(0, 0, MEIO) + A(0, 0, 0.05 * math.sin(f)), 30, ("medo", olha(30, inc, 6 + 18 * math.sin(t * 1.9 - 0.6), -5)), b, b, pernas=batendo(t, 7.0, 0.36), incl=inc, piv=(0, 0, 2.6), som=0, luz=(0.86, 0.93, 1.12)); abismo(s)
    aguas_vivas(s, [((-6.2, 0.6, 4.4), 0.50, "#FF8FE0", "#FFE3F8"), ((-0.9, 3.4, 5.1), 0.42, "#6FE8FF", "#E0FCFF"), ((-2.7, 3.8, 3.6), 0.46, "#A58BFF", "#EDE4FF"), ((2.6, -1.4, 3.5), 0.30, "#FF8FE0", "#FFE3F8")]); s.jato(lambda b: rota_fundo(b) + A(0.3, -0.2, 0.3), t, 60, 3.1, 91, (0.012, 0.045), (0, 0, 0), 0.25, 0.9, 1.8, 0.9, 20); s.escuro(K(t, (0, 0.75), (0.30, 0)), (4, 10, 40))


OLHAO = A(OLHO[0], OLHO[1] + 0.9, OLHO[2])


def olho_gigante(s, abre, gx=0.0, gy=0.0, pup=0.5, acende=1.0):
    s.obj("olhao", lambda B: X.olhao(B, abre, gx, gy, pup, s.T), OLHAO, k=3.25, L=(-0.2, -0.8, 0.55), luz=(0.06 + 1.06 * acende, 0.08 + 0.96 * acende, 0.17 + 0.75 * acende))
    if acende > 0.02:
        s.brilho(OLHAO + A(0, -3.6, 0), 12.0, "#FF9A2A", 0.13 * acende * abre)


@cena
def alguem(s):
    t = s.t; z = 2.42 + 0.04 * math.sin(2.0 * t); s.trav(((1.15, -1.25, 3.70), (0.52, 2.6, 3.28), 50), ((0.90, -1.05, 3.75), (0.52, 2.6, 3.28), 50)); e = ke(t, (0, ("medo", dict(yaw=-26, gx=-0.6))), (0.34, ("medo", dict(yaw=20, gx=0.55)), 0.22), (0.95, ("medo", dict(yaw=0, gx=0, gy=0.1)), 0.18))
    s.ele((0.45, 2.6, z), 3, e, kb(t, (0, "aberto"), (0.55, "guarda", 0.3)), kb(t, (0, mv("boca", (0.3, -0.15, 0.1))), (0.6, "guarda", 0.3)), pernas=boiando(t, 3.4, 0.3), som=0, luz=(0.84, 0.91, 1.12)); abismo(s, 0.7); s.jato(lambda b: A(0.45, 2.3, z + 1.18), t - 0.25, 12, 0.8, 95, (0.012, 0.034), (0.08, -0.15, 0), 0.10, 0.9, 1.5, 0.9, 20)


@cena
def olho(s):
    s.acordado = True; t = s.t; ab = mola((t - 0.12) / 0.34, 0.05) * (1 - passo(t, 2.24, 2.40)); ab = max(0.0, ab); s.trav(((-2.0, -2.9, 3.15), (0.02, 5.0, 3.42), 58), ((-2.3, -3.9, 2.95), (-0.05, 5.0, 3.50), 58), rol=(0, 3)); z = 1.98 + 0.04 * math.sin(2.0 * t); br = min(1.0, ab); vira = passo(t, 1.10, 1.90)
    e = ke(t, (0, ("medo", dict(gx=0, gy=0.1))), (0.30, ("susto", dict(olho=1.34, abre=0.10, redonda=1.0, boca_w=0.085, sy_e=1.1, sy_d=1.1, treme=1.0)), 0.07), (1.05, ("medo", dict(gx=0.8, yaw=30, treme=1.0)), 0.30)); tr = 0.006 * passo(t, 0.3, 0.5) * math.sin(70 * t); s.ele((-1.75 + tr, 2.5, z), 5 + 115 * vira, e, kb(t, (0, "guarda"), (0.34, "bochecha", 0.12), (1.05, "guarda", 0.3)), kb(t, (0, "guarda"), (0.34, "bochecha", 0.12), (1.05, "guarda", 0.3)), pernas=boiando(t, 3.4, 0.28), som=0, luz=(0.84 + 0.16 * br, 0.91, 1.12 - 0.10 * br))
    olho_gigante(s, br, K(t, (0.5, 0.0), (0.75, -0.55)), K(t, (0.5, 0.0), (0.75, -0.30)), K(t, (0.35, 1.0), (0.80, 0.28), (1.2, 0.36)), br); abismo(s, 0.7); s.jato(lambda b: A(-1.75, 2.2, z + 1.18), t - 0.32, 26, 0.3, 97, (0.012, 0.05), (0, -0.2, 0), 0.30, 1.0, 1.6, 0.9, 20); s.escuro(K(t, (2.24, 0), (2.44, 1.0)), (2, 4, 18))


# ---------------------------------------------------------------- gravar
X264 = ["-c:v", "libx264", "-preset", "medium", "-crf", "14", "-profile:v", "high", "-pix_fmt", "yuv420p", "-g", "60", "-bf", "2", "-x264-params", "open-gop=0:threads=1", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", "-video_track_timescale", "30000"]


def pedaco(itens):
    F = Filme9()
    for a in itens:
        n, x, y = a.split(":"); q0 = D.PLANO[n]["q0"]; t = os.path.join(CL, f"{n}_{int(x):04d}"); t0 = time.time(); p = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{F.P.W}x{F.P.H}", "-r", str(D.FPS), "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p", *X264, "-f", "mp4", t + ".fazendo"], stdin=subprocess.PIPE)
        for k in range(int(x), int(y)):
            p.stdin.write(F.quadro(n, q0 + k).tobytes())
        p.stdin.close(); assert p.wait() == 0, a; os.replace(t + ".fazendo", t + ".mp4"); print(f"{time.strftime('%H:%M:%S')} {a} {(time.time() - t0) / (int(y) - int(x)):.2f} s por quadro", flush=True)


def grava(ids, nucleos):
    """pedaços de até 24 quadros, divididos entre os processadores"""
    os.makedirs(CL, exist_ok=True); [os.remove(os.path.join(CL, f)) for f in os.listdir(CL) if f.rsplit("_", 1)[0] in ids]; L = [f"{n}:{a}:{min(a + 24, D.PLANO[n]['q1'] - D.PLANO[n]['q0'])}" for n in ids for a in range(0, D.PLANO[n]["q1"] - D.PLANO[n]["q0"], 24)]; n = lambda a: int(a.split(":")[2]) - int(a.split(":")[1]); B = [[] for _ in range(nucleos)]; tot = sum(map(n, L)); ac = 0
    for a in L:
        B[min(nucleos - 1, int(ac * nucleos / tot))].append(a); ac += n(a)
    P = [subprocess.Popen([sys.executable, os.path.abspath(__file__), "--pedaco", *b]) for b in B if b]; assert all(p.wait() == 0 for p in P); print("PRONTO", tot, "quadros", flush=True)


def arg(n, d):
    return type(d)(sys.argv[sys.argv.index(n) + 1]) if n in sys.argv else d


if __name__ == "__main__":
    modo = sys.argv[1]; A_ = [a for i, a in enumerate(sys.argv[2:], 2) if not a.startswith("--") and not sys.argv[i - 1].startswith("--")]
    if modo == "--pedaco":
        pedaco(sys.argv[2:])
    elif modo == "grava":
        grava(A_ or [p["id"] for p in R9.PLANOS], arg("--nucleos", 4))
    else:
        F = Filme9(arg("--res", 960), arg("--ss", 1)); N = arg("--n", 12); larg = arg("--larg", 640); o = []
        for a in A_[1:]:
            n, _, u = a.partition(":"); p = D.PLANO[n]
            for x in [float(x) for x in u.split(",")] if u else [(i + 0.5) / N for i in range(N)] if modo == "tira" else [0.5]:
                q = p["q0"] + min(p["q1"] - p["q0"] - 1, int(x * (p["q1"] - p["q0"]))); im = cv2.resize(F.quadro(n, q)[..., ::-1], (larg, larg * 9 // 16), interpolation=cv2.INTER_AREA).copy()
                for c, w in (((0, 0, 0), 4), ((255, 255, 255), 2)):
                    cv2.putText(im, f"{n} {(q - p['q0']) / D.FPS:.2f}", (8, 24), 0, 0.7, c, w, cv2.LINE_AA)
                o.append(im)
        col = arg("--col", 3)
        while len(o) % col:
            o.append(np.zeros_like(o[0]))
        cv2.imwrite(A_[0], np.vstack([np.hstack(o[i:i + col]) for i in range(0, len(o), col)]), [1, 90])
