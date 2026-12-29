"""Trilhas de animação com keyframes e curvas de aceleração."""
import math, bisect


def clamp(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x


def lerp(a, b, t):
    return a + (b - a) * t


EASES = {
    "lin": lambda t: t,
    "in": lambda t: t * t * t,
    "out": lambda t: 1 - (1 - t) ** 3,
    "io": lambda t: 4 * t * t * t if t < 0.5 else 1 - (-2 * t + 2) ** 3 / 2,
    "sine": lambda t: 0.5 - 0.5 * math.cos(math.pi * t),
    # passa do ponto e volta (acomodação)
    "back": lambda t: 1 + 2.70158 * (t - 1) ** 3 + 1.70158 * (t - 1) ** 2,
    # quique elástico curto
    "settle": lambda t: 1 - math.exp(-6 * t) * math.cos(10 * t) if t < 1 else 1.0,
    "step": lambda t: 0.0 if t < 1 else 1.0,
}


class Track:
    """Lista de (tempo, valor, curva). A curva vale para o trecho que CHEGA no keyframe."""

    def __init__(self, value):
        self.t = [-1e9]
        self.v = [value]
        self.e = ["lin"]

    def add(self, t, v, ease="io"):
        i = bisect.bisect_right(self.t, t)
        # substitui keyframe no mesmo instante
        if i > 0 and abs(self.t[i - 1] - t) < 1e-6:
            self.v[i - 1] = v
            self.e[i - 1] = ease
            return
        self.t.insert(i, t)
        self.v.insert(i, v)
        self.e.insert(i, ease)

    def at(self, t):
        i = bisect.bisect_right(self.t, t)
        if i >= len(self.t):
            return self.v[-1]
        if i == 0:
            return self.v[0]
        a, b = self.v[i - 1], self.v[i]
        if isinstance(a, str) or isinstance(b, str):
            return a
        t0, t1 = self.t[i - 1], self.t[i]
        u = clamp((t - t0) / (t1 - t0)) if t1 > t0 else 1.0
        u = EASES[self.e[i]](u)
        if isinstance(a, (tuple, list)):
            return tuple(lerp(x, y, u) for x, y in zip(a, b))
        return lerp(a, b, u)


class Animated:
    """Objeto com várias trilhas nomeadas."""

    def __init__(self, **defaults):
        self.tracks = {k: Track(v) for k, v in defaults.items()}

    def get(self, name, t):
        return self.tracks[name].at(t)

    def key(self, t, dur=0.0, ease="io", **vals):
        """Leva cada parâmetro ao valor dado, começando em t e chegando em t+dur."""
        for k, v in vals.items():
            if k not in self.tracks:
                self.tracks[k] = Track(v)
                continue
            tr = self.tracks[k]
            if dur > 0:
                tr.add(t, tr.at(t), "io")
                tr.add(t + dur, v, ease)
            else:
                cur = tr.at(t - 1e-4)
                tr.add(t - 1e-4, cur, "io")
                tr.add(t, v, "step")
        return t + dur

    def snapshot(self, t):
        return {k: tr.at(t) for k, tr in self.tracks.items()}
