"""Cenários de fora do EP08: a rua das casas (dia e noite), a frente da escola (dia e noite) e a pracinha.

De noite o chão fica molhado (reflete) e as janelas acendem. Quem grava a luz é blender/assar_cenario.py.
"""
from kit8 import *

CEU_DIA = ("#58B6F2", "#D6F2FF", "#B9E3BE", 0.50)
CEU_NOITE = ("#0E0C38", "#3A3688", "#17154A", 0.55)
AMAR_LUZ = "#FFD27A"
VAOS = {}                                                            # portas e janelas que abrem: nome -> (x, y, largura)


def sol_dia(forca=3.1):
    B.set_world("#C6DEFF", 0.62); sun((48.7, 0, -53), forca, "#FFF0D2", 1.2)


def luar():
    B.set_world("#6A72E0", 0.17); sun((42, 0, 48), 0.55, "#9DB0FF", 1.5)


def info_fora(noite, x=30, y=18, **k):
    i = dict(ceu=CEU_NOITE if noite else CEU_DIA, sala=((-x, -y, -9), (x, y, 14)), perto=0.05, longe=220.0, bloco=2.2, sol=(-0.6, -0.45, 0.66) if not noite else (0.2, -0.5, 0.8), corta=None, nevoa=((0.33, 0.31, 0.72, 0.34), (16, 60, 0, 0)) if noite else ((0.72, 0.90, 1.0, 0.30), (22, 80, 0, 0)))
    if noite:
        i["cera"] = (1.33, 2.6, 0.10)
    i.update(k); return i


def telhado(x, y0, y1, w, h, alto, cor, cor2, frente=False):
    """telhado de telhas arredondadas; frente = a ponta do triângulo olha para a rua"""
    if frente:
        n, m = 6, max(4, int((y1 - y0 + 0.5) / 0.55)); L = math.hypot(w / 2 + 0.35, alto + 0.25); a = math.atan2(alto + 0.25, w / 2 + 0.35)
        for s in (-1, 1):
            for i in range(n):
                for j in range(m):
                    u = L * (i + 0.5) / n; o = cx((x + s * (w / 2 + 0.35 - u * math.cos(a)), y0 - 0.30 + (y1 - y0 + 0.5) * (j + 0.5) / m, h - 0.25 + u * math.sin(a) + 0.07), (L / n * 1.18, (y1 - y0 + 0.5) / m * 0.97, 0.09), (cor, cor2)[(i + j) % 2], 0.035); o.rotation_euler = (0, s * (a + 0.10), 0)
        cl((x, (y0 + y1) / 2 - 0.05, h + alto + 0.12), 0.10, y1 - y0 + 0.55, cor2, 0.03, 18, "Y")
    else:
        n, m = 6, max(6, int((w + 0.6) / 0.50)); d = (y1 - y0) / 2 + 0.38; L = math.hypot(d, alto + 0.25); a = math.atan2(alto + 0.25, d)
        for s in (-1, 1):
            for i in range(n):
                for j in range(m):
                    u = L * (i + 0.5) / n; o = cx((x - (w + 0.6) / 2 + (w + 0.6) * (j + 0.5) / m, (y0 + y1) / 2 + s * (d - u * math.cos(a)), h - 0.25 + u * math.sin(a) + 0.07), ((w + 0.6) / m * 0.97, L / n * 1.18, 0.09), (cor, cor2)[(i + j) % 2], 0.035); o.rotation_euler = (-s * (a + 0.10), 0, 0)
        cl((x, (y0 + y1) / 2, h + alto + 0.12), 0.10, w + 0.62, cor2, 0.03, 18, "X")


def janela_rua(x, y, z, w, h, noite, acesa=True, veneziana=TURQ, floreira=True, moldura=CREME, seed=0):
    """janela de fachada (olha para -Y), com venezianas e floreira"""
    v = ("#FFD98A" if acesa else "#3B4190") if noite else "#BFE6F5"; cx((x, y - 0.02, z), (w + 0.16, 0.08, h + 0.16), moldura, 0.015); cx((x, y - 0.05, z), (w, 0.04, h), v, 0, emit=(0.95 if acesa else 0.35) if noite else 0.18)
    if not noite:
        gira(cx((x - w * 0.14, y - 0.073, z + 0.02), (w * 0.10, 0.004, h * 0.80), "#E6F8FF", 0, emit=0.2), 0, 24)
    cx((x, y - 0.08, z), (0.045, 0.03, h), moldura, 0.006); cx((x, y - 0.08, z), (w, 0.03, 0.045), moldura, 0.006)
    for s in (-1, 1) if veneziana else ():
        cx((x + s * (w * 0.75 + 0.09), y - 0.05, z), (w * 0.46, 0.05, h + 0.12), veneziana, 0.015); [cx((x + s * (w * 0.75 + 0.09), y - 0.085, z - h * 0.42 + h * 0.84 * (i + 0.5) / 6), (w * 0.34, 0.025, h * 0.085), veneziana, 0.008) for i in range(6)]
    if floreira:
        cx((x, y - 0.18, z - h / 2 - 0.14), (w + 0.20, 0.24, 0.20), MAD2, 0.02); g = random.Random(seed + int(x * 7)); [bl((x - w / 2 + w * i / 7, y - 0.20 + 0.05 * (i % 2), z - h / 2 + 0.02 + 0.03 * (i % 3)), 0.09, ("#5DAE63", "#74C274")[i % 2], n=14) for i in range(8)]; [bl((x - w / 2 + w * i / 6, y - 0.29, z - h / 2 + 0.03 + 0.05 * g.random()), 0.050, (VERM, AMAR, ROSA, "#FFFDF6")[(i + seed) % 4], n=12) for i in range(7)]


def casa(x, w, cor, cor2, tel, tel2, noite, y=3.4, h=2.9, prof=4.6, alto=1.7, frente=False, px=None, porta_cor=VERM, porta_nome=None, janelas=(), vazada=None, chamine=False, simples_=False):
    """casa de rua: parede com barrado, telhado, porta que abre (com hall iluminado atrás), janelas"""
    a, b, y1 = x - w / 2, x + w / 2, y + prof; vaos = ([(px - 0.52, px + 0.52, 0.0, 2.14)] if porta_nome else []) + ([vazada] if vazada else []); parede("x", y, a, b, h, cor, vaos, 0.20, dentro=-1); cx((a + 0.10, (y + y1) / 2 + 0.1, h / 2), (0.20, prof - 0.2, h), cor, 0); cx((b - 0.10, (y + y1) / 2 + 0.1, h / 2), (0.20, prof - 0.2, h), cor, 0); cx((x, y1 - 0.1, h / 2), (w, 0.2, h), cor, 0); cx((x, (y + y1) / 2 + 0.15, h - 0.02), (w - 0.3, prof - 0.5, 0.05), "#FFF1DC", 0)
    u = a - 0.03
    for va, vb, *_ in sorted([v for v in vaos if v[2] < 0.3]) + [(b + 0.03, b + 0.03)]:
        cx(((u + va) / 2, y - 0.025, 0.24), (va - u, 0.07, 0.48), cor2, 0.02) if va - u > 0.02 else None; u = vb
    for s in (a, b):
        cx((s, y - 0.01, h / 2), (0.16, 0.10, h), CREME, 0.02)
    telhado(x, y, y1, w, h, alto, tel, tel2, frente)
    if frente:
        prisma([(a, h - 0.02), (b, h - 0.02), (x, h + alto)], y, y + 0.18, cor); cl((x, y - 0.03, h + alto * 0.38), 0.30, 0.08, CREME, 0.02, 40, "Y"); cl((x, y - 0.06, h + alto * 0.38), 0.23, 0.06, AMAR_LUZ if noite else "#BFE6F5", 0, 40, "Y", emit=0.8 if noite else 0.2); cx((x, y - 0.09, h + alto * 0.38), (0.035, 0.03, 0.46), CREME, 0.005); cx((x, y - 0.09, h + alto * 0.38), (0.46, 0.03, 0.035), CREME, 0.005)
    else:
        [prisma([(y - 0.0, h - 0.02), (y1, h - 0.02), ((y + y1) / 2, h + alto)], 0, 0.18, cor).__setattr__("matrix_basis", Matrix.Translation((q, 0, 0)) @ Matrix.Rotation(rad(90), 4, "Z")) for q in (a + 0.18, b)]
    if chamine:
        cx((x + w * 0.26, y + prof * 0.62, h + alto * 0.85), (0.50, 0.50, 1.5), "#D97B5B", 0.02); cx((x + w * 0.26, y + prof * 0.62, h + alto * 0.85 + 0.78), (0.62, 0.62, 0.12), CREME, 0.02)
    for (jx, jz, jw, jh, acesa, ven, flo) in janelas:
        janela_rua(jx, y, jz, jw, jh, noite, acesa, ven, flo, seed=int(x))
    if px is not None:
        for s in (-1, 1):
            cx((px + s * 0.565, y - 0.02, 1.10), (0.11, 0.14, 2.24), CREME, 0.015)
        cx((px, y - 0.02, 2.20), (1.30, 0.16, 0.12), CREME, 0.015); cx((px, y - 0.36, 0.035), (1.50, 0.66, 0.07), "#CFC4DA", 0.02); cx((px, y - 0.36, 0.080), (0.90, 0.46, 0.02), LAR, 0.008); cl((px + 0.86, y - 0.12, 1.92), 0.075, 0.20, "#FFE9A8", 0.02, 18, r2=0.055, emit=2.0 if noite else 0.2); cx((px + 0.86, y - 0.05, 2.06), (0.10, 0.12, 0.05), "#4A4570", 0.01)
        gira(cx((px, y - 0.42, 2.44), (1.66, 0.92, 0.07), tel, 0.02), 16); [gira(cx((px + s * 0.70, y - 0.26, 2.20), (0.06, 0.60, 0.06), CREME, 0.01), -38) for s in (-1, 1)]
        if noite:
            point((px + 0.86, y - 0.35, 1.90), 26, "#FFC878", 0.10)
        if porta_nome:                                               # hall quentinho atrás da porta
            cx((px, y + 1.50, 1.25), (1.7, 0.06, 2.5), "#F6C98C", 0); [cx((px + s * 0.82, y + 0.85, 1.25), (0.06, 1.32, 2.5), "#EDBB7C", 0) for s in (-1, 1)]; cx((px, y + 0.85, 2.42), (1.7, 1.32, 0.05), "#FFF1DC", 0); cx((px, y + 0.85, -0.012), (1.7, 1.34, 0.05), "#C98A54", 0); quadro("x", y + 1.47, px - 0.28, 1.55, 0.40, 0.50, VERM, "#FFE9B8", -1, "sol"); quadro("x", y + 1.47, px + 0.30, 1.62, 0.34, 0.40, TURQ, "#FFF6E4", -1, "flor"); point((px, y + 0.75, 2.05), 34 if noite else 16, "#FFC98A", 0.12); porta(porta_nome, (px - 0.49, y + 0.07, 0), 0.98, 2.13, porta_cor, None, 0, 1); VAOS[porta_nome] = (px, y, 0.98)
        else:
            cx((px, y - 0.01, 1.07), (1.02, 0.06, 2.14), porta_cor, 0.015); [cx((px, y - 0.05, z), (0.70, 0.03, q), porta_cor, 0.02) for z, q in ((0.62, 0.70), (1.52, 0.80))]; bl((px + 0.38, y - 0.09, 1.02), 0.036, AMAR)


def correio(x, y, cor=VERM):
    cl((x, y, 0.50), 0.035, 1.0, MAD2, 0.006, 14); cx((x, y, 1.08), (0.22, 0.38, 0.20), cor, 0.03); cl((x, y, 1.18), 0.11, 0.38, cor, 0.01, 24, "Y"); cx((x + 0.125, y - 0.08, 1.22), (0.02, 0.04, 0.16), AMAR, 0.005)


def chao_rua(noite, x=26.0, ye=-6.8, yd=-1.2, yc=1.6, ycb=-9.4):
    """asfalto, faixas, meio-fio e as duas calçadas de placas; tudo na mesma altura (assim a água reflete certo)"""
    asf = "#5C5A7C" if noite else "#7C7892"; cx((0, (ye + yd) / 2, -0.03), (2 * x, yd - ye, 0.06), asf, 0)
    for i in range(int(2 * x / 2.4)):
        cx((-x + 1.2 + 2.4 * i, (ye + yd) / 2, -0.0135), (1.25, 0.13, 0.03), "#FFE9A8", 0)
    for a, b in ((yd, yc), (ycb, ye)):
        n = int(2 * x / 1.05); m = 2 if b - a < 3 else 3
        for i in range(n):
            for j in range(m):
                cx((-x + 2 * x * (i + 0.5) / n, a + (b - a) * (j + 0.5) / m, -0.03), (2 * x / n - 0.012, (b - a) / m - 0.012, 0.06), ("#CDBFD6", "#D8CBE0", "#C5B6D0")[(i * 2 + j * 5 + (i * j) % 3) % 3], 0)
        cx((0, (a + b) / 2, -0.05), (2 * x, b - a, 0.04), "#8F82A6", 0)
    for y in (yd, ye):
        n = int(2 * x / 1.0)
        for i in range(n):
            cx((-x + 2 * x * (i + 0.5) / n, y, 0.045), (2 * x / n - 0.02, 0.20, 0.11), ("#EFE6F2", "#E2D6E8")[i % 2], 0.03)


def gramado(x0, x1, y0, y1, noite, seed=1, tufos=40):
    cx(((x0 + x1) / 2, (y0 + y1) / 2, -0.015), (x1 - x0, y1 - y0, 0.05), "#7FC96F", 0); g = random.Random(seed)
    for i in range(tufos):
        a, b = g.uniform(x0 + 0.2, x1 - 0.2), g.uniform(y0 + 0.1, y1 - 0.1); [gira(bl((a + 0.03 * (k - 1), b, 0.05), 0.075, ("#5DAE63", "#8FD67E")[(i + k) % 2], (0.22, 0.22, 1.0), 10), 0, 18 * (k - 1)) for k in range(3)]


# ---------------------------------------------------------------- a rua das casas
CASA_X, VIZINHA_X, VIZINHO_X, AVO_X, AMIGO_X = 0.9, -5.2, 6.5, 13.0, -11.0             # onde ficam as portas
JAN_AMIGO = (-13.62, -12.42, 0.88, 2.06)                               # janela do quarto do amigo
COZ = (-2.25, -0.75, 0.95, 2.05)                                      # janela da cozinha vista da rua


def rua(noite=False):
    LEVE[0] = True
    chao_rua(noite); gramado(-26, 26, 1.6, 3.5, noite, 2, 90)
    for x in (AMIGO_X, VIZINHA_X, CASA_X, VIZINHO_X, AVO_X):            # caminhos até as portas
        cx((x, 2.40, 0.002), (1.10, 1.70, 0.03), "#D8CBE0", 0.01)
    V = lambda *k: [(jx, jz, jw, jh, ac, ve, fl) for jx, jz, jw, jh, ac, ve, fl in k]
    casa(-18.2, 5.4, "#8E9BE8", "#6E7BD0", "#5B4FA8", "#6A5DBB", noite, janelas=V((-19.6, 1.5, 0.95, 1.05, False, "#FFF6E4", True), (-16.6, 1.5, 0.95, 1.05, True, "#FFF6E4", True)), px=-18.1, porta_cor=AMAR)
    casa(-11.6, 5.2, "#8FD59B", "#66B878", "#E8604F", "#D8503F", noite, frente=True, px=AMIGO_X, porta_cor=AZUL, porta_nome="porta_amigo", vazada=JAN_AMIGO, chamine=True)
    casa(-5.6, 5.0, "#F9B3C2", "#EE8FA6", "#7E63C4", "#6D53B2", noite, janelas=V((-7.1, 1.5, 0.95, 1.05, True, TURQ, True)), px=VIZINHA_X, porta_cor=TURQ, porta_nome="porta_vizinha")
    casa(0.0, 5.4, "#6CC5D9", "#4AA6BE", "#F08A3C", "#E07A2C", noite, h=3.0, frente=True, alto=1.9, px=CASA_X, porta_cor=AMAR, porta_nome="porta_casa", vazada=COZ)
    casa(6.2, 5.0, "#FBC687", "#F0A860", "#3FA596", "#35958A", noite, janelas=V((4.75, 1.5, 0.95, 1.05, True, VERM, True)), px=VIZINHO_X, porta_cor=ROXO, porta_nome="porta_vizinho", chamine=True)
    casa(12.6, 5.0, "#C7AAF0", "#AB8ADF", "#E8604F", "#D8503F", noite, h=2.75, alto=1.6, frente=True, janelas=V((11.2, 1.45, 0.95, 1.00, True, "#FFF6E4", True)), px=AVO_X, porta_cor="#4C9C8E", porta_nome="porta_avo")
    casa(19.0, 5.2, "#FFE08A", "#F2C35A", "#5B7FD0", "#4A6EC0", noite, janelas=V((17.5, 1.5, 0.95, 1.05, True, AZUL, True), (20.4, 1.5, 0.95, 1.05, False, AZUL, True)), px=19.0, porta_cor=VERM)
    # a janela da cozinha dele: moldura e um pedaço da cozinha lá dentro
    y = 3.4; janela("x", y, *COZ, -1, CREME, 1, 1, None); cx(((COZ[0] + COZ[1]) / 2, y - 0.18, COZ[2] - 0.16), (1.75, 0.24, 0.20), MAD2, 0.02); [bl((COZ[0] + 1.5 * i / 8, y - 0.22, COZ[2] - 0.03 + 0.03 * (i % 3)), 0.085, ("#5DAE63", "#74C274")[i % 2], n=14) for i in range(9)]; [bl((COZ[0] + 0.08 + 1.5 * i / 7, y - 0.30, COZ[2] - 0.01 + 0.04 * (i % 2)), 0.048, (VERM, AMAR, ROSA)[i % 3], n=12) for i in range(7)]
    cx((-1.55, y + 2.35, 1.35), (2.7, 0.08, 2.7), "#8FD0B8", 0); [cx((q, y + 1.25, 1.35), (0.08, 2.2, 2.7), "#7FC4AA", 0) for q in (-2.45, -0.12)]; cx((-1.5, y + 1.25, 2.66), (2.6, 2.2, 0.06), "#FFF1DC", 0); cx((-1.5, y + 1.25, -0.01), (2.6, 2.2, 0.05), "#F0957A", 0); geladeira = __import__("cenarios8").geladeira; geladeira(-1.95, y + 1.92); cx((-0.85, y + 2.05, 0.44), (1.2, 0.5, 0.88), VERM, 0.02); cx((-0.85, y + 2.03, 0.90), (1.24, 0.56, 0.05), CREME, 0.015); cx((-0.85, y + 2.15, 1.95), (1.2, 0.32, 0.62), VERM, 0.02); luminaria(-1.45, y + 1.0, 1.98, 2.62, 0.20, VERM, 1.2); mesa(-1.35, y + 0.95, 1.0, 0.6, 0.74, MAD, MAD2, toalha="#FFF6E4"); point((-1.45, y + 1.0, 1.72), 34 if noite else 14, "#FFCB90", 0.12)
    # o quarto do amigo, atrás da janela dele: parede, estante, quadro e abajur
    a, b, z0, z1 = JAN_AMIGO; m = (a + b) / 2; janela("x", y, a, b, z0, z1, -1, CREME, 0, 0, None); cx((m, y - 0.18, z0 - 0.16), (b - a + 0.25, 0.24, 0.20), MAD2, 0.02); [bl((a + (b - a) * i / 7, y - 0.22, z0 - 0.03 + 0.03 * (i % 3)), 0.085, ("#5DAE63", "#74C274")[i % 2], n=14) for i in range(8)]; [bl((a + 0.08 + (b - a) * i / 6, y - 0.30, z0 - 0.01 + 0.04 * (i % 2)), 0.048, (AMAR, LAR, ROSA)[i % 3], n=12) for i in range(6)]
    [cx((q, y - 0.05, (z0 + z1) / 2), (0.30, 0.05, z1 - z0 + 0.10), "#FFF6E4", 0.02) for q in (a - 0.26, b + 0.26)]; cx((m, y + 2.05, 1.35), (2.5, 0.08, 2.7), "#8C7BE0", 0); [cx((q, y + 1.05, 1.35), (0.08, 2.0, 2.7), "#7B69D2", 0) for q in (m - 1.02, m + 1.2)]; cx((m, y + 1.05, 2.66), (2.5, 2.0, 0.06), "#FFF1DC", 0); cx((m, y + 1.05, -0.01), (2.5, 2.0, 0.05), "#C98A54", 0); cx((m + 0.62, y + 1.86, 1.50), (0.80, 0.26, 0.05), MAD, 0.01); livros(m + 0.30, y + 1.86, 1.525, 7, 3) if False else None; quadro("x", y + 2.00, m - 0.45, 1.75, 0.50, 0.60, AMAR, "#FFE9B8", -1, "sol"); [cx((m + 0.34 + 0.11 * i, y + 1.86, 1.66 + 0.02 * (i % 2)), (0.07, 0.18, 0.26 + 0.04 * (i % 2)), CORES[i % 8], 0.008) for i in range(5)]; bl((m + 0.98, y + 1.86, 1.64), 0.10, LAR); point((m, y + 0.95, 2.20), 30 if noite else 13, "#FFCB90", 0.12)
    for x, c in ((-8.35, TURQ), (3.10, VERM), (9.35, AMAR), (-14.6, ROXO)):
        correio(x, 1.95, c)
    for x0, x1 in ((-14.2, -11.7), (-10.3, -8.6), (-8.0, -5.9), (-4.5, -2.9), (3.4, 5.8), (7.2, 9.0), (9.7, 12.3), (13.7, 15.4), (15.8, 18.3), (19.7, 21.8), (-21.2, -18.8), (-17.4, -14.9)):
        cerca(x0, 1.72, x1, 1.72)
    for i, (x, y_, k, f) in enumerate(((-9.4, 2.9, 0.75, ROSA), (-3.35, 2.8, 0.85, (VERM, AMAR)), (2.35, 2.95, 0.80, (AMAR, "#FFFDF6")), (3.9, 2.7, 0.7, None), (8.7, 2.9, 0.8, ROSA), (10.1, 2.7, 0.75, (ROSA, VERM)), (14.9, 2.8, 0.85, (AMAR, ROSA, VERM)), (-14.3, 2.8, 0.8, None), (16.2, 2.8, 0.8, AMAR), (-15.8, 2.7, 0.7, VERM), (21.3, 2.8, 0.9, None), (-20.6, 2.7, 0.9, ROSA))):
        arbusto(x, y_, k, flor=f, seed=i)
    for x, y_, k in ((-8.6, 5.4, 1.15), (3.3, 5.8, 1.25), (9.4, 5.6, 1.2), (15.8, 5.6, 1.1), (-14.9, 9.2, 1.5), (22.8, 3.4, 1.3), (-22.6, 3.4, 1.3)):
        arvore(x, y_, k, seed=int(x * 3))
    for x in (-19.5, -14.0, -8.1, -2.6, 4.2, 9.9, 16.2, 22.2):
        poste(x, 1.05 if x not in (-2.6,) else 1.05, 3.3, noite)
    # vaso na porta, bicicleta, mesa do quintal da avó, hidrante e bueiro
    planta(CASA_X - 0.95, 2.95, 0, 0.9, VERM, 2, 3); planta(VIZINHA_X + 1.0, 2.95, 0, 0.85, AMAR, 1, 4); planta(AVO_X - 0.95, 2.95, 0, 0.95, TURQ, 2, 5); planta(VIZINHO_X - 0.95, 2.95, 0, 0.8, VERDE, 0, 6)
    cl((-3.6, -0.75, 0.28), 0.12, 0.56, VERM, 0.02); bl((-3.6, -0.75, 0.56), 0.13, VERM); [bl((-3.6 + s * 0.14, -0.75, 0.36), 0.055, AMAR, n=12) for s in (-1, 1)]; cl((-3.6, -0.90, 0.36), 0.06, 0.06, AMAR, 0.01, 16, "Y")
    cx((-1.5, -1.40, -0.012), (0.7, 0.24, 0.03), "#3E3A58", 0.004); [cx((-1.75 + 0.1 * i, -1.40, 0.0025), (0.035, 0.18, 0.006), "#8F88A8", 0) for i in range(6)]
    # o outro lado da rua: muro baixo, canteiro, árvores e casas
    gramado(-26, 26, -11.6, -9.4, noite, 5, 60); [cx((-24.2 + 4.4 * i, -9.72, 0.30), (3.4, 0.30, 0.60), "#E9A48C" if i % 2 else "#D98F7C", 0.02) for i in range(12)]; [cx((-24.2 + 4.4 * i, -9.72, 0.63), (3.5, 0.40, 0.08), CREME, 0.02) for i in range(12)]
    for i in range(12):
        arbusto(-24.2 + 4.4 * i + 2.2, -10.0, 1.05, flor=(ROSA, None, AMAR, None)[i % 4], seed=i + 20)
    for i, (x, w, c, c2, t, t2, fr) in enumerate(((-20, 5.2, "#F9B3C2", "#EE8FA6", "#5B7FD0", "#4A6EC0", True), (-13.6, 5.4, "#FFE08A", "#F2C35A", "#E8604F", "#D8503F", False), (-6.8, 5.2, "#A9DDF0", "#7FC0DC", "#7E63C4", "#6D53B2", True), (0.0, 5.6, "#F7A98C", "#E98A6A", "#3FA596", "#35958A", False), (7.0, 5.2, "#B9E3A8", "#93CC80", "#E8604F", "#D8503F", True), (13.8, 5.4, "#D3BDF6", "#B79AE8", "#F08A3C", "#E07A2C", False), (20.4, 5.2, "#8FD0E8", "#68B4D2", "#E8604F", "#D8503F", True))):
        with Em((x, -12.6, 0), 180):
            casa(0, w, c, c2, t, t2, noite, y=0, frente=fr, janelas=V((-1.55, 1.5, 0.95, 1.05, i % 3 != 0, "#FFF6E4", False), (1.55, 1.5, 0.95, 1.05, i % 2 == 0, "#FFF6E4", False)), px=0.0, porta_cor=CORES[(i * 3) % 8])
    for x, k in ((-16.9, 1.35), (-10.3, 1.25), (-3.4, 1.4), (3.5, 1.3), (10.4, 1.4), (17.2, 1.3), (23.6, 1.4), (-23.4, 1.3)):
        arvore(x, -11.2, k, seed=int(x * 5))
    for x in (-17.0, -5.4, 6.8, 18.6):
        poste(x, -8.9, 3.3, noite)
    carro(-16.2, -5.65, 0, VERM); carro(11.8, -5.65, 180, AZUL, 0.98)
    fundo_fora(noite)
    if noite:                                                    # peças da corrida contra o relógio (só aparecem quando a cena pede)
        with Solta("bici", (0, 0, 0)):
            bicicleta(0, 0, 0, VERM)
        with Solta("mesa_rua", (0, 0, 0)):
            mesa(0, 0, 1.45, 0.80, 0.86, MAD, MAD2, toalha="#FFF6E4")
        luar(); [area((x, 0.9, 2.3), (62, 0, 0), 1.0, 9, "#FFC98A") for x in (-7.1, 4.75, 11.2)]; area((-1.5, 2.6, 1.7), (52, 0, 0), 0.9, 12, "#FFCB90"); return info_fora(True)
    sol_dia(); return info_fora(False)


def fundo_fora(noite, r=62):
    """bem longe: morros, casinhas acesas, lua e estrelas (de noite) ou nuvens (de dia)"""
    if not noite:
        return ceu_dia(r=r, seed=9, z=8)
    g = random.Random(3)
    for i in range(130):
        a, e = g.uniform(0, 6.283), g.uniform(0.10, 1.05); bl((r * 1.5 * math.cos(a) * math.cos(e), r * 1.5 * math.sin(a) * math.cos(e), r * 1.5 * math.sin(e)), g.uniform(0.11, 0.24), ("#FFF6D8", "#DDE6FF", "#FFE9A8")[i % 3], n=8, nome="fora_estrela", emit=1.0)
    for i in range(12):
        a = i * 0.5236 + 0.2; bl((r * math.cos(a), r * math.sin(a), -r * 0.17), r * g.uniform(0.24, 0.32), ("#2B2A72", "#25235F", "#302E7C")[i % 3], (1, 1, 0.85), 28, "fora_morro", emit=1.0)
    for i in range(46):
        a = g.uniform(0, 6.283); cx((r * 0.74 * math.cos(a), r * 0.74 * math.sin(a), g.uniform(0.5, 2.8)), (0.5, 0.5, 0.6), AMAR_LUZ, 0, nome="fora_jan", emit=1.0)
    bl((-34, 62, 40), 5.2, "#FFF3C4", n=40, nome="fora_lua", emit=1.0)


# ---------------------------------------------------------------- a frente da escola
ZECA = (2.55, 0.55)


def escola(noite=False):
    LEVE[0] = True
    chao_rua(noite, 22, -7.4, -1.7, 1.7, -10.0); gramado(-22, 22, 1.7, 9.0, noite, 7, 120); cx((0, 4.6, 0.001), (2.9, 5.9, 0.03), "#E3D6E8", 0.01)
    # muro, pilares e portão
    for s in (-1, 1):
        for i in range(5):
            x = s * (3.55 + 3.5 * i); cx((x, 1.85, 0.45), (3.5, 0.26, 0.90), "#F2B77C", 0.01); cx((x, 1.85, 0.93), (3.5, 0.34, 0.08), CREME, 0.02); cx((x, 1.71, 0.20), (3.5, 0.05, 0.40), "#E09A58", 0.01); [cl((x - 1.62 + 0.27 * k, 1.85, 1.40), 0.018, 0.90, "#4A6FC0", 0.004, 10) for k in range(13)]; [cx((x, 1.85, z), (3.5, 0.04, 0.045), "#4A6FC0", 0.008) for z in (1.10, 1.80)]; cx((s * (5.30 + 3.5 * i), 1.85, 0.98), (0.36, 0.40, 1.96), "#F2B77C", 0.02); cx((s * (5.30 + 3.5 * i), 1.85, 2.00), (0.46, 0.50, 0.10), CREME, 0.02)
        cx((s * 1.75, 1.85, 1.20), (0.46, 0.50, 2.40), "#F2B77C", 0.02); cx((s * 1.75, 1.85, 2.46), (0.60, 0.64, 0.14), CREME, 0.03); bl((s * 1.75, 1.85, 2.72), 0.20, "#FFE9A8", emit=1.8 if noite else 0.15)
        point((s * 1.75, 1.35, 2.75), 60, "#FFC878", 0.2) if noite else None
    arco([(-1.75 + 3.5 * i / 24, 1.85, 2.72 + 0.72 * math.sin(math.pi * i / 24)) for i in range(25)], 0.045, "#4A6FC0"); cx((0, 1.82, 3.18), (2.3, 0.10, 0.62), "#4A6FC0", 0.05); texto("ESCOLA", (0, 1.755, 3.17), 0.36, "#FFF6E4", prof=0.02)
    for nome, s in (("portao_e", 1), ("portao_d", -1)):
        with Solta(nome, (-s * 1.50, 1.85, 0)):
            w = 1.47
            for z in (0.16, 0.95, 1.86):
                cx((s * w / 2, 0, z), (w, 0.05, 0.07), "#5B82D6", 0.012)
            for k in range(8):
                cl((s * (0.04 + (w - 0.08) * k / 7), 0, 1.03), 0.022, 1.86, "#5B82D6", 0.004, 12); bl((s * (0.04 + (w - 0.08) * k / 7), 0, 2.00), 0.045, AMAR, n=12)
            cx((s * (w - 0.10), -0.05, 1.05), (0.14, 0.05, 0.20), AMAR, 0.015)
    # guarita do seu Zeca
    gx, gy = 3.95, 0.75
    with Em((gx, gy, 0)):
        cx((0, 0, 0.55), (1.30, 1.20, 1.10), TURQ, 0.02); cx((0, 0, 1.13), (1.42, 1.32, 0.07), CREME, 0.02); [cx((sx * 0.60, sy * 0.55, 1.62), (0.09, 0.09, 0.94), CREME, 0.01) for sx in (-1, 1) for sy in (-1, 1)]; cx((0, 0.56, 1.62), (1.15, 0.05, 0.94), "#8FD6CE", 0); cx((0, 0, 2.12), (1.50, 1.40, 0.10), CREME, 0.02); prisma([(-0.92, 2.17), (0.92, 2.17), (0, 2.72)], -0.86, 0.86, VERM, b=0.03); cx((-0.15, -0.35, 1.19), (0.50, 0.30, 0.03), "#FFFDF6", 0.004); cl((0.32, -0.30, 1.24), 0.05, 0.13, AMAR, 0.01); cx((0, -0.615, 0.62), (0.80, 0.03, 0.30), "#FFF6E4", 0.01); texto("PORTARIA", (0, -0.635, 0.62), 0.135, VERM, prof=0.006)
    if noite:
        point((gx, gy, 2.0), 22, "#FFC98A", 0.10)
    # prédio
    P, P2, y = "#FFC98A", "#F2A65A", 9.0
    for s in (-1, 1):
        cx((s * 6.3, y + 3.0, 3.1), (8.8, 6.0, 6.2), P, 0); cx((s * 6.3, y - 0.03, 0.45), (8.8, 0.10, 0.90), P2, 0.02); cx((s * 6.3, y - 0.04, 3.05), (8.8, 0.14, 0.22), CREME, 0.03); cx((s * 6.3, y + 2.9, 6.28), (9.2, 6.5, 0.24), CREME, 0.05); cx((s * 6.3, y + 2.9, 6.48), (8.6, 5.9, 0.18), "#E8604F", 0.03)
        for i in range(4):
            for j, z in enumerate((1.95, 4.55)):
                x = s * (3.15 + 2.1 * i); ac = (i * 3 + j * 5 + (s > 0)) % 5 == 0; janela_rua(x, y, z, 1.35, 1.35, noite, ac, None, j == 0, seed=i)
    cx((0, y + 2.6, 3.7), (4.0, 7.0, 7.4), "#F6A88A", 0); cx((0, y - 0.95, 7.46), (4.4, 0.4, 0.26), CREME, 0.05); prisma([(-2.2, 7.55), (2.2, 7.55), (0, 8.95)], y - 1.0, y + 5.5, "#E8604F", b=0.04); [cx((s * 1.92, y - 0.93, 3.7), (0.26, 0.16, 7.4), CREME, 0.02) for s in (-1, 1)]
    cl((0, y - 0.95, 6.05), 0.92, 0.12, CREME, 0.03, 56, "Y"); cl((0, y - 1.02, 6.05), 0.76, 0.06, "#FFF3C4" if noite else "#FFFDF6", 0, 56, "Y", emit=0.7 if noite else 0); [bl((0.62 * math.sin(k * math.pi / 6), y - 1.06, 6.05 + 0.62 * math.cos(k * math.pi / 6)), 0.045, "#3A2A5C", n=10) for k in range(12)]
    for a, L in (((-10, 0.40), (0, 0)) if False else ((-8, 0.38), (0, 0.55)) if noite else ((225, 0.38), (0, 0.55))):
        gira(cx((math.sin(rad(a)) * L / 2, y - 1.07, 6.05 + math.cos(rad(a)) * L / 2), (0.055, 0.02, L), "#3A2A5C", 0.006), 0, a)
    for s in (-1, 1):
        cx((s * 0.62, y - 0.94, 1.25), (1.20, 0.10, 2.5), "#4A6FC0", 0.02); cx((s * 0.62, y - 1.00, 1.60), (0.80, 0.04, 1.3), AMAR_LUZ if noite else "#BFE6F5", 0.02, emit=0.7 if noite else 0.2)
    cx((0, y - 1.35, 2.78), (3.4, 1.0, 0.16), CREME, 0.04); [cl((s * 1.45, y - 1.65, 1.35), 0.09, 2.7, CREME, 0.02) for s in (-1, 1)]; [cx((0, y - 1.35 - 0.28 * i, 0.05 + 0.0 * i), (3.2 - 0.0 * i, 0.9, 0.10 - 0.03 * i), "#CFC4DA", 0.02) for i in range(2)]
    [janela_rua(x, y - 0.9, 4.15, 1.0, 1.25, noite, True, None, False) for x in (-0.75, 0.75)]
    # mastros, árvores, arbustos, ônibus escolar, bicicletário, faixa de pedestres
    for x, c in ((-4.3, VERDE), (-3.6, AMAR)):
        cl((x, 5.2, 2.4), 0.035, 4.8, "#DADDEB", 0.005, 14); bl((x, 5.2, 4.85), 0.08, AMAR); cx((x + 0.52, 5.2, 4.35), (0.95, 0.03, 0.62), c, 0.01); bl((x + 0.52, 5.17, 4.35), 0.16, "#FFFDF6", (1, 0.1, 1), 16)
    for i, (x, y_, k) in enumerate(((-7.6, 4.6, 1.25), (7.4, 4.4, 1.3), (-13.2, 4.4, 1.4), (13.4, 4.6, 1.35), (-18.5, 5, 1.4), (18.7, 5, 1.4))):
        arvore(x, y_, k, seed=i + 4, frutas=VERM if i % 2 else None)
    for i, x in enumerate((-10.4, -5.6, -2.4, 2.4, 5.6, 10.4)):
        arbusto(x, 2.65 if abs(x) > 3 else 6.3, 0.85, flor=((ROSA, AMAR), None, (VERM, AMAR), ROSA, None, AMAR)[i], seed=i)
    with Em((-8.2, -3.0, 0)):                                         # ônibus amarelo
        cx((0, 0, 1.25), (6.0, 2.1, 1.75), AMAR, 0.26, 5); cx((3.15, 0, 0.88), (0.9, 1.9, 1.0), AMAR, 0.20, 5); cx((0, -1.06, 1.02), (5.7, 0.03, 0.10), "#3A2A5C", 0.01); cx((0, 0, 2.18), (5.4, 1.8, 0.16), "#FFF6E4", 0.06); [cx((-2.35 + 0.95 * i, s * 1.055, 1.62), (0.76, 0.03, 0.56), "#BFE6F5" if not noite else "#5A64B0", 0.08) for i in range(5) for s in (-1, 1)]; gira(cx((3.01, 0, 1.66), (0.03, 1.6, 0.66), "#BFE6F5" if not noite else "#5A64B0", 0.08), 0, -6)
        for x in (-1.9, 2.3):
            for s in (-1, 1):
                cl((x, s * 0.98, 0.46), 0.46, 0.26, "#2F2B45", 0.07, 36, "Y"); cl((x, s * 1.12, 0.46), 0.22, 0.03, "#EFE9F2", 0.01, 28, "Y")
        [bl((3.60, s * 0.62, 0.90), 0.15, "#FFF3B0", (0.5, 1, 1), emit=0.4) for s in (-1, 1)]; texto("ESCOLAR", (0.0, -1.085, 1.18), 0.22, "#3A2A5C", prof=0.008)
    for i in range(7):
        cx((-1.35 + 0.45 * i, -4.5, -0.0125), (0.25, 5.0, 0.03), "#F2ECF6", 0)
    [poste(x, -1.05, 3.4, noite) for x in (-5.0, 6.2, -12.5, 13.5)]; bicicleta(-3.4, 1.15, 0, TURQ); bicicleta(-4.7, 1.20, 6, VERM); arco([(-5.4, 1.3, 0), (-5.4, 1.3, 0.55), (-2.7, 1.3, 0.55), (-2.7, 1.3, 0)], 0.03, "#8C93AD"); correio(7.4, 1.0, VERM); cl((-6.9, 0.9, 0.40), 0.22, 0.80, VERDE, 0.03, r2=0.26); cl((-6.9, 0.9, 0.83), 0.28, 0.08, CREME, 0.02)
    # do outro lado da rua
    gramado(-22, 22, -12.4, -10.0, noite, 8, 50); [arvore(x, -11.4, 1.35, seed=int(x + 40)) for x in (-15, -9, -3.2, 2.8, 8.8, 15)]; [arbusto(-18 + 3.0 * i, -10.6, 1.0, flor=(ROSA, None, AMAR)[i % 3], seed=i + 30) for i in range(13)]
    for i, (x, w, c, c2, t, t2) in enumerate(((-15, 6.0, "#A9DDF0", "#7FC0DC", "#7E63C4", "#6D53B2"), (-7.6, 6.0, "#F9B3C2", "#EE8FA6", "#3FA596", "#35958A"), (0, 6.2, "#D3BDF6", "#B79AE8", "#F08A3C", "#E07A2C"), (7.6, 6.0, "#B9E3A8", "#93CC80", "#E8604F", "#D8503F"), (15, 6.0, "#FFE08A", "#F2C35A", "#5B7FD0", "#4A6EC0"))):
        with Em((x, -13.6, 0), 180):
            casa(0, w, c, c2, t, t2, noite, y=0, frente=bool(i % 2), janelas=[(-1.75, 1.5, 1.0, 1.05, i % 2 == 0, "#FFF6E4", False), (1.75, 1.5, 1.0, 1.05, True, "#FFF6E4", False)], px=0.0, porta_cor=CORES[(i * 3 + 1) % 8])
    fundo_fora(noite)
    if noite:
        luar(); return info_fora(True, 24, 18)
    sol_dia(); return info_fora(False, 24, 18)


# ---------------------------------------------------------------- a pracinha
BALANCO = (5.6, 3.6); CARRINHO = (-4.6, 0.9); FONTE = (0.0, 5.4)


def pracinha(noite=False):
    LEVE[0] = True
    cx((0, 0, -0.04), (44, 40, 0.06), "#86CE74", 0); g = random.Random(11)
    for i in range(26):                                              # manchas de grama mais clara
        a, d = g.uniform(0, 6.28), g.uniform(7, 17); cl((d * math.cos(a), d * math.sin(a), -0.008), g.uniform(0.7, 1.9), 0.012, ("#93D880", "#7CC56B")[i % 2], 0, 40)
    for a in (0, 90, 180, 270):                                       # caminhos
        with Em((0, 0, 0), a):
            cx((12.5, 0, -0.012), (14, 2.3, 0.05), "#F0D5AE", 0); [cx((12.5, s * 1.18, 0.02), (14, 0.12, 0.08), "#E0BD8E", 0.02) for s in (-1, 1)]
    for r_, c, z in ((6.5, "#E0BD8E", -0.004), (6.3, "#F3DBB8", 0.0), (4.6, "#EBC896", 0.003), (4.4, "#F6E2C4", 0.006), (2.2, "#F0B48E", 0.009), (2.0, "#F6E2C4", 0.012)):
        cl((0, 0, z - 0.02), r_, 0.04, c, 0, 120)
    for i in range(24):                                              # raios de pedrinhas no piso
        a = i * math.pi / 12; [gira(cx((d * math.cos(a), d * math.sin(a), 0.004 + 0.003 * (d < 4.4)), (0.42, 0.10, 0.03), "#E3B27E", 0.012), 0, 0, math.degrees(a)) for d in (2.7, 3.3, 3.9, 5.1, 5.7)]
    # fonte
    fx, fy = FONTE; cl((fx, fy, 0.22), 1.75, 0.44, "#CFC4E4", 0.05, 72); cl((fx, fy, 0.45), 1.85, 0.08, "#EFE6F6", 0.03, 72); cl((fx, fy, 0.47), 1.58, 0.05, "#5CC8EE", 0, 72); cl((fx, fy, 0.75), 0.22, 0.70, "#CFC4E4", 0.03); cl((fx, fy, 1.12), 0.45, 0.16, "#EFE6F6", 0.03, 48, r2=0.85); cl((fx, fy, 1.20), 0.74, 0.03, "#5CC8EE", 0, 48); cl((fx, fy, 1.45), 0.12, 0.50, "#CFC4E4", 0.02); cl((fx, fy, 1.72), 0.20, 0.10, "#EFE6F6", 0.02, 32, r2=0.40); bl((fx, fy, 1.85), 0.16, "#5CC8EE")
    for i in range(12):
        a = i * math.pi / 6; arco([(fx + (0.10 + 0.75 * t) * math.cos(a), fy + (0.10 + 0.75 * t) * math.sin(a), 1.88 + 0.55 * t - 1.25 * t * t) for t in (0, 0.15, 0.3, 0.45, 0.6, 0.8, 1.0)], 0.022, "#BDEBFB"); a += 0.26; arco([(fx + (0.80 + 0.62 * t) * math.cos(a), fy + (0.80 + 0.62 * t) * math.sin(a), 1.20 + 0.20 * t - 0.92 * t * t) for t in (0, 0.25, 0.5, 0.75, 1.0)], 0.018, "#BDEBFB")
    # bancos, postes, canteiros
    for x, y, a in ((-3.6, 4.0, 42), (3.0, 4.6, -25), (-5.4, -2.0, 112), (5.4, -1.8, -110), (-2.9, -5.0, 150), (2.9, -5.0, -150)):
        banco(x, y, a, (MAD, VERM, TURQ)[int(abs(x * 3)) % 3])
    [poste(x, y, 3.3, noite) for x, y in ((-6.0, 3.4), (6.6, 0.8), (-6.4, -4.4), (6.4, -4.4))]
    for i, (x, y, k, f) in enumerate(((-2.6, 6.6, 0.9, (ROSA, AMAR)), (2.6, 6.8, 0.9, (VERM, "#FFFDF6")), (-7.6, 2.0, 1.0, AMAR), (8.4, -1.6, 1.0, ROSA), (-7.4, -2.4, 0.9, None), (7.4, 1.9, 0.8, (AMAR, VERM)), (-4.2, 7.2, 1.1, None), (4.2, 7.4, 1.0, ROSA), (-8.6, -5.4, 1.1, (VERM, AMAR)), (8.6, -5.6, 1.1, None), (-1.9, -7.2, 0.9, ROSA), (1.9, -7.2, 0.9, AMAR))):
        arbusto(x, y, k, flor=f, seed=i)
    for a in range(0, 360, 45):                                       # canteiro redondo de flores em volta da fonte
        for k in range(4):
            b = rad(a + k * 11); bl((fx + 2.25 * math.cos(b), fy + 2.25 * math.sin(b), 0.10), 0.13, ("#5DAE63", "#74C274")[k % 2], n=14); bl((fx + 2.25 * math.cos(b), fy + 2.25 * math.sin(b), 0.23), 0.065, (VERM, AMAR, ROSA, "#FFFDF6")[(k + a // 45) % 4], n=12)
    # balanços: estrutura parada e dois assentos que se mexem
    bx, by = BALANCO
    for s in (-1, 1):
        [arco([(bx + s * 1.75, by + q * 0.85, 0), (bx + s * 1.60, by, 2.42)], 0.055, VERM, v=12) for q in (-1, 1)]; cx((bx + s * 1.70, by, 0.95), (0.05, 1.05, 0.06), AMAR, 0.015)
    cl((bx, by, 2.42), 0.060, 3.4, VERM, 0.02, 20, "X"); cl((bx, by, 0.003), 1.9, 0.02, "#F6D9A0", 0, 56)
    for nome, d in (("balanco1", -0.72), ("balanco2", 0.72)):
        with Solta(nome, (bx + d, by, 2.42)):
            [cl((q * 0.27, 0, -0.95), 0.013, 1.90, "#8C93AD", 0, 10) for q in (-1, 1)]; cx((0, 0, -1.92), (0.66, 0.30, 0.05), AMAR, 0.02); [bl((q * 0.27, 0, -0.02), 0.045, "#EFE9F2", n=12) for q in (-1, 1)]
    # escorregador e gangorra
    ex, ey = 9.6, 4.2
    for s in (-1, 1):
        [cl((ex + s * 0.42, ey + q, 0.95), 0.045, 1.9, AZUL, 0.01, 16) for q in (0, 0.8)]; arco([(ex + s * 0.42, ey, 1.55), (ex + s * 0.42, ey, 2.15), (ex + s * 0.42, ey + 0.8, 2.15), (ex + s * 0.42, ey + 0.8, 1.55)], 0.03, AMAR); arco([(ex + s * 0.36, ey - 0.02, 1.62), (ex + s * 0.36, ey - 1.1, 0.95), (ex + s * 0.36, ey - 2.1, 0.32), (ex + s * 0.36, ey - 2.7, 0.24)], 0.04, VERM)
    cx((ex, ey + 0.4, 1.52), (0.92, 0.86, 0.07), VERM, 0.02); prisma([(-0.62, 2.35), (0.62, 2.35), (0, 2.95)], ey - 0.1, ey + 0.9, TURQ, b=0.03).location.x = ex; [cx((ex, ey + 0.86, 0.28 + 0.30 * i), (0.80, 0.07, 0.06), AMAR, 0.015) for i in range(4)]
    P_ = [(ey - 0.0, 1.55), (ey - 1.1, 0.88), (ey - 2.1, 0.25), (ey - 2.7, 0.18)]
    for (ya, za), (yb, zb) in zip(P_, P_[1:]):
        o = cx((ex, (ya + yb) / 2, (za + zb) / 2), (0.70, math.hypot(ya - yb, za - zb) + 0.02, 0.04), AMAR, 0.008); o.rotation_euler = (math.atan2(za - zb, ya - yb), 0, 0)
    gira(cx((-9.4, 3.8, 0.55), (3.2, 0.30, 0.08), ROXO, 0.03), 0, 11, 14); prisma([(-0.32, 0), (0.32, 0), (0, 0.52)], 3.6, 4.0, AMAR, b=0.02).location.x = -9.4
    # carrinho de sorvete
    cx_, cy = CARRINHO
    with Em((cx_, cy, 0), 24):
        cx((0, 0, 0.72), (1.55, 0.80, 0.72), "#FFF6E4", 0.08, 5); cx((0, -0.41, 0.70), (1.40, 0.03, 0.52), "#8FE0D6", 0.03); cx((0, 0, 1.10), (1.62, 0.88, 0.07), VERM, 0.025); [cl((s * 0.40, 0, 1.15), 0.17, 0.05, "#DADDEB", 0.015, 32) for s in (-1, 1)]; [cl((x, s * 0.36, 0.30), 0.30, 0.07, VERM, 0.02, 36, "Y") for x in (-0.42,) for s in (-1, 1)]; [cl((-0.42, s * 0.41, 0.30), 0.10, 0.04, AMAR, 0.01, 24, "Y") for s in (-1, 1)]; cl((0.58, 0, 0.18), 0.05, 0.36, "#8C93AD"); arco([(0.78, -0.30, 0.95), (1.05, -0.30, 1.05), (1.05, 0.30, 1.05), (0.78, 0.30, 0.95)], 0.022, "#8C93AD"); texto("SORVETE", (0, -0.435, 0.80), 0.20, VERM, prof=0.012); cl((-0.60, 0.25, 1.75), 0.022, 1.3, "#EFE9F2", 0, 12)
        for i in range(10):
            a0, a1 = i * math.pi / 5, (i + 1) * math.pi / 5; me = bpy.data.meshes.new("p"); r_ = 0.98; me.from_pydata([(-0.60, 0.25, 2.62)] + [(-0.60 + r_ * math.cos(a0 + (a1 - a0) * k / 4), 0.25 + r_ * math.sin(a0 + (a1 - a0) * k / 4), 2.26 - 0.03 * math.sin(math.pi * k / 4)) for k in range(5)] + [(-0.60 + r_ * 0.55 * math.cos(a0 + (a1 - a0) * k / 4), 0.25 + r_ * 0.55 * math.sin(a0 + (a1 - a0) * k / 4), 2.51) for k in range(5)], [], [(0, 6 + k, 7 + k) for k in range(4)] + [(6 + k, 1 + k, 2 + k, 7 + k) for k in range(4)]); o = bpy.data.objects.new("p", me); B._finish(o, (VERM, "#FFF6E4")[i % 2], 0); m = o.modifiers.new("s", "SOLIDIFY"); m.thickness = 0.02
        bl((-0.60, 0.25, 2.65), 0.05, AMAR); prisma([(-0.10, 1.62), (0.10, 1.62), (0, 1.22)], -0.34, -0.20, "#E0A35C", b=0.02).location.x = 0.62; bl((0.62, -0.27, 1.72), 0.13, ROSA); bl((0.62, -0.27, 1.88), 0.10, "#FFF6E4"); bl((0.62, -0.27, 1.99), 0.035, VERM, n=12)
    # árvores em volta e casinhas no fundo
    for i, (x, y, k) in enumerate(((-8.2, 8.4, 1.45), (-3.6, 10.0, 1.5), (3.4, 10.2, 1.5), (8.6, 8.2, 1.4), (13.0, 5.6, 1.5), (-12.8, 6.0, 1.5), (-13.0, -1.6, 1.4), (13.2, -2.2, 1.45), (-11.0, -8.6, 1.5), (11.2, -8.4, 1.5), (-5.2, -10.4, 1.5), (5.4, -10.6, 1.5), (16.6, 1.8, 1.5), (-16.8, 2.4, 1.5), (0.6, 13.0, 1.6))):
        arvore(x, y, k, seed=i, frutas=(None, VERM, None, LAR)[i % 4])
    V = [("#F9B3C2", "#EE8FA6", "#7E63C4", "#6D53B2"), ("#8FD59B", "#66B878", "#E8604F", "#D8503F"), ("#FFE08A", "#F2C35A", "#5B7FD0", "#4A6EC0"), ("#A9DDF0", "#7FC0DC", "#F08A3C", "#E07A2C"), ("#C7AAF0", "#AB8ADF", "#3FA596", "#35958A"), ("#FBC687", "#F0A860", "#E8604F", "#D8503F")]
    for i in range(16):
        a = i * 22.5 + 11; c, c2, t, t2 = V[i % 6]
        with Em((21 * math.cos(rad(a)), 19 * math.sin(rad(a)), 0), a - 90):
            casa(0, 5.6, c, c2, t, t2, noite, y=0, h=3.0 + 0.5 * (i % 3), frente=bool(i % 2), janelas=[(-1.6, 1.6, 1.0, 1.1, i % 2 == 0, "#FFF6E4", False), (1.6, 1.6, 1.0, 1.1, True, "#FFF6E4", False)], px=0.0, porta_cor=CORES[(i * 3 + 1) % 8])
    bandeirinhas((-6.0, 3.4, 3.7), (6.6, 0.8, 3.7), 34, 0.55, 0.22, 2); bandeirinhas((-6.4, -4.4, 3.7), (-6.0, 3.4, 3.7), 22, 0.45, 0.22, 5)
    fundo_fora(noite); sol_dia() if not noite else luar(); return info_fora(noite, 22, 20, bloco=1.8)


FORA = dict(rua_dia=lambda: rua(False), rua_noite=lambda: rua(True), escola_dia=lambda: escola(False), escola_noite=lambda: escola(True), pracinha=lambda: pracinha(False))
