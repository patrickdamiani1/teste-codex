"""EP06 · peças do Natal: neve caindo, trenó, renas, saco de presentes e caixinha."""
import math, random
import skia
from rig import C, P_fill, P_line, OUT, INN, filled, capsule, ellipse_path, rrect_path
from scene import W, H, Actor

M = 0.0135          # tamanho em metros de uma unidade do desenho (a mesma grossura de traço do Tião)


def neve(S, n=130, vento=0.0, seed=1, forca=1.0):
    """flocos na frente da câmera, em três distâncias"""
    r = random.Random(seed)
    F = [(r.uniform(0, W), r.uniform(0, H), r.choice((2.6, 3.4, 4.6, 6.5, 9.5)), r.uniform(0, 6.3), r.uniform(0.8, 1.25)) for _ in range(n)]

    def draw(cv, t):
        for x, y, q, f, v in F:
            xx = (x + vento * t * (0.5 + q / 7) + math.sin(t * 1.3 * v + f) * 16) % (W + 40) - 20
            yy = (y + t * (45 + q * 17) * v * forca) % (H + 40) - 20
            cv.drawCircle(xx, yy, q, P_fill("#FFFFFF", 235 if q < 6 else 170))
    S.custom(draw, screen=True)


def lua(c, xm, zm, r=0.5):
    """lua cheia no céu, atrás das casas"""
    def draw(cv, t):
        x, y, R = c.x(xm), c.fl - zm * c.u, r * c.u
        cv.drawCircle(x, y, R * 2.6, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial(skia.Point(x, y), R * 2.6, [C("#FFF3C8", 120), C("#FFF3C8", 0)])))
        cv.drawCircle(x, y, R, P_fill("#FFF6D8"))
        for dx, dy, q in ((-0.3, -0.2, 0.2), (0.3, 0.25, 0.26), (0.15, -0.45, 0.12)):
            cv.drawCircle(x + dx * R, y + dy * R, q * R, P_fill("#F3E2B4"))
    c.S.custom(draw, z=-61 + 1.5)


def laco(cv, x, y, k, cor):
    for sx in (-1, 1):
        q = skia.Path(); q.moveTo(x, y); q.cubicTo(x + sx * 5 * k, y - 8 * k, x + sx * 13 * k, y - 6 * k, x + sx * 10 * k, y); q.cubicTo(x + sx * 9 * k, y + 4 * k, x + sx * 4 * k, y + 2 * k, x, y); q.close()
        filled(cv, q, cor, 1, outline=INN + 0.5, band=False)
    filled(cv, ellipse_path(x, y - 0.5 * k, 2.6 * k, 2.6 * k), cor, 1, outline=INN + 0.4, band=False)


def presente(cv, x, y, w, h, cor, fita, k=1.0):
    """caixa apoiada em (x, y)"""
    filled(cv, rrect_path(x - w / 2, y - h, x + w / 2, y, 1.5), cor, 1, outline=OUT - 0.4)
    cv.drawRect(skia.Rect.MakeLTRB(x - w * 0.1, y - h + 1, x + w * 0.1, y - 1), P_fill(fita)); cv.drawRect(skia.Rect.MakeLTRB(x - w / 2 + 1, y - h * 0.6, x + w / 2 - 1, y - h * 0.42), P_fill(fita))
    laco(cv, x, y - h, w / 26 * k, fita)


def saco(cv, x, y, cheio=1.0):
    """saco vermelho do Papai Noel, apoiado em (x, y). cheio=0: murcho no chão"""
    if cheio > 0.3:
        presente(cv, x - 9, y - 50 * cheio, 17, 15, "#4F8FD0", "#FFC94A"); presente(cv, x + 9, y - 52 * cheio, 15, 18, "#3FA06A", "#FBF8F3")
        q = skia.Path(); q.moveTo(x - 17, y - 52 * cheio)
        q.cubicTo(x - 38, y - 40 * cheio, x - 34, y + 1, x - 20, y + 1); q.lineTo(x + 22, y + 1); q.cubicTo(x + 36, y + 1, x + 38, y - 40 * cheio, x + 17, y - 52 * cheio); q.close()
        filled(cv, q, "#C2453C", 1)
        filled(cv, rrect_path(x - 20, y - 57 * cheio, x + 20, y - 49 * cheio, 4), "#FBF8F3", 1, outline=OUT - 0.6, band=False)
    else:
        q = skia.Path(); q.moveTo(x - 26, y + 1); q.cubicTo(x - 30, y - 12, x - 14, y - 15, x - 4, y - 10); q.cubicTo(x + 6, y - 16, x + 28, y - 12, x + 27, y + 1); q.close()
        filled(cv, q, "#C2453C", 1)
        cv.drawLine(x - 10, y - 8, x - 14, y - 2, P_line(INN)); cv.drawLine(x + 6, y - 9, x + 10, y - 3, P_line(INN))
        filled(cv, ellipse_path(x + 27, y - 5, 5, 7.5), "#FBF8F3", 1, outline=OUT - 0.6, band=False); cv.drawOval(skia.Rect.MakeLTRB(x + 25, y - 9.5, x + 30, y - 0.5), P_fill("#5E2230"))


def rena(cv, t, fase=0.0, nariz=False, correndo=1.0):
    """rena de lado, olhando para a direita; pés em y=0, em unidades do desenho"""
    pelo, claro, esc = "#B07A4C", "#E3BE93", "#6B4530"
    w = t * 9 + fase
    cv.save(); cv.translate(0, -abs(math.sin(w)) * 5 * correndo)
    for i, (x, atras) in enumerate(((-15, 1), (15, 1), (-20, 0), (20, 0))):
        a = correndo * math.sin(w + (0 if i in (0, 2) else 2.0) + atras * 0.7)
        t1 = math.radians(34 * a); t2 = t1 - math.radians((26 + 26 * a) * correndo)
        K = (x + 18 * math.sin(t1), -40 + 18 * math.cos(t1)); A = (K[0] + 19 * math.sin(t2), K[1] + 19 * math.cos(t2))
        c0 = "#94623B" if atras else pelo
        capsule(cv, [(x, -42), K, A], 7.5, c0, 1)
        filled(cv, ellipse_path(A[0] + 0.8, A[1] + 1.2, 5, 3.6), "#4A3444", 1, outline=OUT - 0.8, band=False)
    filled(cv, ellipse_path(-29, -57, 5.5, 4.2), claro, 1, outline=OUT - 0.6, band=False)
    filled(cv, ellipse_path(0, -51, 29, 15), pelo, 1)
    capsule(cv, [(19, -56), (29, -76)], 13, pelo, 1); cv.drawOval(skia.Rect.MakeLTRB(-2, -64, 27, -44), P_fill(pelo))
    cv.drawOval(skia.Rect.MakeLTRB(-19, -45, 18, -38), P_fill(claro, 200))
    for dx, k in ((-3, 0.9), (5, 1.0)):              # galhadas
        for a, b in (((29 + dx, -88), (24 + dx * 2.2, -112 * k)), ((26.5 + dx * 1.6, -99), (17 + dx * 3, -106)), ((26 + dx * 1.8, -104), (35 + dx * 2, -113 * k))):
            cv.drawLine(*a, *b, P_line(7.4)); 
        for a, b in (((29 + dx, -88), (24 + dx * 2.2, -112 * k)), ((26.5 + dx * 1.6, -99), (17 + dx * 3, -106)), ((26 + dx * 1.8, -104), (35 + dx * 2, -113 * k))):
            cv.drawLine(*a, *b, P_line(3.4, esc))
    cv.save(); cv.translate(22, -86); cv.rotate(-28); filled(cv, ellipse_path(-4, 0, 7.5, 3.8), pelo, 1, outline=OUT - 0.4, band=False); cv.restore()
    filled(cv, ellipse_path(33, -82, 13, 10.5), pelo, 1)
    filled(cv, ellipse_path(45, -78, 9, 7), claro, 1, outline=OUT - 0.4, band=False)
    cv.drawArc(skia.Rect.MakeLTRB(39, -82, 50, -73), 25, 110, False, P_line(INN + 0.3))
    cv.drawOval(skia.Rect.MakeLTRB(32, -90.5, 40.5, -79.5), P_fill("#FFFDF8")); cv.drawOval(skia.Rect.MakeLTRB(32, -90.5, 40.5, -79.5), P_line(INN + 0.2))
    cv.drawCircle(37.4, -84.8, 2.9, P_fill("#321A38")); cv.drawCircle(36.4, -86, 0.95, P_fill("#FFFFFF"))
    if nariz:
        g = 15 + 2 * math.sin(t * 6)
        cv.drawCircle(52, -81, g, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial(skia.Point(52, -81), g, [C("#FF5A4A", 170), C("#FF5A4A", 0)])))
    filled(cv, ellipse_path(52, -81, 4.6, 4.2), "#F0433A" if nariz else "#4A3444", 1, outline=INN + 0.6, band=False)
    capsule(cv, [(15, -65), (25, -52)], 4.2, "#DE3A33", 1, outline=INN + 0.6)      # coleira com guizos
    for x, y in ((16, -61.5), (20.5, -56), (25, -50)):
        filled(cv, ellipse_path(x, y + 1.5, 2.6, 2.6), "#FFC94A", 1, outline=INN + 0.2, band=False)
    cv.drawArc(skia.Rect.MakeLTRB(-10, -67, 4, -35), 100, 160, False, P_line(4.6)); cv.drawArc(skia.Rect.MakeLTRB(-10, -67, 4, -35), 100, 160, False, P_line(2.4, "#DE3A33"))
    cv.restore()


BOCA = 47          # altura da boca do saco aberto, em unidades do desenho


def saco_aberto(cv, S, u, x, y, g, a, quem, k, t):
    """saco aberto apoiado em (x, y), com alguém dentro: fundo, a pessoa (só o que passa da boca) e a frente do saco"""
    m = M * u * k
    cv.save(); cv.translate(x, y); cv.rotate(g); cv.scale(m, m * a)
    filled(cv, rrect_path(-21, -BOCA - 7, 21, -BOCA + 4, 5), "#7E2530", 1, outline=OUT - 0.6, band=False)
    cv.restore()
    for q in quem:
        p = S._actor_pose(q, t)
        if p.get("visible", 1) < 0.5:
            continue
        cv.save(); cv.clipRect(skia.Rect.MakeLTRB(x - 5 * u, y - 9 * u, x + 5 * u, y - (BOCA - 2) * m * a), doAntiAlias=True); q.rig.draw(cv, p, shadow_y=None); cv.restore()
    cv.save(); cv.translate(x, y); cv.rotate(g); cv.scale(m, m * a)
    q = skia.Path(); q.moveTo(-18, -BOCA); q.cubicTo(-40, -38, -36, 1, -21, 1); q.lineTo(21, 1); q.cubicTo(36, 1, 40, -38, 18, -BOCA); q.close()
    filled(cv, q, "#C2453C", 1)
    filled(cv, rrect_path(-22, -BOCA - 2, 22, -BOCA + 6, 4), "#FBF8F3", 1, outline=OUT - 0.6, band=False)
    cv.restore()


class Treno:
    """trenó com renas e passageiros. onde(t) devolve (x, y, giro) em pixels do cenário (y = base dos patins)"""

    def __init__(self, c, onde, gente=(("noel", 0.42), ("tiao", -0.28)), z=1.0, scale=1.0, cheio=1.0, renas=2, correndo=1.0):
        self.c, self.onde, self.k, self.cheio, self.renas, self.correndo = c, onde, scale, cheio, renas, correndo
        self.g = {}; self.no_saco = None; self.nariz = lambda t: True
        for key, xm in gente:
            a = Actor(c.S, key, x=xm * c.u, y=0.0, facing=1, legs="sit", lt=-6, lk=0, rt=-10, rk=0, pencil=0.0)
            a.rig.px_per_m = c.u; s = a.rig.s
            a.alt = (-s["hip_y"] * s["height_m"] / 100 - 0.8) * c.u
            self.g[key] = a
        c.S.custom(self.draw, z=z)

    def esconde(self, key="tiao", **pose):
        """alguém dentro do saco: mexa no y (metros: 0 = espiando, 0.7 = escondido)"""
        u = self.c.u; a = Actor(self.c.S, key, x=-66 * M * u, y=(0.7 - 26 * M) * u, pencil=0.0, **pose); a.rig.px_per_m = u; self.no_saco = a
        a.espia = lambda t, sobe=True, dur=0.25: a.pose(t, dur, "back" if sobe else "in", y=((-0.04 if sobe else 0.7) - 26 * M) * u)
        return a

    def ponto(self, t, x, y):
        """ponto do desenho (unidades) -> pixels do cenário"""
        X, Y, g = self.onde(t); g = math.radians(g); m = M * self.c.u * self.k
        return X + m * (x * math.cos(g) - y * math.sin(g)), Y + m * (x * math.sin(g) + y * math.cos(g))

    def mao(self, a, p, lado):
        return a.rig.hand_world(p, lado)

    def draw(self, cv, t):
        X, Y, g = self.onde(t); u = self.c.u
        cv.save(); cv.translate(X, Y); cv.scale(self.k, self.k); cv.rotate(g)
        m = M * u
        cv.save(); cv.scale(m, m)
        for i in range(self.renas):                      # tirantes
            cv.drawLine(60, -36, 118 + i * 72, -50, P_line(3.6)); cv.drawLine(60, -36, 118 + i * 72, -50, P_line(1.8, "#8A5230"))
        if self.no_saco is None:
            saco(cv, -66, -26, self.cheio)
        else:
            cv.restore(); saco_aberto(cv, self.c.S, u, -66 * m, -26 * m, 0, 1.0, [self.no_saco], 1.15, t); cv.save(); cv.scale(m, m)
        # patim de trás, casco e encosto
        q = skia.Path(); q.moveTo(-92, -46); q.cubicTo(-112, -70, -104, -104, -84, -98)           # voluta de trás
        q.cubicTo(-72, -94, -78, -78, -88, -84); q.cubicTo(-90, -70, -66, -44, -44, -44)
        q.lineTo(40, -44); q.cubicTo(62, -46, 70, -66, 62, -82); q.cubicTo(76, -88, 90, -70, 80, -50); q.cubicTo(72, -28, 56, -18, 34, -18); q.lineTo(-62, -18); q.cubicTo(-80, -18, -88, -32, -92, -46); q.close()
        filled(cv, q, "#D9332E", 1)
        cv.drawPath(self._friso(), P_line(5.2)); cv.drawPath(self._friso(), P_line(2.8, "#FFC94A"))
        filled(cv, rrect_path(-52, -56, 44, -42, 5), "#8E2430", 1)                               # banco
        cv.restore()
        ps = {k: self.c.S._actor_pose(a, t) for k, a in self.g.items()}
        for k, a in self.g.items():
            p = ps[k]; p["y"] = p["y"] + a.alt; p["walk"] = 0.0
            a.rig.draw(cv, p)
        cv.save(); cv.scale(m, m)
        for dx in (-50, 30):
            cv.drawLine(dx, -19, dx - 3, -4, P_line(8)); cv.drawLine(dx, -19, dx - 3, -4, P_line(4, "#FFC94A"))
        q = skia.Path(); q.moveTo(-88, -4); q.lineTo(62, -4); q.cubicTo(86, -4, 96, -22, 84, -32)
        cv.drawPath(q, P_line(9)); cv.drawPath(q, P_line(4.6, "#FFC94A"))
        for i in reversed(range(self.renas)):
            cv.save(); cv.translate(128 + i * 72, 0); rena(cv, t, i * 1.3, nariz=i == self.renas - 1 and self.nariz(t), correndo=self.correndo); cv.restore()
        cv.restore()
        if "noel" in ps:                                 # rédea da mão até a primeira rena
            hx, hy = self.g["noel"].rig.hand_world(ps["noel"], "r"); q = skia.Path(); q.moveTo(hx, hy); q.quadTo((hx + 143 * m) / 2, hy + 0.12 * u, 143 * m, -60 * m)
            cv.drawPath(q, P_line(3.4 * m)); cv.drawPath(q, P_line(1.7 * m, "#8A5230"))
        cv.restore()

    @staticmethod
    def _friso():
        q = skia.Path(); q.moveTo(-84, -36); q.cubicTo(-76, -26, -68, -26, -60, -26); q.lineTo(34, -26); q.cubicTo(54, -26, 66, -36, 73, -52)
        return q


def brilho(cv, x, y, R, t, a=1.0, cor="#FFE58A"):
    cv.drawCircle(x, y, R, skia.Paint(AntiAlias=True, BlendMode=skia.BlendMode.kPlus, Shader=skia.GradientShader.MakeRadial(skia.Point(x, y), R, [C(cor, int(170 * a)), C(cor, 0)])))
    for i in range(8):
        an = i * math.tau / 8 + t * 0.6; r0 = R * (0.45 + 0.08 * math.sin(t * 5 + i)); s = R * 0.05
        px, py = x + math.cos(an) * r0 * 1.3, y + math.sin(an) * r0 * 1.3
        q = skia.Path(); q.moveTo(px, py - s * 2); q.quadTo(px, py, px + s * 2, py); q.quadTo(px, py, px, py + s * 2); q.quadTo(px, py, px - s * 2, py); q.quadTo(px, py, px, py - s * 2)
        cv.drawPath(q, P_fill("#FFF8DC", int(240 * a)))
