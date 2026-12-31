"""EP09, gancho, título e capítulo 1: hoje de manhã na vila."""
from base9 import *


# ---------------------------------------------------------------- gancho
@cena
def g1(s):
    t = s.t; li = s.f("chama", "liga"); s.acordado = True; s.trav(((-0.35, -1.25, 3.05), (0.05, 4.2, 3.42), 54), ((-0.20, -0.75, 3.12), (0.05, 4.2, 3.42), 54)); z = 2.02 + 0.03 * math.sin(2 * t); olho_gigante(s, 1.0, K(t, (0, -0.35), (li, -0.35), (li + 0.4, -0.15)), -0.42, 0.42 + 0.05 * math.sin(3 * t))
    e = ke(t, (0, ("susto", dict(gx=0.7, yaw=26, treme=1.0))), (0.55, ("medo", dict(gx=-0.5, yaw=-22, treme=1.0)), 0.18), (li - 0.10, ("pasmo", dict(yaw=10, pitch=-10, gx=0.35, gy=-0.6)), 0.18), (li + 0.62, ("arrasado", dict(yaw=0, pitch=2, gx=0, gy=0, agua=0.7, treme=0.6)), 0.22)); q = K(t, (li - 0.35, 0), (li + 0.05, 1)); v = K(t, (li + 0.45, 0), (li + 0.75, 1))
    s.ele((-0.55, 2.2, z), 8 - 6 * v, e, kb(t, (0, "bochecha"), (0.5, "boca", 0.25), (li, "bochecha", 0.3)), kb(t, (0, "bochecha"), (li - 0.35, "mostra", 0.3)), pernas=boiando(t, 4.4, 0.32), som=0, luz=(1.0, 0.93, 1.02))
    if q > 0.01:
        p = A(-0.55 + 0.50, 2.2 - 0.36, z + 0.62 + 0.56 * q); M = giro(6 - 6 * v, 6 * math.sin(3 * t) * (1 - v), 180 * 0); s.obj("cel", lambda B: E.celular(B, (0, 0, 0)), p, M, 0.34); s.placa("sem_sinal", p + M @ A(0, -0.030, 0), 0.185, 0.37, M=M, luz=True); s.brilho(p, 0.9, "#9FC4FF", 0.25 * v)
    abismo(s, 0.6); s.jato(lambda b: A(-0.55, 1.9, z + 1.18), t - 0.2, 20, 2.6, 97, (0.012, 0.04), (0, -0.2, 0), 0.25, 1.0, 1.6, 0.9, 20); s.escuro(K(t, (0, 0.9), (0.22, 0)), (2, 4, 18))


@cena
def g2(s):
    t = s.t; fi, su = s.f("fica", "ate"), s.f("fica", "surpreender"); s.acordado = t < 0.4; s.trav(((-0.15, 0.10, 3.12), (-0.32, 2.4, 3.18), 50), ((-0.20, 0.35, 3.14), (-0.34, 2.4, 3.20), 50)); z = 2.0 + 0.03 * math.sin(2 * t + 1); pis = (1 - 0.95 * pulso(t, 1.5, 0.26)) * (1 - 0.95 * pulso(t, su - 0.1, 0.26)); olho_gigante(s, pis, K(t, (0, -0.15), (0.6, -0.05)), -0.40, 0.42)
    s.ele((-0.45, 2.2, z), 2, ke(t, (0, ("pasmo", dict(yaw=0))), (0.35, ("carinho", dict(sa_e=16, sa_d=16, agua=0.6, abre=0.0)), 0.2), (fi, ("firme", dict(pitch=-3)), 0.2), (su - 0.2, ("susto", dict(yaw=22, gx=0.7)), 0.2)), kb(t, (0, "ombros"), (0.35, "reza", 0.25), (su - 0.25, "bochecha", 0.2)), kb(t, (0, "ombros"), (0.35, "reza", 0.25), (fi, "aponta", 0.22), (su - 0.25, "bochecha", 0.2)), pernas=boiando(t, 4.0, 0.3), som=0, luz=(1.0, 0.93, 1.02)); abismo(s, 0.6)
    s.jato(lambda b: A(-0.45, 1.9, z + 1.18), t, 14, 3.0, 98, (0.012, 0.036), (0, -0.1, 0), 0.25, 1.0, 1.6, 0.9, 20); s.escuro(K(t, (s.d - 0.25, 0), (s.d - 0.02, 1.0)), (2, 4, 18))


@cena
def tit(s):
    t = s.t; s.trav(((0.4, -9.6, 2.2), (0.1, 0, 2.9), 52), ((0.2, -8.7, 2.5), (0.1, 0, 3.0), 52)); recife(s, 1.0, True, 1.3); fundo_peixes(s, 22, 5, (0.2, 1.5, 2.5), 1.3, (5.0, 2.6, 1.7), (0.26, 0.44)); n = 14; L = []
    for i in range(n):
        a = -1.1 * t + i * 2 * math.pi / n; r = 2.9; L.append((A(0.1 + r * 1.28 * math.cos(a), -1.2, 2.95 + r * 0.60 * math.sin(a)), (math.sin(a) * 1.28, 0.05, -0.60 * math.cos(a)), 0.36 + 0.06 * (i % 3), NOMES[i % 5]))
    s.peixes(L, "roda", 6.0); s.jato(lambda b: A(-3.2 + 6.4 * ((b * 7.31) % 1), -2.6, 0.2), t + 0.5, 150, 3.2, 5, (0.02, 0.11), (0, 0, 0), 0.5, 2.0, 2.6); p = 1 + 0.018 * math.sin(3.2 * t); fim = 1 - passo(t, s.d - 0.30, s.d - 0.05)
    for n_, x, y, e_, q, r_ in (("tit1", 0.5, 0.215, 0.80, 0.10, -1.5), ("tit2", 0.468, 0.455, 1.0, 0.32, -2), ("tit3", 0.5, 0.735, 0.92, 0.56, 1.5), ("tit4", 0.845, 0.445, 0.98, 0.86, 10)):
        s.letra(n_, x, y + 0.006 * math.sin(2.6 * t + q * 9), e_ * 0.98 * p * mola((t - q) / 0.24, 0.24), min(1, max(0, (t - q) * 9)) * fim, r_ + 1.4 * math.sin(2.1 * t + q * 5))
    s.clarao(K(t, (0, 0.95), (0.25, 0)), (206, 248, 255)); s.clarao(K(t, (s.d - 0.16, 0), (s.d - 0.01, 0.9)), (206, 248, 255))


# ---------------------------------------------------------------- volta o filme
@cena
def a1(s):
    t = s.t; s.cam((0, -2, 1), (0, 0, 1), 40); v = s.f("filme") - 0.08; n = 107
    if t < v:
        s.volta(n - 9, 0.0, 1.0 + 0.03 * t); s.escuro(0.18)
    else:
        u = (t - v) / max(0.1, s.d - v); s.volta((n - 9) * (1 - u ** 1.15), 1.0, 1.02); s.letra("volta", 0.5, 0.13, 0.95 * mola((t - v) / 0.2, 0.2), min(1, (t - v) * 9), 0)
    s.clarao(0.5 * (1 - (t - v) / 0.12) if 0 < t - v < 0.12 else 0)


@cena
def a2(s):
    t = s.t; se = s.f("filme", "sequinho"); p, g, pe, be, bd, L = andando(s, (0, (1.3, -0.5)), (se - 0.15, (3.55, -1.05)), (99, (3.56, -1.05))); s.trav(((6.7, -3.35, 1.05), (2.6, -0.4, 1.05), 50), ((6.35, -3.30, 1.20), (3.5, -0.8, 0.98), 48)); q = vai(t, se - 0.15, se + 0.15)
    s.ele((*p, 0), g * (1 - q) + 42 * q, ke(t, (0, ("alegre", dict(pitch=5))), (0.8, ("feliz", dict(pitch=8, rol=5)), 0.2), (se - 0.1, ("feliz", dict(pitch=-4)), 0.2)), mistura_b(be, mv("barriga", (0, 0, 0.45 + 0.10 * math.sin(16 * t))), q), mistura_b(bd, mv("barriga", (0.1, 0, 0.30 - 0.10 * math.sin(16 * t))), q), pernas=pe, sobe=0.03 * abs(math.sin(L * 5)))
    gaivotas(s, [((-6.0, 6.0, 5.2), (1.6, 0.3), 0.40), ((-9.0, 9.0, 6.4), (1.5, 0.1), 0.40)]); s.letreiro("hoje", t - 0.12, 0.5, 0.115, 0.86); s.clarao(K(t, (0, 0.95), (0.25, 0)))


@cena
def a3(s):
    t = s.t; b, h = s.f("bomdia"), s.f("bomdia", "senhor"); s.trav(((-5.75, -3.45, 1.38), (-8.1, 1.4, 1.16), 55), ((-5.55, -3.20, 1.40), (-7.8, 1.4, 1.10), 53)); p, g, pe, be, bd, L = andando(s, (0, (-11.6, -0.75)), (h + 0.4, (-8.35, -0.45)), (99, (-8.34, -0.45))); w = vai(t, h, h + 0.3)
    s.ele((*p, 0), g * (1 - w) + 128 * w, ke(t, (0, "sorri"), (b, ("feliz", dict(pitch=5)), 0.2), (h, ("alegre", dict(yaw=-10)), 0.2)), be, mistura_b(bd, mv("acena", (0.12 * math.sin(15 * t), 0, 0)), w), pernas=pe)
    s.pessoa("padeiro", (-7.05, 1.35, 0), rumo((-7.05, 1.35), p) * 0.7, ke(t, (0, "sorri"), (h - 0.35, ("alegre", dict(abre=0.12)), 0.2)), "cintura", kb(t, (0, "cintura"), (h - 0.30, mv("acena", (0.13 * math.sin(13 * t), 0, 0.04)), 0.25)))
    s.pessoa("vizinha", (-12.6, 1.6, 0), 30, "feliz", "solto", mv("acena", (0.12 * math.sin(12 * t + 1), 0, 0))); gaivotas(s, [((-14.0, 8.0, 6.2), (1.6, 0.1), 0.40)])


@cena
def a4(s):
    t = s.t; s.trav(((0.45, -3.55, 1.40), (-1.85, 1.4, 1.02), 48), ((0.30, -3.30, 1.42), (-1.70, 1.4, 1.02), 47)); p, g, pe, be, bd, L = andando(s, (-0.3, (-3.3, -0.35)), (s.d + 0.2, (-1.75, -0.45))); w = vai(t, 0.25, 0.5)
    s.ele((*p, 0), g * (1 - 0.30 * w) + 0.30 * w * 165, ("alegre", dict(yaw=16 * w)), be, mistura_b(bd, mv("acena", (0.12 * math.sin(15 * t), 0, 0)), w), pernas=pe); s.pessoa("flora", (-0.95, 1.25, 0), -22, ("calmo", dict(boca_c=-0.25, boca_w=0.09, palp=0.10)), "solto", mv("acena", (0.10 * math.sin(11 * t), 0, 0)), chao=0)


@cena
def a5(s):
    t = s.t; ga = s.f("bomdia", "gato"); s.trav(((0.95, -2.75, 1.50), (0.80, 3.5, 1.22), 45), ((1.02, -2.30, 1.55), (0.85, 3.5, 1.26), 45)); p, g, pe, be, bd, L = andando(s, (-0.2, (-0.85, 1.7)), (0.75, (0.05, 1.75)), (99, (0.06, 1.75))); w = vai(t, 0.45, 0.8)
    s.ele((*p, 0), g * (1 - w) + 148 * w, ("alegre", dict(pitch=9)), be, mistura_b(bd, mv("cima", (0.12 * math.sin(15 * t), 0, -0.1)), w), pernas=pe)
    s.bicho("gato", (1.45, 3.48, 1.59), -18, ke(t, (0, "sono"), (ga - 0.2, ("feliz", dict(pitch=4)), 0.2), (ga + 0.55, ("alegre", dict(abre=0.12)), 0.1), (ga + 0.95, "feliz", 0.2)), chao=1.59, senta=1.0, rabo=math.sin(5 * t))


@cena
def a6(s):
    t = s.t; pe, z = pula_num_pe(t, 2.45, 0.30); x = 9.7 - 1.15 * t; de = s.f("tonico", "desde"); q = vai(t, de - 0.1, de + 0.5); s.cam((x - 1.75 + 0.2 * q, -3.05 + 0.25 * q, 1.18 - 0.32 * q), (x - 0.02, 0.4, 0.98 - 0.06 * q), 50); u = (t * 2.45) % 1
    s.pessoa("tonico", (x, 0.35, z * KA), -58, ke(t, (0, ("esforco", dict(palp=0.0, olho=1.0))), (0.7, ("alegre", dict(pitch=2)), 0.2), (de, ("sem_graca", dict(pitch=-8, gy=-0.6)), 0.25)), mv("aberto", (0.05, 0, 0.30 * math.sin(6.28 * u))), mv("aberto", (0.05, 0, 0.30 * math.sin(6.28 * u + 0.5))), pernas=pe, chao=0, tomba=4 * math.sin(6.28 * u))
    s.ele((x + 1.95, 1.55, 0), -88, ("duvida", dict(yaw=10)), "solto", kb(t, (0, "solto"), (0.8, "queixo", 0.3)))


# ---------------------------------------------------------------- 1998: o chinelo
@cena
def a7(s):
    t = s.t; ch = s.f("noventa", "noventa") + 0.20; s.trav(((3.7, -9.2, 1.75), (-0.35, -5.1, 1.42), 47), ((3.35, -8.7, 1.70), (-0.35, -5.2, 1.36), 47)); v = t - ch; q = (-2.05, -6.35); d = 0.72; foi = v > 0
    if foi:
        pe, z = pula_num_pe(max(0, v - 0.25), 2.2, 0.22 * (v > 0.25))
    else:
        k = vai(t, ch - 0.45, ch - 0.18) * 0.5; pe, z = (dict(j=(-0.40, -0.10 - 0.7 * vai(t, ch - 0.12, ch), 1.0), p=(-0.40, 0.9 * k - 1.9 * vai(t, ch - 0.14, ch), 0.25 + 0.5 * k + 0.6 * vai(t, ch - 0.14, ch)), a=-20), (0, 0)), 0
    s.pessoa("tonico_a", (0.05, -4.25, PIER_Z + z * KA), 24, ke(t, (0, "rimuito"), (ch + 0.12, "pasmo", 0.1), (ch + d + 0.25, "arrasado", 0.2)), kb(t, (0, mv("cima", (0.1 * math.sin(12 * t), 0, 0))), (ch + 0.25, "aberto", 0.2), (ch + d + 0.2, "boca", 0.25)), kb(t, (0, mv("vitoria", (0.1 * math.sin(12 * t), 0, 0))), (ch + 0.25, "aberto", 0.2)), pernas=pe, ficha="tonico" if foi else "tonico2", chao=PIER_Z, k=KA)
    if foi and v < d:
        p = lanca(v, (-0.10, -4.95, 1.25), (*q, 0.0), d, 0.85); s.mundo("chinelo", lambda B: Y.chinelo(B, lambda x: np.asarray(x, float) @ giro(300 * v, 520 * v, 90 * v).T * 0.34 + p), 3.5)
    respinga(s, q, v - d, 0.42); s.grito("plop", (*q, 0.0), v - d - 0.02, 0.50, -6, 0.8, 0.02, -0.20); gaivotas(s, [((-7.4, 9.0, 5.6), (1.7, 0.1), 0.50)]); s.tinta("#F2C48A", 0.88); s.letreiro("ano98", t - 0.10, 0.20, 0.15, 0.95, -3); s.clarao(K(t, (0, 0.9), (0.22, 0)), (255, 244, 214))


# ---------------------------------------------------------------- a dentadura da dona Flora
@cena
def a8(s):
    t = s.t; v = s.f("flora", "desde") - 0.05; w = t - v; s.trav(((2.95, -0.25, 1.55), (2.66, -4.8, 1.10), 45), ((2.85, -0.75, 1.48), (2.60, -4.8, 1.12), 45)); fora = w > 0; ri = 0.5 + 0.5 * math.sin(20 * t); o = A(2.20, -3.95, 0)
    e = ke(t, (0, ("rimuito", dict(abre=0.24 + 0.05 * ri, pitch=10 + 5 * ri))), (v, ("susto", dict(abre=0.20, pitch=4)), 0.06), (v + 0.95, ("pasmo", dict(abre=0.0, boca_w=0.07, boca_c=-0.6, yaw=18, gx=0.6)), 0.12), (v + 1.7, ("triste", dict(boca_w=0.08, agua=0.6, pitch=-4)), 0.25)); e["banguela"] = 1.0 if fora else 0.0
    ex_ = (lambda a, C, Kb: (a.parte("cabeca"), Y.dentes(a, Kb, abre=0.10 + 0.05 * ri))) if not fora else None
    s.pessoa("flora", o, 176, e, kb(t, (0, mv("barriga", (0, 0, 0.05 * ri))), (v + 0.05, "aberto", 0.12), (v + 1.5, "solto", 0.3)), kb(t, (0, mv("barriga", (0.05, 0, 0.10 - 0.05 * ri))), (v + 0.05, "aberto", 0.12), (v + 1.5, "coracao", 0.3)), inclina=-0.10 * (not fora) * ri, extra=ex_)
    if fora and w < 1.35:
        p = lanca(w, (2.20, -3.72, 1.42), (-1.7, -24.0, 0.2), 1.35, 3.6); s.mundo("dentadura", lambda B: Y.dentadura(B, lambda x: np.asarray(x, float) @ (giro(180 + 260 * w, 420 * w, 60 * w)).T * (0.20 + 0.55 * w) + p, 14 + 16 * math.sin(30 * w)), 3.0)
    s.letreiro("plop", w - 1.32, 0.63, 0.40, 0.34, 6, 0.7); s.ele((3.22, -4.02, 0), 192, ke(t, (0, ("ri", dict(yaw=-18))), (v + 0.05, ("pasmo", dict(yaw=-30, pitch=12)), 0.1)), kb(t, (0, "solto"), (v + 0.1, "bochecha", 0.15)), kb(t, (0, "barriga"), (v + 0.1, "bochecha", 0.15)))


PATO = lambda s: (lambda a, C, Kb: Y.boia_pato(a, lambda p: np.asarray(p, float) * A(1.32, 1.32, 1.18) + A(0, 0, 1.72), t=s.T))


# ---------------------------------------------------------------- o único que não sabe nadar
@cena
def a9(s):
    t = s.t; o = s.f("unico", "que"); s.trav(((-2.30, 0.15, 1.45), (-3.15, 7.6, 0.62), 45), ((-2.55, 0.85, 1.42), (-3.2, 7.6, 0.66), 43)); X0, Y0 = -3.3, 7.55; g = praia_z(X0, Y0); on = 0.5 + 0.5 * math.sin(2.4 * t); re = pulso(t, o + 0.10, 0.6)
    s.ele((X0, Y0 + 0.32 * re, g + 0.05 + 0.10 * abs(math.sin(9 * t)) * re), 0, ke(t, (0, ("sem_graca", dict(gx=0))), (o, ("medo", dict(gy=-0.6, pitch=-12)), 0.15), (o + 0.9, ("sem_graca", dict(pitch=-3)), 0.2)), kb(t, (0, "solto"), (o, "guarda", 0.15), (o + 0.9, "ombros", 0.2)), kb(t, (0, "acena"), (o, "guarda", 0.15), (o + 0.9, "ombros", 0.2)), pernas=((0.05, 0), (0.05, 0.42 * re)), extra=PATO(s), chao=g)
    for n, x, y, gi, f in (("amigo", -4.15, 4.35, 150, 0.0), ("menina", -1.72, 4.45, 205, 1.7), ("c1", -5.35, 5.2, 120, 3.0)):
        z = mar9.alto("mar_pier", x, y, s.T + T0) - 0.72 + 0.03 * math.sin(3 * t + f); b = mv("cima", (0.16 * math.sin(8 * t + f), 0, 0.10 * math.sin(16 * t + f))); s.pessoa(n, (x, y, z), gi, "rimuito" if f < 2 else "feliz", b, b, som=0); agua_de_pe(s, (x, y), 0.9, 0.30)
    if t > o + 0.95:
        s.letra("riso1", 0.24, 0.30, 0.42 * mola((t - o - 0.95) / 0.2, 0.2), 0.9, -8)


@cena
def a10(s):
    t = s.t; x, y = -8.05, 12.0; g = praia_z(x, y); s.trav(((-9.25, 7.05, 1.40), (-8.0, 12.0, 1.50), 47), ((-9.05, 7.35, 1.42), (-8.0, 12.0, 1.50), 46)); s.obj("chuveiro", lambda B: Y.chuveiro(B, t, 2.45), (x, y + 0.42, g), k=1.0); so = math.sin(9 * t)
    s.ele((x, y, g + 0.05), 6, ("feliz", dict(pitch=9, rol=7 * math.sin(4 * t), abre=0.10, boca_c=0.8)), mv("cima", (-0.42, -0.25, -0.12 + 0.10 * so)), mv("cima", (-0.42, -0.25, -0.12 - 0.10 * so)), extra=PATO(s), chao=g, sobe=0.04 * abs(so), incl=(0, 3 * math.sin(4 * t)))
    s.mundo("agua", lambda B: Y.agua_chuveiro(B, (x, y - 0.05, g + 2.28), t, 46, 1.9), 3.0); r = np.random.default_rng(3)
    for i in range(16):                                          # espuma de sabonete
        z = r.random(5); s.placa("bolha", (x + (z[0] - 0.5) * 1.3 + 0.05 * math.sin(3 * t + i), y - 0.45 + 0.6 * z[1], g + 0.4 + (z[2] * 2.2 + 0.55 * t) % 2.2), 0.05 + 0.10 * z[3])


# ---------------------------------------------------------------- o pão com queijo das cinco
def sol_poente(s, h=0.0, a=1.0, k=1.0, az=None):
    """disco do sol bem longe, no rumo da luz; h = quanto já baixou (0 = alto, 1 = metade dentro do mar)"""
    d = uni(A(0.40, -0.88, 0)) if az is None else A(math.sin(math.radians(az)), -math.cos(math.radians(az)), 0); s.mar(sol=(d[0], d[1], 0.25)) if az is not None else None; p = d * 118 + A(0, 0, 11.5 * (1 - h) - 0.4); s.brilho(p + d * 6, 62 * k, "#FF9A5A", 0.42 * a); s.brilho(p + d * 4, 34 * k, "#FFC86A", 0.55 * a); s.placa("sol", p, 11.0 * k, a=a, luz=True)


def pao_mao(s, a, lado, b, k=0.24, M=None, nome="pao"):
    """o pão com queijo na mão"""
    m = mao_mundo(a, lado, b) + a.M @ A(0, -0.09, 0.03); s.obj(nome, lambda B: Y.pao(B), m, giro(20, 40, 0) if M is None else M, k); return m


@cena
def a11(s):
    t = s.t; ci, jo = s.f("nilo", "cinco"), s.f("nilo", "joga"); p, g, pe, be, bd, L = andando(s, (0, (0.05, 1.6)), (jo - 0.2, (0.0, -4.05)), (99, (0.0, -4.06)), nome="nilo"); s.trav(((-3.9, -8.6, 1.95), (0.0, -1.6, 1.45), 47), ((-2.6, -8.1, 1.75), (0.05, -4.2, 1.55), 45)); sol_poente(s, 0.0); bd = mistura_b(bd, "segura", 1.0) if t < jo - 0.1 else kb(t, (jo - 0.1, "segura"), (jo, mv("mostra", (0.1, 0, 0.35)), 0.3))
    a = s.pessoa("nilo", (*p, PIER_Z), g, ke(t, (0, "calmo"), (jo - 0.2, ("carinho", dict(pitch=2)), 0.3)), be, bd, pernas=pe, extra=SEDE, chao=PIER_Z); pao_mao(s, a, 1, bd); gaivotas(s, [((-7.4, 9.0, 5.6), (1.4, 0.1), 0.50), ((5.0, 12.0, 6.4), (-1.3, 0.2), 0.46)]); s.hora(5, t - ci + 0.1, 0.115)


@cena
def a12(s):
    t = s.t; f = s.f("apetite") + 0.34; w = t - f; d = 0.95; q = (0.95, -9.3); s.trav(((5.7, -7.5, 1.85), (0.35, -6.45, 1.52), 50), ((5.6, -7.7, 1.75), (0.35, -6.75, 1.40), 50)); sol_poente(s, 0.0); bd = kb(t, (0, mv("mostra", (0.1, 0, 0.35))), (f - 0.32, ((0.62, 0.40, 0.25), (0.62, 0.52, 1.05), "segura", None, None), 0.18), (f - 0.06, mv("aponta", (0, 0.05, 0.45)), 0.10), (f + 0.6, "acena", 0.3))
    a = s.pessoa("nilo", (-0.08, -4.64, PIER_Z), 12, ke(t, (0, "carinho"), (f - 0.3, ("alegre", dict(pitch=4)), 0.15), (f + d, ("carinho", dict(pitch=-3)), 0.3)), kb(t, (0, "solto"), (f - 0.1, "aberto", 0.2), (f + 0.6, "solto", 0.3)), bd, extra=SEDE, chao=PIER_Z, inclina=0.10 * pulso(t, f - 0.15, 0.5))
    if w < 0:
        pao_mao(s, a, 1, bd)
    elif w < d:
        p = lanca(w, (0.30, -5.35, 2.30), (*q, 0), d, 0.55); s.obj("pao", lambda B: Y.pao(B), p, giro(200 * w, 380 * w, 40), 0.26)
    respinga(s, q, w - d, 0.45); s.grito("plop", (*q, 0.0), w - d - 0.02, 0.50, -5, 0.8, 0.02, -0.17); gaivotas(s, [((-9.0, 6.0, 4.6), (1.4, -0.1), 0.50)])


@cena
def a13(s):
    t = s.t; to, q = s.f("doido", "todo"), s.f("doido", "doidinho"); s.trav(((0.15, -5.55, 1.90), (0.0, -1.2, 1.80), 51), ((0.05, -5.30, 1.92), (0.0, -1.2, 1.82), 50)); w = lambda i: vai(t, to - 0.30 + 0.12 * i, to + 0.10 + 0.12 * i)
    for i, (n, x, y, g) in enumerate((("tonico", -0.82, -1.25, 8), ("flora", 0.02, -0.85, 0), ("padeiro", 0.84, -1.30, -8))):
        b = mistura_b(D.pose(("cintura", "solto", "solto")[i]), mv("ombros", (0, 0, 0.10 + 0.05 * math.sin(4 * t + i))), w(i)); pe, z = ((pula_num_pe(t, 1.6, 0.10)) if i == 0 else (None, 0)); e = ke(t, (0, ("duvida", dict(yaw=(18, 0, -18)[i], gx=(0.6, 0, -0.6)[i]))), (to - 0.2 + 0.12 * i, ("sem_graca", dict(yaw=(-14, 6, 14)[i] * 0.6, rol=(-7, 5, 8)[i], gx=0)), 0.2)); s.pessoa(n, (x, y, PIER_Z + z * KA), g, e, b, b, pernas=pe, chao=PIER_Z)
    s.letreiro("interrogas", t - 0.25, 0.5, 0.075, 0.50, 3 * math.sin(3 * t))


# ---------------------------------------------------------------- a vara
VARA_ = lambda s, m, d=(-0.42, -1.00, 1.02), c=0.06: s.mundo("vara", lambda B: X.vara(B, m, m + A(*d), None, c), 4.0)


@cena
def a14(s):
    t = s.t; u = s.f("vara", "usa"); s.trav(((-2.05, -8.5, 1.95), (0.16, -3.7, 1.68), 45), ((-1.80, -8.1, 1.93), (0.14, -3.7, 1.68), 44)); d_ = kb(t, (0, "segura"), (u - 0.05, "mostra", 0.3)); a = s.pessoa("nilo", (-0.46, -3.75, PIER_Z), 58, ke(t, (0, ("alegre", dict(yaw=-14))), (u, ("feliz", dict(yaw=-10)), 0.2)), kb(t, (0, "acena"), (0.5, "cintura", 0.3)), d_, extra=SEDE, chao=PIER_Z)
    r = vai(t, u + 0.35, u + 0.75); s.ele((0.66, -3.72, PIER_Z), -38, ke(t, (0, ("alegre", dict(yaw=12, abre=0.0))), (u, ("pasmo", dict(yaw=12, gy=-0.2)), 0.15), (u + 0.5, ("feliz", dict(yaw=10)), 0.2)), kb(t, (0, "solto"), (u + 0.05, "mostra", 0.35)), kb(t, (0, "bochecha"), (u + 0.05, "mostra", 0.35), (u + 1.0, "vitoria", 0.3)), extra=PATO(s), chao=PIER_Z)
    m = mao_mundo(a, 1, d_); VARA_(s, m + A(0.05, 0, 0.0) * r, (0.32, 0.25, 1.35), 0.02); gaivotas(s, [((-7.4, 9.0, 5.6), (1.5, 0.1), 0.50)])


@cena
def a15(s):
    t = s.t; tu, gu = s.f("cuidado", "tudo"), s.f("cuidado", "guarda"); q = vai(t, tu - 0.3, gu); s.cam(K(t, (0, (-1.25, -7.6, 2.0)), (tu, (-1.10, -7.25, 2.05)), (gu + 0.5, (-0.80, -6.65, 2.12))), K(t, (0, (0.05, -3.75, 1.86)), (gu + 0.5, (0.0, -3.75, 1.98))), 42); s.kw["forca"] = (1 - 0.34 * q, 1 - 0.30 * q, 1 - 0.14 * q); s.luz = A(1 - 0.22 * q, 1 - 0.18 * q, 1.0)
    s.pessoa("nilo", (-0.62, -3.75, PIER_Z), 30, ke(t, (0, ("firme", dict(yaw=4))), (tu - 0.1, ("medo", dict(treme=0, sa_e=6, sa_d=6, yaw=-4, olho=1.12, boca_w=0.12)), 0.3), (gu - 0.1, ("firme", dict(olho=1.1, palp=0.0, yaw=0)), 0.3)), kb(t, (0, "cintura"), (tu, "solto", 0.3)), kb(t, (0, "apontacima"), (tu, mv("aponta", (0.45, 0, -0.55)), 0.4), (gu - 0.2, "queixo", 0.35)), extra=SEDE, chao=PIER_Z, inclina=0.05 * q)
    s.ele((0.72, -3.35, PIER_Z), -40, ke(t, (0, ("sorri", dict(yaw=12))), (tu, ("pasmo", dict(yaw=20, abre=0.0)), 0.2), (gu, ("medo", dict(yaw=26, gx=0.7, pitch=-10)), 0.2)), kb(t, (0, "segura"), (gu, "bochecha", 0.25)), kb(t, (0, "segura"), (gu, "bochecha", 0.25)), extra=PATO(s), chao=PIER_Z, luz=A(1 - 0.22 * q, 1 - 0.18 * q, 1.0)); s.escuro(0.14 * q, (10, 20, 60))


@cena
def a16(s):
    t = s.t; pu, vo = s.f("puxa", "puxa"), s.f("puxa", "voa") - 0.05; s.acordado = True; q = vai(t, pu, pu + 0.25); w = t - vo; s.cam(K(t, (0, (-1.9, -9.6, 1.35)), (vo, (-1.55, -9.0, 1.15)), (vo + 0.6, (-1.55, -9.0, 1.15))), K(t, (0, (0.0, -4.8, 1.45)), (vo, (-0.05, -5.0, 1.50)), (vo + 0.45, (-0.25, -6.4, 2.35))), 47, 0, 1 + 2.4 * q)
    fl = 0.16 * math.sin(30 * t); be, bd = kb(t, (0, mv("segura", (0.02, -0.16, 0.10))), (pu, "estica", 0.12)), kb(t, (0, mv("segura", (0.10, 0.10, -0.10))), (pu, mv("estica", (0.05, 0.14, -0.12)), 0.12))
    e = ke(t, (0, ("sorri", dict(gy=-0.3, pitch=-4))), (pu, ("susto", dict(olho=1.2, abre=0.06)), 0.08), (vo, ("susto", dict(olho=1.32, abre=0.40, redonda=0.5, boca_w=0.20, sy_e=1.1, sy_d=1.1)), 0.08)); b0 = A(-0.95, -6.9, 0.0)
    if w < 0:
        a = s.ele((0.05 + 0.012 * math.sin(88 * t) * q, -4.70 - 0.14 * q, 0.578), 0, e, be, bd, pernas=PENDURADO(1.6, 2.4 * t + 7 * t * q), chao=PIER_Z, incl=(-14 * q, 0), piv=(0, 0, 1.45), som=0.45); m = mao_mundo(a, -1, be); s.mundo("vara", lambda B: X.vara(B, m, m + A(-0.30, -1.05, 1.02 - 0.65 * q), b0 + A(0, 0, 0.02 - 0.5 * q), 0.08 + 0.62 * q, True), 4.0)
    else:
        c = A(0.05, -4.84, 1.31) + A(-0.95 * w, -3.6 * w, 3.7 * w - 2.0 * w * w); inc = (-20 - 62 * vai(w, 0, 0.4), 18 * w); a = s.ele(c - A(0, 0, MEIO), 0, dict(ex(e), **olha(0, inc, 0, -6)), mv(be, (0, 0, 0.15 + fl * 0.4)), mv(bd, (0, 0, 0.15 - fl * 0.4)), pernas=boiando(t, 26, 0.6), incl=inc, piv=(0, 0, 2.6), som=0); m = mao_mundo(a, -1, be); s.mundo("vara", lambda B: X.vara(B, m, m + A(-0.25, -1.25, -0.30), b0 + A(-0.8 * w, -5 * w, -0.4), 0.2, True), 4.0); s.linhas(0.5 * vai(w, 0, 0.1), 0.45, 0.4)
    s.mar(pulo=(*b0[:2], max(0, 0.35 * (t - pu)), 0.55 * (t > pu))); g = max(0.0, t - pu - 0.1); s.obj("pousada" if g <= 0 else "gaivota_foge", (lambda B: X.pousada(B, s.T)) if g <= 0 else (lambda B: X.gaivota(B, 22 * g)), POSTE + A(0.75, 0.9, 1.35) * g * 1.7 + A(0, 0, 0.12 * (g > 0)), giro(-30 if g <= 0 else 140, 18 * (g > 0)), 0.36)


@cena
def a17(s):
    t = s.t; de, na = s.f("lembra", "detalhe"), s.f("naosabe"); cai = s.ff("naosabe") + 0.12; w = max(0.0, t - cai); s.acordado = t > na; s.cam(K(t, (0, (1.55, -11.2, 2.35)), (de, (0.85, -10.9, 2.75)), (na, (0.15, -10.05, 2.95)), (cai + 0.1, (0.15, -10.05, 2.95))), K(t, (0, (-0.35, -7.5, 2.72)), (0.5, (-0.32, -7.5, 2.95)), (na, (-0.30, -7.5, 3.06)), (cai + 0.10, (-0.30, -7.5, 3.02)), (cai + 0.62, (-0.30, -7.6, 1.45))), 46); g = K(t, (0, 0.0), (0.2, 1.0))
    z = 2.72 + 0.02 * math.sin(3 * t) - 7.0 * w * w; inc = (K(t, (0, -62), (0.5, -8), (na, 0)), K(t, (0, 14), (0.5, 0))); T_ = min(s.T, 1e9)
    if z > -0.9:
        s.ele(A(-0.30, -7.5, z) - A(0, 0, MEIO) + A(0, 0, 0.0), 6, ke(t, (0, ("susto", dict(olho=1.3, abre=0.2))), (0.35, ("pasmo", dict(abre=0.0, yaw=-22, gy=-0.6, pitch=-14)), 0.2), (de - 0.4, ("pensa", dict(yaw=10)), 0.25), (na - 0.05, ("sem_graca", dict(gx=0, yaw=0, abre=0.0)), 0.15), (cai - 0.10, ("susto", dict(olho=1.34, pitch=6)), 0.08)), kb(t, (0, "aberto"), (0.45, "cintura", 0.3), (na, "solto", 0.3), (cai - 0.1, "cima", 0.12)), kb(t, (0, "aberto"), (0.45, "queixo", 0.3), (na, "acena", 0.25), (cai - 0.1, "cima", 0.12)), pernas=boiando(0.4 if t < na else t, 3.0, 0.22), incl=inc, piv=(0, 0, 2.6), som=0, extra=None)
    r = np.random.default_rng(8)                                 # o mundo parou: gotas penduradas no ar
    for i in range(22):
        q = r.random(4); s.placa("bola", (-2.2 + 4.2 * q[0], -8.2 + 2.2 * q[1], 0.5 + 2.4 * q[2] - 9 * w * w), 0.035 + 0.05 * q[3], cor="#E9FBFF", a=0.95)
    s.obj("gaivota_parada", lambda B: X.gaivota(B, 0.9), (1.25, -6.6, 3.45), giro(70, 4, 8), 0.42); s.mar(t=T0 + D.FALA["lembra"][0] + 0.15 * t); u = t - cai - math.sqrt(2.75 / 7.0)
    if u > 0:
        s.mar(t=T0 + D.FALA["lembra"][0] + 0.15 * cai + u, pulo=(-0.30, -7.5, u, 1.0)); s.obj("coroa", lambda B: X.coroa(B, u), (-0.30, -7.5, 0), k=0.95); gotas(s, (-0.30, -7.5, 0.05), u); s.letreiro("splash", u, 0.5, 0.24, 0.72, -5)
    if de - 0.2 < t < na:
        s.letra("interroga", 0.62, 0.17, 0.40 * mola((t - de + 0.2) / 0.2, 0.2), 1, 8 * math.sin(4 * t))


# ---------------------------------------------------------------- o fôlego vai embora
FOLEGO0 = lambda z: A(0.12, -4.95, z + 1.18)


@cena
def a18(s):
    t = s.t; bo = s.f("folego", "vai"); gr = s.f("folego", "grande"); z = K(t, (0, 2.75), (0.5, 2.15)) + 0.03 * math.sin(2 * t); s.acordado = True; s.trav(((0.95, -8.15, 3.15), (0.10, -4.7, 3.10), 46), ((0.65, -7.55, 3.18), (0.05, -4.7, 3.14), 46)); r = K(t, (bo, 0.02), (bo + 0.55, 0.15), (gr + 0.1, 0.30)); solta = vai(t, bo + 0.45, bo + 1.0)
    e = ke(t, (0, dict(P9.PRENDE[2], treme=1.0)), (bo - 0.04, dict(olho=1.12, abre=0.16, redonda=1.0, boca_w=0.10, sy_e=0.7, sy_d=0.7, bochecha=0.5, gy=-0.4), 0.10), (bo + 0.75, ("pasmo", dict(gx=0.0, gy=-0.25, olho=1.18, abre=0.05)), 0.2), (gr, ("susto", dict(gy=-0.2, abre=0.08)), 0.2)); s.ele((0.12, -4.6, z), 0, e, kb(t, (0, "guarda"), (bo, "aberto", 0.3), (gr, "bochecha", 0.3)), kb(t, (0, "guarda"), (bo, "aberto", 0.3), (gr, "bochecha", 0.3)), pernas=boiando(t, 4.4, 0.32), som=0, extra=vinco)
    recife(s); fundo_peixes(s, 12)
    if t > bo - 0.02:
        s.folego(FOLEGO0(z) + A(-0.10 * solta, -0.05 - r - 0.20 * solta, 0.02 - 0.10 * solta + 0.02 * math.sin(3 * t)), r)
    s.jato(lambda b: A(0.12, -4.95, z + 1.2), t - 0.1, 26, 0.9, 41, (0.012, 0.04), (0.1, -0.2, 0), 0.3, 1.1, 1.6); s.jato(lambda b: A(0.12, -4.6, 3.6 - 1.5 * b), t + 0.05, 70, 0.4, 42, (0.02, 0.10), (0, 0, -0.1), 0.9, 1.9, 1.7); s.clarao(K(t, (0, 0.9), (0.16, 0)), (206, 248, 255))


@cena
def a19(s):
    t = s.t; es, de = s.f("desce", "essa"), s.f("desce", "desceu"); q = K(t, (es, 0.0), (de + 0.1, 0.35), (s.d, 2.55)); z = 2.12 + 0.03 * math.sin(2 * t); s.acordado = t > es - 0.1; b = A(0.02 + 0.16 * math.sin(3.2 * q), -5.42 - 0.25 * q, z + 1.05 - q); s.cam(K(t, (0, (1.75, -8.9, 3.0)), (es, (1.70, -9.1, 2.9)), (de + 0.5, (1.75, -10.4, 2.35))), K(t, (0, (0.05, -4.8, 3.20)), (es, (0.05, -4.8, 3.02)), (de + 0.5, (0.02, -4.9, 2.28))), 50)
    e = ke(t, (0, ("pasmo", dict(pitch=16, gy=0.7, abre=0.0))), (es - 0.15, ("duvida", dict(pitch=0, gy=-0.3)), 0.2), (de - 0.05, ("susto", dict(pitch=-20, gy=-0.9)), 0.12)); s.ele((0.12, -4.6, z - 0.10 * vai(t, de, s.d)), 2, e, kb(t, (0, "aberto"), (0.2, "apontacima", 0.3), (es, "bochecha", 0.25), (de, mv("aponta", (0.1, 0.1, -0.75)), 0.2)), kb(t, (0, "aberto"), (es, "bochecha", 0.25), (de, mv("aponta", (0.05, 0.1, -0.65)), 0.2)), pernas=boiando(t, 4.0 + 3 * (t > de), 0.32), som=0); recife(s); s.folego(b, 0.30)
    for i in range(16):                                          # as bolhas normais sobem
        g = acaso("sobe", i); p = A(-0.9 + 2.1 * acaso("x", i), -4.9 - 0.8 * g, 2.4 + (1.6 * t + 4 * g) % 4.4); s.placa("bolha", p, 0.06 + 0.16 * acaso("r", i))
    g = np.random.default_rng(3); L = [(A(1.15 * se + 0.10 * math.sin(2 * t + i), -5.3 - 0.2 * i, 2.35 - 0.62 * i + 0.05 * math.sin(3 * t + i)), (-se, -0.15, -0.55 * vai(t, de, s.d)), 0.36, NOMES[i]) for i, se in enumerate((-1, 1, -1, 1))]; s.peixes(L, "olham", 3.4)
    s.letra("seta", 0.80, 0.30 - 0.05 * ((t * 1.3) % 1), 0.42, 0.9 * (1 - vai(t, es - 0.2, es)) * vai(t, 0.3, 0.45)); x_, y_ = s.tela(b); s.letra("seta", x_ / s.P.W + 0.085, y_ / s.P.H + 0.02 + 0.04 * ((t * 1.6) % 1), 0.42, 0.95 * vai(t, de - 0.05, de + 0.1), 180)
