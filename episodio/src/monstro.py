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


def monstro(cv, x, y, u, t, passo=0.0, braco_e=20.0, braco_d=-20.0, cot_e=-20.0, cot_d=20.0, inclina=0.0, boca=0.0, dor=0.0, tonto=0.0, rach=0.0, olho=(-0.5, 0.2), vira=1.0, bebe=False, triste=0.0, feliz=0.0, choro=0.0, sombra=True, teia=0.0):
    """u: pixels por unidade (altura = 100u). braco_*: graus (0 = para baixo, + = para a direita)."""
    cv.save(); cv.translate(x, y); cv.scale(u * (vira if abs(vira) > 0.1 else 0.1), u)
    resp = math.sin(t * 2.2) * 0.5
    le, ld = max(0, math.sin(passo)) * 5, max(0, -math.sin(passo)) * 5
    if sombra:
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
    cv.save(); cv.translate(-3, -72); cv.rotate(inclina * 0.6 + dor * 10); cv.scale(*((1.32, 1.32) if bebe else (1, 1))); cv.translate(3, 72)
    pedra(cv, -3, -81, 18, 15.5, 61, PEDRA, 1.3, n=10, jit=0.08); _musgo(cv, 0, -95, 17, 8)
    for sx in (-1, 1):
        ox, oy = -7 + sx * 7, -82
        if bebe:                                      # olhos grandes e brilhantes
            _olho_bebe(cv, ox, oy, sx, t, olho, triste, feliz, choro)
        elif tonto > 0.5:                               # olhos de espiral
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
    ab = 1.6 + 6.5 * boca + 2 * dor; m = skia.Path()
    if bebe:
        if boca > 0.08:
            m.addOval(skia.Rect.MakeXYWH(-7 - 3.4, -74.6, 6.8, 1.4 + 4.6 * boca)); cv.drawPath(m, P_line(1.5)); cv.drawPath(m, P_fill("#7A2F4A"))
        else:
            q = skia.Path(); c0 = 3.2 * feliz - 2.6 * triste; q.moveTo(-10.6, -73.4); q.quadTo(-7, -73.4 + c0, -3.4, -73.4); cv.drawPath(q, P_line(1.5))
        ab = 0
    else:
        m.addRoundRect(skia.Rect.MakeLTRB(-16, -74.5, 2, -74.5 + ab), 1.6, 1.6); cv.drawPath(m, P_line(1.8)); cv.drawPath(m, P_fill("#4A1F3A"))
    if ab > 3:
        cv.save(); cv.clipPath(m, doAntiAlias=True)
        for i in range(5):
            for yy, s in ((-74.5, 1), (-74.5 + ab, -1)):
                q = skia.Path(); xx = -15 + i * 3.8; q.moveTo(xx, yy); q.lineTo(xx + 1.7, yy + s * 2.3); q.lineTo(xx + 3.4, yy); q.close(); cv.drawPath(q, P_fill("#F1ECF2"))
        cv.restore()
    cv.restore()
    # braço da frente
    ex, ey = _membro(cv, -25, -58, braco_e, 17, 3, 9, 7.5, 41, PEDRA); hx, hy = _membro(cv, ex, ey, braco_e + cot_e, 14, 2, 7.5, 8.5, 45, PEDRA); pedra(cv, hx, hy, 11.5, 10.5, 48, PEDRA)
    if teia > 0.01:
        rede(cv, -2, -48, 40, 26, teia)
    if tonto > 0.5 and not bebe:
        for i in range(5):                            # estrelinhas em volta da cabeça
            a = t * 4 + i * math.tau / 5; estrela(cv, -3 + math.cos(a) * 20, -101 + math.sin(a) * 4.5, 3.2, "#FFD34F", a)
    cv.restore()


def _olho_bebe(cv, ox, oy, sx, t, olho, triste, feliz, choro):
    ox += sx * 0.9; pisca = (t + 0.7) % 3.1 < 0.13
    cv.drawOval(skia.Rect.MakeXYWH(ox + sx * 3.4 - 2.6, oy + 5.4, 5.2, 2.8), P_fill("#F08FA6", 170))
    if pisca or feliz > 0.7:
        q = skia.Path(); q.moveTo(ox - 4.4, oy + 1); q.quadTo(ox, oy - 5, ox + 4.4, oy + 1); cv.drawPath(q, P_line(1.7))
    else:
        e = ellipse_path(ox, oy, 5.3, 5.9); cv.drawPath(e, P_line(1.7)); cv.drawPath(e, P_fill("#FFFDF5"))
        px, py = ox + olho[0] * 1.5, oy + olho[1] * 1.6 + 0.4
        cv.drawCircle(px, py, 3.9, P_fill("#321A38")); cv.drawCircle(px, py + 0.8, 2.6, P_fill("#C9772B")); cv.drawCircle(px - 1.2, py - 1.5, 1.35, P_fill("#FFFFFF")); cv.drawCircle(px + 1.4, py + 1.4, 0.7, P_fill("#FFFFFF"))
    if triste > 0.3:
        cv.drawLine(ox - sx * 3.6, oy - 9.4, ox + sx * 3.6, oy - 6.8, P_line(1.5))
    if choro > 0.05:
        for i in range(2):
            d = (t * 0.8 + i * 0.5 + (0.25 if sx > 0 else 0)) % 1; y = oy + 5 + d * 17; q = skia.Path(); r = 1.7 * min(1, d * 5) * min(1, (1 - d) * 4 + 0.3)
            q.moveTo(ox + sx * 2, y - 2.6 * r); q.cubicTo(ox + sx * 2 + r * 1.5, y, ox + sx * 2 + r, y + r, ox + sx * 2, y + r); q.cubicTo(ox + sx * 2 - r, y + r, ox + sx * 2 - r * 1.5, y, ox + sx * 2, y - 2.6 * r)
            cv.drawPath(q, P_line(0.8, "#3E8FD0")); cv.drawPath(q, P_fill("#8FD6FA"))


def rede(cv, x, y, rx, ry, k=1.0, cor="#FFFFFF", esp=1.0):
    """teia grudada: raios e anéis; k de 0 a 1 abre a teia"""
    n = 10
    for larg, c2 in ((esp * 2.6, "#8FA3C8"), (esp * 1.5, cor)):
        for i in range(n):
            a = i * math.tau / n + 0.2; cv.drawLine(x, y, x + math.cos(a) * rx * k, y + math.sin(a) * ry * k, P_line(larg, c2))
        for j in (0.3, 0.58, 0.85):
            q = skia.Path()
            for i in range(n + 1):
                a = i * math.tau / n + 0.2; b = a - math.pi / n; px, py = x + math.cos(a) * rx * j * k, y + math.sin(a) * ry * j * k
                q.moveTo(px, py) if i == 0 else q.quadTo(x + math.cos(b) * rx * j * k * 0.8, y + math.sin(b) * ry * j * k * 0.8, px, py)
            cv.drawPath(q, P_line(larg * 0.85, c2))


class MonstroVivo:
    """o monstro (ou o filhote) como personagem: anda, fala, sente dor e obedece às mesmas ordens dos outros atores"""
    PADRAO = dict(braco_e=-22.0, cot_e=-40.0, braco_d=24.0, cot_d=20.0, inclina=0.0, boca=0.0, tonto=0.0, olho_x=-0.6, olho_y=0.4, vira=1.0, facing=-1.0, visible=1.0, rach=0.0, teia=0.0, triste=0.0, feliz=0.0, choro=0.0, lift=0.0, squash=1.0, rot=0.0)

    def __init__(self, c, x, alt, z=0.6, nome="monstro", bebe=False, **p):
        from anim import Animated
        self.c, self.S, self.alt, self.z, self.kname, self.bebe = c, c.S, alt, z, nome, bebe
        self.a = Animated(x=c.x(x), y=c.fl + 0.1 * c.u, **{**self.PADRAO, **p}); self.tracks = self.a.tracks; self.socos = []; self.tremeu = []
        c.S.items.append(self)

    def get(self, n, t):
        return self.a.get(n, t) if n in self.tracks else 0.0

    def pose(self, t, dur=0.3, ease="io", **v):
        if "gaze_x" in v:
            v["olho_x"] = v.pop("gaze_x") * -self.get("vira", t)
        if "gaze_y" in v:
            v["olho_y"] = v.pop("gaze_y")
        return self.a.key(t, dur, ease, **{k: q for k, q in v.items() if k in self.tracks})

    def look(self, t, gx=0.0, gy=0.0, **k):
        self.pose(t, 0.15, gaze_x=gx, gaze_y=gy)

    def face(self, t, nome, dur=0.2, **k):
        self.pose(t, dur, triste=1.0 if nome in ("sad", "worried", "scared") else 0.0, feliz=1.0 if nome == "joy" else 0.5 if nome in ("happy", "grin", "smug") else 0.0)

    def arms(self, t, nome, dur=0.3, *a, **k):
        P = {"cheer": (-150, 10, 150, -10), "panic": (-140, -20, 140, 20), "offer": (-60, -20, 24, 20), "point": (-85, 0, 24, 20), "shrug": (-50, -70, 50, 70), "fists": (-30, -110, 40, 100)}.get(nome, (-22, -40, 24, 20))
        self.pose(t, dur, braco_e=P[0], cot_e=P[1], braco_d=P[2], cot_d=P[3])

    def turn(self, t, lado, dur=0.2):
        self.pose(t, dur, vira=-1.0 if lado > 0 else 1.0)

    def walk(self, t, x, speed=1.2, face=True, passos=True):
        d = abs(x - self.get("x", t)) / (speed * self.c.u)
        self.a.key(t, d, "lin", x=x)
        if passos and not self.bebe:
            i = 0.42
            while i < d + 0.2:
                self.S.sfx(t + i, "boom", 0.24); self.c.tremor(t + i, 0.22, 0.045); i += 0.42
        return t + d

    def jump(self, t, h=0.2, **k):
        px = h * self.c.u; self.a.key(t, 0.2, "out", lift=px); self.a.key(t + 0.2, 0.2, "in", lift=0.0)

    def ruge(self, t, dur=0.95, vol=0.4):
        self.pose(t, dur * 0.3, "out", braco_e=-115, cot_e=-70, braco_d=130, cot_d=40, boca=1.0, inclina=-3); self.pose(t + dur, 0.3, braco_e=-22, cot_e=-40, braco_d=24, cot_d=20, boca=0.0, inclina=0)
        self.tremeu.append((t, t + dur)); self.S.sfx(t, "rugido", vol); self.c.tremor(t + 0.05, dur * 0.9, 0.03)

    def boca_xy(self, t):
        """ponto da boca, em pixels do cenário"""
        p = self.a.snapshot(t); k = self.alt * self.c.u / 100
        return p["x"] - 8 * k * p["vira"], p["y"] - p["lift"] - 73 * k

    def mao_xy(self, t, lado="e"):
        p = self.a.snapshot(t); k = self.alt * self.c.u / 100; x, y, b, q = (-25, -58, p["braco_e"], p["cot_e"]) if lado == "e" else (24, -59, p["braco_d"], p["cot_d"])
        a = math.radians(b); x += math.sin(a) * 17; y += math.cos(a) * 17; a = math.radians(b + q); x += math.sin(a) * 14; y += math.cos(a) * 14
        return p["x"] + x * k * p["vira"], p["y"] - p["lift"] + y * k

    def draw(self, cv, t):
        p = self.a.snapshot(t)
        if p["visible"] < 0.5:
            return
        c, k = self.c, self.alt * self.c.u / 100
        v = abs(self.a.get("x", t + 0.02) - self.a.get("x", t - 0.02)) / 0.04 / c.u; passo = p["x"] / (k * 11) if v > 0.08 else 0.0
        dor = max([math.exp(-6.5 * (t - s)) for s in self.socos if t >= s] or [0]); n = sum(t >= s for s in self.socos); rug = any(a < t < b for a, b in self.tremeu); fala = 0.0
        for ln in self.S.lines:
            if ln["who"] == self.kname and ln["t0"] <= t < ln["t1"]:
                op, _ = ln["line"].envelope(); i = int((t - ln["t0"]) * 100); fala = float(op[i]) if 0 <= i < len(op) else 0.0
        ton = p["tonto"] > 0.5; w = math.sin(t * 5) * 5 if ton else 0
        x = p["x"] + (dor * 0.3 * c.u + (math.sin(t * 60) * 0.02 * c.u if rug else 0)) * p["vira"]
        if self.bebe and p["choro"] > 0.3:
            x += math.sin(t * 31) * 0.006 * c.u
        cv.save(); cv.translate(x, p["y"] - p["lift"]); cv.rotate(p["rot"]); cv.scale(1 / math.sqrt(p["squash"]), p["squash"])
        monstro(cv, 0, 0, k, t, passo, braco_e=p["braco_e"] + 5 * math.sin(t * 2) + 40 * dor * (1 if n % 2 else -1), cot_e=p["cot_e"], braco_d=p["braco_d"] + 14 * dor + w, cot_d=p["cot_d"], inclina=p["inclina"] + 9 * dor + w,
                boca=max(p["boca"], fala * (0.8 if self.bebe else 0.95), 0.4 if ton else 0), dor=0 if ton else dor, tonto=p["tonto"], rach=min(9, max(n, p["rach"])), olho=(p["olho_x"], p["olho_y"]), vira=p["vira"], bebe=self.bebe, triste=p["triste"], feliz=p["feliz"], choro=p["choro"], sombra=p["lift"] < 0.4 * c.u, teia=p["teia"])
        cv.restore()


def estrela(cv, x, y, r, cor, rot=0.0):
    q = skia.Path()
    for i in range(10):
        a = rot + i * math.pi / 5; k = r if i % 2 == 0 else r * 0.48
        (q.lineTo if i else q.moveTo)(x + math.cos(a) * k, y + math.sin(a) * k)
    q.close(); cv.drawPath(q, P_line(r * 0.42)); cv.drawPath(q, P_fill(cor))
