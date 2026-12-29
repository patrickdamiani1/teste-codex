"""EP08, capítulo 4 (fim): as portas da rua, a casa da avó e a mão que volta."""
from diretor import *
from cenas8_1 import COLO
from cenas8_3 import lembranca, CAIU

FRA = dict(tudo=0.66, cabeca=0.86, mao_d=0.30); MAOV = dict(tudo=0.66, cabeca=0.86, mao_d=1.0); O_A = E.ombro("adulto", 1); O_B = E.ombro("adulto", -1); QUENTE = (1.06, 0.96, 0.84)


def porta(s, qual, q):
    s.sol[qual] = s.P.gira_solta(s.cen, qual, 86 * q)


def bate(t, *h):
    """braço que bate na porta nas horas h"""
    q = max([0.0] + [vem(t, a - 0.09, a + 0.09) for a in h]); return mistura_b(((0.40, -0.50, 0.02), (0.28, -0.86, 0.72), "punho", (-0.3, 0.2, 0), (-0.1, -0.5, 1)), ((0.34, -0.66, 0.10), (0.22, -1.22, 0.62), "punho", (-0.3, 0.2, 0), (-0.1, -0.8, 0.8)), q)


# ---------------------------------------------------------------- as portas
MAOS = lambda d: ((0.36, -0.68, 0.06), (0.10, -1.32, 0.36 + d), "aberta", (-1, 0, 0), (0, -0.7, 0.7)); VZ, VI, AV = A(-5.2, 0, 0), A(6.5, 0, 0), A(13.0, 0, 0)


@cena
def d18(s):
    ab = 1.78; q = vai(s.t, ab, ab + 0.35, 2); porta(s, "porta_vizinha", q); e = ke(s.t, (0, ("medo", {})), (s.f("alguemai") - 0.05, ("triste", dict(olho=1.1)), 0.2), (ab, ("susto", {}), 0.15), (ab + 0.5, ("alegre", dict(sa_e=8, sa_d=8)), 0.3))
    if s.t < 1.86:
        s.cam((-6.75 + 0.10 * s.t, 3.02, 1.30), (-5.20, 2.42, 1.16), 50); s.ele(VZ + A(0.05, 2.40, 0), -152, e, "solto", bate(s.t, 0.12, 0.30, 0.48), alfas=FRA, L=(-0.6, 0.35, 0.6))
    else:
        s.cam((-3.35 - 0.10 * (s.t - ab), 1.40 + 0.10 * (s.t - ab), 1.50), (-5.12, 2.98, 1.16), 50); s.ele(VZ + A(0.05, 2.30, 0), 176, e, "solto", kb(s.t, (0, "solto"), (2.5, mv("acena", (0.10 * math.sin(12 * s.t), 0, 0)), 0.3)), alfas=FRA); s.pessoa("vizinha", VZ + A(-0.02, 3.52, 0.017), 8, ke(s.t, (0, "neutro"), (ab + 0.3, ("duvida", dict(olho=1.1)), 0.2), (3.7, ("bravo", dict(sa_e=-8, sa_d=-8)), 0.3)), kb(s.t, (0, "solto"), (ab + 0.4, "cintura", 0.3)), kb(s.t, (0, "solto"), (ab + 0.5, "coca", 0.35), (3.4, "cintura", 0.3)), k=KA, luz=QUENTE)
    s.chuva(1.0)


@cena
def d19(s):
    fe = s.ff("comprar") + 0.12; q = vai(s.t, 0.0, 0.25, 2) * (1 - vai(s.t, fe, fe + 0.13, 2)); tr = 0.03 * math.exp(-max(0, s.t - fe - 0.13) * 9) * math.sin(60 * s.t) * (s.t > fe + 0.13); porta(s, "porta_vizinho", q); s.trav(((7.75 + tr, 0.65, 1.50), (6.45, 3.2, 1.12), 50), ((7.55 + tr, 0.95, 1.48), (6.45, 3.2, 1.14), 47)); s.chuva(1.0); s.ele(VI + A(-0.08, 2.28, 0), -176, "medo", kb(s.t, (0, "solto"), (0.3, "pede", 0.2), (fe, "guarda", 0.1)), kb(s.t, (0, "solto"), (0.3, "pede", 0.2), (fe, "guarda", 0.1)), alfas=FRA, inclina=-0.14 * vai(s.t, fe, fe + 0.15))
    if s.t < fe + 0.13:
        a = math.sin(15 * s.t); s.pessoa("vizinho", VI + A(0.02, 3.55 + 0.25 * vai(s.t, fe - 0.1, fe + 0.1), 0.017), -4, ke(s.t, (0, "bravo"), (1.4, ("bravo", dict(abre=0.05)), 0.2), yaw=6 * a), kb(s.t, (0, "cintura")), mv("acena", (0.22 * a, -0.1, -0.1)), k=KA, luz=QUENTE)
    else:
        w = s.t - fe - 0.13; s.letra("bum2", 0.44, 0.24, 0.62 * mola(w / 0.14, 0.3), min(1, w * 14), -7)


@cena
def d20(s):
    vi = 0.95; p, g, L, v = caminho(s.t, (0, (8.75, 0.30)), (vi + 0.35, (8.75, 0.30)), (vi + 2.6, (7.1, 0.10))); an = v > 0.1; s.trav(((9.0, -2.75, 0.85), (9.35, 0.4, 0.62), 50), ((8.7, -2.60, 0.80), (9.15, 0.4, 0.62), 49)); s.chuva(1.0); s.bicho("gato", (*p, 0), K(s.t, (0, 78), (vi, 78), (vi + 0.35, -84)), ke(s.t, (0, ("duvida", {})), (0.55, ("bravo", dict(palp=0.45)), 0.2), (vi, ("malandro", dict(palp=1.0, pitch=16)), 0.2)), f=-L / 0.40 * math.pi * 1.4 if an else None, rabo=0.5 * math.sin(5 * s.t), senta=1 - vai(s.t, vi - 0.05, vi + 0.25), orelha=-0.1); q = vai(s.t, 0, 0.3); s.ele(A(10.05, 0.42, 0.22 - 1.33 * KV), -72, ke(s.t, (0, ("alegre", dict(pitch=-6))), (vi + 0.1, ("pasmo", dict(pitch=-4)), 0.2), (vi + 0.9, ("arrasado", {}), 0.4)), "solto", kb(s.t, (0, mv("pede", (0, -0.1, 0.05))), (vi + 0.8, "solto", 0.4)), pernas=tuple(dict(j=(sg * 0.56, -0.98, 2.02), p=(sg * 0.50, -0.34, 1.33 - 0.22 / KV), a=0, g=10 * sg) for sg in (-1, 1)), inclina=0.10, chao=0.0, alfas=FRA)


@cena
def d21(s):
    c = s.f("sobra", "a", 0) - 0.12; p, g, L, v = caminho(s.t, (0, (9.6, -0.30)), (c + 0.4, (11.15, -0.10)), (c + 0.5, (11.2, -0.10)), (c + 0.9, (11.2, -0.10)), (s.d + 0.6, (12.2, 0.9))); an = v > 0.15; b = bracos_andar(L); e = ke(s.t, (0, "arrasado"), (c - 0.25, ("triste", dict(pitch=6, olho=1.1)), 0.35), (c + 0.8, ("firme", dict(sa_e=2, sa_d=2)), 0.4)); at = dict(pernas=passos(L) if an else None, sobe=0.05 * abs(math.sin(L / (1.04 * KV) * math.pi)) if an else 0, alfas=FRA)
    if s.t < c:
        s.cam((11.9 + 0.35 * s.t, -2.9, 1.15), (10.2 + 0.55 * s.t, -0.2, 1.02), 46); s.ele((*p, 0), g - 18, e, b[0], b[1], **at)
    else:
        s.cam((9.55 + 0.20 * (s.t - c), -3.4 + 0.25 * (s.t - c), 1.75), (12.35, 2.4, 1.42), 60); s.ele((*p, 0), g + 25 if not an else g, e, b[0], b[1], **at); s.brilho((13.0, 3.1, 1.2), 3.2, "#FFC46A", 0.20)
    s.chuva(1.0)


@cena
def d22(s):
    b = s.f("beijo", "beijo") - 0.05; s.trav(((0.35, -2.66, 1.36), (0.02, -1.05, 1.20), 66), ((0.22, -2.58, 1.40), (0.02, -1.05, 1.27), 58)); q = vai(s.t, b - 0.75, b - 0.02); s.pessoa("avo", (-0.50 + 0.03 * q, -1.20, 0), 84, ke(s.t, (0, ("carinho", dict(pitch=-4))), (b - 0.3, ("carinho", dict(palp=1.0, boca_w=0.05, pitch=-4)), 0.2), (b + 0.4, ("feliz", dict(pitch=0)), 0.2), yaw=-16), mv("pede", (0, -0.1, 0.45)), mv("pede", (0, -0.1, 0.45)), k=KA, inclina=0.06 + 0.17 * q - 0.12 * vai(s.t, b + 0.3, b + 0.7)); s.ele((0.32, -1.10, 0.735 - 1.33 * 0.215), -14, ke(s.t, (0, ("chora", dict(yaw=-22, pitch=-4, gy=-0.4))), (b - 0.2, ("carinho", dict(yaw=-10, palp=1.0, rol=-6)), 0.2), (b + 0.45, ("feliz", dict(yaw=-10, abre=0.08)), 0.2), gota=(s.t % 1.6) / 1.4 if s.t < b - 0.4 else -1), kb(s.t, (0, mv("olhamao", (-0.2, 0, -0.05))), (b - 0.8, mv("pede", (0, 0, 0.1)), 0.3), (b + 0.35, "vitoria", 0.25)), kb(s.t, (0, "solto"), (b + 0.35, "vitoria", 0.25)), nome="voce_p", k=0.215, pernas=PENDURADO(1.60, 4.0 * s.t if s.t > b else 1.5 * s.t), chao=-9, som=0.0); lembranca(s)
    if s.t > b:
        u = s.t - b; s.placa("coracao", (0.05, -1.50, 1.72 + 0.10 * u), 0.22 * mola(u / 0.16, 0.3), rot=8 * math.sin(6 * u), a=1 - vai(u, 0.8, 1.2)); s.faiscas((0.10, -1.45, 1.45), 0.5, 16, u, "#FFD36A", 0.12, dura=1.2)
    s.clarao(1 - s.t / 0.3 if s.t < 0.3 else vai(s.t, s.d - 0.25, s.d), (255, 246, 222))


@cena
def d23(s):
    o, na, te = s.f("oculos", "ela") - 0.1, s.f("oculos", "com") - 0.05, s.f("oculos", "testa") - 0.15; p, g, L, v = caminho(s.t, (0, (-0.75, 1.15)), (o - 0.5, (-1.35, 0.05)), (o - 0.4, (-1.36, 0.04)), (o + 0.3, (-1.62, -0.45)), (o + 0.35, (-1.62, -0.45))); an = v > 0.12; x = vai(s.t, te - 0.75, te + 0.05); s.cam(A(-0.55, -2.60, 1.52) * (1 - x) + A(-1.30, -1.98, 1.56) * x, A(-1.32, 0.0, 1.02) * (1 - x) + A(-1.60, -0.45, 1.42) * x, 62 - 12 * x); ab = vem(s.t, o + 0.2, na + 0.3); a = math.sin(9 * s.t)
    s.pessoa("avo", (*p, 0), K(s.t, (0, g), (o - 0.5, -30), (o - 0.1, -60), (o + 0.4, -78), (na, -78), (na + 0.5, 8)), ke(s.t, (0, ("pensa", dict(gy=0.5))), (1.3, ("duvida", dict(yaw=16)), 0.3), (o, ("duvida", dict(pitch=-10, gy=-0.6, palp=0.25)), 0.3), (na + 0.3, ("duvida", dict(palp=0.30, pitch=2)), 0.3), (te + 0.3, ("sem_graca", dict(gy=0.5)), 0.3)), kb(s.t, (0, "queixo"), (o, mv("pede", (0.1, -0.2 + 0.1 * a, 0)), 0.3), (na + 0.3, "ombros", 0.35)), kb(s.t, (0, "solto"), (o, mv("pede", (0.1, -0.2 - 0.1 * a, 0)), 0.3), (na + 0.3, "ombros", 0.35)), pernas=passos(L, KA, 0.40, 0.16) if an else None, inclina=0.08 + 0.36 * ab, oc_testa=1.0, k=KA)
    if s.t > te:
        s.brilho((-1.52, -0.84, 1.80), 0.55 * mola((s.t - te) / 0.2, 0.2), "#FFFFFF", 0.95 * (1 - vai(s.t, te + 0.9, te + 1.4)), img="faisca", rot=30 * (s.t - te))


def geladeira_aberta(B, tem=0.0, q=1.0):
    """geladeira da avó aberta (metros), frente -y, no plano da porta; tem = quanto o celular já entrou"""
    c, c2 = "#FFDF8E", "#FFE9B0"; pl = lambda x0, x1, y0, y1, z0, z1, cor, w=0.010: B.poe(Corpo([(z0, (x1 - x0) / 2, (y1 - y0) / 2, (x0 + x1) / 2, (y0 + y1) / 2), ((z0 + z1) / 2, (x1 - x0) / 2, (y1 - y0) / 2, (x0 + x1) / 2, (y0 + y1) / 2), (z1, (x1 - x0) / 2, (y1 - y0) / 2, (x0 + x1) / 2, (y0 + y1) / 2)], 6, 44, 9, 3, tampa=0.004).P, cor, w)
    pl(-0.385, 0.385, -0.02, 0.0, 0.14, 1.12, "#F2FBFF", 0); [pl(s * 0.40 - 0.022, s * 0.40 + 0.022, -0.24, 0.02, 0.10, 1.16, c) for s in (-1, 1)]; pl(-0.42, 0.42, -0.24, 0.02, 0.08, 0.13, c); pl(-0.42, 0.42, -0.24, 0.02, 1.115, 1.165, c); [pl(-0.375, 0.375, -0.20, 0.0, z, z + 0.018, "#BFE3F2", 0.005) for z in (0.44, 0.76)]
    B.poe(Corpo([(0.778, 0.055, 0.055, -0.27, -0.10), (0.94, 0.055, 0.055, -0.27, -0.10), (1.00, 0.020, 0.050, -0.27, -0.10)], 10, 30, 6, 2, tampa=0.01).P, "#FFFFFF", 0.008); B.poe(Corpo([(0.80, 0.0555, 0.0555, -0.27, -0.10), (0.87, 0.0555, 0.0555, -0.27, -0.10)], 4, 30, 6, 1, tampa=0.0).P, "#4F8DE6", 0); B.poe(bola((0.27, -0.10, 0.825), 0.055, 12, 18), "#F0503F", 0.008); B.poe(bola((0.16, -0.10, 0.82), 0.050, 12, 18), "#FFB23A", 0.008); B.poe(Corpo([(0.458, 0.075, 0.075, -0.20, -0.10), (0.56, 0.080, 0.080, -0.20, -0.10), (0.60, 0.060, 0.060, -0.20, -0.10)], 10, 30, 2, 3, tampa=0.01).P, "#E8604F", 0.008); [B.poe(bola((0.05 + 0.085 * i, -0.09, 0.505), 0.040, 10, 14) * A(1, 1, 1), "#FFF3E0", 0.007) for i in range(4)]; B.poe(Corpo([(0.135, 0.15, 0.08, 0.02, -0.10), (0.24, 0.16, 0.085, 0.02, -0.10)], 6, 40, 5, 3, tampa=0.01).P, "#7CC46A", 0.008)
    a = math.radians(118 * q); R = np.array([[math.cos(a), math.sin(a), 0], [-math.sin(a), math.cos(a), 0], [0, 0, 1.0]]); P = Corpo([(0.10, 0.41, 0.030, 0.41, 0), (0.62, 0.41, 0.030, 0.41, 0), (1.14, 0.41, 0.030, 0.41, 0)], 8, 60, 9, 4, tampa=0.006).P; B.poe(P * A(-1, 1, 1)[None, None] @ R.T * 1.0 + A(0.42, -0.25, 0), c2, 0.010)
    if tem:
        E.celular(B, (-0.05, -0.13, 0.778 + 0.115 + 0.05 * (1 - tem)), giro(8, -10, 3), 0.19)


@cena
def d24(s):
    s.trav(((0.35, -1.05, 1.42), (2.02, 0.42, 1.12), 58), ((0.50, -0.88, 1.42), (2.06, 0.42, 1.12), 55)); q = vai(s.t, 0.25, 0.80); so = vai(s.t, 1.05, 1.35); v = vai(s.t, 1.35, 1.9); s.obj("gel", lambda B: geladeira_aberta(B, 1.0 if s.t > 0.95 else 0.0), (2.482, 0.42, 0.0), giro(-90), 1.0, som=0.0, luz=(1.04, 1.02, 0.98)); s.brilho((2.40, 0.42, 0.80), 1.1, "#CFEFFF", 0.22); s.pessoa("avo", (1.62, 0.72, 0), 74, ke(s.t, (0, ("sorri", dict(yaw=8, pitch=-8))), (1.0, ("feliz", dict(yaw=4)), 0.25), (1.6, ("malandro", dict(yaw=-50)), 0.3)), kb(s.t, (0, "solto")), mistura_b(mistura_b(BR["segura"], ((0.35, -0.80, -0.10), (0.62, -1.42, 0.12), "segura", (-1, 0, 0), (-0.1, -1, 0.1)), q), BR["cintura"], v), extra=(lambda B, C, Kb: E.celular(B, O_A + (A(0.14, -1.02, -0.42) * (1 - q) + A(0.62, -1.42, 0.12) * q) + A(-0.10, -0.24, 0.10), giro(-20, -10, 0), 0.72)) if s.t < 0.95 else None, oc_testa=1.0, k=KA)
    if s.t > 0.95:
        M = giro(-90) @ giro(8, -10, 3); s.placa("tela_figurinha", A(2.352, 0.47, 0.893) + M @ A(0, -0.013, 0), 0.098, 0.205, M=M); s.brilho((2.30, 0.47, 0.90), 0.45, "#BFE4FF", 0.35)


@cena
def d25(s):
    a = math.sin(9 * s.t); s.trav(((-0.15, -2.55, 1.36), (-0.55, -0.5, 1.30), 42), ((-0.30, -2.35, 1.40), (-0.55, -0.5, 1.34), 39)); te = 0.42; s.pessoa("avo", (-0.55, -0.62, 0), -6, ke(s.t, (0, ("sorri", {})), (te, ("alegre", dict(rol=7, yaw=6)), 0.2), (1.35, ("duvida", dict(rol=9, yaw=6, gx=0.6)), 0.25)), kb(s.t, (0, "solto"), (0.6, "cintura", 0.3)), kb(s.t, (0, "mostra"), (te - 0.3, "telefone", 0.35)), extra=lambda B, C, Kb: E.banana(B, O_A + (lambda q: A(0.30, -1.22, 0.10) * (1 - q) + A(*BR["telefone"][1]) * q)(vai(s.t, te - 0.3, te + 0.05)) + A(0.02, -0.12, 0.16), 0.62, giro(12, 0, -12 + 4 * a)), oc_testa=1.0, k=KA)


@cena
def d26(s):
    im = s.f("imagina", "imagina") - 0.1; s.trav(((15.05, 2.98, 1.30), (13.0, 2.28, 1.12), 50), ((14.75, 3.02, 1.28), (13.0, 2.28, 1.16), 46)); s.chuva(1.0); s.ele(AV + A(0, 2.25, 0), 152, ke(s.t, (0, ("triste", dict(pitch=6))), (1.0, ("medo", dict()), 0.4), (im, ("arrasado", dict(agua=0.7)), 0.4), (3.2, ("firme", dict(sa_e=6, sa_d=6)), 0.3)), "coracao", kb(s.t, (0, "solto"), (0.7, bate(0, 9), 0.5), (im - 0.1, mv("solto", (0, -0.2, 0.2)), 0.4), (3.2, bate(s.t, 3.55, 3.75), 0.25)), alfas=FRA, L=(0.5, 0.35, 0.6))


@cena
def d27(s):
    q = vai(s.t, 0.05, 0.42, 2); f = vai(s.t, 0.05, 0.5); porta(s, "porta_avo", q); s.trav(((14.72, 3.02, 1.28), (13.0, 2.28, 1.16), 46), ((14.52, 3.00, 1.28), (13.0, 2.28, 1.18), 44)); s.chuva(1.0); s.ele(AV + A(0, 2.25, 0), 160, ke(s.t, (0, ("firme", {})), (0.25, ("medo", dict(olho=1.1)), 0.15), (0.6, ("triste", dict(sa_e=10, sa_d=10, boca_c=0.5)), 0.25)), "solto", kb(s.t, (0, "guarda"), (0.55, mv("acena", (0.08 * math.sin(11 * s.t), -0.1, -0.15)), 0.3)), alfas=FRA, L=(0.25, 0.65, 0.55), luz=tuple(np.array(LUZ["rua_noite"][1]) * (1 - f) + A(1.05, 0.92, 0.78) * f)); s.brilho((13.0, 3.2, 1.2), 2.6, "#FFC46A", 0.30 * f)


@cena
def d28(s):
    porta(s, "porta_avo", 1.0); dv = s.f("devagar", "bem") - 0.15; q = vai(s.t, 0.5, dv + 1.1); s.trav(((11.05, 1.45, 1.42), (12.92, 3.12, 1.16), 50), ((11.45, 1.95, 1.38), (12.96, 3.36, 1.24), 45)); s.chuva(1.0); s.pessoa("avo", AV + A(0.02, 3.55, 0.017), -14, ke(s.t, (0, ("duvida", dict(palp=0.40, palp_ang=0, pitch=-2))), (dv, ("duvida", dict(palp=0.30, pitch=-4, olho=1.05)), 0.4), (dv + 1.25, ("pasmo", dict(olho=1.15)), 0.25)), "solto", kb(s.t, (0, "solto"), (0.35, mv("rosto", (0.35, 0, 0.75 - 0.35 * q)), 0.4), (dv + 1.2, "coracao", 0.35)), oc_testa=1.0 - q, inclina=0.05 + 0.16 * vai(s.t, dv - 0.2, dv + 0.9), k=KA, luz=QUENTE); s.ele(AV + A(-0.10, 2.22, 0), 174, ("medo", {}), "solto", "solto", alfas=FRA); s.brilho((13.0, 3.6, 1.2), 2.6, "#FFC46A", 0.18)


@cena
def d29(s):
    ne, vo, en = s.f("neto", "neto") - 0.15, s.f("neto", "você") - 0.1, s.f("neto", "entra") - 0.1; porta(s, "porta_avo", 1.0); s.trav(((10.85, 1.75, 1.38), (12.95, 2.72, 1.10), 50), ((11.05, 1.95, 1.36), (12.95, 2.78, 1.12), 47)); s.chuva(1.0); pu = vai(s.t, en + 0.25, en + 1.7); a = math.sin(13 * s.t); rx = AV + A(0.02, 3.42 - 0.42 * vai(s.t, vo - 0.4, vo + 0.1) + 0.62 * pu, 0.017)
    s.pessoa("avo", rx, -34, ke(s.t, (0, ("alegre", dict(olho=1.2, abre=0.1))), (ne, ("feliz", dict(abre=0.12)), 0.15), (vo, ("pasmo", dict(sa_e=8, sa_d=8)), 0.2), (en, ("alegre", {}), 0.25)), kb(s.t, (0, "aberto"), (ne, "cima", 0.2), (vo, MAOS(0.05 * a), 0.25), (en, "pede", 0.3)), kb(s.t, (0, "aberto"), (ne, "cima", 0.2), (vo, MAOS(-0.05 * a), 0.25), (en, mv("acena", (0.10 * a, 0, 0)), 0.3)), k=KA, luz=QUENTE, sobe=0.10 * abs(math.sin(9 * s.t)) * (s.t < vo), inclina=0.10)
    s.ele(AV + A(-0.04, 2.30 + 0.66 * pu, 0), -150, ke(s.t, (0, ("susto", dict(olho=1.2))), (ne + 0.35, ("pasmo", dict(olho=1.2, agua=0.6)), 0.3), (vo + 0.3, ("chorafeliz", dict(gota=-1, gota2=-1)), 0.4), rol=5 * a * vem(s.t, vo, en)), "solto", kb(s.t, (0, "solto"), (en, "pede", 0.3)), alfas=FRA, L=(-0.2, 0.7, 0.55), luz=(0.98, 0.90, 0.88), pernas=passos(0.66 * pu) if 0.02 < pu < 0.98 else None); s.brilho((13.0, 3.3, 1.25), 3.2, "#FFD27A", 0.26); s.faiscas((13.0, 2.7, 1.2), 0.9, 14, s.t - ne, dura=2.6, tam=0.11)


# ---------------------------------------------------------------- casa da avó
BANCO, PB = sentado(0.475, KV, 0.42, 1.02); BA, PA = sentado(0.475, KA, 0.42, 1.02); EU, VO = A(-0.50, -0.55, BANCO), A(1.20, -0.55, BA)


def mesa_bolo(s, fatia=True):
    s.obj("bolo", lambda B: E.bolo(B, (0, 0, 0), 1.0, fatia=False), (0.42, -0.42, 0.750), np.eye(3), 0.25, som=0.0)


def sentada(s, e, be="mesa", bd="mesa", **kw):
    return s.pessoa("avo", VO, kw.pop("gira", -84), e, be, bd, pernas=PA, chao=0.0, k=KA, **kw)


def eu(s, e, be="mesa", bd="mesa", alfas=FRA, gira=84, **kw):
    return s.ele(EU, gira, e, be, bd, pernas=PB, chao=0.0, alfas=alfas, **kw)


@cena
def e1(s):
    s.trav(((0.75, -2.62, 1.55), (0.30, -0.55, 1.14), 66), ((0.40, -2.35, 1.42), (-0.22, -0.55, 1.22), 52)); mesa_bolo(s); eu(s, ke(s.t, (0, ("triste", dict(yaw=-14, pitch=-10, gy=-0.4))), (0.45, ("medo", dict(yaw=-18, olho=1.1)), 0.3)), "coracao", "mesa"); sentada(s, ("sorri", dict(yaw=22)))


@cena
def e2(s):
    s.trav(((0.02, -2.35, 1.46), (1.05, -0.55, 1.30), 48), ((0.10, -2.22, 1.46), (1.07, -0.55, 1.32), 46)); mesa_bolo(s); sentada(s, ke(s.t, (0, ("duvida", dict(yaw=24, olho=1.1))), (1.2, ("sorri", dict(yaw=24, rol=5)), 0.3)), "mesa", kb(s.t, (0, "mesa"), (0.2, "ombros", 0.3))); eu(s, ("triste", dict(yaw=-10)))


@cena
def e3(s):
    s.trav(((0.42, -2.20, 1.40), (-0.40, -0.55, 1.26), 45), ((0.30, -2.02, 1.40), (-0.40, -0.55, 1.29), 42)); mesa_bolo(s); eu(s, ke(s.t, (0, ("triste", dict(yaw=-22, pitch=-10, gy=-0.5, agua=0.6))), (0.9, ("chora", dict(yaw=-20, pitch=-6, gota=-1, gota2=-1)), 0.4), gota=(s.t - 1.0) / 1.3 if s.t > 1.0 else -1), "coracao", "mesa")


@cena
def e4(s):
    c, n, di, fo = s.f("cabeca", "cabeça") - 0.15, s.f("cabeca", "nome") - 0.15, s.f("cabeca", "dia") - 0.1, s.f("cabeca", "até") - 0.05; x = vai(s.t, fo - 0.1, fo + 0.6); s.cam(A(0.02 + 0.05 * s.t, -2.45, 1.46) * (1 - x) + A(-0.30, -1.80, 1.52) * x, A(1.02, -0.55, 1.30) * (1 - x) + A(1.72, 0.15, 1.22) * x, 50 + 6 * x); mesa_bolo(s); a = math.sin(7 * s.t)
    sentada(s, ke(s.t, (0, ("carinho", dict(yaw=22, rol=5))), (c, ("sem_graca", dict(yaw=24)), 0.3), (n, ("duvida", dict(yaw=28, gy=0.4)), 0.25), (di, ("duvida", dict(yaw=20, gy=0.5, gx=-0.4)), 0.25), (fo, ("sem_graca", dict(yaw=30, abre=0.05)), 0.25), (fo + 1.5, ("feliz", dict(yaw=24)), 0.3)), kb(s.t, (0, mv("pede", (0, -0.1, 0.05))), (c, "bochecha", 0.3), (n, mv("mostra", (0, 0, 0.2)), 0.3), (di, mv("mostra", (0, 0, 0.35)), 0.2), (fo, "coca", 0.3)), kb(s.t, (0, "mesa"), (c, mv("coca", (0, -0.3, 0.05 * a)), 0.3), (n, mv("aponta", (-0.3, 0.2, 0.25 + 0.04 * a)), 0.3), (di, mv("aponta", (-0.3, 0.2, 0.45 + 0.04 * a)), 0.2), (fo, mv("apontalado", (0.1, 0.5, 0.2)), 0.3))); eu(s, ("triste", dict(yaw=-8, olho=1.08))); fumaca(s, 0.35 + 0.65 * x)


def fogo(B, t):
    """chamas na frigideira esquecida (metros)"""
    for i, (x, y, h) in enumerate(((0, 0, 0.34), (-0.075, -0.02, 0.24), (0.075, 0.0, 0.26), (0.0, -0.065, 0.22), (-0.03, 0.06, 0.28))):
        z = h * (1 + 0.20 * math.sin(17 * t + 2.1 * i)); d = 0.020 * math.sin(13 * t + 1.7 * i); [B.poe(Corpo([(0.0, 0.030 * r, 0.030 * r, x, y), (0.22 * z * r, 0.058 * r, 0.058 * r, x + 0.2 * d, y - o), (0.55 * z * r, 0.042 * r, 0.042 * r, x + 0.6 * d, y - o), (z * r, 0.004, 0.004, x + 1.6 * d, y - o)], 20, 22, 2, 4, tampa=0.004).P, c, w_) for r, c, w_, o in ((1.0, "#FF6A24", 0.012, 0.0), (0.66, "#FFC83A", 0.0, 0.030))]


def fumaca(s, f=1.0, preta=0.0):
    """fumacinha saindo da panela no fogão da avó"""
    p = A(2.74, 1.24, 1.06)
    for i in range(int(7 + 9 * preta)):
        u = (s.T * (0.42 + 0.2 * preta) + i / (7 + 9 * preta)) % 1.0; q = (0.16 + 0.42 * u) * (1 + 0.9 * preta); s.placa("bola", p + A(-0.05 + 0.10 * math.sin(3 * u + i), 0.05 * math.cos(2 * u + 2 * i), 0.10 + 0.95 * u), q, rot=40 * i, cor=tuple(np.array(lin("#F3EFF6")) * (1 - preta) + np.array(lin("#4A4358")) * preta), a=(0.24 + 0.36 * preta) * f * math.sin(math.pi * min(1, u * 1.05)))


@cena
def e5(s):
    aq = s.f("guardoaqui", "aqui") - 0.25; s.trav(((0.10, -2.25, 1.45), (1.05, -0.55, 1.28), 47), ((0.25, -2.00, 1.42), (1.05, -0.55, 1.27), 44)); mesa_bolo(s); sentada(s, ke(s.t, (0, ("carinho", dict(yaw=26))), (s.f("guardoaqui", "não") - 0.1, ("firme", dict(yaw=22, sa_e=2, sa_d=2, boca_c=0.4)), 0.3), (aq, ("carinho", dict(yaw=26, palp=1.0, pitch=-6)), 0.35)), kb(s.t, (0, "mesa"), (aq, "coracao", 0.35)), kb(s.t, (0, "mesa"), (s.f("guardoaqui", "não") - 0.1, mv("bochecha", (0.2, 0.2, 0.3)), 0.3), (aq + 0.02, "coracao", 0.35))); w = s.t - aq - 0.2; p = A(1.02, -0.84, 0.98)
    if w > 0:
        b = 1 + 0.10 * abs(math.sin(4.2 * w)); s.brilho(p, 1.3 * b * vai(w, 0, 0.4), "#FFCF6A", 0.55); s.placa("coracao", p + A(-0.40, -0.10, 0.24 + 0.06 * w), 0.20 * b * mola(w / 0.2, 0.25), rot=6 * math.sin(4 * w)); s.faiscas(p, 0.5, 14, w, dura=2.4, tam=0.10)


@cena
def e6(s):
    m = s.f("maovolta", "a", 0) - 0.05; a = 0.30 + 0.70 * vai(s.t, m + 0.15, m + 0.75); s.trav(((0.48, -2.35, 1.42), (-0.32, -0.60, 1.25), 48), ((0.42, -2.10, 1.42), (-0.28, -0.62, 1.29), 45)); mesa_bolo(s); eu(s, ke(s.t, (0, ("carinho", dict(yaw=-10))), (0.6, ("duvida", dict(yaw=-10, pitch=-8, gx=0.2, gy=-0.4)), 0.3), (m + 0.3, ("pasmo", dict(yaw=-14, olho=1.2, abre=0.06)), 0.15)), "mesa", kb(s.t, (0, "mesa"), (0.45, mv("olhamao", (-0.10, -0.12, 0.50)), 0.4)), alfas=dict(tudo=0.66, cabeca=0.86, mao_d=a)); p = A(-0.20, -0.72, 1.40); w = s.t - m; s.brilho(p, 0.5 + 1.6 * vem(w, 0, 0.9), "#FFE27A", 0.85 * vem(w, 0, 1.6)); (s.brilho(p, 0.3 + 2.2 * w, "#FFF3C4", max(0, 0.9 - 1.2 * w), img="anel") if w > 0.1 else None); s.faiscas(p, 0.6, 24, w, dura=1.9, tam=0.14); s.clarao(0.30 * vem(w, 0.05, 0.5), (255, 240, 190))


@cena
def e7(s):
    j = abs(math.sin(8.2 * s.t)); s.trav(((0.35, -2.64, 1.50), (0.10, -0.55, 1.16), 75), ((0.15, -2.64, 1.50), (0.08, -0.55, 1.18), 73)); mesa_bolo(s); s.ele((-1.22, -0.30, 0), 20 + 24 * math.sin(4.1 * s.t), ("rimuito", dict(abre=0.12)), mv("vitoria", (0.1 * math.sin(16 * s.t), 0, 0)), mv("cima", (0.1 * math.sin(16 * s.t + 1), 0, 0)), sobe=0.75 * j, alfas=MAOV); sentada(s, ("feliz", dict(yaw=22, abre=0.08)), mv("reza", (0.14 * j, 0, 0.1)), mv("reza", (0.14 * j, 0, 0.1))); s.faiscas((-1.10, -0.55, 1.45), 0.7, 14, None, dura=60, tam=0.12)


@cena
def e8(s):
    s.trav(((-0.42, -2.64, 1.34), (-0.55, -0.85, 1.22), 48), ((-0.48, -2.45, 1.34), (-0.55, -0.85, 1.30), 41)); s.ele((-0.55, -0.98, 0), 2, ke(s.t, (0, ("feliz", {})), (0.3, ("pensa", dict(gy=0.4)), 0.25), (1.1, ("pasmo", dict(olho=1.22, gy=0.25)), 0.2), (1.7, ("alegre", dict(olho=1.18, gy=0.2)), 0.25)), kb(s.t, (0, "guarda"), (0.4, "queixo", 0.25), (1.15, "coracao", 0.25)), kb(s.t, (0, "guarda"), (1.15, "coracao", 0.3)), alfas=MAOV); s.brilho((-0.55, -1.0, 1.42), 2.4 * vai(s.t, 0.9, 1.5), "#FFE9A8", 0.40); s.clarao(vai(s.t, s.d - 0.22, s.d), (255, 246, 222))


def flash(s):
    lembranca(s); s.clarao(1 - s.t / 0.20 if s.t < 0.20 else vai(s.t, s.d - 0.16, s.d), (255, 246, 222))


@cena
def e9(s):
    s.trav(((0.35, -3.35, 1.12), (1.75, -1.35, 0.98), 42), ((0.55, -3.10, 1.12), (1.75, -1.35, 1.02), 37)); vi = vai(s.t, 0.10, 0.65); s.pessoa("amigo", (1.75, -1.35, 0), 40 - 62 * vi, ke(s.t, (0, ("duvida", {})), (0.7, ("triste", dict(boca_c=-0.2, olho=1.08)), 0.3), yaw=-34 * vi), kb(s.t, (0, "solto"), (0.6, "coracao", 0.35)), "solto", k=KC); s.brilho((1.62, -1.62, 0.76), 0.8, "#FFE27A", 0.55 * vai(s.t, 0.7, 1.2)); flash(s)


@cena
def e10(s):
    a = math.sin(17 * s.t); s.trav(((0.75, -1.95, 0.72), (1.92, 0.50, 0.52), 40), ((0.85, -1.75, 0.70), (1.88, 0.50, 0.54), 36)); s.bicho("cao", (2.02, 0.55, 0), 66 + 3 * a, ("alegre", dict(yaw=-52, olho=1.1)), rabo=0.95 * a, orelha=0.15 * a, lingua=0.8); s.brilho((1.45, 0.45, 0.62), 0.8, "#FFE27A", 0.40); flash(s)


@cena
def e11(s):
    s.trav(((0.55, -1.55, 1.42), (-0.62, 0.15, 1.18), 42), ((0.42, -1.35, 1.40), (-0.62, 0.15, 1.22), 38)); s.mae((-0.62, 0.22, 0.0), 24, ke(s.t, (0, ("chora", dict(pitch=-10, gota=-1, gota2=-1))), gota=(s.t + 0.2) / 1.6), "coracao", mv("pede", (-0.1, 0.1, -0.3))); s.brilho((-0.50, -0.12, 0.98), 0.8, "#FFE27A", 0.50 * vai(s.t, 0.4, 1.0)); flash(s)


@cena
def e12(s):
    co = s.f("coracao", "mas") - 0.1; s.clarao(1 - s.t / 0.25 if s.t < 0.25 else 0, (255, 246, 222)); s.trav(((0.10, -2.64, 1.36), (-0.35, -1.00, 1.18), 62), ((-0.15, -2.55, 1.32), (-0.48, -1.00, 1.24), 52)); mesa_bolo(s); s.ele((-0.55, -1.00, 0), 6, ke(s.t, (0, ("triste", dict(gy=0.2))), (co, ("firme", dict(boca_c=0.6, olho=1.12)), 0.2)), kb(s.t, (0, "solto"), (co, "coracao", 0.25)), kb(s.t, (0, "solto"), (0.3, mv("bochecha", (0.2, 0.1, 0.35)), 0.3), (co, "vitoria", 0.2)), sobe=0.12 * vem(s.t, co, co + 0.3), alfas=MAOV); sentada(s, ke(s.t, (0, ("carinho", dict(yaw=20))), (co, ("feliz", dict(yaw=20)), 0.2))); s.linhas(0.30 * vem(s.t, co - 0.05, co + 0.8), 0.5, 0.45, cor=(255, 236, 170)); s.brilho((-0.50, -1.45, 0.92), 0.9, "#FFCF6A", 0.45 * vai(s.t, co, co + 0.3))


@cena
def e13(s):
    fa = s.f("vaila", "faz") - 0.1; s.trav(((0.62, -2.60, 1.55), (-0.62, 0.7, 1.06), 64), ((0.50, -2.60, 1.55), (-0.80, 0.9, 1.06), 62)); mesa_bolo(s); a = math.sin(12 * s.t); s.pessoa("avo", (0.55, 0.66, 0), K(s.t, (0, -40), (0.3, -72)), ke(s.t, (0, ("firme", dict(boca_c=0.7))), (fa, ("alegre", dict(abre=0.06)), 0.2), yaw=16), kb(s.t, (0, mv("aponta", (0.1, 0, 0.22 + 0.10 * a))), (fa, "cintura", 0.25)), kb(s.t, (0, "cintura"), (fa, mv("vitoria", (0, 0, 0.10 * a)), 0.25)), k=KA, sobe=0.06 * abs(a) * (s.t > fa)); p, g, L, v = caminho(s.t, (0, (-0.55, -1.15)), (0.75, (-0.55, -1.15)), (1.25, (-1.35, -0.45)), (3.4, (-2.05, 2.25))); c = corrida(L); an = v > 0.3; s.ele((*p, 0), 40 if not an else g, ke(s.t, (0, ("firme", dict(boca_c=0.6))), (0.8, ("alegre", dict(abre=0.05)), 0.2)), c["be"] if an else kb(s.t, (0, "solto"), (0.15, mv("bochecha", (0.25, 0.1, 0.75)), 0.2)), c["bd"] if an else "solto", pernas=c["pernas"] if an else None, sobe=c["sobe"] if an else 0, inclina=0.18 if an else 0, alfas=MAOV)


@cena
def e14(s):
    e_, f = s.f("fogao", "espera") - 0.05, s.f("fogao", "está") - 0.2
    if s.t < f:
        s.trav(((0.25, -2.45, 1.50), (0.50, 0.66, 1.22), 48), ((0.35, -2.20, 1.50), (0.55, 0.66, 1.26), 45), k=1.0); s.pessoa("avo", (0.55, 0.66, 0), K(s.t, (0, -40), (0.5, 6)), ke(s.t, (0, ("susto", dict(olho=1.12))), (1.1, ("duvida", dict(gx=0.6, gy=0.4)), 0.25)), kb(s.t, (0, "aberto"), (1.0, "queixo", 0.3)), kb(s.t, (0, "aberto"), (1.0, "cintura", 0.3)), k=KA); mesa_bolo(s); fumaca(s, 1.0, 0.6)
    else:
        w = s.t - f; tr = 0.012 * math.sin(50 * s.t) * (w < 0.6); s.cam((0.95 + tr, -0.62, 1.52), (2.45, 1.05, 1.16), 62); fumaca(s, 1.0, 1.0); q = 0.5 + 0.5 * math.sin(19 * s.t); s.obj("fogo", lambda B: fogo(B, s.t), (2.90, 1.24, 1.00), np.eye(3), 1.0, luz=(1.25, 1.2, 1.1)); s.brilho((2.60, 1.24, 1.15), 1.7, "#FF7A2B", 0.40 + 0.12 * q); a = math.sin(16 * s.t); p, g, L, v = caminho(s.t, (f + 0.25, (0.85, 1.15)), (f + 0.95, (1.72, 1.62)), (f + 1.0, (1.73, 1.62))); s.pessoa("avo", (*p, 0), K(s.t, (f, 60), (f + 0.3, 96)), ke(s.t, (0, ("susto", dict(abre=0.10))), (f + 1.0, ("sem_graca", dict(yaw=-66, abre=0.03)), 0.25)), mv("aberto", (0, -0.3, 0.3 + 0.15 * a)) if s.t < f + 1.0 else mv("bochecha", (0.2, 0, 0)), mv("aberto", (0, -0.5, 0.25 - 0.2 * a)), pernas=passos(L, KA, 0.42, 0.18) if v > 0.2 else None, k=KA)
