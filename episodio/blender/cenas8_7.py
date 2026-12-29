"""EP08, capítulo 6: a porta de casa, o abraço e a música - e tudo que volta."""
from diretor import *
from cenas8_3 import lembranca
from cenas8_4 import abraco, desenhos_geladeira, PERTO, OMBRO
from cenas8_5 import porta, MAOS
from cenas8_6 import S6, T0, relogio

EUP, MAP = A(0.88, 2.02, 0.0), A(0.92, 3.10, 0.02); JUN = A(0.95, 2.38, 0.0); CASA = (1.02, 0.96, 0.90); BOCH = lambda d: ((0.50, -0.62, -0.42), (0.12, -1.36, 0.02 + d), "aberta", (-1, 0, 0), (0, -0.55, 0.85))


def some(q):
    """o corpo inteiro sumindo na contagem: q = 0 (como chegou) até 1 (quase nada)"""
    f = lambda a, b: a + (b - a) * q; return dict(tudo=f(0.66, 0.24), cabeca=f(0.86, 0.42), mao_d=f(1, 0.34), pe_d=f(1, 0.30), perna_d=f(1, 0.26), braco_d=f(1, 0.28))


def parou(s):
    """hora do episódio em que a chuva e o vento param no ar"""
    return s.T - s.t + s.f("parou", "parou", 0) + 0.12


def chuva_parada(s, a=1.0, sobe=0.0, cor="#DCEBFF", n=70, seed=11):
    """gotas penduradas no ar, brilhando"""
    g = np.random.default_rng(seed); o, d = s.camera[0], s.dir * A(1, 1, 0); d = d / np.linalg.norm(d); l = A(d[1], -d[0], 0)
    for i in range(n):
        q = g.uniform(1.1, 4.6); p = o + d * q + l * g.uniform(-0.62, 0.62) * q; p[2] = o[2] + g.uniform(-0.42, 0.40) * q; f = g.uniform(0, 6.28); r = g.uniform(0.75, 1.25) * (0.020 + 0.006 * q); p[2] += sobe * (0.6 + 0.8 * g.random())
        if p[2] > 0.1:
            s.placa("gota", p, r, 1.5 * r, a=a, M=giro(math.degrees(math.atan2(-d[0], d[1])) if True else 0)); (s.brilho(p + A(0, 0, 0.1 * r), r * 5, cor, a * 0.8 * max(0, math.sin(1.7 * s.t + f)) ** 6, img="faisca") if i % 2 == 0 else None)


def colo(s, e, em, al, bal=1.0, luz=CASA, **kw):
    """o abraço com a mãe na frente: o rosto dela inteiro para uma câmera do lado de lá (esquerda)"""
    q = 0.5 * bal * math.sin(1.5 * s.T); e, em = ex(e), ex(em); e["yaw"] -= 30; em["yaw"] += 26; e["rol"] += 8; em["rol"] -= 7; s.ele(JUN + A(-0.20, 0.15, 0), 84, e, "abraco", "abraco", incl=(0, 2 * q), alfas=al, luz=luz); s.mae(JUN + A(0.25, -0.12, 0), -80, em, kw.get("mbe", "abraco"), kw.get("mbd", mv("abraco", (0.1, 0, -0.45), (0, 0, -0.25))), incl=(-3, -2 * q), bal=0.0, luz=luz)


def folhinhas(s, t, n=9, seed=4, luz=1.0):
    """folhas de árvore levadas pelo vento; com t parado, ficam no ar"""
    g = np.random.default_rng(seed)
    for i in range(n):
        f = g.random(4) * 6.28; v = g.uniform(1.0, 1.9); x = -3.2 + (g.uniform(0, 6.4) + v * t) % 6.4; p = A(0.9 + x, g.uniform(0.4, 2.9), 0.55 + g.uniform(0, 1.6) + 0.20 * math.sin(2.4 * t + f[0])); c = ("#6FB544", "#E8A93A", "#D9663A", "#8CC152")[i % 4]
        s.obj(f"folha{i}", lambda B, c=c: B.poe(Corpo([(-0.30, 0.02, 0.012, 0, 0), (-0.12, 0.13, 0.016, 0, 0.02), (0.08, 0.12, 0.016, 0, 0.02), (0.32, 0.01, 0.010, 0, 0)], 14, 20, 2, 3, tampa=0.004).P, c), p, giro(200 * t + 57 * f[1], 120 * t + 57 * f[2], 57 * f[3]), 0.20, som=0.0)


def notas(s, t0, o, n=9, passo_=0.42):
    """notas douradas que sobem devagar enquanto ela canta"""
    for i in range(n):
        u = (s.t - t0 - passo_ * i) / 2.6
        if 0 < u < 1:
            x = 0.17 * math.sin(2.6 * u + i * 2.1) + 0.12 * ((i % 3) - 1); s.placa("nota2" if i % 2 else "nota1", A(*o) + A(x * (0.5 + u), -0.05 * i % 0.13, 0.62 * u), 0.105 * mola(u / 0.12, 0.2), rot=14 * math.sin(3 * s.t + i), a=min(1, 6 * u) * (1 - vai(u, 0.7, 1)), M=np.eye(3))


# ---------------------------------------------------------------- a porta
@cena
def h1(s):
    v = s.f("vocedenovo") - 0.1; de = s.f("vocedenovo", "de") - 0.1; s.trav(((2.42, 0.62, 1.46), (0.74, 3.05, 1.12), 48), ((2.25, 0.86, 1.44), (0.76, 3.10, 1.16), 45)); s.chuva(1.0); porta(s, "porta_casa", vai(s.t, 0.14, 0.58, 2)); s.ele(EUP, 172, ("medo", {}), "solto", "solto", alfas=S6); s.mae((0.94, 3.44, 0.015), -14, ke(s.t, (0, ("cansado", {})), (v, ("duvida", dict(olho=1.08)), 0.2), (de + 0.5, ("duvida", dict(rol=8)), 0.25)), kb(s.t, (0, "solto"), (de, "ombros", 0.25)), kb(s.t, (0, mv("pede", (0.3, 0, 0.5))), (0.75, "solto", 0.3), (de, "ombros", 0.25)), luz=CASA); s.brilho((0.92, 3.3, 1.2), 2.6, "#FFC46A", 0.28 * vai(s.t, 0.14, 0.6))


@cena
def h2(s):
    re, fa, sou = s.f("lagrima", "respira") - 0.15, s.f("maesoueu") - 0.1, s.f("maesoueu", "sou") - 0.1; s.trav(((0.36, 3.28, 1.26), (0.88, 2.02, 1.21), 56), ((0.46, 3.06, 1.26), (0.88, 2.02, 1.27), 50)); s.chuva(1.0); porta(s, "porta_casa", 1); ar_ = vem(s.t, re, re + 1.5)
    s.ele(EUP, 186, ke(s.t, (0, ("triste", dict(agua=1.0))), (0.5, ("chora", dict(gota=-1, gota2=-1, abre=0.0)), 0.4), (re, ("triste", dict(palp=1.0, pitch=4)), 0.35), (fa - 0.25, ("triste", dict(agua=1.0, pitch=2)), 0.3), (sou, ("medo", dict(agua=1.0, sa_e=9, sa_d=9)), 0.25), gota=(s.t - 0.45) / 2.4 if 0.45 < s.t < 2.85 else (s.t - 4.6) / 2.2 if s.t > 4.6 else -1), kb(s.t, (0, "solto"), (re, "coracao", 0.45)), "solto", alfas=S6, sobe=0.10 * ar_, incl=(-3 * ar_, 0), luz=CASA)


@cena
def h3(s):
    m, n = s.f("desculpa", "meu") - 0.1, s.f("desculpa", "não") - 0.15; s.trav(((1.38, 1.72, 1.36), (0.93, 3.32, 1.34), 52), ((1.32, 1.90, 1.36), (0.93, 3.32, 1.37), 48)); s.chuva(1.0); porta(s, "porta_casa", 1); y = -9 * math.sin(6.5 * (s.t - n)) * vem(s.t, n, n + 1.7); s.mae((0.94, 3.34, 0.02), 14, ke(s.t, (0, ("triste", dict(agua=0.7))), (m, ("carinho", dict(sa_e=10, sa_d=10, agua=0.8)), 0.3), (n, ("arrasado", dict(agua=0.8)), 0.3), yaw=y), "coracao", kb(s.t, (0, "solto"), (m, mv("pede", (0, 0, 0.1)), 0.3), (n, "coracao", 0.4)), luz=CASA); s.brilho((0.92, 3.8, 1.3), 2.4, "#FFC46A", 0.22)


@cena
def h4(s):
    to, ne, ass = s.f("semtoque", "toque") - 0.55, s.f("semtoque", "nem") - 0.25, s.f("semtoque", "assobio") - 0.2; fi = s.ff("semtoque") + 0.02; s.trav(((2.98, 1.98, 1.36), (0.80, 2.60, 1.10), 57), ((2.80, 2.04, 1.34), (0.84, 2.60, 1.13), 55)); s.chuva(1.0); porta(s, "porta_casa", 1)
    s.ele(EUP + A(0, 0.05, 0), 150, ke(s.t, (0, ("triste", {})), (to, ("duvida", dict(sa_e=8, sa_d=8)), 0.3), (ne, ("triste", {}), 0.3), (ass, ("triste", dict(redonda=1.0, boca_w=0.05, abre=0.02, sa_e=9, sa_d=9)), 0.25), (fi, ("arrasado", {}), 0.35), yaw=8), kb(s.t, (0, "solto"), (ass - 0.1, "assobio", 0.28), (fi, "solto", 0.45)), kb(s.t, (0, "solto"), (to, "guarda", 0.3), (ne, "solto", 0.45), (ass - 0.1, "assobio", 0.28), (fi, "solto", 0.45)), alfas=S6); s.mae(MAP + A(0, 0.02, 0), 26, ke(s.t, (0, ("triste", {})), (to, ("triste", dict(rol=6, olho=1.08)), 0.3), (fi, ("triste", {}), 0.3), yaw=-10), "coracao", "coracao", luz=CASA)


@cena
def h5(s):
    ai, vo, no = s.f("aindaestou", "eu") - 0.12, s.f("aindaestou", "vou") - 0.15, s.f("aindaestou", "por") - 0.1; e = ke(s.t, (0, ("triste", dict(agua=1.0))), (0.25, ("carinho", dict(agua=0.9, sa_e=8, sa_d=8)), 0.3), (ai, ("calmo", dict(agua=0.9, sa_e=7, sa_d=7)), 0.3), (vo, ("carinho", dict(agua=1.0, sa_e=6, sa_d=6)), 0.3), (no + 0.4, ("sorri", dict(agua=1.0, sa_e=6, sa_d=6)), 0.35), gota=(s.t - vo) / 2.4 if s.t > vo else -1); be, bd = kb(s.t, (0, "solto"), (ai, "coracao", 0.35), (no, mv("pede", (0, 0.1, 0.2)), 0.3)), kb(s.t, (0, mv("pede", (0, 0, 0.1))), (ai + 0.5, "solto", 0.4), (no, "coracao", 0.35))
    (s.trav(((1.66, 3.28, 1.26), (0.90, 2.04, 1.15), 58), ((1.58, 3.14, 1.26), (0.90, 2.04, 1.18), 55)) if s.t < vo - 0.05 else s.cam((0.42 + 0.012 * s.t, 3.02 - 0.05 * (s.t - vo), 1.27), (0.88, 2.04, 1.25), 52)); s.chuva(1.0); porta(s, "porta_casa", 1); s.ele(EUP, 172 if s.t < vo - 0.05 else 188, e, be, bd, alfas=S6, luz=CASA)


# ---------------------------------------------------------------- o abraço
@cena
def h6(s):
    H = [s.f("cinco") - 0.08, s.f("cinco", "quatro") - 0.08, s.f("cinco", "três") - 0.08]; q = vai(s.t, 0.1, s.d); pu = sum(vem(s.t, h, h + 0.35) for h in H); s.trav(((0.35, -0.65, 1.38), (1.00, 2.4, 1.14), 54), ((0.66, -0.20, 1.38), (1.00, 2.4, 1.18), 53)); s.chuva(1.0); porta(s, "porta_casa", 1); tr = 0.010 * math.sin(47 * s.t)
    s.ele(JUN + A(-0.52 + tr, -0.05, 0), 32, ke(s.t, (0, ("susto", dict(olho=1.15, gy=-0.5, pitch=-8))), (H[1], ("medo", dict(agua=0.8, olho=1.15, gy=-0.5, pitch=-6)), 0.2), (H[2], ("susto", dict(agua=1.0, yaw=26)), 0.2)), mv("olhamao", (0, 0, 0.1)), mv("olhamao", (0, 0, 0.1)), alfas=some(q), luz=CASA); s.mae(JUN + A(0.62, 0.12, 0), -46, ke(s.t, (0, ("susto", {})), (H[1], ("pasmo", dict(agua=0.6)), 0.2), (H[2], ("medo", dict(agua=0.8)), 0.2)), kb(s.t, (0, "bochecha"), (H[2], mv("pede", (0, -0.2, 0.7)), 0.25)), "bochecha", luz=CASA); s.faiscas(JUN + A(-0.52, -0.2, 1.0), 0.8, 14, None, dura=60, tam=0.06, sobe=0.5, cor="#CFE4FF")
    for i, h in enumerate(H):
        w = s.t - h; f = (H[i + 1] if i < 2 else s.d + 0.4) - h; (s.letra("n%d" % (5 - i), 0.475, 0.19, (0.60 + 0.06 * w) * mola(w / 0.14, 0.35), 1 - vai(w, f - 0.16, f), 5 * math.sin(20 * w) * math.exp(-4 * w)) if 0 < w < f else None)


@cena
def h7(s):
    c = 0.42; q = vai(s.t, 0.0, c, 2); s.trav(((1.45, -0.62, 1.34), (0.95, 2.38, 1.06), 52), ((1.18, -0.10, 1.32), (0.95, 2.38, 1.14), 45)); s.chuva(1.0); porta(s, "porta_casa", 1); be = kb(s.t, (0, "aberto"), (c - 0.18, PERTO, 0.2)); bd = kb(s.t, (0, "aberto"), (c - 0.18, "abraco", 0.2)); s.brilho((0.95, 3.3, 1.2), 2.8, "#FFC46A", 0.30)
    abraco(s, JUN + A(-0.10 * (1 - q), 0, 0), 90, ke(s.t, (0, ("medo", dict(agua=1.0))), (c, ("arrasado", dict(palp=1.0)), 0.2), (1.4, ("carinho", dict(palp=1.0, sa_e=9, sa_d=9)), 0.5), gota=(s.t - 1.2) / 2.4 if s.t > 1.2 else -1), ke(s.t, (0, ("susto", {})), (c, ("pasmo", dict(olho=1.2)), 0.15), (1.7, ("pasmo", dict(agua=0.6)), 0.4)), perto=-0.42 * (1 - q), alfas=some(0.92 + 0.08 * vai(s.t, 0, 1)), be=be, bd=bd, mbe=kb(s.t, (0, "guarda"), (c, mv("aberto", (-0.2, 0, -0.1)), 0.2)), mbd=kb(s.t, (0, "guarda"), (c, mv("aberto", (-0.2, 0, -0.1)), 0.2)))


@cena
def h8(s):
    pa = s.f("parou", "parou", 0) + 0.12; s.trav(((0.55, -3.55, 1.50), (0.92, 2.2, 1.18), 54), ((0.80, -2.55, 1.42), (0.93, 2.3, 1.14), 50)); porta(s, "porta_casa", 1); P = parou(s); d = s.t > pa; t = min(s.t, pa); s.brilho((0.95, 3.3, 1.2), 3.2, "#FFC46A", 0.34)
    s.chuva(1.0 if not d else 0.45, para=P); folhinhas(s, t); abraco(s, JUN, 90, ("carinho", dict(palp=1.0, sa_e=8, sa_d=8)), ("pasmo", dict(agua=0.7)), alfas=some(1.0), mbe=mv("aberto", (-0.2, 0, -0.1)), mbd=mv("aberto", (-0.2, 0, -0.1)), bal=0.0 if d else 1.0); relogio(s, "r2359", 0.84, 0.19, -0.5, 0.74)
    if d:
        w = s.t - pa; chuva_parada(s, vai(w, 0, 0.25)); s.clarao(0.35 * (1 - w / 0.4) if w < 0.4 else 0, (225, 236, 255)); (s.brilho(JUN + A(0, -0.2, 1.0), 0.5 + 6.0 * w, "#E8F2FF", max(0, 0.7 - 0.9 * w), img="anel") if w < 0.8 else None)


@cena
def h9(s):
    ca, ac = s.f("musica", "canta") - 0.25, s.f("musica", "mesma") - 0.1; P = parou(s); q = vai(s.t, ca, s.d); s.kw["nevoa"] = s.kw.get("nevoa")
    if s.t < ca:
        ap = vai(s.t, 0.85, 1.25, 2); c = JUN + A(0.02, -0.25, 0.78); s.trav(((1.10, 0.62, 1.10), c, 40), ((1.04, 0.80, 1.06), c, 36)); s.ele(JUN + A(-0.42, 0, 0), 90, ("carinho", dict(palp=1.0, yaw=-30)), mv("pede", (-0.05, 0, 0.02)), mv("pede", (0.0, 0.2, 0.0)), alfas=dict(some(1.0), mao_e=0.62, mao_d=0.62, braco_e=0.45, braco_d=0.45), luz=CASA)
        s.mae(JUN + A(0.47, 0, 0), -90, ("triste", dict(agua=0.8, pitch=-10)), ((0.44, -0.46, -0.72), (0.18, -1.16, -0.86 + 0.16 * (1 - ap)), "aberta" if ap < 0.6 else "segura", (0, 0, -1), (0, -1, -0.15)), ((0.44, -0.46, -0.72), (0.36, -1.16 + 0.10 * (1 - ap), -0.70 + 0.30 * (1 - ap)), "aberta" if ap < 0.6 else "segura", (0, 0, -1), (0, -1, -0.15)), bal=0.0, luz=CASA); s.brilho(c, 0.75, "#FFE27A", 0.50 * vai(s.t, 1.1, 1.8)); s.faiscas(c + A(0, -0.05, 0.03), 0.26, 10, s.t - 1.2, dura=2.0, tam=0.06)
    else:
        w = s.t - ca; g = 0.5 + 0.5 * math.sin(2 * math.pi * w / 1.6); s.cam((0.22 + 0.030 * w, 0.42 + 0.05 * w, 1.42), (0.99, 2.36, 1.22 + 0.006 * w), 45 - 0.9 * w); colo(s, ("carinho", dict(palp=1.0, sa_e=5, sa_d=5)), ke(s.t, (0, ("triste", dict(agua=0.8))), (ca + 0.1, ("carinho", dict(palp=1.0, boca_w=0.055)), 0.5), gota=(s.t - ac) / 2.8 if s.t > ac else -1, pitch=3 + 2.5 * g, rol=2.5 * math.sin(math.pi * w / 1.6)), al=some(1.0 - 0.25 * q), bal=2.6); notas(s, ca + 0.5, (1.42, 1.95, 1.36), 13, 0.46); s.brilho(JUN + A(0.05, -0.25, 0.95), 1.2 + 0.8 * q, "#FFD27A", 0.10 + 0.32 * q)
    s.chuva(0.3, para=P); chuva_parada(s, 0.9, n=46); s.brilho((0.95, 3.3, 1.2), 2.6, "#FFC46A", 0.26)


@cena
def h10(s):
    ab, eu = s.f("esseabraco") - 0.15, s.f("esseabraco", "eu") - 0.12; P = parou(s); s.trav(((0.42, 0.66, 1.42), (1.10, 2.32, 1.30), 42), ((0.52, 0.86, 1.42), (1.13, 2.32, 1.33), 39)); s.chuva(0.3, para=P); chuva_parada(s, 0.9, n=40, seed=13); q = s.t / s.d; colo(s, ("carinho", dict(palp=1.0)), ke(s.t, (0, ("carinho", dict(palp=1.0))), (ab, ("triste", dict(agua=1.0)), 0.35), (eu, ("pasmo", dict(agua=1.0, olho=1.15)), 0.25), (s.ff("esseabraco"), ("pasmo", dict(agua=1.0, olho=1.22, abre=0.05)), 0.25), gota2=(s.t - 0.5) / 2.6 if s.t > 0.5 else -1), al=some(0.75 - 0.15 * q), bal=0.8); s.brilho(JUN + A(0.05, -0.2, 0.95), 1.8 + 1.2 * q, "#FFD27A", 0.35 + 0.30 * q); s.faiscas(JUN + A(0, -0.3, 1.0), 0.9, 16, None, dura=60, tam=0.08)


@cena
def h11(s):
    ev = s.f("meufilho", "você") - 0.35; P = parou(s); w = s.t - ev; a = math.sin(9 * s.t); s.trav(((0.75, 0.15, 1.36), (0.95, 2.4, 1.18), 46), ((0.92, 0.55, 1.36), (0.95, 2.4, 1.22), 43)); s.chuva(0.3, para=P); chuva_parada(s, 0.9, n=46); s.brilho((0.95, 3.3, 1.2), 2.6, "#FFC46A", 0.26); q = vai(s.t, 0.0, 0.25, 2)
    s.ele(JUN + A(-0.31, -0.04, 0), 62, ke(s.t, (0, ("pasmo", dict(agua=1.0))), (ev + 0.2, ("chorafeliz", dict(gota=-1, gota2=-1)), 0.25), gota=(s.t - 0.6) / 2.0 if s.t > 0.6 else -1, yaw=8), mv("abraco", (0.2, 0.1, -0.2)), "abraco", alfas=some(0.6 - 0.25 * vai(w, 0, 0.6)), luz=CASA); s.mae(JUN + A(0.38, 0.04, 0), -62, ke(s.t, (0, ("pasmo", dict(agua=1.0, olho=1.2))), (0.3, ("chorafeliz", dict(gota=-1, gota2=-1, abre=0.06)), 0.25), gota=(s.t - 0.3) / 1.9 if s.t > 0.3 else -1, gota2=(s.t - 1.0) / 1.9 if s.t > 1.0 else -1, yaw=-6), BOCH(0.05 * a), BOCH(-0.05 * a), sobe=0.10 * abs(math.sin(7 * s.t)) * vai(s.t, ev, ev + 0.2), luz=CASA); s.brilho(JUN + A(-0.02, -0.25, 1.0), 2.2 + 2.6 * vai(w, 0, 0.7), "#FFD98A", 0.35 + 0.45 * vem(w, 0, 1.4)); (s.brilho(JUN + A(0, -0.2, 1.05), 0.5 + 5 * w, "#FFF3C4", max(0, 0.9 - w), img="anel") if 0 < w < 0.9 else None); s.faiscas(JUN + A(0, -0.3, 1.1), 1.2, 26, w, dura=2.0, tam=0.14)


@cena
def h12(s):
    me, co = s.f("meianoite") - 0.05, s.f("meianoite", "continua") - 0.1; q = vai(s.t, 0.15, 1.7); f = lambda a, b: 0.45 + 0.55 * vai(q, a, b); al = dict(tudo=f(0.3, 0.7), corpo=f(0.3, 0.7), cabeca=0.6 + 0.4 * vai(q, 0.6, 1.0), braco_e=f(0.4, 0.8), braco_d=f(0.4, 0.8), mao_e=f(0.5, 0.9), mao_d=f(0.5, 0.9), perna_e=f(0, 0.4), perna_d=f(0, 0.4), pe_e=f(0, 0.3), pe_d=f(0, 0.3)); s.trav(((0.45, -1.90, 1.36), (0.95, 2.3, 1.10), 54), ((0.62, -1.15, 1.32), (0.95, 2.3, 1.12), 50)); porta(s, "porta_casa", 1); O = JUN + A(-0.30, -0.10, 0); a = math.sin(10 * s.t)
    chuva_parada(s, 0.9 * (1 - vai(s.t, 0.9, 2.3)), sobe=1.6 * vai(s.t, 0.2, 2.6) ** 2, cor="#FFE9A8"); s.brilho(O + A(0, -0.1, 0.9), 2.4 + 0.6 * math.sin(4 * s.t), "#FFD98A", 0.55 * vem(s.t, -0.6, 3.2)); s.brilho(O + A(0, 0.3, 1.0), 4.0, "#FFF0B8", 0.35 * vem(s.t, 0.0, 2.6), img="raios", rot=14 * s.t); s.brilho((0.95, 3.3, 1.2), 2.8, "#FFC46A", 0.30)
    for i in range(34):
        u = (s.t * 0.42 + i / 34.0) % 1; r = 0.62 * (1 - 0.35 * u); an = 9.5 * u + i * 0.9; s.brilho(O + A(r * math.cos(an), r * math.sin(an), 0.05 + 1.85 * u), 0.10 + 0.05 * (i % 3), "#FFE27A", 0.95 * math.sin(math.pi * u) * (1 - vai(s.t, 2.0, 3.2)), img="faisca" if i % 2 else "bola")
    s.ele(O, 6, ke(s.t, (0, ("pasmo", dict(gy=-0.6, pitch=-8, agua=0.8))), (1.5, ("alegre", dict(olho=1.2, gy=-0.4, agua=0.6)), 0.3), (co, ("rimuito", dict(abre=0.12)), 0.15)), kb(s.t, (0, "olhamao"), (co, "vitoria", 0.18)), kb(s.t, (0, "olhamao"), (co, "vitoria", 0.18)), alfas=al if q < 1 else None, sobe=0.30 * vem(s.t, 0.1, 2.1) + 1.0 * vem(s.t, co, co + 0.55) + 0.45 * vem(s.t, co + 0.60, co + 1.0), chao=0.0, luz=(1.08, 1.03, 0.94)); s.mae(JUN + A(0.52, 0.10, 0), -34, ke(s.t, (0, ("pasmo", dict(agua=1.0))), (1.2, ("chorafeliz", dict(gota=-1, gota2=-1)), 0.3), gota=(s.t - 1.0) / 2.2 if s.t > 1.0 else -1), "reza", "reza", sobe=0.12 * abs(math.sin(8 * s.t)) * vai(s.t, co, co + 0.2), luz=(1.06, 1.0, 0.92)); relogio(s, "r0000", 0.17, 0.20, me, 0.86); (s.faiscas(O + A(0, -0.3, 1.1), 1.2, 22, s.t - co, dura=1.6, tam=0.15) if s.t > co else None)


@cena
def h13(s):
    es = s.f("perdoa", "eu") - 0.12; s.trav(((0.12, 0.62, 1.40), (1.06, 2.42, 1.24), 44), ((0.20, 0.85, 1.40), (1.10, 2.42, 1.28), 40)); porta(s, "porta_casa", 1); s.brilho((0.95, 3.3, 1.2), 2.6, "#FFC46A", 0.28); a = math.sin(5 * s.t); s.ele(JUN + A(-0.30, -0.06, 0), 96, ("carinho", dict(agua=0.9)), "solto", "abraco", luz=(1.08, 1.03, 0.94)); s.mae(JUN + A(0.38, 0.06, 0), -58, ke(s.t, (0, ("chora", dict(gota=-1, gota2=-1, abre=0.0))), (es, ("arrasado", dict(agua=1.0)), 0.3), (s.ff("perdoa"), ("triste", dict(palp=1.0)), 0.3), gota=((s.t - 0.1) / 1.7) % 1.0 if s.t < 3.4 else -1, gota2=((s.t - 0.8) / 1.7) % 1.0 if 0.8 < s.t < 3.5 else -1, yaw=4 * a, pitch=-3), BOCH(0.03 * a), BOCH(-0.03 * a), luz=(1.06, 1.0, 0.92)); s.faiscas(JUN + A(0, 0.3, 1.2), 1.5, 14, None, dura=60, tam=0.07)


@cena
def h14(s):
    co, fi = s.f("lembrou", "coração") - 0.2, s.ff("lembrou") + 0.02; w = s.t - fi; (s.trav(((1.72, 0.42, 1.34), (0.78, 2.38, 1.16), 47), ((1.62, 0.62, 1.34), (0.76, 2.38, 1.20), 44)) if w < 0 else s.cam((1.30, 0.20 - 0.1 * w, 1.34), (0.95, 2.38, 1.14), 47)); porta(s, "porta_casa", 1); s.brilho((0.95, 3.3, 1.2), 2.6, "#FFC46A", 0.28); s.faiscas(JUN + A(0, 0.3, 1.2), 1.5, 14, None, dura=60, tam=0.07); gE = (s.t - 0.2) / 2.2
    if s.t < fi:
        s.ele(JUN + A(-0.31, -0.04, 0), 62, ke(s.t, (0, ("carinho", dict(agua=1.0))), (co, ("sorri", dict(agua=1.0, pitch=4)), 0.3), gota=gE if gE < 1 else -1), kb(s.t, (0, "solto"), (co, ((0.36, -0.68, 0.0), (0.12, -1.30, 0.34), "aponta" if "aponta" in str(BR["aponta"][2]) else BR["aponta"][2], None, None), 0.3)), "abraco", luz=(1.08, 1.03, 0.94)); s.mae(JUN + A(0.38, 0.06, 0), -80, ke(s.t, (0, ("triste", dict(agua=1.0))), (co + 0.4, ("chorafeliz", dict(gota=-1, gota2=-1)), 0.35), gota=(s.t % 1.8) / 1.7), "solto", kb(s.t, (0, "abraco"), (co + 0.3, "coracao", 0.3)), luz=(1.06, 1.0, 0.92)); (s.placa("coracao", JUN + A(0.23, -0.40, 0.93 + 0.05 * (s.t - co)), 0.17 * mola((s.t - co - 0.15) / 0.18, 0.3), rot=6 * math.sin(6 * s.t), M=np.eye(3)) if s.t > co + 0.15 else None)
    else:
        q = vai(w, 0, 0.3, 2); abraco(s, JUN, 90, ("feliz", {}), ("feliz", {}), perto=-0.10 * (1 - q), bal=2.0)


@cena
def h15(s):
    vq, na = s.f("cancelado", "vai") - 0.1, s.f("nao") - 0.06; q = mola((s.t - 0.05) / 0.28, 0.2); w = s.t - na; s.trav(((0.95, -1.75, 1.50), (0.95, 2.38, 1.42), 57), ((0.95, -1.50, 1.50), (0.95, 2.38, 1.44), 56)) if w < 0 else s.cam((0.95 + 0.012 * math.sin(50 * s.t) * (w < 0.5), 0.05, 1.32), (0.95, 2.38, 1.24), 50); porta(s, "porta_casa", 1); s.brilho((0.95, 3.3, 1.2), 2.6, "#FFC46A", 0.26); a = math.sin(26 * s.t); E_ = A(0.86, 1.95, 2.95 - 0.88 * q) if w < 0 else A(0.86 + 0.9 * vai(w, 0.05, 0.5) ** 2, 1.95, 2.07 + 1.6 * vai(w, 0.05, 0.6))
    s.estrela(E_, 0, ke(s.t, (0, ("alegre", dict(abre=0.08))), (vq, ("malandro", dict(abre=0.05)), 0.2), (na, ("susto", dict(olho=1.25)), 0.08)), kb(s.t, (0, "acena"), (vq, mv("aberto", (0, -0.2, 0.3)), 0.2), (na, "cima", 0.1)), kb(s.t, (0, "mostra"), (vq, "aponta", 0.2), (na, "cima", 0.1)), brilha=0.4, roda=6 * math.sin(3 * s.t) + 220 * max(0, w))
    if s.t < vq + 0.1:
        p = E_ + A(0.66, -0.1, 0.02); s.placa("contrato", p, 0.27, 0.72, rot=-6 + 3 * math.sin(4 * s.t), a=1 - vai(s.t, vq - 0.15, vq + 0.05), M=np.eye(3)); (s.placa("cancelado", p + A(0, -0.03, 0.02), 0.44 * (2.2 - 1.2 * vai(s.t, 0.75, 0.92)), rot=0, a=vai(s.t, 0.72, 0.82) * (1 - vai(s.t, vq - 0.15, vq + 0.05)), M=np.eye(3)) if s.t > 0.72 else None)
    n = kb(s.t, (0, "abraco"), (na, mv("cima", (0.30 * a, -0.4, -0.5)), 0.12)); s.ele(JUN + A(-0.34, -0.06, 0), K(s.t, (0, 26), (na, 26), (na + 0.15, 6)), ke(s.t, (0, ("susto", dict(pitch=14, gy=0.5, yaw=16))), (1.0, ("duvida", dict(pitch=12, gy=0.5, yaw=16)), 0.3), (vq + 0.5, ("pasmo", dict(pitch=12, gy=0.5, yaw=16)), 0.2), (na, ("susto", dict(olho=1.2, abre=0.15, yaw=0)), 0.08)), kb(s.t, (0, "solto"), (na, mv("cima", (0.30 * a, -0.4, -0.5)), 0.12)), n, sobe=0.25 * vem(s.t, na, na + 0.4), luz=(1.08, 1.03, 0.94)); s.mae(JUN + A(0.36, 0.08, 0), K(s.t, (0, -26), (na, -26), (na + 0.15, -6)), ke(s.t, (0, ("susto", dict(pitch=10, gy=0.5, yaw=-14))), (1.0, ("duvida", dict(pitch=10, gy=0.5, yaw=-14)), 0.3), (na, ("susto", dict(olho=1.2, abre=0.15 * vem(s.t, na - 0.1, na + 1.2))), 0.08)), kb(s.t, (0, "abraco"), (na, mv("cima", (0.30 * a, -0.4, -0.5)), 0.12)), kb(s.t, (0, "solto"), (na, mv("cima", (0.30 * a, -0.4, -0.5)), 0.12)), luz=(1.06, 1.0, 0.92)); (s.linhas(0.5 * (1 - vai(w, 0.3, 0.9)), 0.5, 0.5, cor=(255, 240, 200)) if w > 0 else None)


# ---------------------------------------------------------------- tudo volta
MOLD = ((-1.70, 1.75, .52, .66), (-1.00, 1.90, .60, .46), (-1.00, 1.36, .40, .40), (-0.28, 1.72, .54, .70), (0.50, 1.86, .62, .48))


@cena
def h16(s):
    de = s.f("voltam", "desenhos") - 0.22
    if s.t < de:
        s.trav(((0.35, 0.55, 1.62), (-0.62, -2.4, 1.70), 52), ((-0.05, 0.25, 1.62), (-0.62, -2.4, 1.70), 50))
        for i, (x, z, w, h) in enumerate(MOLD):
            t0 = 0.10 + 0.20 * (4 - i); u = (s.t - t0) / 0.22; p = A(x, -2.318, z)
            if u > 0:
                s.placa(f"quadro{i + 1}", p, (w - 0.07) * mola(u, 0.25), (h - 0.07) * mola(u, 0.25), M=giro(180)); s.faiscas(p + A(0, 0.1, 0), 0.35, 8, s.t - t0, dura=0.9, tam=0.10); (s.brilho(p + A(0, 0.05, 0), 0.3 + 1.5 * (s.t - t0), "#FFF3C4", max(0, 0.8 - 1.8 * (s.t - t0)), img="anel") if s.t - t0 < 0.45 else None)
    else:
        w = s.t - de; s.cam((-0.95 - 0.10 * w, -0.85 + 0.15 * w, 1.42), (-2.08, 1.4, 1.17), 47 - 1.5 * w); desenhos_geladeira(s, vem_=[de + 0.10 + 0.17 * i for i in (0, 2, 1, 3, 4)]); s.faiscas((-2.1, 1.25, 1.2), 0.8, 18, w - 0.1, dura=1.6, tam=0.10)


def meia(B, c, c2="#FFFFFF"):
    B.poe(Tubo([(0, 0, 0.62), (0, 0, 0.18), (0, -0.10, 0.02), (0, -0.46, 0.0)], [0.15, 0.15, 0.16, 0.13], 26, 26, 3).P, c); B.poe(Tubo([(0, 0, 0.66), (0, 0, 0.50)], [0.165, 0.165], 6, 26, 2).P, c2); B.poe(bola((0, -0.50, 0.0), 0.135, 12, 18), c2)


def trapo(B, c, sem=1, k=1.0):
    """roupa amassada no chão"""
    P = bola((0, 0, 0), 1.0, 40, 60).copy(); g = np.random.default_rng(sem); d = P / np.linalg.norm(P, axis=-1, keepdims=True); r = np.ones(P.shape[:-1])
    for _ in range(7):
        v = uni(g.normal(0, 1, 3)); r += 0.11 * np.sin(4.2 * (d @ v) + g.uniform(0, 6.28))
    P = d * r[..., None] * A(0.62, 0.50, 0.20) * k; P[..., 2] = np.maximum(P[..., 2], -0.10); B.poe(P, c)


def caixa(B, w, d, h, c, c2=None):
    B.poe(Corpo([(-h, w, d, 0, 0), (h, w, d, 0, 0)], 6, 48, 9, 2, tampa=0.02).P, c); (B.poe(Corpo([(-h * 0.7, w * 0.985, d * 1.02, 0, 0.0), (h * 0.7, w * 0.985, d * 1.02, 0, 0.0)], 4, 48, 9, 2, tampa=0.0).P, c2, 0) if c2 else None)


BAG = [  # nome, desenho, lugar, altura parada, tamanho, giro final, hora
    ("camisa1", lambda B: trapo(B, "#F0503F", 1), (-0.55, 0.15), 0.035, 0.40, (20, 0, 0), 0.05), ("bola", lambda B: B.poe(bola((0, 0, 0), 0.5, 24, 36), "#FF8A2B"), (0.95, 0.55), 0.14, 0.28, (0, 30, 20), 0.18), ("meia1", lambda B: meia(B, "#3FA7D6"), (0.35, -0.35), 0.05, 0.34, (40, 88, 0), 0.30), ("livro1", lambda B: caixa(B, 0.55, 0.40, 0.07, "#5A3BC4", "#FFF6E0"), (-1.05, 0.75), 0.03, 0.36, (24, 0, 0), 0.40), ("camisa2", lambda B: trapo(B, "#2BA89A", 5), (0.75, -0.25), 0.035, 0.42, (70, 0, 0), 0.52), ("bloco1", lambda B: caixa(B, 0.28, 0.28, 0.28, "#FFC83A"), (0.05, 0.55), 0.075, 0.27, (15, 0, 0), 0.62), ("livro2", lambda B: caixa(B, 0.50, 0.38, 0.08, "#F2B632", "#FFF6E0"), (-0.95, 0.70), 0.09, 0.36, (-14, 0, 0), 0.74), ("meia2", lambda B: meia(B, "#8CC152"), (-0.15, -0.25), 0.05, 0.34, (-60, 88, 0), 0.80), ("bloco2", lambda B: caixa(B, 0.28, 0.28, 0.28, "#3FA7D6"), (0.28, 0.75), 0.075, 0.27, (50, 0, 0), 0.92), ("camisa3", lambda B: trapo(B, "#FF9DB8", 9), (-0.10, 0.95), 0.035, 0.44, (120, 0, 0), 1.02), ("bloco3", lambda B: caixa(B, 0.28, 0.28, 0.28, "#F25F5C"), (0.16, 0.64), 0.225, 0.27, (28, 0, 0), 1.18), ("banana", lambda B: E.banana(B, (0, 0, 0), 1.0, casca=True), (-0.60, -0.45), 0.02, 0.32, (70, 0, 0), 1.26), ("cueca", lambda B: trapo(B, "#F4F6FF", 13, 0.8), (1.25, 0.05), 0.035, 0.38, (0, 0, 0), 1.36)]


def bagunca(s, t):
    """tudo cai do ar e se espalha no tapete; t = tempo desde o começo (grande = tudo parado)"""
    for n, f, (x, y), z, k, (g1, g2, g3), t0 in BAG:
        u = t - t0
        if u > 0:
            v = min(u / 0.34, 1.0); h = 2.1 * (1 - v * v) if v < 1 else 0.24 * abs(math.sin(min(math.pi, (u - 0.34) / 0.22 * math.pi))) if u < 0.56 else 0.0; q = vai(u, 0.0, 0.50); s.obj(n, f, (x, y, z + h), giro(g1 + 260 * (1 - q), g2 + 190 * (1 - q), g3), k); w = u - 0.34
            if 0 < w < 0.4:
                [s.brilho((x + (0.12 + 0.55 * w) * math.cos(i * 1.05), y + (0.12 + 0.55 * w) * math.sin(i * 1.05), 0.05 + 0.10 * w), 0.10 + 0.2 * w, "#E8E0D8", 0.45 * (1 - w / 0.4), img="bola") for i in range(6)]


@cena
def h17(s):
    s.trav(((-1.75, -3.15, 1.62), (0.10, 0.55, 0.62), 60), ((-1.55, -2.85, 1.45), (0.10, 0.45, 0.55), 57)); bagunca(s, s.t); s.faiscas((0.1, 0.2, 0.9), 1.4, 22, s.t, dura=2.4, tam=0.10); s.brilho((0.1, 0.4, 0.7), 3.0, "#FFE9A8", 0.22)


@cena
def h18(s):
    ar_, vi = s.f("arrumar", "aquele") - 0.1, s.f("arrumar", "viu") - 0.15; s.trav(((-1.62, -2.75, 1.42), (0.18, 0.60, 0.92), 58), ((-1.50, -2.55, 1.38), (0.16, 0.60, 0.94), 55)); bagunca(s, 99); a = math.sin(9 * s.t); s.brilho((0.1, 0.4, 0.9), 3.0, "#FFE9A8", 0.18)
    s.mae((0.98, 0.98, 0), -34, ke(s.t, (0, ("firme", dict(sa_e=-2, sa_d=-2))), (vi, ("malandro", {}), 0.2), (vi + 0.9, ("feliz", {}), 0.3), yaw=-8), "cintura", kb(s.t, (0, "cintura"), (ar_, mv("aponta", (0.1, -0.1, -0.5 + 0.06 * a)), 0.22), (vi, mv("apontacima", (0.10 * a, 0, 0)), 0.2), (vi + 0.9, "cintura", 0.3)), luz=(1.10, 1.04, 0.98)); so = lambda B, C, Kb: B.poe(np.asarray([0.0]), "#FFFFFF") if False else None
    s.ele((-0.52, 0.62, 0), 18, ke(s.t, (0, ("alegre", dict(yaw=20))), (ar_, ("sem_graca", dict(yaw=24, abre=0.03)), 0.2), (vi + 0.4, ("rimuito", dict(yaw=8)), 0.25)), "solto", kb(s.t, (0, "solto"), (ar_ + 0.1, mv("coca", (0.05 * a, 0, 0)), 0.25)), luz=(1.10, 1.05, 1.0)); s.obj("meia3", lambda B: meia(B, "#FFC83A", "#F0503F"), A(-0.56, 0.58, 1.60), giro(30, 74 + 3 * a, 0), 0.36, som=0.0)
