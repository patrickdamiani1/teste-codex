"""EP09, capítulo 7: a corrida para devolver as coisas antes do sol se pôr."""
from base9 import *
from cenas9_1 import sol_poente, pao_mao
from cenas9_4 import COISAS
E.FICHAS["nilo_sem"] = {k: v for k, v in E.FICHAS["nilo"].items() if k != "chapeu"}; E.FICHAS["jovem_sem"] = {k: v for k, v in E.FICHAS["nilo_jovem"].items() if k != "chapeu"}
SEPIA = "#F2C48A"; TAMPA = (0.04, -0.80, 0.12)                    # TAMPA = onde o Beto tapa o furo do aquário


def cuia(s, o, gira, e, be="solto", bd="solto", nivel=12, racha=0, eb="firme", em=(0.66, -0.40, 0.22), kb_=0.088, gb=-10.0, dente=0.0, infla=0.0, **kw):
    """ele com o aquário na cabeça e o Beto lá dentro"""
    return s.aquario(o, gira, e, be, bd, nivel, racha, beto=dict(em=em, gira=gira + gb, e=eb, k=kb_, dente=dente, infla=infla), **kw)


def tapado(s, o, gira, e, be="solto", bd="solto", nivel=9, eb="esforco", **kw):
    """o aquário rachado, com o Beto inchado tapando o furo"""
    return cuia(s, o, gira, e, be, bd, nivel, 2, eb, TAMPA, 0.072, 0.0, infla=0.75, **kw)


def na_mao(s, a, lado, b, fun, M=None, k=0.34, d=(0, -0.09, 0.03), nome="coisa"):
    """coisa na mão de quem está em a (M = giro em relação ao corpo)"""
    m = mao_mundo(a, lado, b) + a.M @ A(*d); s.obj(nome, fun, m, a.M @ (np.eye(3) if M is None else M), k); return m


GARRAFA = lambda B: Y.garrafa(B, lambda q: np.asarray(q, float) - A(0, 0, 0.45))
DENTADURA = lambda ab=8: (lambda B: Y.dentadura(B, lambda q: np.asarray(q, float), ab))


def carta_mao(s, a, img="carta_borrada", w=0.80, z=2.35, y=-1.35, dz=0.0):
    """a carta aberta na frente do peito, segura pelas duas mãos"""
    h = w * 640 / 900; p = a.o_ + a.k_ * (a.M @ A(0, y, z + dz)); s.placa(img, p, w, h, M=a.M); return p


SEGURA_CARTA = (mv("segura", (-0.12, -0.45, 0.12)), mv("segura", (0.12, -0.45, 0.12))); CARTA_GRANDE = (mv("segura", (-0.46, -0.50, -0.22)), mv("segura", (0.46, -0.50, -0.22)))


@cena
def h1(s):
    t = s.t; co = s.f("corre3"); v = 2.45; x = 8.8 - v * t; r = corrida(v * t); s.cam((x - 3.15 - 0.35 * s.u, -1.75, 1.30), (x + 0.10, -0.30, 0.90), 52); a = cuia(s, (x, -0.30, 0), -76, ke(t, (0, ("firme", dict(pitch=-2))), (co - 0.1, ("esforco", dict(abre=0.12)), 0.15)), r["be"], r["bd"], 12, 0, ("susto", dict(treme=0.6)), pernas=r["pernas"], sobe=r["sobe"]); na_mao(s, a, 1, r["bd"], COISAS[0], giro(-20, 0, 10), 0.30, nome="chin"); na_mao(s, a, -1, r["be"], GARRAFA, giro(0, 0, 14), 0.36, nome="garrafa")
    for n, X_, Y_, i in (("vizinha", 5.6, 1.7, 0), ("c2", 2.6, 1.9, 1), ("colega", 1.2, -2.6, 2)):
        g = rumo((X_, Y_), (x, -0.3)); s.pessoa(n, (X_, Y_, 0), g, ke(t, (0, ("pasmo", dict(yaw=0))), (co, "alegre", 0.2)), "solto", mv("cima", (0.10 * math.sin(11 * t + i), 0, 0)) if i else "bochecha", chao=0)
    c = s.aq
    for i in range(12):                                          # respingos que ficam para trás
        q = (t * 1.6 + i / 12) % 1.0; g_ = np.random.default_rng(i + 12 * int(t * 1.6 + i / 12)); s.placa("bola", c + A(0.15 + 1.5 * q, g_.normal(0, 0.12), 0.40 + 0.5 * q - 1.6 * q * q + g_.normal(0, 0.05)), 0.045 * (1 - 0.4 * q), cor="#D8F6FF", a=1 - q)
    s.hora(2, t - 0.12); s.linhas(0.30 * vai(t, co - 0.1, co + 0.1) * (0.7 + 0.3 * math.sin(20 * t)), 0.5, 0.5)


TON, HER = (7.95, 1.05), (6.78, 0.42)                            # a porta do seu Tonico


@cena
def h2(s):
    t = s.t; me, dp, pi = s.f("emeu"), s.f("doispes"), s.f("doispes", "pisa"); pega = me + 0.12; g = giro(0, 90, 0)
    if t < dp - 0.10:
        s.trav(((7.10, -3.15, 1.42), (7.38, 0.8, 1.10), 48), ((7.18, -2.80, 1.42), (7.40, 0.8, 1.14), 47)); pe, z = pula_num_pe(t, 2.3, 0.16 + 0.16 * (t > pega)); be = kb(t, (0, "aberto"), (me - 0.15, "estica", 0.15), (pega + 0.10, "rosto", 0.2)); a = s.pessoa("tonico", (*TON, z * KA), -42, ke(t, (0, ("duvida", dict(gy=-0.2))), (0.22, "pasmo", 0.12), (pega, "chorafeliz", 0.2)), be, kb(t, (0, "aberto"), (pega + 0.1, "coracao", 0.2)), pernas=pe, chao=0); bh = kb(t, (0, mv("estica", (0, 0, 0.2))), (pega + 0.15, "cintura", 0.3)); h = cuia(s, (*HER, 0), 62, ke(t, (0, ("alegre", dict(pitch=6))), (pega, "feliz", 0.2)), "solto", bh, 12, 0, ke(t, (0, "firme"), (pega, "feliz", 0.2)), gb=0)
        if t < pega:
            na_mao(s, h, 1, bh, COISAS[0], giro(0, 0, 8), 0.34, nome="chin")
        else:
            na_mao(s, a, -1, be, COISAS[0], giro(0, 0, -14), 0.34, nome="chin"); s.faiscas(A(*TON, 1.2), 0.7, 14, t - pega, "#FFE27A", 0.2, 3, 1.2)
        return
    q = max(vai(t, pi - 0.42, pi + 0.02), 0.42 * pulso(t, dp + 0.10, 0.95), 0.72 * pulso(t, dp + 1.05, 0.95)) if t < pi else 1.0; w = K(t, (pi + 0.35, 0.0), (pi + 1.25, 1.0)); ti = 0.035 * math.sin(31 * t) * (t < pi - 0.3); s.cam(A(7.25, -0.75, 0.34) * (1 - w) + A(7.22, -3.05, 1.40) * w, A(7.86, 1.05, 0.26) * (1 - w) + A(7.30, 1.05, 1.13) * w, 46 + 2 * w); foi = t > pi; gi = -14; p1 = A(*TON, 0) + KA * (giro(gi) @ A(-0.40, 0, 0)); pe = (dict(j=(-0.40, -0.52 + 0.45 * q, 0.98 - 0.16 * q), p=(-0.40 + ti, 0.30 * (1 - q), 0.72 * (1 - q) + 0.10 + ti), a=-40 * (1 - q) + 260 * ti), (0, 0)) if not foi else None
    s.pessoa("tonico_b", (*TON, 0.02 * abs(math.sin(9 * t)) * foi), gi, ke(t, (0, ("esforco", dict(pitch=-10, gy=-0.6))), (pi, ("pasmo", dict(pitch=-6)), 0.1), (pi + 0.8, ("chorafeliz", dict(pitch=6)), 0.3)), kb(t, (0, "aberto"), (pi + 0.7, mv("cima", (0.08 * math.sin(12 * t), 0, 0)), 0.3)), kb(t, (0, "aberto"), (pi + 0.7, mv("cima", (0.08 * math.sin(12 * t + 1), 0, 0)), 0.3)), pernas=pe, ficha="tonico2" if foi else "tonico", chao=0, k=KA)
    if not foi:
        s.obj("chin_ch", lambda B: Y.chinelo(B), p1 + A(0, 0, 0.004), giro(gi), KA, som=0.5, chao=0); s.brilho(p1 + A(0, 0.02, 0.05), 0.5 + 0.7 * s.t / max(pi, 0.1) + 0.06 * math.sin(9 * t), "#FFE9A0", 0.30 + 0.30 * min(1.0, t / max(pi, 0.1)), img="raios", rot=25 * t)
    u = t - pi
    if u > 0:
        s.brilho(p1 + A(0, -0.1, 0.05), 1.6 + 2.0 * u, "#FFF2B0", max(0, 0.9 - 0.9 * u), img="raios", rot=30 * u); s.anel(p1 + A(0, 0, 0.02), 0.2 + 1.6 * u, 0.05, max(0, 0.8 - u), "#FFFFFF", 30); s.papelinhos(p1 + A(0, 0.2, 0.3), u - 0.05, 34, 6, 0.9, 2.6, 1.2, 0.02); s.linhas(0.35 * max(0, 1 - 2.4 * u), 0.5, 0.62)
    a = cuia(s, (6.55, 0.95, 0), 40, ke(t, (0, ("alegre", dict(pitch=-6))), (pi + 0.1, "rimuito", 0.15)), kb(t, (0, "solto"), (pi + 0.1, "cima", 0.2)), kb(t, (0, "solto"), (pi + 0.1, "cima", 0.2)), 12, 0, "feliz", gb=0) if w > 0.02 else None


@cena
def h3(s):
    t = s.t; jo, no = s.f("feliz", "joga"), s.f("nomar"); ch = jo + 0.30; v = t - ch
    if t < no - 0.12:                                            # o mesmo chute de 1998
        s.cam((7.35, -3.35, 1.32), (7.70, 1.0, 1.32 + 0.10 * vai(t, ch, ch + 0.5)), 50); k = vai(t, ch - 0.42, ch - 0.18) * 0.5; ch_ = vai(t, ch - 0.13, ch); foi = v > 0; sal = 0.50 * abs(math.sin(5.6 * t)) * (t < ch - 0.45)
        pe = (dict(j=(-0.40, -0.10 - 0.7 * ch_, 1.0), p=(-0.40, 0.9 * k - 1.9 * ch_, 0.25 + 0.5 * k + 0.6 * ch_), a=-20), (0, 0)) if t > ch - 0.45 else ((0.25 * math.sin(11 * t), 0.1), (-0.25 * math.sin(11 * t), 0.1)); s.pessoa("tonico_c", (*TON, 0), -8, ke(t, (0, "rimuito"), (ch + 0.35, ("pasmo", dict(pitch=22, gy=0.8)), 0.15)), kb(t, (0, mv("cima", (0.12 * math.sin(12 * t), 0, 0))), (ch, "aberto", 0.12)), kb(t, (0, mv("cima", (0.12 * math.sin(12 * t + 1.5), 0, 0))), (ch, "aberto", 0.12)), pernas=pe, ficha="tonico" if foi else "tonico2", sobe=sal, chao=0, k=KA)
        cuia(s, (6.62, 0.75, 0), 30, ke(t, (0, "rimuito"), (ch + 0.25, ("pasmo", dict(pitch=20, gy=0.8)), 0.15)), mv("cima", (0.10 * math.sin(13 * t), 0, 0)) if t < ch + 0.2 else "bochecha", mv("cima", (0.10 * math.sin(13 * t + 2), 0, 0)) if t < ch + 0.2 else "bochecha", 12, 0, "alegre", gb=0, sobe=0.3 * abs(math.sin(6 * t)) * (t < ch))
        if foi:
            p = lanca(v, (7.80, 0.30, 1.00), (7.10, -4.6, 3.3), 0.85, 0.75); s.obj("chin_v", COISAS[0], p, giro(300 * v, 200 * v, 240 * v), 0.36)
        s.papelinhos((7.9, 0.9, 1.2), t - 0.1, 30, 9, 1.0, 2.2, 1.2, 0.02); return
    w = t - no + 0.12; d = max(0.75, s.f("nomar", "mar") - no + 0.25); s.trav(((7.25, -10.5, 1.80), (7.28, 1.0, 1.00), 40), ((7.25, -9.7, 1.74), (7.28, 1.0, 1.00), 37)); lado = vai(w, d + 0.42, d + 0.70); pe, z = pula_num_pe(max(0, w - d - 0.5), 2.0, 0.14 * (w > d + 0.5))
    if w < d:
        s.obj("chin_v", COISAS[0], lanca(w, (7.62, -1.6, 2.9), (7.05, -8.2, 0.5), d, 1.25), giro(300 * w, 200 * w, 240 * w), 0.40)
    s.pessoa("tonico_d", (*TON, z * KA), -4 - 74 * lado, ke(t, (0, ("pasmo", dict(pitch=10 - 16 * vai(w, 0.2, d), gy=0.4 - 0.9 * vai(w, 0.2, d)))), (no + d + 0.4, ("sem_graca", dict(yaw=-14)), 0.2)), "solto", kb(t, (0, "solto"), (no + d + 0.5, "ombros", 0.25)), pernas=pe, ficha="tonico", chao=0, k=KA); cuia(s, (6.62, 0.75, 0), 4 + 70 * lado, ke(t, (0, ("pasmo", dict(pitch=10 - 16 * vai(w, 0.2, d), gy=0.4 - 0.9 * vai(w, 0.2, d)))), (no + d + 0.4, ("sem_graca", dict(yaw=14, palp=0.4)), 0.2)), kb(t, (0, "bochecha"), (no + d + 0.45, "solto", 0.25)), kb(t, (0, "bochecha"), (no + d + 0.45, "solto", 0.25)), 12, 0, "sem_graca", gb=0)
    u = w - d
    if 0 < u < 1.0:                                              # respingos que sobem na frente da câmera
        g_ = np.random.default_rng(5)
        for i in range(26):
            vx, vz, y0 = g_.normal(0, 0.75), g_.uniform(1.6, 3.4), g_.uniform(-0.5, 0.5); q = A(7.15 + vx * u, -7.3 + y0, 0.55 + vz * u - 4.2 * u * u); s.placa("bola", q, 0.085 * g_.uniform(0.5, 1.1), cor="#E4FAFF", a=max(0.0, 1.0 - u))
    s.grito("plop", (7.15, -6.4, 0.75), u, 0.62, -6, 1.2, 0.0, 0.10)


@cena
def h4(s):
    t = s.t; ex_ = s.f("experimenta", "experimentar"); v = 1.75; x = 5.4 - v * t; r = corrida(v * t); s.cam((x - 1.85, -1.55, 1.42), (x + 0.02, -0.30, 1.20), 48); q = vai(t, ex_ + 0.2, ex_ + 0.45); cl = 0.5 + 0.5 * math.sin(24 * t); a = cuia(s, (x, -0.30, 0), -52, ke(t, (0, ("firme", dict())), (ex_ + 0.35, ("duvida", dict(yaw=16, gx=0.9)), 0.15), (ex_ + 1.2, ("sem_graca", dict(yaw=20, gx=1.0, palp=0.3)), 0.2)), r["be"], r["bd"], 12, 0, ke(t, (0, "malandro"), (ex_ + 0.3, "feliz", 0.15)), (0.70, -0.44, 0.10), 0.105, 14, dente=q * (0.75 + 0.25 * cl), pernas=r["pernas"], sobe=0.7 * r["sobe"])
    if q > 0.5:
        s.faiscas(s.aq + a.M @ A(0.30, -0.22, 0.02), 0.22, 7, None, "#FFFFFF", 0.10, 3, 60, 0.1, 0.9); s.grito("clac", s.aq + A(0.2, 0, 0.40), (t - ex_ - 0.45) % 0.7, 0.40, 7, 0.36, 0.11, -0.04)


FLO, HE5 = (-0.95, 1.25), (-2.02, 0.35)


@cena
def h5(s):
    t = s.t; so, mo = s.f("sorri", "sorri"), s.f("maca", "morder"); pg = so - 0.75; ma = s.f("maca"); w = K(t, (so - 0.45, 0.0), (so + 0.25, 1.0)); s.cam(A(0.10, -3.15, 1.42) * (1 - w) + A(-0.62, -1.75, 1.48) * w, A(-1.48, 1.0, 1.08) * (1 - w) + A(-1.06, 1.25, 1.22) * w, 48 - 4 * w); tem = t > so - 0.05; be = kb(t, (0, "boca"), (pg - 0.25, "estica", 0.2), (pg + 0.15, "boca", 0.15), (so - 0.05, "aberto", 0.12), (ma - 0.1, "coracao", 0.25)); bd = kb(t, (0, "solto"), (so - 0.05, "aberto", 0.12), (ma - 0.2, "segura", 0.25), (mo - 0.22, "boca", 0.16), (mo + 0.32, "segura", 0.2)); mord = 0.35 * pulso(t, mo - 0.06, 0.22)
    e = ke(t, (0, ("triste", dict(yaw=-10, boca_w=0.08))), (pg, ("pasmo", dict(yaw=-14)), 0.12), (so - 0.05, ("feliz", dict(pitch=6, yaw=0)), 0.10), (ma - 0.1, ("alegre", dict(pitch=3)), 0.2), (mo - 0.05, ("feliz", dict(pitch=-2)), 0.08)); fl = s.pessoa("flora", (*FLO, 0), -20 + 14 * w, e, be, bd, chao=0, sobe=0.10 * abs(math.sin(8 * t)) * (so < t < ma), extra=(lambda a, C, Kb: (a.parte("cabeca"), Y.dentes(a, Kb, -0.52, 0.46, 0.17, abre=mord + 0.06 * (math.sin(16 * t) > 0) * (ma < t < s.f("maca", "maca") + 0.3)))) if tem else None)
    bh = kb(t, (0, "estica"), (pg + 0.2, "coracao", 0.3)); h = cuia(s, (HE5[0] - 0.42 * w, HE5[1] - 0.12 * w, 0), 66 - 26 * w, ke(t, (0, ("alegre", dict(pitch=6))), (so, "feliz", 0.15)), "solto", bh, 12, 0, ke(t, (0, "firme"), (so, "feliz", 0.15)), gb=0)
    if t < pg:
        na_mao(s, h, 1, bh, DENTADURA(6 + 6 * abs(math.sin(9 * t))), giro(0, -10, 0), 0.22, nome="dent")
    if t > ma - 0.12:
        na_mao(s, fl, 1, bd, lambda B: Y.maca(B, lambda q: np.asarray(q, float), t > mo + 0.03), giro(-30), 0.24, (0.0, -0.10, 0.07), "maca")
    u = t - so
    if u > 0:
        c = fl.o_ + fl.k_ * (fl.M @ A(0.25, -1.1, 4.25)); s.brilho(c, 0.55 * mola(u / 0.2, 0.3) * max(0, 1 - u / 1.4), "#FFFFFF", 1.0, img="raios", rot=70 * u); s.faiscas(A(-0.95, 1.1, 1.3), 1.0, 22, u, "#FFF0B0", 0.22, 5, 2.4)
    s.grito("crec", (-0.60, 1.0, 1.42), t - mo, 0.62, 8, 0.8, 0.10, -0.12)


@cena
def h6(s):
    t = s.t; bo, va = s.f("bola", "bola"), s.f("vaza"); tb = bo + 0.28; q0, q1 = A(2.35, 1.55), A(0.95, -0.25); p, g, pe, be, bd, L = andando(s, (0, q0), (tb + 0.1, q1), (99, q1 + A(-0.01, -0.01))); s.cam(K(t, (0, (-0.35, -3.45, 1.40)), (tb, (0.0, -3.05, 1.38)), (va + 0.3, (0.55, -2.25, 1.42)), (s.d, (0.62, -2.05, 1.42))), K(t, (0, (1.15, 0.4, 1.08)), (tb, (0.85, 0.1, 1.12)), (va + 0.3, (0.92, -0.2, 1.22)), (s.d, (0.93, -0.2, 1.22))), 50); u = t - tb; nv = 12 - 3.2 * vai(t, tb + 0.5, s.d + 0.6); tr = 7 * math.exp(-5 * max(0, u)) * math.sin(34 * u) * (u > 0); w = vai(t, tb, tb + 0.12)
    a = cuia(s, (*p, 0), g * (1 - w) - 8 * w + tr, ke(t, (0, ("sorri", dict(pitch=3))), (tb - 0.35, ("duvida", dict(yaw=-24, gx=-0.8)), 0.12), (tb, "susto", 0.05), (va, ("pasmo", dict(gy=0.5)), 0.15), (va + 0.8, ("medo", dict(treme=1.0)), 0.2)), mistura_b(be, "guarda", w), mistura_b(bd, "guarda", w), nv, 0 if u < 0 else 1 if u < 0.55 else 2, ke(t, (0, "calmo"), (tb, "susto", 0.06)), pernas=pe if u < 0 else None, inclina=-0.08 * pulso(t, tb, 0.4), gb=0); c = s.aq
    b = lanca(t - (tb - 0.95), (-5.2, -0.8, 0.9), c + A(-0.45, -0.32, 0.10), 0.95, 0.9) if u < 0 else lanca(u, c + A(-0.45, -0.32, 0.10), (-3.2, -4.6, 1.6), 0.9, 1.3)
    if t > tb - 0.95 and u < 0.9:
        s.obj("bola_p", lambda B: Y.bola_praia(B), b, giro(260 * t, 200 * t, 0), 0.22)
    s.grito("pong", c + A(-0.4, -0.3, 0.1), u, 0.60, -8, 0.7, -0.12, -0.10)
    for i, (dx, dz) in enumerate(((0.55, 0.35), (-0.45, 0.55), (0.15, 0.10))):      # os esguichos
        if u > 0.62 + 0.25 * i:
            n = c - s.dir * s.aqR + s.cima * 0.03; v0 = -s.dir * 0.9 + s.lado * dx + s.cima * (0.9 + dz)
            for j in range(16):
                k = (j + (t * 26) % 1) / 16 * 0.62; q = n + v0 * k - A(0, 0, 3.6 * k * k); s.placa("bola", q, 0.050 * (1 - 0.5 * k), 0.050 * (1 - 0.5 * k), cor="#CFF3FF", a=min(1.0, 1.5 - 2.2 * k))


@cena
def h7(s):
    t = s.t; pl = 0.62; q = vai(t, pl - 0.30, pl); f = mola((t - pl) / 0.22, 0.25) if t > pl else 0.0; s.trav(((0.62, -2.05, 1.42), (0.94, -0.2, 1.26), 46), ((0.70, -1.80, 1.42), (0.95, -0.2, 1.27), 45)); e0, e1 = A(0.66, -0.40, 0.22), A(*TAMPA); em = e0 * (1 - q) + e1 * q
    cuia(s, (0.95, -0.25, 0), -8, ke(t, (0, ("medo", dict(treme=1.0))), (pl - 0.2, ("duvida", dict(gy=0.3)), 0.12), (pl + 0.15, ("feliz", dict(pitch=4)), 0.15)), kb(t, (0, "guarda"), (pl + 0.2, "solto", 0.2)), kb(t, (0, "guarda"), (pl + 0.2, "vitoria", 0.2)), 9, 2, ke(t, (0, "bravo"), (pl, ("esforco", dict(abre=0.0)), 0.1)), tuple(em), 0.088 - 0.016 * q, 0, infla=0.75 * f); c = s.aq
    if t < pl:
        n = c - s.dir * s.aqR + s.cima * 0.03
        for i, (dx, dz) in enumerate(((0.55, 0.35), (-0.45, 0.55), (0.15, 0.10))):
            for j in range(16):
                k = (j + (t * 26) % 1) / 16 * 0.62; z = n + (-s.dir * 0.9 + s.lado * dx + s.cima * (0.9 + dz)) * k - A(0, 0, 3.6 * k * k); s.placa("bola", z, 0.050 * (1 - 0.5 * k), 0.050 * (1 - 0.5 * k), cor="#CFF3FF", a=min(1.0, 1.5 - 2.2 * k))
    s.grito("plop", c + A(0.2, -0.3, 0.1), t - pl, 0.62, 7, 0.8, 0.16, -0.12)


@cena
def h8(s):
    t = s.t; ma, so, o_ = s.f("letra", "mas"), s.f("letra", "sobrou"), s.f("letra", "o", 1); o_ = max(o_, so + 0.6); w = K(t, (ma - 0.35, 0.0), (ma + 0.35, 1.0)); z = K(t, (so - 0.2, 0.0), (o_ + 0.1, 1.0)); s.cam(A(-9.75, -1.55, 1.42) * (1 - w) + A(-9.28, -2.12, 1.30) * w + A(0.01, -0.13, -0.02) * z, A(-9.15, -4.4, 1.02) * (1 - w) + A(-9.28, -4.4, 1.16) * w + A(0.01, 0, -0.01) * z, 48 + 6 * w - 3 * z); sol_poente(s, 0.35); s.hora(3, t - 0.2)
    if w < 0.5:
        a = tapado(s, (-9.28, -4.42, 0), 176, ke(t, (0, ("firme", dict(pitch=-4, gy=-0.4)))), mv("segura", (-0.05, -0.25, -0.10)), mv("segura", (0.05, -0.25, -0.10)), 8); m = (mao_mundo(a, -1, mv("segura", (-0.05, -0.25, -0.10))) + mao_mundo(a, 1, mv("segura", (0.05, -0.25, -0.10)))) / 2; s.obj("garrafa", GARRAFA, m + A(0, 0.08, 0.05), giro(176, 0, 8 * math.sin(2 * t)), 0.44); s.brilho(m, 0.62, "#FFF0B8", 0.22); return
    a = tapado(s, (-9.28, -4.42, 0), 180, ke(t, (0, ("duvida", dict(pitch=-8, gy=-0.6))), (so, ("triste", dict(pitch=-8, gy=-0.6)), 0.25)), *CARTA_GRANDE, 8, "duvida"); p = carta_mao(s, a, w=0.64, z=2.95, y=-1.55); u = t - o_ + 0.05
    if u > 0:                                                    # a única letra que sobrou
        q = p + s.lado * (0.64 * (0.52 - 0.5)) + s.cima * (0.64 * 640 / 900 * (0.5 - 0.27)) - s.dir * 0.05; s.brilho(q, 0.62 * mola(u / 0.25, 0.2), "#FFD75A", 0.65, img="raios", rot=40 * t); s.placa("letraO", q, 0.17 * mola(u / 0.2, 0.3), 0.186 * mola(u / 0.2, 0.3))


@cena
def h9(s):
    t = s.t; na, ov, ol, orl, ov2 = s.f("nao"), s.f("ovo"), s.f("ovo", "olivia"), s.f("ovo", "orlando"), s.f("ovo", "ovo"); nega = lambda t0, f=17: 26 * math.sin(f * max(0, t - t0)) * (1 - vai(t, t0 + 0.55, t0 + 0.9)); C = SEGURA_CARTA
    if t < ov - 0.10:
        s.cam((-5.55, -3.05, 1.42), (-7.70, 1.3, 1.12), 50); a = tapado(s, (-8.30, 0.10, 0), 104, ("duvida", dict(yaw=-10, pitch=6)), *C, 8); carta_mao(s, a, w=0.50, z=2.60, y=-1.45); s.pessoa("padeiro", (-7.10, 1.30, 0), -52, ke(t, (0, ("duvida", dict(yaw=0))), (na - 0.05, ("bravo", dict(yaw=nega(na))), 0.1)), "cintura", kb(t, (0, "queixo"), (na - 0.05, "olhamao" if False else "cintura", 0.15)), chao=0); s.grito("nao1", (-7.1, 1.3, 1.95), t - na, 0.55, 6, 1.2, 0.12, 0.02); return
    if t < ol - 0.06:
        s.cam((3.1, -2.6, 1.42), (2.35, 1.2, 1.05), 46); a = tapado(s, (2.35, 1.0, 0), -8, ("duvida", dict(gy=0.5, pitch=8)), "queixo", "solto", 8); s.letreiro("interrogas", t - ov, 0.5, 0.12, 0.6, 3 * math.sin(4 * t)); return
    if t < orl - 0.06:
        s.cam((-0.35, -3.0, 1.35), (-2.15, 1.2, 1.02), 48); a = tapado(s, (-2.75, 0.15, 0), 96, ("alegre", dict(yaw=-14)), *C, 8); carta_mao(s, a, w=0.50, z=2.60, y=-1.45); s.pessoa("menina", (-1.55, 0.75, 0), -58, ("sem_graca", dict(yaw=nega(ol + 0.1), pitch=6)), "ombros", "ombros", chao=0); s.grito("nao2", (-1.5, 0.7, 1.5), t - ol - 0.15, 0.50, -6, 1.2, 0.10, -0.02); return
    if t < ov2 - 0.06:
        s.cam((8.6, -2.9, 1.42), (6.9, 1.2, 1.10), 48); a = tapado(s, (6.15, 0.30, 0), 96, ("alegre", dict(yaw=-14, pitch=6)), *C, 8); carta_mao(s, a, w=0.50, z=2.60, y=-1.45); s.pessoa("c2", (7.45, 0.80, 0), -56, ("sem_graca", dict(yaw=nega(orl + 0.1))), "solto", "ombros", chao=0); s.grito("nao1", (7.5, 0.8, 1.9), t - orl - 0.15, 0.50, 5, 1.2, 0.10, 0.02); return
    v = t - ov2; s.trav(((-12.75, -3.15, 1.25), (-12.35, 1.0, 0.86), 50), ((-12.65, -2.85, 1.20), (-12.30, 1.0, 0.84), 49)); a = tapado(s, (-12.95, 0.75, 0), 82, ke(v, (0, ("alegre", dict(pitch=-14, yaw=-20, gy=-0.3))), (0.8, ("sem_graca", dict(pitch=-10, yaw=-24)), 0.2)), *C, 8); carta_mao(s, a, w=0.50, z=2.60, y=-1.45); yw = 0 if v < 0.55 else -50 * vai(v, 0.55, 0.65); eg = s.vida("galinha", ex(("bravo", dict(yaw=0))), "galinha", 0, 0.2); s.obj("galinha", lambda B: Y.galinha(B, dict(eg, yaw=yw), t), (-11.75, 0.72, 0.265 + 0.02 * abs(math.sin(5 * t))), giro(8), 0.33, som=0.6, chao=0); s.obj("ovo", lambda B: B.poe(E.bola((0, 0, 0), (0.30, 0.30, 0.40), 20, 28), "#FFF3DE"), (-11.75, 0.66, 0.14), giro(0, 0, 8), 0.40, som=0.5, chao=0)


@cena
def h10(s):
    t = s.t; na = s.f("naoachou"); h = 0.70 + 0.10 * s.u
    if t < na - 0.22:
        p, g, pe, be, bd, L = andando(s, (-0.4, (0.0, -0.9)), (na - 0.4, (-0.25, -3.9)), (99, (-0.25, -3.91))); s.trav(((-1.15, 1.7, 2.15), (1.9, -9, 1.15), 54), ((-1.05, 1.0, 2.05), (2.1, -9, 1.20), 53)); sol_poente(s, h, k=1.25); a = tapado(s, (*p, PIER_Z), g, ("triste", dict(pitch=-8)), be, bd, 6, pernas=pe, chao=PIER_Z); s.hora(4, t - 0.15, 0.115); gaivotas(s, [((6.0, -30.0, 6.0), (-1.0, 0.1), 0.6), ((9.0, -34.0, 7.4), (-1.0, 0.1), 0.55)]); return
    s.trav(((-1.55, -8.15, 1.68), (-0.34, -4.6, 1.58), 50), ((-1.40, -7.80, 1.66), (-0.36, -4.6, 1.58), 49)); a = tapado(s, (-0.42, -4.70, 0.578), 4, ke(t, (0, ("triste", dict(pitch=-10, gy=-0.5, agua=0.5)))), *SEGURA_CARTA, 5, ("triste", dict()), pernas=PENDURADO(1.60, t * 1.6), chao=0.95, som=0.5); carta_mao(s, a, w=0.50, z=2.45, y=-1.25); s.hora(4, 9, 0.115)


@cena
def h11(s):
    t = s.t; po, bo, ot = s.f("emponto", "ponto"), s.f("apetite2"), s.f("apetite2", "otavio"); f = ot - 0.02; w = t - f; d = 1.0; q = (1.25, -7.0); s.trav(((-0.55, -9.05, 1.66), (0.04, -4.35, 1.56), 48), ((-0.35, -8.65, 1.64), (0.03, -4.45, 1.56), 47)); sol_poente(s, 0.85, k=1.1); p, g, pe, be, bd, L = andando(s, (0, (0.34, -1.9)), (bo - 0.25, (0.21, -4.15)), (99, (0.21, -4.16)), nome="nilo"); bd = mistura_b(bd, "segura", 1.0) if t < f - 0.42 else kb(t, (f - 0.42, "segura"), (f - 0.30, ((0.62, 0.40, 0.25), (0.62, 0.52, 1.05), "segura", None, None), 0.16), (f - 0.06, mv("aponta", (0, 0.05, 0.45)), 0.10), (f + 0.6, "acena", 0.3))
    n = s.pessoa("nilo", (*p, PIER_Z), g, ke(t, (0, "calmo"), (bo - 0.2, ("carinho", dict(pitch=2)), 0.3)), be, bd, pernas=pe, extra=SEDE, chao=PIER_Z)
    if w < 0:
        pao_mao(s, n, 1, bd)
    elif w < d:
        s.obj("pao", lambda B: Y.pao(B), lanca(w, (0.54, -4.9, 2.25), (*q, 0.2), d, 0.55), giro(200 * w, 380 * w, 40), 0.26)
    respinga(s, q, w - d, 0.45); s.grito("plop", (1.05, -6.4, 0.9), w - d - 0.02, 0.50, -5, 0.8, 0.0, 0.0); a = tapado(s, (-0.42, -4.70, 0.578), 4, ke(t, (0, ("triste", dict(pitch=-12, gy=-0.5, agua=0.4))), (ot + 0.45, ("pasmo", dict(pitch=2, yaw=16, gx=0.6)), 0.12)), "solto", "solto", 5, ke(t, (0, "triste"), (ot + 0.45, "pasmo", 0.12)), pernas=PENDURADO(1.60, t * 1.6 * (t < ot)), chao=0.95, som=0.5); s.hora(5, t - po + 0.5, 0.115)


@cena
def h12(s):
    t = s.t; oq, li = s.f("oque", "o"), s.f("liga"); W = [s.f("liga", "pao"), s.f("liga", "chapeu"), s.f("liga", "letra")]; z = vai(t, 0, oq + 0.3); q = vai(t, li - 0.2, li + 0.3); s.cam(A(-1.35, -7.6, 1.60) * (1 - z) + A(-1.02, -7.10, 1.62) * z + A(0.17, -1.45, 0.16) * q, A(-0.38, -4.7, 1.64) + A(0.0, 0, 0.16) * q, 48 + 5 * q); u3 = t - W[2]
    a = tapado(s, (-0.42, -4.70, 0.578), 4 - 10 * z, ke(t, (0, ("duvida", dict(yaw=10, gx=0.4))), (oq, "pasmo", 0.1), (W[0], ("pensa", dict(gx=-0.7, gy=0.6)), 0.15), (W[1], ("pensa", dict(gx=0, gy=0.9)), 0.15), (W[2], ("pasmo", dict(gx=0.6, gy=0.6)), 0.15), (W[2] + 0.75, ("alegre", dict(abre=0.12)), 0.15)), kb(t, (0, "solto"), (oq, "bochecha", 0.15), (li, "queixo", 0.25), (W[2] + 0.7, "bochecha", 0.15)), kb(t, (0, "solto"), (oq, "bochecha", 0.15), (li, "solto", 0.25), (W[2] + 0.7, "apontacima", 0.15)), 5, ke(t, (0, "triste"), (oq, "pasmo", 0.1)), pernas=PENDURADO(1.60, 0), chao=0.95, som=0.5); c = s.aq - s.dir * 0.35; P = []
    for i, (w, x, y, f, k) in enumerate(((W[0], -0.80, 0.20, lambda B: Y.pao(B), 0.40), (W[1], 0.0, 0.58, lambda B: Y.capitao(B, None, Q=lambda q: np.asarray(q, float) - A(0, 0, 0.3)), 0.27), (W[2], 0.80, 0.20, None, 0.36))):
        m = mola((t - w) / 0.22, 0.3) if t > w else 0.0; p = c + s.lado * x + s.cima * (y + 0.02 * math.sin(3 * t + i)); P.append(p)
        if m > 0.02:
            s.brilho(p, 1.25 * m, "#FFE08A", 0.75, img="raios", rot=30 * t + 40 * i); s.brilho(p, 0.95 * m, "#FFF6D0", 0.5); M = np.stack([s.lado, s.dir, s.cima], 1)
            if f:
                s.obj(f"pista{i}", f, p, M @ giro(18 if i else 24, 40 if not i else -8, 0), k * m, luz=(1.1, 1.08, 1.05))
            else:
                s.placa("letraO", p - s.dir * 0.02, k * m, k * m * 291 / 267)
    if u3 > 0.55:                                                # tudo se liga
        f_ = vai(u3, 0.55, 0.9)
        for a_, b_ in ((P[0], P[1]), (P[1], P[2])):
            for j in range(18):
                if j / 18 < f_:
                    s.brilho(a_ + (b_ - a_) * (0.22 + 0.56 * j / 17), 0.10 + 0.03 * math.sin(12 * t + j), "#FFFFFF", 0.95)
        s.clarao(0.45 * max(0, 1 - (u3 - 0.9) / 0.25) * (u3 > 0.9))


@cena
def h13(s):
    t = s.t; fu = s.f("escrevi", "fui"); s.trav(((-1.80, -8.35, 1.90), (0.05, -4.1, 1.72), 47), ((-1.50, -7.85, 1.88), (0.05, -4.1, 1.74), 46)); sol_poente(s, 0.9); b = (mv("segura", (-0.10, -0.40, 0.42)), mv("segura", (0.10, -0.40, 0.42))); n = s.pessoa("nilo", (0.44, -4.12, PIER_Z), -16, ke(t, (0, ("pasmo", dict(pitch=-14, gy=-0.6))), (fu, ("chora", dict(pitch=-6, gy=-0.2, abre=0.0)), 0.3)), *b, extra=SEDE, chao=PIER_Z); carta_mao(s, n, "carta_borrada", 0.46, 2.65, -1.30, 0.012 * math.sin(30 * t) / KA); tapado(s, (-0.62, -4.30, PIER_Z), 34, ke(t, (0, ("pasmo", dict(pitch=6, yaw=8))), (fu + 0.5, ("carinho", dict(pitch=6, yaw=10)), 0.3)), "solto", "solto", 5, "pasmo", chao=PIER_Z)


# ---------------------------------------------------------------- cinquenta anos atrás
def barco(B, vela=True, t=0.0):
    """navio de brinquedo do capitão (1 = meio metro de casco); proa para +X"""
    n, m = 34, 18; u = np.linspace(-1, 1, n)[:, None]; a = np.linspace(-math.pi / 2, math.pi / 2, m)[None]; larg = 0.62 * (1 - np.abs(u) ** 2.6) ** 0.6 + 0.04; fun = 0.62 * (1 - 0.35 * u ** 2); sob = 0.34 * u ** 2 + 0.16 * (u > 0) * u ** 2; P = np.stack([1.75 * u + 0.25 * (u > 0) * u ** 2 * np.cos(a), larg * np.sin(a), sob - fun * np.cos(a) ** 0.8], -1); B.poe(P, "#A8623A", 0.03); D_ = np.stack([1.72 * u * np.ones((1, 7)), larg * 0.94 * np.linspace(-1, 1, 7)[None], (sob - 0.10) * np.ones((1, 7))], -1); B.poe(D_, "#D9A066", 0.02); [B.poe(E.Tubo(np.stack([P[:, k, 0], P[:, k, 1], P[:, k, 2] + 0.02], 1), 0.055, 34, 8, 2).P, "#7A4326", 0.02) for k in (0, -1)]
    if vela:
        B.poe(E.Tubo([(0.05, 0, -0.1), (0.05, 0, 2.55)], 0.065, 14, 10, 2).P, "#8A5230"); u = np.linspace(-1, 1, 15)[:, None]; v = np.linspace(0, 1, 13)[None]; b = 0.32 * np.sin(math.pi * v) * (1 - 0.4 * u ** 2) * (1 + 0.15 * math.sin(6 * t)); L = np.stack([0.16 + b, (0.98 - 0.16 * v) * u, 0.72 + 1.55 * v * np.ones_like(u)], -1); B.poe(L, "#FFF6E2", 0.03); B.poe(E.Tubo([(0.14, -0.95, 2.30), (0.14, 0.95, 2.30)], 0.045, 12, 8, 2).P, "#8A5230"); w = np.linspace(0, 1, 9); B.poe(np.stack([np.stack([-w * 0.62, 0.05 * np.sin(9 * w + 9 * t), 2.55 - 0.05 + h_ * (1 - 0.7 * w)], 1) for h_ in (-0.02, 0.24)]), "#F0503F", 0.02)


def chuva(s, a=0.5, n=170, seed=0):
    def f(im):
        H, W = im.shape[:2]; m = np.zeros((H, W), np.float32); g = np.random.default_rng(seed); k = W / 1920
        for i in range(n):
            x, y, v, l = g.random(), g.random(), 2.2 + 1.4 * g.random(), 0.05 + 0.05 * g.random(); yy = (y + v * s.T) % 1.15 - 0.1; xx = (x - 0.18 * yy) % 1.05; p = np.array([(xx * W, yy * H), ((xx - 0.18 * l) * W, (yy + l) * H)]); cv2.line(m, tuple(int(z) for z in np.round(p[0] * 8)), tuple(int(z) for z in np.round(p[1] * 8)), 0.35 + 0.4 * g.random(), max(1, int(2.2 * k)), cv2.LINE_AA, 3)
        im[...] = im + (np.array((225, 238, 255), np.float32) - im) * (m[..., None] * a)
    s.po.append(f)


def onda_y(s, x, y):
    return mar9.alto(s.cen, x, y, s.T)


@cena
def h14(s):
    t = s.t; ot = s.f("cabia", "otavio"); c0 = A(2.0, -24.0); s.acordado = True
    if t < ot - 0.12:                                            # a tempestade
        s.trav(((0.8, -15.2, 1.7), (2.3, -24, 1.55), 50), ((1.0, -15.9, 1.4), (2.2, -24, 1.0), 48)); s.kw["forca"] = (0.55, 0.60, 0.74); s.kw["ceu"] = ("#4A5878", "#8C9AB6", "#66769A", 0.55); q = vai(t, 0.9, ot + 0.3); r = 13 * math.sin(2.6 * t); s.mundo("navio", lambda B: (lambda C_: [B.poe(P * 1, *k, **w) for P, k, w in C_])(gira_grava(lambda G_: barco(G_, True, t), giro(-28) @ giro(0, 0, 0) @ incl_x(10 + r * 0.5 + 38 * q, 9 * math.sin(2.1 * t + 1) - 16 * q), A(*c0, 0.55 + 0.45 * math.sin(2.2 * t) - 1.9 * q), 1.25)), 8.0); chuva(s, 0.65); s.tinta("#B9C4DC", 0.35); s.clarao(0.75 * max(pulso(t, 0.55, 0.16), pulso(t, 0.80, 0.22), pulso(t, 2.0, 0.2)))
        n = A(0.15, -21.6); z = onda_y(s, *n); b = (mv("cima", (0, 0, 0.15)), mv("cima", (0, 0, 0.15))); a = s.pessoa("nilo_j", (*n, z - 4.05 * KA), 176, ("esforco", dict(treme=1.0, pitch=4)), *b, ficha="jovem_sem", extra=JOVEM, som=0, k=KA); agua_de_pe(s, n, 1.0, 0.42); h = a.o_ + a.k_ * (a.M @ A(0, -0.1, 6.55)); chapeu_bebe(s, h, 172 + 5 * math.sin(3 * t), 0.36, ("medo", dict(treme=1.0)), t); return
    v = t - ot + 0.12; p = A(-0.9, -19.0); z = onda_y(s, *p); s.trav(((-1.45, -21.35, z + 0.72), (-0.86, -19.0, z + 0.50), 47), ((-1.30, -20.95, z + 0.66), (-0.88, -19.0, z + 0.50), 45)); s.kw["forca"] = (0.92, 0.92, 0.95); chapeu_bebe(s, A(*p, z + 0.10), 10 + 6 * math.sin(1.6 * t), 0.36, ke(v, (0, ("medo", dict())), (0.7, ("alegre", dict(pitch=6)), 0.3), (1.9, ("sorri", dict(pitch=6, bochecha=0.3)), 0.2)), t, alegre=vai(v, 0.6, 1.0)); agua_de_pe(s, p, 0.9, 0.34); s.tinta(SEPIA, 0.50); s.faiscas((*p, z + 0.5), 0.5, 7, None, "#FFF6D8", 0.10, 4, 60, 0.1, 0.8)


def incl_x(rol, pitch):
    a, b = math.radians(rol), math.radians(pitch); return A([1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]) @ A([math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)])


def gira_grava(f, M, o, k):
    """guarda as peças de uma função que usa B.poe e devolve cada uma já girada e no lugar"""
    class G_:
        def __init__(s): s.L = []
        def poe(s, P, *a, **w): s.L.append((np.asarray(P, float) @ np.asarray(M, float).T * k + o, a, w))
    g = G_(); f(g); return [(P, a if not (len(a) > 1 and isinstance(a[1], float)) else (a[0], a[1] * k, *a[2:]), w) for P, a, w in g.L]


def chapeu_bebe(s, o, gira, k, e, t, alegre=0.0, luz=None):
    """o chapéu do capitão virado para cima, com o Otávio bebê dentro"""
    M = giro(gira); s.obj("chapeu_v", lambda B: Y.capitao(B, None, Q=lambda q: (np.asarray(q, float) @ giro(180, 0, 180).T) + A(0, 0, 0.62)), o, M, k, luz=luz); ev = s.vida("bebe", ex(e), "bebe", 0, 0.22); s.obj("bebe", lambda B: Y.otavio(B, ev, t, bebe=True), A(*o) + A(0, 0, 1.02 * k), giro(gira + 2 * math.sin(2 * t), 0, 3 * math.sin(3 * t) * alegre), 0.68 * k, luz=luz, L=None)


@cena
def h15(s):
    t = s.t; me, vo = s.f("javolto", "me"), s.f("javolto", "volto"); X0, Y0 = -1.3, -2.1; g = P9_solo(X0, Y0); sb = vai(t, vo + 0.15, vo + 1.5) ** 1.6; s.cam(K(t, (0, (-1.75, -6.0, g + 1.20)), (vo, (-1.55, -5.4, g + 1.10)), (s.d, (-1.55, -5.9, g + 1.0))), K(t, (0, (X0 + 0.35, Y0, g + 0.95)), (vo, (X0 + 0.38, Y0, g + 0.90)), (s.d, (X0 + 0.40, Y0, g + 1.35))), 46); s.mar(luz=1.0)
    e = dict(P9.PRENDE[1]); a = s.pessoa("nilo_j", (X0, Y0, g + 3.8 * sb), 40 * (1 - sb), ke(t, (0, dict(e, pitch=-8, gy=-0.4)), (vo + 0.1, dict(e, pitch=14, gy=0.6), 0.25)), kb(t, (0, "solto"), (vo + 0.15, "cima", 0.25)), kb(t, (0, "solto"), (me - 0.1, mv("estica", (0, 0, -0.35)), 0.25), (me + 0.7, "acena", 0.25), (vo + 0.15, "cima", 0.25)), pernas=batendo(t, 13, 0.4) if sb > 0.02 else None, ficha="jovem_sem", extra=JOVEM, chao=g, k=KA, som=0.6 * (sb < 0.02), luz=(1.0, 0.98, 1.0)); q = (X0 + 0.92, Y0 - 0.15); gz = P9_solo(*q); chapeu_bebe(s, A(*q, gz + 0.02), -18, 0.34, ke(t, (0, ("alegre", dict(yaw=-16, pitch=12))), (vo + 0.4, ("pasmo", dict(yaw=-10, pitch=20, gy=0.8)), 0.3), (vo + 1.3, ("triste", dict(pitch=10, gy=0.8, agua=0.5)), 0.4)), t); s.jato(lambda b: A(X0, Y0 - 0.3, g + 1.75 + 3.8 * vai(b, vo + 0.15, vo + 1.5) ** 1.6), t, 40, s.d, 4, (0.012, 0.04), (0, 0, 0.3), 0.25, 0.9, 1.6); s.tinta(SEPIA, 0.50); s.clarao(K(t, (0, 0.6), (0.2, 0)), (255, 244, 214))


def P9_solo(x, y):
    import cenas9_3 as C3
    return C3.solo("mar_fundo", x, y)


@cena
def h15b(s):
    t = s.t; c = A(1.2, -23.0); z = onda_y(s, *c); w = 20 * math.sin(1.1 * t); s.trav(((0.2, -14.6, 4.2), (1.2, -23.5, 0.3), 42), ((0.0, -12.6, 6.0), (1.2, -24.5, 0.2), 48)); s.mundo("botinho", lambda B: [B.poe(P, *a, **k) for P, a, k in gira_grava(lambda G_: barco(G_, False), giro(-30 + w) @ incl_x(4 * math.sin(2.3 * t), 4 * math.sin(1.9 * t)), A(*c, z + 0.22), 0.62)], 6.0); g = -30 + w; s.pessoa("nilo_j", (c[0], c[1], z + 0.05), 40 * math.sin(1.5 * t), ("triste", dict(yaw=24 * math.sin(2.3 * t), agua=0.4)), "olhamao", "solto", ficha="jovem_sem", extra=JOVEM, som=0, k=KA * 0.92); s.tinta(SEPIA, 0.50); s.kw["forca"] = (0.95, 0.94, 0.94)


# ---------------------------------------------------------------- todo dia, durante cinquenta anos
def festa(a, C, Kb):
    SEDE(a, C, Kb); a.parte("cabeca"); P = lambda p: Y.pt(Kb, np.asarray(p, float)); T = E.Tubo([(0.05, 0, 0.86), (0.12, 0, 1.40), (0.20, 0, 1.95)], [0.50, 0.26, 0.015], 26, 28, 4); a.poe(P(T.P), "#FF5D9E"); [a.poe(E.Tubo(P(np.stack([np.cos(q) * r + x, np.sin(q) * r, np.full(25, z)], 1)), 0.045, 40, 8, 0).P, "#FFE45C", 0.01) for q in [np.linspace(0, 2 * np.pi, 25)] for z, r, x in ((1.05, 0.44, 0.08), (1.40, 0.27, 0.12), (1.68, 0.14, 0.16))]; a.poe(P(E.bola((0.20, 0, 1.98), 0.13, 12, 16)), "#5CE0FF")


def natal(a, C, Kb):
    SEDE(a, C, Kb); a.parte("cabeca"); P = lambda p: Y.pt(Kb, np.asarray(p, float)); T = E.Tubo([(0, 0, 0.50), (0.03, 0, 1.00), (0.34, 0, 1.42), (0.82, -0.05, 1.36), (1.05, -0.08, 1.02)], [0.96, 0.74, 0.44, 0.22, 0.10], 40, 34, 5); a.poe(P(T.P), "#E8303A"); q = np.linspace(0, 2 * np.pi, 41); a.poe(E.Tubo(P(np.stack([np.cos(q) * 0.99, np.sin(q) * 0.97, 0.52 + 0.06 * np.sin(-q)], 1)), 0.17, 72, 14, 0).P, "#FFFFFF"); a.poe(P(E.bola((1.08, -0.08, 0.92), 0.19, 14, 18)), "#FFFFFF")


@cena
def h16(s):
    t = s.t; W = [0.0, s.f("ontem", "hoje") - 0.06, s.f("ontem", "amanha") - 0.06, s.f("festas") - 0.08, s.f("festas", "feliz", 1) - 0.06, s.f("festas", "feliz", 2) - 0.06]; i = max(j for j, w in enumerate(W) if t >= w - 1e-6); v = t - W[i]; d = (W + [s.d])[i + 1] - W[i]; s.cam((-1.95, -8.62 + 0.04 * i, 1.80), (0.12, -4.2, 1.73), 45); f = min(0.45, 0.5 * d); bd = kb(v, (0, ((0.62, 0.40, 0.25), (0.62, 0.52, 1.05), "segura", None, None)), (f - 0.12, mv("aponta", (0, 0.05, 0.45)), 0.10), (f + 0.35, "acena", 0.2)); jov = i == 0
    if i == 1:
        s.kw["forca"] = (0.66, 0.70, 0.80); s.kw["ceu"] = ("#7F93AC", "#C4D0DC", "#9DB0C4", 0.55); chuva(s, 0.7)
    if i in (2, 5):
        s.kw["forca"] = (0.34, 0.38, 0.62); s.kw["ceu"] = ("#131A4C", "#3B4190", "#232A6A", 0.6)
    fi = ("nilo_j", "jovem_sem", JOVEM) if jov else ("nilo", "nilo", SEDE) if i < 3 else (("nilo", "nilo_sem", festa) if i == 3 else ("nilo", "nilo_sem", natal) if i == 4 else ("nilo", "nilo", SEDE)); lz = (0.55, 0.58, 0.80) if i in (2, 5) else (0.80, 0.84, 0.92) if i == 1 else None
    a = s.pessoa(fi[0] + str(i), (0.05, -4.20, PIER_Z), 4, ("alegre" if i != 1 else "firme", dict(pitch=3)), "cima" if i > 2 else "solto", bd, ficha=fi[1], extra=fi[2], chao=PIER_Z, k=KA, luz=lz, inclina=0.08 * pulso(v, f - 0.1, 0.4))
    if v < f - 0.04:
        pao_mao(s, a, 1, bd)
    else:
        w = v - f + 0.04; s.obj("pao", lambda B: Y.pao(B), lanca(w, (0.45, -4.9, 2.35), (-0.9, -8.6, 0.6), 0.9, 0.5), giro(200 * w, 380 * w, 40), 0.27)
    if i == 5:
        for j, (x, z, c) in enumerate(((-5.5, 7.2, "#FF9AD0"), (1.0, 8.6, "#FFE45C"), (6.0, 6.8, "#7FE8FF"), (-1.5, 6.0, "#9BFFB0"))):
            u = v - 0.12 * j
            if u > 0:
                s.brilho((x, 9.0, z), 5.2 * (1 - math.exp(-5 * u)), c, max(0, 1.1 - 0.7 * u), img="fogos", rot=20 * j)
    if i == 3:
        s.papelinhos((0.1, -4.4, 2.4), v, 34, 4, 1.1, 2.0, 1.2, PIER_Z)
    if i == 4:
        g = np.random.default_rng(3)
        for j in range(60):
            z = g.random(4); s.placa("bola", (-3 + 6 * z[0], -7.4 + 5 * z[1], 0.6 + ((z[2] - 0.20 * s.T) % 1.0) * 3.4), 0.045 + 0.03 * z[3], cor="#FFFFFF")
    s.clarao(0.85 * max(0, 1 - v / 0.10))


@cena
def h17(s):
    t = s.t; s.trav(((-1.45, -0.6, 2.05), (1.35, -9.0, 1.50), 50), ((-1.25, -1.25, 2.0), (1.45, -9.0, 1.72), 49)); sol_poente(s, 0.95, k=1.35); s.pessoa("nilo", (0.42, -4.15, PIER_Z), 2, ("carinho", dict(yaw=-6)), "solto", "coracao", extra=SEDE, chao=PIER_Z); tapado(s, (-0.52, -4.05, PIER_Z), 12, ke(t, (0, ("carinho", dict(yaw=20)))), "solto", "solto", 5, "carinho", chao=PIER_Z); gaivotas(s, [((8.0, -30.0, 7.0), (-1.2, 0.1), 0.6)])


@cena
def h18(s):
    t = s.t; ai, cr, po = s.f("ainda"), s.f("cresceu1"), s.f("cresceu1", "pouquinho"); w = K(t, (ai - 0.35, 0.0), (ai + 0.25, 1.0), (cr - 0.15, 1.0), (cr + 0.35, 0.0)); s.cam(A(-2.65, -7.8, 1.86) * (1 - w) + A(-1.95, -7.60, 2.02) * w, A(0.0, -4.2, 1.86) * (1 - w) + A(0.12, -4.15, 1.97) * w, 46 - 2 * w); sol_poente(s, 1.0); q = vai(t, po - 0.15, po + 0.15); r = vai(t, po + 0.55, po + 0.95)
    s.pessoa("nilo", (0.46, -4.10, PIER_Z), -28, ke(t, (0, ("triste", dict(yaw=-10, agua=0.4))), (s.f("guardou", "guardou"), ("pasmo", dict(yaw=-12, agua=0.6)), 0.2), (ai, ("chora", dict(yaw=-10, abre=0.0)), 0.25), (cr + 0.3, ("chorafeliz", dict(yaw=-10)), 0.25), (po + 0.75, ("duvida", dict(yaw=-14, pitch=8)), 0.2)), kb(t, (0, "coracao"), (cr + 0.4, "boca", 0.25)), kb(t, (0, "solto"), (ai, "coracao", 0.3)), extra=SEDE, chao=PIER_Z)
    pq = mistura_b(mv("guarda", (0.10, -0.15, 0.10)), "aberto", r); tapado(s, (-0.58, -4.30, PIER_Z), 38, ke(t, (0, ("carinho", dict(yaw=12, pitch=8))), (cr, ("sorri", dict(yaw=12, pitch=8)), 0.2), (po + 0.55, ("sem_graca", dict(yaw=0, gx=-0.7, pitch=4)), 0.2)), kb(t, (0, "solto"), (s.f("guardou", "ele"), "aberto", 0.3), (ai, "solto", 0.3), (po - 0.15, pq, 0.2)), kb(t, (0, "solto"), (s.f("guardou", "ele"), "aberto", 0.3), (ai, "solto", 0.3), (po - 0.15, pq, 0.2)), 5, ke(t, (0, "triste"), (cr, "sem_graca", 0.2)), chao=PIER_Z)
