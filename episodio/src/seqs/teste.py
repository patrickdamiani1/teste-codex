"""Prévia de 10 s para validar imagem e vozes (ElevenLabs).

Mudanças em relação ao corte anterior:
- Tião de corpo inteiro, de pé no chão do quarto (antes ficava "sem perna" atrás da cama);
- poucos planos e movimentos lentos de câmera, sem cortes picados;
- vozes da ElevenLabs: narrador natural e simples, Tião com voz de personagem jovem.
"""
from scene import Seq


def build(k=1.0):
    S = Seq("teste_10s", "quarto", 1, "Prévia", k=k, music=1)
    st = S.set
    ce, fl = st.ceil_y, st.floor_y
    S.prop("fan", *st.a("fan"), z=0.2, ang=0.0).key(0, 60, "lin", ang=60 * 140)
    clock = S.prop("clock", 1180, ce + 50, rot=180, z=0.6, ring=1.0)
    S.prop("pillow", 880, ce + 58, rot=8, z=0.7)
    S.prop("poster", 2185, 830, z=-1, depth=1.5)
    S.prop("door", 2807, 1394, z=-0.5, depth=1.52, open=0.0)
    T = S.actor("tiao", x=1350, facing=-1, outfit="pajama", feet="bare")
    T.z = 1
    T.look(0, gx=-0.3, gy=-1.0, head=-14)
    T.face(0, "annoyed")
    T.arms(0, "relax", 0.01)
    S.sfx(0.0, "alarm", 0.35)

    # plano geral, corpo inteiro: quarto, cama, Tião olhando o teto
    S.cut(0, 1450, 900, 2900)
    S.move(0.1, 2.0, 1400, 960, 2700, ease="sine")
    S.t = 0.7
    t0, t1 = S.say("narrador", "Esse é o Tião.", gap=0.15)
    T.look(t0 + 0.2, gx=0.0, gy=0.0, head=0)          # olha pra câmera
    T.face(t0 + 0.3, "neutral")
    T.blink(t0 + 0.6)
    # a câmera sobe devagar até o teto
    S.move(t1 - 0.1, 1.8, 1090, ce + 190, 1150, ease="io")
    T.look(t1 + 0.2, gx=-0.4, gy=-1.0, head=-16)
    T.face(t1 + 0.3, "annoyed")
    t0, t1 = S.say("narrador", "Aquilo no teto é o despertador dele.", gap=0.2)
    S.move(t1 - 0.3, 1.2, 1000, ce + 190, 1100, ease="sine")
    t0, t1 = S.say("narrador", "E aquilo... era o travesseiro.", gap=0.25)
    clock.key(t1 - 0.2, 0, ring=0.0)
    S.sfx(t1 - 0.2, "alarm_stop", 0.4)
    # volta pro Tião, corpo inteiro, e ele reclama
    t = S.t
    S.cut(t, 1300, fl - 370, 1500)
    T.look(t + 0.1, gx=0.0, gy=0.0, head=0)
    T.anticip(t + 0.35)
    T.arms(t + 0.35, "shrug", 0.25, ease="back")
    T.face(t + 0.4, "shout")
    S.t = t + 0.5
    t0, t1 = S.say("tiao", "Mas por quê?!", gap=0.3)
    T.face(t1 + 0.1, "sad")
    T.arms(t1 + 0.2, "relax", 0.6)
    T.look(t1 + 0.4, gx=-0.3, gy=-1.0, head=-14)
    S.move(t1, 1.6, 1300, fl - 400, 1650, ease="sine")
    S.t = max(S.t, 10.0)
    S.end(0.0)
    return S
