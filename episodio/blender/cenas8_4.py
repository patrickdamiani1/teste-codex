"""EP08, capítulo 4: a noite, a chuva, a mão que some e a estrela com o contrato."""
from diretor import *
from cenas8_1 import COLO
from cenas8_3 import lembranca

GEL = A(-2.12, 1.383, 0.0); COLADOS = [("desenho4", -2.33, 1.585, 6), ("desenho1", -1.99, 1.570, -5), ("desenho2", -2.34, 1.090, -7), ("desenho3", -2.02, 1.020, 5), ("desenho5", -2.30, 0.690, 4)]; IMA = ("#F0503F", "#FFC83A", "#4F8DE6", "#5DBB63", "#E86BB0")
JAN = A(-1.50, 3.30, 0.0); MEIO = A(4.55, -0.35, 0.0)


PERTO = ((0.12, -0.80, -0.16), (-0.66, -1.24, 0.10), "aberta", (-0.2, 0.9, 0), (-0.95, -0.35, 0.25)); OMBRO = ((0.42, -0.66, -0.02), (0.20, -1.34, 0.30), "aberta", (-0.6, 0.6, -0.4), (-0.35, -0.9, 0.05))


def abraco(s, o, g=90, e="carinho", em="carinho", perto=0.0, bal=1.0, alfas=None, be=None, bd=None, mbe=None, mbd=None, lado=1, **kw):
    """ele (virado para g) e a mãe (de frente para ele) abraçados; o = meio dos dois no chão"""
    r = math.radians(g); d, l = A(math.sin(r), -math.cos(r), 0), A(math.cos(r), math.sin(r), 0); q = 0.5 * bal * math.sin(1.5 * s.T); o = np.asarray(o, float); a, b = (PERTO, "abraco") if lado > 0 else ("abraco", PERTO); be, bd = be or a, bd or b; a, b = ("abraco", OMBRO) if lado > 0 else (OMBRO, "abraco"); mbe, mbd = mbe or a, mbd or b; e, em = ex(e), ex(em); e["yaw"] -= 40 * lado; em["yaw"] += 42 * lado; e["rol"] += 8 * lado; em["rol"] -= 9 * lado; s.ele(o - d * (0.245 - perto) - l * 0.135 * lado, g, e, be, bd, incl=(0, 2 * q), alfas=alfas, **kw); s.mae(o + d * (0.245 - perto) + l * 0.135 * lado, g + 180, em, mbe, mbd, incl=(-3, -2 * q), bal=0.0)


def desenhos_geladeira(s, some=None, vem_=None, balanca=0.0):
    """os desenhos na porta da geladeira; some = hora em que cada um some; vem_ = hora em que cada um volta"""
    for i, (n, x, z, r) in enumerate(COLADOS):
        a = esc = 1.0; dr = 0.0
        if some is not None:
            u = (s.t - some[i]) / 0.42; a = 1 - vai(u, 0.25, 1); esc = 1 + 0.16 * vem(u, -0.4, 0.4) - 0.5 * vai(u, 0.2, 1); dr = 26 * vai(u, 0, 1) * (1 if i % 2 else -1)
        if vem_ is not None:
            u = (s.t - vem_[i]) / 0.30; a = vai(u, 0, 0.4); esc = mola(u, 0.3) if u > 0 else 0.0
        if a > 0.01 and esc > 0.02:
            s.placa(n, (x, GEL[1] - 0.004 * (i + 1), z), 0.255 * esc, 0.316 * esc, rot=r + dr, a=a, M=np.eye(3)); (s.obj(f"ima{i}", lambda B, i=i: B.poe(bola((0, 0, 0), 0.10, 10, 14), IMA[i]), (x, GEL[1] - 0.03, z + 0.13 * esc), np.eye(3), KV * esc) if a > 0.5 else None)
        h = some[i] + 0.10 if some is not None else vem_[i] if vem_ is not None else None
        if h is not None and 0 < s.t - h < 1.0:
            s.faiscas((x, GEL[1] - 0.08, z), 0.24, 9, s.t - h, "#BFD8FF" if some is not None else "#FFE27A", 0.11, seed=i + 2, dura=0.8, sobe=0.12)


# ---------------------------------------------------------------- a janela da cozinha
@cena
def d1(s):
    o = s.f("escurece", "olha") - 0.1; c = s.f("escurece", "você") - 0.12; s.cam((-0.6 - 0.25 * s.t, -5.9 + 0.35 * s.t, 2.1), (-1.0, 2.6, 1.50), 60) if s.t < c else s.cam((-4.75 + 0.10 * (s.t - c), 0.70, 1.50), (-1.75, 2.95, 1.28), 50 - 1.5 * (s.t - c)); s.ele(JAN + A(-0.30, -0.62, 0), -138 - 12 * vai(s.t, o, o + 0.8), ke(s.t, (0, "triste"), (o + 0.3, ("triste", dict(yaw=-10, olho=1.12, agua=0.5)), 0.5)), kb(s.t, (0, "solto"), (o + 0.2, "pede", 0.5)), kb(s.t, (0, "solto"), (o + 0.35, "pede", 0.5))); s.mae((-1.28, 4.72, 0.013), 24, ("triste", dict(pitch=-16, gy=-0.5)), "coracao", "solto", luz=(1.05, 0.94, 0.80), som=0.3)


@cena
def d2(s):
    h = s.f("desenhos", "somem") - 0.10; u1, u2 = s.f("desenhos", "um", 0), s.f("desenhos", "um", 1); T = [h, h + 0.42, h + 0.84, u1 + 0.05, u2 + 0.10]; s.trav(((0.9, -1.0, 1.45), (-2.25, 0.76, 1.34), 60), ((-0.75, -0.62, 1.40), (-2.36, 0.92, 1.27), 66)); desenhos_geladeira(s, T); s.ele((-3.22, -0.34, 0.12), 58, ke(s.t, (0, ("triste", dict(olho=1.1))), (h + 0.2, ("medo", dict(yaw=16, olho=1.12)), 0.2), (u1, ("arrasado", dict(yaw=16, agua=0.7)), 0.4)), mv("abraco", (0.30, 0, 0.35)), mv("abraco", (0.30, 0, 0.35)), chao=-9, som=0.0, luz=(0.80, 0.80, 0.98))


@cena
def d3(s):
    n = s.f("cadeira", "nem") - 0.1; tr = s.f("cadeira", "triste") - 0.2; s.trav(((2.05, -1.95, 1.50), (-0.75, -0.10, 0.98), 54), ((1.05, -1.45, 1.42), (-0.62, 0.05, 1.18), 48)); s.mae((-0.62, 0.22, 0.0), K(s.t, (0, 14), (n, 14), (n + 0.6, 26)), ke(s.t, (0, ("triste", dict(pitch=-20, gy=-0.7, yaw=6))), (n, ("duvida", dict(pitch=-10, gy=-0.5)), 0.5), (tr, ("chora", dict(pitch=-12, gota=-1, gota2=-1)), 0.5), gota=(s.t - tr - 0.15) / 1.5 if s.t > tr + 0.15 else -1), kb(s.t, (0, "pede"), (n, "coracao", 0.6)), kb(s.t, (0, mv("pede", (-0.1, 0.1, -0.3))), (tr, mv("pede", (-0.1, 0.1, -0.3)), 0.4)))
    s.ele((-3.22, -0.34, 0.12), 64, ("triste", dict(olho=1.12, agua=0.7)), mv("abraco", (0.30, 0, 0.35)), mv("abraco", (0.30, 0, 0.35)), chao=-9, som=0.0, luz=(0.80, 0.80, 0.98))


@cena
def d4(s):
    s.trav(((-2.02, 4.62, 1.02), (-1.84, 2.8, 1.24), 50), ((-1.98, 4.40, 1.04), (-1.84, 2.8, 1.27), 44)); s.ele(JAN + A(-0.36, -0.52, 0), 176, ke(s.t, (0, ("triste", dict(agua=0.7))), (1.3, ("carinho", dict(palp=1.0, pitch=-6)), 0.6)), "coracao", mv("pede", (0.2, 0, 0.75)), luz=(1.0, 0.93, 0.92), L=(0.25, 0.75, 0.60)); s.clarao(vai(s.t, s.d - 0.30, s.d), (255, 246, 222))


@cena
def d5(s):
    s.trav(((-0.75, -2.45, 1.32), (-1.30, -0.05, 1.06), 50), ((-0.95, -2.30, 1.30), (-1.30, -0.05, 1.12), 47)); abraco(s, (-1.32, -0.02, 0), 90, ("carinho", dict(palp=1.0, pitch=-4)), ("carinho", dict(palp=1.0))); lembranca(s); s.clarao(1 - s.t / 0.35 if s.t < 0.35 else vai(s.t, s.d - 0.30, s.d), (255, 246, 222)); s.faiscas((-1.32, -0.3, 1.2), 0.9, 10, None, dura=60, tam=0.08)


# ---------------------------------------------------------------- a chuva
@cena
def d6(s):
    n = s.f("chuva", "e") - 0.1; f = vai(s.t, 0.15, 1.6); s.trav(((0.2, -5.6, 2.3), (2.6, 0.6, 1.25), 56), ((2.0, -4.6, 1.75), (3.6, 0.3, 1.02), 50)); p, g, L, v = caminho(s.t, (0, (1.05, -0.10)), (n, (2.9, -0.25)), (n + 0.05, (2.92, -0.25)), (n + 0.6, (2.92, -0.25)), (s.d + 1, (3.9, -1.15))); an = v > 0.15; b = bracos_andar(L); pa = vem(s.t, n - 0.5, n + 1.0)
    s.ele((*p, 0), K(s.t, (0, 78), (n - 0.1, 78), (n + 0.3, 10), (n + 1.0, 10), (n + 1.5, 46)), ke(s.t, (0, "triste"), (0.9, ("duvida", dict(pitch=24, gy=0.7)), 0.35), (n + 0.1, ("triste", dict(pitch=6)), 0.4), (n + 0.9, ("arrasado", {}), 0.4)), kb(s.t, (0, "solto"), (0.95, "olhamao", 0.35), (n + 0.4, "coracao", 0.4)) if s.t > 0.6 else b[0], b[1] if s.t < n - 0.2 else kb(s.t, (0, "solto"), (n - 0.2, "solto", 0.2), (n + 0.4, "coracao", 0.4)), pernas=passos(L) if an else None, sobe=0.05 * abs(math.sin(L / (1.04 * KV) * math.pi)) if an else 0); s.chuva(0.10 + 0.90 * f)


@cena
def d7(s):
    o = s.f("tombo", "não") - 0.1; s.trav(((3.0, -3.7, 1.15), (4.45, -0.35, 0.80), 50), ((3.95, -2.30, 0.92), (4.55, -0.35, 0.84), 43)); s.chuva(1.0); s.ele(MEIO + A(0, 0, COLO[0]), -8, ke(s.t, (0, ("arrasado", dict(agua=0.7))), (o, ("chora", dict(pitch=4)), 0.4), gota=(s.t % 1.7) / 1.5, gota2=((s.t + 0.85) % 1.7) / 1.5), "coracao", "solto", pernas=COLO[1], chao=0.0, som=0.7)


MAO1 = dict(mao_d=0.32)


@cena
def d8(s):
    h, v = s.f("atraves", "mão") - 0.25, s.f("atraves", "vê") - 0.1; a = 1 - 0.70 * vai(s.t, v - 0.15, v + 0.5); s.trav(((4.30, -2.35, 1.00), (4.72, -0.35, 0.92), 46), ((4.42, -2.05, 1.00), (4.80, -0.35, 0.96), 42)); s.chuva(1.0); s.ele(MEIO + A(0, 0, COLO[0]), -12, ke(s.t, (0, ("chora", dict())), (h, ("triste", dict(gx=0.35, gy=0.0, yaw=10)), 0.35), (v + 0.15, ("susto", dict(gx=0.35, yaw=10, abre=0.05)), 0.12), gota=(s.t + 0.5) / 1.5 if s.t < 1 else -1), "coracao", kb(s.t, (0, "solto"), (h, mv("olhamao", (0.62, -0.05, 0.62), (0.22, 0, 0.30)), 0.45)), pernas=COLO[1], chao=0.0, som=0.7, alfas=dict(mao_d=a, braco_d=1.0))
    if s.t > v:
        s.faiscas(MEIO + A(0.36, -0.40, 1.10), 0.22, 10, s.t - v, "#9FD4FF", 0.10, dura=1.4)


@cena
def d9(s):
    s.trav(((4.42, -1.85, 0.98), (4.56, -0.35, 0.97), 40), ((4.48, -1.55, 0.98), (4.56, -0.35, 0.98), 37)); s.chuva(1.0); q = 0.02 * math.sin(38 * s.t) * (s.t < 1.2); s.ele(MEIO + A(0, 0, COLO[0]), -4, ke(s.t, (0, ("susto", dict(pitch=2))), (0.9, ("medo", dict(pitch=2, olho=1.18)), 0.3), yaw=60 * q), "bochecha", mv("bochecha", (0.30, 0, 0.0)), pernas=COLO[1], chao=0.0, som=0.7, alfas=MAO1)


# ---------------------------------------------------------------- a estrela
ES = MEIO + A(1.10, 0.05, 1.18)


@cena
def d10(s):
    c = 0.62; w = s.t - c; s.trav(((3.7, -3.7, 1.30), (4.95, -0.3, 1.02), 52), ((4.15, -3.2, 1.22), (5.05, -0.3, 1.02), 48)); s.chuva(1.0); q = vai(s.t, 0.0, c, 2); p = ES + A(1.6, 2.6, 3.4) * (1 - q) + A(0, 0, 0.16 * math.exp(-max(0, w) * 5) * math.cos(max(0, w) * 14) if w > 0 else 0); s.estrela(p, K(s.t, (0, -10), (c + 0.3, -28)), ke(s.t, (0, ("feliz", dict(abre=0.10))), (c + 0.9, ("alegre", {}), 0.3)), kb(s.t, (0, "corre_f"), (c, "acena", 0.2), (c + 1.6, "segura", 0.3)), kb(s.t, (0, "corre_t"), (c + 0.1, mv("acena", (0.12 * math.sin(15 * s.t), 0, 0)), 0.2), (c + 1.7, "caneta", 0.3)), roda=-40 * (1 - q), brilha=0.35, prancheta=s.t > c + 1.75, caneta=s.t > c + 1.75)
    s.ele(MEIO + A(0, 0, COLO[0]), K(s.t, (0, -6), (0.5, 34)), ke(s.t, (0, "medo"), (0.25, ("susto", dict(yaw=22, pitch=12)), 0.15), (c + 0.9, ("pasmo", dict(yaw=22, pitch=12)), 0.4)), kb(s.t, (0, "bochecha"), (0.4, "guarda", 0.2), (c + 1.3, "solto", 0.4)), kb(s.t, (0, "bochecha"), (0.4, "guarda", 0.2), (c + 1.2, "pede", 0.4)), pernas=COLO[1], chao=0.0, som=0.7, alfas=MAO1)
    for i in range(7):
        j = q - 0.10 * (i + 1); (s.brilho(ES + A(1.6, 2.6, 3.4) * (1 - j), 0.50 - 0.05 * i, "#FFE27A", 0.7 - 0.09 * i, img="faisca", rot=i * 25) if 0 < j < 0.97 else None)
    s.clarao(0.35 * vem(s.t, c - 0.08, c + 0.25), (255, 240, 180)); s.brilho(ES, 1.0 + 3.0 * max(0, w), "#FFF0B0", max(0, 0.8 - 1.8 * w) if w > 0 else 0, img="anel")


@cena
def d11(s):
    s.trav(((4.65, -1.95, 1.02), (4.55, -0.35, 0.95), 42), ((4.68, -1.75, 1.02), (4.55, -0.35, 0.96), 40)); s.chuva(1.0); s.ele(MEIO + A(0, 0, COLO[0]), 14, ke(s.t, (0, ("pasmo", dict(yaw=20, pitch=12))), (0.1, ("duvida", dict(yaw=20, pitch=10, olho=1.12, rol=8)), 0.2)), "solto", mv("ombros", (-0.1, 0, 0.1)), pernas=COLO[1], chao=0.0, som=0.7, alfas=MAO1); s.brilho(ES + A(-0.25, -0.2, 0.0), 1.6, "#FFD96A", 0.22)


def est(s, e, be, bd, g=-30, dz=0.0, **kw):
    kw.setdefault("prancheta", True); kw.setdefault("caneta", True); return s.estrela(ES + A(0, 0, dz), g, e, be, bd, brilha=0.35, **kw)


@cena
def d12(s):
    t1, qd, vc = s.f("somedevez", "todo"), s.f("somedevez", "quando"), s.f("somedevez", "você") - 0.05; s.trav(((4.75, -2.55, 1.16), (5.55, -0.3, 1.16), 47), ((5.05, -2.20, 1.18), (5.62, -0.3, 1.17), 45)); s.chuva(1.0); est(s, ke(s.t, (0, ("feliz", dict(abre=0.10))), (t1, ("alegre", dict(gy=-0.3)), 0.2), (qd, ("malandro", dict(yaw=-14)), 0.25), (vc, ("rimuito", dict(abre=0.10)), 0.2)), "segura", kb(s.t, (0, "vitoria"), (t1, mv("caneta", (0.05 * math.sin(12 * s.t), 0, 0.05 * math.sin(12 * s.t))), 0.2), (qd, "apontacima", 0.2), (vc, mv("acena", (0.18 * math.sin(16 * s.t), 0, 0)), 0.2)), dz=0.06 * abs(math.sin(5 * s.t)), roda=5 * math.sin(3 * s.t), caneta=s.t < vc)
    s.ele(MEIO + A(-0.10, 0, COLO[0]), 40, ("medo", dict(yaw=20, pitch=14)), "solto", "coracao", pernas=COLO[1], chao=0.0, som=0.7, alfas=MAO1)
    if s.t > vc:
        s.faiscas(ES + A(0.4, -0.5, 0.35), 0.5, 14, s.t - vc, "#BFE4FF", 0.13, dura=1.0)


@cena
def d13(s):
    s.trav(((4.35, -2.3, 1.12), (4.60, -0.35, 1.22), 47), ((4.45, -2.05, 1.22), (4.62, -0.35, 1.32), 44)); s.chuva(1.0); q = vai(s.t, 0.10, 0.42, 1.5); s.ele(MEIO + A(0, 0, COLO[0] * (1 - q)), 20, ke(s.t, (0, ("duvida", dict(yaw=16, pitch=12))), (0.55, ("susto", dict(yaw=14, pitch=6, olho=1.2)), 0.12)), kb(s.t, (0, "solto"), (0.1, "aberto", 0.2)), kb(s.t, (0, "solto"), (0.1, "aberto", 0.2)), pernas=[dict(j=tuple(np.array(a["j"]) * (1 - q) + A(sg * 0.36, 0, 0.9) * q), p=tuple(np.array(a["p"]) * (1 - q) + A(sg * 0.36, 0, 0) * q), a=52 * (1 - q)) for sg, a in zip((-1, 1), COLO[1])] if q < 0.99 else None, sobe=0.25 * vem(s.t, 0.4, 0.75), chao=0.0, som=0.7, alfas=MAO1)


PE = MEIO + A(-0.05, 0, 0)


@cena
def d14(s):
    c, a = s.f("contrato", "contrato") - 0.1, s.f("contrato", "assinatura") - 0.1; k = mola((s.t - 0.12) / 0.5, 0.18) if s.t > 0.12 else 0.0; x = vai(s.t, a - 0.1, a + 0.7); s.cam(A(4.10, -3.1, 1.30) * (1 - x) + A(4.82, -1.95, 0.80) * x, A(5.05, -0.3, 1.05) * (1 - x) + A(5.02, -0.77, 0.56) * x, 50 - 4 * x); s.chuva(1.0); L = 0.40 + 0.72 * k; top = ES + A(-0.60, -0.42, 0.26); est(s, ke(s.t, (0, ("alegre", dict(abre=0.1))), (a, ("malandro", dict(gy=-0.8)), 0.2)), mv("mostra", (0.0, 0, 0.55)), kb(s.t, (0, "mostra"), (a, "apontalado", 0.2)), prancheta=False, caneta=False)
    s.placa("contrato", top + A(0, 0, -L / 2), 0.42, L, M=giro(-20 + 3 * math.sin(4 * s.t), 0, 0), rot=1.5 * math.sin(5 * s.t)) if k > 0.02 else None
    s.ele(PE, 36, ke(s.t, (0, ("pasmo", dict(yaw=14, pitch=4))), (c + 0.2, ("pasmo", dict(yaw=14, pitch=-12, gy=-0.6)), 0.3), (a, ("medo", dict(yaw=14, pitch=-18, gy=-0.8)), 0.2)), "bochecha", "bochecha", alfas=MAO1)


@cena
def d15(s):
    s.trav(((4.42, -2.45, 1.28), (4.62, -0.35, 1.20), 48), ((4.50, -2.15, 1.30), (4.66, -0.35, 1.27), 45)); s.chuva(1.0); q = math.sin(15 * s.t); s.ele(PE + A(0, 0, 0), 22, ke(s.t, (0, ("susto", dict(abre=0.1))), (0.35, ("medo", dict(olho=1.18, sa_e=16, sa_d=16)), 0.15), yaw=14 + 10 * q * vai(s.t, 0, 0.15)), mv("aberto", (-0.25 + 0.12 * q, -0.25, 0.25)), mv("aberto", (-0.25 - 0.12 * q, -0.25, 0.25)), sobe=0.12 * abs(math.sin(10 * s.t)), alfas=MAO1)


@cena
def d16(s):
    ih, so, cd, de = s.f("lembrarem", "ih") - 0.05, s.f("lembrarem", "só") - 0.05, s.f("pedacinho"), s.f("pedacinho", "devolve") - 0.05
    if s.t < cd - 0.12:
        s.trav(((4.60, -2.85, 1.20), (5.12, -0.3, 1.12), 53), ((4.68, -2.65, 1.20), (5.14, -0.3, 1.14), 52))
    else:
        s.cam((4.45, -2.65 + 0.12 * (s.t - cd), 1.18), (4.92, -0.3, 1.14), 53)
    s.chuva(1.0); est(s, ke(s.t, (0, ("duvida", dict(rol=-8))), (ih, ("sem_graca", dict(gx=0.5, gy=0.5)), 0.2), (so, ("duvida", dict(yaw=-14)), 0.25), (cd, ("alegre", dict(yaw=-16)), 0.25), (de, ("feliz", dict(yaw=-10, abre=0.08)), 0.2)), "segura", kb(s.t, (0, "coca"), (ih, "queixo", 0.25), (so, "apontacima", 0.25), (cd, "coracao", 0.3), (de, mv("aponta", (-0.9, 0, -0.1)), 0.25)), roda=6 * math.sin(2.4 * s.t), caneta=False); g = 0.32 + 0.55 * vem(s.t, de - 0.1, s.d + 0.4)
    s.ele(PE, 34, ke(s.t, (0, ("medo", dict(yaw=16))), (so, ("duvida", dict(yaw=16, olho=1.1)), 0.3), (de, ("pasmo", dict(yaw=10, gx=0.3, gy=-0.3)), 0.2)), "solto", kb(s.t, (0, "solto"), (cd, mv("olhamao", (0.35, 0, 0.05), (0.1, 0, 0)), 0.4)), alfas=dict(mao_d=g))
    if s.t > de:
        s.faiscas(PE + A(0.32, -0.42, 0.98), 0.28, 16, s.t - de, "#FFE27A", 0.13, dura=1.6); s.brilho(PE + A(0.32, -0.44, 0.98), 0.8, "#FFE27A", 0.5 * vem(s.t, de - 0.1, s.d + 0.3))


@cena
def d17(s):
    b = s.f("nunca", "boa") - 0.05; vo = max(0, s.t - b - 0.35) / 0.9; s.trav(((4.15, -3.2, 1.25), (5.0, -0.3, 1.08), 52), ((3.9, -3.7, 1.35), (4.9, -0.1, 1.25), 54)); s.chuva(1.0); p = ES + A(1.8 * vo * vo, 3.2 * vo * vo, 4.8 * vo * vo - 0.25 * vem(s.t, b, b + 0.7)); (s.estrela(p, K(s.t, (0, -28), (b + 0.3, -28), (b + 0.6, 40)), ke(s.t, (0, ("malandro", dict(yaw=-10))), (b, ("feliz", dict(abre=0.12)), 0.2)), kb(s.t, (0, "segura"), (b, "corre_t", 0.3)), kb(s.t, (0, "ombros"), (b, mv("acena", (0.15 * math.sin(16 * s.t), 0, 0)), 0.2)), brilha=0.35, roda=-16 * vo, prancheta=s.t < b) if vo < 1.6 else None)
    for i in range(8):
        j = vo - 0.07 * (i + 1); (s.brilho(ES + A(1.8 * j * j, 3.2 * j * j, 4.8 * j * j), 0.5 - 0.045 * i, "#FFE27A", 0.7 - 0.08 * i, img="faisca", rot=30 * i) if j > 0 else None)
    s.ele(PE, 34, ke(s.t, (0, ("medo", dict(yaw=16))), (b, ("susto", dict(yaw=16, pitch=8)), 0.2), (b + 0.7, ("firme", dict(yaw=4, pitch=16)), 0.4), (b + 1.3, ("medo", dict(yaw=-14)), 0.4)), kb(s.t, (0, "solto"), (b + 0.4, "pede", 0.3), (b + 1.1, "coracao", 0.4)), kb(s.t, (0, "coracao"), (b + 0.3, mv("cima", (0.1, -0.5, -0.2)), 0.3), (b + 1.1, "solto", 0.4)), alfas=MAO1)
