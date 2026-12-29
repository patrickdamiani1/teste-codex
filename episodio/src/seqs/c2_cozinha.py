"""Capítulo 2 · "Chuva de cereal" (cozinha → sala → porta da rua)."""
import math, random
import skia
from scene import Seq
from rig import P_line, P_fill
import props as PR


def sit_y(S, actor_key, seat_y):
    from rig import SPECS
    sp = SPECS[actor_key]
    unit = S.set.ppm * sp["height_m"] / 100
    return seat_y - sp["hip_y"] * unit


def build(k=1.0):
    S = Seq("c2_cozinha", "cozinha", 2, "Chuva de cereal", k=k)
    st = S.set
    ce, fl = st.ceil_y, st.floor_y
    tbl = st.a("table_top")[1]
    seat = st.a("chair_l")[1]
    T = S.actor("tiao", x=-150, facing=1)
    T.z = 1.0
    B = S.actor("bia", x=2217, y=sit_y(S, "bia", seat), facing=-1, legs="sit")
    B.z = 0.8
    B.arms(0, "phone", 0.01)
    B.face(0, "bored")
    B.look(0, gx=0.4, gy=0.7, head=10)
    phone = S.prop("phone", 0, 0, z=1.9)
    phone.attach(0, B, "r", dy=6, blend=0)
    bowl = S.prop("bowl", 1420, tbl - 8, z=2.0)
    box = S.prop("cereal_box", 1290, tbl - 68, z=2.1)
    milk = S.prop("milk", 1210, tbl - 58, z=2.1)
    plate = S.prop("plate", 1560, tbl - 4, z=2.0)
    spoon = S.prop("spoon", 1500, tbl - 6, rot=90, z=2.05)

    # ---------------------------------------------------------------- entra e senta
    S.wide(0)
    t = T.walk(0.2, 983, speed=1.3)
    T.face(t - 0.5, "happy")
    T.anticip(t, 0.9)
    T.key(t + 0.12, 0.35, "out", y=sit_y(S, "tiao", seat), legs="sit")
    T.look(t + 0.3, gx=0.8, gy=0.4, head=6)
    S.t = t + 0.9
    # despeja o cereal
    t = S.t
    S.frame(t, (1330, tbl - 120), 1300)
    T.pose(t, 0.3, rs=55, re=40, lean=10)
    box.attach(t + 0.3, T, "r", dy=-20, rot=0, blend=0.2)
    T.pose(t + 0.6, 0.35, rs=75, re=30)
    box.attach(t + 0.6, T, "r", dy=-20, rot=0, blend=0.0)
    tp0 = t + 0.95
    T.pose(tp0, 0.3, rs=82, re=40)
    box.attach(tp0, T, "r", dy=-25, rot=120, blend=0.25)
    S.sfx(tp0 + 0.3, "pour", 0.4)
    rng = random.Random(3)
    flakes = []
    for i in range(46):
        ti = tp0 + 0.3 + i * 0.028
        bx, by = box.pos(ti)
        f = S.prop("flake", bx + 30 + rng.uniform(-14, 14), by + 20, z=2.2, visible=0.0)
        f.key(ti, 0, visible=1.0)
        f.place(ti, bx + 30 + rng.uniform(-14, 14), by + 20)
        f.release(ti, vx=rng.uniform(-70, 70), vy=rng.uniform(-200, 0), sfx=False, whoosh=False, spin=rng.uniform(-400, 400))
        f.shadow_ceiling = False
        flakes.append(f)
    S.sfx(tp0 + 0.3, "whoosh_up", 0.5)
    S.sfx(tp0 + 0.8, "patter", 0.9)
    S.cut(tp0 + 0.55, 1350, 700, 2000)
    T.look(tp0 + 0.6, gx=0.3, gy=-1, head=-14)
    T.face(tp0 + 0.7, "surprised")
    S.t = tp0 + 1.9
    S.say("narrador", "Detalhe importante: despejar, tecnicamente, é soltar.", gap=0.3)
    # olha a caixa vazia, o leite, a câmera
    t = S.t - 0.6
    S.frame(t, T, 900, dy=-30)
    T.pose(t, 0.3, rs=55, re=70)
    box.attach(t, T, "r", dy=-25, rot=0, blend=0.25)
    T.look(t + 0.2, gx=1, gy=0.2, head=4)
    T.face(t + 0.2, "neutral")
    T.look(t + 1.0, gx=1, gy=0.7, head=10)
    T.look(t + 1.8, gx=0, gy=0, head=0, turn=-0.56)          # olha pra câmera
    T.face(t + 1.8, "bored")
    t += 2.9
    # deixa a caixa na mesa (sem soltar: encosta e a caixa fica...) -> põe a caixa debaixo do braço
    box.key(t, 0, visible=0.0)
    T.look(t, gx=0.8, gy=0.5, head=6, turn=0)
    T.pose(t, 0.3, rs=60, re=30)
    milk.attach(t + 0.3, T, "r", dy=-20, blend=0.2)
    T.face(t + 0.3, "determined")
    S.wide(t + 0.4)
    tm = t + 0.9
    T.pose(tm, 0.35, rs=85, re=35)
    milk.attach(tm, T, "r", dy=-25, rot=115, blend=0.3)
    tm_end = tm + 3.2
    S.sfx(tm + 0.3, "pour", 0.6)
    S.sfx(tm + 1.5, "pour", 0.5)
    pud = S.prop("puddle", 1330, ce + 2, z=0.4, w=0.05)
    pud.key(tm + 0.5, 2.6, "out", w=0.55)

    def milk_stream(canvas, tt):
        if tt < tm + 0.3 or tt > tm_end + 0.3:
            return
        mx, my = milk.pos(tt)
        sx, sy = mx + 28, my - 10
        top = ce + 6
        grow = min(1.0, (tt - (tm + 0.3)) / 0.35)
        shrink = max(0.0, (tt - tm_end) / 0.3)
        y_top = sy + (top - sy) * grow
        y_bot = sy + (top - sy) * shrink
        path = skia.Path()
        path.moveTo(sx, y_bot)
        cx = sx + 40 * math.sin(tt * 9)
        path.cubicTo(sx + 50, y_bot - 60, cx, (y_bot + y_top) / 2, 1330 + 15 * math.sin(tt * 7), y_top)
        canvas.drawPath(path, P_line(24, "#321A38"))
        canvas.drawPath(path, P_line(16, "#FBF8F3"))
    S.custom(milk_stream, z=2.15)
    # gotas pingando pra cima
    for i in range(7):
        td = tm + 0.6 + i * 0.4
        d = S.prop("drop", 1290 + i * 13, 0, z=2.2, visible=0.0, rot=180)
        x0, y0 = milk.pos(td)
        d.place(td, x0 + 30 + rng.uniform(-30, 30), y0 - rng.uniform(40, 200), rot=180)
        d.key(td, 0, visible=1.0)
        d.release(td, vy=-150, spin=0, land_rot=180, sfx=False, whoosh=False)
        d.key(td + 1.5, 0, visible=0.0)
        S.sfx(td + 0.5, "drip", 0.4)
    S.frame(tm + 1.1, (1330, ce + 220), 1100)
    S.t = tm + 1.6
    S.frame(S.t, B, 1000, dy=-30)
    S.say("bia", "Tá chovendo pra cima de novo?", gap=0.2)
    S.frame(S.t - 0.1, T, 1000, dy=-30)
    T.look(S.t - 0.1, gx=1, gy=0, head=0)
    T.face(S.t, "smug")
    S.say("tiao", "Só um pouquinho.", gap=0.3)
    S.t = max(S.t, tm_end + 0.4)
    T.pose(S.t - 0.3, 0.3, rs=60, re=30)
    milk.attach(S.t - 0.3, T, "r", dy=-20, rot=0, blend=0.25)

    # ---------------------------------------------------------------- comendo no teto
    t = S.t + 0.2
    milk.key(t, 0, visible=0.0)
    S.wide(t)
    T.key(t, 0.3, "out", y=fl, legs="stand")
    stool = S.prop("stool", -200, fl, z=0.9, h=0.5)
    T.face(t + 0.3, "determined")
    t = T.walk(t + 0.4, 300, speed=1.6)
    stool.attach(t, T, "r", dx=0, dy=60, blend=0.2)
    T.arms(t, "hold", 0.25)
    t = T.walk(t + 0.3, 1450, speed=1.6)
    # põe o banquinho na mesa e sobe
    stool.move(t, 0.35, 1600, tbl, rot=0)
    T.arms(t + 0.35, "relax", 0.2)
    spoon.attach(t + 0.5, T, "r", dy=6, rot=0, blend=0.2)
    top = tbl - 0.5 * st.ppm
    T.anticip(t + 0.6, 0.86, 0.14)
    T.key(t + 0.74, 0.22, "out", x=1560, y=top - 120)
    T.key(t + 0.96, 0.22, "in", x=1600, y=top)
    T.key(t + 1.18, 0.06, "out", squash=0.88)
    T.key(t + 1.24, 0.25, "back", squash=1.0)
    S.sfx(t + 1.18, "tok", 0.6)
    t += 1.9
    S.frame(t, (1600, ce + 300), 1300)
    T.pose(t, 0.4, head_rot=-28)
    T.look(t, gx=0.2, gy=-1)
    T.arms(t + 0.1, "mouth", 0.3, rs=60, re=110)
    T.face(t + 0.4, "joy")
    for i in range(5):
        S.sfx(t + 0.6 + i * 0.45, "tik", 0.3)
        T.pose(t + 0.6 + i * 0.45, 0.12, squash=1.03)
        T.pose(t + 0.75 + i * 0.45, 0.12, squash=1.0)
    S.t = t + 1.2
    B.look(S.t - 0.4, gx=-0.5, gy=-0.8, head=-12)
    B.arms(S.t - 0.4, "phone", 0.3, rs=70, re=60)
    S.frame(S.t, B, 1000, dy=-20)
    B.face(S.t, "grin")
    S.say("bia", "Isso vai viralizar.", gap=0.3)
    S.sfx(S.t - 0.2, "tik", 0.5)

    # ---------------------------------------------------------------- a torrada
    t = S.t
    S.wide(t)
    T.face(t, "happy")
    T.pose(t, 0.3, head_rot=0)
    T.anticip(t + 0.3, 0.9, 0.12)
    T.key(t + 0.42, 0.2, "out", x=1450, y=top - 100)
    T.key(t + 0.62, 0.3, "in", x=1300, y=fl)
    T.key(t + 0.92, 0.06, "out", squash=0.86)
    T.key(t + 0.98, 0.25, "back", squash=1.0)
    S.sfx(t + 0.92, "thud", 0.5)
    stool.key(t + 0.5, 0, visible=1.0)
    spoon.place(t + 0.95, 1500, tbl - 6, rot=90)
    T.arms(t + 1.0, "rest", 0.2)
    t += 1.6
    # torradeira: a torrada pula e cai normalmente no prato
    tx, ty = st.a("toaster_slot")
    toast = S.prop("toast", tx, ty, z=-0.2, butter=0.0)
    S.sfx(t, "toaster", 0.8)
    toast.move(t, 0.9, 1560, tbl - 30, rot=360, ease="lin", arc=500)
    toast.z = 2.3
    S.sfx(t + 0.9, "fof", 0.5)
    T.look(t, gx=-0.6, gy=-0.6, head=-6, turn=-0.2)
    T.look(t + 0.5, gx=0.8, gy=0.4, head=6, turn=0.4)
    S.cut(t + 0.45, 1450, 900, 1300)
    t += 1.4
    T.pose(t, 0.3, rs=70, re=20, lean=10)
    toast.attach(t + 0.3, T, "r", dy=-10, blend=0.2)
    T.pose(t + 0.4, 0.3, lean=0, rs=50, re=70)
    toast.key(t + 0.9, 0.3, butter=1.0)
    S.sfx(t + 0.9, "zip", 0.3)
    T.face(t + 0.8, "happy")
    t += 1.5
    # larga no prato... e ela sobe
    T.pose(t, 0.3, rs=75, re=25)
    T.pose(t + 0.32, 0.05, hand_r="open")
    S.frame(t + 0.2, T, 1200, dy=-120)
    S.hush(t, 0.6)
    th = toast.release(t + 0.35, vy=-60, spin=90, land_rot=180)
    T.look(t + 0.45, gx=0.4, gy=-1, head=-12)
    T.face(t + 0.45, "surprised")
    # salta e morde no ar
    T.face(t + 0.6, "determined")
    tj = t + 0.6
    T.jump(tj, 0.75, up=0.32, down=0.3)
    toast.attach(tj + 0.38, T, "mouth", dx=6, dy=0, rot=0, blend=0.06)
    S.sfx(tj + 0.42, "pop", 0.7)
    T.face(tj + 0.42, "joy")
    S.t = tj + 1.3
    S.say("narrador", "Ele estava aprendendo.", gap=0.5)
    S.end(0.0)
    return S


def build_sala(k=1.0):
    S = Seq("c2_sala", "sala", 2, "A casa", k=k)
    st = S.set
    ce, fl = st.ceil_y, st.floor_y
    T = S.actor("tiao", x=1300, facing=-1)
    T.z = 1.0
    remote = S.prop("remote", 1180, 1290, rot=90, z=1.2)
    cush = S.prop("cushion", 1050, 1270, z=0.6, col="#3FB8AC")
    snk = S.prop("sneaker", 1500, fl - 25, z=1.3)
    # museu já cheio no teto (aparece no plano geral)
    museum = []
    rng = random.Random(8)
    kinds = [("book", {"col": "#F08A78"}), ("cushion", {"col": "#FFC94A"}), ("teddy", {}), ("book", {"col": "#3FB8AC"}),
             ("sock", {}), ("cushion", {"col": "#F08A78"}), ("ball", {}), ("book", {"col": "#B5E0DA"}),
             ("sneaker", {}), ("teddy", {}), ("remote", {}), ("cushion", {"col": "#3FB8AC"})]
    for i, (kd, kw) in enumerate(kinds):
        x = 300 + i * 230 + rng.uniform(-40, 40)
        p = S.prop(kd, x, ce + PR.HALF_H.get(kd, 0.1) * st.ppm, rot=180 + rng.uniform(-25, 25), z=0.3, visible=0.0, **kw)
        museum.append(p)

    S.frame(0, T, 1500, dy=-60)
    S.say("narrador", "Mas a casa estava aprendendo mais rápido.", gap=0.1)
    # controle remoto
    t = S.t
    S.frame(t, (1150, 1150), 1100)
    remote.attach(0, T, "r", dy=6, rot=90, blend=0)
    T.arms(0, "give", 0.01)
    T.pose(t, 0.3, lean=25, rs=60, re=10)
    T.pose(t + 0.35, 0.05, hand_r="open")
    rh = remote.release(t + 0.4, vy=-100, land_rot=200)
    T.pose(t + 0.5, 0.3, lean=0)
    T.look(t + 0.5, gx=0.2, gy=-1, head=-14)
    T.face(t + 0.6, "annoyed")
    t = rh + 0.5
    # almofada: ajeita e solta
    S.frame(t, (1050, 1050), 1200)
    T.look(t, gx=0.8, gy=0.5, head=6)
    T.pose(t, 0.3, lean=30, rs=70, re=10)
    cush.attach(t + 0.3, T, "r", dy=10, blend=0.15)
    T.pose(t + 0.45, 0.25, lean=10, rs=45, re=40)
    T.pose(t + 0.8, 0.05, hand_r="open")
    chh = cush.release(t + 0.85, vy=-50, land_rot=170)
    T.look(t + 0.95, gx=0.2, gy=-1, head=-14)
    T.face(t + 1.0, "sad")
    t = chh + 0.4
    # tênis velho: chuta... não, pega e joga no canto
    S.frame(t, (1450, 1150), 1200)
    T.turn(t, 1)
    T.look(t + 0.2, gx=0.8, gy=0.8, head=10)
    T.pose(t + 0.3, 0.3, lean=40, rs=60, re=10)
    snk.attach(t + 0.6, T, "r", dy=10, blend=0.15)
    T.pose(t + 0.7, 0.3, lean=0, rs=120, re=20)
    T.pose(t + 1.1, 0.05, hand_r="open")
    T.pose(t + 1.1, 0.15, rs=70, re=0)
    sh = snk.release(t + 1.15, vx=120, vy=-200, land_rot=160)
    T.look(t + 1.2, gx=0.3, gy=-1, head=-14)
    T.face(t + 1.25, "shock")
    t = sh + 0.3
    # plano geral: o teto da sala lotado
    for p in museum:
        p.key(t, 0, visible=1.0)
    S.hush(t - 0.2, 0.6)
    S.wide(t)
    T.arms(t, "relax", 0.3)
    T.look(t, gx=0, gy=-1, head=-16, turn=0)
    S.t = t + 0.5
    S.say("narrador", "Em dez minutos, o teto da casa virou um museu.", gap=0.3)
    S.move(S.t - 2.0, 3.0, 1600, 700, 2200, ease="sine")
    # Bia entra
    B = S.actor("bia", x=3500, facing=-1)
    B.z = 0.9
    bag = S.prop("trash_bag", 0, 0, z=1.6)
    purse = S.prop("purse", 0, 0, z=1.7)
    t = S.t
    tb = B.walk(t, 2100, speed=1.5)
    B.arms(t, "hold", 0.01, ls=20, le=40, rs=40, re=30)
    bag.attach(0, B, "r", dy=50, blend=0)
    purse.attach(0, B, "l", dy=6, blend=0)
    S.cut(t + 0.4, 1950, 1150, 2000)
    T.turn(t + 0.5, 1)
    T.look(t + 0.6, gx=1, gy=0, head=0, turn=0.4)
    B.look(tb - 0.4, gx=-0.3, gy=-1, head=-12)
    B.face(tb - 0.2, "smug")
    S.t = tb + 0.2
    S.say("bia", "A mãe vai amar.", gap=0.3)
    B.look(S.t - 0.3, gx=-1, gy=0.2, head=4)
    S.frame(S.t, B, 1000, dy=-30)
    B.face(S.t, "bored")
    S.say("bia", "Faz um favor? Leva o lixo e passa na feira.", gap=0.15)
    S.frame(S.t, (1850, 1150), 1700)
    t0, t1 = S.say("bia", "Compra laranja com a Dona Cida.", gap=0.3)
    # entrega: saco de lixo e carteirinha nas mãos dele
    B.walk(t0, 1650, speed=1.0)
    B.arms(t0 + 0.6, "give", 0.3, ls=60, le=10)
    T.arms(t0 + 0.8, "hold", 0.3)
    bag.attach(t1 - 0.1, T, "r", dy=50, blend=0.25)
    purse.attach(t1 - 0.1, T, "l", dy=6, blend=0.25)
    T.face(t1, "worried")
    B.arms(t1 + 0.2, "rest", 0.3)
    S.t = t1 + 0.4
    S.frame(S.t, T, 900, dy=-30)
    T.look(S.t, gx=0.5, gy=0.9, head=8)
    S.t += 1.4
    S.end(0.0)
    return S


def sky_clouds(st, n=5, y0=None, y1=None, seed=3):
    """Nuvens suaves que derivam devagar no céu (desenho de fundo)."""
    import random as _r
    rnd = _r.Random(seed)
    y0 = 300 if y0 is None else y0
    y1 = st.horizon - 700 if y1 is None else y1
    cl = [(rnd.uniform(0, st.W), rnd.uniform(y0, y1), rnd.uniform(0.7, 1.4), rnd.uniform(6, 14)) for _ in range(n)]

    def fn(c, t):
        p = skia.Paint(AntiAlias=True, Color=skia.Color4f(1, 1, 1, 0.55))
        for x, y, s, v in cl:
            xx = (x + v * t) % (st.W + 600) - 300
            for ox, oy, r in ((0, 0, 90), (-95, 25, 65), (95, 22, 70), (40, -40, 70), (-45, -30, 60)):
                c.drawCircle(xx + ox * s, y + oy * s, r * s, p)
    return fn


def build_porta(k=1.0):
    S = Seq("c2_porta", "rua", 2, "A porta da rua", k=k)
    st = S.set
    dx, dy = st.at(2.0, 0.12, depth=2.5)
    mx, my = st.at(2.0, 2.3, depth=2.0)
    T = S.actor("tiao", x=dx, y=dy, scale=st.ppm_at(2.5) / st.ppm, facing=-1)
    T.z = 1
    T.ground_y = dy
    T.arms(0, "hold", 0.01)
    S.custom(sky_clouds(st), z=-5)
    bag = S.prop("trash_bag", 0, 0, z=1.5, depth=2.5)
    bag.attach(0, T, "r", dy=40, blend=0)
    purse = S.prop("purse", 0, 0, z=1.6, depth=2.5)
    purse.attach(0, T, "l", dy=5, blend=0)
    S.cut(0, dx - 150, dy - 400, 1500)
    # deixa o saco no chão da calçada
    t = 0.6
    T.pose(t, 0.35, lean=35, rs=40, re=20)
    T.pose(t + 0.4, 0.05, hand_r="open")
    stop = my + PR.HALF_H["trash_bag"] * st.ppm_at(2.0)
    hb = bag.release(t + 0.45, stop_y=stop, vy=-60, land_rot=180)
    T.pose(t + 0.55, 0.3, lean=0)
    T.arms(t + 0.6, "hold", 0.3, rs=-5, re=10, hand_r="open")
    T.look(t + 0.6, gx=0.2, gy=-1, head=-14)
    T.face(t + 0.7, "annoyed")
    S.frame(hb - 0.3, (mx, my + 180), 1000)
    S.t = hb + 0.6
    S.cut(S.t - 0.2, dx - 60, (my + dy) / 2 - 60, 1500)
    S.say("narrador", "Dentro de casa, pelo menos, tudo para no teto. Mas lá fora...", gap=0.3)
    # olha pro céu aberto
    t = S.t
    T.look(t, gx=0.2, gy=-1, head=-18)
    T.face(t + 0.2, "scared")
    S.move(t, 2.4, dx - 200, 900, 3000, ease="io")
    S.hush(t, 2.8)
    S.sfx(t + 0.2, "whoosh_up", 0.3)
    S.t = t + 2.6
    S.frame(S.t, T, 800, dy=-20)
    S.say("tiao", "...lá fora não tem teto.", gap=0.6)
    S.sfx(S.t - 0.4, "sting_sad", 0.6)
    S.end(0.4)
    return S
