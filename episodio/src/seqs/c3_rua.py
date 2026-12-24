"""Capítulo 3 · "Lá fora não tem teto" (rua)."""
import math, random
from scene import Seq
import props as PR


def sit_y(S, actor_key, seat_y):
    from rig import SPECS
    sp = SPECS[actor_key]
    unit = S.set.ppm * sp["height_m"] / 100
    return seat_y - sp["hip_y"] * unit


def tied_purse(S, T, purse, t0, L=1.1, side="l", z=0.95, t1=1e9):
    """A carteira amarrada no pulso: solta, ela flutua pra cima presa no barbante."""
    import skia
    from rig import P_line
    u = S.set.ppm
    purse.key(t0, 0, visible=0.0)
    rng = {"t1": t1}

    def fn(c, t):
        if t < t0 or t >= rng["t1"]:
            return
        p = S._actor_pose(T, t)
        if p["visible"] < 0.5:
            return
        hx, hy = T.rig.hand_world(p, side)
        grow = min(1.0, (t - t0) / 0.5)
        grow = 1 - (1 - grow) ** 3
        lag = -(T.get("x", t) - T.get("x", t - 0.25)) * 0.6
        sway = math.sin(t * 2.3) * 0.03 * u + lag
        f = 1 if p["facing"] >= 0 else -1
        px = hx + (sway - f * 0.28 * u) * grow
        py = hy - (0.08 + (L - 0.08) * grow) * u
        path = skia.Path()
        path.moveTo(hx, hy)
        path.quadTo(hx + sway * 0.2, (hy + py) / 2, px, py + 0.05 * u)
        c.drawPath(path, P_line(max(1.5, u * 0.004), "#321A38"))
        c.save()
        c.translate(px, py)
        c.rotate(sway / u * 60)
        PR.DRAW["purse"](c, u * T.get("scale", t), {"t": t})
        c.restore()
    cu = S.custom(fn, z=z)
    cu.rng = rng
    return cu


def build(k=1.0):
    S = Seq("c3_rua", "rua", 3, "Lá fora não tem teto", k=k)
    st = S.set
    fl = st.floor_y
    u = st.ppm
    T = S.actor("tiao", x=2300, facing=-1, cap=0.0)
    T.z = 1.0
    T.arms(0, "rest", 0.01, ls=25, le=70, hand_l="grip")
    purse = S.prop("purse", 0, 0, z=1.5)
    purse.attach(0, T, "l", dy=4, blend=0)
    cap = S.prop("cap", 0, 0, z=1.6)
    cap.attach(0, T, "r", dy=-6, blend=0)
    T.pose(0, 0.01, rs=30, re=60, hand_r="grip")
    S.layer("bin", (770, 2500), z=5)  # lixeira em primeiro plano
    pig = S.prop("pigeon", 3500, 1500, z=2.5, sx=-1.0, fly=1.0)

    # ---------------------------------------------------------------- 3.1 boné e regra dois
    S.cut(0, 2250, 2280, 1500)
    T.face(0, "determined")
    t = 0.5
    T.pose(t, 0.35, rs=150, re=60)
    T.look(t, gx=0.1, gy=-0.4)
    cap.key(t + 0.35, 0, visible=0.0)
    T.key(t + 0.35, 0, cap=1.0)
    T.pose(t + 0.4, 0.2, rs=160, re=40)
    T.pose(t + 0.6, 0.3, rs=30, re=70, hand_r="grip")
    T.look(t + 0.7, gx=-0.5, gy=0.0)
    T.face(t + 0.8, "smug")
    S.sfx(t + 0.38, "fof", 0.3)
    # aperta a carteira contra o peito e anda duro
    t = 1.8
    T.arms(t, "hug", 0.3)
    purse.attach(t, T, "l", dx=10, dy=-4, blend=0.25)
    S.cut(t + 0.3, 1700, 2300, 2400)
    tw = T.walk(t + 0.3, 1250, speed=0.9)
    for i in range(int((tw - t - 0.3) / 0.47)):
        S.sfx(t + 0.5 + i * 0.47, "step", 0.25)
    S.t = t + 0.6
    S.say("narrador", "Regra número dois: na rua, o que sobe... não volta mais.", gap=0.2)
    S.t = max(S.t, tw + 0.2)

    # ---------------------------------------------------------------- 3.2 a bola
    t = S.t
    ball = S.prop("ball", -200, fl - 44, z=1.4)
    S.cut(t, 1100, 2330, 1500)
    ta = ball.move(t + 0.2, 1.6, 1120, fl - 44, rot=720, ease="out")
    for i in range(3):
        S.sfx(t + 0.3 + i * 0.4, "tok", 0.18 - i * 0.04)
    S.say("criancas", "Ô, joga aqui!", gap=0.1, at=t + 0.1)
    T.look(t + 0.3, gx=-0.8, gy=0.6, head=8)
    T.face(t + 0.4, "surprised")
    t = ta + 0.2
    T.arms(t, "rest", 0.2)
    purse.attach(t, T, "l", dy=4, blend=0.2)
    T.pose(t + 0.1, 0.35, lean=40, rs=55, re=10)
    ball.attach(t + 0.45, T, "r", dy=-30, blend=0.15)
    T.pose(t + 0.6, 0.35, lean=0, rs=140, re=60)
    T.face(t + 0.7, "happy")
    # arremesso
    tt = t + 1.2
    T.pose(tt, 0.12, "out", rs=200, re=-10, lean=-8)
    T.pose(tt + 0.08, 0.05, hand_r="open")
    S.sfx(tt + 0.08, "whoosh_up", 0.5)
    ball.release(tt + 0.1, vx=-150, vy=-700, spin=-500, stop_y=None)
    T.pose(tt + 0.3, 0.4, rs=120, re=10, lean=0)
    T.look(tt + 0.2, gx=0, gy=-1, head=-18)
    S.move(tt + 0.1, 1.0, 1050, 1700, 1500, ease="out")
    S.t = tt + 1.4
    # silêncio... ele percebe
    S.hush(S.t - 0.4, 1.4)
    S.cut(S.t, 1180, 2240, 900)
    T.face(S.t + 0.3, "worried")
    T.blink(S.t + 0.9)
    S.t += 1.4
    S.say("criancas", "Ahhh...", gap=0.2, at=S.t - 0.3)
    T.look(S.t, gx=-0.9, gy=0.2, head=6, turn=-0.3)
    T.arms(S.t, "shrug", 0.25)
    S.t += 0.4
    S.say("tiao", "Foi mal!", gap=0.4)

    # ---------------------------------------------------------------- 3.3 o papel de bala
    t = S.t
    T.arms(t, "mouth", 0.3)
    T.look(t, gx=0.4, gy=0.1, head=0, turn=0)
    T.face(t + 0.2, "happy")
    S.cut(t, 1150, 2250, 1100)
    S.sfx(t + 0.4, "pop", 0.3)
    for i in range(3):
        T.pose(t + 0.6 + i * 0.25, 0.1, squash=1.02)
        T.pose(t + 0.72 + i * 0.25, 0.1, squash=1.0)
    T.face(t + 0.8, "joy")
    wrap = S.prop("wrapper", 0, 0, z=1.6)
    wrap.attach(t, T, "r", dy=-4, blend=0)
    # caminha até a lixeira
    t += 1.6
    T.arms(t, "rest", 0.2, rs=25, re=30, hand_r="grip")
    tw = T.walk(t, 1000, speed=1.0)
    S.cut(t + 0.2, 900, 2300, 1300)
    T.face(tw - 0.3, "determined")
    T.pose(tw, 0.35, rs=62, re=12, lean=12)
    T.look(tw, gx=-0.8, gy=0.7, head=10)
    tr = tw + 0.5
    T.pose(tr, 0.05, hand_r="open")
    S.hush(tr - 0.5, 0.8)
    wrap.release(tr + 0.02, vy=-30, g=0.14, wobble=26, spin=60, stop_y=None)
    T.pose(tr + 0.3, 0.3, lean=0)
    T.look(tr + 0.25, gx=-0.3, gy=-0.9, head=-12)
    T.face(tr + 0.3, "annoyed")
    S.move(tr + 0.2, 1.6, 900, 2050, 1300, ease="io")
    # pombo intercepta
    ti = tr + 1.9
    wx, wy = wrap.pos(ti)
    pig.place(ti - 1.3, 2300, wy - 320)
    pig.move(ti - 1.3, 1.3, wx + 92, wy + 16, ease="lin", arc=-80)
    S.sfx(ti - 1.0, "whoosh_down", 0.25)
    S.sfx(ti, "pop", 0.4)
    pig.move(ti, 1.8, -400, wy - 520, ease="in")
    wrap.move(ti, 1.8, -400 - 92, wy - 536, ease="in")
    T.look(ti - 0.4, gx=0.6, gy=-0.6, head=-10, turn=0.2)
    T.look(ti + 0.1, gx=-0.8, gy=-0.6, head=-10, turn=-0.3)
    T.face(ti + 0.1, "shock")
    S.t = ti + 0.8
    S.cut(S.t, 1000, 2250, 1000)
    T.face(S.t, "bored")
    T.look(S.t, gx=0.3, gy=0.0, head=0, turn=0)
    S.say("narrador", "Uma bola. Um papel de bala.", gap=0.4)

    # ---------------------------------------------------------------- 3.4 Dona Cida e o boné
    C = S.actor("cida", x=3500, facing=-1)
    C.z = 0.9
    C.arms(0, "give", 0.01, rs=68, re=18, ls=60, le=30, hand_l="grip")
    cart = S.prop("cart", 3500 - 330, fl - 104, z=1.1)
    t = S.t
    S.cut(t, 1700, 2280, 2400)
    tc = C.walk(t, 1560, speed=1.3)
    cart.move(t, tc - t, 1560 - 330, fl - 104, ease="sine")
    S.sfx(t + 0.2, "creak", 0.15)
    for i in range(int((tc - t) / 0.5)):
        S.sfx(t + 0.3 + i * 0.5, "step", 0.18)
    T.look(tc - 0.8, gx=0.9, gy=-0.1, head=0, turn=0.5)
    T.turn(tc - 0.5, 1)
    T.face(tc - 0.4, "happy")
    C.face(tc - 0.6, "happy")
    S.t = tc
    S.cut(S.t, 1280, 2250, 1500)
    C.arms(S.t, "relax", 0.3)
    S.say("cida", "Bom dia, Tião! Hoje é o seu grande dia, hein?", gap=0.2)
    # tira o boné pra cumprimentar... e solta
    t = S.t
    S.cut(t, 1080, 2250, 1100)
    T.pose(t, 0.3, rs=160, re=50)
    cap.place(t + 0.3, 0, 0)
    cap.attach(t + 0.3, T, "r", dy=-6, blend=0)
    cap.key(t + 0.3, 0, visible=1.0)
    T.key(t + 0.3, 0, cap=0.0)
    T.pose(t + 0.35, 0.3, rs=120, re=20)
    S.say("tiao", "Bom dia, Dona Cida!", gap=0.1, at=t + 0.3)
    T.face(t + 0.3, "grin")
    tr = t + 1.35
    T.pose(tr, 0.05, hand_r="open")
    cap.release(tr + 0.03, vy=-80, spin=120, stop_y=None)
    T.look(tr + 0.2, gx=0.1, gy=-1.0, head=-16)
    T.face(tr + 0.2, "shock")
    T.arms(tr + 0.3, "reach_up", 0.2)
    T.face(tr + 0.6, "determined")
    tl = T.jump(tr + 0.55, 0.5, up=0.3, down=0.28)
    T.arms(tl + 0.1, "rest", 0.4)
    T.face(tl + 0.2, "sad")
    S.move(tr + 0.2, 1.0, 1080, 1950, 1100)
    # ela olha o boné, olha o Tião
    S.t = tl + 0.5
    S.cut(S.t, 1560, 2120, 950)
    C.look(S.t, gx=0.0, gy=-1, head=-16)
    C.face(S.t, "surprised")
    C.look(S.t + 1.0, gx=-0.8, gy=0.3, head=4)
    C.face(S.t + 1.0, "bored")
    S.t += 1.7
    S.say("cida", "Que moda esquisita.", gap=0.4)
    # a estrela
    C.face(S.t, "happy")
    t0, t1 = S.say("cida", "A estrela tá lá na minha barraca, pendurada, brilhando. Passa lá!", gap=0.3)
    S.cut(t0, 1280, 2250, 1500)
    C.arms(t0 + 0.4, "point", 0.35, rs=95)
    C.turn(t0 + 0.3, -1)
    C.look(t0 + 0.4, gx=-0.9, gy=-0.3, head=-4)
    T.look(t0 + 0.7, gx=-0.9, gy=-0.2, head=-4, turn=-0.4)
    T.face(t0 + 0.8, "happy")
    C.turn(t1 - 0.9, 1)
    C.arms(t1 - 0.5, "relax", 0.3)
    T.look(t1 - 0.6, gx=0.9, gy=-0.1, head=0, turn=0.3)
    # o balão: esse ia subir de qualquer jeito
    t = S.t
    bal = S.prop("balloon", 0, 0, z=1.2, col="#F07D6A")
    bal.place(0, 1230, fl - 520)
    bal.key(0, 0, visible=0.0)
    bal.key(t + 0.3, 0, visible=1.0)
    S.cut(t, 1330, 2150, 1100)
    C.turn(t, -1)
    C.pose(t, 0.35, lean=25, rs=60, re=10)
    bal.attach(t + 0.35, C, "r", dy=-6, blend=0.0)
    C.pose(t + 0.5, 0.35, lean=0)
    C.turn(t + 0.9, 1)
    C.arms(t + 1.0, "give", 0.3, rs=75)
    C.face(t + 0.8, "grin")
    S.say("cida", "E toma, pra comemorar!", gap=0.2, at=t + 0.7)
    T.arms(t + 1.5, "give", 0.3, rs=70)
    bal.attach(t + 1.85, T, "r", dy=-6, blend=0.15)
    C.arms(t + 2.0, "relax", 0.3)
    T.pose(t + 2.0, 0.4, rs=40, re=40)
    T.face(t + 2.1, "happy")
    S.t = t + 2.6
    # olha o balão, olha pra câmera, solta
    t = S.t
    S.cut(t, 1050, 2050, 900)
    T.look(t, gx=0.1, gy=-1.0, head=-12)
    T.face(t + 0.2, "neutral")
    T.look(t + 1.0, gx=0.0, gy=0.0, head=0, turn=-0.6)
    T.face(t + 1.1, "smug")
    T.pose(t + 1.7, 0.05, hand_r="open")
    S.hush(t + 1.3, 0.8)
    bal.release(t + 1.75, vy=-20, g=0.1, wobble=18, spin=10, stop_y=None, whoosh=False)
    S.sfx(t + 1.75, "plim", 0.3)
    T.look(t + 2.0, gx=0.1, gy=-1.0, head=-12, turn=0)
    S.t = t + 2.7
    S.cut(S.t, 1250, 1900, 1500)
    T.arms(S.t, "shrug", 0.3)
    S.say("tiao", "Esse não conta.", gap=0.15)
    S.say("narrador", "Esse ia subir de qualquer jeito.", gap=0.3)
    C.turn(S.t, -1)
    tc = C.walk(S.t + 0.2, -700, speed=1.3)
    cart.move(S.t + 0.35, tc - S.t - 0.35, -700 - 330, fl - 104, ease="sine")
    S.cut(S.t, 1100, 2250, 1500)
    T.arms(S.t, "rest", 0.3)
    T.look(S.t + 0.3, gx=-0.9, gy=0.0, head=0, turn=-0.3)
    T.face(S.t + 0.4, "bored")
    S.t += 0.6
    S.say("narrador", "Uma bola. Um papel de bala. Um boné.", gap=0.3)
    S.t = max(S.t, tc - 2.0)

    # ---------------------------------------------------------------- 3.5 o espirro
    t = S.t
    # o pombo volta e pousa na cabeça dele
    hx, hy = T.rig.head_world(T.snapshot(t + 1.5))
    hr = T.rig.head_radius_px(T.snapshot(t + 1.5))
    pig.key(t, 0, sx=1.0)
    pig.place(t, -300, 1700)
    pig.move(t + 0.1, 1.4, hx - 10, hy - hr - 30, ease="out", arc=60)
    pig.key(t + 1.5, 0.1, fly=0.0)
    S.sfx(t + 1.5, "fof", 0.3)
    S.cut(t, 1000, 2100, 1100)
    T.look(t + 0.6, gx=-0.6, gy=-0.6, head=-6)
    T.look(t + 1.6, gx=0.0, gy=-1.0, head=0)
    T.face(t + 1.6, "annoyed")
    S.t = t + 2.4
    S.cut(S.t, hx, hy + 120, 800)
    # pena faz cócegas: a... a... ATCHIM!
    T.face(S.t, "worried")
    T.pose(S.t, 0.5, head_rot=-10, lean=-6)
    T.key(S.t + 0.2, 0.6, lid=0.5)
    t0, t1 = S.say("tiao", "A... a...", gap=0.1)
    T.pose(t1 - 0.2, 0.3, head_rot=-18, lean=-10)
    S.hush(t1 - 0.1, 1.0)
    ts = t1 + 0.35
    S.say("tiao", "Atchim!", gap=0.1, at=ts)
    T.pose(ts, 0.08, "out", head_rot=14, lean=18, squash=0.94)
    T.key(ts, 0.05, lid=1.0)
    T.pose(ts + 0.1, 0.3, squash=1.0)
    T.arms(ts, "panic", 0.1)
    T.key(ts + 0.25, 0.15, lid=0.0)
    S.cut(ts, 1050, 2050, 1400)
    # o pombo foge, a carteira escapa
    pig.key(ts, 0.05, fly=1.0)
    pig.move(ts + 0.05, 1.4, 3600, 1400, ease="in")
    S.sfx(ts + 0.05, "whoosh_up", 0.3)
    th = purse.release(ts + 0.08, vx=40, vy=-220, spin=200, stop_y=None)
    T.face(ts + 0.3, "shock")
    T.look(ts + 0.3, gx=0.1, gy=-1.0, head=-16)
    tj = ts + 0.5
    T.arms(tj, "reach_up", 0.15)
    T.face(tj, "grit")
    T.anticip(tj, 0.84, 0.12)
    T.key(tj + 0.12, 0.32, "out", lift=0.75 * u)
    purse.attach(tj + 0.42, T, "r", dy=-6, blend=0.06)
    S.sfx(tj + 0.44, "slap", 0.5)
    # cai sentado
    tland = tj + 0.44 + 0.3
    T.key(tj + 0.44, 0.3, "in", lift=0.0)
    T.key(tland, 0, y=sit_y(S, "tiao", fl), legs="sit")
    T.key(tland, 0.06, "out", squash=0.84)
    T.key(tland + 0.06, 0.3, "back", squash=1.0)
    S.sfx(tland, "thud", 0.7)
    T.arms(tland, "hug", 0.3)
    purse.attach(tland + 0.05, T, "l", dx=10, dy=-4, blend=0.25)
    T.face(tland + 0.2, "joy")
    T.look(tland + 0.2, gx=0.3, gy=0.2, head=4)
    S.move(tj, 0.5, 1050, 1900, 1400, ease="out")
    S.cut(tland + 0.05, 1050, 2350, 1300)
    S.t = tland + 0.5
    S.say("tiao", "Peguei!", gap=0.5)
    # levanta, amarra a carteira no pulso (por garantia) e segue pra feira
    t = S.t
    T.anticip(t, 0.9)
    T.key(t + 0.12, 0.35, "out", y=fl, legs="stand")
    S.cut(t + 0.5, 1050, 2200, 1000)
    T.arms(t + 0.6, "hold", 0.3)
    T.look(t + 0.6, gx=0.3, gy=0.8, head=10)
    T.face(t + 0.7, "determined")
    for i in range(3):
        S.sfx(t + 1.0 + i * 0.3, "zip", 0.25)
        T.pose(t + 1.0 + i * 0.3, 0.12, le=60, re=85)
        T.pose(t + 1.15 + i * 0.3, 0.12, le=70, re=75)
    ta = t + 2.1
    T.arms(ta, "rest", 0.3, ls=30, le=-10, hand_l="fist")
    tied_purse(S, T, purse, ta + 0.05)
    S.frame(ta, T, 1300, dy=-170)
    S.sfx(ta + 0.1, "whoosh_up", 0.25)
    T.look(ta + 0.3, gx=0.0, gy=-1.0, head=-10)
    T.face(ta + 0.5, "smug")
    S.t = ta + 0.6
    S.say("narrador", "Por garantia, ele amarrou a carteira no pulso.", gap=0.3)
    t = S.t
    T.turn(t, -1)
    S.cut(t, 1300, 2200, 2600)
    tw = T.walk(t + 0.2, -400, speed=1.1)
    S.t = t + 0.4
    S.say("narrador", "E lá na frente, a feira: o lugar onde as pessoas passam coisas de mão em mão.", gap=0.2)
    S.move(S.t - 3.0, 3.0, 700, 2250, 2000, ease="sine")
    S.end(0.6)
    return S
