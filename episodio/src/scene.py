"""Motor de cenas: atores, objetos, câmera, falas, efeitos e renderização com Skia."""
import os, json, math, hashlib, subprocess, random
import numpy as np
import skia

from anim import Animated, Track, clamp, lerp, EASES
from rig import Rig, DEFAULT_POSE, P_fill, P_line, C
import props as PR
import voices

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SETS_DIR = os.path.join(ROOT, "assets", "sets")
FONT = skia.Typeface.MakeFromFile(os.path.join(ROOT, "assets", "fonts", "Fredoka.ttf"))
W, H, FPS = 1920, 1080, 30


# ======================================================================= cenário
class SetInfo:
    _cache = {}

    def __init__(self, name):
        self.name = name
        meta = json.load(open(os.path.join(SETS_DIR, name + ".json")))
        self.meta = meta
        self.W, self.H = meta["_size"]
        self.ppm = meta["_px_per_m"]
        p0 = meta["_px_per_m_y"]["0"]
        p3 = meta["_px_per_m_y"]["3"]
        self.D = 3 * p3 / (p0 - p3)
        self.ceil_y = meta["ceil_l"][1] if "ceil_l" in meta else None
        if "floor_l" in meta:
            self.floor_y = meta["floor_l"][1]
        elif self.ceil_y is not None:
            self.floor_y = self.ceil_y + 2.7 * self.ppm
        else:
            self.floor_y = self.H * 0.85
        # linha do horizonte (altura da câmera) para posicionar coisas em outras profundidades
        self.cam_h = 1.35 if self.ceil_y is not None else 1.4
        self.ground_z = 0.0 if self.name != "rua" else 0.12
        self.horizon = self.floor_y - (self.cam_h - self.ground_z) * self.ppm

    def a(self, name):
        return tuple(self.meta[name])

    def ppm_at(self, depth):
        return self.ppm * self.D / (self.D + depth)

    def at(self, x_m, z_m, depth=0.0):
        """Ponto do mundo (metros) -> pixels do cenário."""
        k = self.ppm_at(depth)
        return self.W / 2 + x_m * k, self.horizon + (self.cam_h - z_m) * k

    def x(self, meters):
        """x em metros no plano do palco -> pixels."""
        return self.W / 2 + meters * self.ppm

    def image(self, layer=None, blur=False):
        key = (self.name, layer, blur)
        if key not in SetInfo._cache:
            fn = self.name + (f"_{layer}" if layer else "") + ".png"
            img = skia.Image.open(os.path.join(SETS_DIR, fn))
            if blur:
                surf = skia.Surface(img.width(), img.height())
                cv = surf.getCanvas()
                pt = skia.Paint(ImageFilter=skia.ImageFilters.Blur(5, 5, skia.TileMode.kClamp))
                cv.drawImage(img, 0, 0, skia.SamplingOptions(), pt)
                img = surf.makeImageSnapshot()
            SetInfo._cache[key] = img.makeRasterImage().withDefaultMipmaps()   # já aberta: não relê o arquivo a cada quadro
        return SetInfo._cache[key]


# ======================================================================= ator
ARMS = {
    "rest": dict(ls=-6, le=12, rs=14, re=14, hand_l="open", hand_r="open"),
    "relax": dict(ls=4, le=18, rs=-4, re=18, hand_l="open", hand_r="open"),
    "up": dict(ls=170, le=10, rs=192, re=-8, hand_l="open", hand_r="open"),
    "reach_up": dict(ls=10, le=10, rs=172, re=4, hand_l="open", hand_r="open"),
    "hold": dict(ls=25, le=70, rs=20, re=75, hand_l="grip", hand_r="grip"),
    "hold_high": dict(ls=55, le=60, rs=50, re=65, hand_l="grip", hand_r="grip"),
    "hug": dict(ls=40, le=75, rs=35, re=80, hand_l="grip", hand_r="grip"),
    "shrug": dict(ls=-25, le=95, rs=25, re=85, hand_l="open", hand_r="open"),
    "point": dict(ls=8, le=10, rs=88, re=0, hand_l="open", hand_r="point"),
    "point_up": dict(ls=8, le=10, rs=155, re=0, hand_l="open", hand_r="point"),
    "give": dict(ls=8, le=10, rs=70, re=15, hand_l="open", hand_r="grip"),
    "offer": dict(ls=8, le=10, rs=60, re=25, hand_l="open", hand_r="open"),
    "think": dict(ls=20, le=80, rs=30, re=135, hand_l="fist", hand_r="fist"),
    "mouth": dict(ls=8, le=10, rs=40, re=125, hand_l="open", hand_r="grip"),
    "ears": dict(ls=165, le=75, rs=158, re=80, hand_l="open", hand_r="open"),
    "fists": dict(ls=30, le=110, rs=35, re=105, hand_l="fist", hand_r="fist"),
    "cheer": dict(ls=165, le=20, rs=200, re=-20, hand_l="fist", hand_r="fist"),
    "reach": dict(ls=80, le=8, rs=85, re=5, hand_l="open", hand_r="open"),
    "panic": dict(ls=150, le=40, rs=205, re=-35, hand_l="open", hand_r="open"),
    "phone": dict(ls=8, le=10, rs=35, re=110, hand_l="open", hand_r="grip"),
    "sling": dict(ls=115, le=0, rs=95, re=95, hand_l="grip", hand_r="grip"),
    "stretch": dict(ls=-70, le=0, rs=80, re=0, hand_l="grip", hand_r="grip"),
}

FACES = {
    "neutral": dict(brow=0.0, brow_ang=0, mouth="neutral", eyes="open"),
    "happy": dict(brow=0.25, brow_ang=-3, mouth="smile", eyes="open"),
    "grin": dict(brow=0.4, brow_ang=-4, mouth="grin", eyes="open"),
    "joy": dict(brow=0.5, brow_ang=-5, mouth="grin", eyes="happy"),
    "surprised": dict(brow=1.0, brow_ang=-6, mouth="o", eyes="open"),
    "shock": dict(brow=1.3, brow_ang=-8, mouth="o", eyes="small"),
    "annoyed": dict(brow=-0.35, brow_ang=12, mouth="frown", eyes="open"),
    "worried": dict(brow=0.6, brow_ang=-16, mouth="wavy", eyes="open"),
    "determined": dict(brow=-0.25, brow_ang=14, mouth="smile", eyes="open"),
    "grit": dict(brow=-0.3, brow_ang=16, mouth="grit", eyes="open"),
    "smug": dict(brow=0.1, brow_ang=6, mouth="smile", eyes="open"),
    "sad": dict(brow=0.4, brow_ang=-18, mouth="frown", eyes="open"),
    "scared": dict(brow=1.0, brow_ang=-14, mouth="wavy", eyes="small"),
    "bored": dict(brow=-0.2, brow_ang=0, mouth="neutral", eyes="open"),
    "shout": dict(brow=0.8, brow_ang=10, mouth="shout", eyes="open"),
}


class Actor(Animated):
    def __init__(self, seq, key, **pose):
        d = dict(DEFAULT_POSE)
        d.update(pose)
        super().__init__(**d)
        self.seq, self.kname = seq, key
        self.rig = Rig(key, seq.set.ppm)
        self.z = 0.0
        self.auto_blink = True
        self.seed = hash(key) % 1000

    def pose(self, t, dur=0.3, ease="io", **vals):
        return Animated.key(self, t, dur, ease, **vals)

    def arms(self, t, name, dur=0.3, ease="io", **extra):
        v = dict(ARMS[name]); v.update(extra)
        hands = {k: v.pop(k) for k in ("hand_l", "hand_r") if k in v}
        Animated.key(self, t, dur, ease, **v)
        Animated.key(self, t + dur * 0.5, 0, **hands)
        return t + dur

    def face(self, t, name, dur=0.15, **extra):
        v = dict(FACES[name]); v.update(extra)
        strs = {k: v.pop(k) for k in ("mouth", "eyes") if k in v}
        Animated.key(self, t, dur, "io", **v)
        Animated.key(self, t + dur * 0.3, 0, **strs)
        return t + dur

    def look(self, t, gx=0.0, gy=0.0, turn=None, head=None, lean=None):
        """Olhar primeiro, depois cabeça, depois corpo."""
        Animated.key(self, t, 0.1, "out", gaze_x=gx, gaze_y=gy)
        hv = {}
        if turn is not None:
            hv["head_turn"] = turn
        if head is not None:
            hv["head_rot"] = head
        if hv:
            Animated.key(self, t + 0.08, 0.28, "io", **hv)
        if lean is not None:
            Animated.key(self, t + 0.18, 0.4, "io", lean=lean)
        return t + 0.5

    def look_up(self, t, amount=1.0):
        return self.look(t, gx=0.2, gy=-1.0 * amount, head=-14 * amount, lean=-5 * amount)

    def turn(self, t, facing, dur=0.18):
        Animated.key(self, t, dur, "io", facing=facing)
        return t + dur

    def walk(self, t, x_to, speed=1.2, face=True):
        x0 = self.get("x", t)
        dist = abs(x_to - x0)
        if dist < 1:
            return t
        if face:
            f = 1.0 if x_to > x0 else -1.0
            if math.copysign(1, self.get("facing", t)) != f:
                self.turn(t, f)
                t += 0.15
        d = dist / (speed * self.seq.set.ppm * self.get("scale", t))
        Animated.key(self, t, d, "sine", x=x_to)
        return t + d

    def jump(self, t, h=0.35, up=0.28, down=0.25):
        px = h * self.seq.set.ppm
        Animated.key(self, t, 0.12, "out", squash=0.86)
        Animated.key(self, t + 0.12, 0.06, "out", squash=1.1)
        Animated.key(self, t + 0.12, up, "out", lift=px)
        Animated.key(self, t + 0.12 + up * 0.6, 0.1, "io", squash=1.0)
        Animated.key(self, t + 0.12 + up, down, "in", lift=0.0)
        tl = t + 0.12 + up + down
        Animated.key(self, tl, 0.06, "out", squash=0.88)
        Animated.key(self, tl + 0.06, 0.25, "back", squash=1.0)
        return tl

    def anticip(self, t, k=0.92, dur=0.12):
        """Pequena antecipação (agacha e volta)."""
        Animated.key(self, t, dur, "out", squash=k)
        Animated.key(self, t + dur, 0.2, "back", squash=1.0)
        return t + dur

    def blink(self, t):
        Animated.key(self, t, 0.06, "in", lid=1.0)
        Animated.key(self, t + 0.1, 0.08, "out", lid=0.0)

    def startle(self, t):
        """Susto: sobe um pouco, olhos e braços abrem."""
        self.face(t, "shock", 0.05)
        Animated.key(self, t, 0.08, "out", squash=1.12, lift=self.seq.set.ppm * 0.08)
        Animated.key(self, t + 0.12, 0.25, "back", squash=1.0, lift=0.0)
        return t + 0.4


# ======================================================================= objeto
IMPACT_SFX = {"clock": "clank", "remote": "tok", "coin": "tink", "phone": "tok", "spoon": "tink",
              "pencil": "tok", "watermelon": "thud", "star": "plim", "cereal_box": "tok", "toast": "fof",
              "sneaker": "tok", "ball": "fof"}


class Prop(Animated):
    def __init__(self, seq, kind, x, y, rot=0.0, scale=1.0, z=0.5, depth=0.0, **st):
        base = dict(alpha=1.0, visible=1.0, sx=1.0, sy=1.0, scale=scale)
        base.update({k: v for k, v in st.items() if isinstance(v, (int, float))})
        super().__init__(**base)
        self.seq, self.kind, self.z = seq, kind, z
        self.st = {k: v for k, v in st.items() if not isinstance(v, (int, float))}
        self.depth = depth
        self.segs = [dict(type="static", t0=-1e9, x=x, y=y, rot=rot)]
        self.shadow_ceiling = True

    @property
    def u(self):
        return self.seq.set.ppm_at(self.depth)

    def half(self):
        return PR.HALF_H.get(self.kind, 0.1) * self.u * self.get("scale", 0)

    # ------------------------------------------------ segmentos de movimento
    def _seg_at(self, t):
        s = self.segs[0]
        for g in self.segs:
            if g["t0"] <= t:
                s = g
            else:
                break
        return s

    def state(self, t):
        g = self._seg_at(t)
        ty = g["type"]
        sq = 0.0
        if ty == "static":
            return g["x"], g["y"], g["rot"], sq
        if ty == "tween":
            u = clamp((t - g["t0"]) / max(1e-6, g["t1"] - g["t0"]))
            u = EASES[g["ease"]](u)
            x = lerp(g["x0"], g["x1"], u)
            y = lerp(g["y0"], g["y1"], u)
            if g.get("arc"):
                y -= g["arc"] * 4 * u * (1 - u)
            return x, y, lerp(g["r0"], g["r1"], u), sq
        if ty == "attach":
            a = g["actor"]
            p = a.snapshot(t)
            if g["side"] == "mouth":
                hx, hy = a.rig.head_world(p)
                r = a.rig.head_radius_px(p)
                f0 = 1 if p["facing"] >= 0 else -1
                hx += f0 * r * 0.45
                hy += r * 0.5
            else:
                hx, hy = a.rig.hand_world(p, g["side"])
            f = 1 if p["facing"] >= 0 else -1
            x, y, r = hx + g["dx"] * f, hy + g["dy"], g["rot"] * f
            u = clamp((t - g["t0"]) / g["blend"]) if g["blend"] > 0 else 1.0
            if u < 1:
                u = EASES["io"](u)
                x, y, r = lerp(g["px"], x, u), lerp(g["py"], y, u), lerp(g["pr"], r, u)
            return x, y, r, sq
        if ty == "fly":
            dt = t - g["t0"]
            if g["t_hit"] is not None and t >= g["t_hit"]:
                dh = t - g["t_hit"]
                sq = math.exp(-9 * dh) * math.cos(22 * dh) * 0.28
                return g["x_hit"], g["y_hit"], g["land_rot"], sq
            x = g["x0"] + g["vx"] * dt
            y = g["y0"] + g["vy"] * dt + 0.5 * g["g"] * dt * dt
            if g.get("wobble"):
                x += math.sin(dt * 3 + g["x0"]) * g["wobble"]
            total = g["t_hit"] - g["t0"] if g["t_hit"] is not None else 1.0
            u = clamp(dt / total) if g["t_hit"] is not None else dt
            rot = g["r0"] + g["spin"] * dt if g["t_hit"] is None else lerp(g["r0"], g["land_rot"], EASES["out"](u))
            return x, y, rot, sq
        raise ValueError(ty)

    def pos(self, t):
        x, y, r, _ = self.state(t)
        return x, y

    def place(self, t, x, y, rot=0.0):
        self.segs.append(dict(type="static", t0=t, x=x, y=y, rot=rot))
        self.segs.sort(key=lambda g: g["t0"])

    def move(self, t, dur, x, y, rot=None, ease="io", arc=0.0):
        x0, y0, r0, _ = self.state(t)
        self.segs.append(dict(type="tween", t0=t, t1=t + dur, x0=x0, y0=y0, r0=r0, x1=x, y1=y,
                              r1=r0 if rot is None else rot, ease=ease, arc=arc))
        self.segs.append(dict(type="static", t0=t + dur, x=x, y=y, rot=r0 if rot is None else rot))
        self.segs.sort(key=lambda g: g["t0"])
        return t + dur

    def attach(self, t, actor, side="r", dx=0.0, dy=0.0, rot=0.0, blend=0.18):
        px, py, pr, _ = self.state(t)
        self.segs.append(dict(type="attach", t0=t, actor=actor, side=side, dx=dx, dy=dy, rot=rot,
                              blend=blend, px=px, py=py, pr=pr))
        self.segs.sort(key=lambda g: g["t0"])
        return t

    def release(self, t, up=True, stop_y="ceiling", vx=0.0, vy=0.0, spin=None, land_rot=None, g=0.62,
                wobble=0.0, sfx=True, whoosh=True):
        """Solta o objeto. up=True: cai pra cima (regra do Tião). Retorna instante do impacto (ou None)."""
        x0, y0, r0, _ = self.state(t)
        ppm = self.u
        gg = -9.8 * g * ppm if up else 9.8 * g * ppm
        if stop_y == "ceiling":
            stop_y = self.seq.set.ceil_y + self.half() if up else None
        elif stop_y == "floor":
            stop_y = self.seq.set.floor_y - self.half()
        t_hit = None
        x_hit = y_hit = None
        if stop_y is not None:
            # resolve y0 + vy*dt + 0.5*gg*dt^2 = stop_y
            a, b, c = 0.5 * gg, vy, y0 - stop_y
            disc = b * b - 4 * a * c
            if disc >= 0 and a != 0:
                r1 = (-b + math.sqrt(disc)) / (2 * a)
                r2 = (-b - math.sqrt(disc)) / (2 * a)
                cands = [r for r in (r1, r2) if r > 1e-3]
                if cands:
                    dt = min(cands)
                    t_hit = t + dt
                    x_hit = x0 + vx * dt + (math.sin(dt * 3 + x0) * wobble if wobble else 0)
                    y_hit = stop_y
        if spin is None:
            spin = random.Random(int(x0)).uniform(-260, 260)
        if land_rot is None:
            land_rot = r0 + (spin * ((t_hit - t) if t_hit else 0.5)) * 0.6
        self.segs.append(dict(type="fly", t0=t, x0=x0, y0=y0, r0=r0, vx=vx, vy=vy, g=gg, spin=spin,
                              t_hit=t_hit, x_hit=x_hit, y_hit=y_hit, land_rot=land_rot, wobble=wobble))
        self.segs.sort(key=lambda g_: g_["t0"])
        if sfx and whoosh:
            self.seq.sfx(t, "whoosh_up" if up else "whoosh_down", 0.5)
        if sfx and t_hit is not None:
            self.seq.sfx(t_hit, IMPACT_SFX.get(self.kind, "fof"), 0.8)
        return t_hit

    # ------------------------------------------------ desenho
    def draw(self, canvas, t):
        if self.get("visible", t) < 0.5:
            return
        x, y, rot, sq = self.state(t)
        st = dict(self.st)
        for k in self.tracks:
            st[k] = self.get(k, t)
        st["t"] = t
        st["font"] = FONT
        sc = st.get("scale", 1.0)
        a = self.get("alpha", t)
        g = self._seg_at(t)
        u = self.u
        # sombra de contato no teto quando grudado
        if g["type"] == "fly" and g["t_hit"] is not None and t >= g["t_hit"] and g["g"] < 0 and self.shadow_ceiling:
            w = self.half() * 2.2
            canvas.drawOval(skia.Rect.MakeXYWH(x - w / 2, y - self.half() - w * 0.06, w, w * 0.12),
                            P_fill("#321A38", 45))
        canvas.save()
        canvas.translate(x, y)
        canvas.rotate(rot)
        canvas.scale(sc * self.get("sx", t) * (1 + sq * 0.6), sc * self.get("sy", t) * (1 - sq))
        if a < 0.999:
            canvas.saveLayerAlpha(None, int(255 * a))
        PR.DRAW[self.kind](canvas, u, st)
        if a < 0.999:
            canvas.restore()
        canvas.restore()


class Layer:
    """Imagem de camada do Blender (com alfa) com transformação animável em torno de um pivô."""

    def __init__(self, seq, name, pivot, z=-10):
        self.seq, self.name, self.z = seq, name, z
        self.pivot = pivot
        self.anim = Animated(dx=0.0, dy=0.0, rot=0.0, alpha=1.0)

    def draw(self, canvas, t):
        a = self.anim.get("alpha", t)
        if a <= 0.01:
            return
        img = self.seq.set.image(self.name, blur=getattr(self.seq, "_blur", False))
        canvas.save()
        px, py = self.pivot
        canvas.translate(px + self.anim.get("dx", t), py + self.anim.get("dy", t))
        canvas.rotate(self.anim.get("rot", t))
        canvas.translate(-px, -py)
        pt = skia.Paint(Alphaf=a)
        canvas.drawImage(img, 0, 0, skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear), pt)
        canvas.restore()


class Custom:
    """Desenho livre: fn(canvas, t) em coordenadas do cenário."""

    def __init__(self, fn, z=0.0, screen=False):
        self.fn, self.z, self.screen = fn, z, screen

    def draw(self, canvas, t):
        self.fn(canvas, t)


# ======================================================================= sequência
GAP_EXTRA = 0.45


class Seq:
    def __init__(self, sid, set_name, chapter, title="", k=1.0, music=None):
        self.sid, self.chapter, self.title = sid, chapter, title
        self.set = SetInfo(set_name)
        self.k = k
        self.t = 0.0
        self.actors = {}
        self.items = []
        self.lines = []
        self.sfx_events = []
        self.risos = []
        self.music_events = []
        self.paradas = []          # (início, fim, centro da onda): o tempo para para tudo que não é "livre"
        self.cam = Animated(cx=self.set.W / 2, cy=self.set.H / 2, w=float(self.set.W))
        self.cuts = [0.0]
        self.screen_items = []
        self.duration = None
        self.bg_layer = True
        self.music = music
        self.fade_in = 0.0
        self.fade_out = 0.0

    # ---------------------------------------------- construção
    def actor(self, key, **pose):
        a = Actor(self, key, **pose)
        if "y" not in pose:
            a.tracks["y"] = Track(self.set.floor_y)
        self.actors[key] = a
        self.items.append(a)
        return a

    def prop(self, kind, x, y, **kw):
        p = Prop(self, kind, x, y, **kw)
        self.items.append(p)
        return p

    def layer(self, name, pivot, z=-10):
        L = Layer(self, name, pivot, z)
        self.items.append(L)
        return L

    def custom(self, fn, z=0.0, screen=False):
        c = Custom(fn, z, screen)
        (self.screen_items if screen else self.items).append(c)
        return c

    def beat(self, d):
        self.t += d * self.k
        return self.t

    def say(self, who, text, gap=0.3, at=None):
        ln = voices.line(who, text)
        t0 = self.t if at is None else at
        self.lines.append(dict(t0=t0, t1=t0 + ln.dur, who=who, text=text, line=ln))
        if at is None:
            # respiro entre falas (o ritmo ficava corrido demais)
            self.t = t0 + ln.dur + gap + GAP_EXTRA
        return t0, t0 + ln.dur

    def ri(self, ator, t, nome, gain=1.0, corpo=True):
        """risada com som: a boca abre e o corpo balança junto com o áudio. Devolve o fim."""
        import voices
        x, e = voices.risada(nome)
        self.risos.append((ator, t, x, e, gain, corpo))
        return t + len(e) / 100

    def sfx(self, t, name, gain=1.0):
        self.sfx_events.append((t, name, gain))

    def hush(self, t, dur=0.6):
        """Pausa curta na música antes de uma surpresa."""
        self.music_events.append((t, dur))

    MIN_SHOT = 1.8   # cortes mais próximos que isso viram movimento suave de câmera

    def cut(self, t, cx, cy, w):
        cx, cy, w = self._clamp(cx, cy, w)
        if t > 0.05 and any(0 < abs(t - c) < self.MIN_SHOT for c in self.cuts if c > 0.05):
            self.cam.key(t - 0.15, 0.7, "io", cx=cx, cy=cy, w=w)
            return
        self.cam.key(t, 0, cx=cx, cy=cy, w=w)
        self.cuts.append(t)

    def move(self, t, dur, cx, cy, w, ease="io"):
        cx, cy, w = self._clamp(cx, cy, w)
        self.cam.key(t, dur, ease, cx=cx, cy=cy, w=w)

    def frame(self, t, target, w, dy=0.0, dx=0.0, move=0.0):
        """Enquadra um alvo (ator, prop ou ponto) com largura w (px do cenário)."""
        if isinstance(target, Actor):
            p = target.snapshot(t)
            hx, hy = target.rig.head_world(p)
            cx = hx
            # rosto no terço superior quando fechado; corpo inteiro no plano médio
            cy = hy + w * 9 / 16 * (0.12 if w < 1300 else 0.28)
        elif isinstance(target, Prop):
            cx, cy = target.pos(t)
        else:
            cx, cy = target
        if move:
            self.move(t, move, cx + dx, cy + dy, w)
        else:
            self.cut(t, cx + dx, cy + dy, w)

    def wide(self, t, dy=0.0, w=None):
        w = w or self.set.W
        self.cut(t, self.set.W / 2, self.set.H - w * 9 / 32 + dy, w)

    def _clamp(self, cx, cy, w):
        w = min(w, self.set.W)
        h = w * 9 / 16
        cx = clamp(cx, w / 2, self.set.W - w / 2)
        cy = clamp(cy, h / 2, self.set.H - h / 2)
        return cx, cy, w

    def end(self, pad=0.4):
        self.duration = self.t + pad
        return self.duration

    # ---------------------------------------------- tempo parado (EP03)
    def para_tempo(self, t0, t1=1e9, centro=None):
        """de t0 a t1 só se mexe quem tem .livre = True; as cores do resto somem numa onda que sai do centro"""
        self.paradas.append((t0, t1, centro))

    def relogio(self, it, t):
        """tempo próprio de um item: quem não é livre não vê passar o tempo parado"""
        if getattr(it, "livre", False):
            return t
        return t - sum(max(0.0, min(t, b) - max(0.0, a)) for a, b, _ in self.paradas if t > a)

    def _itens(self, canvas, t, parado):
        """fundo e itens; com parado=True, o que não é livre sai sem cor e azulado.
        Item com .cinza = (t0, t1) fica sem cor nesse intervalo mesmo com o tempo andando."""
        filtro = None
        cinzas = {id(it) for it in self.items if getattr(it, "cinza", None) and it.cinza[0] <= t < it.cinza[1]}
        if parado or cinzas:
            q, (cr, cg, cb) = 0.22, getattr(self, "tom_parado", (0.92, 1.03, 1.2))
            L = [(1 - q) * v for v in (0.213, 0.715, 0.072)]
            m = []
            for i, k in enumerate((cr, cg, cb)):
                m += [k * (L[j] + (q if i == j else 0)) for j in range(3)] + [0, 0.05 + 0.02 * i]
            filtro = skia.Paint(ColorFilter=skia.ColorFilters.Matrix(m + [0, 0, 0, 1, 0]))
        aberto = False
        if parado:
            canvas.saveLayer(None, filtro); aberto = True
        if self.bg_layer:
            canvas.drawImage(self.set.image(None, blur=self._blur), 0, 0, skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear))
        for it in sorted(self.items, key=lambda it: it.z):
            livre = not (id(it) in cinzas or (parado and not getattr(it, "livre", False)))
            if filtro and livre == aberto:
                if aberto:
                    canvas.restore()
                else:
                    canvas.saveLayer(None, filtro)
                aberto = not aberto
            if isinstance(it, Actor):
                p = self._actor_pose(it, t)
                gy = getattr(it, "ground_y", None) or self.set.floor_y
                it.rig.draw(canvas, p, shadow_y=gy if p["legs"] != "hidden" else None)
            else:
                it.draw(canvas, self.relogio(it, t))
        if aberto:
            canvas.restore()

    def _onda(self, canvas, t):
        """desenha a cena; na virada do tempo, a versão nova entra num círculo que cresce"""
        D = 0.55
        agora = any(a <= t < b for a, b, _ in self.paradas)
        for a, b, c0 in self.paradas:
            for borda, depois in ((a, True), (b, False)):
                c = c0
                if c and isinstance(c[0], tuple):      # um centro para parar e outro para voltar
                    c = c[0] if depois else c[1]
                if c and borda <= t < borda + D:
                    u = (t - borda) / D
                    r = (0.05 + 1.15 * u ** 1.4) * self.set.W
                    self._itens(canvas, t, not depois)
                    canvas.save()
                    circ = skia.Path(); circ.addCircle(c[0], c[1], r)
                    canvas.clipPath(circ, doAntiAlias=True)
                    self._itens(canvas, t, depois)
                    canvas.restore()
                    for k, (w, al) in enumerate(((60, 60), (26, 130), (8, 255))):
                        canvas.drawCircle(c[0], c[1], r, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=w,
                                          Color=C("#FFF6D8", int(al * (1 - u) ** 0.5))))
                    return
        self._itens(canvas, t, agora)

    # ---------------------------------------------- avaliação de atores
    def _actor_pose(self, a, t):
        tg = t                     # tempo do vídeo (falas e risadas)
        t = self.relogio(a, t)     # tempo do ator (parado, se o tempo parou para ele)
        p = a.snapshot(t)
        p["tempo"] = t
        # andar: fase pela distância (pés não escorregam)
        dt = 1 / 60
        v = abs(a.get("x", t + dt) - a.get("x", t - dt)) / (2 * dt)
        ppm = self.set.ppm * p["scale"]
        amp = clamp(v / (0.5 * ppm))
        if amp > 0.04 and p["legs"] == "stand":
            stride = 0.42 * ppm
            p["walk"] = p["x"] / stride * math.pi
            p["lt"] = p["lt"] * (1 - amp)
            # braços balançam
            sw = math.sin(p["walk"]) * 18 * amp
            p["ls"] += sw if p["hand_l"] == "open" else 0
            p["rs"] -= sw if p["hand_r"] == "open" else 0
        else:
            p["walk"] = 0.0
        # respiração
        p["squash"] *= 1 + 0.006 * math.sin(t * 2.1 + a.seed)
        # piscar automático
        if a.auto_blink:
            rnd = random.Random(a.seed)
            period = 3.2 + (a.seed % 7) * 0.25
            ph = (t + a.seed * 0.37) % period
            if ph < 0.16:
                p["lid"] = max(p["lid"], math.sin(ph / 0.16 * math.pi))
        t = tg
        # risadas
        for q, t0, _, e, _, corpo in self.risos:
            i = int((t - t0) * 100)
            if q is a and 0 <= i < len(e):
                p["talk"], p["vowel"] = max(p["talk"], float(e[i]) * 0.9), "a"
                if corpo:
                    p["squash"] *= 1.02 - 0.055 * float(e[i])
                    p["head_rot"] -= 2.5 * float(e[i])
        # sincronia labial
        for ln in self.lines:
            if ln["who"] == a.kname and ln["t0"] <= t < ln["t1"]:
                op, vow = ln["line"].envelope()
                i = int((t - ln["t0"]) * 100)
                if 0 <= i < len(op):
                    p["talk"] = max(p["talk"], float(op[i]))
                    p["vowel"] = str(vow[i])
                    p["head_rot"] += math.sin(t * 7.0) * 1.6 * float(op[i])
                break
        return p

    # ---------------------------------------------- render
    def camera_at(self, t):
        cx, cy, w = self.cam.get("cx", t), self.cam.get("cy", t), self.cam.get("w", t)
        for t0, t1, dx, f in getattr(self, "abre", ()):      # plano aberto para ninguém importante ficar cortado
            if t0 <= t < t1:
                cx, cy, w = cx + dx, cy - w * (f - 1) * 9 / 32, w * f
        cx, cy, w = self._clamp(cx, cy, w)
        if getattr(self, "keep_feet", True):
            cx, cy, w = self._keep_feet(t, cx, cy, w)
        return cx, cy, w

    def _keep_feet(self, t, cx, cy, w):
        """Personagem em quadro aparece de corpo inteiro ou fica fora do quadro: nada de
        cabeça boiando na borda de baixo nem corpo sem perna. Se a maior parte do corpo está
        no quadro, a câmera desce (ou abre) até os pés; se só a cabeça aparece, ela sobe
        até tirá-lo do quadro."""
        ncy, nw = cy, w
        for _ in range(2):
            for a in self.items:
                if not isinstance(a, Actor):
                    continue
                p = a.snapshot(self.relogio(a, t))
                if p["visible"] < 0.5 or p["legs"] == "hidden":
                    continue
                h = nw * 9 / 16
                hx, hy = a.rig.head_world(p)
                r = a.rig.head_radius_px(p)
                if not (cx - nw / 2 - r * 0.5 < hx < cx + nw / 2 + r * 0.5):
                    continue
                M0 = a.rig.matrices(p)[0]
                feet = max(M0.mapXY(*a.rig.leg_points(p, sd)[2]).y() for sd in ("l", "r"))
                feet += 0.035 * a.rig.px_per_m * p["scale"]
                top_head = hy - r * 1.6          # topo do cabelo (com folga)
                bottom, top = ncy + h / 2, ncy - h / 2
                if top_head - r * 0.4 >= bottom or feet <= top:
                    continue
                if feet <= bottom - 0.01 * h:
                    # pés no quadro: se a cabeça ficou cortada em cima, abre mantendo a base
                    if top - (feet - top_head) * 0.6 < top_head < top:
                        nh = bottom - top_head + 0.03 * h
                        nw = nh * 16 / 9; ncy = bottom - nh / 2
                    continue
                body = feet - top_head
                shown = (bottom - max(top, top_head)) / body
                up_cy = top_head - r * 0.4 - h / 2 - 2
                if shown < 0.45 and self._clamp(cx, up_cy, nw)[1] <= up_cy + 1:
                    ncy = up_cy                       # tira do quadro (sobe)
                    continue
                need_h = body / 0.88
                if need_h > h:
                    nw = need_h * 16 / 9; h = need_h
                ncy = max(ncy, feet + 0.04 * h - h / 2)
                ncy = min(ncy, top_head - 0.03 * h + h / 2)
        if (ncy, nw) != (cy, w):
            return self._clamp(cx, ncy, nw)
        return cx, cy, w

    def draw_frame(self, canvas, t):
        cx, cy, w = self.camera_at(t)
        s = W / w
        canvas.clear(C("#F6EEE2"))
        canvas.save()
        canvas.scale(s, s)
        canvas.translate(-(cx - w / 2), -(cy - w * 9 / 32))
        blur = w < self.set.W * 0.42 and not getattr(self, "nitido", False)
        self._blur = blur
        if self.paradas:
            self._onda(canvas, t)
        else:
            self._itens(canvas, t, False)
        canvas.restore()
        for it in self.screen_items:
            it.draw(canvas, t)
        # fades
        a = 0.0
        if self.fade_in and t < self.fade_in:
            a = 1 - t / self.fade_in
        if self.fade_out and t > self.duration - self.fade_out:
            a = max(a, (t - (self.duration - self.fade_out)) / self.fade_out)
        if a > 0:
            canvas.drawColor(C("#1B1020", int(255 * clamp(a))))

    def signature(self):
        h = hashlib.sha1()
        h.update(repr((self.duration, [(l["t0"], l["text"]) for l in self.lines], len(self.items),
                       self.cam.tracks["cx"].t, self.cam.tracks["cx"].v)).encode())
        return h.hexdigest()[:12]

    def render(self, out, preview=False, frames=None):
        n = int(round(self.duration * FPS))
        surf = skia.Surface(W, H)
        canvas = surf.getCanvas()
        cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra" if surf.makeImageSnapshot().colorType() == skia.kBGRA_8888_ColorType else "rgba", "-s", f"{W}x{H}",
               "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast" if preview else "medium",
               "-crf", "17", "-pix_fmt", "yuv420p", "-g", "60", out]
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        rng = range(n) if frames is None else frames
        for f in rng:
            self.draw_frame(canvas, f / FPS)
            proc.stdin.write(surf.makeImageSnapshot().tobytes())
        proc.stdin.close()
        proc.wait()
        return n

    def still(self, t, path):
        surf = skia.Surface(W, H)
        self.draw_frame(surf.getCanvas(), t)
        surf.makeImageSnapshot().save(path)
