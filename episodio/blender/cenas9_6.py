"""EP09, capítulo 8: o aquário quebra, o pulo sem boia, a carta e o reencontro."""
from base9 import *
from cenas9_1 import sol_poente, pao_mao
from cenas9_4 import CLI, FRENTE, braco_t, cartela, contra, pote
from cenas9_5 import carta_mao, cuia, tapado, na_mao, SEGURA_CARTA, TAMPA
BALDE = A(0.86, -3.65, PIER_Z)                                   # o balde do píer, onde o Beto cai
SEM_AR = lambda q=1.0: dict(P9.PRENDE[2], roxo=q, cor=q)         # rosto roxo de quem prende o ar
PATO_ = lambda s: (lambda a, C, Kb: Y.boia_pato(a, lambda p: np.asarray(p, float) * A(1.0, 1.0, 0.92) + A(0, 0.03, 3.36), 0.74, 0.24, t=s.T))        # a boia que segurava o aquário


def quepe_grande(s, a, k=0.27, dx=0.10, rot=-8, nome="quepe_ot"):
    """o chapéu do capitão na cabeça do Otávio (fica pequenininho)"""
    k = k * 1.25; p = a.o_ + a.k_ * (a.K.M @ A(dx, -0.16, 1.45)) + a.k_ * a.K.c; s.obj(nome, lambda B: Y.capitao(B, None, Q=lambda q: np.asarray(q, float)), p, a.M @ a.K.M @ giro(0, 12, rot), k); return p


def cacos(s, c, t, n=26, seed=4, chao=PIER_Z):
    """pedaços do vidro que voam e caem"""
    g = np.random.default_rng(seed)

    def peca(B, L):
        for q, M, k in L:
            P = np.array([[(-0.5, 0, -0.4), (0.5, 0, -0.5)], [(-0.2, 0, 0.5), (0.35, 0, 0.35)]]) * k; B.poe(P @ M.T + q, "#D9F6FF", 0.008)
    L = []
    for i in range(n):
        v = A(g.normal(0, 1.5), g.normal(-0.5, 1.1), g.uniform(0.6, 2.8)); q = c + v * t - A(0, 0, 4.6 * t * t); z = q[2] < chao + 0.03; q[2] = max(q[2], chao + 0.03); L.append((q, giro(g.uniform(0, 360) + (0 if z else 500 * t), 90 if z else 400 * t * g.uniform(0.5, 1), 60 * g.random()), g.uniform(0.07, 0.16)))
    s.obj("cacos", lambda B: peca(B, L), (0, 0, 0), k=1.0, L=None)


# ---------------------------------------------------------------- o aquário quebra
@cena
def i1(s):
    t = s.t; qb = s.f("quebra", "quebra") + 0.10; u = t - qb; s.trav(((-1.75, -8.05, 1.95), (0.05, -4.1, 1.83), 50), ((-1.50, -7.60, 1.92), (0.03, -4.1, 1.82), 49)); sol_poente(s, 1.05); P0 = (-0.45, -4.20, PIER_Z); tr = 1.5 * math.sin(38 * t) * vai(t, 0.2, qb)
    s.pessoa("nilo", (0.38, -3.92, PIER_Z), -34, ke(t, (0, ("duvida", dict(yaw=-8))), (qb - 0.35, ("pasmo", dict(yaw=-8)), 0.15)), kb(t, (0, "solto"), (qb, "guarda", 0.12)), kb(t, (0, "solto"), (qb, "guarda", 0.12)), extra=SEDE, chao=PIER_Z)
    if u < 0:
        tapado(s, P0, 20 + tr, ke(t, (0, ("sem_graca", dict(gx=0.3))), (qb - 0.55, ("pasmo", dict(gy=0.5, treme=1.0)), 0.12)), kb(t, (0, "solto"), (qb - 0.5, "guarda", 0.15)), kb(t, (0, "solto"), (qb - 0.5, "guarda", 0.15)), 5, ("esforco", dict(treme=1.0)), chao=PIER_Z) if t < qb - 0.45 else cuia(s, P0, 20 + tr, ("pasmo", dict(gy=0.6, treme=1.0)), "guarda", "guarda", 5, 3, ("susto", dict(treme=1.0)), TAMPA, 0.072, 0.0, infla=0.75, chao=PIER_Z); s.linhas(0.25 * vai(t, qb - 0.4, qb), 0.45, 0.40); return
    a = s.ele(P0, 20, ke(t, (qb, ("susto", dict(palp=0.7))), (qb + 0.35, ("pasmo", dict(gy=-0.4)), 0.15), (qb + 0.75, SEM_AR(0.7), 0.2)), kb(t, (qb, "guarda"), (qb + 0.3, "aberto", 0.15)), kb(t, (qb, "guarda"), (qb + 0.3, "aberto", 0.15)), extra=PATO_(s), chao=PIER_Z); c = a.o_ + A(0, 0, 4.55 * KV); g = np.random.default_rng(6); cacos(s, c, u)
    for i in range(70):                                          # a água cai toda
        v = A(g.normal(0, 0.95), g.normal(-0.15, 0.75), g.uniform(-0.3, 1.7)); w = max(0.0, u - 0.18 * g.random()); q = c + v * w - A(0, 0, 4.9 * w * w); r = g.uniform(0.035, 0.085)
        if q[2] > PIER_Z:
            s.placa("bola", q, r, r * 1.25, cor=("#BFEFFF", "#8FDcff".upper(), "#E6FBFF")[i % 3], a=0.95)
    s.brilho(c, 1.0 + 5 * u, "#FFFFFF", max(0, 0.95 - 3.2 * u), img="anel"); s.clarao(0.55 * max(0, 1 - u / 0.12)); s.grito("crec2", c + A(-0.1, 0, 0.3), u, 0.85, -6, 0.7, -0.02, -0.12); b0 = c + A(0, -0.2, 0); w = u / 0.85
    if w < 1:                                                    # o Beto pula para dentro do balde
        q = lanca(u, b0, BALDE + A(0, 0, 0.42), 0.85, 0.75); s.beto(q, 60 + 500 * w, ("susto", dict()), 0.115, infla=0.5 * (1 - w), rol=300 * w, voa=1.0, nada=0)
    else:
        s.beto(BALDE + A(0, -0.02, 0.40 + 0.03 * math.sin(6 * t)), 20, ("pasmo", dict()), 0.105, nada=0); s.jato(lambda b: BALDE + A(0, 0, 0.42), u - 0.85, 18, 0.12, 3, (0.02, 0.05), (0, 0, 1.2), 0.9, 1.2, 0.5)


@cena
def i2(s):
    t = s.t; p1 = s.f("diz", "proibido"); w = K(t, (p1 + 0.62, 0.0), (p1 + 1.02, 1.0)); s.cam(A(0.55, -6.55, 2.32) * (1 - w) + A(-0.62, -7.35, 1.98) * w, A(1.12, -4.44, 2.30) * (1 - w) + A(-0.25, -4.15, 1.86) * w, 34 + 13 * w); sol_poente(s, 1.06); r = min(1.0, 0.65 + 0.35 * t); s.ele((-0.45, -4.20, PIER_Z), 12 + 14 * vai(t, p1 + 1.0, p1 + 1.3) * math.sin(8 * t) * 0.3, ke(t, (0, SEM_AR(r)), (p1 + 1.15, dict(SEM_AR(1.0), gx=0.9, gy=0.6), 0.12)), "bochecha", "bochecha", extra=PATO_(s), chao=PIER_Z)
    b = 1 + 0.10 * pulso(t, p1, 0.22) + 0.10 * pulso(t, s.f("diz", "cair"), 0.22); s.linhas(0.28 * max(pulso(t, p1, 0.4), pulso(t, s.f("diz", "cair"), 0.4)), 0.5, 0.45)


@cena
def i3(s):
    t = s.t; pu = s.f("pular", "pular"); ti = vai(t, 0.10, 0.62); jo = max(ti and 0.80, pu - 0.30); u = t - jo; s.trav(((-1.35, -7.75, 1.95), (0.02, -4.2, 1.92), 51), ((-1.15, -7.35, 1.92), (0.05, -4.2, 1.92), 50)); sol_poente(s, 1.08); P0 = (-0.30, -4.20, PIER_Z); al = 3.36 + 1.75 * vai(t, 0.12, jo - 0.10); seg = mv("cima", (0.10, -0.10, -0.30)); be = kb(t, (0, "bochecha"), (0.12, seg, 0.25), (jo + 0.05, "cintura", 0.2)); bd = kb(t, (0, "bochecha"), (0.12, seg, 0.25), (jo - 0.05, "acena", 0.12), (jo + 0.35, "cintura", 0.25))
    a = s.ele(P0, 14, ke(t, (0, SEM_AR(1.0)), (0.30, dict(SEM_AR(1.0), sa_e=-10, sa_d=-10), 0.2), (jo + 0.30, dict(SEM_AR(1.0), sa_e=-16, sa_d=-16, gx=0.7), 0.15)), be, bd, extra=(lambda a_, C, Kb: Y.boia_pato(a_, lambda p: np.asarray(p, float) * A(1.0 + 0.32 * passo(al, 3.6, 4.4), 1.0 + 0.32 * passo(al, 3.6, 4.4), 1.0) + A(0, 0.03, al), 0.74 + 0.40 * passo(al, 3.5, 4.2), 0.24, t=s.T)) if u < 0 else None, chao=PIER_Z)
    if u >= 0:                                                   # a boia voa para longe
        p = lanca(u, A(*P0) + A(0.10, -0.1, 1.45), (3.6, -7.2, 3.6), 1.1, 0.7); s.obj("boia_voa", lambda B: Y.boia_pato(B, lambda q: np.asarray(q, float), 1.14, 0.24, t=s.T), p, giro(420 * u, 160 * u, 60 * u), KV)
    s.pessoa("nilo", (0.50, -3.78, PIER_Z), -30, ke(t, (0, "pasmo"), (jo + 0.15, ("pasmo", dict(pitch=10, yaw=10)), 0.12)), "bochecha", "bochecha", extra=SEDE, chao=PIER_Z)


@cena
def i3b(s):
    t = s.t; bo, ch, pu = s.f("pulou", "boia"), s.f("pulou", "chuveiro"), s.f("pulou", "pula"); sai = pu - 0.30; v = t - sai; q = A(0.0, -9.2); cai = 1.35; e = SEM_AR(1.0)
    if v < 0:                                                    # corre pelo píer, visto do mar
        p, g, pe, be, bd, L = andando(s, (0, (0.0, 1.2)), (sai, (0.0, -4.85)), (99, (0.0, -4.86))); r = corrida(L); w = t / max(0.1, sai); s.cam((0.55, -8.9 + 0.5 * w, 1.42 - 0.25 * w), (0.0, -3.0 - 1.4 * w, 1.55), 46 - 4 * w); sol_poente(s, 1.08); s.ele((*p, PIER_Z), 0, dict(e, sa_e=-14, sa_d=-14), r["be"], r["bd"], pernas=r["pernas"], sobe=r["sobe"], chao=PIER_Z); s.linhas(0.22 * w, 0.5, 0.45); s.pessoa("nilo", (-0.95, -3.6, PIER_Z), 30, "pasmo", "cima", "cima", extra=SEDE, chao=PIER_Z); return
    lento = K(v, (0.0, 0.0), (0.30, 0.26), (1.55, 0.74), (2.05, 1.06), reto=True) if s.d - sai > 2.0 else min(1.06, v / cai)                                 # câmera lenta no alto
    u = lento * cai; p = lanca(u, (0.0, -4.95, PIER_Z), (*q, -0.55), cai, 1.55); s.cam((-4.75, -9.6, 0.62), p * A(0.6, 0.8, 0.55) + A(0.0, -1.35, 1.10), 50); sol_poente(s, 1.10, k=1.15); a_ = 2 * math.pi * (0.0 + 0.35 * u)
    if p[2] > -0.5:
        bb = kb(v, (0, mv("cima", (0.25, 0, 0.1)))); s.ele(p, -52 + 6 * math.sin(2 * v), dict(e, sa_e=-14, sa_d=-14) if lento < 0.9 else dict(e, palp=0.8), bb, bb, pernas=((0.55 + 0.1 * math.sin(3 * v), 0.25), (-0.45, 0.30 + 0.1 * math.sin(3 * v))), som=0); s.faiscas(p + A(0, 0, 0.7), 0.9, 12, None, "#FFF0B8", 0.10, 3, 60, 0.3, 0.8)
    s.raios(0.30, "#FFD9A0", 6, 4, (-6, 6), (-12, -6), 3.0, 9.0); k = (lento - 0.985) * cai / 0.075 * 0.16
    if lento > 0.985:
        w = v - (1.93 if s.d - sai > 2.0 else 0.985 * cai); respinga(s, q, w, 0.95, 1.6); s.grito("splash", (*q, 0.6), w, 0.95, -6, 1.6, 0.0, -0.06)
        for i in range(46):
            g = np.random.default_rng(i); z = A(g.normal(0, 1.5), g.normal(0, 1.0), g.uniform(2.0, 5.6)); x = A(*q, 0.05) + z * w - A(0, 0, 4.9 * w * w)
            if x[2] > 0:
                s.placa("bola", x, 0.13 * g.uniform(0.4, 1.0), cor="#FFF3E6", a=0.95)


@cena
def i4(s):
    t = s.t; co = s.f("tartaruga", "corre"); z = 4.6 - 1.95 * t; x = 1.9 - 1.15 * t; p = A(x, 0.0, z); d = uni(A(-0.62, -0.10, -0.62)); gi = rumo((0, 0, 0), d); th = 42; s.cam(p + A(-1.9 + 0.5 * s.u, -4.6 + 0.5 * s.u, 0.15), p + A(-0.15, 0, 0.10), 50, 3 * math.sin(3 * t), 1.6); s.mar(luz=1.0 - 0.14 * s.u, claro=1.0); M = giro(gi, -th, 5 * math.sin(5 * t)); k = 0.62
    ee = s.vida("tarta", ex(ke(t, (0, ("firme", dict())), (co - 0.1, ("bravo", dict(sorri=0.3)), 0.15))), "tarta", 0.0, 0.2); s.obj("tarta", lambda B: X.tartaruga(B, ee, 21 * s.T, s.T), p, M, k); s.placa("taxi", p + M @ A(0, -0.62, 1.02) * k, 0.46)
    fr = mv("cima", (-0.10, -0.15, 0.02 * math.sin(20 * t))); a = s.nado(p + M @ A(0, 0.35, 1.28) * k, d, ke(t, (0, ("susto", dict(abre=0.12))), (co, ("rimuito", dict()), 0.15)), fr, fr, v=6, a=0.16, olhar=(gi * 0.35, -8)); m = mao_mundo(a, 1, fr); s.placa("carta_borrada", m + A(0.16, -0.05, 0.05), 0.26, 0.185, rot=20 + 14 * math.sin(26 * t))
    s.jato(lambda b: A(1.9 - 1.15 * b, 0, 4.6 - 1.95 * b) - d * 0.8 + A(0.35 * math.sin(40 * b), 0.2 * math.cos(33 * b), 0), t + 0.4, 160, s.d + 0.4, 5, (0.02, 0.075), -d * 0.9, 0.45, 0.6, 1.3, 0.9, 40); s.linhas(0.34 + 0.10 * math.sin(30 * t), 0.42, 0.5); g = np.random.default_rng(6); s.peixes([(A(g.uniform(-4.2, 2.6), g.uniform(1.2, 3.4), g.uniform(-1.8, 4.6)), (-1, -0.2, 0.1), 0.26 + 0.2 * g.random(), NOMES[i % 5]) for i in range(14)], "olham", 4.0); s.raios(0.35, "#BFF3FF", 7, 3, (-6, 6), (1, 5), z + 2.6, 14.0)


# ---------------------------------------------------------------- é você
@cena
def i5(s):
    t = s.t; ot, do, qm, ev = s.f("achedono"), s.f("achedono", "dono"), s.f("quem"), s.f("evoce2")
    if t < qm - 0.15:
        s.trav(((-2.55, -4.75, 1.70), (0.15, -0.6, 1.92), 60), ((-2.30, -4.40, 1.74), (0.15, -0.6, 1.95), 59)); p, g, pe, be, bd, L = andando(s, (0, (0.55, -4.6)), (do, (0.10, -1.50)), (99, (0.10, -1.49))); r = corrida(L * 1.4) if t < do else None; al = mv("cima", (0, -0.1, 0.06 * math.sin(10 * t))); a = s.ele((*p, 0.02), 178, ("alegre", dict(pitch=8)), (r or dict(be="solto"))["be"], al, pernas=r["pernas"] if r else None, chao=0.02); m = mao_mundo(a, 1, al); s.placa("carta_borrada", m + A(0.02, -0.02, 0.14), 0.36, 0.256, rot=8 * math.sin(9 * t)); s.otavio(e=ke(t, (0, ("triste", dict(gy=-0.4, pitch=-6))), (ot + 0.25, ("pasmo", dict(pitch=-8)), 0.12)), tent=s.balcao()); return
    if t < ev - 0.22:
        s.cam((0.55, -2.9, 1.95), (0.05, 0.6, 2.28), 48); s.otavio(e=ke(t, (0, ("pasmo", dict(pitch=-8))), (qm - 0.05, ("duvida", dict(pitch=-10, gx=0.2, gy=-0.4, abre=0.05)), 0.15)), tent=s.balcao(e_=[(-0.42, 1.30, 1.95), (-1.05, 0.55, 1.75), (-0.75, -0.30, 1.75), (-0.32, -0.42, 1.98 + 0.02 * math.sin(5 * t))])); return
    v = t - ev + 0.22; z_ = v / max(0.4, s.d - ev); s.cam((0.86 - 0.08 * z_, -0.62 - 0.06 * z_, 1.40), (-0.03, -2.25, 1.13), 58 - 2 * z_); b = mv("estica", (0.02, 0.05, 0.12)); a = s.ele(CLI, 152, ke(v, (0, ("sorri", dict(pitch=6))), (0.20, ("carinho", dict(pitch=8)), 0.2)), b, b, chao=0.02); m = (mao_mundo(a, 1, b) + mao_mundo(a, -1, b)) / 2; s.placa("carta_borrada", m + a.M @ A(0, -0.03, 0.05), 0.34, 0.242, M=a.M)


def le_carta(s, p, w=0.5, abre=1.0, img="carta", ty=0.0):
    """duas pontas de tentáculo seguram a carta em p (de frente para +Y: quem lê é o polvo)"""
    h = w * 640 / 900; T = {}
    for i, sg in ((0, 1), (7, -1)):
        q = p + A(sg * (w * 0.5 + 0.02), 0.03, -0.02); T[i] = [(sg * 0.42, 1.30, 1.95), (sg * 1.10, 0.75, 1.72), q + A(sg * 0.42, 0.30, -0.22), q + A(sg * 0.10, 0.06, -0.02), q - A(sg * 0.05, 0.02, -0.03)]
    s.placa(img, p, w, h, M=giro(180), rot=ty); return T


@cena
def i6(s):
    t = s.t; ot, eu = s.f("carta1"), s.f("carta1", "eu"); co = eu - 0.35
    if t < co:                                                   # ele abre a carta pequenininha
        s.trav(((-0.82, -3.85, 2.00), (0.02, 0.6, 2.36), 53), ((-0.70, -3.55, 2.02), (0.02, 0.6, 2.38), 52)); q = vai(t, 0.0, 0.35); p = A(0.02, -0.22, 1.42 + 0.34 * q); T = le_carta(s, p, 0.52, img="carta_verso"); s.otavio(e=ke(t, (0, ("duvida", dict(pitch=-12, gy=-0.6))), (ot + 0.1, ("pasmo", dict(pitch=-12, gy=-0.6)), 0.25)), tent=T); return
    v = t - co; u = vai(v, 0, s.d - co); c = A(0.0, 0.15, 1.95); s.cam(c + A(0.12 - 0.10 * u, 1.34 - 0.18 * u, 0.10), c + A(0, 0, 0.01), 44); s.kw["forca"] = (0.92, 0.90, 0.92); w = 0.62; h = w * 640 / 900; s.placa("carta", c, w, h, M=giro(180)); s.brilho(c + A(0, -0.25, 0), 2.6, "#FFE2A0", 0.55)
    for i, sg in ((0, 1), (1, -1)):                              # as pontas dos tentáculos seguram o papel
        s.obj(f"ponta{i}", lambda B, sg=sg: Y.tentaculo(B, [c + A(sg * 1.05, 0.34, -0.70), c + A(sg * 0.72, 0.25, -0.42), c + A(sg * 0.43, 0.15, -0.20), c + A(sg * 0.275, 0.10, -0.13 + 0.01 * math.sin(3 * t))], (0.11, 0.085, 0.060, 0.030), linha=0.015), (0, 0, 0), k=1.0)
    s.faiscas(c + A(0, 0.1, 0), 0.45, 12, None, "#FFF0B0", 0.05, 5, 60, 0.12, 0.8)


@cena
def i7(s):
    t = s.t; to, eu, se, do = s.f("carta2"), s.f("carta2", "eu"), s.f("carta2", "sem"), s.f("carta2", "do", 0); f = eu + 0.55
    if t < se - 0.22:                                            # joga o pão, todo dia
        s.trav(((-3.05, -8.1, 1.80), (0.12, -4.4, 1.78), 48), ((-2.75, -7.7, 1.78), (0.12, -4.5, 1.78), 47)); sol_poente(s, 0.55); bd = kb(t, (0, "segura"), (f - 0.30, ((0.62, 0.40, 0.25), (0.62, 0.52, 1.05), "segura", None, None), 0.2), (f - 0.04, mv("aponta", (0, 0.05, 0.45)), 0.10), (f + 0.45, "acena", 0.25)); a = s.pessoa("nilo", (0.25, -4.45, PIER_Z), 4, ("carinho", dict(pitch=2)), "solto", bd, extra=SEDE, chao=PIER_Z)
        if t < f:
            pao_mao(s, a, 1, bd)
        else:
            w = t - f; s.obj("pao", lambda B: Y.pao(B), lanca(w, (0.60, -4.95, 2.30), (-0.5, -9.4, 0.0), 1.0, 0.7), giro(200 * w, 380 * w, 40), 0.26); respinga(s, (-0.5, -9.4), w - 1.0, 0.45)
        gaivotas(s, [((6.0, 20.0, 9.0), (-1.0, 0.1), 0.6)]); return
    v = t - se + 0.22; b = (mv("segura", (-0.06, -0.34, 0.36)), mv("segura", (0.06, -0.34, 0.36))); s.trav(((-0.95, -7.60, 2.05), (0.15, -4.45, 1.99), 42), ((-0.85, -7.35, 2.05), (0.16, -4.45, 2.01), 41)); a = s.pessoa("nilo", (0.25, -4.45, PIER_Z), -14, ke(v, (0, ("sorri", dict(pitch=-14, gy=-0.6))), (max(0.4, do - se), ("carinho", dict(pitch=-4)), 0.3)), *b, extra=SEDE, chao=PIER_Z); m = (mao_mundo(a, 1, b[1]) + mao_mundo(a, -1, b[0])) / 2 + a.M @ A(0, -0.06, 0.05); s.obj("pao", lambda B: Y.pao(B), m, a.M @ giro(0, 58, 0), 0.30); u = v - 0.25
    if 0 < u < 1.4:                                              # a casca vai embora
        s.obj("casca", lambda B: B.poe(E.Tubo([(-0.9, 0, 0.10), (-0.3, 0, -0.06), (0.3, 0, 0.06), (0.9, 0, -0.10)], [0.05, 0.10, 0.10, 0.05], 22, 10, 4).P, "#B9743A", 0.02), m + A(0.25 + 0.75 * u, -0.10, 0.10 + 1.1 * u - 2.2 * u * u), giro(200 * u, 60 * u, 90 * u), 0.15)
    s.placa("coracao", m + A(-0.52, -0.1, 0.30 + 0.22 * vai(v, do - se, do - se + 0.6)), 0.16 * mola((v - (do - se) - 0.1) / 0.25, 0.3) if v > do - se + 0.1 else 0.0001)


@cena
def i8(s):
    t = s.t; ac, er, pr = s.f("carta3", "achar"), s.f("pramim"), s.f("pramim", "pra"); w = K(t, (er - 0.35, 0.0), (pr + 0.25, 1.0)); s.cam(A(-0.35, -3.65, 2.02) * (1 - w) + A(-0.78, -3.45, 2.06) * w, A(0.02, 0.6, 2.36) * (1 - w) + A(0.14, 0.6, 2.38) * w, 52); q = vai(t, ac + 0.1, er - 0.05); p = A(0.02, -0.22, 1.76) * (1 - q) + A(0.02, 0.10, 1.62) * q; T = le_carta(s, p, 0.52 - 0.06 * q, img="carta_verso")
    s.otavio(gira=0, e=ke(t, (0, ("triste", dict(pitch=-12, gy=-0.6, agua=0.7))), (ac, ("triste", dict(pitch=-10, gy=-0.5, agua=1.0)), 0.3), (er - 0.25, ("triste", dict(pitch=0, gy=0.0, agua=1.0)), 0.3), (pr - 0.05, ("triste", dict(yaw=22, gx=0.9, gy=0.3, agua=1.0)), 0.3)), tent=T); s.brilho((2.6, -0.6, 2.6), 3.2, "#FFD27A", 0.45 * w)


def flutua(o, k, gira, t):
    """tentáculos soltos de quem saiu de trás do balcão e flutua na água"""
    o = A(*o); R = giro(gira); T = {}
    for i in range(8):
        a = math.radians(-67.5 + 45 * i); d = A(math.cos(a), math.sin(a), 0); w = 0.10 * math.sin(1.7 * t + 0.8 * i); T[i] = [o + R @ (d * 0.45 + A(0, 0, -0.62)) * k, o + R @ (d * 0.80 + A(0, 0, -1.05)) * k, o + R @ (d * (1.02 + 0.5 * w) + A(0, 0, -1.55)) * k, o + R @ (d * (0.98 + w) + A(0, 0, -2.05 + 0.6 * w)) * k]
    return T


@cena
def i9(s):
    t = s.t; m2, al, eu, vc = s.f("vezes", "dezoito", 1), s.f("vezes", "alguem"), s.f("vezes", "eu"), s.f("vezes", "voce"); X_ = 4.72; g = np.random.default_rng(12); a = K(t, (0, 0.15), (m2, 0.6), (eu, 1.0)); co = al - 0.12; v = t - co; u = vai(t, 0, co) if v < 0 else vai(v, 0, s.d - co)
    if v < 0:                                                    # a parede inteira acende; os dois olham, de lado
        s.cam(A(-2.45 + 0.35 * u, -2.42, 2.02), A(4.2, -1.10, 2.46), 56 - u)
    else:                                                        # o rosto dele, abraçado nos pães
        s.cam(A(2.05 + 0.12 * u, -5.12 + 0.20 * u, 2.25), A(3.12, -0.9, 2.66), 64 - 2 * u)
    for i in range(54):                                          # cada pão acende como uma luzinha
        y, z, f = g.uniform(-3.5, -0.25), g.uniform(0.45, 4.6), g.uniform(0, 6.28); l = vai(t, 0.1 + 0.05 * i, 0.4 + 0.05 * i); s.brilho((X_ - 0.12, y, z), 0.62, "#FFD67A", (0.35 + 0.22 * math.sin(3 * t + f)) * l)
    if v < 0:
        s.brilho((X_ - 0.5, -1.9, 2.6), 6.5, "#FFC25A", 0.38 * a)
    else:                                                        # luz colada na parede (não corta o corpo dele) + um banho dourado por cima de tudo
        s.brilho((X_ - 0.35, -1.9, 2.6), 6.5, "#FFC25A", 0.42 * a, M=giro(-90)); s.brilho(np.asarray(s.camera[0], float) + s.dir * 1.6 + s.lado * 1.30, 3.4, "#FFC25A", 0.20 * a, por_cima=True)
    s.faiscas((X_ - 0.5, -1.9, 2.6), 2.0, 26, None, "#FFF0B0", 0.09, 7, 60, 0.4, 0.9 * a)
    if v < 0:
        o = A(3.05, -0.10 - 0.15 * vai(t, 0.2, co), 2.38 + 0.03 * math.sin(1.6 * t)); T = flutua(o, KO, 42, t); s.otavio(o=o, gira=42, e=("triste", dict(agua=1.0, pitch=4)), tent=T); s.ele((3.05, -2.98, 0.02), 168, ke(t, (0, ("pasmo", dict(pitch=14))), (m2, ("carinho", dict(pitch=12)), 0.3)), "solto", kb(t, (0, "solto"), (m2, "coracao", 0.3)), chao=0.02); return
    o = A(3.05, -0.85, 2.40 + 0.03 * math.sin(1.6 * t)); gi = 26; ab = vai(t, eu - 0.35, eu + 0.45); T = flutua(o, KO, gi, t)
    for i, (dz, ey, ez) in {1: (-0.55, -1.45, -0.35), 2: (-0.45, -0.75, 0.85)}.items():                       # dois tentáculos abraçam os pães
        b = o + A(0.36, -0.10 - 0.1 * (i == 1), dz); f = A(X_ - 0.20, -0.95 + ey, 2.45 + ez); r = b + A(0.55, ey * 0.42, -0.05 + 0.35 * ez); T[i] = [b, r, (r * 0.45 + f * 0.55) * ab + (r + A(0.12, 0.05 * ey, 0.35)) * (1 - ab), f * ab + (r + A(0.05, 0.1 * ey, 0.75)) * (1 - ab)]
    s.otavio(o=o, gira=gi, e=ke(t, (co, ("triste", dict(agua=1.0, yaw=10, gx=0.5))), (eu - 0.3, ("chora", dict(yaw=6, abre=0.0)), 0.35), (vc, ("carinho", dict(agua=1.0, yaw=2)), 0.4)), tent=T)


@cena
def i10(s):
    t = s.t; na, qm, ac = s.f("perdida"), s.f("perdida", "quem"), s.f("perdida", "acha"); ra = s.f("perdida", "perdida") + 0.12; s.cam(K(t, (0, (3.05, -2.75, 1.80)), (s.d, (2.85, -2.60, 1.80))), K(t, (0, (0.10, -0.15, 2.04)), (s.d, (0.05, -0.2, 2.00))), 66); T = s.balcao(); q = vai(t, qm - 0.55, qm + 0.05); p = A(0.95, 0.10, 1.20) * (1 - q) + A(0.26, -0.72, 1.32) * q + A(0, 0, 0.03 * math.sin(3 * t)); T[0] = [(0.42, 1.30, 1.95), (1.35, 0.70, 1.75), p + A(0.62, 0.42, 0.02), p + A(0.14, 0.14, 0.10)]; pote(s, p, 0.50); c = A(-0.62, -0.62, 2.02)
    T[7] = [(-0.42, 1.30, 1.95), (-1.15, 0.65, 1.80), c + A(-0.42, 0.35, -0.12), c + A(-0.02, 0.06, -0.02)]; T[6] = [(-0.42, 1.45, 1.95), (-1.30, 0.95, 2.20), c + A(-0.30, 0.55, 0.62), c + A(0.10, 0.10, 0.20)]; r = vai(t, ra, ra + 0.22); M = giro(50); h, w = 0.40, 0.543
    if r <= 0:                                                   # a etiqueta de coisa sem dono
        s.placa("etiqueta", c + A(0.05, -0.05, 0.06), w, h, M=M, rot=3 * math.sin(4 * t))
    else:                                                        # rasga
        g = np.random.default_rng(3); v = t - ra
        for i in range(18):
            z = A(g.normal(0, 0.9), g.normal(-0.3, 0.6), g.uniform(0.4, 1.9)); s.placa("bola", c + z * v - A(0, 0, 1.5 * v * v), 0.10 * g.uniform(0.6, 1), 0.07, rot=300 * v + 40 * i, cor=("#FFF4D8", "#5A3BC4", "#E8402F")[i % 3], a=max(0, 1 - v / 1.4))
        s.brilho(c, 0.8 + 2 * v, "#FFFFFF", max(0, 0.8 - 2.5 * v), img="raios")
    s.otavio(gira=20, e=ke(t, (0, ("carinho", dict(yaw=-10, pitch=-10, agua=0.6))), (ra - 0.1, ("firme", dict(yaw=-10, pitch=-8, agua=0.4)), 0.15), (qm, ("carinho", dict(yaw=-8, pitch=-12, agua=0.6)), 0.25)), tent=T); s.ele((0.02, -1.42, 0.02), 146, ke(t, (0, ("duvida", dict(pitch=10, yaw=12))), (ra + 0.1, ("pasmo", dict(pitch=10, yaw=12)), 0.12), (qm, ("carinho", dict(pitch=6, yaw=12, agua=0.4)), 0.3)), kb(t, (0, "solto"), (qm - 0.2, "estica", 0.3)), kb(t, (0, "solto"), (qm - 0.2, "estica", 0.3)), chao=0.02)


@cena
def i11(s):
    t = s.t; vo, so, fu = s.f("fundomar", "volta"), s.f("fundomar", "so"), s.f("fundomar", "fundo"); en = vo + 0.20; q = vai(t, 0.0, en); z_ = 0.4 * vai(t, 0.2, en) - 0.4 * vai(t, so, so + 0.4) + 0.5 * vai(t, fu, fu + 0.8); s.cam((1.02 - 0.18 * z_, -0.50 - 0.18 * z_, 1.40), (-0.03, -2.25, 1.10 + 0.02 * z_), 59 - 4 * z_); s.acordado = False; b = A(*CLI) + A(0.16, 0.27, 1.15); p = A(0.72, -1.35, 0.95) * (1 - q) + b * q + A(0.10 * math.sin(7 * t) * (1 - q), 0, 0.10 * math.sin(math.pi * q)); u = t - en
    a = s.ele(A(*CLI) + A(0, 0, 0.16 * abs(math.sin(7 * u)) * (0 < u) * (t < so - 0.1)), 152, ke(t, (0, ("alegre", dict(pitch=6, abre=0.20 * vai(t, en - 0.35, en - 0.1)))), (en, dict(P9.PRENDE[0], bochecha=1.0, palp=0.5), 0.08), (en + 0.35, "rimuito", 0.15), (so - 0.05, ("pasmo", dict(gx=0.0, abre=0.0)), 0.12), (so + 0.55, ("duvida", dict(gx=0.8, gy=0.4)), 0.15), (fu - 0.1, dict(P9.PRENDE[3], bochecha=1.0, treme=1.2), 0.12)), kb(t, (0, "aberto"), (en + 0.3, "cima", 0.2), (so - 0.05, "solto", 0.2), (fu - 0.05, "bochecha", 0.12)), kb(t, (0, "aberto"), (en + 0.3, "cima", 0.2), (so - 0.05, "solto", 0.2), (fu - 0.05, "bochecha", 0.12)), chao=0.02)
    if u < 0:
        s.folego(p, 0.15 * (1 - 0.35 * q))
    else:
        s.brilho(a.o_ + A(0, 0, 0.75), 1.2 + 2.5 * u, "#FFD75A", max(0, 0.9 - 1.1 * u), img="raios", rot=60 * u); s.faiscas(a.o_ + A(0, 0, 0.8), 0.9, 22, u, "#FFE27A", 0.14, 5, 1.2)
    if t > fu:
        s.jato(lambda b_: a.o_ + A(0.05 * math.sin(30 * b_), 0.35, 1.25), t - fu, 26, 1.6, 4, (0.012, 0.035), (0, 0, 0.4), 0.25, 0.8, 1.2); s.linhas(0.30 * vai(t, fu, fu + 0.15), 0.5, 0.5)


@cena
def i12(s):
    t = s.t; pr = 0.45; pl = 1.30; s.trav(((-1.05, -5.0, 2.15), (0.05, 0.4, 2.42), 58), ((-0.90, -4.7, 2.15), (0.05, 0.4, 2.46), 58)); q = vai(t, 0.05, pr + 0.15); T = {}; z = vai(t, pl + 0.1, s.d) ** 1.5; cab = A(*POLVO) + A(0.10, -0.10, 2.05 * KO * 0.70); h0 = A(-0.95, -0.15, 1.22); hp = h0 * (1 - q) + (A(*POLVO) + A(0.02, -0.10, 1.36)) * q + A(-0.55, 0, 0.35) * math.sin(math.pi * q)
    T[7] = [(-0.42, 1.30, 1.95), (-1.45, 0.65, 1.95 + 0.5 * q), hp + A(-0.75, 0.0, -0.15 - 0.2 * q), hp + A(-0.26, 0, 0.05)] if t < pr + 0.35 else [(-0.42, 1.30, 1.95), (-1.35, 0.70, 1.90), (-1.75, 0.35, 2.60), (-1.40 + 0.16 * math.sin(9 * t), 0.2, 3.20)]; w = vai(t, pl - 0.45, pl); pz = A(0.72, -0.14, 1.42 + 0.7 * (1 - w)); T[0] = [(0.42, 1.30, 1.95), (1.30, 0.70, 1.90), pz + A(0.60, 0.35, 0.25), pz + A(0.30, 0.05, 0.10)]
    if t > pl - 0.45:
        s.placa("placa_volto", pz + A(0, -0.04, 0), 0.92, 0.56, rot=-3 + 5 * math.sin(26 * (t - pl)) * math.exp(-6 * max(0, t - pl)) * (t > pl)); s.obj("pe_placa", lambda B: B.poe(E.Tubo([(0, 0.05, -0.30), (0, 0.10, 0.05)], 0.028, 6, 10, 2).P, "#C58A52"), pz, k=1.0)
    a = s.otavio(e=ke(t, (0, ("firme", dict(agua=0.2))), (pr, ("alegre", dict(pitch=2)), 0.15), (pl, ("rimuito", dict(pitch=2)), 0.15)), tent=T, viseira=t < 0.05)
    if t < pr + 0.10:
        s.obj("quepe_ot", lambda B: Y.capitao(B, None, Q=lambda q_: np.asarray(q_, float)), hp, giro(8), 0.27)
    else:
        quepe_grande(s, a)
    s.ele((-0.62, -1.50, 0.02), 176, dict(P9.PRENDE[3], bochecha=1.0), "bochecha", "bochecha", chao=0.02)


# ---------------------------------------------------------------- o reencontro
def polvo_nada(s, o, k, t, gira=0.0, e="feliz", f=2.6, luz=None, fica={}, **kw):
    """o Otávio nadando de pé: os tentáculos abrem e fecham juntos"""
    o = A(*o); q = 0.5 + 0.5 * math.sin(f * t); T = {}; R = giro(gira)
    for i in range(8):
        a = math.radians(-90 + 22.5 + 45 * i); d = A(math.cos(a), math.sin(a), 0); r = 0.75 + 0.75 * q; T[i] = [o + R @ (d * 0.45 + A(0, 0, -0.62)) * k, o + R @ (d * (0.65 + 0.35 * q) + A(0, 0, -1.15)) * k, o + R @ (d * r + A(0, 0, -1.95 + 0.45 * q)) * k, o + R @ (d * (r * 0.80 + 0.10 * math.sin(2 * t + i)) + A(0, 0, -2.85 + 0.75 * q)) * k]
    T.update(fica); return s.otavio(o=o, gira=gira, e=e, k=k, tent=T, luz=luz, viseira=False, **kw)


@cena
def i13(s):
    t = s.t; so = s.f("sobe", "sobe"); z = -3.4 + 1.55 * t + 0.42 * t * t; s.cam(K(t, (0, (-3.6, -8.6, 2.5)), (s.d, (-2.7, -8.2, z - 0.4))) * A(1, 1, 0) + A(0, 0, z + K(t, (0, 2.4), (s.d, -1.1))), (0.05, 0.9, z + 0.35 + 0.35 * s.u), 52); s.mar(luz=0.86 + 0.18 * s.u, claro=0.9 + 0.35 * s.u); q = 0.5 + 0.5 * math.sin(3.0 * t); o = A(0, 1.3, z); k = 1.5; L = {1: [o + A(0.65, -0.2, -0.9) * 1.0, o + A(1.55, -0.55, -1.25), o + A(1.95, -0.75, -0.75), o + A(1.70, -0.95, -0.30)]}
    a = polvo_nada(s, o, k, t, 0, ke(t, (0, ("firme", dict(agua=0.2))), (so, ("feliz", dict(pitch=6)), 0.25)), 3.0, fica=L); quepe_grande(s, a, 0.40); h = o + A(1.72, -0.85, -0.22); s.ele(h, 10, dict(P9.PRENDE[3], bochecha=1.0, gy=0.5) if True else "alegre", mv("cima", (0, 0, 0.05 * math.sin(6 * t))), "solto", pernas=((0.20 + 0.1 * math.sin(5 * t), 0.1), (-0.20, 0.1)), som=0)
    s.jato(lambda b: A(-6 + 12 * ((b * 5.3) % 1), -4 + 7 * ((b * 2.9) % 1), z - 5 + 10 * ((b * 7.7) % 1)), t + 2, 150, 6, 5, (0.02, 0.10), (0, 0, -0.9), 0.4, 0.8, 3.0, 0.9, 40); s.raios(0.45 + 0.45 * s.u, "#E8FCFF", 9, 3, (-7, 7), (0, 4), z + 3.6, 17.0); fundo_peixes(s, 18, 7, (0, 2.8, z + 0.5), 1.6, (7, 2.5, 3.4), (0.3, 0.5)); s.brilho((0, 2.5, z + 5.0), 9.0, "#FFFFFF", 0.20 + 0.25 * s.u)


OT14 = A(-3.35, -5.10, 1.45); KG = 1.30                         # o Otávio adulto do lado do píer
NI14 = (-0.35, -4.55, PIER_Z); HE14 = (0.72, -4.78, PIER_Z)     # seu Nilo na ponta e o personagem na frente da placa
ABERTA = ((2.65, -11.2, 2.35), (-1.60, -4.6, 2.22), 48)          # câmera que mostra os três


def borda(s, o=OT14, k=KG, t=0.0, mais={}):
    """tentáculos apoiados na beirada do píer e os outros dentro d'água"""
    o = A(*o); T = {}
    for i in range(8):
        a = math.radians(-67.5 + 45 * i); d = A(math.cos(a), math.sin(a), 0); w = 0.08 * math.sin(1.4 * t + i); T[i] = [o + (d * 0.45 + A(0, 0, -0.62)) * k, o + (d * 0.95 + A(0, 0, -0.92)) * k, o + (d * 1.35 + A(0, 0, -1.12 + w)) * k, o + (d * 1.70 + A(0, 0, -1.30)) * k]
    T[1] = [o + A(0.30, -0.48, -0.88) * k, o + A(0.88, -0.52, -1.02) * k, A(-1.85, -5.50, PIER_Z - 0.05), A(-1.38, -5.14, PIER_Z + 0.20), A(-0.86, -4.98 + 0.04 * math.sin(2 * t), PIER_Z + 0.07)]; T[2] = [o + A(0.40, 0.3, -0.85) * k, o + A(0.92, 0.80, -0.90) * k, A(-1.85, -3.75, PIER_Z + 0.30), A(-1.30, -3.45, PIER_Z + 0.12), A(-0.95, -3.30, PIER_Z + 0.07)]; T.update(mais); return T


def gigante(s, e, t, o=OT14, k=KG, gira=58, mais={}, quepe=True, espuma=1.0, **kw):
    o = A(*o) + A(0, 0, 0.05 * math.sin(1.3 * t)); a = s.otavio(o=o, gira=gira, e=e, k=k, tent=borda(s, o, k, t, mais), viseira=False, **kw); quepe_grande(s, a, 0.40) if quepe else None
    for i in range(3):
        u = (s.T * 0.5 + i / 3) % 1.0; s.anel((o[0], o[1], 0.03), 1.55 + 0.9 * u, 0.07, 0.8 * espuma * (1 - u), "#FFFFFF", 34)
    return a


@cena
def i14(s):
    t = s.t; ot, vc, en = s.f("vcresceu"), s.f("vcresceu", "voce"), s.f("encolheu", "encolheu"); eo = s.f("encolheu"); sb = vai(t, -0.25, 0.70); w = K(t, (0.35, 0.0), (vc + 0.2, 1.0)); s.cam(A(2.75, -11.8, 1.60) * (1 - w) + A(*ABERTA[0]) * w, A(-1.65, -4.6, 2.42) * (1 - w) + A(*ABERTA[1]) * w, ABERTA[2] + 2 - 2 * w); sol_poente(s, 1.02); o = A(*OT14) - A(0, 0, 3.2 * (1 - sb)); n = en + 0.1
    gigante(s, ke(t, (0, ("firme", dict())), (0.45, ("triste", dict(agua=0.7, pitch=-6, yaw=8)), 0.3), (eo - 0.1, ("carinho", dict(agua=0.8, pitch=-6, yaw=8)), 0.25), (n, ("rimuito", dict(pitch=-4)), 0.25)), t, o); s.pessoa("nilo", NI14, -58, ke(t, (0, ("pasmo", dict(pitch=20))), (ot, ("chora", dict(pitch=18, abre=0.0)), 0.3), (n + 0.1, ("chorafeliz", dict(pitch=14)), 0.25)), kb(t, (0, "guarda"), (vc, "coracao", 0.3)), kb(t, (0, "guarda"), (vc + 0.2, "aberto", 0.3)), extra=SEDE, chao=PIER_Z); s.ele(HE14, -44, ke(t, (0, ("alegre", dict(pitch=12))), (vc, ("carinho", dict(pitch=10)), 0.3), (n + 0.2, ("rimuito", dict(pitch=6)), 0.2)), "solto", kb(t, (0, "cima"), (0.9, "solto", 0.3)), chao=PIER_Z)
    if t < 1.5:                                                  # a água escorre dele
        g = np.random.default_rng(8)
        for i in range(60):
            z = A(g.normal(0, 1.5), g.normal(-0.6, 1.2), g.uniform(0.5, 4.5)); u = t + 0.1 * g.random(); q = A(OT14[0], OT14[1], 0.6 + 1.6 * g.random()) + z * u - A(0, 0, 4.9 * u * u)
            if q[2] > 0:
                s.placa("bola", q, 0.12 * g.uniform(0.4, 1), cor="#FFF1E4", a=0.95)
        s.mar(pulo=(OT14[0], OT14[1], t, 1.5))


@cena
def i15(s):
    t = s.t; de = s.f("demora"); ab = vai(t, -0.2, de + 0.15); s.trav(((2.10, -10.3, 2.22), (-1.72, -4.6, 2.12), 53), ((1.85, -9.9, 2.20), (-1.72, -4.6, 2.12), 53)); sol_poente(s, 1.05); w = 0.02 * math.sin(2 * t); p = A(*NI14); x0, y0 = p[0], p[1]; z = PIER_Z + 0.86; o = A(*OT14)
    L = [o + A(0.30, -0.50, -0.88) * KG, A(-2.10, -5.98, 0.50), A(-1.42, -5.66, 1.12), A(-0.86, -5.24, z - 0.10), A(x0 - 0.10, y0 - 0.40 + w, z - 0.02), A(x0 + 0.36, y0 - 0.22 + 0.10 * (1 - ab), z + 0.02), A(x0 + 0.42 * ab + 0.5 * (1 - ab), y0 + 0.18, z + 0.05), A(x0 + 0.05 + 0.6 * (1 - ab), y0 + 0.35, z + 0.10), A(x0 - 0.30 * ab + 0.7 * (1 - ab), y0 + 0.18, z + 0.16)]; s.obj("tent_f", lambda B: Y.tentaculo(B, L, (0.26, 0.17, 0.125, 0.05), 0, 90), (0, 0, 0), k=1.0)
    s.pessoa("nilo", p, -50, ke(t, (0, ("chora", dict(yaw=8, abre=0.0))), (de + 0.2, ("chora", dict(yaw=12, palp=0.9, abre=0.0)), 0.3)), "abraco", "abraco", extra=SEDE, chao=PIER_Z); a = s.otavio(o=o, gira=58, k=KG, e=ke(t, (0, ("carinho", dict(agua=0.9, pitch=-6, yaw=8))), (de + 0.6, ("carinho", dict(agua=1.0, pitch=-6, yaw=8, palp=0.6)), 0.4)), tent={i: q for i, q in borda(s, o, KG, t).items() if i != 1}, sem=(1,), viseira=False); quepe_grande(s, a, 0.40); s.ele(HE14, -44, ("carinho", dict(pitch=8, agua=0.4)), "coracao", "coracao", chao=PIER_Z)


@cena
def i16(s):
    t = s.t; po, ca = s.f("pontinha", "pontinha"), s.f("pontinha", "cabe"); s.trav(((-0.60, -8.45, 2.15), (-0.55, -4.6, 1.98), 45), ((-0.55, -8.10, 2.12), (-0.53, -4.6, 2.00), 44)); sol_poente(s, 1.08); b = (mv("segura", (-0.12, -0.38, 0.02)), mv("segura", (0.12, -0.38, 0.02))); a = s.pessoa("nilo", (-0.38, -4.55, PIER_Z), -6, ke(t, (0, ("sorri", dict(pitch=-12, gy=-0.5))), (ca, ("chorafeliz", dict(pitch=-8)), 0.3)), *b, extra=SEDE, chao=PIER_Z); m = (mao_mundo(a, 1, b[1]) + mao_mundo(a, -1, b[0])) / 2 + A(0, -0.02, 0.04)
    s.obj("chapeu_v", lambda B: Y.capitao(B, None, Q=lambda q: (np.asarray(q, float) @ giro(180, 0, 180).T) + A(0, 0, 0.62)), m, giro(0), 0.30); q = vai(t, po - 0.1, ca + 0.15); f = m + A(-0.02 - 0.16 * (1 - q), -0.02, 0.14 + 0.20 * (1 - q)); e_ = 0.08 * math.sin(3 * t) * (1 - q)
    L = [m + A(-3.3, -0.5, -1.10), m + A(-2.3, -0.45, -0.55), m + A(-1.35, -0.35, 0.02), m + A(-0.80, -0.22, 0.30 + 0.06 * (1 - q)), f + A(-0.36, -0.08, 0.26), f + A(-0.08 + e_, -0.02, 0.17), f + A(0.0, 0, 0.0)]; L = [q_ + A(0, -0.10, 0) for q_ in L]; s.obj("tent_f", lambda B: Y.tentaculo(B, L, (0.36, 0.23, 0.13, 0.045), 0, 90), (0, 0, 0), k=1.0); u = t - ca - 0.10
    if u > 0:
        s.brilho(m + A(0, 0, 0.2), 1.1 * mola(u / 0.25, 0.2), "#FFE9A8", 0.7 * math.exp(-0.7 * u), img="raios", rot=30 * u); s.faiscas(m + A(0, 0, 0.3), 0.55, 18, u, "#FFF0B0", 0.10, 4, 1.4); s.placa("coracao", m + A(0.55, -0.1, 0.30 + 0.22 * u), 0.17 * mola(u / 0.25, 0.3) * max(0, 1 - u / 2.2))


@cena
def i17(s):
    t = s.t; gu, ue, vc = s.f("guardei"), s.f("porquenao"), s.f("semcomp"); ri = s.f("semcomp", "comprovante") + 0.55; o = A(*OT14)
    if t < ue - 0.10:                                            # ele conta
        s.cam((0.70, -9.45, 2.30), (-2.35, -4.9, 2.16), 59)
    elif t < vc - 0.10:                                          # seu Nilo não entende
        s.cam((-0.75, -8.6, 2.15), (0.12, -4.6, 1.92), 50)
    else:                                                        # o comprovante, e a risada
        v = vai(t, ri - 0.1, ri + 0.6); s.cam(A(0.70, -9.35, 2.30) * (1 - v) + A(*ABERTA[0]) * v, A(-2.35, -4.9, 2.18) * (1 - v) + A(*ABERTA[1]) * v, 59 - 11 * v)
    sol_poente(s, 1.10); mo = {} if not (gu - 0.1 < t < ue) else {2: [o + A(0.40, 0.3, -0.85) * KG, o + A(0.95, 0.55, -0.85) * KG, A(-1.72, -4.35, 1.40), A(-1.62, -4.52, 2.18 + 0.06 * math.sin(6 * t))]}
    if vc - 0.05 < t < ri + 0.3:
        mo = {2: [o + A(0.40, 0.3, -0.85) * KG, o + A(0.95, 0.55, -0.85) * KG, A(-1.72, -4.38, 1.50), A(-1.60 + 0.10 * math.sin(14 * t), -4.55, 2.42)]}
    r = 0.06 * abs(math.sin(11 * t)) * (t > ri); gigante(s, ke(t, (0, ("carinho", dict(agua=0.5, pitch=-6, yaw=8))), (vc - 0.05, ("bravo", dict(pitch=-4, sorri=0.0, yaw=8)), 0.12), (ri, ("rimuito", dict()), 0.15)), t, o + A(0, 0, r), mais=mo); s.pessoa("nilo", NI14, -52 + 40 * (ue - 0.1 < t < vc - 0.1), ke(t, (0, ("carinho", dict(pitch=14, agua=0.4))), (ue - 0.05, ("duvida", dict(pitch=10, yaw=-14)), 0.12), (vc + 0.3, ("pasmo", dict(pitch=14)), 0.12), (ri, "rimuito", 0.15)), kb(t, (0, "solto"), (ue, "ombros", 0.2), (vc, "solto", 0.2), (ri, "barriga", 0.2)), kb(t, (0, "solto"), (ue, "ombros", 0.2), (vc, "solto", 0.2), (ri, "cima", 0.2)), extra=SEDE, chao=PIER_Z, sobe=r); s.ele(HE14, -44 + 20 * (ue - 0.1 < t < vc - 0.1), ke(t, (0, ("sorri", dict(pitch=10))), (vc + 0.4, "pasmo", 0.12), (ri, "rimuito", 0.12)), kb(t, (0, "solto"), (ri, "cima", 0.2)), kb(t, (0, "solto"), (ri, "barriga", 0.2)), chao=PIER_Z, sobe=r * 1.4)


@cena
def i18(s):
    t = s.t; s.trav(((-0.35, 1.7, 2.25), (-0.90, -9.0, 1.72), 50), ((-0.45, 2.9, 2.60), (-0.85, -9.0, 1.82), 50)); sol_poente(s, 1.02 + 0.55 * vai(t, 0, s.d), k=1.6, az=0.5); lz = (0.52, 0.44, 0.52); lp = (0.72, 0.60, 0.64); s.kw["forca"] = (0.86 - 0.12 * s.u, 0.80 - 0.12 * s.u, 0.86 - 0.08 * s.u); o = A(-3.15, -6.9, 1.50); M = {2: [o + A(0.40, 0.3, -0.60) * KG, o + A(1.05, 0.75, -0.55) * KG, A(-1.60, -4.55, 1.25), A(-1.10, -4.18, 1.13), A(-0.38, -4.05, 1.10 + 0.02 * math.sin(2 * t)), A(0.28, -4.14, 1.10), A(0.46, -4.52, 1.08)]}
    a = s.otavio(o=o, gira=-24, k=KG, e=("feliz", dict()), tent=borda(s, o, KG, t, M), viseira=False, luz=lz); quepe_grande(s, a, 0.40); s.pessoa("nilo", (-0.76, -4.70, 0.578), 4, "feliz", "solto", "solto", pernas=PENDURADO(1.60, t * 1.4), extra=SEDE, chao=PIER_Z, som=0.5, luz=lp); s.ele((-0.02, -4.70, 0.578), -6, ("feliz", dict()), "solto", "solto", pernas=PENDURADO(1.60, t * 1.7 + 1), chao=PIER_Z, som=0.5, luz=lp); gaivotas(s, [((9.0, -34.0, 9.0), (-1.1, 0.1), 0.7), ((11.5, -36.0, 10.2), (-1.1, 0.1), 0.6), ((7.5, -38.0, 10.8), (-1.1, 0.1), 0.55)])
