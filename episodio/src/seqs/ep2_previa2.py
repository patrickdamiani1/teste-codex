"""EP02 · prévia 2 (cerca de 20 s): a família com medo, ele falando com calma e o carinho."""
import skia
from scene import Seq, W, H
from rig import SPECS
from seqs.ep2_previa import garrafas

RS, RE = 134, -62          # braço do cafuné: passa por cima e a mão pousa no cabelo
BAIXO = (SPECS['roberto']['leg'][1] - SPECS['roberto']['leg_w'] / 2) * 1.85 / 100   # quanto ele desce ao ajoelhar
DAVI = -0.05                 # onde o Davi para, em metros


def camera(S, t, xm, larg, dur, zoom=0.94):
    """plano centrado em xm (metros), com 'larg' metros de largura e aproximação lenta"""
    u, fl = S.set.ppm, S.set.floor_y
    cx = S.set.at(xm, 0)[0]
    cy = lambda w: fl + 0.16 * u - w * u * 9 / 32
    S.cut(t, cx, cy(larg), larg * u)
    S.move(t + 0.03, dur, cx, cy(larg * zoom), larg * zoom * u, ease="lin")


def tremor(a, t0, t1, amp=3.0):
    """tremidinha de medo"""
    x, i = a.get("x", t0), 0
    while t0 < t1:
        a.pose(t0, 0.05, "lin", x=x + (amp if i % 2 else -amp))
        t0 += 0.06
        i += 1
    a.pose(t0, 0.05, "lin", x=x)


def build(k=1.0):
    """1. medo · casa escura"""
    S = Seq("ep2b_medo", "casa_antes", 7, "Medo", k=k)
    S.nitido = True
    st = S.set
    x = lambda m: st.at(m, 0)[0]
    garrafas(S)
    px, py = st.at(0.45, 1.8, 1.5)
    S.prop("family_drawing", px, py, rot=-7, z=-1, depth=1.5)
    R = S.actor("roberto", x=x(-1.5), facing=1)
    R.kname, R.z = "tiao", 1.4
    # a mãe na frente, a Lara atrás dela e o Davi escondido atrás da Lara
    M = S.actor("luciana", x=x(1.25), facing=-1, ls=-35, le=-10, rs=62, re=8)
    L = S.actor("lara", x=x(1.85), facing=-1, ls=20, le=60, rs=28, re=85)
    D = S.actor("davi", x=x(2.3), facing=-1, ls=40, le=75, rs=45, re=80)
    M.z, L.z, D.z = 1.3, 1.2, 1.1
    for a in (M, L, D):
        a.face(0, "scared", 0.01)
        a.look(0, gx=0.5, gy=-0.4, turn=0.3)
    R.face(0, "happy", 0.01)
    # bom dia animado, com a mão levantada
    camera(S, 0, 0.35, 6.2, 2.4)
    R.arms(0.25, "point_up", 0.3, hand_r="open", rs=140, re=15)
    S.t = 0.35
    t0, t1 = S.say("tiao", "Oi! Bom dia!", gap=-0.2)
    for a in (M, L, D):
        a.pose(t0 + 0.35, 0.12, "out", squash=0.93)
        a.pose(t0 + 0.5, 0.3, "back", squash=1.0)
    R.arms(t1 + 0.1, "relax", 0.4)
    # a mãe protege os filhos
    t = max(S.t, 2.0)
    S.t = t + 0.15
    t0, t1 = S.say("luciana", "Roberto, por favor. Hoje não.", gap=-0.15)
    camera(S, t, 1.7, 3.7, t1 - t + 0.35)
    tremor(D, t, t1 + 0.2)
    tremor(L, t + 0.3, t1 + 0.1, 1.8)
    # um passo pra frente, um passo pra trás
    t = S.t
    t0, t1 = S.say("narrador", "O Tião deu um passo pra frente. E a família inteira deu um passo pra trás.", gap=-0.1)
    camera(S, t, 0.35, 6.4, t1 - t + 0.3)
    R.face(t, "worried")
    R.walk(t0 + 0.7, x(-0.85), speed=0.8)
    m = t0 + (t1 - t0) * 0.56
    for a, d, dx in ((M, 0.0, 1.62), (L, 0.06, 2.2), (D, 0.12, 2.68)):
        a.pose(m + d, 0.45, "out", x=x(dx), lean=-7)
    R.look(m + 0.5, gx=0.3, gy=0.4, head=6)
    R.face(m + 0.5, "sad")
    # ele fala baixo, com as mãos para baixo, e se afasta
    t = S.t
    camera(S, t, -0.9, 4.3, 3.6)
    R.arms(t, "offer", 0.5, rs=38, re=30, ls=28, le=30, hand_l="open")
    R.look(t, gx=0.6, gy=0.2, head=5)
    S.t = t + 0.1
    t0, t1 = S.say("tiao", "Desculpa. Eu vou ficar aqui, tá? Bem longe.", gap=-0.2)
    R.pose(t0 + 0.9, 1.3, "sine", x=x(-1.35))
    S.hush(t, 0.6)
    S.end(0.05)
    return S


def build_carinho(k=1.0):
    """2. calma e carinho · casa clara"""
    S = Seq("ep2b_carinho", "casa_depois", 5, "Carinho", k=k)
    S.nitido = True
    st = S.set
    u, fl = st.ppm, st.floor_y
    x = lambda m: st.at(m, 0)[0]
    px, py = st.at(0.45, 1.8, 1.5)
    S.prop("family_drawing", px, py, z=-1, depth=1.5, novo=1.0)
    # de joelhos, na altura das crianças
    R = S.actor("roberto", x=x(-0.75), y=fl + BAIXO * u, facing=1, lt=84, lk=84, rt=4, rk=92,
                ls=12, le=30, rs=20, re=45)
    R.kname, R.z = "tiao", 1.5
    D = S.actor("davi", x=x(1.05), facing=-1, ls=20, le=60, rs=30, re=80)
    L = S.actor("lara", x=x(1.75), facing=-1)
    M = S.actor("luciana", x=x(2.35), facing=-1)
    D.z, L.z, M.z = 1.3, 1.2, 1.1
    R.face(0, "happy", 0.01)
    R.look(0, gx=0.6, gy=-0.1)
    D.face(0, "worried", 0.01)
    L.face(0, "worried", 0.01)
    M.face(0, "worried", 0.01)
    # pergunta com medo, resposta com calma
    camera(S, 0, 0.35, 5.4, 4.3)
    D.pose(0.3, 1.2, "sine", x=x(0.62))
    S.t = 1.0
    t0, t1 = S.say("davi", "Você não vai gritar?", gap=-0.1)
    S.say("tiao", "Não. Hoje ninguém grita.", gap=-0.1)
    # o Davi chega perto e ganha um cafuné
    t = S.t
    D.face(t, "happy")
    D.arms(t, "relax", 0.4)
    D.walk(t, x(DAVI), speed=0.9)
    camera(S, t + 0.1, 0.25, 4.7, 6.0, zoom=0.9)
    R.arms(t + 0.3, "reach", 0.6, rs=RS, re=RE, ls=12, le=30, hand_r="open")
    for i in range(10):
        R.pose(t + 1.0 + i * 0.5, 0.48, "sine", rs=RS + (6 if i % 2 else 0), re=RE - (9 if i % 2 else 0))
    # a Lara e a mãe chegam mais perto, já sem medo
    L.face(t + 0.9, "happy")
    L.walk(t + 0.9, x(0.62), speed=0.75)
    M.face(t + 1.3, "happy")
    M.walk(t + 1.3, x(1.25), speed=0.75)
    S.t = t + 1.5
    D.face(t + 1.2, "joy")
    t0, t1 = S.say("davi", "Pai... sua mão tá leve hoje.", gap=0.0)
    R.face(t1, "joy")
    L.face(t1 + 0.1, "joy")
    M.look(t1, gx=0.5, gy=0.5, head=5)
    S.sfx(0.05, "plim", 0.5)
    velha, quadro = build(k), {}

    def dissolve(cv, tt):
        if tt >= 0.9:
            return
        if "im" not in quadro:
            sf = skia.Surface(W, H)
            velha.draw_frame(sf.getCanvas(), velha.duration - 0.01)
            quadro["im"] = sf.makeImageSnapshot()
        cv.drawImage(quadro["im"], 0, 0, skia.SamplingOptions(), skia.Paint(Alphaf=1 - tt / 0.9))
    S.custom(dissolve, screen=True)
    S.end(1.0)
    S.fade_out = 0.4
    return S
