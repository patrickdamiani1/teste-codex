"""Objetos de cena vetoriais. Cada função desenha centrada em (0,0), com
tamanho de referência `u` em pixels (normalmente 1 metro = u)."""
import math, random
import skia
from rig import P_fill, P_line, filled, capsule, rrect_path, ellipse_path, shade, light, C

LW = 0.012  # espessura do contorno em metros


def lw(u, k=1.0):
    return max(1.5, u * LW * k)


def _f(canvas, path, col, u, band=True, k=1.0):
    filled(canvas, path, col, 1, outline=lw(u, k), band=band)


def clock(c, u, st):
    r = u * 0.08
    for sx in (-1, 1):
        _f(c, ellipse_path(sx * r * 0.7, -r * 0.95, r * 0.38, r * 0.3), "#FFC94A" if False else "#F4D9C8", u, band=False)
    for sx in (-1, 1):
        c.drawLine(sx * r * 0.55, r * 0.8, sx * r * 0.8, r * 1.15, P_line(lw(u)))
    _f(c, ellipse_path(0, 0, r, r), "#F08A78", u)
    c.drawCircle(0, 0, r * 0.72, P_fill("#FBF8F3"))
    c.drawCircle(0, 0, r * 0.72, P_line(lw(u, 0.6)))
    c.drawLine(0, 0, 0, -r * 0.5, P_line(lw(u, 0.7)))
    c.drawLine(0, 0, r * 0.35, r * 0.1, P_line(lw(u, 0.7)))
    if st.get("ring"):
        ph = st.get("t", 0) * 40
        for sx in (-1, 1):
            for k in range(2):
                a = -60 + k * 25
                rr = r * (1.4 + 0.25 * k + 0.08 * math.sin(ph))
                c.drawArc(skia.Rect.MakeXYWH(-rr, -rr, rr * 2, rr * 2), (a if sx > 0 else 180 - a) - 12, 24, False,
                          P_line(lw(u, 0.8), "#321A38"))


def pillow(c, u, st):
    w, h = u * 0.55, u * 0.24
    p = skia.Path()
    p.moveTo(-w / 2, -h / 2)
    p.quadTo(0, -h * 0.75, w / 2, -h / 2)
    p.quadTo(w * 0.58, 0, w / 2, h / 2)
    p.quadTo(0, h * 0.75, -w / 2, h / 2)
    p.quadTo(-w * 0.58, 0, -w / 2, -h / 2)
    _f(c, p, "#FBF8F3", u)


def sock(c, u, st):
    col = st.get("col", "#F6EEE2")
    p = skia.Path()
    s = u * 0.1
    p.moveTo(-s * 0.4, -s * 1.1)
    p.lineTo(s * 0.4, -s * 1.1)
    p.lineTo(s * 0.4, s * 0.2)
    p.quadTo(s * 1.3, s * 0.25, s * 1.2, s * 0.75)
    p.quadTo(s * 0.4, s * 1.0, -s * 0.4, s * 0.6)
    p.close()
    _f(c, p, col, u)
    c.drawLine(-s * 0.4, -s * 0.8, s * 0.4, -s * 0.8, P_line(lw(u, 0.5), "#F08A78"))


def shirt(c, u, st):
    col = st.get("col", "#EDE3F2")
    s = u * 0.2
    p = skia.Path()
    p.moveTo(-s * 0.5, -s * 0.8); p.lineTo(-s * 1.1, -s * 0.4); p.lineTo(-s * 0.85, 0)
    p.lineTo(-s * 0.55, -s * 0.15); p.lineTo(-s * 0.55, s * 0.8); p.lineTo(s * 0.55, s * 0.8)
    p.lineTo(s * 0.55, -s * 0.15); p.lineTo(s * 0.85, 0); p.lineTo(s * 1.1, -s * 0.4); p.lineTo(s * 0.5, -s * 0.8)
    p.quadTo(0, -s * 0.5, -s * 0.5, -s * 0.8); p.close()
    _f(c, p, col, u)
    c.save(); c.clipPath(p, doAntiAlias=True)
    for i in range(-3, 4):
        for j in range(-2, 4):
            c.drawCircle(i * s * 0.32 + (j % 2) * s * 0.16, j * s * 0.3, s * 0.05, P_fill("#F08A78", 200))
    c.restore()
    c.drawPath(p, P_line(lw(u)))


def fan(c, u, st):
    """Pás do ventilador de teto vistas de baixo, em perspectiva achatada."""
    ang = st.get("ang", 0.0)
    R = u * 0.55
    items = []
    for k in range(4):
        a = math.radians(ang + k * 90)
        x, y = math.cos(a) * R, math.sin(a) * R * 0.18
        items.append((y, x, a))
    for y, x, a in sorted(items):
        c.save()
        c.translate(x * 0.5, y * 0.5)
        sc = abs(math.cos(a)) * 0.85 + 0.15
        bl = rrect_path(-R * 0.5 * sc, -u * 0.035, R * 0.5 * sc, u * 0.035, u * 0.03)
        _f(c, bl, "#FBF8F3", u, band=False, k=0.8)
        c.restore()
    _f(c, ellipse_path(0, 0, u * 0.13, u * 0.05), "#F2ECE4", u, band=False)


def phone(c, u, st):
    _f(c, rrect_path(-u * 0.04, -u * 0.075, u * 0.04, u * 0.075, u * 0.012), "#5B4A78", u, band=False)
    c.drawRect(skia.Rect.MakeLTRB(-u * 0.03, -u * 0.06, u * 0.03, u * 0.055), P_fill("#B5E0DA"))


def cereal_box(c, u, st):
    w, h = u * 0.2, u * 0.3
    _f(c, rrect_path(-w / 2, -h / 2, w / 2, h / 2, u * 0.01), "#FFC94A" if False else "#F5B04C", u)
    c.drawCircle(0, -h * 0.05, w * 0.28, P_fill("#FBF8F3"))
    for k in range(5):
        a = k * 1.3
        c.drawCircle(math.cos(a) * w * 0.13, -h * 0.05 + math.sin(a) * w * 0.1, w * 0.06, P_fill("#E08A3C"))
    c.drawRect(skia.Rect.MakeLTRB(-w / 2, -h / 2, w / 2, -h * 0.32), P_fill("#F08A78"))
    c.drawPath(rrect_path(-w / 2, -h / 2, w / 2, h / 2, u * 0.01), P_line(lw(u)))


def flake(c, u, st):
    r = u * 0.018
    c.drawCircle(0, 0, r, P_fill("#E9A54B"))
    c.drawCircle(0, 0, r, P_line(lw(u, 0.45)))


def milk(c, u, st):
    w, h = u * 0.13, u * 0.26
    p = skia.Path()
    p.moveTo(-w / 2, -h * 0.3); p.lineTo(0, -h / 2); p.lineTo(w / 2, -h * 0.3)
    p.lineTo(w / 2, h / 2); p.lineTo(-w / 2, h / 2); p.close()
    _f(c, p, "#FBF8F3", u)
    c.drawRect(skia.Rect.MakeLTRB(-w / 2, 0, w / 2, h * 0.25), P_fill("#3FB8AC"))
    c.drawPath(p, P_line(lw(u)))


def bowl(c, u, st):
    w = u * 0.24
    p = skia.Path()
    p.moveTo(-w / 2, -u * 0.02)
    p.cubicTo(-w * 0.45, u * 0.08, w * 0.45, u * 0.08, w / 2, -u * 0.02)
    p.close()
    _f(c, p, "#3FB8AC", u)
    c.drawOval(skia.Rect.MakeLTRB(-w / 2, -u * 0.035, w / 2, -u * 0.005), P_fill("#E2F3F0"))
    c.drawOval(skia.Rect.MakeLTRB(-w / 2, -u * 0.035, w / 2, -u * 0.005), P_line(lw(u, 0.8)))


def plate(c, u, st):
    w = u * 0.26
    c.drawOval(skia.Rect.MakeLTRB(-w / 2, -u * 0.02, w / 2, u * 0.02), P_fill("#FBF8F3"))
    c.drawOval(skia.Rect.MakeLTRB(-w / 2, -u * 0.02, w / 2, u * 0.02), P_line(lw(u, 0.8)))


def toast(c, u, st):
    s = u * 0.1
    p = skia.Path()
    p.moveTo(-s, s); p.lineTo(-s, -s * 0.4)
    p.cubicTo(-s * 1.3, -s * 1.3, s * 1.3, -s * 1.3, s, -s * 0.4)
    p.lineTo(s, s); p.close()
    _f(c, p, "#E0A15E", u)
    inner = skia.Path(p)
    m = skia.Matrix.Scale(0.78, 0.78)
    inner.transform(m)
    c.drawPath(inner, P_fill("#F4D3A0"))
    if st.get("butter"):
        c.drawRoundRect(skia.Rect.MakeLTRB(-s * 0.45, -s * 0.2, s * 0.4, s * 0.25), s * 0.1, s * 0.1, P_fill("#FFE48A"))


def spoon(c, u, st):
    c.drawLine(0, 0, 0, u * 0.16, P_line(lw(u, 2.2)))
    c.drawLine(0, 0, 0, u * 0.16, P_line(lw(u, 1.0), "#D9D3DC"))
    _f(c, ellipse_path(0, -u * 0.01, u * 0.025, u * 0.035), "#D9D3DC", u, band=False, k=0.7)


def remote(c, u, st):
    _f(c, rrect_path(-u * 0.025, -u * 0.09, u * 0.025, u * 0.09, u * 0.015), "#5B5367", u, band=False)
    for k in range(3):
        c.drawCircle(0, -u * 0.05 + k * u * 0.035, u * 0.009, P_fill("#F08A78" if k == 0 else "#C9C3C8"))


def cushion(c, u, st):
    col = st.get("col", "#3FB8AC")
    s = u * 0.2
    p = skia.Path()
    p.moveTo(-s, -s); p.quadTo(0, -s * 0.7, s, -s); p.quadTo(s * 0.7, 0, s, s)
    p.quadTo(0, s * 0.7, -s, s); p.quadTo(-s * 0.7, 0, -s, -s); p.close()
    _f(c, p, col, u)


def sneaker(c, u, st):
    s = u * 0.14
    p = skia.Path()
    p.moveTo(-s, s * 0.35); p.lineTo(-s, -s * 0.3); p.quadTo(-s * 0.5, -s * 0.55, -s * 0.1, -s * 0.2)
    p.quadTo(s * 0.7, -s * 0.1, s, s * 0.15); p.lineTo(s, s * 0.35); p.close()
    _f(c, p, "#F08A78", u)
    c.drawLine(-s, s * 0.22, s, s * 0.22, P_line(lw(u, 0.6)))


def trash_bag(c, u, st):
    s = u * 0.22
    p = skia.Path()
    p.moveTo(-s * 0.15, -s * 0.85)
    p.cubicTo(-s * 1.1, -s * 0.5, -s * 1.1, s * 0.9, 0, s * 0.9)
    p.cubicTo(s * 1.1, s * 0.9, s * 1.1, -s * 0.5, s * 0.15, -s * 0.85)
    p.close()
    _f(c, p, "#5B5367", u)
    c.drawLine(-s * 0.2, -s * 0.9, -s * 0.35, -s * 1.15, P_line(lw(u, 1.4), "#5B5367"))
    c.drawLine(s * 0.2, -s * 0.9, s * 0.35, -s * 1.15, P_line(lw(u, 1.4), "#5B5367"))


def purse(c, u, st):
    s = u * 0.07
    _f(c, rrect_path(-s, -s * 0.7, s, s * 0.7, s * 0.4), "#2E8F87", u, band=False)
    c.drawLine(-s * 0.6, -s * 0.7, s * 0.6, -s * 0.7, P_line(lw(u, 0.7), "#FFC94A"))


def balloon(c, u, st):
    """Balão de festa; a origem é a ponta do barbante."""
    col = st.get("col", "#F07D6A")
    t = st.get("t", 0.0)
    r = u * 0.13
    path = skia.Path()
    path.moveTo(0, 0)
    path.cubicTo(u * 0.05, -u * 0.15, -u * 0.05, -u * 0.3, math.sin(t * 2) * u * 0.02, -u * 0.48)
    c.drawPath(path, P_line(lw(u, 0.5), "#321A38"))
    _f(c, ellipse_path(0, -u * 0.48 - r * 1.15, r, r * 1.18), col, u)
    knot = skia.Path(); knot.moveTo(-r * 0.15, -u * 0.47); knot.lineTo(r * 0.15, -u * 0.47); knot.lineTo(0, -u * 0.48 - r * 0.1); knot.close()
    c.drawPath(knot, P_fill(col))
    c.drawOval(skia.Rect.MakeXYWH(-r * 0.55, -u * 0.48 - r * 1.9, r * 0.35, r * 0.6), P_fill("#FFFFFF", 110))


def ball(c, u, st):
    r = u * 0.11
    _f(c, ellipse_path(0, 0, r, r), "#FBF8F3", u)
    c.save(); c.rotate(st.get("rot", 0))
    for k in range(5):
        a = k * 2 * math.pi / 5
        c.drawCircle(math.cos(a) * r * 0.7, math.sin(a) * r * 0.7, r * 0.2, P_fill("#F08A78"))
    c.drawCircle(0, 0, r * 0.25, P_fill("#F08A78"))
    c.restore()
    c.drawCircle(0, 0, r, P_line(lw(u)))


def wrapper(c, u, st):
    s = u * 0.05
    p = skia.Path()
    p.moveTo(-s, -s * 0.5); p.lineTo(-s * 1.5, -s * 0.8); p.lineTo(-s * 1.5, s * 0.8); p.lineTo(-s, s * 0.5)
    p.lineTo(s, s * 0.5); p.lineTo(s * 1.5, s * 0.8); p.lineTo(s * 1.5, -s * 0.8); p.lineTo(s, -s * 0.5); p.close()
    _f(c, p, "#B5E0DA", u, band=False, k=0.7)


def pigeon(c, u, st):
    s = u * 0.16
    fly = st.get("fly", 1.0)
    flap = math.sin(st.get("t", 0) * 18) * fly + (1 - fly) * 0.18
    _f(c, ellipse_path(0, 0, s, s * 0.55), "#B9B2C2", u, band=False)
    _f(c, ellipse_path(s * 0.85, -s * 0.35, s * 0.38, s * 0.36), "#B9B2C2", u, band=False)
    c.drawCircle(s * 0.95, -s * 0.42, s * 0.07, P_fill("#321A38"))
    bk = skia.Path(); bk.moveTo(s * 1.2, -s * 0.38); bk.lineTo(s * 1.45, -s * 0.3); bk.lineTo(s * 1.2, -s * 0.24); bk.close()
    c.drawPath(bk, P_fill("#F5B04C"))
    w = skia.Path(); w.moveTo(-s * 0.3, -s * 0.2); w.lineTo(s * 0.4, -s * 0.2); w.lineTo(-s * 0.1, -s * 0.2 - s * 1.1 * flap)
    w.close()
    _f(c, w, "#9D95A9", u, band=False, k=0.8)


def cap(c, u, st):
    s = u * 0.12
    p = skia.Path()
    p.addArc(skia.Rect.MakeLTRB(-s, -s * 0.9, s, s * 0.9), 180, 180)
    p.close()
    _f(c, p, "#3FB8AC", u)
    _f(c, rrect_path(s * 0.2, -s * 0.12, s * 1.6, s * 0.08, s * 0.08), "#2E8F87", u, band=False)


def coin(c, u, st):
    r = u * 0.025
    _f(c, ellipse_path(0, 0, r, r), "#E8C25A", u, band=False, k=0.7)
    c.drawCircle(0, 0, r * 0.55, P_line(lw(u, 0.4), "#B8912E"))


def orange(c, u, st):
    r = u * 0.05
    _f(c, ellipse_path(0, 0, r, r), "#F59A3E", u, band=False, k=0.8)
    c.drawCircle(-r * 0.1, -r * 0.85, r * 0.15, P_fill("#7CC2A0"))


def orange_bag(c, u, st):
    s = u * 0.14
    for i, (x, y) in enumerate([(-0.5, 0.3), (0.5, 0.3), (0, -0.2), (-0.4, -0.5), (0.45, -0.45), (0, 0.65)]):
        orange(c, u * 1.05, st) if False else None
        c.save(); c.translate(x * s, y * s); orange(c, u, st); c.restore()
    # rede
    p = skia.Path()
    p.addOval(skia.Rect.MakeLTRB(-s * 1.05, -s * 1.0, s * 1.05, s * 1.05))
    c.drawPath(p, P_line(lw(u, 0.5), "#D9705F"))
    for k in range(-3, 4):
        c.drawLine(k * s * 0.3, -s * 0.95, k * s * 0.3, s, P_line(lw(u, 0.35), "#D9705F", a=160))
    c.drawLine(0, -s * 1.0, 0, -s * 1.35, P_line(lw(u, 0.8), "#D9705F"))


def watermelon(c, u, st):
    rx, ry = u * 0.3, u * 0.22
    _f(c, ellipse_path(0, 0, rx, ry), "#5FAE6E", u)
    e = ellipse_path(0, 0, rx, ry)
    c.save(); c.clipPath(e, doAntiAlias=True)
    for k in range(-4, 5):
        p = skia.Path(); p.moveTo(k * rx * 0.25, -ry); p.quadTo(k * rx * 0.25 + rx * 0.12, 0, k * rx * 0.25, ry)
        c.drawPath(p, P_line(u * 0.03, "#3F8A55"))
    c.restore()
    c.drawPath(e, P_line(lw(u)))


def star(c, u, st):
    R = u * st.get("R", 0.32)
    p = skia.Path()
    for k in range(10):
        a = -math.pi / 2 + k * math.pi / 5
        r = R if k % 2 == 0 else R * 0.45
        (p.moveTo if k == 0 else p.lineTo)(math.cos(a) * r, math.sin(a) * r)
    p.close()
    glow = st.get("glow", 0.0)
    if glow > 0:
        pg = skia.Paint(AntiAlias=True, Color=C("#FFE48A", int(120 * glow)))
        pg.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, R * 0.6))
        c.drawCircle(0, 0, R * 1.3, pg)
    filled(c, p, "#FFC94A", 1, outline=lw(u, 1.2), band=True)


def elastic(c, u, st):
    """Elástico amarelo solto (anel franzido)."""
    r = u * 0.045
    p = skia.Path()
    for k in range(25):
        a = 2 * math.pi * k / 24
        rr = r * (1 + 0.12 * math.sin(a * 8))
        (p.moveTo if k == 0 else p.lineTo)(math.cos(a) * rr, math.sin(a) * rr * 0.8)
    p.close()
    c.drawPath(p, P_line(u * 0.03, "#321A38"))
    c.drawPath(p, P_line(u * 0.02, "#FFC94A"))


def pencil(c, u, st):
    L = u * 0.17
    _f(c, rrect_path(-L / 2, -u * 0.012, L / 2, u * 0.012, u * 0.008), "#FFC94A", u, band=False, k=0.7)
    tip = skia.Path(); tip.moveTo(L / 2, -u * 0.012); tip.lineTo(L / 2 + u * 0.03, 0); tip.lineTo(L / 2, u * 0.012); tip.close()
    _f(c, tip, "#F3D9B8", u, band=False, k=0.6)
    c.drawRect(skia.Rect.MakeLTRB(-L / 2 - u * 0.012, -u * 0.012, -L / 2, u * 0.012), P_fill("#F08A78"))


def cashbox(c, u, st):
    _f(c, rrect_path(-u * 0.15, -u * 0.07, u * 0.15, u * 0.07, u * 0.02), "#3FB8AC", u)


def cart(c, u, st):
    """Carrinho de feira (puxado pela alça)."""
    s = u * 0.5
    _f(c, rrect_path(-s * 0.45, -s * 1.1, s * 0.45, s * 0.2, s * 0.08), "#3FB8AC", u)
    for k in range(4):
        c.drawLine(-s * 0.45, -s * 0.85 + k * s * 0.28, s * 0.45, -s * 0.85 + k * s * 0.28, P_line(lw(u, 0.5), "#2E8F87"))
    c.drawLine(s * 0.45, -s * 1.1, s * 0.75, -s * 1.6, P_line(lw(u, 1.8)))
    for x in (-s * 0.3, s * 0.3):
        _f(c, ellipse_path(x, s * 0.35, s * 0.17, s * 0.17), "#5B5367", u, band=False)
    for k, col in enumerate(("#F59A3E", "#9BC53D", "#F4D35E")):
        c.drawCircle(-s * 0.25 + k * s * 0.25, -s * 1.15, s * 0.13, P_fill(col))
        c.drawCircle(-s * 0.25 + k * s * 0.25, -s * 1.15, s * 0.13, P_line(lw(u, 0.6)))


def mic(c, u, st):
    c.drawLine(0, 0, 0, u * 0.3, P_line(lw(u, 1.5)))
    _f(c, ellipse_path(0, -u * 0.03, u * 0.035, u * 0.045), "#5B5367", u, band=False)


def switch(c, u, st):
    _f(c, rrect_path(-u * 0.08, -u * 0.06, u * 0.08, u * 0.06, u * 0.02), "#F6EEE2", u, band=False)
    on = st.get("on", 0)
    _f(c, rrect_path(-u * 0.025, -u * 0.045 + (0 if on else u * 0.04), u * 0.025, u * 0.005 + (0 if on else u * 0.04),
                     u * 0.01), "#F08A78", u, band=False, k=0.6)


def puddle(c, u, st):
    """Poça de leite grudada no teto (pendendo pra baixo, de cabeça pra baixo)."""
    w = u * st.get("w", 0.4)
    p = skia.Path()
    p.moveTo(-w / 2, 0)
    p.cubicTo(-w * 0.45, w * 0.08, -w * 0.2, w * 0.12, 0, w * 0.1)
    p.cubicTo(w * 0.2, w * 0.13, w * 0.45, w * 0.07, w / 2, 0)
    p.close()
    _f(c, p, "#FBF8F3", u, band=False, k=0.8)


def drop(c, u, st):
    r = u * 0.018
    p = skia.Path()
    p.moveTo(0, r * 2.0)
    p.cubicTo(r * 1.2, r * 0.6, r * 1.0, -r, 0, -r)
    p.cubicTo(-r * 1.0, -r, -r * 1.2, r * 0.6, 0, r * 2.0)
    col = st.get("col", "#FBF8F3")
    _f(c, p, col, u, band=False, k=0.6)


def blanket(c, u, st):
    """Cobertor da cama do quarto (sobreposto ao personagem deitado)."""
    w, h = u * st.get("w", 1.5), u * st.get("h", 0.22)
    p = skia.Path()
    p.moveTo(-w / 2, -h * 0.35)
    p.cubicTo(-w * 0.2, -h * 0.7 - st.get("bump", 0) * u * 0.12, w * 0.2, -h * 0.55, w / 2, -h * 0.4)
    p.lineTo(w / 2 + u * 0.04, h / 2)
    p.lineTo(-w / 2 - u * 0.02, h / 2)
    p.close()
    _f(c, p, "#F2B7A8", u)
    c.drawLine(-w * 0.45, h * 0.05, w * 0.45, h * 0.05, P_line(lw(u, 0.5), "#D9705F", a=150))


def poster(c, u, st):
    """Cartaz do concurso, com desenho do Tião (árvore e estrela)."""
    w, h = u * 0.95, u * 0.7
    _f(c, rrect_path(-w / 2, -h / 2, w / 2, h / 2, u * 0.015), "#FBF8F3", u, band=False)
    # árvore desenhada a lápis de cor
    tri = skia.Path(); tri.moveTo(-w * 0.32, h * 0.32); tri.lineTo(-w * 0.12, -h * 0.25); tri.lineTo(w * 0.08, h * 0.32); tri.close()
    c.drawPath(tri, P_fill("#5FAE6E"))
    c.drawPath(tri, P_line(lw(u, 0.6), "#3F8A55"))
    c.save(); c.translate(-w * 0.12, -h * 0.3); star(c, u, {"R": 0.07}); c.restore()
    for k, (x, y) in enumerate([(-0.2, 0.15), (-0.08, 0.05), (-0.15, -0.05), (0.0, 0.2)]):
        c.drawCircle(x * w, y * h, u * 0.012, P_fill(("#F08A78", "#3FB8AC", "#FFC94A", "#F08A78")[k]))
    font = st["font"]
    f1 = skia.Font(font, u * 0.085)
    f2 = skia.Font(font, u * 0.06)
    pt = P_fill("#321A38")
    c.drawString("HOJE 20h", w * 0.02, -h * 0.12, f1, pt)
    c.drawString("ESTRELA:", w * 0.02, h * 0.08, f2, pt)
    c.drawString("TIÃO", w * 0.02, h * 0.25, f1, P_fill("#D9705F"))


def door(c, u, st):
    """Porta (2D) sobre a porta do cenário; open 0..1 gira na dobradiça da direita."""
    w, h = u * st.get("w", 0.9), u * st.get("h", 2.06)
    op = st.get("open", 0.0)
    col = st.get("col", "#F4BFB2")
    if op > 0.01:
        c.drawRect(skia.Rect.MakeLTRB(-w / 2, -h, w / 2, 0), P_fill("#6A4E5E"))
    ww = w * max(0.08, 1 - op * 0.92)
    _f(c, rrect_path(w / 2 - ww, -h, w / 2, 0, u * 0.01), col, u, band=False)
    kx = w / 2 - ww + ww * 0.12
    c.drawCircle(kx, -h * 0.48, u * 0.04, P_fill("#FFC94A"))
    c.drawCircle(kx, -h * 0.48, u * 0.04, P_line(lw(u, 0.7)))


def awning(c, u, st):
    """Toldo listrado da barraca. bulge 0..1 estufa pra cima; rip 0..1 rasga."""
    w, h = u * 2.7, u * 0.35
    b = st.get("bulge", 0.0)
    rip = st.get("rip", 0.0)
    path = skia.Path()
    top = -h / 2 - b * u * 0.9
    path.moveTo(-w / 2, h / 2)
    path.cubicTo(-w / 2, top, w / 2, top, w / 2, h / 2)
    # bainha com recortes
    n = 9
    for k in range(n, -1, -1):
        x = -w / 2 + w * k / n
        path.lineTo(x, h / 2 + (u * 0.08 if k % 2 else 0))
    path.close()
    c.save(); c.clipPath(path, doAntiAlias=True)
    c.drawPath(path, P_fill("#F08A78"))
    for k in range(-6, 7, 2):
        sp = skia.Path()
        sp.moveTo(k * w / 12, h)
        sp.cubicTo(k * w / 12 * 0.7, top, (k + 1) * w / 12 * 0.7, top, (k + 1) * w / 12, h)
        sp.close()
        c.drawPath(sp, P_fill("#FBF8F3"))
    sh = skia.Path(path); sh.offset(-u * 0.1, -u * 0.05)
    c.drawColor(C("#321A38", 40))
    c.restore()
    if rip > 0:
        rp = skia.Path()
        rx = st.get("rip_x", 0.0) * u
        rp.moveTo(rx, top * 0.6)
        for k in range(6):
            rp.lineTo(rx + (k % 2 - 0.5) * u * 0.12 * rip, top * 0.6 + k * u * 0.06 * rip)
        c.drawPath(rp, P_line(u * 0.08 * rip, "#321A38"))
    c.drawPath(path, P_line(lw(u, 1.3)))


def ladder(c, u, st):
    h = u * st.get("h", 2.5)
    for x in (-u * 0.2, u * 0.2):
        c.drawLine(x, 0, x * 0.8, -h, P_line(lw(u, 2.5)))
        c.drawLine(x, 0, x * 0.8, -h, P_line(lw(u, 1.2), "#C9C3C8"))
    for k in range(1, int(st.get("h", 2.5) / 0.3)):
        y = -k * u * 0.3
        c.drawLine(-u * 0.19, y, u * 0.19, y, P_line(lw(u, 1.0), "#8C8592"))


def speedlines(c, u, st):
    n = st.get("n", 3)
    L = u * st.get("L", 0.4)
    for k in range(n):
        x = (k - (n - 1) / 2) * u * 0.06
        c.drawLine(x, 0, x, L, P_line(lw(u, 0.7), "#321A38", a=150))


def stool(c, u, st):
    h = u * st.get("h", 0.5)
    w = u * 0.42
    for x in (-w * 0.38, w * 0.38):
        c.drawLine(x, -h + u * 0.05, x * 1.15, 0, P_line(lw(u, 3.2)))
        c.drawLine(x, -h + u * 0.05, x * 1.15, 0, P_line(lw(u, 1.6), "#B98163"))
    c.drawLine(-w * 0.4, -h * 0.45, w * 0.4, -h * 0.45, P_line(lw(u, 1.2), "#B98163"))
    _f(c, rrect_path(-w / 2, -h - u * 0.02, w / 2, -h + u * 0.06, u * 0.03), "#3FB8AC", u, band=False)


def book(c, u, st):
    col = st.get("col", "#F08A78")
    _f(c, rrect_path(-u * 0.12, -u * 0.08, u * 0.12, u * 0.08, u * 0.01), col, u, band=False)
    c.drawLine(-u * 0.1, u * 0.05, u * 0.1, u * 0.05, P_line(lw(u, 0.5), "#FBF8F3"))


def teddy(c, u, st):
    s = u * 0.1
    for x in (-s * 0.7, s * 0.7):
        _f(c, ellipse_path(x, -s * 1.3, s * 0.35, s * 0.35), "#C99A6E", u, band=False)
    _f(c, ellipse_path(0, s * 0.5, s * 0.8, s * 0.9), "#C99A6E", u, band=False)
    _f(c, ellipse_path(0, -s * 0.7, s * 0.75, s * 0.7), "#C99A6E", u, band=False)
    c.drawCircle(-s * 0.28, -s * 0.8, s * 0.09, P_fill("#321A38"))
    c.drawCircle(s * 0.28, -s * 0.8, s * 0.09, P_fill("#321A38"))
    c.drawCircle(0, -s * 0.5, s * 0.14, P_fill("#5A2436"))


def bottle(c, u, st):
    """garrafa de cerveja (sem marca), em pé; rot=90 deita"""
    w, h = u * 0.075, u * 0.27
    p = skia.Path()
    p.moveTo(-w / 2, h / 2)
    p.lineTo(-w / 2, -h * 0.08)
    p.cubicTo(-w / 2, -h * 0.22, -w * 0.2, -h * 0.24, -w * 0.2, -h * 0.34)
    p.lineTo(-w * 0.2, -h / 2); p.lineTo(w * 0.2, -h / 2); p.lineTo(w * 0.2, -h * 0.34)
    p.cubicTo(w * 0.2, -h * 0.24, w / 2, -h * 0.22, w / 2, -h * 0.08)
    p.lineTo(w / 2, h / 2); p.close()
    _f(c, p, "#9A5B2C" if st.get("cor", 0) < 0.5 else "#4F7F55", u, k=0.8)
    _f(c, rrect_path(-w / 2, h * 0.02, w / 2, h * 0.3, 1), "#F4E3B8", u, band=False, k=0.6)
    c.drawCircle(0, h * 0.16, w * 0.2, P_fill("#D9705F"))


def can(c, u, st):
    """lata amassada"""
    w, h = u * 0.068, u * 0.12
    p = skia.Path()
    p.moveTo(-w / 2, -h / 2); p.lineTo(w / 2, -h / 2); p.lineTo(w * 0.32, 0); p.lineTo(w / 2, h / 2)
    p.lineTo(-w / 2, h / 2); p.lineTo(-w * 0.36, h * 0.05); p.close()
    _f(c, p, "#C9C3C8", u, k=0.8)
    c.drawLine(-w * 0.4, -h * 0.2, w * 0.4, -h * 0.2, P_line(lw(u, 1.2), "#D9705F"))


def family_drawing(c, u, st):
    """desenho da Lara: a família e o pai de costas (novo=1: de frente, de mãos dadas)"""
    w, h = u * 0.62, u * 0.46
    _f(c, rrect_path(-w / 2, -h / 2, w / 2, h / 2, 2), "#FFFDF5", u, band=False, k=0.8)
    novo = st.get("novo", 0) > 0.5
    for x, k, col in ((-0.2, 0.62, "#A78BD0"), (-0.07, 0.5, "#6DB56F"), (0.06, 0.85, "#F2B84B"), (0.21, 1.0, "#6C86AE")):
        cx, b, H = x * u, h * 0.4, k * h * 0.72
        r = H * 0.19
        c.drawLine(cx, b - H * 0.62, cx, b - H * 0.25, P_line(lw(u, 2.6), col))
        for sx in (-1, 1):
            c.drawLine(cx, b - H * 0.25, cx + sx * r * 0.7, b, P_line(lw(u, 0.9)))
            c.drawLine(cx, b - H * 0.5, cx + sx * r * 1.5, b - H * 0.38, P_line(lw(u, 0.8)))
        costas = k == 1.0 and not novo
        c.drawCircle(cx, b - H * 0.8, r, P_fill("#5A3A30" if costas else "#F6CDB3"))
        c.drawCircle(cx, b - H * 0.8, r, P_line(lw(u, 0.8)))
        if not costas:
            for sx in (-1, 1):
                c.drawCircle(cx + sx * r * 0.35, b - H * 0.82, r * 0.12, P_fill("#321A38"))
            c.drawArc(skia.Rect.MakeXYWH(cx - r * 0.4, b - H * 0.8 - r * 0.2, r * 0.8, r * 0.7), 20, 140, False, P_line(lw(u, 0.6)))


def dino(c, u, st):
    """dinossauro de brinquedo do Davi. fita=0: pata quebrada; fita=1: enrolado em fita (múmia-ssauro)"""
    s = u * 0.14
    g = "#6CC08B"
    p = skia.Path()
    p.moveTo(-s * 1.7, s * 0.15)
    p.cubicTo(-s * 1.1, s * 0.1, -s * 0.9, -s * 0.5, -s * 0.2, -s * 0.5)
    p.cubicTo(s * 0.3, -s * 0.5, s * 0.35, -s * 0.9, s * 0.35, -s * 1.25)
    p.cubicTo(s * 0.35, -s * 1.75, s * 1.35, -s * 1.75, s * 1.4, -s * 1.2)
    p.cubicTo(s * 1.4, -s * 0.85, s * 0.95, -s * 0.8, s * 0.9, -s * 0.5)
    p.cubicTo(s * 0.9, s * 0.5, s * 0.3, s * 0.6, -s * 0.3, s * 0.55)
    p.cubicTo(-s * 0.9, s * 0.55, -s * 1.2, s * 0.5, -s * 1.7, s * 0.15)
    p.close()
    fita = st.get("fita", 0) > 0.5
    pernas = (-0.45, 0.45)
    for i, x in enumerate(pernas):
        if i == 1 and not fita:
            _f(c, rrect_path(x * s - s * 0.2, s * 0.35, x * s + s * 0.2, s * 0.62, s * 0.08), g, u, band=False)
        else:
            _f(c, rrect_path(x * s - s * 0.2, s * 0.35, x * s + s * 0.24, s * 1.05, s * 0.12), g, u, band=False)
    for k in range(4):
        q = skia.Path(); x, y = -s * 0.95 + k * s * 0.36, -s * (0.2 + 0.13 * k)
        q.moveTo(x - s * 0.16, y + s * 0.1); q.lineTo(x, y - s * 0.3); q.lineTo(x + s * 0.18, y); q.close()
        _f(c, q, "#F2B84B", u, band=False, k=0.7)
    _f(c, p, g, u)
    if fita:
        c.save(); c.clipPath(p, doAntiAlias=True)
        for x, y, a in ((-1.1, 0.2, 60), (-0.6, 0, 75), (-0.1, 0, 95), (0.35, -0.1, 70), (0.7, -0.75, 10), (0.9, -1.5, -14), (0.6, 0.2, 20)):
            c.save(); c.translate(x * s, y * s); c.rotate(a)
            c.drawRect(skia.Rect.MakeLTRB(-s, -s * 0.11, s, s * 0.11), P_fill("#FBF3E0"))
            c.drawRect(skia.Rect.MakeLTRB(-s, -s * 0.11, s, s * 0.11), P_line(lw(u, 0.35)))
            c.restore()
        c.restore()
        c.drawPath(p, P_line(lw(u)))
        for x in pernas:
            c.drawRect(skia.Rect.MakeLTRB(x * s - s * 0.2, s * 0.66, x * s + s * 0.24, s * 0.84), P_fill("#FBF3E0"))
    c.drawCircle(s * 0.98, -s * 1.28, s * 0.12, P_fill("#321A38"))
    c.drawArc(skia.Rect.MakeXYWH(s * 0.85, -s * 1.2, s * 0.45, s * 0.3), 20, 110, False, P_line(lw(u, 0.5)))


def copo(c, u, st):
    """copo de leite; cheio=1/0"""
    w, h = u * 0.1, u * 0.17
    if st.get("cheio", 1) > 0.5:
        c.drawRect(skia.Rect.MakeLTRB(-w * 0.44, -h * 0.28, w * 0.44, h * 0.47), P_fill("#FFFFFF"))
    c.drawPath(rrect_path(-w / 2, -h / 2, w / 2, h / 2, w * 0.12), P_fill("#CFE8F2", 90))
    c.drawPath(rrect_path(-w / 2, -h / 2, w / 2, h / 2, w * 0.12), P_line(lw(u, 0.9)))


def poca(c, u, st):
    """poça de leite no chão; w = largura em metros"""
    w = u * st.get("w", 0.6)
    if w < 2:
        return
    p = ellipse_path(0, 0, w / 2, w * 0.1)
    p.addOval(skia.Rect.MakeXYWH(w * 0.28, -w * 0.02, w * 0.34, w * 0.1))
    p.addOval(skia.Rect.MakeXYWH(-w * 0.62, w * 0.0, w * 0.3, w * 0.09))
    c.drawPath(p, P_line(lw(u, 1.6)))
    c.drawPath(p, P_fill("#FDFBF6"))


def pano(c, u, st):
    s = u * 0.13
    p = skia.Path()
    p.moveTo(-s, -s * 0.2); p.cubicTo(-s * 0.4, -s * 0.7, s * 0.4, -s * 0.3, s, -s * 0.4)
    p.cubicTo(s * 1.2, s * 0.2, s * 0.6, s * 0.5, 0, s * 0.35); p.cubicTo(-s * 0.5, s * 0.55, -s * 1.2, s * 0.4, -s, -s * 0.2)
    p.close()
    _f(c, p, "#7CC4E0", u, band=False)


def pao(c, u, st):
    """pão meio torto"""
    s = u * 0.1
    p = skia.Path()
    p.moveTo(-s * 1.3, s * 0.3); p.cubicTo(-s * 1.4, -s * 0.7, s * 0.6, -s * 1.0, s * 1.3, -s * 0.1)
    p.cubicTo(s * 1.4, s * 0.5, -s * 0.8, s * 0.8, -s * 1.3, s * 0.3); p.close()
    _f(c, p, "#DE9A54", u)
    for x in (-0.6, 0.0, 0.6):
        c.drawLine(x * s - s * 0.12, -s * 0.45, x * s + s * 0.16, -s * 0.05, P_line(lw(u, 0.7), "#A8662F"))


def bandeja(c, u, st):
    """bandeja com uma flor numa caneca (pão e copo são objetos soltos)"""
    w = u * 0.3
    x = -w * 0.62
    c.drawLine(x, -u * 0.12, x - u * 0.01, -u * 0.27, P_line(lw(u, 1.0), "#5F9E5A"))
    for k in range(5):
        a = k * 2 * math.pi / 5
        c.drawCircle(x - u * 0.01 + math.cos(a) * u * 0.03, -u * 0.28 + math.sin(a) * u * 0.03, u * 0.024, P_fill("#F08AA0"))
    c.drawCircle(x - u * 0.01, -u * 0.28, u * 0.02, P_fill("#FFD34F"))
    _f(c, rrect_path(x - u * 0.045, -u * 0.13, x + u * 0.045, -u * 0.02, u * 0.012), "#4F8FC0", u, band=False)
    _f(c, rrect_path(-w, -u * 0.025, w, u * 0.015, u * 0.015), "#C98A5A", u, band=False)


def foto(c, u, st):
    """foto antiga: o Roberto sorrindo com a Lara bebê no colo"""
    w, h = u * 0.4, u * 0.5
    _f(c, rrect_path(-w / 2, -h / 2, w / 2, h / 2, u * 0.02), "#A8663A", u, band=False)
    m = skia.Rect.MakeLTRB(-w * 0.38, -h * 0.4, w * 0.38, h * 0.4)
    c.drawRect(m, P_fill("#F3E2BE")); c.save(); c.clipRect(m)
    _f(c, ellipse_path(0, h * 0.36, w * 0.27, h * 0.3), "#7FA3C4", u, band=False, k=0.6)
    r = w * 0.17
    c.drawCircle(0, -h * 0.12, r, P_fill("#EDBD9E")); c.drawCircle(0, -h * 0.12, r, P_line(lw(u, 0.7)))
    c.save(); c.clipRect(skia.Rect.MakeLTRB(-w, -h, w, -h * 0.18)); c.drawCircle(0, -h * 0.12, r, P_fill("#3E2A25")); c.restore()
    b = (w * 0.1, h * 0.17)
    _f(c, ellipse_path(b[0], b[1] + r * 0.9, r * 0.9, r * 0.75), "#F4B8C6", u, band=False, k=0.6)
    c.drawCircle(b[0], b[1], r * 0.66, P_fill("#F8D2B8")); c.drawCircle(b[0], b[1], r * 0.66, P_line(lw(u, 0.6)))
    for x, y, q in ((0, -h * 0.12, 1), (b[0], b[1], 0.62)):
        for sx in (-1, 1):
            c.drawCircle(x + sx * r * 0.36 * q, y + r * 0.02, r * 0.11 * q, P_fill("#321A38"))
        c.drawArc(skia.Rect.MakeXYWH(x - r * 0.4 * q, y, r * 0.8 * q, r * 0.6 * q), 15, 150, False, P_line(lw(u, 0.6)))
    c.restore(); c.drawRect(m, P_line(lw(u, 0.7)))


def saco_pao(c, u, st):
    s = u * 0.1
    for x, a in ((-0.4, -12), (0.4, 9)):
        c.save(); c.translate(x * s, -s * 1.5); c.rotate(a)
        _f(c, rrect_path(-s * 0.32, -s * 1.2, s * 0.32, s, s * 0.3), "#DE9A54", u, band=False); c.restore()
    _f(c, rrect_path(-s, -s * 1.1, s, s * 1.5, s * 0.1), "#E9D3A8", u)


def planta(c, u, st):
    h = u * 0.62
    for a, k in ((-38, 0.8), (-16, 1.0), (10, 1.05), (34, 0.85), (56, 0.6), (-60, 0.6)):
        c.save(); c.translate(0, -u * 0.26); c.rotate(a)
        q = skia.Path(); q.moveTo(0, 0); q.cubicTo(-u * 0.09, -h * k * 0.4, -u * 0.05, -h * k * 0.8, 0, -h * k)
        q.cubicTo(u * 0.05, -h * k * 0.8, u * 0.09, -h * k * 0.4, 0, 0)
        _f(c, q, "#5DAF6E" if k > 0.8 else "#7CC48A", u, band=False, k=0.8); c.restore()
    q = skia.Path(); q.moveTo(-u * 0.17, -u * 0.3); q.lineTo(u * 0.17, -u * 0.3); q.lineTo(u * 0.12, 0); q.lineTo(-u * 0.12, 0); q.close()
    _f(c, q, "#D9785A", u)


def banco(c, u, st):
    """banquinho de madeira; o ponto de apoio é o chão"""
    h, w = u * st.get("h", 0.5), u * st.get("w", 0.6)
    for x in (-w * 0.36, w * 0.36):
        capsule(c, [(x, -h + u * 0.05), (x * 1.12, -u * 0.02)], u * 0.05, "#A9693C", outline=lw(u))
    _f(c, rrect_path(-w / 2, -h - u * 0.03, w / 2, -h + u * 0.04, u * 0.03), "#C98A5A", u, band=False)


def relogio(c, u, st):
    """relógio de bolso dourado; hora = volta do ponteiro (graus), glow = brilho"""
    r = u * 0.105
    g = st.get("glow", 0.0)
    if g > 0:
        pg = skia.Paint(AntiAlias=True, Color=C("#FFE48A", int(190 * min(1, g))))
        pg.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, r * 0.9))
        c.drawCircle(0, 0, r * (1.35 + 0.35 * g), pg)
    c.drawCircle(0, -r * 1.62, r * 0.3, P_line(lw(u, 2.2)))
    c.drawCircle(0, -r * 1.62, r * 0.3, P_line(lw(u, 1.0), "#FFC94A"))
    b = 0.0 if st.get("aperta", 0) < 0.5 else r * 0.14
    _f(c, rrect_path(-r * 0.2, -r * 1.36 + b, r * 0.2, -r * 0.9, r * 0.06), "#D9964A", u, band=False, k=0.8)
    _f(c, ellipse_path(0, 0, r, r), "#FFC94A", u)
    _f(c, ellipse_path(0, 0, r * 0.76, r * 0.76), "#FFFDF5", u, band=False, k=0.7)
    for k in range(12):
        a = k * math.pi / 6
        q = 0.6 if k % 3 else 0.54
        c.drawLine(math.sin(a) * r * q, -math.cos(a) * r * q, math.sin(a) * r * 0.67, -math.cos(a) * r * 0.67, P_line(lw(u, 0.55 if k % 3 else 0.9)))
    h = math.radians(st.get("hora", 0.0))
    c.drawLine(0, 0, math.sin(h / 12 + 1) * r * 0.34, -math.cos(h / 12 + 1) * r * 0.34, P_line(lw(u, 1.2)))
    c.drawLine(0, 0, math.sin(h) * r * 0.55, -math.cos(h) * r * 0.55, P_line(lw(u, 0.9), "#E2574C"))
    c.drawCircle(0, 0, r * 0.08, P_fill("#321A38"))


def bolo(c, u, st):
    """bolo de dois andares num prato, com cobertura e cereja"""
    _f(c, rrect_path(-u * 0.27, u * 0.12, u * 0.27, u * 0.155, u * 0.017), "#D6ECF7", u, band=False)
    _f(c, rrect_path(-u * 0.21, -u * 0.03, u * 0.21, u * 0.12, u * 0.025), "#C98D57", u)
    _f(c, rrect_path(-u * 0.14, -u * 0.17, u * 0.14, -u * 0.03, u * 0.025), "#C98D57", u)
    for w, y, n in ((0.21, -0.03, 5), (0.14, -0.17, 4)):
        p = skia.Path(); p.moveTo(-u * w, u * y); p.lineTo(u * w, u * y)
        q = 2 * w / n
        for k in range(n):
            x1 = w - k * q
            h = 0.075 if k % 2 else 0.05
            p.lineTo(u * x1, u * (y + h * 0.6)); p.quadTo(u * (x1 - q / 2), u * (y + h * 1.5), u * (x1 - q), u * (y + h * 0.6))
        p.close()
        _f(c, p, "#F7A8C4", u, band=False, k=0.8)
    _f(c, ellipse_path(0, -u * 0.205, u * 0.036, u * 0.036), "#E2574C", u, band=False, k=0.8)


def aviao(c, u, st):
    """aviãozinho de papel"""
    p = skia.Path(); p.moveTo(u * 0.2, 0); p.lineTo(-u * 0.16, -u * 0.1); p.lineTo(-u * 0.08, 0); p.close()
    _f(c, p, "#FFFFFF", u, band=False, k=0.8)
    p = skia.Path(); p.moveTo(u * 0.2, 0); p.lineTo(-u * 0.08, 0); p.lineTo(-u * 0.12, u * 0.075); p.close()
    _f(c, p, "#CFE3F2", u, band=False, k=0.8)


def flor(c, u, st):
    """florzinha de canteiro; a origem é o chão"""
    h = u * 0.3
    c.drawLine(0, 0, 0, -h, P_line(lw(u, 2.2))); c.drawLine(0, 0, 0, -h, P_line(lw(u, 1.0), "#4E9C5E"))
    q = skia.Path(); q.moveTo(0, -h * 0.25); q.quadTo(u * 0.1, -h * 0.65, u * 0.13, -h * 0.3); q.quadTo(u * 0.07, -h * 0.12, 0, -h * 0.25); q.close()
    _f(c, q, "#6DBB7E", u, band=False, k=0.7)
    for k in range(6):
        a = k * math.pi / 3
        _f(c, ellipse_path(math.cos(a) * u * 0.058, -h + math.sin(a) * u * 0.058, u * 0.042, u * 0.042), st.get("col", "#F0567A"), u, band=False, k=0.7)
    _f(c, ellipse_path(0, -h, u * 0.035, u * 0.035), "#FFD34F", u, band=False, k=0.7)


def mala(c, u, st):
    """mala de rodinhas; a origem é o chão"""
    c.drawPath(rrect_path(-u * 0.1, -u * 0.98, u * 0.1, -u * 0.6, u * 0.03), P_line(lw(u, 2.4)))
    c.drawPath(rrect_path(-u * 0.1, -u * 0.98, u * 0.1, -u * 0.6, u * 0.03), P_line(lw(u, 1.0), "#CFC8DB"))
    for x in (-0.17, 0.17):
        _f(c, ellipse_path(u * x, -u * 0.035, u * 0.035, u * 0.035), "#5B5367", u, band=False, k=0.8)
    _f(c, rrect_path(-u * 0.25, -u * 0.7, u * 0.25, -u * 0.06, u * 0.06), "#7E63C4", u)
    for x in (-0.1, 0.1):
        c.drawLine(u * x, -u * 0.64, u * x, -u * 0.12, P_line(lw(u, 0.8), "#5E47A0"))
    _f(c, ellipse_path(u * 0.13, -u * 0.5, u * 0.07, u * 0.07), "#FFD34F", u, band=False, k=0.7)
    q = skia.Path(); q.addPoly([skia.Point(u * a, u * b) for a, b in ((-0.17, -0.3), (-0.05, -0.36), (-0.01, -0.24), (-0.13, -0.18))], True)
    _f(c, q, "#F08A78", u, band=False, k=0.7)


def cartaz(c, u, st):
    """cartaz num cavalete, 1,5 x 1 m; pronto 0..1 = quanto já foi pintado; a origem é o chão"""
    for x0, x1 in ((-0.35, -0.55), (0.35, 0.55)):
        c.drawLine(u * x0, -u * 1.6, u * x1, 0, P_line(lw(u, 3.2))); c.drawLine(u * x0, -u * 1.6, u * x1, 0, P_line(lw(u, 1.8), "#C9763E"))
    r = rrect_path(-u * 0.75, -u * 1.55, u * 0.75, -u * 0.55, u * 0.02)
    _f(c, r, "#FFFDF5", u, band=False)
    c.save(); c.clipPath(r, doAntiAlias=True)
    def des(cor):
        P = lambda k, w=0: P_fill(k) if cor else P_line(lw(u, 0.6), "#B8AFC4")
        c.drawRect(skia.Rect.MakeLTRB(-u, -u * 1.6, u, -u * 0.5), P_fill("#A9E0F7") if cor else P_fill("#FFFDF5"))
        for k, col in enumerate(("#E2574C", "#F9A23C", "#FFD34F", "#6DBB7E", "#4B8FE0", "#8E6BD0")):
            q = u * (0.62 - k * 0.06)
            if cor:
                c.drawCircle(0, -u * 0.72, q, P_fill(col))
            else:
                c.drawCircle(0, -u * 0.72, q, P(col))
        if cor:
            c.drawCircle(0, -u * 0.72, u * 0.26, P_fill("#A9E0F7"))
        c.drawOval(skia.Rect.MakeLTRB(-u * 1.0, -u * 0.8, u * 0.2, -u * 0.35), P("#7CC97A")); c.drawOval(skia.Rect.MakeLTRB(-u * 0.1, -u * 0.77, u * 1.1, -u * 0.35), P("#5DAF6E"))
        c.drawCircle(u * 0.56, -u * 1.36, u * 0.1, P("#FFC94A"))
        for x, h, col in ((-0.42, 0.2, "#F28C4A"), (-0.22, 0.27, "#8E6BD0")):   # duas crianças de mãos dadas
            c.drawCircle(u * x, -u * (0.66 + h), u * 0.055, P("#F6CBA8")); c.drawRect(skia.Rect.MakeLTRB(u * (x - 0.045), -u * (0.61 + h), u * (x + 0.045), -u * 0.64), P(col))
        c.drawLine(-u * 0.38, -u * 0.78, -u * 0.26, -u * 0.78, P_line(lw(u, 1.0), "#F6CBA8" if cor else "#B8AFC4"))
    des(False)
    k = st.get("pronto", 0.0)
    if k > 0:
        c.save(); c.clipRect(skia.Rect.MakeLTRB(-u * 0.76, -u * 1.6, u * (-0.76 + 1.52 * k), 0)); des(True); c.restore()
    c.restore()
    c.drawPath(r, P_line(lw(u)))


def _janelas_onibus(u):
    return [rrect_path(u * x, -u * 1.95, u * (x + 0.62), -u * 1.22, u * 0.06) for x in (-0.72, 0.0, 0.72)]


def onibus_fundo(c, u, st):
    """interior do ônibus, atrás dos passageiros"""
    c.drawRect(skia.Rect.MakeLTRB(-u * 1.6, -u * 2.05, u * 1.7, -u * 0.6), P_fill("#4A6A8A"))


def onibus(c, u, st):
    """ônibus com janelas vazadas; frente para a direita; porta = 0..1 aberta; a origem é o chão"""
    p = rrect_path(-u * 1.75, -u * 2.35, u * 1.85, -u * 0.3, u * 0.22)
    furos = skia.Path()
    for j in _janelas_onibus(u):
        furos.addPath(j)
    corpo = skia.Op(p, furos, skia.PathOp.kDifference_PathOp)
    c.save(); c.clipPath(corpo, doAntiAlias=True)
    c.drawPath(p, P_fill("#F2A93B")); c.drawRect(skia.Rect.MakeLTRB(-u * 2, -u * 1.02, u * 2, -u * 0.8), P_fill("#FFF3D6"))
    c.drawRect(skia.Rect.MakeLTRB(-u * 2, -u * 0.55, u * 2, 0), P_fill("#D98A28")); c.restore()
    c.drawPath(p, P_line(lw(u, 1.2)))
    for j in _janelas_onibus(u):
        c.drawPath(j, P_fill("#CBEBFA", 60)); c.drawPath(j, P_line(lw(u)))
    f = rrect_path(u * 1.45, -u * 1.95, u * 1.85, -u * 1.15, u * 0.06); _f(c, f, "#BFE6F7", u, band=False)
    d = rrect_path(-u * 1.5, -u * 1.98, -u * 0.86, -u * 0.36, u * 0.05)
    ab = st.get("porta", 0.0)
    c.drawPath(d, P_fill("#3B4A66"))
    w = 0.64 * (1 - ab)
    if w > 0.03:
        _f(c, rrect_path(-u * 1.5, -u * 1.98, u * (-1.5 + w), -u * 0.36, u * 0.05), "#CBEBFA", u, band=False)
    c.drawPath(d, P_line(lw(u)))
    c.drawCircle(u * 1.76, -u * 0.72, u * 0.075, P_fill("#FFF3B0")); c.drawCircle(u * 1.76, -u * 0.72, u * 0.075, P_line(lw(u, 0.8)))
    for x in (-0.45, 1.15):
        c.save(); c.translate(u * x, -u * 0.3); c.rotate(st.get("roda", 0.0))
        _f(c, ellipse_path(0, 0, u * 0.3, u * 0.3), "#4A4258", u, band=False); _f(c, ellipse_path(0, 0, u * 0.14, u * 0.14), "#D9D3E2", u, band=False, k=0.8)
        c.drawLine(-u * 0.12, 0, u * 0.12, 0, P_line(lw(u, 0.7))); c.drawLine(0, -u * 0.12, 0, u * 0.12, P_line(lw(u, 0.7))); c.restore()


# ------------------------------------------------------------------ EP05
def chupeta(c, u, st):
    r = u * 0.05
    c.drawCircle(0, -r * 1.3, r * 0.7, P_line(lw(u, 1.6), "#FFC94A"))
    _f(c, ellipse_path(0, r * 0.9, r * 0.62, r * 0.8), "#F6D9B8", u, band=False, k=0.7)
    _f(c, rrect_path(-r * 1.5, -r * 0.45, r * 1.5, r * 0.45, r * 0.4), "#3E8FD0", u, band=False, k=0.8)


def bolinha(c, u, st):
    """bola de tênis do treino de reflexo"""
    r = u * 0.075
    _f(c, ellipse_path(0, 0, r, r), "#CDE84A", u, band=False, k=0.8)
    c.drawArc(skia.Rect.MakeLTRB(-r * 1.7, -r, -r * 0.2, r), -62, 124, False, P_line(lw(u, 0.6), "#FBF8F3"))
    c.drawArc(skia.Rect.MakeLTRB(r * 0.2, -r, r * 1.7, r), 118, 124, False, P_line(lw(u, 0.6), "#FBF8F3"))


def barra(c, u, st):
    """barra de academia disfarçada com sacolas de feira; feira=1/0; n = discos a mais; kg = número da etiqueta"""
    n = int(st.get("n", 0) + 0.01)
    if n:
        L = 0.86 + n * 0.1
        c.drawLine(-u * L, 0, u * L, 0, P_line(u * 0.05, "#321A38")); c.drawLine(-u * L, 0, u * L, 0, P_line(u * 0.028, "#D9D3DC"))
        for sx in (-1, 1):
            for i in range(n):
                x, h = 0.88 + i * 0.1, 0.22 + 0.035 * i
                _f(c, rrect_path(sx * x * u - u * 0.05, -h * u, sx * x * u + u * 0.05, h * u, u * 0.025), ("#8A5BC0", "#3FB8AC", "#F08AA0", "#FF8A3C", "#E2433C")[i % 5], u)
    c.drawLine(-u * 0.86, 0, u * 0.86, 0, P_line(u * 0.05, "#321A38")); c.drawLine(-u * 0.85, 0, u * 0.85, 0, P_line(u * 0.028, "#D9D3DC"))
    for sx in (-1, 1):
        for x, h, col in ((0.78, 0.17, "#FFC02E"), (0.67, 0.25, "#3E7FD0"), (0.56, 0.32, "#E2433C")):
            _f(c, rrect_path(sx * x * u - u * 0.05, -h * u, sx * x * u + u * 0.05, h * u, u * 0.025), col, u)
        if st.get("feira", 1) > 0.5:
            c.save(); c.translate(sx * u * 0.4, u * 0.2); orange_bag(c, u * 0.8, {}); c.restore()
    if st.get("feira", 1) > 0.5:                      # a etiqueta que entrega o segredo
        f = skia.Font(st.get("font"), u * 0.1); tx = f"{int(st.get('kg', 100) + 0.5)} KG"
        c.save(); c.translate(0, u * 0.17); c.rotate(-4)
        c.drawLine(0, -u * 0.17, 0, -u * 0.06, P_line(lw(u, 0.9)))
        _f(c, rrect_path(-u * 0.23, -u * 0.075, u * 0.23, u * 0.075, u * 0.02), "#FFC94A", u, band=False)
        c.drawString(tx, -f.measureText(tx) / 2, u * 0.036, f, P_fill("#321A38")); c.restore()


def armario(c, u, st):
    """armário de escola; a origem é o canto direito da base (tomba para a direita)"""
    w, h = u * 0.62, u * 1.75
    c.translate(-w / 2, 0)
    _f(c, rrect_path(-w / 2, -h, w / 2, 0, u * 0.03), st.get("col", "#E2574C"), u)
    c.drawLine(0, -h * 0.98, 0, -h * 0.02, P_line(lw(u, 0.9)))
    for x in (-w * 0.25, w * 0.25):
        for k in range(3):
            c.drawLine(x - w * 0.13, -h * 0.88 + k * u * 0.06, x + w * 0.13, -h * 0.88 + k * u * 0.06, P_line(u * 0.02, "#FBF8F3"))
    for x in (-w * 0.06, w * 0.06):
        c.drawCircle(x, -h * 0.5, u * 0.022, P_fill("#FBF8F3")); c.drawCircle(x, -h * 0.5, u * 0.022, P_line(lw(u, 0.5)))


def estante(c, u, st):
    """estante de pesos da avó; a origem é o canto direito da base (tomba para a direita)"""
    w, h = u * 0.8, u * 1.75
    c.translate(-w / 2, 0)
    _f(c, rrect_path(-w / 2, -h, w / 2, 0, u * 0.03), "#5E331B", u)
    _f(c, rrect_path(-w / 2 + u * 0.06, -h + u * 0.06, w / 2 - u * 0.06, -u * 0.06, u * 0.02), "#8A5230", u, band=False, k=0.6)
    cores = ("#E2433C", "#FFC02E", "#3E7FD0", "#8A5BC0", "#3FB8AC", "#F08AA0")
    for i in range(4):
        y = -u * 0.12 - i * u * 0.41
        for j in range(2):
            x = (-0.17 + j * 0.34) * u; r = (0.135 - 0.012 * i) * u
            c.drawLine(x - u * 0.1, y - r, x + u * 0.1, y - r, P_line(u * 0.05)); c.drawLine(x - u * 0.1, y - r, x + u * 0.1, y - r, P_line(u * 0.026, "#D9D3DC"))
            for sx in (-1, 1):
                _f(c, rrect_path(x + sx * u * 0.1 - u * 0.035, y - 2 * r, x + sx * u * 0.1 + u * 0.035, y, u * 0.02), cores[(i * 2 + j) % 6], u, band=False, k=0.7)
        _f(c, rrect_path(-w / 2, y, w / 2, y + u * 0.06, u * 0.01), "#B06D42", u, band=False, k=0.8)


def chinelo(c, u, st):
    """chinelo de dedo, em pé, visto de cima: sola amarela e tiras vermelhas em V"""
    p = skia.Path(); p.moveTo(0, u * 0.04)
    p.cubicTo(-u * 0.1, u * 0.04, -u * 0.09, -u * 0.12, -u * 0.105, -u * 0.22)
    p.cubicTo(-u * 0.13, -u * 0.4, u * 0.13, -u * 0.4, u * 0.105, -u * 0.22)
    p.cubicTo(u * 0.09, -u * 0.12, u * 0.1, u * 0.04, 0, u * 0.04); p.close()
    _f(c, p, "#FFC94A", u, band=False, k=0.8)
    t = skia.Path(); t.moveTo(-u * 0.085, -u * 0.12); t.quadTo(-u * 0.07, -u * 0.22, 0, -u * 0.27); t.quadTo(u * 0.07, -u * 0.22, u * 0.085, -u * 0.12)
    for cor, w in (("#2B1836", 0.05), ("#E2433C", 0.028)):
        c.drawPath(t, skia.Paint(Color=C(cor), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=u * w, StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join))


def caderno(c, u, st):
    """caderninho de treino da avó"""
    _f(c, rrect_path(-u * 0.1, -u * 0.13, u * 0.1, u * 0.13, u * 0.015), "#E2433C", u, band=False)
    _f(c, rrect_path(-u * 0.065, -u * 0.09, u * 0.075, -u * 0.02, u * 0.01), "#FBF8F3", u, band=False, k=0.5)
    for k in range(5):
        c.drawCircle(-u * 0.1, -u * 0.1 + k * u * 0.05, u * 0.012, P_line(lw(u, 0.6), "#FBF8F3"))


DRAW = {k: v for k, v in globals().items() if callable(v) and not k.startswith("_") and k not in (
    "lw", "C", "P_fill", "P_line", "filled", "capsule", "rrect_path", "ellipse_path", "shade", "light")}
# tamanho aproximado (metros, meia-altura) para encostar no teto
HALF_H = {"estante": 0.0, "chinelo": 0.05, "bolinha": 0.075, "chupeta": 0.05, "caderno": 0.13, "barra": 0.3, "armario": 0.0, "flor": 0.15, "mala": 0.45, "cartaz": 0.8, "onibus": 1.2, "onibus_fundo": 1.0, "bolo": 0.16, "aviao": 0.05, "relogio": 0.12, "dino": 0.14, "copo": 0.085, "pano": 0.05, "pao": 0.08, "bandeja": 0.02, "foto": 0.25, "saco_pao": 0.15, "bottle": 0.135, "can": 0.06, "clock": 0.11, "pillow": 0.13, "sock": 0.1, "shirt": 0.17, "phone": 0.08, "cereal_box": 0.15,
          "flake": 0.02, "milk": 0.13, "toast": 0.1, "spoon": 0.05, "remote": 0.09, "cushion": 0.2, "sneaker": 0.06,
          "trash_bag": 0.2, "purse": 0.05, "ball": 0.11, "wrapper": 0.03, "cap": 0.06, "coin": 0.025,
          "orange": 0.05, "orange_bag": 0.15, "watermelon": 0.22, "star": 0.3, "elastic": 0.04, "pencil": 0.02,
          "drop": 0.02, "plate": 0.02, "bowl": 0.03, "book": 0.08, "teddy": 0.18, "stool": 0.25, "balloon": 0.2}
