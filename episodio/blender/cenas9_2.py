"""EP09, capítulo 2: o lado bom de respirar água (o fiscal Beto, a prova, a cidade dos peixes e o elevador-baleia)."""
from base9 import *
R0 = A(-0.62, -4.45, 1.72); B0 = A(0.92, -4.65, 3.05)                    # onde ele e o Beto conversam no recife


def dupla(s, cam=None, alvo=None, forca=1.0):
    recife(s, forca); fundo_peixes(s, 14)


# ---------------------------------------------------------------- respira... água!
@cena
def b1(s):
    t = s.t; re, ag, so, fu = s.f("respira", "respira"), s.f("respira", "agua"), s.f("sopa", "tem"), s.f("sopa", "funciona"); s.trav(((0.75, -8.35, 3.05), (0.05, -4.6, 2.86), 46), ((0.35, -7.75, 3.10), (0.05, -4.6, 2.92), 45)); z = 1.86 + 0.03 * math.sin(2 * t); p = A(0.05, -4.6, z); dupla(s); mast = 0.5 + 0.5 * math.sin(13 * t); m = vai(t, so, so + 0.3) * (1 - vai(t, fu - 0.35, fu - 0.1))
    e = ke(t, (0, dict(P9.PRENDE[3], treme=1.0) if len(P9.PRENDE) > 3 else "medo"), (re - 0.12, dict(olho=1.2, abre=0.30, redonda=1.0, boca_w=0.12, sy_e=0.9, sy_d=0.9, pitch=8), 0.10), (ag - 0.10, ("pasmo", dict(abre=0.03, olho=1.2)), 0.12), (ag + 0.35, ("alegre", dict(abre=0.12)), 0.15), (so - 0.05, ("duvida", dict(gy=0.6)), 0.2), (fu - 0.2, ("feliz", dict(pitch=6)), 0.18)); e["abre"] = e["abre"] + 0.05 * mast * m; e["boca_x"] = e.get("boca_x", 0) + 0.05 * math.sin(6 * t) * m
    s.ele(p, 0, e, kb(t, (0, "bochecha"), (re, "aberto", 0.15), (ag + 0.2, mv("cima", (0, 0, 0.06 * math.sin(9 * t))), 0.2), (so, "cintura", 0.3), (fu - 0.15, "vitoria", 0.2)), kb(t, (0, "bochecha"), (re, "aberto", 0.15), (ag + 0.2, mv("cima", (0, 0, -0.06 * math.sin(9 * t))), 0.2), (so, "queixo", 0.3), (fu - 0.15, "vitoria", 0.2)), pernas=boiando(t, 3.6, 0.28), som=0)
    c = p + A(0, -0.35, 1.18); g = np.random.default_rng(4)
    for i in range(22):                                          # a água entrando pela boca
        u = (t - (re - 0.10 + 0.55 * g.random())) / 0.45; v = uni(A(g.normal(0, 1), -0.9 - 0.6 * g.random(), g.normal(0, 0.8))); r = 0.95 * (1 - max(0, u)) ** 1.4
        if 0 < u < 1:
            s.placa("bolha", c + v * r, 0.03 + 0.035 * g.random(), a=min(1, 4 * u) * 0.8)


# ---------------------------------------------------------------- o fiscal
@cena
def b2(s):
    t = s.t; ca, cd = s.f("careca", "ei"), s.f("careca", "cade"); q = vai(t, 0.02, 0.38); s.cam(K(t, (0, (0.40, -8.6, 3.0)), (ca + 0.2, (0.25, -8.15, 2.98))), (0.16, -4.5, 2.78), 45, 0, 1 + 1.4 * pulso(t, 0.10, 0.45)); dupla(s); p = K(t, (0, (4.6, -4.9, 3.6)), (0.36, tuple(B0))); ap = t < ca - 0.05; z = 0.03 * math.sin(2 * t)
    s.beto(p, -28, ke(t, (0, ("bravo", dict(boca_w=0.07, abre=0.05, bochecha=0.6))), (ca - 0.05, ("bravo", dict()), 0.12), (cd, ("firme", dict(sy_d=0.4)), 0.2)), 0.34, infla=0.30 * pulso(t, 0.05, ca), pitch=8 * pulso(t, ca, 0.5))
    s.ele(R0 + A(0, 0, z), 24, ke(t, (0, ("susto", dict(yaw=14))), (ca + 0.1, ("pasmo", dict(yaw=12)), 0.2), (cd + 0.3, ("sem_graca", dict(yaw=6)), 0.25)), kb(t, (0, "bochecha"), (cd + 0.2, "ombros", 0.25)), kb(t, (0, "bochecha"), (cd + 0.2, mv("cima", (-0.36, -0.10, -0.20)), 0.25)), pernas=boiando(t, 3.4, 0.28), som=0); s.grito("priii", B0 + A(0.05, 0, 0.30), t - 0.14, 0.62, 6, max(0.45, ca - 0.10), 0.0, -0.16); s.jato(lambda b: B0 + A(-0.32, -0.1, 0.05), t - 0.12, 26, 0.36, 7, (0.012, 0.05), (-1.4, 0, 0.1), 0.35, 0.9, 1.2)


@cena
def b3(s):
    t = s.t; le, mu = s.f("beto", "ele"), s.f("beto", "trabalho"); s.trav(((1.55, -7.35, 3.20), (0.62, -4.6, 3.02), 44), ((1.05, -7.20, 3.16), (0.52, -4.6, 3.00), 43)); dupla(s); x = K(t, (0, -1.9), (le, -0.70), (mu - 0.1, 0.10)); f = A(x, -4.95, 2.90 + 0.03 * math.sin(4 * t)); volta = False
    s.beto(A(1.10, -4.65, 3.05) + A(-0.16 * vai(t, mu - 0.15, mu), 0, 0), K(t, (0, 8), (le, -40), (mu, -62), (mu + 0.55, 4)), ke(t, (0, ("firme", dict(pitch=6))), (le, ("bravo", dict(palp=0.35)), 0.2), (mu + 0.5, ("malandro", dict(pitch=5)), 0.2)), 0.36, infla=0.12); s.peixes([(f, (-1 if volta else 1, 0.05, 0), 0.46, "amarelo")], "multado", 3.4)
    if t > mu - 0.02:
        s.placa("multa", f + A(0.02, -0.10, 0.02), 0.52 * mola((t - mu + 0.02) / 0.15, 0.3), rot=-8, a=1.0); s.faiscas(f, 0.5, 12, t - mu, "#FFFFFF", 0.12, dura=0.7)


@cena
def b4(s):
    t = s.t; pr = s.f("prova", "prova"); s.trav(((-1.55, -7.75, 3.0), (0.22, -4.5, 2.86), 44), ((-1.25, -7.35, 3.0), (0.25, -4.5, 2.90), 43)); dupla(s); i = K(t, (0, 0.05), (pr - 0.18, 0.12), (pr + 0.08, 0.95), (s.d, 0.80)); s.beto(B0 + A(0.05, 0, 0.05), -36, ke(t, (0, ("firme", dict())), (pr - 0.1, ("bravo", dict(abre=0.10)), 0.1)), 0.33, infla=i, rol=3 * math.sin(26 * t) * (pr < t < pr + 0.4))
    s.ele(R0 + A(-0.10 * vai(t, pr, pr + 0.15), 0, 0.03 * math.sin(2 * t)), 34, ke(t, (0, ("duvida", dict(yaw=8))), (pr - 0.05, ("medo", dict(yaw=10, pitch=-4)), 0.12)), kb(t, (0, "ombros"), (pr, "guarda", 0.15)), kb(t, (0, "ombros"), (pr, "guarda", 0.15)), pernas=boiando(t, 3.4 + 5 * (t > pr), 0.28), som=0)


# ---------------------------------------------------------------- prova 1: cara de peixe
def labios(t):
    """beiço de peixe em volta da boca"""
    def f(a, C, Kb):
        q = 0.5 + 0.5 * math.sin(9 * t); an = np.linspace(0, 2 * np.pi, 25); p, n = Kb.em(0.150 * np.cos(an), -0.60 + (0.105 + 0.055 * q) * np.sin(an), np.full(25, 0.03)); a.poe(E.Tubo(p, 0.062, 40, 12, 0, n).P, "#FF9DB4", 0.012)
    return f


def cara_peixe(t):
    q = 0.5 + 0.5 * math.sin(9 * t); return dict(olho=1.26, boca_w=0.072 + 0.018 * q, abre=0.07 + 0.09 * q, redonda=1.0, sy_e=0.7, sy_d=0.7, boca_c=-0.1, bochecha=-0.35, gx=0.0, gy=0.0)


@cena
def b5(s):
    t = s.t; c = s.f("prova1", "cara") - 0.08; fim = s.ff("prova1"); s.cam(K(t, (0, (0.15, -8.35, 2.95)), (c, (0.10, -8.0, 2.95)), (c + 0.35, (0.0, -7.85, 2.80))), K(t, (0, (0.12, -4.5, 2.78)), (c, (0.10, -4.5, 2.78)), (c + 0.35, (0.0, -4.5, 2.58))), 45); dupla(s); w = t - c; bate = 16 * math.sin(15 * t)
    e = ke(t, (0, ("firme", dict(yaw=8))), (c, cara_peixe(t), 0.10)); s.ele((0.0, -4.45, 1.62 + 0.03 * math.sin(2 * t)), 0, dict(ex("neutro"), **{k: v for k, v in e.items()}), kb(t, (0, "cintura"), (c, mv("concha", (0.05 * math.sin(15 * t), 0, 0)), 0.15)), kb(t, (0, "cintura"), (c, mv("concha", (0.05 * math.sin(15 * t), 0, 0)), 0.15)), pernas=boiando(t, 3.4, 0.28), som=0, extra=labios(t) if t > c else None)
    if t < c + 0.3:
        s.beto(A(1.05, -4.7, 3.05), -20, "firme", 0.32)
    else:
        s.beto(A(1.12, -4.3, 3.00), -30, ke(t, (0, "pensa"), (fim + 0.7, "feliz", 0.2)), 0.24)
    for i, (x, tipo, n) in enumerate(((-0.74, "rosa", "nota10"), (0.0, "azul", "nota9"), (0.74, "laranja", "nota10"))):
        u = t - fim - 0.12 - 0.16 * i; z = 2.20 - 0.75 * (1 - vai(t, c + 0.3 + 0.1 * i, c + 0.6 + 0.1 * i)); q = A(x * 0.93, -5.55, z + 0.02 * math.sin(4 * t + i)); s.peixes([(q, ((1, -0.35, 0.05), (1, -0.6, 0.05), (-1, -0.35, 0.05))[i], 0.44, tipo)], f"juiz{i}", 3.2, 0.006)
        if u > 0:
            s.placa(n, q + A(0, 0.02, 0.33 * mola(u / 0.2, 0.3)), 0.32, rot=(6, 0, -6)[i])
    s.grito("blub", (0.80, -4.45, 3.30), w - 0.25, 0.46, 8, 0.9, 0.02, -0.03); s.jato(lambda b: A(0, -4.80, 2.78), w, 24, 1.6, 9, (0.02, 0.055), (0, -0.3, 0), 0.2, 0.8, 1.5)


# ---------------------------------------------------------------- prova 2: cardume
@cena
def b6(s):
    t = s.t; di, ou = s.f("prova2", "direita"), s.f("outra", "outra") - 0.05; tc = s.ff("outra") + 0.02; w = t - tc; s.cam(K(t, (0, (0.6, -9.9, 3.1)), (di, (0.1, -9.5, 3.0)), (tc, (0.0, -9.0, 2.95))), (0.0, -4.0, 2.85), 50, 0, 1 + 3 * pulso(t, tc, 0.5)); recife(s); g = np.random.default_rng(12); L = []
    cx = K(t, (0, -2.4), (di + 0.12, 0.0), (ou, 2.15), (tc, 0.55), reto=True); vx = 1.0 if t < ou else -1.0; hx = K(t, (0, -2.4), (di + 0.12, 0.0), (ou, -2.35), (tc, -0.40), reto=True); hv = 1.0 if t < di + 0.12 else -1.0 if t < ou else 1.0
    for i in range(16):
        a = i * 2 * math.pi / 16; q = A(0.85 * math.cos(a) * (1 + 0.35 * (i % 2)), 0.5 * math.sin(a * 2), 0.62 * math.sin(a) * (1 + 0.45 * (i % 2))); d = A(vx, 0.05, 0.05 * math.sin(3 * t + i)); p = A(cx, -4.2, 2.95) + q
        if w > 0:                                                # trombada: cada um para um lado
            v = uni(A(q[0] + 0.4, -0.5 + g.random(), q[2])) * (2.6 + 1.6 * g.random()); p = p + v * (1 - math.exp(-2.2 * w)) * 0.75; d = A(math.cos(9 * w + i), 0.2, math.sin(9 * w + i)) if w < 0.9 else A((-1) ** i, 0, 0.1)
        L.append((p, d, 0.42 + 0.06 * (i % 3), NOMES[i % 5]))
    s.peixes(L, "cardume", 6.0); h = A(hx, -4.3, 2.95)
    if w < 0:
        s.nado(h, (hv, 0, 0.02), ke(t, (0, ("alegre", dict())), (di + 0.4, ("feliz", dict()), 0.2), (ou + 0.15, ("susto", dict()), 0.12)), v=14, olhar=(hv * 40, 4), rol=0)
    else:
        s.ele(h + A(-0.35 * (1 - math.exp(-3 * w)), 0, 0.10) - A(0, 0, MEIO), 0, ("louco", dict(gx=0.9 * math.cos(11 * t), gy=0.9 * math.sin(11 * t), rol=12 * math.sin(5 * t))), "aberto", "aberto", pernas=boiando(t, 6, 0.5), incl=(0, 40 * math.exp(-1.4 * w) * math.cos(7 * w)), piv=(0, 0, 2.6), som=0)
    s.grito("cras", (0.75, -4.4, 3.75), w, 0.85, -6, 0.7, 0.04, -0.03); s.jato(lambda b: A(0.1, -4.5, 2.95), w, 60, 0.15, 5, (0.02, 0.10), (0, 0, 0), 1.6, 1.4, 1.6); s.beto(A(2.55, -5.6, 4.05), -25, ke(t, (0, ("firme", dict(abre=0.05))), (ou - 0.2, ("bravo", dict()), 0.15), (tc, ("pasmo", dict()), 0.1)), 0.24)


# ---------------------------------------------------------------- prova 3: qual era mesmo?
@cena
def b7(s):
    t = s.t; q = s.f("qualera"); f = s.ff("prova3"); s.trav(((1.95, -8.1, 3.05), (0.18, -4.5, 2.82), 44), ((1.55, -7.5, 3.05), (0.35, -4.5, 2.90), 42)); dupla(s)
    s.beto(B0, K(t, (0, -10), (f + 0.1, 6), (q, -16)), ke(t, (0, ("firme", dict(pitch=5))), (f - 0.1, ("firme", dict(abre=0.0, sy_e=0.4, sy_d=0.4)), 0.25), (f + 0.30, ("pasmo", dict(gx=0.8, gy=0.8, abre=0.0)), 0.2), (f + 0.62, ("pensa", dict(gx=-0.8, gy=0.8, yaw=-10)), 0.2), (q, ("duvida", dict(yaw=0)), 0.15)), 0.36)
    s.ele(R0 + A(0, 0, 0.03 * math.sin(2 * t)), 30, ke(t, (0, ("alegre", dict(yaw=8, abre=0.0))), (f + 0.2, ("neutro", dict(yaw=12)), 0.2), (q - 0.1, ("duvida", dict(yaw=10)), 0.2)), kb(t, (0, "vitoria"), (f + 0.15, "guarda", 0.3), (q + 0.2, "solto", 0.3)), kb(t, (0, "vitoria"), (f + 0.15, "guarda", 0.3), (q + 0.2, "queixo", 0.3)), pernas=boiando(t, 3.4, 0.28), som=0)
    for i in range(3):                                           # os três pontinhos do silêncio
        u = t - f - 0.10 - 0.17 * i; s.placa("bola", B0 + A(-0.22 + 0.22 * i, -0.05, 0.62), 0.10 * mola(u / 0.15, 0.3), cor="#FFFFFF", a=1 - vai(t, q - 0.1, q)) if u > 0 else None
    if t > q:
        s.placa("interroga", B0 + A(0.0, -0.05, 0.66), 0.30 * mola((t - q) / 0.2, 0.3), rot=8 * math.sin(5 * t))


@cena
def b8(s):
    t = s.t; me, pa = s.f("memoria", "memoria"), s.f("passou") - 0.05; s.cam(K(t, (0, (0.85, -7.05, 3.14)), (pa, (0.82, -6.80, 3.14)), (pa + 0.2, (0.30, -8.0, 3.0))), K(t, (0, (0.90, -4.6, 3.13)), (pa, (0.90, -4.6, 3.13)), (pa + 0.2, (0.14, -4.6, 2.86))), 44); dupla(s); d = t > pa
    s.beto(B0, 0, ke(t, (0, ("neutro", dict(gx=0, olho=1.12, boca_c=0.1, abre=0.02, redonda=1.0, boca_w=0.06))), (me + 0.5, ("neutro", dict(gx=0.6, olho=1.12, boca_c=0.1, abre=0.05, redonda=1.0, boca_w=0.06)), 0.15), (pa, ("rimuito", dict()), 0.10)), 0.36 + 0.05 * pulso(t, pa, 0.3), infla=0.3 * pulso(t, pa, 0.5))
    if d:
        s.ele(R0, 26, ("rimuito", dict(yaw=6)), mv("vitoria", (0, 0, 0.06 * math.sin(12 * t))), mv("vitoria", (0, 0, -0.06 * math.sin(12 * t))), pernas=boiando(t, 6, 0.4), som=0); u = t - pa - 0.12; s.letra("carimbada", 0.5, 0.80, 0.95 * (1 + 0.9 * max(0, 1 - u / 0.10)), min(1, max(0, u * 14)), -6); s.jato(lambda b: A(0.2, -5.2, 1.5), u, 60, 0.4, 3, (0.02, 0.09), (0, 0, 0.6), 1.2, 1.6, 1.8)
    else:
        s.peixes([(A(2.4 - 1.5 * t, -5.2, 3.75), (-1, 0, 0), 0.40, "azul")], "passa", 3.0)


@cena
def b9(s):
    t = s.t; co = s.f("peixe", "carteirinha") - 0.15; q = vai(t, co, co + 0.4); s.cam(K(t, (0, (0.25, -8.2, 2.95)), (co, (0.20, -7.8, 2.92)), (co + 0.4, (0.24, -7.02, 2.90))), K(t, (0, (0.05, -4.5, 2.78)), (co, (0.05, -4.5, 2.78)), (co + 0.4, (0.20, -4.6, 2.83))), 45); dupla(s); z = 1.72 + 0.03 * math.sin(2 * t); bd = kb(t, (0, "vitoria"), (0.5, "mostra", 0.3)); a = s.ele((-0.10, -4.45, z), 6, ke(t, (0, ("rimuito", dict())), (co, ("feliz", dict(pitch=-3)), 0.2)), kb(t, (0, "vitoria"), (0.5, "cintura", 0.3)), bd, pernas=boiando(t, 3.4, 0.28), som=0); m = mao_mundo(a, 1, bd)
    if t > 0.45:
        M = giro(4, 4, -4 + 2 * math.sin(3 * t)); k = 0.62 * mola((t - 0.45) / 0.2, 0.2); s.placa("carteirinha", m + A(0.27, -0.10, 0.10), k, M=M); s.faiscas(m + A(0.27, -0.14, 0.10), 0.5, 12, None, "#FFF2B0", 0.10, 4, 60, 0.05, 0.9)
    for i in range(12):                                          # os peixes comemoram
        u = i * 2 * math.pi / 12; p = A(1.75 * math.cos(u + 0.9 * t), -3.9 + 0.3 * math.sin(3 * u), 2.75 + 1.05 * math.sin(u + 0.9 * t)); s.peixes([(p, (-math.sin(u + 0.9 * t), 0, 0.6 * math.cos(u + 0.9 * t)), 0.36, NOMES[i % 5])], f"f{i}", 5.0)


# ---------------------------------------------------------------- soco em câmera lenta no like e no inscrever-se
@cena
def b10(s):
    t = s.t; ch, tl, ti, tc = s.f("devagar", "chega"), s.f("like1", "like") + 0.10, s.f("like1", "inscreve") + 0.12, s.f("like1", "comenta") + 0.1; s.trav(((0.12, -9.35, 3.05), (0.14, -4.4, 2.62), 53), ((0.12, -8.95, 2.95), (0.14, -4.4, 2.60), 53)); recife(s, 1.0, True, 1.2); fundo_peixes(s, 14, 6, (0.2, 1.5, 3.0), 1.2, (5.0, 2.6, 1.6)); soco9(s, tl, ti, tc, (0.0, -4.6, 1.72), True, lento=s.f("devagar", "soco") - 0.35)


# ---------------------------------------------------------------- a cidade dos peixes
def transito(s, n=14, seed=4, y=(-2.6, 1.0), z=(0.7, 3.4), v=1.3):
    """peixes indo e vindo pela rua"""
    g = np.random.default_rng(seed); L = []
    for i in range(n):
        d = 1 if i % 2 else -1; x = (g.uniform(-12, 12) + d * v * (0.7 + 0.6 * g.random()) * s.T + 12) % 24 - 12; L.append((A(x, g.uniform(*y) + 0.7 * d, g.uniform(*z) + 0.05 * math.sin(3 * s.T + i)), (d, 0.03, 0.02), 0.34 + 0.16 * g.random(), NOMES[i % 5]))
    s.peixes(L, "transito", 7.0)


def onibus(s, x, y=-1.15, z=0.0):
    o = A(x, y, 0.03 * abs(math.sin(9 * s.T)) + z); s.sol["onibus"] = s.P.gira_solta(s.cen, "onibus", 0, 0, o); return o


def lotado(s, o, quem=0, e=None, eu=None, faz=None):
    """as sardinhas espremidas no teto aberto do ônibus, e ele no meio"""
    r = 0.225; P = [(-1.18, 0.18), (-0.98, -0.30), (-0.66, 0.22), (-0.46, -0.30), (0.62, -0.28), (0.52, 0.24), (1.10, 0.18), (0.98, -0.30)]; g = np.random.default_rng(6)
    for i, (x, y) in enumerate(P):
        ee = ex(("sono", "cansado", "neutro", "calmo", "sem_graca", "sono", "cansado", "alegre")[i]); ee = dict(ee, yaw=float(g.uniform(-16, 16)), t=s.T + i); ee = s.vida(f"sard{i}", ee, "sardinha" if i == 7 else f"s{i}", 0.0, 0.25); s.obj(f"sard{i}", lambda B, ee=ee, i=i: Y.sardinha(B, ee, s.T, i == 7, i), o + A(x + 0.012 * math.sin(7 * s.T + i), y, 1.98 + 0.05 * (i % 3) + 0.02 * math.sin(9 * s.T + 2 * i)), giro(float(g.uniform(-12, 12)) + (-14 if i == 7 else 0), 0, 4 * math.sin(3 * s.T + i)), r, som=0)
    return P


@cena
def b11(s):
    t = s.t; s.trav(((-9.9, -2.4, 3.3), (1.0, 0.8, 1.9), 60), ((-7.2, -2.6, 2.3), (1.0, 0.5, 1.75), 56)); transito(s, 26, 4, (-2.4, 1.6), (0.7, 4.2)); x = 1.6 - 1.05 * t; p = A(x, -1.35, 1.80 + 0.06 * math.sin(2 * t)); s.nado(p, (-1, -0.10, 0.03), ("alegre", dict(abre=0.12)), v=12, olhar=(-86 + 22 * math.sin(1.4 * t), 6)); s.beto(A(x - 0.2, -0.25, 2.25), -78, "feliz", 0.30); o = onibus(s, 5.6 - 0.35 * t, 0.75); lotado(s, o)
    s.jato(lambda b: A(-6 + 12 * ((b * 5.3) % 1), 1.5 - 3 * ((b * 2.9) % 1), 0.3), t + 2, 90, 6, 5, (0.02, 0.08), (0, 0, 0), 0.4, 1.1, 3.4, 0.9, 7.0)


@cena
def b12(s):
    t = s.t; x = -3.6 + 1.15 * t; o = onibus(s, x); s.trav(((-1.2, -5.9, 1.85), (-1.9, -0.9, 1.40), 52), ((1.4, -5.7, 1.80), (0.1, -0.9, 1.42), 52)); lotado(s, o); transito(s, 12, 8, (0.8, 1.6), (0.8, 3.2)); s.ele(o + A(0.06, -0.02, 0.62 + 0.03 * math.sin(9 * t)), 4, ke(t, (0, ("sem_graca", dict())), (s.f("onibus", "sempre") - 0.1, ("cansado", dict(yaw=-8)), 0.2)), "baixo", mv("cima", (0.05, 0, 0.05 * math.sin(4 * t))), som=0, quieto=0.4)


@cena
def b13(s):
    t = s.t; pa = s.f("passinho", "passinho"); fu = s.f("passinho", "fundo"); ap = vai(t, fu, fu + 0.35); o = onibus(s, 0.0); s.trav(((0.55, -4.45, 2.42), (0.30, -1.1, 2.06), 42), ((0.42, -4.20, 2.40), (0.28, -1.1, 2.08), 42)); transito(s, 10, 8, (0.8, 1.6), (0.8, 3.2)); lotado(s, o); tr = 0.02 * math.sin(40 * t) * ap
    s.ele(o + A(0.06 - 0.06 * ap + tr, -0.02, 0.62 + 0.05 * ap), 0, ke(t, (0, ("sem_graca", dict(gx=0.7, yaw=10))), (fu, dict(olho=1.24, palp=0.0, boca_w=0.07, abre=0.05, redonda=1.0, bochecha=0.9, sy_e=0.8, sy_d=0.8, rubor=6), 0.2)), "baixo", mv("cima", (-0.1, 0, 0.0)), som=0, quieto=0.5, incl=(0, -6 * ap)); 
    for i, (sx, y) in enumerate(((-0.33, -0.36), (0.42, -0.38))):                 # mais duas se enfiando na frente
        q = ap * (1.0 if i else 0.9); s.obj(f"mais{i}", lambda B, i=i: Y.sardinha(B, dict(ex("sono" if i else "sem_graca"), yaw=12 - 24 * i), s.T, False, 9 + i), o + A(sx * (2.1 - 1.1 * q), y, 1.50 + 0.42 * q), giro(0, 0, (10 - 20 * i) * (1 - q)), 0.21, som=0)


# ---------------------------------------------------------------- o barbeiro
CAD = A(-4.25, 3.28, 0.0)


def capa_barbeiro(a, C, Kb):
    a.poe(E.Corpo([(3.55, 0.46, 0.42, 0, 0), (3.30, 0.66, 0.60, -0.02, 0), (2.5, 1.02, 0.92, -0.10, 0), (1.55, 1.30, 1.20, -0.22, 0), (1.25, 1.36, 1.26, -0.24, 0)], 26, 56, 2.2, 4).P, "#FFF6E6"); a.poe(E.Corpo([(3.62, 0.50, 0.46, 0, 0), (3.42, 0.56, 0.52, 0, 0)], 5, 40, 2.0, 3).P, "#FF8FB4")


@cena
def b14(s):
    t = s.t; po, ff = s.f("pontinhas"), s.ff("pontinhas"); s.cam(K(t, (0, (-2.35, -1.75, 1.72)), (po - 0.1, (-2.75, -1.10, 1.78)), (ff + 0.05, (-2.95, -0.75, 1.80)), (ff + 0.35, (-3.45, 0.55, 2.02))), K(t, (0, (-4.05, 3.2, 1.42)), (ff + 0.05, (-3.95, 3.2, 1.52)), (ff + 0.35, (-4.05, 3.2, 1.82))), 45); h, pe = sentado(0.52, KV); cor = t > ff + 0.05
    a = s.ele(CAD + A(0, 0, 0.10), 0, ke(t, (0, ("feliz", dict())), (po, ("alegre", dict(yaw=22, abre=0.0)), 0.2), (ff + 0.1, ("sem_graca", dict(yaw=10, gx=0.8)), 0.15), (ff + 0.55, ("sem_graca", dict(yaw=0, gx=0, gy=0.8, pitch=4)), 0.15)), "solto", "solto", pernas=pe, extra=capa_barbeiro, som=0, sobe=h / KV * 0 + 0.0); c = CAD + A(0.86, -0.22, 1.72 + 0.03 * math.sin(3 * t)); ti = 0.5 + 0.5 * math.sin(22 * t); L = ((-2.35, -0.45, 0.62 + 0.16 * math.sin(7 * t)) if cor else (-1.75, -0.75, 0.95), (1.45, -0.50, 0.65 + 0.15 * math.sin(4 * t)))
    e = s.vida("crab", ke(t, (0, ("feliz", dict())), (po - 0.1, ("malandro", dict(yaw=-14)), 0.15), (ff + 0.1, ("feliz", dict(yaw=-16)), 0.15)), "caranguejo", 0, 0.26); s.obj("crab", lambda B: Y.caranguejo(B, e, s.T, L, ti), c, giro(-14), 0.30, som=0)
    if cor:
        u = t - ff - 0.05; s.grito("clac", CAD + A(-0.05, -0.1, 2.00), u % 0.42, 0.42, -8, 0.24, 0.0, -0.05); s.brilho(CAD + A(0.12, -0.40, 2.02), 0.42 * pulso(t, ff + 0.55, 0.45), "#FFFFFF", 0.9, img="raios", rot=60 * t)
    transito(s, 8, 9, (-0.6, 0.6), (2.8, 4.4))


# ---------------------------------------------------------------- o táxi
def taxi(s, o, gira=90, e="calmo", f=1.6, k=0.80, eu=None, be="segura", bd="segura", gele=None):
    """tartaruga com placa de táxi e ele sentado no casco"""
    z = 0.05 * math.sin(1.3 * s.T); o = A(*o) + A(0, 0, z); ee = s.vida("tarta", ex(e), "tarta", 0.0, 0.2); s.obj("tarta", lambda B: X.tartaruga(B, ee, f * s.T, s.T), o, giro(gira, 2 * math.sin(1.3 * s.T)), k); d = giro(gira); s.placa("taxi", o + d @ A(0, -0.62, 1.02) * k, 0.52); s.obj("haste", lambda B: B.poe(E.Tubo([(0, -0.62, 0.55), (0, -0.62, 0.86)], 0.03, 5, 8, 2).P, "#5A4A8A"), o, d, k)
    if eu:
        a = s.ele(o + d @ A(0, 0.22, 0.62) * k + A(0, 0, -0.30), gele if gele is not None else gira, eu, be, bd, pernas=PENDURADO(1.35, 0.6 * s.T), som=0); return a


@cena
def b15(s):
    t = s.t; si, pe = s.f("siga", "siga"), s.f("siga", "peixe"); x = 1.6 + 0.02 * t; s.cam(K(t, (0, (1.1, -7.2, 1.95)), (si - 0.2, (1.4, -6.6, 1.90)), (s.d, (1.6, -6.3, 1.85))), K(t, (0, (1.8, -0.9, 1.42)), (s.d, (2.05, -0.9, 1.46))), 50); ap = kb(t, (0, "segura"), (si - 0.05, mv("aponta", (0, 0, 0.35)), 0.15)); taxi(s, (x, -0.95, 0.62), 78, ke(t, (0, "calmo"), (s.ff("siga") + 0.1, ("sono", dict(palp=0.75)), 0.5)), 1.2, 0.80, ke(t, (0, ("alegre", dict(yaw=-20, abre=0.0))), (si - 0.3, ("firme", dict(yaw=-10, sy_e=0.1, sy_d=0.1)), 0.15)), "segura", ap, 60)
    u = t - si + 0.15; s.peixes([(A(2.9 + 3.4 * max(0, u) ** 1.5, -1.3, 1.75 + 0.1 * math.sin(6 * t)), (1, 0, 0.03), 0.46, "laranja")], "fuga", 3.5); transito(s, 12, 10, (0.6, 1.6), (0.9, 3.4), 0.8)


@cena
def b16(s):
    t = s.t; me = s.f("metro", "metro"); s.trav(((1.6, -7.7, 1.80), (2.35, -0.9, 1.30), 50), ((1.7, -7.4, 1.78), (2.4, -0.9, 1.30), 50)); taxi(s, (2.65 + 0.02 * t, -0.95, 0.62), 78, ("sono", dict(palp=0.6)), 0.9, 0.80, ke(t, (0, ("cansado", dict(yaw=-28))), (me, ("sem_graca", dict(yaw=-34, palp=0.4)), 0.3)), "segura", "queixo", 60)
    e = s.vida("caracol", ex("feliz"), "caracol", 0, 0.2); s.obj("caracol", lambda B: Y.caracol(B, e, s.T), (0.2 + 1.05 * t, -2.35, 0.05), giro(90), 0.42); s.letreiro("duas_horas", t - 0.05, 0.5, 0.095, 0.80); transito(s, 10, 11, (0.6, 1.6), (0.9, 3.4), 0.8)


# ---------------------------------------------------------------- o elevador
def sobe_baleia(s, z, e="feliz", abre=0.0, eu="alegre", be="aberto", bd="aberto", k=1.35, gira=24):
    ee = s.vida("baleia", ex(e), "baleia", 0, 0.24); o = A(0, 0, z); s.obj("baleia", lambda B: Y.baleia(B, ee, s.T, 1.5 * s.T, abre), o, giro(gira, -8 + 2 * math.sin(1.1 * s.T)), k, som=0); d = giro(gira, -8 + 2 * math.sin(1.1 * s.T)); p = o + d @ A(0, 0.02, 0.97) * k; s.ele(p, gira * 0.5, eu, be, bd, pernas=((0.06, 0), (-0.06, 0)), som=0); return o


@cena
def b17(s):
    t = s.t; ba, an = s.f("elevador", "baleia"), s.f("andar"); z = -5.0 + 1.62 * t + 0.05 * t * t; q = vai(t, an, s.d); s.cam(K(t, (0, (4.8, -9.6, z + 1.5)), (ba, (3.6, -9.6, z + 1.0)), (s.d, (2.6, -9.2, z + 0.4))), (0.15, 0.2, z + 0.95), 50); s.mar(luz=0.86 + 0.16 * q, claro=0.80 + 0.30 * q)
    sobe_baleia(s, z, ke(t, (0, "calmo"), (ba - 0.1, "feliz", 0.2), (an, "alegre", 0.2)), 0.0, ke(t, (0, ("pasmo", dict(pitch=-14, gy=-0.6))), (ba + 0.2, ("rimuito", dict()), 0.2)), kb(t, (0, "aberto"), (ba, "cima", 0.25)), kb(t, (0, "aberto"), (ba, "cima", 0.25)))
    s.jato(lambda b: A(-6 + 12 * ((b * 5.3) % 1), -4 + 6 * ((b * 2.9) % 1), z - 5 + 9 * ((b * 7.7) % 1)), t + 2, 130, 6, 5, (0.02, 0.10), (0, 0, -0.8), 0.4, 0.8, 3.0, 0.9, 40); s.raios(0.30 + 0.35 * q, "#BFF3FF", 7, 3, (-7, 7), (0, 4), z + 3.0, 16.0); fundo_peixes(s, 16, 7, (0, 2.5, z + 0.5), 1.6, (7, 2.5, 3.0), (0.3, 0.5))


@cena
def b18(s):
    t = s.t; vo = s.f("voador"); q = (-2.6, -8.6); h = K(t, (0, -1.2), (0.55, 3.5), (1.1, 4.1), (vo + 1.2, 4.25), (s.d - 0.35, 3.9), (s.d, 2.2)); s.cam(K(t, (0, (0.3, -17.0, 1.4)), (0.6, (0.1, -16.8, 2.2)), (s.d, (-0.5, -15.6, 3.2))), K(t, (0, (-1.9, -8.6, 1.6)), (0.5, (-2.0, -8.6, 3.9)), (s.d, (-2.3, -8.6, 4.35))), 52, 0, 1.4); w = 0.06 * math.sin(9 * t)

    def agua(B):
        n = 22; P = [(q[0] + 0.05 * math.sin(11 * t + i * 0.7), q[1], -0.4 + (h + 0.35) * i / n) for i in range(n + 1)]; R = [0.62 - 0.26 * (i / n) + 0.05 * math.sin(13 * t - i * 1.3) for i in range(n + 1)]; T = E.Tubo(P, R, 60, 26, 4, A(0, 1, 0)); f = (np.floor((np.arange(T.P.shape[1]) / T.P.shape[1]) * 13) % 2)[None, :, None]; B.poe(T.P, lin("#7FE0FF") * (1 - f) + lin("#DDF8FF") * f); [B.poe(E.bola((q[0] + (0.42 + 0.06 * math.sin(9 * t + i)) * math.cos(i * 0.9), q[1] + 0.42 * math.sin(i * 0.9), h - 0.06 + 0.09 * math.sin(11 * t + 2.1 * i)), 0.30 + 0.05 * math.sin(13 * t + i), 12, 18), "#F2FCFF", 0.018) for i in range(7)]
    s.mundo("chafariz", agua, 7.0) if h > -0.3 else None; g = np.random.default_rng(9)
    for i in range(46):
        u = (t * 1.5 + i / 46.0 * 7) % 1.0; a = g.random() * 6.28; v = 0.8 + 1.5 * g.random(); p = A(q[0] + math.cos(a) * (0.35 + v * u), q[1] + math.sin(a) * (0.35 + v * u), h + 0.25 + 1.5 * u - 4.2 * u * u)
        if p[2] > 0 and h > 0.4:
            s.placa("bola", p, 0.05 + 0.08 * g.random(), cor="#E9FBFF")
    s.mar(pulo=(*q, 0.2 + 0.3 * ((t * 1.7) % 1), 0.9)); fl = math.sin(16 * t)
    s.ele((q[0], q[1], h + 0.25 + w), 14 + 10 * math.sin(2 * t), ke(t, (0, ("susto", dict(abre=0.25))), (vo - 0.15, ("rimuito", dict(abre=0.22)), 0.15)), mv("aberto", (0, 0, 0.32 * fl)), mv("aberto", (0, 0, 0.32 * fl)), pernas=boiando(t, 9, 0.35), som=0); gaivotas(s, [((-6.5, -4.0, 4.6), (1.6, 0.0), 0.50), ((3.0, 2.0, 5.6), (-1.5, 0.1), 0.46)])
