"""EP07 · base: uniforme, voo, teias, prédios que quebram, poeira, carro, bola e nuvens."""
import math, random
import skia
from rig import P_fill, P_line, C, OUT, INN, filled, rrect_path, ellipse_path, aranha, HEROI
from anim import Track
from natal import M
from bichos import Bicho
from monstro import MonstroVivo, rocha, rede, estrela
from seqs.ep6_base import Natal
from seqs.ep4_base import Noite, CEUS
from seqs.ep7_previa import _lascas, _raios, _G

CEUS["ocaso"] = (CEUS["tarde"][0], (1.08, 1.0, 1.0))
PREDIOS = ((-10.2, 6.0, 3.6, 7.4, "#F2A65A"), (-6.4, 6.3, 3.3, 5.0, "#5FB7D4"), (-2.9, 6.0, 3.1, 8.2, "#E9796B"),
           (0.5, 6.4, 3.0, 4.2, "#FFD071"), (3.9, 6.0, 3.3, 7.0, "#7FC8A9"), (7.4, 6.3, 3.2, 5.4, "#B99BDD"))
SOLTOS = ("tiao do canto", "pernas", "monstro")


class Heroi(Natal):
    def __init__(self, sid, set_name, title, k=1.0, ceu=False):
        Noite.__init__(self, sid, set_name, 9, title, k, ceu=ceu)
        self.voando = []
        if set_name == "cidade_q":
            self.predios = {i: Predio(self, i) for i in range(1, 6)}
            self.S.custom(lambda cv, t: cv.drawImage(self.st.image("frente"), 0, 0, skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)), z=-45)

    def roteiro(self, nome, elenco, geral, clima="alegre", pula=0, ate=None):
        from seqs.ep7_roteiro import FALAS
        self._falas, self.el, self.geral, self.clima, self._ni, self._corte = iter(FALAS[nome][pula:ate]), {q.kname: q for q in elenco}, geral, clima, 0, -9.0
        return self

    def fecha_cena(self, pad=0.3, fade=0.0, abre=True):
        S = super().fecha_cena(pad, fade, abre)
        if not abre:                                      # quem só apareceria cortado na borda sai daquele plano
            self._fora_do_quadro(S)
        return S

    # ------------------------------------------------------------ elenco
    def tiao(self, x, facing=1, z=1.4, cara="happy", heroi=False, **p):
        T = self.ator("tiao", x, facing, z, cara=cara, pencil=0.0, **p)
        if heroi:
            T.pose(-1, 0, heroi=1.0, vento=0.35)
        return T

    def monstro(self, x, alt=5.0, z=0.6, **p):
        return MonstroVivo(self, x, alt, z, **p)

    def filhote(self, x, alt=1.55, z=1.2, **p):
        return MonstroVivo(self, x, alt, z, nome="pedrinha", bebe=True, **p)

    # ------------------------------------------------------------ câmera livre
    def plano(self, t, xm, zm, larg, ate=None, xm2=None, zm2=None, zoom=0.96, ease="lin"):
        """corte com centro em (xm, zm) metros; se 'ate', desliza devagar até lá"""
        t = max(0.0, t); self._fecha(t); self._cam = None; self._corte = t
        for tr in self.S.cam.tracks.values():             # o plano anterior termina aqui: nada dele vaza para este
            j = sum(q <= t for q in tr.t); tr.t, tr.v, tr.e = tr.t[:j], tr.v[:j], tr.e[:j]
        self.S.cut(t, self.x(xm), self.fl - zm * self.u, larg * self.u)
        if ate and ate - t > 0.6:
            self.S.move(t + 0.05, ate - t - 0.1, self.x(xm if xm2 is None else xm2), self.fl - (zm if zm2 is None else zm2) * self.u, larg * zoom * self.u, ease=ease)

    # ------------------------------------------------------------ voo
    def voa(self, a, t, dur, xm, zm, tilt=66, ease="sine", **p):
        a.pose(t, dur, ease, x=self.x(xm), y=self.fl - zm * self.u, tilt=tilt, **p); return t + dur

    def pose_voo(self, a, t, dur=0.2, lado=1):
        """braço da frente esticado, tipo flecha"""
        a.pose(t, dur, "out", ls=-20, le=0, rs=122, re=14, reach=1.25, lt=-6, lk=0, rt=8, rk=14, vento=0.9); a.pose(t, 0, hand_r="fist", hand_l="fist")

    def pousa(self, a, t, xm, dur=0.4, som=True):
        a.pose(t, dur, "in", x=self.x(xm), y=self.fl, tilt=0, lt=0, lk=0, rt=0, rk=0, reach=1.0); a.pose(t + dur, 0.08, "out", squash=0.82); a.pose(t + dur + 0.08, 0.25, "back", squash=1.0)
        a.arms(t + dur, "relax", 0.25); a.pose(t + dur + 0.1, 0.8, vento=0.3); a.pose(t + dur, 0, hand_r="open", hand_l="open")
        if som:
            self.S.sfx(t + dur, "thud", 0.35); self.poeira(t + dur, self.x(xm), self.fl, 0.5)
        return t + dur

    def flutua(self, a, t0, t1, zm, amp=0.09, passo=0.5):
        i = 0
        while t0 < t1:
            a.pose(t0, passo, "sine", y=self.fl - (zm + (amp if i % 2 else -amp)) * self.u); t0 += passo; i += 1

    def vento(self, t0=-1, t1=1e9, dirx=1, z=1.0, n=9, zmin=0.9, zmax=5.0):
        u = self.u

        def draw(cv, t):
            if t0 <= t < t1:
                for i in range(n):
                    q = (i * 0.37 + t * 1.7) % 1; y = self.fl - (zmin + (i * 0.73 % 1) * (zmax - zmin)) * u; x = self.x(dirx * (6.5 - 13 * q))
                    cv.drawLine(x, y, x + dirx * 0.9 * u, y, P_line(0.03 * u, "#FFFFFF", a=int(180 * math.sin(math.pi * q))))
        self.S.custom(draw, z=z)

    def nuvens(self, v=0.35, z=-55, lista=((-4.6, 5.6, 0.5), (0.8, 6.6, 0.62), (5.4, 5.9, 0.46)), vai=16):
        """nuvens de desenho passando devagar"""
        u = self.u

        def draw(cv, t):
            for x, zz, r in lista:
                X = self.x((x + v * t + vai / 2) % vai - vai / 2); Y = self.fl - zz * u
                for cor, d in (("#CFE6F7", 0.12), ("#FFFFFF", 0)):
                    for dx, q in ((-1.15, 0.6), (-0.35, 0.95), (0.5, 0.85), (1.2, 0.55)):
                        cv.drawOval(skia.Rect.MakeXYWH(X + (dx - q) * r * u, Y + (d - q * 0.8) * r * u, 2 * q * r * u, 1.45 * q * r * u), P_fill(cor))
        self.S.custom(draw, z=z)

    # ------------------------------------------------------------ teia
    def teia(self, a, t0, t1, alvo, lado="r", splash=0.0, z=None, som=True):
        """fio de teia da mão até 'alvo' (ponto em pixels ou função do tempo); splash: raio da teia grudada, em metros"""
        u = self.u; fn = alvo if callable(alvo) else (lambda t: alvo); D = 0.16

        def draw(cv, t):
            if not t0 <= t < t1 + 0.25:
                return
            x, y = a.rig.hand_world(self.S._actor_pose(a, t), lado); bx, by = fn(t); q = min(1, (t - t0) / D); al = int(255 * (1 if t < t1 else max(0, 1 - (t - t1) / 0.25)))
            bx, by = x + (bx - x) * q, y + (by - y) * q; dx, dy = bx - x, by - y; L = math.hypot(dx, dy) + 1; nx, ny = -dy / L, dx / L; amp = 0.16 * u * math.exp(-6 * (t - t0))
            for larg, cor in ((0.062 * u, "#6F83B5"), (0.036 * u, "#FFFFFF")):
                for s in (-1, 1):
                    p = skia.Path(); p.moveTo(x, y)
                    for i in range(1, 17):
                        k = i / 16; w = s * (amp + 0.018 * u) * math.sin(k * math.pi * 5 + t * 30 * (t - t0 < 0.5)) * math.sin(math.pi * k); p.lineTo(x + dx * k + nx * w, y + dy * k + ny * w)
                    cv.drawPath(p, P_line(larg, cor, a=al))
            if splash and q >= 1:
                e = min(1, (t - t0 - D) / 0.14); r = splash * u; cv.saveLayerAlpha(None, al); rede(cv, bx, by, r, r * 0.9, e, esp=0.022 * u); cv.restore()
        self.S.custom(draw, z=(a.z + 0.05) if z is None else z)
        if som:
            self.S.sfx(t0, "zip", 0.45); self.S.sfx(t0 + D, "slap" if splash else "pop", 0.25)

    def grudado(self, t0, t1, alvo, rx, ry, z=2.0):
        """teia enrolada em cima de alguém"""
        fn = alvo if callable(alvo) else (lambda t: alvo); u = self.u

        def draw(cv, t):
            if t0 <= t < t1:
                x, y = fn(t); rede(cv, x, y, rx * u, ry * u, min(1, (t - t0) / 0.15), esp=0.024 * u)
        self.S.custom(draw, z=z)

    # ------------------------------------------------------------ efeitos
    def poeira(self, t0, x, y, r=1.0, n=9, dur=1.1, cor="#E9E1EE", z=1.6, seed=1):
        u = self.u; rn = random.Random(seed + int(t0 * 10)); P = [(rn.uniform(-1, 1), rn.uniform(0.0, 0.7), rn.uniform(0.25, 0.5), rn.uniform(0, 0.15)) for _ in range(n)]

        def draw(cv, t):
            d = (t - t0) / dur
            if 0 <= d < 1:
                for dx, dy, q, at in P:
                    e = max(0.0, d - at) / (1 - at); k = 1 - (1 - e) ** 3; R = q * r * u * (0.35 + 0.75 * k); a = int(225 * (1 - e) ** 0.8)
                    if e > 0:
                        cv.drawCircle(x + dx * r * u * (0.3 + 0.9 * k), y - dy * r * u * k - R * 0.5, R, P_fill(cor, a))
        self.S.custom(draw, z=z)

    def estrelinhas(self, a, t0, t1):
        """estrelas girando em volta da cabeça"""
        def draw(cv, t):
            if t0 <= t < t1:
                x, y = a.rig.head_world(self.S._actor_pose(a, t)); R = a.rig.head_radius_px(a.snapshot(t))
                for i in range(5):
                    q = t * 3 + i * math.tau / 5; estrela(cv, x + math.cos(q) * R * 1.35, y - R * 0.95 + math.sin(q) * R * 0.3, R * 0.24, "#FFD34F", t * 3 + i)
        self.S.custom(draw, z=a.z + 0.06)

    def exclama(self, a, t0, dur=0.9, txt="!"):
        """balãozinho de susto em cima da cabeça"""
        from scene import FONT
        f = skia.Font(FONT, 0.5 * self.u); f.setEmbolden(True)

        def draw(cv, t):
            d = t - t0
            if 0 <= d < dur:
                x, y = a.rig.head_world(self.S._actor_pose(a, t)); R = a.rig.head_radius_px(a.snapshot(t)); k = (1 - math.exp(-14 * d) * math.cos(18 * d)) * min(1, (dur - d) / 0.12)
                cv.save(); cv.translate(x + R * 1.1, y - R * 1.35); cv.scale(k, k); w = f.measureText(txt)
                cv.drawString(txt, -w / 2, 0, f, P_line(0.1 * self.u)); cv.drawString(txt, -w / 2, 0, f, P_fill("#FFC42E")); cv.restore()
        self.S.custom(draw, z=3)

    # ------------------------------------------------------------ objetos
    def bola(self, chaves, z=1.0, r=0.17, t1=1e9):
        """bola colorida; chaves: [(t, xm, zm)]"""
        u = self.u; X, Z = Track(chaves[0][1]), Track(chaves[0][2])
        for t, x, zz in chaves:
            X.add(t, x, "lin"); Z.add(t, zz, "lin")

        def onde(t):
            return self.x(X.at(t)), self.fl - Z.at(t) * u

        def draw(cv, t):
            if t < t1:
                x, y = onde(t); desenha_bola(cv, x, y, r * u, X.at(t) * 160)
        self.S.custom(draw, z=z); return onde


def desenha_bola(cv, x, y, R, giro=0.0):
    cv.save(); cv.translate(x, y); cv.rotate(giro); q = skia.Path(); q.addCircle(0, 0, R); cv.drawPath(q, P_line(R * 0.3)); cv.drawPath(q, P_fill("#FFFDF5"))
    cv.save(); cv.clipPath(q, doAntiAlias=True)
    for i, cor in enumerate(("#E2433C", "#3E9BE8", "#FFC42E")):
        p = skia.Path(); p.moveTo(0, 0); p.arcTo(skia.Rect.MakeLTRB(-R * 1.2, -R * 1.2, R * 1.2, R * 1.2), i * 120, 60, False); p.close(); cv.drawPath(p, P_fill(cor))
    cv.restore(); cv.drawCircle(-R * 0.35, -R * 0.4, R * 0.2, P_fill("#FFFFFF", 170)); cv.drawCircle(0, 0, R * 0.16, P_fill("#FFFDF5")); cv.restore()


class Predio:
    """prédio da avenida, em camada própria: leva mordidas, treme e desaba atrás da calçada"""

    def __init__(self, c, i):
        self.c, self.i = c, i; self.x, self.y, self.w, self.h, self.cor = PREDIOS[i]; self.mordidas = []; self.queda = None; self.volta = None; self.caido = False; self.treme = []; self.incl = Track(0.0)
        self.k = c.st.ppm_at(self.y); self.px, self.chao = c.st.at(self.x, 0, self.y)
        c.S.custom(self.draw, z=-50 + i * 0.1)

    def ponto(self, dx, z):
        """ponto da fachada (dx metros do meio, z metros do chão) em pixels"""
        return self.px + dx * self.k, self.chao - z * self.k

    def morde(self, t, dx, z, r=0.8):
        self.mordidas.append((t, dx, z, r)); x, y = self.ponto(dx, z); _lascas(self.c, t, x, y, 3 + len(self.mordidas), 8); self.c.S.sfx(t, "crunch", 0.55); self.c.S.sfx(t, "tok", 0.3); self.c.tremor(t, 0.25, 0.04)

    def desaba(self, t, som=0.4):
        self.queda = t; c = self.c; c.S.sfx(t, "desaba", som); c.tremor(t + 0.1, 0.9, 0.05)
        for j in range(4):
            c.poeira(t + 0.15 + j * 0.22, self.px + (j % 2 - 0.5) * 0.6 * self.k, self.chao, 1.3, 9, 1.5, z=-40, seed=self.i * 7 + j)

    def draw(self, cv, t):
        q = 0.0
        if self.caido:
            q = 1.0
        elif self.queda is not None and t > self.queda:
            q = min(1, (t - self.queda) / 1.15) ** 1.7
        if self.volta is not None:
            q = 1 - min(1, max(0, (t - self.volta) / 0.55)); q = q * q
        if q >= 1:
            return
        tr = sum(math.sin(t * 70) * 0.03 * self.k for a, b in self.treme if a < t < b) + (math.sin(t * 80) * 0.05 * self.k if 0 < q < 1 and self.volta is None else 0)
        cv.save(); cv.clipRect(skia.Rect.MakeLTRB(0, -4000, self.c.st.W, self.chao + 3))
        cv.translate(self.px + tr, self.chao + q * (self.h + 2.2) * self.k); cv.rotate(self.incl.at(t) + 7 * q * (1 if self.i % 2 else -1)); cv.translate(-self.px, -self.chao)
        furos = [m for m in self.mordidas if t >= m[0]]
        for n, (_, dx, z, r) in enumerate(furos):
            cv.clipPath(self._furo(n, dx, z, r), skia.ClipOp.kDifference, True)
        cv.drawImage(self.c.st.image(f"p{self.i}"), 0, 0, skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)); cv.restore()

    def _furo(self, n, dx, z, r):
        x, y = self.ponto(dx, z); p = skia.Path(); rn = random.Random(n + self.i * 5); m = 11
        for i in range(m):
            a = i * math.tau / m; R = r * self.k * rn.uniform(0.82, 1.15); (p.lineTo if i else p.moveTo)(x + math.cos(a) * R, y + math.sin(a) * R)
        p.close(); return p


def come(c, Mo, P, t, dx, z, r=0.8, lado="e"):
    """o monstro estica o braço, arranca um pedaço do prédio e mastiga. Devolve o fim."""
    b, q = ("braco_e", "cot_e") if lado == "e" else ("braco_d", "cot_d"); s = -1 if lado == "e" else 1
    x0, y0 = Mo.a.snapshot(t)[b], Mo.a.snapshot(t)[q]
    Mo.pose(t, 0.28, "io", **{b: s * 128, q: s * 6}, boca=0.3); g = t + 0.32; P.morde(g, dx, z, r)
    Mo.pose(g + 0.05, 0.32, "io", **{b: s * 62, q: -s * -100 if lado == "e" else -178}, boca=1.0); m = g + 0.42; ped = rocha(0, 0, 1, 1, 31 + int(t * 7))[0]; u = c.u
    if lado == "e":
        Mo.pose(g + 0.05, 0.32, "io", braco_e=-38, cot_e=172)

    def draw(cv, tt):
        if g <= tt < m + 0.1:
            x, y = Mo.mao_xy(tt, lado); k = 0.5 * u * (1 if tt < m - 0.06 else max(0.05, 1 - (tt - m + 0.06) / 0.16))
            cv.save(); cv.translate(x, y); cv.rotate(tt * 60); cv.scale(k, k); cv.drawPath(ped, P_line(0.13)); cv.drawPath(ped, P_fill(P.cor)); cv.drawRect(skia.Rect.MakeXYWH(-0.35, -0.35, 0.42, 0.5), P_fill("#D9F0FA")); cv.restore()
    c.S.custom(draw, z=Mo.z + 0.05)
    for i in range(3):
        Mo.pose(m + i * 0.2, 0.1, boca=0.05); Mo.pose(m + 0.1 + i * 0.2, 0.1, boca=0.45); c.S.sfx(m + i * 0.2, "crunch", 0.28)
    Mo.pose(m + 0.62, 0.1, boca=0.0); Mo.pose(m + 0.25, 0.3, **{b: x0, q: y0}); return m + 0.65


def carro(cv, cor="#3E9BE8", giro=0.0):
    """carrinho de lado, olhando para a direita, em unidades do Tião; chão em y=0"""
    p = skia.Path(); p.moveTo(-62, -14); p.lineTo(-62, -34); p.quadTo(-60, -42, -48, -43); p.lineTo(-38, -44); p.quadTo(-28, -68, -12, -69); p.lineTo(14, -69); p.quadTo(28, -68, 38, -46); p.quadTo(62, -43, 65, -32); p.lineTo(66, -14); p.close(); filled(cv, p, cor, 1)
    for a, b, d, e in ((-30, -46, -4, -62), (3, -46, 29, -62)):
        w = skia.Path(); w.moveTo(a, b); w.lineTo(d, b); w.lineTo(d, e); w.lineTo(a + (9 if a < 0 else 0), e) if a < 0 else (w.lineTo(18, e), w.lineTo(a, e)); w.close()
        cv.drawPath(w, P_line(3)); cv.drawPath(w, P_fill("#D9F0FA"))
    cv.drawLine(-1, -44, -1, -18, P_line(1.6)); cv.drawLine(6, -36, 13, -36, P_line(2.2)); cv.drawCircle(61, -30, 4.5, P_fill("#FFF3B0")); cv.drawCircle(61, -30, 4.5, P_line(1.6)); cv.drawRoundRect(skia.Rect.MakeLTRB(-66, -19, 70, -11), 4, 4, P_line(3)); cv.drawRoundRect(skia.Rect.MakeLTRB(-66, -19, 70, -11), 4, 4, P_fill("#E6E1EA"))
    for x in (-36, 37):
        cv.drawCircle(x, -12, 13, P_line(3)); cv.drawCircle(x, -12, 13, P_fill("#4B4763")); cv.drawCircle(x, -12, 6, P_fill("#E6E1EA"))
        for i in range(4):
            a = math.radians(giro + i * 90); cv.drawLine(x, -12, x + math.cos(a) * 6, -12 + math.sin(a) * 6, P_line(1.4))


def prato(cv, t):
    """pão de queijo na bandeja"""
    filled(cv, ellipse_path(0, -2, 21, 5), "#4F8FD0", 1, outline=OUT - 0.6, band=False)
    for x, y in ((-12, -7), (-4, -8), (5, -8), (12, -7), (-8, -14), (1, -15), (8, -14), (-2, -21)):
        filled(cv, ellipse_path(x, y, 5.6, 5), "#F5C45E", 1, outline=INN + 0.5, band=False); cv.drawCircle(x - 1.6, y - 1.8, 1.2, P_fill("#FFE9A8"))


def pao(cv, t):
    filled(cv, ellipse_path(0, -2, 7, 6), "#F5C45E", 1, outline=INN + 0.7, band=False); cv.drawCircle(-2, -4, 1.5, P_fill("#FFE9A8"))


def xicara(cv, t=0, quebra=0.0):
    filled(cv, rrect_path(-7, -13, 7, 0, 3), "#FBF8F3", 1, outline=OUT - 0.8); q = skia.Path(); q.addArc(skia.Rect.MakeLTRB(4, -11, 13, -3), -90, 180); cv.drawPath(q, P_line(3.6)); cv.drawPath(q, P_line(1.6, "#FBF8F3")); cv.drawCircle(-1, -6.5, 2.2, P_fill("#F08FA6"))


def panela(cv):
    """panela virada na cabeça"""
    filled(cv, rrect_path(-23, -24, 23, 2, 6), "#A9B4C9", 1); cv.drawRoundRect(skia.Rect.MakeLTRB(-26, -1, 26, 4), 2, 2, P_line(2.6)); cv.drawRoundRect(skia.Rect.MakeLTRB(-26, -1, 26, 4), 2, 2, P_fill("#D9E0EC"))
    for s in (-1, 1):
        cv.drawLine(s * 23, -11, s * 31, -11, P_line(6)); cv.drawLine(s * 23, -11, s * 31, -11, P_line(3, "#4B4763"))
