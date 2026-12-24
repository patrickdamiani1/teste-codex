"""O monstro de pedra gigante do EP07: rochas empilhadas, olhos acesos, musgo e rachaduras.
Desenhado em unidades próprias: 100 = altura do corpo inteiro, pés em y = 0, olhando para a esquerda."""
import math, random
import skia
from rig import P_fill, P_line, C, filled, shade, light, ellipse_path

PEDRA, PEDRA2, MUSGO = "#8E86A6", "#7A7293", "#6FBF73"


def rocha(cx, cy, rx, ry, seed, n=9, jit=0.13, rot=0.0):
    """pedra de contorno anguloso, com os cantos levemente arredondados"""
    r = random.Random(seed); pts = []
    for i in range(n):
        a = rot + (i + r.uniform(-0.22, 0.22)) / n * math.tau; k = 1 + r.uniform(-jit, jit)
        pts.append((cx + math.cos(a) * rx * k, cy + math.sin(a) * ry * k))
    q = skia.Path(); q.addPoly([skia.Point(*p) for p in pts], True)
    o = skia.Path(); p = skia.Paint(PathEffect=skia.CornerPathEffect.Make(min(rx, ry) * 0.35)); p.getFillPath(q, o)
    return o, pts


def pedra(cv, cx, cy, rx, ry, seed, cor=PEDRA, out=1.15, **kw):
    q, pts = rocha(cx, cy, rx, ry, seed, **kw)
    filled(cv, q, cor, 1, outline=out)
    cv.save(); cv.clipPath(q, doAntiAlias=True)
    r = random.Random(seed + 50)
    for _ in range(3):                                # lascas claras e escuras
        a = r.uniform(0, math.tau); x, y = cx + math.cos(a) * rx * 0.5, cy + math.sin(a) * ry * 0.5
        s = r.uniform(0.12, 0.2) * min(rx, ry); z = skia.Path()
        z.moveTo(x - s, y); z.lineTo(x + s * 0.4, y - s * 0.8); z.lineTo(x + s, y + s * 0.5); z.close(); cv.drawPath(z, P_fill(shade(cor, 0.2) if _ else light(cor, 0.4)))
    cv.restore()
    return q


def _musgo(cv, x, y, w, seed):
    r = random.Random(seed); q = skia.Path()
    for i in range(5):
        u = i / 4 - 0.5; q.addCircle(x + u * w, y + abs(u) * w * 0.25, w * r.uniform(0.13, 0.19))
    q = skia.Op(q, skia.Path(), skia.PathOp.kUnion_PathOp) or q
    filled(cv, q, MUSGO, 1, outline=0.8, band=False)


def _membro(cv, x0, y0, ang, d, n, r0, r1, seed, cor):
    """corrente de pedras; devolve a ponta"""
    a = math.radians(ang)
    P = [(x0 + math.sin(a) * d * i / (n - 1), y0 + math.cos(a) * d * i / (n - 1)) for i in range(n)]
    for i, (x, y) in enumerate(P):
        k = i / (n - 1); r = r0 + (r1 - r0) * k; pedra(cv, x, y, r, r * 1.08, seed + i, cor)
    return P[-1]


def monstro(cv, x, y, u, t, passo=0.0, braco_e=20.0, braco_d=-20.0, cot_e=-20.0, cot_d=20.0, inclina=0.0, boca=0.0, dor=0.0, tonto=0.0, rach=0.0, olho=(-0.5, 0.2)):
    """u: pixels por unidade (altura = 100u). braco_*: graus (0 = para baixo, + = para a direita)."""
    cv.save(); cv.translate(x, y); cv.scale(u, u)
    resp = math.sin(t * 2.2) * 0.5
    le, ld = max(0, math.sin(passo)) * 5, max(0, -math.sin(passo)) * 5
    cv.drawOval(skia.Rect.MakeLTRB(-33, -3.5, 33, 4), P_fill("#321A38", 70))
    for sx, l, sd, cor in ((1, ld, 11, PEDRA2), (-1, le, 21, PEDRA)):      # pernas
        pedra(cv, sx * 12.5, -19 - l * 0.6, 8.5, 9.5, sd, cor); pedra(cv, sx * 14 - 2.5, -6.5 - l, 12, 7, sd + 1, cor, n=8)
    cv.translate(0, -26); cv.rotate(inclina); cv.translate(0, 26 + resp)
    # braço de trás
    ex, ey = _membro(cv, 24, -59, braco_d, 17, 3, 8.5, 7, 31, PEDRA2); hx, hy = _membro(cv, ex, ey, braco_d + cot_d, 14, 2, 7, 8, 35, PEDRA2); pedra(cv, hx, hy, 10.5, 10, 38, PEDRA2)
    tr = pedra(cv, 0, -45, 27, 22, 5, PEDRA, 1.3, n=11, jit=0.08)
    cv.save(); cv.clipPath(tr, doAntiAlias=True)
    for x1, y1, x2, y2, x3, y3 in ((-14, -30, -7, -36, 2, -31), (8, -50, 15, -44, 13, -36)):
        q = skia.Path(); q.moveTo(x1, y1); q.lineTo(x2, y2); q.lineTo(x3, y3); cv.drawPath(q, P_line(0.9, shade(PEDRA, 0.4)))
    r = random.Random(4)
    for i in range(int(rach)):                        # rachaduras com luz, uma a cada soco
        a = r.uniform(0, math.tau); x1, y1 = -8 + r.uniform(-9, 9), -47 + r.uniform(-9, 9); q = skia.Path(); q.moveTo(x1, y1)
        for _ in range(4):
            a += r.uniform(-0.7, 0.7); x1 += math.cos(a) * 5; y1 += math.sin(a) * 5; q.lineTo(x1, y1)
        cv.drawPath(q, P_line(2.0)); cv.drawPath(q, P_line(0.9, "#FFB23E"))
    cv.restore()
    _musgo(cv, 15, -64, 14, 3)
    # cabeça
    cv.save(); cv.translate(-3, -72); cv.rotate(inclina * 0.6 + dor * 10); cv.translate(3, 72)
    pedra(cv, -3, -81, 18, 15.5, 61, PEDRA, 1.3, n=10, jit=0.08); _musgo(cv, 0, -95, 17, 8)
    for sx in (-1, 1):
        ox, oy = -7 + sx * 7, -82
        if tonto > 0.5:                               # olhos de espiral
            q = skia.Path(); q.moveTo(ox, oy)
            for i in range(26):
                a = i * 0.55 + t * 7 * sx; q.lineTo(ox + math.cos(a) * i * 0.17, oy + math.sin(a) * i * 0.17)
            cv.drawCircle(ox, oy, 5, P_line(1.2)); cv.drawCircle(ox, oy, 5, P_fill("#FFF6D8")); cv.drawPath(q, P_line(0.9))
        elif dor > 0.35:                              # >  <
            for dy in (-3, 3):
                cv.drawLine(ox + sx * 3.4, oy + dy, ox - sx * 2.2, oy, P_line(1.8))
        else:
            cv.drawCircle(ox, oy, 7.5, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial(skia.Point(ox, oy), 7.5, [C("#FFB23E", 170), C("#FFB23E", 0)])))
            e = ellipse_path(ox, oy, 4.4, 4.6); cv.drawPath(e, P_line(1.6)); cv.drawPath(e, P_fill("#FFD34F"))
            cv.drawCircle(ox + olho[0] * 1.8, oy + olho[1] * 2, 1.9, P_fill("#321A38")); cv.drawCircle(ox + olho[0] * 1.8 - 0.6, oy + olho[1] * 2 - 0.7, 0.6, P_fill("#FFFFFF"))
            q = skia.Path(); q.moveTo(ox - sx * 5, oy - 1.4); q.lineTo(ox + sx * 5, oy - 6); q.lineTo(ox + sx * 4.4, oy - 8.8); q.lineTo(ox - sx * 5.4, oy - 4.6); q.close()
            filled(cv, q, shade(PEDRA, 0.25), 1, outline=0.9, band=False)
    ab = 1.6 + 6.5 * boca + 2 * dor; m = skia.Path(); m.addRoundRect(skia.Rect.MakeLTRB(-16, -74.5, 2, -74.5 + ab), 1.6, 1.6)
    cv.drawPath(m, P_line(1.8)); cv.drawPath(m, P_fill("#4A1F3A"))
    if ab > 3:
        cv.save(); cv.clipPath(m, doAntiAlias=True)
        for i in range(5):
            for yy, s in ((-74.5, 1), (-74.5 + ab, -1)):
                q = skia.Path(); xx = -15 + i * 3.8; q.moveTo(xx, yy); q.lineTo(xx + 1.7, yy + s * 2.3); q.lineTo(xx + 3.4, yy); q.close(); cv.drawPath(q, P_fill("#F1ECF2"))
        cv.restore()
    cv.restore()
    # braço da frente
    ex, ey = _membro(cv, -25, -58, braco_e, 17, 3, 9, 7.5, 41, PEDRA); hx, hy = _membro(cv, ex, ey, braco_e + cot_e, 14, 2, 7.5, 8.5, 45, PEDRA); pedra(cv, hx, hy, 11.5, 10.5, 48, PEDRA)
    if tonto > 0.5:
        for i in range(5):                            # estrelinhas em volta da cabeça
            a = t * 4 + i * math.tau / 5; estrela(cv, -3 + math.cos(a) * 20, -101 + math.sin(a) * 4.5, 3.2, "#FFD34F", a)
    cv.restore()


def estrela(cv, x, y, r, cor, rot=0.0):
    q = skia.Path()
    for i in range(10):
        a = rot + i * math.pi / 5; k = r if i % 2 == 0 else r * 0.48
        (q.lineTo if i else q.moveTo)(x + math.cos(a) * k, y + math.sin(a) * k)
    q.close(); cv.drawPath(q, P_line(r * 0.42)); cv.drawPath(q, P_fill(cor))
