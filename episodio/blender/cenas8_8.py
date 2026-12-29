"""EP08, capítulo 7: todo mundo lembra - a escola, a pracinha, o recado final e a cena extra."""
from diretor import *
from cenas8_1 import COLO, ri, roda
from cenas8_2 import soco_like, turma, escreve
from cenas8_3 import lembranca
from cenas8_5 import sentada, eu, mesa_bolo, EU, VO

SENTA = sentado(0.4575, KC)[0]
BANCOS = [("c3", 2.45, 1.83, 0), ("c5", 3.60, 1.83, 0), ("menina", 3.00, 0.47, 180), ("colega", 3.95, 0.47, 180), ("c4", 2.35, -1.67, 0), ("c1", 3.50, -1.67, 0), ("c2", 2.70, -3.03, 180), ("c6", 3.75, -3.03, 180)]


def fita(f):
    """criança sentada olhando parada para um lado; f = 0 a 24 -> cabeça de -72 a 72 graus"""
    z, p = sentado(0.4575, KC); return dict(e=("pasmo", dict(yaw=(f - 12) * 6, olho=1.10, boca_w=0.045)), be=mv("mesa", (0, 0, 0.12)), bd=mv("mesa", (0, 0, 0.12)), pernas=p, inclina=0.05)


def senta_ri(f, ap=0):
    z, p = sentado(0.4575, KC); q = ri(f, ap); q["pernas"] = p; q["sobe"] = 0; return q


def bancos(s, alvo, q=1.0, quem=range(8), rindo=False):
    for i in quem:
        n, x, y, g = BANCOS[i]
        if rindo:
            s.figurante("bri_" + n, n, (x, y, SENTA), g, int(s.T * 13 + i * 4) % 12, lambda f, a=i % 4: senta_ri(f, a), som=0.0)
        else:
            d = (rumo((x, y), alvo) - g + 180) % 360 - 180; s.figurante("olha_" + n, n, (x, y, SENTA), g, 12 + int(round(max(-72, min(72, d)) * q / 6)), fita, som=0.0)


# ---------------------------------------------------------------- a escola, no outro dia
@cena
def i1(s):
    to = s.f("outrodia", "todo") - 0.05; p, g, L, v = caminho(s.t, (0, (5.30, -0.60)), (2.55, (2.75, -0.60)), (3.0, (2.45, -0.60)), (3.05, (2.44, -0.60))); an = v > 0.25; b = bracos_andar(L); s.trav(((-0.95, -0.72, 1.34), (5.6, -0.62, 1.02), 56), ((0.05, -0.68, 1.28), (5.6, -0.60, 1.00), 52)); [bancos(s, p, vai(s.t, to + 0.09 * (i % 4), to + 0.09 * (i % 4) + 0.28), (i,)) for i in range(8)]
    s.ele((*p, 0), -90, ke(s.t, (0, ("alegre", {})), (to + 0.25, ("susto", dict(olho=1.1)), 0.2), (to + 0.9, ("sem_graca", dict(yaw=22 * math.sin(3.2 * s.t))), 0.3)), b[0] if an else kb(s.t, (0, "solto"), (to + 0.9, mv("acena", (0.10 * math.sin(12 * s.t), -0.1, -0.35)), 0.3)), b[1] if an else "solto", pernas=passos(L) if an else None, sobe=0.06 * abs(math.sin(L / (1.04 * KV) * math.pi)) if an else 0)


@cena
def i2(s):
    ca = s.f("olhala", "é") - 0.1; a = math.sin(15 * s.t); s.trav(((1.45, -2.55, 1.22), (2.02, -0.10, 1.02), 52), ((1.55, -2.25, 1.22), (2.00, -0.10, 1.05), 49)); bancos(s, (2.6, -0.4), 1.0, (0, 1, 3), rindo=s.t > ca + 0.5); s.pessoa("menina", (1.45, -0.05, 0), 38, ke(s.t, (0, ("alegre", dict(olho=1.2))), (ca + 0.2, ("rimuito", {}), 0.2), yaw=12), mv("aponta", (0.05 * a, 0, 0.10 + 0.05 * a)), kb(s.t, (0, "bochecha"), (ca, mv("coca", (0.05 * a, 0, 0)), 0.2)), k=KC, sobe=0.10 * abs(math.sin(9 * s.t))); s.ele((2.62, -0.20, 0), -42, ke(s.t, (0, ("medo", dict(boca_c=0.4))), (ca + 0.2, ("vergonha", {}), 0.25), yaw=-8), kb(s.t, (0, "solto"), (ca + 0.2, "bochecha", 0.25)), "solto")


@cena
def i3(s):
    co, re, fz = s.f("coca") - 0.05, s.f("coca", "respira") - 0.1, s.f("coca", "faz") - 0.15; a = math.sin(16 * s.t); r = vem(s.t, re, re + 1.35); s.trav(((0.35, -3.45, 1.32), (0.05, -0.35, 1.02), 52), ((0.25, -2.75, 1.26), (0.10, -0.35, 1.08), 48)); roda(s, (0, 1, 6, 7), 1.15) if False else None
    for i, (n, x, y, g) in enumerate((("c5", 1.05, 1.35, -30), ("c6", -1.10, 1.40, 28), ("menina", -1.75, 0.55, 58), ("c1", 1.95, 0.65, -62))):
        s.figurante("pe_" + n, n, (x, y, 0), g, 0, lambda f: dict(e=("pasmo", dict(olho=1.08, boca_w=0.05)), be="solto", bd="solto"))
    s.ele((0.02, -0.35, 0), 4, ke(s.t, (0, ("sem_graca", {})), (re, ("calmo", dict(palp=1.0, pitch=8)), 0.3), (re + 1.25, ("sorri", {}), 0.25), (fz, ("malandro", dict(yaw=34, gx=0.5)), 0.25), (fz + 0.95, ("malandro", dict(yaw=0, pitch=-4, abre=0.05)), 0.2)), "solto", kb(s.t, (0, "solto"), (co, mv("coca", (0.06 * a, 0, 0.03 * a)), 0.2), (re - 0.1, "solto", 0.35), (fz + 0.35, mv("pede", (0.35, 0.15, 0.25)), 0.3)), sobe=0.14 * r, inclina=-0.07 * r)
    s.pessoa("colega", (0.98, -0.28, 0), -34, ke(s.t, (0, ("pasmo", dict(yaw=-24))), (fz + 0.5, ("susto", dict(yaw=-24)), 0.2)), "bandeja", "bandeja", k=KC, extra=lambda B, C, Kb: E.bandeja(B, giro(0, 2, 0), (0, -1.42, 2.36), 1.0))


@cena
def i4(s):
    u = s.t; cai = 0.30; q = vai(u, 0.0, cai, 2); s.trav(((0.10, -3.05, 1.30), (0.0, -0.35, 1.32), 60), ((0.0, -3.55, 1.32), (0.0, -0.30, 1.04), 58)); roda(s, (1, 3, 4, 5, 6, 7) if u > 0.3 else (6, 7), 1.0); a = math.sin(9 * u)
    s.ele((0.0, -0.35, 0), 6 * a * (u > cai), ke(s.t, (0, ("alegre", dict(pitch=10, gy=0.6))), (cai, ("rimuito", dict(abre=0.12)), 0.08), rol=6 * a * (u > 0.5)), kb(s.t, (0, "cima"), (cai + 0.10, "vitoria", 0.15), (1.25, mv("barriga", (0, 0, 0.06 * a)), 0.25)), kb(s.t, (0, "cima"), (cai + 0.10, "vitoria", 0.15), (1.25, mv("aberto", (-0.3, 0.1, 0.2)), 0.25)), mac=(0.5 + 1.6 * vem(u, cai - 0.02, cai + 0.55)) if u > cai - 0.05 else False, sobe=0.22 * abs(math.sin(7 * u)) * vai(u, 0.5, 0.8))
    s.pessoa("amigo", (0.86, -0.18, 0), -22, ("rimuito", dict(rol=7, abre=0.12)), mv("aberto", (-0.25, 0.1, 0.25)), "barriga", k=KC, sobe=0.10 * abs(math.sin(8 * u))); s.pessoa("menina", (-0.95, -0.12, 0), 26, ("rimuito", dict(rol=-6, abre=0.12)), mv("reza", (0.1 * abs(a), 0, 0)), mv("reza", (0.1 * abs(a), 0, 0)), k=KC, sobe=0.10 * abs(math.sin(8 * u + 1)))
    if u < cai + 0.02:
        s.obj("prato", lambda B: (B.poe(Corpo([(-0.10, 0.34, 0.34, 0, 0), (0.06, 0.62, 0.62, 0, 0)], 6, 40, 2, 2, tampa=0.02).P, "#4F8DE6"), E.monte(B, lambda p: np.asarray(p, float) * A(1.25, 1.25, 1.2) + A(0, 0, 0.02), 1.0)), (0.0, -0.42, 1.98 - 0.20 * q), giro(0, 0, 176 * q), 0.27)
    elif u < 1.1:
        w = u - cai; s.obj("fios", lambda B: E.fios_voando(B, 0.18 + 0.55 * w, (0, 0, 0), 0.9, 11, 14, 0.9), (0, -0.42, 1.75 - 1.1 * w * w)); s.brilho((0, -0.5, 1.72), 0.5 + 3 * w, "#FFF2B0", max(0, 0.9 - 2.2 * w), img="raios", rot=60 * w)
    s.faiscas((0, -0.5, 1.4), 1.3, 16, u - 0.35, dura=2.0, tam=0.13)


@cena
def i5(s):
    um, du, de = s.f("pracima", "uma") - 0.02, s.f("pracima", "duas") - 0.02, s.f("pracima", "dez") - 0.02; J = [(0.42, 0.62, 0.55), (um, 0.95, 0.95), (du, 0.95, 1.05)] + [(de + 0.46 * i, 0.46, 0.62 + (0.75 if i == 0 else 0)) for i in range(6)]; h = am = 0.0; n = 0
    for t0, d, H in J:
        u = (s.t - t0) / d
        if 0 <= u <= 1:
            h = H * 4 * u * (1 - u); am = math.sin(math.pi * u); n = J.index((t0, d, H))
    zoom = vai(s.t, de - 0.3, de + 0.5); s.cam((0.35 - 0.10 * s.t, -4.15 + 0.10 * s.t - 0.35 * zoom, 0.92), (0.0, -0.1, 1.55 + 0.08 * zoom), 68); a = math.sin(8 * s.t); z = 1.60 + 0.86 * h; mo = lambda f: dict(e=("rimuito", dict(pitch=16, gy=0.8)), be=mv("cima", (0.05, -0.1, 0.02 * f - 0.18)), bd=mv("cima", (0.05, -0.1, 0.02 * f - 0.18)), sobe=0.016 * f)
    for i, (q, x, y) in enumerate((("c1", -0.85, 0.36), ("c5", 0.80, 0.42), ("c6", 0.0, 0.62), ("menina", -1.10, -0.42), ("colega", 1.32, -0.12), ("c3", -0.38, 0.55))):
        s.figurante("joga_" + q, q, (x, y, 0), rumo((x, y), (0, -0.1)) * 0.75, int(round(9 * (1 - am))), mo)
    s.pessoa("amigo", (0.98, -0.78, 0), 126, ("rimuito", dict(pitch=16)), "cima", "cima", k=KC, sobe=0.25 * (1 - am))
    s.ele((0.02, -0.08, z - 2.6 * KV), 90, ("rimuito", dict(abre=0.14, yaw=-66 + 10 * a, pitch=6)), mv("aberto", (0.1, 0.2 * a, 0.4)), mv("aberto", (0.1, -0.2 * a, 0.4)), incl=(-(82 - 16 * a * am), 5 * a), piv=(0, 0, 2.6), pernas=((0.30 * a, 0.12), (-0.30 * a, 0.12)), chao=0.0, som=0.5, mac=0.35 + 0.35 * abs(a))
    for t0, f, img, x, y in ((um, 1.0, "vez1", 0.16, 0.30), (du, 1.0, "vez2", 0.84, 0.30), (de, 1.9, "n10", 0.17, 0.30)):
        w = s.t - t0; (s.letra(img, x, y, 0.52 * mola(w / 0.14, 0.35), 1 - vai(w, f - 0.25, f), 7 * math.sin(14 * w) * math.exp(-3 * w)) if 0 < w < f else None)
    s.faiscas((0, -0.4, 1.9), 1.6, 18, None, dura=60, tam=0.09)


@cena
def i6(s):
    es, im = s.f("ritanto", "esquece") - 0.1, s.f("ritanto", "importante") - 0.2; q = vai(s.t, es, es + 0.6); a = math.sin(6.5 * s.t) * (1 - 0.8 * vai(s.t, im, im + 0.3)); s.trav(((0.75, -3.25, 1.30), (0.22, -0.35, 0.62), 54), ((0.28, -2.60, 1.12), (0.04, -0.35, 0.80), 53)); roda(s, (0, 1, 6, 7), 1.18)
    s.ele((-0.10, -0.38, COLO[0]), 8, ke(s.t, (0, ("rimuito", dict(abre=0.13))), (es + 0.3, ("ri", {}), 0.3), (im, ("pensa", dict(gy=0.7, gx=0.4)), 0.25), (im + 0.75, ("duvida", dict(pitch=-2)), 0.2), rol=7 * a, pitch=8 * abs(a)), kb(s.t, (0, mv("barriga", (0, 0, 0.06 * a))), (im, "solto", 0.3)), kb(s.t, (0, mv("barriga", (0.05, 0, 0.10 - 0.06 * a))), (im, "queixo", 0.3)), pernas=COLO[1], tomba=9 * a, mac=0.35 + 0.35 * abs(a), chao=0.0)
    nc = no_chao(KC); s.pessoa("amigo", (0.98, -0.30, nc[0]), -26, ("rimuito", dict(abre=0.12, rol=-8 * a, pitch=10)), mv("barriga", (0, 0, 0.05 * a)), kb(s.t, (0, mv("aponta", (0.05 * a, 0, 0.1 * a)))), pernas=nc[1], tomba=-10 * a, k=KC, chao=0.0); (s.placa("interroga", (0.24, -0.45, 1.62 + 0.03 * math.sin(4 * s.t)), 0.20 * mola((s.t - im - 0.05) / 0.2, 0.3), rot=8 * math.sin(3 * s.t), M=np.eye(3)) if s.t > im + 0.05 else None)


# ---------------------------------------------------------------- a prova
MINHA = A(-0.95, 0.75 - 0.44, 0.0); ZP_, PP_ = sentado(0.455, KV, 0.34); PROF = A(-0.72, 1.62, 0.0)


def prova(s, risca=0.0):
    s.obj("prova", lambda B: E.papel(B, (0, 0, 0)), (-0.95, 0.70, 0.752), giro(180, -88, 0), 0.27, som=0.0)


def meu_lugar(s, e, be="mesa", bd="mesa", gira=180, **kw):
    return s.ele(MINHA + A(0, 0, ZP_), gira, e, be, bd, pernas=PP_, chao=0.0, som=0.0, **kw)


@cena
def i7(s):
    mo, va = s.f("mocinho") - 0.05, s.f("mocinho", "vai") - 0.1; a = math.sin(11 * s.t); s.trav(((0.42, -1.25, 1.52), (-0.72, 1.45, 1.16), 52), ((0.22, -0.95, 1.46), (-0.76, 1.45, 1.20), 48)); turma(s, (0, 4, 5, 6)); prova(s)
    s.pessoa("prof", PROF, 14, ke(s.t, (0, ("firme", {})), (mo + 0.2, ("malandro", dict(palp=0.4)), 0.2), (va, ("firme", dict(sa_e=-3, sa_d=-3)), 0.2), (s.ff("mocinho"), ("malandro", {}), 0.25), yaw=-4), kb(s.t, (0, "cintura")), kb(s.t, (0, "solto"), (mo, mv("apontacima", (0.12 * a, 0, 0)), 0.2), (va, mv("aponta", (-0.1, 0, -0.45 + 0.08 * a)), 0.18), (s.ff("mocinho") + 0.05, "cintura", 0.25)), k=KA); meu_lugar(s, ke(s.t, (0, ("susto", {})), (0.6, ("sem_graca", dict(pitch=14)), 0.3)), "mesa", kb(s.t, (0, "mesa"), (va + 0.3, "coca", 0.3)))


@cena
def i8(s):
    qu, es = s.f("queria") - 0.05, s.f("queria", "esquecesse") - 0.1; s.trav(((-0.42, 2.55, 1.42), (-0.92, 0.32, 1.13), 54), ((-0.58, 2.28, 1.42), (-0.92, 0.32, 1.17), 51)); turma(s, (4, 5, 6, 7)); prova(s); meu_lugar(s, ke(s.t, (0, ("cansado", dict(pitch=-6))), (qu + 0.3, ("pensa", dict(gy=0.8, gx=-0.3)), 0.25), (es, ("malandro", dict(gy=0.6)), 0.25)), kb(s.t, (0, "bochecha"), (es, "mesa", 0.25)), kb(s.t, (0, mv("caneta", (0, 0, -0.1))), (es, mv("apontacima", (0.03 * math.sin(9 * s.t), 0, -0.2)), 0.25)), gira=186)
    if s.t > es + 0.25:
        w = s.t - es - 0.25; [s.brilho((-1.52 + 0.10 * math.sin(3 * w + i * 2), 0.20, 1.05 + 0.10 * i + 0.25 * w), 0.16, "#FFE27A", 0.9 * vem(w - 0.08 * i, 0, 0.8), img="faisca", rot=40 * i) for i in range(4)]


@cena
def i9(s):
    q = mola((s.t - 0.03) / 0.24, 0.3); a = math.sin(14 * s.t); s.trav(((-0.92, 2.50, 1.40), (-1.15, 0.30, 1.20), 55), ((-1.00, 2.34, 1.38), (-1.17, 0.30, 1.21), 53)); turma(s, (4, 5, 6, 7)); prova(s); meu_lugar(s, ke(s.t, (0, ("malandro", {})), (0.12, ("susto", dict(olho=1.25, yaw=30)), 0.10)), kb(s.t, (0, "mesa"), (0.12, "guarda", 0.1)), kb(s.t, (0, "apontacima"), (0.12, "guarda", 0.1)), gira=184); s.estrela((-1.68, 0.42, 0.55 + 0.72 * q), 172, ("alegre", dict(abre=0.06, olho=1.15, yaw=14, palp=0.0)), "segura", mv("caneta", (0.05 * a, 0, 0.12)), brilha=0.45, roda=7 * a * (1 - q * 0.5), prancheta=True, caneta=True); s.faiscas((-1.68, 0.6, 1.25), 0.6, 14, s.t - 0.05, dura=1.4, tam=0.12)


@cena
def i10(s):
    n2 = s.f("nadanao", "nada") - 0.08; fi = s.ff("nadanao") + 0.1; a = math.sin(24 * s.t); s.trav(((-0.95, 2.62, 1.42), (-1.10, 0.30, 1.14), 54), ((-0.98, 2.45, 1.40), (-1.10, 0.30, 1.14), 52)); turma(s, (4, 5, 6, 7)); prova(s); ag = mv("cima", (0.28 * a, -0.5, -0.75)); sm = fi - 0.05
    meu_lugar(s, ke(s.t, (0, ("susto", dict(olho=1.2, abre=0.10))), (n2, ("medo", dict(abre=0.05, yaw=18)), 0.12), (fi, ("esforco", dict(pitch=-20, gy=-0.8)), 0.15)), kb(s.t, (0, ag), (n2 + 0.2, mv("aberto", (-0.3 + 0.1 * a, -0.1, 0.1)), 0.15), (fi, "mesa", 0.15)), kb(s.t, (0, ag), (n2 + 0.2, mv("aberto", (-0.3 + 0.1 * a, -0.1, 0.1)), 0.15), (fi, mv("caneta", (-0.10 + 0.12 * math.sin(30 * s.t), 0, -0.12 + 0.05 * a)), 0.12)), gira=184, sobe=0.10 * vem(s.t, 0, 0.35))
    d = vai(s.t, sm, sm + 0.55, 2); s.estrela((-1.68 - 0.1 * d, 0.42, 1.27 - 1.15 * d), 172, ke(s.t, (0, ("alegre", dict(olho=1.1))), (0.25, ("triste", dict(yaw=12)), 0.2), (n2 + 0.6, ("malandro", dict(yaw=10, palp=0.35)), 0.25)), "segura", kb(s.t, (0, "caneta"), (0.4, "solto", 0.3)), brilha=0.35, prancheta=True, caneta=s.t < 0.45) if d < 0.98 else None; (s.faiscas((-1.75, 0.5, 0.8), 0.4, 10, s.t - sm - 0.3, dura=1.0, tam=0.10) if s.t > sm + 0.3 else None)


# ---------------------------------------------------------------- a pracinha: quem ama nunca fica sozinho
ROSTOS = [("mae", -1.02, 0.55, 20), ("avo", 1.10, 0.62, -20), ("zeca", 1.92, 0.75, -30), ("amigo", 0.62, 0.02, -14), ("menina", -1.80, 0.40, 34)]


def familia(s, e, bracos, q=1.0, quem=range(5), alvo=None):
    for i in quem:
        n, x, y, g = ROSTOS[i]; be, bd = bracos(i); g = g if alvo is None else rumo((x, y), alvo); k = dict(mae=KM, avo=KA, zeca=KA).get(n, KC); f = 0.06 * abs(math.sin(7.5 * s.t + i * 1.3)) * q; (s.mae((x, y, f * 0.3), g, e(i), be, bd) if n == "mae" else s.pessoa(n, (x, y, 0), g, e(i), be, bd, k=k, sobe=f))


@cena
def j1(s):
    tb, dq = s.f("tomboesquecido", "tombo") - 0.10, s.f("tomboesquecido", "do", 0); ch = tb + 0.10; s.trav(((-1.9, -4.35, 1.42), (-0.3, 0.1, 0.92), 56), ((-0.35, -4.05, 1.25), (0.05, 0.1, 0.90), 54)); p, g, L, v = caminho(s.t, (0, (-3.3, -0.75)), (ch - 0.42, (-0.40, -0.55)), (ch, (-0.02, -0.50)), (ch + 0.05, (0, -0.50))); c = corrida(L); w = s.t - ch; ri_ = w > 0.35
    s.obj("bola", lambda B: B.poe(bola((0, 0, 0), 0.42, 20, 32), "#F4F6FF"), (-0.30 + 2.3 * max(0, w + 0.42) * math.exp(-0.5 * max(0, w + 0.42)), -0.62, 0.118 + 0.25 * abs(math.sin(4 * max(0, w + 0.42))) * math.exp(-1.6 * max(0, w + 0.42))), giro(0, 300 * s.t), KV)
    if w < -0.42:
        s.ele((*p, 0), g, ("alegre", dict(abre=0.10)), c["be"], c["bd"], pernas=c["pernas"], sobe=c["sobe"], inclina=0.18)
    elif w < 0:
        u = (w + 0.42) / 0.42; s.ele((*p, 0.42 * 4 * u * (1 - u) * 0.6 + COLO[0] * u), 90 - 76 * u, ("susto", dict(abre=0.13, olho=1.2)), mv("aberto", (0, 0, 0.35)), mv("aberto", (0, 0, 0.35)), incl=(-34 * math.sin(math.pi * u), 0), piv=(0, 0, 1.6), pernas=((0.5 * (1 - u), 0.25), (0.5, 0.35)), chao=0.0)
    else:
        a = math.sin(8 * s.t); aj = vai(s.t, s.d - 1.15, s.d - 0.35); s.ele((0.0, -0.50, COLO[0]), 14, ke(s.t, (0, ("esforco", {})), (ch + 0.35, ("rimuito", dict(abre=0.12)), 0.2), rol=5 * a), kb(s.t, (0, "solto"), (ch + 0.4, mv("coca", (0.04 * a, 0, 0)), 0.25)), kb(s.t, (0, "solto"), (ch + 0.4, "barriga", 0.25), (s.d - 1.1, mv("aponta", (0.2, 0, 0.55)), 0.3)), pernas=COLO[1], chao=0.0, tomba=3 * a); (([s.brilho((0.55 * math.cos(i * 0.9) * (0.4 + w), -0.5 + 0.3 * math.sin(i * 0.9) * (0.4 + w), 0.10 + 0.2 * w), 0.16, "#E9DCC2", max(0, 0.6 - 1.2 * w), img="bola") for i in range(8)]) if w < 0.5 else None)
    am = lambda i: ("solto", "solto") if not ri_ else (("coracao", "boca"), ("barriga", "bochecha"), ("barriga", mv("aponta", (0, 0, 0))), (mv("aponta", (0, 0, -0.30)), "barriga"), (mv("reza", (0.08, 0, 0)), mv("reza", (0.08, 0, 0))))[i]
    familia(s, lambda i: ("rimuito", dict(rol=5 * math.sin(7 * s.t + i), abre=0.10)) if ri_ else ("susto", {}) if w > -0.42 else ("alegre", {}), am, 1.6 if ri_ else 0.3, alvo=(0, -0.5)); s.bicho("cao", (-0.95, -0.42, 0.10 * abs(math.sin(8 * s.t)) * ri_), 62, ("alegre", {}), rabo=0.9 * math.sin(16 * s.t), lingua=1.0, orelha=0.3)


@cena
def j2(s):
    nu = s.f("quemama", "nunca") - 0.1; fo = s.ff("quemama") + 0.42; a = math.sin(6 * s.t); s.trav(((0.9, -4.7, 1.45), (0.05, 0.25, 1.02), 52), ((0.15, -4.15, 1.32), (0.05, 0.25, 0.98), 54)); q = vai(s.t, 0.05, 0.75); g = lambda i: (ROSTOS[i][1] * (1.5 - 0.5 * q))
    for i, (n, x, y, gi) in enumerate(ROSTOS):
        x = x * (1.55 - 0.72 * q); e = ke(s.t, (0, ("feliz", dict(abre=0.08))), (nu, ("alegre", {}), 0.3), (fo - 0.35, ("feliz", dict(abre=0.12)), 0.2), rol=(-6 if x > 0 else 6) * q); dentro, fora = mv("abraco", (0.30, 0.0, 0.10)), kb(s.t, (0, "solto"), (nu + 0.1 * i, mv("vitoria", (0, 0, 0.05 * a)) if n not in ("mae", "avo") else mv("acena", (0.10 * a, 0, 0)), 0.3)); be, bd = (fora, dentro) if x < 0 else (dentro, fora); k = dict(mae=KM, avo=KA, zeca=KA).get(n, KC); (s.mae((x, y, 0), gi * 0.7, e, be, bd) if n == "mae" else s.pessoa(n, (x, y, 0), gi * 0.7, e, be, bd, k=k, sobe=0.05 * abs(math.sin(5 * s.t + i))))
    s.ele((-0.10, -0.22, 0), 2, ke(s.t, (0, ("rimuito", {})), (0.9, ("carinho", dict(agua=0.4)), 0.4), (nu, ("sorri", {}), 0.3), (fo - 0.35, ("rimuito", dict(abre=0.12)), 0.2)), mv("aberto", (-0.35, 0.15, 0.10)), mv("aberto", (-0.35, 0.15, 0.10))); s.bicho("cao", (-0.92, -0.62, 0), 24, ("alegre", {}), rabo=0.9 * math.sin(14 * s.t), lingua=1.0, senta=1.0); s.brilho((0, 1.8, 1.3), 5.0, "#FFE9A8", 0.14 + 0.10 * q); w = s.t - fo
    if w > 0:
        s.clarao(1.0 - vai(w, 0.05, 0.40), (255, 255, 255)); m = vai(w, 0.05, 0.35); s.po.append(lambda im: moldura(im, m))


def moldura(im, m):
    """vira foto: borda branca que entra"""
    h, w = im.shape[:2]; b = int(round(0.026 * w * m))
    if b > 0:
        c = 250 if im.max() > 2 else 0.98; im[:b], im[h - int(b * 1.5):], im[:, :b], im[:, w - b:] = c, c, c, c
    return im


# ---------------------------------------------------------------- o recado do final
@cena
def k2(s):
    se, oq, sa = s.f("evoce2", "se") - 0.1, s.f("oquefaria") - 0.08, s.f("oquefaria", "eu") - 0.1; a = math.sin(5 * s.t); s.trav(((0.45, -3.55, 1.28), (0.0, 0.0, 0.98), 48), ((0.10, -2.95, 1.24), (0.0, 0.0, 1.02), 46)); s.iris(1.3 * vai(s.t, 0.0, 0.42) if s.t < 0.44 else 2, 0.5, 0.5, (24, 14, 58))
    s.ele((0, 0, 0), 4 * math.sin(1.1 * s.t), ke(s.t, (0, ("alegre", {})), (se, ("duvida", dict(rol=6)), 0.3), (se + 1.5, ("triste", {}), 0.3), (oq, ("alegre", dict(olho=1.12)), 0.2), (sa, ("feliz", {}), 0.25)), kb(s.t, (0, "solto"), (se, mv("ombros", (0.05, 0, 0.1 + 0.05 * a)), 0.3), (oq, "cintura", 0.3), (sa, "coracao", 0.3)), kb(s.t, (0, mv("aponta", (0, 0, 0.05 * a))), (se, mv("ombros", (0.05, 0, 0.1 - 0.05 * a)), 0.3), (oq, mv("aponta", (0, 0, 0.05 * a)), 0.2), (sa, "coracao", 0.3)), quem="narr", sobe=0.06 * abs(math.sin(4 * s.t)))
    for i, (x, z, t0) in enumerate(((-0.95, 1.45, 0.3), (0.98, 1.62, 0.55), (-1.25, 0.85, 1.0), (1.28, 0.92, 1.35))):
        u = s.t - t0; (s.placa("interroga", (x, 0.35, z + 0.05 * math.sin(2.2 * s.t + i * 2)), (0.30 if i < 2 else 0.24) * mola(u / 0.22, 0.3), rot=9 * math.sin(1.8 * s.t + i), a=1 - vai(s.t, s.d - 0.35, s.d - 0.05), M=np.eye(3)) if u > 0 else None)


@cena
def k3(s):
    s.trav(((-0.12, -4.75, 1.28), (-0.16, 0.0, 0.88), 55), ((-0.12, -4.45, 1.20), (-0.16, 0.0, 0.86), 55)); soco_like(s, s.f("like2", "like") + 0.10, s.f("like2", "inscreve") + 0.12, 99, espelho=-1); co, li = s.f("like2", "comenta"), s.f("like2", "deixa")
    q = vai(s.t, co, co + 0.2) * (1 - vai(s.t, li - 0.15, li + 0.1)); (s.letra("comenta", 0.5, 0.90 + 0.018 * math.sin(9 * s.t), 0.72 * mola((s.t - co) / 0.2, 0.2), q) if q > 0.01 else None)


@cena
def k4(s):
    tc = s.f("valeu", "tchau") - 0.12; a, b = math.sin(9 * s.t), math.sin(9 * s.t + 1.2); s.trav(((0.0, -4.65, 1.36), (0.0, 0.0, 1.09), 55), ((0.0, -4.40, 1.34), (0.0, 0.0, 1.10), 55)); al = ("feliz", dict(abre=0.10)); ac = lambda f=0: mv("acena", (0.14 * math.sin(9 * s.t + f), 0, 0)); on = vai(s.t, 0.0, 0.3)
    s.ele((0, -0.35, 0), 3 * a, ke(s.t, (0, ("alegre", {})), (1.4, ("feliz", {}), 0.25), (tc, ("rimuito", dict(abre=0.12)), 0.15)), kb(s.t, (0, "vitoria"), (1.3, "cintura", 0.25), (tc, ac(1), 0.2)), kb(s.t, (0, "vitoria"), (1.3, ac(), 0.25)), quem="narr", sobe=0.12 * abs(math.sin(5 * s.t))); s.pessoa("amigo", (0.98, -0.05, 0), -12, al, "barriga", ac(1), k=KC, sobe=0.08 * abs(b)); s.mae((-0.98, 0.20, 0), 12, al, ac(2), "coracao"); s.pessoa("avo", (1.78, 0.35, 0), -20, al, "coracao", ac(3), k=KA); s.pessoa("zeca", (-1.80, 0.35, 0), 20, al, ac(0.5), "solto", k=KA); s.bicho("cao", (-0.52, -0.72, 0), 22, ("alegre", {}), rabo=0.9 * math.sin(15 * s.t), lingua=1.0, senta=1.0); s.estrela((0.56, 0.35, 1.86 + 0.04 * a), -8, ("feliz", dict(abre=0.08)), ac(2), "cima", brilha=0.45); (s.iris(1.3 * (1 - vai(s.t, s.d - 0.42, s.d - 0.02)), 0.5, 0.52, (24, 14, 58)) if s.t > s.d - 0.44 else None)


# ---------------------------------------------------------------- a cena extra
@cena
def x1(s):
    vi, na = s.f("viuoculos", "viu") - 0.1, s.f("natesta") - 0.1; te = s.f("natesta", "testa") - 0.15; a = math.sin(5 * s.t); s.trav(((0.42, -2.64, 1.50), (0.34, -0.55, 1.21), 72), ((0.38, -2.58, 1.48), (0.35, -0.55, 1.22), 70)); s.iris(1.3 * vai(s.t, 0.0, 0.42) if s.t < 0.44 else 2, 0.5, 0.5, (24, 14, 58)); mesa_bolo(s)
    sentada(s, ke(s.t, (0, ("duvida", dict(yaw=24 * math.sin(2.6 * s.t), gy=-0.4))), (vi, ("duvida", dict(yaw=-4)), 0.3), (na, ("pasmo", dict(yaw=-4)), 0.3)), kb(s.t, (0, mv("mesa", (0.15 * a, 0, 0.05))), (vi, "ombros", 0.3), (na, "mesa", 0.35)), kb(s.t, (0, mv("mesa", (-0.15 * a, 0, 0.05))), (vi, "ombros", 0.3), (na, "mesa", 0.35)), oc_testa=1.0); eu(s, ke(s.t, (0, ("feliz", {})), (0.6, ("alegre", {}), 0.3), (na, ("malandro", dict(yaw=-8)), 0.25), (te, ("sorri", dict(yaw=-10)), 0.25)), "mesa", kb(s.t, (0, "mesa"), (te, mv("coca", (-0.05, -0.30, 0.02)), 0.25), (s.ff("natesta") + 0.05, "mesa", 0.3)), alfas=None)


@cena
def x2(s):
    ob, co, ta, nao = s.f("seunome", "obrigada") - 0.1, s.f("seunome", "como") - 0.15, s.f("tambemnao") - 0.1, s.f("tambemnao", "não") - 0.12; fi = s.ff("tambemnao") + 0.35; oc = 1 - vai(s.t, 0.20, 0.62); a = math.sin(8 * s.t); mesa_b = mesa_bolo
    s.trav(((0.38, -2.58, 1.48), (0.35, -0.55, 1.22), 70), ((0.34, -2.52, 1.48), (0.33, -0.55, 1.23), 68)); mesa_b(s); ri_ = s.t > fi; sentada(s, ke(s.t, (0, ("susto", dict(olho=1.1))), (0.55, ("feliz", {}), 0.25), (ob + 0.7, ("alegre", {}), 0.25), (co - 0.2, ("duvida", dict(gy=0.6)), 0.3), (ta, ("pasmo", {}), 0.3), (fi, ("rimuito", dict(rol=5 * a)), 0.2)), kb(s.t, (0, MAO_OC), (0.75, "coracao", 0.3), (co - 0.2, "queixo", 0.3), (ta, "mesa", 0.3), (fi, "barriga", 0.25)), kb(s.t, (0, MAO_OC), (0.75, "mesa", 0.3), (fi, "barriga", 0.25)), oc_testa=oc)
    eu(s, ke(s.t, (0, ("sorri", {})), (co, ("pasmo", {}), 0.3), (ta - 0.25, ("pensa", dict(gy=0.6)), 0.25), (nao, ("sem_graca", dict(yaw=-50, abre=0.03)), 0.25), (fi, ("rimuito", dict(yaw=-16, rol=-5 * a)), 0.2)), kb(s.t, (0, "mesa"), (ta - 0.25, "queixo", 0.3), (nao, "ombros", 0.2), (fi, "barriga", 0.3)), kb(s.t, (0, "mesa"), (nao, "ombros", 0.2), (fi, "barriga", 0.3)), alfas=None); (s.iris(1.3 * (1 - vai(s.t, s.d - 0.55, s.d - 0.08)), 0.40, 0.44, (24, 14, 58)) if s.t > s.d - 0.57 else None)


MAO_OC = ((0.42, -0.70, 0.10), (0.02, -1.02, 0.92), "aberta", (0, 1, 0), (-0.3, 0.0, 1.0))
