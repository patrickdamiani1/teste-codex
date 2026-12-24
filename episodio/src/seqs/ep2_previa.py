"""EP02 · prévia curta: a casa antes, o Tião no corpo do Roberto e a casa depois."""
import skia
from scene import Seq, Custom, SetInfo, W, H
from rig import P_fill

# garrafas e latas: (x em metros, profundidade, rotação, tipo, cor)
LIXO = [(-2.3, -0.55, 90, "bottle", 0), (-1.95, -0.2, 0, "bottle", 1), (-0.75, -0.75, 78, "bottle", 0),
        (-0.35, 0.25, 0, "bottle", 0), (-0.18, 0.3, 0, "can", 0), (0.35, -0.6, 100, "bottle", 1),
        (0.75, -0.3, 90, "can", 0), (1.35, -0.7, 84, "bottle", 0), (1.75, 0.0, 0, "bottle", 0),
        (1.92, 0.05, 0, "bottle", 1), (-2.75, -0.1, 90, "can", 0), (2.5, -0.45, 96, "bottle", 0)]


def garrafas(S):
    st, objs = S.set, []
    for x, d, rot, kind, cor in LIXO:
        meio = (0.135 if kind == "bottle" else 0.06) if rot == 0 else 0.036
        px, py = st.at(x, meio, d)
        p = S.prop(kind, px, py, rot=rot, z=3.0 - d if d < 0 else 0.4 - d, depth=d, cor=cor)
        objs.append((x, p))
    for x, kind, cor in ((0.05, "bottle", 0), (0.3, "bottle", 1), (0.5, "can", 0), (1.15, "bottle", 0)):
        px, py = st.at(x, 0.775 + (0.135 if kind == "bottle" else 0.06), 0.85)
        p = S.prop(kind, px, py, z=-0.5, depth=0.85, cor=cor)
        objs.append((x * 0.85, p))
    return sorted(objs, key=lambda o: o[0])


def build(k=1.0):
    S = Seq("ep2_antes", "casa_antes", 7, "Prévia", k=k)
    S.nitido = True
    st = S.set
    u, fl = st.ppm, st.floor_y
    garrafas(S)
    px, py = st.at(0.62, 1.62, 1.5)
    S.prop("family_drawing", px, py, rot=-7, z=-1, depth=1.5)
    cad = st.at(-1.35, 0, 0)[0]
    R = S.actor("roberto", x=cad, y=fl + 0.29 * u, facing=1, legs="sit", lid=1.0, head_rot=16, mouth="neutral",
                ls=10, le=50, rs=14, re=52)
    R.kname, R.z, R.auto_blink = "tiao", 1, False
    # 1. a casa
    S.cut(0, st.W / 2, st.H / 2 + 120, st.W * 0.78)
    S.move(0.05, 3.0, st.W / 2 - 60, st.H / 2 + 60, st.W * 0.9, ease="sine")
    S.t = 0.5
    S.say("narrador", "Essa é a casa do Roberto.", gap=0.1)
    # 2. ele acorda
    t = S.t
    S.cut(t, cad + 60, fl - 0.62 * u, 1250)
    S.move(t + 0.05, 5.0, cad + 60, fl - 0.62 * u, 1130, ease="lin")
    t0, t1 = S.say("narrador", "Mas hoje, quem acordou no corpo do Roberto... foi o Tião.", gap=0.0)
    R.pose(t0 + 1.6, 0.25, lid=0.0, head_rot=0)
    R.face(t0 + 1.8, "surprised")
    R.auto_blink = True
    # 3. a mão
    t = t1 + 0.1
    R.pose(t, 0.4, "io", rs=78, re=62, hand_r="open")
    R.look(t + 0.15, gx=0.7, gy=-0.1, head=4)
    R.face(t + 0.4, "shock")
    S.t = t + 0.7
    t0, t1 = S.say("tiao", "Por que a minha mão é desse tamanho?!", gap=0.15)
    R.pose(t0 + 0.9, 0.3, "io", ls=70, le=58, hand_l="open")
    # 4. levanta
    t = S.t
    S.cut(t, st.W / 2 - 150, fl - 0.75 * u, 2300)
    R.pose(t, 0, legs="stand", x=cad + 0.55 * u)
    R.pose(t, 0.3, "back", y=fl)
    R.arms(t + 0.1, "relax", 0.4)
    R.face(t + 0.3, "worried")
    R.look(t + 0.5, gx=0.6, gy=0.6, head=6)
    S.say("narrador", "E ele só tem um dia pra mudar essa casa.", gap=0.1)
    R.face(S.t - 1.2, "determined")
    R.look(S.t - 1.2, gx=0.2, gy=0, head=0)
    S.end(0.0)
    return S


def build_depois(k=1.0):
    S = Seq("ep2_depois", "casa_depois", 5, "Prévia", k=k)
    S.nitido = True
    st = S.set
    u, fl = st.ppm, st.floor_y
    x = lambda m: st.at(m, 0, 0)[0]
    px, py = st.at(0.62, 1.62, 1.5)
    S.prop("family_drawing", px, py, z=-1, depth=1.5, novo=1.0)
    R = S.actor("roberto", x=x(-0.55), facing=1, **{"lean": 12, "rs": 76, "re": 0, "ls": 4, "le": 18})
    D = S.actor("davi", x=x(0.2), facing=-1)
    L = S.actor("lara", x=x(1.0), facing=-1)
    M = S.actor("luciana", x=x(1.65), facing=-1)
    for a, z, f in ((R, 1.5, "happy"), (D, 1.2, "happy"), (L, 1.1, "happy"), (M, 1.0, "happy")):
        a.z = z
        a.face(0, f, 0.01)
    R.look(0, gx=0.7, gy=0.8, head=8)
    D.look(0, gx=0.5, gy=-0.8, head=-10)
    L.look(0, gx=0.6, gy=0.1)
    M.look(0, gx=0.6, gy=0.4, head=4)
    # carinho na cabeça: vai e vem devagar
    for i in range(9):
        R.pose(0.6 + i * 0.6, 0.55, "sine", rs=76 + (5 if i % 2 else -3), re=0 + (-5 if i % 2 else 4))
    D.face(1.6, "joy")
    S.cut(0, st.W / 2 + 60, fl - 0.72 * u, 2350)
    S.move(0.05, 6.5, st.W / 2 + 60, fl - 0.72 * u, 2000, ease="sine")
    S.t = 1.9
    t0, t1 = S.say("davi", "Pai... sua mão tá leve hoje.", gap=0.2)
    R.face(t1, "joy")
    L.face(t1 + 0.2, "joy")
    S.sfx(0.1, "plim", 0.6)
    # a casa escura se dissolve na casa clara
    velha = build(k)
    quadro = {}

    def dissolve(cv, t):
        if t >= 1.0:
            return
        if "im" not in quadro:
            sf = skia.Surface(W, H)
            velha.draw_frame(sf.getCanvas(), velha.duration - 0.01)
            quadro["im"] = sf.makeImageSnapshot()
        cv.drawImage(quadro["im"], 0, 0, skia.SamplingOptions(), skia.Paint(Alphaf=1 - t))
    S.custom(dissolve, screen=True)
    S.end(1.3)
    S.fade_out = 0.4
    return S
