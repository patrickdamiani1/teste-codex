"""EP05 · base: Tião em cada idade, caderninho da avó na tela e cenas que nunca cortam ninguém."""
import math
import skia
from rig import C, P_fill, P_line, Rig, DEFAULT_POSE, SPECS
from scene import FONT, W, H, FACES, ARMS
from seqs.ep4_base import Noite, abre_planos

ESCALA = {3: 0.62, 4: 0.67, 5: 0.72, 6: 0.8, 7: 0.85, 8: 0.9, 9: 0.95, 10: 1.0}


class Treino(Noite):
    def __init__(self, sid, set_name, ch, title, k=1.0):
        super().__init__(sid, set_name, ch, title, k, ceu=False)

    def tiao(self, idade, x, facing=1, z=1.4, cara="happy", **p):
        """o Tião com a idade certa; até os 5 anos a voz é um pouco mais aguda"""
        return self.ator("tiao", x, facing, z, cara=cara, scale=ESCALA[idade], pencil=0.0, voz="tiaozinho" if idade < 6 else None, **p)

    def bia(self, idade, x, facing=1, z=1.3, cara="happy", **p):
        return self.ator("bia", x, facing, z, cara=cara, scale=ESCALA[idade] * 0.84, **p)

    def roteiro(self, nome, elenco, geral, clima="alegre", pula=0):
        from seqs.ep5_roteiro import FALAS
        self._falas, self.el, self.geral, self.clima, self._ni, self._corte = iter(FALAS[nome][pula:]), {q.kname: q for q in elenco}, geral, clima, 0, -9.0
        return self

    def fecha_cena(self, pad=0.3, fade=0.0, abre=True):
        resto = list(self._falas)
        assert not resto, f"{self.S.sid}: faltou {resto}"
        S = self.fim(pad, fade)
        if abre:
            S.abre = abre_planos(S, self.st.ppm, [getattr(a, "kname", "") for a in S.items if hasattr(a, "rig") and getattr(a, "kname", "") not in ("tiao do canto", "bebe")])
        return S

    def senta(self, a, t, dur=0.45, modo="senta"):
        """senta no chão respeitando o tamanho do personagem"""
        from seqs.ep2_base import ALT
        a.pose(t, dur, "io", y=self.fl + self.desce(a.rig.key, modo) * a.get("scale", t), **ALT[modo])
        return t + dur

    def nota(self, t0, t1, ano, licao):
        """o caderninho da avó aparece no canto com a lição do ano"""
        def draw(cv, t):
            if not t0 <= t < t1:
                return
            d = t - t0; k = (1 - math.exp(-10 * d) * math.cos(14 * d)) if t < t1 - 0.18 else (t1 - t) / 0.18
            cv.save(); cv.translate(360, 215); cv.rotate(-4); cv.scale(k, k)
            r = skia.Rect.MakeLTRB(-262, -132, 262, 132)
            cv.drawRoundRect(r, 22, 22, P_line(20)); cv.drawRoundRect(r, 22, 22, P_fill("#E2433C"))
            q = skia.Rect.MakeLTRB(-226, -112, 244, 112); cv.drawRoundRect(q, 12, 12, P_fill("#FFF8E6"))
            for y in (-40, 14, 68):
                cv.drawLine(-210, y + 14, 228, y + 14, P_line(3, "#BFD9EA"))
            for i in range(6):
                cv.drawCircle(-244, -105 + i * 42, 9, P_line(6)); cv.drawCircle(-244, -105 + i * 42, 9, P_fill("#FBF8F3"))
            f = skia.Font(FONT, 50); f.setEmbolden(True); cv.drawString(ano, -200, -34, f, P_fill("#E2433C"))
            z = 62
            while skia.Font(FONT, z).measureText(licao) > 350:
                z -= 2
            f = skia.Font(FONT, z); n = max(0, int((d - 0.3) * 16)); cv.drawString(licao[:n], -200, 52, f, P_fill("#321A38"))
            if d > 0.45 + len(licao) / 16:
                w = min(-200 + f.measureText(licao) + 26, 176); p = skia.Path(); p.moveTo(w, 34); p.lineTo(w + 16, 52); p.lineTo(w + 46, 10); cv.drawPath(p, P_line(13, "#3FA05A"))
            cv.restore()
        self.S.custom(draw, screen=True); self.S.sfx(t0, "pop", 0.45); self.S.sfx(t0 + 0.5 + len(licao) / 16, "plim", 0.35)

    def idade(self, texto, t0=0.1, fim=1e9):
        from seqs.ep5_previa import idade
        idade(self, texto, t0, fim)

    def joga(self, de, para, obj, t, lado="r", dur=0.42, arco=0.2):
        from seqs.ep5_previa import arremessa
        return arremessa(self, obj, t, de, para, lado, dur, arco)


def boneco(cv, chave, x, y, altura, cara="happy", braco="rest", cor=None, **pose):
    """um personagem parado, desenhado em qualquer lugar da tela; altura em pixels"""
    s = SPECS[chave]; r = Rig(chave, 100.0)
    if cor:
        r.s = dict(r.s, **cor)
    p = dict(DEFAULT_POSE, x=x, y=y, scale=altura / (s["height_m"] * 100.0), pencil=0.0)
    p.update(ARMS[braco]); p.update(FACES[cara]); p.update(pose)
    r.draw(cv, p)
