"""EP03 · capítulo 2 (cartaz), 3 (balão) e 4 (os três passos)."""
from seqs.ep2_base import Cena
from seqs.ep3_previa import tiao, aperta, silencio, passos, pombos, INF
from seqs.ep3_a import loc, mao, clique, flores, noite


def build_cartaz(k=1.0):
    c = Cena("ep3_07_cartaz", "escola", 3, "O cartaz", k)
    S, u = c.S, c.u
    q = S.prop("cartaz", c.x(0.15), c.fl - 0.02 * u, z=0.8, pronto=0.0); q.livre = True
    L = c.ator("lara", 1.45, -1, 1.3, cara="happy", rs=60, re=20)
    D = c.ator("davi", -2.9, 1, 1.1, cara="grin", rs=150, re=-20, ls=-30, le=-10)
    av = []
    for x, y, r in ((-1.6, 2.2, -10), (2.4, 2.0, -16)):
        px, py = c.st.at(x, y)
        a = S.prop("aviao", px, py, rot=r, z=0.5, scale=1.5); a.move(0, 14.0, px + 1.6 * u, py + 0.3 * u, ease="lin")
    T, R = tiao(c, -1.25, 1, cara="happy", rs=30, re=60, hand_r="grip")
    pinc = S.prop("pencil", 0, 0, z=2.1, scale=1.8, visible=0.0); pinc.livre = True
    pinc.attach(-1, T, "l", dy=-0.03 * u, blend=0)
    c.cam(0.1, 6.0, zoom=0.9)
    c.espera(0.5)
    L.jump(0.5, h=0.12)
    c.fala("lara", "Tião, me ajuda a pintar o cartaz? A gente tem a aula toda!", 0.0)
    c.cam(-0.4, 4.4)
    T.face(c.t - 0.2, "smug"); T.pose(c.t, 0.35, rs=58, re=72)
    c.fala("tiao", "A aula toda? Eu faço isso em um segundo!", 0.0)
    c.cam(0.0, 6.6, t=c.t - 0.3)
    t0 = c.t + 0.1
    c0 = clique(c, T, R, t0)
    # pinta sozinho, de um lado para o outro
    c.t = t0 + 0.7
    T.face(c.t, "joy"); T.jump(c.t + 0.1, h=0.25)
    c.fala("tiao", "Eu tenho todo o tempo do mundo!", -0.1)
    c.cam(0.0, 5.0, zoom=0.92)
    t = c.t
    T.pose(t, 0.3, rs=12, re=30); pinc.key(t + 0.1, 0, visible=1.0); T.face(t, "grin")
    xs, dt = (-0.95, 0.6, -0.5, 0.75), 1.15
    for i, x in enumerate(xs):
        T.turn(t + i * dt, 1 if x > T.get("x", t + i * dt) / u - c.st.W / 2 / u else -1)
        T.pose(t + i * dt + 0.1, dt - 0.15, "sine", x=c.x(x))
        for j in range(4):
            T.pose(t + (i + j / 4) * dt, dt / 4, "sine", ls=(58, 98)[j % 2], le=0)
        S.sfx(t + i * dt + 0.2, "fof", 0.4)
    q.key(t + 0.2, 4 * dt, "lin", pronto=1.0)
    c.t = t + 0.3
    c.n("Ele pintou tudo sozinho. Cada cor. Cada cantinho.", 0.1)
    t = max(c.t, t + 4 * dt + 0.2)
    pinc.key(t, 0, visible=0.0)
    T.pose(t, 0.3, ls=5, le=15); T.walk(t, c.x(-1.05), speed=2.4); T.turn(t + 0.95, 1)
    T.pose(t + 0.8, 0.3, rs=58, re=72)
    c.cam(0.1, 6.0, t=t + 0.2)
    t1 = t + 1.4
    c1 = clique(c, T, R, t1, som="plim")
    S.para_tempo(t0, t1, (c0, c1)); silencio(c, t0, t1)
    g = lambda x: loc(c, x)
    c.t = t1 + 0.4
    L.face(g(t1 + 0.3), "surprised"); L.look(g(t1 + 0.4), gx=0.6, gy=-0.1)
    T.arms(c.t, "cheer", 0.25, hand_r="grip"); T.pose(c.t, 0.25, rs=138, re=2, ls=-120, le=-10)
    c.fala("tiao", "Pronto! Acabou!", 0.2)
    c.cam(0.9, 3.8)
    L.arms(g(c.t - 0.4), "relax", 0.6)
    t0, t1 = c.fala("lara", "Nossa... ficou lindo.", 0.5)
    L.face(g(t1 - 0.3), "sad"); L.look(g(t1 - 0.2), gx=0.2, gy=0.8, head=9)
    T.pose(c.t - 0.6, 0.4, ls=5, le=15, rs=30, re=60)
    c.cam(0.1, 5.0)
    T.face(c.t - 0.2, "worried")
    c.fala("tiao", "Então por que você ficou triste?", 0.2)
    c.cam(1.0, 3.4, zoom=0.88)
    L.look(g(c.t), gx=0.7, gy=0.1, head=0)
    c.fala("lara", "É que eu queria pintar com você.", 0.5)
    c.cam(0.1, 5.0, zoom=0.86)
    f = g(c.t); L.turn(f + 0.3, 1); L.walk(f + 0.4, c.x(3.0), speed=0.7)
    T.look(c.t + 0.4, gx=0.8, gy=0.0); T.face(c.t + 1.4, "sad"); T.look(c.t + 2.4, gx=0.4, gy=0.8, head=8)
    c.n("O cartaz ficou pronto. A tarde com a Lara, não.", 0.7)
    return c.fim(0.2, 0.4)


def build_sono(k=1.0):
    c = Cena("ep3_07b_sono", "quarto_tiao", 3, "Só mais cinco minutos", k)
    S, u = c.S, c.u
    S.fade_in = 0.4
    T, R = tiao(c, -1.0, 1, cara="neutral", rs=30, re=50, hand_r="grip", outfit="pajama", feet="bare", lid=1.0, head_rot=13)
    T.auto_blink = False
    B = c.ator("bia", 1.2, -1, 1.3, cara="happy")
    B.arms(-1, "fists", 0.1)
    bag = []
    for kd, x, y, r, z in (("sock", -0.2, 0.05, 80, 2.2), ("shirt", 0.45, 0.02, 15, 2.1), ("pillow", -1.9, 0.0, -8, 0.7), ("sneaker", 2.1, 0.02, 10, 2.1),
                           ("ball", 1.95, -0.05, 0, 0.7), ("sock", -2.4, 0.06, 100, 2.2), ("book", 2.6, 0.02, -20, 2.0), ("teddy", 0.35, -0.12, 20, 0.7)):
        q = S.prop(kd, c.x(x), c.fl - 0.09 * u + y * u, rot=r, z=z, scale=1.4); q.livre = True
        bag.append(q)
    c.cam(0.1, 6.2, zoom=0.92)
    c.espera(0.5)
    B.pose(0.6, 0.3, rs=60, re=20)
    c.fala("bia", "Tião, acorda! Hoje é dia de arrumar o quarto!", 0.0)
    c.cam(-0.7, 3.8)
    T.pose(c.t, 0.3, lid=0.55, head_rot=5)
    c.fala("tiao", "Só mais cinco minutos...", 0.1)
    t0 = c.t
    c.cam(0.1, 6.4, t=t0 - 0.2)
    c0 = clique(c, T, R, t0)
    T.pose(t0 + 0.6, 0.4, lid=1.0, head_rot=15)
    c.t = t0 + 0.9
    a, b = c.n("Cinco minutos viraram cinco horas. E ninguém ficou sabendo.", 0.1)
    # acorda e arruma tudo sozinho
    t = a + 2.0
    T.pose(t, 0.2, lid=0.0, head_rot=0); T.auto_blink = True; T.face(t, "grin"); T.pose(t + 0.1, 0.2, "back", squash=1.05); T.pose(t + 0.4, 0.2, squash=1.0)
    t += 0.7
    for i, (x, js) in enumerate(((-2.0, (2, 5)), (0.2, (0, 7, 1)), (1.9, (4, 3, 6)))):
        f = T.walk(t, c.x(x), speed=2.8); passos(c, t, f)
        T.pose(f, 0.18, lean=24, ls=60); T.pose(f + 0.35, 0.18, lean=0, ls=5)
        for j, m in enumerate(js):
            q = bag[m]; w = f + 0.12 + j * 0.12
            q.move(w, 0.4, c.x(x), c.fl - 1.9 * u, rot=360, ease="out"); q.key(w + 0.2, 0.2, alpha=0.0); S.sfx(w, "pop", 0.45)
        t = f + 0.6
    f = T.walk(t, c.x(-0.75), speed=2.8); T.turn(f, 1); T.pose(f, 0.2, rs=58, re=72)
    t1 = max(c.t, f + 0.5)
    S.para_tempo(t0, t1, (c0, clique(c, T, R, t1, som="plim"))); silencio(c, t0, t1)
    g = lambda x: loc(c, x)
    B.face(g(t1 + 0.4), "surprised"); B.look(g(t1 + 0.3), gx=-0.6, gy=0.2); B.look(g(t1 + 0.9), gx=0.6, gy=0.5, head=5)
    c.t = t1 + 0.7
    c.fala("bia", "Ué! Você já arrumou tudo?", 0.0)
    T.face(c.t - 0.2, "smug")
    c.fala("tiao", "Sou rápido, lembra?", 0.2)
    c.cam(0.7, 3.8)
    B.arms(g(c.t - 0.3), "relax", 0.5); B.face(g(c.t), "worried"); B.look(g(c.t), gx=0.4, gy=0.7, head=7)
    c.fala("bia", "Que pena. Eu ia arrumar com você, ouvindo música.", 0.3)
    c.cam(0.0, 5.6, zoom=0.82, dx=-0.5)
    B.turn(g(c.t), 1); B.walk(g(c.t + 0.2), c.x(4.5), speed=0.95)
    T.look(c.t + 0.4, gx=0.8, gy=-0.2); T.face(c.t + 1.2, "worried"); T.look(c.t + 2.6, gx=0.3, gy=0.8, head=8); T.face(c.t + 2.6, "sad")
    c.n("Era o último sábado da Bia em casa. E ele pulou a melhor parte.", 0.7)
    return c.fim(0.2, 0.4)


def build_balao(k=1.0):
    c = Cena("ep3_08_balao", "vila", 3, "O balão", k)
    S, u = c.S, c.u
    pombos(c, ((-3.0, 2.7, 2.0, 0.3), (0.8, 3.0, 3.0, 0.25)))
    M = c.ator("luciana", 3.2, -1, 0.9, cara="happy"); M.walk(0, c.x(-4.6), speed=0.75)
    L = c.ator("lara", -4.6, 1, 1.0, cara="happy"); L.walk(0, c.x(4.4), speed=0.9)
    T, R = tiao(c, -0.7, 1, cara="grin", rs=58, re=72, hand_r="grip")
    c.cam(0, 7.0, zoom=0.92)
    c.espera(0.3)

    def pisca(t0, d):
        a = clique(c, T, R, t0, gain=0.55); b = clique(c, T, R, t0 + d, som="plim", gain=0.5)
        S.para_tempo(t0, t0 + d, (a, b))
    c.n("Mesmo assim, ele não parou de parar.", 0.0)
    pisca(1.4, 1.1)
    t0, t1 = c.n("Parou o tempo pra dormir mais. Parou pra fugir do banho. Parou só porque podia.", 0.1)
    d = (t1 - t0) / 3
    for i in range(3):
        pisca(t0 + i * d + 0.35, 0.95)
    T.face(t0 + 0.8, "joy"); T.face(t0 + d + 0.6, "smug"); T.jump(t0 + 2 * d + 0.5, h=0.25)
    # o balão do Davi
    g = lambda x: loc(c, x)
    c.cam(1.3, 4.8)
    t = c.t
    bx, by = c.x(1.75), c.fl - 0.95 * u
    bal = S.prop("balloon", bx, by, z=1.25, scale=1.7); bal.cinza = (0, INF)
    for a in (M, L):                              # o plano novo mostra só o Davi e o Tião
        a.pose(g(t - 0.13), 0, visible=0.0)
    D = c.ator("davi", 2.2, -1, 1.3, cara="worried", visible=1.0)
    D.pose(-1, 0, visible=0.0); D.pose(g(t - 0.13), 0, visible=1.0)
    bal.key(-1, 0, visible=0.0); bal.key(g(t - 0.13), 0, visible=1.0)
    D.arms(g(t - 0.12), "reach", 0.01, rs=100, re=0, ls=95, le=0)
    for i in range(4):
        D.pose(g(t) + i * 0.5, 0.25, lean=-13); D.pose(g(t) + i * 0.5 + 0.25, 0.25, lean=2)
    S.sfx(t + 0.1, "stretch", 0.4)
    T.pose(t - 0.12, 0, x=c.x(0.4)); T.face(t, "surprised"); T.look(t, gx=0.8, gy=-0.2); T.pose(t - 0.12, 0, rs=20, re=40)
    c.fala("davi", "Tião! Meu balão não quer mais voar.", 0.0)
    T.walk(c.t - 0.4, c.x(1.05), speed=1.2)
    T.pose(c.t + 0.1, 0.3, ls=100, le=0); T.pose(c.t + 0.1, 0, hand_l="grip")
    c.t += 0.2
    t0, t1 = c.fala("tiao", "É só puxar, Davi. Assim, ó. Hum... não mexe.", 0.1)
    for i in range(3):
        T.pose(t0 + 1.3 + i * 0.45, 0.2, lean=-14); T.pose(t0 + 1.52 + i * 0.45, 0.2, lean=0)
        S.sfx(t0 + 1.3 + i * 0.45, "stretch", 0.4)
    D.arms(g(t0), "relax", 0.3)
    T.face(t1 - 0.8, "worried"); T.pose(t1, 0.3, ls=5, le=15)
    c.cam(1.8, 3.4)
    D.look(g(c.t), gx=0.5, gy=-0.6, head=-8)
    c.fala("davi", "Por que ele ficou dessa cor?", 0.2)
    c.cam(0.9, 3.2, zoom=0.9)
    T.look(c.t - 0.2, gx=-0.4, gy=0.6, head=8)
    c.fala("tiao", "Eu... não sei.", 0.3)
    c.cam(1.2, 4.8, zoom=0.84)
    S.hush(c.t - 0.2, 7.5)
    c.n("Ele sabia. Cada vez que o tempo parava, um pedacinho do mundo não voltava.", 0.2)
    # as três lembranças em cinza
    t = c.t
    pl = S.prop("planta", c.x(-1.6), c.fl + 0.02 * u, z=1.4, scale=1.2); pl.cinza = (0, INF)
    fs = flores(c, -2.7, (0, INF))
    for p in [pl] + fs:
        p.key(-1, 0, visible=0.0); p.key(g(t - 0.13), 0, visible=1.0)
    T.pose(t - 0.12, 0, x=c.x(-0.55)); T.turn(t - 0.12, -1, 0.01); T.look(t, gx=0.6, gy=0.5, head=8); T.face(t, "worried"); T.pose(t - 0.12, 0, rs=30, re=60)
    c.cam(-0.4, 6.6, zoom=0.94)
    for i in range(3):
        S.sfx(t + 0.1 + i * 0.75, "tink", 0.5)
    c.n("A flor. A planta. O balão.", 0.3)
    c.cam(-0.55, 2.8, zoom=0.88)
    T.turn(c.t - 0.1, 1); T.look(c.t, gx=0.6, gy=0.3, head=5); T.pose(c.t, 0.4, rs=58, re=72); T.face(c.t + 0.2, "determined")
    c.fala("tiao", "Só mais uma vez. Só mais uma, e eu paro.", 0.3)
    T.face(c.t, "worried")
    for i in range(4):
        S.sfx(c.t + i * 0.5, "tik", 0.7)
    c.n("Porque o dia seguinte era domingo.", 0.6)
    return c.fim(0.2, 0.5)


def build_passos(k=1.0):
    c = Cena("ep3_09_passos", "quarto_bia", 7, "Três passos", k)
    S, u = c.S, c.u
    S.fade_in = 0.5
    S.tom_parado = (0.86, 0.90, 1.12)
    mala = S.prop("mala", c.x(2.25), c.fl + 0.02 * u, z=1.2)
    B = c.ator("bia", 0.7, 1, 1.4, cara="happy")
    urso = S.prop("teddy", 0, 0, z=1.5, scale=1.15); urso.attach(-1, B, "r", dy=-0.05 * u, blend=0)
    B.pose(0, 0, rs=60, re=50, hand_r="grip")
    T, R = tiao(c, -4.2, 1, cara="sad", rs=10, re=25)
    R.key(-1, 0, visible=0.0)
    c.cam(0.3, 6.6, zoom=0.93)
    f = T.walk(0.4, c.x(-1.2), speed=1.1); passos(c, 0.4, f)
    c.espera(0.5)
    c.n("Domingo, três da tarde. A mala já estava pronta.", 0.1)
    c.t = max(c.t, f)
    c.cam(0.0, 4.6)
    B.turn(c.t - 0.3, -1); B.pose(c.t, 0.4, rs=80, re=10); B.face(c.t, "grin")
    c.fala("bia", "Olha quem eu achei! Ele vai ficar com você, pra tomar conta do quarto.", 0.1)
    c.cam(-0.45, 4.1)
    T.turn(c.t, -1); T.look(c.t, gx=0.2, gy=0.6, head=6)
    c.fala("tiao", "Eu não quero o ursinho.", 0.2)
    c.cam(0.2, 4.2)
    B.face(c.t - 0.3, "worried"); B.pose(c.t - 0.2, 0.5, rs=40, re=50)
    c.fala("bia", "Então o que você quer?", 0.2)
    c.cam(-0.45, 4.0, zoom=0.93)
    T.turn(c.t - 0.1, 1); T.look(c.t, gx=0.7, gy=-0.5, head=-6); T.face(c.t, "sad")
    c.fala("tiao", "Eu quero que as seis horas não cheguem.", 0.5)
    # ela põe o urso na mala e se abaixa
    t = c.t
    c.cam(0.4, 5.2, zoom=0.88, t=t - 0.2)
    urso.move(t, 0.5, c.x(2.25), c.fl - 0.85 * u, rot=0, arc=0.35 * u)
    B.arms(t, "relax", 0.4); B.face(t + 0.4, "sad")
    c.anda(B, t + 0.2, 0.15, speed=0.9)
    c.baixa(B, t + 1.0, "joelhos", 0.5); B.look(t + 1.2, gx=0.7, gy=0.0, head=0); B.face(t + 1.3, "happy")
    c.t = t + 1.5
    c.cam(-0.4, 3.4)
    c.fala("bia", "Ei. Eu também tô com medo, sabia?", 0.1)
    T.face(c.t - 0.1, "shout")
    c.fala("tiao", "Então não vai!", 0.4)
    T.face(c.t - 0.3, "sad"); T.look(c.t - 0.2, gx=0.2, gy=0.8, head=8)
    B.face(c.t - 0.4, "sad"); B.face(c.t + 0.5, "happy")
    t0, t1 = c.fala("bia", "Eu preciso ir, Tião. Mas eu volto. Vem cá, me dá um abraço.", 0.2)
    # levanta, vai para trás e abre os braços
    c.baixa(B, t0 + 1.4, "pe", 0.5); B.pose(t0 + 1.5, 0.8, "sine", x=c.x(0.55))
    c.cam(-0.2, 5.0, t=t0 + 1.4, zoom=0.92)
    B.pose(t0 + 2.6, 0.5, "back", ls=62, le=12, rs=70, re=8); B.face(t0 + 2.6, "grin")
    T.look(t1 - 0.6, gx=0.8, gy=-0.5, head=-7)
    c.t = max(c.t, t0 + 3.4)
    c.n("Eram só três passos. Três passos, e ele ganhava aquele abraço.", 0.2)
    t = c.t
    c.cam(-0.4, 4.0, zoom=0.93)
    T.look(t - 0.1, gx=0.5, gy=0.5, head=6)
    T.pose(t, 0.35, rs=8, re=70); R.key(t + 0.45, 0, visible=1.0); T.pose(t + 0.5, 0.4, rs=58, re=72); T.pose(t + 0.45, 0, hand_r="grip")
    S.sfx(t + 0.5, "plim", 0.4)
    c.t = t + 0.9
    c.fala("tiao", "Se o tempo não andar, você não vai embora.", 0.1)
    c.cam(-0.2, 5.0)
    B.face(c.t - 0.1, "surprised")
    t0, t1 = c.fala("bia", "Tião? O que é isso na sua mão?", 0.0)
    B.face(t1 - 0.1, "grin")
    c.t = t1 + 0.35
    T.pose(c.t - 0.2, 0.15, lid=1.0); T.pose(c.t + 1.4, 0.2, lid=0.0)
    t = c.t
    S.para_tempo(t, INF, clique(c, T, R, t, gain=0.95))
    c.cam(-0.2, 6.0, t=t + 0.75, zoom=0.88)
    c.t = t + 1.5
    c.n("E as seis horas não chegaram.", 1.2)
    silencio(c, t - 0.05, c.t)
    return c.fim(0.2, 0.6)
