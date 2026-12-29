"""Quarto em 3D do personagem sem nome, completo dos quatro lados: a câmera pode andar por ele inteiro.

Só monta as peças e as lâmpadas. Quem grava a luz é blender/assar.py; quem filma é blender/previa_ep08.py.
Mundo: X direita, Y para a porta, Z para cima. A cama fica no meio; a cabeceira em Y = -3,6.
"""
import os, sys, math, random
import bpy, bmesh
from mathutils import Euler, Vector, noise
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sets as B
from sets import box, cyl, sphere, area, sun, mat, link, arg

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
X0, X1, Y0, Y1, Z1 = -2.6, 2.6, -3.7, 2.0, 2.7
PORTA = (0.25, 1.17, 2.08)                        # x da esquerda, x da direita, altura
JAN = (-1.9, 0.95, 0.85, 2.2)                    # y0, y1, z0, z1 na parede da esquerda
ESP = dict(y=-0.45, z0=0.14, z1=1.86, w=0.84, x=X1 - 0.09)


def espelhado(rough=0.0):
    m = bpy.data.materials.new("espelho"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.9, 0.94, 0.96, 1); b.inputs["Metallic"].default_value = 1.0; b.inputs["Roughness"].default_value = rough
    return m


def paredes():
    P, P2, R = "#74B4D8", "#5E9FC4", "#FBF3E4"
    e = 0.12
    for i in range(20):                             # tábuas do chão
        for j in range(4):
            x = X0 + 0.13 + i * 0.262; c = ("#D79A62", "#C98A54", "#E0A66E")[(i * 2 + j) % 3]
            box("tab", (x, Y0 + 0.9 + j * 1.55 - (0.7 if i % 2 else 0), -0.02), (0.256, 1.54, 0.04), c, 0.006)
    box("sub", (0, 0, -0.08), (8, 12, 0.06), "#6B3F22", 0)
    box("teto", (0, (Y0 + Y1) / 2, Z1 + 0.05), (X1 - X0 + 0.4, Y1 - Y0 + 0.4, 0.1), "#FFF3DF", 0)
    # parede da porta
    a, b, h = PORTA
    box("p1", ((X0 + a) / 2, Y1 + e / 2, Z1 / 2), (a - X0, e, Z1), P, 0); box("p2", ((b + X1) / 2, Y1 + e / 2, Z1 / 2), (X1 - b, e, Z1), P, 0)
    box("p3", ((a + b) / 2, Y1 + e / 2, (h + Z1) / 2), (b - a, e, Z1 - h), P, 0)
    # parede da janela
    y0, y1, z0, z1 = JAN
    box("j1", (X0 - e / 2, (Y0 + y0) / 2, Z1 / 2), (e, y0 - Y0, Z1), P, 0); box("j2", (X0 - e / 2, (y1 + Y1) / 2, Z1 / 2), (e, Y1 - y1, Z1), P, 0)
    box("j3", (X0 - e / 2, (y0 + y1) / 2, z0 / 2), (e, y1 - y0, z0), P, 0); box("j4", (X0 - e / 2, (y0 + y1) / 2, (z1 + Z1) / 2), (e, y1 - y0, Z1 - z1), P, 0)
    box("pd", (X1 + e / 2, (Y0 + Y1) / 2, Z1 / 2), (e, Y1 - Y0, Z1), P, 0); box("pc", (0, Y0 - e / 2, Z1 / 2), (X1 - X0, e, Z1), P2, 0)
    for x in (X0 - e / 2 - 0.02, X1 + e / 2 + 0.02):    # cantos bem fechados, senão o sol vaza
        for y in (Y0 - e / 2 - 0.02, Y1 + e / 2 + 0.02):
            box("canto", (x, y, Z1 / 2), (e + 0.04, e + 0.04, Z1 + 0.1), P, 0)
    for z, hh, c in ((0.07, 0.14, R), (Z1 - 0.05, 0.1, R)):
        for sx in (-1, 1):
            box("rod", (sx * (X1 - 0.02), (Y0 + Y1) / 2, z), (0.04, Y1 - Y0, hh), c, 0.01)
        box("rod", ((X0 + a) / 2, Y1 - 0.02, z), (a - X0, 0.04, hh), c, 0.01); box("rod", ((b + X1) / 2, Y1 - 0.02, z), (X1 - b, 0.04, hh), c, 0.01)
        box("rod", (0, Y0 + 0.02, z), (X1 - X0, 0.04, hh), c, 0.01)
    box("rod", ((a + b) / 2, Y1 - 0.02, Z1 - 0.05), (b - a + 0.02, 0.04, 0.1), R, 0.0)
    # batente e corredor iluminado
    for x in (a - 0.045, b + 0.045):
        box("bat", (x, Y1 - 0.02, h / 2), (0.09, 0.2, h + 0.09), R, 0.012)
    box("bat", ((a + b) / 2, Y1 - 0.02, h + 0.05), (b - a + 0.22, 0.225, 0.11), R, 0.012)
    box("cor", ((a + b) / 2, Y1 + 1.55, 1.3), (4, 0.1, 2.8), "#F3C98B", 0); box("corc", ((a + b) / 2, Y1 + 0.93, -0.012), (4, 1.62, 0.04), "#D9A066", 0)
    box("cort", ((a + b) / 2, Y1 + 0.8, 2.72), (4, 1.6, 0.05), "#FFF3DF", 0)
    sphere("cartaz3", (1.56, Y1 - 0.075, 1.62), 0.13, "#FFC94A", scale=(1, 0.08, 1)); box("quad", (0.72, Y1 + 1.48, 1.5), (0.52, 0.04, 0.42), "#8A5632", 0.012); box("quad2", (0.72, Y1 + 1.455, 1.5), (0.44, 0.02, 0.34), "#FFE9B8", 0)
    sphere("qs", (0.62, Y1 + 1.44, 1.53), 0.07, "#F08A3C", scale=(1, 0.1, 1)); sphere("qm", (0.78, Y1 + 1.44, 1.4), 0.13, "#6DB56F", scale=(1, 0.08, 0.55))
    # janela: moldura, vidraça aberta para o sol, céu e morros lá fora
    cy, cz, w, hz = (y0 + y1) / 2, (z0 + z1) / 2, y1 - y0, z1 - z0
    for y in (y0 - 0.04, y1 + 0.04):
        box("jm", (X0 + 0.01, y, cz), (0.1, 0.09, hz + 0.18), R, 0.012)
    for z in (z0 - 0.045, z1 + 0.045):
        box("jm", (X0 + (0.05 if z < cz else 0.01), cy, z), (0.2 if z < cz else 0.1, w + 0.22, 0.08), R, 0.012)
    [box("jm", (X0 - 0.03, cy + k * w / 6, cz), (0.045, 0.05, hz), R, 0.008) for k in (-1, 1)]; box("jm", (X0 - 0.03, cy, cz + 0.08), (0.062, w, 0.045), R, 0.008)
    box("ceu", (-9, -0.6, 3), (0.05, 22, 14), "#A9DDF7", 0, emit=1.1)
    for y, z, r, c in ((-4, -1.6, 3.2, "#8CCB7E"), (0.5, -2.2, 3.4, "#7BBF72"), (4.6, -1.7, 3.0, "#95D189")):
        sphere("morro", (-8.3, y, z), r, c, scale=(0.12, 1, 1), emit=0.35)
    for y, z, r in ((-1.9, 3.1, 0.34), (-1.45, 3.2, 0.46), (-1.0, 3.08, 0.33), (1.3, 2.55, 0.26), (1.62, 2.62, 0.34), (1.95, 2.54, 0.25)):
        sphere("nuv", (-8.0, y, z), r, "#FFFFFF", scale=(0.2, 1, 0.75), emit=1.0)
    for o in bpy.context.scene.objects:
        if o.name.split(".")[0] in ("ceu", "morro", "nuv"):
            o.visible_shadow = False
    # cortina amarelo-clara presa dos dois lados
    for lado, y in ((-1, y0 - 0.1), (1, y1 + 0.1)):
        for i in range(8):
            cyl("cort", (X0 + 0.14 + 0.03 * (i % 2), y - lado * (0.05 * i - 0.12), cz - 0.02), 0.038, hz + 0.42, ("#FFD36B", "#FFE4A0")[i % 2], 0, verts=18)
    cyl("varao", (X0 + 0.15, cy, z1 + 0.22), 0.018, w + 0.9, "#8A5632", 0, axis="Y")


def colcha(pernas=1.0, nome="colcha"):
    """colcha de retalhos; pernas = 1 com as pernas de quem está na cama por baixo, 0 quando ele já levantou"""
    nx, ny, w, L, y0 = 120, 130, 1.62, 1.34, -2.74
    me = bpy.data.meshes.new(nome); bm = bmesh.new(); vs = []

    def alt(x, y):
        q = (y - y0) / L; z = 0.52 if pernas else 0.55                    # sem as pernas fica mais alta, para o colchão não furar
        for sx, k in ((-1, 0.0), (1, 0.035)):
            cx = sx * (0.12 + 0.05 * q) + 0.01
            fim = 1 / (1 + math.exp((q - 0.66 - k) * 30))
            z += pernas * 0.135 * math.exp(-((x - cx) / 0.105) ** 2) * fim * (1 - 0.25 * q)
            z += pernas * 0.105 * math.exp(-(((x - cx) / 0.115) ** 2 + ((q - 0.60 - k) / 0.080) ** 2) ** 1.7)      # pés
            z += pernas * 0.05 * math.exp(-((x - cx) / 0.12) ** 2 - ((q - 0.30) / 0.1) ** 2)             # joelhos
        z += (0.02 if pernas else 0.07) * noise.noise(Vector((x * 4.2, y * 3.1, 0))) + 0.011 * math.sin(x * 17 + 3 * math.sin(y * 5)) * math.exp(-(x / 0.55) ** 2)
        z += 0.034 * math.exp(-((q - 0.035) / 0.04) ** 2)                                        # dobra de cima
        b = max(0, abs(x) - w / 2 + 0.1) / 0.1                                                  # cai pelas beiradas
        return z - 0.42 * b ** 1.6 if b > 0 else z
    for j in range(ny + 1):
        for i in range(nx + 1):
            x = (i / nx - 0.5) * (w + 0.06); y = y0 + L * j / ny
            vs.append(bm.verts.new((x, y, alt(x, y))))
    P = ("#E8604F", "#FFC94A", "#3FB8AC", "#F6EEE2", "#7E63C4", "#F08A3C")
    for c in P:
        me.materials.append(mat(c, 0.9))
    me.materials.append(mat("#FFF6E4", 0.9))
    for j in range(ny):
        for i in range(nx):
            f = bm.faces.new([vs[j * (nx + 1) + i], vs[j * (nx + 1) + i + 1], vs[(j + 1) * (nx + 1) + i + 1], vs[(j + 1) * (nx + 1) + i]])
            f.smooth = True; pi, pj = i // 15, j // 19
            f.material_index = 6 if (i % 15 == 0 or j % 19 == 0) else (pi * 2 + pj * 5 + (pi * pj) % 3) % 6
    bm.to_mesh(me); bm.free(); return link(bpy.data.objects.new(nome, me))


def cama():
    M, M2 = "#B9713C", "#A05F30"
    box("cabeceira", (0, Y0 + 0.08, 0.62), (1.74, 0.1, 1.24), M, 0.05); box("estrado", (0, -2.55, 0.22), (1.64, 2.2, 0.2), M2, 0.03)
    box("estofado", (0, -2.55, 0.4), (1.56, 2.14, 0.2), "#FBF6EC", 0.07)
    box("pezeira", (0, -1.4, 0.3), (1.74, 0.08, 0.46), M, 0.035); box("pezeira2", (0, -1.4, 0.545), (1.8, 0.11, 0.06), M2, 0.025)
    for sx in (-0.86, 0.86):
        box("poste", (sx, -1.4, 0.32), (0.09, 0.1, 0.64), M2, 0.03); sphere("bola", (sx, -1.4, 0.68), 0.055, M)
    o = box("trav", (-0.03, -3.33, 0.60), (1.02, 0.50, 0.19), "#FFFDF6", 0.092); o.rotation_euler = (0.32, 0, 0.02)
    o = cyl("almofada", (0.60, -3.36, 0.70), 0.20, 0.13, "#FFC94A", 0.055); o.rotation_euler = (math.radians(-62), 0, math.radians(-14))


def moveis():
    r = random.Random(5); Mad, Mad2 = "#E0A35C", "#B9713C"
    # parede da porta: escrivaninha, luminária, livros, prateleira, cartazes
    box("mesa", (-1.35, 1.62, 0.74), (1.75, 0.66, 0.06), Mad, 0.02)
    for x in (-2.15, -0.55):
        box("pe", (x, 1.62, 0.36), (0.07, 0.58, 0.7), Mad2, 0.015)
    box("gav", (-0.86, 1.55, 0.56), (0.5, 0.52, 0.28), "#F6D9A8", 0.02); sphere("pux", (-0.86, 1.27, 0.56), 0.03, "#E2574C")
    cyl("lub", (-1.98, 1.72, 0.785), 0.09, 0.03, "#E8604F", 0.01); cyl("luh", (-1.98, 1.72, 0.96), 0.014, 0.34, "#E8604F", 0); cyl("luc", (-1.94, 1.64, 1.17), 0.15, 0.16, "#E8604F", 0.01, r2=0.07)
    B._livros(-1.6, 0.775, 7, 1.72, ("#7E63C4", "#FFC94A", "#3FB8AC", "#E8604F", "#F6EEE2"), 4)
    cyl("cop", (-1.05, 1.6, 0.83), 0.045, 0.12, "#3FB8AC", 0.01)
    for k, c in enumerate(("#E8604F", "#FFC94A", "#7E63C4")):
        cyl("lap", (-1.05 + (k - 1) * 0.022, 1.6, 0.93), 0.008, 0.16, c, 0)
    box("prat", (-1.3, Y1 - 0.13, 1.5), (1.5, 0.24, 0.045), Mad2, 0.01)
    B._livros(-1.95, 1.525, 9, Y1 - 0.13, ("#E8604F", "#3FB8AC", "#FFC94A", "#7E63C4", "#6DB56F"), 9)
    sphere("globo", (-1.05, Y1 - 0.14, 1.68), 0.12, "#3E8FD0"); sphere("terra", (-1.08, Y1 - 0.17, 1.7), 0.1, "#6DB56F", scale=(0.9, 1, 0.8)); cyl("glb", (-1.05, Y1 - 0.14, 1.545), 0.06, 0.04, Mad2, 0.008)
    cyl("vaso", (-0.72, Y1 - 0.13, 1.58), 0.06, 0.12, "#F08A3C", 0.01, r2=0.075)
    for i in range(9):
        a = i * 0.7; sphere("fol", (-0.72 + math.cos(a) * 0.075, Y1 - 0.13 + math.sin(a) * 0.05, 1.7 + 0.035 * (i % 3)), 0.05, "#5DAE63", scale=(1, 0.6, 1))
    for x, z, w, h, m, f in ((-2.1, 2.05, 0.52, 0.66, "#FFC94A", "#7E63C4"), (-1.45, 2.12, 0.42, 0.5, "#FBF3E4", "#E8604F"), (-0.72, 2.12, 0.62, 0.46, "#3FB8AC", "#FFE9B8"), (1.56, 1.62, 0.46, 0.6, "#FBF3E4", "#3FB8AC")):
        B._quadro(x, z, w, h, m, f, Y1)
    sphere("lua", (-2.05, Y1 - 0.08, 2.12), 0.12, "#FFE9B8", scale=(1, 0.08, 1)); cyl("alvo", (-1.45, Y1 - 0.075, 2.12), 0.13, 0.012, "#FFC94A", 0, axis="Y"); cyl("alvo2", (-1.45, Y1 - 0.085, 2.12), 0.07, 0.012, "#FBF3E4", 0, axis="Y")
    for k, c in enumerate(("#E8604F", "#FFC94A", "#7E63C4")):
        box("faixa", (-0.72, Y1 - 0.08, 2.02 + k * 0.09), (0.46 - 0.1 * k, 0.012, 0.05), c, 0)
    box("cadeira", (-1.45, 1.02, 0.45), (0.44, 0.42, 0.06), "#3FB8AC", 0.03); box("cadenc", (-1.45, 0.83, 0.78), (0.42, 0.05, 0.4), "#3FB8AC", 0.03)
    for sx in (-0.17, 0.17):
        for sy in (-0.16, 0.16):
            box("cp", (-1.45 + sx, 1.02 + sy, 0.21), (0.04, 0.04, 0.44), Mad2, 0.01)
        box("ce", (-1.45 + sx, 0.84, 0.6), (0.04, 0.04, 0.34), Mad2, 0.01)
    # tapete redondo, bola, tênis e blocos no chão
    for rr, c, z in ((1.12, "#F08A3C", 0.008), (0.96, "#FFE9B8", 0.012), (0.8, "#E8604F", 0.016), (0.42, "#FFC94A", 0.02)):
        cyl("tap", (0.2, 0.2, z), rr, 0.012, c, 0, verts=72)
    sphere("bol", (-1.9, 0.55, 0.15), 0.15, "#F08A3C"); cyl("bolf", (-1.9, 0.55, 0.15), 0.152, 0.03, "#FBF3E4", 0)
    # parede do espelho: guarda-roupa, cartaz, cômoda com planta, varal de luzes
    box("guarda", (X1 - 0.3, 1.45, 1.05), (0.58, 1.0, 2.1), "#F3D7A6", 0.03)
    for k in (0, 1):
        box("gp", (X1 - 0.605, 1.21 + k * 0.48, 1.08), (0.03, 0.45, 1.9), "#FBE6BF", 0.02); sphere("gpx", (X1 - 0.635, 1.39 + k * 0.12, 1.05), 0.028, "#E8604F")
    box("comoda", (X1 - 0.24, -1.75, 0.42), (0.46, 0.95, 0.84), "#7E63C4", 0.03)
    for k in range(3):
        box("cg", (X1 - 0.48, -1.75, 0.16 + k * 0.26), (0.03, 0.85, 0.22), "#9A82D8", 0.02)
        for sy in (-0.2, 0.2):
            sphere("cgx", (X1 - 0.5, -1.75 + sy, 0.16 + k * 0.26), 0.024, "#FFC94A")
    cyl("vs", (X1 - 0.24, -1.5, 0.95), 0.1, 0.22, "#E8604F", 0.02, r2=0.12)
    for i in range(16):
        a = i * 2.4; sphere("fo", (X1 - 0.24 + math.cos(a) * 0.13, -1.5 + math.sin(a) * 0.14, 1.12 + 0.03 * (i % 6)), 0.085, ("#5DAE63", "#7CC97A")[i % 2], scale=(1, 0.8, 0.9))
    sphere("urso", (X1 - 0.24, -1.95, 0.97), 0.12, "#C98D57"); sphere("ursoc", (X1 - 0.25, -1.95, 1.14), 0.09, "#C98D57")
    for sy in (-0.07, 0.07):
        sphere("uro", (X1 - 0.25, -1.95 + sy, 1.22), 0.034, "#A66B3E")
    q = X1 - 0.02
    for y, z, w, h, m, f in ((0.62, 1.62, 0.5, 0.64, "#FFC94A", "#FBF3E4"), (-1.72, 1.86, 0.72, 0.5, "#FBF3E4", "#F08A3C")):
        box("qe", (q, y, z), (0.05, w, h), m, 0.012); box("qe2", (q - 0.03, y, z), (0.02, w - 0.09, h - 0.09), f, 0)
    sphere("qe3", (q - 0.045, 0.62, 1.68), 0.12, "#E8604F", scale=(0.08, 1, 1)); sphere("qe4", (q - 0.045, -1.8, 1.8), 0.13, "#FFE9B8", scale=(0.08, 1, 1)); sphere("qe5", (q - 0.05, -1.6, 1.74), 0.11, "#E8604F", scale=(0.08, 1, 1))
    for k in range(26):                             # luzinhas penduradas perto do teto
        t = k / 25; z = 2.5 - 0.11 * abs(math.sin(t * math.pi * 4)); c = ("#FFD36B", "#FF9E7A", "#8FE0D6")[k % 3]
        sphere("lz", (X1 - 0.06, Y0 + 0.3 + t * 4.4, z), 0.03, c, emit=3.0); sphere("lz", (X0 + 0.2 + t * 2.5, Y1 - 0.06, z), 0.028, c, emit=3.0)
    # teto: lustre de papel e estrelas que ele vê quando abre o olho
    cyl("fio", (0.25, -1.3, 2.55), 0.008, 0.3, "#8A5632", 0); sphere("lustre", (0.25, -1.3, 2.26), 0.24, "#FFF0C8", scale=(1, 1, 0.86), emit=0.35)
    for k in range(5):
        a = cyl("ar", (0.25, -1.3, 2.26 + (k - 2) * 0.075), 0.245 * math.cos((k - 2) * 0.36), 0.006, "#E8B860", 0)
    for i in range(22):
        x, y = r.uniform(-1.9, 1.9), r.uniform(-3.2, 0.9); s = r.uniform(0.03, 0.06)
        if abs(x - 0.25) > 0.35 or abs(y + 1.3) > 0.35:
            sphere("est", (x, y, Z1 - 0.005), s, "#FFE27A", scale=(1, 1, 0.12), emit=0.8)


def canto_da_cama():
    """parede da cabeceira: bandeirinhas, cartazes, criado-mudo com abajur e despertador, planta"""
    y = Y0; Mad, Mad2 = "#E0A35C", "#B9713C"
    for x, z, w, h, m, f in ((-1.72, 1.74, 0.66, 0.84, "#FFC94A", "#3E7FC4"), (1.66, 1.88, 0.62, 0.62, "#FBF3E4", "#E8604F")):
        box("ca", (x, y + 0.03, z), (w, 0.05, h), m, 0.012); box("cb", (x, y + 0.06, z), (w - 0.1, 0.02, h - 0.1), f, 0)
    fx, fz = -1.72, 1.76                                          # foguete
    sphere("fogo", (fx, y + 0.074, fz - 0.25), 0.06, "#FFC94A", scale=(0.8, 0.10, 1.5)); sphere("fogo2", (fx, y + 0.080, fz - 0.22), 0.035, "#F08A3C", scale=(0.8, 0.10, 1.4))
    for sx in (-1, 1):
        o = sphere("aleta", (fx + sx * 0.085, y + 0.074, fz - 0.13), 0.06, "#E8604F", scale=(0.62, 0.10, 1.3)); o.rotation_euler = (0, math.radians(-24 * sx), 0)
    sphere("foguete", (fx, y + 0.078, fz), 0.105, "#FBF3E4", scale=(0.86, 0.10, 1.95)); sphere("bico", (fx, y + 0.084, fz + 0.155), 0.056, "#E8604F", scale=(0.86, 0.10, 1.0)); cyl("janelinha", (fx, y + 0.092, fz + 0.03), 0.040, 0.012, "#3FB8AC", 0, axis="Y")
    for x, z, r in ((-1.93, 1.98, 0.022), (-1.52, 2.03, 0.028), (-1.50, 1.60, 0.02), (-1.95, 1.52, 0.026)):
        cyl("estr", (x, y + 0.074, z), r, 0.012, "#FFE9B8", 0, axis="Y")
    cyl("planeta", (1.66, y + 0.074, 1.88), 0.15, 0.012, "#FFC94A", 0, axis="Y"); o = sphere("anel", (1.66, y + 0.080, 1.88), 0.235, "#FBF3E4", scale=(1.0, 0.03, 0.20)); o.rotation_euler = (0, math.radians(-18), 0); cyl("planeta2", (1.66, y + 0.088, 1.925), 0.118, 0.010, "#FFC94A", 0, axis="Y")
    pts = [(-1.18 + 2.36 * i / 40, 2.36 - 0.20 * (1 - (2 * i / 40 - 1) ** 2)) for i in range(41)]                      # bandeirinhas
    for (xa, za), (xb, zb) in zip(pts, pts[1:]):
        o = box("barb", ((xa + xb) / 2, y + 0.05, (za + zb) / 2), (math.hypot(xb - xa, zb - za) + 0.004, 0.01, 0.012), "#FBF3E4", 0); o.rotation_euler = (0, -math.atan2(zb - za, xb - xa), 0)
    for k in range(9):
        x, z = pts[2 + int(k * 4.5)]; c = ("#E8604F", "#FFC94A", "#3FB8AC", "#7E63C4", "#F08A3C")[k % 5]; me = bpy.data.meshes.new("band"); V = [(-0.105, 0, 0), (0.105, 0, 0), (0, 0, -0.25)]
        me.from_pydata([(a, 0.045, b) for a, _, b in V] + [(a, 0.055, b) for a, _, b in V], [], [(2, 1, 0), (3, 4, 5), (1, 4, 3, 0), (2, 5, 4, 1), (0, 3, 5, 2)]); me.update(); me.materials.append(mat(c)); link(bpy.data.objects.new("band", me)).location = (x, y, z)
    nx, ny = 1.27, y + 0.27                                       # criado-mudo
    box("criado", (nx, ny, 0.27), (0.50, 0.44, 0.50), Mad, 0.02); box("criadot", (nx, ny + 0.01, 0.535), (0.56, 0.50, 0.04), Mad2, 0.014)
    for z in (0.17, 0.38):
        box("criadog", (nx, ny + 0.222, z), (0.42, 0.03, 0.18), "#F6D9A8", 0.012); sphere("criadop", (nx, ny + 0.25, z), 0.024, "#E8604F")
    cyl("abb", (nx + 0.10, ny - 0.05, 0.575), 0.085, 0.035, "#3FB8AC", 0.01); cyl("abh", (nx + 0.10, ny - 0.05, 0.69), 0.016, 0.22, "#3FB8AC", 0); cyl("abc", (nx + 0.10, ny - 0.05, 0.89), 0.165, 0.21, "#FFD98A", 0.01, r2=0.10, emit=0.35)
    cyl("desp", (nx - 0.13, ny + 0.06, 0.645), 0.075, 0.06, "#E8604F", 0.01, axis="Y"); cyl("despf", (nx - 0.13, ny + 0.094, 0.645), 0.058, 0.008, "#FFFDF6", 0, axis="Y")
    for a, L in ((35, 0.040), (-60, 0.030)):
        o = box("pont", (nx - 0.13 + math.sin(math.radians(a)) * L / 2, ny + 0.100, 0.645 + math.cos(math.radians(a)) * L / 2), (0.008, 0.004, L), "#3A2A5C", 0); o.rotation_euler = (0, math.radians(a), 0)
    for sx in (-1, 1):
        sphere("sino", (nx - 0.13 + sx * 0.045, ny + 0.06, 0.725), 0.026, "#FFC94A"); box("despp", (nx - 0.13 + sx * 0.04, ny + 0.06, 0.568), (0.016, 0.03, 0.03), "#FFC94A", 0)
    px, py = -1.34, y + 0.30                                      # planta de chão
    cyl("vasoc", (px, py, 0.18), 0.13, 0.34, "#3FB8AC", 0.02, r2=0.18); cyl("vasoa", (px, py, 0.345), 0.186, 0.05, "#FBF3E4", 0.01); cyl("terrav", (px, py, 0.362), 0.16, 0.02, "#6B3F22", 0)
    for i in range(11):
        a = i * 2.399; q = 0.25 + 0.5 * ((i * 7) % 11) / 11; L = 0.36 - 0.10 * q; o = sphere("folhao", (px + math.cos(a) * L * math.sin(q) * 1.05, py + math.sin(a) * L * math.sin(q) * 0.9, 0.38 + L * math.cos(q) * 1.05), L, ("#5DAE63", "#7CC97A", "#4C9C58")[i % 3], scale=(0.23, 0.09, 1.0)); o.rotation_euler = (Euler((0, 0, a)).to_matrix() @ Euler((0, q, 0)).to_matrix()).to_euler()


def fotinhas():
    """fotos instantâneas coladas com fita ao lado do espelho"""
    q = X1 - 0.004
    for y, z, g, ceu, chao, sol, fita in ((0.212, 1.735, 5, "#9FDCF2", "#7CC97A", "#FFC94A", "#E8604F"), (0.196, 1.490, -6, "#F7B7A3", "#E8604F", "#FFF1D6", "#3FB8AC"), (0.216, 1.245, 4, "#5A4A9E", "#3E7FC4", "#FFE9B8", "#FFC94A")):
        a = math.radians(g); gira = lambda dy, dz: (y + dy * math.cos(a) - dz * math.sin(a), z + dy * math.sin(a) + dz * math.cos(a)); P_ = []
        P_.append(box("inst", (q - 0.004, y, z), (0.008, 0.168, 0.200), "#FFFDF6", 0)); yy, zz = gira(0, 0.014); P_.append(box("insf", (q - 0.010, yy, zz), (0.006, 0.136, 0.134), ceu, 0))
        yy, zz = gira(0, -0.034); P_.append(box("insc", (q - 0.014, yy, zz), (0.004, 0.136, 0.038), chao, 0)); yy, zz = gira(-0.030, 0.042); P_.append(cyl("inss", (q - 0.015, yy, zz), 0.021, 0.006, sol, 0, axis="X"))
        yy, zz = gira(0, 0.100); P_.append(box("insa", (q - 0.012, yy, zz), (0.006, 0.070, 0.026), fita, 0))
        for o in P_:
            if not o.name.startswith("inss"):
                o.rotation_euler = (a, 0, 0)


def espelho():
    e = ESP; cz, h = (e["z0"] + e["z1"]) / 2, e["z1"] - e["z0"]; raio = 0.2

    def forma(nome, w, h, r, x, esp, material):
        """retângulo de cantos bem redondos, em pé na parede"""
        me = bpy.data.meshes.new(nome); bm = bmesh.new(); pts = []
        for cx, cz_, a0 in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
            for k in range(13):
                a = math.radians(a0 + k * 7.5); pts.append((cx + r * math.cos(a), cz_ + r * math.sin(a)))
        f = bm.faces.new([bm.verts.new((0, y, z)) for y, z in pts])
        if esp:
            g = bmesh.ops.extrude_face_region(bm, geom=[f]); bmesh.ops.translate(bm, verts=[v for v in g["geom"] if isinstance(v, bmesh.types.BMVert)], vec=(-esp, 0, 0))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
        o = bpy.data.objects.new(nome, me); o.location = (x, e["y"], cz); link(o); me.materials.append(material); return o
    o = forma("moldura", e["w"] + 0.15, h + 0.15, raio + 0.07, X1 - 0.02, 0.055, mat("#E0A35C", 0.55)); md = o.modifiers.new("b", "BEVEL"); md.width = 0.018; md.segments = 4; md.limit_method = "ANGLE"
    forma("filete", e["w"] + 0.035, h + 0.035, raio + 0.017, X1 - 0.076, 0.004, mat("#8A5632", 0.6))
    forma("vidro", e["w"], h, raio, e["x"], 0, espelhado())


def porta(abre):
    """abre: 0 fechada, 1 aberta (para dentro do quarto, dobradiça na direita)"""
    a, b, h = PORTA; eixo = bpy.data.objects.new("eixo", None); link(eixo); eixo.location = (b, Y1 - 0.04, 0)
    w = b - a
    P = [box("folha", (-w / 2, 0, h / 2), (w - 0.012, 0.05, h - 0.012), "#F2E3C6", 0.01)]
    for z, hh in ((0.52, 0.72), (1.45, 0.88)):
        for sy in (-1, 1):
            P.append(box("alm", (-w / 2, sy * 0.028, z), (w - 0.26, 0.02, hh), "#E3CDA3", 0.012)); P.append(box("alm2", (-w / 2, sy * 0.036, z), (w - 0.36, 0.02, hh - 0.1), "#F2E3C6", 0.02))
    for sy in (-1, 1):
        P.append(sphere("mac", (-w + 0.09, sy * 0.075, 1.0), 0.034, "#E0A35C")); P.append(cyl("mac2", (-w + 0.09, sy * 0.045, 1.0), 0.016, 0.05, "#B9713C", 0, axis="Y"))
    for o in P:
        o.parent = eixo
    eixo.rotation_euler = (0, 0, math.radians(104 * abre)); return eixo


def remates():
    """soleira da porta e as laterais do vão, que tapam o encontro da parede com o batente"""
    a, b, h = PORTA; box("soleira", ((a + b) / 2, Y1 + 0.01, 0.001), (b - a, 0.27, 0.014), "#E6A163", 0.003)
    for x in (a + 0.004, b - 0.004):
        box("marco", (x, Y1 + 0.055, h / 2), (0.012, 0.15, h), "#FFDDB4", 0)


def luzes():
    B.set_world("#D6E9F7", 0.75)
    L = [sun((0, -57, 10), 12, "#FFC27E", 1.0)]
    L.append(area((0.2, -0.9, 2.55), (0, 0, 0), 2.6, 44, "#FFEBD0"))                     # teto
    L.append(area((-2.3, -0.7, 1.6), (0, -78, 0), 1.6, 60, "#FFE6C0"))                   # janela
    L.append(area((0, -1.9, 2.5), (0, 0, 0), 1.3, 40, "#FFEFDD")); L.append(area((0.4, 1.2, 1.9), (-74, 0, 0), 1.2, 16, "#FFE9D2"))            # cama e parede da cabeceira
    for l in L[-2:]:
        l.data.spread = math.radians(125)                                                 # sem risco de luz no teto
    L.append(area((0.72, Y1 + 0.75, 2.6), (0, 0, 0), 0.9, 46, "#FFD49A"))                # corredor
    for l in L + [o for o in bpy.context.scene.objects if o.type == "LIGHT"]:
        l.visible_camera = False; l.visible_glossy = False


def retos():
    """caixas sem canto arredondado ficam com as faces retas (sem isso a luz escorre pelas paredes)"""
    for o in bpy.context.scene.objects:
        if o.type == "MESH" and len(o.data.polygons) == 6 and not o.modifiers:
            for p in o.data.polygons:
                p.use_smooth = False
