"""Bruits de base (numba) : Perlin à gradients, plusieurs octaves, crêtes."""
import numpy as np
from numba import njit, prange


@njit(cache=True, inline="always")
def _h(i, j, g):
    h = (np.uint32(i) * np.uint32(374761393) + np.uint32(j) * np.uint32(668265263) + np.uint32(g) * np.uint32(1274126177)) & np.uint32(0xFFFFFFFF)
    h = ((h ^ (h >> np.uint32(13))) * np.uint32(1274126177)) & np.uint32(0xFFFFFFFF)
    return h ^ (h >> np.uint32(16))


@njit(cache=True, inline="always")
def _gr(h, x, y):
    a = np.float32(h & np.uint32(0xFFFF)) * np.float32(9.587379924285257e-05)       # 2 pi / 65536
    return np.cos(a) * x + np.sin(a) * y


@njit(cache=True, inline="always")
def perlin(x, y, g):
    i, j = int(np.floor(x)), int(np.floor(y))
    fx, fy = x - i, y - j
    u, v = fx * fx * fx * (fx * (fx * 6 - 15) + 10), fy * fy * fy * (fy * (fy * 6 - 15) + 10)
    a, b = _gr(_h(i, j, g), fx, fy), _gr(_h(i + 1, j, g), fx - 1, fy)
    c, d = _gr(_h(i, j + 1, g), fx, fy - 1), _gr(_h(i + 1, j + 1, g), fx - 1, fy - 1)
    return ((a + (b - a) * u) + ((c + (d - c) * u) - (a + (b - a) * u)) * v) * 1.5


@njit(cache=True)
def _fbm(x, y, g, o, gain, lac):
    s = 0.0; a = 1.0; t = 0.0
    for k in range(o):
        s += a * perlin(x, y, g + k * 17); t += a
        a *= gain; x = x * lac + 13.7; y = y * lac - 7.3
    return s / t


@njit(cache=True)
def _crete(x, y, g, o, gain, lac):
    s = 0.0; a = 1.0; t = 0.0; w = 1.0
    for k in range(o):
        n = 1.0 - abs(perlin(x, y, g + k * 17)) * 1.6
        n = max(n, 0.0); n = n * n * w
        w = min(1.0, max(0.0, n * 1.8))
        s += a * n; t += a
        a *= gain; x = x * lac + 5.1; y = y * lac - 3.9
    return s / t


@njit(cache=True, parallel=True)
def champ(n, pas, longueur, g, octaves=5, gain=0.5, lac=2.0, crete=False, wx=None, wy=None, x0=-2048.0, z0=-2048.0):
    """Champ n x n, un point tous les « pas » blocs ; longueur : longueur d'onde du premier octave (blocs)."""
    out = np.empty((n, n), np.float32)
    for i in prange(n):
        for j in range(n):
            x = (x0 + j * pas); z = (z0 + i * pas)
            if wx is not None: x += wx[i, j]
            if wy is not None: z += wy[i, j]
            out[i, j] = _crete(x / longueur, z / longueur, g, octaves, gain, lac) if crete else _fbm(x / longueur, z / longueur, g, octaves, gain, lac)
    return out
