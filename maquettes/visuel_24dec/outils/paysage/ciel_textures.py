"""Image des nuages doux du ciel (512 x 512, se raccorde) : rouge = épaisseur (rangée de 0 à 1 : le seuil est la part de ciel couverte),
vert = lumière (dessus au soleil, ventre plus sombre). Tout est calculé, graine fixe, rien de copié."""
import numpy as np
import scipy.ndimage as nd


def perlin(rng, n, k):
    """Bruit de gradient à k cellules, qui se raccorde d'un bord à l'autre."""
    a = rng.random((k, k)) * 2 * np.pi
    gx, gy = np.cos(a), np.sin(a)
    y, x = np.mgrid[0:n, 0:n] / n * k
    i, j = np.floor(y).astype(int), np.floor(x).astype(int)
    u, v = (q * q * q * (q * (q * 6 - 15) + 10) for q in (x - j, y - i))
    d = lambda p, q: gx[p % k, q % k] * (x - q) + gy[p % k, q % k] * (y - p)  # noqa: E731
    return ((d(i, j) * (1 - u) + d(i, j + 1) * u) * (1 - v) + (d(i + 1, j) * (1 - u) + d(i + 1, j + 1) * u) * v) * 1.5


def somme(rng, n, k, octaves, p=0.5, bosses=False):
    v, a, s = np.zeros((n, n)), 1.0, 0.0
    for i in range(octaves):
        b = perlin(rng, n, k * 2 ** i)
        v, s, a = v + a * (1 - 2.2 * np.abs(b) if bosses else b), s + a, a * p
    return v / s


def nuages(n=512, g=21, k=4, tord=0.04, choux=0.6):
    rng = np.random.default_rng(g)
    y, x = np.mgrid[0:n, 0:n].astype(float)
    w1, w2 = somme(rng, n, 4, 5), somme(rng, n, 4, 5)
    gros, fin, bos = somme(rng, n, k, 2, 0.4), somme(rng, n, k * 3, 5), somme(rng, n, k * 3, 4, bosses=True)
    f = lambda q: nd.map_coordinates(q, [y + w1 * n * tord, x + w2 * n * tord], order=1, mode="grid-wrap")  # noqa: E731
    z = lambda q: (q - q.mean()) / q.std()  # noqa: E731
    d = z(gros) + 0.55 * z(f(fin)) + choux * z(f(bos))
    r = np.argsort(np.argsort(d.ravel())).reshape(n, n) / (n * n - 1)
    e, e2 = nd.gaussian_filter(r, 1.8 * n / 512, mode="wrap"), nd.gaussian_filter(r, 7 * n / 512, mode="wrap")
    pente = lambda q, p: ((np.roll(q, -p, 1) - np.roll(q, p, 1)) * 0.8 + (np.roll(q, -p, 0) - np.roll(q, p, 0)) * 0.6) / (2 * p) * n / 512  # noqa: E731
    lum = 0.78 - 12.8 * pente(e, 2) - 25.6 * pente(e2, 5) - 0.6 * np.clip((e2 - 0.70) / 0.30, 0, 1)
    return np.dstack([r, np.clip(lum, 0, 1)])


def image():
    t = nuages()
    a = np.zeros((*t.shape[:2], 4), np.uint8)
    a[..., :2], a[..., 2], a[..., 3] = np.clip(t * 255 + 0.5, 0, 255), 128, 255
    return a
