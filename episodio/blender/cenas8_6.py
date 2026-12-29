"""EP08, capítulo 5: meia hora para lembrar - o cachorro, o seu Zeca e o amigo."""
from diretor import *
from cenas8_1 import COLO
from cenas8_2 import abre_portao
from cenas8_3 import lembranca, toque, BATE, COTO
from cenas8_5 import porta, AV, KA as KA_

T0 = dict(tudo=0.66, cabeca=0.86); S3 = dict(T0, mao_d=1.0); S4 = dict(S3, pe_d=1.0); S5 = dict(S4, perna_d=1.0); S6 = dict(S5, braco_d=1.0); JA = A(-13.02, 0, 0); AM = A(-11.0, 0, 0)


def relogio(s, n, x=0.86, y=0.17, t0=0.05, esc=0.62):
    """cartão com a hora, que chega batendo"""
    u = s.t - t0; q = 0.05 * math.exp(-max(0, u) * 3) * math.sin(22 * u) if u > 0 else 0; s.letra(n, x, y, esc * mola(u / 0.20, 0.25) if u > 0 else 0, 1, 7 * math.sin(3 * s.t) * math.exp(-max(0, u)) + 40 * q)


def corre(s, p, g, L, e, alfas, **kw):
    c = corrida(L); return s.ele((*p, kw.pop("z", 0.0)), g, e, kw.pop("be", c["be"]), kw.pop("bd", c["bd"]), pernas=kw.pop("pernas", c["pernas"]), sobe=c["sobe"], inclina=kw.pop("inclina", 0.22), alfas=alfas, **kw)


def quarto_amigo(s):
    """parede do quarto do amigo, com luz de abajur, vista pela janela"""
    def f(B):
        P = lambda a, b, c: G.folha(np.array([[A(*a) + (A(*b) - A(*a)) * u + (A(*c) - A(*a)) * v for v in np.linspace(0, 1, 6)] for u in np.linspace(0, 1, 10)], float)); B.poe(P((-14.62, 4.72, 0), (-11.60, 4.72, 0), (-14.62, 4.72, 2.62)), "#F0B878", 0); B.poe(P((-14.60, 3.52, 0), (-14.60, 4.72, 0), (-14.60, 3.52, 2.62)), "#D9985C", 0)
        for x, z, c in ((-13.95, 1.62, "#3FA7D6"), (-13.35, 1.78, "#F25F5C")):
            B.poe(P((x, 4.69, z), (x + 0.36, 4.69, z), (x, 4.69, z + 0.46)), "#FFF6E0", 0); B.poe(P((x + 0.04, 4.675, z + 0.04), (x + 0.32, 4.675, z + 0.04), (x + 0.04, 4.675, z + 0.42)), c, 0)
    s.obj("quarto_amigo", f, (0, 0, 0), np.eye(3), 1.0, som=0.0, luz=(1.05, 0.98, 0.86)); s.brilho((-13.6, 4.5, 1.5), 1.8, "#FFD27A", 0.35)


def respinga(s, p, L):
    """água que espirra do chão a cada passo"""
    f = (-fase_corre(L) / math.pi + 0.13) % 1.0; [s.brilho((p[0] + 0.10 * math.cos(i * 1.3), p[1] + 0.10 * math.sin(i * 1.3), 0.05 + 0.22 * f * (1 - f) * 3), 0.055 * (1 - f) + 0.02, "#DCEBFF", 0.7 * (1 - f), img="bola") for i in range(5)]


# ---------------------------------------------------------------- a corrida
@cena
def f1(s):
    porta(s, "porta_avo", 1 - vai(s.t, 1.6, 2.2)); s.trav(((11.2, -3.9, 1.35), (12.75, 1.6, 1.02), 56), ((10.6, -4.2, 1.10), (11.95, 0.3, 0.92), 56)); s.chuva(1.0); p, g, L, v = caminho(s.t, (0, (13.0, 3.9)), (0.55, (13.0, 2.35)), (0.60, (13.0, 2.30)), (1.05, (13.0, 2.28)), (2.4, (11.1, -0.35))); w = 0.55 < s.t < 1.05
    if w:
        s.ele((*p, 0), -20, ke(s.t, (0, ("firme", dict(boca_c=0.5))), yaw=60 * math.sin(9 * s.t)), "corre_f", "corre_t", alfas=S3)
    else:
        corre(s, p, g, L, ("firme", dict(boca_c=0.4)), S3)
    relogio(s, "r2330", 0.24, 0.23, 0.10, 0.80); s.brilho((13.0, 3.3, 1.2), 2.6, "#FFC46A", 0.25)


@cena
def f2(s):
    p, g, L, v = caminho(s.t, (0, (11.0, -0.40)), (1.4, (6.4, -0.40))); s.cam((p[0] - 1.05, -3.55, 0.95), (p[0] - 0.10, -0.35, 0.90), 50); s.chuva(1.0); corre(s, p, g, L, ("esforco", dict(abre=0.05)), S3, inclina=0.28); respinga(s, p, L); s.linhas(0.35, 0.5, 0.5, cor=(220, 232, 255))


@cena
def f3(s):
    u = s.t / s.d; x, y = 9.75 - 1.9 * u, 2.85 - 2.9 * u; z = 0.86 * max(0, 1 - ((u - 0.42) / 0.36) ** 2); s.cam((7.5 + 0.15 * s.t, -2.75, 0.80), (8.95 - 0.35 * u, 1.4, 1.36), 62); s.chuva(1.0); g = rumo((9.75, 2.85), (7.85, -0.05)); no = 0.06 < u < 0.78
    if no:
        q = vem(u, 0.02, 0.82); s.ele((x, y, z), g, ("alegre", dict(abre=0.10)), mv("cima", (0.2, 0.1, -0.35)), mv("aberto", (0, -0.2, 0.3)), pernas=(dict(j=(-0.42, -1.05, 1.62), p=(-0.44, -1.55, 0.78 + 0.1 * q), a=34), dict(j=(0.42, -0.30, 0.95), p=(0.46, 0.60, 0.62), a=-52)), inclina=0.24, alfas=S3, chao=0.0)
    else:
        corre(s, (x, y), g, 3.4 * u, ("alegre", dict(abre=0.08)), S3)
    if u > 0.76:
        [s.brilho((x + 0.3 * math.cos(i), y + 0.3 * math.sin(i), 0.10 + 0.5 * (u - 0.76)), 0.10, "#DCEBFF", 0.8 * (1 - (u - 0.76) / 0.24), img="bola") for i in range(8)]


@cena
def f4(s):
    s.sol["bici"] = PL.matriz((5.75, -0.10, 0.02), giro(-62)); p, g, L, v = caminho(s.t, (0, (7.9, 0.15)), (0.45, (6.75, -0.05)), (0.75, (6.05, -1.15)), (1.05, (5.05, -0.95)), (1.4, (4.0, -0.10))); s.cam((3.35 - 0.3 * s.t, -3.05, 1.15), (5.75 - 0.75 * s.t, -0.45, 0.86), 58); s.chuva(1.0); q = vem(s.t, 0.30, 1.05); corre(s, p, g, L, ke(s.t, (0, ("firme", {})), (0.25, ("susto", dict(abre=0.06)), 0.1), (1.0, ("alivio", {}), 0.15)), S3, be=mistura_b(pose(corrida(L)["be"]), BR["cima"], q), bd=mistura_b(pose(corrida(L)["bd"]), BR["aberto"], q), inclina=0.10, tomba=-18 * q); respinga(s, p, L)


@cena
def f5(s):
    m = A(1.55, -0.15, 0.0); s.sol["mesa_rua"] = PL.matriz(m); x = 4.0 - 4.3 * s.t * (1 - 0.16 * s.t); s.cam((1.15, -2.95, 0.72), (1.65, -0.1, 0.52), 62); s.chuva(1.0); q = vai(s.t, 0.05, 0.28, 2) * (1 - vai(s.t, 1.12, 1.42)); s.obj("bolo_vo", lambda B: E.bolo(B, (0, 0, 0), 1.0), m + A(0.12, -0.02, 0.885), giro(0, 3 * math.sin(20 * s.t) * vem(s.t, 0.4, 1.2)), 0.25, som=0.0)
    s.ele((x + 0.55 * q, -0.15, 0.0), -90, ke(s.t, (0, ("firme", {})), (0.25, ("esforco", dict(pitch=-20, abre=0.05)), 0.1)), mv("cima", (0.1, 0.2, -0.2)), mv("cima", (0.1, 0.2, -0.2)), incl=(80 * q, 0), piv=(0, 0, 0.62), pernas=((0.10, 0), (-0.22, 0.05)), alfas=S3, chao=0.0, som=0.8); [s.brilho((x - 0.35 - 0.2 * i * 0.3, -0.15 + 0.16 * math.sin(i * 2.2), 0.08 + 0.05 * (i % 3)), 0.12, "#DCEBFF", 0.55 * q, img="bola") for i in range(7)]


@cena
def f6(s):
    b = s.f("cerca", "bolo") - 0.15; m = A(1.55, -0.15, 0.0); s.sol["mesa_rua"] = PL.matriz(m); s.trav(((0.55, -2.55, 1.25), (1.05, -0.12, 0.98), 52), ((0.45, -2.25, 1.22), (0.95, -0.12, 1.02), 49)); s.chuva(1.0); a = vai(s.t, 0.05, 0.55); pe = b + 0.28; tl = K(s.t, (0, 0), (0.35, 14), (0.55, -18), (pe - 0.12, -30), (pe + 0.05, -34), (pe + 0.45, 0)); x = m[0] + 0.12 - 0.72 * a + 0.12 * vai(s.t, pe + 0.1, pe + 0.5); s.obj("bolo_vo", lambda B: E.bolo(B, (0, 0, 0), 1.0), (x, -0.17, 0.885 + 0.06 * abs(math.sin(math.radians(tl)))), giro(0, 0, tl), 0.25, som=0.0); q = vai(s.t, pe - 0.35, pe, 2)
    s.ele((0.18 + 0.20 * q, -0.15, 0), 84, ke(s.t, (0, ("susto", dict(olho=1.2, abre=0.08))), (pe + 0.15, ("alivio", dict(yaw=-24)), 0.25)), mistura_b(BR["aberto"], ((0.30, -0.72, -0.10), (0.05, -1.28, 0.02), "aberta", (-0.4, -0.6, 0.6), (0, -0.6, 0.8)), q), mistura_b(BR["cima"], ((0.30, -0.72, -0.10), (0.05, -1.28, 0.02), "aberta", (-0.4, -0.6, 0.6), (0, -0.6, 0.8)), q), alfas=S3, inclina=0.16 * q); [s.brilho((x - 0.1, -0.4, 1.35 + 0.05 * i), 0.16, "#FFFFFF", 0.8 * vem(s.t, pe + 0.05, pe + 0.7), img="faisca", rot=30 * i) for i in range(1)]


# ---------------------------------------------------------------- o cachorro
DOG = A(-3.9, -0.20, 0.0)


@cena
def f7(s):
    fz, so = s.f("assobio", "aquele") - 0.25, s.f("assobio", "só") - 0.1; ap = [fz + 0.35, fz + 0.75]; s.trav(((-3.2, -3.9, 1.35), (-3.9, -0.1, 0.98), 52), ((-3.55, -2.65, 1.22), (-3.88, -0.1, 1.10), 47)); s.chuva(1.0); p, g, L, v = caminho(s.t, (0, (-1.6, -0.25)), (0.75, (-3.88, -0.20)), (0.8, (-3.9, -0.20))); relogio(s, "r2338", 0.84, 0.20, 0.55, 0.72); so_ = max([vem(s.t, a - 0.05, a + 0.38) for a in (*ap, s.ff("assobio") + 0.15, s.ff("assobio") + 0.55)])
    if s.t < 0.78:
        corre(s, p, g, L, ("firme", {}), S3)
    else:
        s.ele((*DOG[:2], 0), K(s.t, (0.78, -80), (1.2, -10)), ke(s.t, (0, ("firme", {})), (1.0, ("cansado", dict(abre=0.05)), 0.2), (1.9, ("pensa", dict(gy=0.5)), 0.3), (fz - 0.1, ("firme", dict(redonda=1.0, abre=0.03, boca_w=0.05)), 0.2), (fz + 1.2, ("calmo", dict(boca_w=0.06)), 0.3), (s.ff("assobio"), ("firme", dict(redonda=1.0, abre=0.03, boca_w=0.05)), 0.15), (s.ff("assobio") + 0.9, ("medo", dict(yaw=30)), 0.25), pitch=6 * so_), kb(s.t, (0, "solto"), (fz - 0.1, "assobio", 0.25), (fz + 1.35, "solto", 0.3), (s.ff("assobio") - 0.1, "assobio", 0.25), (s.ff("assobio") + 1.0, "solto", 0.3)), kb(s.t, (0, "solto"), (fz - 0.1, "assobio", 0.25), (fz + 1.35, "coracao", 0.3), (s.ff("assobio") - 0.1, "assobio", 0.25), (s.ff("assobio") + 1.0, "solto", 0.3)), alfas=S3, sobe=0.05 * so_, inclina=-0.06 * so_)
        for h in (*ap, s.ff("assobio") + 0.15, s.ff("assobio") + 0.55):
            for d in (0.0, 0.12):
                w = s.t - h - d; (s.brilho(DOG + A(-0.05, -0.42, 1.24), 0.25 + 2.3 * w, "#E8F2FF", 0.75 * (1 - w / 0.6), img="anel") if 0 < w < 0.6 else None)


@cena
def f8(s):
    vo = s.f("elelembrou", "volta") - 0.30; pu = 0.62; c = s.f("elelembrou", "e") - 0.08; p, g, L, v = caminho(s.t, (0, (-7.6, -0.55)), (pu, (-4.78, -0.30)), (pu + 0.05, (-4.76, -0.30))); a = math.sin(15 * s.t)
    if s.t < c:
        s.trav(((-3.9, -3.75, 1.10), (-4.55, -0.2, 0.72), 54), ((-4.0, -3.35, 0.95), (-4.40, -0.2, 0.66), 52)); s.chuva(1.0); q = vai(s.t, pu, pu + 0.22, 2); s.bicho("cao", (*(p + A(0.10, 0.02) * q), 0.42 * vem(s.t, pu - 0.18, pu + 0.30)), g if s.t < pu else 82, ("rimuito" if False else "alegre", dict(pitch=14 * q)), f=-L / 0.52 * math.pi * 1.4 if v > 0.1 else None, rabo=0.95 * a, orelha=0.3 * abs(a), lingua=1.0, abaixa=-0.10 * q)
        s.ele((DOG[0], DOG[1], COLO[0] * q), -84 + 20 * q, ke(s.t, (0, ("alegre", dict(olho=1.15))), (pu, ("rimuito", dict(abre=0.13, pitch=16)), 0.12)), kb(s.t, (0, "aberto"), (pu, mv("guarda", (0.1, 0, 0.1 * a)), 0.12)), kb(s.t, (0, "aberto"), (pu, mv("guarda", (0.1, 0, -0.1 * a)), 0.12)), pernas=None if q < 0.02 else [dict(j=tuple(np.array(u["j"]) * q + A(sg * 0.36, 0, 0.9) * (1 - q)), p=tuple(np.array(u["p"]) * q + A(sg * 0.36, 0, 0) * (1 - q)), a=52 * q) for sg, u in zip((-1, 1), COLO[1])], alfas=S3, chao=0.0, tomba=4 * a * q)
        if s.t > pu:
            s.faiscas(DOG + A(-0.35, -0.3, 1.0), 0.5, 10, s.t - pu, "#FF9DB8", 0.12, dura=1.2); u = s.t - pu; s.placa("coracao", DOG + A(-0.40, -0.45, 1.45 + 0.25 * u), 0.22 * mola(u / 0.16, 0.3), rot=8 * a, a=1 - vai(u, 0.9, 1.3))
    else:
        w = s.t - vo; pe = 0.12 + 0.88 * vai(w, 0.0, 0.55); s.cam((-5.30 + 0.05 * w, -2.55, 0.80), (-4.40, -0.20, 0.66), 56); s.chuva(1.0); al = dict(S3, pe_d=pe); s.ele(DOG + A(0, 0, COLO[0]), -58, ke(s.t, (0, ("alegre", dict(pitch=-16, gy=-0.6))), (vo, ("pasmo", dict(pitch=-16, gy=-0.6, olho=1.18)), 0.15), (vo + 0.7, ("rimuito", dict(pitch=-4)), 0.2)), "solto", kb(s.t, (0, "solto"), (vo + 0.5, "vitoria", 0.2)), pernas=COLO[1], alfas=al, chao=0.0); s.bicho("cao", (-5.02, 0.28, 0), 48, ("alegre", {}), rabo=0.95 * a, lingua=0.8, orelha=0.2 * a); P_ = A(-4.32, -0.44, 0.10); ps = DOG + giro(-58) @ A(0.46, -1.75, 0) * KV + A(0, 0, 0.16); s.brilho(ps, 0.5 + 1.3 * vem(w, 0, 0.9), "#FFE27A", 0.9 * vem(w, -0.05, 1.5)); (s.brilho(ps, 0.3 + 2.0 * w, "#FFF3C4", max(0, 0.9 - 1.2 * w), img="anel") if w > 0.1 else None); s.faiscas(ps, 0.5, 20, w, dura=1.8, tam=0.13)


@cena
def f9(s):
    p, g, L, v = caminho(s.t, (0, (-3.9, -0.55)), (2.2, (-10.9, -0.55))); s.cam((p[0] - 1.9, -3.9, 1.10), (p[0] - 0.15, -0.45, 0.80), 54); s.chuva(1.0); corre(s, p, g, L, ("alegre", dict(abre=0.06)), S4); respinga(s, p, L); s.bicho("cao", (p[0] + 0.92 + 0.10 * math.sin(3 * s.t), -0.05, 0.10 * abs(math.sin(L / 0.52 * math.pi))), -90, ("alegre", {}), f=-L / 0.62 * math.pi * 1.4, rabo=0.8 * math.sin(16 * s.t), orelha=0.5 * abs(math.sin(L * 5)), lingua=1.0)


# ---------------------------------------------------------------- o seu Zeca
ZP = A(0.62, 0.72, 0.0)


@cena
def f10(s):
    q = vai(s.t, 0.2, 3.3); s.sol["portao_e"] = s.P.gira_solta(s.cen, "portao_e", 80 * (1 - q)); s.sol["portao_d"] = s.P.gira_solta(s.cen, "portao_d", -80 * (1 - vai(s.t, 0, 1.6))); s.trav(((-2.6, -6.6, 2.0), (0.2, 1.4, 1.35), 60), ((-1.55, -4.6, 1.55), (0.15, 1.2, 1.15), 55)); s.chuva(1.0); relogio(s, "r2345", 0.17, 0.22, 0.25, 0.76); a = math.radians(80 * (1 - q)); h = A(-1.5 + 1.42 * math.cos(a), 1.85 + 1.42 * math.sin(a), 0); p, g, L, v = caminho(s.t, (0.2, (-0.95, 2.15)), (3.3, (0.35, 1.12))); s.pessoa("zeca", (0.42 * q - 0.55 * (1 - q), 1.05 + 0.75 * (1 - q), 0), 176 - 30 * (1 - q), ("cansado", dict(yaw=12)), mv("pede", (0.05, -0.1, 0.45)), mv("pede", (0.05, -0.1, 0.30)), pernas=passos(1.4 * q, KA, 0.36, 0.14) if 0.02 < q < 0.98 else None, k=KA)
    r = caminho(s.t, (2.0, (-9.5, -0.75)), (3.93, (-2.6, -0.45))); (corre(s, r[0], r[1], r[2], ("firme", {}), S4) if s.t > 2.0 else None)


@cena
def f11(s):
    dv = s.f("todosdias", "dava") - 0.15; so = s.f("todosdias", "só") - 0.15; abre_portao(s); s.trav(((-0.9, -4.6, 1.60), (1.05, 0.7, 1.02), 56), ((-0.2, -3.7, 1.45), (1.25, 0.7, 1.05), 52)); a = math.sin(13 * s.t)
    for i, (n, x0, y0) in enumerate((("c1", -5.2, -0.9), ("menina", -3.6, 0.2), ("c4", -6.6, 0.1), ("c5", -7.9, -0.7))):
        x = x0 + 1.55 * s.t; pr = vai(x, -0.9, 0.3); s.pessoa(n, (x if x < -0.2 else -0.2 + 0.25 * (x + 0.2), y0 * (1 - pr) + pr * (0.6 + 1.55 * max(0, x + 0.6)), 0), 90 + 90 * pr, ("neutro", {}), *bracos_andar(1.55 * s.t + i, KC), pernas=passos(1.55 * s.t + i * 0.3, KC), k=KC)
    s.pessoa("zeca", (2.45, 0.62, 0), -38, ke(s.t, (0, ("cansado", {})), (dv + 0.35, ("feliz", dict(abre=0.08)), 0.2)), "solto", kb(s.t, (0, "solto"), (dv + 0.45, mv("acena", (0.14 * a, 0, 0)), 0.25)), k=KA); s.ele((1.05, -0.25, 0), 34, ke(s.t, (0, ("alegre", {})), (dv, ("feliz", dict(abre=0.08)), 0.2), yaw=14), kb(s.t, (0, "solto"), (dv, mv("acena", (0.14 * a, 0, 0)), 0.2)), "solto", sobe=0.10 * abs(math.sin(7 * s.t))); s.brilho((1.75, 0.1, 1.2), 2.4, "#FFE9A8", 0.25 * vai(s.t, so, so + 0.4)); lembranca(s); s.clarao(1 - s.t / 0.3 if s.t < 0.3 else vai(s.t, s.d - 0.25, s.d), (255, 246, 222))


@cena
def f12(s):
    bo = s.f("bomdia") - 0.05; a = math.sin(14 * s.t); s.trav(((0.55, -2.6, 1.20), (-1.05, -0.30, 1.12), 50), ((0.35, -2.35, 1.20), (-1.05, -0.30, 1.16), 46)); s.chuva(1.0); s.ele((-1.05, -0.30, 0), 34, ke(s.t, (0, ("cansado", dict(abre=0.05))), (bo, ("alegre", dict(olho=1.12)), 0.15), (1.6, ("medo", dict(boca_c=0.4)), 0.25)), "solto", kb(s.t, (0, "barriga"), (bo, mv("acena", (0.14 * a, 0, 0.1)), 0.15)), sobe=0.10 * vem(s.t, bo, bo + 0.35), inclina=0.16 * (1 - vai(s.t, bo - 0.1, bo + 0.1)), alfas=S4)


def zeca(s, e, be, bd, g=-52, **kw):
    s.sol["portao_e"] = s.P.gira_solta(s.cen, "portao_e", 0); return s.pessoa("zeca", ZP, g, e, be, bd, k=KA, **kw)


@cena
def f13(s):
    ma, es, so, ev = s.f("quasemeia", "mas") - 0.1, s.f("soummenino") - 0.1, s.f("soummenino", "só") - 0.1, s.f("soummenino", "você") - 0.3; g = K(s.t, (0, 150), (0.15, 150), (0.75, -52)); e = ke(s.t, (0, ("cansado", {})), (0.4, ("duvida", {}), 0.25), (ma, ("sono", dict(abre=0.04)), 0.3), (es, ("duvida", dict(olho=1.12)), 0.25), (so, ("pensa", dict(gy=0.5)), 0.3), (ev, ("alegre", dict(olho=1.22, abre=0.05)), 0.12)); be, bd = kb(s.t, (0, "pede"), (0.6, "solto", 0.3), (ma, "ombros", 0.3), (es, "solto", 0.3), (so, "cintura", 0.3), (ev, "aberto", 0.15)), kb(s.t, (0, "pede"), (0.6, "solto", 0.3), (ma, "apontacima", 0.3), (es, "queixo", 0.3), (so, "coca", 0.3), (ev, "aponta", 0.12))
    if s.t < es - 0.15:
        s.trav(((-2.35, -2.95, 1.45), (-0.15, 0.30, 1.10), 54), ((-2.20, -2.75, 1.45), (-0.12, 0.30, 1.12), 53)); s.ele((-1.05, -0.30, 0), 58, ("medo", dict(boca_c=0.3)), "solto", kb(s.t, (0, "acena"), (0.9, "solto", 0.4)), alfas=S4)
    else:
        w = s.t - es; s.cam((-0.75 + 0.05 * w, -1.85 + 0.10 * w, 1.42), (0.55, 0.72, 1.36), 47 - 1.2 * w)
    s.chuva(1.0); zeca(s, e, be, bd, g, sobe=0.14 * vem(s.t, ev, ev + 0.35)); (s.linhas(0.35 * (1 - vai(s.t, ev, ev + 0.6)), 0.5, 0.45, cor=(255, 240, 180)) if s.t > ev else None)


@cena
def f14(s):
    f = s.f("senti", "falta") - 0.1; s.trav(((-2.05, -2.75, 1.40), (-0.18, 0.25, 1.12), 52), ((-1.70, -2.45, 1.38), (-0.15, 0.25, 1.16), 48)); s.chuva(1.0); zeca(s, ke(s.t, (0, ("alegre", {})), (f, ("carinho", dict(agua=0.6)), 0.3), (2.4, ("chorafeliz", dict(gota=-1, gota2=-1)), 0.4), gota=(s.t - 2.3) / 1.3 if s.t > 2.3 else -1), kb(s.t, (0, "aberto"), (f, "coracao", 0.35)), kb(s.t, (0, "solto"), (2.2, mv("pede", (0, -0.1, 0.3)), 0.35))); s.ele((-0.62, -0.02, 0), 56, ke(s.t, (0, ("pasmo", {})), (f + 0.2, ("carinho", dict(agua=0.6)), 0.4), (2.5, ("feliz", {}), 0.3)), "coracao", "solto", alfas=S4)


@cena
def f15(s):
    w = s.t - 0.35; q = vai(w, 0, 0.6); s.trav(((-1.35, -2.90, 0.82), (-0.45, -0.02, 0.80), 62), ((-1.15, -3.15, 1.05), (-0.40, -0.02, 0.90), 61)); s.chuva(1.0); s.ele((-0.62, -0.02, 0), 16, ke(s.t, (0, ("pasmo", dict(pitch=-18, gy=-0.7))), (0.9, ("feliz", dict(abre=0.10)), 0.2)), kb(s.t, (0, "aberto"), (1.0, "vitoria", 0.2)), kb(s.t, (0, "aberto"), (1.0, "vitoria", 0.2)), pernas=((0, 0), (0.42 * vai(w, 0.05, 0.4) * (1 - vai(w, 0.9, 1.2)), 0.34 * vai(w, 0.05, 0.4) * (1 - vai(w, 0.9, 1.2)))), alfas=dict(S4, perna_d=0.10 + 0.90 * q)); zeca(s, ("feliz", {}), "reza", "reza"); p = A(-0.52, -0.12, 0.34); s.brilho(p, 0.7 + 1.5 * vem(w, 0, 0.9), "#FFE27A", 0.75 * vem(w, -0.05, 1.5), por_cima=True); (s.brilho(p, 0.3 + 2.2 * w, "#FFF3C4", max(0, 0.9 - 1.1 * w), img="anel", por_cima=True) if w > 0.05 else None); s.faiscas(p, 0.55, 22, w, dura=1.7, tam=0.14)


# ---------------------------------------------------------------- o amigo
EUJ = JA + A(0.0, 1.05, 0.0)


@cena
def f16(s):
    fz, so, ch = s.f("janela", "faz") - 0.15, s.f("janela", "sozinho") - 0.15, s.f("janela", "na", 1) - 0.1; ar = 1.05; al = dict(S5, braco_d=0.14)
    if s.t < fz:
        s.trav(((-10.2, -4.4, 1.60), (-12.3, 1.9, 1.10), 56), ((-10.6, -3.4, 1.45), (-12.9, 2.1, 1.15), 52)); p, g, L, v = caminho(s.t, (0, (-8.2, -0.45)), (ar, (-12.1, 0.55)), (ar + 0.35, (-13.0, 1.05)), (ar + 0.4, (-13.02, 1.05))); relogio(s, "r2352", 0.83, 0.20, 0.35, 0.74)
        if v > 0.4:
            corre(s, p, g, L, ("firme", {}), al)
        else:
            s.ele(EUJ, K(s.t, (ar, -120), (ar + 0.6, -172)), ("medo", dict(pitch=8)), "solto", "coracao", alfas=al)
        s.pessoa("amigo", JA + A(0.0, 4.15, 0.015), -6, ("triste", dict(gy=-0.5, pitch=-10)), "queixo", "solto", k=KC, luz=(1.05, 0.94, 0.80), som=0.2)
    else:
        w = s.t - fz; M1, M2, CO, GI, BA = 0.55, 0.92, 1.35, 1.85, 9.0; a = toque(w, M1, M2, CO, GI, BA, x0=0.0, chega=0.0); s.cam((-12.72 - 0.05 * w, 4.55 - 0.06 * w, 1.34), (-13.02, 1.05, 1.10), 47); s.ele(EUJ + A(0, 0.10 * (vem(w, M1 - 0.2, M1 + 0.2) + vem(w, M2 - 0.2, M2 + 0.2)), 0), 180 + a["gira"] - 90, ke(w, (0, ("firme", dict(boca_c=0.4))), (GI + 0.6, ("triste", dict(agua=0.6, pitch=4)), 0.4)), a["be"] if w < GI + 0.7 else kb(w, (0, "guarda"), (GI + 0.7, "solto", 0.4)), a["bd"] if w < GI + 0.7 else kb(w, (0, "guarda"), (GI + 0.7, "coracao", 0.4)), alfas=al, luz=(0.86, 0.84, 0.98), L=(0.2, 0.7, 0.6))
    s.chuva(1.0)


@cena
def f17(s):
    m1, m2, co, gi = s.f("maodevagar", "mão", 0) + 0.05, s.f("maodevagar", "mão", 1) + 0.05, s.f("maodevagar", "cotovelo") + 0.25, s.f("maodevagar", "girou") + 0.05; a = toque(s.t, m1, m2, co, gi, 9.0, x0=0.0, chega=0.0); al = dict(S5, braco_d=0.14); b = toque(s.t, m1 + 0.12, m2 + 0.12, co + 0.12, 9.0, 9.0, x0=0.0, chega=0.0, perto="bd", longe="be", sent=-1); s.trav(((-10.55, 0.35, 1.45), (-12.85, 2.95, 1.16), 50), ((-10.75, 0.62, 1.45), (-12.90, 2.98, 1.18), 47)); s.chuva(1.0); quarto_amigo(s); s.ele(JA + A(0.0, 2.40, 0), 158 + a["gira"] - 90, ke(s.t, (0, ("firme", dict(boca_c=0.4))), (gi + 0.4, ("pasmo", dict(olho=1.15)), 0.2), yaw=-40), a["be"], a["bd"], alfas=al, luz=(0.92, 0.88, 0.96)); s.pessoa("amigo", JA + A(-0.05, 3.98, 0.015), 26, ke(s.t, (0, ("triste", {})), (m1 + 0.1, ("duvida", dict(olho=1.12)), 0.2), (co, ("pasmo", dict(olho=1.2)), 0.2), (gi + 0.2, ("alegre", dict(olho=1.2, abre=0.06)), 0.2)), b["be"], b["bd"], k=KC, luz=(1.05, 0.94, 0.80), som=0.3)


@cena
def f18(s):
    ba = s.f("barrigada", "barrigada") + 0.30; porta(s, "porta_amigo", vai(s.t, 0.0, 0.16, 2)); w = s.t - ba; s.trav(((-11.25, -3.55, 1.20), (-11.35, 0.7, 1.02), 58), ((-11.45, -3.00, 1.12), (-11.45, 0.5, 1.02), 52)); s.chuva(1.0); C = A(-11.50, 0.42, 0); a = toque(s.t, -9, -9, -9, 9, ba, chega=0.0, x0=0.0); ju = 0.30 * vai(w, -0.14, 0.16, 2)
    p, g, L, v = caminho(s.t, (0.0, (-11.0, 3.6)), (ba - 0.50, (-10.92, 1.15)), (ba - 0.22, (-10.98, 0.44))); q = caminho(s.t, (0.0, (-13.0, 1.15)), (ba - 0.50, (-12.15, 0.48)), (ba - 0.22, (-12.03, 0.42))); al = dict(S5, braco_d=0.14)
    if w < -0.22:
        corre(s, q[0], q[1], q[2], ("alegre", dict(abre=0.08)), al, inclina=0.14); c = corrida(L, KC); s.pessoa("amigo", (*p, 0.0), g, ("alegre", dict(abre=0.10)), c["be"], c["bd"], pernas=c["pernas"], sobe=c["sobe"], inclina=0.14, k=KC, luz=(0.95, 0.86, 0.86))
    else:
        s.ele(C + A(-0.53 + ju, 0, 0), 84, ("rimuito", dict(abre=0.12, yaw=-14)), "cima", "cima", sobe=a["sobe"], inclina=-0.16 * a["pul"], alfas=al); s.pessoa("amigo", C + A(0.52 - ju, 0, 0), -84, ("rimuito", dict(abre=0.13, yaw=14)), "cima", "cima", sobe=a["sobe"], inclina=-0.16 * a["pul"], k=KC, luz=(0.95, 0.86, 0.86))
    if w > 0:
        P_ = C + A(0, -0.12, 0.98); s.brilho(P_, 0.6 + 3.4 * w, "#FFF2B0", max(0, 1 - w / 0.5), img="raios", rot=50 * w); s.brilho(P_, 0.4 + 2.6 * w, "#FFFFFF", max(0, 0.9 - w / 0.5), img="anel"); s.faiscas(P_, 0.8, 16, w, dura=1.0, tam=0.15); s.letra("bum", 0.77, 0.25, 0.66 * mola(w / 0.14, 0.3), min(1, w * 14) * (1 - vai(w, 0.75, 1.0)), 6)


AE, AA = A(-11.42, 0.35, 0), A(-10.42, 0.62, 0)


@cena
def f19(s):
    ev, ca = s.f("evoce") - 0.05, s.f("evoce", "o") - 0.05; a = math.sin(14 * s.t); s.trav(((-10.9, -3.15, 1.35), (-10.92, 0.45, 1.02), 52), ((-10.9, -2.75, 1.32), (-10.90, 0.45, 1.05), 49)); s.chuva(1.0); porta(s, "porta_amigo", 1); s.pessoa("amigo", AA, -58, ke(s.t, (0, ("pasmo", dict(olho=1.25))), (ev, ("alegre", dict(olho=1.18)), 0.12), (ca + 0.2, ("rimuito", {}), 0.2)), kb(s.t, (0, "bochecha"), (ev, "aberto", 0.15), (ca, mv("coca", (0.05 * a, 0, 0.05 * a)), 0.2)), kb(s.t, (0, "bochecha"), (ev, "aponta", 0.12), (ca, mv("coca", (0.05 * a, 0, -0.05 * a)), 0.2)), k=KC, sobe=0.42 * abs(math.sin(8 * s.t)) * vai(s.t, ev, ev + 0.2), luz=(0.90, 0.86, 0.94)); s.ele(AE, 56, ke(s.t, (0, ("rimuito", dict(abre=0.08))), (ev, ("alegre", dict(agua=0.6)), 0.3), (ca + 0.5, ("chorafeliz", dict(gota=-1, gota2=-1)), 0.4)), "coracao", kb(s.t, (0, "solto")), alfas=dict(S5, braco_d=0.14), sobe=0.14 * abs(math.sin(8 * s.t + 1)) * vai(s.t, ev, ev + 0.2))


@cena
def f20(s):
    s.trav(((-10.75, -1.95, 1.22), (-11.40, 0.35, 1.18), 44), ((-10.95, -1.65, 1.22), (-11.40, 0.35, 1.24), 40)); s.chuva(1.0); s.ele(AE, 24, ke(s.t, (0, ("alegre", dict(agua=0.8))), (0.5, ("chorafeliz", dict(gota=-1, gota2=-1)), 0.4), (1.4, ("carinho", dict(palp=1.0)), 0.4), gota=(s.t - 0.4) / 1.4 if s.t > 0.4 else -1, gota2=(s.t - 0.9) / 1.4 if s.t > 0.9 else -1), "coracao", "coracao", alfas=dict(S5, braco_d=0.14)); s.brilho(AE + A(0, 0.3, 1.2), 2.6, "#FFE9A8", 0.26 * vai(s.t, 0.4, 1.4))


@cena
def f21(s):
    ca, hi = s.f("sembraco", "cadê") - 0.1, s.f("historia") - 0.05; vo = hi + 0.85; w = s.t - vo; al = dict(S5, braco_d=0.10 + 0.90 * vai(w, 0, 0.55)); a = math.sin(7 * s.t); s.trav(((-10.65, -2.65, 1.28), (-10.95, 0.45, 1.06), 52), ((-10.85, -2.35, 1.26), (-10.98, 0.45, 1.10), 49)); s.chuva(1.0); porta(s, "porta_amigo", 1); mao = kb(s.t, (0, "acena"), (0.3, mv("acena", (0.06 * a, -0.1, 0.05 * a)), 0.2), (hi, mv("coca", (0, -0.1, 0)), 0.3), (vo + 0.25, "vitoria", 0.2)); s.pessoa("amigo", AA, -58, ke(s.t, (0, ("alegre", {})), (0.25, ("duvida", dict(olho=1.15)), 0.2), (ca, ("duvida", dict(olho=1.15, gy=-0.1, rol=8)), 0.2), (vo + 0.2, ("pasmo", dict(olho=1.25)), 0.15), (vo + 0.8, ("rimuito", {}), 0.2)), "solto", kb(s.t, (0, "solto"), (ca, "aponta", 0.2), (vo + 0.2, "bochecha", 0.2)), k=KC, luz=(0.90, 0.86, 0.94)); s.ele(AE, 38, ke(s.t, (0, ("feliz", {})), (0.5, ("duvida", dict(yaw=20, gx=0.4)), 0.25), (hi, ("sem_graca", dict(abre=0.05)), 0.2), (vo + 0.2, ("rimuito", {}), 0.2)), "solto", mao, alfas=al); p = AE + A(0.22, -0.30, 1.05); s.brilho(p, 0.6 + 1.6 * vem(w, 0, 0.9), "#FFE27A", 0.9 * vem(w, -0.05, 1.5)); (s.brilho(p, 0.3 + 2.2 * w, "#FFF3C4", max(0, 0.9 - 1.1 * w), img="anel") if w > 0.05 else None); s.faiscas(p, 0.55, 22, w, dura=1.6, tam=0.14)


# ---------------------------------------------------------------- falta um minuto
@cena
def f22(s):
    q = mola(s.t / 0.30, 0.2); s.trav(((-11.2, -3.25, 1.30), (-10.95, 0.45, 1.28), 60), ((-11.15, -3.05, 1.32), (-10.95, 0.45, 1.32), 58)); s.chuva(1.0); relogio(s, "r2359", 0.17, 0.24, 0.25, 0.82); s.estrela((-10.93, -0.10, 2.95 - 1.02 * q), 0, ke(s.t, (0, ("alegre", dict(abre=0.08))), (1.7, ("malandro", {}), 0.2)), kb(s.t, (0, "acena"), (0.5, "segura", 0.2)), kb(s.t, (0, mv("acena", (0.1 * math.sin(15 * s.t), 0, 0))), (0.5, mv("aponta", (-0.8, 0.1, 0.2 + 0.08 * math.sin(16 * s.t))), 0.2), (1.8, "acena", 0.2)), roda=180 - 8 * math.sin(3 * s.t), brilha=0.35, k=KS * 0.92); s.ele(AE, 24, ke(s.t, (0, ("susto", dict(pitch=16, gy=0.6))), (1.0, ("medo", dict(pitch=14, gy=0.6)), 0.2)), kb(s.t, (0, "guarda"), (0.9, "bochecha", 0.2)), kb(s.t, (0, "guarda"), (0.9, "bochecha", 0.2)), alfas=S6); s.pessoa("amigo", AA, -18, ("pasmo", dict(pitch=16, gy=0.6, olho=1.2)), "guarda", "guarda", k=KC, luz=(0.90, 0.86, 0.94))


@cena
def f23(s):
    im = s.f("faltaela", "falta") - 0.1; pe = s.f("faltaela", "pessoa") - 0.2
    if s.t < pe:
        s.trav(((-10.5, -2.55, 1.28), (-10.98, 0.42, 1.10), 54), ((-10.7, -2.35, 1.28), (-11.05, 0.42, 1.14), 51)); s.ele(AE, K(s.t, (0, 20), (im, 20), (im + 0.4, 62)), ke(s.t, (0, ("medo", {})), (im, ("triste", dict(olho=1.1)), 0.3), (im + 0.8, ("firme", dict(sa_e=2, sa_d=2)), 0.3)), "solto", kb(s.t, (0, "bochecha"), (im, "coracao", 0.3)), alfas=S6); s.pessoa("amigo", AA + A(0.15, 0.2, 0), -50, ("medo", {}), "solto", "solto", k=KC, luz=(0.90, 0.86, 0.94))
    else:
        w = s.t - pe; s.cam((-14.7 + 0.35 * w, 0.18, 1.58), (-1.5, -0.35, 1.18), 56); s.ele(A(-11.62, -0.52, 0), 80, ("firme", {}), "solto", "solto", alfas=S6); s.pessoa("amigo", (-10.85, 0.42, 0), 78, ("firme", dict(boca_c=0.5)), "solto", mv("aponta", (0, 0, 0.2)), k=KC, luz=(0.90, 0.86, 0.94)); s.brilho((0.9, 3.0, 1.3), 5.5, "#FFC46A", 0.42); s.brilho((-1.5, 3.0, 1.5), 4.0, "#FFD27A", 0.30)
    s.chuva(1.0)


@cena
def f24(s):
    p, g, L, v = caminho(s.t, (0.35, (-9.6, -0.45)), (2.9, (-2.0, -0.55))); do = s.f("junta", "dobra") - 0.1; q = vem(s.t, do, do + 0.9); s.cam((p[0] + 3.1 - 0.35 * s.t, -2.55 + 0.4 * q, 0.85), (p[0] + 0.15, -0.45, 0.95), 52, rol=-7 * q); s.chuva(1.0); (corre(s, p, g - 22 * q, L, ("bravo", dict(abre=0.06, boca_c=0.2)), S6, inclina=0.34, tomba=12 * q) if s.t > 0.35 else s.ele((*p, 0), 88, ("bravo", dict(boca_c=0.2)), "corre_f", "corre_t", inclina=0.30, alfas=S6, sobe=-0.0)); respinga(s, p, L) if s.t > 0.35 else None; s.linhas(0.40 * vai(s.t, 0.35, 0.8), 0.5, 0.5, cor=(225, 235, 255)); s.brilho((p[0] - 0.1, -0.3, 0.9), 1.4, "#FFE27A", 0.22 * vai(s.t, 0.2, 0.7))


CASCA = A(-0.75, -0.55, 0.02)


@cena
def f25(s):
    es, ga = s.f("junta", "escorrega"), s.f("junta", "gira") - 0.15; h = es + 0.42; w = s.t - h
    if s.t < h + 0.10:
        s.cam((-0.25, -2.35, 0.42), (-0.78, -0.5, 0.42), 52); p, g, L, v = caminho(s.t, (h - 1.2, (-5.1, -0.55)), (h, (-0.72, -0.55)), (h + 0.4, (-0.10, -0.55))); s.obj("casca", lambda B: E.banana(B, (0, 0, 0), 1.0, casca=True), CASCA + A(1.1 * max(0, w) * 3, 0, 0.02), giro(20 + 600 * max(0, w)), 0.34, som=0.35); corre(s, p, g, L, ("bravo", {}), S6)
    else:
        q = min(1, (w - 0.10) / (s.d - h - 0.10)); u = 0.55 * q + 0.45 * q * q; z = 0.20 + 0.80 * math.sin(math.pi * min(0.86, 0.10 + 0.76 * u)); x = -0.30 + 1.05 * u; s.cam((0.75 + 0.10 * q, -4.55, 1.05), (0.25 + 0.35 * q, -0.3, 1.52), 62); s.ele((x, -0.45, z), 90, ("susto", dict(abre=0.13, olho=1.22)), mv("aberto", (0.1, 0.1, 0.4)), mv("aberto", (0.1, -0.1, 0.5)), incl=(38 + 640 * u, 0), piv=(0, 0, 2.6), pernas=((0.45, 0.15), (-0.35, 0.10)), alfas=S6, chao=0.0); s.obj("casca", lambda B: E.banana(B, (0, 0, 0), 1.0, casca=True), (0.9 + 1.1 * q, -0.9, 0.3 + 1.2 * math.sin(math.pi * min(1, 0.2 + q))), giro(500 * q, 300 * q), 0.34); s.linhas(0.28, 0.5, 0.45, cor=(225, 235, 255)); (s.letra("ploft", 0.20, 0.22, 0.60 * mola((w - 0.1) / 0.14, 0.3), min(1, (w - 0.1) * 12) * (1 - vai(w, 0.8, 1.05)), -10))
    s.chuva(1.0)


@cena
def f26(s):
    w = s.t; q = vai(w, 0, 0.16, 2); m = vem(w, 0.10, 0.50); s.trav(((0.9, -4.3, 0.95), (0.88, 0.2, 1.00), 50), ((0.9, -3.9, 1.05), (0.88, 0.2, 1.05), 47)); s.chuva(1.0); s.ele((0.86, 0.15, 0.55 * (1 - q)), 2, ke(s.t, (0, ("susto", {})), (0.14, ("esforco", {}), 0.05), (0.55, ("alegre", dict(abre=0.05, olho=1.15)), 0.15)), kb(s.t, (0, "aberto"), (0.40, "vitoria", 0.18)), kb(s.t, (0, "aberto"), (0.40, "vitoria", 0.18)), sobe=-0.30 * m, pernas=((0.0, 0), (0.0, 0)) if m < 0.05 else tuple(dict(j=(sg * (0.42 + 0.22 * m), -0.35 * m, 0.95), p=(sg * (0.36 + 0.14 * m), 0, 0.0 + 0.30 * m), a=0) for sg in (-1, 1)), alfas=S6, chao=0.0)
    if w > 0.14:
        u = w - 0.14; [s.brilho((0.86 + (0.3 + 1.3 * u) * math.cos(i * 0.7), 0.15 + (0.2 + 0.7 * u) * math.sin(i * 0.7), 0.06 + 0.5 * u * (1 - u)), 0.13, "#DCEBFF", max(0, 0.8 * (1 - u / 0.6)), img="bola") for i in range(9)]; s.faiscas((0.86, 0.0, 1.25), 0.9, 14, w - 0.45, dura=1.4, tam=0.15)
