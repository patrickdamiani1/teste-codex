"""EP08, capítulo 3: o melhor amigo, o toque secreto e o cachorro (pracinha)."""
from diretor import *
from cenas8_1 import COLO
_MASC = {}


def lembranca(s, a=1.0):
    """cor quentinha e bordas claras: cena que ele está lembrando"""
    def f(im):
        H, W = im.shape[:2]
        if (H, W) not in _MASC:
            y, x = np.mgrid[0:H, 0:W].astype(np.float32); _MASC[(H, W)] = np.clip((np.hypot((x / W - 0.5) * 1.0, (y / H - 0.5) * 0.78) - 0.30) / 0.30, 0, 1)[..., None] ** 1.5
        q = im * np.array([1.05, 1.0, 0.86], np.float32) + np.array([10, 5, 0], np.float32); q += (np.array([255, 246, 222], np.float32) - q) * (_MASC[(H, W)] * 0.80); im += (np.minimum(q, 255) - im) * a
    s.po.append(f)


BATE = ((0.30, -0.66, 0.02), (0.06, -1.42, 0.28), "aberta", (0, -1, 0), (0, -0.12, 1)); COTO = ((0.26, -0.98, 0.10), (-0.10, -0.62, 0.72), "punho", (0, 0, -1), None)
AGACHA = sentado(0.27, KV, 0.52, 0.92)


def toque(t, m1, m2, co, gi, ba, perto="be", longe="bd", x0=-0.55, sent=1, chega=0.30):
    """toque secreto de um dos dois: braços, giro, avanço e pulo; sent = 1 olha para +X"""
    p = lambda a, d=0.17: vem(t, a - d, a + d); b = {perto: mistura_b(mistura_b(BR["guarda"], BATE, p(m1)), COTO, p(co, 0.22)), longe: mistura_b(BR["guarda"], BATE, p(m2))}; g = 360 * vai(t, gi - 0.10, gi + 0.42); w = vai(t, ba - 0.14, ba + 0.16, 2); b = {k: mistura_b(v, BR["cima"], vai(t, ba - 0.2, ba)) for k, v in b.items()}
    return dict(be=b["be"], bd=b["bd"], gira=90 * sent + g, x=x0 + sent * (0.06 * (p(m1) + p(m2) + p(co)) + chega * w), sobe=0.05 * abs(math.sin(9 * t)) + 1.1 * vem(t, ba - 0.14, ba + 0.34), incl=(0, 0), pul=w)


@cena
def c1(s):
    ali = s.f("amigo", "ali"); s.trav(((-3.3, -3.5, 1.35), (-0.3, 0.6, 0.90), 54), ((-1.6, -3.5, 1.20), (0.25, 0.6, 0.90), 48)); p, g, L, v = caminho(s.t, (0, (-3.6, -0.5)), (ali + 0.6, (-0.75, 0.45)), (ali + 0.7, (-0.72, 0.46))); an = v > 0.2; b = bracos_andar(L); e = ke(s.t, (0, ("triste", dict(pitch=-8))), (0.9, "calmo", 0.3), (ali - 0.1, ("alegre", dict(olho=1.15, abre=0.10)), 0.2)); s.ele((*p, 0), g if s.t < ali + 0.5 else 70, e, b[0] if s.t < ali - 0.1 else mistura_b(pose(b[0]), mv("acena", (0.14 * math.sin(13 * s.t), 0, 0)), vai(s.t, ali - 0.1, ali + 0.12)), b[1], pernas=passos(L) if an else None, sobe=0.05 * abs(math.sin(L / (1.04 * KV) * math.pi)) if an else 0.12 * abs(math.sin(7 * s.t)))
    F = A(1.30, 0.75, 0); u = (s.t * 1.35) % 1; h = 4 * u * (1 - u); s.pessoa("amigo", F, -8, ("alegre", dict(pitch=-8 + 14 * h, gy=-0.6 + 1.0 * h, yaw=-10)), mv("solto", (0.25, 0, 0.25)), mv("solto", (0.3, 0, 0.30)), pernas=((0.05, 0), (0.30 + 0.55 * (1 - h), 0.10 + 0.62 * max(0, 1 - 2.2 * h))), k=KC); s.obj("bola", lambda B: B.poe(bola((0, 0, 0), 0.42, 20, 32), "#F4F6FF"), F + A(0.13, -0.42, 0.24 + 0.75 * h), giro(200 * s.t, 160 * s.t), KC, som=0.16)
    bl_ = F + A(0.13, -0.42, 0.24 + 0.75 * h); s.brilho(F + A(0, 0, 1.0), 2.6 * vai(s.t, ali - 0.1, ali + 0.4), "#FFF0B0", 0.30 * vem(s.t, ali - 0.1, ali + 1.6))


@cena
def c2(s):
    t = s.t; T1 = 0.55; ev = lambda k: [k + d for d in (0.0, 0.32, 0.66, 1.00, 1.58)]; k = T1 if t < T1 + 1.95 else T1 + 2.05; a = ev(k) if t < T1 + 1.95 else [k + d * 0.72 for d in (0.0, 0.30, 0.62, 0.95, 1.52)]; s.trav(((0.9, -4.2, 1.15), (0.0, 0.2, 1.00), 50), ((-0.7, -3.9, 1.05), (0.0, 0.2, 1.04), 50)); A_, B_ = toque(t, *a), toque(t, *a, perto="bd", longe="be", x0=0.52, sent=-1)
    s.ele((A_["x"], 0.2, 0), A_["gira"], ("rimuito" if t > a[3] else "feliz", dict(abre=0.12)), A_["be"], A_["bd"], sobe=A_["sobe"]); s.pessoa("amigo", (B_["x"], 0.2, 0), B_["gira"], ("rimuito" if t > a[3] else "feliz", dict(abre=0.12)), B_["be"], B_["bd"], sobe=B_["sobe"], k=KC)
    for q, z in ((a[0], 1.02), (a[1], 1.02), (a[2], 0.98), (a[4], 0.72)):
        w = t - q
        if 0 <= w < 0.35:
            s.brilho((0.0, 0.0, z), 0.35 + 2.0 * w, "#FFF2B0", 1 - w / 0.35, img="raios", rot=60 * w); s.brilho((0, 0, z), 0.3 + 0.8 * w, "#FFFFFF", 0.9 * (1 - w / 0.35), img="faisca")
    lembranca(s); s.clarao(1 - s.t / 0.28 if s.t < 0.28 else vai(s.t, s.d - 0.22, s.d), (255, 248, 230))


@cena
def c3(s):
    m1, m2, co, gi, ba = s.f("mao", "mao", 0) + 0.12, s.f("mao", "mao", 1) + 0.12, s.f("mao", "cotovelo") + 0.28, s.f("mao", "girou") + 0.05, s.f("mao", "barrigada") + 0.28; t = s.t; cai = ba + 0.10; s.trav(((-0.9, -4.0, 1.12), (0.05, 0.3, 0.90), 47), ((0.55, -3.8, 0.92), (0.55, 0.1, 0.80), 52)); s.clarao(0.8 * (1 - t / 0.2) if t < 0.2 else 0, (255, 248, 230)); fx = 0.62 + 0.34 * vai(t, ba - 0.15, ba + 0.12); fy = 0.35 + 0.42 * vai(t, ba - 0.15, ba + 0.12)
    if t < cai:
        a = toque(t, m1, m2, co, gi, ba, chega=0.55, x0=-0.62); s.ele((a["x"], 0.12, 0), a["gira"], ke(t, (0, ("feliz", dict(abre=0.12))), (gi, "rimuito", 0.1)), a["be"], a["bd"], sobe=a["sobe"])
    else:
        w = t - cai; q = vai(w, 0, 0.30, 2); x = -0.05 + 0.32 * vai(w, 0, 0.34); z = 1.0 * vem(w, -0.10, 0.34); no = w > 0.32; am = 0.18 * math.exp(-max(0, w - 0.32) * 6) * abs(math.cos(max(0, w - 0.32) * 18)) if no else 0; lev = vai(w, 1.0, 1.5)
        s.ele((x, 0.12, -0.125 * q + z * 0.28 + am * 0.3), 90, ke(w, (0, "susto"), (0.32, ("esforco", dict(pitch=20)), 0.05), (0.8, ("sem_graca", dict(pitch=34, yaw=-34)), 0.3)), mv("aberto", (-0.45, -0.75, 0.9)), mv("aberto", (-0.45, -0.75, 0.9)), incl=(-86 * q, 0), piv=(0, 0, 1.2), pernas=((0.12, 0), (-0.12, 0)), chao=0.0, som=0.8)
        if no:
            s.letra("toin", 0.47, 0.26, 0.62 * mola((w - 0.32) / 0.14, 0.3), min(1, (w - 0.32) * 12) * (1 - vai(w, 0.95, 1.2)), -8); [s.brilho((x + 0.5 * math.cos(i) * (0.5 + u), 0.1 + 0.3 * math.sin(i), 0.05 + 0.1 * u), 0.2 + 0.4 * u, "#FFF3E0", 0.4 * (1 - u), img="bola") for u in [min(1, (w - 0.32) / 0.6)] for i in range(7) if u < 1]
    s.pessoa("amigo", (fx, fy, 0), K(t, (0, -88), (ba, -88), (ba + 0.3, -60)), ke(t, (0, ("neutro", dict(olho=1.1))), (m1, ("duvida", dict(olho=1.12)), 0.15), (gi, ("duvida", dict(rol=9)), 0.2), (ba - 0.1, "susto", 0.1), (ba + 0.7, ("pasmo", dict(pitch=-24, gy=-0.7)), 0.2)), kb(t, (0, "solto"), (m1, "guarda", 0.2), (ba, "aberto", 0.12), (ba + 0.6, "bochecha", 0.3)), kb(t, (0, "solto"), (m1 + 0.1, "guarda", 0.2), (ba, "aberto", 0.12), (ba + 0.7, "solto", 0.3)), inclina=-0.10 * vai(t, m1, m1 + 0.2), k=KC, w=0.0)
    for q in (m1, m2):
        w = t - q; s.linhas(0.0, 0.5, 0.5); (s.brilho((0.02, -0.1, 1.05), 0.16 + 0.5 * w, "#FFFFFF", 0.5 * (1 - w / 0.25), img="anel") if 0 < w < 0.25 else None)


CAIU = A(0.05, 0.15, 0.0)


@cena
def c4(s):
    c = s.f("conheco", "te") - 0.1; s.trav(((-0.75, -2.7, 1.02), (0.55, 0.45, 0.90), 47), ((-0.45, -2.45, 1.08), (0.60, 0.45, 0.98), 44)); q = math.sin(11 * s.t); s.pessoa("amigo", (0.95, 0.72, 0), -34, ke(s.t, (0, ("pasmo", dict())), (0.3, ("sem_graca", dict(palp=0.0, boca_c=0.2, olho=1.05, gy=-0.4)), 0.2), (c, ("duvida", dict(olho=1.12, gy=-0.4, rol=9)), 0.2), pitch=-10), kb(s.t, (0, "solto"), (c, "queixo", 0.25)), mv("coca", (0, 0, 0.07 * q)), k=KC, w=0.13); s.ele(CAIU + A(-0.35, -0.10, COLO[0]), 38, ke(s.t, (0, "sem_graca"), (0.5, ("alegre", dict(pitch=14, gy=0.4, abre=0.0)), 0.3), (c + 0.35, ("triste", dict(pitch=14, gy=0.3, olho=1.1)), 0.3)), "solto", kb(s.t, (0, "solto"), (0.55, mv("acena", (0, -0.2, -0.2)), 0.3), (c + 0.4, "solto", 0.4)), pernas=COLO[1], chao=0.0, som=0.7)


@cena
def c5(s):
    m = s.f("palavras", "mais"); s.trav(((0.72, -1.85, 0.72), (-0.30, 0.05, 0.72), 50), ((0.42, -1.50, 0.86), (-0.30, 0.05, 0.86), 44)); s.ele(CAIU + A(-0.35, -0.10, COLO[0]), 24, ke(s.t, (0, ("triste", dict(pitch=10))), (1.3, ("triste", dict(agua=0.6, pitch=2)), 0.5), (m, ("chora", dict(gota=-1, gota2=-1, pitch=-8)), 0.4), rol=5 * math.sin(0.8 * s.t)), "solto", kb(s.t, (0, "solto"), (m - 0.1, "coracao", 0.4)), pernas=COLO[1], chao=0.0, som=0.7); s.pessoa("amigo", (1.05, 0.95, 0), -30, ("duvida", dict()), "solto", "coca", k=KC); f = 1 - 0.14 * vai(s.t, m - 0.3, m + 0.8); s.kw["forca"] = (f, f, min(1, f * 1.06))


@cena
def c6(s):
    s.trav(((0.30, -1.55, 0.90), (-0.30, 0.05, 0.93), 42), ((0.16, -1.30, 0.94), (-0.30, 0.05, 0.96), 40)); g = s.f("doi", "muito") - 0.1; s.kw["forca"] = (0.86, 0.86, 0.91); s.ele(CAIU + A(-0.35, -0.10, COLO[0]), 16, ke(s.t, (0, ("chora", dict(gota=-1, gota2=-1, pitch=-6))), (g, ("arrasado", dict(pitch=-10, palp=0.7)), 0.4), gota=(s.t - 0.15) / 1.3 if s.t > 0.15 else -1, gota2=(s.t - g) / 1.2 if s.t > g else -1), "coracao", "coracao", pernas=COLO[1], chao=0.0, som=0.7)


@cena
def c7(s):
    me, ol, co = s.f("olhapratras", "mas"), s.f("olhapratras", "olha"), s.f("olhapratras", "como"); s.trav(((-1.5, -4.0, 1.30), (0.50, -0.6, 0.84), 56), ((-1.2, -3.7, 1.20), (0.80, -0.8, 0.90), 53)); a, b = ol - 0.15, s.f("olhapratras", "coisa") - 0.1; p, g, L, v = caminho(s.t, (0, (0.95, 0.72)), (a, (1.75, -1.35)), (b, (1.75, -1.35)), (b + 1.6, (3.6, -2.5))); an = v > 0.15; br = bracos_andar(L, KC); vi = vai(s.t, a - 0.05, a + 0.45) * (1 - vai(s.t, b - 0.35, b + 0.1))
    s.pessoa("amigo", (*p, 0), 24 - 58 * vi, ke(s.t, (0, "duvida"), (0.8, "neutro", 0.4), (a, ("duvida", dict(olho=1.05)), 0.3), (co + 0.2, ("triste", dict(boca_c=-0.2)), 0.5), (b, ("triste", dict(pitch=-8)), 0.4), yaw=-62 * vi), mistura_b(pose(br[0]), BR["coracao"], vai(s.t, co - 0.1, co + 0.4)), br[1], pernas=passos(L, KC) if an else None, sobe=0.05 * abs(math.sin(L / (1.04 * KC) * math.pi)) if an else 0, k=KC)
    s.ele(CAIU + A(-0.35, -0.10, COLO[0]), 38, ke(s.t, (0, ("arrasado", dict())), (a + 0.3, ("triste", dict(pitch=6, olho=1.1, agua=0.6)), 0.4), (b + 0.3, ("arrasado", dict(agua=0.6)), 0.5)), "solto", kb(s.t, (0, "solto"), (a + 0.4, mv("acena", (-0.1, -0.2, -0.35)), 0.5), (b + 0.2, "solto", 0.5)), pernas=COLO[1], chao=0.0, som=0.7); s.brilho((*(p + A(-0.05, -0.28) if len(p) == 2 else p[:2]), 0.72), 0.55, "#FFE27A", 0.45 * vem(s.t, co - 0.1, b + 0.1))


PEN = ((0.55, -0.42, -0.30), (0.26, -0.16, 0.42), "punho", (-1, 0, 0), None)


def no_balanco(s, ang, e, ang2=0.0, f=0.0, **kw):
    """ele no balanço 1; ang e ang2 = ângulos dos dois balanços"""
    s.sol["balanco1"] = s.P.gira_solta(s.cen, "balanco1", 0, ang); s.sol["balanco2"] = s.P.gira_solta(s.cen, "balanco2", 0, ang2); z = 0.50 - 1.33 * KV; s.ele((5.6 - 0.72, 3.60, z), 0, e, PEN, PEN, pernas=PENDURADO(1.60, f), incl=(ang, 0), piv=(0, 0, (2.42 - z) / KV), chao=0.0, som=0.5, **kw)


@cena
def c8(s):
    o, v = s.f("balanco", "o", 0), s.f("balanco", "era"); x = vai(s.t, o + 0.2, o + 1.5); s.cam(A(4.3, -0.2, 1.05) * (1 - x) + A(5.0, 0.35, 1.10) * x, A(5.05, 3.6, 0.95) * (1 - x) + A(5.75, 3.6, 0.95) * x + A(0, 0, 0.06), 54); s.kw["forca"] = (0.93, 0.92, 0.95); no_balanco(s, 6.5 * math.sin(1.9 * s.t), ke(s.t, (0, ("arrasado", dict(agua=0.5))), (o + 0.3, ("triste", dict(yaw=52, agua=0.7, pitch=-6)), 0.6), (v, ("arrasado", dict(yaw=34, agua=0.8)), 0.6)), 2.2 * math.sin(1.7 * s.t + 1), 1.9 * s.t + 0.6)


HP = A(3.35, 0.75, 0.0)


@cena
def c9(s):
    ca, nu = s.f("cachorro", "ainda"), s.f("cachorro", "nunca"); s.trav(((1.5, -3.9, 1.10), (2.6, 0.7, 0.75), 52), ((1.0, -3.3, 0.85), (2.4, 0.7, 0.68), 52)); ag = vai(s.t, nu - 0.3, nu + 0.2); s.ele(HP + A(0, 0, AGACHA[0] * ag), -62, ke(s.t, (0, ("triste", dict(agua=0.4))), (0.15, ("susto", dict(abre=0.03)), 0.12), (ca + 0.1, ("alegre", dict(olho=1.12)), 0.2), (nu, ("feliz", dict(abre=0.12, pitch=4)), 0.2)), kb(s.t, (0, "solto"), (ca, "aponta", 0.2), (nu, "aberto", 0.25)), kb(s.t, (0, "solto"), (0.1, "cima", 0.15), (ca, "solto", 0.3), (nu, "aberto", 0.25)), pernas=tuple(dict(j=tuple(q["j"][i] * ag + (0.36 * sg, 0, 0.9)[i] * (1 - ag) for i in range(3)), p=tuple(q["p"][i] * ag + (0.36 * sg, 0, 0.0)[i] * (1 - ag) for i in range(3)), a=0) for sg, q in zip((-1, 1), AGACHA[1])) if ag > 0.02 else None, chao=0.0, sobe=0.12 * abs(math.sin(8 * s.t)) * (1 - ag))
    p, g, L, v = caminho(s.t, (0.2, (-1.9, -0.1)), (nu + 1.3, (1.65, 0.55)), (nu + 1.35, (1.66, 0.55))); an = v > 0.1; s.bicho("cao", (*p, 0), 90, ("calmo", {}), f=-L / 0.52 * math.pi * 1.4 if an else None, rabo=0.4 * math.sin(6 * s.t), orelha=0.1 * math.sin(8 * s.t), lingua=1.0 if an else 0.5)


@cena
def c10(s):
    r = 0.30; s.trav(((3.0, -1.55, 0.62), (1.95, 0.58, 0.50), 48), ((2.8, -1.30, 0.55), (1.92, 0.58, 0.48), 45)); q = 0.010 * math.sin(44 * s.t) * (s.t > r); s.bicho("cao", (1.70 + q, 0.55, 0), 72, ke(s.t, (0, "calmo"), (r, ("bravo", dict(sa_e=-22, sa_d=-22)), 0.12)), rabo=0.0, orelha=0.9 * vai(s.t, r, r + 0.2), abaixa=0.35 * vai(s.t, r, r + 0.25), rosna=vai(s.t, r, r + 0.12), lingua=0.0); re = vai(s.t, r + 0.15, r + 0.5); s.ele(HP + A(0.10 * re, 0, AGACHA[0] * (1 - 0.3 * re)), -70, ke(s.t, (0, "feliz"), (r + 0.1, ("medo", dict(olho=1.15)), 0.12), (1.7, ("sem_graca", {}), 0.3)), kb(s.t, (0, "aberto"), (r + 0.1, "guarda", 0.12)), kb(s.t, (0, "aberto"), (r + 0.12, "guarda", 0.12)), pernas=AGACHA[1], chao=0.0, inclina=-0.15 * re)


@cena
def c11(s):
    ra = s.f("rabinho", "rabinho") - 0.15; s.trav(((2.10, -2.75, 0.72), (2.72, 0.65, 0.72), 54), ((1.80, -2.55, 0.80), (2.66, 0.65, 0.74), 54)); p, g, L, v = caminho(s.t, (0.2, (1.62, 0.52)), (1.3, (2.12, 0.55)), (1.35, (2.12, 0.55))); ch = vai(s.t, 0.7, 1.3) * (1 - vai(s.t, ra - 0.1, ra + 0.3)); ab = vai(s.t, ra, ra + 0.3); s.bicho("cao", (*p, 0), 86, ke(s.t, (0, ("duvida", {})), (ra, ("alegre", dict(olho=1.1)), 0.25)), f=-L / 0.52 * math.pi * 1.4 if v > 0.08 else None, rabo=(0.95 * math.sin(17 * s.t)) * ab, orelha=0.3 * ch + 0.12 * math.sin(16 * s.t) * ab, abaixa=0.95 * ch + 0.03 * math.sin(24 * s.t) * ch, lingua=0.8 * ab); s.ele(HP + A(-0.12, 0, 0), -66, ke(s.t, (0, ("medo", dict(pitch=-14, gy=-0.7))), (1.5, ("duvida", dict(pitch=-16, gy=-0.7)), 0.3), (ra + 0.3, ("alegre", dict(pitch=-14, gy=-0.6)), 0.3)), kb(s.t, (0, "guarda"), (1.4, "solto", 0.4)), kb(s.t, (0, "guarda"), (1.5, "solto", 0.4), (ra + 0.3, "coracao", 0.3)))
    s.brilho((2.95, 0.40, 0.14), 0.75, "#FFE27A", 0.55 * ab * (0.8 + 0.2 * math.sin(6 * s.t))); s.faiscas((2.95, 0.36, 0.20), 0.35, 8, s.t - ra, dura=2.0, tam=0.10)


@cena
def c12(s):
    gu = s.f("guarda", "guarda"); x = vai(s.t, gu + 0.1, gu + 1.5); s.cam(A(1.15, -3.5, 1.15) * (1 - x) + A(2.3, -2.4, 1.22) * x, A(2.15, 0.45, 0.76) * (1 - x) + A(3.10, 0.6, 1.02) * x, 54 - 7 * x); p, g, L, v = caminho(s.t, (0, (2.12, 0.55)), (0.40, (2.12, 0.55)), (1.35, (0.95, 0.15)), (2.35, (0.95, 0.15)), (4.2, (-2.4, -0.9))); vira = vem(s.t, 1.25, 2.45); s.bicho("cao", (*p, 0), K(s.t, (0, 86), (0.10, 86), (0.5, -70)), ("duvida", dict(yaw=70 * vira, rol=12 * vira)), f=-L / 0.52 * math.pi * 1.4 if v > 0.08 else None, rabo=0.5 * math.sin(9 * s.t) * (1 if s.t < 1 or vira > 0.2 else 0.3), orelha=0.15)
    s.ele(HP + A(-0.12, 0, 0), K(s.t, (0, -66), (gu - 0.2, -66), (gu + 0.4, -18)), ke(s.t, (0, ("alegre", dict(pitch=-10))), (1.0, ("duvida", dict()), 0.3), (gu + 0.1, ("pensa", dict(gx=-0.5, gy=0.5)), 0.4), (s.ff("guarda") - 0.8, ("calmo", {}), 0.5)), kb(s.t, (0, "solto"), (gu, "coracao", 0.4)), kb(s.t, (0, mv("pede", (0, 0, -0.2))), (1.2, "solto", 0.4), (gu + 0.1, "queixo", 0.4))); s.iris(1.3 * (1 - vai(s.t, s.d - 0.50, s.d - 0.06)) if s.t > s.d - 0.52 else 2, 0.56, 0.45, (24, 14, 58))
