"""EP09, capítulos 3 e 4: o ar não vem mais, e a descida até o navio dos Achados e Perdidos."""
from base9 import *
from cenas9_1 import PATO, sol_poente
from cenas9_2 import B0, R0, dupla
_ALT = np.load(os.path.join(D.RAIZ, "assets", "alturas9.npz")); ALTURA = {k: _ALT[k] for k in ("mar_fundo", "mar_recife")}


def solo(cen, x, y):
    """altura da areia em (x, y)"""
    M = ALTURA[cen]; u, v = (x + 14) / 0.25, (y + 12) / 0.25; i, j = max(0, min(M.shape[1] - 2, int(u))), max(0, min(M.shape[0] - 2, int(v))); a, b = u - i, v - j; return float(M[j, i] * (1 - a) * (1 - b) + M[j, i + 1] * a * (1 - b) + M[j + 1, i] * (1 - a) * b + M[j + 1, i + 1] * a * b)


def na_agua(s, xy, fora):
    """altura dos pés para 'fora' metros da cabeça dele ficarem acima da água"""
    return mar9.alto(s.cen, xy[0], xy[1], s.T + T0) + fora - 5.74 * KV


def escurece(s, q, a=0.16):
    """a luz do recife vai embora (q de 0 a 1)"""
    lz = 1 - q * (1 - a - 0.14); s.mar(luz=0.10 + 0.90 * lz, claro=lz); f = 0.16 + 0.84 * lz; s.kw["forca"] = (f * (0.50 + 0.50 * lz), f * (0.74 + 0.26 * lz), min(1, f * (1.30 - 0.30 * lz))); s.luz = A(*s.luz) * A(0.46 + 0.54 * lz, 0.52 + 0.48 * lz, 0.68 + 0.32 * lz); return lz


# ---------------------------------------------------------------- 3. puxa o ar... e o ar não vem
NA = (-0.75, -7.9)


@cena
def c1(s):
    t = s.t; pu, ar, vem = s.f("puxaar", "puxa"), s.f("puxaar", "ar", 1), s.f("puxaar", "nao"); s.trav(((0.95, -11.6, 1.20), (-0.60, -7.2, 0.72), 42), ((0.35, -10.8, 1.00), (-0.68, -7.3, 0.66), 41)); fo = K(t, (0, -0.5), (0.15, 1.02), (0.42, 0.66), (0.62, 0.76)); z = na_agua(s, NA, fo + 0.025 * math.sin(3 * t)); q = pulso(t, pu - 0.05, 0.95) if t < ar else 0
    ten = max(pulso(t, vem + 0.30, 0.30), pulso(t, vem + 0.75, 0.30), pulso(t, vem + 1.15, 0.30)); e = ke(t, (0, ("rimuito", dict(pitch=4))), (pu - 0.35, ("feliz", dict(pitch=6)), 0.2), (pu - 0.05, dict(palp=1.0, sorrindo=0.6, boca_w=0.12, abre=0.24, redonda=1.0, pitch=16, sy_e=0.7, sy_d=0.7), 0.15), (ar - 0.05, dict(olho=1.14, boca_w=0.12, abre=0.22, redonda=1.0, pitch=6, sy_e=0.8, sy_d=0.8), 0.12), (vem - 0.1, ("susto", dict(olho=1.28, abre=0.04, treme=1.0)), 0.12)); e["abre"] = e.get("abre", 0) + 0.24 * ten
    s.ele((*NA, z + 0.05 * q), 4, e, kb(t, (0, "cima"), (0.5, "aberto", 0.25), (vem, "guarda", 0.2)), kb(t, (0, "cima"), (0.5, "aberto", 0.25), (vem, "guarda", 0.2)), som=0, extra=vinco); agua_de_pe(s, NA, 0.9, 0.42); s.mar(pulo=(*NA, t + 0.05, 0.9))
    if t < 0.85:
        s.obj("coroa", lambda B: X.coroa(B, t + 0.05), (*NA, 0.0), k=0.62); gotas(s, (*NA, 0.05), t + 0.05)
    for i in range(12):                                          # o ventinho que ele tenta puxar
        u = (t - pu + 0.05 - 0.06 * i) / 0.45; g = acaso("ar", i); h = acaso("ar2", i)
        if 0 < u < 1 and t < ar + 0.2:
            c = A(NA[0], NA[1] - 0.32, z + 1.20); v = A((g - 0.5) * 2.6, -0.7 - 0.6 * h, (h - 0.3) * 1.3); s.placa("bola", c + v * (1 - u), 0.10, 0.026, rot=math.degrees(math.atan2(v[2], v[0])), cor="#FFFFFF", a=0.75 * math.sin(math.pi * u))
    if t > vem + 0.25:
        s.placa("interroga", (NA[0] + 0.62, NA[1] - 0.1, z + 1.75), 0.34 * mola((t - vem - 0.25) / 0.2, 0.3), rot=8 * math.sin(5 * t))
    gaivotas(s, [((-7.4, 9.0, 5.6), (1.5, 0.1), 0.50)])


@cena
def c2(s):
    t = s.t; de, ar = s.f("desaprendeu", "desaprendeu"), s.f("desaprendeu", "ar"); s.trav(((-0.25, -10.7, 0.80), (-0.72, -7.9, 0.46), 40), ((-0.40, -10.3, 0.74), (-0.72, -7.9, 0.42), 39)); fim = min(ar + 0.10, s.d - 0.55); W = mar9.alto(s.cen, *NA, s.T + T0)
    fo = K(t, (0, 0.76), (0.30, 0.76), (0.62, 0.44), (de - 0.08, 0.44), (de + 0.14, 0.86), (de + 0.32, 0.76), (fim, 0.76), (fim + 0.28, 0.44)); z = na_agua(s, NA, fo + 0.018 * math.sin(3 * t)); ro = K(t, (0, 0.85), (0.30, 1.0), (0.9, 0.0), (de + 0.15, 0.0), (de + 0.75, 1.0), (fim, 1.0), (fim + 0.6, 0.0)); em = fo < 0.5
    e = ke(t, (0, dict(P9.PRENDE[3])), (0.60, ("feliz", dict(pitch=2)), 0.2), (de - 0.05, ("pasmo", dict(abre=0.05)), 0.10), (de + 0.40, dict(P9.PRENDE[3]), 0.25), (fim + 0.25, ("sem_graca", dict(gx=0, palp=0.3)), 0.2), cor=0.8 * ro, roxo=ro); s.ele((*NA, z), 2, e, "guarda" if not em else "aberto", "guarda" if not em else "aberto", som=0, extra=vinco); agua_de_pe(s, NA, 0.9, 0.42)
    if em:
        for i in range(12):                                      # blub blub na superfície
            u = (t * 1.6 + acaso("b", i)) % 1; a = acaso("ba", i) * 6.28; s.placa("bolha", (NA[0] + 0.30 * math.cos(a), NA[1] - 0.30 + 0.12 * math.sin(a), W + 0.03 + 0.05 * u), 0.07 + 0.09 * u, a=1 - u ** 3)
        s.grito("blub", (NA[0] + 0.55, NA[1], W + 0.30), (t - 0.62) if t < de else (t - fim - 0.25), 0.46, 7, 0.9, 0.05, -0.05)
    for v in (de - 0.05, fim + 0.10):
        if 0 < t - v < 0.7:
            s.mar(pulo=(*NA, t - v, 0.45)); gotas(s, (*NA, 0.05), t - v)


# ---------------------------------------------------------------- a mão pedindo ajuda
MAO = (-1.42, -6.75)


@cena
def c3(s):
    t = s.t; es = s.f("mao", "estica"); s.trav(((-3.15, -10.7, 1.20), (-0.50, -5.2, 1.06), 52), ((-2.95, -10.3, 1.15), (-0.56, -5.2, 1.02), 52)); q = K(t, (es - 0.25, 0.0), (es + 0.15, 1.0)); W = mar9.alto(s.cen, *MAO, s.T + T0); ab = "aberta" if math.sin(8 * t) > -0.35 else "solta"
    s.pessoa("amigo", (-0.15, -4.35, PIER_Z), 10 + 26 * math.sin(1.5 * t + 0.6), ke(t, (0, ("duvida", dict(abre=0.03))), (es + 0.35, ("duvida", dict(yaw=-14, gx=-0.4, gy=-0.3)), 0.3)), kb(t, (0, "boca"), (es, "solto", 0.3)), kb(t, (0, "boca"), (es, "queixo", 0.3)), chao=PIER_Z); s.bicho("cao", (-0.86, -4.45, PIER_Z), 8, ke(t, (0, "duvida"), (es + 0.2, ("pasmo", dict(pitch=-10)), 0.2)), chao=PIER_Z, senta=1.0, rabo=math.sin(9 * t))
    bracinho(s, (*MAO, W - 0.42 + 0.66 * q), 7 * math.sin(5 * t), 0, ab); agua_de_pe(s, MAO, 0.9 * q, 0.14); s.mar(pulo=(*MAO, max(0, t - es + 0.15), 0.35 * (t > es - 0.15))); gotas(s, (*MAO, 0.02), t - es + 0.10) if 0 < t - es + 0.1 < 0.6 else None; gaivotas(s, [((-7.4, 9.0, 5.6), (1.5, 0.1), 0.50)])


@cena
def c4(s):
    t = s.t; da, em = s.f("tchau", "dando"), s.f("embora", "eles"); s.cam(K(t, (0, (-2.95, -10.3, 1.15)), (em - 0.1, (-2.85, -10.1, 1.15)), (s.d, (-3.0, -10.4, 1.30))), K(t, (0, (-0.56, -5.2, 1.02)), (em, (-0.56, -5.0, 1.04)), (s.d, (-0.50, -4.4, 1.14))), 52); W = mar9.alto(s.cen, *MAO, s.T + T0); k = 0.18 * math.sin(13 * t)
    s1 = vai(t, em + 0.65, em + 1.35); sai = max(0.0, t - em + 0.05); y = -4.35 + 1.10 * max(0, sai - 0.25); vira = vai(sai, 0.0, 0.35); L = 1.10 * max(0, sai - 0.25); be, bd = bracos_andar(L, KC); w = vai(sai, 0.2, 0.45)
    s.pessoa("amigo", (-0.15 + 0.10 * min(1, L), y, PIER_Z), 22 + 158 * vira, ke(t, (0, ("alegre", dict(yaw=-12, pitch=-6))), (em + 0.05, "feliz", 0.2)), mistura_b("cintura", be, w), mistura_b(kb(t, (0, "aponta"), (da - 0.1, mv("cima", (k, 0, 0)), 0.2)), bd, w), pernas=anda(-L / (2 * 0.52 * KC) * math.pi, 0.52 * w, 0.26 * w), chao=PIER_Z, sobe=0.10 * abs(math.sin(8 * t)) * (t > da) * (1 - w)); s.bicho("cao", (-0.86 + 0.15 * min(1, L), -4.45 + 1.10 * max(0, sai - 0.40), PIER_Z), 16 + 164 * vai(sai, 0.1, 0.5), ("alegre", dict(abre=0.14)), chao=PIER_Z, senta=1 - vai(sai, 0.0, 0.3), rabo=1.4 * math.sin(16 * t))
    ca = vai(t, em + 0.35, em + 0.75); bracinho(s, (*MAO, W + 0.24 - 0.06 * ca - 0.62 * s1), 20 * math.sin(9 * t) * (1 - ca) + 10 * ca, 62 * ca, "aberta" if ca < 0.4 else "solta"); agua_de_pe(s, MAO, 0.9 * (1 - s1), 0.14)
    if s1 > 0.6:
        for i in range(7):
            u = (t * 1.5 + acaso("m", i)) % 1; s.placa("bolha", (MAO[0] + 0.24 * (acaso("n", i) - 0.5), MAO[1], W + 0.02 + 0.05 * u), 0.05 + 0.07 * u, a=1 - u ** 3)
    gaivotas(s, [((-7.4, 9.0, 5.6), (1.5, 0.1), 0.50)])


# ---------------------------------------------------------------- com ele
@cena
def c5(s):
    t = s.t; tu, fu, co = s.f("tudoperde", "tudo"), s.f("tudoperde", "fundo"), s.f("tudoperde", "com"); q = vai(t, fu - 0.35, co + 0.2); s.cam(K(t, (0, (-1.35, -8.2, 2.85)), (tu, (-0.95, -7.85, 2.90)), (co, (-0.05, -7.75, 3.02))), K(t, (0, (0.05, -4.5, 2.72)), (tu, (0.10, -4.5, 2.76)), (co, (0.14, -4.5, 2.84))), 45); lz = escurece(s, q); recife(s, lz); fundo_peixes(s, 12) if q < 0.95 else None; z = 0.03 * math.sin(2 * t)
    s.beto(B0 + A(-0.22 * q, -0.10 * q, 0.02), -30 + 22 * q, ke(t, (0, ("triste", dict(agua=0.0, pitch=-4))), (tu - 0.1, ("firme", dict(sy_d=0.35)), 0.25), (fu - 0.2, ("medo", dict(treme=0.4, gx=0.0)), 0.3), (co - 0.05, ("firme", dict(olho=1.15, palp=0.0, abre=0.0, pitch=-6)), 0.2)), 0.34)
    s.ele(R0 + A(0, 0, z), 32 - 12 * q, ke(t, (0, ("triste", dict(yaw=10, agua=0.5))), (tu + 0.2, ("duvida", dict(yaw=10)), 0.25), (fu, ("medo", dict(yaw=6)), 0.25)), kb(t, (0, "barriga"), (fu, "guarda", 0.3)), kb(t, (0, "coracao"), (fu, "guarda", 0.3)), pernas=boiando(t, 3.0, 0.24), som=0)
    if t < tu:                                                   # a lembrança da bolha indo embora
        a = vai(t, 0.15, 0.4) * (1 - vai(t, tu - 0.3, tu)); s.folego((-0.02 + 0.05 * math.sin(3 * t), -4.8, 3.42 - 0.30 * t), 0.12, a * 0.85)


@cena
def c6(s):
    t = s.t; f = s.ff("elequem") + 0.04; ni = s.f("ninguem", "ninguem"); w = max(0.0, t - f); s.trav(((0.12, -7.6, 3.02), (0.02, -4.5, 2.84), 46), ((0.05, -7.1, 3.02), (0.02, -4.5, 2.86), 46)); escurece(s, 1.0, 0.24); recife(s, 0.3); g = np.random.default_rng(23); L = []; o = A(-0.05, -4.5, 1.72 + 0.03 * math.sin(2 * t))
    for i in range(24):                                          # todo mundo some
        z = g.random(7); se = (-1, 1)[i % 2]; a = uni(A(se * (0.5 + z[0]), -0.9 + 0.6 * z[1], 0.05 + 0.5 * z[2])); v = 5.0 + 3.5 * z[3]; u = max(0.0, w - 0.05 - 0.16 * z[4]); u = u * u / (u + 0.08); p = A(se * (0.95 + 1.6 * z[5]), -3.6 + 3.0 * z[1], 1.6 + 2.1 * z[6]) + a * v * u
        if (p - s.camera[0]) @ s.dir > 0.6:
            L.append((p, a if w > 0 else (-se, 0, 0.05), 0.28 + 0.14 * z[4], NOMES[i % 5]))
    s.peixes(L, "foge", 2.6); es = vai(t, f, f + 0.16); p = A(0.95, -4.62, 3.05) * (1 - es) + (o + A(0.36, 0.30, 1.42)) * es; tr = 0.012 * math.sin(60 * t) * es; s.beto(p + A(tr, 0, 0), -30 + 24 * es, ke(t, (0, ("firme", dict())), (f, ("medo", dict(treme=1.0, gx=-0.4)), 0.08)), 0.30, nada=0.02 * (1 - es))
    s.ele(o, 0, ke(t, (0, ("duvida", dict(yaw=20, gx=0.5))), (f + 0.02, ("pasmo", dict(yaw=0)), 0.10), (ni + 0.1, ("medo", dict(yaw=-24, gx=-0.6)), 0.25), (ni + 0.9, ("medo", dict(yaw=22, gx=0.6)), 0.3)), kb(t, (0, "solto"), (f, "guarda", 0.15)), kb(t, (0, "queixo"), (f, "guarda", 0.15)), pernas=boiando(t, 3.2, 0.24), som=0)
    if w > 0:
        s.jato(lambda b: A(0.1 + 1.8 * math.sin(40 * b), -4.4 + 0.8 * math.cos(31 * b), 2.6 + 0.8 * math.sin(23 * b)), w, 70, 0.3, 81, (0.014, 0.055), (0, -0.5, 0), 0.5, 0.8, 1.3); s.linhas(0.30 * math.exp(-w * 6))


@cena
def c7(s):
    t = s.t; so, pe = s.f("sol", "sol"), s.f("sol", "pra"); q = vai(t, pe - 0.9, pe + 0.2); s.trav(((1.35, -9.4, 1.25), (0.05, -4.6, 3.30), 57), ((1.10, -9.0, 1.15), (0.05, -4.6, 3.45), 57)); s.mar(luz=1 - 0.42 * q, claro=1 - 0.40 * q); f = 1 - 0.38 * q; s.kw["forca"] = (min(1, f * 1.10), f * 0.92, f * 0.86); s.luz = A(*s.luz) * A(1 - 0.10 * q, 1 - 0.24 * q, 1 - 0.26 * q); recife(s, 1 - 0.4 * q); fundo_peixes(s, 10, 6, (0.5, 2.5, 3.0))
    s.brilho((0.4, -1.0, 6.9), 5.2, "#FFF3B8" if q < 0.5 else "#FF9A5A", 0.75 - 0.20 * q); s.brilho((0.4, -1.0, 6.9), 2.2, "#FFFFFF", 0.80 * (1 - q)); s.raios(0.9 * (1 - 0.6 * q), "#FFE2A0" if q < 0.5 else "#FFB27A", 9, 4, (-5, 6), (-3, 6), 5.2, 9.0, -14); s.beto(A(0.85, -4.5, 2.95), -8, ke(t, (0, ("firme", dict(pitch=12, gy=0.5))), (so + 0.3, ("medo", dict(pitch=16, gy=0.7, treme=0.0)), 0.25), (pe, ("triste", dict(pitch=4, yaw=-16)), 0.25)), 0.33)
    s.ele((-0.55, -4.45, 1.72 + 0.03 * math.sin(2 * t)), 12, ke(t, (0, ("duvida", dict(pitch=10))), (so, ("pasmo", dict(pitch=18, gy=0.8, abre=0.0)), 0.25), (pe + 0.1, ("medo", dict(pitch=0, gy=0)), 0.2)), kb(t, (0, "solto"), (pe, "bochecha", 0.2)), kb(t, (0, "queixo"), (so, "solto", 0.3), (pe, "bochecha", 0.2)), pernas=boiando(t, 3.0, 0.24), som=0)
    if t > 0.25:
        s.letra("hora0" if t < pe - 0.4 else "hora5", 0.5, 0.15, 1.25 * mola((t - 0.25) / 0.25, 0.2) * (1 + 0.12 * pulso(t, pe - 0.4, 0.3)), 1)


# ---------------------------------------------------------------- a parte funda da piscina
PISC = (-6.05, 9.2)


def piscininha(B, R=1.0):
    """piscininha de encher: três anéis coloridos e a água"""
    a = np.linspace(0, 2 * np.pi, 61); P = lambda r, z: np.stack([r * np.cos(a), r * np.sin(a), np.full(61, z)], 1); n = np.tile(A(0, 0, 1), (61, 1))
    for i, c in enumerate(("#FF6F91", "#FFC83A", "#35D0BC")):
        B.poe(E.Tubo(P(R, 0.075 + 0.13 * i), 0.082, 84, 16, 0, n).P, c)
    r = np.linspace(1e-3, 1, 8); q = np.linspace(0, 2 * np.pi, 48, endpoint=False); W = np.stack([np.outer(r * R, np.cos(q)), np.outer(r * R, np.sin(q)), np.full((8, 48), 0.24)], -1); B.poe(W, "#6FE0FF", 0)


@cena
def c8(s):
    t = s.t; fu = s.f("piscina", "funda"); x, y = PISC; g = praia_z(x, y) + 0.02; s.trav(((x - 0.75, y - 4.75, 1.65), (x + 0.02, y, 0.84), 47), ((x - 0.50, y - 4.35, 1.60), (x + 0.02, y, 0.84), 47)); s.obj("piscina", lambda B: piscininha(B, 0.92), (x, y, g), k=1.0, chao=g); tr = 0.010 * math.sin(70 * t); w = vai(t, fu - 0.1, fu + 0.15)
    s.ele((x - 0.42 + tr, y - 0.05, g + 0.02), 14, ke(t, (0, ("medo", dict(yaw=22, treme=1.0, gx=0.5))), (fu - 0.05, ("susto", dict(yaw=24, treme=1.0, gx=0.8, gy=-0.4)), 0.12), (fu + 0.9, ("arrasado", dict(yaw=-8, agua=0.9, treme=1.0)), 0.25)), "guarda", "guarda", extra=PATO(s), som=0, pernas=((0.10, 0.10 + 0.05 * math.sin(20 * t)), (-0.02, 0)))
    for n, px, rot in (("raso", -0.98, 5), ("fundao", 0.98, -5)):
        k = 1 + 0.16 * w * (n == "fundao") * (1 + 0.3 * math.sin(14 * t)); p = A(x + px * 1.12, y - 0.95, g + 0.52); s.obj("pau" + n, lambda B: B.poe(E.Tubo([(0, 0.03, -0.52), (0, 0.03, 0.05)], 0.022, 6, 10, 2).P, "#C58A52"), p, k=1.0, chao=g); s.placa(n, p, 0.50 * k, 0.32 * k, rot=rot)
    s.pessoa("menina", (x + 0.42, y + 0.25, g + 0.02), -14, ke(t, (0, ("sem_graca", dict(yaw=-16, palp=0.45))), (fu + 0.7, ("sem_graca", dict(yaw=10, palp=0.55, gx=0.5)), 0.3)), "cintura", "cintura", som=0); s.sombra((x, y, g + 0.01), 1.25, 1.2, 0.35)


# ---------------------------------------------------------------- mas é o seu fôlego
@cena
def c9(s):
    t = s.t; en = s.f("vai", "entao"); va = s.f("vai", "vai"); lz = escurece(s, 0.45); s.cam(K(t, (0, (-0.35, -7.1, 3.0)), (en, (-0.30, -6.9, 3.0)), (va, (0.30, -8.4, 3.1)), (s.d, (0.35, -8.7, 3.2))), K(t, (0, (-0.45, -4.5, 2.86)), (en, (-0.45, -4.5, 2.88)), (va, (0.0, -4.3, 2.6)), (s.d, (0.1, -4.0, 2.3))), 45); recife(s, lz); fundo_peixes(s, 8); m = vai(t, en - 0.25, va + 0.05); d = max(0.0, t - va)
    if t < va + 0.02:
        s.ele(A(-0.50, -4.45, 1.72 + 0.03 * math.sin(2 * t) + 0.10 * m), 6, ke(t, (0, ("medo", dict(gy=-0.2, treme=0.0))), (0.35, ("firme", dict(pitch=-4)), 0.3), (en - 0.1, dict(P9.PRENDE[1], pitch=8), 0.2), (va - 0.05, ("bravo", dict(sorri=0.2)), 0.12)), kb(t, (0, "guarda"), (0.35, "cintura", 0.3), (en - 0.1, "guarda", 0.2)), kb(t, (0, "guarda"), (0.35, "cintura", 0.3), (en - 0.1, "guarda", 0.2)), pernas=boiando(t, 3.4, 0.26), som=0)
        s.jato(lambda b: A(-0.5, -4.9, 2.9) + A(0.7 * math.cos(9 * b), -0.5, 0.5 * math.sin(9 * b)), t - en + 0.2, 26, 0.5, 5, (0.02, 0.06), (0, 1.4, 0), 0.2, 0.0, 0.5)
    else:
        p = A(-0.50, -4.5, 2.60) + A(1.5 * d + 1.6 * d * d, -0.1 * d, 0.35 * d - 1.5 * d * d); s.nado(p, (1, -0.10, 0.20 - 1.1 * min(1, d)), ("firme", dict()), v=17, olhar=(48, -14)); s.jato(lambda b: A(-0.50, -4.4, 2.60) + A(1.5 * b + 1.6 * b * b, 0, 0.35 * b - 1.5 * b * b), d, 60, 1.2, 6, (0.02, 0.07), (0, -0.4, 0), 0.3, 0.8, 1.6)
    s.beto(A(1.05, -4.55, 3.0), K(t, (0, -34), (va, -34), (va + 0.5, -80)), ke(t, (0, ("medo", dict(treme=0))), (en, ("pasmo", dict()), 0.2), (va + 0.1, ("firme", dict(agua=0.5)), 0.2)), 0.32, bate=1 + 1.5 * (t > va))


# ================================================================ capítulo 4: lá no fundo
def funda(s, q):
    """mar aberto escurecendo: q = 0 (claro) a 1 (quase breu)"""
    f = 1 - 0.80 * q; s.mar(luz=f, claro=f); s.luz = A(1 - 0.34 * q, 1 - 0.24 * q, 1.0 + 0.04 * q); s.kw["forca"] = (f, f, min(1, f * 1.2))


@cena
def d1(s):
    t = s.t; W = [s.f("dez", w) for w in ("dez", "vinte", "trinta", "cinquenta", "cem", "mil")]; z = 2.6 - 3.1 * t; q = vai(t, 0.2, s.d + 0.3); p = A(0.15 * math.sin(1.6 * t), 0, z); s.cam(p + A(1.75, -3.55, 0.55 + 0.3 * s.u), p + A(0.55, 0.0, -0.12), 50, 0, 1.3); funda(s, 0.85 * q); fr = mv("cima", (0.0, 0, 0.05 * math.sin(9 * t)))
    s.nado(p, (0.10 + 0.05 * math.sin(3 * t), -0.16, -1), ke(t, (0, ("firme", dict())), (W[3], ("medo", dict(treme=0)), 0.3)), fr, fr, v=17, a=0.40, olhar=(28, -34)); s.jato(lambda b: A(0.15 * math.sin(1.6 * b), 0, 2.6 - 3.1 * b + 0.9), t + 0.5, 110, s.d + 0.5, 5, (0.014, 0.055), (0, 0, 0.3), 0.35, 1.0, 1.4, 0.9, 30); s.raios(0.7 * (1 - q), "#BFF3FF", 8, 3, (-6, 6), (1, 5), z + 2.4, 15.0); i = sum(t > w - 0.03 for w in W) - 1
    g = np.random.default_rng(4); L = [(A(g.uniform(-3.4, 3.4), g.uniform(1.0, 3.2), 2.4 - 9.0 * k / 16), ((-1) ** k, 0.05, 0.02), 0.28 + 0.2 * g.random(), NOMES[k % 5]) for k in range(16)]; s.peixes([(a + A(0.5 * d[0] * t, 0, 0), d, k, n) for a, d, k, n in L], "passam", 4.0)
    if i >= 0:
        u = t - W[i]; s.letra(f"fundo{i}", 0.72, 0.44, (0.95, 1.0, 1.04, 1.06, 0.98, 0.76)[i] * mola(u / 0.14, 0.25), min(1, max(0, (u + 0.04) * 14)), 3)


@cena
def d2(s):
    t = s.t; fr = s.f("frio", "frio"); z = -8.0 - 0.35 * t; p = A(0.0, 0, z); tr = 0.016 * math.sin(75 * t); s.cam(p + A(0.75, -3.5, 1.25), p + A(0.22, 0, 1.02), 46); funda(s, 0.86); s.ele(p + A(tr, 0, 0), 8, ke(t, (0, ("medo", dict(treme=1.0))), (fr - 0.1, ("esforco", dict(sa_e=16, sa_d=16, sy_e=0.3, sy_d=0.3, boca_c=-0.7, boca_w=0.15, treme=1.4)), 0.2)), mv("abraco", (0, 0, 0.02 * math.sin(60 * t))), mv("abraco", (0, 0, -0.02 * math.sin(60 * t))), pernas=boiando(t, 6, 0.10), som=0, luz=(0.72, 0.86, 1.18)); s.plancton(60, 0.5)
    q = A(2.3 - 0.45 * t, 0.25, z + 0.95 + 0.05 * math.sin(4 * t))                    # um peixe de cachecol passa com frio também

    def agasalho(B):
        a = np.linspace(0, 2 * np.pi, 33); n = np.stack([0 * a + 1, 0 * a, 0 * a], 1); B.poe(E.Tubo(np.stack([0 * a, 0.30 * np.cos(a) * 0.62, 0.34 * np.sin(a)], 1), 0.075, 44, 12, 0, n).P, "#F0503F", 0.012); B.poe(E.Tubo([(0.0, -0.24, -0.16), (0.10, -0.30, -0.36), (0.22, -0.30, -0.50 + 0.04 * math.sin(6 * t))], [0.07, 0.075, 0.07], 12, 10, 3).P, "#FFC83A", 0.012)
    s.peixes([(q, (-1, -0.12, 0), 0.62, "azul")], "friorento", 3.4); s.obj("cachecol", agasalho, q + A(-0.02, 0, 0), giro(0), 0.44); s.grito("brrr", p + A(-0.55, 0, 1.45), t - fr + 0.05, 0.70, -5, 1.4, -0.13, -0.03)


def olhinhos(s, L):
    """olhos brancos piscando no breu: [(x, y, tamanho, abertura, olhar x, olhar y, cor)] em fração da tela"""
    def f(im):
        H_, W_ = im.shape[:2]
        for x, y, r, ab, gx, gy, cor in L:
            if ab < 0.04:
                continue
            for se in (-1, 1):
                c = (x * W_ + se * r * W_ * 1.12, y * H_); R = r * W_; m = np.zeros((H_, W_), np.float32); z = 16; cv2.ellipse(m, (int(c[0] * z), int(c[1] * z)), (int(R * z), int(R * 1.18 * ab * z)), 0, 0, 360, 1.0, -1, cv2.LINE_AA, 4); im += (np.array(cor, np.float32) - im) * m[..., None]; m2 = np.zeros((H_, W_), np.float32); cv2.circle(m2, (int((c[0] + gx * R * 0.45) * z), int((c[1] - gy * R * 0.45) * z)), int(R * 0.52 * z), 1.0, -1, cv2.LINE_AA, 4); im += (np.array((18, 14, 46), np.float32) - im) * (m2 * m)[..., None]
    s.po.append(f)


@cena
def d3(s):
    t = s.t; pi, ac = s.f("pilha", "pilha"), s.f("pilha", "acabar"); fim = pi + 0.10; pisca = 1.0 if t < ac + 0.1 else (0.0 if t > fim else float(math.sin(46 * t) > -0.1) * 0.8); s.trav(((0.3, -7.6, 2.40), (-2.75, -1.6, 2.10), 50), ((1.35, -7.1, 2.30), (-1.35, -1.6, 2.08), 50)); x = -3.35 + 0.62 * min(t, fim); q = A(x + 1.10, -2.6, 2.10 + 0.05 * math.sin(3 * t)); lk = 0.30 + 0.75 * pisca; g = {}
    s.kw["forca"] = (0.55 * lk, 0.60 * lk, 0.75 * lk); s.mar(luz=0.62, claro=0.6); e = s.vida("lant", ke(t, (0, ("feliz", dict(yaw=-14))), (ac - 0.2, ("duvida", dict(gy=0.8, yaw=-20)), 0.2)), "lant", 0, 0.24); s.obj("lant", lambda B: g.update(p=Y.lanterna(B, e, s.T, pisca)[1]), q, giro(52), 0.34, luz=(0.80 + 0.5 * pisca, 0.84 + 0.4 * pisca, 1.10)); lp = q + giro(52) @ A(*g["p"]) * 0.34; s.brilho(lp, 4.6, "#FFE08A", 0.42 * pisca); s.brilho(lp + A(0, 0.25, 0.10), 0.80, "#FFF6CF", 0.55 * pisca, img="raios", rot=30 * t)
    s.nado(A(x - 0.55, -2.55, 1.95 + 0.04 * math.sin(2.4 * t)), (1, -0.05, 0.02), ke(t, (0, ("pasmo", dict(abre=0.0))), (0.9, ("sorri", dict()), 0.3), (ac, ("medo", dict(gx=0.6)), 0.2)), mv("estica", (0, 0, 0.06 * math.sin(5 * t))), "nada", v=8, a=0.34, olhar=(42, 6), luz=(0.66 + 0.4 * pisca, 0.70 + 0.28 * pisca, 1.0)); abismo(s, 0.5); s.escuro(1.0 if t > fim else 0.42 * (1 - pisca), (4, 5, 20)); u = t - fim
    if u > 0:
        pc = lambda a, d=0.13: 1 - 0.98 * pulso(u, a, d); br = (255, 253, 246); ab = min(1.0, max(0.0, (u - 0.16) / 0.10)); o3 = mola(max(0, u - 0.80) / 0.16, 0.1); vira = vai(u, 0.98, 1.06); L = [(0.40, 0.54, 0.021, ab * pc(0.45) * pc(0.62), 0.5 + 0.4 * vira, 0.1 + 0.9 * vira, br), (0.575, 0.50, 0.026, min(1.0, max(0.0, (u - 0.28) / 0.10)) * pc(0.55), -0.6 + 0.4 * vira, 0.0 + 0.9 * vira, br)]
        if u > 0.80:
            L.append((0.50, 0.27, 0.052, min(1.0, o3), 0.0, -0.75, (255, 196, 74)))
        olhinhos(s, L)


# ---------------------------------------------------------------- o pé no chão gelado
@cena
def d4(s):
    t = s.t; me, de, pe, ch = s.f("chao", "medo"), s.f("chao", "levanta"), s.f("chao", "poe"), s.f("chao", "chao"); X0, Y0 = -1.6, -2.2; g = solo("mar_fundo", X0, Y0); s.mar(luz=0.95); lv = K(t, (de - 0.15, 0.0), (de + 0.65, 1.0)); q = vai(t, pe - 0.35, pe + 0.15); q0 = 1 - lv; c0, a0 = A(-0.55, -6.1, g + 1.30 - 0.30 * q0), A(X0, Y0, g + 0.98 - 0.42 * q0); c1, a1 = A(-0.50, -5.80, g + 0.55), A(X0 + 0.05, Y0, g + 0.78); w = K(t, (pe - 0.45, 0.0), (pe + 0.20, 1.0)); s.cam(c0 + (c1 - c0) * w, a0 + (a1 - a0) * w, 44)
    d_ = K(t, (de + 0.5, 0.0), (pe - 0.1, 0.0), (ch - 0.05, 1.0)); alt = 0.55 * (1 - d_); h = -0.98 * (1 - lv); f = 0.42 * vai(t, pe - 0.6, pe) if t > de else 0; so = (dict(j=(0.40, -1.30, 2.05 - 0.55), p=(0.44, -0.85, 0.0 - h / KV * 0.0), a=0),) if False else None
    pern = tuple(dict(j=(sg * 0.42, -1.05, 1.72 + 0.0), p=(sg * 0.42, -0.92, -h / KV + 0.02), a=0) for sg in (-1, 1)) if lv < 0.98 else (dict(j=(-0.40, -0.10, 0.75), p=(-0.40, 0.0, 0.0), a=0), dict(j=(0.42, -0.62 * (0.5 + 0.5 * f / 0.42), 0.95 + 0.4 * alt), p=(0.42, -0.95 * f / 0.42 if f else 0.0, 0.02 + 1.15 * alt * (f / 0.42 if f else 0)), a=-16 * alt))
    s.ele((X0, Y0, g + h), 18, ke(t, (0, ("medo", dict(treme=1.0, gy=0.2, pitch=2))), (de - 0.2, ("firme", dict(pitch=4)), 0.25), (pe - 0.4, ("medo", dict(gy=-0.8, pitch=-14, treme=0.4)), 0.2), (ch + 0.15, ("esforco", dict(sa_e=16, sa_d=16, sy_e=0.4, sy_d=0.4, boca_c=-0.6, boca_w=0.14, treme=1.2)), 0.12)), kb(t, (0, "abraco"), (de, "solto", 0.35), (pe - 0.4, "guarda", 0.3)), kb(t, (0, "abraco"), (de, "solto", 0.35), (pe - 0.4, "guarda", 0.3)), pernas=pern, chao=g, luz=(0.92, 0.96, 1.12)); u = t - ch + 0.02; p = A(X0 + 0.02, Y0 - 0.28, g + 0.03); abismo(s, 0.6)
    if u > 0:
        for i in range(16):                                      # areia fininha que sobe do pé
            a = i * 0.39; r = 0.10 + 0.55 * (1 - math.exp(-2.2 * u)); s.placa("brilho", p + A(r * math.cos(a), r * math.sin(a) * 0.7, 0.05 + 0.16 * (1 - math.exp(-2 * u)) * acaso("p", i)), 0.16 + 0.26 * u, cor="#B9BEF0", a=0.42 * max(0, 1 - u / 1.3))
        s.anel(p, 0.16 + 0.8 * u, 0.03, 0.7 * max(0, 1 - u / 0.8), "#BFE8FF", 30)
    q_ = s.vida("lant2", ex(("sem_graca", dict(palp=0.4))), "lant", 0, 0.2); s.obj("lant", lambda B: Y.lanterna(B, q_, s.T, 0.0), A(X0 + 1.7 + 0.5 * t, Y0 + 2.2, g + 1.9 + 0.05 * math.sin(3 * t)), giro(70), 0.30, luz=(0.6, 0.66, 0.92))


# ---------------------------------------------------------------- o navio
@cena
def d5(s):
    t = s.t; ve, si, ca = s.f("navio", "vela"), s.f("navio", "sinal"), s.f("navio", "casaco"); X0, Y0 = 1.5, -0.9; g = solo("mar_fundo", X0, Y0); s.acordado = t < si; w = vai(t, ca - 0.55, ca + 0.15); c0 = K(t, (0, (-3.3, -7.9, 1.40)), (ve, (-2.7, -7.2, 1.55)), (ca, (-2.4, -6.8, 1.65))); a0 = K(t, (0, (6.4, 3.6, 2.6)), (ve, (7.0, 4.0, 3.75)), (ca, (6.9, 4.0, 3.70))); s.cam(c0 + (A(-0.55, -5.0, 1.10) - c0) * w, a0 + (A(4.6, 1.9, 2.75) - a0) * w, 60, 0, 1.2); vira = vai(t, ca - 0.45, ca - 0.05); cv = rumo((X0, Y0), (-0.55, -5.0))
    s.ele((X0, Y0, g), 122 * (1 - vira) + cv * vira, ke(t, (0, ("pasmo", dict(pitch=6))), (ve, ("pasmo", dict(pitch=18, gy=0.6)), 0.2), (ca - 0.3, ("duvida", dict(pitch=-12, gy=-0.8)), 0.2), (ca + 0.35, ("susto", dict(pitch=2)), 0.15)), kb(t, (0, "solto"), (ca - 0.2, mv("barriga", (0.1, 0, 0.35)), 0.25)), kb(t, (0, "solto"), (ve, "olhamao", 0.3), (ca - 0.2, mv("barriga", (0.1, 0, 0.35)), 0.25)), chao=g, luz=(0.92, 0.96, 1.12)); abismo(s, 0.7); aguas_vivas(s, [((3.6, 2.2, 1.0), 0.34, "#FF8FE0", "#FFE3F8"), ((5.0, -1.0, 5.6), 0.30, "#6FE8FF", "#E0FCFF")])
    if t > si - 0.1:
        v = A(8.4, 3.1, 5.6); u = t - si + 0.1; s.brilho(v, 5.0, "#FFD75A", 0.40 * vai(u, 0, 0.4)); s.faiscas(v, 1.4, 14, None, "#FFE9A0", 0.42, 6, 60, 0.3, 0.9 * vai(u, 0, 0.3))
    if t > ca:
        s.faiscas(A(X0 - 0.2, Y0 - 0.40, g + 0.75), 0.35, 12, None, "#FFE9A0", 0.10, 7, 60, 0.1, 0.9)


# ---------------------------------------------------------------- debaixo d'água ninguém corre
@cena
def d6(s):
    t = s.t; co, te = s.f("corre", "corre"), s.f("corre", "tenta"); s.acordado = True; X0 = -1.35 + 0.30 * max(0, t - 0.45); Y0 = 0.9; g = solo("mar_fundo", X0, Y0); ab = mola((t - 0.10) / 0.34, 0.05) * (1 - 0.97 * pulso(t, te - 0.3, 0.26)); s.trav(((1.15, -5.9, 2.00), (0.15, 5.0, 2.20), 62), ((1.45, -5.3, 1.90), (0.35, 5.0, 2.15), 62)); olho_gigante(s, max(0, min(1, ab)), K(t, (0.5, 0.0), (0.8, -0.30), (s.d, -0.05)), -0.55, 0.32, min(1, max(0, ab))); L = 0.55 * max(0, t - 0.35); r = corrida(L * 1.0); w = vai(t, 0.35, 0.6)
    s.ele((X0, Y0, g + 0.10 * w + 0.10 * w * abs(math.sin(2.2 * t))), 20 + 62 * w, ke(t, (0, ("susto", dict(yaw=-70, abre=0.05))), (0.5, ("esforco", dict(yaw=-30, abre=0.12, treme=1.0)), 0.2)), mistura_b("bochecha", r["be"], w), mistura_b("bochecha", r["bd"], w), pernas=r["pernas"] if w > 0.5 else None, incl=(-14 * w, 0), piv=(0, 0, 1.45), chao=g, luz=(1.0, 0.94, 1.02)); abismo(s, 0.7)
    x = -4.2 + 2.05 * max(0, t - 0.6); e = s.vida("caracol", ke(t, (0, ("malandro", dict(yaw=-20)))), "caracol", 0, 0.2); s.obj("caracol", lambda B: Y.caracol(B, e, s.T), (x, -0.75, solo("mar_fundo", x, -0.75) + 0.02), giro(90), 0.50, luz=(0.95, 0.95, 1.08))
    for i in range(10):                                          # areia que ele levanta sem sair do lugar
        u = (t * 1.1 + acaso("a", i)) % 1; s.placa("bola", (X0 - 0.2 - 0.7 * u, Y0 - 0.1 + 0.3 * acaso("b", i), g + 0.05 + 0.35 * u), 0.10 + 0.25 * u, cor="#B9BEF0", a=0.30 * w * (1 - u))


# ---------------------------------------------------------------- a porta
def porta_aberta(s, ang, olho):
    """folha da porta aberta em graus e a vista de fora (o olho): 0 olhando, 1 de lado, 2 meio fechado, 3 fechado"""
    if ang > 0.5:
        s.placa(f"olho_porta{olho}", (0, -5.085, 1.315), 1.27, 2.58, M=giro(180), cor=(1.12, 1.12, 1.12)); s.placa("porta", A(-0.635, -5.07, 1.315) + giro(ang) @ A(0.635, 0, 0), 1.27, 2.58, M=giro(180 + ang), cor=(0.50, 0.52, 0.72))


def breu(s, f=0.42):
    """escritório com a luz apagada: só o azul do mar entrando"""
    s.kw["forca"] = (0.42 * f, 0.56 * f, 1.10 * f); s.luz = A(0.60, 0.68, 0.98); s.escuro(0.10, (10, 16, 60))


@cena
def d7(s):
    t = s.t; co, tr, ab, la = s.f("porta", "conta"), s.f("porta", "tres"), s.f("porta", "abre"), s.f("porta", "ele"); s.acordado = t > ab; breu(s, 0.80); s.trav(((0.85, -0.95, 1.70), (0.22, -5.0, 1.22), 56), ((0.70, -1.25, 1.66), (0.22, -5.0, 1.22), 55)); fe = 0.42; an = 92 * (1 - vai(t, fe - 0.22, fe)) if t < fe + 0.05 else 58 * mola((t - ab + 0.05) / 0.25, 0.1) * (t > ab - 0.05); pc = 3 if 0 < t - la - 0.55 < 0.16 else 2 if (0 < t - la - 0.47 < 0.32) else 1
    porta_aberta(s, an, pc if t > ab else 1); q = vai(t, fe + 0.05, fe + 0.35) * (1 - vai(t, ab - 0.30, ab - 0.05)); x = 0.95 - 0.60 * q; n = 0 if t < co else min(3, 1 + int((t - co - 0.18) / max(0.12, (tr - co - 0.10) / 2))); bat = pulso(t, fe - 0.02, 0.25)
    e = ke(t, (0, ("susto", dict(yaw=-20))), (fe + 0.05, ("medo", dict(pitch=4, treme=1.0)), 0.15), (co, ("medo", dict(gx=0.5, gy=0.2, yaw=10)), 0.2), (ab - 0.25, ("duvida", dict(yaw=-30)), 0.2), (ab + 0.25, ("susto", dict(yaw=-34, gx=-0.6)), 0.10), (la + 0.15, ("sem_graca", dict(yaw=6, gx=0.0, palp=0.35)), 0.25)); conta = ((0.62, -0.62, 0.10), (0.60, -0.95, 0.95), ("aponta", "paz", "aberta")[max(0, n - 1)] if n else "aberta", None, None); f1, f2 = vai(t, fe + 0.05, fe + 0.35), vai(t, ab - 0.30, ab - 0.02); x = -0.35 * (1 - f1) + 0.06 * f1 * (1 - f2) + 1.02 * f2; y = -4.05 * (1 - f1) - 4.55 * f1 * (1 - f2) - 4.50 * f2; gi = 40 * (1 - f1) + 178 * f1 * (1 - f2) + 128 * f2
    if t > la + 0.1:
        gi = 128 + 44 * vai(t, la + 0.1, la + 0.4)
    s.ele((x, y + 0.03 * bat, 0.02), gi, e, kb(t, (0, "estica"), (fe + 0.1, "coracao", 0.25), (ab - 0.3, "estica", 0.2), (la + 0.1, "solto", 0.3)), kb(t, (0, "estica"), (fe + 0.1, "solto", 0.25), (co - 0.1, conta, 0.2), (ab - 0.3, "guarda", 0.2), (la + 0.1, "ombros", 0.3)), chao=0.02)
    s.grito("bam", (0.1, -5.0, 2.0), t - fe, 0.62, 7, 0.5, 0.02, -0.06)
    if n and t < ab - 0.10:
        t1 = co + 0.18 + (n - 1) * max(0.12, (tr - co - 0.10) / 2); s.placa(f"n{n}", (x - 0.72, -4.4, 1.62), 0.62 * mola((t - (t1 if n > 1 else co)) / 0.16, 0.3), rot=5 * math.sin(6 * t))
    if an > 5:
        s.brilho((0, -4.6, 1.5), 4.2, "#FFA84A", 0.26 * min(1, an / 50))


SENHA_FIG = dict(w=0.42, h=0.52)


@cena
def d8(s):
    t = s.t; T_ = [s.f("toc", "toc", i) for i in range(3)]; qu = s.f("toc", "quem"); breu(s, 0.80); s.trav(((-1.15, -2.05, 1.00), (0.28, -5.0, 0.62), 54), ((-1.00, -2.30, 0.92), (0.28, -5.0, 0.56), 53)); b = sum(pulso(t, x, 0.14) for x in T_); u = K(t, (qu - 1.05, 0.0), (qu - 0.35, 1.0)); r = vai(t, qu + 0.35, s.d)
    s.ele((0.98 + 0.012 * math.sin(60 * t) * (b > 0), -4.45, 0.02 - 0.42), 196, ke(t, (0, ("medo", dict(yaw=10, treme=1.0))), (T_[0], ("susto", dict(yaw=26, treme=1.0, gx=0.4)), 0.06), (T_[2] + 0.3, ("medo", dict(yaw=22, gx=0.5)), 0.2), (qu - 0.6, ("duvida", dict(yaw=26, pitch=-14, gy=-0.8, gx=0.4)), 0.25)), kb(t, (0, "abraco"), (T_[0], "bochecha", 0.1)), kb(t, (0, "abraco"), (T_[0], "bochecha", 0.1)), pernas=tuple(dict(j=(sg * 0.42, -1.18, 2.62), p=(sg * 0.42, -1.42, 0.42 / KV), a=0) for sg in (-1, 1)), som=0.6, chao=0.02)
    for i, x in enumerate(T_):
        s.grito("toc", (0.15 - 0.25 * i, -5.05, 1.15 + 0.16 * i), t - x, 0.52, (-8, 6, -4)[i], 0.55, (-0.12, 0.0, 0.10)[i], -0.12)
    if u > 0:                                                    # a senha entra por baixo da porta, empurrada por uma pontinha roxa
        y = -5.30 + 0.80 * u; p = A(0.02, y, 0.045); s.placa("senha1", p, 0.40, 0.50, M=giro(-14) @ giro(0, -90, 0)); v = u * (1 - r)
        if v > 0.02:
            s.obj("pontinha", lambda B: Y.tentaculo(B, [(0.10, -5.75 + 0.45 * v, 0.05), (0.06, -5.35 + 0.45 * v, 0.07), (0.02 + 0.05 * math.sin(6 * t), -5.05 + 0.32 * v, 0.10)], (0.085, 0.07, 0.030), 0, 26), (0, 0, 0))


@cena
def d9(s):
    t = s.t; pr = s.f("proximo"); n = sum(t > x for x in (0.10, 0.30, 0.50)); breu(s, 0.80) if n < 3 else None
    if 0 < n < 3:
        f = 0.36 + 0.30 * n; s.kw["forca"] = (0.70 * f, 0.76 * f, 1.0 * f); s.luz = A(0.60, 0.68, 0.98) + (A(1, 0.97, 0.95) - A(0.60, 0.68, 0.98)) * n / 3
    s.trav(((-0.45, -1.75, 1.42), (0.42, -4.9, 1.02), 52), ((-0.30, -1.65, 1.46), (0.38, -4.9, 1.04), 52)); e = ke(t, (0, ("duvida", dict(pitch=-12, gy=-0.8))), (0.18, ("pasmo", dict(pitch=4, yaw=10)), 0.12), (pr + 0.05, ("susto", dict(yaw=-4, olho=1.32)), 0.08)); bd = kb(t, (0, "mostra"), (pr + 0.05, mv("mostra", (0.1, 0, 0.15)), 0.12)); a = s.ele((0.52, -4.30, 0.02), 176, e, kb(t, (0, "queixo"), (pr + 0.05, "bochecha", 0.12)), bd, chao=0.02); m = mao_mundo(a, 1, bd); s.placa("senha1", m + A(-0.04, 0.10, 0.14), 0.34, 0.42, rot=6); s.clarao(0.45 * pulso(t, 0.50, 0.22), (255, 244, 214))
