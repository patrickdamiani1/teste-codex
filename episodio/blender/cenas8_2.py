"""EP08, capítulo 2: o melhor dia da vida (rua, escola e pracinha) e o soco no like e no inscrever-se."""
from diretor import *
from cenas8_1 import ri, come, GENTE


# ---------------------------------------------------------------- coisas usadas nas cenas
def cadeira(B, cor="#F0503F", ferro="#5B63A6"):
    """cadeira solta em metros (use k=1), assento virado para -Y"""
    cx = lambda z0, z1, rx, ry, dy, c: B.poe(Corpo([(z0, rx, ry, 0, dy), (z1, rx, ry, 0, dy)], 6, 40, 7, 3, tampa=0.012).P, c); cx(0.425, 0.475, 0.22, 0.21, 0, cor); cx(0.70, 0.98, 0.21, 0.022, 0.20, cor)
    for x in (-0.18, 0.18):
        B.poe(Tubo([(x, 0.19, 0.0), (x, 0.20, 0.45), (x, 0.205, 0.74)], 0.019, 10, 10, 2).P, ferro); B.poe(Tubo([(x, -0.17, 0.0), (x, -0.17, 0.44)], 0.019, 6, 10, 2).P, ferro)


def coroa(B, K, cor="#FFC21F"):
    """coroa de papel"""
    m = 84; th = np.linspace(0, 2 * np.pi, m + 1); tri = np.abs(((th / (2 * np.pi) * 7) % 1.0) - 0.5) * 2; P = np.stack([np.stack([r * np.cos(th), r * np.sin(th), z], 1) for r, z in ((0.70, np.full(m + 1, 0.66)), (0.735, np.full(m + 1, 0.84)), (0.77, 0.98 + 0.26 * tri))]); B.poe(E.pt(K, np.concatenate([P[::-1], (P * A(0.945, 0.945, 1))], 0)), cor, 0.020)
    for i in range(7):
        a = i * 2 * math.pi / 7 + math.pi / 7 * 0; B.poe(E.pt(K, bola((0.775 * math.cos(a), 0.775 * math.sin(a), 1.27), 0.055, 8, 12)), ("#F0503F", "#3BB6E8", "#8B6BE0")[i % 3], 0.014)


def folhas(s, o, t, n=7, seed=1, forca=3.2, k=KV):
    """folhas de dever jogadas para cima, caindo devagar"""
    g = np.random.default_rng(seed)
    for i in range(n):
        v = A(g.normal(0, 0.75), g.normal(0.15, 0.5), forca * (0.75 + 0.35 * g.random())); f = g.random(3) * 6.28; w = g.uniform(1.5, 4.0, 3); u = t - 0.03 * i
        if u < 0:
            continue
        z = v[2] * u - 0.5 * 6.0 * min(u, v[2] / 6.0) ** 2 - (0.55 * (u - v[2] / 6.0) if u > v[2] / 6.0 else 0) - (v[2] * (u - v[2] / 6.0) if u > v[2] / 6.0 else 0); p = np.asarray(o, float) + A(v[0] * u / (1 + 0.5 * u) + 0.10 * math.sin(3 * u + f[0]), v[1] * u / (1 + 0.5 * u), z)
        if p[2] > 0.03:
            s.obj(f"folha{i}", lambda B, i=i: E.papel(B, (0, 0, 0), np.eye(3), 0.42, 0.56, 6, tinta=("#7A6BB0", "#E8604F", "#3B8BE0")[i % 3]), p, giro(60 * math.sin(w[0] * u + f[0]), 50 * math.sin(w[1] * u + f[1]), 40 * math.sin(w[2] * u + f[2]) + 20 * i), k)


def escreve(f, tipo=0, n=24):
    """aluno sentado fazendo a prova"""
    u = f / n * 2 * math.pi; z, p = sentado(0.455, KC, 0.34); e = (("pensa", dict(pitch=-20 + 3 * math.sin(u), yaw=8 * math.sin(u), gy=-0.8)), ("duvida", dict(pitch=-14, yaw=14 * math.sin(u), gy=-0.6)), ("esforco", dict(pitch=-22, yaw=4 * math.sin(2 * u))))[tipo % 3]
    return dict(e=e, be=mv("mesa", (0, 0, 0.10)) if tipo % 3 != 1 else mv("queixo", (0, 0, 0)), bd=mv("caneta", (-0.10 + 0.10 * math.sin(3 * u), 0, -0.12 + 0.05 * math.sin(6 * u))), pernas=p, inclina=0.20)


CARTEIRAS = [("c1", -2.85, 0.75, 0), ("colega", -0.95, 0.75, 1), ("menina", 0.95, 0.75, 2), ("c5", 2.85, 0.75, 0), ("c4", -2.85, -0.95, 1), ("c3", -0.95, -0.95, 0), ("c2", 0.95, -0.95, 2), ("c6", 2.85, -0.95, 1)]
ZC = sentado(0.455, KC, 0.34)[0]


def turma(s, quem=range(8), fun=escreve, vel=10):
    for i in quem:
        n, x, y, tp = CARTEIRAS[i]; s.figurante("aula_" + n, n, (x, y - 0.44, ZC), 180, int(s.T * vel + i * 5) % 24, lambda f, tp=tp: fun(f, tp), som=0.0)


def danca(t, tipo=0, b=2.1):
    """dança: 0 = discoteca, 1 = galinha, 2 = gelatina"""
    u = t * b * 2 * math.pi / 2; q, r = math.sin(u), abs(math.sin(u))
    if tipo == 0:
        lado = 1 if math.sin(u / 2) > 0 else -1; v = 0.5 + 0.5 * math.sin(u); up, dn = mistura_b(BR["cintura"], BR["apontacima"], vai(v, 0.1, 0.8)), BR["cintura"]; return dict(be=up if lado < 0 else dn, bd=dn if lado < 0 else up, sobe=0.10 * r, pernas=((0.22 * lado * v, 0.10 * r * (lado < 0)), (-0.22 * lado * v, 0.10 * r * (lado > 0))), incl=(0, 8 * lado * v), gira=16 * lado * v, rol=12 * lado * v)
    if tipo == 1:
        w = 0.5 + 0.5 * math.sin(2 * u); a = ((0.80, 0.05, -0.18 + 0.30 * w), (0.46, -0.10, -0.62 + 0.52 * w), "punho", None, None); return dict(be=a, bd=a, sobe=-0.10 + 0.24 * abs(math.sin(u)), pernas=(dict(j=(-0.52, -0.45, 0.95), p=(-0.46, 0.0, 0.20 * max(0, q)), a=0), dict(j=(0.52, -0.45, 0.95), p=(0.46, 0.0, 0.20 * max(0, -q)), a=0)), incl=(-12 - 6 * w, 4 * q), gira=34 * math.sin(u / 2), rol=10 * q)
    return dict(be=mv("cima", (0.35 * q, 0, -0.1 * r)), bd=mv("cima", (-0.35 * q, 0, -0.1 * r)), sobe=0.16 * r, pernas=((0.1, 0.16 * max(0, q)), (0.1, 0.16 * max(0, -q))), incl=(0, 11 * q), gira=20 * math.sin(u / 2), rol=-13 * q)


# ---------------------------------------------------------------- soco no like e no inscrever-se
def soco_like(s, tl, ti, tc, espelho=1):
    """o personagem principal dá um soco no LIKE (tl), outro no INSCREVER-SE (ti) e aponta para os comentários (tc)"""
    m = espelho; t = s.t; am = lambda t0: (vai(t, t0 - 0.03, t0 + 0.03) * math.exp(-max(0, t - t0) * 6.5) * (0.55 + 0.45 * math.cos(max(0, t - t0) * 24))); lig, ins = t >= tl, t >= ti; aL, aI = am(tl) if t > tl - 0.03 else 0, am(ti) if t > ti - 0.03 else 0
    PL_, PI_ = A(-1.12 * m, 0.02, 1.02), A(1.36 * m, 0.02, 1.00); RL, RI = giro(20 * m, 0, 5 * aL * m), giro(-16 * m, 0, -4 * aI * m); eL, eI = quique(t, 0.05, 0.45), quique(t, 0.15, 0.5)
    for n, p, R, larg, alt, prof, cor, bor, a, esc in (("bl", PL_, RL, 1.70, 1.62, 0.52, "#3F8CFF" if lig else "#E6E9F6", "#FFFFFF" if lig else "#A9A4D6", aL, eL), ("bi", PI_, RI, 2.72, 1.10, 0.50, "#2FB573" if ins else "#F23B3B", "#FFFFFF", aI, eI)):
        k = 0.28 * max(0.02, esc) * (1 + (0.05 * math.sin(6 * s.T) if not (lig if n == "bl" else ins) else 0.03 * math.sin(3 * s.T)))
        def faz(B, larg=larg, alt=alt, prof=prof, cor=cor, bor=bor, a=a, n=n):
            f = E.botao(B, larg, alt, prof, cor, bor, a) - min(prof * 0.5, 0.18) * (1 - 0.55 * a) - 0.02; B.poe(Tubo([(0, prof * 1.4, -alt * 0.9), (0, prof * 1.4, -p[2] / k + 0.05)], 0.16, 8, 16, 3).P, "#6A55C8")
            if n == "bl":
                E.joinha(B, (0.02, f + 0.06, -0.02), 1.30 * (1 + 0.18 * a), "#FFFFFF" if lig else "#5B4FA8")
            faz.f = f
        s.obj(n, faz, p, R, k); w = "inscrito" if ins else "inscrever"
        if n == "bi":
            i = s._img2(w); W_ = 4.55 if not ins else 3.5; s.placa(w, p + R @ A(0, faz.f - 0.02, 0) * k, W_ * k * (1 + 0.05 * a), W_ * k * i.shape[0] / i.shape[1] * (1 - 0.25 * a), M=R)
    s.sombra((*PL_[:2] + A(0, 0.25), 0.012), 0.5, 0.3, 0.45); s.sombra((*PI_[:2] + A(0, 0.25), 0.012), 0.8, 0.3, 0.45)
    # o personagem: respira, arma o soco, bate, volta
    def golpe(t0):
        return vai(t, t0 - 0.42, t0 - 0.16) * (1 - vai(t, t0 - 0.10, t0 - 0.01)), vai(t, t0 - 0.11, t0, 2) * (1 - vai(t, t0 + 0.22, t0 + 0.50))
    (p1, g1_), (p2, g2_) = golpe(tl), golpe(ti); L1, L2 = vai(t, tl - 0.50, tl - 0.2) * (1 - vai(t, tl + 0.25, tl + 0.55)), vai(t, ti - 0.50, ti - 0.2) * (1 - vai(t, ti + 0.25, ti + 0.55)); gi = m * (-66 * L1 + 66 * L2) + 6 * math.sin(1.5 * s.t) * (1 - L1 - L2); x = m * (-0.30 * g1_ + 0.10 * p1 + 0.30 * g2_ - 0.10 * p2); pulo = 0.55 * math.sin(math.pi * min(1, max(0, (t - tl + 0.36) / 0.34))) * (t < tl) + 0.55 * math.sin(math.pi * min(1, max(0, (t - ti + 0.36) / 0.34))) * (t < ti); perto, longe = ("bd", "be") if m > 0 else ("be", "bd")
    com = vai(t, tc - 0.15, tc + 0.1); base = mv("guarda", (0, 0, 0.05 * math.sin(7 * t))); B_ = dict(be=base, bd=base)
    for q, g_, lado in ((p1, g1_, perto), (p2, g2_, longe)):
        if q + g_ > 0.01:
            B_[lado] = mistura_b(mistura_b(base, BR["soco0"], q), BR["soco1"], g_)
    if t < tl - 0.6:
        z = vai(t, 0.45, 0.7) * (1 - vai(t, tl - 0.85, tl - 0.6)); B_[perto] = mistura_b(base, mv("apontacima", (0, 0, 0.05 * math.sin(9 * t))), z); B_[longe] = mistura_b(base, BR["cintura"], z)
    if com > 0:
        b_ = ((0.40, -0.62, -0.62), (0.46, -0.98, -1.12 + 0.12 * math.sin(11 * t)), "aponta", None, (0, -0.35, -1)); B_ = {k_: mistura_b(v, b_, com) for k_, v in B_.items()}
    e = ke(t, (0, ("alegre", dict(abre=0.05))), (tl - 0.45, "firme", 0.15), (tl, ("esforco", dict(abre=0.12)), 0.05), (tl + 0.35, ("feliz", dict(abre=0.12)), 0.15), (ti - 0.45, "firme", 0.12), (ti, ("esforco", dict(abre=0.12)), 0.05), (ti + 0.35, ("rimuito", dict()), 0.15), (tc, ("alegre", dict(pitch=-4, abre=0.08)), 0.2)); s.ele((x, 0.22 - 0.10 * (g1_ + g2_), 0), gi, e, B_["be"], B_["bd"], sobe=pulo + 0.10 * abs(math.sin(6 * t)) * com, pernas=((0.42 * (L1 + L2), 0), (-0.42 * (L1 + L2), 0)), inclina=0.10 * (g1_ + g2_) - 0.10 * (p1 + p2))
    for t0, p, R, cor, img, lx in ((tl, PL_, RL, "#8FC4FF", "bum", 0.27 if m > 0 else 0.73), (ti, PI_, RI, "#FFB0A8", "bum2", 0.76 if m > 0 else 0.24)):
        w = t - t0
        if 0 <= w < 1.6:
            q = p + A(0, -0.35, 0); s.brilho(q, 1.0 + 5.0 * w, "#FFFFFF", max(0, 0.9 - 3.4 * w), img="anel"); s.brilho(q, 2.6, "#FFF2B0", max(0, 0.8 - 3 * w), img="raios", rot=40 * w); s.faiscas(q, 1.0, 22, w, "#FFE27A", 0.20, seed=int(t0 * 10), dura=1.3); s.letra(img, lx, 0.15, 0.80 * mola(w / 0.14, 0.3), min(1, w * 14) * (1 - vai(w, 0.55, 0.8)), 8 * m * (-1 if t0 == tl else 1)); s.linhas(0.35 * max(0, 1 - w * 3.5), 0.33 if (t0 == tl) == (m > 0) else 0.70, 0.5)
            g = np.random.default_rng(int(t0 * 100))
            for i in range(26):                                  # papelzinho colorido
                v = A(g.normal(0, 1.5), g.normal(-0.7, 0.5), 2.2 + 2.0 * g.random()); u = w; P = q + v * u + A(0, 0, -2.6 * u * u)
                if P[2] > 0.02:
                    s.placa("bola", P, 0.055, 0.030, rot=400 * u + 50 * i, cor=("#FFC83A", "#FF6F91", "#4FD0C0", "#FFFFFF", "#6FA8FF")[i % 5], a=1 - vai(w, 1.2, 1.6))
    if com > 0:
        s.letra("comenta", 0.5, 0.90 + 0.018 * math.sin(9 * t), 0.72 * mola((t - tc) / 0.2, 0.2), com)


@cena
def k1(s):
    s.trav(((0.12, -4.75, 1.28), (0.16, 0.0, 0.88), 55), ((0.12, -4.45, 1.20), (0.16, 0.0, 0.86), 55)); soco_like(s, s.f("like1", "like") + 0.10, s.f("like1", "inscreve") + 0.12, s.f("like1", "comenta") + 0.1); s.iris(1.3 * vai(s.t, 0.0, 0.42) if s.t < 0.44 else 1.3 * (1 - vai(s.t, s.d - 0.36, s.d - 0.02)) if s.t > s.d - 0.38 else 2, 0.5, 0.5, (24, 14, 58))


# ---------------------------------------------------------------- hoje
@cena
def b1(s):
    a, b, c = s.f("hoje", "foto") - 0.12, s.f("hoje", "nome") - 0.12, s.f("hoje", "ninguem") - 0.16; s.cam((0, -2, 1.5), (0, 0, 1.2), 40)
    if s.t < a:
        t = s.t; (s.abertura("dorme", t * 1.0) if t < 0.95 else s.abertura("senta", (t - 0.95) * 1.1 + 0.15)); x = 0
    elif s.t < b:
        s.abertura("foto", 1.0 + (s.t - a), 1.06 + 0.05 * (s.t - a), 0.5, 0.45); x = a
    elif s.t < c:
        s.abertura("quem", 0.5 + (s.t - b)); x = b
    else:
        s.abertura("dedo", 0.4 + 0.9 * (s.t - c), 1.0 + 0.03 * (s.t - c)); x = c
    s.clarao(0.75 * (1 - (s.t - x) / 0.14) if x and s.t - x < 0.14 else 0); q = s.t - 0.45; s.letra("hoje", 0.5, 0.17, 0.85 * mola(q / 0.28, 0.16), min(1, max(0, q * 8)) * (1 - vai(s.t, a - 0.2, a)), 0); s.iris(1.3 * vai(s.t, 0.0, 0.35) if s.t < 0.36 else 2, 0.5, 0.5, (24, 14, 58))


@cena
def b2(s):
    p, g, L, v = caminho(s.t, (0, (-6.4, 0.25)), (s.d + 0.1, (1.9, 0.0))); s.cam((p[0] + 3.1 - 0.5 * s.u, -2.0, 1.10), (p[0] + 0.1, 0.15, 0.86), 48); c = corrida(L); q = math.sin(15 * s.t); s.ele((*p, 0), g - 14, ("susto", dict(pitch=6 + 4 * q, yaw=-12, sa_e=16, sa_d=16)), mv("cima", (0.30 * q, 0, -0.05)), mv("cima", (-0.30 * q, 0, -0.05)), pernas=c["pernas"], sobe=c["sobe"], inclina=0.10)
    for n, o, k in (("vizinha", A(-4.3, 1.15, 0), 0), ("vizinho", A(2.9, 1.20, 0), 1)):
        if n == "vizinho":
            continue
        s.pessoa(n, o, max(-85, min(85, rumo(o, p))), ("pasmo" if s.t > 0.8 else "sorri", dict(olho=1.1)), "ombros" if s.t > 1.4 else "solto", "ombros" if s.t > 1.4 else "bochecha")


ALI = A(2.75, 0.0, 0.0)


@cena
def b3(s):
    pa, pe, so = s.f("sorriso", "para"), s.f("sorriso", "pensa"), s.f("sorriso", "sorrisinho"); fr = max(0.35, pa - 0.05); s.cam(*(lambda u: (A(2.10, -3.9, 1.10) * (1 - u) + A(2.52, -1.72, 1.42) * u, A(2.70, 0, 0.86) * (1 - u) + A(2.80, 0, 1.26) * u, 44 - 5 * u))(vai(s.t, pe - 0.1, so + 0.4))); p, g, L, v = caminho(s.t, (0, (1.55, 0.0)), (fr, (2.75, 0.0))); t = s.t - fr
    if t < 0:
        c = corrida(L); s.ele((*p, 0), 62, "susto", c["be"], c["bd"], pernas=c["pernas"], sobe=c["sobe"], inclina=0.14)
    else:
        fre = math.exp(-t * 5); s.ele(ALI, 62 - 54 * vai(t, 0.1, 0.6), ke(s.t, (0, "susto"), (fr + 0.25, ("cansado", dict(palp=0.9, abre=0.05)), 0.2), (pe - 0.05, ("pensa", dict(gx=0.6, gy=0.7)), 0.25), (so - 0.1, ("malandro", dict(rol=7, pitch=-3)), 0.4)), kb(s.t, (0, "corre_t"), (fr, "aberto", 0.15), (fr + 0.4, "solto", 0.3), (pe, "cintura", 0.3)), kb(s.t, (0, "corre_f"), (fr, "aberto", 0.15), (fr + 0.4, "solto", 0.3), (pe, "queixo", 0.3), (so + 0.2, mv("queixo", (0.05, 0, -0.1)), 0.3)), inclina=-0.22 * fre + 0.02, pernas=((-0.35 * fre, 0), (0.45 * fre, 0.10 * fre)))
        if t < 0.7:                                              # poeirinha da freada
            for i in range(7):
                u = t / 0.7; s.brilho((2.95 + 0.10 * i * u + 0.05 * i, -0.15 + 0.05 * (i % 3), 0.05 + 0.16 * u * (1 + i % 2)), 0.20 + 0.35 * u, "#FFF3E0", 0.35 * (1 - u), img="bola")
    s.brilho(ALI + A(0.12, -0.35, 1.62), 0.5 * vem(s.t, so + 0.2, so + 0.9), "#FFFFFF", 0.9 * vem(s.t, so + 0.2, so + 0.9), img="faisca", rot=30 * s.t)


@cena
def b4(s):
    n = s.f("brigar", "ninguem", 1) - 0.05; s.trav(((2.35, -3.2, 0.62), (2.75, 0, 1.04), 62), ((3.25, -3.0, 0.50), (2.75, 0, 1.12), 64)); pul = 1.6 * vem(s.t, n, n + 0.62) + 1.3 * vem(s.t, n + 0.66, n + 1.24) + 1.0 * vem(s.t, n + 1.28, n + 1.8); g = K(s.t, (n + 0.64, 0), (n + 1.24, 360)); ar = min(1, pul)
    s.ele(ALI, 8 + g, ke(s.t, (0, "malandro"), (n - 0.35, ("alegre", dict(olho=1.15)), 0.2), (n, ("rimuito", dict(pitch=14)), 0.12)), kb(s.t, (0, "reza"), (n - 0.05, "vitoria", 0.15)), kb(s.t, (0, "reza"), (n - 0.05, "vitoria", 0.15)), sobe=pul, pernas=(dict(j=(-0.55, -0.62, 1.05), p=(-0.48, -0.15, 0.42), a=-24), dict(j=(0.52, -0.42, 0.98), p=(0.44, 0.35, 0.40), a=-40)) if ar > 0.45 else None, inclina=0.12 * vem(s.t, n - 0.2, n + 0.05)); s.faiscas(ALI + A(0, 0, 1.2), 1.1, 18, s.t - n, dura=1.8, tam=0.17)


@cena
def b5(s):
    q, a, r = s.f("dever", "que", 0), s.f("dever", "arrumar"), s.f("dever", "que", 1); jg = q + 0.12; s.trav(((3.15, -3.5, 1.12), (2.75, 0, 1.00), 46), ((2.95, -2.9, 1.22), (2.75, 0, 1.06), 44)); tem = s.t < jg
    s.ele(ALI, K(s.t, (0, 14), (a, 14), (a + 0.4, -10)), ke(s.t, (0, ("duvida", dict(pitch=-12, gy=-0.6))), (q - 0.12, ("alegre", dict(pitch=6)), 0.12), (q + 0.5, ("rimuito", {}), 0.2), (a - 0.05, ("pensa", dict(gx=-0.6, gy=0.6)), 0.2), (r - 0.05, ("malandro", dict(rol=9)), 0.2)), kb(s.t, (0, "mostra"), (q - 0.12, mv("mostra", (0, 0.1, -0.35)), 0.12), (jg + 0.04, "cima", 0.12), (a - 0.1, "queixo", 0.3), (r - 0.05, "ombros", 0.2)), kb(s.t, (0, "mostra"), (q - 0.12, mv("mostra", (0, 0.1, -0.35)), 0.12), (jg + 0.04, "cima", 0.12), (a - 0.1, "cintura", 0.3), (r - 0.05, "ombros", 0.2)), sobe=0.35 * vem(s.t, jg - 0.05, jg + 0.35), extra=(lambda B, C, Kb: E.papel(B, (0.0, -1.55, 3.05 - 0.35 * vai(s.t, q - 0.12, q + 0.05)), giro(180, 24, 0), 0.62, 0.78, 7, tinta="#E8604F")) if tem else None)
    if not tem:
        folhas(s, ALI + A(0, -0.42, 1.0), s.t - jg, 8, 3, 4.6)


# ---------------------------------------------------------------- escola
def abre_portao(s, g=82):
    s.sol["portao_e"] = s.P.gira_solta(s.cen, "portao_e", g); s.sol["portao_d"] = s.P.gira_solta(s.cen, "portao_d", -g)


@cena
def b6(s):
    ne = s.f("zeca", "nem"); pq = s.f("zeca", "pra", 0) if False else s.f("zeca", "que"); c = s.f("zeca", "ele"); p, g, L, v = caminho(s.t, (0, (-4.6, -0.35)), (ne + 0.5, (0.55, -0.45)), (ne + 1.05, (0.85, 0.35)), (ne + 2.6, (0.35, 3.6))); u = vai(s.t, pq - 0.5, c + 0.5); s.cam(A(-1.2, -4.6, 1.45) * (1 - u) + A(1.15, -2.5, 1.45) * u, A(0.4 + 0.12 * p[0] * (1 - u), 0.6, 1.0) * (1 - u) + A(2.55, 0.55, 1.22) * u, 56 - 15 * u); b = bracos_andar(L, a=0.52, b=0.5); Z = A(2.55, 0.55, 0); olha = rumo(Z, p); passou = s.t > ne + 0.35
    if s.t < ne + 2.5:
        s.ele((*p, 0), g, ("feliz", dict(yaw=-6, pitch=8, rol=5 * math.sin(L * 7))), b[0], b[1], pernas=passos(L), sobe=0.07 * abs(math.sin(L / (1.04 * KV) * math.pi)))
    s.pessoa("zeca", Z, K(s.t, (0, -48), (ne - 0.2, -36), (ne + 0.7, -8), (pq, -4)), ke(s.t, (0, "sorri"), (ne - 0.8, ("alegre", dict(yaw=-18)), 0.3), (ne + 0.55, ("duvida", dict(yaw=10)), 0.3), (pq + 0.1, ("triste", dict(pitch=-14, gy=-0.6, yaw=8)), 0.4), (c + 0.4, ("duvida", dict(rol=8, yaw=-6)), 0.4)), "cintura", kb(s.t, (0, "solto"), (ne - 0.9, mv("acena", (0.10 * math.sin(12 * s.t), 0, 0)), 0.3), (ne + 0.6, mv("acena", (0, -0.1, -0.35)), 0.4), (pq, "olhamao", 0.4), (c + 0.4, "coca", 0.4)))
    s.figurante("ent1", "c4", (-0.55, 2.6 + 0.4 * s.t, 0), 180, int(s.T * 14) % 16, lambda f: dict(e="sorri", pernas=anda(-f / 16 * 2 * math.pi), be=mv("solto", (0, 0.3 * math.cos(f / 16 * 6.283), 0)), bd=mv("solto", (0, -0.3 * math.cos(f / 16 * 6.283), 0)))); abre_portao(s)


def chamada_(f, tp=0):
    d = escreve(0, 0); k = f / 12; d["e"] = ("alegre" if k > 0.5 else "calmo", dict(pitch=2, abre=0.10 if k > 0.9 else 0.0)); d["be"] = "mesa"; d["bd"] = mistura_b(BR["mesa"], BR["cima"], k); d["inclina"] = 0.08; return d


@cena
def b7(s):
    no, eo, na = s.f("chamada", "nome"), s.f("chamada", "seu"), s.f("chamada", "nao"); s.trav(((-3.75, 2.75, 1.95), (0.5, -0.9, 0.80), 60), ((-2.6, 2.1, 1.75), (0.35, -1.7, 0.95), 50)); pf = A(-1.5, 2.15, 0); s.pessoa("prof", pf, 10, ke(s.t, (0, ("neutro", dict(pitch=-12, gy=-0.7, abre=0.08))), (na, ("neutro", dict(pitch=-14, gy=-0.7)), 0.3), yaw=8 * math.sin(2.4 * s.t)), "segura", mv("caneta", (0.05 * math.sin(6 * s.t), 0, 0.05 * math.sin(4 * s.t))), extra=lambda B, C, Kb: E.papel(B, (-0.42, -1.12, 2.72), giro(180, -28, 0), 0.40, 0.52, 7), k=KA)
    for j, i in enumerate((1, 2, 5, 0, 6, 3, 4, 7)):
        n, x, y, tp = CARTEIRAS[i]; t0 = no - 0.3 + 0.30 * j; k = vai(s.t, t0, t0 + 0.12) * (1 - vai(s.t, t0 + 0.45, t0 + 0.65)); s.figurante("cham_" + n, n, (x, y - 0.44, ZC), 180, int(12 * k + 0.5), chamada_, som=0.0)
    s.ele((0.0, -1.95, 0), 180, ke(s.t, (0, ("calmo", dict(yaw=10))), (eo - 0.1, ("alegre", dict(olho=1.12)), 0.2), (na + 0.15, ("duvida", dict()), 0.2), (na + 0.75, ("malandro", dict(rol=-7)), 0.3)), "cintura", kb(s.t, (0, "cintura"), (eo - 0.15, "cima", 0.2), (na + 0.15, mv("cima", (0.0, -0.2, -0.5)), 0.3), (na + 0.7, "queixo", 0.3)), sobe=0.12 * vem(s.t, eo, eo + 0.35))


@cena
def b8(s):
    d = s.f("prova", "dia"); s.trav(((0.35, -0.55, 1.42), (0.10, 2.4, 1.12), 50), ((0.20, -0.05, 1.40), (0.10, 2.4, 1.16), 46)); pr = vai(s.t, d - 0.25, d + 0.1); s.pessoa("prof", (0.10, 2.30, 0), 0, ke(s.t, (0, "alegre"), (d, ("malandro", dict(palp=0.6)), 0.2)), ((0.40, -0.55, -0.35), (0.14, -1.02 - 0.15 * pr, -0.75 + 0.75 * pr), "segura", (-1, -0.1, 0.15), (-0.1, -0.5, 0.8)), ((0.40, -0.55, -0.35), (0.14, -1.02 - 0.15 * pr, -0.75 + 0.75 * pr), "segura", (-1, -0.1, 0.15), (-0.1, -0.5, 0.8)), extra=lambda B, C, Kb: E.papel(B, (0, -1.42, 2.75 + 0.75 * pr), giro(0, 4, 2 * math.sin(3 * s.t)), 0.62, 0.72, 6, tinta="#E8604F"), k=KA)
    def assusta(f, tp=0):
        z = escreve(f, 0); z["e"] = "medo"; z["be"] = z["bd"] = "bochecha"; z["inclina"] = 0.0; return z
    turma(s, (0, 1, 2, 3), assusta if s.t > d + 0.15 else escreve)


@cena
def b9(s):
    s.trav(((0.45, 0.15, 1.45), (0.08, 2.3, 1.34), 46), ((0.35, 0.40, 1.45), (0.08, 2.3, 1.40), 44)); c = s.f("entrou", "como"); s.pessoa("prof", (0.10, 2.30, 0), 14, ke(s.t, (0, ("duvida", dict(olho=1.1))), (c - 0.05, ("pasmo", dict(olho=1.15)), 0.12), yaw=8, rol=6), kb(s.t, (0, "cintura")), kb(s.t, (0, "solto"), (c - 0.05, mv("aponta", (0.1, 0, 0.05 * math.sin(14 * s.t))), 0.15)), w=0.14, k=KA); turma(s, (1, 2))


@cena
def b10(s):
    s.trav(((0.62, 0.05, 1.30), (0.0, -1.95, 1.08), 46), ((0.45, -0.22, 1.32), (0.0, -1.95, 1.16), 43)); e = s.f("queroVer", "essa"); s.ele((0.0, -1.95, 0), 170, ke(s.t, (0, ("sem_graca", dict(gx=0.2, gy=0.3))), (e - 0.05, ("malandro", dict(rol=-8)), 0.2)), "cintura", kb(s.t, (0, "cintura"), (e, mv("aponta", (0.2, 0.2, 0.05 * math.sin(10 * s.t))), 0.2)), inclina=0.05); s.figurante("aula_c3", "c3", (-0.95, -1.39, ZC), 180, int(s.T * 10) % 24, lambda f: escreve(f, 0), som=0); s.figurante("aula_c2", "c2", (0.95, -1.39, ZC), 180, int(s.T * 10 + 7) % 24, lambda f: escreve(f, 2), som=0)


LUGAR = A(0.0, 0.52, 0.0); ZS, PS = sentado(0.475, KV, 0.44)


def pipoqueiro(s, e, be="segura", bd="solto", o=LUGAR, extra=None, **kw):
    """ele sentado na cadeira vermelha com o saco de pipoca no colo"""
    s.obj("cadeira", cadeira, o, np.eye(3), 1.0); s.ele(o + A(0, -0.02, ZS), 0, e, be, bd, pernas=PS, extra=lambda B, C, Kb: E.pipoca(B, (-0.28, -1.32, 2.36), 1.35, giro(0, -4, 6)), chao=0.0, **kw)


@cena
def b11(s):
    a = s.f("pipoca", "abre"); s.trav(((0.62, -2.95, 1.42), (0.0, 0.9, 0.92), 50), ((0.34, -2.35, 1.32), (0.0, 0.7, 0.92), 46)); turma(s); s.pessoa("prof", (1.65, 2.35, 0), rumo((1.65, 2.35), LUGAR) * 0.6, ke(s.t, (0, "duvida"), (1.4, "pasmo", 0.3)), "cintura", kb(s.t, (0, "solto"), (1.5, "bochecha", 0.3)), k=KA); tp = 1.35
    if s.t < tp + 0.30:
        p, g, L, v = caminho(s.t, (0, (0.05, 2.25)), (tp, (0.0, 0.40))); o = A(p[0], p[1] + 0.42, 0) * (1 - vai(s.t, tp - 0.05, tp + 0.25)) + LUGAR * vai(s.t, tp - 0.05, tp + 0.25); s.obj("cadeira", cadeira, o + A(0, 0, 0.02 * abs(math.sin(22 * s.t)) * (s.t < tp)), giro(0, 12 * (1 - vai(s.t, tp - 0.1, tp + 0.1)), 0), 1.0); s.sombra((*o[:2], 0.02), 0.26, 0.24, 0.4); z = vai(s.t, tp, tp + 0.30); s.ele(A(p[0], p[1] - 0.05 + 0.15 * z, ZS * z), 0, ("malandro", dict(rol=5 * math.sin(6 * s.t))), "costas", "costas", pernas=passos(L) if z <= 0 else tuple({k_: tuple(np.array(q[k_]) * 1.0) if k_ in "jp" else q[k_] for k_ in q} for q in PS) if z > 0.6 else None, chao=0.0)
    else:
        w = s.t - a - 0.15; pop = math.exp(-max(0, w) * 5) if w > 0 else 0; pipoqueiro(s, ke(s.t, (0, "malandro"), (a - 0.1, ("esforco", dict(pitch=-14, gy=-0.6)), 0.15), (a + 0.18, ("alegre", dict(abre=0.12)), 0.1), (a + 0.7, ("feliz", dict(pitch=2)), 0.25)), "segura", kb(s.t, (0, "solto"), (a - 0.2, mv("segura", (0.10, -0.20, 0.35)), 0.2), (a + 0.2, "aberto", 0.08), (a + 0.7, mv("boca", (0.1, 0, -0.10 + 0.15 * math.sin(7 * s.t))), 0.3)), sobe=0.10 * pop)
        if w > 0:
            g = np.random.default_rng(4)
            for i in range(16):
                v = A(g.normal(0, 0.55), g.normal(-0.2, 0.35), 1.7 + 1.1 * g.random()); P = LUGAR + A(-0.08, -0.38, 0.90) + v * w + A(0, 0, -3.6 * w * w)
                if P[2] > 0.05 and w < 1.2:
                    s.obj(f"pip{i}", lambda B, i=i: (B.poe(bola((0, 0, 0), 0.11, 8, 12), ("#FFF6D8", "#FFE9A8")[i % 2], 0.02), B.poe(bola((0.07, 0.02, 0.06), 0.08, 8, 10), "#FFFDF0", 0.02)), P)


@cena
def b12(s):
    s.trav(((0.05, 2.25, 1.22), (-0.72, 0.35, 0.90), 50), ((-0.12, 2.0, 1.20), (-0.80, 0.35, 0.94), 48)); se = s.f("sete", "quanto"); z, p = sentado(0.455, KC, 0.34); q = math.sin(12 * s.t); s.pessoa("colega", (-0.95 + 0.10 * vai(s.t, 0.1, 0.35), 0.31, z), 172, ke(s.t, (0, "medo"), (0.15, ("neutro", dict(olho=1.1, abre=0.03)), 0.15), (se - 0.05, ("medo", dict(olho=1.1)), 0.2), yaw=-28, rol=-6), "mesa", mv("boca", (0.42, 0.10, 0.02 * q)), pernas=p, inclina=0.16, incl=(0, -9), som=0, w=0.10); turma(s, (0, 4, 5)); s.obj("cadeira", cadeira, LUGAR, np.eye(3), 1.0); s.ele(LUGAR + A(0, -0.02, ZS), 0, ("calmo", dict(yaw=-24)), "segura", "solto", pernas=PS, chao=0.0, extra=lambda B, C, Kb: E.pipoca(B, (-0.28, -1.32, 2.36), 1.35))


@cena
def b13(s):
    e = s.f("estudo", "nem"); s.trav(((-0.55, -1.95, 1.26), (0.0, 0.50, 0.98), 50), ((-0.36, -1.62, 1.28), (0.0, 0.50, 1.02), 47)); turma(s, (1, 2)); s.pessoa("prof", (1.65, 2.35, 0), -20, "bravo", "cintura", "cintura", k=KA); co = mv("boca", (0.1, 0, -0.06 + 0.16 * abs(math.sin(5 * s.t)))); pipoqueiro(s, ke(s.t, (0, ("sem_graca", dict(boca_c=0.2, yaw=-22))), (e - 0.12, ("malandro", dict(yaw=-14, rol=8)), 0.2), (s.ff("estudo") + 0.05, ("feliz", dict(yaw=0)), 0.2)), "segura", kb(s.t, (0, "solto"), (e - 0.15, "ombros", 0.2), (s.ff("estudo"), co, 0.25)))


@cena
def b14(s):
    s.trav(((0.55, -5.2, 0.75), (0.0, 0.6, 1.10), 56), ((0.35, -4.5, 0.60), (0.0, 0.0, 1.25), 56)); a = 0.62; p, g, L, v = caminho(s.t, (0, (0.0, 2.7)), (a, (0.0, 0.1)), (a + 0.75, (0.0, -1.0))); w = s.t - a; ar = 0 < w < 0.75; c = corrida(L)
    if w < 0:
        s.ele((*p, 0), 0, ("rimuito", {}), c["be"], c["bd"], pernas=c["pernas"], sobe=c["sobe"], inclina=0.12)
    else:
        q = 1 - math.exp(-max(0, w - 0.75) * 5) if w > 0.75 else 0; s.ele((*p, 0), 0, ("rimuito", dict(pitch=16)), mv("cima", (0.15, 0, 0.05 * math.sin(14 * s.t))), mv("cima", (0.15, 0, -0.05 * math.sin(14 * s.t))), sobe=3.6 * vem(s.t, a, a + 0.75) + 0.8 * vem(s.t, a + 0.85, a + 1.25) + 0.6 * vem(s.t, a + 1.35, a + 1.75), pernas=(dict(j=(-0.75, -0.50, 1.15), p=(-0.95, 0.10, 0.50), a=-30, g=-20), dict(j=(0.75, -0.50, 1.15), p=(0.95, 0.10, 0.50), a=-30, g=20)) if ar and w > 0.08 and w < 0.68 else None)
    s.faiscas((0, -0.4, 1.5), 1.5, 22, s.t - a, dura=1.8, tam=0.20); abre_portao(s); s.pessoa("zeca", (2.55, 0.55, 0), rumo((2.55, 0.55), p), "pasmo", "cintura", kb(s.t, (0, "solto"), (0.7, "boina", 0.3)))


# ---------------------------------------------------------------- pracinha: o rei do mundo
RODA = [("c1", -2.3, 1.5, 0), ("menina", 2.35, 1.35, 1), ("c2", -1.35, 2.35, 2), ("c3", 1.45, 2.45, 3), ("c4", 0.10, 2.75, 1), ("c5", -3.0, 0.3, 2), ("c6", 3.05, 0.1, 0)]


def olham(s, tipo, quem=range(7), c=(0.0, 0.4)):
    for i in quem:
        n, x, y, q = RODA[i]; g = rumo((x, y), c)
        def fun(f, q=q):
            u = f / 24 * 2 * math.pi
            if tipo == "ri":
                return ri(f % 12, q)
            return dict(e=(("pasmo", "duvida", "medo", "duvida")[q], dict(rol=4 * math.sin(u), pitch=2 * math.sin(2 * u))), be=("bochecha", "cintura", "boca", "solto")[q], bd=("bochecha", "queixo", "solto", "coca")[q], inclina=0.03 * math.sin(u))
        s.figurante(f"olha_{tipo}_{n}", n, (x, y, 0), g, int(s.T * (13 if tipo == "ri" else 8) + i * 7) % 24, fun)


@cena
def b15(s):
    s.trav(((-1.5, -4.4, 1.25), (0.0, 0.7, 1.00), 58), ((1.2, -4.0, 1.05), (0.0, 0.6, 1.02), 58)); d = danca(s.T, 0); s.ele((0.0, 0.35, 0), d["gira"], ("feliz", dict(rol=d["rol"], abre=0.10 + 0.05 * math.sin(9 * s.T), pitch=5)), d["be"], d["bd"], pernas=d["pernas"], sobe=d["sobe"], incl=d["incl"]); olham(s, "ve")
    for i in range(4):
        u = (s.t * 0.55 + i * 0.25) % 1; s.placa("faisca", (-0.9 + 0.6 * i, 0.2, 1.2 + 1.1 * u), 0.22 * math.sin(math.pi * u), cor=("#FFE27A", "#FF9EC0", "#9FE8FF", "#FFFFFF")[i], a=0.9 * math.sin(math.pi * u), luz=True)


@cena
def b16(s):
    pa, qu = s.f("vergonha", "passa", 1), s.f("vergonha", "mas"); f = vai(s.t, qu - 0.1, qu + 0.25); s.trav(((1.7, -3.9, 1.12), (0.0, 0.5, 0.92), 54), ((0.75, -2.7, 1.25), (0.0, 0.35, 1.10), 46)); d = danca(s.T, 1); olham(s, "ve"); q = s.t - qu - 0.1
    s.ele((0.0, 0.35, 0), d["gira"] * (1 - f) + 6 * f, ke(s.t, (0, ("louco", dict(abre=0.10))), (qu - 0.05, ("pensa", dict(gx=0.5)), 0.2), (qu + 0.55, ("malandro", dict(rol=8)), 0.25), rol=d["rol"] * (1 - f)), mistura_b(pose(d["be"]), BR["ombros"], f), mistura_b(pose(d["bd"]), BR["ombros"], f), pernas=d["pernas"] if f < 0.5 else None, sobe=d["sobe"] * (1 - f), incl=(d["incl"][0] * (1 - f), d["incl"][1] * (1 - f)))


REI, REIG = (A(-3.6, 4.0, 0.0), giro(42)), 42.0


@cena
def b17(s):
    b, g = REI; s.trav((b + g @ A(-1.0, -3.2, 0.40), b + g @ A(0, 0, 1.35), 56), (b + g @ A(0.9, -3.0, 0.30), b + g @ A(0, 0, 1.42), 58)); a = vai(s.t, 0.10, 0.35); s.ele(b + g @ A(0, -0.02, 0.4625), REIG, ("rimuito", dict(pitch=16)), mistura_b(BR["cintura"], mv("cima", (0.35, 0, -0.1)), a), mistura_b(BR["cintura"], mv("cima", (0.35, 0, -0.1)), a), extra=lambda B, C, Kb: coroa(B, Kb), chao=0.4625, sobe=0.25 * vem(s.t, 0.1, 0.45), inclina=-0.06); s.brilho(b + g @ A(0, 0.5, 1.4), 4.6, "#FFE9A0", 0.35, img="raios", rot=14 * s.t); s.faiscas(b + A(0, 0, 1.7), 1.2, 16, s.t - 0.1, dura=2.0, tam=0.18)


@cena
def b18(s):
    b, g = REI; s.trav((b + g @ A(-0.35, -2.05, 1.80), b + g @ A(0, 0, 1.74), 52), (b + g @ A(-0.22, -1.85, 1.76), b + g @ A(0, 0, 1.72), 50)); q = math.sin(40 * s.t) * vem(s.t, 0.45, 1.2); s.ele(b + g @ A(0.004 * q, -0.02, 0.4625), REIG, ke(s.t, (0, "rimuito"), (0.25, ("sem_graca", dict(olho=1.1, gy=-0.5)), 0.2), (0.75, ("vergonha", dict(pitch=-14, gy=-0.8)), 0.2)), kb(s.t, (0, "cima"), (0.25, "barriga", 0.25)), kb(s.t, (0, "cima"), (0.3, "barriga", 0.25)), extra=lambda B, C, Kb: coroa(B, Kb), chao=0.4625)


CAR = A(-4.6, 0.9, 0.0); GC = giro(24); SEG = ((0.50, -0.55, 0.10), (0.46, -1.05, 0.85), "segura", (-0.6, -0.5, 0.2), (-0.1, -0.7, 0.8)); PUXA = ((0.70, 0.05, 0.15), (1.00, -0.20, 1.02), "segura", (-0.6, -0.5, 0.2), (-0.1, -0.7, 0.8)); O_A = E.ombro("adulto", 1); VEND = CAR + GC @ A(0.18, 0.86, 0.0); CLI = CAR + GC @ A(0.10, -1.18, 0.0)


@cena
def b19(s):
    d = s.f("sorvete", "depois"); s.trav((CAR + GC @ A(3.6, -2.3, 1.35), CAR + GC @ A(0.15, -0.20, 1.02), 50), (CAR + GC @ A(2.7, -2.4, 1.30), CAR + GC @ A(0.12, -0.25, 1.02), 48)); s.ele(CLI, 24 + 180 + 34 * (1 - 0.3 * s.u), ke(s.t, (0, ("alegre", dict(yaw=10))), (d, ("malandro", dict(yaw=14, abre=0.05)), 0.2)), kb(s.t, (0, "solto"), (0.1, "apontacima", 0.2), (d - 0.1, "cintura", 0.3)), kb(s.t, (0, "solto"), (d - 0.1, mv("acena", (0.14 * math.sin(12 * s.t), 0, 0)), 0.25)), sobe=0.10 * abs(math.sin(6 * s.t)) * (s.t < d)); s.pessoa("sorveteiro", VEND, 24, ke(s.t, (0, "sorri"), (d + 0.3, "duvida", 0.3)), "solto", kb(s.t, (0, "solto"), (0.9, SEG, 0.4)), extra=(lambda B, C, Kb: E.sorvete(B, O_A + A(0.46, -1.32, 1.22), 1.0)) if s.t > 1.2 else None, k=KA)


@cena
def b20(s):
    m = s.f("fiado", "mas"); s.trav((CAR + GC @ A(-0.42, -1.45, 1.72), VEND + GC @ A(0.12, 0, 1.30), 50), (CAR + GC @ A(-0.36, -1.20, 1.68), VEND + GC @ A(0.10, 0, 1.34), 47)); q = vai(s.t, m - 0.15, m + 0.1); s.pessoa("sorveteiro", VEND, 14, ke(s.t, (0, ("duvida", dict(olho=1.1))), (m - 0.1, ("bravo", dict(boca_c=-0.4)), 0.15), rol=6), kb(s.t, (0, "solto"), (m, mv("aponta", (-0.1, 0, 0.06 * math.sin(13 * s.t))), 0.2)), mistura_b(SEG, PUXA, q), extra=lambda B, C, Kb: E.sorvete(B, O_A + A(0.46, -1.32, 1.22) * (1 - q) + A(1.00, -0.42, 1.40) * q, 1.0), k=KA, w=0.15)


@cena
def b21(s):
    p = CLI + GC @ A(1.6, -0.9, 0); s.trav((p + A(0.75, -3.0, 1.18), p + A(0, 0, 0.86), 46), (p + A(0.35, -2.35, 1.25), p + A(0, 0, 1.06), 42)); f = s.f("falha", "esse"); q = math.sin(38 * s.t) * vem(s.t, 1.6, 2.6); s.ele(p + A(0.004 * q, 0, 0), 4, ke(s.t, (0, ("triste", dict(gy=-0.7, pitch=-10))), (f - 0.1, ("sem_graca", dict(gx=0, pitch=0)), 0.25), (s.ff("falha") + 0.05, ("vergonha", dict(gy=-0.7, pitch=-8)), 0.3)), kb(s.t, (0, "pede"), (0.35, "barriga", 0.4)), kb(s.t, (0, "pede"), (0.4, "solto", 0.4), (1.7, "barriga", 0.3))); s.pessoa("sorveteiro", VEND, 24 - 30, "bravo", "cintura", "cintura", k=KA); s.iris(1.3 * (1 - vai(s.t, s.d - 0.40, s.d - 0.04)) if s.t > s.d - 0.42 else 2, 0.5, 0.42)
