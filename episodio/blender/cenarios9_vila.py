"""Cenários de fora do EP09 completo: a vila de pescadores (de dia e no fim da tarde) e o píer no pôr do sol e em festa.

Quem grava a luz é blender/assar_cenario.py.   Medidas em metros; na vila o chão fica em z = 0 e o mar está do lado -Y.
"""
from kit8 import *
import cenarios9 as C9
import cenarios8_fora as F8
from cenarios9 import malha, torno, pedra, palmeira, guarda_sol, estrela_mar, concha, terreno, ruido

CEU_TARDE = ("#6D78E6", "#FFC58C", "#FF9A78", 0.46)                     # céu do fim da tarde: alto, meio, baixo, curva
SOL_TARDE = (0.40, -0.88, 0.25)                                        # de onde vem o sol baixinho (igual em todos os cenários da tarde)
PADARIA, FLORES, MURO, BANCO = (-8.6, 3.2), (-3.0, 2.2), (2.15, 3.5), (6.6, 2.6)      # pontos marcados da vila


def sol_tarde():
    B.set_world("#FFB9A6", 0.46); h = math.degrees(math.atan2(SOL_TARDE[0], -SOL_TARDE[1])); sun((90 - math.degrees(math.asin(SOL_TARDE[2])), 0, h), 3.4, "#FFB468", 1.6); sun((38, 0, 160), 0.35, "#8F8CFF", 40)


def tinge(cor, f, prefixo="fora_"):
    """passa as cores das coisas de longe para perto de outra cor (céu da tarde)"""
    k = B.hexrgb(cor); feitos = set()
    for o in bpy.data.objects:
        for s in o.material_slots if o.name.startswith(prefixo) else ():
            m = s.material
            if m and m.name not in feitos:
                feitos.add(m.name); e = m.node_tree.nodes["Principled BSDF"].inputs; c = e["Base Color"].default_value; n = tuple(c[i] * (1 - f) + k[i] * f for i in range(3)) + (1,); e["Base Color"].default_value = n; e["Emission Color"].default_value = n


def toldo(x, y, z, w, d, c1, c2, n=9):
    """toldo listrado com babado"""
    for i in range(n):
        q = x - w / 2 + w * (i + 0.5) / n; c = (c1, c2)[i % 2]; o = cx((q, y - d / 2, z), (w / n, d * 1.06, 0.045), c, 0.006); o.rotation_euler = (rad(20), 0, 0); cl((q, y - d * 1.0, z - 0.25), w / n / 2, 0.035, c, 0, 18, "Y"); cx((q, y - d * 1.0, z - 0.20), (w / n, 0.035, 0.10), c, 0)
    for s in (-1, 1):
        arco([(x + s * (w / 2 - 0.05), y, z + 0.02), (x + s * (w / 2 - 0.05), y - d * 0.96, z - 0.20)], 0.020, CREME)


def placa_loja(t, x, y, z, w, cor, letra="#FFFDF6", h=0.46, alt=0.27):
    cx((x, y, z), (w, 0.07, h), cor, 0.05, 3); cx((x, y - 0.03, z), (w - 0.10, 0.04, h - 0.10), cor, 0.03, 3); texto(t, (x, y - 0.062, z + 0.005), alt, letra, peso=0.045)


def balde(x, y, z, cor, k=1.0):
    torno([(0.135, 0), (0.175, 0.30), (0.190, 0.31), (0.165, 0.30), (0.150, 0.22)], (x, y, z), cor, 20, k=k)


def flores(x, y, z, k, cor, seed=1, n=9):
    """balde com um buquê"""
    g = random.Random(seed); balde(x, y, z, (TURQ, AZUL, CREME, LAR)[seed % 4], k)
    for i in range(n):
        a, r = i * 2.399, 0.17 * k * math.sqrt(i / n); X, Y, Z = x + r * math.cos(a) * 1.25, y + r * math.sin(a) * 1.25, z + (0.62 + 0.10 * g.random() - r * 0.6) * k; arco([(x + r * 0.5 * math.cos(a), y + r * 0.5 * math.sin(a), z + 0.25 * k), (X, Y, Z)], 0.012 * k, "#4C9C58", v=4); bl((X, Y, Z + 0.02), 0.046 * k, AMAR if cor != AMAR else LAR, n=10)
        for q in range(6):
            b = q * 1.0472; bl((X + 0.062 * k * math.cos(b), Y - 0.02 * k + 0.03 * k * math.sin(b), Z + 0.062 * k * math.sin(b)), 0.044 * k, cor, (1, 0.7, 1), 8)


def barco(x, y, z, ang, cor, cor2, k=1.0, tomba=0, vira=False):
    """barquinho de madeira colorido"""
    with Em((x, y, z), ang, k):
        t = []; n, m = 18, 7; L_, W, H = 1.65, 0.62, 0.55

        def S(u, v, s, f=0.0):
            b = (W + f) * (1 - abs(u) ** 2.6) ** 0.8 * math.sin(v * math.pi / 2) ** 0.7; return (u * (L_ + f), s * b, H * (0.28 * u * u + (1 - math.cos(v * math.pi / 2)) * (1 + 0.30 * u * u)) - f * 0.4)
        for s in (-1, 1):
            for f, c in ((0.0, cor2), (0.05, cor)):
                V = [S(-1 + 2 * i / n, j / m, s, f) for j in range(m + 1) for i in range(n + 1)]; F = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i)[::(1 if (s < 0) == (f > 0) else -1)] for j in range(m) for i in range(n)]; t.append(malha(V, F, c, "casco"))
            t.append(arco([S(-1 + 2 * i / n, 1.0, s, 0.03) for i in range(n + 1)], 0.040, CREME, v=8))
        t += [cx((q, 0, 0.42), (0.24, 1.02, 0.045), MAD, 0.01) for q in (-0.75, 0.05, 0.80)]
        for o in t:
            o.matrix_basis = Matrix.Rotation(rad(180 if vira else tomba), 4, "X") @ o.matrix_basis


def rede(x0, x1, y, z0, z1, cor="#E9D9B4"):
    """rede de pesca pendurada para secar"""
    n = max(3, int((x1 - x0) / 0.17)); m = max(3, int((z1 - z0) / 0.17)); P = lambda u, v: (x0 + (x1 - x0) * u, y + 0.10 * math.sin(u * 9) * (1 - v), z0 + (z1 - z0) * v - 0.20 * math.sin(math.pi * u) * (1 - 0.3 * v))
    for i in range(n + 1):
        arco([P(min(1, max(0, (i + q * 0.5 * (-1) ** j) / n)), j / m) for q in (1,) for j in range(m + 1)], 0.007, cor, v=4)
    for j in range(m + 1):
        arco([P(i / n, j / m) for i in range(n + 1)], 0.006 if j < m else 0.018, cor, v=4)
    [bl(P((i + 0.5) / 7, 1.0), 0.065, (VERM, "#FFFDF6")[i % 2], n=12) for i in range(7)]


def paes(x, y, z, w, d, n, seed=1):
    g = random.Random(seed)
    for i in range(n):
        a = i * 2.399; o = bl((x + w * (g.random() - 0.5), y + d * (g.random() - 0.5), z + 0.05 + 0.03 * (i % 3)), 0.085, ("#E2A24F", "#D08C3C", "#F0BC6C")[i % 3], (1.55, 0.9, 0.75), 14); o.rotation_euler = (0, 0, a)


def mar_longe(tarde):
    """mar, ilhas e barquinhos de longe (cor chapada)"""
    f = "#B65E93" if tarde else "#35B9DC"; cx((0, -112, -1.45), (420, 200, 0.02), f, 0, nome="fora_mar", emit=1.0)
    for i in range(46):
        g = random.Random(i); y = -15 - 0.9 * i - 0.02 * i * i; w = 1.6 + 0.07 * i; cx((g.uniform(-26, 26) * (1 + i * 0.03), y, -1.43 + 0.0005 * i), (g.uniform(2.0, 6.0) * w * 0.45, 0.10 + 0.010 * i, 0.01), ("#FFC79A" if i % 3 else "#FFE3B0") if tarde else ("#7FDCF0" if i % 3 else "#E9FCFF"), 0, nome="fora_onda", emit=1.0)
    for x, y, r in ((-64, -86, 9), (-52, -92, 6), (58, -98, 10)):
        bl((x, y, -r * 0.45 - 1.4), r, "#7A5AA8" if tarde else "#7FC79A", (1.6, 1, 0.9), 24, "fora_ilha", emit=1.0)
    for x, y, k, c in ((-17, -44, 1.0, VERM), (12, -58, 1.2, "#FFFDF6"), (30, -40, 0.9, AMAR)):   # veleiros
        prisma([(x - 1.5 * k, -1.35), (x + 1.5 * k, -1.35), (x + 1.9 * k, -0.75), (x - 1.8 * k, -0.75)], y, y + 0.1, "#5B4F8C" if tarde else MAD2, "fora_barco", emit=1.0); prisma([(x + 0.05 * k, -0.6), (x + 1.5 * k, -0.6), (x + 0.05 * k, 3.0 * k)], y, y + 0.1, c, "fora_vela", emit=1.0); prisma([(x - 0.10 * k, -0.6), (x - 1.1 * k, -0.6), (x - 0.10 * k, 2.4 * k)], y, y + 0.1, "#FFE9C8", "fora_vela", emit=1.0)


def vila(tarde=False):
    """rua da vila: casinhas coloridas de um lado, mureta e mar do outro"""
    LEVE[0] = True; g = random.Random(11); X0, X1 = -21.0, 21.0
    # chão de pedra portuguesa: pedras arredondadas em tons de areia
    cx((0, -0.6, -0.06), (X1 - X0 + 14, 10.4, 0.06), "#C9A98C", 0); nx, ny = 62, 14
    for i in range(nx):
        for j in range(ny):
            w, h = (X1 - X0 + 8) / nx, 9.2 / ny; x, y = X0 - 4 + w * (i + 0.5 + 0.5 * (j % 2)), -4.9 + h * (j + 0.5); cx((x + g.uniform(-0.02, 0.02), y + g.uniform(-0.02, 0.02), -0.035 + g.uniform(0, 0.006)), (w - g.uniform(0.03, 0.06), h - g.uniform(0.03, 0.06), 0.07), ("#F0D7B4", "#E6C9A4", "#F7E2C3", "#DDBB98", "#F2CFAE")[(i * 7 + j * 5 + (i * j) % 4) % 5], 0.03, 1)
    # casas
    V = lambda *k: list(k); CA = F8.casa; T = tarde
    CA(-18.6, 4.4, "#7FD0C4", "#5BB5A8", "#F0653F", "#DD5531", T, y=4.2, h=3.0, janelas=V((-20.0, 1.55, 0.85, 1.05, True, "#FFFDF6", True), (-17.1, 1.55, 0.85, 1.05, True, "#FFFDF6", True)), px=-18.55, porta_cor=VERM)
    CA(-13.7, 4.6, "#FF9E8C", "#F07A68", "#5B7FD0", "#4A6EC0", T, y=4.2, h=4.7, alto=1.5, frente=True, janelas=V((-15.0, 1.55, 0.85, 1.05, True, "#FFFDF6", True), (-12.4, 1.55, 0.85, 1.05, False, "#FFFDF6", True), (-14.9, 3.75, 0.80, 0.95, True, TURQ, True), (-12.5, 3.75, 0.80, 0.95, True, TURQ, True)), px=-13.7, porta_cor=TURQ)
    CA(-8.6, 4.9, "#FFE08A", "#F5C75C", "#E8604F", "#D8503F", T, y=4.2, h=4.5, alto=1.5, janelas=V((-10.1, 3.98, 0.80, 0.80, True, VERM, False), (-7.1, 3.98, 0.80, 0.80, True, VERM, False)), px=-10.35, porta_cor="#8A5632")
    CA(-3.4, 4.6, "#B79AF0", "#9A7BE0", "#FFC94A", "#F0B030", T, y=4.2, h=3.0, frente=True, alto=1.8, janelas=V((-4.75, 1.55, 0.85, 1.05, True, "#FFFDF6", False), (-1.95, 1.55, 0.85, 1.05, True, "#FFFDF6", False)), px=-3.35, porta_cor=ROSA)
    CA(7.0, 4.8, "#8FC8FF", "#6AAEF0", "#F08A3C", "#E07A2C", T, y=4.2, h=4.6, alto=1.6, frente=True, janelas=V((5.55, 1.55, 0.85, 1.05, True, AMAR, True), (8.45, 1.55, 0.85, 1.05, True, AMAR, True), (5.75, 3.75, 0.80, 0.95, False, AMAR, True), (8.25, 3.75, 0.80, 0.95, True, AMAR, True)), px=7.0, porta_cor=VERM)
    CA(12.1, 4.6, "#FFC4CF", "#F7A0B2", "#3FA596", "#35958A", T, y=4.2, h=3.1, janelas=V((10.7, 1.55, 0.85, 1.05, True, TURQ, True), (13.5, 1.55, 0.85, 1.05, True, TURQ, True)), px=12.1, porta_cor=AMAR, chamine=True)
    CA(17.4, 5.0, "#FFFDF0", "#5CB8E8", "#5B7FD0", "#4A6EC0", T, y=4.2, h=4.5, alto=1.6, frente=True, janelas=V((15.9, 1.55, 0.85, 1.05, True, "#3E8FD0", True), (18.9, 1.55, 0.85, 1.05, True, "#3E8FD0", True), (16.1, 3.75, 0.80, 0.95, True, "#3E8FD0", True), (18.7, 3.75, 0.80, 0.95, True, "#3E8FD0", True)), px=17.4, porta_cor="#3E8FD0")
    # padaria: vitrine, toldo, cestos e mesinha
    toldo(-8.0, 4.15, 2.62, 3.5, 1.05, VERM, "#FFFDF6", 9); placa_loja("PADARIA", -8.0, 4.06, 3.10, 2.7, "#8A5632", "#FFE9A8"); cx((-7.75, 4.13, 1.50), (2.5, 0.10, 1.35), CREME, 0.02); cx((-7.75, 4.09, 1.50), (2.3, 0.06, 1.18), "#FFD58A" if T else "#BFE6F5", 0, emit=0.75 if T else 0.18)
    for k, z in enumerate((1.02, 1.52)):
        cx((-7.75, 4.02, z), (2.26, 0.20, 0.04), MAD, 0.005); paes(-7.75, 4.00, z + 0.02, 2.0, 0.08, 14, k + 1)
    cx((-7.75, 3.88, 0.42), (2.7, 0.44, 0.84), MAD2, 0.03); cx((-7.75, 3.86, 0.86), (2.8, 0.56, 0.06), MAD, 0.02); [paes(-8.6 + 0.85 * i, 3.80, 0.90, 0.50, 0.26, 9, i + 5) for i in range(3)]; [torno([(0.24, 0), (0.34, 0.10), (0.36, 0.12), (0.30, 0.10), (0.02, 0.03)], (-8.6 + 0.85 * i, 3.80, 0.88), "#C98A4A", 20) for i in range(3)]
    # banca de flores
    X, Y = FLORES; cx((X, Y + 0.55, 0.40), (2.3, 0.70, 0.80), "#FFFDF6", 0.03); [cx((X - 1.0 + 0.4 * i, Y + 0.19, 0.40), (0.20, 0.03, 0.74), ROSA, 0.01) for i in range(6)]; cx((X, Y + 0.55, 0.82), (2.5, 0.84, 0.06), ROSA, 0.02); [cl((X + s * 1.16, Y + 0.85, 1.2), 0.035, 2.4, "#FFFDF6", 0.005, 12) for s in (-1, 1)]; [cl((X + s * 1.16, Y + 0.10, 1.15), 0.035, 2.3, "#FFFDF6", 0.005, 12) for s in (-1, 1)]; toldo(X, Y + 0.95, 2.42, 2.7, 1.15, ROSA, "#FFFDF6", 9); placa_loja("FLORES", X, Y - 0.22, 2.12, 1.5, "#4C9C58", "#FFFDF6", 0.36, 0.21)
    for i, c in enumerate((VERM, AMAR, ROSA, "#FFFDF6", ROXO)):
        flores(X - 0.92 + 0.46 * i, Y + 0.55, 0.85, 0.72, c, i + 1, 8)
    for i, (dx, dy, c) in enumerate(((-1.60, 0.10, LAR), (-1.95, 0.55, ROSA), (1.62, 0.05, VERM), (2.0, 0.50, AMAR), (-1.75, -0.35, "#FFFDF6"))):
        flores(X + dx, Y + dy, 0.0, 1.0, c, i + 7, 10)
    # muro branco do gato, com trepadeira cor-de-rosa
    X, Y = MURO; cx((X, Y, 0.75), (5.0, 0.34, 1.50), "#FFFDF6", 0.03); cx((X, Y - 0.01, 1.54), (5.2, 0.48, 0.10), "#F08A5C", 0.03); cx((X, Y - 0.02, 0.16), (5.02, 0.36, 0.32), "#5CB8E8", 0.01)
    for i in range(54):
        a = g.random(); x = X + 0.6 + 1.9 * a + g.uniform(-0.25, 0.25); z = 1.62 + 0.28 * math.sin(a * 3) - 1.0 * g.random() ** 2 * a; bl((x, Y - 0.16 - 0.10 * g.random(), z), g.uniform(0.09, 0.17), ("#4C9C58", "#5DAE63", "#E8408A", "#FF5FA0", "#E8408A")[i % 5], (1, 0.7, 1), 9)
    quadro("x", Y - 0.17, X - 1.45, 0.95, 0.62, 0.62, CREME, "#5CB8E8", -1, "estrela", AMAR); boia = lambda x, y, z, r: [arco([(x + r * math.cos(q * 0.2618 + 0.137 * w), y, z + r * math.sin(q * 0.2618 + 0.137 * w)) for w in (0, 1, 2)], r * 0.27, VERM if (q // 3) % 2 else "#FFFDF6", v=10) for q in range(24)]; boia(X - 0.55, Y - 0.24, 0.95, 0.25)
    # postes, bandeirinhas de um lado para o outro, vasos e bancos
    for x in (-15.9, -5.95, 4.35, 14.7):
        F8.poste(x, -3.9, 3.5, T); bandeirinhas((x, -3.9, 3.42), (x + 1.2, 4.1, 3.9), 18, 0.55, 0.19, int(x)); bandeirinhas((x + 1.2, 4.1, 3.9), (x + 10.1, -3.9, 3.42), 26, 0.7, 0.19, int(x) + 3) if x < 14 else None
    for x, y, k, c, t in ((-16.4, 3.7, 1.0, TURQ, 2), (-11.4, 3.7, 0.95, VERM, 1), (-5.75, 3.8, 1.05, AMAR, 2), (5.0, 3.6, 0.9, VERDE, 1), (8.9, 3.7, 1.0, ROSA, 2), (14.5, 3.7, 1.05, LAR, 2), (10.0, 3.7, 0.85, AZUL, 0)):
        planta(x, y, 0, k, c, t, int(x * 3))
    banco(*BANCO[:1], 3.35, 0, MAD); banco(-12.4, -4.1, 180, MAD); banco(9.6, -4.1, 180, MAD)
    # coisas de pescador: rede, barris, caixotes, boias, âncora e barcos
    [cl((x, 3.75, 1.25), 0.05, 2.5, MAD3, 0.01, 12) for x in (11.0, 13.2)] if False else None; [cl((x, -4.35, 1.05), 0.05, 2.1, MAD3, 0.01, 12) for x in (-1.9, 0.9)]; rede(-1.9, 0.9, -4.35, 0.55, 2.0)
    for x, y, c in ((9.85, 3.45, "#C98A4A"), (10.35, 3.75, "#B9713C"), (-20.8, 3.6, "#C98A4A")):
        torno([(0.27, 0), (0.35, 0.28), (0.36, 0.52), (0.28, 0.86)], (x, y, 0), c, 20); [cl((x, y, z), r, 0.06, "#6A6488", 0, 20) for z, r in ((0.20, 0.345), (0.66, 0.345))]
    for x, y, z, a in ((3.75, -4.2, 0.22, 8), (4.3, -4.25, 0.22, -12), (4.0, -4.22, 0.66, 20), (-9.2, -4.3, 0.22, 5)):
        with Em((x, y, z), a):
            cx((0, 0, 0), (0.50, 0.40, 0.40), "#D9A05C", 0.01); [cx((0, -0.21, q), (0.52, 0.02, 0.09), "#EDB878", 0.005) for q in (-0.13, 0, 0.13)]
    # mureta e praia do lado do mar
    for i in range(14):
        x = -26 + 4.0 * i
        if i not in (4, 9):
            cx((x, -5.15, 0.28), (3.98, 0.36, 0.56), "#FFFDF6", 0.02); cx((x, -5.15, 0.60), (4.0, 0.50, 0.09), "#F08A5C", 0.03); cx((x, -4.965, 0.12), (3.98, 0.02, 0.24), "#5CB8E8", 0)
    terreno(lambda x, y: -0.35 + 0.075 * (y + 5.2) * (1 if y < -5.2 else 0) + 0.05 * ruido(x, y, 0, 0.5), -34, 34, -19, -5.2, 0.8, ("#FFE7B8", "#FBD89B"), lambda x, y, z: -1.15 - z)
    barco(-6.6, -8.2, -0.42, 14, VERM, "#FFC9A0", 1.15, 9); barco(5.0, -8.8, -0.45, -10, TURQ, "#BFF0E6", 1.1, -8); barco(12.6, -7.6, -0.05, 24, AZUL, "#CFE6FF", 1.05, vira=True); barco(-15.5, -9.0, -0.5, -20, AMAR, "#FFF1C0", 1.1, 7)
    for x, y, h, a, q in ((-11.0, -7.4, 5.4, -100, 1.2), (1.8, -7.6, 5.8, -60, 1.1), (9.6, -9.8, 5.2, -120, 1.3), (18.6, -7.8, 6.0, -80, 1.2), (-20.5, -7.6, 5.6, -110, 1.0)):
        palmeira(x, y, -0.55, h, a, q, int(x * 2) + 60)
    guarda_sol(-2.0, -10.2, -0.75, 2.1, 1.2, AMAR, "#FFFDF6", 10, 30); guarda_sol(8.0, -11.0, -0.8, 2.1, 1.2, ROXO, "#FFD9F0", 12, 160)
    # fim da rua: escadinha com casinhas no morro (longe) dos dois lados
    for s in (-1, 1):
        for i in range(7):
            cx((s * (22.2 + 0.55 * i), 1.0, 0.10 + 0.20 * i), (0.60, 6.6, 0.24), ("#F0D7B4", "#E6C9A4")[i % 2], 0.02)
        mz = lambda x, y: -6 + 16 * max(0.0, 1 - ((abs(x) - 46) / 21) ** 2 - ((y - 5) / 25) ** 2) ** 0.5; o = bl((s * 46, 5, -6), 1.0, "#7CC47C", (21, 25, 16), 40); q = random.Random(3 + s)
        for i in range(30):
            x, y = s * (27.6 + 2.7 * (i % 5) + q.uniform(-0.4, 0.4)), -8.5 + 5.0 * (i // 5) + 1.6 * (i % 2) + q.uniform(-0.5, 0.5); z = mz(x, y) + 0.75; c = ("#FF9E8C", "#FFE08A", "#7FD0C4", "#B79AF0", "#8FC8FF", "#FFC4CF", "#FFFDF0")[(i * 5 + (s > 0)) % 7]; cx((x, y, z - 0.6), (2.2, 2.2, 3.4), c, 0.03); prisma([(x - 1.35, z + 1.08), (x + 1.35, z + 1.08), (x, z + 1.95)], y - 1.3, y + 1.3, ("#E8604F", "#5B7FD0", "#F08A3C")[i % 3]); [cx((x - s * 1.11, y + w, z + 0.25), (0.05, 0.50, 0.60), "#FFE1A0" if T else "#BFE6F5", 0, emit=0.8 if T else 0.15) for w in (-0.5, 0.5)]; [cx((x + w, y - 1.11, z + 0.25), (0.50, 0.05, 0.60), "#FFE1A0" if T else "#BFE6F5", 0, emit=0.8 if T else 0.15) for w in (-0.5, 0.5)]
            if i % 3 == 0:
                bl((x + s * 0.6, y + 2.3, mz(x, y + 2.3) + 0.7), 1.0, ("#5DAE63", "#74C274")[i % 2], (1, 1, 1.15), 14)
    for i in range(9):                                               # morros atrás das casas
        a = rad(20 + i * 17.5); bl((62 * math.cos(a), 6 + 62 * math.sin(a), -6), (15, 20, 14, 18, 22, 15, 19, 16, 18)[i], ("#8CCB7E", "#79BF74", "#9AD68E")[i % 3], (1.25, 1, 0.82), 26, "fora_morro", emit=1.0)
    q = random.Random(19)
    for i in range(14):
        a = i * 0.4488 + q.uniform(-0.1, 0.1); d = q.uniform(64, 80); k = q.uniform(1.9, 3.3); Z = q.uniform(13, 28)
        with Em((d * math.cos(a), d * math.sin(a), Z), math.degrees(a) - 90):
            [bl((dx * k, 0, dz * k), r * k, "#FFFFFF", (1, 0.4, 0.8), 18, "fora_nuvem", emit=1.0) for dx, dz, r in ((-1.5, -0.1, 0.72), (-0.55, 0.28, 1.05), (0.55, 0.12, 0.90), (1.45, -0.12, 0.62))]
    if T:
        tinge("#9A6AA8", 0.42, "fora_morro"); tinge("#FFB59A", 0.62, "fora_nuvem")
    mar_longe(T)
    if T:
        sol_tarde(); [point((x, 3.6, 1.95), 20, "#FFC878", 0.10) for x in (-17.7, -12.8, -9.5, -2.5, 7.86, 12.96, 18.26)]; area((-7.75, 3.5, 2.2), (30, 0, 0), 1.6, 26, "#FFC98A"); return dict(ceu=CEU_TARDE, sala=((-30, -20, -9), (30, 18, 14)), perto=0.05, longe=320.0, bloco=2.2, sol=SOL_TARDE, corta=None, nevoa=((1.0, 0.78, 0.66, 0.30), (24, 90, 0, 0)))
    B.set_world("#C6E4FF", 0.62); sun((47, 0, -38), 3.1, "#FFF0D2", 1.2); return dict(ceu=("#3FA9F0", "#D8F4FF", "#BFEAF2", 0.52), sala=((-30, -20, -9), (30, 18, 14)), perto=0.05, longe=320.0, bloco=2.2, sol=(-0.45, -0.52, 0.72), corta=None, nevoa=((0.75, 0.93, 1.0, 0.22), (26, 90, 0, 0)))


# ---------------------------------------------------------------- o píer em outras horas
def pier_tarde():
    i = C9.pier(); [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.type == "LIGHT"]; tinge("#9A6AA8", 0.45, "fora_morro"); tinge("#7A5AA8", 0.65, "fora_ilha"); tinge("#FFB59A", 0.62, "fora_nuvem"); sol_tarde(); area((0, -2, -0.4), (180, 0, 0), 9, 46, "#FF9C7A"); point((-1.12, C9.PIER_Y + 0.24, C9.PIER_Z + 1.70), 22, "#FFD08A", 0.08); i.update(ceu=CEU_TARDE, sol=SOL_TARDE, nevoa=((1.0, 0.78, 0.66, 0.26), (28, 100, 0, 0))); return i


BALCAO9 = (3.05, -1.7)                                                 # balcão novo dos Achados e Perdidos, ao lado do píer


def pier_festa():
    """dias depois: a placa mudou e o balcão dos Achados e Perdidos fica no píer"""
    i = C9.pier(placa="PODE\nPULAR!", borda=VERDE, tinta="#3E9C5C"); X, Y = BALCAO9; Z = C9.PIER_Z
    for k in range(17):                                              # plataforma ao lado do píer
        cx((X - 0.05, Y - 2.2 + 0.275 * k, Z - 0.036), (3.3, 0.255, 0.07), ("#E2A968", "#D59A59", "#EDB878", "#CC8F50")[(k * 7 + k // 3) % 4], 0.014, 2)
    [cl((X + sx * 1.45, Y + sy * 1.9, Z - 1.4), 0.10, 2.9, "#A86B38", 0.02, 16) for sx in (-1, 1) for sy in (-1, 1)]; [cx((X, Y + q, Z - 0.16), (3.2, 0.14, 0.18), MAD2, 0.02) for q in (-1.9, 0, 1.9)]
    cx((X + 0.15, Y + 1.1, Z + 0.50), (2.5, 0.62, 1.0), "#7E63C4", 0.03); [cx((X - 0.95 + 0.44 * k, Y + 0.78, Z + 0.50), (0.24, 0.03, 0.86), "#9A7BE0", 0.02) for k in range(6)]; cx((X + 0.15, Y + 1.08, Z + 1.03), (2.7, 0.80, 0.07), "#FFFDF6", 0.02); [cl((X + 0.15 + s * 1.28, Y + 1.32, Z + 1.35), 0.045, 2.7, "#FFFDF6", 0.01, 14) for s in (-1, 1)]; toldo(X + 0.15, Y + 1.62, Z + 2.62, 2.9, 1.2, ROXO, "#FFFDF6", 9); placa_loja("ACHADOS E PERDIDOS", X + 0.15, Y + 0.42, Z + 2.96, 3.1, "#FFC94A", "#5A3FA0", 0.46, 0.215)
    cx((X + 0.15, Y + 1.98, Z + 1.35), (2.5, 0.30, 0.05), MAD, 0.01); cx((X + 0.15, Y + 1.98, Z + 1.85), (2.5, 0.30, 0.05), MAD, 0.01); import cenarios9_fundo as CF; [CF.coisa((X - 0.85 + 0.36 * k, Y + 1.94, Z + (1.38 if k % 2 else 1.88)), k * 3 + 1, 0.85) for k in range(7)]
    bandeirinhas((X - 1.13, Y + 0.6, Z + 2.5), (-1.33, C9.PIER_Y + 0.25, Z + 1.55), 18, 0.45, 0.17, 2); bandeirinhas((X + 1.43, Y + 0.6, Z + 2.5), (1.33, 4.4, Z + 1.55), 22, 0.45, 0.17, 5); return i


VILA = dict(vila=lambda: vila(False), vila_tarde=lambda: vila(True), mar_pier_tarde=pier_tarde, mar_pier_festa=pier_festa)
