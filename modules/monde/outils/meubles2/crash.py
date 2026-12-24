"""Autour de l'avion de ligne écrasé : canot de sauvetage, toboggan d'évacuation, masques à oxygène. Aucune compagnie, aucun texte lisible.

« d » est la distance depuis l'avant de l'emprise (z = 16 - d)."""
import math

import numpy as np

from atelier import sens
from dessin import Dessin, soleil
from planches import BOIS_PEINT, NOIR, P, PLAST, TISSU, TOLE, Planche, Troue, salir

LISTE, GRANDS = [], []
crash = Planche("crash", 256, 160)
Z = lambda d: 16.0 - d
ORANGE, JAUNE = (0.620, 0.215, 0.050), (0.680, 0.500, 0.070)


def grand(nom, l, h, p, **k):
    def d(f):
        GRANDS.append((f, nom, (l, h, p), [("", (0, 0, 0), (l, h, p), None)], {"rendu": "cutout_mipped", "son": "laine", **k}))
        return f
    return d


def meuble(*a, **k):
    def d(f):
        LISTE.append((f, a, k))
        return f
    return d


def panneau(nom, L, H, dens, f, S=3, troue=False):
    g = sum(map(ord, nom)) % 900 + 7
    p = lambda h, w: f(h, w, L, H, g)
    return crash(nom, int(round(L * dens)), int(round(H * dens)), Troue(p) if troue else p, dens, fit=True, S=S)


def vers(m, q, dehors, img, teinte=None, uv=None, **k):
    o = sens(q, dehors)
    m.q([q[i] for i in o], img, teinte, uv=None if uv is None else [uv[i] for i in o], **k)


# ==================================================================== images
def _boudin(teinte):
    def f(h, w, L, H, g):
        """Boudin gonflable déroulé (u : longueur, v : du bas vers le haut) : toile caoutchoutée, coutures, cordage de prise, sable et sel."""
        D = Dessin(h, w, L, H, soleil(h, w, teinte, g, 0.4))
        D.z += (P.bruit(h, w, D.k * 4, g, 3, 0.6, 2.0) - 0.5) * 1.1
        for x in (0.0, L / 2, L):
            D.bosse(np.abs(D.x - x) - 0.9, 0.35, 0.2)
        D.joint(D.y - H * 0.50, 0.35, 0.7)
        D.eclairer(0.6, 0.8)
        c = np.abs(D.y - H * 0.74 + 0.9 * np.abs(np.sin(D.x * math.pi / (L / 4)))) - 0.28
        D.a = P.meler(D.a, np.zeros(3, np.float32), D.couv(c - 0.35) * 0.30)
        D.peindre(c, (0.62, 0.60, 0.54))
        for x in np.arange(0, L + 1, L / 4):
            D.peindre(D.rect(x - 0.9, H * 0.68, x + 0.9, H * 0.80, 0.3), np.asarray(teinte) * 0.45)
        D.a = P.meler(D.a, (0.52, 0.46, 0.35), P.lisse(0.48, 0.0, D.y / H + (P.bruit(h, w, D.k * 5, g + 3, 4) - 0.5) * 0.7) * 0.60)
        D.a = P.meler(D.a, (0.17, 0.13, 0.09), P.lisse(0.62, 0.90, P.bruit(h, w, D.k * 4, g + 4, 4)) * 0.45)
        return D.rendu()
    return f


def _capote(h, w, L, H, g):
    """Toile de capote : bandes réfléchissantes, plis tendus, déchirure recousue."""
    D = Dessin(h, w, L, H, soleil(h, w, ORANGE, g, 0.45))
    D.z += (P.bruit(h, w, D.k * 7, g, 4, 2.2, 0.6) - 0.5) * 2.6
    for x in (L / 3, L * 2 / 3):
        D.bosse(np.abs(D.x - x) - 0.5, 0.35, 0.2)
    D.eclairer(0.6, 0.7)
    for y in (H * 0.36, H * 0.70):
        D.a = P.meler(D.a, np.asarray((0.66, 0.68, 0.68)) * (0.72 + 0.5 * P.bruit(h, w, D.k * 2, g + 5, 4))[..., None], D.couv(np.abs(D.y - y) - 0.9))
    d = D.seg(L * 0.18, H * 0.48, L * 0.30, H * 0.60)
    D.peindre(d - 0.25, (0.10, 0.06, 0.04), 0.9)
    D.a = P.meler(D.a, (0.50, 0.43, 0.31), P.lisse(0.50, 0.95, P.bruit(h, w, D.k * 6, g + 6, 4)) * 0.40)
    return D.rendu()


def _glisse(h, w, L, H, g):
    """Piste du toboggan : toile grise aluminée, bandes noires, longues traces de semelles."""
    D = Dessin(h, w, L, H, soleil(h, w, (0.46, 0.47, 0.47), g, 0.3))
    for i in range(1, 8):
        D.joint(D.y - i * H / 8, 0.30, 0.45)
    D.eclairer(0.55, 0.7)
    for x in (1.6, L - 1.6):
        D.peindre(np.abs(D.x - x) - 0.7, (0.07, 0.07, 0.07))
    r = np.random.default_rng(g)
    for _ in range(16):
        x, y, l = 3 + (L - 6) * r.random(), H * r.random(), 3 + 7 * r.random()
        D.peindre(D.seg(x, y, x + r.normal() * 0.8, y + l) - 0.22, (0.12, 0.11, 0.10), 0.25 + 0.4 * r.random())
    return salir(D.a, g, 0.34)


def _tuyau(h, w, L, H, g):
    """Tuyau de masque qui pend en vrille, cordon à côté (image découpée)."""
    D = Dessin(h, w, L, H, (0.74, 0.76, 0.73))
    x = L * 0.5 + 1.7 * np.sin(D.y * 1.25) * np.clip((H - D.y) / 3, 0, 1) * np.clip(D.y / 2.5, 0, 1)
    d = np.abs(D.x - x) / np.sqrt(1 + (2.0 * np.cos(D.y * 1.25)) ** 2 * 0.6) - 0.34
    c = np.abs(D.x - L * 0.5 - 1.1 * np.sin(D.y * 0.55 + 1.0) * np.clip(D.y / 2.5, 0, 1)) - 0.14
    D.a = D.a * (0.72 + 0.35 * np.clip(-d * 3, 0, 1))[..., None]
    D.a = P.meler(D.a, (0.16, 0.16, 0.16), D.couv(c))
    D.trou(-np.minimum(d, c))
    return D.rendu()


def _masque(h, w, L, H, g):
    """Coque du masque, déroulée : jaune, bourrelet, lumière d'un côté."""
    D = Dessin(h, w, L, H, soleil(h, w, (0.760, 0.590, 0.090), g, 0.2))
    D.z += 0.7 * P.lisse(0.8, 0.3, np.abs(D.y - 0.5)) + 0.4 * P.lisse(0.5, 0.1, np.abs(D.y - H * 0.62))
    D.eclairer(0.6, 0.8)
    return salir(D.a * (0.80 + 0.26 * np.cos((D.x / L - 0.3) * 2 * math.pi))[..., None], g, 0.18)


BOUDIN = panneau("boudin_orange", 40, 12, 2.5, _boudin(ORANGE))
BOUDIN_J = panneau("boudin_jaune", 40, 12, 2.5, _boudin(JAUNE))
CAPOTE = panneau("capote", 40, 28, 2.5, _capote)
GLISSE = panneau("glisse", 22, 40, 2, _glisse)
TUYAU = panneau("tuyau_masque", 6, 9, 5, _tuyau, troue=True)
MASQUE = panneau("masque", 10, 4, 5, _masque)


# ==================================================================== canot
@grand("canot_sauvetage", 4, 2, 3)
def canot_sauvetage(m):
    """Canot de sauvetage échoué, un bord dégonflé : deux boudins, capote sur son arceau, une rame, le sac de survie ouvert."""
    m.finition = dict(portee=11.0, dur=0.55)
    cx, cz, n = 32.0, -8.0, (10, 8, 6)[m.niveau]
    mou = lambda t: 1 - 0.52 * max(0.0, math.cos(t + 0.35)) ** 1.6    # le bord droit s'est vidé
    # profil d'un bord : dehors du bas vers le haut, puis dedans vers le bas (écart, hauteur, place dans l'image)
    Q = [(1.6, 0.0, 0.0), (3.3, 2.8, 0.22), (1.9, 5.8, 0.5), (3.3, 8.8, 0.78), (0.6, 11.6, 1.0), (-2.6, 9.6, 0.8), (-3.0, 1.4, 0.05)]
    if m.niveau == 2:
        Q = [Q[0], Q[3], Q[4], Q[6]]

    def pt(i, k):
        t = 2 * math.pi * i / n + math.pi / n
        s, (e, y, v) = mou(t), Q[k]
        e = e * (1.0 + 0.45 * (1 - s)) if e > 0 else e
        return (cx + (24.6 + e) * math.cos(t), max(0.05, y * s), cz - (18.2 + e) * math.sin(t))
    for i in range(n):
        for k in range(len(Q) - 1):
            q = [pt(i, k), pt(i + 1, k), pt(i + 1, k + 1), pt(i, k + 1)]
            c = np.mean(q, 0) - (cx, 0, cz)
            s = 1 if k < len(Q) - 3 else -1 if k > len(Q) - 3 else 0  # dehors, dessus, dedans
            u0, u1 = (i % 2) / 2, (i % 2 + 1) / 2
            vers(m, q, (c[0] * s, 0.2 if s else 1, c[2] * s), BOUDIN, uv=[BOUDIN.abs(u0, 1 - Q[k][2]), BOUDIN.abs(u1, 1 - Q[k][2]), BOUDIN.abs(u1, 1 - Q[k + 1][2]), BOUDIN.abs(u0, 1 - Q[k + 1][2])])
    m.disque([(cx + 22.0 * math.cos(2 * math.pi * (i + 0.5) / n), 1.4, cz - 15.4 * math.sin(2 * math.pi * (i + 0.5) / n)) for i in range(n)], TISSU, (0.22, 0.17, 0.12))
    # arceau et capote : elle couvre l'arrière et le côté gauche ; affaissée à droite
    A = [(cx + 24.4 * math.cos(t), 10.6 * mou(0 if t < 1.0 else math.pi) + 19.0 * math.sin(t) * (0.58 + 0.42 * (1 - math.cos(t)) / 2), cz + 3.4 - 2.0 * math.sin(t)) for t in (math.pi * i / 6 for i in range(7))]
    if m.niveau < 2:
        m.tube(A, 1.25, TISSU, 5 if not m.niveau else 3, teinte=(0.66, 0.24, 0.07))
    T = [2 * math.pi * f for f in (0.03, 0.115, 0.20, 0.30, 0.385, 0.47)]
    B = [(cx + 24.8 * math.cos(t), 11.2 * mou(t), cz - 18.4 * math.sin(t)) for t in T]
    B = [(A[0][0], A[0][1], A[0][2])] + B[1:-1] + [(A[-1][0], A[-1][1], A[-1][2])]
    H = [A[0], A[1], A[2], A[4], A[5], A[6]]
    for j in range(5):
        q = [B[j], B[j + 1], (H[j + 1][0], H[j + 1][1] + 0.9, H[j + 1][2]), (H[j][0], H[j][1] + 0.9, H[j][2])]
        uv = [CAPOTE.abs(j / 5, 1), CAPOTE.abs((j + 1) / 5, 1), CAPOTE.abs((j + 1) / 5, 0.05), CAPOTE.abs(j / 5, 0.05)]
        c = np.mean(q, 0) - (cx, 0, cz)
        v = (c[0] * 0.5, 14, min(-1.0, c[2]))
        vers(m, q, v, CAPOTE, uv=uv)
        if m.niveau < 2:
            vers(m, q, tuple(-x for x in v), CAPOTE, (0.52, 0.46, 0.40), uv=uv, libre=True)
    q = [A[6], (cx - 17.0, 10.8, cz + 14.6), (cx - 10.0, 22.4, cz + 8.0), (A[4][0], A[4][1] + 0.6, A[4][2])]           # pan rabattu devant, à gauche
    uv = [CAPOTE.abs(a, b) for a, b in ((0.02, 0.9), (0.32, 0.9), (0.32, 0.1), (0.02, 0.1))]
    vers(m, q, (-0.6, 0.6, 1), CAPOTE, uv=uv)
    if m.niveau < 2:
        vers(m, q, (0.6, -0.6, -1), CAPOTE, (0.52, 0.46, 0.40), uv=uv, libre=True)
    for x0, z0, x1, z1, h in ((6, -20, 14, 4, 11), (14, -28, 48, -21, 10), (14, 5, 44, 12, 10), (48, -20, 58, 4, 6)):
        m.solide(x0, 0, z0, x1, h, z1)
    m.solide(12, 0, -24, 50, 1.6, 8)
    if m.niveau:
        return
    with m.t(35.0, 0.7, 13.4, ry=7):                                  # rame posée sur le sable, devant
        m.tube([(-22, 0, 0), (12, 0, 0)], 0.6, BOIS_PEINT, 4, teinte=(0.62, 0.62, 0.60))
        m.b(11.6, -0.4, -2.0, 21.0, 0.5, 2.0, PLAST, teinte=(0.62, 0.24, 0.06))
    with m.t(24.0, 1.5, -13.0, ry=24):                                # sac de survie, bidon d'eau
        m.coussin(-5.4, 0, -3.4, 5.4, 5.2, 3.4, TISSU, r=1.6, teinte=(0.62, 0.60, 0.52), sauf="b")
        m.b(6.6, 0, -2.2, 10.2, 6.4, 2.2, PLAST, sauf="b", teinte=(0.20, 0.34, 0.46))
    m.tube([(50.0, 8.2, 3.4), (55.0, 2.4, 9.0), (59.0, 0.5, 13.6), (52.0, 0.4, 14.6)], 0.4, TISSU, 3, teinte=(0.66, 0.60, 0.46))


# ==================================================================== toboggan
PENTE = [(3.5, 2.5), (18.0, 6.4), (40.0, 18.8), (62.0, 33.4), (79.6, 44.6)]   # d, hauteur de la piste


@grand("toboggan_evacuation", 2, 3, 5)
def toboggan_evacuation(m):
    """Toboggan d'évacuation gonflable : deux boudins jaunes, piste grise, béquille gonflée dessous ; il plie au milieu. On y monte à pied."""
    m.finition = dict(portee=10.0, dur=0.55, regard=30.0)
    S = PENTE if m.niveau < 2 else [PENTE[0], PENTE[2], PENTE[4]]
    r = 3.0
    for s in (1, -1):                                                 # boudins
        x = 16 + s * 12.4
        n = (6, 4, 3)[m.niveau]
        C = [[(x + r * math.cos(2 * math.pi * (i + 0.25) / n), max(0.1, y + 0.9 + r * math.sin(2 * math.pi * (i + 0.25) / n)), Z(d)) for i in range(n)] for d, y in S]
        for k in range(len(S) - 1):
            for i in range(n):
                j = (i + 1) % n
                q = [C[k][i], C[k + 1][i], C[k + 1][j], C[k][j]]
                c = np.mean(q, 0) - (x, (S[k][1] + S[k + 1][1]) / 2 + 0.9, Z((S[k][0] + S[k + 1][0]) / 2))
                uv = [BOUDIN_J.abs((k % 2) * 0.5, i / n), BOUDIN_J.abs((k % 2 + 1) * 0.5, i / n), BOUDIN_J.abs((k % 2 + 1) * 0.5, (i + 1) / n), BOUDIN_J.abs((k % 2) * 0.5, (i + 1) / n)]
                vers(m, q, (c[0], c[1], 0), BOUDIN_J, uv=uv)
        m.disque(C[0], TISSU, (0.60, 0.44, 0.07))
        m.disque(C[-1][::-1], TISSU, (0.60, 0.44, 0.07))
    L = PENTE[-1][0] - PENTE[0][0]
    for (da, ya), (db, yb) in zip(S, S[1:]):                          # piste, dessus et dessous
        uv = [GLISSE.abs(a, 1 - (d - PENTE[0][0]) / L) for a, d in ((0, da), (1, da), (1, db), (0, db))]
        q = [(5.0, ya, Z(da)), (27.0, ya, Z(da)), (27.0, yb, Z(db)), (5.0, yb, Z(db))]
        vers(m, q, (0, 1, 0.5), GLISSE, uv=uv)
        vers(m, [(x, y - 1.6, z) for x, y, z in q], (0, -1, -0.5), TISSU, (0.42, 0.32, 0.08))
    m.q([(5.0, 0.6, Z(3.6)), (27.0, 0.6, Z(3.6)), (27.0, 2.5, Z(3.6)), (5.0, 2.5, Z(3.6))], TISSU, (0.62, 0.46, 0.08))
    if m.niveau < 2:                                                  # béquille gonflable, seuil de toile noire en haut
        for s in (1, -1):
            m.tube([(16 + s * 9.0, 29.4, Z(60)), (16 + s * 10.0, 13.6, Z(67)), (16 + s * 10.4, 1.0, Z(65))], 1.9, TISSU, 5 if not m.niveau else 3, teinte=(0.64, 0.47, 0.08))
        m.b(3.0, 42.4, Z(80), 29.0, 45.0, Z(77.4), TISSU, teinte=(0.10, 0.10, 0.10))
    d0 = 3.5
    while d0 < 79:                                                    # marches invisibles sous la piste
        d1 = min(80.0, d0 + 7.0)
        y = float(np.interp((d0 + d1) / 2, [p[0] for p in PENTE], [p[1] for p in PENTE]))
        m.solide(3, max(0.0, y - 5), Z(d1), 29, y, Z(d0))
        d0 = d1


# ==================================================================== masques à oxygène
@meuble("masques_oxygene", 1, 1, 1, rendu="cutout_mipped", appui="plafond", son="plastique", traverse=True, boites=[])
def masques_oxygene(m):
    """Trois masques à oxygène qui pendent du plafond, leur trappe ouverte."""
    m.q([(13.6, 15.9, 5.0), (13.6, 15.9, 11.0), (2.4, 15.9, 11.0), (2.4, 15.9, 5.0)], NOIR, (0.9, 0.9, 0.9))
    m.q([(2.4, 10.6, 3.4), (13.6, 10.6, 3.4), (13.6, 15.9, 5.0), (2.4, 15.9, 5.0)], TOLE, (0.74, 0.73, 0.68), double=True, libre=True)
    for x, z, l, a in ((4.4, 8.4, 9.4, 15), (8.4, 7.4, 6.4, 70), (11.8, 9.0, 11.0, -40)):
        with m.t(x, 15.8 - l, z, ry=a, rz=(a % 7) - 3):
            m.q([(-2.4, 0, 0), (2.4, 0, 0), (2.4, l, 0), (-2.4, l, 0)], TUYAU, double=True, libre=True)
            c = lambda y, r: [(r * math.cos(2 * math.pi * (i + 0.5) / 4), y, -r * math.sin(2 * math.pi * (i + 0.5) / 4)) for i in range(4)]
            m.anneau(c(-2.6, 2.0), c(0.4, 1.0), MASQUE)
            m.disque(c(-2.4, 1.9), NOIR, (2.0, 1.7, 0.7), dessous=True)


crash.ranger()
