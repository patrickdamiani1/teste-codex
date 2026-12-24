"""Capa do EP06 (1280x720), em entrega/ep06/: o Papai Noel leva um susto com o Tião saindo de dentro do saco."""
import sys, os
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); sys.path.insert(0, os.path.join(R, "src"))
from PIL import Image
from seqs.ep6_base import Natal
from seqs.ep6_fabrica import _solto, saco_com_gente
from natal import neve

c = Natal("capa", "vila_neve", "capa", ceu=True); S, u = c.S, c.u
neve(S, 90, 8, 9); c.cam(0.08, 3.95, t=0, zoom=1.0)
T = _solto(S, c.tiao(-0.62, 1, 1.3, "joy", y=c.fl - 0.16 * u)); T.pose(-1, 0, eyes="open", gaze_x=0.5, gaze_y=-0.2, gorro=1.0, scale=1.0)
N = c.ator("noel", 0.92, -1, 1.0, cara="shock"); N.pose(-1, 0, eyes="open", gaze_x=0.6, gaze_y=0.3, rs=118, re=38, ls=-118, le=-38, hand_l="open", hand_r="open", lean=-5)
import skia; from rig import P_fill
S.custom(lambda cv, t: cv.drawRect(skia.Rect.MakeWH(c.st.W, c.st.H), P_fill("#2A1240", 50)), z=0.1)
saco_com_gente(S, u, lambda t: (c.x(-0.62), c.fl, 0.0, 1.0), [T], z=1.15)
S.t = 3; S.duration = 3
p = os.environ.get("SAIDA", f"{R}/entrega/ep06/thumbnail.png"); S.still(0.35, p)
i = Image.open(p).convert("RGB").resize((1280, 720), Image.LANCZOS); i.save(p); i.save(p[:-3] + "jpg", quality=93)
