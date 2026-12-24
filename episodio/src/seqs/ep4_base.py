"""EP04 · base: céu da virada com estrelas e fogos atrás das casas, bichos e roupas brancas."""
import math, random
import skia
from rig import C, P_fill, P_line, SPECS
from bichos import Bicho
from seqs.ep2_base import Cena

CORES = ("#FFD34F", "#FF6F7D", "#6FE3D2", "#B59CFF", "#FF9F5A", "#8FD3FF")
CEUS = {"noite": (("#131741", "#2A2F72", "#5A4C98"), None),
        "tarde": (("#5B6BB5", "#F08A78", "#FFD08A"), (1.32, 1.14, 1.0)),
        "anoitecer": (("#2B2F78", "#8A5AA8", "#F09A7A"), (1.12, 1.02, 1.05)),
        "dia": (("#3FA9F0", "#8FD6FA", "#E6F7FF"), (1.0, 1.0, 1.0)),
        "manha": (("#5DB9F2", "#A8DDFA", "#FFF0CE"), (1.55, 1.5, 1.25))}
CLIMA = {  # (pergunta, exclamação, normal) para gente e para bicho
    "alegre": (("happy", "grin", "happy"), ("surpreso", "alegre", "feliz")),
    "serio": (("worried", "worried", "sad"), ("surpreso", "surpreso", "triste")),
    "medo": (("scared", "shock", "worried"), ("medo", "medo", "medo")),
    "terno": (("happy", "happy", "happy"), ("feliz", "feliz", "triste"))}
GESTOS = ("offer", "point_up", "shrug", "fists", "offer", "think")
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
            topo, ganho = CEUS.get(ceu, CEUS["noite"])
            r = random.Random(3)
            est = [(r.uniform(0, st.W), r.uniform(0, st.H * 0.62), r.uniform(1.2, 3.6), r.uniform(0, 6)) for _ in range(150 if ganho is None else 0)]
            grad = skia.Paint(Shader=skia.GradientShader.MakeLinear([skia.Point(0, 0), skia.Point(0, st.H * 0.8)],
                                                                    [C(q) for q in topo], [0, 0.55, 1]))

            filtro = None
            if ganho:
                g = [v for i, k in enumerate(ganho) for v in ([0] * i + [k] + [0] * (4 - i))]
                filtro = skia.Paint(ColorFilter=skia.ColorFilters.Matrix(g + [0, 0, 0, 1, 0]))

            def fundo(c, t):
                c.drawRect(skia.Rect.MakeWH(st.W, st.H), grad)
                for x, y, q, f in est:
                    c.drawCircle(x, y, q, P_fill("#FFF8E0", int(150 + 90 * math.sin(t * 2 + f))))
                self._fogos(c, t)
                c.drawImage(st.image(None), 0, 0, _LIN(), filtro)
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

    # ------------------------------------------------ falas do roteiro
    def roteiro(self, nome, elenco, geral, clima="alegre"):
        """elenco: atores e bichos em cena; geral: (centro, largura) do plano aberto"""
        from seqs.ep4_roteiro import FALAS
        self._falas, self.el, self.geral, self.clima, self._ni, self._corte = iter(FALAS[nome]), {q.kname: q for q in elenco}, geral, clima, 0, -9.0
        return self

    def metro(self, q, t):
        return (q.get("x", t) - self.st.x(0)) / self.u

    def diz(self, cam="auto", gesto="auto", cara=None, gap=0.12, larg=None, reage=True):
        """a próxima fala do roteiro, com gesto, expressão, olhares e plano de quem fala"""
        who, txt = next(self._falas)
        q = self.el.get(who); self._ni += 1
        a, b = self.S.say(who, txt, gap=gap)
        if cam == "auto" and a - self._corte > 2.6:
            if q is None:
                self.cam(self.geral[0], self.geral[1], t=max(0, a - 0.12), zoom=0.93); self._corte = a
            elif self._ni % 3 or q.kname != getattr(self, "_ult", None):
                bicho = isinstance(q, Bicho)
                self.cam(self.metro(q, a), larg or (3.0 if bicho else 3.9), t=max(0, a - 0.12), zoom=0.95); self._corte = a
        elif isinstance(cam, tuple):
            self.cam(cam[0], cam[1], t=max(0, a - 0.12), zoom=0.94); self._corte = a
        if q is None:
            return a, b
        self._ult = q.kname
        i = 0 if txt.endswith("?") else 1 if "!" in txt else 2
        bicho = isinstance(q, Bicho)
        q.face(a, cara or CLIMA[self.clima][bicho][i])
        if bicho:
            if self.clima == "alegre" and i == 1:
                q.pula(a, 0.08, 0.3)
            q.pose(a, 0.3, head_rot=(-5, 4, 0)[self._ni % 3]); q.pose(b, 0.3, head_rot=0)
        elif gesto and b - a > 0.8:
            g = GESTOS[self._ni % 6] if gesto == "auto" else gesto
            q.arms(a + 0.1, g, 0.3); q.arms(max(a + 0.8, b - 0.15), "relax", 0.35)
        if reage:
            xq = q.get("x", a)
            for o in self.el.values():
                if o is not q:
                    d = 1 if xq > o.get("x", a) else -1
                    f = 1 if o.get("facing", a) > 0 else -1
                    o.pose(a + 0.15, 0.2, gaze_x=0.75 * d * f, gaze_y=0.0)
        return a, b

    def fecha_cena(self, pad=0.3, fade=0.0):
        resto = list(self._falas)
        assert not resto, f"{self.S.sid}: faltou {resto}"
        S = self.fim(pad, fade); S.abre = abre_planos(S, self.st.ppm)
        return S

    # ------------------------------------------------ peças do episódio
    def ondas(self, T, t, dur=0.9, cor="#FFD34F"):
        """som chegando nas orelhas"""
        def draw(c, tt):
            d = (tt - t) / dur
            if 0 <= d < 1:
                hx, hy = T.rig.head_world(self.S._actor_pose(T, tt)); hy -= 0.2 * self.u
                for sx in (-1, 1):
                    for i in range(3):
                        k = 1 - (d + i / 3) % 1
                        R = (0.3 + 0.55 * k) * self.u
                        c.drawArc(skia.Rect.MakeXYWH(hx - R, hy - R, 2 * R, 2 * R), -24 if sx > 0 else 156, 48, False, P_line(0.022 * self.u, cor, a=int(230 * (1 - k) * math.sin(math.pi * d))))
        self.S.custom(draw, z=T.z + 0.02)

    def balao(self, t0, t1, fn, x=1660, y=330, r=210, cor="#2B2F66"):
        """círculo na tela mostrando de onde vem o som; fn(canvas, t) desenha com a origem no centro"""
        def draw(c, t):
            if not t0 <= t < t1:
                return
            k = 1 - math.exp(-10 * (t - t0)) * math.cos(14 * (t - t0)) if t < t1 - 0.15 else (t1 - t) / 0.15
            c.save(); c.translate(x, y); c.scale(k, k)
            q = skia.Path(); q.addCircle(0, 0, r)
            c.drawPath(q, P_line(34, "#FFFFFF")); c.drawPath(q, P_line(16)); c.drawPath(q, P_fill(cor))
            c.save(); c.clipPath(q, doAntiAlias=True); fn(c, t); c.restore(); c.restore()
        self.S.custom(draw, screen=True)

    def tremor(self, t, dur=0.5, amp=0.03):
        """a câmera balança com o estouro"""
        w = self.S.cam
        for i in range(int(dur / 0.06)):
            a = amp * self.u * (1 - i * 0.06 / dur)
            w.key(t + i * 0.06, 0.05, "lin", cx=w.get("cx", t) + (a if i % 2 else -a))
        w.key(t + dur, 0.06, "lin", cx=w.get("cx", t))

    def clarear(self, t, cor="#FFE2A0", forca=90, dur=0.7):
        def draw(c, tt):
            d = tt - t
            if 0 <= d < dur:
                c.drawRect(skia.Rect.MakeWH(self.st.W, self.st.H), _mais(cor, forca * math.exp(-5 * d)))
        self.S.custom(draw, z=69)

    def lanterna(self, q, t0=0.0, cor="#FFC94A", lado="r"):
        """lanterna de papel acesa na mão de alguém"""
        u = self.u

        def draw(c, t):
            if t < t0:
                return
            p = self.S._actor_pose(q, t); x, y = q.rig.hand_world(p, lado); y += 0.05 * u
            a = min(1, (t - t0) / 0.6)
            luz(c, x, y + 0.13 * u, 0.62 * u, cor, 120 * a)
            _lampiao(c, x, y, 0.17 * u, cor, math.sin(t * 2.2 + x) * 5)
        self.S.custom(draw, z=q.z + 0.03)

    def lanternas_no_ceu(self, t0, n=16):
        r = random.Random(8); u = self.u
        L = [(self.x(r.uniform(-4.4, 4.4)), r.uniform(0, 3.2), r.uniform(0.32, 0.5), r.uniform(0.09, 0.16), CORES[i % 6], r.uniform(0, 6)) for i in range(n)]

        def draw(c, t):
            for x, d, v, k, cor, f in L:
                tt = t - t0 - d
                if tt > 0:
                    y = self.fl - (1.5 + v * tt) * u; xx = x + math.sin(tt * 0.8 + f) * 0.12 * u
                    luz(c, xx, y, k * 3.4 * u, cor, 110 * min(1, tt)); _lampiao(c, xx, y - k * u, k * u, cor, math.sin(tt + f) * 6, min(1, tt * 2))
        self.S.custom(draw, z=-40)

    def dentro_casinha(self, t0=-1.0, t1=1e9, cara="medo", **p):
        """o Joãozinho encolhido dentro da casinha (recortado na porta)"""
        u = self.u; ox, oy = self.st.at(2.15, 0.02, 1.55); kk = self.st.ppm_at(1.55) / u
        D = self.bicho("joaozinho", 0, -1, 0.4, cara, y=oy - 0.02 * u, scale=0.86 * kk,
                       **{**dict(abaixa=1.0, rabo=-1.0, orelha=-1.0, treme=1.0, visible=0.0), **p})
        D.sombra = False
        D.pose(-2, 0, x=ox + 0.16 * u); D.pose(t0, 0, visible=1.0); D.pose(t1, 0, visible=0.0)
        x0, y0 = self.st.at(2.15 - 0.325, 0.72, 1.55); x1, y1 = self.st.at(2.15 + 0.325, 0.0, 1.55); des = D.draw

        def draw(c, t):
            c.save(); c.clipRect(skia.Rect.MakeLTRB(x0, y0, x1, y1 + 3), doAntiAlias=True); des(c, t); c.restore()
        D.draw = draw
        return D

    def no_telhado(self, cara="deboche", **p):
        x, y = self.st.at(2.18, 1.36, 1.1)
        G = self.bicho("sardinha", 0, -1, 0.5, cara, y=y, scale=0.95, **p); G.sombra = False
        G.pose(-2, 0, x=x)
        return G

    def noite_na_foto(self, forca=0.86, luzes=(), cor="#4A55B8"):
        """escurece um cenário de dia e acende as luzes"""
        self.luz(cor, z=-20, chaves=((0, forca),))       # só o cenário: os personagens continuam coloridos
        self.luz("#A9AEE8", z=40, chaves=((0, 0.2),))
        u = self.u

        def draw(c, t):
            for xm, zm, d, r in luzes:
                x, y = self.st.at(xm, zm, d); luz(c, x, y, r * u, "#FFD98A", 150 + 8 * math.sin(t * 3 + xm))
        self.S.custom(draw, z=-19)


def luz(c, x, y, r, cor, a):
    c.drawCircle(x, y, r, skia.Paint(AntiAlias=True, BlendMode=skia.BlendMode.kPlus, Shader=skia.GradientShader.MakeRadial(
        skia.Point(x, y), r, [C(cor, int(a)), C(cor, int(a * 0.35)), C(cor, 0)], [0, 0.35, 1])))


def _lampiao(c, x, y, k, cor, rot=0.0, alfa=1.0):
    """lanterna de papel pendurada em (x, y); k: altura em pixels"""
    c.save(); c.translate(x, y); c.rotate(rot)
    c.drawLine(0, 0, 0, k * 0.3, P_line(k * 0.08, a=int(255 * alfa)))
    q = skia.Path(); q.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-k * 0.55, k * 0.28, k * 0.55, k * 1.5), k * 0.42, k * 0.42))
    c.drawPath(q, P_line(k * 0.16, a=int(255 * alfa))); c.drawPath(q, P_fill(cor, int(255 * alfa)))
    c.drawOval(skia.Rect.MakeLTRB(-k * 0.3, k * 0.55, k * 0.3, k * 1.25), P_fill("#FFF8DC", int(220 * alfa)))
    for s in (0.28, 1.5):
        c.drawLine(-k * 0.28, k * s, k * 0.28, k * s, P_line(k * 0.14, a=int(255 * alfa)))
    c.restore()


def abre_planos(S, k, quem=("joaozinho", "bia"), lim=1.5):
    """Joãozinho e Bia nunca ficam cortados na borda: em cada plano, a câmera abre (até 1,5x) ou desliza o mínimo para caberem inteiros."""
    alvos = [a for a in S.items if getattr(a, "kname", "") in quem]
    cortes = sorted(set(S.cuts)) + [S.duration]; saida = []
    for t0, t1 in zip(cortes, cortes[1:]):
        ts = [t0 + 0.05 + i * 0.1 for i in range(int((t1 - t0) * 10))]; pede = []; ruim = 0
        for t in ts:
            cx, _, w = S.camera_at(t); l, r = cx - w / 2, cx + w / 2; L, R = l, r
            if w < 2.2 * k:                       # close de emoção: fica como está
                continue
            for a in alvos:
                if "visible" in getattr(a, "tracks", {}) and a.get("visible", t) < 0.5:
                    continue
                x = a.get("x", t); m = max({"joaozinho": 0.62, "noel": 0.78, "duende": 0.62, "duenda": 0.62}.get(a.kname, 0.42), 0.66 if "gorro" in getattr(a, "tracks", {}) and a.get("gorro", t) > 0.5 else 0) * k
                if abs(a.get("x", t + 0.1) - a.get("x", max(0, t - 0.1))) > 2 or x + m < l + 0.12 * k or x - m > r - 0.12 * k:
                    continue                      # andando, ou fora do quadro
                L, R = min(L, x - m), max(R, x + m)
            ruim += (L < l - 0.03 * k) or (R > r + 0.03 * k); pede.append((cx, w, L, R))
        if ruim < 4:
            continue
        dx = sum((L + R) / 2 - cx for cx, w, L, R in pede) / len(pede)
        f = max(2 * max(cx + dx - L, R - cx - dx) / w for cx, w, L, R in pede)
        if f <= lim:
            saida.append((t0, t1, dx, max(1.0, f)))
    return saida
