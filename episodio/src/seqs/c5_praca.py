"""Capítulo 5 · "A estrela" (praça à noite): chegada, tudo volta junto, estilingue, estrela, final, créditos."""
import math, random
import skia
from scene import Seq, FONT, W, H
from rig import P_line, P_fill, C as COL
import props as PR
from seqs.c4_feira import TIP, TREE_K, STAR_OFF, AW, AW_UNDER, star_hook

K = TREE_K
AX, AY = TIP[0] - STAR_OFF[0] * K, TIP[1] - 70 - STAR_OFF[1] * K - 6
UNDER = AY + 70 * K
LIFT_END = -170.0      # quanto a árvore já subiu no fim da cena de chegada

# o que o Tião soltou no dia (chega voando pela porta aberta)
ARRIVALS = [("clock", {}), ("pillow", {}), ("shirt", {}), ("sock", {}), ("remote", {}),
            ("cushion", {"col": "#3FB8AC"}), ("sneaker", {}), ("trash_bag", {}), ("book", {"col": "#F08A78"}),
            ("teddy", {}), ("cushion", {"col": "#FFC94A"}), ("book", {"col": "#3FB8AC"}), ("sock", {}),
            ("cushion", {"col": "#F08A78"})]
ITEM_K = 0.62


def slot(i):
    """Posição final de cada objeto debaixo do toldo (duas fileiras, à esquerda da estrela)."""
    n1 = 8
    if i < n1:
        x = AX - 215 + i * 40
        y = UNDER + 22
    else:
        x = AX - 190 + (i - n1) * 46
        y = UNDER + 62
    return x, y


class Night:
    """Montagem comum da praça à noite: árvore (com deslocamento animável), ponta, toldo enganchado,
    estrela, céu estrelado e tinta noturna."""

    def __init__(self, S, lift0=0.0, arrived=False, lit=False):
        self.S = S
        st = S.set
        S.custom(self._sky, z=-12)
        self.tree = S.layer("tree", (1600, 2938), z=-10)
        self.tree_lit = S.layer("tree_lit", (1600, 2938), z=-9.9)
        self.tree_lit.anim.key(0, 0, alpha=1.0 if lit else 0.0)
        for L in (self.tree, self.tree_lit):
            L.anim.key(0, 0, dy=lift0)
        S.custom(self._shadow, z=-11)
        S.custom(self._spike, z=-9.5)
        self.aw = S.prop("awning", AX, AY + lift0, z=2.5, scale=K, bulge=1.0 if arrived else 0.6)
        self.coin = S.prop("coin", AX + (1262 - AW[0]) * K, AY + lift0 + (AW_UNDER + 10 - AW[1]) * K, z=2.48, scale=K)
        self.obag = S.prop("orange_bag", AX + (1380 - AW[0]) * K, AY + lift0 + (AW_UNDER + 60 - AW[1]) * K, rot=170, z=2.48, scale=K)
        self.melon = S.prop("watermelon", AX + (900 - AW[0]) * K, AY + lift0 + (AW_UNDER + 88 - AW[1]) * K, rot=180, z=2.48, scale=K)
        self.star = S.prop("star", TIP[0], AY + lift0 + STAR_OFF[1] * K, z=2.45, scale=K, R=0.3, glow=1.0 if lit else 0.4)
        self.hook_until = {"t1": 1e9}
        self.hook = star_hook(S, self.aw, self.star, z=2.44, until=self.hook_until)
        self.tether_on = {"t1": 1e9}
        S.custom(self._tether, z=2.43)
        self.items = []
        if arrived:
            for i, (kd, kw) in enumerate(ARRIVALS):
                x, y = slot(i)
                self.items.append(S.prop(kd, x, y + lift0, rot=180 + (i * 37 % 30 - 15), z=2.47, scale=ITEM_K, **kw))
        self.tip_props = [self.aw, self.coin, self.obag, self.melon, self.star] + self.items
        S.custom(self._tint, screen=True)
        self.warm = {"t": 1e9 if not lit else -1}
        rnd = random.Random(5)
        self.stars = [(rnd.uniform(0, st.W), rnd.uniform(150, 2100), rnd.uniform(2, 5), rnd.uniform(0, 6.28)) for _ in range(90)]

    # ----------------------------------------------------- desenho
    def off(self, t):
        a = self.tree.anim
        return a.get("dx", t), a.get("dy", t)

    def tip(self, t):
        dx, dy = self.off(t)
        return TIP[0] + dx, TIP[1] + dy

    def _sky(self, c, t):
        for x, y, r, ph in self.stars:
            a = 0.55 + 0.45 * math.sin(t * 1.7 + ph)
            c.drawCircle(x, y, r, P_fill("#FBF3D8", int(200 * a)))

    def _shadow(self, c, t):
        dx, dy = self.off(t)
        k = max(0.3, 1 + dy / 400)
        w = 320 * k
        c.drawOval(skia.Rect.MakeXYWH(1600 - w / 2, 2925, w, 30 * k), P_fill("#0E0A1A", int(90 * k)))

    def _spike(self, c, t):
        dx, dy = self.off(t)
        c.drawLine(1600 + dx, 1572 + dy, 1600 + dx, TIP[1] + dy, P_line(11, "#321A38"))
        c.drawLine(1600 + dx, 1572 + dy, 1600 + dx, TIP[1] + dy + 2, P_line(6, "#C9C3C8"))

    def _tether(self, c, t):
        if t >= self.tether_on["t1"]:
            return
        ax, ay = self.aw.pos(t)
        k = self.aw.get("scale", t)
        tx, ty = self.tip(t)
        hx, hy = ax + 0.9 * self.S.set.ppm * k, ay + 80 * k
        p = skia.Path()
        p.moveTo(hx, hy)
        p.quadTo((hx + tx) / 2 + 20, (hy + ty) / 2 + 30, tx + 4, ty - 10)
        c.drawPath(p, P_line(5, "#321A38"))
        c.drawPath(p, P_line(2.5, "#F08A78"))

    def _tint(self, c, t):
        p = skia.Paint(Color=skia.Color4f(0.62, 0.66, 0.92, 0.32))
        p.setBlendMode(skia.BlendMode.kMultiply)
        c.drawPaint(p)
        w = min(1.0, max(0.0, (t - self.warm["t"]) / 0.6))
        if w > 0:
            p2 = skia.Paint(Color=skia.Color4f(1.0, 0.85, 0.55, 0.10 * w))
            p2.setBlendMode(skia.BlendMode.kScreen)
            c.drawPaint(p2)

    # ----------------------------------------------------- movimento da árvore
    def shift(self, t, dur, ddx, ddy, ease="io"):
        """Desloca a árvore e tudo que está preso na ponta, juntos."""
        dx, dy = self.off(t)
        for L in (self.tree, self.tree_lit):
            L.anim.key(t, dur, ease, dx=dx + ddx, dy=dy + ddy)
        for p in self.tip_props:
            if p.get("visible", t) < 0.5:
                continue
            x, y = p.pos(t)
            p.move(t, dur, x + ddx, y + ddy, ease=ease)

    def light_up(self, t):
        self.tree_lit.anim.key(t, 0.35, "out", alpha=1.0)
        self.star.key(t, 0.4, "out", glow=1.0)
        self.warm["t"] = t


def mic_prop(S, actor):
    m = S.prop("mic", 0, 0, z=actor.z + 0.1)
    m.attach(0, actor, "r", dy=-10, blend=0)
    return m


# ======================================================================= 5.1–5.2 chegada e tudo volta junto
def build(k=1.0):
    S = Seq("c5_praca", "praca_noite", 5, "A estrela", k=k)
    st = S.set
    fl = st.floor_y
    u = st.ppm
    N = Night(S)
    Ci = S.actor("cida", x=2950, facing=-1)
    Ci.z = 1.0
    Ci.arms(0, "mouth", 0.01, rs=45, re=115)
    mic_prop(S, Ci)
    T = S.actor("tiao", x=-300, facing=1)
    T.z = 1.2
    B = S.actor("bia", x=-600, facing=1)
    B.z = 1.1
    phone = S.prop("phone", 0, 0, z=1.3)
    phone.attach(0, B, "r", dy=6, blend=0)
    B.arms(0, "phone", 0.01)

    S.cut(0, 1600, 1250, 2400)
    S.move(0.2, 4.0, 1600, 2400, 3200, ease="io")
    S.sfx(0.0, "crowd_murmur", 0.5)
    S.sfx(3.0, "crowd_murmur", 0.4)
    S.t = 0.8
    S.say("narrador", "Oito da noite. A cidade inteira esperando.", gap=0.4)
    t = S.t
    S.cut(t, 2700, 2700, 1300)
    Ci.face(t, "worried")
    Ci.look(t, gx=-0.6, gy=0.0, head=0)
    S.say("cida", "Só mais um minutinho, pessoal!", gap=0.3)
    S.say("cida", "Enquanto isso... alguém aqui tem uma escada de doze metros?", gap=0.3)
    # silêncio constrangedor
    S.hush(S.t - 0.2, 1.6)
    S.cut(S.t, 1600, 2700, 3200)
    for i in range(3):
        S.sfx(S.t + 0.3 + i * 0.5, "tik", 0.15)
    Ci.face(S.t + 0.3, "grit")
    S.t += 1.8
    # os irmãos chegam
    t = S.t
    tw = T.walk(t, 1900, speed=1.2)
    B.walk(t + 0.2, 1580, speed=1.2)
    S.cut(t + 0.6, 1700, 2850, 1600)
    T.face(t, "sad")
    T.look(tw, gx=-0.3, gy=-1.0, head=-14)
    B.face(t, "bored")
    S.t = tw + 0.4
    S.cut(S.t, 1750, 2700, 1200)
    B.look(S.t, gx=0.8, gy=0.0, head=0)
    B.face(S.t + 0.2, "happy")
    S.say("bia", "Calma. Alguém vai ter uma ideia.", gap=0.3)
    T.look(S.t - 0.4, gx=-0.8, gy=0.0, head=0)
    S.say("tiao", "Ninguém alcança aquilo, Bia.", gap=0.5)

    # ao longe: trrrim
    t = S.t
    S.sfx(t, "alarm", 0.12)
    S.hush(t - 0.2, 1.2)
    S.cut(t, 1750, 2650, 1400)
    for A, d in ((T, 0.0), (B, 0.15), (Ci, 0.3)):
        A.look(t + 0.4 + d, gx=0.9, gy=-0.5, head=-6, turn=0.4, lean=-4)
        A.face(t + 0.6 + d, "surprised")
    T.turn(t + 1.2, 1)
    S.t = t + 1.6
    B.face(S.t, "worried")
    S.say("bia", "Ih... eu deixei a porta aberta.", gap=0.3)
    # os objetos chegam voando com o vento: o narrador conta um por um
    t = S.t
    S.cut(t, 2300, 1400, 2000)
    rnd = random.Random(11)
    named = {"clock": "O despertador.", "pillow": "O travesseiro.", "shirt": "A camiseta do pijama.",
             "sock": "As meias.", "remote": "O controle.", "cushion": "As almofadas.", "sneaker": "O tênis.",
             "trash_bag": "O saco de lixo."}
    used = set()
    items = []
    clock_t = None
    last = t
    S.t = t + 1.0
    prev = S.t - 0.4
    for i, (kd, kw) in enumerate(ARRIVALS):
        x1, y1 = slot(i)
        feat = kd in named and kd not in used
        ti = S.t - 0.2 if feat else prev + 0.35
        x0, y0 = 3380 + rnd.uniform(0, 150), 900 + rnd.uniform(-250, 350)
        p = S.prop(kd, x0, y0, rot=rnd.uniform(0, 360), z=2.47, scale=1.7 if feat else 1.2, **kw)
        dur = (3.3 if feat else 2.8) + rnd.uniform(-0.3, 0.4)
        p.move(ti, dur, x1, y1, rot=180 + (i * 37 % 30 - 15), ease="io", arc=rnd.uniform(-160, 120))
        if feat:
            p.key(ti + dur * 0.65, dur * 0.35, "io", scale=ITEM_K)
        else:
            p.key(ti, dur, "io", scale=ITEM_K)
        S.sfx(ti, "whoosh_up", 0.12)
        S.sfx(ti + dur, "fof", 0.25)
        if kd == "clock":
            clock_t = ti + dur
        items.append(p)
        last = max(last, ti + dur)
        prev = ti
        if feat:
            used.add(kd)
            nfeat = len(used)
            if nfeat % 3 == 0:
                # reação: os três olhando pro céu
                S.cut(S.t, 2250, 2620, 1700)
                for A in (T, B, Ci):
                    A.look(S.t, gx=-0.2 + 0.1 * (nfeat % 2), gy=-1.0, head=-14)
            else:
                if nfeat % 2:
                    S.cut(S.t, 2250, 1250, 1650)
                    S.move(S.t + 0.05, 1.2, 2180, 1230, 1580, ease="sine")
                else:
                    S.cut(S.t, 2050, 1150, 1950)
                    S.move(S.t + 0.05, 1.2, 2000, 1180, 1880, ease="sine")
            S.say("narrador", named[kd], gap=0.1)
    S.sfx(clock_t, "alarm_stop", 1.0)
    N.items = items
    N.tip_props += items
    N.aw.key(t + 1.5, last - t - 1.5, "sine", bulge=1.0)
    S.sfx(t + 2.0, "crowd_gasp", 0.4)
    S.cut(S.t, 1650, 1350, 1700)
    S.say("narrador", "Tudo que o Tião soltou naquele dia, junto.", gap=0.25)
    S.say("narrador", "Puxando.", gap=0.3)
    S.say("narrador", "Pra cima.", gap=0.3)
    S.t = max(S.t, last + 0.2)
    # a árvore range e descola do chão
    t = S.t
    S.cut(t, 1600, 2600, 2400)
    S.sfx(t, "creak", 0.8)
    S.sfx(t + 0.8, "creak", 0.7)
    N.shift(t + 0.3, 1.4, 0, -90, ease="out")
    for i in range(4):
        N.shift(t + 1.7 + i * 0.3, 0.3, 6 if i % 2 == 0 else -6, -8)
    S.sfx(t + 0.5, "crowd_gasp", 0.8)
    for A in (T, B, Ci):
        A.look(t + 0.2, gx=-0.3, gy=-1.0, head=-14, turn=0)
        A.face(t + 0.3, "shock")
    T.turn(t + 0.2, -1)
    S.t = t + 3.0
    S.cut(S.t, 2950, 2650, 1200)
    Ci.arms(S.t, "panic", 0.2, rs=60, re=110, hand_r="grip")
    S.say("cida", "A árvore vai voar!", gap=0.2)
    t = S.t
    S.cut(t, 1600, 2400, 3200)
    S.sfx(t, "crowd_gasp", 0.9)
    N.shift(t, 2.0, 0, LIFT_END - N.off(t)[1], ease="io")
    S.sfx(t + 0.5, "creak", 0.6)
    S.t = t + 2.4
    S.end(0.2)
    return S


# ======================================================================= 5.3–5.4 estilingue e estrela
def sling_band(S, A, sa, Bk, sb, t0, rng):
    """O elástico esticado entre a forquilha (mão de A) e a mão que puxa (mão de B)."""
    def fn(c, t):
        if t < t0 or t >= rng["t1"]:
            return
        lx, ly = A.rig.hand_world(S._actor_pose(A, t), sa)
        rx, ry = Bk.rig.hand_world(S._actor_pose(Bk, t), sb)
        for oy in (-9, 9):
            c.drawLine(lx, ly + oy, rx, ry, P_line(7, "#321A38"))
            c.drawLine(lx, ly + oy, rx, ry, P_line(4, "#FFC94A"))
    return S.custom(fn, z=max(A.z, Bk.z) + 0.05)


def build_climax(k=1.0):
    S = Seq("c5_climax", "praca_noite", 6, "O estilingue", k=k)
    st = S.set
    fl = st.floor_y
    u = st.ppm
    N = Night(S, lift0=LIFT_END, arrived=True)
    Ci = S.actor("cida", x=3000, facing=-1)
    Ci.z = 1.0
    Ci.arms(0, "panic", 0.01, rs=60, re=110, hand_r="grip")
    Ci.face(0, "shock")
    mic_prop(S, Ci)
    T = S.actor("tiao", x=1900, facing=-1)
    T.z = 1.2
    B = S.actor("bia", x=1580, facing=1)
    B.z = 1.1
    phone = S.prop("phone", 0, 0, z=1.3)
    phone.attach(0, B, "r", dy=6, blend=0)
    B.arms(0, "phone", 0.01)
    for A in (T, B):
        A.look(0, gx=-0.2, gy=-1.0, head=-14)
        A.face(0, "shock")
    S.sfx(0.4, "creak", 0.5)
    S.sfx(3.5, "creak", 0.5)
    S.sfx(0.0, "crowd_murmur", 0.5)

    # o olhar: toldo, estrela, irmã... elástico
    t = 0.3
    S.cut(t, N.aw.pos(t)[0], N.aw.pos(t)[1] + 40, 900)
    t += 1.4
    S.cut(t, N.star.pos(t)[0], N.star.pos(t)[1], 700)
    t += 1.2
    S.cut(t, 1900, 2620, 900)
    T.look(t, gx=0.0, gy=-0.6, head=-8)
    T.face(t, "determined")
    T.look(t + 0.6, gx=-0.9, gy=0.0, head=0, turn=-0.3)
    t += 1.6
    hx, hy = B.rig.head_world(B.snapshot(t))
    S.cut(t, hx + 20, hy - 20, 520)
    S.sfx(t + 0.1, "ding", 0.4)
    t += 1.3
    S.t = t
    S.cut(S.t, 1740, 2650, 1200)
    S.say("tiao", "Bia. O elástico.", gap=0.25)
    B.look(S.t - 0.3, gx=0.9, gy=0.0, head=0, turn=0.2)
    B.face(S.t - 0.2, "shock")
    B.arms(S.t - 0.2, "ears", 0.25, rs=150, re=60)
    phone.key(S.t - 0.1, 0, visible=0.0)
    t0, t1 = S.say("bia", "O importado?!", gap=0.25)
    S.cut(t0, hx, hy + 60, 800)
    S.say("tiao", "Por favor!", gap=0.4)
    T.face(S.t - 1.0, "worried")
    S.cut(S.t - 1.2, 1900, 2620, 800)
    # Bia solta o cabelo: POF
    t = S.t
    S.cut(t, hx, hy + 80, 900)
    B.face(t, "annoyed")
    B.arms(t + 0.2, "ears", 0.3, ls=150, le=70, rs=150, re=70)
    S.hush(t + 0.5, 0.8)
    B.key(t + 0.9, 0, hair="poof")
    S.sfx(t + 0.9, "pop", 0.9)
    B.key(t + 0.9, 0.06, "out", squash=1.06)
    B.key(t + 0.96, 0.3, "back", squash=1.0)
    el = S.prop("elastic", 0, 0, z=1.4, visible=0.0)
    el.key(t + 0.9, 0, visible=1.0)
    el.attach(t + 0.9, B, "r", dy=-4, blend=0)
    B.face(t + 1.1, "bored")
    B.arms(t + 1.3, "give", 0.35, rs=72)
    S.cut(t + 1.4, 1740, 2650, 1200)
    T.arms(t + 1.6, "give", 0.3, rs=70)
    el.attach(t + 1.95, T, "r", dy=-4, blend=0.15)
    S.sfx(t + 2.0, "stretch", 0.3)
    B.arms(t + 2.2, "relax", 0.3)
    S.t = t + 2.8
    S.say("narrador", "Ela não disse nada. O cabelo disse tudo.", gap=0.3)

    # o lápis amarelo de trás da orelha
    t = S.t
    T.turn(t, -1)
    hx2, hy2 = T.rig.head_world(T.snapshot(t + 0.5))
    S.cut(t, hx2, hy2 + 40, 700)
    T.pose(t + 0.1, 0.3, ls=150, le=70, hand_l="grip")
    pen = S.prop("pencil", 0, 0, z=1.45, visible=0.0)
    pen.key(t + 0.45, 0, visible=1.0)
    pen.attach(t + 0.45, T, "l", dy=-2, rot=-90, blend=0)
    T.key(t + 0.45, 0, pencil=0.0)
    S.sfx(t + 0.45, "tik", 0.5)
    T.face(t + 0.5, "smug")
    T.pose(t + 0.7, 0.3, ls=40, le=60)
    S.t = t + 1.4
    # Bia segura a forquilha; o Tião estica o elástico pela praça
    t = S.t
    S.cut(t, 1740, 2650, 1300)
    T.turn(t, -1)
    S.say("tiao", "Segura aqui. Bem firme.", gap=0.2)
    B.face(S.t - 0.6, "worried")
    B.arms(S.t - 0.6, "point_up", 0.35, rs=135, re=0)
    B.key(S.t - 0.3, 0, hand_r="point")
    el.key(S.t - 0.2, 0, visible=0.0)
    band_rng = {"t1": 1e9}
    sling_band(S, B, "r", T, "r", S.t - 0.2, band_rng)
    pen.attach(S.t - 0.2, T, "r", dy=-2, rot=180, blend=0.2)
    T.arms(S.t - 0.4, "hold", 0.3, rs=55, re=40, hand_r="grip")
    T.face(S.t - 0.2, "determined")
    # anda de costas, esticando... esticando...
    t = S.t
    tw = T.walk(t, 2550, speed=0.6, face=False)
    for i in range(int((tw - t) / 0.6)):
        S.sfx(t + i * 0.6, "stretch", 0.25 + 0.05 * i)
    S.cut(t, 2300, 2600, 2200)
    S.move(t + 0.3, tw - t, 2350, 2600, 2400, ease="sine")
    B.look(t + 0.4, gx=0.9, gy=0.0, head=0)
    B.face(t + 0.5, "shock")
    t0, t1 = S.say("bia", "Ele estica até o fim do corredor...", gap=0.1, at=t + 0.6)
    S.t = max(t1 + 0.3, tw - 0.6)
    T.look(S.t - 0.4, gx=-0.9, gy=-0.4, head=-6)
    T.face(S.t - 0.3, "grin")
    S.cut(S.t, 2530, 2620, 900)
    S.say("tiao", "...e volta inteirinho.", gap=0.3)
    # mira: a mão da Bia aponta pro toldo
    t = S.t
    hb = B.rig.hand_world(B.snapshot(t), "r")
    S.cut(t, hb[0], hb[1] - 200, 900)
    S.cut(t + 1.1, N.aw.pos(t + 1)[0], N.aw.pos(t + 1)[1] + 40, 700)
    ex, ey = T.rig.head_world(T.snapshot(t + 2.0))
    S.cut(t + 2.0, ex - 60, ey + 10, 480)
    T.look(t + 2.0, gx=-0.9, gy=-0.6, head=-8)
    T.face(t + 2.0, "grit")
    S.sfx(t + 2.1, "stretch", 0.7)
    S.t = t + 2.4
    S.cut(S.t + 1.0, 2300, 2550, 2600)
    S.say("narrador", "Pela primeira vez no dia, a regra estava do lado dele.", gap=0.2)
    # pausa... e solta
    S.hush(S.t - 0.1, 1.4)
    S.t += 0.9
    tr = S.t
    T.pose(tr, 0.04, hand_r="open")
    T.pose(tr, 0.12, "out", rs=20, re=10, lean=6)
    band_rng["t1"] = tr + 0.22
    S.sfx(tr, "twang", 0.9)
    S.sfx(tr + 0.02, "whoosh_up", 0.8)
    hb = B.rig.hand_world(B.snapshot(tr), "r")
    # o elástico escapa dos dedos dela e o Tião pega no ar
    el.place(tr + 0.22, *hb)
    el.key(tr + 0.22, 0, visible=1.0)
    el.move(tr + 0.25, 0.7, 2350, 2350, rot=400, ease="out")
    el.move(tr + 0.95, 0.5, *T.rig.hand_world(T.snapshot(tr + 1.45), "r"), rot=720, ease="in")
    el.attach(tr + 1.45, T, "r", dy=-4, blend=0.05)
    S.sfx(tr + 1.45, "slap", 0.4)
    # a árvore tremeu o tempo todo até aqui
    for i in range(int((tr + 0.3) / 0.5)):
        N.shift(i * 0.5, 0.25, 5 if i % 2 == 0 else -5, -1.5)
    awx, awy = N.aw.pos(tr + 0.51)
    hit = tr + 0.51
    pen.place(tr, *T.rig.hand_world(T.snapshot(tr), "r"), rot=180)
    pen.move(tr + 0.01, 0.2, hb[0], hb[1], rot=200, ease="in")
    pen.move(tr + 0.21, 0.3, awx + 40, awy + 10, rot=-100, ease="out")
    pen.key(tr + 0.21, 0.3, "out", scale=0.5)
    S.cut(tr + 0.2, awx, awy + 60, 1200)
    # RRRAC: o toldo rasga
    S.sfx(hit, "rip", 1.0)
    N.aw.key(hit, 0.12, "out", rip=1.0, bulge=0.4)
    N.aw.st["rip_x"] = 0.15
    pen.release(hit + 0.02, vy=-900, spin=0, stop_y=None, whoosh=False)
    N.tether_on["t1"] = hit + 0.6
    rnd = random.Random(3)
    for p in N.items + [N.coin, N.obag, N.melon]:
        p.release(hit + 0.05 + rnd.uniform(0, 0.35), vx=rnd.uniform(-160, 160), vy=rnd.uniform(-260, -80),
                  spin=rnd.uniform(-300, 300), stop_y=None, whoosh=False)
    S.sfx(hit + 0.1, "whoosh_up", 0.8)
    S.move(hit + 0.1, 1.4, awx, awy - 300, 1700, ease="out")
    # a árvore despenca de volta: BUM
    tb = hit + 0.5
    dx, dy = N.off(tb)
    for L in (N.tree, N.tree_lit):
        L.anim.key(tb, 0.32, "in", dx=0.0, dy=0.0)
    for i in range(5):
        for L in (N.tree, N.tree_lit):
            L.anim.key(tb + 0.32 + i * 0.16, 0.16, "sine", dx=(10 - 2 * i) * (1 if i % 2 == 0 else -1))
    for L in (N.tree, N.tree_lit):
        L.anim.key(tb + 1.15, 0.2, dx=0.0)
    S.cut(tb, 1600, 2400, 3200)
    S.sfx(tb + 0.32, "boom", 1.0)
    S.sfx(tb + 0.35, "crowd_gasp", 0.9)
    for A in (T, B, Ci):
        A.key(tb + 0.32, 0.06, "out", squash=0.9)
        A.key(tb + 0.38, 0.3, "back", squash=1.0)
    # o toldo vazio cai devagar, pra longe
    ax0, ay0 = N.aw.pos(tb)
    N.aw.move(tb, 3.6, -600, 3400, rot=-40, ease="in")
    N.aw.key(tb, 3.2, "in", scale=K * 1.6)
    # a estrela (não foi o Tião que soltou) cai pra baixo, girando... na ponta
    sx, sy = N.star.pos(tb)
    N.hook_until["t1"] = tb + 0.3
    land = tb + 1.6
    N.star.place(tb + 0.3, sx, sy, rot=0)
    N.star.move(tb + 0.6, 1.0, TIP[0], 1500, rot=720, ease="in")
    S.sfx(tb + 0.6, "whoosh_down", 0.5)
    S.cut(tb + 0.55, TIP[0], 1420, 800)
    S.sfx(land, "plim", 1.0)
    N.star.key(land, 0.06, "out", sy=0.8)
    N.star.key(land + 0.06, 0.35, "back", sy=1.0)
    S.hush(land - 0.6, 0.9)
    # silêncio
    S.t = land + 1.3
    t = S.t
    S.cut(t, 1600, 2400, 3200)
    for A in (T, B, Ci):
        A.look(t, gx=-0.2, gy=-1.0, head=-14)
        A.face(t, "surprised")
    T.arms(t, "rest", 0.4)
    # Dona Cida aperta o interruptor
    sw = S.prop("switch", 0, 0, z=1.15, on=0.0)
    sw.attach(0, Ci, "l", dy=-6, blend=0)
    S.cut(t + 1.0, 3000, 2700, 900)
    Ci.pose(t + 1.0, 0.3, ls=60, le=40, hand_l="grip")
    Ci.face(t + 1.2, "determined")
    ton = t + 1.9
    sw.key(ton, 0.05, on=1.0)
    S.sfx(ton, "tik", 0.8)
    N.light_up(ton + 0.25)
    S.cut(ton + 0.2, 1600, 2300, 3200)
    S.sfx(ton + 0.25, "sting_up", 0.9)
    S.sfx(ton + 0.4, "crowd_cheer", 1.0)
    S.sfx(ton + 2.2, "crowd_cheer", 0.8)
    for A in (T, B, Ci):
        A.face(ton + 0.4, "joy")
    T.arms(ton + 0.5, "cheer", 0.3)
    T.walk(ton + 0.5, 1900, speed=1.0, face=True)
    T.turn(ton + 2.4, -1)
    B.arms(ton + 0.5, "phone", 0.3, rs=80, re=60)
    phone.key(ton + 0.6, 0, visible=1.0)
    for i in range(4):
        T.key(ton + 0.6 + i * 0.5, 0.25, "out", lift=0.18 * u)
        T.key(ton + 0.85 + i * 0.5, 0.25, "in", lift=0.0)
    S.t = ton + 2.6
    S.cut(S.t, 2980, 2640, 1100)
    Ci.arms(S.t, "mouth", 0.3, rs=45, re=115)
    Ci.face(S.t, "grin")
    S.say("cida", "Tecnicamente...", gap=0.3)
    S.say("cida", "ele colocou a estrela!", gap=0.2)
    S.sfx(S.t - 0.2, "crowd_cheer", 1.0)
    S.cut(S.t, 1600, 2300, 3200)
    S.say("criancas", "Ti-ão! Ti-ão! Ti-ão!", gap=0.3)
    T.face(S.t - 2.0, "grin")
    T.pose(S.t - 2.0, 0.3, head_rot=8)
    S.cut(S.t, 1600, 1900, 2400)
    S.t += 2.4
    S.end(0.1)
    return S


# ======================================================================= 5.5 final
def build_final(k=1.0):
    S = Seq("c5_final", "praca_noite", 5, "Duas estrelas", k=k)
    st = S.set
    fl = st.floor_y
    u = st.ppm
    N = Night(S, lit=True)
    # a estrela já está na ponta; o toldo foi embora
    N.aw.key(0, 0, visible=0.0)
    for p in (N.coin, N.obag, N.melon):
        p.key(0, 0, visible=0.0)
    N.star.place(0, TIP[0], 1500)
    N.tether_on["t1"] = -1
    T = S.actor("tiao", x=1900, facing=-1)
    T.z = 1.2
    T.key(0, 0, pencil=0.0)
    B = S.actor("bia", x=1580, facing=1, hair="poof")
    B.z = 1.1
    Ci = S.actor("cida", x=3000, facing=-1)
    Ci.z = 1.0
    mic_prop(S, Ci)
    Ci.face(0, "joy")
    el = S.prop("elastic", 0, 0, z=1.4)
    el.attach(0, T, "r", dy=-4, blend=0)
    T.arms(0, "give", 0.01, rs=50, re=8)
    T.face(0, "joy")
    S.sfx(0.0, "crowd_cheer", 0.4)

    S.cut(0, 1740, 2650, 1300)
    B.face(0.2, "annoyed")
    B.look(0.2, gx=0.9, gy=0.0, head=0)
    B.arms(0.4, "offer", 0.3, rs=42, re=28)
    S.t = 0.5
    S.say("bia", "Agora me devolve o elástico.", gap=0.25)
    T.look(S.t - 0.4, gx=-0.9, gy=0.2, head=4)
    T.face(S.t - 0.3, "happy")
    S.say("tiao", "Claro.", gap=0.3)
    # põe na palma da mão dela, com todo o cuidado
    t = S.t
    bx, by = B.rig.hand_world(B.snapshot(t + 0.6), "r")
    S.cut(t, (bx + 1900) / 2, by - 40, 700)
    T.pose(t, 0.4, rs=66, re=12, lean=10)
    el.move(t + 0.4, 0.5, bx + 4, by - 12, ease="io")
    T.face(t + 0.4, "smug")
    S.t = t + 1.1
    # "Não solta. Não solta. Não..."
    t = S.t
    B.face(t, "scared")
    hx, hy = B.rig.head_world(B.snapshot(t))
    S.cut(t, (hx + 1900) / 2, hy + 120, 1000)
    S.say("bia", "Não solta.", gap=0.15)
    S.say("bia", "Não solta.", gap=0.15)
    t0, t1 = S.say("bia", "Não...", gap=0.0)
    tr = t1 - 0.1
    T.pose(tr, 0.06, hand_r="open")
    S.hush(tr - 0.3, 1.0)
    T.pose(tr + 0.1, 0.4, lean=0, rs=20, re=20)
    # sobe devagar, brilhando... e para ao lado da estrela da árvore
    ex0, ey0 = el.pos(tr + 0.05)
    el.place(tr + 0.05, ex0, ey0)
    el.key(tr + 0.05, 2.0, "io", scale=1.6)
    el.move(tr + 0.1, 7.5, 1790, 1390, rot=260, ease="io", arc=60)
    el.release(tr + 7.6, vy=-15, g=0.02, wobble=8, spin=20, stop_y=None, whoosh=False)
    S.sfx(tr + 0.05, "plim", 0.4)
    glow = {"t0": tr + 0.05}

    def eglow(c, t):
        if t < glow["t0"]:
            return
        x, y = el.pos(t)
        a = min(1.0, (t - glow["t0"]) / 1.0)
        pg = skia.Paint(AntiAlias=True, Color=COL("#FFE48A", int(170 * a)))
        pg.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 22))
        c.drawCircle(x, y, 40, pg)
    S.custom(eglow, z=1.39)
    S.t = tr + 0.6
    S.cut(S.t, 1700, 2500, 1500)
    for A in (T, B):
        A.look(S.t, gx=0.0, gy=-1.0, head=-16)
    B.face(S.t, "shock")
    T.face(S.t, "worried")
    S.move(S.t + 0.8, 6.0, 1680, 1480, 1100, ease="io")
    S.t += 1.6
    S.say("narrador", "E foi assim que a cidade ganhou duas estrelas naquela noite.", gap=0.8)
    S.t = max(S.t, tr + 8.6)
    # volta pros dois
    t = S.t
    S.cut(t, 1740, 2620, 1000)
    T.look(t, gx=0.0, gy=0.0, head=0, turn=-0.6)
    T.face(t + 0.1, "grin")
    S.say("tiao", "Ops.", gap=0.25, at=t + 0.5)
    B.look(t + 1.0, gx=0.9, gy=0.0, head=0)
    B.face(t + 1.1, "shout")
    B.arms(t + 1.1, "fists", 0.15)
    S.t = t + 1.4
    S.cut(S.t, hx + 40, hy + 80, 900)
    S.say("bia", "TIÃÃÃO!", gap=0.2)
    # ele corre, ela vai atrás
    t = S.t
    S.cut(t, 1600, 2500, 3200)
    T.turn(t, 1)
    T.face(t, "scared")
    T.arms(t, "panic", 0.2)
    T.walk(t + 0.2, 3700, speed=3.2)
    B.walk(t + 0.6, 3700, speed=3.0)
    B.arms(t + 0.6, "fists", 0.2)
    for i in range(10):
        S.sfx(t + 0.3 + i * 0.22, "step", 0.3)
    S.sfx(t + 0.8, "crowd_cheer", 0.5)
    Ci.look(t + 0.6, gx=0.9, gy=0.0, head=0, turn=0.4)
    Ci.face(t + 0.8, "joy")
    S.t = t + 3.0
    S.end(0.4)
    S.fade_out = 1.0
    return S


# ======================================================================= créditos
def build_credits(k=1.0):
    S = Seq("c5_creditos", "praca_noite", 5, "Créditos", k=k)
    S.bg_layer = False
    lines = [("Tudo que o Tião Solta Cai pra Cima", 56, "#FFC94A"),
             ("", 30, None),
             ("Uma comédia animada original", 34, "#FBF8F3"),
             ("Personagens: Tião, Bia e Dona Cida", 34, "#FBF8F3"),
             ("Cenários em Blender · Personagens em Skia · Montagem em FFmpeg", 30, "#B5E0DA"),
             ("Voz do criador do canal, gerada com IA · Música e efeitos originais", 30, "#B5E0DA"),
             ("", 30, None),
             ("Nenhum elástico importado foi recuperado.", 34, "#F08A78")]
    font_fim = skia.Font(FONT, 190)
    font_fim.setEmbolden(True)
    rnd = random.Random(2)
    sky = [(rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(1.5, 3.5), rnd.uniform(0, 6.3)) for _ in range(120)]

    def draw(c, t):
        c.drawColor(COL("#1B1530"))
        for x, y, r, ph in sky:
            a = 0.5 + 0.5 * math.sin(t * 1.5 + ph)
            c.drawCircle(x, y, r, P_fill("#FBF3D8", int(190 * a)))
        # o elástico subindo, brilhando
        ex, ey = W * 0.78 + math.sin(t * 1.3) * 14, H + 60 - t * 95
        pg = skia.Paint(AntiAlias=True, Color=COL("#FFE48A", 150))
        pg.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 16))
        c.drawCircle(ex, ey, 30, pg)
        c.save(); c.translate(ex, ey); c.rotate(t * 30)
        PR.DRAW["elastic"](c, 560, {})
        c.restore()
        a = min(1.0, t / 0.8)
        txt = "FIM"
        w = font_fim.measureText(txt)
        out = skia.Paint(AntiAlias=True, Color=COL("#321A38", int(255 * a)), StrokeWidth=22)
        out.setStyle(skia.Paint.kStroke_Style)
        out.setStrokeJoin(skia.Paint.kRound_Join)
        yy = 330 - 18 * math.exp(-4 * t) * math.cos(9 * t)
        c.drawString(txt, W / 2 - w / 2, yy, font_fim, out)
        c.drawString(txt, W / 2 - w / 2, yy, font_fim, P_fill("#FFC94A", int(255 * a)))
        y = 470
        for i, (s, size, col) in enumerate(lines):
            if col:
                ai = min(1.0, max(0.0, (t - 1.0 - i * 0.35) / 0.6))
                f = skia.Font(FONT, size)
                w = f.measureText(s)
                c.drawString(s, W / 2 - w / 2, y, f, P_fill(col, int(255 * ai)))
            y += size + 26

    S.custom(draw, screen=True)
    S.sfx(0.2, "plim", 0.5)
    S.t = 15.0
    S.end(0.0)
    S.fade_in = 0.4
    S.fade_out = 1.2
    return S


# ======================================================================= pós-créditos: na manhã seguinte
def build_pos(k=1.0):
    from seqs.c2_cozinha import sit_y as c2_sit_y
    S = Seq("c5_pos", "cozinha", 2, "Na manhã seguinte", k=k, music=2)
    st = S.set
    ce, fl = st.ceil_y, st.floor_y
    u = st.ppm
    tbl = st.a("table_top")[1]
    seat = st.a("chair_l")[1]
    rnd = random.Random(4)
    # o teto ainda cheio de cereal (continuidade)
    for i in range(30):
        S.prop("flake", 400 + i * 80 + rnd.uniform(-30, 30), ce + 10, rot=rnd.uniform(0, 360), z=0.4)
    S.prop("bowl", 1420, ce + 30, rot=180, z=0.4)
    S.prop("spoon", 1520, ce + 8, rot=-90, z=0.4)
    T = S.actor("tiao", x=983, y=c2_sit_y(S, "tiao", seat), facing=1, legs="sit")
    T.z = 1.0
    B = S.actor("bia", x=2217, y=c2_sit_y(S, "bia", st.a("chair_r")[1]), facing=-1, legs="sit", hair="poof")
    B.z = 0.8
    B.arms(0, "phone", 0.01)
    B.face(0, "bored")
    B.look(0, gx=0.4, gy=0.7, head=10)
    phone = S.prop("phone", 0, 0, z=1.9)
    phone.attach(0, B, "r", dy=6, blend=0)
    mug = S.prop("milk", 1250, tbl - 58, z=2.1)
    T.arms(0, "rest", 0.01)
    T.face(0, "neutral")

    S.wide(0)
    S.t = 1.0
    S.say("narrador", "Na manhã seguinte.", gap=0.4)
    t = S.t
    S.cut(t, 2050, 950, 1000)
    B.face(t + 0.3, "surprised")
    B.look(t + 0.2, gx=0.3, gy=0.8, head=12)
    S.t = t + 0.8
    S.say("bia", "Tião. Três milhões de visualizações.", gap=0.4)
    t = S.t
    S.cut(t, 1100, 950, 1000)
    T.look(t, gx=0.9, gy=0.0, head=0)
    T.face(t + 0.1, "surprised")
    S.say("tiao", "Deixa eu ver!", gap=0.2, at=t + 0.3)
    S.t = t + 1.6
    # Bia passa o celular por cima da mesa
    t = S.t
    S.cut(t, 1600, 1000, 1900)
    B.arms(t, "offer", 0.4, rs=70, re=10)
    T.pose(t + 0.2, 0.4, rs=70, re=10, lean=12)
    phone.attach(t + 0.5, T, "r", dy=-4, rot=0, blend=0.3)
    B.arms(t + 0.9, "relax", 0.3)
    T.pose(t + 0.9, 0.4, rs=35, re=110, lean=0)
    B.face(t + 0.9, "happy")
    T.face(t + 1.2, "grin")
    T.look(t + 1.0, gx=0.4, gy=0.6, head=10)
    S.t = t + 1.6
    S.say("narrador", "O vídeo da estrela tinha viralizado.", gap=0.3)
    # ele deixa o celular na mesa... e solta
    t = S.t
    S.cut(t, 1250, 1080, 1100)
    T.pose(t, 0.4, rs=70, re=20, lean=14)
    px = 1180
    phone.attach(t, T, "r", dy=-4, rot=0, blend=0.3)
    phone.move(t + 0.4, 0.15, px, tbl - 10, rot=90)
    T.pose(t + 0.55, 0.05, hand_r="open")
    T.pose(t + 0.7, 0.3, rs=20, re=20, lean=0)
    S.hush(t + 0.5, 1.2)
    th = phone.release(t + 0.75, vy=-40)
    S.cut(t + 1.0, 1250, 700, 1500)
    T.look(t + 0.9, gx=0.2, gy=-1.0, head=-16)
    B.look(t + 1.0, gx=-0.5, gy=-1.0, head=-14)
    T.face(t + 1.1, "shock")
    B.face(t + 1.1, "shock")
    S.t = (th or t + 1.6) + 0.8
    t = S.t
    S.cut(t, 1100, 950, 850)
    S.say("tiao", "...Ah, não.", gap=0.4)
    S.cut(S.t, 2050, 950, 850)
    B.face(S.t, "shout")
    S.say("bia", "TIÃÃÃO!", gap=0.6)
    S.end(0.4)
    S.fade_out = 0.6
    return S
