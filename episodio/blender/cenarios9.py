"""Cenários de mar do EP09: o píer na praia, o recife de coral e o fundo escuro com o navio.

O mar mesmo (ondas, luz que dança, bolhas) não fica aqui: é desenhado quadro a quadro por blender/mar9.py.
Quem grava a luz é blender/assar_cenario.py.   Medidas em metros; no píer a água fica em z = 0; no recife, a água acaba em z = ALTO.
"""
from kit8 import *
from mathutils import noise
from cenarios9_info import ALTO, OLHO

PIER_Y, PIER_Z = -5.0, 0.95                                             # ponta e altura do píer


# ---------------------------------------------------------------- formas novas
def malha(V, F, cor, nome="p", liso=True, emit=0.0, cores=None, indice=None):
    me = bpy.data.meshes.new(nome); me.from_pydata([tuple(map(float, v)) for v in V], [], [tuple(f) for f in F]); o = bpy.data.objects.new(nome, me); link(o)
    for c in cores or (cor,):
        me.materials.append(mat(c, 0.75, emit))
    if indice is not None:
        me.polygons.foreach_set("material_index", list(map(int, indice)))
    me.polygons.foreach_set("use_smooth", [liso] * len(me.polygons)); me.update(); return o


def ruido(x, y, z=0.0, k=1.0, s=0.0):
    return noise.noise(Vector((x * k + s * 17.3, y * k - s * 9.1, z * k + s * 5.7)))


def recorta(V, F, s):
    """corta os triângulos onde s = 0, para a divisa entre duas cores sair lisa; devolve pontos, triângulos e a cor de cada um"""
    V = [tuple(v) for v in V]; N, O, I = {}, [], []

    def meio(a, b):
        a, b = min(a, b), max(a, b)
        if (a, b) not in N:
            t = min(0.97, max(0.03, s[a] / (s[a] - s[b]))); N[a, b] = len(V); V.append(tuple(x + (y - x) * t for x, y in zip(V[a], V[b])))
        return N[a, b]
    for f in F:
        p = [s[i] > 0 for i in f]
        if all(p) or not any(p):
            O.append(tuple(f)); I.append(int(p[0])); continue
        k = p.index(sum(p) == 1); a, b, c = f[k], f[(k + 1) % 3], f[(k + 2) % 3]; u, v = meio(a, b), meio(a, c); O += [(a, u, v), (u, b, c), (u, c, v)]; I += [int(p[k]), 1 - int(p[k]), 1 - int(p[k])]
    return V, O, I


def terreno(f, x0, x1, y0, y1, passo, cores, qual=None):
    """chão com morrinhos: z = f(x, y); onde qual(x, y, z) > 0 vale a segunda cor"""
    nx, ny = int((x1 - x0) / passo), int((y1 - y0) / passo); X = [x0 + (x1 - x0) * i / nx for i in range(nx + 1)]; Y = [y0 + (y1 - y0) * j / ny for j in range(ny + 1)]; V = [(x, y, f(x, y)) for y in Y for x in X]; w = nx + 1; F = [t for j in range(ny) for i in range(nx) for a in (j * w + i,) for t in ((a, a + 1, a + w + 1), (a, a + w + 1, a + w))]; V, F, I = recorta(V, F, [qual(*v) for v in V]) if qual else (V, F, None)
    return malha(V, F, None, "chao", True, 0.0, cores, I)


def torno(perfil, c, cor, n=22, giro_=None, k=1.0, **kw):
    """peça de torno: perfil = [(raio, altura), ...]"""
    V, F = [], []; m = len(perfil)
    for r, z in perfil:
        V += [(r * math.cos(6.28318 * i / n), r * math.sin(6.28318 * i / n), z) for i in range(n)]
    for j in range(m - 1):
        F += [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for i in range(n)]
    V += [(0, 0, perfil[0][1]), (0, 0, perfil[-1][1])]; F += [(len(V) - 2, (i + 1) % n, i) for i in range(n)] + [(len(V) - 1, (m - 1) * n + i, (m - 1) * n + (i + 1) % n) for i in range(n)]
    o = malha(V, F, cor, **kw); o.location = c; o.scale = (k,) * 3
    if giro_:
        o.rotation_euler = tuple(map(rad, giro_))
    return o


def pedra(x, y, z, r, esc=(1, 1, 0.8), cor="#8C86B8", topo=None, seed=1, n=3, bruto=0.30, ang=0.0):
    """pedra arredondada; topo = cor do musgo em cima"""
    me = bpy.data.meshes.new("pedra"); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=n, radius=1.0)
    for v in bm.verts:
        p = v.co; q = 1 + bruto * noise.noise(p * 1.15 + Vector((seed * 3.1, seed * 1.7, 0))) + bruto * 0.45 * noise.noise(p * 2.7 + Vector((0, seed * 2.3, seed))); v.co = Vector((p.x * esc[0], p.y * esc[1], p.z * esc[2])) * q * r
    bm.normal_update(); V, F = [tuple(v.co) for v in bm.verts], [tuple(v.index for v in f.verts) for f in bm.faces]; s = [v.normal.z - 0.58 - 0.30 * noise.noise(v.co * 1.5 / r + Vector((seed, 0, 0))) for v in bm.verts]; bm.free(); V, F, I = recorta(V, F, s) if topo else (V, F, None); o = malha(V, F, None, "pedra", True, 0.0, (cor, topo or cor), I)
    o.location = (x, y, z); o.rotation_euler = (0, 0, rad(ang)); return o


# ---------------------------------------------------------------- vida do recife
def galho(x, y, z, k, cor, seed=1, n=5, nivel=2, abre=0.55, ponta=None):
    """coral de galhinhos, com as pontas redondas"""
    g = random.Random(seed)

    def ramo(p, d, L, r, nv):
        q = p + d * L; m = (p + q) / 2 + Vector((g.uniform(-1, 1), g.uniform(-1, 1), 0)) * L * 0.10; arco([tuple(p), tuple(m), tuple(q)], r, cor, v=8); bl(tuple(q), r * 1.18, (ponta or cor) if not nv else cor, n=10)
        for i in range((2 + (g.random() > 0.5)) if nv else 0):
            a = g.uniform(0, 6.28); e = (d + Vector((math.cos(a), math.sin(a), 0.30)) * g.uniform(0.55, 0.90)).normalized(); ramo(q - d * L * g.uniform(0, 0.30), e, L * g.uniform(0.62, 0.82), r * 0.80, nv - 1)
    for i in range(n):
        a = i * 6.28318 / n + g.uniform(-0.3, 0.3); ramo(Vector((x, y, z - 0.05)), Vector((math.cos(a) * abre, math.sin(a) * abre, 1)).normalized(), 0.36 * k * g.uniform(0.8, 1.2), 0.062 * k, nivel)


def leque(x, y, z, k, cor, seed=1, ang=0.0, nivel=4):
    """coral em leque, chato, cheio de raminhos"""
    g = random.Random(seed); c, s = math.cos(rad(ang)), math.sin(rad(ang)); L3 = lambda u, v: (x + u * c, y + u * s, z + v)

    def ramo(u, v, a, L, r, nv):
        u2, v2 = u + math.sin(a) * L, v + math.cos(a) * L; arco([L3(u, v), L3((u + u2) / 2 + 0.03 * L, (v + v2) / 2), L3(u2, v2)], r, cor, v=8); bl(L3(u2, v2), r * 1.15, cor, n=10)
        for d in ((-0.42, 0.08, 0.46) if nv > 2 else (-0.34, 0.34)) if nv else ():
            ramo(u2, v2, a + d + g.uniform(-0.10, 0.10), L * g.uniform(0.66, 0.82), r * 0.74, nv - 1)
    ramo(0, -0.08, g.uniform(-0.1, 0.1), 0.42 * k, 0.060 * k, nivel)


def esponja(x, y, z, k, cor, seed=1, n=6):
    """esponja de tubos, com a boca aberta"""
    g = random.Random(seed)
    for i in range(n):
        a, d = i * 2.399, 0.20 * k * math.sqrt(i); h = k * g.uniform(0.55, 1.15) * (1 - 0.06 * i); r = 0.125 * k * g.uniform(0.85, 1.15); torno([(r * 0.70, -0.1), (r * 0.80, h * 0.25), (r * 0.95, h * 0.70), (r * 1.18, h * 0.96), (r * 1.10, h * 1.02), (r * 0.80, h * 0.99), (r * 0.62, h * 0.80), (r * 0.55, h * 0.55)], (x + d * math.cos(a), y + d * math.sin(a), z), cor, 18, (g.uniform(-9, 9), g.uniform(-9, 9), 0))


def cerebro(x, y, z, r, cor, seed=1, esc=(1, 1, 0.82)):
    """coral-cérebro: bola cheia de voltinhas"""
    me = bpy.data.meshes.new("cer"); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=5 if r > 0.45 else 4, radius=1.0)
    for v in bm.verts:
        p = v.co.copy(); w = math.sin(9.0 * p.x + 5.5 * noise.noise(p * 1.9 + Vector((seed, 0, 0)))) + math.sin(8.5 * p.y + 5.5 * noise.noise(p * 2.0 + Vector((0, seed, 3)))) ; v.co = Vector((p.x * esc[0], p.y * esc[1], p.z * esc[2])) * r * (1 + 0.040 * math.tanh(2.6 * w))
    bm.to_mesh(me); bm.free(); o = bpy.data.objects.new("cer", me); link(o); me.materials.append(mat(cor)); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); o.location = (x, y, z + r * 0.35); return o


def coral_mesa(x, y, z, k, cor, seed=1, n=3):
    g = random.Random(seed); arco([(x, y, z - 0.1), (x + 0.05 * k, y, z + 0.55 * k), (x, y, z + 0.95 * k)], 0.12 * k, cor, v=10)
    for i in range(n):
        a = i * 2.2 + g.uniform(0, 1); r = (0.85 - 0.18 * i) * k; h = z + (0.42 + 0.30 * i) * k; o = torno([(0.02, -0.10 * k), (r * 0.45, -0.07 * k), (r * 0.92, 0.02 * k), (r, 0.055 * k), (r * 0.94, 0.075 * k), (r * 0.5, 0.045 * k), (0.02, 0.035 * k)], (x + 0.22 * k * math.cos(a), y + 0.22 * k * math.sin(a), h), cor, 30, (g.uniform(-7, 7), g.uniform(-7, 7), 0)); o.scale = (1, g.uniform(0.75, 0.95), 1)


def anemona(x, y, z, k, cor, ponta, seed=1, n=34):
    g = random.Random(seed); torno([(0.20 * k, -0.05), (0.17 * k, 0.10 * k), (0.24 * k, 0.20 * k), (0.02, 0.22 * k)], (x, y, z), cor, 22)
    for i in range(n):
        a = i * 2.399; q = 0.22 * k * math.sqrt((i + 0.5) / n); L = k * g.uniform(0.26, 0.40); d = 0.75 * q / (0.22 * k); w = g.uniform(-0.05, 0.05) * k; P = [(x + math.cos(a) * (q + d * L * t * (0.6 + 0.5 * t)) + w * t * t, y + math.sin(a) * (q + d * L * t * (0.6 + 0.5 * t)) - w * t * t, z + 0.18 * k + L * (t - 0.28 * t * t)) for t in (0, 0.35, 0.7, 1.0)]; arco(P, 0.026 * k, cor, v=8); bl(P[-1], 0.042 * k, ponta, n=10)


def estrela_mar(x, y, z, r, cor, ang=0.0, inc=(0, 0)):
    with Em((x, y, z), ang):
        o = [bl((0, 0, 0.03), r * 0.36, cor, (1, 1, 0.45), 16)]
        for i in range(5):
            a = i * 1.25664; q = bl((math.cos(a) * r * 0.52, math.sin(a) * r * 0.52, 0.02), r * 0.52, cor, (1, 0.40, 0.30), 14); q.rotation_euler = (0, 0, a); [bl((math.cos(a) * r * t, math.sin(a) * r * t, 0.02 + r * (0.18 - 0.10 * t)), r * 0.055, "#FFF3D6", n=8) for t in (0.25, 0.5, 0.75)]


def concha(x, y, z, r, cor, ang=0.0, tomba=25):
    """concha em leque"""
    n, V, F = 21, [(0, 0, 0)], []
    for j, q in enumerate((0.35, 0.7, 1.0)):
        for i in range(n):
            a = -1.25 + 2.5 * i / (n - 1); b = r * q * (1 + 0.05 * math.cos(i * math.pi)); V.append((math.sin(a) * b, math.cos(a) * b, r * (0.34 * math.sin(q * 2.4) + 0.05 * q * math.cos(i * math.pi))))
    F += [(0, i + 1, i + 2) for i in range(n - 1)] + [(1 + j * n + i, 1 + (j + 1) * n + i, 2 + (j + 1) * n + i, 2 + j * n + i) for j in range(2) for i in range(n - 1)]; o = malha(V, F, cor, "concha"); o.location = (x, y, z); o.rotation_euler = (rad(tomba), 0, rad(ang)); return o


def alga_parada(x, y, z, h, cor, seed=1, n=5):
    """alga comprida do fundo (as de perto se mexem: blender/mar9.py)"""
    g = random.Random(seed)
    for i in range(n):
        a = g.uniform(0, 6.28); q = 0.16 * math.sqrt(i); H = h * g.uniform(0.7, 1.1); f = g.uniform(0, 6); w = 0.055 * (1 + 0.15 * H); V, F = [], []; m = 14
        for j in range(m + 1):
            t = j / m; cxx = x + q * math.cos(a) + 0.16 * H * 0.35 * math.sin(f + t * 5.0) * t; cy = y + q * math.sin(a) + 0.12 * H * 0.35 * math.cos(f + t * 4.2) * t; L = w * (1.0 + 0.35 * math.sin(t * 21 + f)) * (1 - t ** 5); b = f + t * 2.0; V += [(cxx - math.cos(b) * L, cy - math.sin(b) * L, z + H * t), (cxx + math.cos(b) * L, cy + math.sin(b) * L, z + H * t)]
        F = [(2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2) for j in range(m)]; malha(V, F, cor, "alga")


def bau(x, y, z, ang=0.0, k=1.0, aberto=62, brilho=0.0):
    """baú do tesouro"""
    with Em((x, y, z), ang, k):
        M1, M2, OU = "#A8622F", "#8A4B22", "#FFC83A"; cx((0, 0, 0.26), (1.0, 0.62, 0.52), M1, 0.03); [cx((s * 0.36, 0, 0.27), (0.09, 0.66, 0.56), OU, 0.02) for s in (-1, 1)]; cx((0, 0, 0.50), (1.04, 0.66, 0.05), OU, 0.015); cx((0, -0.335, 0.40), (0.16, 0.05, 0.18), OU, 0.02)
        g = random.Random(4)
        for i in range(70):
            a, q = g.uniform(0, 6.28), g.random() ** 0.5; o = cl((0.42 * q * math.cos(a), 0.24 * q * math.sin(a), 0.53 + 0.13 * (1 - q * q) + g.uniform(-0.01, 0.02)), 0.062, 0.018, "#FFD24A", 0.004, 14, emit=brilho); o.rotation_euler = (g.uniform(-0.7, 0.7), g.uniform(-0.7, 0.7), 0)
        for i, c in enumerate(("#E8406A", "#3FB8F0", "#5AD07A")):
            bl((-0.22 + 0.22 * i, -0.06 + 0.05 * i, 0.69), 0.062, c, n=10, emit=brilho)
        t = []
        with Em((0, 0.31, 0.53)):
            for a0, a1, c in ((0, 180, M1),):
                V = [(sx * 0.50, 0.31 * math.cos(rad(a)) - 0.31, 0.31 * math.sin(rad(a)) * 0.85) for sx in (-1, 1) for a in range(0, 181, 15)]; m = 13; F = [(i, i + 1, m + i + 1, m + i) for i in range(m - 1)] + [tuple(range(m)), tuple(range(2 * m - 1, m - 1, -1))]; t.append(malha(V, F, c, "tampa", False)); t += [cx((s * 0.36, -0.31, 0.02), (0.10, 0.02, 0.02), OU, 0) for s in (-1, 1)]
                for s in (-1, 1):
                    V = [(s * 0.36 + d, 0.335 * math.cos(rad(a)) - 0.31, 0.335 * math.sin(rad(a)) * 0.86) for d in (-0.045, 0.045) for a in range(0, 181, 15)]; t.append(malha(V, [(i, i + 1, m + i + 1, m + i) for i in range(m - 1)], OU, "fita"))
            for o in t:
                o.matrix_basis = Matrix.Rotation(rad(-aberto), 4, "X") @ o.matrix_basis


# ---------------------------------------------------------------- praia
def palmeira(x, y, z=0.0, h=5.0, ang=0.0, curva=1.1, seed=1, cocos=True):
    g = random.Random(seed); c, s = math.cos(rad(ang)), math.sin(rad(ang)); T = [(x + c * curva * (t ** 1.7), y + s * curva * (t ** 1.7), z + h * t) for t in [i / 9 for i in range(10)]]
    for i, (a, b) in enumerate(zip(T, T[1:])):                       # tronco em gomos
        r = 0.17 - 0.008 * i; L = (Vector(b) - Vector(a)); o = cl(tuple((Vector(a) + Vector(b)) / 2), r * 0.90, L.length * 1.06, ("#B9834E", "#A87342")[i % 2], 0.012, 16, r2=r * 1.10); o.rotation_mode = "QUATERNION"; o.rotation_quaternion = L.to_track_quat("Z", "Y")
    P = Vector(T[-1]); n = 11
    for i in range(n):                                               # folhas: tiras curvas com dentes
        a = i * 6.28318 / n + g.uniform(-0.12, 0.12); L = g.uniform(1.75, 2.25) * h / 5; up = (0.75, 0.35, 0.95)[i % 3] * g.uniform(0.85, 1.1); d, e = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0)); m = 13; V, F = [], []
        for j in range(m + 1):
            t = j / m; q = P + d * L * (t - 0.16 * t * t) + Vector((0, 0, L * (up * 0.55 * t - (0.62 + 0.30 * up) * t * t))); w = L * 0.17 * math.sin(math.pi * min(1, t * 0.93 + 0.07)) ** 0.75; V += [tuple(q - e * w - Vector((0, 0, w * 0.55)) - d * w * 0.4 * (1 - 2 * (j % 2))), tuple(q), tuple(q + e * w - Vector((0, 0, w * 0.55)) - d * w * 0.4 * (1 - 2 * (j % 2)))]
        for j in range(m):
            F += [(3 * j, 3 * j + 1, 3 * j + 4, 3 * j + 3), (3 * j + 1, 3 * j + 2, 3 * j + 5, 3 * j + 4)]
        malha(V, F, ("#5DBB63", "#7BD077", "#46A557")[i % 3], "folha")
    [bl((P.x + 0.17 * math.cos(q), P.y + 0.17 * math.sin(q), P.z - 0.13), 0.125, "#8A5632", n=14) for q in (0.3, 2.3, 4.4)] if cocos else None


def guarda_sol(x, y, z, h=2.1, r=1.15, c1=VERM, c2=CREME, tomba=10, ang=0):
    with Em((x, y, z), ang):
        o = [cl((0, 0, h / 2), 0.028, h, "#FFFDF6", 0.004, 12)]; n = 10
        for i in range(n):
            a0, a1 = i * 6.28318 / n, (i + 1) * 6.28318 / n; V = [(0, 0, h + 0.30)] + [(r * q * math.cos(a0 + (a1 - a0) * k / 3), r * q * math.sin(a0 + (a1 - a0) * k / 3), h + 0.30 - 0.42 * q * q) for q in (0.5, 1.0) for k in range(4)]; o.append(malha(V, [(0, 1 + k, 2 + k) for k in range(3)] + [(1 + k, 5 + k, 6 + k, 2 + k) for k in range(3)], (c1, c2)[i % 2], "sol"))
        o.append(bl((0, 0, h + 0.32), 0.05, c1, n=12))
        for q in o:
            q.matrix_basis = Matrix.Rotation(rad(tomba), 4, "Y") @ q.matrix_basis


def cabana(x, y, z, ang, cor, cor2, tel, porta_, w=2.7, h=2.2):
    """casinha de praia de tábuas, com telhado de duas águas"""
    with Em((x, y, z), ang):
        [cl((sx * (w / 2 - 0.2), sy * 1.0, 0.1), 0.09, 1.0, MAD2, 0.01, 12) for sx in (-1, 1) for sy in (-1, 1)]; cx((0, -0.25, 0.60), (w + 0.5, 3.1, 0.12), MAD, 0.03)
        for i in range(9):
            cx((-w / 2 + w * (i + 0.5) / 9, 0, 0.66 + h / 2), (w / 9 - 0.012, 2.3, h), (cor, cor2)[i % 2], 0.02)
        prisma([(-w / 2, 0.66 + h), (w / 2, 0.66 + h), (0, 0.66 + h + 0.95)], -1.14, 1.14, cor)
        for s in (-1, 1):
            L = math.hypot(w / 2 + 0.35, 1.18); o = cx((s * (w / 4 + 0.10), 0, 0.66 + h + 0.47), (L, 2.9, 0.12), tel, 0.03); o.rotation_euler = (0, s * math.atan2(1.05, w / 2 + 0.05), 0)
        cx((0, -1.17, 1.42), (0.80, 0.06, 1.50), porta_, 0.04); cl((0.26, -1.22, 1.40), 0.04, 0.04, AMAR, 0.01, 12, "Y"); cl((0, -1.17, 2.60), 0.22, 0.05, "#FFF6E4", 0.01, 28, "Y")
        [cx((s * 0.90, -1.17, 1.72), (0.46, 0.05, 0.56), "#BFE9F7", 0.03) for s in (-1, 1)]; [cx((s * 0.90, -1.20, 1.40), (0.60, 0.10, 0.08), "#FFF6E4", 0.02) for s in (-1, 1)]
        [cx((0, -1.75 - 0.24 * i, 0.44 - 0.18 * i), (1.0, 0.26, 0.09), MAD2, 0.02) for i in range(3)]


def praia_z(x, y):
    """altura da areia: desce para dentro da água"""
    b = 7.0 + 0.9 * math.sin(x * 0.23) + 0.5 * math.sin(x * 0.61 + 1); t = y - b; return (0.055 * t if t > 0 else 0.16 * t) + 0.05 * ruido(x, y, 0, 0.55) + 0.5 * max(0, t - 9) * 0.05


def pier(placa="PROIBIDO\nCAIR", borda=VERM, tinta="#D8433A"):
    LEVE[0] = True; g = random.Random(5); AR, AR2 = "#FFE7B8", "#FBD89B"
    terreno(praia_z, -30, 30, 3.0, 34, 0.42, (AR, AR2), lambda x, y, z: 0.10 - z)
    # píer: tábuas, vigas, estacas com corda e boias
    for i in range(62):
        y = PIER_Y + 0.13 + i * 0.262; o = cx((g.uniform(-0.02, 0.02), y, PIER_Z - 0.035 + g.uniform(-0.004, 0.004)), (2.50 + g.uniform(-0.07, 0.07), 0.244, 0.07), ("#E2A968", "#D59A59", "#EDB878", "#CC8F50")[(i * 7 + i // 3) % 4], 0.014, 2); o.rotation_euler = (0, 0, g.uniform(-0.008, 0.008)); [cl((s * 1.02, y, PIER_Z + 0.003), 0.016, 0.010, "#7A5236", 0, 8) for s in (-1, 1)]
    [cx((s * 1.02, 3.1, PIER_Z - 0.16), (0.15, 16.2, 0.18), MAD2, 0.02) for s in (-1, 1)]
    EST = [PIER_Y + 0.25 + 2.35 * i for i in range(7)]
    for i, y in enumerate(EST):
        cx((0, y, PIER_Z - 0.32), (2.6, 0.14, 0.16), MAD3, 0.02)
        for s in (-1, 1):
            h = 1.02 if i else 0.52; cl((s * 1.33, y, PIER_Z + h / 2 - 1.55), 0.105, h + 3.1, ("#B97B45", "#A86B38")[i % 2], 0.02, 18); cl((s * 1.33, y, PIER_Z + h + 0.02), 0.125, 0.07, "#FFF3DC", 0.02, 18); cl((s * 1.33, y, PIER_Z + h * 0.72), 0.118, 0.09, VERM if i % 2 else TURQ, 0.01, 18)
    for s in (-1, 1):                                                # corda de estaca em estaca (a ponta fica livre)
        for a, b in zip(EST[1:], EST[2:]):
            arco([(s * 1.33, a + (b - a) * t / 10, PIER_Z + 0.80 - 0.26 * (1 - (2 * t / 10 - 1) ** 2)) for t in range(11)], 0.024, "#F2DDB4", v=8)
    # ponta do píer: placa, lampião, boia salva-vidas, balde, caixa de pesca
    cl((1.12, PIER_Y + 0.62, PIER_Z + 0.62), 0.045, 1.24, MAD3, 0.01, 14); gira(cx((1.12, PIER_Y + 0.56, PIER_Z + 1.32), (1.16, 0.06, 0.50), "#FFF3DC", 0.05, 3), 0, -4); gira(cx((1.12, PIER_Y + 0.585, PIER_Z + 1.32), (1.26, 0.05, 0.60), borda, 0.06, 3), 0, -4); o = texto(placa, (1.12, PIER_Y + 0.520, PIER_Z + 1.325), 0.155, tinta, peso=0.05); o.rotation_euler[1] = rad(-4)
    cl((-1.12, PIER_Y + 0.60, PIER_Z + 0.95), 0.040, 1.90, "#4A4570", 0.01, 14); arco([(-1.12, PIER_Y + 0.60, PIER_Z + 1.88), (-1.12, PIER_Y + 0.45, PIER_Z + 2.05), (-1.12, PIER_Y + 0.24, PIER_Z + 2.02)], 0.028, "#4A4570"); cl((-1.12, PIER_Y + 0.24, PIER_Z + 1.86), 0.10, 0.22, "#FFF0B8", 0.03, 18, r2=0.075, emit=0.35); cl((-1.12, PIER_Y + 0.24, PIER_Z + 1.99), 0.125, 0.05, "#4A4570", 0.02, 18, r2=0.05)
    for i in range(24):                                              # boia redonda na estaca
        a, b = i * math.pi / 12, (i + 1.02) * math.pi / 12; R_ = 0.27; y = EST[1] - 0.17; arco([(-1.33 + R_ * math.cos(a + (b - a) * t), y, PIER_Z + 0.52 + R_ * math.sin(a + (b - a) * t)) for t in (0, 0.5, 1)], 0.070, VERM if (i // 3) % 2 else "#FFFDF6", v=12)
    bx, by = 0.86, PIER_Y + 1.35; torno([(0.135, 0), (0.175, 0.30), (0.190, 0.31), (0.165, 0.30), (0.150, 0.22)], (bx, by, PIER_Z), AZUL, 24); cl((bx, by, PIER_Z + 0.235), 0.155, 0.02, "#7FDCF2", 0, 24); arco([(bx - 0.18, by, PIER_Z + 0.30), (bx - 0.13, by - 0.10, PIER_Z + 0.16), (bx, by - 0.19, PIER_Z + 0.13), (bx + 0.13, by - 0.10, PIER_Z + 0.16), (bx + 0.18, by, PIER_Z + 0.30)], 0.010, "#EFE9F2")
    with Em((bx + 0.02, by, PIER_Z + 0.40), 25):                      # rabinho de peixe para fora do balde
        bl((0, 0, -0.10), 0.085, LAR, (1, 0.55, 1.5), 16); prisma([(0, 0.0), (-0.13, 0.17), (0, 0.12), (0.13, 0.17)], -0.012, 0.012, LAR, b=0.006)
    with Em((-0.74, PIER_Y + 1.15, PIER_Z), -14):
        cx((0, 0, 0.13), (0.46, 0.26, 0.24), VERM, 0.03, 3); cx((0, 0, 0.255), (0.48, 0.28, 0.05), "#FF8A78", 0.02, 3); arco([(-0.10, 0, 0.28), (-0.10, 0, 0.35), (0.10, 0, 0.35), (0.10, 0, 0.28)], 0.014, "#FFF3DC"); cx((0, -0.135, 0.19), (0.07, 0.03, 0.08), AMAR, 0.01)
    # praia: cabanas, palmeiras, guarda-sóis, pranchas
    for x, y, a, c, c2, t, p in ((-9.6, 14.6, 14, "#8FE0D6", "#7ACFC4", "#F0653F", "#FFFDF6"), (-4.6, 16.4, 5, "#FFC4CF", "#F7AEBC", "#7E63C4", "#FFFDF6"), (4.4, 16.6, -4, "#FFE28C", "#F6D26E", "#3E8FD0", "#FFFDF6"), (9.8, 14.4, -13, "#B9D8FF", "#A3C6F4", "#E8604F", "#FFFDF6")):
        cabana(x, y, praia_z(x, y) - 0.25, a, c, c2, t, p)
    for i, (x, y, h, a, q) in enumerate(((-13.6, 12.8, 5.6, 200, 1.6), (-7.1, 18.6, 6.4, 140, 1.0), (-2.2, 19.6, 6.0, 80, 0.9), (2.0, 20.4, 6.8, 40, 1.1), (7.2, 18.8, 6.2, 20, 1.2), (13.2, 13.2, 5.8, -20, 1.8), (-17.5, 17.0, 6.4, 170, 1.4), (17.6, 17.6, 6.6, 10, 1.5), (-6.9, 11.0, 4.7, 235, 1.5), (7.0, 10.8, 4.9, -55, 1.5), (-22, 15, 6, 180, 1.2), (22, 15, 6, 0, 1.2))):
        palmeira(x, y, praia_z(x, y) - 0.1, h, a, q, i + 1)
    for x, y, c, c2, a in ((-4.6, 10.6, VERM, CREME, 200), (4.9, 10.2, AMAR, "#FFFDF6", -10), (-10.6, 10.4, ROXO, "#FFD9F0", 170), (11.0, 10.0, TURQ, "#FFFDF6", 20)):
        z = praia_z(x, y); guarda_sol(x, y, z - 0.1, 2.15, 1.2, c, c2, 12, a); gira(cx((x + 0.5, y - 0.75, z + 0.03), (0.85, 1.75, 0.03), c, 0.012), 0, 0, 12); [gira(cx((x + 0.5, y - 0.75, z + 0.046), (0.87, 0.16, 0.012), c2, 0), 0, 0, 12) for _ in (0,)]
    for i, (x, c, c2) in enumerate(((-6.9, "#F08A3C", "#FFF3DC"), (-6.3, "#3FB8AC", AMAR), (6.6, "#E8604F", "#FFF3DC"))):
        z = praia_z(x, 13.2); o = bl((x, 13.2, z + 0.95), 1.05, c, (0.25, 0.05, 1), 26); o.rotation_euler = (rad(-10), 0, 0); o = bl((x, 13.165, z + 0.95), 1.0, c2, (0.055, 0.052, 0.98), 20); o.rotation_euler = (rad(-10), 0, 0)
    for i in range(26):                                              # capim da praia, conchas e estrelas
        x, y = g.uniform(-16, 16), g.uniform(9.0, 20.0)
        if abs(x) < 1.8:
            continue
        z = praia_z(x, y); (arbusto(x, y, g.uniform(0.35, 0.6), flor=(None, ROSA, AMAR)[i % 3], seed=i, z=z - 0.1) if y > 13 else (estrela_mar if i % 2 else (lambda a, b, c, r, k, q: concha(a, b, c, r, k, q)))(x, y, z + 0.02, 0.17, (VERM, LAR, ROSA)[i % 3], g.uniform(0, 360)))
    for (x, y, h) in ((-2.6, 9.4, 1), (2.9, 9.6, 1)):                 # castelinho de areia
        z = praia_z(x, y)
        if x < 0:
            cx((x, y, z + 0.18), (0.72, 0.72, 0.42), AR2, 0.04); [cl((x + a * 0.36, y + b * 0.36, z + 0.30), 0.14, 0.66, AR2, 0.02, 16) for a in (-1, 1) for b in (-1, 1)]; [cl((x + a * 0.36, y + b * 0.36, z + 0.72), 0.165, 0.24, "#F2B25E", 0.01, 16, r2=0.01) for a in (-1, 1) for b in (-1, 1)]; cl((x, y, z + 0.85), 0.008, 0.6, MAD3, 0, 8); prisma([(0, 1.02), (0.26, 0.92), (0, 0.82)], y - 0.006, y + 0.006, VERM).location = (x, 0, z)
    bandeirinhas((-1.33, EST[-1], PIER_Z + 1.4), (-6.9, 11.0, 3.6), 16, 0.5, 0.20, 1); bandeirinhas((1.33, EST[-1], PIER_Z + 1.4), (7.0, 10.8, 3.6), 16, 0.5, 0.20, 4)
    # pedras e o farol, à direita; ilha à esquerda, lá longe
    for i, (x, y, r) in enumerate(((23, 13, 2.6), (26, 10, 3.0), (29, 14, 3.4), (20.5, 10.6, 1.3), (24.5, 7.2, 1.5), (-24, 9, 1.6), (-27, 11, 2.4), (3.9, -1.2, 0.42), (-4.4, 1.6, 0.55), (-3.7, 1.0, 0.30), (5.4, 3.4, 0.62))):
        pedra(x, y, -0.05 if r < 1 else 0.2, r, (1, 1, 0.72), "#A79BC4", "#8CC98A" if r > 1.2 else "#B9AFD2", i + 3)
    fx, fy = 26.0, 12.0
    for i in range(6):
        r0, r1 = 1.35 - 0.10 * i, 1.35 - 0.10 * (i + 1); cl((fx, fy, 2.6 + 1.25 * i), r0, 1.26, ("#FFFDF6", VERM)[i % 2], 0, 36, r2=r1)
    cl((fx, fy, 9.6), 1.05, 0.16, "#4A4570", 0.03, 36); cl((fx, fy, 10.2), 0.55, 1.05, "#FFF0B8", 0.02, 28, emit=0.6); cl((fx, fy, 11.05), 0.80, 0.75, VERM, 0.03, 32, r2=0.06); bl((fx, fy, 11.5), 0.14, AMAR)
    # longe: morros verdes atrás da praia, ilhas e nuvens (cor chapada)
    for i in range(9):
        a = rad(24 + i * 16.5); d = 64; bl((d * math.cos(a), 8 + d * math.sin(a), -5), (15, 20, 13, 18, 22, 14, 19, 16, 18)[i], ("#7CC47C", "#93D58C", "#69B573")[i % 3], (1.25, 1, 0.82), 30, "fora_morro", emit=1.0)
    for x, y, r in ((-70, -46, 10), (-61, -52, 6), (74, -58, 9), (20, -96, 12), (32, -98, 7)):
        bl((x, y, -r * 0.45), r, "#7FC79A", (1.5, 1, 0.9), 26, "fora_ilha", emit=1.0)
    q = random.Random(9)
    for i in range(15):
        a = i * 0.4189 + q.uniform(-0.1, 0.1); d = q.uniform(66, 84); k = q.uniform(1.9, 3.5); Z = q.uniform(13, 30)
        with Em((d * math.cos(a), d * math.sin(a), Z), math.degrees(a) - 90):
            [bl((dx * k, 0, dz * k), r * k, "#FFFFFF", (1, 0.4, 0.8), 20, "fora_nuvem", emit=1.0) for dx, dz, r in ((-1.5, -0.1, 0.72), (-0.55, 0.28, 1.05), (0.55, 0.12, 0.90), (1.45, -0.12, 0.62))]
    B.set_world("#C6E4FF", 0.62); sun((50, 0, 30), 3.0, "#FFF0D2", 1.2); area((0, -2, -0.4), (180, 0, 0), 9, 60, "#7FE4EE")
    return dict(ceu=("#3FA9F0", "#D8F4FF", "#5FD0E0", 0.52), sala=((-90, -90, -9), (90, 90, 40)), perto=0.05, longe=320.0, bloco=2.2, sol=(0.42, -0.62, 0.66), corta=None, nevoa=((0.75, 0.93, 1.0, 0.22), (26, 90, 0, 0)))


# ---------------------------------------------------------------- recife
def chao_recife(x, y):
    """areia com ondinhas: um caminho no meio e os lados mais altos"""
    m = 0.9 * math.sin(y * 0.16); d = abs(x - m); b = max(0.0, d - 2.6); z = 0.10 * b * b / (1 + 0.10 * b * b) * 1.9 + 0.22 * ruido(x, y, 0, 0.22) * min(1, d / 2.5) + 0.05 * ruido(x, y, 3, 0.8); return z + 0.018 * math.sin(7.5 * (x * 0.35 + y * 0.94) + 3.0 * ruido(x, y, 1, 0.35))


def recife():
    LEVE[0] = True; g = random.Random(21); H = chao_recife; PK, LA, AM, RX, VM, TQ, AZ, VD = "#FF6FA5", "#FF8F3F", "#FFD04A", "#9A6BE8", "#F0503F", "#35D0BC", "#4C9CF0", "#7BD35F"; AR = ("#FFE9BC", "#FFDFA6")
    terreno(H, -24, 24, -20, 30, 0.24, AR, lambda x, y, z: ruido(x, y, 0, 0.30, 2) - 0.18)
    # paredões de pedra dos lados e lá no fundo
    for i, (x, y, r, e) in enumerate(((-9.6, 1.0, 2.7, (1, 1.2, 0.95)), (-11.5, 5.5, 3.4, (1, 1.2, 1.1)), (-9.4, -5.6, 2.2, (1.1, 1, 0.8)), (-13.5, -2.0, 3.6, (1, 1.2, 1.0)), (9.6, 0.2, 2.5, (1, 1.1, 0.95)), (11.8, 4.8, 3.6, (1, 1.2, 1.15)), (9.8, -6.0, 2.3, (1.1, 1, 0.75)), (13.8, -2.4, 3.5, (1, 1.2, 1.0)), (-7.5, 19, 3.6, (1.3, 1, 1.0)), (0.5, 24, 4.2, (1.5, 1, 0.9)), (8.6, 18, 3.8, (1.2, 1, 1.15)), (-16, 13, 4.6, (1, 1.2, 1.2)), (16.5, 13, 4.8, (1, 1.2, 1.15)), (-6.2, -12.5, 2.0, (1.2, 1, 0.7)), (6.6, -12.0, 2.1, (1.2, 1, 0.7)))):
        pedra(x, y, H(x, y) + r * 0.22, r, e, ("#9A8CDC", "#8698E0", "#B094D6")[i % 3], ("#66CF9A", "#86DB86")[i % 2], i + 1, 5 if abs(y) < 8 else 4)
    # arco de pedra: ele passa nadando por dentro
    ax, ay, R_, al = 0.3, 2.4, 2.75, 3.5
    for i in range(13):
        a = math.pi * i / 12; r = 0.98 + 0.30 * abs(math.cos(a)) + 0.12 * math.sin(i * 2.3); pedra(ax + (R_ + 0.35) * math.cos(a), ay + 0.25 * math.sin(i * 1.7), al * math.sin(a) + 0.15, r, (1, 0.95, 1.0), ("#9B93E2", "#9794E2")[i % 2], "#74D68E", i + 40, 5, 0.16)
    for i, (a, k, f) in enumerate(((0.5, 0.75, 0), (0.95, 0.8, 1), (1.35, 0.7, 2), (1.75, 0.85, 0), (2.2, 0.7, 1), (2.65, 0.8, 2))):
        q = R_ + 0.35 + 0.92; x, z = ax + q * math.cos(a), al * math.sin(a) + 0.15 + 0.82 * math.sin(a); (galho(x, ay - 0.35, z, k, (PK, LA, AM)[i % 3], i, 4) if f == 0 else esponja(x, ay - 0.30, z - 0.05, k * 0.8, (RX, TQ, VM)[i % 3], i, 5) if f == 1 else leque(x, ay - 0.5, z, k, (VM, PK, AM)[i % 3], i, 6))
    # jardins de coral: esquerda, direita, perto e longe
    J = [("galho", -3.7, -2.6, 1.15, PK), ("cerebro", -4.6, -3.6, 0.62, AM), ("esponja", -5.6, -2.5, 1.15, RX), ("leque", -4.9, -1.2, 1.15, VM), ("mesa", -6.8, -3.8, 1.0, TQ), ("anemona", -3.5, -4.0, 0.95, PK), ("galho", -5.9, -5.2, 1.2, LA), ("cerebro", -3.6, -5.8, 0.50, VD), ("esponja", -4.6, -7.0, 1.0, AZ), ("leque", -6.4, -7.4, 1.2, RX), ("galho", -3.9, -8.8, 1.0, AM),
         ("galho", 4.3, -2.2, 1.2, LA), ("mesa", 5.6, -3.4, 1.15, PK), ("cerebro", 3.9, -3.7, 0.55, TQ), ("leque", 5.2, -1.0, 1.25, AM), ("esponja", 6.6, -2.2, 1.2, VM), ("anemona", 3.6, -5.2, 1.0, LA), ("galho", 5.4, -5.5, 1.15, RX), ("cerebro", 4.5, -6.9, 0.70, PK), ("leque", 6.3, -7.2, 1.2, VM), ("esponja", 3.8, -8.6, 0.95, AM), ("mesa", 6.0, -9.4, 1.0, LA),
         ("galho", -4.4, 5.4, 1.2, VM), ("leque", -5.2, 7.2, 1.4, PK), ("cerebro", -3.8, 7.4, 0.70, RX), ("esponja", -5.2, 9.6, 1.3, AM), ("mesa", -4.0, 11.6, 1.2, LA), ("galho", -6.0, 12.6, 1.4, TQ), ("galho", 4.8, 5.6, 1.25, AM), ("mesa", 5.4, 7.6, 1.3, RX), ("leque", 4.4, 9.0, 1.3, LA), ("esponja", 5.6, 10.6, 1.3, PK), ("cerebro", 4.0, 12.0, 0.80, VD), ("galho", 6.0, 13.2, 1.4, VM),
         ("cerebro", -1.6, 14.2, 0.75, LA), ("galho", 1.4, 15.8, 1.3, PK), ("leque", 0.2, 17.6, 1.6, AM), ("esponja", -3.0, 17.4, 1.4, RX), ("galho", -8.2, -9.6, 1.2, PK), ("galho", 8.4, -9.4, 1.2, TQ), ("leque", -2.9, -11.4, 1.1, LA), ("cerebro", 3.0, -11.6, 0.6, RX),
         ("esponja", -3.3, -0.9, 0.85, LA), ("galho", -4.6, 0.6, 1.1, TQ), ("leque", -3.0, 0.2, 0.9, AM), ("cerebro", -5.7, 0.4, 0.62, PK), ("mesa", -5.6, 3.0, 1.1, RX), ("galho", -6.8, -0.6, 1.3, AM), ("esponja", 3.5, 0.3, 0.9, PK), ("leque", 4.7, 1.2, 1.1, VM), ("galho", 5.9, 0.8, 1.2, TQ), ("cerebro", 6.9, 1.9, 0.75, AM), ("mesa", 5.0, 3.4, 1.1, LA), ("galho", 7.2, -4.4, 1.3, VM),
         ("leque", -7.6, -6.2, 1.5, LA), ("esponja", -8.0, -4.2, 1.4, TQ), ("leque", 7.9, -5.8, 1.5, PK), ("esponja", 8.2, -3.6, 1.4, RX), ("galho", -5.2, -9.6, 1.1, VM), ("esponja", 5.0, -10.4, 1.0, TQ), ("anemona", -2.7, 5.6, 1.0, LA), ("anemona", 3.0, 3.6, 0.9, RX), ("galho", -2.6, 9.6, 1.0, PK), ("galho", 2.8, 9.4, 1.0, AM), ("mesa", -8.6, 9.0, 1.5, AM), ("mesa", 8.8, 9.6, 1.5, PK), ("leque", -7.4, 14.0, 1.8, VM), ("leque", 7.6, 14.6, 1.8, LA)]
    F = dict(galho=lambda x, y, z, k, c, i: galho(x, y, z, k, c, i, 5), cerebro=lambda x, y, z, k, c, i: cerebro(x, y, z, k, c, i), esponja=lambda x, y, z, k, c, i: esponja(x, y, z, k, c, i), leque=lambda x, y, z, k, c, i: leque(x, y, z, k, c, i, g.uniform(-35, 35)), mesa=lambda x, y, z, k, c, i: coral_mesa(x, y, z, k, c, i), anemona=lambda x, y, z, k, c, i: anemona(x, y, z, k, c, "#FFE3F0", i))
    for i, (t, x, y, k, c) in enumerate(J):
        F[t](x, y, H(x, y), k, c, i)
    for i in range(90):                                              # miudezas entre os corais: bolinhas, tufos, pedrinhas
        y = g.uniform(-12, 17); s = (-1, 1)[i % 2]; x = 0.9 * math.sin(y * 0.16) + s * g.uniform(2.5, 7.4); z = H(x, y); t = i % 6; c = (PK, LA, AM, RX, VM, TQ, AZ, VD)[(i * 5) % 8]
        if abs(y - ay) < 1.4 and 2.0 < abs(x - ax) < 4.6:
            continue
        galho(x, y, z, g.uniform(0.35, 0.6), c, i, 4, 1) if t == 0 else esponja(x, y, z, g.uniform(0.35, 0.55), c, i, 4) if t == 1 else cerebro(x, y, z - 0.05, g.uniform(0.16, 0.28), c, i) if t == 2 else pedra(x, y, z + 0.03, g.uniform(0.15, 0.38), (1, 1, 0.7), ("#A79BC4", "#8F9BD0")[i % 4 // 2], None, i, 2) if t in (3, 5) else alga_parada(x, y, z - 0.05, g.uniform(0.5, 1.2), (VD, "#4DBB76")[i % 2], i, 4)
    for x, y, r, c in ((-1.5, -3.4, 0.24, LA), (1.7, -5.9, 0.27, VM), (-1.1, -8.3, 0.22, PK), (1.4, 0.4, 0.22, AM), (-1.9, 5.2, 0.26, RX), (2.0, 7.4, 0.24, LA)):
        estrela_mar(x, y, H(x, y) + 0.02, r, c, g.uniform(0, 72))
    for i, (x, y, r, c) in enumerate(((0.9, -4.2, 0.15, "#FFC9D8"), (-0.6, -6.4, 0.13, "#FFE3B0"), (2.1, -2.7, 0.14, "#D9C6FF"), (-2.0, -1.5, 0.14, "#FFC9D8"), (0.4, -9.6, 0.16, "#FFE3B0"), (-1.4, 8.8, 0.16, "#D9C6FF"))):
        concha(x, y, H(x, y) + 0.01, r, c, g.uniform(0, 360))
    bau(2.35, 5.6, H(2.35, 5.6) - 0.12, -24, 1.0, 62, 0.12)
    for i in range(34):                                              # floresta de algas no fundo e nos cantos
        a = g.uniform(0, 6.28); x, y = ((-1, 1)[i % 2] * g.uniform(8.0, 13.0), g.uniform(-9, 20)); alga_parada(x, y, H(x, y) - 0.1, g.uniform(2.6, 5.6), ("#3FAE6A", "#57C06F", "#2F9A72")[i % 3], i + 50, 5)
    # estacas do píer, que descem até o fundo
    for i in range(5):
        for x in (-4.9, -2.3):
            y = 8.0 + 2.35 * i; z = H(x, y); cl((x, y, (ALTO + 0.6 + z) / 2 - 0.2), 0.13, ALTO + 0.6 - z + 0.6, ("#A9774E", "#956442")[i % 2], 0.01, 18); [bl((x + 0.13 * math.cos(q * 2.4), y + 0.13 * math.sin(q * 2.4), z + 0.15 + 0.16 * q + 0.05 * math.sin(q * 5)), 0.055 + 0.03 * ((q * 7) % 3) / 3, ("#E9E2F2", "#7CCB92", PK)[q % 3], n=10) for q in range(16)]
        cx((-3.6, 8.0 + 2.35 * i, ALTO - 0.75), (2.9, 0.14, 0.16), "#8A5F40", 0.02)
    B.set_world("#8FE3F5", 0.55); sun((20, 8, 0), 3.0, "#FFFBE6", 9); return dict(ceu=("#9FF3FF", "#2CB6DE", "#0F6FB4", 0.80), sala=((-24, -20, -2), (24, 30, ALTO)), perto=0.05, longe=160.0, bloco=1.8, sol=(-0.12, -0.34, 0.93), corta=None, teto=1.6)


# ---------------------------------------------------------------- o fundo escuro
def chao_fundo(x, y):
    return 0.42 * ruido(x, y, 0, 0.16) + 0.16 * ruido(x, y, 5, 0.5) + 0.020 * math.sin(6.0 * (x * 0.8 + y * 0.5) + 3 * ruido(x, y, 1, 0.3)) + 0.035 * max(0, abs(x) - 9) ** 1.6 + 0.05 * max(0, y - 7.5) ** 1.5


NAVIO = ((10.6, 4.2, 0.35), 158.0)                                      # lugar e giro do navio


def navio():
    """navio de madeira naufragado, tombado de lado; proa para +X (depois gira)"""
    L_, Bo, Hh = 6.6, 1.95, 2.9; g = random.Random(8); M = ("#B58A66", "#A07656", "#C69B74", "#8F684A"); top = lambda u: Hh * (1 + 0.20 * u * u + 0.30 * max(0, u) ** 3 + 0.28 * max(0, -u - 0.35)); kee = lambda u: 0.55 * max(0, u) ** 3 * Hh + 0.05 * u * u; bb = lambda u: Bo * (1 - max(0, u) ** 2.7) ** 0.75 * (1 - 0.22 * max(0, -u) ** 2) + 0.03

    def S(u, v, s, fora=0.0):
        t = v * math.pi / 2; b = bb(u) * math.sin(t) ** 0.62 * (1 + 0.05 * math.sin(math.pi * v)); return ((u * L_ + 0.45 * v * max(0, u) ** 2), s * (b + fora), kee(u) + (top(u) - kee(u)) * (1 - math.cos(t)) ** 0.88)
    n, m = 34, 11
    for s in (-1, 1):
        for j in range(m):
            fal = []
            for i in range(n):
                u = -1 + 2 * (i + 0.5) / n; v = (j + 0.5) / m; buraco = (((u - 0.18) / 0.20) ** 2 + ((v - 0.52) / 0.24) ** 2 < 1 + 0.5 * g.uniform(-0.5, 0.5)) if s < 0 else (((u + 0.45) / 0.16) ** 2 + ((v - 0.62) / 0.22) ** 2 < 1); fal.append(buraco or g.random() < 0.02)
            i = 0
            while i < n:
                if fal[i]:
                    i += 1; continue
                a = i
                while i < n and not fal[i] and i - a < 9 + (j % 3):
                    i += 1
                U = [-1 + 2 * (a + (i - a) * q / (2 * (i - a))) / n for q in range(2 * (i - a) + 1)]; V, F = [], []
                for u in U:
                    u = min(0.995, u); V += [S(u, j / m + 0.006, s, 0.05), S(u, (j + 1) / m - 0.006, s, 0.05), S(u, (j + 1) / m - 0.006, s, -0.02), S(u, j / m + 0.006, s, -0.02)]
                for q in range(len(U) - 1):
                    F += [tuple(4 * q + (k, (k + 1) % 4, (k + 1) % 4 + 4, k + 4)[w] for w in ((0, 1, 2, 3) if s < 0 else (3, 2, 1, 0))) for k in range(4)]
                F += [(0, 3, 2, 1) if s < 0 else (0, 1, 2, 3), tuple(4 * (len(U) - 1) + w for w in ((0, 1, 2, 3) if s < 0 else (3, 2, 1, 0)))]; malha(V, F, M[(j * 3 + a) % 4], "tabua", False)
    for i in range(13):                                              # costelas
        u = -0.90 + 1.72 * i / 12; [arco([S(u, v, s, -0.09) for v in (0.02, 0.15, 0.3, 0.45, 0.6, 0.75, 0.9, 1.04)], 0.075, "#5E4330", v=8) for s in (-1, 1)]
    for s in (-1, 1):                                                # borda e grade
        arco([S(-1 + 1.98 * i / 24, 1.0, s, 0.03) for i in range(25)], 0.10, "#A9845F", v=8); arco([tuple(A_ + b_ for A_, b_ in zip(S(-1 + 1.98 * i / 24, 1.0, s, 0.0), (0, 0, 0.52))) for i in range(25) if s > 0 or not 12 < i < 17], 0.055, "#A9845F", v=8)
        for i in range(23):
            if s > 0 or not 11 < i < 17:
                p = S(-0.97 + 1.9 * i / 22, 1.0, s, 0.0); cl((p[0], p[1], p[2] + 0.26), 0.035, 0.52, "#8C6A4E", 0, 10)
    for i in range(30):                                              # convés, com tábuas faltando
        u = -0.93 + 1.72 * i / 29
        if g.random() < 0.16 or 0.08 < u < 0.24:
            continue
        w = bb(u) * 0.97; cx((u * L_, 0, top(u) * 0.80), (L_ * 1.72 / 30 - 0.015, 2 * w, 0.06), M[i % 4], 0.01)
    cx((-L_ + 0.10, 0, 2.7), (0.12, 2.5, 2.2), "#7C5B42", 0.02)       # popa com janelas acesas
    [cx((-L_ + 0.02, y, 2.75), (0.08, 0.50, 0.62), "#FFD98A", 0.03, emit=0.9) for y in (-0.78, 0, 0.78)]; [cx((-L_ - 0.02, y, 2.75), (0.06, 0.05, 0.66), "#5E4330", 0) for y in (-0.78, 0, 0.78)]
    cx((-L_ + 1.35, 0, 3.75), (2.3, 2.7, 1.25), "#86644A", 0.04); cx((-L_ + 1.35, 0, 4.42), (2.6, 3.0, 0.12), "#6E5039", 0.03); [cx((-L_ + 2.51, y, 3.80), (0.05, 0.44, 0.50), "#FFD98A", 0.03, emit=0.9) for y in (-0.80, 0.80)]; cx((-L_ + 2.52, 0, 3.62), (0.05, 0.62, 0.96), "#5E4330", 0.02)
    with Em((0.9, 0, 2.2)):                                           # mastro grande, vela rasgada com o mesmo "?" do moletom
        t = [cl((0, 0, 2.6), 0.15, 5.6, "#7C5B42", 0.02, 18, r2=0.10), cl((0, 0, 4.55), 0.08, 4.4, "#6E5039", 0.02, 14, "Y"), cl((0, 0, 1.35), 0.07, 3.9, "#6E5039", 0.02, 14, "Y"), torno([(0.34, 0), (0.52, 0.42), (0.55, 0.45), (0.48, 0.44), (0.30, 0.05)], (0, 0, 5.05), "#8C6A4E", 20)]; nx, nz = 26, 24; V, F = [], []
        P = lambda a, b: (0.16 + 0.55 * math.sin(math.pi * b) * (1 - 0.55 * (2 * a - 1) ** 2), -1.95 + 3.9 * a + 0.12 * (2 * a - 1) * math.sin(math.pi * b), 1.42 + 3.05 * b)
        V = [P(i / nx, j / nz) for j in range(nz + 1) for i in range(nx + 1)]
        for j in range(nz):
            for i in range(nx):
                a, b = (i + 0.5) / nx, (j + 0.5) / nz; furo = ((a - 0.86) / 0.07) ** 2 + ((b - 0.36) / 0.11) ** 2 < 1 or ((a - 0.12) / 0.05) ** 2 + ((b - 0.72) / 0.09) ** 2 < 1 or b < 0.10 + 0.09 * math.sin(a * 19) + 0.10 * math.sin(a * 7 + 1)
                if not furo:
                    F.append((j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i))
        t.append(malha(V, F, "#E8DDC6", "vela"))
        Q = [(0.30, 0.70), (0.33, 0.80), (0.42, 0.87), (0.52, 0.87), (0.62, 0.82), (0.66, 0.73), (0.62, 0.64), (0.54, 0.575), (0.50, 0.51), (0.50, 0.44)]   # o "?" pintado na vela
        for lado in (1, -1):
            t.append(arco([tuple(A_ + b_ for A_, b_ in zip(P(0.5 + (a - 0.5) * 0.92, b), (0.05 * lado, 0, 0))) for a, b in Q], 0.105, "#FFC21F", v=8, emit=0.35)); t.append(bl(tuple(A_ + b_ for A_, b_ in zip(P(0.5, 0.335), (0.05 * lado, 0, 0))), 0.135, "#FFC21F", (0.8, 1, 1), 16, emit=0.35))
        for o in t:
            o.matrix_basis = Matrix.Rotation(rad(7), 4, "Y") @ o.matrix_basis
    o = cl((L_ * 0.62, 0, 3.3), 0.11, 2.6, "#7C5B42", 0.02, 14, r2=0.09); o.rotation_euler = (rad(24), rad(20), 0); arco([(L_ * 0.93, 0, 3.75), (L_ * 1.12, 0, 4.35), (L_ * 1.30, 0, 4.80)], 0.085, "#8C6A4E")
    arco([(1.35, 0, 7.4), (3.8, 0.1, 5.3), (L_ * 1.28, 0, 4.76)], 0.022, "#B8A890"); arco([(0.55, 0, 7.4), (-2.0, 0, 6.2), (-L_ + 1.4, 0, 4.5)], 0.022, "#B8A890")
    for i in range(16):                                              # algas e coral grudados no casco
        u = g.uniform(-0.9, 0.8); s = (-1, 1)[i % 2]; p = S(u, 1.0, s, 0.05); (alga_parada(p[0], p[1], p[2] - 0.55, 0.8, ("#3FAE8A", "#2F8F86")[i % 2], i, 4) if i % 3 else galho(p[0], p[1], p[2], 0.45, ("#FF6FA5", "#9A6BE8")[i % 2], i, 4, 1))


def cogu(x, y, z, k, cor, seed=1, n=5):
    """cogumelos do fundo do mar que brilham"""
    g = random.Random(seed)
    for i in range(n):
        a, d = i * 2.399, 0.20 * k * math.sqrt(i); h = k * g.uniform(0.25, 0.62); r = k * g.uniform(0.10, 0.19); X, Y = x + d * math.cos(a), y + d * math.sin(a); arco([(X, Y, z - 0.05), (X + 0.03 * k, Y, z + h * 0.6), (X, Y, z + h)], 0.030 * k, "#BFD9FF", v=8, emit=0.25); torno([(r * 0.15, -r * 0.05), (r, -r * 0.10), (r * 1.02, 0), (r * 0.82, r * 0.42), (r * 0.42, r * 0.68), (0.004, r * 0.75)], (X, Y, z + h), cor, 20, emit=1.1); [bl((X + r * 0.6 * math.cos(q), Y + r * 0.6 * math.sin(q), z + h + r * 0.52), r * 0.13, "#FFFFFF", n=8, emit=1.3) for q in (0.5, 2.6, 4.6)]


def fundo():
    LEVE[0] = True; g = random.Random(33); H = chao_fundo; AR = ("#8E93C8", "#7C82BC"); PD = ("#4C4A8C", "#43508F", "#574A90")
    terreno(H, -22, 24, -14, 24, 0.26, AR, lambda x, y, z: ruido(x, y, 0, 0.28, 4) - 0.10)
    ox, oy, oz = OLHO                                                # paredão com o buraco do olho
    for i in range(20):
        a = i * 6.28318 / 20; r = 1.55 + 0.35 * math.sin(i * 2.7); d = 4.15 + 0.35 * math.sin(i * 1.9); pedra(ox + d * math.cos(a) * 1.08, oy + 0.9 + 0.5 * math.sin(i * 3.1), oz + d * math.sin(a) * 0.98, r, (1, 1.05, 1), PD[i % 3], "#5A7CC8" if i % 2 else None, i + 3, 5, 0.26)
    for i, (x, y, z, r) in enumerate(((-7.6, 13.0, 2.6, 3.6), (-10.8, 10.4, 1.8, 3.0), (-13.8, 6.0, 1.6, 3.4), (9.0, 14.0, 3.0, 3.8), (13.6, 13.4, 2.6, 3.8), (-6.2, 14.0, 7.2, 3.2), (7.6, 14.4, 7.6, 3.4), (0.6, 14.8, 10.6, 3.6), (-15.6, 0.4, 1.4, 3.0), (-13.2, -6.0, 1.0, 2.4), (19.0, 10.0, 2.0, 4.0), (20.0, -3.0, 1.2, 3.2), (13.5, -8.5, 0.8, 2.2), (-3.9, 8.7, 0.3, 1.1), (5.2, 9.0, 0.3, 1.0), (-6.8, 3.6, 0.2, 0.95), (4.4, -4.6, 0.1, 0.55), (-4.8, -3.0, 0.15, 0.70))):
        pedra(x, y, z + H(x, y) * 0.5, r, (1, 1, 0.95), PD[i % 3], "#5A7CC8" if i % 2 else "#6A70C4", i + 60, 4, 0.30)
    pedra(ox, oy + 5.4, oz, 4.6, (1.2, 0.6, 1.1), "#2B2A62", None, 5, 3, 0.12)
    (x, y, z), a = NAVIO
    with Em((0, 0, 0)):
        with Em((0, 0, 0)):
            navio()
        R_ = Matrix.Translation((x, y, z)) @ Matrix.Rotation(rad(a), 4, "Z") @ Matrix.Rotation(rad(-13), 4, "X") @ Matrix.Rotation(rad(5), 4, "Y"); nav = [o for o in bpy.data.objects if o.name.split(".")[0] not in ("chao", "pedra")]
        for o in nav:
            o.matrix_basis = R_ @ o.matrix_basis
    # coisas que caíram do navio
    bau(3.4, 1.6, H(3.4, 1.6) - 0.08, 32, 1.0, 58, 0.55)
    for i, (x, y, a, r) in enumerate(((5.6, -0.6, 20, 1), (6.6, 0.3, 80, 0), (2.2, 4.4, -30, 1), (7.9, -2.4, 50, 1))):   # barris
        with Em((x, y, H(x, y) + (0.30 if r else 0.44)), a):
            t = [torno([(0.25, -0.45), (0.33, -0.15), (0.34, 0.12), (0.26, 0.45)], (0, 0, 0), "#8C6A4E", 22), cl((0, 0, 0.29), 0.312, 0.06, "#C9A24A", 0, 24), cl((0, 0, -0.29), 0.312, 0.06, "#C9A24A", 0, 24)]
            for o in t if r else ():
                o.matrix_basis = Matrix.Rotation(rad(84), 4, "Y") @ o.matrix_basis
    with Em((1.0, -3.0, H(1.0, -3.0) + 0.02), -28):                   # âncora deitada na areia
        F_ = "#6A78A8"; o = [arco([(0, 0, 0.1), (0, 0.06, 1.55)], 0.075, F_, v=12), arco([(-0.62, 0.0, 0.62), (-0.42, 0, 0.20), (0, 0, 0.04), (0.42, 0, 0.20), (0.62, 0.0, 0.62)], 0.080, F_, v=12), arco([(-0.38, 0.06, 1.28), (0.38, 0.06, 1.28)], 0.055, F_, v=12)] + [arco([(0.16 * math.cos(q * 0.5236), 0.06, 1.72 + 0.16 * math.sin(q * 0.5236)) for q in range(13)], 0.045, F_, v=10)]
        for q in o:
            q.matrix_basis = Matrix.Translation((0, 0, 0.10)) @ Matrix.Rotation(rad(-74), 4, "X") @ q.matrix_basis
    # luzinhas vivas: cogumelos, corais e algas que brilham
    for i, (x, y, k, c) in enumerate(((-2.6, 2.2, 1.0, "#38E6E0"), (-4.4, 5.6, 1.25, "#FF6FD0"), (3.0, 6.8, 1.15, "#38E6E0"), (-6.2, 0.4, 1.1, "#8C7BFF"), (2.2, -1.2, 0.8, "#FF6FD0"), (-2.0, 7.6, 1.2, "#5CF0A0"), (5.0, 3.9, 0.9, "#5CF0A0"), (-8.6, 7.4, 1.4, "#38E6E0"), (-3.6, -4.6, 0.9, "#38E6E0"), (8.6, -4.6, 1.0, "#FF6FD0"), (6.6, 8.0, 1.2, "#8C7BFF"), (-9.2, -2.4, 1.1, "#5CF0A0"), (-1.2, -5.8, 0.7, "#8C7BFF"))):
        cogu(x, y, H(x, y), k, c, i); point((x, y - 0.1, H(x, y) + 0.75 * k), 9 * k, c, 0.22)
    for i in range(26):
        x, y = g.uniform(-12, 14), g.uniform(-9, 10)
        if abs(x) < 1.6 and y < 9:
            continue
        z = H(x, y); (galho(x, y, z, g.uniform(0.5, 0.9), ("#7E63C4", "#4F86D8", "#C35BB8")[i % 3], i, 4, 1) if i % 3 == 0 else alga_parada(x, y, z - 0.05, g.uniform(0.7, 2.4), ("#2F8F86", "#3A7FA8")[i % 2], i, 5) if i % 3 == 1 else pedra(x, y, z + 0.02, g.uniform(0.15, 0.45), (1, 1, 0.7), PD[i % 3], None, i, 2))
    for i in range(14):
        x, y = (-1, 1)[i % 2] * g.uniform(6.5, 13), g.uniform(6.5, 12); alga_parada(x, y, H(x, y) - 0.1, g.uniform(3.0, 6.0), ("#23756E", "#2B5F92")[i % 2], i + 20, 5)
    B.set_world("#4A74E0", 0.50); sun((24, -14, 0), 1.7, "#B4DCFF", 6); point((4.0, 1.2, 1.6), 46, "#FFC95A", 0.3); point((6.2, -1.2, 3.4), 150, "#8FD0FF", 0.8); point((10.5, -0.6, 4.6), 130, "#8FD0FF", 0.8); point((8.2, 2.2, 6.0), 60, "#FFD98A", 0.4); point((ox, oy - 3.2, oz), 26, "#5C7CFF", 0.8)
    return dict(ceu=("#3F86D8", "#17408E", "#0A1B4C", 0.75), sala=((-22, -14, -2), (24, 24, 30)), perto=0.05, longe=160.0, bloco=1.8, sol=(0.1, -0.35, 0.93), corta=None, teto=2.2)


MAR = dict(mar_pier=pier, mar_recife=recife, mar_fundo=fundo)
