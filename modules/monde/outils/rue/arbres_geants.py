"""Pièces d'arbres géants pour la ville envahie : figuier de 58 blocs en quatre pièces qui s'empilent (pied à contreforts, tronçon, départ des branches, couronne), cime
tombée et motte de racines à coller aux bouts d'un tronc couché. Mêmes blocs, mêmes versions de loin que les arbres ; jamais coupés (espèce « geant »)."""
import math

import numpy as np

from arbres import Couronne, Morceau, coeur, touffe
from arbres_bois import branche_libre, courbe, decouper, tube

R0 = 38.0                                                              # rayon du tronc (px) : cinq blocs de diamètre à peu près
HAUT = 128                                                             # hauteur d'un tronçon : 8 blocs
N = 14                                                                 # pans du tronc


def _peau(g, anneaux):
    """Relief du tronc tout autour ; les anneaux du bas et du haut d'une pièce sont les mêmes : elles se raccordent dans n'importe quel ordre."""
    bord = 1 + np.random.default_rng(77).normal(0, 0.045, N).clip(-0.07, 0.07)
    k = 1 + np.random.default_rng(g).normal(0, 0.05, (anneaux, N)).clip(-0.08, 0.06)
    k[0] = k[-1] = bord
    return k


def _fut(m, P, eco, ys, k, rayon):
    """Tronc à N pans dont chaque point a son relief (k) ; l'écorce se répète, les creux sont plus sombres."""
    x, y, L, H = P.lieux[eco]
    Lu, Hu = P.motif[eco]

    def p(i, j):
        w = 2 * math.pi * j / N
        return np.array([8 + math.sin(w) * rayon[i] * k[i, j % N], ys[i], 8 + math.cos(w) * rayon[i] * k[i, j % N]])
    v = 0.0
    for i in range(len(ys) - 1):
        h = min((ys[i + 1] - ys[i]) * 2.0, H - v % Hu)
        for j in range(N):
            u0, v0 = x + (j % 2) * Lu / 2, y + v % Hu
            c = [0.78 + 0.10 * math.cos(2 * math.pi * b / N - 0.5) - 1.2 * (1 - k[a, b % N]) for a, b in ((i + 1, j), (i, j), (i, j + 1), (i + 1, j + 1))]
            m.bois([p(i + 1, j), p(i, j), p(i, j + 1), p(i + 1, j + 1)], [(u0, v0), (u0, v0 + h), (u0 + Lu / 2, v0 + h), (u0 + Lu / 2, v0)], [[z] * 3 for z in c])
        v += h


def _noyau(m, h):
    """Collision : le milieu du tronc, 3 x 3 blocs."""
    m.tronc = sorted([(i, j, k) for j in range(h) for i in (-1, 0, 1) for k in (-1, 0, 1)], key=lambda c: (c[1], abs(c[0]) + abs(c[2]), c))
    m.dur, m.rayon, m.pied = {c: [0, 0, 0, 16, 16, 16] for c in m.tronc}, R0, None


def _racine(m, P, eco, r, a, y0, loin, r0, niveau):
    """Contrefort : part du tronc à la hauteur y0, descend et court au sol."""
    d, e, c = np.array([math.sin(a), 0, math.cos(a)]), np.array([math.cos(a), 0, -math.sin(a)]), np.array([8.0, 0, 8.0])
    pts = [c + d * (R0 - 10) + (0, y0, 0), c + d * (R0 + 6) + (0, y0 * 0.42, 0), c + d * (R0 + (loin - R0) * 0.45) + e * r.uniform(-7, 7) + (0, 8, 0), c + d * loin + e * r.uniform(-16, 16) + (0, -4, 0)]
    tube(m, P, eco, *decouper(pts, [r0, r0 * 0.95, r0 * 0.62, r0 * 0.25]), 6 if niveau == 0 else 4, tour=1.0, v0=r.uniform(0, 60), bosses=0.05 if niveau == 0 else 0, alea=r)


def _lianes(m, P, eco, r, plus, h):
    """Racines qui descendent le long du tronc et se soudent à lui (figuier étrangleur) : sept qui passent d'une pièce à l'autre, aux mêmes places en bas et en haut,
    et « plus » autres qui naissent et finissent dans l'écorce de cette pièce."""
    q, p = np.random.default_rng(78), lambda a, y, d=1.0: np.array([8 + math.sin(a) * (R0 + d), y, 8 + math.cos(a) * (R0 + d)])  # noqa: E731
    for i in range(7):
        a0 = 2 * math.pi * i / 7 + q.uniform(-0.25, 0.25)
        tube(m, P, eco, *decouper([p(a0, 0), p(a0 + r.uniform(-0.3, 0.3), h * 0.33), p(a0 + r.uniform(-0.3, 0.3), h * 0.67), p(a0, h)], [4.6, r.uniform(3.6, 5.4), r.uniform(3.6, 5.4), 4.6]), 4, tour=1.0, clair=1.02)
    for i in range(plus):
        a0, s = r.uniform(0, 6.28), r.choice([-1, 1])
        tube(m, P, eco, *decouper([p(a0, h * 0.10, -4), p(a0 + 0.35 * s, h * 0.40), p(a0 + 0.75 * s, h * 0.68), p(a0 + 1.0 * s, h * 0.92, -4)], [2.0, 4.0, 3.6, 1.8]), 4, tour=1.0, clair=1.02)


def geant(P, forme, g, niveau=0):
    """forme["piece"] : pied, troncon, branches, couronne, cime (couchée, vers « facing »), motte (disque de racines, tourné vers « facing »)."""
    return dict(pied=_tronc, troncon=_tronc, branches=_branches, couronne=_couronne, cime=_cime, motte=_motte)[forme["piece"]](P, forme, g, niveau, np.random.default_rng(g), Morceau())


def _tronc(P, forme, g, niveau, r, m):
    eco, ys = forme["ecorce"], [0, 32, 64, 96, 128] if niveau == 0 else [0, 64, 128]
    k, ra = _peau(g, len(ys)), np.full(len(ys), R0)
    if forme["piece"] == "pied":
        ra[0] = R0 * 1.30
        _fut(m, P, eco, ys, k, ra)
        for i in range(9):
            _racine(m, P, eco, r, 2 * math.pi * (i + r.uniform(-0.2, 0.2)) / 9, r.uniform(26, 66), r.uniform(70, 92), r.uniform(10, 15), niveau)
    else:
        _fut(m, P, eco, ys, k, ra)
    if niveau == 0:
        _lianes(m, P, eco, r, forme.get("lianes", 1), HAUT)
    m.genre = [2.0] * len(m.f)                                          # même clarté d'un bout à l'autre : les pièces s'empilent sans bande claire ni sombre
    if forme["piece"] == "pied":                                        # plus sombre au ras du sol, entre les contreforts
        for f in m.f:
            f.vc = f.vc * (0.70 + 0.30 * np.clip(f.p[:, 1] / 40, 0, 1))[:, None]
    _noyau(m, 8)
    return m


def _branches(P, forme, g, niveau, r, m):
    """Le tronc s'ouvre en six grosses branches et une cime ; 10 blocs de haut."""
    eco, ys = forme["ecorce"], [0, 32, 64, 96] if niveau == 0 else [0, 48, 96]
    _fut(m, P, eco, ys, _peau(g, len(ys)), np.linspace(R0, R0 * 0.84, len(ys)))
    for i in range(7):
        a, bord = 2 * math.pi * (i + r.uniform(-0.2, 0.2)) / 6, i < 6
        d, c, r0 = np.array([math.sin(a), 0, math.cos(a)]) * bord, np.array([8.0, 0, 8.0]), r.uniform(15, 20) if bord else 22
        L = r.uniform(96, 124)
        pts = courbe(c + d * R0 * 0.45 + (0, 70, 0), c + d * L + (0, 190 + r.uniform(-14, 16), 0), d * L * 0.30 + (0, 52, 0), 5 if niveau == 0 else 3)
        ra = np.linspace(r0, r0 * 0.52, len(pts))
        tube(m, P, eco, *(decouper(pts, ra) if niveau == 0 else (pts, ra)), 7 if niveau == 0 else 4, tour=1.0, v0=r.uniform(0, 60), bosses=0.05 if niveau == 0 else 0, alea=r)
        if niveau == 0 and bord:
            branche_libre(m, P, eco, pts[3], d * 0.6 + (r.uniform(-0.7, 0.7), 0.7, r.uniform(-0.7, 0.7)), r.uniform(46, 70), r0 * 0.40, r, n=3, cotes=5, tordu=0.30)
    m.genre = [2.0] * len(m.f)
    for f in m.f:                                                       # dans l'ombre de la couronne
        f.vc = f.vc * (1.0 - 0.36 * np.clip((f.p[:, 1] - 90) / 90, 0, 1))[:, None]
    _noyau(m, 7)
    return m


def _couronne(P, forme, g, niveau, r, m):
    """Son pied se pose 7 blocs au-dessus de celui de la pièce « branches » (juste au-dessus de sa collision) : la couronne coiffe les branches."""
    C = Couronne(forme["centre"], forme["axes"], 24, np.random.default_rng(g + 1), 0.17)      # lobes peu profonds : les pans du cœur restent grands
    coeur(m, P, forme["plein"], C, np.random.default_rng(g + 2), 0.78, 35.0 if niveau == 0 else 96.0, 0.74, dentelle=0)
    a, b, c = (k ** 1.6 for k in forme["axes"])
    n = int(4 * math.pi * ((a * b + a * c + b * c) / 3) ** (1 / 1.6) * (0.085 if niveau == 0 else 0.040))
    for i, (q, d) in enumerate(C.cases(n, np.random.default_rng(g + 3), (), 0.70, 0.84)):
        touffe(m, P, forme["images"], np.array(q, float) * 16 + 8, 21.6 if niveau == 0 else 40.0, r, d, i % 5 < 4 and niveau == 0, r.uniform(0.94, 1.06), 0.90, reste=23.6 if niveau == 0 else 50.0, fond=0.36)
    for f in m.f:
        f.vc = f.vc * C.ombre(f.p, 0.9)[:, None]
    for i in range(10 if niveau == 0 else 0):                            # quelques racines qui pendent
        w, t = 2.4 * i, r.uniform(0.35, 0.8)
        branche_libre(m, P, forme["ecorce"], C.c + (math.sin(w) * C.a[0] * t, -C.a[1] * 0.55, math.cos(w) * C.a[2] * t), (0.05, -1, 0.03), r.uniform(50, 110), 1.6, r, n=3, cotes=3, tordu=0.05, r1=0.5, monte=0.0)
    m.tronc = [(0, j, 0) for j in range(3)]
    m.dur, m.rayon, m.pied = {t: [0, 0, 0, 16, 16, 16] for t in m.tronc}, 20.0, None
    return m


def _cime(P, forme, g, niveau, r, m):
    """Haut d'un grand arbre couché : prolonge un tronc de 3 blocs de diamètre posé au sol (axe à 1,5 bloc) ; presque nu, un peu de feuillage."""
    eco, L, n = forme["ecorce"], 150.0, 6 if niveau == 0 else 3
    axe = lambda k: np.array([8 + 6 * math.sin(k * 2.2), 24 - 10 * k, 16 - L * k])  # noqa: E731
    gros = lambda k: 23 - 19.5 * k  # noqa: E731
    ks = np.linspace(0, 1, n + 1)
    tube(m, P, eco, *decouper([axe(k) for k in ks], [gros(k) for k in ks]) if niveau == 0 else ([axe(k) for k in ks], [gros(k) for k in ks]), 9 if niveau == 0 else 5, tour=2.0, bosses=0.05 if niveau == 0 else 0, alea=r)
    nb = 13 if niveau == 0 else 7
    for i in range(nb):
        k, a = 0.18 + 0.78 * i / (nb - 1), i * 2.4 + r.uniform(-0.3, 0.3)
        l, r1 = r.uniform(34, 66) * (1.1 - 0.4 * k), gros(k) * 0.42 + 1.0
        b = branche_libre(m, P, eco, axe(k), (math.sin(a), 0.30 + 0.75 * max(0.0, math.cos(a)), -0.70), l, r1, r, n=3 if niveau == 0 else 2, cotes=5 if r1 > 4 and niveau == 0 else 3, tordu=0.32, r1=0.22, monte=-0.03)
        for _ in range(2 if niveau == 0 else 0):
            c = a + r.choice([-1, 1]) * r.uniform(0.5, 1.1)
            branche_libre(m, P, eco, b[int(r.integers(1, len(b)))], (math.sin(c), r.uniform(-0.2, 0.8), -0.6), l * 0.45, r1 * 0.4, r, n=2, cotes=3, tordu=0.35)
        if i % 2 == 0 and b[-1][1] > 14:
            touffe(m, P, forme["images"], b[-1], 17.0 if niveau == 0 else 20.0, r, (0.1, 1, -0.2), niveau == 0, 0.9, 0.8, reste=17.0 if niveau == 0 else 40.0)
    for f in m.f:                                                       # rien sous le sol
        f.p[:, 1] = np.maximum(f.p[:, 1], 0.3)
    l = [(i, j, -k) for k in range(5) for j in range(3 if k < 3 else 2) for i in ((-1, 0, 1) if k < 3 else (0,))]
    m.tronc = [(0, 0, 0)] + [c for c in l if c != (0, 0, 0)]
    m.dur, m.rayon, m.pied = {c: [0, 0, 0, 16, 16, 16] for c in m.tronc}, 23.0, None
    return m


def _motte(P, forme, g, niveau, r, m):
    """Disque de terre et de racines arraché : 5 x 5 blocs, 2 d'épaisseur ; le côté des racines regarde « facing », le tronc couché part de l'autre côté."""
    n, x, y, L, H = 12, *P.lieux["terre_racines"]
    c, w = np.array([8.0, 40.0, 0.0]), 2 * math.pi * np.arange(12) / 12
    d = np.stack([np.cos(w), np.sin(w), np.zeros(n)], 1)
    R = r.uniform(33, 41, n)[:, None]
    av, ar, mi = c + d * R + (0, 0, 1) * r.uniform(1, 7, n)[:, None], c + d * R * 0.52 + (0, 0, 31.0), c + d * R * 0.5 - (0, 0, 1) * r.uniform(5, 13, n)[:, None]
    ce = c - (0, 0, 14.0)
    fu = lambda p: (x + L / 2 + (p[0] - c[0]) / 42 * (L / 2 - 1), y + H / 2 - (p[1] - c[1]) / 42 * (H / 2 - 1))  # noqa: E731

    def pose(l, uv, vers):
        if np.cross(l[1] - l[0], l[2] - l[0]) @ vers < 0:
            l, uv = l[::-1], uv[::-1]
        m.bois(l, uv, [[0.62 + 0.30 * min(1.0, max(0.0, p[1] / 80))] * 3 for p in l])
    avant = np.array([0, 0, -1.0])
    for j in range(n):
        k, u = (j + 1) % n, x + L * (j % 4) / 4
        pose([mi[j], av[j], av[k], mi[k]], [fu(p) for p in (mi[j], av[j], av[k], mi[k])], avant)
        pose([av[j], ar[j], ar[k], av[k]], [(u, y), (u, y + H * 0.5), (u + L / 4, y + H * 0.5), (u + L / 4, y)], d[j] + d[k])
    for j in range(0, n, 2):
        l = [ce, mi[j], mi[(j + 1) % n], mi[(j + 2) % n]]
        pose(l, [fu(p) for p in l], avant)
    for i in range(20 if niveau == 0 else 8):                            # racines qui dépassent, en étoile
        a, k = i * 2.4 + r.uniform(-0.2, 0.2), r.uniform(0.35, 1.0)
        branche_libre(m, P, forme["ecorce"], c + (math.cos(a) * 34 * k, math.sin(a) * 34 * k, -8.0 + 10 * k), (math.cos(a) * (0.4 + k), math.sin(a) * (0.4 + k) + 0.05, -1.0 + 0.5 * k), r.uniform(18, 40), r.uniform(1.6, 4.0), r,
                      n=2, cotes=4 if niveau == 0 else 3, tordu=0.40, r1=0.25, monte=-0.05)
    for f in m.f:
        f.p[:, 1] = np.maximum(f.p[:, 1], 0.2)
    m.tronc = sorted([(i, j, k) for i in (-1, 0, 1) for j in range(5) for k in (0, 1) if abs(i) + abs(j - 2) < 3 or (i, j, k) == (0, 0, 0)], key=lambda t: (t != (0, 0, 0), t[1], abs(t[0]), t))
    m.dur, m.rayon, m.pied = {t: [0, 0, 0, 16, 16, 16] for t in m.tronc}, 40.0, None
    return m


FORMES = [
    dict(piece="pied"), dict(piece="troncon"), dict(piece="troncon", lianes=4), dict(piece="branches"),
    dict(piece="couronne", centre=(0, 7.5, 0), axes=(15.5, 9.5, 14.5)), dict(piece="cime"), dict(piece="motte"),
]
