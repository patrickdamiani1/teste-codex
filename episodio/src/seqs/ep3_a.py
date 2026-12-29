"""EP03 · abertura, capítulo 1 (a notícia, o relógio do avô) e capítulo 2 (parquinho e bolo)."""
import math
from scene import W
from rig import C
from seqs.ep2_base import Cena
from seqs.ep2_a import _texto
from seqs import ep3_previa as P
from seqs.ep3_previa import tiao, aperta, silencio, passos, pombos, INF


def loc(c, t):
    """hora de quem não é livre: desconta o tempo parado"""
    return c.S.relogio(None, t)


def mao(c, T, t, lado="r"):
    return T.rig.hand_world(T.snapshot(t), lado)


def clique(c, T, R, t, lado="r", som="para_tempo", gain=0.8):
    """aperta o relógio em t; devolve o centro da onda"""
    aperta(c, R, t)
    c.S.sfx(t, som, gain)
    return mao(c, T, t, lado)


def noite(c, cor="#98A4E2", forca=0.78, janela=False):
    if janela:                      # céu escuro só no vidro da janela do Tião
        import os, skia
        img = skia.Image.open(os.path.join(os.path.dirname(__file__), "../../assets/sets/quarto_tiao_janela_noite.png"))

        def vidro(cv, t):
            cv.drawImage(img, 1000, 480, skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear))
        c.S.custom(vidro, z=-25).livre = True
    tr = c.luz(cor, chaves=((0, forca),))
    c.S.items[-1].livre = True      # a luz não pode cair na camada sem cor
    return tr


def flores(c, x, cinza=None):
    """canteiro com cinco flores; a do meio pode ficar cinza no intervalo pedido"""
    fs = []
    for i, (dx, cor) in enumerate(((-0.42, "#FFD34F"), (-0.2, "#F0567A"), (0.02, "#E2574C"), (0.24, "#8E6BD0"), (0.45, "#F08A3C"))):
        f = c.S.prop("flor", c.x(x + dx), c.fl + (0.1 + 0.04 * (i % 2)) * c.u, z=2.6, scale=1.0 + 0.15 * (i % 2), col=cor)
        if i == 2 and cinza:
            f.cinza = cinza
        fs.append(f)
    return fs


# ============================================================ abertura
def build(k=1.0):
    S = P.quarto(k)
    S.sid, S.chapter = "ep3_00_pergunta", 0
    return S


def build_bola(k=1.0):
    S = P.parque(k, mais=True)
    S.sid, S.chapter = "ep3_01_bola", 0
    return S


def build_titulo(k=1.0):
    c = Cena("ep3_02_titulo", "parquinho", 0, "Título", k)
    S, u = c.S, c.u
    pombos(c, ((-2.4, 2.9, 2.0, 0.25), (1.9, 2.6, 2.0, -0.22)))
    S.para_tempo(-1.0, INF)
    c.cam(0, 7.0, zoom=0.9)
    linhas = [("E SE VOCÊ PUDESSE", 116, "#FBF8F3"), ("PARAR O TEMPO?", 196, "#FFC94A")]

    def draw(cv, t):
        import props as PR, skia
        cv.drawColor(C("#1E1230", 150))
        e = 1 - math.exp(-7 * t) * math.cos(12 * t)
        cv.save(); cv.translate(W / 2, 330); cv.scale(e, e)
        PR.DRAW["relogio"](cv, 1500, dict(hora=t * 60 if t < 2.6 else 156, glow=0.6)); cv.restore()
        y = 690
        for i, (s, z, cor) in enumerate(linhas):
            d = t - 0.5 - i * 0.6
            if d > 0:
                e = 1 + 0.35 * math.exp(-9 * d) * math.cos(16 * d)
                cv.save(); cv.translate(W / 2, y); cv.scale(e, e); cv.translate(-W / 2, -y)
                _texto(cv, s, y, z, cor, min(1, d / 0.12), 20); cv.restore()
            y += 210
        _texto(cv, "um episódio sobre despedidas e abraços", 1010, 44, "#FBF8F3", min(1.0, max(0.0, (t - 2.4) / 0.5)))
    S.custom(draw, screen=True)
    for i in range(5):
        S.sfx(0.1 + i * 0.5, "tik", 0.6)
    S.sfx(0.5, "fof", 0.7); S.sfx(1.1, "thud", 0.7); S.sfx(2.6, "tok", 0.6)
    S.t = 5.2
    c.fim(0.0, 0.4)
    return S


# ============================================================ capítulo 1
def build_noticia(k=1.0):
    c = Cena("ep3_03_noticia", "sala_cida", 1, "A notícia", k)
    S, u = c.S, c.u
    S.fade_in = 0.5
    T = c.ator("tiao", -2.1, 1, 1.5, cara="happy")
    A = c.ator("cida", -0.9, 1, 1.2, cara="happy", ls=20, le=60, rs=26, re=70)
    B = c.ator("bia", 4.4, -1, 1.4, cara="joy")
    fone = S.prop("phone", 0, 0, z=1.45); fone.attach(-1, B, "r", dy=-0.05 * u, blend=0)
    c.cam(-0.6, 6.6, zoom=0.94)
    c.espera(0.5)
    c.n("Um dia antes.", 0.0)
    t = c.t - 0.2
    S.sfx(t, "door", 0.7)
    f = c.anda(B, t + 0.1, 0.95, speed=2.4); passos(c, t + 0.1, f)
    A.face(t + 0.2, "surprised"); T.face(t + 0.2, "surprised")
    B.pose(f - 0.2, 0.25, "back", rs=122, re=-8, ls=-122, le=-8)
    c.t = f - 0.3
    c.cam(-0.35, 5.6)
    B.jump(f, h=0.2); B.jump(f + 1.3, h=0.18)
    c.fala("bia", "Passei! Tia, eu passei! Eu entrei na faculdade!", -0.1)
    A.arms(c.t - 0.3, "cheer", 0.3); A.face(c.t - 0.3, "joy")
    t0, t1 = c.fala("cida", "Eu sabia! Minha menina vai ser doutora!", 0.1)
    B.arms(t0 + 0.4, "relax", 0.3)
    c.anda(A, t0 + 1.0, 0.35, speed=1.3)
    A.pose(t0 + 1.9, 0.3, rs=82, re=16, ls=74, le=12, lean=4); B.pose(t0 + 1.9, 0.3, rs=62, re=30, ls=58, le=34)
    S.sfx(t0 + 2.0, "fof", 0.5)
    S.ri(B, t1 + 0.05, "luciana", 0.7)
    T.arms(t0 + 0.4, "cheer", 0.25); T.face(t0, "joy"); T.jump(t0 + 0.6, h=0.3); T.jump(t0 + 1.5, h=0.25)
    c.t = max(c.t, t1 + 1.7)
    c.cam(-0.6, 5.6)
    A.arms(c.t - 0.3, "relax", 0.4); A.pose(c.t - 0.3, 0.3, lean=0); B.arms(c.t - 0.3, "relax", 0.4)
    A.pose(c.t - 0.2, 0.7, x=c.x(-0.4)); A.turn(c.t + 0.4, 1)
    T.arms(c.t - 0.2, "relax", 0.3); c.anda(T, c.t - 0.2, -1.55, speed=1.2)
    T.face(c.t + 0.4, "grin")
    c.fala("tiao", "Eba! E... é aqui perto?", 0.0)
    B.look(c.t - 0.3, gx=0.7, gy=0.3); B.face(c.t - 0.2, "worried"); A.face(c.t + 0.3, "worried")
    c.cam(0.7, 3.8)
    c.fala("bia", "É em outra cidade. Seis horas de ônibus.", 0.1)
    c.cam(-1.0, 4.2)
    T.face(c.t - 0.2, "surprised"); T.arms(c.t, "shrug", 0.25)
    c.fala("tiao", "Seis horas? Todo dia?", 0.0)
    T.arms(c.t, "relax", 0.4)
    c.cam(0.7, 3.8)
    B.face(c.t - 0.2, "happy"); B.pose(c.t, 0.4, rs=30, re=20)
    c.fala("bia", "Não, bobo. Eu vou morar lá.", 0.3)
    c.cam(-1.3, 3.0, zoom=0.84)
    T.face(c.t - 0.4, "surprised"); T.face(c.t + 0.5, "happy")
    t0, t1 = c.n("O Tião sorriu. Mas só a boca sorriu.", 0.3)
    T.pose(t0 + 1.4, 0.5, brow=0.5, brow_ang=-17); T.look(t0 + 1.4, gx=0.1, gy=0.7, head=6)
    T.look(c.t - 0.2, gx=0.8, gy=-0.3, head=-4); T.face(c.t - 0.2, "worried")
    c.fala("tiao", "E quando você vai?", 0.0)
    c.cam(0.2, 4.6)
    A.look(c.t - 0.2, gx=0.2, gy=0.5, head=6); A.face(c.t, "worried")
    c.fala("bia", "No domingo. Às seis da tarde.", 0.4)
    c.cam(0.1, 5.2, zoom=0.88, dx=0.1)
    T.look(c.t, gx=0.1, gy=0.8, head=10); T.face(c.t, "sad")
    for i in range(6):
        S.sfx(c.t + i * 0.5, "tik", 0.7)
    c.n("Faltavam três dias. E três dias passam voando.", 0.5)
    return c.fim(0.2, 0.5)


def build_avo(k=1.0):
    c = Cena("ep3_04_avo", "quarto_tiao", 7, "O relógio do avô", k)
    S, u = c.S, c.u
    S.fade_in = 0.5
    noite(c, janela=True)
    T = c.ator("tiao", -0.7, -1, 1.5, cara="sad", outfit="pajama", feet="bare")
    T.look(0, gx=0.6, gy=-0.5, head=-6)
    A = c.ator("cida", 4.3, -1, 1.3, cara="happy")
    R = S.prop("relogio", 0, 0, z=1.7, scale=1.25, hora=20.0, glow=0.0, aperta=0.0, visible=0.0)
    R.attach(-1, A, "r", dy=0.02 * u, blend=0)
    c.cam(0.0, 5.8, zoom=0.92)
    f = c.anda(A, 0.5, 0.75, speed=1.3); passos(c, 0.5, f)
    c.t = 1.6
    T.turn(2.0, 1); T.look(2.1, gx=0.7, gy=-0.3, head=-4)
    c.fala("cida", "Ainda acordado, meu filho?", 0.1)
    c.t = max(c.t, f + 0.1)
    c.cam(0.0, 4.2)
    T.face(c.t - 0.1, "worried")
    c.fala("tiao", "Tia, dá pra fazer o domingo demorar?", 0.4)
    A.face(c.t - 0.6, "surprised"); A.look(c.t - 0.2, gx=0.3, gy=-0.6, head=-6); A.face(c.t, "happy")
    c.cam(0.55, 3.3, zoom=0.9)
    c.fala("cida", "Seu avô me perguntou a mesma coisa, um dia.", 0.1)
    # tira o relógio do bolso
    t = c.t
    A.look(t, gx=0.6, gy=0.5, head=6)
    A.pose(t, 0.35, rs=8, re=70); R.key(t + 0.45, 0, visible=1.0)
    A.pose(t + 0.5, 0.45, "back", rs=64, re=40); A.pose(t + 0.5, 0, hand_r="grip")
    S.sfx(t + 0.55, "plim", 0.7)
    R.key(t + 0.5, 0.3, glow=1.0); R.key(t + 1.3, 1.0, glow=0.35)
    R.key(t, 30, "lin", hora=1400.0)
    c.cam(0.2, 3.6, t=t + 0.3, zoom=0.88)
    T.face(t + 0.7, "surprised"); T.look(t + 0.7, gx=0.8, gy=0.0, head=0)
    for i in range(3):
        S.sfx(t + 0.9 + i * 0.5, "tik", 0.6)
    c.t = t + 1.7
    c.fala("cida", "Esse relógio era dele. Ele dizia que não servia pra contar as horas.", 0.1)
    c.cam(-0.1, 3.9)
    c.fala("tiao", "E servia pra quê?", 0.1)
    c.cam(0.5, 3.4)
    c.fala("cida", "Isso ele nunca explicou. Só me pediu pra ninguém apertar o botão.", 0.0)
    # entrega
    t = c.t
    c.cam(0.0, 3.6, t=t - 0.1, zoom=0.9)
    A.pose(t, 0.4, rs=76, re=8)
    T.pose(t + 0.1, 0.4, rs=66, re=25); T.pose(t + 0.5, 0, hand_r="grip")
    R.attach(t + 0.55, T, "r", dy=0.02 * u, blend=0.25)
    T.pose(t + 0.8, 0.4, rs=58, re=72); A.arms(t + 0.9, "relax", 0.5)
    T.look(t + 0.8, gx=0.5, gy=0.3, head=5)
    c.t = t + 1.2
    c.fala("tiao", "Por quê?", 0.3)
    A.face(c.t - 0.3, "worried"); A.look(c.t - 0.2, gx=0.6, gy=0.3, head=4)
    c.cam(0.5, 3.4, zoom=0.86)
    c.fala("cida", "Porque tem coisa que a gente para, e depois não sabe fazer andar de novo.", 0.4)
    # ela sai
    t = c.t
    A.face(t, "happy"); A.pose(t, 0.3, rs=70, re=10); A.pose(t + 0.8, 0.3, rs=8, re=16)
    f = c.anda(A, t + 0.9, 4.4, speed=1.6); passos(c, t + 0.9, min(f, t + 2.6))
    c.cam(-0.1, 5.4, t=t + 0.6)
    c.t = t + 2.4
    c.cam(-0.55, 2.7, zoom=0.88)
    T.face(c.t, "determined"); T.look(c.t, gx=0.5, gy=0.3, head=4)
    c.fala("tiao", "Eu não vou apertar.", 0.5)
    T.face(c.t - 0.3, "smug"); T.look(c.t - 0.2, gx=0.7, gy=0.4, head=8)
    t0, t1 = c.n("Nunca diga a uma criança para não apertar um botão.", 0.1)
    # o dedo vai, para, e volta
    T.pose(t0 + 0.6, 0.6, ls=50, le=70, hand_l="point"); T.pose(t0 + 1.8, 0.25, ls=10, le=20); T.face(t0 + 1.9, "worried")
    T.pose(t0 + 1.8, 0.2, x=c.x(-0.78))
    c.n("Ele aguentou até a manhã seguinte.", 0.5)
    return c.fim(0.2, 0.5)


# ============================================================ capítulo 2
def build_segundo(k=1.0):
    c = Cena("ep3_05_segundo", "parquinho", 2, "O segundo clique", k)
    S, u = c.S, c.u
    T, R = tiao(c, -0.5, 1, cara="surprised", rs=30, re=60, hand_r="grip")
    B = c.ator("bia", 2.05, -1, 1.4, cara="shout"); B.arms(-1, "point", 0.1)
    D = c.ator("davi", 2.85, -1, 1.2, cara="joy", ls=150, le=20, rs=160, re=20)
    pombos(c, ((-2.0, 2.9, 2.0, 0.25), (0.9, 3.1, 3.0, 0.22)))
    fs = flores(c, -2.1, (0, INF))
    bola = S.prop("ball", c.x(0.0), c.fl - 1.32 * u, z=2.2, scale=1.35)
    c.cam(0.4, 6.8, zoom=0.92)
    c.espera(0.3)
    T.look(0.3, gx=-0.8, gy=-0.6, head=-8); T.look(1.6, gx=0.8, gy=-0.5, head=-8)
    t0, t1 = c.n("E foi assim que o relógio parou a bola, os pombos, e a Bia no meio de um grito.", 0.0)
    f = T.walk(t0 + 2.6, c.x(0.72), speed=0.9); passos(c, t0 + 2.6, f)
    c.t = max(c.t, f + 0.1)
    c.cam(1.3, 3.9)
    T.look(c.t, gx=0.8, gy=-0.6, head=-8)
    for i in range(5):                       # abana a mão na frente dela
        T.pose(c.t + i * 0.24, 0.22, "sine", ls=140 + (22 if i % 2 else -14), le=-10)
    c.fala("tiao", "Oi? Davi? Bia? Tem alguém aí?", 0.1)
    T.pose(c.t - 0.4, 0.3, ls=5, le=15)
    c.cam(1.3, 4.6, zoom=0.86)
    c.n("Ninguém piscava. No mundo inteiro, só ele andava.", 0.2)
    c.cam(0.7, 3.8)
    T.look(c.t - 0.2, gx=0.5, gy=0.3, head=5); T.pose(c.t - 0.2, 0.35, rs=58, re=72); T.face(c.t, "determined")
    c.fala("tiao", "Então... se eu apertar de novo...", 0.1)
    # clique: a bola passa direto pelo lugar onde ele estava
    t1 = c.t
    c.cam(0.2, 6.6, t=t1 - 0.4)
    ct = clique(c, T, R, t1, som="plim", gain=0.9)
    S.para_tempo(-1.0, t1, ct)
    silencio(c, 0.0, t1)
    Z = lambda d: loc(c, t1 + d)
    bola.move(Z(0.0), 0.75, c.x(-4.6), c.fl - 0.4 * u, rot=-900, ease="lin"); S.sfx(t1 + 0.05, "whoosh_up", 0.6)
    T.look(t1 + 0.1, gx=-0.9, gy=0.1); T.face(t1 + 0.5, "grin")
    B.face(Z(0.35), "surprised"); B.arms(Z(0.6), "relax", 0.4); B.look(Z(0.7), gx=0.8, gy=0.5, head=6)
    D.arms(Z(0.5), "relax", 0.3); D.face(Z(0.5), "surprised")
    c.t = t1 + 1.1
    c.cam(1.7, 4.4)
    D.arms(Z(1.3), "point", 0.25)
    c.fala("davi", "Ué! Como você foi parar aí?", 0.0)
    T.turn(c.t - 0.2, 1); T.face(c.t, "smug"); T.arms(c.t, "relax", 0.3); T.pose(c.t, 0.3, rs=10, re=20)
    T.look(c.t, gx=0.8, gy=-0.3)
    c.fala("tiao", "Eu sou muito rápido.", 0.0)
    g = lambda t: loc(c, t)
    D.arms(g(c.t), "relax", 0.3)
    B.face(g(c.t), "grin"); B.pose(g(c.t), 0.3, rs=60, re=20)
    c.fala("bia", "Rápido? Você perde corrida até pra tartaruga!", -0.2)
    t = c.t
    B.arms(g(t), "hug", 0.3)
    for a in (B, D):
        a.face(g(t), "joy")
    T.face(t + 0.2, "joy")
    f = max(S.ri(D, t, "davi", 0.9), S.ri(B, t + 0.2, "luciana", 0.8), S.ri(T, t + 0.5, "tiao", 0.7))
    c.cam(1.4, 5.4, zoom=0.9)
    c.t = f - 0.3
    c.cam(0.2, 6.6, zoom=0.9, dx=-0.6)
    c.n("Todo mundo riu. E ninguém reparou numa coisa.", 0.1)
    c.cam(-2.1, 1.9, zoom=0.8)
    S.hush(c.t - 0.2, 4.6); S.sfx(c.t + 0.2, "tink", 0.5)
    c.n("Uma flor, no canto da grama, continuou cinza.", 0.8)
    return c.fim(0.2, 0.4)


def build_bolo(k=1.0):
    c = Cena("ep3_06_bolo", "sala_cida", 2, "O bolo", k)
    S, u = c.S, c.u
    A = c.ator("cida", 0.35, 1, 1.4, cara="shock", tilt=15, ls=88, le=8, rs=98, re=4, lt=-28, rt=16, rk=30)
    bx, by = c.st.at(1.5, 1.05)
    bolo = S.prop("bolo", bx, by, z=2.3, rot=24, scale=1.35); bolo.livre = True
    pl = S.prop("planta", c.x(-2.3), c.fl + 0.02 * u, z=0.6, scale=1.15)
    T, R = tiao(c, 4.7, -1, cara="happy", mao="l", ls=25, le=50, hand_l="grip")
    c.cam(0.4, 6.8, t=0, zoom=0.9)
    t0, t1 = c.n("Depois da bola, veio o bolo.", 0.0)
    f = T.walk(0.3, c.x(2.25), speed=1.7); passos(c, 0.3, f)
    c.cam(1.1, 5.0, t=max(t1, f - 0.2), zoom=0.92)
    T.look(f - 0.3, gx=0.8, gy=-0.1)
    T.pose(f + 0.1, 0.35, "io", rs=78, re=14)
    T.arms(f + 0.2, "give", 0.35, ls=30, le=55, hand_l="grip", rs=72, re=20)
    bolo.attach(f + 0.5, T, "r", dy=-0.16 * u, dx=0.03 * u, rot=0, blend=0.3)
    S.sfx(f + 0.6, "pop", 0.6); T.face(f + 0.7, "grin")
    t1 = f + 1.7
    ct = clique(c, T, R, t1, "l", som="plim")
    S.para_tempo(-1.0, t1, ct); silencio(c, 0.0, t1)
    pl.cinza = (t1, INF)
    g = lambda t: loc(c, t)
    A.pose(0.1, 0.35, "back", tilt=0, lt=0, rt=0, rk=0, ls=30, le=70, rs=35, re=75)
    A.face(0.4, "surprised"); A.look(0.35, gx=0.2, gy=0.7, head=8); A.look(1.2, gx=0.9, gy=0.2, head=0)
    c.t = t1 + 0.6
    c.fala("cida", "Ué! Cadê o meu bolo?", 0.0)
    T.face(c.t - 0.4, "joy")
    c.fala("tiao", "Peguei no ar!", 0.0)
    A.face(g(c.t - 0.2), "joy"); A.arms(g(c.t - 0.2), "cheer", 0.3)
    t0, t1 = c.fala("cida", "Menino, você salvou a minha tarde!", 0.1)
    A.pose(g(t0 + 1.0), 0.5, x=c.x(0.95)); A.arms(g(t0 + 1.0), "relax", 0.3)
    A.pose(g(t1), 0.4, rs=70, re=10)
    bolo.attach(t1 + 0.4, A, "r", dy=-0.16 * u, dx=0.03 * u, blend=0.4)
    T.pose(t1 + 0.6, 0.4, rs=10, re=20)
    # um pedaço para ele
    c.t = t1 + 0.9
    c.cam(1.5, 4.0, zoom=0.88)
    t0, t1 = c.n("Salvar um bolo é uma coisa boa. Ele até ganhou o primeiro pedaço.", 0.2)
    ped = S.prop("pao", 0, 0, z=2.35, visible=0.0, scale=1.1); ped.livre = True
    ped.attach(0, T, "r", dy=-0.03 * u, blend=0); ped.key(t0 + 1.6, 0, visible=1.0); S.sfx(t0 + 1.6, "pop", 0.5)
    T.pose(t0 + 1.4, 0.3, rs=60, re=60)
    for i in range(3):
        T.pose(t0 + 2.2 + i * 0.6, 0.25, rs=52, re=112); T.pose(t0 + 2.5 + i * 0.6, 0.2, rs=58, re=80)
    T.face(t0 + 2.2, "joy")
    c.cam(-1.2, 4.6, zoom=0.62, dx=-1.0)
    S.hush(c.t, 5.0); S.sfx(c.t + 0.3, "tink", 0.5)
    T.look(c.t + 0.5, gx=0.9, gy=0.1); T.face(c.t + 0.6, "worried")
    c.n("Mas a planta da sala perdeu a cor. E ele fingiu que não viu.", 0.6)
    return c.fim(0.2, 0.4)
