"""Base das cenas do EP09 completo: mesma turma e mesmo desenho da prévia aprovada (previa9.py), com os personagens novos (elenco9b.py) e a linha do tempo de src/ep9_linha.py.
As cenas ficam em cenas9_*.py; quem filma é filma9.py."""
import json, math, os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [p for p in (AQUI, os.path.join(os.path.dirname(AQUI), "src")) if p not in sys.path]
import cv2
import numpy as np
import previa9 as P9
import diretor as D
import elenco8 as E
import elenco9 as X
import elenco9b as Y
import mar9
import boneco as BO
import ep9_linha as L9
from ep9_falas import QUEM
from boneco import A, giro, lin, mix, passo, uni
from cenarios9_info import ALTO
from diretor import (KA, KB, KC, KM, K, acaso, bracos_andar, caminho, cena, corrida, ex, kb, ke, mistura_b, mola, mv, no_chao, passos, piscada, rumo, sentado)
from elenco8 import BR, PENDURADO, SENTADO, anda
from previa9 import KV, MEIO, T0, abismo, aguas_vivas, batendo, boiando, fundo_peixes, gaivotas, gotas, livre, mao_mundo, olha, olho_gigante, recife, vinco, POSTE, ALGAS

D.CENA.clear(); D.PLANOS, D.FALA = L9.linha(); D.PLANO = {p["id"]: p for p in D.PLANOS}; D.palavra, D.dur = L9.palavra, L9.dur; D._FALAS_DE.clear(); D.FIG = os.path.join(D.RAIZ, "build", "ep9", "figuras")
for _c, (_a, _b) in D.FALA.items():
    D._FALAS_DE.setdefault(QUEM[_c], []).append((_a, _b, _c))
_p = os.path.join(L9.VOZ, "bocas.json"); D.BOCA = json.load(open(_p)) if os.path.exists(_p) else {}
TARDE = ((0.36, -0.80, 0.42), (1.07, 0.93, 0.86))
D.LUZ.update(vila=((-0.45, -0.52, 0.72), (1.0, 1.0, 1.0)), vila_tarde=TARDE, mar_pier_tarde=TARDE, mar_pier_festa=((0.42, -0.62, 0.66), (1.0, 1.0, 1.0)), mar_cidade=((-0.22, -0.52, 0.82), (1.0, 1.01, 1.02)), mar_azul=((-0.22, -0.52, 0.82), (0.98, 1.01, 1.04)), escritorio=((-0.30, -0.55, 0.78), (1.0, 0.97, 0.95)), volta=((0, -1, 1), (1, 1, 1)))
D.SOLTA.update(mar_cidade=(1.0, 1.0, 1.0)); D.SOME.update(mar_cidade=("onibus",))
CORES = ("#FFC83A", "#FF6F91", "#4FD0C0", "#FFFFFF", "#6FA8FF"); NOMES = list(X.PEIXES)
PIER_Z = 0.95; PONTA = -5.0                                              # chão do píer e onde ele acaba (o mar fica para -Y)
POLVO = A(0, 1.75, 2.55); KO = 0.95                                      # Otávio atrás do balcão
vai = lambda t, a, b: passo(t, a, b)
mistura_b = lambda a, b, u: E.mistura_b(D.pose(a), D.pose(b), u)          # aceita nome de pose ou pose pronta
pulso = lambda t, t0, d: math.sin(math.pi * min(1.0, max(0.0, (t - t0) / d)))
BR.update(careta=((0.52, -0.40, -0.10), (0.62, -0.74, 0.86), "aberta", (0.3, -1, 0), None), concha=((0.46, -0.50, -0.25), (0.62, -1.02, 0.62), "aberta", (-0.6, -0.4, 0.3), None))


class Quadro9b(P9.Quadro9):
    # ---------------- polvo
    def otavio(s, o=POLVO, gira=0.0, e="sorri", k=KO, tent=None, quem="otavio", luz=None, quieto=0.0, nome="otavio", L=None, incl=(0, 0), **kw):
        """polvo gigante; tent = {i: [pontos no mundo]} ou {i: dict(p=[...])}; os outros tentáculos balançam sozinhos"""
        o = A(*o) + A(0, 0, 0.03 * k * math.sin(1.7 * s.T)); a = s.ator(nome, o, k, L, luz); e = s.vida(nome, ex(e), quem, 0.0, 0.26, quieto); e = dict(e, pitch=max(-6.0, e.get("pitch", 0.0))); M = giro(gira, *incl); q = lambda P: (np.asarray(P, float) - o) @ M / k; T = {i: dict(v, p=[q(x) for x in v["p"]]) if isinstance(v, dict) else [q(x) for x in v] for i, v in (tent or {}).items()}
        Kb, tb = Y.otavio(a, e, s.T, T, **kw); a.fecha(M, o, k); a.M, a.o_, a.k_, a.K, a.tb = M, o, k, Kb, tb; return a

    def balcao(s, mx=0.0, my=0.0, e_=None, d_=None):
        """dois tentáculos da frente apoiados no balcão (e_, d_ = outro caminho para a ponta esquerda/direita, em pontos do mundo)"""
        z = 0.02 * math.sin(2.1 * s.T); w = 0.03 * math.sin(1.6 * s.T); return {0: d_ or [(0.42, 1.30, 1.95), (0.95, 0.62, 1.62), (0.86 + mx, 0.02, 1.27 + z), (0.42 + mx + w, -0.10 + my, 1.22)], 7: e_ or [(-0.42, 1.30, 1.95), (-0.95, 0.62, 1.62), (-0.86 + mx, 0.02, 1.27 - z), (-0.42 + mx - w, -0.10 + my, 1.22)]}

    # ---------------- Beto
    def beto(s, o, gira=0.0, e="feliz", k=0.33, infla=0.0, dente=0.0, quepe=True, voa=0.0, bate=1.0, rol=0.0, pitch=0.0, luz=None, nada=0.035, w=0.0, nome="beto", quem="beto"):
        e = s.vida(nome, ex(e), quem, w, 0.27); p = A(*o) + A(0, 0, nada * math.sin(3.1 * s.T)); s.obj(nome, lambda B: Y.beto(B, e, infla, s.T, bate, quepe, dente, voa), p, giro(gira, pitch + 2 * math.sin(4 * s.T), rol + 3 * math.sin(3 * s.T)), k * (1 + 0.55 * infla), luz=luz); return p

    # ---------------- bolha do fôlego
    def folego(s, p, r=0.16, a=1.0, halo=0.42, brilha=True):
        p = A(*p); g = 26 * math.sin(1.4 * s.T); s.brilho(p + s.dir * r, 5.6 * r, "#FFC83A", 0.42 * a * halo); s.placa("bola", p + s.dir * r * 0.1, 1.86 * r, cor="#FFB92E", a=0.62 * a, luz=True); s.placa("folego", p, 2 * r * (1 + 0.03 * math.sin(7 * s.T)), 2 * r * (1 - 0.03 * math.sin(7 * s.T)), rot=g, a=a, luz=True)
        if brilha:
            s.faiscas(p, 1.7 * r, 9, None, "#FFF0A0", 0.55 * r, 11, 60, 0.4 * r, a)

    # ---------------- vidro redondo cheio de água na cabeça
    def aquario(s, o, gira, e, be="solto", bd="solto", nivel=12, racha=0, beto=None, some=False, **kw):
        """personagem com o aquário na cabeça; beto = dict(...) desenha o Beto lá dentro; nivel de 0 (seco) a 12"""
        g = {}; mais = kw.pop("extra", None)

        def extra(a, C, Kb):
            g["c"] = np.array(Kb.c, float); Y.boia_pato(a, lambda p: np.asarray(p, float) * A(1.0, 1.0, 0.92) + A(0, 0.03, 3.36), 0.74, 0.24, t=s.T)
            if mais:
                mais(a, C, Kb)
        a = s.ele(o, gira, e, be, bd, extra=extra, **kw); c = a.o_ + a.k_ * (a.M @ (g["c"] + A(0, 0, 0.10))); R = 1.42 * a.k_; v = s.camera[0] - c; d = np.linalg.norm(v); v = v / d; s.aq, s.aqR = c, R; w = 2 * (d - R) * R / math.sqrt(d * d - R * R)
        if beto is not None:
            b = dict(beto); x, y, z = b.pop("em", (0.80, -0.42, 0.10)); q = c + (a.M @ A(x, y, z)) * R; s.beto(q, b.pop("gira", gira), b.pop("e", "feliz"), b.pop("k", 0.058), nada=0.010, nome="beto_p", **b)
        s.placa("aquario%02d" % max(0, min(12, int(round(nivel)))), c + v * R, w)
        if racha:
            s.placa(f"racha{racha}", c + v * (R + 0.004), w)
        return a

    # ---------------- nadar
    def nado(s, p, d, e="feliz", be="nada", bd="nada", rol=0.0, v=13.0, a=0.42, olhar=None, **kw):
        """nada deitado na direção d; p = meio do corpo; olhar = (yaw, pitch) do rosto no mundo"""
        d = uni(A(*d)); gi = rumo((0, 0, 0), d) if math.hypot(d[0], d[1]) > 1e-3 else kw.pop("gi", 0.0); sobe = math.degrees(math.asin(max(-1, min(1, d[2])))); inc = (-(90 - sobe) if sobe < 89 else 0, rol); e = ex(e)
        if olhar:
            e = dict(e, **olha(gi, inc, *olhar))
        return s.ele(A(*p) - A(0, 0, MEIO), gi, e, be, bd, pernas=kw.pop("pernas", None) or batendo(s.t, v, a), incl=inc, piv=(0, 0, 2.6), som=0, **kw)

    def peixes(s, L, nome="peixes", perto=4.0, linha=0.012):
        """[(ponto, direção, tamanho, tipo)]"""
        s.cardume([A(*p) for p, *_ in L], [d for _, d, *_ in L], [k for *_, k, _ in L], [c for *_, c in L], nome, perto, linha=linha)

    def papelinhos(s, p, t, n=26, seed=3, forca=1.0, cai=2.6, tam=1.0, chao=0.02):
        """papel colorido que pula para cima e cai"""
        g = np.random.default_rng(seed)
        for i in range(n):
            v = A(g.normal(0, 1.3), g.normal(-0.2, 0.8), 2.4 + 2.2 * g.random()) * forca; r = 0.7 + 0.5 * g.random()
            if t > 0:
                q = A(*p) + v * t * (1 / (1 + 0.6 * t)) + A(0, 0, -cai * 0.5 * t * t); q[2] = max(q[2], chao); s.placa("bola", q, 0.060 * r * tam, 0.030 * r * tam, rot=400 * t + 50 * i, cor=CORES[i % 5], a=1 - passo(t, 1.6, 2.2))

    def tela(s, p):
        """ponto do mundo -> pontos da tela, com a câmera deste mesmo quadro"""
        c, alvo, abre, rol = s.camera; c = A(*c); f = uni(A(*alvo) - c); d = uni(np.cross(f, (0, 0, 1))); u = np.cross(d, f); r = math.radians(rol); d, u = d * math.cos(r) + u * math.sin(r), u * math.cos(r) - d * math.sin(r); q = A(*p) - c; z = max(1e-3, float(q @ f)); k = 1 / math.tan(math.radians(abre) / 2); return (float(q @ d) / z * k * 0.5 + 0.5) * s.P.W, (0.5 - float(q @ u) / z * k * s.P.W / s.P.H * 0.5) * s.P.H

    def letreiro(s, img, t, x=0.5, y=0.16, esc=0.8, rot=0.0, some=None):
        """letra que pula na tela: t = tempo desde que entrou; some = quanto fica"""
        if t > 0:
            s.letra(img, x, y, esc * mola(t / 0.20, 0.25), min(1.0, t * 12) * (1 - passo(t, some, some + 0.22) if some else 1.0), rot)

    def grito(s, img, p, t, esc=0.5, rot=0.0, some=0.8, dx=0.0, dy=-0.10):
        """palavra de barulho (PLOP!, TOC!) ao lado de um ponto do mundo"""
        if 0 < t < (some or 9) + 0.25:
            x, y = s.tela(p); s.letreiro(img, t, min(0.90, max(0.10, x / s.P.W + dx)), min(0.90, max(0.10, y / s.P.H + dy)), esc, rot, some)

    def hora(s, i, t=9.0, x=0.895):
        s.letra(f"hora{i}", x, 0.105, 0.86 * (mola(t / 0.25, 0.2) if t < 3 else 1.0), min(1.0, max(0.0, t * 8)))

    def tinta(s, cor, a):
        """banho de cor (lembranças antigas)"""
        def f(im):
            y = (im @ np.array([0.30, 0.59, 0.11], np.float32))[..., None] / 255; c = np.array([int(cor[i:i + 2], 16) for i in (1, 3, 5)], np.float32); sp = np.clip(255 * (0.10 + 0.95 * y) ** 0.92, 0, 255) * (0.30 + 0.74 * c / 255) + 12 * (c / 255); im[...] = im + (sp - im) * a
        s.po.append(f)

    def volta(s, i, treme=0.0, zoom=1.0):
        """quadro pronto da prévia aprovada (usado para voltar o filme)"""
        d = os.path.join(D.RAIZ, "build", "ep9", "volta"); n = len(os.listdir(d)); im = cv2.imread(os.path.join(d, "%03d.jpg" % (1 + max(0, min(n - 1, int(i))))))[..., ::-1]; W, H = s.P.W, s.P.H; im = cv2.resize(im, (W, H), interpolation=cv2.INTER_AREA if W < im.shape[1] else cv2.INTER_LINEAR).astype(np.float32)
        if zoom != 1:
            M = np.array([[zoom, 0, W * (1 - zoom) / 2], [0, zoom, H * (1 - zoom) / 2]], np.float32); im = cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        if treme:
            g = np.random.default_rng(s.n); k = W / 1920
            for _ in range(5):                                   # faixas de fita voltando
                y = int(g.uniform(0, H)); h = int(g.uniform(14, 60) * k); q = int(g.normal(0, 46) * k * treme); im[y:y + h] = np.roll(im[y:y + h], q, 1) * 0.86 + 34
            im[..., 0] = np.roll(im[..., 0], int(5 * k * treme), 1); im[..., 2] = np.roll(im[..., 2], -int(5 * k * treme), 1)
        s.base = im


class Filme9b(P9.Filme9):
    def quadro(s, nome, q):
        c = Quadro9b(s, D.PLANO[nome], q); D.CENA[nome](c); return c.fim()


# ---------------------------------------------------------------- gente que se repete
SEDE = Y.com_barba("#F4F1FA"); JOVEM = Y.com_barba("#6A4430")


def andando(s, *q, nome="voce", **k):
    """(posição, rumo, pernas, braços) de quem anda pelos pontos"""
    p, g, L, v = caminho(s.t, *q); kk = KV if nome == "voce" else KA; be, bd = bracos_andar(L, kk); w = passo(v, 0.05, 0.5); pe = anda(-L / (2 * 0.52 * kk) * math.pi, 0.52 * w, 0.26 * w); m = lambda b: mistura_b(D.pose("solto"), b, w); return p, g, pe, m(be), m(bd), L


def pula_num_pe(t, v=2.6, h=0.34):
    """pernas e altura de quem pula num pé só (o esquerdo fica no ar)"""
    u = (t * v) % 1.0; z = h * 4 * u * (1 - u); return (dict(j=(-0.40, -0.52, 0.98), p=(-0.40, 0.30, 0.72 + 0.10 * math.sin(6.28 * u)), a=-40), (0.0, 0.0)), z


def agua_de_pe(s, xy, f=1.0, r=0.30):
    """anel de espuma em volta de quem está dentro d'água"""
    for i in range(2):
        u = (s.T * 0.8 + 0.5 * i) % 1.0; s.anel((xy[0], xy[1], 0.03), r + 0.34 * u, 0.035, 0.75 * f * (1 - u), "#FFFFFF", 26)


def praia_z(x, y):
    """altura aproximada da areia da praia do píer"""
    b = 7.0 + 0.9 * math.sin(x * 0.23) + 0.5 * math.sin(x * 0.61 + 1); t = y - b; return (0.055 * t if t > 0 else 0.16 * t) + 0.5 * max(0, t - 9) * 0.05


def bracinho(s, o, rol=0.0, pitch=0.0, pose="aberta", comp=2.2, nome="bracinho", k=KV, gira=0.0):
    """só o braço dele saindo da água; o = onde está o pulso"""
    def f(B):
        T = BO.braco(B, (0, 0.12, -comp), (0.10, 0.04, -comp * 0.5), (0, 0, 0), [0.34, 0.33, 0.31, 0.28], BO.CASACO, dobras=()); BO.punho(B, T, BO.CASACO2); d = T.T[-1]; BO.mao(B, T.C[-1] + d * 0.06, d, (0, -1, 0), 1.0, 1, pose)
    s.obj(nome, f, o, giro(gira, pitch, rol), k)


def respinga(s, q, u, k=0.40, forca=0.6):
    """algo pequeno cai na água em q=(x, y); u = tempo desde que caiu"""
    if u > 0:
        s.mar(pulo=(*q, u, forca)); s.obj("coroinha", lambda B: X.coroa(B, u), (*q, 0.0), k=k) if u < 0.8 else None; g = np.random.default_rng(5)
        for i in range(12):
            v = A(g.normal(0, 0.8), g.normal(0, 0.8), 2.2 + 1.6 * g.random()); p = A(*q, 0.02) + v * u - A(0, 0, 4.9 * u * u)
            if p[2] > 0:
                s.placa("bola", p, 0.05, cor="#E9FBFF")


def lanca(t, a, b, d, alto=1.2):
    """ponto de quem voa de a até b em d segundos, passando alto metros acima da reta"""
    u = min(1.0, max(0.0, t / d)); return A(*a) + (A(*b) - A(*a)) * u + A(0, 0, 4 * alto * u * (1 - u))


# ---------------------------------------------------------------- soco no like e no inscrever-se (o personagem principal)
def soco9(s, tl, ti, tc, o=(0, 0, 0), mar=False, m=1, luz=None, lento=None):
    """o personagem dá um soco no LIKE (tl), outro no INSCREVER-SE (ti) e aponta para os comentários (tc); mar = True: boiando e em câmera lenta"""
    t, o = s.t, A(*o); q0 = 1.9 if mar else 1.0; am = lambda t0: (vai(t, t0 - 0.03, t0 + 0.03) * math.exp(-max(0, t - t0) * 6.5) * (0.55 + 0.45 * math.cos(max(0, t - t0) * 24))); lig, ins = t >= tl, t >= ti; aL, aI = am(tl) if t > tl - 0.03 else 0, am(ti) if t > ti - 0.03 else 0; bo = lambda f: 0.035 * math.sin(1.7 * s.T + f) if mar else 0.0
    PL_, PI_ = o + A(-1.12 * m, 0.02, 1.02 + bo(0)), o + A(1.36 * m, 0.02, 1.00 + bo(2)); RL, RI = giro(20 * m, 0, 5 * aL * m + 60 * bo(1)), giro(-16 * m, 0, -4 * aI * m + 60 * bo(3)); eL, eI = mola((t - 0.05) / 0.25, 0.2) if t > 0.05 else 0.0, mola((t - 0.15) / 0.25, 0.2) if t > 0.15 else 0.0
    for n, p, R, larg, alt, prof, cor, bor, a, esc in (("bl", PL_, RL, 1.70, 1.62, 0.52, "#3F8CFF" if lig else "#E6E9F6", "#FFFFFF" if lig else "#A9A4D6", aL, eL), ("bi", PI_, RI, 2.72, 1.10, 0.50, "#2FB573" if ins else "#F23B3B", "#FFFFFF", aI, eI)):
        k = 0.28 * max(0.02, esc) * (1 + (0.05 * math.sin(6 * s.T) if not (lig if n == "bl" else ins) else 0.03 * math.sin(3 * s.T)))

        def faz(B, larg=larg, alt=alt, prof=prof, cor=cor, bor=bor, a=a, n=n):
            f = E.botao(B, larg, alt, prof, cor, bor, a) - min(prof * 0.5, 0.18) * (1 - 0.55 * a) - 0.02
            if not mar:
                B.poe(E.Tubo([(0, prof * 1.4, -alt * 0.9), (0, prof * 1.4, -(p[2] - o[2]) / k + 0.05)], 0.16, 8, 16, 3).P, "#6A55C8")
            if n == "bl":
                E.joinha(B, (0.02, f + 0.06, -0.02), 1.30 * (1 + 0.18 * a), "#FFFFFF" if lig else "#5B4FA8")
            faz.f = f
        s.obj(n, faz, p, R, k, luz=luz); w = "inscrito" if ins else "inscrever"
        if n == "bi":
            i = s._img2(w); W_ = 4.55 if not ins else 3.5; s.placa(w, p + R @ A(0, faz.f - 0.02, 0) * k, W_ * k * (1 + 0.05 * a), W_ * k * i.shape[0] / i.shape[1] * (1 - 0.25 * a), M=R)
        if not mar:
            s.sombra((p[0], p[1] + 0.25, o[2] + 0.012), 0.5 if n == "bl" else 0.8, 0.3, 0.45)

    def golpe(t0):
        return vai(t, t0 - 0.42 * q0, t0 - 0.16 * q0) * (1 - vai(t, t0 - 0.10 * q0, t0 - 0.01)), vai(t, t0 - 0.11 * q0, t0) ** 2 * (1 - vai(t, t0 + 0.22, t0 + 0.50))
    (p1, g1_), (p2, g2_) = golpe(tl), golpe(ti); L1 = vai(t, tl - 0.50 * q0, tl - 0.2 * q0) * (1 - vai(t, tl + 0.25, tl + 0.55)); L2 = vai(t, ti - 0.50, ti - 0.2) * (1 - vai(t, ti + 0.25, ti + 0.55))
    if lento is not None:                                        # o soco que não chega nunca
        p1, g1_, L1 = vai(t, lento, lento + 0.40) * (1 - vai(t, lento + 0.50, tl - 0.1)), K(t, (lento + 0.50, 0.0), (tl - 0.12, 0.74), (tl, 1.0), reto=True) * (1 - vai(t, tl + 0.22, tl + 0.50)), vai(t, lento - 0.1, lento + 0.3) * (1 - vai(t, tl + 0.25, tl + 0.55))
    gi = m * (-66 * L1 + 66 * L2) + 6 * math.sin(1.5 * s.t) * (1 - L1 - L2); x = m * (-0.30 * g1_ + 0.10 * p1 + 0.30 * g2_ - 0.10 * p2)
    pulo = 0.0 if mar else 0.55 * math.sin(math.pi * min(1, max(0, (t - tl + 0.36) / 0.34))) * (t < tl) + 0.55 * math.sin(math.pi * min(1, max(0, (t - ti + 0.36) / 0.34))) * (t < ti); perto, longe = ("bd", "be") if m > 0 else ("be", "bd"); com = vai(t, tc - 0.15, tc + 0.1); bas = mv("guarda", (0, 0, 0.05 * math.sin(7 * t))); B_ = dict(be=bas, bd=bas)
    for q, g_, lado in ((p1, g1_, perto), (p2, g2_, longe)):
        if q + g_ > 0.01:
            B_[lado] = mistura_b(mistura_b(bas, "soco0", q), "soco1", g_)
    if com > 0:
        b_ = ((0.40, -0.62, -0.62), (0.46, -0.98, -1.12 + 0.12 * math.sin(11 * t)), "aponta", None, (0, -0.35, -1)); B_ = {k_: mistura_b(v, b_, com) for k_, v in B_.items()}
    e = ke(t, (0, ("firme", dict())), (tl - 0.45, "firme", 0.15), (tl, ("esforco", dict(abre=0.12)), 0.05), (tl + 0.35, ("feliz", dict(abre=0.12)), 0.15), (ti - 0.45, "firme", 0.12), (ti, ("esforco", dict(abre=0.12)), 0.05), (ti + 0.35, ("rimuito", dict()), 0.15), (tc, ("alegre", dict(pitch=-4, abre=0.08)), 0.2)); y = 0.22 - 0.10 * (g1_ + g2_)
    if mar:
        s.ele(o + A(x, y, 0.02 + bo(5)), gi, e, B_["be"], B_["bd"], pernas=boiando(t, 3.2, 0.20 + 0.20 * (L1 + L2)), som=0, luz=luz)
    else:
        s.ele(o + A(x, y, 0), gi, e, B_["be"], B_["bd"], sobe=pulo + 0.10 * abs(math.sin(6 * t)) * com, pernas=((0.42 * (L1 + L2), 0), (-0.42 * (L1 + L2), 0)), inclina=0.10 * (g1_ + g2_) - 0.10 * (p1 + p2), chao=o[2], luz=luz)
    for t0, p, R, img, dx in ((tl, PL_, RL, "bum", -0.02), (ti, PI_, RI, "bum2", 0.02)):
        w = t - t0
        if 0 <= w < 1.6:
            q = p + A(0, -0.35, 0); s.brilho(q, 1.0 + 5.0 * w, "#FFFFFF", max(0, 0.9 - 3.4 * w), img="anel"); s.brilho(q, 2.6, "#FFF2B0", max(0, 0.8 - 3 * w), img="raios", rot=40 * w); s.faiscas(q, 1.0, 22, w, "#FFE27A", 0.20, seed=int(t0 * 10), dura=1.3); s.grito(img, p + A(0, 0, 0.55), w, 0.72, -8 if t0 == tl else 8, 0.6, dx, -0.13); X_, Y_ = s.tela(p); s.linhas(0.35 * max(0, 1 - w * 3.5), X_ / s.P.W, Y_ / s.P.H)
            if mar:
                s.jato(lambda b: q, w, 34, 0.18, int(t0 * 10), (0.02, 0.085), (0, -0.2, 0), 1.0, 1.4, 1.6)
            else:
                s.papelinhos(q, w, 26, int(t0 * 100), 1.0, 5.2, 1.0, o[2] + 0.02)
    if com > 0:
        s.letra("comenta", 0.5, 0.90 + 0.018 * math.sin(9 * t), 0.72 * mola((t - tc) / 0.2, 0.2), com)
