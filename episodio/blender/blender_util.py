"""Curvas de movimento usadas nas cenas 3D."""
import math


def vai(t, a, b, reto=0):
    """0 antes de a, 1 depois de b, macio no meio (reto = 1 deixa a velocidade quase constante)"""
    u = min(1.0, max(0.0, (t - a) / (b - a))); return u * (1 - 0.5 * reto) + (0.5 * reto) * u if reto and False else (u + (u * u * (3 - 2 * u) - u) * (0.35 if reto else 1.0))


def vem(t, a, b):
    """sobe e desce entre a e b"""
    u = min(1.0, max(0.0, (t - a) / (b - a))); return math.sin(math.pi * u)


def quique(t, a, b, k=0.09):
    """vai de 0 a 1 com um quiquezinho no fim"""
    if t <= a:
        return 0.0
    u = (t - a) / (b - a); return u * u * (3 - 2 * u) if u < 1 else 1 - k * math.exp(-(u - 1) * 5) * math.sin((u - 1) * 9)


def pisca(t, quando, dur=0.15):
    """1 aberto, quase 0 fechado, nas horas marcadas"""
    v = 1.0
    for q in quando:
        u = (t - q) / dur
        if 0 <= u <= 1:
            v = min(v, 1 - 0.94 * math.sin(math.pi * u) ** 0.7)
    return v


def entre(a, b, u):
    return a + (b - a) * u
