"""EP09: a estante (e11b), o epílogo no píer, o recado e a cena extra do copo d'água."""
from base9 import *
from cenas9_1 import sol_poente, pao_mao
from cenas9_4 import braco_t, cartela
from cenas9_5 import na_mao
from cenas9_6 import ABERTA, BALDE, KG, OT14, borda, gigante, quepe_grande
E.FICHAS["tonico3"] = dict(Y.PESCA["tonico"], pes=(Y.pe_chinelo(), Y.pe_descalco))          # agora é o outro pé que ficou sem chinelo
VAGA = (3.95, 1.45, 1.92)                                        # a vaga dele na estante SEM DONO
OF, KF = A(6.35, -2.45, 2.0), 1.5                                # o Otávio atendendo do lado da plataforma
onda = lambda s, x, y: mar9.alto("mar_pier", x, y, s.T + T0)


@cena
def e11b(s):
    t = s.t; vo, pe, pu = s.f("estante", "voce"), s.f("estante", "pescar"), s.f("estante", "puxei"); s.trav(((0.95, -4.35, 2.05), (1.38, 0.9, 2.28), 62), ((1.05, -4.05, 2.05), (1.40, 0.9, 2.30), 62)); q = vai(t, 0.0, 0.40); tr = pulso(t, pu, 0.42) + 0.6 * pulso(t, pu + 0.50, 0.40)
    m = A(-0.62, -0.42, 1.62 + 0.22 * q) + A(-0.16, 0.05, 0.12) * tr; p = m + A(0.92, -0.12, 1.02 - 0.10 * tr); w = 0.14 * math.sin(3.1 * t); b = p + A(0.10 + w, -0.04, -0.62 + 0.20 * tr); s.mundo("vara", lambda B: X.vara(B, m, p, b, 0.05 + 0.10 * tr), 4.0)
    ap = vai(t, vo - 0.15, vo + 0.15); d_ = A(2.55, 0.35, 2.52 + 0.03 * math.sin(16 * t) * (t < pe)); T = {7: braco_t(-1, m + A(-0.05, 0.06, -0.10), 0.05, 0.30), 0: [(0.42, 1.30, 1.95), (1.10, 0.68, 1.85), A(1.45, 0.20, 1.60) * (1 - ap) + A(1.80, 0.42, 2.42) * ap, A(1.05, -0.05, 1.25) * (1 - ap) + d_ * ap]}
    s.otavio(gira=14, e=ke(t, (0, ("bravo", dict(yaw=14, pitch=2))), (pe + 0.3, ("bravo", dict(yaw=-6, gx=-0.4)), 0.2), (pu - 0.1, ("firme", dict(yaw=10, sorri=0.4)), 0.15)), tent=T, luz=(1.04, 0.98, 0.98))
    a = s.ele(VAGA, -38, ke(t, (0, ("duvida", dict(yaw=-14))), (vo + 0.15, ("pasmo", dict(yaw=-16)), 0.15), (pe + 0.35, ("sem_graca", dict(yaw=-18, gx=-0.4)), 0.2), (pu + 0.4, ("vergonha", dict(yaw=-10)), 0.25)), kb(t, (0, "solto"), (vo + 0.1, "mostra", 0.2), (pe + 0.5, "solto", 0.25)), kb(t, (0, "solto"), (pu + 0.3, "costas", 0.3)), chao=1.91, som=0.6); cartela(s, a)


# ---------------------------------------------------------------- epílogo: a festa no píer
def gente_fila(f, tp):
    """gente esperando a vez: 12 fases de um balanço"""
    w = math.sin(f / 12 * 6.2832); v = math.cos(f / 12 * 6.2832)
    return [dict(e="sorri", be="solto", bd="solto", bal=0.5 * w), dict(e="alegre", be="solto", bd=mv("cima", (0.16 * w, 0, 0.05 * v)), sobe=0.22 * abs(w)), dict(e=("duvida", dict(yaw=12 * w)), be="cintura", bd="solto"), dict(e="feliz", be=mv("cima", (0.10 * w, 0, 0)), bd=mv("cima", (-0.10 * w, 0, 0)), sobe=0.18 * abs(v)), dict(e=("sorri", dict(pitch=-8, gy=-0.4)), be="mostra", bd="solto")][tp]


FILA = (("prof", 1.62, -2.35, 118, 2), ("c5", 0.78, -2.15, 78, 1), ("sorveteiro", 0.42, -1.15, 14, 0), ("menina", 0.60, -0.15, -8, 1), ("zeca", 0.32, 0.85, 8, 2), ("vizinha", 0.62, 1.85, -6, 0), ("c1", 0.36, 2.75, 10, 3), ("cantina", 0.58, 3.70, -8, 4), ("colega", 0.34, 4.60, 6, 1), ("vizinho", 0.60, 5.55, -5, 0), ("c3", 0.38, 6.45, 4, 3), ("avo", 0.58, 7.40, 6, 0), ("c4", 0.36, 8.30, -6, 1), ("amigo", 0.58, 9.20, 4, 3), ("c6", 0.36, 10.10, -4, 1))


def fila(s, ate=99, sem=()):
    for i, (n, x, y, g, tp) in enumerate(FILA[:ate]):
        if n not in sem:
            s.figurante("fila_" + n, n, (x, y, PIER_Z), g, int(s.T * (13 if tp in (1, 3) else 7) + i * 5) % 12, lambda f, tp=tp: gente_fila(f, tp))


def atende(s, e, t, mais={}, o=OF, k=KF, gira=-34, quepe=True):
    """o Otávio dentro d'água, do lado da plataforma, com os tentáculos trabalhando no balcão"""
    o = A(*o) + A(0, 0, 0.05 * math.sin(1.3 * t)); T = {}
    for i in range(8):
        a = math.radians(-67.5 + 45 * i); d = A(math.cos(a), math.sin(a), 0); w = 0.08 * math.sin(1.4 * t + i); T[i] = [o + (d * 0.45 + A(0, 0, -0.62)) * k, o + (d * 0.95 + A(0, 0, -0.92)) * k, o + (d * 1.35 + A(0, 0, -1.12 + w)) * k, o + (d * 1.70 + A(0, 0, -1.30)) * k]
    T[6] = [o + A(-0.45, -0.05, -0.62) * k, o + A(-0.92, -0.10, -0.72) * k, A(4.92, -2.75, PIER_Z + 0.32), A(4.50, -2.92, PIER_Z + 0.12), A(4.08, -3.05 + 0.04 * math.sin(2 * t), PIER_Z + 0.07)]; T[5] = [o + A(-0.45, 0.25, -0.60) * k, o + A(-0.95, 0.55, -0.35) * k, A(4.85, -1.05, 2.62), A(4.52, -0.80, 2.28), A(4.22, -0.66 + 0.05 * math.sin(3 * t), 2.09)]
    T.update(mais); a = s.otavio(o=o, gira=gira, e=e, k=k, tent=T, viseira=False); quepe_grande(s, a, 0.229 * k) if quepe else None
    for i in range(3):
        u = (s.T * 0.5 + i / 3) % 1.0; s.anel((o[0], o[1], 0.03), 1.30 + 0.8 * u, 0.06, 0.8 * (1 - u), "#FFFFFF", 34)
    return a


@cena
def j1(s):
    t = s.t; ef, fi, vo = s.f("agora", "pier") + 0.25, s.f("agora", "fila"), s.f("agora", "volta"); s.cam(K(t, (0, (4.05, -12.6, 2.75)), (ef, (3.95, -12.0, 2.75)), (s.d - 0.15, (-3.1, -9.9, 4.55))), K(t, (0, (4.05, -1.2, 2.28)), (ef, (4.00, -1.2, 2.28)), (s.d - 0.15, (0.75, 2.0, 1.05))), K(t, (0, 53), (ef, 53), (s.d - 0.15, 50)))
    c = 0.5 + 0.5 * math.sin(4.2 * t); m = A(2.55, -0.95, 2.30 + 0.22 * c); atende(s, ke(t, (0, ("alegre", dict(yaw=-8))), (1.6, ("sorri", dict(yaw=-16, pitch=-4)), 0.3), (fi, ("feliz", dict(yaw=-10)), 0.3)), t, {5: [OF + A(-0.45, 0.25, -0.60) * KF, OF + A(-0.95, 0.35, -0.20) * KF, A(4.55, -0.95, 3.05), A(3.45, -0.95, 3.02), m + A(0.12, 0, 0.22)]}); s.obj("chin_f", lambda B: Y.chinelo(B, solto=True), m, giro(20 + 30 * math.sin(2 * t), 60, 10), 0.30)
    s.ele((3.72, -0.10, PIER_Z), -10, ke(t, (0, "alegre"), (2.0, "feliz", 0.3)), "solto", mv("acena", (0.14 * math.sin(9 * t), 0, 0)), chao=PIER_Z, som=0); s.pessoa("flora", (2.40, -1.72, PIER_Z), 160, ("feliz", dict(yaw=20)), kb(t, (0, "guarda"), (0.8, "cima", 0.3)), "guarda", chao=PIER_Z); s.pessoa("c2", (3.25, -1.75, PIER_Z), 186, "alegre", mv("cima", (0.1 * math.sin(10 * t), 0, 0)), "solto", sobe=0.20 * abs(math.sin(7 * t)), chao=PIER_Z); fila(s)
    for i in range(7):                                           # e a fila continua pela areia
        n = ("c2", "c5", "menina", "c1", "colega", "c4", "amigo")[i]; x, y = 0.30 - 1.05 * i, 12.2 + 0.42 * i + 0.3 * math.sin(2 * i); s.figurante("areia%d" % i, n, (x, y, max(0.0, praia_z(x, y))), 80 - 12 * i, int(s.T * 12 + i * 4) % 12, lambda f, i=i: gente_fila(f, (1, 0, 3, 2)[i % 4]))
    gaivotas(s, [((-5.0, 16.0, 7.4), (1.2, 0.1), 0.55), ((-6.6, 17.0, 8.0), (1.2, 0.1), 0.5)]); s.letreiro("agora_", t - 0.10, 0.5, 0.86, 0.62, -2, 1.55)


def pula_outro(t, v=2.5, h=0.30):
    """o mesmo pulo, agora no pé esquerdo"""
    (a, b), z = pula_num_pe(t, v, h); v_ = A(-1, 1, 1); return (b, dict(a, j=tuple(A(*a["j"]) * v_), p=tuple(A(*a["p"]) * v_))), z


@cena
def j2(s):
    t = s.t; pe, ou = s.f("outro", "perdi"), s.f("outro", "outro"); s.trav(((2.95, -7.35, 1.98), (2.98, -1.6, 1.90), 49), ((2.97, -7.00, 1.98), (2.98, -1.6, 1.90), 49)); pn, z = pula_outro(t); f = 1 - vai(t, s.d - 0.35, s.d - 0.05)
    s.pessoa("tonico_b", (2.35, -2.05, PIER_Z), 22, ke(t, (0, ("sem_graca", dict(yaw=8))), (pe, ("vergonha", dict(yaw=4)), 0.2), (ou + 0.3, ("rimuito", dict()), 0.2)), kb(t, (0, mv("mostra", (0, 0, 0.1 * math.sin(16 * t))))), mv("ombros", (0, 0, 0.08 * math.sin(16 * t))), pernas=pn, sobe=z, ficha="tonico3", quem="tonico", chao=PIER_Z); s.ele((3.72, -2.00, PIER_Z), -46, ke(t, (0, ("duvida", dict(pitch=-14, gy=-0.8))), (pe + 0.1, ("pasmo", dict(pitch=-10, gy=-0.7)), 0.15), (ou + 0.35, ("rimuito", dict(pitch=4)), 0.15)), kb(t, (0, "queixo"), (ou + 0.3, "barriga", 0.25)), "cintura", chao=PIER_Z)
    atende(s, "duvida", t, o=A(7.9, -1.0, 2.0)); s.pessoa("prof", (1.55, -2.55, PIER_Z), 60, ("pasmo", dict(pitch=-8, gy=-0.5)), "bochecha", "solto", chao=PIER_Z)


def salto(s, i, n, a, b, t0, d=0.72, alto=1.05, t=0.0, pose="cima"):
    """criança correndo e pulando do píer: a = de onde pula, b = (x, y) onde cai, t0 = hora do pulo"""
    u = t - t0
    if u < 0:
        z = 0.16 * abs(math.sin(9 * t + i)); s.pessoa(n, (a[0], a[1] + min(1.2, -u) * 0.9, a[2]), 0, "alegre", mv("guarda", (0, 0, 0.1 * math.sin(12 * t))), mv("guarda", (0, 0, -0.1 * math.sin(12 * t))), sobe=z / KC, chao=PIER_Z)
    elif u < d:
        p = lanca(u, a, (b[0], b[1], -0.35), d, alto); s.pessoa(n, p, 10 * math.sin(6 * u + i), "rimuito", pose, pose, pernas=PENDURADO(1.75, 9 * u), som=0)
    else:
        w = u - d; k = 1.0; s.obj("coroa%d" % i, lambda B: X.coroa(B, w), (*b, 0.0), k=0.62) if w < 0.8 else None; g = np.random.default_rng(5 + i)
        for _ in range(26):
            v = A(g.normal(0, 1.1), g.normal(0, 1.1), 2.6 + 2.6 * g.random()); q = A(*b, 0.02) + v * w - A(0, 0, 4.9 * w * w)
            if q[2] > 0:
                s.placa("bola", q, 0.075 * g.uniform(0.5, 1), cor="#E9FBFF")
        if w > 0.35:
            sb = vai(w, 0.35, 0.65); s.pessoa(n, (b[0], b[1], onda(s, *b) - 0.66 - 0.7 * (1 - sb)), 0, "feliz", mv("cima", (0.12 * math.sin(9 * t), 0, 0)), "cima", som=0); agua_de_pe(s, b, 0.9 * sb, 0.28)
        s.mar(pulo=(*b, w, 0.9)) if w < 1.2 else None


@cena
def j3(s):
    t = s.t; pl = s.f("placa2", "placa"); s.trav(((-0.15, -12.2, 2.15), (-0.62, -4.6, 1.20), 51), ((0.05, -11.5, 2.12), (-0.55, -4.6, 1.22), 51)); s.pessoa("nilo", (0.22, -3.60, PIER_Z), 4, ke(t, (0, ("feliz", dict(yaw=12))), (pl + 0.5, "rimuito", 0.2)), "cintura", mv("cima", (0.10 * math.sin(9 * t), 0, 0)), extra=SEDE, chao=PIER_Z)
    salto(s, 0, "c2", (-0.85, -4.75, PIER_Z), (-2.30, -5.55), 0.05, t=t); salto(s, 1, "c5", (-0.30, -4.80, PIER_Z), (-0.75, -5.85), 0.60, t=t); salto(s, 2, "menina", (-0.85, -4.70, PIER_Z), (-2.95, -4.45), 1.20, t=t); s.pessoa("c1", (-0.72, -3.05, PIER_Z), 8, "rimuito", mv("cima", (0.1 * math.sin(11 * t), 0, 0)), mv("cima", (-0.1 * math.sin(11 * t), 0, 0)), sobe=0.35 * abs(math.sin(7 * t)), chao=PIER_Z)
    b = 0.35 * pulso(t, pl + 0.05, 0.5); s.brilho((1.12, -4.52, 2.27), 2.0, "#FFF2B0", b, img="raios", rot=30 * t) if b > 0.01 else None


def crawl(t, lado, v=5.4):
    """um braço girando para nadar de verdade (0 = esticado na frente, 90 = embaixo d'água)"""
    q = v * t + (math.pi if lado > 0 else 0.0); return ((0.42, -0.72 * math.sin(q), 0.72 * math.cos(q)), (0.36, -1.40 * math.sin(q - 0.30), 1.40 * math.cos(q - 0.30)), "aberta", None, None)


@cena
def j4(s):
    t = s.t; ap, sb = s.f("nadar", "aprendeu"), s.f("nadar", "sem"); w = vai(t, sb - 0.18, sb + 0.30); x = 1.75 - 0.95 * min(t, sb) - 0.10 * max(0, t - sb); y = -8.0; z = onda(s, x, y); s.trav(((0.60, -14.2, 1.62), (0.35, -7.7, 1.02), 45), ((-0.55, -13.4, 1.50), (-0.52, -7.7, 1.02), 44))
    ang = 19 + 69 * w; gi = -80 * (1 - w) + 6 * w; e = ex(ke(t, (0, ("alegre", dict(abre=0.05))), (ap, "feliz", 0.2), (sb, ("rimuito", dict()), 0.15))); inc = (-(90 - ang), 0); e = dict(e, **olha(gi, inc, -10 * (1 - w), 4)) if w < 0.6 else e; al = mv("vitoria", (0, 0, 0.10 * math.sin(10 * t))); be, bd = mistura_b(crawl(t, -1), al, w), mistura_b(crawl(t, 1), al, w); pe = batendo(t, 15.0, 0.42) if w < 0.5 else boiando(t, 3.4, 0.30)
    s.ele((x, y, z + 0.13 + 0.02 * w - MEIO + 0.06 * abs(math.sin(5 * t)) * w), gi, e, be, bd, pernas=pe, incl=inc, piv=(0, 0, 2.6), som=0); agua_de_pe(s, (x - 0.1 * (1 - w), y), 0.95, 0.34); g = np.random.default_rng(3)
    for i in range(34):                                          # espuma das pernas e dos braços
        q = (t * 2.2 + i / 34) % 1.0; o = A(x + 0.95, y, 0.02) if i % 3 else A(x - 0.75, y - 0.1, 0.02); v = A(g.normal(0.35, 0.5), g.normal(0, 0.5), 1.2 + 1.5 * g.random()); p = o + v * q * 0.55 - A(0, 0, 4.9 * (0.55 * q) ** 2)
        if p[2] > 0 and w < 0.9:
            s.placa("bola", p, 0.075 * g.uniform(0.4, 1) * (1 - 0.5 * q), cor="#F4FEFF", a=0.95 * (1 - w))
    bx, by = x + 1.85 + 0.25 * w, y + 0.75; bz = onda(s, bx, by) + 0.05; s.obj("boia_b", lambda B: Y.boia_pato(B, lambda q_: np.asarray(q_, float), 0.74, 0.25, t=s.T), (bx, by, bz), giro(-70 + 10 * math.sin(2 * t), 4 * math.sin(2.3 * t), 4 * math.sin(1.9 * t)), 0.42); agua_de_pe(s, (bx, by), 0.7, 0.40); s.beto((bx, by, bz + 0.30), -36, ke(t, (0, "alegre"), (sb, "feliz", 0.15)), 0.21, nada=0.02)
    s.pessoa("flora", (0.62, -4.35, PIER_Z), 2, "feliz", mv("cima", (0.1 * math.sin(9 * t), 0, 0)), "solto", chao=PIER_Z); s.pessoa("nilo", (-0.55, -4.30, PIER_Z), -4, "rimuito", "vitoria", mv("vitoria", (0, 0, 0.1 * math.sin(9 * t))), extra=SEDE, chao=PIER_Z); fila(s, 7, ("prof", "c5"))
    if w > 0:
        s.faiscas((x, y, 1.1), 1.0, 18, t - sb, "#FFF0A0", 0.14, 4, 1.4)


BOCA_OT = lambda a, y=-1.12, z=-0.42, x=0.0: a.o_ + a.k_ * (a.M @ (a.K.M @ A(x, y, z) + a.K.c))


@cena
def j5(s):
    t = s.t; es, vl, ne, le, qu = s.f("saudade", "nao"), s.f("saudade", "vai"), s.f("pao"), s.f("pao", "levar"), s.f("pao", "queijo"); nh = qu + 0.62; o = A(*OT14) + A(0, 0, 0.05 * math.sin(1.3 * t)); k = KG
    if t < ne - 0.22:
        u = t / (ne - 0.22); v = u * u * (3 - 2 * u); s.cam(A(*ABERTA[0]) * (1 - v) + A(2.55, -11.0, 2.33) * v, A(*ABERTA[1]) + A(0.04 * v, 0, 0), ABERTA[2] + 1)
    else:
        v = vai(t, ne - 0.22, s.d); s.cam(A(1.55, -10.9, 2.28) * (1 - v) + A(1.47, -10.75, 2.28) * v, (-2.98, -4.31, 2.10), 50)
    sol_poente(s, 1.06); s.placa("placa_pode", (1.12, -4.535, 2.27), 1.30, 0.65, rot=-4, M=np.eye(3), cor=(1.07, 0.93, 0.86)); pg = vai(t, le, le + 0.50); come = vai(t, nh - 0.38, nh - 0.02); solta = vai(t, nh + 0.15, nh + 0.65)
    e = ke(t, (0, ("carinho", dict(agua=0.3, pitch=-6, yaw=8))), (vl, ("sorri", dict(pitch=-6, yaw=8)), 0.3), (ne, ("alegre", dict(pitch=-6, yaw=8, gx=0.4, gy=-0.3)), 0.2), (nh - 0.40, ("feliz", dict(abre=0.34, boca_w=0.30, pitch=-4, yaw=2)), 0.15), (nh, ("feliz", dict(bochecha=1.0, abre=0.0)), 0.06), (nh + 0.7, ("feliz", dict(bochecha=0.5)), 0.2))
    bn = kb(t, (0, "solto"), (vl, mv("estica", (0, 0, -0.2)), 0.3), (ne - 0.1, "segura", 0.25), (le - 0.05, "estica", 0.35), (nh - 0.2, "coracao", 0.3)); n = s.pessoa("nilo", (-0.42, -4.70, 0.578), -36, ke(t, (0, ("sorri", dict(yaw=-14, pitch=8))), (es, ("carinho", dict(yaw=-16, pitch=8)), 0.3), (vl, ("sorri", dict(yaw=4, pitch=2)), 0.25), (ne, ("alegre", dict(yaw=-14, pitch=8)), 0.2), (nh, ("rimuito", dict(yaw=-8)), 0.12)), bn, "solto", pernas=PENDURADO(1.60, t * 1.4), extra=SEDE, chao=PIER_Z, som=0.5); mn = mao_mundo(n, -1, bn) + n.M @ A(0, -0.09, 0.03)
    boca = o + A(0.90, -0.72, -0.40) * k; pn = mn if t < le + 0.55 else mn * (1 - come) + boca * come + A(0, -0.25, 0.30) * math.sin(math.pi * come); calma = A(-0.86, -4.98 + 0.04 * math.sin(2 * t), PIER_Z + 0.07)       # o pão sai da mão dele e vai para a boca do Otávio
    pt = (calma * (1 - pg) + pn * pg if t < nh + 0.15 else boca * (1 - solta) + calma * solta) + A(0.03, -0.05, -0.10) * pg * (1 - solta); q = come * (1 - solta); m1 = A(-1.85, -5.62, 0.62) * (1 - q) + A(-2.00, -6.45, 0.28) * q; m2 = A(-1.38, -5.30, 1.05) * (1 - q) + A(-1.50, -6.30, 0.62) * q; T = borda(s, o, k, t, {1: [o + A(0.30, -0.48, -0.88) * k, m1, m2, pt]})
    a = s.otavio(o=o, gira=58, k=k, viseira=False, e=e, tent=T); quepe_grande(s, a, 0.40)
    if ne - 0.2 < t < nh:
        s.obj("pao_n", lambda B: Y.pao(B), pn + A(0, -0.02, 0.06), giro(-20 + 20 * come, 62, 0), 0.30 * mola((t - ne + 0.2) / 0.25, 0.2))
    if t > nh:
        c = BOCA_OT(a); s.grito("mm", c, t - nh, 1.05, -7, 1.2, 0.18, -0.09); s.papelinhos(c, t - nh, 14, 3, 0.45, 5.2, 0.7, 0.02); s.placa("coracao", c + A(1.0, -0.2, 1.05 + 0.25 * (t - nh)), 0.30 * mola((t - nh - 0.25) / 0.25, 0.3)) if t > nh + 0.25 else None
    for i in range(3):
        u = (s.T * 0.5 + i / 3) % 1.0; s.anel((o[0], o[1], 0.03), 1.55 + 0.9 * u, 0.07, 0.8 * (1 - u), "#FFF1E4", 34)
    gaivotas(s, [((6.0, 16.0, 6.6), (-1.1, 0.1), 0.55), ((7.4, 17.0, 7.2), (-1.1, 0.1), 0.5)])


# ---------------------------------------------------------------- recado
OL, KL = A(-3.42, -3.55, 1.95), 1.5                                       # Otávio do lado esquerdo do píer


def turma(s, t, e="sorri", bate=0.0, sem=()):
    """a turma toda atrás dele na ponta do píer; bate = 1: todo mundo acenando"""
    w = lambda i: mv("cima", (0.14 * math.sin(9 * t + i), 0, 0.03 * math.sin(18 * t + i))); L = [("nilo", "nilo", -0.98, -4.55, -8, SEDE), ("flora", "flora", 2.05, -3.42, 4, None), ("padeiro", "padeiro", -0.42, -2.75, 0, None), ("tonico_b", "tonico3", 2.95, -3.30, 4, None), ("c2", "c2", 2.52, -2.35, 0, None), ("menina", "menina", 3.72, -3.35, 4, None), ("c5", "c5", 4.32, -3.20, 6, None)]
    for i, (n, f, x, y, g, ex_) in enumerate(L):
        if n not in sem:
            k = {} if n != "tonico_b" else dict(zip(("pernas", "sobe"), pula_outro(t + 0.3, 2.3, 0.24))); s.pessoa(n, (x, y, PIER_Z), g, e if isinstance(e, str) else e[i % len(e)], w(i) if bate and i % 2 else "solto", w(i + 3) if bate else ("cintura" if i % 3 == 0 else "solto"), extra=ex_, ficha=f, quem="tonico" if n == "tonico_b" else None, chao=PIER_Z, **k)


def esquerda(o, k, t, acena=0.0):
    """tentáculos do Otávio quando ele está do lado esquerdo do píer; acena = 1: três deles dão tchau"""
    T = {}
    for i in range(8):
        a = math.radians(-67.5 + 45 * i); d = A(math.cos(a), math.sin(a), 0); w = 0.08 * math.sin(1.4 * t + i); T[i] = [o + (d * 0.45 + A(0, 0, -0.62)) * k, o + (d * 0.95 + A(0, 0, -0.92)) * k, o + (d * 1.35 + A(0, 0, -1.12 + w)) * k, o + (d * 1.70 + A(0, 0, -1.30)) * k]
    T[1] = [o + A(0.45, -0.1, -0.60) * k, o + A(0.95, 0.0, -0.62) * k, A(-1.85, -4.05, PIER_Z + 0.42), A(-1.42, -4.15, PIER_Z + 0.14), A(-1.05, -4.20 + 0.04 * math.sin(2 * t), PIER_Z + 0.08)]
    if acena:
        for j, (i, x, z) in enumerate(((7, -1.42, 0.95), (6, -1.62, 0.20), (0, 1.32, 1.05))):
            f = 0.22 * math.sin(8 * t + 1.3 * j); q = acena; b = A(x + f, -0.55, z) * k; T[i] = [o + A(0.45 * np.sign(x), -0.35, -0.60) * k, o + A(1.05 * np.sign(x), -0.55, -0.45) * k, o + (A(x * 1.12, -0.60, z * 0.35) * k) * q + A(0, 0, -1.2) * (1 - q), o + b * q + A(x, -0.6, -1.6) * k * (1 - q)]
    return T


@cena
def k1(s):
    t = s.t; re, qu, oq, mu = s.f("evoce", "respirasse"), s.f("evoce", "qual"), s.f("quero"), s.f("quero", "eu"); perto = t >= oq - 0.18
    if perto:
        v = vai(t, oq - 0.18, s.d); s.cam(A(0.16, -8.55, 2.04) * (1 - v) + A(0.12, -8.30, 2.02) * v, A(0.04, -4.55, 2.03), 45)
    else:
        v = vai(t, 0, oq); s.cam(A(-0.30, -14.3, 2.75) * (1 - v) + A(-0.36, -13.5, 2.70) * v, A(-0.40, -3.6, 2.36), 52)
    a = s.otavio(o=OL, gira=22, k=KL, e=ke(t, (0, ("alegre", dict(yaw=8))), (re, ("duvida", dict(yaw=6)), 0.3), (oq, "feliz", 0.3)), tent=esquerda(OL, KL, t), viseira=False); quepe_grande(s, a, 0.343); turma(s, t, ("sorri", "alegre", "feliz"), sem=("flora", "tonico_b", "c2", "menina", "c5") if perto else ()); s.beto(BALDE + A(0, -0.02, 0.42 + 0.03 * math.sin(5 * t)), -14, ("alegre", dict()), 0.115, nada=0)
    s.ele((0.10, -4.62, PIER_Z), -3 + 5 * math.sin(0.8 * t), ke(t, (0, "alegre"), (re - 0.1, ("duvida", dict(gy=0.4)), 0.2), (qu, ("alegre", dict(pitch=2)), 0.2), (oq - 0.1, ("duvida", dict(rol=8)), 0.2), (mu, ("feliz", dict()), 0.2)), kb(t, (0, "solto"), (re, "queixo", 0.3), (qu, "cintura", 0.3), (mu, "coracao", 0.25)), kb(t, (0, mv("aponta", (-0.05, 0, 0))), (re, "cintura", 0.3), (qu, mv("aponta", (0, 0, 0.06 * math.sin(8 * t))), 0.25), (oq, "concha", 0.25), (mu, "coracao", 0.25)), chao=PIER_Z)
    if perto:
        s.letreiro("interrogas", t - oq, 0.80, 0.14, 0.62, 8, 1.2)


def like_b(s, nome, p, R, k, a, lig):
    """um botão de LIKE solto no mundo"""
    def faz(B):
        f = E.botao(B, 1.70, 1.62, 0.52, "#3F8CFF" if lig else "#E6E9F6", "#FFFFFF" if lig else "#A9A4D6", a) - 0.18 * (1 - 0.55 * a) - 0.02; E.joinha(B, (0.02, f + 0.06, -0.02), 1.30 * (1 + 0.18 * a), "#FFFFFF" if lig else "#5B4FA8")
    s.obj(nome, faz, p, R, k)


@cena
def k2(s):
    t = s.t; tl, ti, ot, oi = s.f("like2", "like") + 0.08, s.f("like2", "inscrever") + 0.12, s.f("like2", "otavio"), s.f("like2", "oito"); corta = ot - 0.12
    if t < corta:
        s.trav(((3.75, -8.15, 2.25), (3.10, -2.6, 2.02), 49), ((3.70, -7.80, 2.20), (3.10, -2.6, 2.00), 49)); soco9(s, tl, ti, 99.0, (2.92, -2.75, PIER_Z)); fila(s, 6, ("prof", "c5", "sorveteiro")); return
    u = t - corta; v = vai(t, corta, s.d); s.cam(A(0.35, -22.0, 3.10) * (1 - v) + A(0.10, -20.9, 3.05) * v, (0.0, -8.5, 2.98), 42); o = A(0, -8.5, 1.72 + 0.06 * math.sin(5 * t)); k = 1.5; T = {}; LK = ((3.55, 0.95), (4.15, 2.28), (3.55, 3.62), (2.25, 4.72))
    for i in range(8):                                           # quatro de cada lado, sem passar na frente do rosto
        l, j = (1, i // 2) if i % 2 else (-1, i // 2); c = A(l * LK[j][0], -9.05, LK[j][1]); h = oi + 0.045 * [3, 4, 2, 5, 1, 6, 0, 7][i]; am = vai(t, h - 0.03, h + 0.03) * math.exp(-max(0, t - h) * 6.5) * (0.55 + 0.45 * math.cos(max(0, t - h) * 24)) if t > h - 0.03 else 0.0; go = vai(t, h - 0.10, h) ** 2 * (1 - vai(t, h + 0.25, h + 0.7) * 0.45); arma = vai(t, corta, corta + 0.35) * (1 - go); es = mola((u - 0.02 * i) / 0.25, 0.2)
        like_b(s, "lk%d" % i, c, giro(-14 * l, 0, 4 * am), 0.36 * max(0.02, es) * (1 + 0.04 * math.sin(6 * t + i) * (t < h)), am, t >= h); d = A(-0.62 * l, 0, (0.62, 0.35, -0.45, -0.85)[j]); pt = c + A(0, -0.40 + 0.18 * am, 0) + (d * 0.85 + A(0, -0.35, 0)) * (1 - go) + A(0, 0, 0.05 * math.sin(9 * t + i)) * arma
        T[i] = [o + A(0.42 * l, -0.05, -0.55) * k, o + A(l * (1.05, 1.18, 1.22, 1.12)[j], (-0.45, -0.20, 0.10, 0.30)[j], (-0.72, -0.45, -0.10, 0.25)[j]) * k, A(l * (2.45, 2.62, 2.42, 2.05)[j], (-9.4, -9.1, -8.7, -8.4)[j], (0.55, 1.35, 2.75, 3.75)[j]), pt * 0.55 + A(l * (2.75, 3.05, 2.72, 2.15)[j], -9.5, (0.70, 1.75, 3.15, 4.25)[j]) * 0.45, pt]
        if 0 < t - h < 1.0:
            w = t - h; s.brilho(c - A(0, 0.4, 0), 1.3 + 4 * w, "#FFFFFF", max(0, 0.8 - 3.2 * w), img="anel"); s.faiscas(c - A(0, 0.4, 0), 1.0, 10, w, "#FFE27A", 0.24, i, 1.1)
    a = s.otavio(o=o, gira=0, k=k, e=ke(t, (0, ("firme", dict())), (oi - 0.05, ("esforco", dict(abre=0.12)), 0.08), (oi + 0.45, "rimuito", 0.15)), tent=T, viseira=False); quepe_grande(s, a, 0.343)
    for i in range(3):
        q = (s.T * 0.5 + i / 3) % 1.0; s.anel((o[0], o[1], 0.03), 1.45 + 0.9 * q, 0.07, 0.8 * (1 - q), "#FFFFFF", 34)
    s.letreiro("likes", t - oi - 0.32, 0.5, 0.885, 0.74, -3); s.linhas(0.30 * max(0, 1 - max(0, t - oi) * 2.2) * (t > oi), 0.5, 0.5); X_ = t - oi - 0.30; [s.papelinhos((x, -10.2, 2.5), X_, 20, 5 + i, 1.5, 3.2, 2.2, 0.02) for i, x in enumerate((-2.6, 0.0, 2.6))]


@cena
def k3(s):
    t = s.t; s.trav(((-0.34, -13.6, 2.70), (-0.40, -3.6, 2.36), 52), ((-0.34, -14.6, 3.00), (-0.40, -3.6, 2.42), 52)); ac = vai(t, 0.0, 0.35); a = s.otavio(o=OL, gira=20, k=KL, e="feliz", tent=esquerda(OL, KL, t, max(0.02, ac)), viseira=False); quepe_grande(s, a, 0.343); turma(s, t, ("feliz", "rimuito", "alegre"), 1); w = mv("cima", (0.18 * math.sin(9 * t), 0, 0)); s.ele((0.10, -4.62, PIER_Z), 0, ke(t, (0, "alegre"), (0.9, "feliz", 0.2)), w, mv("cima", (-0.18 * math.sin(9 * t), 0, 0)), sobe=0.22 * abs(math.sin(5 * t)), chao=PIER_Z)
    u = (t - 0.55) / 1.15; q0, q1 = A(2.05, -7.4, -0.3), A(3.35, -6.6, -0.3)                                     # o Beto pula da água e dá tchau
    if 0 < u < 1:
        s.beto(lanca(t - 0.55, q0, q1, 1.15, 2.1), 10 + 30 * u, "rimuito", 0.27, rol=-40 + 80 * u, nada=0)
    respinga(s, (2.05, -7.4), t - 0.60, 0.42, 0.7); respinga(s, (3.35, -6.6), t - 1.70, 0.42, 0.7); gaivotas(s, [((-5.0, 14.0, 7.0), (1.4, 0.1), 0.55), ((-6.4, 15.0, 7.7), (1.4, 0.1), 0.5)]); [s.papelinhos((x, -4.2, PIER_Z + 1.6), t - 0.25, 22, 7 + i, 1.15, 2.6, 1.5, 0.02) for i, x in enumerate((-1.6, 0.3, 2.0))]; s.letreiro("fim_", t - (s.d - 1.05), 0.66, 0.20, 0.95, -3)


# ---------------------------------------------------------------- cena extra
def copo(s, p, h=0.30, a=1.0):
    """copo cheio de água, em pé em cima de p"""
    p = A(*p); s.placa("copo", p + A(0, 0, 0.5 * h) - s.dir * 0.36 * h, h * 460 / 680, h, a=a)


@cena
def x1(s):
    t = s.t; be_ = s.f("copo", "beber"); s.trav(((0.02, -2.28, 1.38), (0.06, 0.35, 1.13), 51), ((0.06, -1.95, 1.36), (0.07, 0.35, 1.14), 49)); q = vai(t, be_ - 0.3, s.d - 0.05); b = mistura_b("bandeja", mv("boca", (0.10, -0.28, -0.16)), q); a = s.ele((0.05, 0.42, 0), -4, ke(t, (0, ("sono", dict())), (be_ - 0.2, ("sorri", dict(pitch=-6, gy=-0.4)), 0.3), (s.d - 0.45, ("calmo", dict(pitch=4, palp=0.6)), 0.3)), kb(t, (0, "solto"), (0.2, "rosto" if "rosto" in BR else "solto", 0.3), (be_ - 0.3, "solto", 0.3)), b, chao=0); m = mao_mundo(a, 1, b); copo(s, m + a.M @ A(-0.02, -0.12, -0.12), 0.27)


@cena
def x2(s):
    t = s.t; ei, ca, f1, en = s.f("carteirinha"), s.f("carteirinha", "carteirinha"), s.ff("carteirinha"), s.f("entalei"); st = en - 0.30; pl = s.f("entalei", "entalei"); s.trav(((0.16, -1.98, 1.34), (0.17, 0.2, 1.22), 45), ((0.18, -1.80, 1.33), (0.18, 0.2, 1.22), 44)); q = vai(t, ei - 0.10, ei + 0.12); c0, c1 = mv("boca", (0.10, -0.28, -0.16)), ((0.68, -0.52, -0.22), (0.90, -1.02, 0.50), "segura", (-1, -0.1, 0.15), (-0.1, -1, 0.25)); tr = 0.03 * math.sin(26 * t) * vai(t, st, st + 0.2); bd = mv(mistura_b(c0, c1, q), (tr, 0, 0)); ct = vai(t, f1 - 0.05, f1 + 0.20)
    be = kb(t, (0, "solto"), (ei, "guarda", 0.15), (f1 - 0.05, mv("mostra", (0.0, 0, 0.34)), 0.2), (pl + 0.55, "boca", 0.25)); a = s.ele((0.05, 0.42, 0), -4, ke(t, (0, ("calmo", dict(palp=0.7))), (ei, ("susto", dict(gx=0.5, gy=-0.2)), 0.08), (ca, ("pasmo", dict(gx=0.5, gy=-0.2)), 0.2), (f1 - 0.05, ("malandro", dict(gx=0.4, gy=-0.1)), 0.15), (st, ("pasmo", dict(gx=0.5, gy=-0.2)), 0.10), (pl + 0.45, ("rimuito", dict(yaw=8)), 0.2)), be, bd, chao=0); m = mao_mundo(a, 1, bd); base = m + a.M @ A(-0.02, -0.12, -0.12); h = 0.27
    inf = vai(t, st, st + 0.14) * (1 + 0.10 * math.sin(20 * (t - st)) * math.exp(-3 * max(0, t - st))); sobe = vai(t, ei - 0.12, ei + 0.10); z = 0.085 + 0.045 * sobe + 0.135 * inf + 0.006 * math.sin(6 * t)
    if t > ei - 0.12:
        s.beto(base + A(0, 0, z), ke is None or -6, ke(t, (0, ("bravo", dict())), (f1, ("pasmo", dict()), 0.12), (st, ("susto", dict()), 0.08), (en + 0.3, ("sem_graca", dict(gx=0.4)), 0.2)), 0.060 + 0.022 * inf, infla=0.95 * inf, nada=0.0, rol=3 * math.sin(24 * t) * (st < t < st + 0.6))
    copo(s, base, h); s.jato(lambda b: base + A(0, 0, 0.9 * h), t - st, 22, 0.05, 4, (0.006, 0.020), (0, 0, 0.55), 0.35, 0.9, 0.8) if t > st else None
    if ct > 0.02 and t < pl + 0.6:
        n = mao_mundo(a, -1, be); s.placa("carteirinha", n + A(-0.03, -0.05, 0.13), 0.30 * ct, 0.19 * ct, rot=-6 + 2 * math.sin(5 * t))
    s.grito("plop", base + A(0, 0, h), t - st, 0.42, 7, 0.7, 0.12, -0.16)
