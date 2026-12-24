"""EP06 · base: objetos na mão, saco, curativo, lareira, neve na janela e cenas no trenó."""
import math
import skia
from rig import P_fill, P_line, OUT, INN, filled, rrect_path, ellipse_path
from seqs.ep4_base import Noite, abre_planos
from natal import neve, lua, saco, presente, brilho, laco, Treno, M

LARX, LARD = -1.75, 0.92      # centro e profundidade das lareiras


class Natal(Noite):
    def __init__(self, sid, set_name, title, k=1.0, ceu=False):
        super().__init__(sid, set_name, 8, title, k, ceu=ceu)

    def roteiro(self, nome, elenco, geral, clima="alegre", pula=0, ate=None):
        from seqs.ep6_roteiro import FALAS
        self._falas, self.el, self.geral, self.clima, self._ni, self._corte = iter(FALAS[nome][pula:ate]), {q.kname: q for q in elenco}, geral, clima, 0, -9.0
        return self

    def fecha_cena(self, pad=0.3, fade=0.0, abre=True):
        resto = list(self._falas)
        assert not resto, f"{self.S.sid}: faltou {resto}"
        S = self.fim(pad, fade)
        if abre:
            S.abre = abre_planos(S, self.st.ppm, [getattr(a, "kname", "") for a in S.items if hasattr(a, "rig") and getattr(a, "kname", "") not in ("tiao do canto", "pernas")], lim=1.9)
            self._fora_do_quadro(S)
        return S

    def _fora_do_quadro(self, S):
        """quem só aparece pela metade na borda, durante o plano inteiro, fica fora daquele plano"""
        cortes = sorted(set(S.cuts)) + [S.duration]
        for a in S.items:
            if not hasattr(a, "rig") or getattr(a, "kname", "") in ("tiao do canto", "pernas"):
                continue
            h = {"noel": 0.62, "duende": 0.5, "duenda": 0.5}.get(a.kname, 0.40) * self.u; some = []
            for t0, t1 in zip(cortes, cortes[1:]):
                meio = 0; inteiro = False
                for i in range(1, max(2, int((t1 - t0) * 10))):
                    t = t0 + i * 0.1
                    if "visible" in a.tracks and a.get("visible", t) < 0.5:
                        continue
                    cx, _, w = S.camera_at(t); x = a.get("x", t); l, r = cx - w / 2, cx + w / 2
                    if l < x < r and l < x + 0.6 * h and x - 0.6 * h < r and min(x + h, r) - max(x - h, l) > 1.6 * h:
                        inteiro = True; break
                    meio += x + h > l and x - h < r
                if meio > 2 and not inteiro:
                    some.append((t0, t1))
            for t0, t1 in some:
                antes = a.get("visible", max(0, t0 - 0.02)) if "visible" in a.tracks else 1.0
                a.pose(t0 if t0 > 0 else -1, 0, visible=0.0); a.pose(t1, 0, visible=antes if antes > 0.5 else 1.0)

    def tiao(self, x, facing=1, z=1.4, cara="happy", **p):
        return self.ator("tiao", x, facing, z, cara=cara, pencil=0.0, **p)

    # ---------------------------------------------------------------- objetos
    def na_mao(self, a, desenho, t0=-1.0, t1=1e9, lado="r", dx=0.0, dy=0.0, z=None, k=1.0):
        """desenho(cv, t) em unidades do Tião, preso na mão (lado '2' = entre as duas mãos)"""
        u = self.u

        def draw(cv, t):
            if not t0 <= t < t1:
                return
            p = self.S._actor_pose(a, t)
            if p.get("visible", 1) < 0.5:
                return
            if lado == "2":
                l, r = a.rig.hand_world(p, "l"), a.rig.hand_world(p, "r"); x, y = (l[0] + r[0]) / 2, (l[1] + r[1]) / 2
            else:
                x, y = a.rig.hand_world(p, lado)
            f = 1 if p["facing"] >= 0 else -1; e = min(1.0, (t - t0) / 0.2) if t0 > 0 else 1.0; s = M * u * k * max(e, 0.02)
            cv.save(); cv.translate(x + dx * u * f, y + dy * u); cv.scale(s, s); desenho(cv, t); cv.restore()
        self.S.custom(draw, z=(a.z + 0.03) if z is None else z)

    def no_chao(self, desenho, x, t0=-1.0, t1=1e9, z=0.9, k=1.0, alt=0.0):
        u = self.u

        def draw(cv, t):
            if t0 <= t < t1:
                e = min(1.0, (t - t0) / 0.2) if t0 > 0 else 1.0; s = M * u * k * max(e, 0.02)
                cv.save(); cv.translate(self.x(x), self.fl - alt * u); cv.scale(s, s); desenho(cv, t); cv.restore()
        self.S.custom(draw, z=z)

    def curativo(self, N, t0=-1.0):
        """faixa com cruzinha no pé machucado"""
        def faixa(cv, t):
            if t < t0:
                return
            P = self.S._actor_pose(N, t); A = N.rig.leg_points(P, "r")[2]; q = N.rig.matrices(P)[0].mapXY(*A); m = 0.017 * self.u; f = 1 if P["facing"] >= 0 else -1
            cv.save(); cv.translate(q.x(), q.y()); cv.scale(m * f, m)
            cv.drawLine(-1, -5, 9, -4, P_line(8.6)); cv.drawLine(-1, -5, 9, -4, P_line(5, "#FFFDF5"))
            cv.drawLine(2, -6.5, 3, -2.8, P_line(1.3, "#E2433C")); cv.drawLine(0.6, -4.4, 4.6, -4.8, P_line(1.3, "#E2433C")); cv.restore()
        self.S.custom(faixa, z=N.z + 0.01)

    def manca(self, N, t0, t1):
        """andar mancando"""
        i = 0
        while t0 < t1:
            N.pose(t0, 0.2, "sine", lean=7 if i % 2 else -3, lift=0.0 if i % 2 else 0.03 * self.u); t0 += 0.24; i += 1
        N.pose(t0, 0.2, lean=0, lift=0)

    # ---------------------------------------------------------------- casa
    def neve_na_janela(self, wx=0.35, w=0.72):
        k = self.st.ppm_at(1.55); x, y = self.st.at(wx, 1.66, 1.55); r = skia.Rect.MakeXYWH(x - w / 2 * k, y - 0.42 * k, w * k, 0.72 * k); self.vidro = r

        def draw(cv, t):
            cv.save(); cv.clipRect(r, doAntiAlias=True)
            for i in range(26):
                a = (i * 0.618) % 1; b = ((i * 0.381) % 1 + t * (0.13 + 0.05 * (i % 3))) % 1
                cv.drawCircle(r.left() + (a + 0.02 * math.sin(t * 1.5 + i)) * r.width(), r.top() + b * r.height(), (0.008 + 0.004 * (i % 3)) * k, P_fill("#FFFFFF", 235))
            cv.restore()
        self.S.custom(draw, z=-5)

    def treno_na_janela(self, t0, dur=2.6):
        """o trenó passando lá longe, pela janela"""
        r = self.vidro
        Treno(self, lambda t: (r.left() - 0.45 * r.width() + (t - t0) / dur * 1.9 * r.width(), r.centerY() + (0.05 - 0.22 * math.sin((t - t0) / dur * 3.1)) * r.height(), -7), gente=(("noel", 0.1),), z=-4, scale=0.11)
        it = self.S.items[-1]; d0 = it.fn

        def draw(cv, t):
            if t0 <= t < t0 + dur:
                cv.save(); cv.clipRect(r, doAntiAlias=True); d0(cv, t); cv.restore()
        it.fn = draw

    def fuligem(self, t0, x, y, r=0.8, z=1.1):
        from seqs.ep6_previa import _fuligem
        _fuligem(self, t0, x, y, r)
        self.S.items[-1].z = z

    def boca(self):
        """ponto da boca da lareira e o tamanho das pessoas lá no fundo"""
        return (*self.st.at(LARX, 0, LARD), self.st.ppm_at(LARD) / self.u)

    def sai_da_lareira(self, T, t, x):
        """cai na lareira com fuligem e vem para a frente"""
        px, py, k = self.boca(); s0 = T.get("scale", t)
        T.pose(-1, 0, visible=0.0); T.pose(t, 0, visible=1.0, x=px, y=py, scale=s0 * k * 0.72, squash=0.7)
        self.S.sfx(t - 0.05, "fof", 0.7); self.S.sfx(t + 0.02, "thud", 0.35); self.fuligem(t, px, py - 0.35 * self.u, 0.55, z=T.z + 0.1)
        T.pose(t + 0.05, 0.3, "back", squash=1.0)
        T.pose(t + 0.55, 0.45, "io", y=self.fl, scale=s0); return T.walk(t + 0.55, self.x(x), 1.5)

    # ---------------------------------------------------------------- mesinha do biscoito
    def mesinha(self, x, z=0.7, biscoitos=5, some=(), leite_some=1e9):
        """banquinho com o prato de biscoito e o leite; some: instantes em que um biscoito é comido"""
        def d(cv, t):
            for sx in (-15, 15):
                cv.drawLine(sx, -32, sx * 1.15, 0, P_line(8)); cv.drawLine(sx, -32, sx * 1.15, 0, P_line(4, "#8A5230"))
            filled(cv, rrect_path(-23, -39, 23, -32, 3), "#B9763F", 1)
            filled(cv, ellipse_path(-6, -40, 14, 3.4), "#FBF8F3", 1, outline=OUT - 0.8, band=False)
            n = biscoitos - sum(t >= q for q in some)
            for i in range(n):
                bx, by = ((-13, -43), (-5, -43), (2, -43), (-9, -48.5), (-1, -48.5))[i]
                biscoito(cv, bx, by, 5)
            if t < leite_some:
                filled(cv, rrect_path(12, -53, 20, -39, 2), "#FFFFFF", 1, outline=OUT - 0.8, band=False)
        self.no_chao(d, x, z=z)

    def leva(self, a, t0, x, cheio=0.0, z=0.95):
        pass


def biscoito(cv, x, y, r=5):
    filled(cv, ellipse_path(x, y, r, r * 0.92), "#D9994F", 1, outline=INN + 0.6, band=False)
    for dx, dy in ((-0.4, -0.2), (0.35, -0.35), (0.05, 0.4), (0.5, 0.25)):
        cv.drawCircle(x + dx * r, y + dy * r, r * 0.17, P_fill("#6B3A22"))


def caixa(w=21, h=17, cor="#3E7FD0", fita="#FFC94A"):
    return lambda cv, t: presente(cv, 0, 0, w, h, cor, fita)


def radio(cv, t):
    """rádio antigo de madeira"""
    filled(cv, rrect_path(-19, -25, 19, 0, 6), "#A8622F", 1)
    cv.drawCircle(-7.5, -12.5, 8, P_fill("#F2DDB0")); cv.drawCircle(-7.5, -12.5, 8, P_line(INN))
    for i in range(-2, 3):
        cv.drawLine(-13, -12.5 + i * 2.6, -2, -12.5 + i * 2.6, P_line(1.1, "#A8622F"))
    r = skia.Rect.MakeLTRB(3.5, -20, 15.5, -13); cv.drawRect(r, P_fill("#FFE9A8")); cv.drawRect(r, P_line(INN)); cv.drawLine(8, -19, 8, -14, P_line(1.2, "#E2433C"))
    for x in (6, 13):
        cv.drawCircle(x, -6.5, 2.6, P_fill("#FFC94A")); cv.drawCircle(x, -6.5, 2.6, P_line(INN))


def notas(c, ponto, t0, t1):
    """notinhas saindo do rádio"""
    def draw(cv, t):
        if not t0 <= t < t1:
            return
        x, y = ponto(t); u = c.u
        for i in range(4):
            d = ((t - t0) * 0.55 + i / 4) % 1; X = x + (0.15 + 0.35 * d + 0.06 * math.sin(d * 9 + i)) * u; Y = y - (0.25 + 0.75 * d) * u; a = int(255 * math.sin(math.pi * d)); q = 0.045 * u; cor = ("#FFC94A", "#FF8F7D", "#8FE0D6", "#FFF6DC")[i]
            for L, cc in ((0.05 * u, "#321A38"), (0.022 * u, cor)):
                cv.drawLine(X + q, Y, X + q, Y - 3.4 * q, P_line(L, cc, a=a)); cv.drawLine(X + q, Y - 3.4 * q, X + 2.4 * q, Y - 2.7 * q, P_line(L, cc, a=a))
            cv.drawOval(skia.Rect.MakeXYWH(X - 1.25 * q, Y - 0.9 * q, 2.5 * q, 1.8 * q), P_fill("#321A38", a)); cv.drawOval(skia.Rect.MakeXYWH(X - 0.95 * q, Y - 0.62 * q, 1.9 * q, 1.24 * q), P_fill(cor, a))
    c.S.custom(draw, z=1.9)


def sininho(cv, giro=0.0):
    """sininho dourado com laço; pendurado pelo alto"""
    cv.save(); cv.rotate(giro)
    cv.drawCircle(math.sin(math.radians(-giro)) * 3, 20.5, 3.4, P_fill("#8A5230")); cv.drawCircle(math.sin(math.radians(-giro)) * 3, 20.5, 3.4, P_line(INN + 0.4))
    q = skia.Path(); q.moveTo(-3, 2); q.cubicTo(-10, 5, -7, 14, -12.5, 18.5); q.lineTo(12.5, 18.5); q.cubicTo(7, 14, 10, 5, 3, 2); q.close()
    filled(cv, q, "#FFC94A", 1); cv.drawLine(-5, 8, -6.5, 14, P_line(1.8, "#FFF3C0"))
    laco(cv, 0, 2, 0.72, "#E2433C"); cv.restore()


class Ceu(Natal):
    """o trenó voando; a câmera fica com ele e a cidade passa lá embaixo"""

    def __init__(self, sid, title, k=1.0, gente=(("noel", 0.42), ("tiao", -0.36)), escondido=False, nuvem=1.0, vento=-420, x0=-1.25, renas=2):
        super().__init__(sid, "ceu_neve", title, k, ceu=True)
        S, u = self.S, self.u; S.keep_feet = False; self.solavancos = []
        lua(self, -1.9, 3.55, 0.42)

        def nuvens(cv, t):
            for x, z, r, v in ((3.5, 2.7, 0.32, 1.5), (7.5, 3.6, 0.4, 1.9), (0.5, 3.9, 0.28, 1.2)):
                X = self.x((x - v * nuvem * t + 7) % 14 - 7); Y = self.fl - z * u
                for dx, q in ((-0.9, 0.7), (0, 1.0), (0.95, 0.75), (0.4, 0.8)):
                    cv.drawOval(skia.Rect.MakeXYWH(X + (dx - q) * r * u, Y - q * r * u * 0.7, 2 * q * r * u, 1.4 * q * r * u), P_fill("#C9D3F5", 215))
        S.custom(nuvens, z=-30)

        def onde(t):
            dy = g = 0.0
            for t0, d, alt, gi in self.solavancos:
                if t0 < t < t0 + d:
                    q = math.sin(math.pi * (t - t0) / d); dy += alt * q; g += gi * math.sin(2 * math.pi * (t - t0) / d) if alt == 0 else gi * q
            return self.x(x0 + 0.12 * math.sin(t * 0.9)), self.fl - (0.78 + 0.11 * math.sin(t * 2.4) + dy) * u, -4 + 3.5 * math.sin(t * 2.4 + 1.2) + g
        self.R = Treno(self, onde, gente=gente, z=1.0, scale=0.95, renas=renas); self.N = self.R.g.get("noel"); self.T = self.R.g.get("tiao")
        if self.N:
            self.N.face(-1, "happy"); self.N.pose(-1, 0, rs=62, re=30, ls=30, le=60, hand_r="fist")
        if self.T:
            self.T.pose(-1, 0, gorro=1.0, rs=30, re=30, ls=-10, le=10); self.T.face(-1, "happy")
        neve(S, 150, vento, 4)

    def plano(self, t, xm=0.2, larg=6.9, alt=1.95, ate=None, zoom=0.96):
        """corte livre; ate: instante em que o plano termina (a câmera chega perto devagar)"""
        t = max(0.0, t); self.S.cut(t, self.x(xm), self.fl - alt * self.u, larg * self.u)
        if ate and ate - t > 1:
            self.S.move(t + 0.05, ate - t - 0.15, self.x(xm), self.fl - alt * self.u, larg * zoom * self.u, ease="lin")
