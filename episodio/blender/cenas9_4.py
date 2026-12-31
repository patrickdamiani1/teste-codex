"""EP09, capítulos 5 e 6: o escritório dos Achados e Perdidos do Mar, o polvo Otávio e o trato."""
from base9 import *
FRENTE = (0.0, -1.35)                                            # onde o cliente fica, na frente do balcão


def olhando(p, yaw, pitch):
    """ponto para onde a câmera olha: yaw 0 = para o balcão (+y), 90 = para a direita (+x)"""
    y, q = math.radians(yaw), math.radians(pitch); return A(*p) + A(math.sin(y) * math.cos(q), math.cos(y) * math.cos(q), math.sin(q)) * 3


def braco_t(sg, alvo, alto=0.30, fora=0.30, ponta=None):
    """tentáculo da frente (sg = -1 esquerda, 1 direita) que sai do corpo e leva a ponta até 'alvo'"""
    b0, b1, a = A(sg * 0.42, 1.30, 1.95), A(sg * 1.05, 0.72, 1.66), A(*alvo); m = (b1 + a) / 2 + A(sg * fora, 0, alto); return [b0, b1, m, a] + ([A(*ponta)] if ponta is not None else [])


def em_volta(p, r, g0, g1, n=5, dz=0.0, incl=0.0):
    """pontos de um laço em volta de p (graus g0 a g1)"""
    return [A(*p) + A(r * math.cos(math.radians(g)), r * math.sin(math.radians(g)), dz * i / (n - 1) + incl * math.sin(math.radians(g))) for i, g in enumerate(np.linspace(g0, g1, n))]


def pote(s, p, k=0.55, a=1.0, bolha=1.0, nome="pote"):
    """o pote do fôlego, de pé em cima de p"""
    p = A(*p); c = p + A(0, 0, 0.50 * k)
    if bolha > 0:
        s.folego(c, 0.27 * k * bolha, a)
    s.obj(nome, lambda B: Y.pote(B), p, k=k); s.placa("pote", c - s.dir * 0.36 * k, 0.76 * k, 1.02 * k)


def cartela(s, a, img="etiqueta", h=0.235, dx=0.34, z=2.12, rot=-5.0):
    """etiqueta pendurada no peito do personagem a"""
    im = {"etiqueta": 760 / 560}[img]; p = a.o_ + a.k_ * (a.M @ A(dx, -1.04, z)); s.placa(img, p, h * im, h, M=a.M, rot=rot)


def cupula(s, p=(-3.55, 0.15, 1.04), brilho=0.30, luz=(1.1, 1.08, 1.05)):
    """o chapéu do capitão embaixo da cúpula de vidro, em pé em cima de p"""
    p = A(*p); s.obj("chapeu", lambda B: Y.capitao(B, None, Q=lambda q: np.asarray(q, float)), p + A(0, 0, 0.05), giro(8), 0.26, luz=luz); s.placa("cupula", p + A(0, 0, 0.36) - s.dir * 0.30, 0.66, 0.96); s.brilho(p + A(0, 0, 0.3), 1.5, "#FFE9A8", brilho) if brilho else None; return p


def abraca(s, p, t=0.0, aperta=0.0):
    """os dois tentáculos da frente em volta da cúpula que está em p"""
    p = A(*p); w = 0.02 * math.sin(1.7 * t); r = 1 - 0.10 * aperta; L = [(-0.42, 1.30, 1.95), (-1.05, 0.72, 1.66)] + [p + A(x * r, y * r, z + w) for x, y, z in ((-0.78, 0.06, 0.34), (-0.42, -0.36, 0.28), (0.04, -0.46, 0.34), (0.42, -0.30, 0.44))]; R = [(0.42, 1.30, 1.95), (1.15, 0.72, 1.62)] + [p + A(x * r, y * r, z + w) for x, y, z in ((0.82, 0.02, 0.18), (0.46, -0.40, 0.10), (0.0, -0.50, 0.12), (-0.38, -0.36, 0.17))]; return {7: L, 0: R}


def conv(s, t, *q):
    """polvo falando: cara por tempo + corpo que mexe um pouquinho"""
    return ke(t, *q)


# ---------------------------------------------------------------- capítulo 5: não é um monstro
@cena
def e1(s):
    t = s.t; ee, ba = s.f("balcao", "e", 1), s.f("balcao", "balcao"); w = K(t, (ee - 0.10, 0.0), (ee + 0.34, 1.0)); p = A(0.15, -2.75, 1.50) + A(0.55, -1.75, 0.35) * vai(t, ee + 0.1, ee + 0.9); s.cam(p, olhando(p, 170 - 170 * w, -7 + 11 * w), 54 + 6 * w); s.acordado = False
    if w < 0.98:
        a = s.ele((0.42, -4.45, 0.02), 176, ke(t, (0, ("susto", dict(treme=1.0))), (0.7, ("medo", dict(gx=-0.3)), 0.2), (ee - 0.5, ("duvida", dict(gy=0.2)), 0.2)), "bochecha", "mostra", chao=0.02); m = mao_mundo(a, 1, "mostra"); s.placa("senha1", m + A(-0.04, 0.10, 0.14), 0.34, 0.42, rot=6)
    ab = vai(t, ba + 0.35, ba + 0.70); lx = A(-0.38, -0.30, 2.62) * (1 - ab) + A(-1.35, 0.05, 1.75) * ab; T = s.balcao(); T[7] = [(-0.42, 1.30, 1.95), (-1.20, 0.60, 1.55), lx + A(-0.62, 0.05, -0.95), lx + A(0, 0, -0.85)]
    s.otavio(e=ke(t, (0, ("sorri", dict())), (ba + 0.35, ("feliz", dict()), 0.2)), tent=T, w=0) if False else s.otavio(e=ke(t, (0, "sorri"), (ba + 0.40, "feliz", 0.2)), tent=T); s.obj("lupa", lambda B: Y.lupa(B), lx, giro(0, 0, 4 * math.sin(3 * t)), 0.52)
    if ab < 0.98:                                                # o olho gigante era só o olho dele atrás da lupa
        s.obj("olhao_lupa", lambda B: X.olhao(B, 1 - 0.95 * pulso(t, ba + 0.05, 0.22), 0.25 * math.sin(2 * t), 0, 0.42, t), lx + A(0, 0.30 + 0.5 * ab, 0), k=0.42 * (1 - 0.55 * ab), luz=(1.1, 1.05, 1.05))
    s.placa("lente", lx + A(0, -0.03, 0), 1.0, 1.0, M=np.eye(3))
    if t > ba + 0.3:
        s.faiscas((0, 0.2, 2.6), 1.9, 16, t - ba - 0.3, "#FFE9A0", 0.16, 4, 1.2)


@cena
def e2(s):
    t = s.t; bo, eu, su, po = s.f("bemvindo", "bom"), s.f("bemvindo", "eu"), s.f("bemvindo", "sua"), s.f("bemvindo", "por"); s.cam(K(t, (0, (-0.2, -4.95, 2.30)), (0.9, (-0.2, -4.90, 2.30)), (eu - 0.2, (-0.25, -4.55, 2.15)), (su, (-0.75, -4.55, 1.95)), (s.d, (-0.70, -4.40, 1.95))), K(t, (0, (0, 0.6, 3.80)), (0.9, (0, 0.6, 3.78)), (eu, (0.05, 0.6, 2.25)), (su, (0.25, 0.4, 1.95)), (s.d, (0.25, 0.4, 1.95))), 60)
    a = vai(t, 0.3, 0.6) * (1 - vai(t, eu, eu + 0.3)); ac = 0.22 * math.sin(11 * t) * a; est = vai(t, su - 0.15, su + 0.35); T = s.balcao(); alto = A(1.95 + ac, 0.10, 3.05); pede = A(0.62, -0.95, 1.36 + 0.02 * math.sin(3 * t)); base = A(0.42, -0.10, 1.22); q = base * (1 - a) + alto * a; q = q * (1 - est) + pede * est
    T[0] = [(0.42, 1.30, 1.95), (1.15, 0.70, 1.75 + 0.35 * a), (q + A(1.30, 0.65, 1.75 + 0.35 * a)) / 2 + A(0.15 * a, 0, 0.18 * est), q]
    s.otavio(e=ke(t, (0, "alegre"), (bo, "feliz", 0.15), (eu - 0.1, ("sorri", dict(pitch=-8)), 0.2), (su, ("sorri", dict(pitch=-14, yaw=4)), 0.2)), tent=T); an = K(t, (0, -4.30), (eu + 0.3, -1.45)); r = anda(-(an + 4.3) / (2 * 0.52 * KV) * math.pi, 0.5, 0.25) if an < -1.5 else None; L = an + 4.3; be, bd = bracos_andar(L) if an < -1.5 else ("solto", "mostra"); at = s.ele((0.05 - 0.40 * (an + 4.3) / 2.85, an, 0.02), 180, "pasmo", be, bd, pernas=r, chao=0.02)
    if an >= -1.5:
        m = mao_mundo(at, 1, "mostra"); s.placa("senha1", m + A(0.02, 0.06, 0.16), 0.26, 0.33, rot=4)


@cena
def e3(s):
    t = s.t; se, um = s.f("senha", "senha"), s.f("senha", "um"); s.trav(((-1.45, -4.35, 1.90), (-0.45, 0.5, 2.15), 52), ((-1.30, -4.05, 1.90), (-0.45, 0.5, 2.18), 52)); q = vai(t, 0.1, se); T = s.balcao(); p = A(0.62, -0.95, 1.36) * (1 - q) + A(0.34, -0.05, 2.02) * q; p = p + A(0, 0, 0.55 * mola((t - um) / 0.2, 0.2) * (t > um)); T[0] = [(0.42, 1.30, 1.95), (1.20, 0.55, 1.72), (1.05, 0.05, 1.70) if t < um else (1.15, 0.0, 2.05), p]
    s.otavio(e=ke(t, (0, ("sorri", dict(pitch=-10))), (se - 0.1, ("duvida", dict(pitch=-14, gx=0.4, gy=-0.6)), 0.2), (um - 0.06, ("rimuito", dict(pitch=6)), 0.10)), tent=T); s.placa("senha1", p + A(-0.10, -0.08, 0.12), 0.34, 0.44, rot=-6 + 8 * math.sin(7 * t) * (t > um)); u = t - um
    s.papelinhos((-0.6, -0.1, 2.4), u, 34, 5, 1.0, 2.6, 1.3, 1.13); s.papelinhos((0.9, 0.2, 2.6), u - 0.05, 30, 8, 1.0, 2.6, 1.3, 1.13); s.brilho((-2.05, -0.02, 1.62), 1.3, "#FF7A4A", 0.5 * (0.6 + 0.4 * math.sin(12 * t)) * (t > se)); s.ele((-0.35, -1.45, 0.02), 178, ke(t, (0, "duvida"), (um, "susto", 0.1)), "solto", kb(t, (0, "mostra"), (0.3, "solto", 0.25), (um, "guarda", 0.1)), chao=0.02, sobe=0.10 * pulso(t, um, 0.3))


@cena
def e4(s):
    t = s.t; pr = s.f("cinquenta", "primeiro"); s.trav(((2.75, 0.05, 3.10), (-0.15, -2.75, 0.45), 62), ((2.95, 0.20, 3.35), (-0.10, -2.7, 0.42), 63)); vi = K(t, (pr - 0.3, 180), (pr, 180 - 150)); s.ele((0.0, -1.35, 0.02), vi, ke(t, (0, ("duvida", dict())), (pr - 0.1, ("duvida", dict(yaw=22, pitch=8)), 0.2), (pr + 0.6, ("sem_graca", dict(yaw=-18, pitch=8)), 0.25)), kb(t, (0, "solto"), (pr + 0.5, "ombros", 0.25)), kb(t, (0, "solto"), (pr + 0.5, "ombros", 0.25)), chao=0.02)
    x = -4.4 + 1.25 * t; z = 0.24 + 0.22 * abs(math.sin(2.6 * t))                      # bolinha de alga rolando na fila vazia

    def rolinho(B):
        g = np.random.default_rng(2)
        for i in range(12):
            v = uni(g.normal(0, 1, 3)); u = uni(np.cross(v, g.normal(0, 1, 3))); w = np.cross(v, u); a = np.linspace(0, 5.2, 14); r = 0.80 + 0.2 * g.random(); B.poe(E.Tubo(np.outer(np.cos(a), u) * r + np.outer(np.sin(a), w) * r, [0.055, 0.075, 0.05], 26, 8, 2).P, ("#5FBF6B", "#3F9E62", "#8AD07A")[i % 3], 0.02)
    s.obj("rolinho", rolinho, (x, -3.4 + 0.3 * math.sin(1.3 * t), z), giro(20, 0, 0) @ giro(0, 0, 0) @ np.array([[math.cos(6 * t), 0, math.sin(6 * t)], [0, 1, 0], [-math.sin(6 * t), 0, math.cos(6 * t)]]), 0.24, som=0.5, chao=0.02)
    T = s.balcao(); s.otavio(e="sorri", tent=T)


# ---------------------------------------------------------------- tudo que cai no mar
def oculos(B, cor="#2F8FE8"):
    for sg in (-1, 1):
        B.poe(Y.aro((sg * 0.30, 0, 0), 0.24, 0.045, A([1, 0, 0], [0, 0, 1], [0, -1, 0]).T, 34, 10), cor); B.poe(E.Tubo([(sg * 0.54, 0.02, 0.04), (sg * 0.56, 0.40, 0.04), (sg * 0.54, 0.66, -0.06)], 0.034, 12, 8, 3).P, cor)
    B.poe(E.Tubo([(-0.08, 0, 0.05), (0, -0.02, 0.10), (0.08, 0, 0.05)], 0.036, 8, 8, 3).P, cor)


def chave(B, cor="#FFC83A"):
    B.poe(Y.aro((0, 0, 0.42), 0.21, 0.065, A([1, 0, 0], [0, 0, 1], [0, -1, 0]).T, 30, 10), cor); B.poe(E.Tubo([(0, 0, 0.21), (0, 0, -0.52)], 0.062, 14, 12, 3).P, cor); [B.poe(E.Tubo([(0, 0, z), (0.22, 0, z)], 0.055, 6, 10, 3).P, cor) for z in (-0.30, -0.48)]


COISAS = [lambda B: Y.chinelo(B, lambda q: np.asarray(q, float) @ giro(0, -90, 0).T), lambda B: Y.garrafa(B, lambda q: (np.asarray(q, float) - A(0, 0, 0.45)) * 1.1, False), lambda B: Y.bola_praia(B, lambda q: np.asarray(q, float) * 0.46), oculos, lambda B: Y.dentadura(B, lambda q: np.asarray(q, float), 8), chave, lambda B: Y.maca(B, lambda q: np.asarray(q, float) * 0.9), lambda B: E.celular(B, (0, 0, 0), k=0.75)]
MAOS = [(1.42, 0.15, 1.72), (2.05, 0.35, 2.42), (1.90, 0.55, 3.25), (1.10, 0.70, 3.88), (-1.10, 0.70, 3.88), (-1.90, 0.55, 3.25), (-2.05, 0.35, 2.42), (-1.42, 0.15, 1.72)]


@cena
def e5(s):
    t = s.t; co = s.f("conta"); W = [s.f("conta", w) for w in ("um", "dois", "tres", "quatro", "cinco", "seis", "sete", "oito", "nove")]; mi = s.f("conta", "milhao"); s.cam(K(t, (0, (-3.4, -3.1, 2.55)), (co - 0.1, (-1.2, -4.3, 2.35)), (W[4], (-0.2, -4.55, 2.35)), (mi, (0.0, -4.85, 2.45))), K(t, (0, (1.9, 3.6, 2.9)), (co - 0.1, (0.15, 0.6, 2.62)), (mi, (0, 0.6, 2.62))), 60); T = {}; jo = vai(t, mi, mi + 0.25); en = vai(t, co - 1.2, co - 0.3)
    for i in range(8):
        b = 0.24 * pulso(t, W[i] - 0.05, 0.34); p = A(*MAOS[i]) + A(0, -0.2 * b, b + 0.05 * math.sin(2 * t + i) + 0.35 * jo) - A(0, 0, 0.9 * (1 - en)); sg = 1 if i < 4 else -1; j = i if i < 4 else 7 - i; b1 = A(sg * (1.05 + 0.10 * j), 0.75 + 0.12 * j, 1.55 + 0.32 * j); T[i] = [(sg * 0.42, 1.35 + 0.12 * j, 1.95), b1, (b1 + p) / 2 + A(sg * 0.30, 0, -0.10), p]; f = p + A(0, -0.05, 0.20); v = t - mi
        if v > 0:
            f = f + A(sg * (0.5 + 0.3 * j) * v, -0.4 * v, 3.2 * v - 3.0 * v * v)
        s.obj(f"coisa{i}", COISAS[i], f, giro(10 * math.sin(2 * t + i) + 200 * max(0, v), 0, 8 * math.sin(3 * t + i)), 0.42, luz=(1.05, 1.02, 1.0))
    s.otavio(e=ke(t, (0, ("sorri", dict(yaw=14))), (co, ("sorri", dict(yaw=16, gx=0.7, gy=-0.2)), 0.2), (W[4], ("sorri", dict(yaw=-14, gx=-0.7, gy=0.3)), 0.25), (mi, ("rimuito", dict(yaw=0)), 0.12)), tent=T); s.papelinhos((0, 0.3, 3.0), t - mi, 44, 4, 1.25, 2.4, 1.5, 1.13)


@cena
def e6(s):
    t = s.t; W = [s.f("chinelo", w) for w in ("chave", "oculos", "celular", "chinelo")]; mu, um = s.f("chinelo", "muito"), s.f("umpe"); s.cam(K(t, (0, (0.0, -3.30, 2.0)), (mu, (0.0, -3.10, 2.0)), (um - 0.15, (0.0, -3.15, 2.05)), (s.d, (0.05, -2.95, 2.05))), K(t, (0, (0, 0.2, 1.93)), (mu, (0, 0.2, 1.95)), (um - 0.15, (0.0, 0.6, 2.10)), (s.d, (0, 0.6, 2.16))), 60); X0 = (-0.95, -0.42, 0.18, 0.78)
    for i, (w, f, h, M) in enumerate(zip(W, (chave, oculos, lambda B: E.celular(B, (0, 0, 0), k=0.75), COISAS[0]), (0.18, 0.11, 0.17, 0.20), (giro(14), giro(-10), giro(8, -8), giro(-14)))):
        u = t - w + 0.12
        if u > 0:
            z = 1.115 + h + 1.3 * max(0, 1 - u / 0.16) ** 2 + 0.10 * abs(math.sin(9 * u)) * math.exp(-6 * u); s.obj(f"item{i}", f, (X0[i], -0.22, z), M, 0.36, som=0.6, chao=1.115)
    g = np.random.default_rng(8); CC = ("#2F8FE8", "#FF6F91", "#35D0BC", "#FFC83A", "#9A6BE8", "#F0503F", "#7BD35F"); n = 0
    for i in range(30):                                          # chuva de chinelo
        z = g.random(6); u = t - mu - 0.9 * z[0]; x, y = -1.75 + 3.5 * z[1], -0.34 + 0.62 * z[2]; pi = 1.13 + 0.10 * (i % 4) * (1 - abs(x) / 2.4)
        if u > 0 and (t < um + 9):
            q = max(0, 1 - u / 0.30); s.obj(f"ch{i}", lambda B, c=CC[i % 7], c2=CC[(i + 3) % 7]: Y.chinelo(B, cor=c, tira=c2, solto=True), (x, y, pi + 2.4 * q * q), giro(360 * z[3], 30 * (z[4] - 0.5) + 200 * q, 30 * (z[5] - 0.5)), 0.30, som=0.25 * (q == 0), chao=1.115)
    ro = 25 * math.sin(2.2 * t); T = {7: s.balcao()[7], 0: braco_t(1, (0.80, -0.15, 2.05), 0.10, 0.35)}; T[7] = [(-0.42, 1.30, 1.95), (-1.35, 0.7, 1.75), (-1.55, 0.35, 2.10), (-1.10, 0.30, 2.55 + 0.05 * math.sin(4 * t))] if t > um - 0.2 else T[7]; s.obj("chin_ot", COISAS[0], (0.74, -0.20, 2.30), giro(ro), 0.34) if t > um - 0.3 else None
    s.otavio(e=ke(t, (0, ("sorri", dict(pitch=-14))), (mu, ("feliz", dict(pitch=-6)), 0.2), (um - 0.1, ("duvida", dict(yaw=16, gx=0.6, gy=-0.3)), 0.2), (um + 1.6, ("duvida", dict(yaw=4, gx=0, gy=0.1, sy_e=1.0)), 0.25)), tent=T if t > um - 0.3 else {0: braco_t(1, (0.95, 0.30, 1.55)), 7: braco_t(-1, (-0.95, 0.30, 1.55))})


# ---------------------------------------------------------------- vim buscar o meu fôlego
def contra(s, zoom=0.0, dx=0.0):
    """câmera na frente do balcão, olhando para o cliente (que fica em CLI)"""
    s.cam((0.95 + dx - 0.18 * zoom, -0.66 - 0.18 * zoom, 1.34 - 0.03 * zoom), (-0.03, -2.25, 1.11 + 0.09 * zoom), 60 - 4 * zoom)       # a cabeça inteira sempre dentro do quadro


CLI = (0.0, -2.25, 0.02)


@cena
def e7(s):
    t = s.t; me = s.f("vim", "meu"); contra(s, s.u); s.ele(CLI, 152, ke(t, (0, ("firme", dict(sa_e=2, sa_d=2))), (me, ("triste", dict(pitch=2, agua=0.0)), 0.25)), "solto", kb(t, (0, "solto"), (me - 0.15, "coracao", 0.25)), chao=0.02)


@cena
def e8(s):
    t = s.t; f2, ac, pa = s.f("achei", "folego", 1), s.f("achei", "achei"), s.f("achei", "cheirinho"); s.cam(K(t, (0, (-0.35, -3.0, 2.05)), (ac, (-0.25, -2.8, 2.05)), (s.d, (-0.15, -2.45, 2.0))), K(t, (0, (0.1, 0.8, 2.25)), (s.d, (0.15, 0.6, 2.10))), 52); q = vai(t, ac - 0.25, ac + 0.12); T = {}
    for i, sg in ((0, 1), (7, -1), (1, 1), (6, -1)):             # procura em todo canto
        f = 7 * t + i * 1.9; j = i in (1, 6); p = A(sg * (1.65 + 0.35 * j) + 0.22 * math.sin(f), 0.35 + 0.35 * j, 1.75 + 1.15 * j + 0.28 * math.cos(f * 0.8)); T[i] = braco_t(sg, p, 0.12, 0.35)
    if q > 0:
        p = A(0.62, -0.05, 1.32 + 0.60 * q + 0.03 * math.sin(3 * t)); T[0] = [(0.42, 1.30, 1.95), (1.25, 0.62, 1.70), p + A(0.62, 0.15, -0.22), p + A(0.02, 0.06, -0.05)]; T[7] = s.balcao()[7]; pote(s, p, 0.62 * (0.6 + 0.4 * q)); s.brilho(p + A(0, -0.1, 0.3), 3.2, "#FFC83A", 0.35 * q)
    y = 26 * math.sin(4.2 * t); s.otavio(e=ke(t, (0, ("pensa", dict(yaw=y, gx=0.9 * math.sin(4.2 * t)))), (ac - 0.1, ("rimuito", dict(yaw=6, pitch=0)), 0.12), (pa - 0.1, ("feliz", dict(yaw=8, pitch=-12)), 0.2)), tent=T, luz=(1.0 + 0.10 * q, 1.0 + 0.04 * q, 1.0 - 0.04 * q))


@cena
def e9(s):
    t = s.t; qu = s.f("quecomp", "comprovante"); f = s.f("comprovante"); s.trav(((3.25, -2.35, 1.80), (0.0, -0.05, 1.86), 60), ((3.10, -2.25, 1.80), (0.0, -0.05, 1.90), 60)); q = vai(t, f - 0.05, f + 0.25); p = A(-0.10, -0.40, 1.14) * (1 - q) + A(-1.30, 0.30, 2.45) * q + A(0, 0, 0.03 * math.sin(3 * t)); T = s.balcao(); T[7] = [(-0.42, 1.30, 1.95), (-1.35 - 0.3 * q, 0.80, 1.75 + 0.2 * q), p + A(-0.60, 0.25, -0.05), p + A(-0.04, 0.10, 0.02)]; pote(s, p, 0.55)
    s.otavio(gira=22, e=ke(t, (0, ("sorri", dict(yaw=-14))), (f, ("firme", dict(pitch=-6, sy_d=0.4)), 0.15), (qu, ("firme", dict(pitch=-10, palp=0.35)), 0.2)), tent=T); s.ele((0.05, -1.36, 0.02), 142, ke(t, (0, ("feliz", dict(pitch=6, yaw=14))), (f + 0.15, ("pasmo", dict(pitch=10)), 0.12), (s.f("quecomp"), ("duvida", dict(pitch=8)), 0.15)), kb(t, (0, "estica"), (f + 0.5, "ombros", 0.25)), kb(t, (0, "estica"), (f + 0.5, "ombros", 0.25)), chao=0.02)


# ---------------------------------------------------------------- o sinal das coisas sem dono
@cena
def e10(s):
    t = s.t; pe, si, no, na = s.f("sinal", "peito"), s.f("sinal", "sinal", 1), s.f("nome"), s.f("naosei"); w = K(t, (0, 0.0), (no - 0.25, 0.1), (na, 1.0), (s.d, 1.5)); contra(s, w); s.acordado = True; tq = vai(t, pe - 0.35, pe) * (1 - vai(t, no - 0.2, no + 0.2)); z = 0.02
    a = s.ele(CLI, 152, ke(t, (0, ("duvida", dict())), (pe - 0.1, ("duvida", dict(pitch=-16, gy=-0.8)), 0.2), (si + 0.6, ("pasmo", dict(pitch=0)), 0.2), (no + 0.1, ("duvida", dict(gy=0.4, gx=0.3)), 0.25), (na - 0.15, ("triste", dict(agua=0.55, gy=-0.3)), 0.25)), kb(t, (0, "solto"), (pe - 0.2, "mostra", 0.3), (no, "solto", 0.3)), kb(t, (0, "solto"), (na - 0.1, "coracao", 0.3)), chao=0.02)
    if tq > 0.02:                                                # a pontinha do tentáculo aponta o "?"
        c = a.o_ + a.k_ * (a.M @ A(0.12, -0.80, 2.55)); b = c + A(0.05, 0.10, -0.01) * tq + A(0.2, 1.3, -0.5) * (1 - tq); P = [(-1.7, -0.45, 0.55), (-1.05, -0.95, 0.62), (-0.55, -1.45, 0.62), b]; s.obj("tent_f", lambda B: Y.tentaculo(B, P, (0.22, 0.17, 0.11, 0.04)), (0, 0, 0), k=1.0); s.brilho(a.o_ + a.k_ * (a.M @ A(0, 1.3, 2.7)), 1.9 + 0.12 * math.sin(5 * t), "#FFE27A", 0.60 * tq, img="raios", rot=12 * t) if t > si - 0.2 else None      # a luz fica atrás dele, para o "?" continuar escuro


@cena
def e11(s):
    t = s.t; do, ob, mi, um = s.f("objeto", "dono"), s.f("objeto", "objeto"), s.f("objeto", "milhoes"), s.f("objeto", "um"); v = t - ob + 0.12
    if v < 0.42:                                                 # PÁ! o carimbo
        s.cam((-1.95, -2.85, 1.80), (0.02, -0.40, 1.97), 60); de = 1 - vai(v, -0.12, 0.0) if v < 0.0 else 0.0; p = A(0.02, -1.02, 1.62 + 0.9 * de); T = s.balcao(); T[0] = [(0.42, 1.30, 1.95), (1.05, 0.55, 2.20), (0.55, -0.20, 2.30 + 0.5 * de), p + A(0, 0.05, 0.30)]; s.obj("carimbo", lambda B: Y.carimbo(B), p, giro(0, 24), 0.36); a = s.ele((0, -1.38 - 0.05 * (de == 0), 0.02), 180, "susto" if de == 0 else "duvida", "guarda", "guarda", chao=0.02); s.otavio(e=ke(t, (0, ("firme", dict(pitch=-10))), (ob - 0.2, ("esforco", dict(pitch=-12)), 0.1)), tent=T); s.grito("carimbada", (0.45, -1.0, 1.9), v, 0.75, 8, 0.6, 0.06, -0.08); s.linhas(0.35 * max(0, 1 - v / 0.3)) if v > 0 else None; return
    u = vai(v, 0.42, 1.45); w = vai(v, 1.25, 1.75); a0, a1 = A(0.4, -1.5, 1.0), A(3.86, 1.32, 1.93); h = a0 * (1 - u) + a1 * u + A(0, 0, 0.45 * math.sin(math.pi * u)); s.cam(A(0.55, -4.1, 1.95) * (1 - u) + A(1.35, -2.75, 2.25) * u, A(0.7, -0.6, 1.9) * (1 - u) + A(3.80, 1.4, 2.62) * u + A(0, 0, 0.35 * math.sin(math.pi * u)), 56 - 6 * u); gi = 180 - (180 + 34) * u
    a = s.ele(h + A(0, 0, 0.02 * math.sin(6 * t)), gi, ke(t, (0, "susto"), (ob + 1.45, ("sem_graca", dict(palp=0.35)), 0.2)), "solto", "solto", pernas=((0.25 * math.sin(9 * t) * (1 - w), 0.1), (-0.25 * math.sin(9 * t) * (1 - w), 0.1)) if w < 0.9 else None, som=w * 0.7, chao=1.91); cartela(s, a)
    if w < 0.98:
        c = h + A(0, 0, 0.48); b = c + A(0.7, 0.9, 1.0) * w; L = [(0.9, 1.2, 2.0), (1.6 + 0.6 * u, 0.7, 2.3), b + A(-0.45, 0.32, 0.25)] + [q + A(0.6, 0.8, 0.8) * w for q in em_volta(c, 0.29, 150, 470, 7, -0.10)]; s.obj("tent_f", lambda B: Y.tentaculo(B, L, (0.24, 0.17, 0.12, 0.05), 0, 70), (0, 0, 0), k=1.0)
    if u > 0.5:
        T = s.balcao(); s.otavio(gira=48, e="feliz", tent={7: T[7]}, sem=(0,))


@cena
def e12(s):
    t = s.t; pr, ni = s.f("placa", "proibido"), s.f("placa", "ninguem"); s.trav(((0.75, -4.35, 2.05), (1.30, 0.9, 2.22), 62), ((0.85, -4.10, 2.05), (1.32, 0.9, 2.24), 62)); b = 0.10 * pulso(t, pr, 0.2) + 0.10 * pulso(t, s.f("placa", "cair"), 0.2); q = vai(t, 0.9, pr - 0.15); p = A(-0.42, -0.35, 1.30 + 0.62 * q + b); T = {7: braco_t(-1, p + A(-0.20, 0.10, -0.38), 0.05, 0.30), 0: [(0.42, 1.30, 1.95), (1.15, 0.65, 1.85), (1.75, 0.45, 2.45), (1.45, 0.25, 2.85 + 0.20 * math.sin(14 * t) * (t > ni))]}
    s.otavio(gira=14, e=ke(t, (0, ("bravo", dict(pitch=2, yaw=8))), (pr - 0.1, ("bravo", dict(yaw=-18, pitch=-4)), 0.15), (ni - 0.1, ("arrasado", dict(yaw=20, agua=0.6, pitch=6)), 0.15)), tent=T, luz=(1.04, 0.98, 0.98)); s.obj("pau_pl", lambda B: B.poe(E.Tubo([(0, 0.05, -0.50), (0, 0.05, -0.10)], 0.030, 6, 10, 2).P, "#C58A52"), p, k=1.0); s.placa("placa_cair", p + A(0, 0, 0.12), 0.98, 0.60, rot=3 * math.sin(20 * t) * (t > pr)); a = s.ele((3.83, 1.30, 1.92), -38, ke(t, (0, ("sem_graca", dict(yaw=-16))), (pr, ("sem_graca", dict(yaw=-24, gx=-0.6)), 0.2), (ni + 0.3, ("vergonha", dict(yaw=-10)), 0.25)), "solto", kb(t, (0, "solto"), (ni + 0.2, "nada" if False else "costas", 0.3)), chao=1.91, som=0.6); cartela(s, a)


# ---------------------------------------------------------------- 18 mil pães
@cena
def e13(s):
    t = s.t; ce, pa, cu = s.f("ceu"), s.f("ceu", "pao"), s.f("ceu", "ceu"); v = t > ce - 0.12
    if not v:
        s.trav(((0.35, -3.9, 1.65), (4.9, -1.55, 1.75), 56), ((0.75, -3.75, 1.65), (4.9, -1.55, 1.75), 56)); r = 0.30 + 1.0 * min(1.3, t); a = s.ele((1.35 + 0.95 * vai(t, 0, 1.0), -2.05, 0.02), 90 - 28 * vai(t, 0.9, 1.3), ke(t, (0, ("pasmo", dict(pitch=8))), (1.0, ("duvida", dict(pitch=6, yaw=-14)), 0.2)), "solto", kb(t, (0, "solto"), (0.7, "aponta", 0.25)), pernas=passos(0.95 * min(1, t)) if t < 1.0 else None, chao=0.02); cartela(s, a); return
    s.trav(((-0.55, -3.0, 1.95), (0.25, 0.7, 2.42), 54), ((-0.45, -2.7, 1.95), (0.25, 0.7, 2.45), 54)); q = vai(t, pa - 0.3, pa + 0.1); p = A(0.80, -0.05, 1.45 + 0.95 * q); T = {0: braco_t(1, p + A(0.05, 0.12, -0.10), 0.05, 0.40), 7: [(-0.42, 1.30, 1.95), (-1.15, 0.65, 1.85), (-1.65, 0.45, 2.60), (-1.20, 0.30, 3.35 + 0.12 * math.sin(4 * t))] if t > cu - 0.6 else s.balcao()[7]}; s.obj("pao_ot", lambda B: Y.pao(B), p + A(0, 0, 0.12 + 0.03 * math.sin(3 * t)), giro(12, 62, 0), 0.42)
    s.otavio(gira=6, e=ke(t, (0, "sorri"), (pa - 0.1, ("carinho", dict(yaw=14, gy=-0.2, gx=0.5)), 0.2), (cu - 0.5, ("pasmo", dict(yaw=-6, pitch=22, gy=0.8, abre=0.0)), 0.25)), tent=T); s.raios(0.35 * vai(t, cu - 0.6, cu), "#FFE9B0", 5, 3, (-1.2, 1.2), (0.0, 1.5), 1.2, 4.4)


@cena
def e14(s):
    t = s.t; va = s.f("todos", "vai"); s.trav(((0.85, -2.55, 1.95), (0.30, 0.6, 2.28), 47), ((0.70, -2.35, 1.95), (0.30, 0.6, 2.36), 48)); p = A(0.66, -0.12, 1.86 + 0.02 * math.sin(3 * t)); f = 0.16 * math.sin(11 * t); T = {0: braco_t(1, p + A(0.10, 0.12, -0.12), 0.05, 0.40), 7: [(-0.42, 1.30, 1.95), (-0.95, 0.60, 1.70), (-0.35, -0.10, 2.05), (0.42 + f, -0.28, 2.22 + 0.04 * math.sin(22 * t))]}; s.obj("pao_ot", lambda B: Y.pao(B), p + A(0, 0, 0.10), giro(-8, 70, 0), 0.46)

    def paninho(B):
        B.poe(E.bola((0, 0, 0), (0.30, 0.14, 0.24), 12, 18), "#FF9FC4", 0.03); [B.poe(E.bola((0.24 * math.cos(a), -0.02, 0.20 * math.sin(a)), (0.14, 0.11, 0.13), 10, 12), "#FFC4DC", 0.03) for a in np.linspace(0, 6.28, 7)[:6]]
    s.obj("pano", paninho, (0.46 + f, -0.30, 2.18), giro(0, 0, 20 * math.sin(11 * t)), 0.44); s.otavio(gira=4, e=ke(t, (0, ("carinho", dict(yaw=12, pitch=-10, gx=0.4, gy=-0.4))), (va, ("carinho", dict(yaw=0, pitch=0, sy_e=0.6, sy_d=0.6)), 0.25)), tent=T); s.faiscas(p + A(0, -0.1, 0.12), 0.35, 8, None, "#FFF0B0", 0.12, 3, 60, 0.2, 0.8)


@cena
def e15(s):
    t = s.t; mi = s.f("dezoito", "mil"); u = vai(t, 0, s.d); s.cam(A(2.6, -3.0, 1.3) * (1 - u) + A(-2.9, -3.6, 2.35) * u, A(4.9, -1.9, 1.5) * (1 - u) + A(4.9, -1.35, 2.35) * u, 50 + 10 * u); a = s.ele((2.35, -2.05, 0.02), 72, ("pasmo", dict(pitch=16, abre=0.05)), "solto", "solto", chao=0.02); cartela(s, a); s.letreiro("dezoito", t - mi, 0.40, 0.17, 1.05, -3)


# ---------------------------------------------------------------- esse é meu
@cena
def e16(s):
    t = s.t; es, e2_ = s.f("esse"), s.f("esse", "esse", 1)
    if t < e2_ - 0.10:                                           # ele vai pegar o chapéu; o tentáculo puxa a cúpula antes
        s.trav(((-3.75, -2.95, 1.62), (-3.62, 0.1, 1.42), 54), ((-3.70, -2.75, 1.62), (-3.58, 0.1, 1.42), 54)); q = vai(t, es - 0.05, es + 0.42); c = A(-3.55, 0.15, 1.04); p = c + A(2.0, 0.25, 0.30) * q; cupula(s, p); a = s.ele((-4.42, -0.12, 0.02), 88, ke(t, (0, ("alegre", dict(pitch=8, yaw=-16))), (es - 0.05, ("susto", dict(yaw=-16)), 0.12)), "solto", kb(t, (0, "solto"), (0.12, "estica", 0.25), (es + 0.35, "guarda", 0.2)), chao=0.02); cartela(s, a); u = vai(t, es - 0.42, es - 0.05)
        if u > 0:                                                # laço do tentáculo na base da cúpula
            b = p + A(1.6 * (1 - u), 0.5 * (1 - u), 0.0); L = [b + A(2.6, 1.0, 0.7), b + A(1.35, 0.55, 0.42)] + em_volta(b + A(0, 0, 0.16), 0.40, 40, 40 - 300 * u, 7, 0.08); s.obj("tent_f", lambda B: Y.tentaculo(B, L, (0.20, 0.15, 0.10, 0.045), 0, 76), (0, 0, 0), k=1.0)
        return
    v = t - e2_ + 0.10; s.cam(A(0.55, -3.15, 1.92) + A(0, 0.35, 0.02) * vai(v, 0, 2.0), (0.05, 0.9, 1.90), 55); p = cupula(s, (0.05, 0.02, 1.13)); s.otavio(o=A(0, 1.62, 2.50), e=ke(v, (0, ("firme", dict(sa_e=-4, sa_d=-4))), (0.45, ("triste", dict(agua=0.55)), 0.35)), tent=abraca(s, p, t, vai(v, 0, 0.3)))


@cena
def e17(s):
    t = s.t; me, vo, fa = s.f("espera", "me"), s.f("espera", "volto"), s.f("faz50"); u = vai(t, 0, s.d); s.cam(A(-0.55, -2.80, 1.95) * (1 - u) + A(-0.40, -1.95, 2.05) * u, A(0.03, 0.9, 2.08) * (1 - u) + A(0.03, 0.9, 2.34) * u, 56 - 7 * u); k = 1 - 0.24 * vai(t, 0.2, fa); s.kw["forca"] = (k, k * 0.97, min(1.0, k * 1.08)); p = cupula(s, (0.05, 0.02, 1.13), 0.45, (1.05 * k, 1.03 * k, k)); s.otavio(o=A(0, 1.62, 2.50), e=ke(t, (0, ("triste", dict(gy=-0.5, agua=0.5))), (me - 0.1, ("carinho", dict(gy=0.35, agua=0.6)), 0.4), (vo + 0.3, ("triste", dict(gy=0.0, agua=0.8)), 0.4), (fa - 0.1, ("triste", dict(gy=-0.45, agua=1.0)), 0.4)), tent=abraca(s, p, t, 1), luz=(k, 0.97 * k, 1.03 * k))


@cena
def e18(s):
    t = s.t; k = K(t, (0, 0.74), (s.d, 0.55)); s.trav(((-0.9, -4.45, 1.70), (0.15, 0.6, 1.92), 60), ((-0.9, -4.95, 1.85), (0.15, 0.6, 1.90), 62)); s.kw["forca"] = (k, k * 0.96, min(1, k * 1.12)); lz = (0.45 + 0.55 * k, 0.45 + 0.53 * k, 0.55 + 0.5 * k); p = cupula(s, (0.05, 0.02, 1.13), 0.5, (1.0, 0.98, 0.95)); s.otavio(o=A(0, 1.60, 2.36), e=("arrasado", dict(agua=0.6, gy=-0.5)), tent=abraca(s, p, t, 1), luz=lz); s.brilho((0, 0.3, 3.2), 5.0, "#FFD48A", 0.20); a = s.ele((-1.30, -2.05, 0.02), 146, ("triste", dict(agua=0.3, yaw=-10)), "solto", "coracao", chao=0.02, luz=lz); cartela(s, a)


# ================================================================ capítulo 6: o trato
@cena
def f1(s):
    t = s.t; do, la, ni = s.f("levar", "donos"), s.f("levar", "la"), s.f("nunca")
    if t < ni - 0.15:
        contra(s, 0.12 * t / max(1, ni)); a = s.ele(A(*CLI) + A(0, 0, 0.07 * abs(math.sin(9 * t)) * (t > la)), 152, ke(t, (0, ("pensa", dict())), (0.35, ("alegre", dict(pitch=4)), 0.12), (la, ("feliz", dict(pitch=14)), 0.2)), kb(t, (0, "queixo"), (0.35, "apontacima", 0.15), (do, "aberto", 0.25), (la, "solto", 0.25)), kb(t, (0, "solto"), (do, "aberto", 0.25), (la - 0.1, "cima", 0.2)), chao=0.02); cartela(s, a)
        if 0.35 < t < 1.5:
            s.placa("exclama", (0.44, -2.15, 1.36), 0.13 * mola((t - 0.35) / 0.18, 0.3), 0.34 * mola((t - 0.35) / 0.18, 0.3))
        return
    v = t - ni + 0.15; s.trav(((-0.45, -3.0, 1.95), (0.05, 0.8, 2.30), 50), ((-0.25, -2.45, 1.98), (0.05, 0.8, 2.38), 46)) if False else s.cam(A(-0.45, -3.0, 1.95) + A(0.2, 0.55, 0.03) * vai(v, 0, 2.2), (0.05, 0.8, 2.34), 50); s.otavio(e=ke(v, (0, ("triste", dict(agua=0.3, pitch=-6))), (0.25, ("pasmo", dict(olho=1.25)), 0.15), (1.5, ("carinho", dict(agua=0.8, pitch=2)), 0.35)), tent=s.balcao(e_=[(-0.42, 1.30, 1.95), (-1.0, 0.6, 1.7), (-0.75, 0.0, 1.85), (-0.35, 0.15, 2.0)] if v > 0.4 else None))


@cena
def f2(s):
    t = s.t; so, fo = s.f("tres", "sol"), s.f("tres", "folego"); s.trav(((-1.45, -4.70, 1.95), (0.22, 0.4, 2.02), 56), ((-1.30, -4.35, 1.95), (0.22, 0.4, 2.02), 56)); T = {}; tr = [s.f("tres", "tres") + 0.12 * i for i in range(3)]
    for j, (i, sg) in enumerate(((1, 1), (6, -1), (2, 1))):      # três tentáculos para cima, como três dedos
        q = mola((t - tr[j]) / 0.2, 0.2) * (t > tr[j]) * (1 - vai(t, so + 0.3, so + 0.7)); x = (1.62, -1.45, 1.12)[j]; T[i] = [(sg * 0.42, 1.45, 1.95), (sg * 1.20, 1.0, 1.75), (x + sg * 0.25, 0.75, 1.80 + 0.45 * q), (x, 0.60, 1.75 + 1.25 * q + 0.04 * math.sin(3 * t + j))]
    ap = vai(t, fo - 0.35, fo); T[0] = [(0.42, 1.30, 1.95), (1.20, 0.55, 1.65), (1.28, 0.02, 1.40), (1.02 - 0.05 * ap, -0.12, 1.30 + 0.12 * ap)]; me = vai(t, s.d - 1.2, s.d - 0.8); T[7] = [(-0.42, 1.30, 1.95), (-1.05, 0.55, 1.65), (-0.80, -0.20, 1.45), (-0.42 - 0.10 * (1 - me), -0.86 + 0.6 * (1 - me), 1.10 + 0.03 * math.sin(16 * t) * me)]; pote(s, (0.72, -0.18, 1.115), 0.55); s.brilho((0.72, -0.2, 1.4), 2.2, "#FFC83A", 0.35 * ap)
    s.otavio(e=ke(t, (0, ("firme", dict(sy_d=0.3))), (so - 0.3, ("firme", dict(pitch=10, gy=0.6)), 0.25), (fo - 0.2, ("sorri", dict(yaw=16, pitch=-12, gx=0.5)), 0.25), (s.d - 0.9, ("feliz", dict(pitch=-8, yaw=-6)), 0.2)), tent=T); a = s.ele((-0.55, -1.42, 0.02), 176, "firme", "solto", kb(t, (0, "solto"), (s.d - 1.15, mv("estica", (0, 0, 0.05 * math.sin(16 * t))), 0.25)), chao=0.02); s.hora(1, t - so) if t > so else None


@cena
def f3(s):
    t = s.t; W = [s.f("lista", w) for w in ("chinelo", "dentadura", "garrafa")]; ca = s.f("lista", "carta"); s.trav(((0.0, -3.35, 1.90), (0.0, 0.3, 1.98), 54), ((0.0, -3.05, 1.90), (0.0, 0.3, 1.98), 54)); T = {}
    for i, (w, x, sg, ix, f, k, M) in enumerate(zip(W, (-0.95, 0.0, 0.95), (-1, 1, 1), (7, 1, 0), (COISAS[0], lambda B: Y.dentadura(B, lambda q: np.asarray(q, float), 10 + 9 * math.sin(16 * t) * (t > W[1])), lambda B: Y.garrafa(B, lambda q: np.asarray(q, float) - A(0, 0, 0.45))), (0.38, 0.38, 0.56), (giro(18 * math.sin(2 * t)), giro(12 * math.sin(2.3 * t)), giro(10 * math.sin(2 * t), 0, 8)))):
        q = mola((t - w + 0.10) / 0.22, 0.2) if t > w - 0.10 else 0.0; p = A(x, -0.62, 0.62 + 0.86 * q - 0.10 * (i == 1) * q + 0.03 * math.sin(2.5 * t + i)); s.obj(f"tr{i}", f, p + A(0, 0, 0.14), M, k)
        T[ix] = [A(sg * 0.42, 1.30, 1.95), A(x * 1.25, 0.60, 1.75), p + A(0.10 * sg, 0.55, -0.15), p + A(0, 0.16, -0.06)] if i != 1 else [A(0.40, 1.35, 1.55), A(0.62, 0.70, 1.32), p + A(0.34, 0.40, -0.02), p + A(0.02, 0.14, 0.02)]
        if t > w - 0.1:
            s.brilho(p + A(0, 0.3, 0.15), 1.3, "#FFF0B8", 0.45); s.faiscas(p + A(0, 0, 0.15), 0.42, 9, t - w + 0.1, "#FFF3C0", 0.14, i, 0.8)
    s.otavio(e=ke(t, (0, ("sorri", dict(pitch=-10, yaw=-18, gx=-0.6))), (W[1] - 0.1, ("sorri", dict(pitch=-14, yaw=0)), 0.2), (W[2] - 0.1, ("duvida", dict(pitch=-10, yaw=18, gx=0.6)), 0.2), (ca, ("carinho", dict(pitch=-10, yaw=18, gx=0.6)), 0.25)), tent=T)


@cena
def f4(s):
    t = s.t; se, ag = s.f("astronauta"), s.f("astronauta", "agua"); ve = s.f("astronauta", "voce")
    if t < se + 0.05:
        contra(s, 0.3 + 0.4 * t / se); a = s.ele(CLI, 152, ke(t, (0, ("susto", dict())), (0.5, ("medo", dict(yaw=10)), 0.2)), kb(t, (0, "bochecha"), (0.6, "ombros", 0.2)), kb(t, (0, "bochecha"), (0.6, "ombros", 0.2)), chao=0.02); cartela(s, a); return
    v = t - se; q = vai(v, 0.15, 0.95); s.cam(K(t, (se, (-1.15, -4.02, 1.40)), (ve, (-1.00, -3.72, 1.16)), (s.d, (-0.88, -3.66, 0.94))), K(t, (se, (0.0, -1.3, 1.64)), (ve, (0, -1.35, 1.60)), (s.d, (0, -1.4, 1.58))), 58); n = 12 * vai(v, 0.9, 1.9); e = ke(t, (se, ("susto", dict(gy=0.8, pitch=10))), (se + 0.9, dict(P9.PRENDE[1]), 0.15), (se + 2.0, ("alegre", dict()), 0.2), (ve, ("firme", dict(pitch=4)), 0.25), (ag, ("feliz", dict(pitch=6)), 0.2)); gi = 8 * math.sin(1.2 * t)
    be = kb(t, (se, "ombros"), (se + 1.0, "guarda", 0.2), (ve - 0.1, "cintura", 0.25)); bd = kb(t, (se, "ombros"), (se + 1.0, "guarda", 0.2), (ve - 0.1, "cintura", 0.25), (ag + 0.2, "vitoria", 0.25))
    if q < 1:                                                    # o aquário desce na cabeça dele
        a = s.ele((0, -1.45, 0.02), gi, e, be, bd, chao=0.02); c = A(0, -1.45, 0.02 + 5.0 * KV * 0.955 + 1.05 * (1 - q)); w = 2 * 1.42 * KV * 1.02; s.placa("aquario00", c - s.dir * 0.36, w); T = {i: [(sg * 0.42, 1.30, 1.95), (sg * 1.1, 0.3, 2.3), c + A(sg * 0.75, 0.40, 0.25), c + A(sg * 0.38, 0.0, 0.12)] for i, sg in ((0, 1), (7, -1))}
    else:
        a = s.aquario((0, -1.45, 0.02), gi, e, be, bd, n, chao=0.02); T = s.balcao(); s.jato(lambda b: s.aq + A(0.18 * math.sin(20 * b), -0.05, -0.25), v - 0.9, 26, 1.2, 4, (0.012, 0.03), (0, 0, 0.35), 0.1, 0.5, 0.7) if n > 1 else None
    s.otavio(e=ke(t, (se, ("alegre", dict(pitch=-12))), (se + 2.0, "feliz", 0.2)), tent=T); s.raios(0.55 * vai(t, ve, ve + 0.5), "#FFE9B0", 7, 5, (-1.8, 1.8), (-0.6, 0.4), 0.0, 4.6)


@cena
def f5(s):
    t = s.t; fi, ju = s.f("fiscal", "fiscalizacao"), s.f("fiscal", "junto"); s.trav(((-1.00, -4.40, 1.22), (-0.10, -1.4, 1.57), 54), ((-0.90, -4.12, 1.16), (-0.08, -1.4, 1.57), 54)); pl = min(ju + 0.05, s.d - 0.9); d = vai(t, pl - 0.42, pl); den = t > pl; ti = math.sin(30 * (t - pl)) * math.exp(-5 * (t - pl)) if den else 0
    a = s.aquario((0, -1.45, 0.02), 4 + 6 * ti, ke(t, (0, ("alegre", dict(yaw=-14))), (fi, ("susto", dict(yaw=-28, gx=-0.7)), 0.12), (pl, dict(P9.PRENDE[1]), 0.08), (pl + 0.35, ("feliz", dict(yaw=10, gx=0.7)), 0.2)), kb(t, (0, "cintura"), (pl, "guarda", 0.1), (pl + 0.4, "solto", 0.25)), kb(t, (0, "cintura"), (pl, "guarda", 0.1), (pl + 0.4, "vitoria", 0.25)), 12, beto=dict(em=(0.60, -0.80, 0.36), gira=-6, e=ke(t, (0, "firme"), (pl + 0.3, ("firme", dict(boca_c=0.6)), 0.2)), k=0.088) if den else None, chao=0.02)
    if not den:
        p0, p1 = A(-1.55 + 0.72 * vai(t, 0, fi), -1.75, 1.52), s.aq + A(0.05, -0.1, 0.35); p = p0 * (1 - d) + p1 * d + A(0, 0, 0.75 * math.sin(math.pi * d)); s.beto(p, 20 - 30 * d, ke(t, (0, ("firme", dict())), (fi, ("bravo", dict(abre=0.05)), 0.1)), 0.24 * (1 - 0.62 * d), bate=1.5, rol=-360 * d)
    s.jato(lambda b: s.aq + A(0.1, -0.1, -0.1), t - pl, 34, 0.25, 9, (0.012, 0.035), (0, 0, 0.5), 0.35, 0.4, 0.8) if den else None; s.grito("plop", s.aq + A(0.1, 0, 0.42), t - pl, 0.62, -6, 0.6, 0.12, -0.06); T = s.balcao(); s.otavio(e=ke(t, (0, "sorri"), (pl, "rimuito", 0.12)), tent=T)
    if den:
        gotas(s, s.aq + A(0, 0, 0.38), t - pl)
