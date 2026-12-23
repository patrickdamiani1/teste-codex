"""EP02 · capítulos 4 e 5: o café, o leite, o múmia-ssauro, a Lara, o esconde-esconde e a Luciana."""
from seqs.ep2_base import Cena, ESP

BRACO = ("rs", "re")


def _mesa(c, x=0.35):
    """banquinho com o café da manhã; devolve (banco, bandeja, pão1, pão2, copo)"""
    S, u = c.S, c.u
    return S.prop("banco", c.x(x), c.fl + 0.02 * u, z=1.05, w=0.72)


# ============================================================ capítulo 4
def build_cafe(k=1.0):
    c = Cena("ep2_06_cafe", "casa_depois", 4, "Café da manhã", k)
    S, u = c.S, c.u
    c.desenho()
    E = c.espelho("neutral")
    B = 0.35
    topo = c.fl - 0.53 * u
    _mesa(c, B)
    R = c.ator("roberto", -4.2, voz="tiao", z=1.4, cara="happy")
    L = c.ator("lara", 4.2, -1, 1.2, cara="worried")
    D = c.ator("davi", 4.6, -1, 1.3, cara="worried", ls=20, le=60, rs=30, re=80)
    M = c.ator("luciana", 4.6, -1, 1.1, cara="worried")
    itens = [("bandeja", 0, 0, 1.5), ("pao", 0.02, -0.08, 1.56), ("pao", 0.17, -0.07, 1.55), ("copo", 0.1, -0.1, 1.52)]
    it = []
    for nome, dx, dy, z in itens:
        p = S.prop(nome, 0, 0, z=z, cheio=1.0)
        p.attach(0, R, "r", dx=(0.12 + dx) * u, dy=(-0.04 + dy) * u, blend=0)
        it.append(p)
    band, pao1, pao2, copo = it
    R.pose(0, 0.01, rs=48, re=42, ls=40, le=52)
    c.cam(0.1, 6.4, zoom=0.92)
    c.espera(0.4)
    c.n("Então o Tião fez três coisas que aquela casa não conhecia.", 0.0)
    chega = c.anda(R, 1.2, -0.45, speed=0.58)
    t0, t1 = c.n("Falou baixo. Andou devagar. E esperou.", 0.0)
    t = max(c.t, chega + 0.3)
    # serve e se afasta
    for p, (nome, dx, dy, z) in zip(it, itens):
        p.move(t, 0.35, c.x(B + dx), topo + dy * u)
    R.arms(t + 0.35, "relax", 0.4)
    R.pose(t + 0.7, 1.2, "sine", x=c.x(-1.35))
    c.t = t + 1.5
    c.cam(-0.4, 4.4)
    R.face(c.t, "grin")
    t0, t1 = c.fala("tiao", "Fiz café da manhã! Quer dizer... fiz pão com pão.", 0.0)
    R.arms(t0 + 1.6, "shrug", 0.3)
    c.anda(L, t1 - 1.6, 2.35, speed=1.2)
    c.anda(D, t1 - 1.2, 2.85, speed=1.2)
    c.cam(0.5, 5.8)
    R.arms(c.t, "relax", 0.3); R.face(c.t, "happy")
    c.fala("tiao", "Podem pegar. Eu fico aqui no canto.", -0.1)
    c.baixa(R, c.t, "senta", 0.6)
    R.pose(c.t, 0.6, ls=16, le=40, rs=24, re=50)
    c.espera(0.2)
    c.cam(0.2, 6.0, zoom=0.9)
    c.n("Sentado no chão, até um gigante fica do tamanho de uma criança.", 0.1)
    # o Davi chega perto da mesa e pega um pão
    t = c.t
    D.look(t, gx=0.7, gy=0.3)
    c.cam(0.7, 4.6, zoom=0.9, dx=-0.4)
    c.anda(D, t, 1.75, speed=0.8)
    c.anda(D, t + 1.7, 0.92, speed=0.8)
    D.pose(t + 2.9, 0.3, rs=78, re=10)
    pao2.attach(t + 3.2, D, "r", dx=0.03 * u, dy=-0.02 * u, blend=0.2)
    D.pose(t + 3.4, 0.3, rs=45, re=70)
    c.t = t + 3.8
    D.look(c.t, gx=0.8, gy=0.0)
    c.cam(-0.15, 4.0)
    c.fala("davi", "Você não vai gritar?", 0.0)
    R.look(c.t, gx=0.8, gy=0, head=0)
    c.fala("tiao", "Não. Hoje ninguém grita.", 0.0)
    c.cam(0.7, 3.0)
    t0, t1 = c.fala("davi", "Nem se eu derrubar o leite?", -0.4)
    # o copo vira
    t = t1 - 0.1
    D.pose(t - 0.25, 0.25, rs=80, re=0)
    copo.move(t, 0.28, c.x(B + 0.3), c.fl - 0.62 * u, rot=80, ease="in")
    copo.move(t + 0.28, 0.3, c.x(B + 0.42), c.fl - 0.03 * u, rot=95, ease="in")
    copo.key(t + 0.3, 0, cheio=0.0)
    S.sfx(t, "tok", 0.8); S.sfx(t + 0.5, "splash", 1.0)
    poca = S.prop("poca", c.x(0.62), c.fl + 0.05 * u, z=0.9, w=0.0)
    poca.key(t + 0.5, 0.5, "out", w=0.75)
    S.hush(t + 0.3, 5.5)
    D.face(t + 0.4, "scared"); D.pose(t + 0.6, 0.08, lid=1.0, squash=0.9); D.auto_blink = False
    D.arms(t + 0.6, "hug", 0.15)
    c.treme(D, t + 0.7, t + 3.4, 2.5)
    for a in (L, M):
        a.face(t + 0.5, "shock")
    E.face(t + 0.5, "shock")
    R.face(t + 0.5, "surprised")
    M.pose(t + 0.3, 0.01, x=c.x(4.3))
    c.anda(M, t + 0.4, 2.95, speed=1.9)
    L.pose(t + 0.6, 0.3, "out", x=c.x(2.45))
    c.t = t + 1.2
    c.cam(0.75, 5.6, zoom=0.86, t=t + 1.0)
    c.espera(2.2)
    # é só leite
    c.cam(-0.1, 4.0)
    R.face(c.t - 0.3, "happy")
    c.fala("tiao", "Tudo bem. É só leite.", 0.3)
    t = c.t
    c.cam(0.2, 4.6)
    c.baixa(R, t, "pe", 0.45)
    c.anda(R, t + 0.45, -0.12, speed=1.0)
    c.baixa(R, t + 1.75, "joelhos", 0.4)
    pao2.move(t + 1.0, 0.3, c.x(B + 0.17), topo - 0.07 * u); E.face(t + 0.6, "worried")
    pano = S.prop("pano", 0, 0, z=1.7)
    pano.key(0, 0, visible=0.0); pano.key(t + 1.2, 0, visible=1.0)
    pano.attach(t + 1.2, R, "r", dy=0.03 * u, blend=0)
    R.pose(t + 1.9, 0.35, rs=34, re=-4, lean=24, ls=20, le=20)
    for i in range(12):
        R.pose(t + 2.3 + i * 0.45, 0.43, "sine", rs=34 + (14 if i % 2 else 0))
    poca.key(t + 2.4, 6.0, "lin", w=0.0)
    copo.key(t + 2.6, 0.3, alpha=0.0)
    S.sfx(t + 2.5, "fof", 0.4); S.sfx(t + 3.4, "fof", 0.4)
    c.t = t + 2.6
    R.look(c.t - 0.2, gx=0.9, gy=-0.1)
    c.fala("tiao", "Quer me ajudar?", 0.2)
    D.pose(c.t - 0.3, 0.3, lid=0.0, squash=1.0); D.auto_blink = True
    D.face(c.t, "surprised")
    c.cam(0.3, 3.7, zoom=0.88)
    D.face(c.t + 1.1, "happy")
    D.pose(c.t + 0.9, 0.4, rs=34, re=-6, lean=24)
    for i in range(8):
        D.pose(c.t + 1.4 + i * 0.45, 0.43, "sine", rs=34 + (12 if i % 2 == 0 else 0))
    L.face(c.t, "worried"); M.face(c.t, "worried")
    c.espera(0.5)
    c.n("Era só leite. Sempre tinha sido só leite.", 0.6)
    return c.fim(0.2)


def build_viu(k=1.0):
    """o Roberto vê, pela primeira vez, a cara do filho"""
    c = Cena("ep2_07_viu", "casa_depois", 4, "Agora você viu", k)
    S, u = c.S, c.u
    c.desenho()
    E = c.espelho("sad")
    R = c.ator("roberto", -0.25, voz="tiao", cara="worried")
    pano = S.prop("pano", 0, 0, z=1.7)
    pano.attach(0, R, "l", dy=0.05 * u, blend=0)
    E.pose(0, 0.01, rs=48, re=112)
    E.look(0, gx=0.1, gy=0.8, head=14)
    c.cam(1.0, 3.5, zoom=0.9)
    c.espera(0.5)
    c.fala("roberto", "Ele fechou os olhos. Ele achou que eu ia...", 0.4)
    c.cam(0.65, 4.0)
    c.fala("tiao", "Achou.", 0.4)
    c.cam(1.1, 3.3, zoom=0.88)
    E.look(c.t, gx=0.3, gy=0.4, head=6); E.arms(c.t, "relax", 0.6)
    c.fala("roberto", "Eu nunca tinha visto a cara dele nessa hora.", 0.4)
    c.cam(0.65, 4.0)
    c.fala("tiao", "Agora você viu.", 0.6)
    return c.fim(0.2, 0.3)


def build_dino(k=1.0):
    c = Cena("ep2_08_dino", "casa_depois", 4, "Múmia-ssauro", k)
    S, u = c.S, c.u
    c.desenho()
    E = c.espelho("worried")
    XR = -0.75
    R = c.ator("roberto", XR, voz="tiao", z=1.5, cara="happy", y=c.fl + c.desce("roberto", "joelhos"),
               lt=84, lk=84, rt=4, rk=92, ls=12, le=30, rs=20, re=45)
    D = c.ator("davi", 1.0, -1, 1.3, cara="worried")
    L = c.ator("lara", 2.45, -1, 1.2, cara="worried")
    M = c.ator("luciana", 2.95, -1, 1.1, cara="worried")
    q = S.prop("dino", 0, 0, z=1.55, sx=-1.0, fita=0.0)
    q.attach(0, D, "r", dx=0.05 * u, dy=-0.04 * u, blend=0)
    D.pose(0, 0.01, rs=50, re=55)
    c.cam(0.2, 5.0, zoom=0.92)
    c.anda(D, 0.2, 0.5, speed=0.6)
    c.espera(1.4)
    c.cam(-0.2, 3.7)
    D.look(c.t, gx=0.6, gy=0.5, head=6)
    c.fala("davi", "A pata dele quebrou. Naquele dia.", 0.3)
    R.face(c.t - 0.5, "sad")
    E.face(c.t - 0.5, "sad"); E.look(c.t - 0.4, gx=0.2, gy=0.8, head=10)
    R.pose(c.t, 0.4, rs=48, re=25); R.face(c.t + 0.3, "happy")
    c.fala("tiao", "Eu conserto. Eu sou bom com fita.", 0.0)
    # conserta com fita demais
    t = c.t
    q.attach(t, R, "r", dx=0.12 * u, dy=-0.03 * u, blend=0.3)
    R.pose(t + 0.3, 0.3, rs=55, re=45, ls=62, le=40)
    R.look(t + 0.3, gx=0.5, gy=0.5, head=8)
    c.cam(-0.35, 3.4)
    for i in range(5):
        S.sfx(t + 0.6 + i * 0.42, "rip", 0.6)
        R.pose(t + 0.55 + i * 0.42, 0.2, ls=78 if i % 2 else 52, rs=52 if i % 2 else 60)
        q.key(t + 0.6 + i * 0.42, 0.1, scale=1.12); q.key(t + 0.75 + i * 0.42, 0.15, scale=1.0)
    q.key(t + 1.45, 0, fita=1.0)
    D.arms(t + 0.4, "relax", 0.3); D.face(t + 1.5, "surprised")
    R.arms(t + 2.8, "give", 0.3, rs=55, re=10)
    S.sfx(t + 2.8, "plim", 0.6)
    R.face(t + 2.7, "grin")
    c.t = t + 3.1
    D.face(c.t, "joy"); D.arms(c.t, "cheer", 0.25)
    c.fala("davi", "Virou uma múmia!", -0.2)
    c.fala("tiao", "Um múmia-ssauro!", -0.1)
    # primeira risada da casa
    t = c.t
    D.arms(t - 0.2, "hug", 0.3)
    for i in range(6):
        D.pose(t + i * 0.24, 0.11, "out", squash=0.94); D.pose(t + 0.12 + i * 0.24, 0.11, "out", squash=1.03)
        S.sfx(t + i * 0.24, "pop", 0.3)
    D.pose(t + 1.5, 0.2, squash=1.0)
    c.cam(1.0, 5.4, zoom=0.88, dx=0.3)
    L.face(t + 0.5, "surprised"); M.face(t + 0.5, "surprised")
    L.turn(t + 0.9, 1); M.look(t + 0.9, gx=0.7, gy=0.6, head=8)
    L.look(t + 1.1, gx=0.7, gy=-0.5, head=-8)
    L.face(t + 1.6, "happy"); M.face(t + 1.6, "happy")
    c.n("Fazia muito tempo que aquela casa não ouvia esse som.", 0.2)
    L.turn(c.t - 0.4, -1); L.look(c.t - 0.3, gx=0.6, gy=0, head=0); M.look(c.t - 0.3, gx=0.6, gy=0.2, head=0)
    # o carinho
    t = c.t
    c.cam(-0.1, 4.0, zoom=0.85)
    q.place(t, c.x(XR + 1.35), c.fl - 0.14 * u)      # no corte, o dino já está no chão
    D.arms(t, "relax", 0.3); D.face(t, "happy")
    c.anda(D, t + 0.2, XR + 0.7, speed=0.6)
    # a mão sobe perto do próprio corpo e desce devagar na cabeça: nunca cruza o rosto do Davi
    R.pose(t, 0.01, rs=14, re=40, ls=12, le=30, hand_r="open")
    R.pose(t + 0.35, 0.45, rs=52, re=100)
    R.pose(t + 0.8, 0.45, rs=112, re=0)
    R.pose(t + 1.25, 0.4, rs=134, re=-62)
    R.look(t + 0.7, gx=0.6, gy=0.4, head=6); R.face(t + 0.9, "happy")
    for i in range(12):
        R.pose(t + 1.6 + i * 0.55, 0.53, "sine", rs=134 + (6 if i % 2 else 0), re=-62 - (9 if i % 2 else 0))
    D.face(t + 1.8, "joy")
    c.t = t + 2.4
    c.fala("davi", "Pai... sua mão tá leve hoje.", 0.5)
    c.cam(1.95, 3.5, zoom=0.92)
    E.pose(c.t - 0.2, 0.6, rs=36, re=92); E.look(c.t, gx=0.5, gy=0.4, head=8)
    L.arms(c.t - 0.2, "rest", 0.3)
    c.espera(2.4)
    return c.fim(0.1, 0.4)


# ============================================================ capítulo 5
def build_lara(k=1.0):
    c = Cena("ep2_09_lara", "casa_depois", 5, "A casa também é sua", k)
    S, u = c.S, c.u
    c.desenho()
    c.luz("#FFE9C9", chaves=((0, 0.8),))
    E = c.espelho("neutral")
    from seqs.ep2_base import ALT
    L = c.ator("lara", 0.75, -1, 1.2, cara="sad", y=c.fl + c.desce("lara", "encolhe"), ls=48, le=50, rs=52, re=46, **ALT["encolhe"])
    L.look(0, gx=0.3, gy=0.8, head=10)
    R = c.ator("roberto", -4.0, voz="tiao", z=1.4, cara="worried")
    c.cam(0.0, 5.6, zoom=0.9)
    c.anda(R, 0.1, -1.35, speed=1.0)
    c.espera(2.9)
    c.cam(-0.35, 4.3)
    R.look(c.t - 0.3, gx=0.7, gy=0.5, head=6)
    c.fala("tiao", "Posso sentar aqui? Se você não quiser, tudo bem.", 0.5)
    c.cam(0.0, 4.2)
    L.look(c.t, gx=0.7, gy=-0.3, head=-4)
    c.fala("lara", "...Pode. Mas longe.", 0.0)
    t = c.t
    c.cam(-0.3, 4.4, zoom=0.88)
    c.baixa(R, t, "senta", 0.7)
    R.pose(t, 0.7, ls=20, le=48, rs=26, re=56); R.look(t + 0.5, gx=0.4, gy=0.2, head=0)
    L.look(t + 0.8, gx=0.3, gy=0.6, head=6)
    c.espera(0.7)
    c.n("Confiança não volta correndo. Ela volta de pouquinho em pouquinho.", 0.2)
    c.cam(0.0, 4.0)
    L.look(c.t, gx=0.7, gy=0.0, head=0); L.face(c.t, "worried")
    c.fala("lara", "Amanhã você vai ser assim também?", 0.3)
    c.cam(0.3, 4.9)
    R.look(c.t - 0.2, gx=1.0, gy=-0.4, head=-4); R.face(c.t, "worried")
    E.look(c.t + 0.4, gx=0.1, gy=0.9, head=12); E.face(c.t + 0.4, "sad")
    c.espera(0.9)
    c.fala("tiao", "Eu não posso prometer por amanhã.", 0.1)
    L.face(c.t - 0.2, "sad")
    c.fala("lara", "Então não adianta.", -0.1)
    # ela vai saindo
    t = c.t
    c.baixa(L, t, "pe", 0.4); L.arms(t, "relax", 0.4)
    c.anda(L, t + 0.4, 2.5, speed=0.9)
    c.baixa(R, t + 0.7, "pe", 0.45); R.arms(t + 0.7, "offer", 0.4)
    c.anda(R, t + 1.2, -0.2, speed=1.4)
    c.t = t + 1.3
    c.cam(1.0, 5.0)
    t0, t1 = c.fala("tiao", "Lara! Você não tem culpa de nada. Nem você, nem o Davi, nem a sua mãe.", 0.2)
    L.look(t0 + 2.0, gx=0.2, gy=0.4, head=8)
    c.cam(1.0, 4.6)
    R.arms(c.t, "relax", 0.4)
    c.fala("tiao", "Criança nenhuma tem culpa quando um adulto grita.", 0.4)
    E.look(c.t - 1.5, gx=0.3, gy=0.3, head=4)
    L.turn(c.t - 0.2, -1); L.face(c.t - 0.2, "sad"); L.look(c.t, gx=0.6, gy=-0.3, head=0)
    c.cam(1.95, 3.5, zoom=0.93)
    c.fala("lara", "Eu achava que era porque eu fazia barulho.", 0.4)
    c.n("Nove anos de idade. E ela andava na ponta do pé dentro da própria casa.", 0.2)
    c.cam(0.9, 4.9, zoom=0.9)
    c.baixa(R, c.t, "joelhos", 0.5); R.look(c.t, gx=0.7, gy=0, head=0); R.face(c.t, "happy")
    c.fala("tiao", "Pode fazer barulho, Lara. Pode rir, pode cantar. A casa também é sua.", 0.3)
    # o abraço
    t = c.t
    xr = R.get("x", t) / u - c.st.W / 2 / u
    c.anda(L, t, xr + 0.66, speed=1.3)
    L.pose(t + 1.2, 0.35, rs=84, re=6, ls=86, le=10, lean=5)
    R.pose(t + 0.7, 0.5, rs=70, re=0, ls=66, le=0)
    R.pose(t + 1.7, 0.4, rs=44, re=36, ls=70, le=22, lean=4)
    L.face(t + 1.7, "joy"); R.face(t + 1.8, "joy")
    S.sfx(t + 1.7, "fof", 0.5); S.sfx(t + 1.8, "plim", 0.5)
    c.cam(0.1, 3.7, zoom=0.86, t=t + 1.2)
    c.t = t + 4.3
    return c.fim(0.2, 0.5)


def build_esconde(k=1.0):
    c = Cena("ep2_10_esconde", "casa_depois", 5, "Esconde-esconde", k)
    S, u = c.S, c.u
    c.desenho()
    c.luz("#FFE9C9", chaves=((0, 0.6),))
    E = c.espelho("neutral")
    R = c.ator("roberto", -0.7, voz="tiao", z=1.4, cara="happy")
    D = c.ator("davi", 0.55, -1, 1.3, cara="joy")
    L = c.ator("lara", 2.3, -1, 1.2, cara="happy")
    M = c.ator("luciana", 4.6, -1, 1.1, cara="happy")
    c.cam(0.6, 5.0)
    D.jump(0.3, h=0.2)
    c.espera(0.4)
    c.fala("davi", "Vamos brincar de esconde-esconde?", -0.1)
    R.arms(c.t, "cheer", 0.25); R.face(c.t, "grin")
    c.fala("tiao", "Vamos! Eu conto até dez.", -0.2)
    t = c.t
    c.cam(0, 6.8, zoom=0.98)
    R.turn(t, -1); R.pose(t + 0.1, 0.3, rs=62, re=118, ls=60, le=116)
    c.anda(D, t + 0.1, 4.4, speed=2.6); c.anda(L, t, 4.4, speed=2.4)
    S.sfx(t + 0.1, "patter", 0.8)
    c.t = t + 1.3
    t0, t1 = c.n("O Tião contou. Procurou atrás da poltrona. Atrás da porta. Embaixo da mesa.", 0.0)
    R.arms(t0 + 1.0, "relax", 0.3)
    c.anda(R, t0 + 1.1, -1.95, speed=2.0)
    R.pose(t0 + 1.8, 0.3, lean=16); R.pose(t0 + 2.4, 0.25, lean=0)
    c.anda(R, t0 + 2.6, 2.5, speed=2.9)
    c.anda(R, t0 + 4.4, 0.4, speed=2.2)
    R.pose(t0 + 5.5, 0.3, lean=26); R.pose(t0 + 6.6, 0.3, lean=0)
    c.t = max(c.t, t0 + 6.9)
    c.cam(0.5, 5.0, zoom=0.88)
    R.turn(c.t - 0.2, 1); R.face(c.t, "worried"); R.pose(c.t + 0.6, 0.4, ls=8, le=12, rs=30, re=135)
    S.hush(c.t, 4.4)
    c.n("Nada. Nenhum barulho. Nem uma risadinha.", 0.2)
    R.arms(c.t, "shrug", 0.3); R.face(c.t, "happy")
    c.fala("tiao", "Nossa, vocês são muito bons nisso!", -0.1)
    c.anda(L, c.t - 1.3, 2.35, speed=1.6); c.anda(D, c.t - 1.1, 2.95, speed=1.6)
    c.cam(1.7, 3.9)
    L.face(c.t, "neutral"); D.face(c.t, "neutral")
    c.fala("lara", "A gente treina muito.", 1.0)
    S.hush(c.t - 1.2, 5.5)
    R.arms(c.t - 1.0, "relax", 0.5); R.face(c.t - 0.9, "sad"); L.look(c.t - 0.9, gx=0.2, gy=0.8, head=8)
    c.cam(1.3, 3.8, zoom=0.86)
    E.face(c.t - 0.5, "sad"); E.look(c.t, gx=0.1, gy=0.6, head=8)
    c.fala("roberto", "Eles se escondiam de mim.", 0.5)
    c.n("Aquilo nunca tinha sido brincadeira.", 0.5)
    # a regra muda
    c.cam(0.7, 5.2)
    R.face(c.t, "grin"); R.arms(c.t, "point_up", 0.25)
    L.look(c.t, gx=0.7, gy=0, head=0); L.face(c.t + 0.8, "surprised"); D.face(c.t + 0.8, "joy")
    c.fala("tiao", "Então mudou a regra! Agora quem se esconde sou eu!", 0.0)
    t = c.t
    c.cam(0.3, 6.6, zoom=0.92)
    for a in (L, D):
        a.pose(t, 0.3, rs=62, re=118, ls=60, le=116); a.turn(t, 1)
    b = S.prop("banco", c.x(-1.5), c.fl + 0.04 * u, z=1.9, w=0.6)
    R.arms(t, "relax", 0.2)
    c.anda(R, t, -1.75, speed=1.9)
    R.turn(t + 1.2, 1)
    c.baixa(R, t + 1.3, "joelhos", 0.4)
    R.pose(t + 1.4, 0.4, rs=48, re=60, ls=40, le=60, lean=6)
    c.t = t + 1.4
    c.n("Esconder um homem de um metro e oitenta e cinco não é fácil.", 0.2)
    for a in (L, D):
        a.arms(c.t - 0.3, "relax", 0.3); a.turn(c.t - 0.2, -1)
    t = c.t
    c.anda(D, t, -0.55, speed=2.4); c.anda(L, t + 0.2, 0.35, speed=1.8)
    c.anda(M, t, 2.75, speed=1.4)
    c.t = t + 1.4
    c.cam(-0.7, 4.3)
    D.arms(c.t, "point", 0.2); D.face(c.t, "joy"); R.face(c.t + 0.3, "shock")
    S.sfx(c.t, "ding", 0.5)
    c.fala("davi", "Achei! Você tá inteiro de fora!", -0.1)
    R.face(c.t, "worried")
    c.fala("tiao", "Droga! Ser grande não ajuda.", 0.0)
    R.face(c.t, "joy"); L.face(c.t, "joy"); D.arms(c.t, "hug", 0.2)
    for a, d in ((D, 0), (L, 0.1), (R, 0.05)):
        for i in range(8):
            a.pose(c.t + d + i * 0.25, 0.12, "out", squash=0.95); a.pose(c.t + d + 0.13 + i * 0.25, 0.11, "out", squash=1.02)
        a.pose(c.t + d + 2.05, 0.2, squash=1.0)
    c.espera(0.4)
    c.cam(0.6, 6.3, zoom=0.9, dx=0.2)
    c.espera(1.1)
    M.look(c.t, gx=0.7, gy=0.2)
    c.cam(2.1, 3.6)
    c.fala("luciana", "Faz tempo que eu não escuto eles rindo assim.", 0.1)
    c.cam(-0.6, 4.4)
    R.look(c.t, gx=0.8, gy=-0.1); R.face(c.t, "happy")
    c.fala("tiao", "Eles têm uma risada bonita, né?", 0.5)
    return c.fim(0.2, 0.4)


def build_conversa(k=1.0):
    c = Cena("ep2_11_conversa", "casa_depois", 5, "O que a Luciana disse", k)
    S, u = c.S, c.u
    c.desenho()
    c.luz("#FFD9A6", chaves=((0, 0.75),))
    E = c.espelho("neutral")
    M = c.ator("luciana", -1.3, 1, 1.2, cara="neutral", y=c.assento("luciana", 0.44), legs="sit", ls=22, le=42, rs=28, re=46)
    S.prop("banco", c.x(0.3), c.fl + 0.02 * u, z=0.9, w=0.55)
    R = c.ator("roberto", 0.35, -1, 1.3, voz="tiao", cara="neutral", y=c.assento("roberto", 0.56), legs="sit", ls=20, le=46, rs=26, re=50)
    c.cam(-0.1, 5.2, zoom=0.9)
    c.espera(0.8)
    M.look(0.2, gx=0.6, gy=0)
    c.cam(-0.6, 4.0)
    c.fala("luciana", "Foi um dia bonito, Roberto.", 0.2)
    R.face(c.t - 0.3, "happy")
    c.cam(-0.9, 3.2, zoom=0.88)
    M.look(c.t, gx=0.3, gy=0.6, head=6); M.face(c.t, "sad")
    c.fala("luciana", "Mas você já me deu um dia bonito antes. E depois voltou tudo.", 0.2)
    c.cam(-0.1, 3.9)
    R.face(c.t - 0.8, "sad")
    c.fala("tiao", "Eu sei. Quer dizer... eu imagino.", 0.2)
    c.cam(-0.9, 3.2, zoom=0.85)
    M.look(c.t, gx=0.7, gy=0.0, head=0); M.face(c.t, "neutral")
    t0, t1 = c.fala("luciana", "Eu não quero só um dia bom. Eu quero paz. Pros meus filhos e pra mim.", 0.4)
    M.pose(t0 + 2.2, 0.5, rs=30, re=112)
    c.cam(-0.2, 4.6)
    M.pose(c.t, 0.5, rs=28, re=46)
    E.face(c.t, "worried")
    t0, t1 = c.fala("luciana", "Eu falei com a minha irmã. Se precisar, a gente vai pra lá.", 0.4)
    E.face(t1, "shock"); E.pose(t1, 0.2, ls=95, le=0, rs=98, re=0, lean=6)
    # ele olha para o espelho
    R.look(c.t - 0.2, gx=-0.4, gy=0.2, head=4)
    c.espera(0.4)
    c.cam(0.2, 4.6)
    R.look(c.t, gx=0.7, gy=0, head=0); R.face(c.t, "neutral")
    c.fala("tiao", "Você tá certa.", 0.0)
    c.cam(1.05, 3.6)
    E.face(c.t, "shout")
    c.fala("roberto", "O quê? Não! Fala pra ela ficar!", -0.1)
    R.turn(c.t - 0.15, 1); R.face(c.t, "determined")
    c.cam(0.6, 4.2)
    c.fala("tiao", "Não. Você escuta.", 0.3)
    E.arms(c.t - 0.3, "relax", 0.6); E.pose(c.t - 0.3, 0.4, lean=0); E.face(c.t - 0.2, "sad")
    c.cam(-0.6, 4.2)
    M.face(c.t, "surprised")
    c.fala("luciana", "Com quem você tá falando?", 0.2)
    R.turn(c.t - 0.2, -1); R.face(c.t, "happy")
    c.fala("tiao", "Com alguém que precisava ouvir isso.", 0.4)
    M.face(c.t - 0.3, "neutral")
    c.cam(0.2, 5.4, zoom=0.92, dx=0.3)
    c.n("O Roberto tinha escutado gritos a vida toda. Os dele.", 0.3)
    c.cam(1.0, 3.7, zoom=0.84)
    E.look(c.t, gx=0.8, gy=0.1, head=0)
    c.n("Naquele dia, ele escutou a Luciana.", 0.7)
    return c.fim(0.2, 0.5)
