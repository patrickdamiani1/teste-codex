"""Cenários de dentro d'água do EP09 completo: a cidade dos peixes, o mar aberto e o escritório dos Achados e Perdidos (dentro do navio).

Quem grava a luz é blender/assar_cenario.py; a cor da água de cada um está em blender/mar9.py.
"""
from kit8 import *
import cenarios9 as C9
from cenarios8 import tabuas
from cenarios9 import malha, torno, pedra, galho, leque, esponja, cerebro, coral_mesa, anemona, estrela_mar, concha, alga_parada, terreno, ruido, chao_recife
from cenarios9_info import ALTO

PK, LA, AM, RX, VM, TQ, AZ, VD = "#FF6FA5", "#FF8F3F", "#FFD04A", "#9A6BE8", "#F0503F", "#35D0BC", "#4C9CF0", "#7BD35F"


# ---------------------------------------------------------------- coisas perdidas
def coisa(o, tipo, k=1.0, ang=None):
    """uma coisa perdida qualquer, de pé na prateleira (origem no meio da base); tipo = número"""
    g = random.Random(tipo * 7 + 3); C = CORES[(tipo * 5 + 1) % 8]; C2 = CORES[(tipo * 3 + 4) % 8]; t = tipo % 26
    with Em(o, g.uniform(-22, 22) if ang is None else ang, k):
        if t in (0, 1, 2, 3):                                       # chinelo em pé (sempre um pé só)
            gira(bl((0, 0, 0.19), 0.19, "#FFFDF6", (0.46, 0.12, 1.0), 20), -8); gira(bl((0, -0.020, 0.19), 0.178, C, (0.435, 0.11, 0.985), 18), -8); arco([(-0.075, -0.045, 0.17), (-0.03, -0.075, 0.25), (0, -0.055, 0.30), (0.03, -0.075, 0.25), (0.075, -0.045, 0.17)], 0.015, C2 if C2 != C else "#FFFDF6", v=6)
        elif t == 4:                                                # ursinho
            c = ("#C98A4A", "#E2A968", "#B98AD8")[tipo % 3]; bl((0, 0, 0.12), 0.12, c, (1, 0.85, 1.05), 16); bl((0, -0.01, 0.30), 0.10, c, n=16); [bl((s * 0.075, 0, 0.385), 0.040, c, (1, 0.6, 1), 12) for s in (-1, 1)]; [bl((s * 0.11, -0.05, 0.15), 0.045, c, (0.8, 0.8, 1.4), 10) for s in (-1, 1)]; [bl((s * 0.07, -0.09, 0.04), 0.052, c, (0.9, 1.3, 0.9), 10) for s in (-1, 1)]; bl((0, -0.085, 0.28), 0.042, "#FFE9C8", n=12); bl((0, -0.122, 0.295), 0.014, "#2B1C28", n=8); [bl((s * 0.036, -0.088, 0.335), 0.012, "#2B1C28", n=8) for s in (-1, 1)]
        elif t == 5:                                                # bola
            bl((0, 0, 0.15), 0.15, C, n=22); [arco([(0.152 * math.cos(a) * math.cos(b), 0.152 * math.sin(a) * math.cos(b), 0.15 + 0.152 * math.sin(b)) for b in [(-1.5 + 3 * q / 10) for q in range(11)]], 0.008, "#FFFDF6", v=4) for a in (0.3, 1.35, 2.4, 3.45, 4.5, 5.55)]
        elif t == 6:                                                # rádio
            cx((0, 0, 0.13), (0.38, 0.14, 0.26), C, 0.03); [cl((s * 0.10, -0.075, 0.12), 0.065, 0.02, "#3A3358", 0, 18, "Y") for s in (-1, 1)]; cx((0, -0.075, 0.215), (0.28, 0.01, 0.04), "#FFF3DC", 0); arco([(0.15, 0, 0.26), (0.24, 0, 0.46)], 0.006, "#DADDEB", v=4)
        elif t == 7:                                                # relógio despertador
            cl((0, 0, 0.14), 0.12, 0.07, C, 0.01, 22, "Y"); cl((0, -0.04, 0.14), 0.10, 0.01, "#FFFDF6", 0, 22, "Y"); arco([(0, -0.05, 0.21), (0, -0.05, 0.14), (0.05, -0.05, 0.17)], 0.008, "#2B1C28", v=4); [bl((s * 0.075, 0, 0.27), 0.045, C2, (1, 0.8, 0.8), 12) for s in (-1, 1)]; [cl((s * 0.07, 0, 0.02), 0.014, 0.06, C2, 0, 8) for s in (-1, 1)]
        elif t == 8:                                                # garrafa
            torno([(0.055, 0), (0.06, 0.02), (0.06, 0.20), (0.022, 0.28), (0.022, 0.35), (0.028, 0.36)], (0, 0, 0), ("#7FD6B8", "#8FC8FF", "#C7AAF0")[tipo % 3], 16); cl((0, 0, 0.375), 0.02, 0.04, "#C98A4A", 0, 10)
        elif t == 9:                                                # anão de jardim
            bl((0, 0, 0.11), 0.11, AZUL, (1, 0.9, 1.1), 14); bl((0, -0.01, 0.255), 0.075, "#FFD3B0", n=14); cl((0, 0, 0.38), 0.085, 0.20, VERM, 0, 16, r2=0.005); bl((0, -0.055, 0.20), 0.070, "#FFFDF6", (0.9, 0.6, 1.2), 12); bl((0, -0.085, 0.26), 0.020, "#F58FA8", n=8); [bl((s * 0.028, -0.07, 0.285), 0.009, "#2B1C28", n=6) for s in (-1, 1)]
        elif t == 10:                                               # chapéu de praia
            cl((0, 0, 0.012), 0.20, 0.02, "#F2D28A", 0, 26); torno([(0.11, 0.01), (0.105, 0.10), (0.07, 0.13), (0.005, 0.135)], (0, 0, 0), "#F2D28A", 20); cl((0, 0, 0.035), 0.112, 0.035, C, 0, 22)
        elif t == 11:                                               # guarda-chuva encostado
            o_ = [cl((0, 0, 0.24), 0.045, 0.40, C, 0, 12, r2=0.012), cl((0, 0, 0.48), 0.009, 0.16, "#DADDEB", 0, 8), arco([(0, 0, 0.55), (0, 0, 0.60), (0.03, 0, 0.625), (0.06, 0, 0.60)], 0.013, MAD2, v=6)]
            for q in o_:
                q.matrix_basis = Matrix.Rotation(rad(9), 4, "Y") @ q.matrix_basis
        elif t == 12:                                               # troféu
            cx((0, 0, 0.03), (0.15, 0.11, 0.06), "#5A4B80", 0.01); torno([(0.045, 0.06), (0.018, 0.09), (0.018, 0.14), (0.05, 0.17), (0.095, 0.25), (0.105, 0.34), (0.085, 0.335), (0.04, 0.20)], (0, 0, 0), "#FFD24A", 18); [arco([(s * 0.10, 0, 0.32), (s * 0.155, 0, 0.30), (s * 0.14, 0, 0.23), (s * 0.07, 0, 0.21)], 0.011, "#FFD24A", v=6) for s in (-1, 1)]
        elif t == 13:                                               # óculos de sol
            [cl((s * 0.075, -0.02, 0.06), 0.060, 0.02, "#2B2648", 0, 18, "Y") for s in (-1, 1)]; [cl((s * 0.075, -0.012, 0.06), 0.070, 0.016, C, 0, 18, "Y") for s in (-1, 1)]; cx((0, -0.015, 0.075), (0.05, 0.015, 0.015), C, 0); [arco([(s * 0.14, -0.01, 0.07), (s * 0.145, 0.14, 0.075)], 0.008, C, v=4) for s in (-1, 1)]
        elif t == 14:                                               # celular
            gira(cx((0, 0, 0.115), (0.115, 0.018, 0.23), "#3A3358", 0.012), -10); gira(cx((0, -0.012, 0.117), (0.098, 0.010, 0.19), "#8FE0FF", 0, emit=0.5), -10)
        elif t == 15:                                               # chave grande
            gira(cl((0, 0, 0.27), 0.055, 0.02, "#FFD24A", 0, 16, "Y"), 90); cl((0, 0, 0.12), 0.014, 0.24, "#FFD24A", 0, 8); [cx((0.03, 0, z), (0.05, 0.018, 0.022), "#FFD24A", 0) for z in (0.03, 0.075)]; cl((0, -0.006, 0.27), 0.028, 0.02, "#8A5632", 0, 12, "Y")
        elif t == 16:                                               # balde de praia com pá
            torno([(0.09, 0), (0.125, 0.20), (0.135, 0.21), (0.115, 0.20), (0.10, 0.06)], (0, 0, 0), C, 18); o_ = cl((0.05, 0.02, 0.25), 0.013, 0.30, C2, 0, 8); o_.rotation_euler = (0, rad(16), 0); bl((0.09, 0.02, 0.40), 0.030, C2, n=10)
        elif t == 17:                                               # mala
            cx((0, 0, 0.16), (0.40, 0.15, 0.30), ("#B9713C", "#A05A8C", "#4C7FB0")[tipo % 3], 0.03); [cx((s * 0.12, -0.003, 0.16), (0.03, 0.155, 0.31), "#FFE1A0", 0.004) for s in (-1, 1)]; arco([(-0.06, 0, 0.31), (-0.06, 0, 0.36), (0.06, 0, 0.36), (0.06, 0, 0.31)], 0.012, "#5E4330", v=6)
        elif t == 18:                                               # violão
            c = ("#E2A24F", "#C9603C")[tipo % 2]; bl((0, 0, 0.13), 0.14, c, (1, 0.30, 0.95), 18); bl((0, 0, 0.31), 0.10, c, (1, 0.36, 0.95), 16); cl((0, -0.045, 0.20), 0.042, 0.01, "#3A2430", 0, 16, "Y"); cx((0, -0.03, 0.53), (0.036, 0.02, 0.36), "#6B3F22", 0); cx((0, -0.028, 0.73), (0.065, 0.02, 0.09), "#3A2430", 0.004)
        elif t == 19:                                               # patinho de borracha
            bl((0, 0, 0.07), 0.085, AMAR, (1.25, 0.95, 0.85), 16); bl((0.05, 0, 0.175), 0.060, AMAR, n=14); bl((0.115, 0, 0.165), 0.026, LAR, (1.3, 0.9, 0.55), 10); [bl((0.085, s * 0.035, 0.195), 0.010, "#2B1C28", n=6) for s in (-1, 1)]; bl((-0.10, 0, 0.11), 0.028, AMAR, (1.2, 0.8, 1), 8)
        elif t == 20:                                               # bota
            cl((0, 0.02, 0.18), 0.068, 0.30, C, 0.01, 16, r2=0.075); bl((0, -0.05, 0.055), 0.075, C, (0.95, 1.7, 0.75), 14); cx((0, -0.04, 0.012), (0.13, 0.27, 0.024), "#3A3358", 0.008); cl((0, 0.02, 0.32), 0.080, 0.035, C2, 0, 16)
        elif t == 21:                                               # torradeira
            cx((0, 0, 0.12), (0.30, 0.17, 0.22), C, 0.045); [cx((0, y, 0.235), (0.22, 0.025, 0.012), "#3A3358", 0) for y in (-0.035, 0.035)]; cx((0.16, 0, 0.14), (0.03, 0.04, 0.03), "#3A3358", 0.006); [gira(cx((0, y, 0.27), (0.17, 0.022, 0.13), "#E2A24F", 0.012), 0, 0, 0) for y in (-0.035, 0.035)]
        elif t == 22:                                               # aquário vazio? não: abajur
            cl((0, 0, 0.02), 0.07, 0.03, C2, 0, 16); cl((0, 0, 0.13), 0.012, 0.22, C2, 0, 8); cl((0, 0, 0.27), 0.12, 0.15, C, 0, 20, r2=0.07, emit=0.25)
        elif t == 23:                                               # raquete
            [arco([(0.095 * math.cos(q * 0.3927), 0, 0.38 + 0.125 * math.sin(q * 0.3927)) for q in range(17)], 0.012, C, v=6)]; [arco([(x, 0, 0.38 - 0.11 * (1 - (x / 0.1) ** 2) ** 0.5), (x, 0, 0.38 + 0.11 * (1 - (x / 0.1) ** 2) ** 0.5)], 0.003, "#FFFDF6", v=4) for x in (-0.05, 0, 0.05)]; [arco([(-0.08, 0, z), (0.08, 0, z)], 0.003, "#FFFDF6", v=4) for z in (0.33, 0.38, 0.43)]; cl((0, 0, 0.13), 0.018, 0.26, "#3A3358", 0, 10)
        elif t == 24:                                               # livros
            [cx((0.02 * (i % 2), 0, 0.025 + 0.05 * i), (0.26, 0.18, 0.045), CORES[(tipo + i * 3) % 8], 0.006) for i in range(5)]
        else:                                                       # televisãozinha antiga
            cx((0, 0, 0.17), (0.38, 0.22, 0.30), "#B9713C", 0.03); cx((-0.04, -0.105, 0.18), (0.25, 0.03, 0.21), "#BFE6F5", 0.03, emit=0.15); [cl((0.145, -0.115, z), 0.018, 0.02, "#FFE1A0", 0, 10, "Y") for z in (0.13, 0.22)]; [arco([(0, 0, 0.32), (s * 0.10, 0, 0.47)], 0.006, "#DADDEB", v=4) for s in (-1, 1)]


def pao_queijo(o, k=1.0, ang=0.0, deita=0.0, vira=False):
    """pão com queijo cortado em triângulo, embrulhado"""
    with Em(o, ang, k):
        t = [prisma([(-0.11, 0.0), (0.11, 0.0), (0.0, 0.17)], y0, y1, c) for y0, y1, c in ((-0.050, -0.018, "#FFE9C0"), (-0.020, 0.020, "#FFC22E"), (0.018, 0.050, "#FFE9C0"))]
        t.append(cx((0, 0, -0.004), (0.222, 0.104, 0.016), "#D08C3C", 0.004))
        for q in t if deita or vira else ():
            q.matrix_basis = Matrix.Translation((0, 0, 0.172 if vira else 0)) @ Matrix.Rotation(rad(deita if not vira else 180), 4, "X" if not vira else "Y") @ q.matrix_basis


TAMANHO = {4: .43, 6: .47, 7: .32, 8: .40, 9: .50, 10: .16, 11: .64, 12: .36, 13: .15, 14: .24, 15: .34, 16: .44, 17: .38, 18: .79, 19: .24, 20: .35, 21: .35, 22: .36, 23: .53, 24: .26, 25: .49}


def estante(x, y, ang, w, h, n, seed=1, cor="#8C5A36", fundo_="#5E3A28", so=None, prof=0.46, z0=0.0, denso=0.25):
    """estante alta cheia de coisas perdidas; de frente para -Y quando ang = 0"""
    g = random.Random(seed)
    with Em((x, y, z0), ang):
        cx((0, prof / 2 - 0.02, h / 2), (w, 0.04, h), fundo_, 0); [cx((s * (w / 2), 0, h / 2), (0.07, prof, h), cor, 0.01) for s in (-1, 1)]; dz = h / n
        for i in range(n + 1):
            cx((0, 0, dz * i + (0.03 if i < n else -0.03)), (w, prof, 0.055), cor, 0.008)
        for i in range(n):
            q = -w / 2 + 0.20; tp = None if so is None else so[i % len(so)]
            while q < w / 2 - 0.16:
                t = tp if tp is not None and g.random() < 0.9 else g.randrange(200); k = min(1.45, (dz - 0.10) / TAMANHO.get(t % 26, 0.39)) * g.uniform(0.90, 1.0); coisa((q, g.uniform(-0.06, 0.05), dz * i + 0.057), t, k); q += denso * k * g.uniform(0.75, 1.0) + (0.13 if t % 26 in (6, 17, 21, 25, 10, 13) else 0)
            if g.random() < 0.8:                                    # etiqueta da prateleira
                cx((g.uniform(-w / 3, w / 3), -prof / 2 - 0.008, dz * i + 0.03), (0.20, 0.012, 0.075), "#FFF3DC", 0.004)


SALA9 = (-5.6, 5.6, -5.4, 4.6, 5.8)                                    # tamanho do escritório: x0, x1, y0, y1, altura
PEDESTAL = (-3.55, 0.15, 1.04)                                         # onde fica o chapéu do capitão (topo do pedestal)
BALCAO = (0.0, 0.0, 1.10)                                              # meio do tampo do balcão
VAGA = (3.95, 1.45, 1.91)                                             # lugar vazio na estante "sem dono", entre a torradeira e o anão


def escritorio():
    """Achados e Perdidos do Mar: estantes até o teto, balcão, senha e a parede de pães com queijo"""
    LEVE[0] = True; g = random.Random(77); x0, x1, y0, y1, z1 = SALA9; M = ("#B07A4E", "#A06C42", "#BE8858", "#94623C")
    tabuas(x0, x1, y0, y1, ("#B98657", "#A8764A", "#C59263"), 0.30, 1.9)
    def tab(eixo, onde, a, b, d, furos=()):                          # parede de tábuas deitadas, com escotilhas
        n = 17; h = z1 / n
        for i in range(n):
            z = h * (i + 0.5); u = a - g.uniform(0, 1.6)
            while u < b:
                v = u + g.uniform(1.6, 2.8); p, q = max(a, u), min(b, v); u = v
                if q - p < 0.05:
                    continue
                L = [(p, q)]
                for fu, fz, fr in furos:                             # abre o redondo da escotilha
                    if abs(z - fz) < fr:
                        r = math.sqrt(fr * fr - (z - fz) ** 2); L = [t for (s, e) in L for t in ((s, min(e, fu - r)), (max(s, fu + r), e)) if t[1] - t[0] > 0.02]
                for s, e in L:
                    c = ((s + e) / 2, onde, z) if eixo == "x" else (onde, (s + e) / 2, z); t = (e - s - 0.012, 0.09, h - 0.014) if eixo == "x" else (0.09, e - s - 0.012, h - 0.014); cx(c, t, M[(i * 3 + int(p * 2)) % 4], 0.008)
    ES = [(-3.6, 3.95, 0.52), (3.6, 3.95, 0.52)]; EL = [(-3.6, 3.7, 0.48), (-1.2, 4.6, 0.42)]
    tab("x", y1, x0, x1, -1, ES); tab("x", y0, x0, x1, 1); tab("y", x0, y0, y1, 1, EL); tab("y", x1, y0, y1, -1, EL); cx((0, (y0 + y1) / 2, z1 + 0.05), (x1 - x0, y1 - y0, 0.1), "#7C5236", 0)
    for (u, z, r), (e, on, d) in [(f, ("x", y1, -1)) for f in ES] + [(f, ("y", x0, 1)) for f in EL] + [(f, ("y", x1, -1)) for f in EL]:   # aro dourado, vidro e mar azul lá fora
        c = (lambda k: (u, on + d * k, z)) if e == "x" else (lambda k: (on + d * k, u, z)); ei = "Y" if e == "x" else "X"
        arco([(u + r * math.cos(q * 0.1963), on + d * 0.07, z + r * math.sin(q * 0.1963)) if e == "x" else (on + d * 0.07, u + r * math.cos(q * 0.1963), z + r * math.sin(q * 0.1963)) for q in range(33)], 0.075, "#E8B23A", v=10); [bl((u + r * math.cos(q * 0.7854), on + d * 0.14, z + r * math.sin(q * 0.7854)) if e == "x" else (on + d * 0.14, u + r * math.cos(q * 0.7854), z + r * math.sin(q * 0.7854)), 0.030, "#FFE08A", n=8) for q in range(8)]; cl(c(-0.10), r * 1.05, 0.04, "#2E7FD8", 0, 32, ei, emit=0.85); cl(c(-0.06), r * 0.62, 0.03, "#58B4F0", 0, 28, ei, emit=0.8)
    for i in range(6):                                               # vigas e costelas do navio
        x = x0 + 0.02 + (x1 - x0) * i / 5; cx((x, (y0 + y1) / 2, z1 - 0.14), (0.24, y1 - y0, 0.28), "#6E4730", 0.03)
    for y in (-3.2, 0.9, 4.2):
        for s in (-1, 1):
            arco([(s * (x1 - 0.06), y, 0), (s * (x1 - 0.10), y, z1 * 0.55), (s * (x1 - 0.55), y, z1 * 0.86), (s * (x1 - 1.7), y, z1 - 0.10)], 0.13, "#7C5236", v=10)
    # estantes: de chinelos (só pé esquerdo), de tudo um pouco, e a dos sem dono
    EA, EC, EV, ER = ("#2F9A94", "#1E5F6E"), ("#D9635A", "#8A3550"), ("#4E9C5C", "#2B6650"), ("#D98A2E", "#96502E"); E_ = lambda *a, c=EA, **k: estante(*a, cor=c[0], fundo_=c[1], **k); E_(-5.25, -2.15, 90, 1.95, 3.0, 5, 3, c=EC, so=(0, 1, 2, 3)); E_(-5.25, 2.55, 90, 3.0, 5.0, 8, 4); E_(5.25, 2.95, -90, 2.3, 5.0, 8, 6, c=EV); E_(-1.55, 4.28, 0, 2.7, 5.2, 8, 7, c=ER); E_(1.55, 4.28, 0, 2.7, 5.2, 8, 8, c=EA); E_(-4.1, 4.28, 0, 2.3, 3.1, 5, 9, c=EC); E_(3.95, 4.28, 0, 1.9, 3.1, 5, 10, c=EC)
    E_(-5.25, -4.45, 90, 1.6, 5.0, 8, 12, c=EV); E_(5.25, -4.45, -90, 1.6, 5.0, 8, 13, c=ER)
    with Em((3.95, 1.45, 0), -38):                                   # estante "SEM DONO", virada para a sala, com uma vaga
        w, h = 1.98, 3.30; cx((0, 0.20, h / 2), (w, 0.05, h), "#3F2F70", 0); [cx((s * w / 2, 0, h / 2), (0.08, 0.46, h), "#6B55B8", 0.012) for s in (-1, 1)]; [cx((0, 0, z), (w, 0.46, 0.06), "#6B55B8", 0.01) for z in (0.05, 0.98, 1.88, h - 0.03)]; coisa((-0.68, 0.0, 1.91), 21, 1.30, 8); coisa((0.68, 0.0, 1.91), 9, 1.42, -8); [coisa((-0.6 + 0.40 * i, 0, 1.01), (31, 45, 18, 38)[i], 1.15) for i in range(4)]; [coisa((-0.55 + 0.55 * i, 0, 0.08), (43, 103, 17)[i], 1.15) for i in range(3)]; cx((0, -0.10, h + 0.26), (1.80, 0.07, 0.42), "#FFC94A", 0.05, 3); texto("SEM DONO", (0, -0.150, h + 0.265), 0.21, "#5A3FA0", peso=0.05)
    # parede de pães com queijo, do chão até o teto, do lado direito
    for j in range(24):
        for i in range(13):
            y = -3.62 + 0.262 * i + 0.13 * (j % 2); z = 0.02 + 0.205 * j; q = 4.92 + 0.02 * (j % 3)
            if z < 5.0 - 0.9 * max(0, (-y - 2.6)):
                pao_queijo((q, y, z), 1.18, 90 + g.uniform(-6, 6)); pao_queijo((q + 0.02, y + 0.131, z), 1.16, 90 + g.uniform(-6, 6), vira=True)
    for i in range(44):                                              # os que já não cabem na pilha
        a, d = g.uniform(1.9, 4.3), g.uniform(0.35, 1.25); pao_queijo((4.75 + d * math.cos(a), -2.1 + 1.5 * d * math.sin(a), 0.02 + (0.10 if i % 5 == 0 else 0)), 1.12, g.uniform(0, 360), 0 if i % 3 else 78)
    cx((4.45, -3.95, 1.35), (0.05, 0.62, 0.42), "#FFF3DC", 0.02); cl((4.45, -3.95, 0.58), 0.03, 1.16, MAD3, 0, 10); o = texto("PÃES\nSEM DONO", (4.418, -3.95, 1.36), 0.105, "#5A3FA0", (90, 0, -90), peso=0.05)
    # balcão, com frente de madeira entalhada, e a placa pendurada
    cx((0, 0.06, 0.52), (5.0, 0.80, 1.04), "#8A3F4C", 0.03); [cx((-2.05 + 0.82 * i, -0.35, 0.54), (0.66, 0.04, 0.72), "#A8505C", 0.03) for i in range(6)]; [cx((-2.05 + 0.82 * i, -0.375, 0.54), (0.46, 0.03, 0.50), "#C2626A", 0.03) for i in range(6)]; cx((0, 0.04, 1.075), (5.25, 1.02, 0.075), "#E2A968", 0.03); cx((0, -0.44, 1.075), (5.25, 0.05, 0.085), "#FFC94A", 0.02); cx((0, -0.33, 0.07), (5.05, 0.10, 0.14), "#5E2A38", 0.02)
    for s in (-1, 1):
        arco([(s * 2.30, 0.0, z1), (s * 2.30, 0.0, 5.22)], 0.018, "#E8D3A0", v=6)
    cx((0, 0.0, 4.86), (5.5, 0.10, 0.78), "#5A3FA0", 0.06, 3); cx((0, 0.02, 4.86), (5.66, 0.08, 0.92), "#FFC94A", 0.07, 3); texto("ACHADOS E PERDIDOS", (0, -0.062, 5.03), 0.315, "#FFFDF6", peso=0.05); texto("DO MAR", (0, -0.062, 4.66), 0.225, "#FFD04A", peso=0.05); [bl((s * 2.52, -0.06, 4.86), 0.085, "#FF9FC4", (1, 0.6, 1), 14) for s in (-1, 1)]
    # senha: painel com o número, máquina de papelzinho e cordão da fila
    cx((-2.05, 0.05, 1.62), (0.78, 0.16, 0.62), "#3A3358", 0.04, 3); cx((-2.05, -0.035, 1.58), (0.62, 0.02, 0.38), "#1B2A3C", 0.01); texto("SENHA", (-2.05, -0.045, 1.835), 0.085, "#FFFDF6", peso=0.05); texto("1", (-2.05, -0.050, 1.57), 0.27, "#FF5A48", emit=1.0, peso=0.08); cl((-2.05, 0.05, 1.21), 0.05, 0.22, "#5A5480", 0.01, 14)
    for x, y in ((-1.9, -1.75), (-1.9, -3.5), (1.9, -1.75), (1.9, -3.5)):
        cl((x, y, 0.03), 0.17, 0.06, "#E8B23A", 0.01, 22); cl((x, y, 0.48), 0.028, 0.92, "#E8B23A", 0, 14); bl((x, y, 0.98), 0.062, "#FFE08A", n=14)
    [arco([(x, -1.75 - 1.75 * t / 8, 0.88 - 0.24 * (1 - (2 * t / 8 - 1) ** 2)) for t in range(9)], 0.030, "#D8433A", v=10) for x in (-1.9, 1.9)]; gira(cx((0, -2.55, 0.008), (2.3, 2.6, 0.016), "#C2475A", 0.004), 0, 0, 0); cx((0, -2.55, 0.013), (2.0, 2.3, 0.016), "#E0697A", 0.004)
    # carimbo, almofada, livro, sininho mudo e papelada no balcão
    cx((1.35, -0.12, 1.135), (0.26, 0.20, 0.05), "#3A3358", 0.012); cx((1.35, -0.12, 1.165), (0.21, 0.15, 0.02), "#D8433A", 0.004); [cx((1.98 + 0.01 * (i % 3), 0.05, 1.125 + 0.022 * i), (0.44, 0.32, 0.018), ("#FFFDF6", "#FFF3DC")[i % 2], 0) for i in range(12)]; cx((2.02, 0.05, 1.40), (0.10, 0.08, 0.04), "#3E8FD0", 0.01)
    # pedestal do chapéu, do lado esquerdo
    X, Y, Z = PEDESTAL; cx((X, Y, 0.08), (0.92, 0.92, 0.16), "#5A3FA0", 0.03); cl((X, Y, 0.54), 0.30, 0.82, "#6B55B8", 0.02, 28, r2=0.26); cl((X, Y, Z - 0.05), 0.42, 0.09, "#FFC94A", 0.03, 32); cl((X, Y, Z + 0.004), 0.36, 0.015, "#7A2F45", 0, 32); cx((X, Y - 0.30, 0.62), (0.34, 0.03, 0.16), "#FFC94A", 0.01)
    # lampiões pendurados, tapete de algas nos cantos, corais e porta de entrada
    L = [(-2.9, -1.9, 3.75), (2.7, -2.1, 3.75), (-3.9, 1.7, 4.15), (2.95, 2.1, 4.3), (0.0, -4.2, 3.9)]
    for x, y, z in L:
        cl((x, y, (z + z1) / 2 + 0.16), 0.012, z1 - z - 0.3, "#4A3426", 0, 8); cl((x, y, z + 0.24), 0.17, 0.09, "#4A3A60", 0.02, 20, r2=0.08); cl((x, y, z), 0.14, 0.34, "#FFE9A8", 0.03, 20, emit=2.6); [cl((x + 0.155 * math.cos(q), y + 0.155 * math.sin(q), z), 0.012, 0.38, "#4A3A60", 0, 6) for q in (0.4, 1.97, 3.54, 5.11)]; cl((x, y, z - 0.20), 0.17, 0.05, "#4A3A60", 0.02, 20); point((x, y, z - 0.38), 165, "#FFC98A", 0.22)
    cx((0, y0 + 0.08, 1.35), (1.5, 0.12, 2.7), "#5E3A28", 0.02); [cx((-0.5 + 0.25 * i, y0 + 0.15, 1.32), (0.235, 0.05, 2.56), ("#B9713C", "#A8623A")[i % 2], 0.01) for i in range(5)]; [cx((0, y0 + 0.19, z), (1.26, 0.03, 0.12), "#6A6488", 0.01) for z in (0.55, 2.1)]; bl((0.46, y0 + 0.24, 1.25), 0.06, "#FFC94A", n=14); texto("ENTRADA", (0, y0 + 0.13, 2.88), 0.17, "#FFE9A8", (90, 0, 180), peso=0.05)
    for i, (x, y, k, c) in enumerate(((-4.7, -0.55, 0.7, PK), (4.6, 0.25, 0.7, TQ), (-3.6, -5.0, 0.8, RX), (3.4, -5.0, 0.8, LA), (4.9, 4.2, 0.5, AM))):
        galho(x, y, 0, k, c, i, 4, 1)
    for i in range(10):
        alga_parada((-1, 1)[i % 2] * g.uniform(3.0, 4.6), y0 + 0.35, 0, g.uniform(0.7, 1.7), ("#3FAE8A", "#2F8F86")[i % 2], i, 3)
    B.set_world("#8FA2F0", 0.50); area((0, -1.6, z1 - 0.35), (0, 0, 0), 5.0, 330, "#FFE6C6"); area((0, -4.9, 3.0), (72, 0, 0), 3.0, 230, "#DCE6FF"); area((0, 2.2, z1 - 0.4), (0, 0, 0), 2.6, 90, "#FFD8A8"); [area((s * (x1 - 0.3), -3.6, 3.7), (0, s * 90, 0), 0.9, 45, "#6FB8FF") for s in (-1, 1)]
    return dict(ceu=("#1E5FB8", "#17509E", "#0F3A7C", 0.75), sala=((x0, y0, -9.0), (x1, y1, z1)), corta=(x0 - 0.45, x1 + 0.45, y0 - 0.45, y1 + 0.45, z1 + 0.06), perto=0.04, longe=60.0, bloco=1.5, sol=(-0.30, -0.62, 0.72), teto=1.5)


# ---------------------------------------------------------------- a cidade dos peixes
def caracol(x, y, z, k, cor, cor2, ang=0.0, porta_=VM):
    """casa de caracol: espiral com porta redonda e janelinhas acesas"""
    with Em((x, y, z), ang, k):
        n = 92; V, F = [], []; m = 20; C_ = []
        for i in range(n):
            u = i / (n - 1); a = -0.5 + u * 13.2; r = 1.02 * (1 - u) ** 0.92 + 0.03; R_ = 1.02 * (1 - u) ** 1.0; c = Vector((R_ * math.cos(a) * 0.62, R_ * math.sin(a) * 0.62 * 0.8, 0.95 + 2.45 * u - 0.0)); C_.append((c, r, a)); d = Vector((math.cos(a), math.sin(a) * 0.9, 0)).normalized()
            for j in range(m):
                b = j * 6.28318 / m; q = c + d * (r * 0.72 * math.cos(b)) + Vector((0, 0, r * 0.74 * math.sin(b))); V.append(tuple(q))
        F = [(i * m + j, (i + 1) * m + j, (i + 1) * m + (j + 1) % m, i * m + (j + 1) % m) for i in range(n - 1) for j in range(m)]; malha(V, F, cor, "caracol", True, 0.0, (cor, cor2), [1 if (f[0] % m) in (4, 5, 6) else 0 for f in F]); bl((0, 0, 0.62), 0.98, cor, (1.0, 0.92, 0.80), 28)
        cl((0, -0.86, 0.52), 0.42, 0.20, "#FFF3DC", 0.03, 30, "Y"); cl((0, -0.95, 0.52), 0.34, 0.08, porta_, 0.02, 28, "Y"); bl((0.20, -1.01, 0.50), 0.035, AMAR, n=8)
        for a, h, r in ((-2.45, 0.95, 0.15), (-0.75, 1.0, 0.15), (-1.9, 1.75, 0.13), (-1.15, 2.25, 0.10)):
            q = 0.93 - 0.24 * (h - 0.9); X, Y = q * math.cos(a), q * math.sin(a) * 0.93; o = cl((X, Y, h), r, 0.10, "#FFF3DC", 0.01, 20, "Y"); o.rotation_euler = (o.rotation_euler[0], o.rotation_euler[1], a + 1.5708); o = cl((X * 1.045, Y * 1.045, h), r * 0.76, 0.08, "#FFE08A", 0, 18, "Y", emit=0.9); o.rotation_euler = (o.rotation_euler[0], o.rotation_euler[1], a + 1.5708)


def torre(x, y, z, k, h, cor, cor2, seed=1):
    """prédio de esponja: tubo alto com janelas acesas e coroa"""
    g = random.Random(seed); torno([(0.62 * k, -0.2), (0.66 * k, h * 0.15), (0.60 * k, h * 0.55), (0.70 * k, h * 0.93), (0.78 * k, h), (0.66 * k, h * 1.015), (0.50 * k, h * 0.95), (0.45 * k, h * 0.8)], (x, y, z), cor, 26); n = int(h / (0.75 * k))
    for i in range(1, n):
        for j in range(5):
            a = -1.5708 + (j - 2) * 0.72 + 0.36 * (i % 2); r = 0.645 * k; Z = z + i * 0.74 * k; o = cl((x + r * math.cos(a), y + r * math.sin(a), Z), 0.125 * k, 0.09, cor2, 0, 16, "Y"); o.rotation_euler = (o.rotation_euler[0], 0, a + 1.5708); o = cl((x + r * 1.04 * math.cos(a), y + r * 1.04 * math.sin(a), Z), 0.09 * k, 0.09, "#FFE08A" if g.random() < 0.75 else "#5B79C8", 0, 14, "Y", emit=0.9 if g.random() < 0.8 else 0.3); o.rotation_euler = (o.rotation_euler[0], 0, a + 1.5708)


def placa_mar(t, x, y, z, w, cor, letra="#FFFDF6", alt=0.24, h=0.46, haste=None, ang=0):
    with Em((x, y, z), ang):
        cx((0, 0, 0), (w, 0.10, h), cor, 0.07, 3); cx((0, 0.015, 0), (w + 0.10, 0.08, h + 0.10), "#FFF3DC", 0.08, 3); texto(t, (0, -0.062, 0.005), alt, letra, peso=0.05); [cl((s * w * 0.36, 0.02, -h / 2 - haste / 2), 0.045, haste, "#FFF3DC", 0.01, 12) for s in (-1, 1)] if haste else None


BARBEIRO, PONTO, TAXI = (-4.2, 3.4), (1.4, 2.7), (6.6, 1.8)           # lugares da cidade


def mar_cidade():
    """a cidade dos peixes: casas de caracol, prédios de esponja, barbearia, ponto de ônibus e cinema"""
    LEVE[0] = True; g = random.Random(41); H = lambda x, y: 0.10 * ruido(x, y, 0, 0.25) + 0.03 * ruido(x, y, 3, 0.9) + 0.10 * max(0, y - 9) + 0.06 * max(0, -y - 6) ** 1.2 + 0.05 * max(0, abs(x) - 13) ** 1.4; AR = ("#FFE9BC", "#FFDFA6")
    terreno(H, -26, 26, -14, 26, 0.34, AR, lambda x, y, z: ruido(x, y, 0, 0.30, 2) - 0.18)
    for i in range(27):                                              # rua de pedrinhas claras, com meio-fio de conchas
        for j in range(4):
            x, y = -19.5 + 1.5 * i + 0.75 * (j % 2), -2.1 + 0.95 * j; o = bl((x, y, H(x, y) - 0.02), 0.62, ("#F7D9E8", "#E8D4F7", "#D6E6FA", "#FBE6CF")[(i * 3 + j) % 4], (1.10, 0.68, 0.10), 16)
    for i in range(34):
        for y in (-2.95, 1.45):
            x = -20 + 1.2 * i + (0.6 if y > 0 else 0); concha(x, y, H(x, y) + 0.02, 0.22, ("#FFC9D8", "#FFE3B0", "#D9C6FF")[i % 3], 0 if y > 0 else 180, 40)
    # casas, prédios e lojas
    for x, y, k, c, c2, a, p in ((-8.6, 4.4, 1.35, "#FF8FB4", "#FFD0E0", 12, "#4C9CF0"), (-13.4, 3.6, 1.15, "#8FA2FF", "#D3DAFF", 22, AM), (9.9, 4.2, 1.30, "#5FD6C6", "#C8F5EC", -12, VM), (14.6, 3.6, 1.15, "#FFB04A", "#FFE2B0", -22, RX), (4.4, 9.4, 1.6, "#C79AFF", "#EADBFF", -4, VM), (-3.4, 10.2, 1.7, "#FF9E7A", "#FFDCCB", 6, TQ), (17.8, 8.4, 1.4, "#FF8FB4", "#FFD0E0", -26, TQ), (-17.6, 8.0, 1.5, "#5FD6C6", "#C8F5EC", 24, VM)):
        caracol(x, y, H(x, y) - 0.12, k, c, c2, a, p)
    for x, y, k, h, c, c2, s in ((-11.0, 7.4, 1.0, 5.4, RX, "#D9C6FF", 1), (-6.0, 8.4, 0.9, 6.4, VM, "#FFC9A8", 2), (0.9, 8.0, 1.05, 5.0, TQ, "#C8F5EC", 3), (7.4, 7.6, 0.95, 6.2, PK, "#FFD0E0", 4), (12.6, 8.0, 1.05, 5.2, AZ, "#CFE4FF", 5), (-0.9, 13.4, 1.3, 7.0, AM, "#FFF0C0", 6), (9.6, 13.2, 1.3, 7.4, RX, "#E4D4FF", 7), (-9.8, 13.0, 1.3, 7.6, AZ, "#CFE4FF", 8), (-15.6, 12.2, 1.2, 6.2, PK, "#FFD0E0", 9), (16.2, 13.0, 1.3, 6.6, VM, "#FFC9A8", 10)):
        torre(x, y, H(x, y), k, h, c, c2, s)
    # barbearia: concha aberta de vitrine, poste listrado, cadeira e espelho
    X, Y = BARBEIRO; Z = H(X, Y); torno([(1.55, -0.1), (1.62, 0.05), (1.50, 0.16), (0.02, 0.20)], (X, Y, Z), "#FFF3DC", 40); n, V, F = 25, [], []
    for q in (0.12, 0.5, 0.82, 1.0):
        for i in range(n):
            a = math.pi * (0.02 + 0.96 * i / (n - 1)); r = q * (1.0 + 0.045 * math.cos(i * math.pi)); V.append((X + 1.95 * r * math.cos(a), Y + 0.95 + 0.42 * q * q - 0.9 * q * q * q, Z + 0.1 + 2.75 * r * math.sin(a)))
    F = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(3) for i in range(n - 1)]; malha(V, F, None, "concha", True, 0.0, ("#FF8FB4", "#FFB9D0"), [(f[0] % n) % 2 for f in F]); cx((X, Y + 0.86, Z + 1.25), (0.95, 0.07, 1.25), "#FFC94A", 0.08, 3); cx((X, Y + 0.81, Z + 1.25), (0.80, 0.03, 1.08), "#D8F6FF", 0.06, 3, emit=0.35)
    placa_mar("BARBEARIA", X, Y - 0.05, Z + 3.05, 2.15, "#D8433A", alt=0.25)
    for i in range(13):
        o = cl((X + 1.95, Y - 0.55, Z + 0.42 + 0.115 * i), 0.13, 0.117, ("#FFFDF6", VM, "#FFFDF6", AZ)[i % 4], 0, 18)
    [bl((X + 1.95, Y - 0.55, Z + z), 0.17, "#FFC94A", n=16) for z in (0.36, 1.98)]; cl((X + 1.95, Y - 0.55, Z + 0.15), 0.05, 0.4, "#FFC94A", 0, 12)
    cl((X - 0.05, Y - 0.10, Z + 0.34), 0.09, 0.42, "#B9C2DC", 0, 14); cl((X - 0.05, Y - 0.10, Z + 0.20), 0.30, 0.06, "#B9C2DC", 0.02, 22); cx((X - 0.05, Y - 0.10, Z + 0.58), (0.62, 0.56, 0.13), "#D8433A", 0.05, 3); cx((X - 0.05, Y + 0.20, Z + 0.98), (0.60, 0.13, 0.74), "#D8433A", 0.05, 3)
    # ponto de ônibus, com banco, e o sinal de anêmonas
    X, Y = PONTO; Z = H(X, Y); cl((X - 1.0, Y, Z + 1.05), 0.045, 2.1, "#FFF3DC", 0.01, 12); cl((X - 1.0, Y - 0.02, Z + 2.25), 0.33, 0.08, AZ, 0.02, 30, "Y"); cl((X - 1.0, Y - 0.01, Z + 2.25), 0.39, 0.06, "#FFF3DC", 0.02, 30, "Y"); texto("PONTO", (X - 1.0, Y - 0.066, Z + 2.25), 0.125, "#FFFDF6", peso=0.06); coral_mesa(X + 0.3, Y + 0.25, Z - 0.05, 0.62, LA, 3, 1); cx((X + 0.3, Y, Z + 0.42), (1.35, 0.42, 0.09), "#FF9FC4", 0.03); [cl((X + 0.3 + s * 0.5, Y, Z + 0.20), 0.05, 0.40, "#FFF3DC", 0, 10) for s in (-1, 1)]
    X, Y = 3.9, -3.2; Z = H(X, Y); cl((X, Y, Z + 1.1), 0.045, 2.2, "#4A4570", 0.01, 12); cx((X, Y, Z + 2.55), (0.34, 0.22, 0.92), "#4A4570", 0.06, 3); [bl((X, Y - 0.10, Z + 2.84 - 0.29 * i), 0.105, c, (1, 0.6, 1), 14, emit=0.8 if i == 2 else 0.25) for i, c in enumerate((VM, AM, "#5CF07A"))]
    # cinema, com luzinhas, e a padaria de algas
    X, Y = 5.6, 4.7; Z = H(X, Y); cx((X, Y + 0.8, Z + 1.35), (2.9, 1.6, 2.7), "#7E63E0", 0.14, 4); cx((X, Y - 0.02, Z + 0.80), (1.1, 0.08, 1.5), "#3A2A70", 0.06, 3); [cx((X + s * 1.0, Y - 0.02, Z + 0.95), (0.62, 0.06, 0.95), ("#FFE08A", "#8FF0E0")[s > 0], 0.04, 3, emit=0.5) for s in (-1, 1)]; cx((X, Y - 0.25, Z + 1.92), (3.1, 0.55, 0.12), "#FFC94A", 0.04); placa_mar("CINEMAR", X, Y - 0.10, Z + 2.85, 2.5, VM, "#FFF3B0", 0.33, 0.62); [bl((X - 1.3 + 2.6 * i / 11, Y - 0.17, Z + 2.85 + s * 0.37), 0.045, "#FFF6C8", n=8, emit=1.4) for i in range(12) for s in (-1, 1)]
    X, Y = -0.75, 4.9; Z = H(X, Y); bl((X, Y + 0.5, Z + 0.85), 1.25, "#F2A65A", (1.05, 0.85, 1.05), 30); cl((X, Y - 0.50, Z + 0.62), 0.42, 0.14, "#FFF3DC", 0.02, 28, "Y"); cl((X, Y - 0.56, Z + 0.62), 0.34, 0.10, "#8A4B22", 0.02, 26, "Y"); placa_mar("BOLO DE ALGA", X, Y - 0.62, Z + 1.72, 1.75, "#4C9C58", alt=0.18, h=0.36); [cl((X + s * 0.72, Y - 0.32, Z + 0.95), 0.17, 0.12, "#FFE08A", 0, 18, "Y", emit=0.8) for s in (-1, 1)]
    # varal de luzinhas de água-viva atravessando a rua, corais nos canteiros e algas
    for x in (-10.5, -1.6, 8.3):
        P = [(x + 1.6 * t, -3.6 + 7.6 * t, 3.5 - 0.7 * (1 - (2 * t - 1) ** 2) + 0.3 * t) for t in [i / 12 for i in range(13)]]; arco(P, 0.014, "#FFF3DC", v=4); [torno([(0.105, 0), (0.12, 0.03), (0.09, 0.10), (0.004, 0.13)], (p[0], p[1], p[2] - 0.17), (PK, AM, TQ, RX)[i % 4], 14, emit=0.9) for i, p in enumerate(P[1:-1])]; cl((x, -3.6, 1.75), 0.045, 3.5, "#FFF3DC", 0.01, 12)
    J = [("galho", -7.0, 2.1, 0.8, PK), ("cerebro", -6.4, 2.3, 0.34, AM), ("leque", 3.2, 3.2, 0.8, VM), ("anemona", 7.9, 2.2, 0.8, LA), ("galho", 11.8, 2.2, 0.85, TQ), ("esponja", -11.2, 2.3, 0.75, LA), ("mesa", -15.6, 2.4, 0.8, RX), ("galho", 13.0, 2.1, 0.7, VM), ("cerebro", 3.6, 2.6, 0.30, VD), ("esponja", 8.6, 2.8, 0.7, RX),
         ("galho", -9.0, -3.7, 0.9, LA), ("leque", -5.8, -4.0, 0.95, RX), ("esponja", -3.4, -3.9, 0.8, TQ), ("cerebro", 0.4, -3.9, 0.42, PK), ("galho", 1.9, -4.2, 0.9, AM), ("anemona", 6.0, -3.8, 0.9, PK), ("leque", 8.9, -4.1, 1.0, VM), ("mesa", 11.4, -4.3, 0.95, TQ), ("galho", -13.2, -4.2, 1.0, VM), ("cerebro", -11.4, -3.9, 0.45, VD), ("galho", 14.6, -4.0, 0.9, RX), ("leque", 0.0, -6.4, 1.2, LA), ("esponja", 5.0, -6.6, 1.1, AZ), ("galho", -7.2, -6.6, 1.2, TQ), ("galho", 10.0, -7.0, 1.2, PK), ("mesa", -2.6, -7.2, 1.1, AM)]
    F_ = dict(galho=lambda x, y, z, k, c, i: galho(x, y, z, k, c, i, 5), cerebro=lambda x, y, z, k, c, i: cerebro(x, y, z, k, c, i), esponja=lambda x, y, z, k, c, i: esponja(x, y, z, k, c, i), leque=lambda x, y, z, k, c, i: leque(x, y, z, k, c, i, g.uniform(-30, 30)), mesa=lambda x, y, z, k, c, i: coral_mesa(x, y, z, k, c, i), anemona=lambda x, y, z, k, c, i: anemona(x, y, z, k, c, "#FFE3F0", i))
    for i, (t, x, y, k, c) in enumerate(J):
        F_[t](x, y, H(x, y), k, c, i)
    for i in range(30):
        x, y = g.uniform(-22, 22), g.uniform(10, 20) if i % 2 else g.uniform(-11, -7); alga_parada(x, y, H(x, y) - 0.1, g.uniform(1.4, 4.2), ("#3FAE6A", "#57C06F", "#2F9A72")[i % 3], i + 50, 4)
    for i, (x, y, r, e) in enumerate(((-21, 14, 4.4, (1, 1.2, 1.1)), (-12, 21, 4.6, (1.4, 1, 0.9)), (0, 24, 5.0, (1.5, 1, 0.9)), (13, 21, 4.6, (1.3, 1, 1.0)), (22, 13, 4.6, (1, 1.2, 1.1)), (-23, 0, 3.6, (1, 1.2, 0.9)), (23, 0, 3.8, (1, 1.2, 0.9)), (-14, -11, 2.6, (1.2, 1, 0.6)), (13, -11.5, 2.8, (1.2, 1, 0.6)))):
        pedra(x, y, H(x, y) + r * 0.2, r, e, ("#9A8CDC", "#8698E0", "#B094D6")[i % 3], ("#66CF9A", "#86DB86")[i % 2], i + 1, 4)
    for i in range(12):
        x, y = g.uniform(-14, 14), g.choice((-3.5, 2.0)); estrela_mar(x, y, H(x, y) + 0.02, 0.17, (VM, LA, RX, AM)[i % 4], g.uniform(0, 72))
    # ônibus lata de sardinha: peça solta, com janelas e a tampa enrolada
    with Solta("onibus", (0, 0, 0)):
        pr = lambda k, z0, z: [((1.95 * k) * (1 if c > 0 else -1) * abs(c) ** 0.42, (0.68 * k) * (1 if s > 0 else -1) * abs(s) ** 0.42) for c, s in [(math.cos(i * 6.28318 / 40), math.sin(i * 6.28318 / 40)) for i in range(40)]]
        def anel(k, z0, z1, cor, **kw):
            P = pr(k, z0, z1); n = len(P); return malha([(x, y, z0) for x, y in P] + [(x, y, z1) for x, y in P], [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))], cor, "lata", False, **kw)
        anel(1.0, 0.34, 1.62, "#E8503F"); anel(1.035, 0.30, 0.38, "#E9ECF6"); anel(1.035, 1.58, 1.68, "#E9ECF6"); anel(1.008, 0.52, 0.68, "#FFC94A"); [cx((-1.22 + 0.61 * i, 0, 1.18), (0.46, 1.39, 0.42), "#FFF3DC", 0.05, 3) for i in range(5)]; [cx((-1.22 + 0.61 * i, 0, 1.18), (0.37, 1.43, 0.33), "#8FE3FF", 0.04, 3) for i in range(5)]; o = cl((-1.72, 0, 1.80), 0.15, 1.22, "#E9ECF6", 0.02, 22, "Y"); cl((-1.72, 0, 1.80), 0.09, 1.30, "#B9C2DC", 0.02, 18, "Y"); arco([(-1.72, -0.66, 1.80), (-1.72, -0.82, 1.80), (-1.72, -0.82, 2.02)], 0.030, "#FFC94A")
        texto("SARDINHA EXPRESS", (0.05, -0.695, 0.60), 0.125, "#5E2A38", peso=0.06); [cl((x, y, 0.27), 0.27, 0.16, "#3A3358", 0.03, 24, "Y") for x in (-1.15, 1.15) for y in (-0.58, 0.58)]; [cl((x, y * 1.16, 0.27), 0.13, 0.05, "#FFC94A", 0.01, 18, "Y") for x in (-1.15, 1.15) for y in (-0.58, 0.58)]; [bl((1.93, y, 0.86), 0.10, "#FFF6C8", n=12, emit=0.6) for y in (-0.36, 0.36)]; cx((1.86, 0, 1.20), (0.12, 0.90, 0.40), "#8FE3FF", 0.03)
    B.set_world("#8FE3F5", 0.55); sun((24, 6, 0), 3.0, "#FFFBE6", 9); return dict(ceu=("#9FF3FF", "#2CB6DE", "#0F6FB4", 0.80), sala=((-26, -14, -2), (26, 26, ALTO)), perto=0.05, longe=160.0, bloco=1.8, sol=(-0.12, -0.40, 0.91), corta=None, teto=1.6)


# ---------------------------------------------------------------- mar aberto
def mar_azul():
    """água funda e limpa: só umas pontas de pedra lá embaixo e longe"""
    LEVE[0] = True; g = random.Random(5)
    for i, (x, y, z, r) in enumerate(((-14, 16, -13.5, 6.0), (4, 24, -14, 8.0), (18, 14, -13, 6.4), (-22, 2, -14, 6.2), (24, -2, -14.5, 6.6), (-6, 13, -15.0, 4.4), (10, 10, -16, 4.0), (-15, 24, -9.0, 7.0), (22, 26, -8.0, 8.4))):
        pedra(x, y, z, r, (1, 1, 1.25), ("#7C86DC", "#6E92DC", "#8E80D8")[i % 3], ("#66C7A8", "#86D0B0")[i % 2], i + 1, 4, 0.28)
    for i in range(26):
        x, y = g.uniform(-16, 18), g.uniform(8, 20); (galho(x, y, -10.4, 1.9, (PK, LA, RX, TQ)[i % 4], i, 4, 1) if i % 2 else alga_parada(x, y, -11.5, g.uniform(3, 6), ("#3FAE8A", "#2F9A92")[i % 2], i, 4))
    B.set_world("#8FE3F5", 0.55); sun((20, 6, 0), 2.8, "#FFFBE6", 9); return dict(ceu=("#9FF3FF", "#2CB6DE", "#0F6FB4", 0.80), sala=((-30, -20, -22), (30, 34, ALTO)), perto=0.05, longe=180.0, bloco=4.0, sol=(-0.12, -0.40, 0.91), corta=None, teto=1.6)


FUNDO = dict(escritorio=escritorio, mar_cidade=mar_cidade, mar_azul=mar_azul)
