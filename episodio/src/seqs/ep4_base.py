"""EP04 · base: céu da virada com estrelas e fogos atrás das casas, bichos e roupas brancas."""
import math, random
import skia
from rig import C, P_fill
from bichos import Bicho
from seqs.ep2_base import Cena

CORES = ("#FFD34F", "#FF6F7D", "#6FE3D2", "#B59CFF", "#FF9F5A", "#8FD3FF")
_LIN = lambda: skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)


def _mais(cor, a):
    p = P_fill(cor, int(max(0, min(255, a)))); p.setBlendMode(skia.BlendMode.kPlus)
    return p


class Noite(Cena):
    """Cenário noturno. Ao ar livre (fundo recortado), o céu e os fogos ficam atrás das casas."""

    def __init__(self, sid, set_name, ch, title, k=1.0, ceu=True):
        super().__init__(sid, set_name, ch, title, k)
        self.fogos = []            # (instante, x, y, cor, raio), em pixels do cenário
        st = self.st
        if ceu:
            self.S.bg_layer = False
            r = random.Random(3)
            est = [(r.uniform(0, st.W), r.uniform(0, st.H * 0.62), r.uniform(1.2, 3.6), r.uniform(0, 6)) for _ in range(150)]
            grad = skia.Paint(Shader=skia.GradientShader.MakeLinear([skia.Point(0, 0), skia.Point(0, st.H * 0.8)],
                                                                    [C("#131741"), C("#2A2F72"), C("#5A4C98")], [0, 0.55, 1]))

            def fundo(c, t):
                c.drawRect(skia.Rect.MakeWH(st.W, st.H), grad)
                for x, y, q, f in est:
                    c.drawCircle(x, y, q, P_fill("#FFF8E0", int(150 + 90 * math.sin(t * 2 + f))))
                self._fogos(c, t)
                c.drawImage(st.image(None), 0, 0, _LIN())
            self.S.custom(fundo, z=-60)
        self.S.custom(self._luz, z=70)

    def bicho(self, quem, x, facing=1, z=1.0, cara="feliz", y=None, scale=1.0, **p):
        b = Bicho(self.S, quem, self.x(x), self.fl if y is None else y, facing, z, scale, **p)
        b.face(-1, cara, 0.01)
        self.S.items.append(b)
        return b

    def branco(self, *atores):
        """roupa branca de ano novo"""
        for a in atores:
            a.rig.s = dict(a.rig.s, top="#FBF8F3", bottom="#EFE7F2")

    def fogo(self, t, xm, zm, cor=None, raio=0.75, som="fogo1", vol=0.8):
        x, y = self.x(xm), self.fl - zm * self.u
        self.fogos.append((t, x, y, cor or CORES[len(self.fogos) % len(CORES)], raio * self.u))
        if som:
            self.S.sfx(t, som, vol)
        return t

    def _fogos(self, c, t):
        for i, (t0, x, y, cor, R) in enumerate(self.fogos):
            d = t - t0
            if -0.75 < d < 0:                       # subida
                u = 1 + d / 0.75; u = 1 - (1 - u) ** 2
                yb = y + (1 - u) * 1.9 * self.u
                for k in range(7):
                    c.drawCircle(x + math.sin(k * 1.3 + t * 30) * 2, yb + k * 11, 7 - k * 0.8, _mais("#FFE2A0", 230 - k * 30))
            if not 0 <= d < 2.0:
                continue
            r = random.Random(i * 7 + 1); a = (1 - d / 2.0) ** 1.3
            k = 1 - math.exp(-4.2 * d)
            c.drawCircle(x, y, R * 1.25, skia.Paint(AntiAlias=True, BlendMode=skia.BlendMode.kPlus, Shader=skia.GradientShader.MakeRadial(
                skia.Point(x, y), R * 1.25, [C(cor, int(150 * math.exp(-3 * d))), C(cor, 0)])))
            for n, rai, c2 in ((26, 1.0, cor), (15, 0.6, "#FFF6D8")):
                for j in range(n):
                    an = j * math.tau / n + i; q = rai * R * r.uniform(0.9, 1.05)
                    g = 0.16 * self.u * d * d
                    for m in range(5):
                        kk = 1 - math.exp(-4.2 * max(0, d - m * 0.045)); gg = g * (1 - m * 0.06)
                        c.drawCircle(x + math.cos(an) * q * kk, y + math.sin(an) * q * kk + gg, (8.5 - m * 1.2) * (0.6 + 0.4 * a), _mais(c2, 235 * a * (1 - m * 0.17)))

    def _luz(self, c, t):
        """clarão colorido que cada fogo joga na cena"""
        for t0, _, _, cor, _ in self.fogos:
            d = t - t0
            if 0 <= d < 0.7:
                c.drawRect(skia.Rect.MakeWH(self.st.W, self.st.H), _mais(cor, 46 * math.exp(-5 * d)))

    def janela(self, t, cor, xm=-2.75, zm=1.65, w=1.05, h=0.95, prof=1.5, som="fogo_longe1", vol=0.9):
        """fogo visto pela janela da sala"""
        x, y = self.st.at(xm, zm, prof); k = self.st.ppm_at(prof)
        vid = skia.Rect.MakeXYWH(x - w * k / 2, y - h * k / 2, w * k, h * k)
        fx, fy = x + random.Random(int(t * 100)).uniform(-0.2, 0.2) * k, y - 0.08 * k

        def draw(c, tt):
            d = tt - t
            if 0 <= d < 1.3:
                c.save(); c.clipRect(vid, doAntiAlias=True)
                c.drawRect(vid, _mais(cor, 130 * math.exp(-4 * d)))
                r = 0.36 * k * (1 - math.exp(-5 * d))
                for j in range(16):
                    a = j * math.tau / 16
                    c.drawCircle(fx + math.cos(a) * r, fy + math.sin(a) * r + 0.1 * k * d * d, 5, _mais("#FFF1C8", 240 * (1 - d / 1.3)))
                c.restore()
                c.drawRect(skia.Rect.MakeWH(self.st.W, self.st.H), _mais(cor, 40 * math.exp(-5 * d)))
        self.S.custom(draw, z=-5)
        self.S.sfx(t, som, vol)

    def perto(self, xm, zm, larg, t=None, zoom=0.94):
        """plano livre: centro em (xm, zm) metros"""
        t = max(0.0, self.S.t - 0.12) if t is None else t
        self._fecha(t); self._cam = None
        self.S.cut(t, self.x(xm), self.fl - zm * self.u, larg * self.u)
        return t
