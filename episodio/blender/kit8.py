"""Peças para montar os cenários do EP08 (mesmo jeito do quarto aprovado: formas arredondadas, cores vivas, luz de verdade).

Mundo: X para a direita, Y para o fundo, Z para cima, chão em z = 0, medidas em metros.
Nomes especiais:
  "fora_..."  -> céu, morros, nuvens: cor chapada, sem sombra nem luz gravada
  Solta(...)  -> peça que se mexe (porta, balanço, portão): fica separada do cenário
"""
import os, sys, math, random
import bpy, bmesh
from mathutils import Matrix, Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sets as B
from sets import box, cyl, sphere, area, sun, point, mat, link, arg

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTE = os.path.join(RAIZ, "assets", "fonts", "Fredoka_3D.ttf")          # a mesma Fredoka, no peso 600 e sem contornos sobrepostos (senão o "A" e o "H" saem preenchidos em 3D)
CREME, MAD, MAD2, MAD3 = "#FBF3E4", "#E0A35C", "#B9713C", "#8A5632"
VERM, AMAR, TURQ, ROXO, LAR, VERDE, AZUL, ROSA = "#E8604F", "#FFC94A", "#3FB8AC", "#7E63C4", "#F08A3C", "#6DB56F", "#3E8FD0", "#F58FA8"
CORES = (VERM, AMAR, TURQ, ROXO, LAR, VERDE, AZUL, ROSA)
SOLTAS = {}
LEVE = [False]                                                          # cenários grandes (rua, escola, praça): menos pontos nas peças pequenas
rad = math.radians


# ---------------------------------------------------------------- formas
def cx(c, t, cor, b=0.02, s=None, nome="p", **k):
    b = min(b, min(t) / 2.02); return box(nome, c, t, cor, b, segs=s or ((2 if max(t) > 0.45 and sorted(t)[1] > 0.30 else 1) if LEVE[0] else (3 if max(t) > 0.45 else 2)), **k)


def cl(c, r, h, cor, b=0.01, v=None, eixo="Z", r2=None, nome="p", **k):
    v = v or (40 if r > 0.25 else 24 if r > 0.05 else 12); return cyl(nome, c, r, h, cor, min(b, r / 2.1, h / 2.1), max(8, round(v * (0.8 if LEVE[0] and v > 10 else 1))), eixo, r2, segs=1 if LEVE[0] else 2, **k)


def bl(c, r, cor, esc=(1, 1, 1), n=None, nome="p", **k):
    n = n or (32 if r > 0.4 else 22 if r > 0.1 else 14); n = max(10, round(n * 0.82)) if LEVE[0] else n; me = bpy.data.meshes.new(nome); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=n, v_segments=max(8, n * 3 // 5), radius=r); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(nome, me); o.location = c; o.scale = esc; return B._finish(o, cor, 0, **k)


def prisma(pts, y0, y1, cor, nome="p", b=0.0, **k):
    """contorno no plano x, z esticado de y0 a y1 (telhado, seta, placa)"""
    me = bpy.data.meshes.new(nome); n = len(pts); V = [(x, y0, z) for x, z in pts] + [(x, y1, z) for x, z in pts]; F = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [((i + 1) % n, i, n + i, n + (i + 1) % n) for i in range(n)]; me.from_pydata(V, [], F); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(nome, me); B._finish(o, cor, b, segs=2, **k)
    if not b:
        for p in me.polygons:
            p.use_smooth = False
    return o


def gira(o, x=0, y=0, z=0):
    o.rotation_euler = (rad(x), rad(y), rad(z)); return o


def texto(t, c, alt, cor, giro=(90, 0, 0), prof=0.012, emit=0.0, peso=0.02, nome="p"):
    """letreiro de verdade, em relevo; alt = altura das letras"""
    f = bpy.data.fonts.get("Fredoka") or bpy.data.fonts.load(FONTE); f.name = "Fredoka"; d = bpy.data.curves.new(nome, "FONT"); d.body = t; d.font = f; d.size = alt * 1.38; d.align_x = "CENTER"; d.align_y = "CENTER"; d.extrude = prof; d.offset = min(peso, 0.012) * alt; d.resolution_u = 3; d.space_line = 0.95; o = bpy.data.objects.new(nome, d); o.location = c; o.rotation_euler = tuple(rad(a) for a in giro); link(o); d.materials.append(mat(cor, 0.8, emit)); return o


class Em:
    """tudo o que for criado aqui dentro gira (graus) e vai para o lugar o"""
    def __init__(s, o=(0, 0, 0), ang=0.0, k=1.0):
        s.M = Matrix.Translation(o) @ Matrix.Rotation(rad(ang), 4, "Z") @ Matrix.Scale(k, 4)

    def __enter__(s):
        s.a = set(bpy.data.objects); return s

    def __exit__(s, *_):
        for o in set(bpy.data.objects) - s.a:
            o.matrix_basis = s.M @ o.matrix_basis


class Solta(Em):
    """peça que se mexe: criada em volta do eixo (0, 0, 0); o lugar do eixo é eixo"""
    def __init__(s, nome, eixo=(0, 0, 0), ang=0.0):
        Em.__init__(s); s.n, s.eixo, s.ang = nome, eixo, ang

    def __exit__(s, *_):
        SOLTAS[s.n] = (tuple(s.eixo), s.ang, [o for o in set(bpy.data.objects) - s.a])
        for o in SOLTAS[s.n][2]:
            o.name = "solta_" + s.n


def arco(pts, r, cor, nome="p", v=8, fecha=False, **k):
    """cano, fio, corrimão: tubo que passa pelos pontos"""
    d = bpy.data.curves.new(nome, "CURVE"); d.dimensions = "3D"; d.bevel_depth = r; d.bevel_resolution = max(1, v // 4); s = d.splines.new("POLY"); s.points.add(len(pts) - 1); s.use_cyclic_u = fecha
    for q, p in zip(s.points, pts):
        q.co = (*p, 1)
    o = bpy.data.objects.new(nome, d); link(o); d.materials.append(mat(cor, 0.7, k.get("emit", 0.0))); d.use_fill_caps = True; return o


# ---------------------------------------------------------------- partes de sala
def parede(eixo, onde, a, b, z1, cor, vaos=(), esp=0.14, z0=0.0, dentro=1):
    """parede reta com buracos; eixo "x" = corre em X no y = onde; vaos = (a, b, z0, z1); a espessura cresce para fora (dentro = sinal do lado da sala)"""
    c = onde - dentro * esp / 2; P = lambda u0, u1, v0, v1: (cx(((u0 + u1) / 2, c, (v0 + v1) / 2), (u1 - u0, esp, v1 - v0), cor, 0) if eixo == "x" else cx((c, (u0 + u1) / 2, (v0 + v1) / 2), (esp, u1 - u0, v1 - v0), cor, 0)) if u1 - u0 > 1e-4 and v1 - v0 > 1e-4 else None; u = a
    for va, vb, vz0, vz1 in sorted(vaos):
        P(u, va, z0, z1); P(va, vb, z0, vz0); P(va, vb, vz1, z1); u = vb
    P(u, b, z0, z1)


def rodape(eixo, onde, a, b, dentro=1, z=0.07, h=0.14, cor=CREME, vaos=(), prof=0.035):
    u = a
    for va, vb in sorted(vaos) + [(b, b)]:
        if va - u > 0.01:
            c = onde + dentro * prof / 2; cx(((u + va) / 2, c, z), (va - u, prof, h), cor, 0.01) if eixo == "x" else cx((c, (u + va) / 2, z), (prof, va - u, h), cor, 0.01)
        u = vb


def janela(eixo, onde, a, b, z0, z1, dentro=1, cor=CREME, bv=1, bh=1, cortina=None, peitoril=True, vidro=None):
    """moldura de janela num vão; bv, bh = travessas"""
    P = lambda u, v, lu, lv, p, d=0.0, c=cor, bb=0.012: cx((u, onde + dentro * d, v), (lu, p, lv), c, bb) if eixo == "x" else cx((onde + dentro * d, u, v), (p, lu, lv), c, bb); w, h = b - a, z1 - z0; cu, cv = (a + b) / 2, (z0 + z1) / 2
    for u in (a - 0.035, b + 0.035):
        P(u, cv, 0.09, h + 0.16, 0.10, 0.0)
    P(cu, z1 + 0.035, w + 0.16, 0.09, 0.10); P(cu, z0 - 0.035, w + 0.24, 0.07, 0.20 if peitoril else 0.10, 0.04 if peitoril else 0)
    for i in range(1, bv + 1):
        P(a + w * i / (bv + 1), cv, 0.045, h, 0.045, -0.05)
    for i in range(1, bh + 1):
        P(cu, z0 + h * i / (bh + 1), w, 0.045, 0.05, -0.05)
    if vidro:
        P(cu, cv, w, h, 0.01, -0.07, vidro, 0)
    if cortina:
        n = 6
        for lado, u in ((1, a - 0.10), (-1, b + 0.10)):
            for i in range(n):
                q = u + lado * (0.052 * i); c = (q, onde + dentro * (0.13 + 0.025 * (i % 2)), cv - 0.02) if eixo == "x" else (onde + dentro * (0.13 + 0.025 * (i % 2)), q, cv - 0.02); cl(c, 0.040, h + 0.42, cortina[i % len(cortina)], 0.0, 14)
        arco([(a - 0.3, onde + dentro * 0.14, z1 + 0.21), (b + 0.3, onde + dentro * 0.14, z1 + 0.21)] if eixo == "x" else [(onde + dentro * 0.14, a - 0.3, z1 + 0.21), (onde + dentro * 0.14, b + 0.3, z1 + 0.21)], 0.018, MAD3)


def quadro(eixo, onde, u, z, w, h, moldura, fundo, dentro=1, desenho=None, cor2="#FFE9B8"):
    """quadrinho na parede com um desenho simples"""
    def P(du, dz, lu, lv, d, c, bb=0.0):
        return cx((u + du, onde + dentro * d, z + dz), (lu, 0.02, lv), c, bb) if eixo == "x" else cx((onde + dentro * d, u + du, z + dz), (0.02, lu, lv), c, bb)

    def D(du, dz, r, d, c):
        return cl((u + du, onde + dentro * d, z + dz), r, 0.012, c, 0, 28, "Y") if eixo == "x" else cl((onde + dentro * d, u + du, z + dz), r, 0.012, c, 0, 28, "X")
    o = cx((u, onde + dentro * 0.022, z), (w, 0.044, h), moldura, 0.012) if eixo == "x" else cx((onde + dentro * 0.022, u, z), (0.044, w, h), moldura, 0.012); P(0, 0, w - 0.09, h - 0.09, 0.040, fundo); k = min(w, h)
    if desenho == "sol":
        D(-0.10 * w, 0.10 * h, k * 0.20, 0.052, cor2); P(0, -h * 0.28, w - 0.09, h * 0.36 - 0.045, 0.053, VERDE)
    elif desenho == "bolas":
        for a, b, r, c in ((-0.18, 0.12, 0.17, VERM), (0.16, 0.16, 0.12, AMAR), (0.04, -0.16, 0.20, TURQ)):
            D(a * w, b * h, k * r, 0.052 + r * 0.02, c)
    elif desenho == "listras":
        for i in range(4):
            P(0, h * (0.30 - 0.19 * i), (w - 0.2) * (1 - 0.17 * i), h * 0.09, 0.052, CORES[(i * 3 + 1) % 8])
    elif desenho == "flor":
        P(0, -h * 0.18, w * 0.05, h * 0.36, 0.050, VERDE)
        for i in range(6):
            D(math.cos(i * 1.047) * k * 0.15, h * 0.10 + math.sin(i * 1.047) * k * 0.15, k * 0.10, 0.054, cor2)
        D(0, h * 0.10, k * 0.09, 0.060, LAR)
    elif desenho == "estrela":
        for i in range(5):
            D(math.cos(i * 1.257 + 1.571) * k * 0.15, math.sin(i * 1.257 + 1.571) * k * 0.15, k * 0.11, 0.053, cor2)
        D(0, 0, k * 0.17, 0.056, cor2)
    return o


def livros(x0, y, z0, n, seed=1, prof=0.17, ang=0.0, alto=(0.17, 0.27)):
    r = random.Random(seed); x = 0.0
    with Em((x0, y, z0), ang):
        for i in range(n):
            w, h = r.uniform(0.028, 0.055), r.uniform(*alto); cx((x + w / 2, 0, h / 2), (w, prof, h), CORES[(i * 3 + seed) % 8] if r.random() > 0.15 else CREME, 0.006); x += w + 0.004


def planta(x, y, z=0.0, k=1.0, vaso=TURQ, tipo=0, seed=1):
    """vaso com folhas"""
    r = random.Random(seed); cl((x, y, z + 0.16 * k), 0.12 * k, 0.32 * k, vaso, 0.015, r2=0.165 * k); cl((x, y, z + 0.315 * k), 0.172 * k, 0.05 * k, CREME, 0.01); cl((x, y, z + 0.33 * k), 0.15 * k, 0.03 * k, "#6B3F22", 0)
    if tipo == 0:
        for i in range(12):
            a = i * 2.399; q = 0.22 + 0.62 * ((i * 7) % 12) / 12; L = (0.42 - 0.12 * q) * k; o = bl((x + math.cos(a) * L * math.sin(q), y + math.sin(a) * L * math.sin(q), z + 0.36 * k + L * math.cos(q)), L, ("#5DAE63", "#7CC97A", "#4C9C58")[i % 3], (0.22, 0.08, 1.0), 16); o.rotation_euler = (Matrix.Rotation(a, 3, "Z") @ Matrix.Rotation(q, 3, "Y")).to_euler()
    else:
        for i in range(14):
            a = i * 2.399; q = 0.05 + 0.18 * math.sqrt(i / 14); bl((x + math.cos(a) * q * k, y + math.sin(a) * q * k, z + (0.44 + 0.16 * r.random() + 0.12 * (1 - q / 0.23)) * k), (0.10 + 0.03 * r.random()) * k, ("#5DAE63", "#7CC97A", "#4C9C58")[i % 3])
        for i in range(5 if tipo == 2 else 0):
            a = i * 1.257 + 0.4; bl((x + math.cos(a) * 0.2 * k, y + math.sin(a) * 0.2 * k, z + (0.62 + 0.05 * (i % 2)) * k), 0.055 * k, (ROSA, AMAR, VERM)[i % 3])


def mesa(x, y, w, d, h, cor=MAD, perna=MAD2, ang=0.0, esp=0.055, toalha=None):
    with Em((x, y, 0), ang):
        cx((0, 0, h - esp / 2), (w, d, esp), cor, 0.018)
        if toalha:
            cx((0, 0, h + 0.004), (w * 0.72 if w > 1.4 else w + 0.03, d + 0.03, 0.014), toalha, 0.004)
            for s in (-1, 1):
                cx((0, s * (d / 2 + 0.016), h - 0.10), (w * 0.72 if w > 1.4 else w + 0.03, 0.012, 0.22), toalha, 0.004)
        for sx in (-1, 1):
            for sy in (-1, 1):
                cl((sx * (w / 2 - 0.09), sy * (d / 2 - 0.09), (h - esp) / 2), 0.032, h - esp, perna, 0.006, 16, r2=0.040)


def cadeira(x, y, ang=0.0, cor=TURQ, perna=MAD2, h=0.45, nome="p"):
    """assento virado para -Y quando ang = 0 (encosto em +Y)"""
    with Em((x, y, 0), ang):
        cx((0, 0, h), (0.44, 0.42, 0.05), cor, 0.02); cx((0, 0.20, h + 0.40), (0.42, 0.04, 0.30), cor, 0.018)
        for sx in (-0.18, 0.18):
            cl((sx, 0.20, h + 0.14), 0.018, 0.30, perna, 0.004, 12)
            for sy in (-0.17, 0.18):
                cl((sx, sy, h / 2), 0.018, h, perna, 0.004, 12, r2=0.022)


def luminaria(x, y, z, teto, r=0.24, cor=AMAR, emit=0.7, tipo=0):
    cl((x, y, (z + teto) / 2 + 0.08), 0.008, teto - z - 0.10, MAD3, 0)
    if tipo == 0:
        cl((x, y, z), r, r * 0.72, cor, 0.01, r2=r * 0.35); bl((x, y, z - r * 0.36), r * 0.42, "#FFF6DC", n=18, emit=emit * 2)
    else:
        bl((x, y, z), r, "#FFF0C8", (1, 1, 0.85), emit=emit)
        for k in range(5):
            cl((x, y, z + (k - 2) * r * 0.30), r * 1.015 * math.cos((k - 2) * 0.36), 0.006, "#E8B860", 0, 40)


def bandeirinhas(a, b, n, queda=0.25, tam=0.17, seed=0, fio=CREME):
    """varal de bandeirinhas de a até b"""
    a, b = Vector(a), Vector(b); P = [a.lerp(b, i / 30) - Vector((0, 0, queda * (1 - (2 * i / 30 - 1) ** 2))) for i in range(31)]; arco([tuple(p) for p in P], 0.006, fio, v=4); d = (b - a).normalized()
    for i in range(n):
        t = (i + 0.5) / n; p = a.lerp(b, t) - Vector((0, 0, queda * (1 - (2 * t - 1) ** 2))); me = bpy.data.meshes.new("band"); u = d * tam / 2; w = Vector((-d.y, d.x, 0)) * 0.004; V = [p - u, p + u, p - Vector((0, 0, tam * 1.15))]; me.from_pydata([tuple(v - w) for v in V] + [tuple(v + w) for v in V], [], [(2, 1, 0), (3, 4, 5), (1, 4, 3, 0), (2, 5, 4, 1), (0, 3, 5, 2)]); me.update(); me.materials.append(mat(CORES[(i + seed) % 8])); link(bpy.data.objects.new("p", me))


def porta(nome, eixo, w, h, cor, cor2=None, ang=0.0, lado=1, bola=AMAR, vidro=None):
    """folha de porta solta: dobradiça na origem, folha para +X * lado; ang = giro do conjunto quando fechada"""
    cor2 = cor2 or cor; L = lado
    with Solta(nome, eixo, ang):
        cx((L * w / 2, 0, h / 2), (w - 0.012, 0.05, h - 0.012), cor, 0.01)
        for z, hh in ((h * 0.26, h * 0.34), (h * 0.70, h * 0.40)):
            for sy in (-1, 1):
                if vidro and z > h * 0.5:
                    cx((L * w / 2, sy * 0.028, z), (w * 0.52, 0.02, hh * 0.8), vidro, 0.012)
                else:
                    cx((L * w / 2, sy * 0.028, z), (w * 0.70, 0.02, hh), cor2, 0.012); cx((L * w / 2, sy * 0.036, z), (w * 0.58, 0.02, hh - 0.11), cor, 0.02)
        for sy in (-1, 1):
            bl((L * (w - 0.09), sy * 0.080, h * 0.47), 0.034, bola); cl((L * (w - 0.09), sy * 0.045, h * 0.47), 0.014, 0.05, MAD2, 0, 12, "Y")


def retos(objs=None):
    """caixas sem canto arredondado ficam com as faces retas"""
    for o in objs or bpy.context.scene.objects:
        if o.type == "MESH" and len(o.data.polygons) == 6 and not o.modifiers:
            for p in o.data.polygons:
                p.use_smooth = False


# ---------------------------------------------------------------- lá fora
def ceu_dia(x=0, y=0, r=60, nuvens=9, seed=2, z=9, morros=True, y0=None):
    """nuvens e morros bem longe (o céu mesmo é pintado pelo palco)"""
    g = random.Random(seed)
    for i in range(nuvens):
        a = g.uniform(0, 2 * math.pi) if y0 is None else g.uniform(0.15, math.pi - 0.15); d = r * g.uniform(0.75, 1.0); X, Y, Z = x + d * math.cos(a), y + d * math.sin(a), z + g.uniform(3, 16); k = g.uniform(1.6, 3.2)
        with Em((X, Y, Z), math.degrees(a) - 90):
            for dx, dz, q in ((-1.5, -0.1, 0.72), (-0.55, 0.28, 1.05), (0.55, 0.12, 0.90), (1.45, -0.12, 0.62)):
                bl((dx * k, 0, dz * k), q * k, "#FFFFFF", (1, 0.4, 0.8), 20, "fora_nuvem", emit=1.0)
    if morros:
        for i in range(12):
            a = i * 0.5236 + 0.2; d = r * 0.92; bl((x + d * math.cos(a), y + d * math.sin(a), -r * 0.16), r * g.uniform(0.24, 0.32), ("#8CCB7E", "#79BF74", "#9AD68E")[i % 3], (1, 1, 0.85), 28, "fora_morro", emit=1.0)


def arvore(x, y, k=1.0, folha=("#5DAE63", "#74C274", "#4C9C58"), tronco="#A3683A", seed=1, frutas=None):
    g = random.Random(seed); arco([(x, y, 0), (x + 0.03 * k, y, 0.8 * k), (x - 0.02 * k, y, 1.5 * k)], 0.12 * k, tronco, v=12); cl((x, y, 0.06 * k), 0.20 * k, 0.16 * k, tronco, 0.03, r2=0.13 * k); [arco([(x, y, 1.15 * k), (x + s * 0.45 * k, y + 0.05, 1.65 * k)], 0.05 * k, tronco) for s in (-1, 1)]
    for i, (dx, dy, dz, r) in enumerate(((0, 0, 2.35, 0.85), (-0.62, 0.10, 1.95, 0.58), (0.64, -0.06, 2.0, 0.60), (0.05, -0.45, 1.98, 0.58), (-0.05, 0.45, 2.05, 0.60), (0.32, 0.08, 2.85, 0.52), (-0.36, -0.06, 2.75, 0.50))):
        bl((x + dx * k, y + dy * k, dz * k), r * k * g.uniform(0.94, 1.06), folha[i % 3], (1, 1, 0.94), 26)
    for i in range(9 if frutas else 0):
        a, b = g.uniform(0, 6.28), g.uniform(-0.5, 0.7); bl((x + math.cos(a) * 0.98 * k * math.cos(b), y + math.sin(a) * 0.98 * k * math.cos(b), (2.25 + 0.8 * math.sin(b)) * k), 0.075 * k, frutas)


def arbusto(x, y, k=1.0, folha=("#5DAE63", "#74C274", "#4C9C58"), flor=None, seed=1, z=0.0):
    g = random.Random(seed)
    for i, (dx, dy, r) in enumerate(((0, 0, 0.36), (-0.34, 0.03, 0.27), (0.34, -0.02, 0.28), (0.12, -0.20, 0.25), (-0.15, 0.20, 0.27))):
        bl((x + dx * k, y + dy * k, z + r * 0.72 * k), r * k, folha[i % 3], n=22)
    for i in range(9 if flor else 0):
        a = i * 2.399; q = 0.42 * math.sqrt((i + 0.5) / 9) * k; bl((x + math.cos(a) * q, y + math.sin(a) * q * 0.7, z + (0.52 - 0.22 * (q / k / 0.42)) * k + 0.03), 0.055 * k, flor if isinstance(flor, str) else flor[i % len(flor)], n=12)


def poste(x, y, h=3.4, acesa=False, ang=0, cor="#4A4570"):
    """poste de rua antigo, com lampião"""
    cl((x, y, 0.12), 0.15, 0.24, cor, 0.03, r2=0.10); cl((x, y, h / 2), 0.05, h, cor, 0.01, 18, r2=0.038); cl((x, y, h * 0.32), 0.075, 0.07, cor, 0.015); cl((x, y, h + 0.02), 0.09, 0.06, cor, 0.01)
    cl((x, y, h + 0.24), 0.105, 0.38, "#FFE9A8" if acesa else "#FFF6DC", 0.02, 20, r2=0.17, emit=2.2 if acesa else 0.25); cl((x, y, h + 0.48), 0.22, 0.14, cor, 0.02, r2=0.05); bl((x, y, h + 0.60), 0.045, cor)
    if acesa:
        point((x, y, h + 0.05), 70, "#FFC878", 0.16)


def banco(x, y, ang=0.0, cor=MAD, ferro="#4A4570", w=1.5):
    """banco de praça; quem senta olha para -Y quando ang = 0"""
    with Em((x, y, 0), ang):
        for i in range(3):
            cx((0, -0.16 + 0.155 * i, 0.44), (w, 0.13, 0.045), cor, 0.015)
        for i in range(2):
            gira(cx((0, 0.27 + 0.03 * i, 0.64 + 0.17 * i), (w, 0.04, 0.14), cor, 0.015), -10)
        for s in (-1, 1):
            arco([(s * (w / 2 - 0.14), -0.22, 0.0), (s * (w / 2 - 0.14), -0.20, 0.40), (s * (w / 2 - 0.14), 0.18, 0.41), (s * (w / 2 - 0.14), 0.31, 0.86)], 0.026, ferro); arco([(s * (w / 2 - 0.14), 0.16, 0.40), (s * (w / 2 - 0.14), 0.24, 0.0)], 0.026, ferro)


def cerca(x0, y0, x1, y1, h=0.8, cor=CREME, passo=0.17):
    """cerca de ripas com ponta"""
    L = math.hypot(x1 - x0, y1 - y0); n = max(2, int(L / passo)); a = math.degrees(math.atan2(y1 - y0, x1 - x0))
    with Em((x0, y0, 0), a):
        for z in (h * 0.34, h * 0.72):
            cx((L / 2, 0.022, z), (L, 0.03, 0.06), cor, 0.008)
        for i in range(n):
            u = L * (i + 0.5) / n; w = passo * 0.62; prisma([(u - w / 2, 0.03), (u + w / 2, 0.03), (u + w / 2, h * 0.88), (u, h), (u - w / 2, h * 0.88)], -0.022, 0.006, cor)


def carro(x, y, ang=0.0, cor=VERM, k=1.0):
    with Em((x, y, 0), ang, k):
        cx((0, 0, 0.55), (3.3, 1.5, 0.56), cor, 0.22, 5); cx((-0.12, 0, 1.02), (1.95, 1.34, 0.62), cor, 0.24, 5)
        for s in (-1, 1):
            cx((-0.52, s * 0.665, 1.06), (0.70, 0.03, 0.36), "#BFE6F5", 0.08); cx((0.32, s * 0.665, 1.06), (0.70, 0.03, 0.36), "#BFE6F5", 0.08)
            for dx in (-1.02, 1.02):
                cl((dx, s * 0.70, 0.33), 0.33, 0.20, "#2F2B45", 0.05, 32, "Y"); cl((dx, s * 0.81, 0.33), 0.17, 0.03, "#EFE9F2", 0.01, 24, "Y")
            bl((1.62, s * 0.50, 0.60), 0.13, "#FFF3B0", (0.5, 1, 1), emit=0.35); cx((-1.64, s * 0.52, 0.62), (0.05, 0.24, 0.13), "#D8433A", 0.02)
        gira(cx((0.88, 0, 1.04), (0.03, 1.10, 0.44), "#BFE6F5", 0.08), 0, -18); gira(cx((-1.12, 0, 1.04), (0.03, 1.10, 0.40), "#BFE6F5", 0.08), 0, 14); cx((1.66, 0, 0.36), (0.10, 1.30, 0.14), "#EFE9F2", 0.03); cx((-1.66, 0, 0.36), (0.10, 1.30, 0.14), "#EFE9F2", 0.03)


def bicicleta(x, y, ang=0.0, cor=VERM, z=0.0):
    with Em((x, y, z), ang):
        for s in (-0.52, 0.52):
            arco([(s + 0.32 * math.cos(a * math.pi / 14), 0, 0.33 + 0.32 * math.sin(a * math.pi / 14)) for a in range(28)], 0.028, "#2F2B45", fecha=True); cl((s, 0, 0.33), 0.045, 0.07, "#EFE9F2", 0.01, 14, "Y")
            for i in range(6):
                a = i * math.pi / 6; arco([(s - 0.30 * math.cos(a), 0, 0.33 - 0.30 * math.sin(a)), (s + 0.30 * math.cos(a), 0, 0.33 + 0.30 * math.sin(a))], 0.005, "#EFE9F2", v=4)
        for a, b in (((-0.52, 0.33), (-0.10, 0.33)), ((-0.10, 0.33), (-0.22, 0.78)), ((-0.52, 0.33), (-0.20, 0.70)), ((-0.10, 0.33), (0.34, 0.74)), ((-0.21, 0.72), (0.33, 0.78)), ((0.52, 0.33), (0.31, 0.92))):
            arco([(a[0], 0, a[1]), (b[0], 0, b[1])], 0.024, cor)
        cx((-0.24, 0, 0.83), (0.26, 0.13, 0.06), "#3A2A5C", 0.03); arco([(0.40, -0.24, 0.96), (0.31, -0.10, 0.94), (0.31, 0.10, 0.94), (0.40, 0.24, 0.96)], 0.018, "#3A2A5C"); cx((0.56, 0, 0.80), (0.24, 0.30, 0.20), MAD, 0.03)
