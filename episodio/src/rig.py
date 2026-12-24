"""Personagens vetoriais 2D articulados, desenhados com Skia.

Cada personagem é um esqueleto simples (quadril, tronco, cabeça, 2 braços com
cotovelo e mão, 2 pernas com joelho) com partes desenhadas separadamente.
Coordenadas do modelo: unidades onde a altura total ≈ 100; y negativo é para
cima; +x é "para a frente" (o lado para onde o personagem olha).
"""
import math
import skia

PLUM = 0xFF321A38


def C(h, a=255):
    h = h.lstrip("#")
    return skia.Color(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def mix(c1, c2, t):
    a = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(c2[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{int(x + (y - x) * t):02X}" for x, y in zip(a, b))


def shade(h, k=0.22):
    return mix(h, "#4A2A55", k)


def light(h, k=0.35):
    return mix(h, "#FFF8EC", k)


def P_fill(h, a=255):
    p = skia.Paint(AntiAlias=True, Color=C(h, a) if isinstance(h, str) else h)
    p.setStyle(skia.Paint.kFill_Style)
    return p


def P_line(w, h="#321A38", cap=skia.Paint.kRound_Cap, a=255):
    p = skia.Paint(AntiAlias=True, Color=C(h, a), StrokeWidth=w)
    p.setStyle(skia.Paint.kStroke_Style)
    p.setStrokeCap(cap)
    p.setStrokeJoin(skia.Paint.kRound_Join)
    return p


OUT = 2.6   # contorno externo (unidades do modelo)
INN = 1.3   # linhas internas


def filled(canvas, path, base, ls=1, outline=OUT, band=True, hl=True):
    """Preenche com cor base + faixa de sombra do lado oposto à luz + brilho suave."""
    canvas.drawPath(path, P_fill(base))
    if band:
        b = path.getBounds()
        d = max(b.width(), b.height()) * 0.16
        canvas.save()
        canvas.clipPath(path, doAntiAlias=True)
        sh = skia.Path(path)
        # a região que NÃO é coberta pelo caminho deslocado para a luz vira sombra
        sh.offset(-ls * d, -d * 0.35)
        canvas.drawColor(C(shade(base)))
        canvas.drawPath(sh, P_fill(base))
        if hl:
            cx = b.centerX() - ls * b.width() * 0.22
            cy = b.top() + b.height() * 0.28
            canvas.drawOval(skia.Rect.MakeXYWH(cx - b.width() * 0.16, cy - b.height() * 0.12,
                                               b.width() * 0.32, b.height() * 0.24), P_fill(light(base), 120))
        canvas.restore()
    if outline:
        canvas.drawPath(path, P_line(outline))


def capsule(canvas, pts, w, base, ls=1, outline=OUT):
    """Membro como traço grosso com contorno (sombra em traço mais fino deslocado)."""
    path = skia.Path()
    path.moveTo(*pts[0])
    for p in pts[1:]:
        path.lineTo(*p)
    if outline:
        canvas.drawPath(path, P_line(w + outline * 2))
    canvas.drawPath(path, P_line(w, shade(base)))
    sp = skia.Path(path)
    sp.offset(-ls * w * 0.16, -w * 0.06)
    canvas.save()
    canvas.drawPath(sp, P_line(w * 0.72, base))
    canvas.restore()


def ellipse_path(cx, cy, rx, ry):
    p = skia.Path()
    p.addOval(skia.Rect.MakeLTRB(cx - rx, cy - ry, cx + rx, cy + ry))
    return p


def rrect_path(l, t, r, b, rad):
    p = skia.Path()
    p.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(l, t, r, b), rad, rad))
    return p


def choro(c, x, y, rx, ry, desce, q, t, lado=1, linha=1.2, fechado=False):
    """lágrimas de um olho: água na pálpebra, risco molhado e gotas escorrendo. q: 0 a 1; desce: até onde escorre"""
    if q <= 0.02:
        return
    agua, borda = "#8ED6FA", "#3E8FC8"
    c.save(); c.clipPath(ellipse_path(x, y, rx, 0.01 if fechado else ry), doAntiAlias=True)
    c.drawOval(skia.Rect.MakeLTRB(x - rx * 1.2, y + ry * (1 - 0.62 * q), x + rx * 1.2, y + ry * 2.2), P_fill(agua, 225)); c.restore()
    x0, y0 = x + lado * rx * 0.45, y + ry * (0.45 if fechado else 0.92)
    if q > 0.3:
        a = min(1.0, (q - 0.3) / 0.5)
        c.drawLine(x0, y0, x0 + lado * rx * 0.18, y0 + desce * a, P_line(rx * 0.42, agua, a=190))
    for i in range(2):
        u = (t * 0.62 + i * 0.5 + (0.23 if lado > 0 else 0)) % 1.0
        if q < 0.45 and i:
            continue
        g = rx * 0.42 * min(1.0, 0.45 + u * 2.2) * (0.75 + 0.35 * q)
        gx, gy = x0 + lado * rx * 0.18 * u, y0 + desce * u * u * 1.15
        d = skia.Path(); d.moveTo(gx, gy - g * 1.9)
        d.cubicTo(gx + g * 0.5, gy - g * 0.9, gx + g, gy - g * 0.35, gx + g, gy + g * 0.15)
        d.cubicTo(gx + g, gy + g * 1.35, gx - g, gy + g * 1.35, gx - g, gy + g * 0.15)
        d.cubicTo(gx - g, gy - g * 0.35, gx - g * 0.5, gy - g * 0.9, gx, gy - g * 1.9); d.close()
        c.drawPath(d, P_fill(agua)); c.drawPath(d, P_line(linha, borda)); c.drawCircle(gx - g * 0.35, gy + g * 0.1, g * 0.24, P_fill("#FFFFFF"))


# ------------------------------------------------------------------ fichas
SPECS = {
    "tiao": dict(
        name="Tião", height_m=1.35,
        skin="#F6CDB3", hair="#6B3F27", top="#F07D6A", bottom="#2FAFA3", shoe="#FBF8F3",
        pajama="#EDE3F2", cheek="#F09A8C",
        hip_y=-28, sh_y=-54, neck_y=-58, head_cy=-81, head_r=22,
        torso_w=(27, 25), hip_x=6, sh_x=10, arm=(13, 12), arm_w=7.2, leg=(14, 13), leg_w=8.5,
        sleeve="long", hair_style="curly", pencil=True,
    ),
    "bia": dict(
        name="Bia", height_m=1.62,
        skin="#F6CDB3", hair="#6B3F27", top="#3FB8AC", bottom="#6B5B95", shoe="#FBF8F3",
        cheek="#F09A8C",
        hip_y=-41, sh_y=-69, neck_y=-73, head_cy=-91, head_r=15.5,
        torso_w=(21, 22), hip_x=5, sh_x=9, arm=(16, 15), arm_w=5.6, leg=(20, 19), leg_w=7.0,
        sleeve="short", hair_style="pony", pencil=False,
    ),
    "cida": dict(
        name="Dona Cida", height_m=1.52,
        skin="#8E5636", hair="#D3CBD6", top="#2E8F87", bottom="#2E8F87", shoe="#8C6A5A",
        apron="#F08A78", cheek="#B8604E",
        hip_y=-34, sh_y=-63, neck_y=-67, head_cy=-85.5, head_r=17,
        torso_w=(34, 29), hip_x=6, sh_x=12, arm=(15, 14), arm_w=7.0, leg=(17, 16), leg_w=8.0,
        sleeve="short", hair_style="bun", pencil=False,
    ),
    # ---- EP02: família do Roberto ("base" diz de qual personagem vem a roupa/corpo)
    "roberto": dict(
        name="Roberto", height_m=1.85, base="bia",
        skin="#EDBD9E", hair="#3E2A25", top="#D8D2C4", bottom="#4D6285", shoe="#6B4A3A",
        cheek="#E08E7C",
        hip_y=-41, sh_y=-69, neck_y=-72, head_cy=-86, head_r=14.5,
        torso_w=(27, 31), hip_x=6.5, sh_x=16, arm=(16, 15), arm_w=7.0, leg=(20, 19), leg_w=8.2,
        sleeve="short", hair_style="short", pencil=False, beard=True,
    ),
    "nilo": dict(                    # EP04: o vizinho que solta os fogos
        name="Seu Nilo", height_m=1.72, base="bia",
        skin="#C98F68", hair="#F1ECF2", top="#FBF8F3", bottom="#7FA8C9", shoe="#8C6A5A",
        cheek="#C9705E",
        hip_y=-38, sh_y=-67, neck_y=-70, head_cy=-86, head_r=15.5,
        torso_w=(30, 36), hip_x=6.5, sh_x=14, arm=(16, 15), arm_w=6.8, leg=(18.5, 17.5), leg_w=8.0,
        sleeve="short", hair_style="short", pencil=False, beard=True,
    ),
    "luciana": dict(
        name="Luciana", height_m=1.64, base="bia",
        skin="#F0C3A4", hair="#5A3326", top="#F2B84B", bottom="#5C7A8C", shoe="#FBF8F3",
        cheek="#E8917F",
        hip_y=-41, sh_y=-69, neck_y=-73, head_cy=-89.5, head_r=13.8,
        torso_w=(22, 21), hip_x=5, sh_x=9, arm=(16, 15), arm_w=5.4, leg=(20, 19), leg_w=7.0,
        sleeve="short", hair_style="long", pencil=False,
    ),
    "lara": dict(
        name="Lara", height_m=1.28, base="bia",
        skin="#F4C8AC", hair="#5A3326", top="#A78BD0", bottom="#E58FA6", shoe="#FBF8F3",
        cheek="#F09A8C",
        hip_y=-30, sh_y=-56, neck_y=-60, head_cy=-81, head_r=20,
        torso_w=(24, 22), hip_x=5.5, sh_x=9.5, arm=(13, 12), arm_w=6.4, leg=(15, 14), leg_w=7.6,
        sleeve="short", hair_style="pigtails", pencil=False,
    ),
    "davi": dict(
        name="Davi", height_m=1.05, base="bia",
        skin="#F4C8AC", hair="#3E2A25", top="#6DB56F", bottom="#D98A4E", shoe="#FBF8F3",
        cheek="#F09A8C",
        hip_y=-26, sh_y=-50, neck_y=-53, head_cy=-77, head_r=23.5,
        torso_w=(27, 24), hip_x=6, sh_x=10, arm=(12, 11), arm_w=7.4, leg=(13, 12), leg_w=9.0,
        sleeve="short", hair_style="bowl", pencil=False,
    ),
    # ---- EP05: a avó do Tião (cabelo cacheado, moletom e rosto iguais aos dele) e o Tião recém-nascido
    "vo": dict(
        name="Vó Zefa", height_m=1.46, base="bia",
        skin="#F3C6AB", hair="#F4F0F6", top="#F07D6A", bottom="#2FAFA3", shoe="#FFC94A",
        cheek="#F09A8C",
        hip_y=-31, sh_y=-58, neck_y=-62, head_cy=-83, head_r=19.5,
        torso_w=(31, 27), hip_x=6, sh_x=11, arm=(14, 13), arm_w=7.2, leg=(15.5, 14.5), leg_w=8.4,
        sleeve="long", hair_style="curly", pencil=False, oculos=True, coque=True, apito=True, listra=True,
    ),
    "mae": dict(
        name="Mãe do Tião", height_m=1.6, base="bia",
        skin="#F6CDB3", hair="#6B3F27", top="#F4A7B9", bottom="#7E9BC8", shoe="#FBF8F3",
        cheek="#F09A8C",
        hip_y=-39, sh_y=-68, neck_y=-72, head_cy=-90, head_r=15.5,
        torso_w=(23, 22), hip_x=5, sh_x=9, arm=(16, 15), arm_w=5.8, leg=(19.5, 18), leg_w=7.2,
        sleeve="long", hair_style="long", pencil=False,
    ),
    "zefa": dict(                    # a avó quando era a Zefa Relâmpago
        name="Zefa Relâmpago", height_m=1.5, base="bia",
        skin="#F3C6AB", hair="#6B3F27", top="#E2433C", bottom="#FFC94A", shoe="#FBF8F3",
        cheek="#F09A8C",
        hip_y=-37, sh_y=-66, neck_y=-70, head_cy=-88, head_r=17,
        torso_w=(25, 23), hip_x=5, sh_x=10, arm=(15.5, 15), arm_w=6.6, leg=(18.5, 17), leg_w=8,
        sleeve="long", hair_style="long", pencil=False,
    ),
    "tiao_um": dict(                 # um aninho: já em pé, com os cachos crescendo
        name="Tião", height_m=0.76, base="tiao",
        skin="#F6CDB3", hair="#6B3F27", top="#F07D6A", bottom="#2FAFA3", shoe="#FBF8F3",
        pajama="#EDE3F2", cheek="#F09A8C",
        hip_y=-21, sh_y=-45, neck_y=-48, head_cy=-73, head_r=27,
        torso_w=(32, 27), hip_x=7, sh_x=11, arm=(12, 11), arm_w=8.4, leg=(10.5, 9.5), leg_w=10.5,
        sleeve="long", hair_style="curly", pencil=False,
    ),
    # ---- EP06
    "noel": dict(
        name="Papai Noel", height_m=1.7, base="bia",
        skin="#F6CDB3", hair="#FBF8F3", top="#DE3A33", bottom="#C42F2C", shoe="#96613A",
        cheek="#F0705F",
        hip_y=-33, sh_y=-61, neck_y=-63, head_cy=-79, head_r=16.5,
        torso_w=(46, 35), hip_x=9, sh_x=17, arm=(15, 13.5), arm_w=9.0, leg=(16.5, 15.5), leg_w=10.5,
        sleeve="long", hair_style="gorro", pencil=False, papai=True, luva_cor="#FFFFFF", sobr="#B7AEC2",
    ),
    "duende": dict(
        name="Duende", height_m=1.0, base="bia",
        skin="#F6CDB3", hair="#C8793A", top="#3FA06A", bottom="#C2453C", shoe="#7A4526", cheek="#F0806F",
        hip_y=-25, sh_y=-48, neck_y=-50, head_cy=-73, head_r=23,
        torso_w=(30, 24), hip_x=6, sh_x=10.5, arm=(12, 11), arm_w=7.6, leg=(12.5, 11.5), leg_w=8.6,
        sleeve="long", hair_style="short", pencil=False, duende=True, gorro_cor="#3FA06A",
    ),
    "duenda": dict(
        name="Duende", height_m=1.0, base="bia",
        skin="#B97A52", hair="#4A2A22", top="#D9433C", bottom="#3FA06A", shoe="#7A4526", cheek="#F0806F",
        hip_y=-25, sh_y=-48, neck_y=-50, head_cy=-73, head_r=23,
        torso_w=(30, 24), hip_x=6, sh_x=10.5, arm=(12, 11), arm_w=7.6, leg=(12.5, 11.5), leg_w=8.6,
        sleeve="long", hair_style="bowl", pencil=False, duende=True, gorro_cor="#D9433C",
    ),
    "tiao_bebe": dict(
        name="Tião", height_m=0.62, base="tiao",
        skin="#F6CDB3", hair="#6B3F27", top="#CFEAF5", bottom="#CFEAF5", shoe="#F6CDB3",
        pajama="#CFEAF5", cheek="#F09A8C",
        hip_y=-19, sh_y=-41, neck_y=-43, head_cy=-69, head_r=29,
        torso_w=(33, 26), hip_x=7, sh_x=10, arm=(12, 11), arm_w=8.5, leg=(17, 14), leg_w=10,
        sleeve="long", hair_style="cachinho", pencil=False,
    ),
}

DEFAULT_POSE = dict(
    x=0.0, y=0.0, scale=1.0, facing=1.0, tilt=0.0, lean=0.0, squash=1.0, lift=0.0,
    head_rot=0.0, head_turn=0.0, gaze_x=0.0, gaze_y=0.0,
    brow=0.0, brow_ang=0.0, lid=0.0, eyes="open",
    mouth="smile", talk=0.0, vowel="a",
    ls=-6.0, le=12.0, rs=14.0, re=14.0, hand_l="open", hand_r="open",
    legs="stand", walk=0.0, lt=0.0, lk=0.0, rt=0.0, rk=0.0,
    reach=1.0, outfit="casual", feet="shoe", cap=0.0, pencil=1.0, hair="normal", visible=1.0, lagrima=0.0, tempo=0.0, gorro=0.0, heroi=0.0, vento=0.35,
)


def bebe_colo(canvas, rig, x, y, ang, unit, p, mao=None, braco=None, manta="#CFEAF5"):
    """recém-nascido enrolado na manta. (x, y): meio da manta; braco: ponta do bracinho em pixels do cenário"""
    s = rig.s
    canvas.save(); canvas.translate(x, y); canvas.rotate(ang); canvas.scale(unit, unit); canvas.translate(0, 26)
    q = skia.Path(); q.moveTo(-17, -46)
    q.cubicTo(-23, -28, -19, -4, 0, 2); q.cubicTo(19, -4, 23, -28, 17, -46); q.close()
    filled(canvas, q, manta, 1)
    canvas.drawLine(-15, -34, 13, -12, P_line(INN, "#8FC3D8")); canvas.drawLine(15, -36, 1, -21, P_line(INN, "#8FC3D8"))
    rig._head(canvas, p, 1)
    c2 = skia.Path(); c2.addRoundRect(skia.Rect.MakeLTRB(-20, -47, 20, -38), 4.5, 4.5); filled(canvas, c2, "#FBF8F3", 1, band=False)
    canvas.restore()
    if braco:
        a = math.radians(ang); ox = x + unit * (math.cos(a) * 9 - math.sin(a) * -6); oy = y + unit * (math.sin(a) * 9 + math.cos(a) * -6)
        capsule_px = [((ox) / unit, (oy) / unit), (braco[0] / unit, braco[1] / unit)]
        canvas.save(); canvas.scale(unit, unit); capsule(canvas, capsule_px, 7.5, manta, 1)
        filled(canvas, ellipse_path(braco[0] / unit, braco[1] / unit, 4.8, 4.6), s["skin"], 1, outline=OUT - 0.6, band=False); canvas.restore()


HEROI = dict(roupa="#E2332F", capa="#FFC42E", bota="#FFC42E")       # o uniforme do Super Tião


def aranha(canvas, x, y, k=1.0, cor="#321A38"):
    """aranhinha do uniforme"""
    canvas.save(); canvas.translate(x, y); canvas.scale(k, k)
    for sx in (-1, 1):
        for (x1, y1), (x2, y2) in (((4.4, -4.2), (6.0, -7.6)), ((5.4, -1.4), (8.2, -2.6)), ((5.4, 1.4), (8.0, 3.4)), ((4.2, 3.8), (5.6, 7.4))):
            q = skia.Path(); q.moveTo(0, 0); q.lineTo(sx * x1, y1); q.lineTo(sx * x2, y2); canvas.drawPath(q, P_line(1.25, cor))
    canvas.drawOval(skia.Rect.MakeLTRB(-2.7, -0.8, 2.7, 5.4), P_fill(cor)); canvas.drawCircle(0, -2.3, 2.1, P_fill(cor)); canvas.restore()


def _dir(a):
    r = math.radians(a)
    return math.sin(r), math.cos(r)


class Rig:
    def __init__(self, key, px_per_m):
        self.key = key
        self.s = SPECS[key]
        self.base = self.s.get("base", key)
        self.px_per_m = px_per_m

    # ---------------------------------------------------------- matrizes
    def matrices(self, p):
        s = self.s
        unit = self.px_per_m * s["height_m"] / 100.0 * p["scale"]
        f = p["facing"]
        fx = math.copysign(max(abs(f), 0.12), f if f != 0 else 1)
        sq = p["squash"]
        M0 = skia.Matrix()
        M0.preTranslate(p["x"], p["y"] - p["lift"])
        M0.preRotate(p["tilt"])
        M0.preScale(fx * unit / math.sqrt(sq), unit * sq)
        # balanço do andar
        bob = 0.0
        if p["legs"] == "stand" and p["walk"]:
            bob = -abs(math.cos(p["walk"])) * 1.6 + 0.8
        Mb = skia.Matrix(); Mb.setConcat(M0, skia.Matrix())
        Mb.preTranslate(0, s["hip_y"] + bob)
        Mb.preRotate(p["lean"])
        Mb.preTranslate(0, -s["hip_y"])
        Mh = skia.Matrix(); Mh.setConcat(Mb, skia.Matrix())
        Mh.preTranslate(0, s["neck_y"])
        Mh.preRotate(p["head_rot"])
        Mh.preTranslate(0, -s["neck_y"])
        return M0, Mb, Mh, unit, (1 if fx > 0 else -1)

    def arm_points(self, p, side):
        s = self.s
        sx = s["sh_x"] * (1 if side == "r" else -1) * 0.55
        a1 = p[side + "s"]
        a2 = a1 + p[side + "e"]
        L1, L2 = s["arm"]
        L1 *= p["reach"]; L2 *= p["reach"]
        S = (sx, s["sh_y"] + 2)
        d1 = _dir(a1)
        E = (S[0] + L1 * d1[0], S[1] + L1 * d1[1])
        d2 = _dir(a2)
        W = (E[0] + L2 * d2[0], E[1] + L2 * d2[1])
        H = (W[0] + 3.2 * d2[0], W[1] + 3.2 * d2[1])
        return S, E, W, H, a2

    def leg_points(self, p, side):
        s = self.s
        hx = s["hip_x"] * (1 if side == "r" else -1) * 0.6
        t1, k = p[side + "t"], p[side + "k"]
        if p["legs"] == "sit":
            t1 += 90; k += 90
        elif p["legs"] == "stand" and p["walk"]:
            ph = p["walk"] + (0 if side == "r" else math.pi)
            t1 += 26 * math.sin(ph)
            k += 34 * max(0.0, math.cos(ph))
        L1, L2 = s["leg"]
        Hp = (hx, s["hip_y"])
        d1 = _dir(t1)
        K = (Hp[0] + L1 * d1[0], Hp[1] + L1 * d1[1])
        d2 = _dir(t1 - k)
        A = (K[0] + L2 * d2[0], K[1] + L2 * d2[1])
        return Hp, K, A

    def hand_world(self, p, side="r"):
        M0, Mb, Mh, unit, ls = self.matrices(p)
        S, E, W, H, a2 = self.arm_points(p, side)
        pt = Mb.mapXY(*H)
        return (pt.x(), pt.y())

    def head_world(self, p):
        M0, Mb, Mh, unit, ls = self.matrices(p)
        pt = Mh.mapXY(0, self.s["head_cy"])
        return (pt.x(), pt.y())

    def head_radius_px(self, p):
        return self.s["head_r"] * self.px_per_m * self.s["height_m"] / 100.0 * p["scale"]

    # ---------------------------------------------------------- desenho
    def draw(self, canvas, p, shadow_y=None, held=None):
        """held: lista de (lado, função(canvas)) desenhada na mão, em coordenadas da mão."""
        if p["visible"] < 0.5:
            return
        s = self.s
        M0, Mb, Mh, unit, ls = self.matrices(p)
        # sombra de contato no chão
        if shadow_y is not None and p["legs"] != "hidden":
            h = max(0.0, shadow_y - p["y"] + p["lift"])
            k = max(0.25, 1 - h / (unit * 120))
            w = unit * 30 * k
            canvas.drawOval(skia.Rect.MakeXYWH(p["x"] - w / 2, shadow_y - w * 0.09, w, w * 0.18),
                            P_fill("#321A38", int(60 * k)))
        held = held or []
        if p["heroi"] > 0.5:
            canvas.save(); canvas.concat(Mb); self._capa(canvas, p, ls); canvas.restore()
        canvas.save()
        canvas.concat(M0)
        if p["legs"] != "hidden":
            self._leg(canvas, p, "l", ls, back=True)
        canvas.restore()

        canvas.save()
        canvas.concat(Mb)
        self._arm(canvas, p, "l", ls, held, back=True)
        canvas.restore()

        if p["hair"] == "poof" or s["hair_style"] in ("pony", "long", "pigtails"):
            canvas.save(); canvas.concat(Mh); self._hair_back(canvas, p, ls); canvas.restore()

        canvas.save()
        canvas.concat(M0)
        if p["legs"] != "hidden":
            self._leg(canvas, p, "r", ls)
        canvas.restore()

        canvas.save()
        canvas.concat(Mb)
        self._torso(canvas, p, ls)
        canvas.restore()

        raised = p["rs"] > 125 and p["rs"] + p["re"] > 125
        if raised:
            canvas.save()
            canvas.concat(Mb)
            self._arm(canvas, p, "r", ls, held)
            canvas.restore()
        canvas.save()
        canvas.concat(Mb)
        nw = s["head_r"] * 0.42
        neck = rrect_path(-nw / 2, s["head_cy"] + s["head_r"] * 0.6, nw / 2, s["sh_y"] + 3, nw * 0.3)
        filled(canvas, neck, shade(s["skin"], 0.18), ls, band=False)
        canvas.restore()
        canvas.save()
        canvas.concat(Mh)
        self._head(canvas, p, ls)
        canvas.restore()

        if not raised:
            canvas.save()
            canvas.concat(Mb)
            self._arm(canvas, p, "r", ls, held)
            canvas.restore()

    # super-herói: capa e máscara
    def _capa(self, canvas, p, ls):
        """capa presa nos ombros; 'vento' de 0 (caída) a 1 (esticada para trás)"""
        s = self.s; sy = s["sh_y"]; v = p["vento"]; t = p["tempo"]; L = -s["hip_y"] - sy - 24 + 4 * v
        a = math.radians(8 + 74 * v); on = lambda k: (1.5 + 3.5 * v) * math.sin(t * (4 + 6 * v) + k)
        dx, dy = -math.sin(a), math.cos(a); nx, ny = -dy, dx
        wo = s["torso_w"][1] * 0.5; larg = 15 + 3 * v
        P = lambda q, w, k: (dx * L * q + nx * (w + on(k) * q), sy + 2 + dy * L * q + ny * (w + on(k) * q))
        q = skia.Path(); q.moveTo(-wo, sy + 1)
        q.cubicTo(*P(0.35, larg * 0.75, 0.4), *P(0.7, larg * 0.95, 1.2), *P(1.0, larg, 2.0))
        for i in range(3):                        # barra ondulada
            u0, u1 = larg - 2 * larg * (i + 0.5) / 3, larg - 2 * larg * (i + 1) / 3
            q.quadTo(*P(1.08, u0, 2.4 + i), *P(1.0, u1, 2.8 + i))
        q.cubicTo(*P(0.7, -larg * 0.95, 2.6), *P(0.35, -larg * 0.7, 1.4), wo, sy + 1); q.close()
        filled(canvas, q, HEROI["capa"], ls)
        for w in (-0.35, 0.3):
            z = skia.Path(); z.moveTo(*P(0.3, larg * w * 0.8, 1.0)); z.quadTo(*P(0.6, larg * w, 1.6), *P(0.92, larg * w * 1.1, 2.4)); canvas.drawPath(z, P_line(INN, shade(HEROI["capa"], 0.3)))

    def _mascara(self, canvas, p, ls, fx, r, cy):
        """máscara de carnaval, vermelha, em volta dos olhos"""
        sep, ey = r * 0.36, cy - r * 0.08
        q = skia.Path(); x0 = fx - r * 0.74; x1 = fx + r * 0.74
        q.moveTo(x0 - r * 0.16, ey - r * 0.52)    # pontinha de cima
        q.quadTo(fx - sep, ey - r * 0.56, fx, ey - r * 0.3); q.quadTo(fx + sep, ey - r * 0.56, x1 + r * 0.16, ey - r * 0.52)
        q.cubicTo(x1 + r * 0.14, ey + r * 0.1, fx + sep * 1.4, ey + r * 0.56, fx + sep * 0.8, ey + r * 0.42); q.quadTo(fx + sep * 0.3, ey + r * 0.3, fx, ey + r * 0.14)
        q.quadTo(fx - sep * 0.3, ey + r * 0.3, fx - sep * 0.8, ey + r * 0.42); q.cubicTo(fx - sep * 1.4, ey + r * 0.56, x0 - r * 0.14, ey + r * 0.1, x0 - r * 0.16, ey - r * 0.52); q.close()
        canvas.save(); canvas.clipPath(ellipse_path(0, cy, r * 1.0, r * 0.96), doAntiAlias=True)
        filled(canvas, q, HEROI["roupa"], ls, outline=OUT - 0.6, band=False); canvas.restore()

    # pernas
    def _leg(self, canvas, p, side, ls, back=False):
        s = self.s
        Hp, K, A = self.leg_points(p, side)
        w = s["leg_w"]
        if p["heroi"] > 0.5:                      # calça vermelha e bota amarela de super-herói
            dk = 0.12 if back else 0
            capsule(canvas, [Hp, K, A], w * 0.98, shade(HEROI["roupa"], dk), ls)
            j = (K[0] + (A[0] - K[0]) * 0.35, K[1] + (A[1] - K[1]) * 0.35)
            capsule(canvas, [j, A], w * 1.06, shade(HEROI["bota"], dk), ls)
            filled(canvas, rrect_path(A[0] - 3.4, A[1] - 3.6, A[0] + 9.8, A[1] + 2.4, 3.2), shade(HEROI["bota"], dk), ls, band=False)
            return
        legc = s["skin"]
        if self.base == "bia":
            capsule(canvas, [Hp, K, A], w, shade(s["bottom"], 0.12 if back else 0), ls)
        elif self.base == "cida":
            capsule(canvas, [Hp, K, A], w * 0.85, shade(legc, 0.12 if back else 0), ls)
        else:
            if p["outfit"] == "pajama":
                capsule(canvas, [Hp, K, A], w, shade(s["pajama"], 0.12 if back else 0), ls)
            else:
                capsule(canvas, [Hp, K, A], w * 0.86, shade(legc, 0.12 if back else 0), ls)
                # bermuda
                mid = (Hp[0] + (K[0] - Hp[0]) * 0.75, Hp[1] + (K[1] - Hp[1]) * 0.75)
                capsule(canvas, [Hp, mid], w * 1.25, shade(s["bottom"], 0.12 if back else 0), ls)
        if s.get("papai"):                        # botas de cano alto
            j = (K[0] + (A[0] - K[0]) * 0.42, K[1] + (A[1] - K[1]) * 0.42)
            capsule(canvas, [j, A], w * 0.94, shade(s["shoe"], 0.12 if back else 0), ls)
        # pé
        feet = p["feet"]
        col = s["shoe"] if feet == "shoe" else ("#F6EEE2" if feet == "sock" else s["skin"])
        col = shade(col, 0.12) if back else col
        fl = 9.5 if self.base != "bia" else 9.0
        path = rrect_path(A[0] - 2.5, A[1] - 3.2, A[0] + fl, A[1] + 2.4, 3.0)
        filled(canvas, path, col, ls, band=False)
        if feet == "shoe":
            canvas.drawLine(A[0] - 2.2, A[1] + 1.3, A[0] + fl - 0.5, A[1] + 1.3, P_line(INN))

    # tronco
    def _torso(self, canvas, p, ls):
        s = self.s
        wh, ws = s["torso_w"]
        hy, sy = s["hip_y"], s["sh_y"]
        path = skia.Path()
        if self.base == "cida":
            # vestido em forma de sino
            path.moveTo(-ws / 2, sy + 2)
            path.cubicTo(-ws / 2 - 4, sy + 14, -wh / 2 - 3, hy - 4, -wh / 2 - 4, hy + 9)
            path.lineTo(wh / 2 + 4, hy + 9)
            path.cubicTo(wh / 2 + 3, hy - 4, ws / 2 + 4, sy + 14, ws / 2, sy + 2)
            path.cubicTo(ws / 4, sy - 3, -ws / 4, sy - 3, -ws / 2, sy + 2)
            path.close()
            filled(canvas, path, s["top"], ls)
            # avental
            ap = rrect_path(-wh / 2 + 6, sy + 10, wh / 2 - 2, hy + 7, 5)
            filled(canvas, ap, s["apron"], ls, outline=INN + 0.6)
            canvas.drawLine(-wh / 2 + 6, sy + 11, -ws / 2 + 2, sy + 2, P_line(INN, "#D9705F"))
            canvas.drawLine(wh / 2 - 2, sy + 11, ws / 2 - 2, sy + 2, P_line(INN, "#D9705F"))
            pk = rrect_path(-2, hy - 8, 9, hy + 1, 2)
            canvas.drawPath(pk, P_line(INN))
            # apito
            canvas.drawLine(-3, sy, 2, sy + 9, P_line(0.8, "#8C7F90"))
            canvas.drawLine(5, sy, 2, sy + 9, P_line(0.8, "#8C7F90"))
            wp = rrect_path(0, sy + 8, 6, sy + 11.5, 1.5)
            filled(canvas, wp, "#C9C3C8", ls, outline=0.9, band=False)
            return
        bot = hy + (4 if self.base == "tiao" else 3)
        path.moveTo(-ws / 2, sy + 1)
        path.cubicTo(-ws / 2 - 2, sy + 10, -wh / 2 - 1.5, hy - 6, -wh / 2, bot)
        path.lineTo(wh / 2, bot)
        path.cubicTo(wh / 2 + 1.5, hy - 6, ws / 2 + 2, sy + 10, ws / 2, sy + 1)
        path.cubicTo(ws / 4, sy - 3.5, -ws / 4, sy - 3.5, -ws / 2, sy + 1)
        path.close()
        col = s["top"]
        if self.base == "tiao" and p["outfit"] == "pajama":
            col = s["pajama"]
        if p["heroi"] > 0.5:                      # roupa vermelha, cinto e a aranhinha no meio
            filled(canvas, path, HEROI["roupa"], ls)
            canvas.save(); canvas.clipPath(path, doAntiAlias=True)
            canvas.drawRect(skia.Rect.MakeLTRB(-wh, bot - 6.0, wh, bot - 1.4), P_fill(HEROI["bota"])); canvas.drawLine(-wh, bot - 6.0, wh, bot - 6.0, P_line(INN * 0.8)); canvas.drawLine(-wh, bot - 1.4, wh, bot - 1.4, P_line(INN * 0.8))
            canvas.restore(); canvas.drawPath(path, P_line(OUT))
            aranha(canvas, 1.2, sy + 11.6, 1.0)
            q = skia.Path(); q.moveTo(-ws / 2 + 0.5, sy + 0.5); q.quadTo(0, sy + 7.5, ws / 2 - 0.5, sy + 0.5)   # gola da capa
            canvas.drawPath(q, P_line(5.2)); canvas.drawPath(q, P_line(2.8, HEROI["capa"]))
            return
        filled(canvas, path, col, ls)
        if self.base == "tiao":
            if p["outfit"] == "pajama":
                canvas.save(); canvas.clipPath(path, doAntiAlias=True)
                for i in range(-3, 4):
                    for j in range(0, 5):
                        canvas.drawCircle(i * 6 + (j % 2) * 3, sy + 4 + j * 6, 1.1, P_fill("#F08A78", 200))
                canvas.restore()
            else:
                # capuz e bolso do moletom
                canvas.drawArc(skia.Rect.MakeLTRB(-ws / 2 + 2, sy - 4, ws / 2 - 2, sy + 7), 10, 160, False, P_line(INN))
                canvas.drawLine(-7, hy - 3, 8, hy - 3, P_line(INN))
                canvas.drawLine(-2, sy + 6, -2.5, sy + 12, P_line(0.9, "#FBF8F3"))
                canvas.drawLine(3, sy + 6, 3.5, sy + 12, P_line(0.9, "#FBF8F3"))
        elif self.base == "bia":
            # calça começa no quadril
            band = rrect_path(-wh / 2, hy - 2, wh / 2, bot + 1, 3)
            filled(canvas, band, s["bottom"], ls, outline=INN + 0.8, band=False)
            canvas.drawArc(skia.Rect.MakeLTRB(-5, sy - 2, 5, sy + 4), 10, 160, False, P_line(INN))

        if s.get("papai"):                        # casaco do Papai Noel: pelo branco, cinto e fivela
            canvas.save(); canvas.clipPath(path, doAntiAlias=True)
            canvas.drawRect(skia.Rect.MakeLTRB(-1, sy - 4, 6, bot + 4), P_fill("#FBF8F3"))
            canvas.drawLine(-1, sy, -1, bot, P_line(INN * 0.8)); canvas.drawLine(6, sy, 6, bot, P_line(INN * 0.8))
            canvas.drawRect(skia.Rect.MakeLTRB(-wh, hy - 10.5, wh, hy - 4), P_fill("#4A3444"))
            canvas.restore(); canvas.drawPath(path, P_line(OUT))
            filled(canvas, rrect_path(-3.2, hy - 11.8, 8.2, hy - 2.8, 1.6), "#FFC94A", ls, outline=INN + 0.5, band=False)
            canvas.drawRect(skia.Rect.MakeLTRB(-0.2, hy - 9, 5.2, hy - 5.6), P_fill("#4A3444"))
            filled(canvas, rrect_path(-wh / 2 - 2.6, hy + 0.6, wh / 2 + 2.6, hy + 7.4, 3.3), "#FBF8F3", ls, outline=OUT - 0.6)
        if s.get("listra"):
            canvas.drawLine(0.5, sy + 1, 0.5, bot - 3, P_line(1.4, "#FBF8F3"))
        if s.get("apito"):
            for q in (-4.5, 5.5):
                canvas.drawLine(q, sy, 0.5, sy + 11, P_line(1.1, "#FFC94A"))
            filled(canvas, rrect_path(-2.6, sy + 10, 4.4, sy + 14.2, 1.6), "#D9D3DC", ls, outline=0.9, band=False)

    # braços
    def _arm(self, canvas, p, side, ls, held, back=False):
        s = self.s
        S, E, W, H, a2 = self.arm_points(p, side)
        w = s["arm_w"]
        top = s["top"]
        if self.base == "tiao" and p["outfit"] == "pajama":
            top = s["pajama"]
        if p["heroi"] > 0.5:
            top = HEROI["roupa"]
        dk = 0.12 if back else 0.0
        if s["sleeve"] == "long":
            capsule(canvas, [S, E, W], w, shade(top, dk), ls)
        else:
            capsule(canvas, [S, E, W], w * 0.82, shade(s["skin"], dk), ls)
            mid = (S[0] + (E[0] - S[0]) * 0.6, S[1] + (E[1] - S[1]) * 0.6)
            capsule(canvas, [S, mid], w * 1.15, shade(top, dk), ls)
        canvas.save()
        canvas.translate(*W)
        canvas.rotate(-a2)
        for hs, fn in held:
            if hs == side:
                fn(canvas)
        self._hand(canvas, p["hand_" + side], shade(s.get("luva_cor", s["skin"]), dk), ls)
        if s.get("papai"):
            filled(canvas, rrect_path(-6.4, -5.2, 6.4, 0.4, 2.6), shade("#FBF8F3", dk), ls, outline=OUT - 0.7, band=False)
        canvas.restore()

    def _hand(self, canvas, shape, col, ls):
        # coordenadas da mão: +y ao longo do antebraço, +x para a frente
        if shape == "fist":
            filled(canvas, ellipse_path(0, 3.6, 4.0, 4.0), col, ls, outline=OUT - 0.6, band=False)
            canvas.drawLine(1.0, 2.2, 3.0, 4.2, P_line(INN * 0.8))
            return
        if shape in ("luva", "luva_azul"):               # luva de boxe
            cor = "#E2433C" if shape == "luva" else "#3E7FD0"
            filled(canvas, rrect_path(-4.6, -1.5, 4.6, 4.0, 1.6), "#FBF8F3", ls, outline=OUT - 0.8, band=False)
            filled(canvas, ellipse_path(0, 9.2, 7.6, 7.2), cor, ls, outline=OUT - 0.4)
            filled(canvas, ellipse_path(5.6, 6.6, 3.0, 4.0), cor, ls, outline=OUT - 0.9, band=False)
            canvas.drawCircle(-2.4, 11.0, 1.5, P_fill("#FFFFFF", 130))
            return
        if shape == "point":
            capsule(canvas, [(1.5, 4), (2.0, 10.5)], 2.3, col, ls, outline=OUT - 1.0)
            filled(canvas, ellipse_path(0, 3.6, 3.8, 3.8), col, ls, outline=OUT - 0.6, band=False)
            return
        if shape == "grip":
            filled(canvas, ellipse_path(0, 3.8, 4.2, 4.0), col, ls, outline=OUT - 0.6, band=False)
            capsule(canvas, [(2.2, 1.6), (4.4, 3.4)], 2.2, col, ls, outline=OUT - 1.0)
            return
        # mão aberta: palma + 3 dedos + polegar (sempre 4 dedos)
        for ang in (-22, 0, 22):
            d = _dir(ang)
            capsule(canvas, [(d[0] * 2.5, 3.5 + d[1] * 2.5), (d[0] * 7.4, 3.5 + d[1] * 6.6)], 2.3, col, ls, outline=OUT - 1.0)
        capsule(canvas, [(2.4, 2.4), (5.6, 1.4)], 2.3, col, ls, outline=OUT - 1.0)
        filled(canvas, ellipse_path(0, 3.6, 3.9, 3.6), col, ls, outline=OUT - 0.6, band=False)

    # cabelo de trás
    def _hair_back(self, canvas, p, ls):
        s = self.s
        r, cy = s["head_r"], s["head_cy"]
        if p["hair"] == "poof":
            path = skia.Path()
            for i in range(14):
                a = 2 * math.pi * i / 14
                path.addCircle(math.cos(a) * r * 1.05, cy - r * 0.35 + math.sin(a) * r * 0.95, r * 0.62)
            path.addCircle(0, cy - r * 0.35, r * 1.3)
            path = skia.Op(path, skia.Path(), skia.PathOp.kUnion_PathOp) or path
            filled(canvas, path, s["hair"], ls)
            return
        if s["hair_style"] == "long":
            path = skia.Path()
            path.moveTo(-r * 0.95, cy - r * 0.5)
            path.cubicTo(-r * 1.5, cy + r * 0.4, -r * 1.35, cy + r * 1.5, -r * 1.05, cy + r * 1.9)
            path.quadTo(0, cy + r * 2.15, r * 0.95, cy + r * 1.8)
            path.cubicTo(r * 1.2, cy + r * 1.3, r * 1.2, cy + r * 0.2, r * 0.95, cy - r * 0.5)
            path.close()
            filled(canvas, path, s["hair"], ls)
            return
        if s["hair_style"] == "pigtails":
            for sx in (-1, 1):
                path = skia.Path()
                x0 = sx * r * 0.95
                path.moveTo(x0, cy - r * 0.45)
                path.cubicTo(x0 + sx * r * 0.75, cy - r * 0.6, x0 + sx * r * 0.7, cy + r * 0.7, x0 + sx * r * 0.2, cy + r * 1.05)
                path.cubicTo(x0 + sx * r * 0.05, cy + r * 0.6, x0 - sx * r * 0.1, cy + r * 0.2, x0, cy - r * 0.45)
                path.close()
                filled(canvas, path, s["hair"], ls)
                filled(canvas, ellipse_path(x0 + sx * r * 0.1, cy - r * 0.42, r * 0.15, r * 0.17), "#3FB8AC", ls, outline=INN + 0.4, band=False)
            return
        # rabo de cavalo
        off = -r * 0.25
        pony = skia.Path()
        pony.moveTo(-r * 0.7 + off, cy - r * 0.75)
        pony.cubicTo(-r * 1.9 + off, cy - r * 0.9, -r * 2.0 + off, cy + r * 0.6, -r * 1.25 + off, cy + r * 1.2)
        pony.cubicTo(-r * 1.15 + off, cy + r * 0.4, -r * 1.0 + off, cy - r * 0.1, -r * 0.5 + off, cy - r * 0.35)
        pony.close()
        filled(canvas, pony, s["hair"], ls)
        if p["hair"] == "normal" and self.key == "bia":
            # elástico amarelo (detalhe plantado)
            canvas.save()
            canvas.translate(-r * 0.82 + off, cy - r * 0.62)
            canvas.rotate(-20)
            filled(canvas, rrect_path(-2.6, -3.6, 2.6, 3.6, 2.2), "#FFC94A", ls, outline=INN + 0.4, band=False)
            canvas.restore()

    # cabeça
    def _head(self, canvas, p, ls):
        s = self.s
        r, cy = s["head_r"], s["head_cy"]
        turn = max(-1.0, min(1.0, 0.28 + p["head_turn"] * 0.5))
        fx = turn * r * 0.42
        # orelhas
        ex = -r * 0.92 + fx * 0.6
        if s.get("duende"):                       # orelhas grandes e pontudas
            for sx, k in ((-1, 1.0), (1, 0.9)):
                bx = sx * r * 0.8 + fx * 0.6
                q = skia.Path(); q.moveTo(bx, cy - r * 0.26)
                q.quadTo(bx + sx * r * 0.5 * k, cy - r * 0.42, bx + sx * r * 0.98 * k, cy - r * 0.62); q.quadTo(bx + sx * r * 0.72 * k, cy + r * 0.22, bx, cy + r * 0.34); q.close()
                filled(canvas, q, s["skin"], ls, outline=OUT - 0.2)
                q = skia.Path(); q.moveTo(bx + sx * r * 0.2, cy - r * 0.08); q.quadTo(bx + sx * r * 0.45 * k, cy - r * 0.2, bx + sx * r * 0.72 * k, cy - r * 0.42); q.quadTo(bx + sx * r * 0.5 * k, cy + r * 0.06, bx + sx * r * 0.2, cy + r * 0.14); q.close()
                canvas.drawPath(q, P_fill(s["cheek"], 150))
        filled(canvas, ellipse_path(ex, cy + r * 0.05, r * 0.2, r * 0.26), s["skin"], ls, band=False) if not s.get("duende") else None
        if turn < 0.55 and not s.get("duende"):
            filled(canvas, ellipse_path(r * 0.92 + fx * 0.6, cy + r * 0.05, r * 0.18, r * 0.25), s["skin"], ls, band=False)
        self._pencil(canvas, p, ls, ex, r, cy)
        head = ellipse_path(0, cy, r * 1.0, r * 0.96)
        filled(canvas, head, s["skin"], ls)
        # bochechas
        for sx in (-1, 1):
            canvas.drawOval(skia.Rect.MakeXYWH(fx + sx * r * 0.48 - r * 0.16, cy + r * 0.22, r * 0.32, r * 0.18),
                            P_fill(s["cheek"], 90))
        if s.get("beard") and not p.get("shaved"):
            # barba por fazer: sombra no queixo
            canvas.save(); canvas.clipPath(ellipse_path(0, cy, r * 0.96, r * 0.92), doAntiAlias=True)
            bd = skia.Path()
            bd.moveTo(-r * 1.1, cy + r * 0.02)
            bd.cubicTo(-r * 0.75, cy + r * 0.3, fx - r * 0.55, cy + r * 0.3, fx, cy + r * 0.27)
            bd.cubicTo(fx + r * 0.5, cy + r * 0.3, r * 0.85, cy + r * 0.3, r * 1.1, cy + r * 0.02)
            bd.lineTo(r * 1.1, cy + r * 1.1); bd.lineTo(-r * 1.1, cy + r * 1.1); bd.close()
            canvas.drawPath(bd, P_fill(mix(s["skin"], s["hair"], 0.42)))
            canvas.restore()
        if s.get("papai"):
            barba = skia.Path()
            for x, y, rr in ((-0.86, 0.22, 0.27), (-0.8, 0.55, 0.34), (-0.5, 0.95, 0.4), (0, 1.2, 0.46), (0.5, 0.95, 0.4), (0.8, 0.55, 0.34), (0.88, 0.22, 0.25), (0, 0.86, 0.52), (-0.4, 0.7, 0.4), (0.4, 0.7, 0.4)):
                barba.addCircle(x * r + fx * (0.35 if abs(x) > 0.6 else 0.7), cy + y * r, rr * r)
            barba = skia.Op(barba, skia.Path(), skia.PathOp.kUnion_PathOp) or barba
            filled(canvas, barba, "#FBF8F3", ls, outline=OUT - 0.4)
        if p["heroi"] > 0.5:
            self._mascara(canvas, p, ls, fx, r, cy)
        self._face(canvas, p, ls, fx, r, cy)
        self._hair_front(canvas, p, ls, fx, r, cy)

    def _pencil(self, canvas, p, ls, ex, r, cy):
        s = self.s
        # lápis atrás da orelha
        if s["pencil"] and p["pencil"] > 0.5 and p["cap"] < 0.5:
            canvas.save(); canvas.translate(ex + 1, cy - r * 0.18); canvas.rotate(-58)
            filled(canvas, rrect_path(-r * 0.62, -1.7, r * 0.5, 1.7, 1.2), "#FFC94A", ls, outline=INN + 0.4, band=False)
            tip = skia.Path(); tip.moveTo(r * 0.5, -1.7); tip.lineTo(r * 0.78, 0); tip.lineTo(r * 0.5, 1.7); tip.close()
            filled(canvas, tip, "#F3D9B8", ls, outline=INN, band=False)
            canvas.drawCircle(r * 0.74, 0, 0.6, P_fill("#321A38"))
            canvas.restore()

    def _face(self, canvas, p, ls, fx, r, cy):
        s = self.s
        sep = r * 0.36
        ey = cy - r * 0.08
        rx, ry = r * 0.25, r * 0.31
        if self.base == "cida" or s.get("papai"):
            rx, ry = r * 0.2, r * 0.24
        gx, gy = p["gaze_x"], p["gaze_y"]
        lid = max(0.0, min(1.0, p["lid"]))
        for i, sx in enumerate((-1, 1)):
            cx = fx + sx * sep - fx * 0.15 * sx
            persp = 1 - 0.18 * sx * -1 * (fx / (r * 0.42) if r else 0) * -1
            erx = rx * (0.86 if (sx < 0 and fx > 0) else 1.0)
            eye = ellipse_path(cx, ey, erx, ry)
            if p["eyes"] == "happy":
                pth = skia.Path(); pth.moveTo(cx - erx, ey + ry * 0.2)
                pth.quadTo(cx, ey - ry * 0.9, cx + erx, ey + ry * 0.2)
                canvas.drawPath(pth, P_line(INN + 0.9))
                continue
            if lid > 0.97:
                pth = skia.Path(); pth.moveTo(cx - erx, ey)
                pth.quadTo(cx, ey + ry * 0.55, cx + erx, ey)
                canvas.drawPath(pth, P_line(INN + 0.9))
                by = ey - ry - r * 0.12 - p["brow"] * r * 0.14
                canvas.save(); canvas.translate(cx, by); canvas.rotate(-p["brow_ang"] * sx)
                canvas.drawLine(-erx * 0.85, 0, erx * 0.85, 0, P_line(r * 0.1, s.get("sobr", "#321A38" if self.base != "cida" else "#8C7F90")))
                canvas.restore()
                if self.base == "cida" or s.get("oculos"):
                    canvas.drawCircle(cx, ey, erx * (1.55 if self.base == "cida" else 1.4), P_line(INN))
                continue
            canvas.drawPath(eye, P_fill("#FFFDF8"))
            canvas.save(); canvas.clipPath(eye, doAntiAlias=True)
            px = cx + gx * erx * 0.45 + fx * 0.12
            py = ey + gy * ry * 0.45
            pr = rx * (0.55 if p["eyes"] != "small" else 0.32)
            canvas.drawCircle(px, py, pr, P_fill("#321A38"))
            canvas.drawCircle(px - pr * 0.35, py - pr * 0.4, pr * 0.32, P_fill("#FFFFFF"))
            if lid > 0.02:
                canvas.drawRect(skia.Rect.MakeLTRB(cx - erx - 1, ey - ry - 1, cx + erx + 1, ey - ry + lid * 2 * ry),
                                P_fill(shade(s["skin"], 0.08)))
            canvas.restore()
            canvas.drawPath(eye, P_line(INN + 0.3))
            if lid > 0.02:
                yy = ey - ry + lid * 2 * ry
                if lid < 0.98:
                    w = erx * math.sqrt(max(0.0, 1 - ((yy - ey) / ry) ** 2))
                    canvas.drawLine(cx - w, yy, cx + w, yy, P_line(INN + 0.3))
                else:
                    canvas.drawLine(cx - erx * 0.9, ey + ry * 0.2, cx + erx * 0.9, ey + ry * 0.2, P_line(INN + 0.4))
            # sobrancelha
            by = ey - ry - r * 0.12 - p["brow"] * r * 0.14
            ang = -p["brow_ang"] * sx
            canvas.save(); canvas.translate(cx, by); canvas.rotate(ang)
            col = s.get("sobr", "#321A38" if self.base != "cida" and not s.get("oculos") else "#8C7F90")
            canvas.drawLine(-erx * 0.85, 0, erx * 0.85, 0, P_line(r * 0.1, col))
            canvas.restore()
            if self.base == "cida" or s.get("oculos"):
                # óculos redondos
                canvas.drawCircle(cx, ey, erx * (1.55 if self.base == "cida" else 1.4), P_line(INN))
        for sx in (-1, 1):
            choro(canvas, fx + sx * sep - fx * 0.15 * sx, ey, rx, ry, r * 0.5, p["lagrima"], p["tempo"], sx, fechado=lid > 0.9 or p["eyes"] == "happy")
        if s.get("oculos"):
            canvas.drawLine(fx - r * 0.05, ey, fx + r * 0.05, ey, P_line(INN))
        if self.base == "cida":
            canvas.drawLine(fx - sep * 0.4, ey, fx + sep * 0.4, ey, P_line(INN))
        # nariz
        nx = fx * 1.25
        npth = skia.Path(); npth.moveTo(nx - r * 0.05, cy + r * 0.12)
        npth.quadTo(nx + r * 0.13, cy + r * 0.2, nx - r * 0.02, cy + r * 0.28)
        canvas.drawPath(npth, P_line(INN, mix(s["skin"], "#321A38", 0.55)))
        self._mouth(canvas, p, fx * 1.1, cy + r * (0.72 if s.get("papai") else 0.5), r)
        if s.get("papai"):                        # bigode e nariz redondo por cima
            big = skia.Path()
            for sx in (-1, 1):
                for x, y, rr in ((0.14, 0.4, 0.15), (0.3, 0.43, 0.16), (0.46, 0.4, 0.12), (0.57, 0.33, 0.08)):
                    big.addCircle(nx + sx * x * r, cy + y * r, rr * r)
            big = skia.Op(big, skia.Path(), skia.PathOp.kUnion_PathOp) or big
            filled(canvas, big, "#FBF8F3", ls, outline=INN + 0.4, band=False)
            filled(canvas, ellipse_path(nx, cy + r * 0.22, r * 0.17, r * 0.14), "#F0907C", ls, outline=INN + 0.3, band=False)

    def _mouth(self, canvas, p, mx, my, r):
        talk = max(0.0, min(1.0, p["talk"]))
        m = p["mouth"]
        lc = P_line(INN + 0.5)
        if talk > 0.06 or m in ("o", "shout"):
            if m == "o":
                talk = max(talk, 0.55)
            if m == "shout":
                talk = max(talk, 0.9)
            v = p["vowel"]
            w = {"a": 0.3, "e": 0.36, "o": 0.2}.get(v, 0.3) * r
            h = (0.06 + talk * 0.28) * r
            if m == "o":
                w = r * 0.17
            path = skia.Path()
            if m in ("smile", "grin") and v != "o":
                path.moveTo(mx - w, my - h * 0.25)
                path.cubicTo(mx - w * 0.6, my + h * 1.3, mx + w * 0.6, my + h * 1.3, mx + w, my - h * 0.25)
                path.cubicTo(mx + w * 0.4, my - h * 0.45, mx - w * 0.4, my - h * 0.45, mx - w, my - h * 0.25)
            else:
                path.addOval(skia.Rect.MakeLTRB(mx - w, my - h * 0.55, mx + w, my + h * 0.85))
            canvas.drawPath(path, P_fill("#5A2436"))
            canvas.save(); canvas.clipPath(path, doAntiAlias=True)
            canvas.drawOval(skia.Rect.MakeLTRB(mx - w * 0.6, my + h * 0.25, mx + w * 0.6, my + h * 1.2), P_fill("#E0707A"))
            if talk > 0.35:
                canvas.drawRect(skia.Rect.MakeLTRB(mx - w, my - h, mx + w, my - h * 0.3), P_fill("#FFFDF8"))
            canvas.restore()
            canvas.drawPath(path, lc)
            return
        path = skia.Path()
        if m == "smile":
            path.moveTo(mx - r * 0.24, my - r * 0.04)
            path.quadTo(mx, my + r * 0.2, mx + r * 0.24, my - r * 0.04)
            canvas.drawPath(path, lc)
        elif m == "grin":
            path.moveTo(mx - r * 0.3, my - r * 0.06)
            path.cubicTo(mx - r * 0.2, my + r * 0.3, mx + r * 0.2, my + r * 0.3, mx + r * 0.3, my - r * 0.06)
            path.close()
            canvas.drawPath(path, P_fill("#5A2436"))
            canvas.save(); canvas.clipPath(path, doAntiAlias=True)
            canvas.drawRect(skia.Rect.MakeLTRB(mx - r, my - r, mx + r, my + r * 0.05), P_fill("#FFFDF8"))
            canvas.restore()
            canvas.drawPath(path, lc)
        elif m == "frown":
            path.moveTo(mx - r * 0.2, my + r * 0.08)
            path.quadTo(mx, my - r * 0.1, mx + r * 0.2, my + r * 0.08)
            canvas.drawPath(path, lc)
        elif m == "grit":
            rr = rrect_path(mx - r * 0.26, my - r * 0.08, mx + r * 0.26, my + r * 0.1, r * 0.05)
            canvas.drawPath(rr, P_fill("#FFFDF8"))
            canvas.drawLine(mx - r * 0.26, my + 0.01, mx + r * 0.26, my + 0.01, P_line(INN * 0.7))
            canvas.drawPath(rr, lc)
        elif m == "wavy":
            path.moveTo(mx - r * 0.22, my)
            path.cubicTo(mx - r * 0.1, my - r * 0.1, mx - r * 0.02, my + r * 0.1, mx + r * 0.06, my)
            path.cubicTo(mx + r * 0.12, my - r * 0.08, mx + r * 0.18, my + r * 0.06, mx + r * 0.24, my)
            canvas.drawPath(path, lc)
        else:  # neutral
            canvas.drawLine(mx - r * 0.14, my + r * 0.02, mx + r * 0.14, my + r * 0.02, lc)

    def _gorro(self, canvas, p, ls, fx, r, cy):
        """gorro de Natal com a ponta caída, que balança"""
        b = math.sin(p["tempo"] * 3.1) * 0.07 * r + p["head_rot"] * 0.01 * r
        q = skia.Path(); q.moveTo(-r * 0.98, cy - r * 0.5)
        q.cubicTo(-r * 1.0, cy - r * 0.95, -r * 1.02, cy - r * 1.15, -r * 1.42 + b, cy - r * 0.98)
        q.cubicTo(-r * 1.35 + b, cy - r * 1.75, r * 0.75, cy - r * 2.25, r * 1.0, cy - r * 0.5); q.close()
        filled(canvas, q, self.s.get("gorro_cor", "#DE3A33"), ls)
        filled(canvas, ellipse_path(-r * 1.42 + b, cy - r * 0.86, r * 0.27, r * 0.26), "#FBF8F3", ls, outline=OUT - 0.6)
        filled(canvas, rrect_path(-r * 1.14 + fx * 0.15, cy - r * 0.84, r * 1.14 + fx * 0.15, cy - r * 0.42, r * 0.2), "#FBF8F3", ls, outline=OUT - 0.4)

    def _hair_front(self, canvas, p, ls, fx, r, cy):
        self._cabelo(canvas, p, ls, fx, r, cy)
        if self.s["hair_style"] == "gorro" or self.s.get("duende") or p["gorro"] > 0.5:
            self._gorro(canvas, p, ls, fx, r, cy - (0.0 if self.s["hair_style"] == "gorro" else r * 0.22))

    def _cabelo(self, canvas, p, ls, fx, r, cy):
        s = self.s
        st = s["hair_style"]
        if p["cap"] > 0.5:
            if st == "curly":
                side = skia.Path()
                for x, y, rr in ((-0.92, -0.42, 0.3), (-0.98, -0.08, 0.24), (0.88, -0.42, 0.26), (-0.7, -0.62, 0.3)):
                    side.addCircle(x * r + fx * 0.2, cy + y * r, rr * r)
                side = skia.Op(side, skia.Path(), skia.PathOp.kUnion_PathOp) or side
                filled(canvas, side, s["hair"], ls, outline=OUT - 0.4)
            cap = skia.Path()
            cap.addArc(skia.Rect.MakeLTRB(-r * 1.06, cy - r * 1.28, r * 1.06, cy + r * 0.12), 180, 180)
            cap.close()
            filled(canvas, cap, "#3FB8AC", ls)
            brim = rrect_path(fx * 0.5, cy - r * 0.66, fx * 0.5 + r * 1.3, cy - r * 0.5, r * 0.08)
            filled(canvas, brim, "#2E8F87", ls, band=False)
            canvas.drawCircle(0, cy - r * 1.26, r * 0.09, P_fill("#2E8F87"))
            return
        if st == "cachinho":                      # recém-nascido: só um cachinho no topo
            path = skia.Path()
            for x, y, rr in ((-0.16, -1.0, 0.17), (0.08, -1.08, 0.2), (0.27, -0.96, 0.15)):
                path.addCircle(x * r + fx * 0.3, cy + y * r, rr * r)
            path = skia.Op(path, skia.Path(), skia.PathOp.kUnion_PathOp) or path
            filled(canvas, path, s["hair"], ls, outline=OUT - 0.4)
            return
        if st == "curly":
            if s.get("coque"):
                filled(canvas, ellipse_path(fx * 0.2, cy - r * 1.5, r * 0.4, r * 0.36), s["hair"], ls, outline=OUT - 0.4)
            path = skia.Path()
            pts = [(-0.85, -0.45, 0.32), (-0.6, -0.8, 0.36), (-0.2, -1.0, 0.38), (0.25, -0.98, 0.36),
                   (0.62, -0.78, 0.32), (0.85, -0.45, 0.26), (-0.95, -0.1, 0.24), (0.05, -1.18, 0.3),
                   (-0.45, -1.1, 0.28)]
            for x, y, rr in pts:
                path.addCircle(x * r + fx * 0.2, cy + y * r, rr * r)
            path = skia.Op(path, skia.Path(), skia.PathOp.kUnion_PathOp) or path
            filled(canvas, path, s["hair"], ls, outline=OUT - 0.4)
        elif st == "pony" or p["hair"] == "poof":
            path = skia.Path()
            path.moveTo(-r * 1.0, cy + r * 0.05)
            path.cubicTo(-r * 1.15, cy - r * 1.25, r * 1.15, cy - r * 1.3, r * 1.02, cy - r * 0.05)
            path.cubicTo(r * 0.7, cy - r * 0.55, fx - r * 0.1, cy - r * 0.75, fx - r * 0.25, cy - r * 0.62)
            path.cubicTo(-r * 0.3, cy - r * 0.6, -r * 0.8, cy - r * 0.4, -r * 1.0, cy + r * 0.05)
            path.close()
            filled(canvas, path, s["hair"], ls, outline=OUT - 0.4)
        elif st in ("short", "bowl", "long", "pigtails"):
            # franja: curto (Roberto), tigelinha (Davi), repartido (Luciana e Lara)
            path = skia.Path()
            path.moveTo(-r * 1.03, cy + r * (0.1 if st != "short" else -0.08))
            top = 1.32 if st != "short" else 1.62
            path.cubicTo(-r * 1.15, cy - r * top, r * 1.15, cy - r * top, r * 1.03, cy + r * (0.05 if st != "short" else -0.1))
            if st == "bowl":
                path.cubicTo(r * 0.92, cy - r * 0.3, r * 0.8, cy - r * 0.42, r * 0.6, cy - r * 0.44)
                path.quadTo(fx * 0.4, cy - r * 0.56, -r * 0.62, cy - r * 0.42)
                path.cubicTo(-r * 0.85, cy - r * 0.38, -r * 0.95, cy - r * 0.2, -r * 1.03, cy + r * 0.1)
            elif st == "short":
                path.cubicTo(r * 0.95, cy - r * 0.45, r * 0.85, cy - r * 0.6, r * 0.7, cy - r * 0.66)
                path.lineTo(r * 0.4, cy - r * 0.84); path.lineTo(r * 0.12, cy - r * 0.7)
                path.lineTo(-r * 0.18, cy - r * 0.86); path.lineTo(-r * 0.5, cy - r * 0.68)
                path.cubicTo(-r * 0.85, cy - r * 0.55, -r * 0.95, cy - r * 0.35, -r * 1.03, cy - r * 0.08)
            else:
                path.cubicTo(r * 0.85, cy - r * 0.45, fx + r * 0.35, cy - r * 0.6, fx * 0.6, cy - r * 0.92)
                path.cubicTo(fx - r * 0.35, cy - r * 0.6, -r * 0.8, cy - r * 0.45, -r * 1.03, cy + r * 0.1)
            path.close()
            filled(canvas, path, s["hair"], ls, outline=OUT - 0.4)
        elif st == "bun":
            filled(canvas, ellipse_path(-r * 0.1, cy - r * 1.1, r * 0.42, r * 0.36), s["hair"], ls, outline=OUT - 0.4)
            path = skia.Path()
            path.moveTo(-r * 1.02, cy + r * 0.1)
            path.cubicTo(-r * 1.1, cy - r * 1.2, r * 1.1, cy - r * 1.2, r * 1.02, cy + r * 0.0)
            path.cubicTo(r * 0.6, cy - r * 0.55, -r * 0.5, cy - r * 0.65, -r * 1.02, cy + r * 0.1)
            path.close()
            filled(canvas, path, s["hair"], ls, outline=OUT - 0.4)
