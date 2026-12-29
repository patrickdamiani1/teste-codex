"""Capítulo 1 · "Nunca solte nada" (quarto)."""
import math
from scene import Seq, Custom
import props as PR


def ceiling_leftovers(S, with_sock=True):
    """Despertador, travesseiro e meia que ficaram no teto na abertura (continuidade)."""
    ce = S.set.ceil_y
    S.prop("clock", 1083, ce + 50, rot=180, z=0.6)
    S.prop("pillow", 930, ce + 58, rot=8, z=0.7)
    if with_sock:
        S.prop("sock", 655, ce + 46, rot=170, z=0.6)


def build(k=1.0):
    S = Seq("c1_quarto", "quarto", 1, "Nunca solte nada", k=k)
    st = S.set
    ce, fl = st.ceil_y, st.floor_y
    fan = S.prop("fan", *st.a("fan"), z=0.2, ang=0.0)
    fan.key(0, 200, "lin", ang=200 * 140)
    ceiling_leftovers(S)
    pu = st.ppm_at(1.5)
    poster = S.prop("poster", 2185, 830, z=-1, depth=1.5)
    door = S.prop("door", 2807, 1394, z=-0.5, depth=1.52, open=0.0)
    T = S.actor("tiao", x=1500, facing=1, outfit="pajama", feet="bare")
    T.z = 1
    B = S.actor("bia", x=2807, y=1394, scale=0.8, facing=-1, visible=0.0, hair="noband")
    B.z = 0.9

    # ---------------------------------------------------------------- 1.1 o cartaz
    S.frame(0, poster, 900, dy=40)
    T.look(0, gx=1, gy=-0.4, head=-6, turn=0.5)
    S.say("narrador", "E hoje era o pior dia possível pra isso.", gap=0.3)
    S.move(0.05, S.t - 0.3, 2185, 850, 800, ease="lin")          # zoom lento no cartaz
    S.cut(S.t - 0.2, 1850, 1050, 1700)
    T.face(S.t, "happy")
    t0, t1 = S.say("narrador", "O desenho do Tião ganhou o concurso do bairro.", gap=0.2)
    T.arms(t0 + 0.6, "point", 0.35, rs=110)
    S.frame(t1, poster, 650, dx=60, dy=60)
    t_car = t1
    S.say("narrador", "O prêmio: colocar a estrela no alto da árvore de Natal da praça.", gap=0.3)
    S.move(t_car + 0.05, S.t - 0.3 - t_car, 2215, 850, 560, ease="lin")
    S.frame(S.t - 0.2, T, 1300, dy=-40)
    T.arms(S.t - 0.2, "rest", 0.3)
    T.look(S.t - 0.1, gx=0.3, gy=0, head=0, turn=0.2)
    T.face(S.t, "grin")
    t0, t1 = S.say("tiao", "É fácil. É só subir lá em cima...", gap=0.15)
    T.arms(t0 + 0.3, "point_up", 0.35)
    t0, t1 = S.say("tiao", "e soltar a estrela.", gap=0.6)
    # congela
    S.hush(t1 + 0.05, 1.4)
    S.frame(t1 + 0.15, T, 720, dy=-20)
    T.look(t1 + 0.3, gx=0.2, gy=-1, head=-10)
    T.face(t1 + 0.45, "shock")
    S.sfx(t1 + 0.5, "sting_sad", 0.7)
    S.t = t1 + 1.4
    t0, t1 = S.say("tiao", "...soltar.", gap=0.5)
    T.face(t0, "worried")

    # ---------------------------------------------------------------- 1.2 trocar de roupa
    S.wide(S.t - 0.2)
    T.arms(S.t - 0.2, "relax", 0.4)
    T.face(S.t, "determined")
    T.look(S.t, gx=0, gy=0, head=0, turn=0.0)
    S.say("narrador", "Primeiro desafio: trocar de roupa.", gap=0.1)
    t = S.t
    # tira a camiseta do pijama pela cabeça
    T.arms(t, "up", 0.4, hand_l="grip", hand_r="grip")
    shirt = S.prop("shirt", *T.rig.head_world(T.snapshot(t)), z=1.5, visible=0.0)
    shirt.key(t + 0.35, 0, visible=1.0)
    shirt.attach(t + 0.35, T, "r", dx=-20, dy=-30, blend=0.0)
    T.key(t + 0.35, 0, outfit="casual")          # camiseta saiu: por baixo, o moletom
    t += 0.75
    fx, fy = st.a("fan")
    sx, sy = shirt.pos(t)
    fl_t = math.sqrt(2 * (sy - fy) / (9.8 * 0.62 * st.ppm))
    hit = shirt.release(t, stop_y=fy + 10, vx=(fx - sx) / fl_t, spin=200, land_rot=0)
    T.arms(t, "relax", 0.3)
    T.look(t + 0.1, gx=0.4, gy=-1, head=-14)
    T.face(t + 0.2, "surprised")
    shirt.key(hit, 0, visible=0.0)

    def shirt_orbit(canvas, tt):
        if tt < hit:
            return
        ang = fan.get("ang", tt)
        a = math.radians(ang)
        R = st.ppm * 0.5
        x, y = fx + math.cos(a) * R * 0.5, fy + 18 + math.sin(a) * R * 0.09
        canvas.save(); canvas.translate(x, y); canvas.rotate(math.sin(a) * 25)
        canvas.scale(0.7 + 0.3 * abs(math.cos(a)), 0.8)
        PR.DRAW["shirt"](canvas, st.ppm, {})
        canvas.restore()
    S.custom(shirt_orbit, z=0.3)
    S.frame(hit - 0.15, (fx, fy + 120), 900)
    S.sfx(hit, "fof", 0.7)
    S.sfx(hit + 0.1, "zip", 0.4)
    S.t = hit + 1.6
    S.frame(S.t - 0.1, T, 1150, dy=-30)
    T.face(S.t, "annoyed")
    T.arms(S.t, "shrug", 0.3)
    t0, t1 = S.say("tiao", "Ah, qual é!", gap=0.4)
    T.arms(t1, "relax", 0.3)
    # meia 1: solta pra calçar
    t = S.t
    sock1 = S.prop("sock", T.get("x", t) + 120, fl - 20, rot=90, z=1.6)
    T.look(t, gx=0.6, gy=1, head=12)
    T.pose(t + 0.1, 0.35, lean=40, rs=60, re=10)
    sock1.attach(t + 0.4, T, "r", dy=10, blend=0.12)
    T.pose(t + 0.5, 0.35, lean=15, rs=30, re=40, rt=60, rk=70)
    S.cut(t + 0.6, T.get("x", t) + 50, fl - 260, 1100)
    t += 1.3
    T.pose(t, 0.08, hand_r="open")
    h1 = sock1.release(t, vy=-80)
    T.look(t + 0.1, gx=0.3, gy=-1, head=-12)
    T.pose(t + 0.1, 0.3, lean=0, rt=0, rk=0)
    T.face(t + 0.15, "annoyed")
    t = h1 + 0.6
    # meia 2: segura com os dentes
    S.frame(t, T, 1000, dy=-20)
    sock2 = S.prop("sock", T.get("x", t) + 120, fl - 20, rot=90, z=1.6)
    T.look(t, gx=0.6, gy=1, head=12)
    T.pose(t + 0.1, 0.35, lean=40, rs=60, re=10)
    sock2.attach(t + 0.4, T, "r", dy=10, blend=0.12)
    T.pose(t + 0.55, 0.35, lean=0, rs=40, re=120)
    sock2.attach(t + 0.9, T, "mouth", dx=4, dy=4, rot=-80, blend=0.15)
    T.arms(t + 1.0, "relax", 0.3)
    T.face(t + 0.9, "smug")
    T.look(t + 1.0, gx=1, gy=0, head=0)
    t += 1.6
    # dobra e enfia o pé na meia
    T.pose(t, 0.4, lean=55, rt=85, rk=40, head_rot=20)
    T.key(t + 0.45, 0, feet="sock")
    sock2.key(t + 0.45, 0, visible=0.0)
    S.sfx(t + 0.45, "zip", 0.5)
    T.pose(t + 0.55, 0.35, lean=0, rt=0, rk=0, head_rot=0)
    t += 1.0
    T.arms(t, "cheer", 0.3, ease="back")
    T.face(t, "joy")
    T.jump(t, 0.15)
    S.sfx(t + 0.1, "sting_up", 0.6)
    S.t = t + 0.9
    S.wide(S.t - 0.3, w=2600)
    S.say("narrador", "Regra número um: nunca, jamais, soltar nada.", gap=0.3)
    T.arms(S.t - 1.0, "relax", 0.4)
    T.face(S.t - 1.0, "determined")

    # ---------------------------------------------------------------- 1.3 Bia e o elástico
    t = S.t
    door.key(t, 0.35, "out", open=1.0)
    S.sfx(t, "door", 0.7)
    B.key(t + 0.2, 0, visible=1.0)
    T.look(t + 0.2, gx=1, gy=0, head=0, turn=0.5)
    # Bia sai da porta e vem para o palco
    B.key(t + 0.3, 1.1, "io", y=fl, scale=1.0, x=2350)
    door.key(t + 1.4, 0.4, open=0.0)
    S.cut(t + 0.4, 2100, 1050, 2000)
    S.t = t + 1.3
    B.face(S.t, "bored")
    B.arms(S.t, "phone")
    phone = S.prop("phone", 0, 0, z=1.8)
    phone.attach(0, B, "r", dy=6, blend=0.0)
    t0, t1 = S.say("bia", "Tião, você viu meu...", gap=0.2)
    S.frame(t1, B, 900, dy=-20)
    B.look(t1, gx=-0.3, gy=0.6, head=6)
    B.arms(t1, "rest", 0.3)
    phone.attach(t1, B, "l", dy=6, blend=0.2)
    t0, t1 = S.say("bia", "ah, tá aqui.", gap=0.3)
    # o elástico estava no pulso; ela estica com as duas mãos, bem longe
    el_t0 = S.t
    B.arms(el_t0, "stretch", 0.6)
    B.face(el_t0, "smug")
    B.pose(el_t0, 0.6, reach=1.0)
    B.pose(el_t0 + 0.6, 0.7, "io", reach=2.6)                     # estica (desenho animado)
    S.sfx(el_t0 + 0.6, "stretch", 0.7)
    S.cut(el_t0 + 0.2, 2200, 1100, 2400)

    def elastic_line(canvas, tt):
        if tt < el_t0 or tt > el_end:
            return
        p = S._actor_pose(B, tt)
        a = B.rig.hand_world(p, "l")
        b = B.rig.hand_world(p, "r")
        import skia
        from rig import P_line
        th = max(4, 14 - abs(b[0] - a[0]) / 120)
        canvas.drawLine(a[0], a[1], b[0], b[1], P_line(th + 6, "#321A38"))
        canvas.drawLine(a[0], a[1], b[0], b[1], P_line(th, "#FFC94A"))
    S.custom(elastic_line, z=1.95)
    S.t = el_t0 + 1.4
    t0, t1 = S.say("bia", "Elástico importado. Estica até o fim do corredor e volta inteirinho.", gap=0.25)
    S.frame(t1, T, 900, dy=-20)
    T.face(t1, "grin")
    T.look(t1, gx=1, gy=-0.2, head=-4, turn=0.6)
    t0, t1 = S.say("tiao", "Ia dar um estilingue incrível.", gap=0.25)
    S.frame(t1, B, 900, dy=-20)
    B.face(t1, "annoyed")
    t0, t1 = S.say("bia", "Nem pensa. Se ele sumir, você some junto.", gap=0.2)
    # solta uma ponta: TOIM, volta e prende o rabo de cavalo
    el_end = S.t
    B.pose(el_end, 0.12, "out", reach=1.0)
    B.arms(el_end, "rest", 0.2)
    B.key(el_end + 0.15, 0, hair="normal")
    S.sfx(el_end, "toim", 0.9)
    B.anticip(el_end + 0.05, 0.94)
    S.cut(el_end, 2150, 1050, 1900)
    S.t = el_end + 0.8
    # Bia nota o teto
    B.look(S.t, gx=-0.2, gy=-1, head=-14)
    B.face(S.t + 0.2, "surprised")
    S.frame(S.t + 0.3, (1300, ce + 260), 2000)
    S.t += 0.9
    S.say("bia", "Por que tem um despertador no teto?", gap=0.25)
    S.cut(S.t - 0.1, 1900, 1100, 2100)
    T.face(S.t, "neutral")
    T.arms(S.t, "shrug", 0.3)
    t0, t1 = S.say("tiao", "Tudo que eu solto cai pra cima.", gap=0.5)
    T.arms(t1, "relax", 0.3)
    B.look(t1 - 0.3, gx=-1, gy=0, head=0)
    B.face(t1 - 0.2, "bored")
    S.frame(t1, B, 950, dy=-20)
    t0, t1 = S.say("bia", "Tá. Tem pão na cozinha.", gap=0.2)
    # o celular escorrega... e cai NO CHÃO
    t = S.t
    B.pose(t, 0.1, hand_l="open")
    ph_hit = phone.release(t, up=False, stop_y=fl - 10, spin=300, land_rot=90, whoosh=False)
    S.frame(t + 0.15, (B.get("x", t) - 60, fl - 150), 900)
    B.look(t + 0.1, gx=-0.3, gy=1, head=12)
    t = ph_hit + 0.5
    B.pose(t, 0.35, lean=40, ls=60, le=10)
    phone.attach(t + 0.35, B, "l", dy=6, blend=0.12)
    B.pose(t + 0.45, 0.35, lean=0)
    B.arms(t + 0.5, "rest", 0.3)
    S.cut(t + 0.6, 2100, 1050, 2200)
    t += 1.1
    B.turn(t, 1.0)
    tw = B.walk(t + 0.1, 3600, speed=1.3)
    S.t = t + 0.7
    S.frame(S.t, T, 900, dy=-20)
    T.face(S.t, "sad")
    T.look(S.t, gx=1, gy=0.3, head=6)
    S.say("tiao", "Só comigo...", gap=0.4)
    # porta: segura a maçaneta... e solta. Ela continua no lugar.
    t = S.t
    S.wide(t, w=2700)
    T.face(t, "determined")
    ta = T.walk(t, 2690, speed=1.1)
    T.arms(ta, "give", 0.3, rs=75)
    T.look(ta, gx=1, gy=-0.2, head=-3)
    S.frame(ta + 0.2, (2760, 1180), 900)
    T.face(ta + 0.5, "worried")
    S.hush(ta + 0.5, 1.0)
    t = ta + 1.3
    T.pose(t, 0.08, hand_r="open")
    T.arms(t + 0.1, "relax", 0.3)
    T.look(t + 0.1, gx=0.6, gy=-0.6, head=-6)
    S.sfx(t + 0.1, "tik", 0.3)
    S.t = t + 0.9
    T.face(S.t - 0.3, "happy")
    T.look(S.t - 0.3, gx=-0.4, gy=0, head=0, turn=0.8)
    S.frame(S.t - 0.2, T, 850, dy=-20)
    S.say("tiao", "Ufa. Porta não conta.", gap=0.3)
    t = S.t
    S.wide(t, w=2600)
    door.key(t, 0.35, "out", open=1.0)
    S.sfx(t, "door", 0.6)
    T.key(t + 0.3, 0.6, "io", y=1394, scale=0.8, x=2807)
    T.key(t + 0.85, 0, visible=0.0)
    door.key(t + 1.1, 0.35, open=0.0)
    S.t = t + 0.2
    S.say("narrador", "Até ali, tudo sob controle. Até a hora do café.", gap=0.4)
    S.end(0.2)
    return S
