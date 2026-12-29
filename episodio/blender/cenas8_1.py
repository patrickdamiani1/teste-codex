"""EP08, começo e capítulo 1: gancho, título, o tombo no refeitório e o pedido para a estrela."""
from diretor import *


# ---------------------------------------------------------------- coisas usadas nas cenas
def cadarco(B, pe, t, k=1.0, arrasta=0.0):
    """cadarço solto do tênis; pe = (x, passo, altura) do pé"""
    x, y, z = pe; o = A(x, y - 0.40, z + 0.36); w = lambda f: 0.07 * math.sin(t * 9 + f)
    for i, (dx, dy, c) in enumerate(((-0.34, -0.40, 0.0), (0.26, -0.58, 2.0))):
        P = [o, o + A(dx * 0.35, -0.14, 0.05), o + A(dx * 0.80 + w(c) * 0.4, dy * 0.50 + arrasta * 0.2, -0.20), A(x + dx + w(c), y - 0.42 + dy + arrasta * 0.5, 0.045), A(x + dx * 1.30 + w(c + 1), y - 0.42 + dy * 1.35 + arrasta, 0.04)]; T = Tubo(P, [0.030, 0.031, 0.030, 0.029, 0.027], 30, 10, 5); B.poe(T.P, "#FFFFFF", 0.018); d = uni(T.C[-1] - T.C[-2]); B.poe(Tubo([T.C[-1], T.C[-1] + d * 0.10], [0.031, 0.025], 5, 10, 3).P, "#F0503F", 0.016)
    for s in (-1, 1):                                            # laço desfeito em cima do tênis
        a = np.linspace(0, np.pi * 1.6, 11); B.poe(Tubo(np.stack([o[0] + s * (0.03 + 0.10 * np.sin(a)), o[1] - 0.03 - 0.03 * a, o[2] + 0.01 + 0.06 * (1 - np.cos(a)) * 0.6], 1), 0.026, 22, 8, 3).P, "#FFFFFF", 0.016)


def ri(f, ap=0, n=12):
    """gargalhada: 12 fases; ap = 0 mão na barriga, 1 apontando, 2 batendo palma, 3 mão na boca"""
    u = f / n * 2 * math.pi; q = math.sin(2 * u); r = 0.5 + 0.5 * math.sin(2 * u + 0.6); e = ("rimuito", dict(pitch=12 + 9 * q * 0.6, yaw=6 * math.sin(u), rol=6 * math.sin(u + 1), abre=0.17 + 0.12 * r)); be, bd = ("barriga", mv("aponta", (0.05 * q, 0, 0.10 * q))) if ap == 1 else (mv("reza", (0.10 * r, 0, 0.05 * q)), mv("reza", (0.10 * r, 0, 0.05 * q))) if ap == 2 else ("barriga", mv("boca", (0, 0, 0.04 * q))) if ap == 3 else (mv("barriga", (0, 0, 0.05 * q)), mv("barriga", (0.05, 0.02, 0.10 + 0.05 * q)))
    return dict(e=e, be=be, bd=bd, sobe=0.05 * r, inclina=0.10 * math.sin(u) + (0.05 if ap != 0 else 0.12), tomba=3 * math.sin(u))


def come(f, tipo=0, k=KC, h=0.4575, n=24):
    """criança sentada comendo e conversando"""
    u = f / n * 2 * math.pi; g = 0.5 + 0.5 * math.sin(u * 2); z, p = sentado(h, k, bal=0.5 * math.sin(u) if tipo == 2 else 0.0); e = (("feliz", "alegre", "sorri", "neutro")[tipo % 4], dict(yaw=(22 if tipo % 2 else -20) * (0.6 + 0.4 * math.sin(u)), pitch=-6 + 6 * g, abre=(0.0, 0.10 * g, 0, 0)[tipo % 4])); co = mv(mistura_b(BR["segura"], BR["boca"], 0.75 * g), (0.12, 0, 0)); co = (*co[:2], "segura", *co[3:]); return dict(e=e, be=mv("mesa", (0, 0, 0.12)), bd=co, pernas=p, inclina=0.08 + 0.05 * g)


GENTE = [("menina", 1.62, 0.62, -58, 1), ("colega", -1.55, 0.72, 52, 1), ("c1", -2.05, -1.35, 118, 0), ("c2", 2.05, -1.25, -112, 2), ("c3", 2.35, 0.05, -80, 0), ("c4", -2.35, -0.15, 86, 3), ("c5", 0.95, 1.55, -24, 0), ("c6", -0.95, 1.65, 26, 2)]
MESA = [("c1", -2.45, 1.83, 0, 1), ("c2", -3.70, 1.83, 0, 0), ("c6", -3.05, 0.47, 180, 2), ("c3", 2.45, 1.83, 0, 1), ("c5", 3.60, 1.83, 0, 0), ("menina", 3.00, 0.47, 180, 1), ("colega", -2.35, -1.67, 0, 0), ("c4", 2.35, -1.67, 0, 2)]


def mesas(s, quem=range(8), dt=0.0):
    for i in quem:
        n, x, y, g, tp = MESA[i]; z = sentado(0.4575, KC)[0]; s.figurante("mesa_" + n, n, (x, y, z), g, int((s.T + dt) * 10 + i * 5) % 24, lambda f, tp=tp: come(f, tp), som=0.0)


def roda(s, quem=range(8), longe=1.0, ri_=True, dt=0.0):
    """a turma em volta do tombo, rindo"""
    for i in quem:
        n, x, y, g, ap = GENTE[i]; s.figurante("roda_" + n, n, (x * longe, -0.4 + (y + 0.4) * longe, 0), g, int((s.T + dt) * 13 + i * 4) % 12, lambda f, ap=ap: ri(f, ap))


def leva(B, C, Kb):
    E.bandeja(B, giro(0, 2, 0), (0, -1.42, 2.36), 1.0)


COLO = no_chao(KV)


# ---------------------------------------------------------------- gancho
@cena
def g1(s):
    s.trav(((1.9, -2.3, 1.05), (0.9, 3.0, 0.95), 56), ((-1.9, -6.4, 2.9), (0.55, 1.4, 0.95), 62)); s.sol["porta_casa"] = s.P.gira_solta("rua_dia", "porta_casa", -112 * mola((s.t - 0.05) / 0.32))
    p, g, L, v = caminho(s.t, (0.1, (0.92, 4.0)), (1.45, (0.92, 0.35)), (1.75, (0.90, 0.10))); a = v / 2.7
    if s.t < 1.62:
        c = corrida(L); s.ele((*p, 0.0), 0, ("susto", dict(abre=0.10, sa_e=14, sa_d=14)), c["be"], c["bd"], pernas=c["pernas"], sobe=c["sobe"], inclina=0.20)
    else:
        t = s.t - 1.62; y = K(t, (0, 0), (0.45, -58), (1.0, -58), (1.5, 62), (2.15, 62), (2.6, 0)); s.ele((*p, 0.0), K(t, (0, 0), (0.5, -24), (1.0, -24), (1.55, 26), (2.2, 26), (2.7, -8)), ke(t, (0, "susto"), (0.4, "medo", 0.3), (2.3, "triste", 0.4), yaw=y * 0.6), kb(t, (0, "corre_f"), (0.1, "aberto", 0.3), (2.3, "ombros", 0.35)), kb(t, (0, "corre_t"), (0.1, "aberto", 0.3), (2.3, "ombros", 0.35)), inclina=0.10 * math.exp(-t * 3) - 0.03, sobe=0.03 * abs(math.sin(5 * t)) * math.exp(-t * 0.6))


@cena
def tit(s):
    s.trav(((-1.9, -6.4, 2.9), (0.55, 1.4, 0.95), 62), ((-0.9, -8.6, 3.1), (0.3, 3.4, 3.05), 66)); s.ele((0.90, 0.10, 0), -8, ("triste", dict(pitch=6, gy=0.5)), "ombros", "ombros")
    for i, (n, x, y, t0) in enumerate((("tit_a", 0.435, 0.205, 0.12), ("tit_b", 0.435, 0.405, 0.42))):
        s.letra(n, x, y, 0.92 * mola((s.t - t0) / 0.26, 0.16), min(1, (s.t - t0) * 9), 2.5 * math.exp(-max(0, s.t - t0) * 4) * (-1) ** i)
    q = s.t - 0.86; s.letra("tit_q", 0.915, 0.305, 1.0 * mola(q / 0.30, 0.22) * (1 + 0.02 * math.sin(5 * s.T)), min(1, q * 9), 9 + 5 * math.sin(3.2 * s.t) - 60 * (1 - min(1, max(0, q / 0.3)))); s.clarao(0.55 * (1 - s.t / 0.16) if s.t < 0.16 else 0); s.iris(1.3 * (1 - vai(s.t, s.d - 0.34, s.d - 0.02)) if s.t > s.d - 0.36 else 2, 0.5, 0.55)


# ---------------------------------------------------------------- um dia antes
@cena
def a1(s):
    s.trav(((-4.6, -3.7, 2.25), (0.8, 0.9, 0.95), 64), ((-3.2, -3.4, 1.75), (0.6, 1.2, 0.95), 60)); z = max(0.0, 1.15 - s.t); mesas(s, dt=-3.0 * z * z)
    s.figurante("fila1", "c2", (-0.55, 2.10, 0), 176, int(s.T * 8) % 24, lambda f: dict(e="sorri", be=mv("bandeja", (0, 0, 0.02 * math.sin(f / 24 * 6.28))), bd="bandeja", bal=0, extra=leva)); s.ele((-1.50, 2.08, 0), 178, ("feliz", dict(yaw=10)), "solto", "solto", sobe=0.05 * abs(math.sin(5 * s.t))); s.pessoa("cantina", (-1.45, 3.62, 0), 2, ("neutro", dict(palp=0.3, boca_c=-0.4)), "caneta", "baixo")
    if s.t < 1.05:                                               # volta a fita: riscos e tremida
        k = 1 - s.t / 1.05
        def fita(im):
            H, W = im.shape[:2]; g = np.random.default_rng(s.n); im[:] = np.roll(im, int(k * 14 * math.sin(s.n * 1.9) * W / 1920), 1)
            for i in range(9):
                y = int(((i * 0.137 + s.t * 1.9) % 1.0) * H); h = int((3 + 9 * g.random()) * H / 1080); im[y:y + h] = im[y:y + h] * 0.45 + 255 * 0.55 * k + im[y:y + h] * 0.55 * (1 - k); im[y + h:y + 3 * h] = np.roll(im[y + h:y + 3 * h], int(60 * k * g.normal() * W / 1920), 1)
        s.po.append(fita)
    q = s.t - 0.25; s.letra("ontem", 0.5, 0.19, 0.95 * mola(q / 0.28, 0.16), min(1, q * 8) * (1 - vai(s.t, s.d - 0.35, s.d - 0.1)), 0); s.iris(1.3 * vai(s.t, 0, 0.35) if s.t < 0.36 else 2, 0.5, 0.55)


@cena
def a2(s):
    s.trav(((1.65, -0.75, 1.20), (-0.75, 2.40, 0.84), 52), ((1.30, -0.35, 1.18), (-0.90, 2.40, 0.86), 49)); s.pessoa("cantina", (-1.45, 3.62, 0), 0, ("neutro", dict(palp=0.42, boca_c=-0.6, pitch=-6)), mv("caneta", (0.06 * math.sin(3 * s.t), 0, 0.05 * math.sin(6 * s.t))), "mesa"); mesas(s, (0, 1, 2)); p, g, L, v = caminho(s.t, (0, (0.95, 1.55)), (1.35, (-0.95, 1.95)), (2.8, (-1.00, 1.95))); b = bracos_andar(L)
    s.ele((*p, 0), K(s.t, (0, -78), (1.15, -78), (1.6, -150)), ("feliz", dict(yaw=14 * math.sin(2.6 * s.t), rol=5 * math.sin(5.2 * s.t))), b[0], b[1], pernas=passos(L), sobe=0.05 * abs(math.sin(L / (1.04 * KV) * math.pi)) + (0.05 * abs(math.sin(6 * s.t)) if s.t > 1.5 else 0))


@cena
def a3(s):
    m, d = s.f("almoco", "macarrao") - 0.75, s.f("almoco", "melhor"); s.trav(((-0.05, -0.75, 1.16), (-1.30, 2.10, 0.84), 50), ((-0.35, -0.35, 1.12), (-1.36, 2.10, 0.86), 46)); s.pessoa("cantina", (-1.45, 3.62, 0), 4, ("neutro", dict(palp=0.35, boca_c=-0.5, pitch=-8 + 6 * vai(s.t, 0.8, 1.2))), "mesa", mv("caneta", (0.0, -0.15 * vem(s.t, 0.1, 1.0), 0.30 - 0.25 * vem(s.t, 0.2, 0.9))))
    cai = vai(s.t, 0.35, 0.72); g = K(s.t, (0, 180), (m - 0.35, 180), (m + 0.02, 12)); gi = K(s.t, (d + 0.02, 0), (d + 0.80, 360)); pul = 1.1 * vem(s.t, d + 0.05, d + 0.75) + 0.05 * abs(math.sin(7 * s.t)) * (s.t > m)
    e = ke(s.t, (0, ("alegre", dict(pitch=-8, gy=-0.6))), (m, ("louco", dict(pitch=-4, gy=-0.5, olho=1.18)), 0.15), (m + 0.7, ("alegre", dict(pitch=4, olho=1.12)), 0.2), (d - 0.05, ("feliz", dict(pitch=10, abre=0.16)), 0.2)); s.ele((-1.38, 2.02, 0), g + gi, e, "bandeja", "bandeja", sobe=pul, extra=lambda B, C, Kb: E.bandeja(B, giro(0, 2 + 3 * math.sin(3 * s.t) * (s.t > m), 0), (0, -1.42, 2.36 + 0.02 * math.sin(7 * s.t)), 1.0, comida=s.t > 0.70)); s.figurante("fila1", "c2", (-0.25, 2.10, 0), 176, int(s.T * 8) % 24, lambda f: dict(e="sorri", be="bandeja", bd="bandeja", extra=leva)); mesas(s, (0, 2, 3, 4))
    if s.t < 1.2:                                                # a concha põe o macarrão no prato
        q = K(s.t, (0, 0.62), (0.45, 0.30), (0.75, 0.30), (1.15, 0.9)); o = A(-1.38 + 0.06, 2.02 + 1.42 * KV, 2.36 * KV + q); s.obj("concha", lambda B: (B.poe(bola((0, 0, 0), (0.34, 0.34, 0.20), 14, 24), "#C9CEDF"), B.poe(Tubo([(0.0, 0.2, 0.05), (0.1, 0.9, 0.7), (0.1, 1.9, 1.3)], 0.06, 14, 12, 4).P, "#C9CEDF"), E.monte(B, lambda p: np.asarray(p, float) + A(0, 0, 0.06 - 0.9 * cai)) if s.t < 0.70 else None), o)
    if s.t > m:
        s.faiscas(A(-1.38, 1.75, 1.05), 0.55, 12, s.t - m, dura=1.4, tam=0.15)


@cena
def a4(s):
    u = vai(s.t, s.f("lugar", "coisa") - 0.35, s.f("lugar", "coisa") + 0.65); p, g, L, v = caminho(s.t, (0, (-0.35, 2.05)), (0.9, (0.0, 1.35)), (s.d + 0.4, (0.0, -0.95))); h = 1 - u; c = A(p[0] * 0.5 + 0.85 * h - 0.70 * u, p[1] - 2.60 * h - 1.25 * u, 1.05 * h + 0.30 * u); s.cam(c, (p[0] * 0.8, p[1], 0.86 * h + 0.14 * u), 54 - 14 * u); pe = passos(L); mesas(s, (0, 1, 2, 3, 4, 5, 6, 7) if u < 0.9 else (0, 2, 3, 5))
    s.ele((*p, 0), g, ("feliz", dict(yaw=10 * math.sin(2.2 * s.t), rol=5 * math.sin(4.4 * s.t))), "bandeja", "bandeja", pernas=pe, sobe=0.05 * abs(math.sin(L / (1.04 * KV) * math.pi)), extra=lambda B, C, Kb: (leva(B, C, Kb), cadarco(B, (-0.43, *pe[0]), s.t, arrasta=0.35)))


@cena
def a5(s):
    p, g, L, v = caminho(s.t, (0, (0.0, 0.55)), (s.d + 0.2, (0.0, -0.45))); pe = passos(L, a=0.40, h=0.20); q = A(p[0] - 0.12, p[1] - 0.12, 0.08); s.cam(q + A(-0.52 + 0.14 * s.u, -0.86 + 0.18 * s.u, 0.15), q + A(0.05, 0, 0.03), 46 - 4 * s.u); s.ele((*p, 0), 0, "feliz", "bandeja", "bandeja", pernas=pe, extra=lambda B, C, Kb: (leva(B, C, Kb), cadarco(B, (-0.43, *pe[0]), s.t, arrasta=0.30))); mesas(s, (0, 3))
    b = s.f("nem", "nem"); s.brilho(q + A(-0.06, -0.10, 0.06), 0.30, "#FFE27A", 0.45 * vem(s.t, b - 0.1, b + 0.9)); s.letra("exclama", 0.24, 0.34, 1.15 * mola((s.t - b) / 0.22, 0.2), min(1, (s.t - b) * 8), -12 + 4 * math.sin(8 * s.t))


@cena
def a6(s):
    ts = [s.f("passos", "um"), s.f("passos", "dois"), s.f("passos", "tres")]; k = sum(vai(s.t, t - 0.16, t + 0.10) for t in ts); L = (k + 0.5) * 2 * 0.50 * KV; pe = anda(-L / (2 * 0.50 * KV) * math.pi, 0.50, 0.42); y = 0.15 - L; piso = vai(s.t, ts[2] - 0.05, ts[2] + 0.1); s.cam((-1.28 + 0.10 * s.u, y - 0.72, 0.24), (0.02, y - 0.10, 0.17), 48 - 4 * s.u, rol=-3 * piso)
    s.ele((0, y, 0), 0, "feliz", "bandeja", "bandeja", pernas=pe, extra=lambda B, C, Kb: (leva(B, C, Kb), cadarco(B, (-0.43, *pe[0]), s.t, arrasta=0.25 - 0.5 * piso))); mesas(s, (3, 5, 7))
    for i, t in enumerate(ts):
        w = s.t - t - 0.06
        if 0 < w < 0.4:
            s.anel((0.12 if i % 2 else -0.12, y - 0.10, 0.02), 0.10 + 0.5 * w, 0.03, 0.5 * (1 - w / 0.4), "#FFFFFF", 26)
    s.linhas(0.35 * vem(s.t, ts[2], ts[2] + 0.4), 0.5, 0.75)


@cena
def a7(s):
    u = s.u; w = vai(s.t, 0.1, s.d, 1); a = math.radians(-62 + 50 * u); c = A(0.0, -0.20, 1.02); s.cam(c + A(2.75 * math.sin(a), -2.75 * math.cos(a), -0.05 - 0.35 * u), c + A(0, -0.22, -0.16), 52 - 4 * u, rol=5 * u); s.kw["forca"] = (0.86, 0.86, 0.96); q = 6 + 26 * w
    s.ele((0.0, 0.10 - 0.25 * w, 0.0), 0, ("susto", dict(pitch=6 + 6 * w, olho=1.22, abre=0.06 + 0.12 * w)), mv("bandeja", (0.18 * w, -0.45 * w, 0.40 * w)), mv("bandeja", (0.18 * w, -0.45 * w, 0.55 * w)), pernas=((0.35, 0.02), dict(j=(0.42, -0.50 - 0.15 * w, 1.05 + 0.12 * w), p=(0.42, -0.10 + 0.35 * w, 0.30 + 0.35 * w), a=-30)), incl=(-q, 4 * w), piv=(0, 0.4, 0), chao=0.0, extra=lambda B, C, Kb: cadarco(B, (-0.43, 0.35, 0.02), s.t * 0.3, arrasta=-0.3))
    o = A(0.02 + 0.55 * w, -0.46 - 0.92 * w, 0.76 + 0.34 * w); s.obj("bandeja", lambda B: E.bandeja(B, np.eye(3), (0, 0, 0), 1.0), o, giro(8 * w, -6 - 24 * w, 12 * w)); mesas(s, (0, 2, 3, 5), dt=0); s.escuro(0.10)


@cena
def a8(s):
    t = s.t; o = A(-0.25 + 0.35 * t, -0.9 - 0.2 * t, 1.55 + 2.0 * t - 1.7 * t * t); s.cam((0.75, -2.45, 0.62), o * A(0.8, 1, 0.9) + A(0, 0, 0.12), 54, rol=-6); s.obj("bandeja", lambda B: E.bandeja(B, np.eye(3), (0, 0, 0), 1.0, comida=t < 0.45), o, giro(200 * t, 70 + 330 * t, 50 * t)); mesas(s, (0, 1, 2)); s.obj("fios", lambda B: E.fios_voando(B, 0.12 + 0.6 * t, (0, 0, 0), 1.1, 3, 18, 0.9), o + A(0.10, 0.05, 0.10 + 0.55 * t)); s.linhas(0.22 * (1 - s.u), 0.5, 0.45)


@cena
def a9(s):
    t = s.t; o = A(0.25, -0.35, 1.72 + 0.55 * t - 0.35 * t * t); s.cam((-1.15 + 0.2 * s.u, -3.0, 0.98), (0.55, 0.0, 1.14), 62, rol=5); s.obj("fios", lambda B: E.fios_voando(B, 0.55 + 0.55 * t, (0, 0, 0), 1.35, 7, 30, 1.1), o)
    for n, x, y, g, q in (("menina", 1.55, 0.95, -30, 0), ("c5", 0.35, 1.55, -6, 1), ("colega", -0.75, 1.35, 20, 2)):
        s.pessoa(n, (x, y, 0), g, ("pasmo", dict(pitch=24, olho=1.2, gy=0.5)), kb(t, (0, "solto"), (0.1 + 0.08 * q, "bochecha" if q != 1 else "aberto", 0.2)), kb(t, (0, "solto"), (0.12 + 0.08 * q, "bochecha" if q != 1 else "aberto", 0.2)))
    mesas(s, (1, 4)); s.linhas(0.2 * (1 - s.u), 0.6, 0.4)


@cena
def a10(s):
    t = s.t; T = s.d; u = t / T; x = 1.25 - 2.15 * u; z = 0.62 + 1.9 * u - 2.35 * u * u; f = 1 - 0.55 * vai(t, 0.25, T - 0.3) if False else 1; s.cam((0.15 - 0.35 * u, -2.75, 0.85), (x * 0.75, -0.30, 0.95 * 0.6 + z * 0.4), 60, rol=4 - 8 * u); mesas(s, (0, 1, 3, 4, 2, 5))
    s.ele((x, -0.45, z - 0.66), -90, ("susto", dict(pitch=34, abre=0.20, olho=1.18, yaw=26)), mv("aberto", (-0.7, -0.5, 1.2 + 0.2 * math.sin(20 * t))), mv("aberto", (-0.7, -0.5, 1.2 - 0.2 * math.sin(20 * t))), pernas=(dict(j=(-0.45, 0.10 + 0.2 * math.sin(16 * t), 0.95), p=(-0.5, 0.25 + 0.35 * math.sin(16 * t), 0.0), a=-50), dict(j=(0.45, 0.10 - 0.2 * math.sin(16 * t), 0.95), p=(0.5, 0.25 - 0.35 * math.sin(16 * t), 0.0), a=-50)), incl=(-84 + 14 * (u - 0.5) * 2, 0), piv=(0, 0, 2.4), chao=0.0); s.linhas(0.34, 0.5 - 0.1 * u, 0.5)


@cena
def a11(s):
    b = s.f("adivinha", "cai") + 0.55; cai = max(0, s.t - (b - 0.55)) / 0.55; z = 3.1 - 1.75 * min(1, cai) ** 2; ja = s.t >= b; w = s.t - b; s.trav(((1.25, -3.15, 0.72), (0.02, -0.60, 0.66), 50), ((0.95, -2.90, 0.76), (0.0, -0.60, 0.70), 47)); mesas(s, (0, 1, 2, 3, 4, 5)); am = 0.16 * math.exp(-w * 7) * math.cos(w * 26) if ja else 0
    e = ke(s.t, (0, ("cansado", dict(rol=8, pitch=-4))), (0.55, ("duvida", dict(pitch=12, gy=0.7)), 0.3), (b - 0.42, ("susto", dict(pitch=22, gy=0.9)), 0.15), (b, ("esforco", dict(pitch=-10)), 0.06), (b + 0.45, ("sem_graca", dict(pitch=0)), 0.2)); s.ele((0, -0.45, COLO[0] - 0.02 * (am != 0)), 4, e, "coca" if s.t < 0.5 else kb(s.t, (0, "coca"), (0.5, "solto", 0.3), (b - 0.4, "guarda", 0.15), (b + 0.4, "solto", 0.3)), kb(s.t, (0, "solto"), (b - 0.4, "guarda", 0.15), (b + 0.4, "solto", 0.3)), pernas=COLO[1], sobe=am * 0.5, mac=(0.4 + 2.0 * math.exp(-w * 5)) if ja else False, chao=0.0, som=0.7)
    if not ja and s.t > b - 1.0:
        s.obj("fios", lambda B: E.fios_voando(B, 0.10, (0, 0, 0), 1.0, 5, 26, 1.0), (0, -0.45, z if cai > 0 else 3.1)); s.sombra((0, -0.45, 0.024), 0.5, 0.42, 0.5 * min(1, cai))
    if ja:
        s.letra("ploft", 0.745, 0.27, 0.80 * mola(w / 0.16, 0.25), min(1, w * 12) * (1 - vai(w, 0.55, 0.75)), 8)


@cena
def a12(s):
    p = s.f("cabelo", "pelo"); c = s.f("cabelo", "agora"); s.trav(((0.50, -2.75, 0.96), (0.0, -0.55, 0.80), 46), ((0.28, -2.10, 1.02), (0.0, -0.50, 1.03), 45)); mesas(s, (0, 1, 3, 4)); e = ke(s.t, (0, ("sem_graca", dict(gx=0))), (0.25, ("pasmo", dict(gy=0.95, pitch=2)), 0.15), (p, ("duvida", dict(gy=0.8)), 0.25), (c + 0.35, ("malandro", dict(rol=8)), 0.25), (s.d - 0.42, ("sem_graca", dict(pitch=-4)), 0.2))
    s.ele((0, -0.45, COLO[0]), 4, e, "solto", kb(s.t, (0, "solto"), (c - 0.05, mv("coca", (-0.10, -0.10, 0.12)), 0.3), (s.d - 0.35, "solto", 0.3)), pernas=COLO[1], mac=0.5 + 1.2 * vem(s.t, c + 0.1, c + 1.0), chao=0.0, som=0.7, quieto=0.3)


@cena
def a13(s):
    s.trav(((0.35, -1.55, 0.92), (1.42, 0.65, 0.90), 46), ((0.55, -1.15, 0.98), (1.45, 0.65, 0.94), 42)); q = math.sin(11 * s.t); s.pessoa("menina", (1.45, 0.62, 0), -26, ke(s.t, (0, "pasmo"), (0.15, ("alegre", dict(abre=0.2)), 0.12), (s.d - 0.4, "rimuito", 0.15)), kb(s.t, (0, "bochecha"), (1.4, "barriga", 0.2)), kb(s.t, (0, "bochecha"), (0.12, mv("aponta", (-0.1, 0, 0.1 * q)), 0.15)), sobe=0.10 * abs(math.sin(7 * s.t)), bal=0.5 * q, w=0.17)
    for i in (4, 6):
        n, x, y, g, ap = GENTE[i]; s.figurante("roda_" + n, n, (x + 0.35, y + 0.55, 0), g + 14, int(s.T * 13 + i * 4) % 12, lambda f, ap=ap: ri(f, ap))
    mesas(s, (3, 4))


@cena
def a14(s):
    s.trav(((-0.6, -3.95, 1.55), (0.0, 0.25, 0.72), 66), ((0.6, -3.75, 1.75), (0.0, 0.25, 0.70), 66)); roda(s); e = ke(s.t, (0, "sem_graca"), (0.6, "vergonha", 0.4)); s.ele((0, -0.45, COLO[0]), 6 * math.sin(1.4 * s.t), (e | dict(yaw=26 * math.sin(1.7 * s.t))), "solto", "solto", pernas=COLO[1], mac=True, chao=0.0, som=0.7); s.pessoa("cantina", (-1.45, 3.62, 0), 0, ("neutro", dict(palp=0.35, boca_c=-0.6)), "cintura", "cintura")


@cena
def a15(s):
    r = s.f("cantina", "ri") + 0.05; k = vai(s.t, r - 0.1, r + 0.2); q = math.sin(15 * s.t); s.trav(((-0.75, 1.55, 1.40), (-1.42, 3.62, 1.27), 47), ((-1.0, 1.75, 1.42), (-1.44, 3.62, 1.30), 41)); e = ke(s.t, (0, ("bravo", dict(palp=0.35))), (0.25, ("esforco", dict(palp=0.4, boca_w=0.09, boca_c=0.2)), 0.2), (r, ("rimuito", dict()), 0.12)); e["pitch"] += 7 * q * k; e["rol"] += 5 * math.sin(6 * s.t) * k
    s.pessoa("cantina", (-1.45, 3.62, 0), 4, e, kb(s.t, (0, "cintura"), (r, "barriga", 0.18)), kb(s.t, (0, "cintura"), (r + 0.05, mv("boca", (0.1, 0, 0.05 * q)), 0.2), (r + 1.7, "barriga", 0.3)), sobe=0.05 * abs(q) * k, inclina=0.05 + 0.10 * k * (0.6 + 0.4 * math.sin(4 * s.t)), bal=q * 0.4 * k)
    if s.t > r + 0.5:                                            # lágrima de tanto rir
        e["gota"] = ((s.t - r - 0.5) % 1.2) / 1.2


@cena
def a16(s):
    v = vai(s.t, 0.0, 0.45); s.trav(((0.16, -3.05, 1.02), (0.04, -1.41, 0.93), 46), ((0.05, -2.72, 1.00), (0.02, -1.41, 0.92), 38)); q = math.sin(12 * s.t); o, g = A(0.18, -1.05, 0), -4.0; k = 1.24; R = giro(g) @ giro(-7, 6, 5 + 1.2 * q); hand = A(-0.40, -1.46, 3.42); M = giro(g)
    s.pessoa("colega", o, g, ke(s.t, (0, "alegre"), (0.2, "rimuito", 0.2), yaw=-6, pitch=8 + 6 * q), ((0.42, -0.60, -0.62), (-0.10, -1.24, -0.70), "segura", (1, -0.3, 0), (0.1, -0.35, 1)), "barriga", sobe=0.04 * abs(q), extra=lambda B, C, Kb: E.celular(B, hand, giro(-7, 6, 5 + 1.2 * q), k)); p = o + KC * (M @ hand); s.placa("tela_figurinha", p + R @ A(0, -0.062 * k * KC, 0), 0.52 * k * KC, 1.08 * k * KC, M=R)
    for i, x, y, g_ in ((0, 0.95, -0.55, -28), (4, -0.95, -0.35, 26)):
        n, _, _, _, ap = GENTE[i]; s.figurante("roda_" + n, n, (x, y, 0), g_, int(s.T * 13 + i * 4) % 12, lambda f, ap=ap: ri(f, 3 if ap == 0 else ap))
    s.brilho(p + R @ A(0, -0.1, 0), 0.75, "#BFD8FF", 0.16)


@cena
def a17(s):
    d = s.f("demais"); s.trav(((-0.55, -2.05, 0.92), (0.0, -0.50, 0.90), 46), ((-0.32, -1.62, 0.98), (0.0, -0.50, 1.0), 38)); mesas(s, (3,)); roda(s, (0, 1, 6, 7), 1.15); q = math.sin(16 * s.t); s.ele((0, -0.45, COLO[0]), -6, ke(s.t, (0, "vergonha"), (d - 0.05, ("susto", dict(sa_e=16, sa_d=16)), 0.12), (s.ff("demais"), "arrasado", 0.3), yaw=9 * q * (d < s.t < d + 0.8)), kb(s.t, (0, "solto"), (d, "aberto", 0.15), (d + 0.9, "bochecha", 0.2)), kb(s.t, (0, "solto"), (d, "aberto", 0.15), (d + 0.9, "bochecha", 0.2)), pernas=COLO[1], mac=0.6, chao=0.0, som=0.7)


@cena
def a18(s):
    s.trav(((0.55, -2.4, 1.6), (0.0, -0.45, 0.5), 52), ((0.25, -3.3, 3.25), (0.0, -0.35, 0.15), 62)); f = 1 - 0.55 * vai(s.t, 0.5, s.d); s.kw["forca"] = (f, f, min(1, f * 1.12)); s.luz = (f + 0.05, f + 0.05, min(1, f * 1.15)); roda(s, longe=1.0 + 0.25 * s.u); s.luz = (1, 1, 1); s.ele((0, -0.45, COLO[0]), 2, ke(s.t, (0, "arrasado"), (1.6, ("chora", dict(pitch=-20)), 0.5)), kb(s.t, (0, "bochecha"), (1.5, "rosto", 0.35)), kb(s.t, (0, "bochecha"), (1.55, "rosto", 0.35)), pernas=(dict(j=(-0.42, -0.95, 2.35), p=(-0.45, -1.10, 1.30)), dict(j=(0.42, -0.95, 2.35), p=(0.45, -1.10, 1.30))), inclina=0.22, mac=True, chao=0.0, som=0.7)
    x, y = 0.5, 0.56; s.iris(0.75 - 0.52 * vai(s.t, 0.6, s.d - 0.5) - 0.40 * vai(s.t, s.d - 0.42, s.d - 0.04), x, y, (24, 14, 58))


# ---------------------------------------------------------------- de noite: o pedido
CAMA_D, CAMA_S = (0.0, -2.44, 0.264), (0.0, -2.80, 0.214)
LUA = (-0.74, 0.34, 0.58)


def na_cama(s, e, be="solto", bd="solto", inclina=0.0, sobe=0.0, **kw):
    s.ele(A(*CAMA_S) + A(0, 0, sobe), 180, e, be, bd, inclina=inclina, pernas=(), som=0, L=LUA, **kw)


@cena
def n1(s):
    s.luz = (0.74, 0.77, 1.02); i = -1.309 + 0.010 * math.sin(2.2 * s.t); o = A(*CAMA_D); H = o + A(0, 0, 0.406) + A(0, 0.921 * math.sin(i), 0.921 * math.cos(i)); s.trav((H + A(0.55, 1.55, 1.45), H + A(0.0, 0.25, 0.05), 52), (H + A(0.36, 1.10, 1.15), H + A(0.0, 0.12, 0.06), 44)); x = K(s.t, (0, 0), (1.4, 0), (1.8, -0.8), (2.6, -0.8), (3.0, 0.8), (3.9, 0.8), (4.3, 0)); a = vai(s.t, 1.5, 2.2)
    s.ele(o, 180, ke(s.t, (0, ("cansado", dict(pitch=62))), (2.0, ("triste", dict(pitch=60, agua=0.6)), 0.6), (4.2, ("arrasado", dict(pitch=60, palp=0.5)), 0.5), yaw=9 * x, gx=x), inclina=i, pernas=(), som=0, L=LUA); s.iris(1.3 * vai(s.t, 0.05, 0.5) if s.t < 0.5 else 2, 0.5, 0.5, (24, 14, 58))
    for j, (n, dx, dy, dz) in enumerate((("riso1", -0.52, 0.10, 0.30), ("riso2", 0.50, 0.05, 0.36), ("riso3", 0.02, -0.42, 0.62))):
        w = 6 * s.T + j * 2; s.placa(n, H + A(-dx * (1 + 0.06 * math.sin(1.3 * s.t + j)), dy + 0.15, dz + 0.05 * math.sin(1.7 * s.t + 2 * j)), 0.40 * a * (1 + 0.03 * math.sin(2 * w)), a=0.80 * a * (1 - vai(s.t, s.d - 0.5, s.d - 0.1)), rot=6 * math.sin(w), por_cima=False)


@cena
def n2(s):
    t0 = s.f("cadente", "estrela") - 0.1; v = (s.t - t0) / 1.15; p = s.f("cadente", "voce") - 0.08; vira = vai(s.t, t0 - 0.05, t0 + 0.4)
    if s.t < p:                                                  # de trás, a janela e a estrela passando
        s.trav(((1.95, -2.95, 1.98), (-2.6, -1.15, 1.42), 56), ((1.70, -2.90, 1.92), (-2.6, -1.00, 1.46), 52))
    else:                                                        # de frente: fecha os olhos e pede
        s.luz = (0.80, 0.83, 1.06); s.cam((-0.95 + 0.15 * s.u, -1.02, 1.55), (0.0, -2.72, 1.26), 48)
    na_cama(s, ke(s.t, (0, "triste"), (t0 + 0.1, ("alegre", dict(abre=0.05)), 0.3), (p + 0.45, ("calmo", dict(palp=1.0, pitch=-4)), 0.3), yaw=-10 + 62 * vira - 52 * vai(s.t, p - 0.1, p + 0.35), pitch=4 * vira), kb(s.t, (0, "solto"), (p + 0.2, "reza", 0.35)), kb(s.t, (0, "solto"), (p + 0.2, "reza", 0.35)), 0.05, 0)
    if 0 < v < 1.25:
        a, b = A(-16.0, 9.5, 9.6), A(-16.0, -2.5, 4.4)
        for i in range(26):
            q = v - i * 0.014
            if 0 < q < 1:
                s.brilho(a + (b - a) * q, (1.5 if i == 0 else 0.62) * (1 - i / 28), "#FFE9A0" if i else "#FFFFFF", 0.9 * (1 - i / 26))
        s.placa("faisca", a + (b - a) * min(1, v), 3.4, rot=80 * v, cor="#FFF3C4", a=1 - max(0, v - 0.9) * 3, luz=True)


@cena
def n3(s):
    s.luz = (0.80, 0.83, 1.06); s.trav(((-0.62, -1.42, 1.56), (0.0, -2.78, 1.40), 44), ((-0.46, -1.66, 1.54), (0.0, -2.78, 1.44), 38)); g = vai(s.t, 1.2, 2.6); na_cama(s, ke(s.t, (0, ("triste", dict(agua=0.8, palp=0.24))), (s.ff("pedido"), ("arrasado", dict(palp=1.0, pitch=-6)), 0.35), yaw=8, gota=(s.t - 1.1) / 1.5 if s.t > 1.1 else -1.0), "reza", "reza", 0.06)


@cena
def n4(s):
    o, a = s.f("anota", "olha"), s.f("anota", "anota"); s.trav(((0.20, -0.55, 1.42), (-1.95, -0.62, 1.60), 54), ((-0.30, -0.60, 1.46), (-1.95, -0.60, 1.62), 48)); ch = 0.62; q = 1 - vai(s.t, 0.1, ch, 3); p = A(-1.92 - 3.2 * q, -0.55 + 3.6 * q, 1.62 + 1.9 * q); br = max(0, 1 - abs(s.t - ch) / 0.28); b = mv("caneta", (0.06 * math.sin(26 * s.t), -0.05, 0.05 * math.sin(19 * s.t) + 0.1)) if s.t > a + 0.4 else "caneta"
    e = ke(s.t, (0, ("firme", dict())), (ch, "susto", 0.1), (o, ("alegre", dict(abre=0.06)), 0.25), (a + 0.1, ("firme", dict(gy=-0.7, gx=-0.4, pitch=-10, boca_c=0.6)), 0.25)); s.estrela(p, K(s.t, (0, 20), (ch, 60), (o - 0.05, 60), (o + 0.25, 92)), e, kb(s.t, (0, "corre_t"), (ch + 0.1, "solto", 0.2), (a - 0.1, "segura", 0.2)), kb(s.t, (0, "corre_f"), (ch + 0.1, "solto", 0.2), (a, "caneta", 0.2)) if s.t < a + 0.4 else b, roda=26 * br, prancheta=s.t > a, caneta=s.t > a + 0.05, brilha=0.35)
    if s.t < 0.95:
        for i in range(14):
            w = 1 - vai(s.t - i * 0.018, 0.1, ch, 3); s.brilho((-1.96 - 3.2 * w, -0.55 + 3.6 * w, 1.62 + 1.9 * w), 0.55 * (1 - i / 15), "#FFE27A", 0.6 * (1 - i / 14) * (1 - vai(s.t, 0.65, 0.95)))
        s.brilho((-1.85, -0.55, 1.62), 0.8 + 3.0 * max(0, s.t - ch), "#FFE27A", max(0, 0.8 - 2.4 * max(0, s.t - ch)) * (s.t > ch), img="anel")
    s.faiscas((-1.85, -0.55, 1.62), 0.70, 10, s.t - ch, dura=99, tam=0.11)


@cena
def n5(s):
    c = s.f("cuidado"); f = s.ff("deixa"); vo = max(0, s.t - f - 0.25); s.trav(((-0.30, -0.60, 1.46), (-1.95, -0.60, 1.62), 48), ((0.35, -0.75, 1.44), (-2.4, -0.45, 1.60), 54)); esc = 1 - 0.65 * vai(s.t, c, s.d); s.kw["forca"] = (0.35 + 0.65 * esc,) * 3
    if vo < 0.75:
        s.estrela(A(-1.92 - 4.5 * vo * vo, -0.55 - 0.3 * vo + 5.5 * vo * vo, 1.62 - 0.35 * vo + 4.2 * vo * vo), 92 - 40 * vai(vo, 0, 0.2), ke(s.t, (0, ("firme", dict(gy=-0.6))), (0.08, ("feliz", dict(abre=0.12)), 0.1)), "segura" if vo <= 0 else "corre_t", kb(s.t, (0, "caneta"), (0.05, mv("acena", (0.05 * math.sin(20 * s.t), 0, 0)), 0.15), (f + 0.15, "corre_f", 0.15)), prancheta=vo <= 0, roda=-14 * vem(s.t, 0, 0.5), brilha=0.35)
    s.faiscas((-1.95, -0.45, 1.66), 0.65, 18, s.t - f - 0.2, dura=0.9, tam=0.17)
    s.iris(1.05 - 0.55 * vai(s.t, c - 0.1, s.d - 0.6) - 0.55 * vai(s.t, s.d - 0.5, s.d - 0.06), 0.5, 0.45, (24, 14, 58))
