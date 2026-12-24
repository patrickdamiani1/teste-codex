"""Prévia curta. EP07 · "E se você fosse um super-herói?" """
import math, random
import skia
from rig import P_fill, P_line, C, aranha, HEROI
from scene import FONT, W, H
from seqs.ep4_base import Noite
from seqs.inscreva import _botao, _faiscas, BW
from monstro import monstro, rocha, estrela, PEDRA
from rig import filled

NOMES = ("Lucas", "Maria", "Pedro", "Ana", "Davi", "Sofia", "Miguel", "Julia", "Enzo", "Laura", "Gabriel", "Bia", "Arthur", "Helena", "Theo", "Alice", "Heitor", "Clara", "Rafael", "Luiza", "Samuel", "Yasmin", "Caio", "Lívia")
TONS = ("#3E9BE8", "#F2766B", "#3FB8AC", "#F0A030", "#A678D8", "#5DB96A")
_G = lambda cv, x, y, r, cor, a: cv.drawCircle(x, y, r, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial(skia.Point(x, y), r, [C(cor, int(a)), C(cor, 0)])))


def _heroi(a, t=-1, vento=0.35):
    a.pose(t, 0, heroi=1.0, vento=vento, pencil=0.0)


def _voa(a, t, dur, x, y, tilt, ease="io", **p):
    a.pose(t, dur, ease, x=x, y=y, tilt=tilt, **p)


def _raios(cv, t, cx, cy, cor="#FFFFFF", a=40, n=14):
    for i in range(n):
        q = skia.Path(); b = i * math.tau / n + t * 0.35; q.moveTo(cx, cy)
        for d in (-0.1, 0.1):
            q.lineTo(cx + math.cos(b + d) * 9000, cy + math.sin(b + d) * 9000)
        q.close(); cv.drawPath(q, P_fill(cor, a))


def abertura(k=1.0):
    """1. o Super Tião voa pela cidade"""
    c = Noite("ep7p_1_voo", "cidade", 9, "Super Tião", k, ceu="dia"); S, u = c.S, c.u
    S.keep_feet = False
    a, b = c.fala("narr", "E se você fosse um super-herói?")
    D = b + 0.12; T = c.ator("tiao", -3.6, 1, 2, cara="joy", y=c.fl - 2.0 * u, scale=1.35, ls=-20, le=0, rs=122, re=14, reach=1.25, hand_r="fist", hand_l="fist", tilt=66, lt=-6, rt=8, rk=14)
    _heroi(T, vento=0.8); T.face(0.6, "grin")
    T.pose(0.0, D * 0.55, "sine", x=c.x(0.0), y=c.fl - 2.75 * u, tilt=70); T.pose(D * 0.55, D * 0.45, "sine", x=c.x(3.3), y=c.fl - 1.9 * u, tilt=78)

    def vento(cv, t):
        for i in range(9):
            q = ((i * 0.37 + t * 1.7) % 1); y = c.fl - (0.9 + (i * 0.73 % 1) * 4.2) * u; x = c.x(6.5 - 13 * q)
            cv.drawLine(x, y, x + 0.9 * u, y, P_line(0.035 * u, "#FFFFFF", a=int(190 * math.sin(math.pi * q))))
    S.custom(vento, z=1)
    S.cut(0, c.x(-1.0), c.fl - 2.2 * u, 9.2 * u); S.move(0.02, D, c.x(0.9), c.fl - 2.2 * u, 9.2 * u, ease="sine")
    S.sfx(0.05, "whoosh_up", 0.6); S.sfx(D - 0.5, "whoosh_down", 0.45)
    c.t = D; S.end(0.0); return S


def picada(k=1.0):
    """2. a aranha brilhante pica o dedo; ele vira o Super Tião"""
    c = Noite("ep7p_2_aranha", "parquinho", 9, "A picada", k, ceu=False); S, u = c.S, c.u
    X = 0.1; T = c.ator("tiao", X, 1, 1, cara="happy", pencil=0.0)
    T.pose(0.0, 0.35, "io", rs=74, re=26, hand_r="point"); T.look(0.1, gx=0.5, gy=-0.5); T.face(0.1, "surprised")
    PIC = 1.0
    xd, yd = T.rig.hand_world(S._actor_pose(T, 0.9), "r"); xd += 0.08 * u; yd -= 0.09 * u

    def bicho(cv, t):
        if t > PIC + 0.75:
            return
        d = min(1, t / 0.8); y = yd - (1 - (1 - (1 - d) ** 3)) * 1.7 * u
        if t > PIC + 0.12:
            y -= (t - PIC - 0.12) ** 2 * 6 * u
        x = xd + math.sin(t * 5) * 0.02 * u
        cv.drawLine(x, y - 6 * u, x, y, P_line(0.012 * u, "#FFFFFF", a=230))
        _G(cv, x, y, 0.36 * u, "#7CFF6B", 190)
        cv.save(); cv.translate(x, y); cv.rotate(180 + math.sin(t * 9) * 6); aranha(cv, 0, 0, 0.0165 * u, "#2B7A3A"); cv.restore()
        for sx in (-1, 1):                              # olhinhos
            cv.drawCircle(x + sx * 0.022 * u, y + 0.045 * u, 0.021 * u, P_fill("#FFFFFF")); cv.drawCircle(x + sx * 0.02 * u, y + 0.048 * u, 0.011 * u, P_fill("#321A38"))
    S.custom(bicho, z=1.3)
    S.custom(lambda cv, t: _faiscas(cv, xd, yd, t - PIC, 0.13 * u, 8, 3), z=1.4)
    c.t = PIC; S.sfx(PIC, "pop", 0.8)
    a, b = c.fala("tiao", "Ai! Essa aranha me mordeu!")
    T.face(PIC, "shock"); T.jump(PIC + 0.02, h=0.16); T.pose(PIC + 0.02, 0.12, "out", rs=120, re=40, hand_r="open", ls=-60, le=-20)
    T.pose(a + 0.75, 0.25, rs=40, re=95, ls=6, le=14); T.face(a + 0.75, "worried"); T.look(a + 0.75, gx=0.3, gy=0.5)
    V = b + 0.05; F = V + 0.62                           # rodopio e clarão
    T.pose(V, 0.2, "out", rs=14, re=14, ls=-6, le=12); T.face(V, "surprised")
    for i in range(4):
        T.pose(V + 0.08 + i * 0.13, 0.13, "lin", facing=(-1 if i % 2 == 0 else 1))
    _heroi(T, F, 0.9); T.pose(F + 0.05, 1.2, "io", vento=0.45)
    S.sfx(V, "whoosh_up", 0.7); S.sfx(F, "boom", 0.25); S.sfx(F + 0.03, "pop", 0.4)

    def poder(cv, t):
        y = c.fl - 0.72 * u; x = c.x(X)
        if V <= t:
            f = min(1, (t - V) / 0.5); _G(cv, x, y, (0.5 + 1.0 * f) * u, "#FFE27A", 210 * f)
            if t > F:
                cv.save(); cv.clipRect(skia.Rect.MakeWH(c.st.W, c.fl)); _raios(cv, t, x, y, "#FFF3B0", int(95 * min(1, (t - F) * 4))); cv.restore()
    S.custom(poder, z=0.5)

    def clarao(cv, t):
        x, y = c.x(X), c.fl - 0.72 * u
        if V <= t < F:
            for i in range(10):
                a0 = t * 16 + i * 2.4; yy = c.fl - (i / 9) * 1.5 * u; r = 0.62 * u
                cv.drawArc(skia.Rect.MakeXYWH(x - r, yy - r * 0.2, 2 * r, 0.4 * r), math.degrees(a0) % 360, 110, False, P_line(0.03 * u, "#FFF3B0" if i % 2 else "#FF6A5A", a=230))
        d = t - F
        if -0.12 < d < 0.4:
            cv.drawCircle(x, y, (0.3 + 3.2 * max(0, d + 0.12)) * u, P_fill("#FFFFFF", int(255 * min(1, max(0, 1 - d / 0.4)))))
        if 0 <= d < 0.9:
            for i in range(9):
                an = i * math.tau / 9; q = 1 - (1 - d / 0.9) ** 3; estrela(cv, x + math.cos(an) * q * 1.6 * u, y + math.sin(an) * q * 1.1 * u, 0.07 * u * (1 - d / 0.9) + 1, "#FFD34F", d * 5)
    S.custom(clarao, z=1.5)
    c.t = F + 0.08
    T.face(F, "grin"); T.look(F, gx=0, gy=0)
    a, b = c.fala("tiao", "Eu fiquei muito forte!")
    T.pose(F + 0.02, 0.2, "back", rs=112, re=6, ls=-112, le=-6, hand_r="fist", hand_l="fist", squash=1.0)
    for i in range(3):
        T.pose(a + 0.35 + i * 0.36, 0.14, "out", re=34, le=-34, squash=0.95); T.pose(a + 0.52 + i * 0.36, 0.16, re=6, le=-6, squash=1.02)
    c.cam(X + 0.1, 3.7, t=0, zoom=0.94); c.t = b + 0.12
    c._fecha(c.t); S.end(0.0); return S


class Monstro:
    """o monstro na cena, com os socos que ele leva"""

    def __init__(self, c, x, alt, z=0.6, chega=None):
        self.c, self.x, self.k, self.socos, self.chega, self.rugidos, self.fim = c, x, alt * c.u / 100, [], chega, [], 1e9
        c.S.custom(self.draw, z=z)

    def draw(self, cv, t):
        x, passo, y = self.x(t) if callable(self.x) else self.c.x(self.x), 0.0, self.c.fl + 0.12 * self.c.u
        if self.chega and t < self.chega:
            passo = t * math.pi / 0.42
        dor = max([math.exp(-6.5 * (t - s)) for s in self.socos if t >= s] or [0]); n = sum(t >= s for s in self.socos)
        rug = max([math.sin(math.pi * (t - a) / (b - a)) ** 0.5 for a, b in self.rugidos if a < t < b] or [0])
        ton = t > self.fim; w = math.sin(t * 5) * 5 if ton else 0
        monstro(cv, x + dor * 0.32 * self.c.u + (math.sin(t * 60) * 0.02 * self.c.u if rug else 0), y, self.k, t, passo,
                braco_e=(-22 + 6 * math.sin(t * 2)) - 95 * rug + 40 * dor * (1 if n % 2 else -1), cot_e=-40 - 30 * rug, braco_d=24 + 105 * rug + 14 * dor + w, cot_d=20 + 20 * rug,
                inclina=9 * dor + w - 3 * rug, boca=rug + (0.4 if ton else 0), dor=dor if not ton else 0, tonto=float(ton), rach=min(n, 9), olho=(-0.9, 0.7))


def _lascas(c, t0, x, y, seed, n=9):
    r = random.Random(seed); L = [(r.uniform(-3.4, 2.0), r.uniform(1.6, 4.6), r.uniform(0.05, 0.13), r.uniform(-500, 500), i) for i in range(n)]
    F = [rocha(0, 0, s, s, seed * 10 + i)[0] for _, _, s, _, i in L]

    def draw(cv, t):
        d = t - t0
        if 0 <= d < 0.9:
            for (vx, vy, s, w, i), f in zip(L, F):
                cv.save(); cv.translate(x + vx * d * c.u, y - (vy * d - 5.2 * d * d) * c.u); cv.rotate(w * d); cv.scale(c.u, c.u)
                cv.drawPath(f, P_line(0.045)); cv.drawPath(f, P_fill(PEDRA if i % 2 else "#A79FBE")); cv.restore()
        if 0 <= d < 0.22:                               # estouro do soco
            q = d / 0.22; q2 = skia.Path()
            for i in range(20):
                an = i * math.tau / 20 + seed; rr = (0.95 if i % 2 else 0.45) * (0.5 + 0.6 * q) * c.u; (q2.lineTo if i else q2.moveTo)(x + math.cos(an) * rr, y + math.sin(an) * rr)
            q2.close(); cv.drawPath(q2, P_line(0.07 * c.u)); cv.drawPath(q2, P_fill("#FFD34F")); cv.drawCircle(x, y, 0.32 * (1 - q) * c.u + 1, P_fill("#FFFFFF"))
    c.S.custom(draw, z=2.6)


def _inscritos(S, socos, entra=0.0, ult=None):
    """o botão que leva o clique a cada soco e a pilha de nomes que vão aparecendo (na tela)"""
    f = skia.Font(FONT, 42); f.setEmbolden(True); f2 = skia.Font(FONT, 38)
    X, Y, K = 330, 940, 1.35

    def draw(cv, t):
        d = t - entra
        if d < 0:
            return
        ja = [s for s in socos if t >= s]; q = t - ja[-1] if ja else 9
        k = K * (1 - math.exp(-9 * d) * math.cos(16 * d)) * (1 - 0.16 * math.exp(-9 * q) + 0.03 * math.sin(t * 6))
        cv.save(); cv.translate(X, Y); cv.scale(k, k); _botao(cv, q < 0.42, q); cv.restore()
        for i, s in enumerate(ja[-2:]):
            _faiscas(cv, X, Y, t - s, 170, 12, i)
        for j, s in enumerate(ja):                      # nomes: o mais novo embaixo, empurrando os outros para cima
            sobe = sum(1 - math.exp(-14 * (t - z)) for z in ja[j + 1:]); y = Y - 130 - sobe * 92
            if y < 40:
                continue
            e = t - s; pop = 1 - math.exp(-13 * e) * math.cos(18 * e); nome = NOMES[j % len(NOMES)]; al = min(1, (y - 40) / 110)
            txt = " se inscreveu!"; w1 = f.measureText(nome); w = w1 + f2.measureText(txt) + 118
            lay = al < 1
            if lay:
                cv.saveLayerAlpha(None, int(255 * al))
            cv.save(); cv.translate(70, y); cv.scale(pop, pop)
            r = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(0, -38, w, 38), 38, 38); p = skia.Path(); p.addRRect(r)
            cv.drawPath(p, P_line(9)); cv.drawPath(p, P_fill("#FFFFFF")); cv.drawCircle(38, 0, 29, P_fill(TONS[j % 6]))
            ini = nome[0]; cv.drawString(ini, 38 - f.measureText(ini) / 2, 15, f, P_fill("#FFFFFF"))
            cv.drawString(nome, 82, 14, f, P_fill("#321A38")); cv.drawString(txt, 82 + w1, 14, f2, P_fill("#6B5B78")); cv.restore()
            if lay:
                cv.restore()
    S.custom(draw, z=5, screen=True)


ALT = 5.0                                               # altura do monstro, em metros


def chegada(k=1.0):
    """3. o chão treme e chega o monstro de pedra"""
    c = Noite("ep7p_3_monstro", "cidade", 9, "O monstro", k, ceu="dia"); S, u = c.S, c.u
    S.keep_feet = False
    CH = 1.68
    M = Monstro(c, lambda t: c.x(6.6 - 4.2 * min(1, t / CH)), ALT, chega=CH)
    B = c.ator("bia", -3.35, 1, 1.2, cara="scared", scale=1.1); T = c.ator("tiao", -1.75, 1, 1.4, cara="determined", scale=1.25); _heroi(T, vento=0.3)
    T.look(0, gx=0.7, gy=-0.5); B.look(0, gx=0.7, gy=-0.6)
    B.pose(0, 0.2, ls=150, le=40, rs=60, re=80)
    S.cut(0, c.x(0.15), c.fl - 2.56 * u, 10.7 * u); S.move(0.05, 4.2, c.x(0.25), c.fl - 2.52 * u, 10.5 * u, ease="lin")
    c.tremor_n = 0
    for i in range(4):
        t = 0.42 * (i + 1) - 0.21; S.sfx(t, "boom", 0.24); c.tremor(t, 0.24, 0.05)
        for a in (B, T):
            a.jump(t, h=0.05, up=0.08, down=0.08)
    c.t = 0.5
    a, b = c.fala("bia", "Tião! Um monstro de pedra!"); B.face(a, "shock"); B.pose(a, 0.2, "out", rs=96, re=4, hand_r="point", ls=150, le=40)
    r0 = max(CH + 0.05, b - 0.15); M.rugidos.append((r0, r0 + 0.95)); S.sfx(r0, "rugido", 0.45); c.tremor(r0 + 0.05, 0.8, 0.035)
    B.face(r0, "scared"); B.pose(r0, 0.2, rs=205, re=-35, ls=150, le=40, hand_r="open"); T.pose(r0, 0.2, vento=0.9); T.face(r0, "grit")
    c.t = r0 + 0.8
    a, b = c.fala("tiao", "Deixa comigo!"); T.face(a, "determined"); T.arms(a, "fists", 0.2); T.pose(a, 0.4, vento=0.4)
    p = b - 0.15; T.pose(p, 0.16, "out", squash=0.82); T.pose(p + 0.18, 0.34, "in", squash=1.06, y=c.fl - 2.6 * u, x=c.x(-0.9), tilt=40, rs=95, re=0, ls=-20, le=0, vento=1.0); S.sfx(p + 0.16, "whoosh_up", 0.8)
    c.t = p + 0.5; S.end(0.0); return S


def socos(k=1.0):
    """4. a cada soco, alguém se inscreve"""
    c = Noite("ep7p_4_socos", "cidade", 9, "A cada soco", k, ceu="dia"); S, u = c.S, c.u
    S.keep_feet = False
    XM = 2.5; M = Monstro(c, XM, ALT); xi, yi = c.x(XM) - 1.32 * u, c.fl - 2.75 * u          # onde o soco pega
    XT = c.x(XM - 3.15); YT = c.fl - 1.95 * u
    T = c.ator("tiao", 0, 1, 2, cara="determined", scale=1.25, hand_r="fist", hand_l="fist"); T.pose(-1, 0, x=XT, y=YT, tilt=8, rs=60, re=70, ls=-20, le=80, lt=-8, rt=14, rk=40, lk=24); _heroi(T, vento=0.6)
    S.cut(0, c.x(0.45), c.fl - 2.62 * u, 10.7 * u)
    a, b = c.fala("tiao", "A cada soco que eu dou nele, você se inscreve!")
    for i in range(int((b + 0.3) / 0.5) + 1):              # flutua
        T.pose(i * 0.5, 0.5, "sine", y=YT + (0.1 if i % 2 else -0.06) * u)
    T.look(a + 1.2, gx=0, gy=0); T.face(a + 1.2, "grin"); T.pose(a + 1.2, 0.2, rs=60, re=96); T.look(b - 0.1, gx=0.7, gy=-0.1)
    M.rugidos.append((0.3, 1.1)); S.sfx(0.3, "rugido", 0.14)
    H_ = []

    def soco(t, forte=1.0, rec=0.2):
        """t: instante do golpe"""
        n = len(H_); yy = (0.35, -0.3, 0.05)[n % 3] * u if n else 0
        T.pose(t - 0.26, 0.13, "out", x=XT - 0.15 * u, y=YT - yy, tilt=-14, rs=-60, re=110, ls=50, le=60, lean=0); T.pose(t - 0.12, 0.12, "in", x=xi - 1.35 * u, y=YT - yy + 0.18 * u, tilt=26, rs=116, re=0, reach=1.25, ls=-30, le=60)
        T.pose(t + 0.07, rec, "out", x=XT, y=YT, tilt=8, rs=60, re=70, reach=1.0); T.face(t - 0.26, "grit"); T.face(t + 0.1, "shout" if n % 2 else "grin")
        H_.append(t); M.socos.append(t); _lascas(c, t, xi + 0.1 * u, yi - yy, n + 1, 9 if forte >= 1 else 6)
        S.sfx(t, "thud", 0.5); S.sfx(t, "boom", 0.16 * forte); S.sfx(t + 0.05, "pop", 0.5); S.sfx(t - 0.14, "whoosh_up", 0.3)
        c.tremor(t, 0.2, 0.06 * forte)
    c.t = b + 0.08
    for q in ("Toma!", "Mais um!", "E mais um!"):
        a, b2 = c.fala("tiao", q); soco(b2 - 0.02 if q == "Toma!" else b2, 1.0); c.t = b2 + 0.16
    t = c.t + 0.12
    for i in range(6):                                    # sequência rápida
        soco(t, 0.8 if i < 5 else 1.6, 0.1); t += 0.27
    M.fim = H_[-1] + 0.12
    _inscritos(S, H_, entra=1.35); S.sfx(1.35, "pop", 0.6)
    e = H_[-1] + 0.3; T.turn(e, -1); T.pose(e, 0.45, "io", x=c.x(XM - 2.6), y=c.fl - 1.75 * u, tilt=0, lean=0, rs=72, re=0, hand_r="point", ls=-40, le=-85, lt=-4, lk=10, rt=10, rk=24, vento=0.5); T.face(e, "joy"); T.look(e, gx=0, gy=0)
    c.t = e + 0.15; a, b = c.fala("tiao", "Agora só falta você!"); T.face(a, "grin")
    for i in range(3):
        T.pose(a + 0.1 + i * 0.4, 0.4, "sine", y=c.fl - (1.85 if i % 2 else 1.7) * u)

    def seta(cv, t):                                      # seta pulando em cima do botão
        d = t - a - 0.25
        if d > 0:
            y = 770 + 0 * d; k = 1 - math.exp(-9 * d); x = 690 + abs(math.sin(t * 7)) * 34; q = skia.Path()
            q.moveTo(x, 940); q.lineTo(x + 70, 885); q.lineTo(x + 70, 918); q.lineTo(x + 170 * k, 918); q.lineTo(x + 170 * k, 962); q.lineTo(x + 70, 962); q.lineTo(x + 70, 995); q.close()
            cv.drawPath(q, P_line(22, "#FFFFFF")); cv.drawPath(q, P_line(11)); cv.drawPath(q, P_fill("#FFC42E"))
    S.custom(seta, z=6, screen=True); S.sfx(a + 0.25, "pop", 0.5)
    c.t = b + 0.45; S.end(0.0); return S


CENAS = [abertura, picada, chegada, socos]
for _f in CENAS:
    globals()["build_" + _f.__name__] = _f
