"""Voilier de plaisance échoué, couché sur le flanc dans le sable : quille et safran d'un côté, pont, cabine et mât cassé de l'autre. Aucun nom, aucune marque.

Le bateau est dessiné droit (x : largeur, y : hauteur au-dessus de la flottaison, d : distance depuis la proue), puis couché d'un bloc."""
import math

import numpy as np

from atelier import sens
from dessin import Dessin, soleil
from planches import BOIS_PEINT, GALVA, NOIR, P, PLAST, TISSU, TOLE, Planche, Troue, photo, salir

LISTE, GRANDS = [], []
voilier = Planche("voilier", 512, 192)
Z = lambda d: 16.0 - d
BLANC, BLEU, FOND = (0.690, 0.685, 0.640), (0.080, 0.175, 0.290), (0.330, 0.125, 0.090)


def panneau(nom, L, H, dens, f, S=2, troue=False):
    g = sum(map(ord, nom)) % 900 + 7
    p = lambda h, w: f(h, w, L, H, g)
    return voilier(nom, int(round(L * dens)), int(round(H * dens)), Troue(p) if troue else p, dens, fit=True, S=S)


def vers(m, q, dehors, img, teinte=None, uv=None, **k):
    o = sens(q, dehors)
    m.q([q[i] for i in o], img, teinte, uv=None if uv is None else [uv[i] for i in o], **k)


# ==================================================================== images
def _coque(h, w, L, H, g):
    """Bordé déroulé (u : de la proue à la poupe, v : de la quille au pont) : fond brun couvert d'algues et de bernacles, coque claire à liseré bleu, raclures."""
    D = Dessin(h, w, L, H, soleil(h, w, BLANC, g, 0.25))
    D.a = P.meler(D.a, soleil(h, w, FOND, g + 2, 0.4), D.couv(D.y - H * 0.47))
    D.peindre(np.abs(D.y - H * 0.505) - 0.7, BLEU)
    D.peindre(np.abs(D.y - H * 0.90) - 1.0, BLEU)
    D.peindre(np.abs(D.y - H * 0.83) - 0.3, (0.44, 0.34, 0.16))
    D.eclairer(0.5, 0.6)
    n = P.bruit(h, w, D.k * 8, g + 3, 5)
    D.a = P.meler(D.a, (0.135, 0.175, 0.085), P.lisse(0.58, 0.20, D.y / H + (n - 0.5) * 0.45) * 0.72)
    r = np.random.default_rng(g)                                      # bernacles
    for _ in range(170):
        x, y = L * r.random(), H * 0.44 * r.random() ** 0.8
        D.peindre(np.hypot(D.x - x, D.y - y) - 0.28 - 0.30 * r.random(), (0.60, 0.585, 0.53), 0.85)
    for _ in range(26):                                               # longues raclures sur les cailloux
        x, y, l = L * r.random(), H * (0.30 + 0.45 * r.random()), 5 + 16 * r.random()
        D.peindre(D.seg(x, y, x + l, y + r.normal() * 1.6) - 0.16, (0.47, 0.44, 0.37), 0.7)
    D.a = P.meler(D.a, (0.40, 0.32, 0.21), P.lisse(0.56, 0.95, P.bruit(h, w, D.k * 3, g + 5, 4, 0.5, 3.5)) * 0.35)
    return D.rendu()


def _breche(h, w, L, H, g):
    """Coque crevée : trou noir, fibre arrachée autour (image découpée)."""
    D = Dessin(h, w, L, H, (0.018, 0.018, 0.018))
    t = np.arctan2(D.y - H / 2, D.x - L / 2)
    n = P.bruit(h, w, w / 6, g, 4) - 0.5
    d = np.hypot((D.x - L / 2) / (L * 0.38), (D.y - H / 2) / (H * 0.36)) - 1 + n * 0.9 + 0.14 * np.sin(t * 6)
    D.a = P.meler(D.a, (0.21, 0.19, 0.16), D.couv(np.abs(D.x - L * 0.56) - 0.9) * 0.8)
    D.a = P.meler(D.a, np.asarray((0.62, 0.60, 0.50)) * (0.7 + 0.6 * P.bruit(h, w, w / 22, g + 1, 3, 3, 0.4))[..., None], P.lisse(-0.10, 0.02, d))
    D.a = P.meler(D.a, np.zeros(3, np.float32), P.lisse(0.12, 0.0, np.abs(d)) * 0.4)
    D.trou(0.24 - d + 0.10 * np.sin(D.x * 2.3 + D.y * 3.7))
    return D.rendu()


def _pont(h, w, L, H, g):
    """Pont vu de dessus (u : proue à poupe, v : largeur) : antidérapant sable, passavants de teck, capots, taquets."""
    D = Dessin(h, w, L, H, soleil(h, w, (0.560, 0.535, 0.465), g, 0.3))
    b = np.asarray(photo("Wood062", h, w, 20, 30, 1500)) * np.asarray((0.86, 0.70, 0.52), np.float32)
    c = np.abs(D.y - H / 2)
    D.a = P.meler(D.a, b, D.couv(np.maximum(H * 0.34 - c, 0) * 0 + np.maximum(H * 0.33 - c, c - H * 0.46)))
    for k in np.arange(0.33, 0.47, 0.035):
        D.joint(c - H * k, 0.22, 0.4)
    q = D.rect(20, H * 0.38, 31, H * 0.62, 1.0)                       # capot de pont avant
    D.bosse(q, 0.8, 0.5)
    for x, y in ((9, 0.30), (9, 0.70), (88, 0.08), (88, 0.92), (138, 0.16), (138, 0.84)):
        D.bosse(D.rect(x - 1.8, H * y - 0.5, x + 1.8, H * y + 0.5, 0.3), 0.9, 0.3)
    D.eclairer(0.6, 0.8)
    D.a = P.meler(D.a, (0.12, 0.13, 0.14), D.couv(q + 1.2) * 0.9)
    D.a = P.meler(D.a, (0.24, 0.26, 0.17), P.lisse(0.52, 0.80, P.bruit(h, w, D.k * 6, g + 4, 5)) * 0.50)
    D.a = P.meler(D.a, (0.58, 0.51, 0.38), P.lisse(0.50, 0.85, P.bruit(h, w, D.k * 9, g + 5, 4) + 0.25 * (D.y / H - 0.5)) * 0.55)       # sable soufflé
    return D.rendu()


def _cabine(h, w, L, H, g):
    """Côté du rouf : quatre hublots, l'un brisé, main courante de bois."""
    D = Dessin(h, w, L, H, soleil(h, w, BLANC, g, 0.3))
    V = [D.rect(6 + i * 13.5, H * 0.26, 15 + i * 13.5, H * 0.72, 1.3) for i in range(4)]
    for v in V:
        D.bosse(v - 0.6, 0.5, 0.3)
    D.eclairer(0.6, 0.8)
    for i, v in enumerate(V):
        D.verre(v, g + i, (0.09, 0.12, 0.13), 1.1)
        if i == 2:
            D.a = P.meler(D.a, (0.02, 0.02, 0.02), D.couv(v + 0.9 + (P.bruit(h, w, D.k * 1.5, g, 3) - 0.5) * 2.2))
    D.user(g, 0.05, 0.5, 0.4, 1.2)
    return D.rendu()


def _voile(h, w, L, H, g):
    """Reste de voile : toile crème, coutures, taches de rouille des œillets, bord déchiré (image découpée)."""
    D = Dessin(h, w, L, H, P.plat(h, w, (0.700, 0.685, 0.620)))
    D.z += (P.bruit(h, w, D.k * 5, g, 4, 0.5, 1.8) - 0.5) * 3.0
    for i in range(1, 5):
        D.bosse(np.abs(D.y - i * H / 5 - 0.10 * D.x) - 0.35, 0.35, 0.2)
    D.eclairer(0.55, 0.6)
    D.a = P.meler(D.a, (0.36, 0.33, 0.24), P.lisse(0.48, 0.92, P.bruit(h, w, D.k * 7, g + 2, 5)) * 0.55)
    for y in (H * 0.2, H * 0.4, H * 0.6, H * 0.8):
        D.a = P.meler(D.a, (0.33, 0.17, 0.08), np.clip(1 - np.hypot((D.x - 1.4), (D.y - y + 1.2) * 0.5) / 2.2, 0, 1) * 0.7)
        D.peindre(np.abs(np.hypot(D.x - 1.4, D.y - y) - 0.5) - 0.2, (0.40, 0.38, 0.34))
    n = P.bruit(h, w, D.k * 5, g + 4, 5) - 0.5
    D.trou(L - D.x - 3.0 + n * 9.0)
    D.trou(D.y - 1.6 + n * 5.0)
    D.trou(np.hypot((D.x - L * 0.55) / 4.0, (D.y - H * 0.55) / 7.0) * 4 - 3.0 + n * 6)
    return D.rendu()


COQUE = panneau("coque_voilier", 146, 32, 2, _coque)
BRECHE = panneau("breche_voilier", 22, 16, 2.5, _breche, S=3, troue=True)
PONT = panneau("pont_voilier", 146, 46, 1.6, _pont)
CABINE = panneau("cabine_voilier", 60, 9, 3, _cabine, S=3)
VOILE = panneau("voile_voilier", 38, 44, 1.8, _voile, S=3, troue=True)

#            d, demi-largeur et hauteur du pont, demi-largeur et hauteur du bouchain, quille
STATIONS = [(2.0, 0.7, 19.0, 0.5, 6.0, 2.0), (20, 11.0, 17.4, 7.0, 1.0, -4.6), (48, 19.4, 15.4, 14.4, -3.0, -9.0), (84, 23.0, 14.0, 18.4, -4.8, -11.0), (118, 21.0, 14.0, 16.4, -3.4, -8.2), (146, 15.4, 15.0, 10.4, 1.6, -1.4)]
GITE = 62.0
PIECES = [("_avant", (0, 0, 0), (5, 4, 3), None), ("_milieu", (0, 0, 3), (5, 4, 4), None), ("_arriere", (0, 0, 7), (5, 4, 3), None)]


def voilier_echoue(m):
    """Voilier de plaisance échoué, couché sur le flanc : coque claire à liseré, quille et safran à l'air, rouf, filières tordues, mât cassé et bout de voile."""
    m.finition = dict(portee=15.0, dur=0.55, souder=True)
    with m.t(30.0, 18.4, -3.0, rz=-GITE):
        _bateau(m)
    _mat(m)


def _bateau(m):
    S = STATIONS if m.niveau < 2 else [STATIONS[i] for i in (0, 2, 3, 5)]
    u = lambda d: (d - 2) / 146
    for s in (1, -1):                                                 # bordés : quille au bouchain, bouchain au pont
        P3 = lambda t: ((0.0, t[5], Z(t[0])), (s * t[3], t[4], Z(t[0])), (s * t[1], t[2], Z(t[0])))
        for A, B in zip(S, S[1:]):
            a, b = P3(A), P3(B)
            for i, v0, v1, n in ((0, 0.02, 0.42, (s * 0.7, -1, 0)), (1, 0.42, 0.98, (s, -0.1, 0))):
                vers(m, [a[i], b[i], b[i + 1], a[i + 1]], n, COQUE, uv=[COQUE.abs(u(A[0]), 1 - v0), COQUE.abs(u(B[0]), 1 - v0), COQUE.abs(u(B[0]), 1 - v1), COQUE.abs(u(A[0]), 1 - v1)])
    d, B, G, C, H, K = STATIONS[-1]
    # tableau arrière
    for q in ([(0, K, Z(d)), (C, H, Z(d)), (B, G, Z(d)), (0, G, Z(d))], [(-C, H, Z(d)), (0, K, Z(d)), (0, G, Z(d)), (-B, G, Z(d))]):
        vers(m, q, (0, 0, -1), COQUE, uv=[COQUE.abs(0.60 + p[0] / 15.4 * 0.10, 1 - (0.10 + 0.88 * (p[1] - K) / (G - K))) for p in q])
    # pont, ouvert au cockpit
    pont = lambda p: PONT.abs(u(16 - p[2]), 0.5 + p[0] / 46)
    larg = lambda dd: float(np.interp(dd, [t[0] for t in STATIONS], [t[1] for t in STATIONS]))
    haut = lambda dd: float(np.interp(dd, [t[0] for t in STATIONS], [t[2] for t in STATIONS]))
    D = [2.0, 20.0, 48.0, 84.0, 103.0, 136.0, 146.0]
    for a, b in zip(D, D[1:]):
        for x0a, x1a, x0b, x1b in [(-larg(a), larg(a), -larg(b), larg(b))] if a != 103.0 or m.niveau else [(-larg(a), -11.0, -larg(b), -11.0), (11.0, larg(a), 11.0, larg(b))]:
            q = [(x0a, haut(a), Z(a)), (x1a, haut(a), Z(a)), (x1b, haut(b), Z(b)), (x0b, haut(b), Z(b))]
            vers(m, q, (0, 1, 0), PONT, uv=[pont(p) for p in q])
    if not m.niveau:                                                  # cockpit : fond et parois
        f, g = 4.6, (0.56, 0.55, 0.50)
        m.q([(-11, f, Z(103)), (11, f, Z(103)), (11, f, Z(136)), (-11, f, Z(136))], BOIS_PEINT, (0.42, 0.33, 0.23), libre=True)
        for x, s in ((-11.0, 1), (11.0, -1)):
            vers(m, [(x, f, Z(103)), (x, f, Z(136)), (x, haut(136), Z(136)), (x, haut(103), Z(103))], (s, 0, 0), PLAST, g, libre=True)
        for d0, s in ((103.0, -1), (136.0, 1)):
            vers(m, [(-11, f, Z(d0)), (11, f, Z(d0)), (11, haut(d0), Z(d0)), (-11, haut(d0), Z(d0))], (0, 0, s), PLAST, g, libre=True)
        vers(m, [(-5.0, f + 2, Z(103.1)), (5.0, f + 2, Z(103.1)), (5.0, 22.0, Z(101.0)), (-5.0, 22.0, Z(101.0))], (0, 0.1, -1), NOIR, (0.8, 0.8, 0.8))      # descente
        m.tube([(0, 15.0, Z(139)), (0.6, 14.6, Z(128)), (1.4, 16.4, Z(117))], 0.7, BOIS_PEINT, 4, teinte=(0.52, 0.36, 0.22), bouts=True)              # barre franche
    # rouf
    R = [(40.0, 9.0, 8.0, 0.4), (50.0, 12.4, 10.0, 8.0), (102.0, 13.6, 11.4, 9.2)]               # d, demi-largeur en bas, en haut, hauteur
    for a, b in zip(R, R[1:]):
        (da, wa, ta, ha), (db, wb, tb, hb) = a, b
        ya, yb = haut(da), haut(db)
        for s in (1, -1):
            q = [(s * wa, ya, Z(da)), (s * wb, yb, Z(db)), (s * tb, yb + hb, Z(db)), (s * ta, ya + ha, Z(da))]
            vers(m, q, (s, 0.2, 0), CABINE, uv=[CABINE.abs((16 - p[2] - 41) / 62, 1 if i < 2 else 0) for i, p in enumerate(q)])
        q = [(-ta, ya + ha, Z(da)), (ta, ya + ha, Z(da)), (tb, yb + hb, Z(db)), (-tb, yb + hb, Z(db))]
        vers(m, q, (0, 1, 0.3), PLAST, (0.80, 0.79, 0.73))
    da, wa, ta, ha = R[-1]
    vers(m, [(-wa, haut(da), Z(da)), (wa, haut(da), Z(da)), (ta, haut(da) + ha, Z(da)), (-ta, haut(da) + ha, Z(da))], (0, 0, -1), PLAST, (0.72, 0.71, 0.66))
    # quille et safran
    for A, B, ep, t in (((66, 100, -9.6), (76, 97, -32.0), 1.9, FOND), ((134, 146, -3.0), (138, 147.5, -25.0), 1.0, (0.62, 0.61, 0.57))):
        for s in (1, -1):
            q = [(s * ep, A[2], Z(A[0])), (s * ep * 0.6, A[2], Z(A[1])), (s * ep * 0.6, B[2], Z(B[1])), (s * ep, B[2], Z(B[0]))]
            vers(m, q, (s, 0, 0), COQUE, (0.86, 0.86, 0.86) if t is FOND else None, uv=[COQUE.abs(0.42, 0.98), COQUE.abs(0.60, 0.98), COQUE.abs(0.60, 0.60), COQUE.abs(0.42, 0.60)] if t is FOND else
                 [COQUE.abs(0.80, 0.98), COQUE.abs(0.88, 0.98), COQUE.abs(0.88, 0.56), COQUE.abs(0.80, 0.56)])
        vers(m, [(-ep, A[2], Z(A[0])), (ep, A[2], Z(A[0])), (ep, B[2], Z(B[0])), (-ep, B[2], Z(B[0]))], (0, 0, 1), TOLE, tuple(v * 0.9 for v in FOND))
        vers(m, [(-ep * 0.6, A[2], Z(A[1])), (ep * 0.6, A[2], Z(A[1])), (ep * 0.6, B[2], Z(B[1])), (-ep * 0.6, B[2], Z(B[1]))], (0, 0, -1), TOLE, tuple(v * 0.9 for v in FOND))
        vers(m, [(-ep, B[2], Z(B[0])), (ep, B[2], Z(B[0])), (ep * 0.6, B[2], Z(B[1])), (-ep * 0.6, B[2], Z(B[1]))], (0, -1, 0), TOLE, tuple(v * 0.8 for v in FOND))
    if m.niveau < 2:                                                  # brèche dans le bouchain, du côté qu'on voit
        A, B = STATIONS[3], STATIONS[4]
        pt = lambda a, b: np.array([-(A[3] * (1 - a) + B[3] * a) * b, (A[5] * (1 - b) + A[4] * b) * (1 - a) + (B[5] * (1 - b) + B[4] * b) * a, Z(A[0] * (1 - a) + B[0] * a)])
        q = [pt(0.42, 0.18), pt(0.98, 0.18), pt(0.98, 1.0), pt(0.42, 1.0)]
        n = np.cross(q[2] - q[0], q[3] - q[1])
        n = n / np.linalg.norm(n) * (-1 if n[1] > 0 else 1)
        vers(m, [p + n * 0.3 for p in q], n, BRECHE, uv=[BRECHE.abs(a, b) for a, b in ((0, 1), (1, 1), (1, 0), (0, 0))])
    if m.niveau < 2:                                                  # moignon de mât
        m.tube([(0, 22.0, Z(60)), (0.4, 41.0, Z(61))], 1.35, GALVA, 6 if not m.niveau else 3, teinte=(0.72, 0.73, 0.73), bouts=True)
    if m.niveau:
        return _solides(m)
    # balcon avant, chandeliers et filières détendues
    a, f = (0.70, 0.71, 0.71), 0.38
    m.tube([(-8.6, haut(17), Z(17)), (-5.0, 27.4, Z(9)), (0, 28.4, Z(3.4)), (5.0, 27.4, Z(9)), (8.6, haut(17), Z(17))], 0.5, TOLE, 3, teinte=a)
    for s in (1, -1):
        X = [(d0, s * (larg(d0) - 1.0), haut(d0), 10.0 if (d0, s) != (84, 1) else 5.0) for d0 in (40, 84, 126)]
        for d0, x, y, h_ in X:
            m.tube([(x, y, Z(d0)), (x + s * (0.4 if h_ > 6 else 5.0), y + h_, Z(d0))], 0.42, TOLE, 3, teinte=a)
        L = [(s * 5.0, 27.4, Z(9))] + [(x + s * (0.4 if h_ > 6 else 5.0), y + h_, Z(d0)) for d0, x, y, h_ in X]
        for p, q in zip(L, L[1:]):                                    # un ruban fin : deux faces
            v = [(p[0], p[1] - f, p[2]), (q[0], q[1] - f, q[2]), (q[0], q[1], q[2]), (p[0], p[1], p[2])]
            m.q(v, TOLE, a, double=True, libre=True)
    _solides(m)


def _solides(m):
    m.solide(-16, -8, Z(144), 16, 14, Z(22))
    m.solide(-22, 2, Z(126), 22, 14, Z(48))
    m.solide(-7, 0, Z(22), 7, 17, Z(6))
    m.solide(-12, 14, Z(102), 12, 22, Z(46))
    m.solide(-1.6, -31, Z(98), 1.6, -9, Z(74))


def _mat(m):
    """Mât cassé tombé dans le sable, bôme en travers, reste de voile jeté dessus."""
    t = (0.72, 0.73, 0.73)
    m.tube([(66.0, 2.0, Z(44)), (68.5, 1.6, Z(96)), (71.0, 1.4, Z(152))], 1.35, GALVA, 5 if not m.niveau else 3, teinte=t, bouts=True)
    if m.niveau < 2:
        X = [(60.0, 7.4, 12.0), (68.0, 4.4, 5.0), (76.8, 0.5, 0.6)]   # x, hauteur devant, hauteur au fond
        D = [70.0, 92.0, 114.0]
        H = [[0.6, 3.4, 0.5], [6.0, 4.6, 0.6], [0.7, 3.2, 0.5]]
        for i in range(2):
            for j in range(2):
                q = [(X[j][0], H[i + 1][j], Z(D[i + 1])), (X[j][0], H[i][j], Z(D[i])), (X[j + 1][0], H[i][j + 1], Z(D[i])), (X[j + 1][0], H[i + 1][j + 1], Z(D[i + 1]))]
                uv = [VOILE.abs(j / 2, 1 - (i + 1) / 2), VOILE.abs(j / 2, 1 - i / 2), VOILE.abs((j + 1) / 2, 1 - i / 2), VOILE.abs((j + 1) / 2, 1 - (i + 1) / 2)]
                vers(m, q, (0, 1, 0), VOILE, uv=uv)
                if not m.niveau:
                    vers(m, q, (0, -1, 0), VOILE, (0.6, 0.6, 0.6), uv=uv, libre=True)
    if not m.niveau:
        m.tube([(58.6, 6.0, Z(64)), (62.0, 1.2, Z(58)), (70.0, 0.5, Z(56)), (77.0, 0.5, Z(62)), (74.0, 0.5, Z(68))], 0.4, TISSU, 3, teinte=(0.20, 0.30, 0.42))
    m.solide(64.6, 0, Z(152), 71.6, 3.0, Z(44))


GRANDS = [(voilier_echoue, "voilier_echoue", (5, 4, 10), PIECES, dict(rendu="cutout_mipped", son="bois"))]

voilier.ranger()
