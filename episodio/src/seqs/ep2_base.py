"""EP02 · base das cenas: câmera em metros, poses no chão, espelho com o Roberto, luz e troca da casa."""
import math
import skia
from scene import Seq, Actor, SetInfo, W, H
from rig import SPECS, P_fill, P_line, C, _dir

ESP = 1.58          # centro do espelho (metros, no plano do palco)
ESP_D = 0.6         # profundidade do espelho
ALT = {"senta": dict(lt=88, lk=4, rt=88, rk=4), "joelhos": dict(lt=84, lk=84, rt=4, rk=92),
       "encolhe": dict(lt=142, lk=134, rt=136, rk=128), "pe": dict(lt=0, lk=0, rt=0, rk=0)}


class Cena:
    """Açúcar em volta de Seq: posições em metros e câmera que sempre se aproxima devagar."""

    def __init__(self, sid, set_name, ch, title, k=1.0):
        S = self.S = Seq(sid, set_name, ch, title, k=k)
        S.nitido = True
        self.st, self.u, self.fl = S.set, S.set.ppm, S.set.floor_y
        self._cam = None

    # tempo
    @property
    def t(self):
        return self.S.t

    @t.setter
    def t(self, v):
        self.S.t = v

    def x(self, m):
        return self.st.x(m)

    # câmera: plano centrado em xm, com larg metros de largura; o plano anterior termina aqui
    def cam(self, xm, larg, zoom=0.94, t=None, dx=0.0):
        t = max(0.0, self.S.t - 0.12) if t is None else t
        self._fecha(t)
        cx, cy = self._pos(xm, larg)
        self.S.cut(t, cx, cy, larg * self.u)
        self._cam = (t, xm, larg, zoom, dx)

    def _pos(self, xm, larg):
        u = self.u
        return self.x(xm), self.fl + 0.17 * u - larg * u * 9 / 32

    def _fecha(self, t):
        if self._cam:
            t0, xm, larg, z, dx = self._cam
            ini = t0 + 0.6 if t0 > 0.05 else 0.03
            if t - ini > 0.6:
                cx, cy = self._pos(xm + dx, larg * z)
                self.S.move(ini, t - ini - 0.2, cx, cy, larg * z * self.u, ease="lin")

    def fala(self, who, text, gap=0.0):
        return self.S.say(who, text, gap=gap)

    def n(self, text, gap=0.05):
        return self.S.say("narrador", text, gap=gap)

    def espera(self, d):
        self.S.t += d
        return self.S.t

    def fim(self, pad=0.3, fade=0.0):
        self._fecha(self.S.t + pad)
        self.S.end(pad)
        self.S.fade_out = fade
        return self.S

    # elenco
    def ator(self, key, x, facing=1, z=1.0, voz=None, cara="neutral", **pose):
        a = self.S.actor(key, x=self.x(x), facing=facing, **pose)
        a.z = z
        if voz:
            a.kname = voz
        a.face(-1, cara, 0.01)
        return a

    def baixa(self, a, t, modo, dur=0.5):
        """senta no chão, ajoelha, encolhe ou volta a ficar de pé"""
        v = dict(ALT[modo])
        a.pose(t, dur, "io", y=self.fl + self.desce(a.rig.key, modo), **v)
        return t + dur

    def desce(self, key, modo):
        s, v = SPECS[key], ALT[modo]
        if modo == "pe":
            return 0.0
        pe = max(s["leg"][0] * _dir(v[k + "t"])[1] + s["leg"][1] * _dir(v[k + "t"] - v[k + "k"])[1] for k in "lr")
        if modo == "joelhos":
            pe = s["leg"][0] + s["leg_w"] / 2
            quadril = pe
        else:
            quadril = max(pe + 2.4, s["leg_w"] / 2 + 4)
        return (-s["hip_y"] - quadril) * s["height_m"] / 100 * self.u

    def assento(self, key, alt):
        """y para sentar com o quadril a 'alt' metros do chão"""
        s = SPECS[key]
        return self.fl + (-s["hip_y"] * s["height_m"] / 100 - alt) * self.u

    def sentado(self, key, xm, facing, z, **kw):
        """alguém sentado num banquinho: quadril no assento e os pés no chão"""
        s, inc = SPECS[key], 14          # coxa um pouco inclinada para a frente
        m = s["height_m"] / 100
        alt = (s["leg"][0] * math.sin(math.radians(inc)) + s["leg"][1] - s["hip_y"] - sum(s["leg"])) * m
        h = alt - (s["leg_w"] / 2 + 1.2) * m
        self.S.prop("banco", self.x(xm - 0.03 * facing), self.fl + 0.02 * self.u, z=z - 0.02, w=0.5, h=h + 0.02)
        return self.ator(key, xm, facing, z, y=self.assento(key, alt), legs="sit",
                         lt=-inc, lk=-inc, rt=-inc, rk=-inc, **kw)

    def anda(self, a, t, xm, speed=1.0, face=True):
        return a.walk(t, self.x(xm), speed=speed, face=face)

    def susto(self, a, t, dur=0.15):
        a.pose(t, dur, "out", ls=-128, le=-20, rs=138, re=18)

    def treme(self, a, t0, t1, amp=2.5):
        x, i = a.get("x", t0), 0
        while t0 < t1:
            a.pose(t0, 0.05, "lin", x=x + (amp if i % 2 else -amp))
            t0 += 0.06
            i += 1
        a.pose(t0, 0.05, "lin", x=x)

    def desenho(self, novo=0.0, rot=None):
        px, py = self.st.at(0.45, 1.8, 1.5)
        return self.S.prop("family_drawing", px, py, rot=(-7 if not novo else 0) if rot is None else rot, z=-1, depth=1.5, novo=novo)

    # espelho
    def espelho(self, cara="annoyed", vazio=False, **pose):
        """espelho de corpo inteiro; devolve o ator que está preso nele"""
        S, u = self.S, self.u
        k = self.st.ppm_at(ESP_D)
        px, py = self.x(ESP), self.st.at(0, 0, ESP_D)[1]
        w, h = 0.8 * k, 1.86 * k
        a = Actor(S, "roberto", x=px + 0.02 * k, y=py - 0.1 * k, facing=-1, scale=0.84 * k / u, **pose)
        a.kname = "roberto"
        a.face(0, cara, 0.01)
        fora = skia.Path(); fora.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(px - w / 2, py - h, px + w / 2, py), w * 0.3, w * 0.3))
        b = 0.055 * k
        dentro = skia.Path(); dentro.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(px - w / 2 + b, py - h + b, px + w / 2 - b, py - b), w * 0.25, w * 0.25))
        a.clareia = 1e9 if self.st.name == "casa_antes" else -1.0   # quando a casa clareia, o vidro clareia junto

        def draw(c, t):
            escuro = t < a.clareia
            for sx in (-1, 1):
                c.drawLine(px + sx * w * 0.38, py - b, px + sx * w * 0.44, py + 0.05 * k, P_line(0.07 * k))
            c.drawPath(fora, P_fill("#8A5630" if escuro else "#C98A3E"))
            c.drawPath(fora, P_line(2.6 * u / 100))
            c.save(); c.clipPath(dentro, doAntiAlias=True)
            c.drawColor(C("#3C4A66" if escuro else "#A9CCDC"))
            c.drawRect(skia.Rect.MakeLTRB(px - w, py - 0.2 * k, px + w, py), P_fill("#4A3A44" if escuro else "#C99B78"))
            if not vazio:
                a.rig.draw(c, S._actor_pose(a, t))
            v = C("#8FC4E8", 46)
            c.drawColor(v)
            for dx, l in ((-0.24, 0.07), (-0.1, 0.03)):
                q = skia.Path(); x0 = px + dx * k
                q.moveTo(x0 + 0.5 * k, py - h); q.lineTo(x0 + (0.5 + l) * k, py - h); q.lineTo(x0 + (l - 0.25) * k, py); q.lineTo(x0 - 0.25 * k, py); q.close()
                c.drawPath(q, P_fill("#FFFFFF", 34))
            c.restore()
            c.drawPath(dentro, P_line(1.8 * u / 100))
        S.custom(draw, z=-0.3)
        return a

    # luz do dia: tinge o cenário e os personagens
    def luz(self, cor, z=50, chaves=((0, 1.0),)):
        from anim import Track
        tr = Track(chaves[0][1])
        for t, v in chaves:
            tr.add(t, v, "io")
        st = self.st

        def draw(c, t):
            a = tr.at(t)
            if a > 0.01:
                p = P_fill(cor, int(255 * a)); p.setBlendMode(skia.BlendMode.kMultiply)
                c.drawRect(skia.Rect.MakeWH(st.W, st.H), p)
        self.S.custom(draw, z=z)
        return tr

    def troca_casa(self, t0, dur=1.0):
        """a casa escura vira a casa clara (fundo)"""
        st = self.st
        img = lambda: SetInfo("casa_depois").image(None)

        def draw(c, t):
            a = min(1.0, max(0.0, (t - t0) / dur))
            if a > 0:
                c.drawImage(img(), 0, 0, skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear), skia.Paint(Alphaf=a))
        self.S.custom(draw, z=-30)

    def clarao(self, t0, dur=1.2, cor="#FFF3C8"):
        def draw(c, t):
            d = t - t0
            if -0.35 < d < dur:
                a = (d + 0.35) / 0.35 if d < 0 else 1 - d / dur
                c.drawColor(C(cor, int(255 * a)))
        self.S.custom(draw, screen=True)
