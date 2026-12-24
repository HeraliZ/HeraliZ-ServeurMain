"""Épaves d'avions et d'hélicoptère : avion de chasse posé sur le ventre, hélicoptère écrasé, petit avion à hélice. Aucune cocarde, aucune
armée réelle, aucun nom : des chiffres effacés, c'est tout.

Repère : celui des meubles ; le nez regarde vers celui qui le voit de face. « d » : distance depuis l'avant de l'emprise (z = 16 - d)."""
import math

import numpy as np

from atelier import sens as _sens
from dessin import POUSSIERE, ROUILLE, Dessin, soleil
from planches import CHROME, GALVA, NOIR, P, SKAI, TISSU, TOLE, TOLE_USEE, Planche, Troue, photo, salir

LISTE = []
avions = Planche("avions", 1024, 512)
Z = lambda d: 16.0 - d


def panneau(nom, L, H, dens, f, S=3, troue=False):
    g = sum(map(ord, nom)) % 900 + 7
    p = lambda h, w: f(h, w, L, H, g)
    return avions(nom, int(round(L * dens)), int(round(H * dens)), Troue(lambda h, w: _deux(p(h, w))) if troue else p, dens, fit=True, S=S)


def _deux(r):
    return r if isinstance(r, tuple) else (r, np.ones(r.shape[:2], np.float32))


# ==================================================================== peaux
GRIS_H, GRIS_V, GRIS_B = (0.315, 0.345, 0.350), (0.405, 0.425, 0.405), (0.560, 0.580, 0.575)


def _camo(h, w, k, g, haut=1.0):
    """Livrée deux tons, gris bleu et gris vert, bords flous, passée au soleil."""
    n = P.bruit(h, w, k * 26, g, 3)
    a = P.meler(soleil(h, w, GRIS_H, g, 0.35), soleil(h, w, GRIS_V, g + 1, 0.35), P.lisse(0.47, 0.54, n))
    return P.meler(soleil(h, w, GRIS_B, g + 2, 0.2), a, haut) if not np.isscalar(haut) else a


def _trappes(D, g, n, x0, y0, x1, y1, sauf=()):
    """Trappes de visite vissées, de tailles variées."""
    r = np.random.default_rng(g)
    for _ in range(n):
        a, b = 2.2 + 6 * r.random(), 1.8 + 3.6 * r.random()
        x, y = x0 + r.random() * (x1 - x0 - a), y0 + r.random() * (y1 - y0 - b)
        if any(p <= x + a and x <= q for p, q in sauf):
            continue
        D.joint(D.rect(x, y, x + a, y + b, 0.5), 0.17, 0.24)
        for px, py in ((x + 0.45, y + 0.45), (x + a - 0.45, y + 0.45), (x + 0.45, y + b - 0.45), (x + a - 0.45, y + b - 0.45)):
            D.rivet(px, py, 0.17)


def _coulures(D, g, force=0.4, c=(0.10, 0.10, 0.10), long=9.0):
    """Traînées d'huile et de crasse vers l'arrière (u)."""
    n = P.bruit(D.h, D.w, D.k * 1.0, g, 3, long, 0.55)
    D.a = P.meler(D.a, c, P.lisse(0.60, 0.92, n) * force)


def _fuselage(h, w, L, H, g):
    """Un côté du fuselage, déroulé du ventre (bas) au dos (haut), le nez à gauche."""
    v = np.linspace(1, 0, h, dtype=np.float32)[:, None] * np.ones((1, w), np.float32)
    D = Dessin(h, w, L, H, _camo(h, w, w / L, g, P.lisse(0.30, 0.38, v + (P.bruit(h, w, w / 12, g + 4, 2) - 0.5) * 0.06)))
    nez = D.x - 18.0
    D.a = P.meler(D.a, soleil(h, w, (0.150, 0.160, 0.150), g + 6, 0.3), D.couv(nez))
    for x in (18, 33, 47, 66, 82, 98, 112, 128, 143, 158, 172, 186):
        D.joint(D.x - x, 0.19, 0.28)
    for y in (H * 0.30, H * 0.62, H * 0.86):
        D.joint(np.maximum(np.abs(D.y - y), 18 - D.x), 0.17, 0.22)
    for x in (82, 112, 143, 172):
        for i in range(18):
            D.rivet(x + 0.7, (i + 0.5) * H / 18, 0.15)
            D.rivet(x - 0.7, (i + 0.5) * H / 18, 0.15)
    _trappes(D, g, 34, 19, 2, L - 4, H - 2)
    D.bosse(D.rect(52, H * 0.40, 63, H * 0.46, 0.8), -0.5, 0.3)      # bouche du canon
    for i in range(3):                                               # prises d'air de dos
        D.bosse(D.rect(118 + i * 5, H * 0.72, 121.5 + i * 5, H * 0.80, 0.4), -0.6, 0.25)
    D.eclairer(0.55, 0.7)
    D.user(g, 0.30, 0.25, 0.0, 1.0)
    D.peindre(D.rect(52.6, H * 0.415, 62.4, H * 0.447, 0.5), (0.02, 0.02, 0.022))
    D.a = P.meler(D.a, (0.055, 0.055, 0.058), P.lisse(13, 0, np.abs(D.y - H * 0.43) * 3 + np.abs(D.x - 46)) * 0.55)
    for i in range(3):
        D.peindre(D.rect(118.4 + i * 5, H * 0.735, 121.1 + i * 5, H * 0.785, 0.3), (0.03, 0.03, 0.03), 0.9)
    _coulures(D, g + 8, 0.42)
    f = P.lisse(L * 0.72, L, D.x + (P.bruit(h, w, D.k * 9, g + 9, 4) - 0.5) * 30)       # suie du réacteur
    D.a = P.meler(D.a, (0.085, 0.080, 0.076), f * 0.72)
    D.peindre(D.poly((101, H * 0.44), (105, H * 0.44), (103, H * 0.52)), (0.52, 0.12, 0.09), 0.55)     # triangle « danger »
    b = P.lisse(0.26, 0.0, D.y / H + (P.bruit(h, w, D.k * 7, g + 10, 4) - 0.5) * 0.30)                  # terre raclée
    D.a = P.meler(D.a, np.asarray(POUSSIERE, np.float32) * 0.62, b * 0.75)
    for x, y, q in ((88.5, 0.55, 1), (92.4, 0.61, 2), (95.0, 0.50, 3), (134, 0.42, 4), (137.6, 0.47, 5)):
        D.impact(x, H * y, q, 0.46)
    D.rayer(g, 26, 0.11, 12)
    return D.rendu()


def _aile(h, w, L, H, g):
    """Aile vue de dessus : emplanture à gauche, bord d'attaque en haut."""
    D = Dessin(h, w, L, H, _camo(h, w, w / L, g))
    for x in (9, 20, 31, 42):
        D.joint(D.x - x, 0.17, 0.24)
    bf = H - (6 + D.x * 0.86)                                        # bord d'attaque en flèche
    D.joint(D.y - bf + 5.0, 0.18, 0.28)
    D.joint(D.y - 12.5, 0.24, 0.40)
    D.joint(np.maximum(np.abs(D.x - 29.0), D.y - 12.5), 0.24, 0.40)
    _trappes(D, g, 14, 2, 15, L - 4, H * 0.62)
    for x in np.arange(2, L, 2.2):
        D.rivet(x, 14.0, 0.15)
    D.eclairer(0.55, 0.7)
    D.user(g, 0.34, 0.0, 0.0, 1.1)
    D.trait(np.maximum(np.abs(D.x - 7.0) - 2.4, np.abs(D.y - 24) - 8.5), 0.35, (0.09, 0.09, 0.09), 0.55)
    n = P.bruit(h, w, D.k * 1.0, g + 5, 3, 0.55, 8.0)
    D.a = P.meler(D.a, (0.10, 0.10, 0.10), P.lisse(0.60, 0.92, n) * 0.38)
    D.a = P.meler(D.a, np.asarray(POUSSIERE, np.float32) * 0.85, P.lisse(0.45, 0.95, P.bruit(h, w, D.k * 12, g + 6, 4)) * 0.35)
    for x, y, q in ((15, 30, 1), (18, 27.5, 2), (24, 8, 3)):
        D.impact(x, y, q, 0.42)
    D.rayer(g, 18, 0.11, 10)
    return D.rendu()


def _derive(h, w, L, H, g):
    """Dérive, le bord d'attaque à gauche : gouverne, haut sombre, chiffre effacé."""
    D = Dessin(h, w, L, H, _camo(h, w, w / L, g))
    D.a = P.meler(D.a, soleil(h, w, (0.155, 0.165, 0.158), g + 2), D.couv(H * 0.87 - D.y))
    D.joint(D.x - (L * 0.80 + D.y * 0.10), 0.24, 0.42)
    for y in (H * 0.20, H * 0.45, H * 0.68, H * 0.87):
        D.joint(D.y - y, 0.17, 0.24)
    _trappes(D, g, 10, 8, 2, L * 0.78, H * 0.6)
    D.eclairer(0.55, 0.7)
    D.user(g, 0.32, 0.4, 0.0, 1.0)
    D.peindre(np.abs(D.y - H * 0.775) - 0.9, (0.46, 0.13, 0.10), 0.75)
    _coulures(D, g + 5, 0.35)
    D.impact(L * 0.42, H * 0.30, 3, 0.45)
    D.impact(L * 0.47, H * 0.37, 4, 0.4)
    D.rayer(g, 10, 0.11, 8)
    return D.rendu()


def _numero(texte):
    def f(h, w, L, H, g):
        """Chiffres au pochoir, mangés par le soleil (image découpée, posée sur la tôle)."""
        c = P.texte(np.zeros((h, w), np.float32), texte, w / 2, h / 2, h * 0.72)
        m = c * P.lisse(0.34, 0.44, P.bruit(h, w, h / 3, g, 4) + 0.10)
        return P.plat(h, w, (0.60, 0.60, 0.565)) * (0.85 + 0.3 * P.bruit(h, w, h / 2, g + 1, 3))[..., None], m
    return f


def _cassure(h, w, L, H, g):
    """Tranche d'une aile arrachée : longerons, nervures, fils, tôle déchirée (bords découpés)."""
    D = Dessin(h, w, L, H, (0.045, 0.045, 0.048))
    for x in np.arange(2.0, L, 4.4):
        D.a = P.meler(D.a, (0.36, 0.35, 0.30), D.couv(np.abs(D.x - x - 0.4 * np.sin(D.y * 2)) - 0.42))
        D.bosse(np.abs(D.x - x) - 0.42, 0.5, 0.2)
    for y in (0.5, H - 0.5):
        D.a = P.meler(D.a, (0.42, 0.44, 0.43), D.couv(np.abs(D.y - y) - 0.45))
    D.eclairer(0.6, 0.8)
    r = np.random.default_rng(g)
    for i in range(9):
        x, c = r.random() * L, ((0.45, 0.08, 0.06), (0.50, 0.40, 0.10), (0.10, 0.11, 0.12))[i % 3]
        D.peindre(D.seg(x, H * 0.6, x + r.normal() * 3, -0.5) - 0.15, c)
    b = (P.bruit(h, w, D.k * 1.1, g + 2, 3) - 0.5) * 3.2
    D.trou(np.maximum(D.y - H * 0.80 - b * 0.7, 0) * -1 + 0.001 if False else (H * 0.86 + b * 0.35 - D.y) * -1)
    return D.rendu()


def _tuyere(h, w, L, H, g):
    """Volets de tuyère : lames de métal bleui par la chaleur."""
    D = Dessin(h, w, L, H, P.rampe(np.clip(P.bruit(h, w, w / 3, g, 4) * 0.5 + 0.55 * (np.mgrid[0:h, 0:w][1] / w), 0, 1),
                                   [(0, (0.17, 0.165, 0.16)), (0.5, (0.27, 0.235, 0.20)), (0.8, (0.20, 0.205, 0.26)), (1, (0.12, 0.11, 0.105))]))
    D.joint(D.y - 0.2, 0.35, 0.6)
    D.joint(D.y - H + 0.2, 0.35, 0.6)
    D.bosse(np.abs(D.y - H / 2) - 0.7, 0.4, 0.3)
    D.eclairer(0.7, 0.9)
    return salir(D.a, g + 1, 0.2)


def _verriere(h, w, L, H, g):
    """Verrière : grande bulle rayée, arceaux peints (u : longueur, v : tour)."""
    D = Dessin(h, w, L, H, soleil(h, w, GRIS_H, g))
    v = np.minimum(D.rect(1.0, 1.0, L * 0.70, H - 1.0, 0.7), D.rect(L * 0.75, 1.0, L - 1.0, H - 1.0, 0.7))
    D.bosse(v, -0.4, 0.2)
    D.eclairer()
    D.verre(v, g, (0.235, 0.285, 0.300), 1.5)
    D.fissures(v, L * 0.30, H * 0.62, g + 1, 11, 7.0)
    D.rayer(g, 26, 0.16, 6)
    return D.rendu()


def _glace(h, w, L, H, g):
    """Glace du pare-brise, sans cadre (les montants sont en relief)."""
    D = Dessin(h, w, L, H, (0.2, 0.24, 0.25))
    D.verre(D.rect(-1, -1, L + 1, H + 1), g, (0.235, 0.285, 0.300), 1.5)
    D.fissures(D.rect(-1, -1, L + 1, H + 1), L * 0.62, H * 0.55, g + 1, 9, 5.0)
    return D.a


def _dechirure(h, w, L, H, g):
    """Tôle arrachée : trou noir aux bords retroussés, lisses et couples visibles, fils."""
    D = Dessin(h, w, L, H, (0.030, 0.030, 0.033))
    for x in np.arange(1.8, L, 4.6):
        D.a = P.meler(D.a, (0.30, 0.31, 0.27), D.couv(np.abs(D.x - x) - 0.5))
        D.bosse(np.abs(D.x - x) - 0.5, 0.6, 0.25)
    for y in (H * 0.30, H * 0.70):
        D.a = P.meler(D.a, (0.26, 0.27, 0.235), D.couv(np.abs(D.y - y) - 0.35))
        D.bosse(np.abs(D.y - y) - 0.35, 0.5, 0.25)
    D.eclairer(0.6, 0.8)
    r = np.random.default_rng(g)
    for i in range(7):
        x, c = L * (0.15 + 0.7 * r.random()), ((0.42, 0.08, 0.06), (0.46, 0.37, 0.10), (0.12, 0.14, 0.17))[i % 3]
        D.peindre(D.seg(x, H * 0.85, x + r.normal() * 3, H * 0.15) - 0.13, c)
    b = (P.bruit(h, w, D.k * 1.7, g + 2, 4) - 0.5)
    d = np.hypot((D.x - L / 2) / (L / 2), (D.y - H / 2) / (H / 2)) - 0.80 + b * 0.85
    D.a = P.meler(D.a, (0.50, 0.51, 0.49), P.lisse(-0.20, -0.03, d) * 0.9)
    D.a = P.meler(D.a, (0.60, 0.61, 0.59), P.lisse(-0.06, 0.0, d))
    D.trou(-d * L / 2)
    return D.rendu()


def _bord_avion(h, w, L, H, g):
    """Planche de bord : écran rond, cadrans, voyants éteints."""
    D = Dessin(h, w, L, H, soleil(h, w, (0.105, 0.110, 0.108), g))
    for x, y, r in ((L * 0.5, H * 0.62, 1.7), (L * 0.22, H * 0.66, 1.05), (L * 0.78, H * 0.66, 1.05), (L * 0.18, H * 0.28, 0.9), (L * 0.36, H * 0.22, 0.75), (L * 0.64, H * 0.22, 0.75), (L * 0.82, H * 0.28, 0.9)):
        D.peindre(D.rond(x, y, r), (0.03, 0.045, 0.04) if r > 1.5 else (0.025, 0.025, 0.028))
        D.trait(D.rond(x, y, r), 0.16, (0.34, 0.34, 0.32))
        D.peindre(D.seg(x, y, x + r * 0.6, y + r * 0.35) - 0.06, (0.76, 0.75, 0.66))
    return D.a


def _siege(h, w, L, H, g):
    """Siège éjectable vu de face : coussins kaki, sangles, tête et poignée rayée."""
    D = Dessin(h, w, L, H, soleil(h, w, (0.12, 0.125, 0.12), g))
    for y0, y1 in ((0.6, H * 0.30), (H * 0.33, H * 0.74), (H * 0.79, H - 0.6)):
        d = D.rect(1.2, y0, L - 1.2, y1, 0.8)
        D.a = P.meler(D.a, np.asarray((0.235, 0.225, 0.150)) * (0.8 + 0.4 * P.bruit(h, w, w / 3, g + 3, 3))[..., None], D.couv(d))
        D.bosse(d, 0.6, 0.5)
    D.eclairer(0.6, 0.8)
    for x0, x1 in ((L * 0.28, L * 0.40), (L * 0.72, L * 0.60)):
        D.peindre(D.seg(x0, H * 0.74, x1, H * 0.30) - 0.42, (0.40, 0.375, 0.28))
    d = D.rect(L * 0.36, H * 0.27, L * 0.64, H * 0.335, 0.3)
    D.peindre(d, (0.55, 0.45, 0.10))
    D.peindre(np.maximum(d, np.abs(((D.x + D.y) % 1.3) - 0.65) - 0.30), (0.05, 0.05, 0.05))
    return salir(D.a, g, 0.2)


FUSELAGE = panneau("fuselage", 198, 40, 2.5, _fuselage, S=2)
AILE = panneau("aile", 52, 70, 2.5, _aile, S=2)
DERIVE = panneau("derive", 60, 40, 2.6, _derive, S=2)
GLACE = panneau("glace", 9, 10, 4, _glace)
DECHIRURE = panneau("dechirure", 20, 9, 4, _dechirure, troue=True)
NUM_07 = panneau("numero_07", 9, 7, 5, _numero("07"), troue=True)
NUM_214 = panneau("numero_214", 13, 6, 5, _numero("214"), troue=True)
CASSURE = panneau("cassure", 40, 6, 4, _cassure, troue=True)
TUYERE = panneau("tuyere", 9, 7, 4, _tuyere)
VERRIERE = panneau("verriere", 26, 22, 3.5, _verriere)
BORD_AVION = panneau("bord_avion", 13, 8, 5, _bord_avion)
SIEGE = panneau("siege_ejectable", 9, 19, 4, _siege)


# ==================================================================== avion de chasse
def _anneau(w, yb, yt):
    """Demi-profil du fuselage, du ventre au dos."""
    h = yt - yb
    return [(0, yb), (0.60 * w, yb + 0.07 * h), (w, yb + 0.36 * h), (0.95 * w, yb + 0.66 * h), (0.52 * w, yb + 0.93 * h), (0, yt)]


PANS = [((0, 1), (1, 2), (2, 3), (3, 4), (4, 5)), ((0, 2), (2, 3), (3, 4), (4, 5)), ((0, 2), (2, 3), (3, 5))]        # pans d'un flanc : de près, de loin, à l'horizon
CORPS = [(8, 1.0, 11.4, 13.0), (17, 4.6, 7.8, 17.0), (26, 7.0, 5.6, 19.6), (44, 9.8, 3.4, 23.0), (74, 12.0, 2.2, 26.4), (98, 13.6, 2.0, 27.6), (128, 13.8, 2.0, 27.4), (158, 12.8, 2.4, 26.4),
         (186, 10.8, 3.6, 24.8), (206, 9.4, 5.0, 23.2)]
FK = [0, 0.17, 0.40, 0.60, 0.84, 1.0]


def avion_chasse_abime(m):
    """Avion de chasse qui a glissé sur le ventre : une aile brisée dont le bout gît à côté, verrière relevée, dérive entière."""
    m.finition = dict(portee=14.0, dur=0.55, souder=True, regard=34.0)
    with m.t(72, 0.4, -1.5, rz=7.0, ry=3.5, rx=0.6, pivot=(0, 8, Z(120))):
        _chasseur(m)
    # le bout d'aile arraché, posé sur la tranche
    with m.t(112, 2.6, Z(112), ry=-24, rz=-5.5, rx=4):
        _bout_aile(m)
    _debris(m)


def _chasseur(m):
    def peau(k, h, a, b, s):
        (da, *A), (db, *B) = CORPS[a], CORPS[b]
        A, B = _anneau(*A), _anneau(*B)
        q = [(s * A[k][0], A[k][1], Z(da)), (s * B[k][0], B[k][1], Z(db)), (s * B[h][0], B[h][1], Z(db)), (s * A[h][0], A[h][1], Z(da))]
        uv = [FUSELAGE.abs((d - 8) / 198, 1 - v) for d, v in ((da, FK[k]), (db, FK[k]), (db, FK[h]), (da, FK[h]))]
        m.q(q if s > 0 else [q[1], q[0], q[3], q[2]], FUSELAGE, uv=uv if s > 0 else [uv[1], uv[0], uv[3], uv[2]])
    couples = [range(len(CORPS)), (0, 2, 3, 4, 6, 8, 9), (0, 2, 4, 7, 9)][m.niveau]
    for a, b in zip(couples, couples[1:]):
        for k, h in PANS[m.niveau]:
            for s in (1, -1):
                if m.niveau or not (k == 4 and a == 3):              # le poste de pilotage est ouvert
                    peau(k, h, a, b, s)
    m.tube([(0, 12.2, Z(9)), (0, 12.2, Z(1.2))], 0.42, GALVA, 4, teinte=(0.7, 0.7, 0.68), bouts=True)
    # poste de pilotage : cuve, planche de bord, siège
    A, B = _anneau(*CORPS[3][1:]), _anneau(*CORPS[4][1:])
    za, zb = Z(44), Z(74)
    pa, pb = A[4], B[4]
    f = 9.0
    for s in (1, -1):
        q = [(s * pa[0], f, za), (s * pb[0], f, zb), (s * pb[0], pb[1], zb), (s * pa[0], pa[1], za)]
        m.q([q[1], q[0], q[3], q[2]] if s > 0 else q, TOLE, (0.21, 0.23, 0.215), libre=True)
    m.q([(-pb[0], f, zb), (pb[0], f, zb), (pa[0], f, za), (-pa[0], f, za)], NOIR, libre=True)
    m.q([(-pb[0], f, zb), (pb[0], f, zb), (pb[0], pb[1], zb), (-pb[0], pb[1], zb)], TOLE, (0.20, 0.215, 0.205), libre=True)
    m.q([(-pb[0], pb[1], zb), (pb[0], pb[1], zb), (0, CORPS[4][3], zb), (0, CORPS[4][3], zb)], TOLE, (0.31, 0.34, 0.345), libre=True)
    # auvent et planche de bord
    zt = Z(52)
    yc = pa[1] + (pb[1] - pa[1]) * 8 / 30
    xc = pa[0] + (pb[0] - pa[0]) * 8 / 30
    m.q([(-pa[0], pa[1], za), (pa[0], pa[1], za), (0, CORPS[3][3], za), (0, CORPS[3][3], za)], NOIR)
    m.q([(-xc, yc, zt), (xc, yc, zt), (0, CORPS[3][3], za), (0, CORPS[3][3], za)], NOIR, (1.3, 1.3, 1.3))
    m.q([(-xc, yc, zt), (0, CORPS[3][3], za), (-pa[0], pa[1], za), (-pa[0], pa[1], za)], TOLE, (0.31, 0.34, 0.345))
    m.q([(xc, yc, zt), (pa[0], pa[1], za), (0, CORPS[3][3], za), (0, CORPS[3][3], za)], TOLE, (0.31, 0.34, 0.345))
    m.q([(xc, f + 3, zt - 0.2), (-xc, f + 3, zt - 0.2), (-xc, yc, zt - 0.2), (xc, yc, zt - 0.2)], BORD_AVION, libre=True)
    with m.t(0, f, Z(69.5), rx=-13):
        m.b(-4.4, 0, -1.6, 4.4, 18.6, 1.6, NOIR, teinte=(1.4, 1.45, 1.4), f=SIEGE, sauf="b", libre=True)
    m.b(-4.2, f + 3.0, Z(67), 4.2, f + 5.6, Z(58.5), TISSU, sauf="ba", teinte=(0.235, 0.225, 0.150), libre=True)
    # pare-brise : trois glaces, montants en relief
    b0, b1, zf, zr, t, zt2 = 22.9, 24.0, Z(40.5), Z(52.0), 31.0, Z(50.6)
    m.pan([(-3.9, b0, zf), (3.9, b0, zf), (3.0, t, zt2), (-3.0, t, zt2)], GLACE, (0, -4.5, 4.5, 1, b0, t), double=not m.niveau)
    for s in (1, -1):
        q = [(s * 3.9, b0, zf), (s * 6.4, b1, zr), (s * 3.0, t, zt2), (s * 3.0, t, zt2)]
        m.pan(q if s > 0 else [q[1], q[0], q[2], q[2]], GLACE, (2, zf, zr, 1, b0, t), double=not m.niveau)
        m.tube([(s * 3.9, b0 - 0.2, zf), (s * 3.0, t, zt2)], 0.45, TOLE, 3, teinte=(0.29, 0.32, 0.33))
    m.tube([(-6.5, b1 - 0.4, zr), (-3.0, t + 0.1, zt2), (3.0, t + 0.1, zt2), (6.5, b1 - 0.4, zr)], 0.5, TOLE, 4, teinte=(0.29, 0.32, 0.33))
    # verrière relevée, articulée derrière
    prof = [(-6.4, 0), (-5.4, 4.6), (-2.3, 7.4), (2.3, 7.4), (5.4, 4.6), (6.4, 0)]
    prof = prof if not m.niveau else [prof[0], prof[2], prof[3], prof[5]]
    n = len(prof) - 1
    with m.t(0, 24.9, Z(74), rx=-33):
        l = 21.6
        for i in range(n):
            (xa, ya), (xb, yb) = prof[i], prof[i + 1]
            q = [(xa, ya, 0), (xa * 0.94, ya * 0.92, l), (xb * 0.94, yb * 0.92, l), (xb, yb, 0)]
            uv = [VERRIERE.abs(u, 1 - v) for u, v in ((1, i / n), (0, i / n), (0, (i + 1) / n), (1, (i + 1) / n))]
            m.q(q, VERRIERE, uv=uv)
            m.q([(x * 0.93, y - 0.45, z) for x, y, z in (q[1], q[0], q[3], q[2])], VERRIERE, (0.62, 0.64, 0.62), uv=[uv[1], uv[0], uv[3], uv[2]], libre=not m.niveau)
        m.q([(6.4, 0, 0), (-6.4, 0, 0), (-5.4, 4.6, 0), (5.4, 4.6, 0)], TOLE, (0.31, 0.34, 0.345))
        m.q([(5.4, 4.6, 0), (-5.4, 4.6, 0), (-2.3, 7.4, 0), (2.3, 7.4, 0)], TOLE, (0.31, 0.34, 0.345))
    # entrées d'air de chaque côté
    for s in (1, -1):
        X = lambda v: s * v
        o = lambda q: q if s > 0 else [q[1], q[0], q[3], q[2]]
        a, b = Z(76), Z(108)
        gu = lambda d: (d - 8) / 198
        m.q(o([(X(11.0), 8.6, a), (X(17.2), 9.6, a - 1.5), (X(17.0), 20.6, a - 1.5), (X(11.0), 22.6, a)]), NOIR, (0.5, 0.5, 0.5))
        uv = lambda *p: [FUSELAGE.abs(gu(d), 1 - v) for d, v in p]
        q = [(X(17.2), 9.6, a - 1.5), (X(13.8), 9.6, b), (X(13.6), 19.8, b), (X(17.0), 20.6, a - 1.5)]
        u4 = uv((76, 0.36), (108, 0.36), (108, 0.66), (76, 0.66))
        m.q(o(q), FUSELAGE, uv=u4 if s > 0 else [u4[1], u4[0], u4[3], u4[2]])
        q = [(X(17.0), 20.6, a - 1.5), (X(13.6), 19.8, b), (X(9.0), 24.6, b), (X(11.0), 22.6, a)]
        u4 = uv((76, 0.66), (108, 0.66), (108, 0.80), (76, 0.80))
        m.q(o(q), FUSELAGE, uv=u4 if s > 0 else [u4[1], u4[0], u4[3], u4[2]])
        q = [(X(11.0), 8.6, a), (X(11.0), 8.0, b), (X(13.8), 9.6, b), (X(17.2), 9.6, a - 1.5)]
        m.q(o(q), TOLE, (0.50, 0.52, 0.515))
        q = [(X(17.2), 9.6, a - 1.5), (X(17.6), 9.4, a - 0.2), (X(17.4), 20.8, a - 0.2), (X(17.0), 20.6, a - 1.5)]
        m.q(o([q[1], q[0], q[3], q[2]]), TOLE, (0.55, 0.57, 0.565))
    _aile_chasseur(m, -1, 65.0)
    _aile_chasseur(m, 1, 33.0)
    # tuyère : volets, intérieur calciné
    N = (10, 6, 5)[m.niveau]
    c = lambda d, r: [(r * math.cos(2 * math.pi * (i + 0.5) / N), 14.1 + r * 0.98 * math.sin(2 * math.pi * (i + 0.5) / N), Z(d)) for i in range(N)]
    a, b, e = c(204.5, 9.6), c(214.5, 7.9), c(200, 6.6)
    for i in range(N):
        j = (i + 1) % N
        m.q([a[i], b[i], b[j], a[j]][::-1], TUYERE, uv=[TUYERE.abs(*p) for p in ((0, 0), (1, 0), (1, 1), (0, 1))])
        m.q([b[i], e[i], e[j], b[j]][::-1], TUYERE, (0.34, 0.33, 0.33), uv=[TUYERE.abs(*p) for p in ((0, 0), (1, 0), (1, 1), (0, 1))], libre=True)
    m.disque(e[::-1], NOIR, (0.7, 0.65, 0.6), libre=True)
    # fond du fuselage autour de la tuyère
    F = _anneau(*CORPS[-1][1:])
    F = [(x, y, Z(206)) for x, y in F] + [(-x, y, Z(206)) for x, y in F[-2:0:-1]]
    if m.niveau:
        m.disque([(-x, y, z) for x, y, z in b], NOIR, (0.7, 0.65, 0.6))
    for i in range(4):
        q = [F[i], F[i + 1], F[(9 - i) % 10], F[(10 - i) % 10]] if i else [F[0], F[1], F[9], F[9]]
        k = _sens(q, (0, 0, -1)) if i else ((1, 0, 2, 2))
        m.q([q[j] for j in k], TOLE, (0.17, 0.165, 0.16))
    m.q([F[4], F[5], F[6], F[6]] if _sens([F[4], F[5], F[6], F[6]], (0, 0, -1))[0] == 0 else [F[5], F[4], F[6], F[6]], TOLE, (0.17, 0.165, 0.16))
    # tôle arrachée sur le flanc, côté de l'aile brisée ; un panneau plié pend
    m.q([(13.95, 12.6, Z(114)), (13.75, 12.6, Z(134)), (13.35, 20.6, Z(134)), (13.55, 20.6, Z(114))], DECHIRURE, uv=[DECHIRURE.abs(*p) for p in ((0, 1), (1, 1), (1, 0), (0, 0))])
    q = [(14.2, 11.4, Z(118)), (18.6, 9.6, Z(119.5)), (18.2, 9.9, Z(127)), (14.1, 11.6, Z(128))]
    if not m.niveau:
        m.q([q[i] for i in _sens(q, (0, 1, 0))], TOLE_USEE, (0.40, 0.42, 0.41), double=True)
    # dérive
    pr = [(150, 25.6), (204, 22.6), (208.5, 61.0), (191, 61.0)]
    for s in (1, -1):
        e0, e1 = 1.35, 0.55
        q = [(s * (0.2 if i in (0, 3) else e0 if i == 1 else e1), y, Z(d)) for i, (d, y) in enumerate(pr)]
        q[1], q[2] = (s * 0.35, pr[1][1], Z(pr[1][0])), (s * 0.25, pr[2][1], Z(pr[2][0]))
        mi = [(s * e0, 24.4, Z(174)), (s * e1, 61.0, Z(199))]
        ax = (2, Z(150), Z(210), 1, 22.0, 62.0)
        for f4 in ([q[0], mi[0], mi[1], q[3]], [mi[0], q[1], q[2], mi[1]]):
            m.pan(f4 if s > 0 else [f4[1], f4[0], f4[3], f4[2]], DERIVE, ax)
    m.q([(-0.55, 61.02, Z(199)), (0.55, 61.02, Z(199)), (0.2, 61.02, Z(191)), (-0.2, 61.02, Z(191))], TOLE, (0.16, 0.17, 0.165))
    m.q([(-0.25, 61.02, Z(208.5)), (0.25, 61.02, Z(208.5)), (0.55, 61.02, Z(199)), (-0.55, 61.02, Z(199))], TOLE, (0.16, 0.17, 0.165))
    # chiffres, dans le bon sens des deux côtés
    for s in (1, -1):
        for img, d0, d1, y0, y1, e0, e1 in ((NUM_07, 187, 197.5, 35.5, 43.5, 1.22, 1.05), (NUM_214, 116, 131, 13.0, 19.0, 14.05, 13.75)):
            if img is NUM_214 and s > 0:
                continue                                             # de ce côté, la tôle est arrachée
            q = [(s * e0, y0, Z(d0)), (s * (e0 if img is NUM_07 else 14.0), y0, Z(d1)), (s * (e1 if img is NUM_07 else e1), y1, Z(d1)), (s * e1, y1, Z(d0))]
            uv = [img.abs(*p) for p in ((0, 1), (1, 1), (1, 0), (0, 0))]
            m.q(q if s > 0 else [q[1], q[0], q[3], q[2]], img, uv=uv)
    # empennage : l'un droit, l'autre tordu
    for s, rz in ((1, 4), (-1, 17)):
        with m.t(s * 9.0, 13.6, 0, rz=s * rz):
            for face in (1, -1):
                P4 = [(0, 1.1, 182), (0, 1.1, 208), (25.5, 0.45, 215), (25.5, 0.45, 203)]
                q = [(s * x, y * face, Z(d)) for x, y, d in P4]
                w = [AILE.abs(0.02 + x / 52, 0.30 + (d - 182) / 70) for x, _, d in P4]
                k = _sens(q, (0, face, 0))
                m.q([q[i] for i in k], AILE, None if face > 0 else (0.9, 0.9, 0.9), uv=[w[i] for i in k])
            q = [(0, -1.1, Z(182)), (s * 25.5, -0.45, Z(203)), (s * 25.5, 0.45, Z(203)), (0, 1.1, Z(182))]
            m.q([q[i] for i in _sens(q, (s * 0.6, 0, 1))], TOLE, (0.44, 0.46, 0.455))
            q = [(0, -1.1, Z(208)), (s * 25.5, -0.45, Z(215)), (s * 25.5, 0.45, Z(215)), (0, 1.1, Z(208))]
            m.q([q[i] for i in _sens(q, (0, 0, -1))], TOLE, (0.36, 0.38, 0.375))
            q = [(s * 25.5, -0.45, Z(203)), (s * 25.5, -0.45, Z(215)), (s * 25.5, 0.45, Z(215)), (s * 25.5, 0.45, Z(203))]
            m.q([q[i] for i in _sens(q, (s, 0, 0))], TOLE, (0.44, 0.46, 0.455))
    # antennes de dos
    for d, l in ((104, 5.0), (136, 3.4)) if not m.niveau else ():
        for s in (1, -1):
            q = [(s * 0.3, 27.0, Z(d)), (s * 0.3, 27.0, Z(d + l)), (s * 0.15, 27.0 + l, Z(d + l + 1.2)), (s * 0.15, 27.0 + l, Z(d + l * 0.75))]
            m.q([q[i] for i in _sens(q, (s, 0, 0))], TOLE, (0.17, 0.18, 0.175))
    # collisions
    m.solide(-9, 0, Z(44), 9, 21, Z(16))
    m.solide(-12, 0, Z(76), 12, 24, Z(44))
    m.solide(-14, 0, Z(160), 14, 27, Z(76))
    m.solide(-11, 0, Z(213), 11, 24, Z(160))
    m.solide(-2.2, 24, Z(208), 2.2, 40, Z(168))
    m.solide(-2.2, 40, Z(208), 2.2, 61, Z(184))


def _plan_aile(x):
    """Bord d'attaque et bord de fuite (d) à la distance x de l'axe."""
    t = (x - 12.5) / 52.5
    return 92 + 46 * t, 160 - 3 * t, 2.1 - 1.5 * t


def _aile_chasseur(m, s, bout):
    """Une aile, de l'emplanture à x = bout : profil en losange (deux pans dessus, deux dessous)."""
    casse = bout < 60
    xs = [12.5, 38.75, 65.0] if not casse else [12.5, bout]
    uv = lambda x, d: AILE.abs((x - 12.5) / 52.5, (d - 92) / 68)
    y0 = 12.4
    for xa, xb in zip(xs, xs[1:]):
        (aa, fa, ea), (ab, fb, eb) = _plan_aile(xa), _plan_aile(xb)
        if casse:                                                    # cassure en biais
            fb += 0
        for face in (1, -1):
            for t0, t1, h0, h1 in ((0, 0.34, 0.0, 1.0), (0.34, 1.0, 1.0, 0.12)):
                g = lambda a, f, t: a + (f - a) * t
                xb0, xb1 = (xb + (0 if not casse else (7.5 if t0 == 0 else 3.2))), (xb + (0 if not casse else (3.2 if t0 == 0 else -5.0)))
                p = [(xa, h0 * ea, g(aa, fa, t0)), (xa, h1 * ea, g(aa, fa, t1)), (xb1, h1 * eb, g(ab, fb, t1)), (xb0, h0 * eb, g(ab, fb, t0))]
                q = [(s * x, y0 + face * max(e, 0.12), Z(d)) for x, e, d in p]
                k = _sens(q, (0, face, 0))
                w = [uv(x, d) for x, _, d in p]
                m.q([q[i] for i in k], AILE, None if face > 0 else (1.15, 1.15, 1.13), uv=[w[i] for i in k])
    (a0, f0, e0), (a1, f1, e1) = _plan_aile(xs[0]), _plan_aile(xs[-1])
    if casse:
        l = [(bout + 7.5, a1), (bout + 3.2, a1 + (f1 - a1) * 0.34), (bout - 5.0, f1)]
        for (xa, da), (xb, db), u0, u1 in ((l[0], l[1], 0, 0.34), (l[1], l[2], 0.34, 1)):
            q = [(s * xa, y0 - e1 - 0.3, Z(da)), (s * xb, y0 - e1 - 0.3, Z(db)), (s * xb, y0 + e1 + 0.6, Z(db)), (s * xa, y0 + e1 + 0.6, Z(da))]
            k = _sens(q, (s, 0, 0))
            w = [CASSURE.abs(u0, 1), CASSURE.abs(u1, 1), CASSURE.abs(u1, 0), CASSURE.abs(u0, 0)]
            m.q([q[i] for i in k], CASSURE, uv=[w[i] for i in k])
        for d, x, l1 in ((a1 + 16, bout + 2.0, 7.0), (a1 + 30, bout - 2.0, 5.0)):                # longerons à nu
            m.tube([(s * (x - 1), y0, Z(d)), (s * (x + l1 * 0.6), y0 + 0.3, Z(d + 0.5)), (s * (x + l1), y0 - 1.6, Z(d + 1.2))], 0.55, GALVA, 4, teinte=(0.62, 0.60, 0.56))
    else:
        q = [(s * 65, y0 - 0.3, Z(a1)), (s * 65, y0 - 0.3, Z(f1)), (s * 65, y0 + 0.3, Z(f1)), (s * 65, y0 + 0.3, Z(a1))]
        m.tube([(s * 65.2, y0, Z(130)), (s * 65.2, y0, Z(163))], 0.8, GALVA, 4, teinte=(0.55, 0.56, 0.55), bouts=True)      # rail de missile
        with m.t(s * 40, y0 - 2.6, 0):                               # pylône
            m.b(-0.6, -2.2, Z(150), 0.6, 1.8, Z(128), TOLE, sauf="h", teinte=(0.42, 0.44, 0.435))
    # le flanc de l'aile est solide : un joueur peut y monter et s'abriter derrière
    m.solide(*sorted((s * 12, s * 30))[:1], y0 - 2.6, Z(160), sorted((s * 12, s * 30))[1], y0 + 2.2, Z(100))
    if not casse:
        m.solide(-48, y0 - 2.6, Z(159), -30, y0 + 2.0, Z(116))
        m.solide(-65, y0 - 2.6, Z(158), -48, y0 + 1.6, Z(130))


def _debris(m):
    """Autour : réservoir largué, deux tôles pliées, une trappe."""
    with m.t(24, 5.0, Z(83), ry=78, rz=6):
        N, P5 = 7, [(-19, 0.6), (-13, 3.4), (4, 4.3), (15, 2.6), (19.5, 0.4)]
        if m.niveau:
            N, P5 = 5, [P5[0], P5[1], P5[3]] if m.niveau == 1 else [(-19, 1.0), (15, 3.4)]
        c = lambda x, r: [(x, r * math.sin(2 * math.pi * i / N), r * math.cos(2 * math.pi * i / N)) for i in range(N)]
        for (xa, ra), (xb, rb) in zip(P5, P5[1:]):
            A, B = c(xa, ra), c(xb, rb)
            for i in range(N):
                j = (i + 1) % N
                q = [A[i], B[i], B[j], A[j]]
                k = _sens(q, np.mean(np.array(q), 0) * (0, 1, 1) + (0, 1e-6, 0))
                m.q([q[t] for t in k], TOLE_USEE if xa == 4 else TOLE, (0.52, 0.54, 0.53) if xa != -19 or m.niveau == 2 else (0.44, 0.13, 0.10))
        for a in (45, 135):
            t = math.radians(a)
            q = [(12, 2.0 * math.sin(t), 2.0 * math.cos(t)), (18.6, 0.6 * math.sin(t), 0.6 * math.cos(t)), (20.4, 6.0 * math.sin(t), 6.0 * math.cos(t)), (16.4, 6.0 * math.sin(t), 6.0 * math.cos(t))]
            m.q(q, TOLE, (0.44, 0.46, 0.45), double=True)
        m.solide(-18, -4.2, -4, 18, 4.2, 4)
    for x, d, ry, l, p, rz in ((117, 99, 20, 9, 6, 7), (100, 141, -35, 7, 8, -5), (30, 171, 50, 8, 5, 6)) if not m.niveau else ():
        with m.t(x, 0.5, Z(d), ry=ry, rz=rz):
            m.q([(0, 0, p), (l, 0, p), (l, 0, 0), (0, 0, 0)], TOLE_USEE, (0.47, 0.49, 0.48))
            m.q([(l, 0, p), (l + 3.5, 2.8, p), (l + 3.5, 2.8, 0), (l, 0, 0)], TOLE, (0.40, 0.42, 0.41), double=True)


def _bout_aile(m):
    """Moitié extérieure de l'aile brisée, au sol, l'arrière un peu enfoncé."""
    uv = lambda x, d: AILE.abs((x - 12.5) / 52.5, (d - 92) / 68)
    for face in (1, -1):
        for t0, t1, h0, h1, x0a, x0b in ((0, 0.34, 0.0, 1.0, 44.0, 40.5), (0.34, 1.0, 1.0, 0.12, 40.5, 33.0)):
            p = []
            for x, t, h in ((x0a, t0, h0), (x0b, t1, h1), (65.0, t1, h1), (65.0, t0, h0)):
                a, f, e = _plan_aile(x)
                p.append((x, h * e, a + (f - a) * t))
            q = [(x - 50, face * max(e, 0.12), Z(d - 112)) for x, e, d in p]
            k = _sens(q, (0, face, 0))
            w = [uv(x, d) for x, _, d in p]
            m.q([q[i] for i in k], AILE, None if face > 0 else (1.1, 1.1, 1.08), uv=[w[i] for i in k])
    a, f, e = _plan_aile(38.0)
    l = [(44.0, _plan_aile(44.0)[0]), (40.5, a + (f - a) * 0.34 + 1.4), (33.0, _plan_aile(33.0)[1])]
    for (xa, da), (xb, db), u0, u1 in ((l[0], l[1], 1, 0.66), (l[1], l[2], 0.66, 0)):
        q = [(xa - 50, -1.7, Z(da - 112)), (xb - 50, -1.7, Z(db - 112)), (xb - 50, 1.7, Z(db - 112)), (xa - 50, 1.7, Z(da - 112))]
        k = _sens(q, (-1, 0, 0))
        w = [CASSURE.abs(u0, 1), CASSURE.abs(u1, 1), CASSURE.abs(u1, 0), CASSURE.abs(u0, 0)]
        m.q([q[i] for i in k], CASSURE, uv=[w[i] for i in k])
    m.solide(-14, -2.6, Z(48), 14, 2.4, Z(18))


# ==================================================================== hélicoptère : images
OLIVE = (0.300, 0.314, 0.232)


def _tole_verte(h, w, L, H, g):
    """Tôle d'hélicoptère : panneaux rivetés, huile, poussière (dessus, ventre, capots)."""
    D = Dessin(h, w, L, H, soleil(h, w, OLIVE, g, 0.45))
    for x in (L * 0.25, L * 0.62):
        D.joint(D.x - x, 0.18, 0.26)
        for i in range(12):
            D.rivet(x + 0.7, (i + 0.5) * H / 12, 0.16)
    for y in (H * 0.33, H * 0.71):
        D.joint(D.y - y, 0.18, 0.26)
        for i in range(12):
            D.rivet((i + 0.5) * L / 12, y + 0.7, 0.16)
    _trappes(D, g, 5, 1, 1, L - 1, H - 1)
    D.eclairer(0.55, 0.7)
    D.user(g, 0.34, 0.3, 0.0, 1.0)
    D.a = P.meler(D.a, (0.06, 0.06, 0.055), P.lisse(0.60, 0.85, P.bruit(h, w, D.k * 5, g + 5, 4)) * 0.40)
    D.a = P.meler(D.a, np.asarray(POUSSIERE, np.float32) * 0.8, P.lisse(0.48, 0.95, P.bruit(h, w, D.k * 9, g + 6, 4)) * 0.40)
    D.rayer(g, 14, 0.10, 8)
    return D.rendu()


def _flanc_helico(h, w, L, H, g):
    """Flanc : porte du pilote et sa vitre, grande porte coulissante ouverte (vrai trou), hublot. u : du nez (gauche) vers l'arrière."""
    D = Dessin(h, w, L, H, soleil(h, w, OLIVE, g, 0.40))
    porte = D.poly((20, 5.5), (37, 5.5), (37, 32), (28.0, 32), (20, 20))
    vit = D.poly((22.5, 18.5), (35.2, 18.5), (35.2, 30.2), (28.9, 30.2), (22.5, 20.6))
    grand = D.rect(41, 7.2, 68, 31, 1.4)
    D.joint(porte, 0.24, 0.40)
    D.bosse(vit - 0.45, 0.22, 0.22)
    D.bosse(vit, -0.45, 0.18)
    D.bosse(grand - 0.7, 0.35, 0.3)
    D.bosse(D.rect(32.0, 14.6, 35.6, 15.8, 0.4), -0.5, 0.25)
    D.joint(np.maximum(np.abs(D.y - 33.4), 40 - D.x), 0.35, 0.5)      # rail de la porte
    for x in (18.5, 39.0, 70.5, 78.0):
        D.joint(D.x - x, 0.18, 0.26)
        for i in range(12):
            D.rivet(x + 0.7, (i + 0.5) * H / 12, 0.16)
    _trappes(D, g, 6, 71, 3, L - 2, H - 3)
    _trappes(D, g + 1, 3, 2, 2, 17, 13)
    D.eclairer(0.55, 0.75)
    D.user(g, 0.42, 0.6, 0.65)
    D.verre(vit, g + 3, (0.20, 0.235, 0.24), 1.3)
    D.fissures(vit, 30.0, 24.5, g + 4, 11, 6.0)
    D.trait(np.maximum(np.abs(D.x - 74.5) - 1.6, np.abs(D.y - 19) - 7.0), 0.30, (0.55, 0.46, 0.12), 0.6)
    D.a = P.meler(D.a, (0.05, 0.05, 0.047), P.lisse(0.0, 1.0, (D.x - 62) / 24 + (P.bruit(h, w, D.k * 6, g + 7, 4) - 0.5)) * P.lisse(14, 34, D.y) * 0.60)
    for x, y, q in ((16.0, 12.5, 1), (24.6, 11.0, 2), (27.4, 9.2, 3), (72.5, 25.0, 4), (76.6, 11.0, 5), (79.0, 13.6, 6)):
        D.impact(x, y, q, 0.46)
    D.rayer(g, 18, 0.11, 10)
    D.trou(grand)
    return D.rendu()


def _verriere_helico(h, w, L, H, g):
    """Bulle du poste de pilotage, vue de face : deux grandes glaces, montant central ; à gauche brisée, à droite étoilée."""
    D = Dessin(h, w, L, H, soleil(h, w, OLIVE, g, 0.40))
    a, b = D.rect(1.3, 1.0, L / 2 - 0.7, H - 1.0, 1.0), D.rect(L / 2 + 0.7, 1.0, L - 1.3, H - 1.0, 1.0)
    D.bosse(np.minimum(a, b), -0.45, 0.2)
    D.eclairer()
    D.user(g, 0.45, 0.2, 0.2)
    D.verre(b, g + 2, (0.20, 0.235, 0.24), 1.4)
    D.fissures(b, L * 0.73, H * 0.56, g + 3, 15, 10.0, 0.6)
    D.eclats(a, g + 5, 1.3)
    return D.rendu()


def _queue_helico(h, w, L, H, g):
    """Poutre de queue : panneaux, bande jaune passée, suie près de la cassure (à gauche)."""
    D = Dessin(h, w, L, H, soleil(h, w, OLIVE, g, 0.40))
    for x in np.arange(9, L, 11.5):
        D.joint(D.x - x, 0.18, 0.26)
        for i in range(7):
            D.rivet(x + 0.7, (i + 0.5) * H / 7, 0.16)
    D.joint(D.y - H * 0.62, 0.16, 0.22)
    D.eclairer(0.55, 0.7)
    D.peindre(np.abs(D.x - L * 0.70) - 2.6, (0.50, 0.42, 0.13), 0.75)
    D.user(g, 0.40, 0.4, 0.3)
    D.a = P.meler(D.a, (0.045, 0.043, 0.040), P.lisse(22, 0, D.x + (P.bruit(h, w, D.k * 5, g + 7, 4) - 0.5) * 16) * 0.7)
    D.impact(L * 0.44, H * 0.5, 2, 0.45)
    D.impact(L * 0.47, H * 0.64, 3, 0.4)
    D.rayer(g, 12, 0.11, 9)
    return D.rendu()


def _pale(h, w, L, H, g):
    """Pale : gris sombre, bord d'attaque usé jusqu'au métal, bout jaune passé (à droite), fibres apparentes au pli."""
    D = Dessin(h, w, L, H, soleil(h, w, (0.150, 0.155, 0.150), g, 0.3))
    D.a = P.meler(D.a, (0.42, 0.42, 0.40), D.couv(D.y - 0.75) * P.lisse(0.35, 0.6, P.bruit(h, w, D.k * 3, g, 3)))
    D.peindre(L - 4.2 - D.x, (0.52, 0.43, 0.12), 0.85)
    D.joint(D.y - H * 0.55, 0.14, 0.2)
    D.eclairer(0.5, 0.6)
    D.user(g, 0.3, 0.0, 0.0)
    return D.rendu()


TOLE_VERTE = panneau("tole_verte", 40, 40, 2.5, _tole_verte)
FLANC_HELICO = panneau("flanc_helico", 86, 36, 3, _flanc_helico, S=2, troue=True)
VERRIERE_HELICO = panneau("verriere_helico", 30, 24, 4, _verriere_helico, troue=True)
QUEUE_HELICO = panneau("queue_helico", 70, 14, 3, _queue_helico)
PALE = panneau("pale", 50, 5.4, 3, _pale)


# ==================================================================== hélicoptère : formes
def _boite_ronde(w, yb, yt):
    """Demi-profil d'une cabine : ventre plat, flanc droit, toit aux coins coupés."""
    h = yt - yb
    return [(0, yb), (0.74 * w, yb), (w, yb + 0.20 * h), (w, yb + 0.82 * h), (0.70 * w, yt), (0, yt)]


HELI = [(6, 4.0, 9.0, 14.5), (13, 11.5, 4.0, 20.0), (26, 16.0, 2.0, 21.5), (36, 17.0, 2.0, 37.0), (78, 17.0, 2.0, 37.0), (92, 12.0, 8.0, 35.0), (102, 6.8, 17.0, 31.5)]


def helicoptere_ecrase(m):
    """Hélicoptère de transport écrasé : cabine ouverte des deux côtés, patins tordus, pales pliées, queue arrachée."""
    m.finition = dict(portee=14.0, dur=0.55, souder=True, regard=34.0)
    with m.t(56, 0.4, -2.0, rz=-6.0, rx=2.2, ry=-3.0, pivot=(0, 2, Z(60))):
        _cabine(m)
        _rotor(m)
    with m.t(51.5, 0.4, Z(103), ry=-9, rz=7, rx=-1.2):
        _queue(m)
    # pale tombée, porte arrachée, débris
    with m.t(91, 0.5, Z(66), ry=-62, rz=2):
        m.b(-13, 0, -2.7, 13, 0.8, 2.7, PALE, sauf="b", h=None)
        m.pan([(-13, 0.8, 2.7), (13, 0.8, 2.7), (13, 0.8, -2.7), (-13, 0.8, -2.7)], PALE, (0, -24, 14, 2, 2.7, -2.7))
    with m.t(15, 0.4, Z(63), ry=33, rz=-3):
        m.pan([(-9, 1.4, 11), (9, 1.4, 11), (9, 1.4, -11), (-9, 1.4, -11)], TOLE_VERTE, (0, -20, 20, 2, 20, -20), double=True)
        m.q([(-9, 0, 11), (9, 0, 11), (9, 1.4, 11), (-9, 1.4, 11)], TOLE, (0.24, 0.255, 0.19))
        m.q([(-5.5, 1.5, 3), (5.5, 1.5, 3), (5.5, 1.5, -7.5), (-5.5, 1.5, -7.5)], GLACE)


def _cabine(m, pose=False):
    """pose : l'appareil est entier, posé sur ses patins."""
    def seg(a, b, k, s, img, uvf, teinte=None, dedans=False, libre=False, h=None):
        (da, *A), (db, *B) = HELI[a], HELI[b]
        A, B = _boite_ronde(*A), _boite_ronde(*B)
        h = k + 1 if h is None else h
        P4 = [(A[k], da), (B[k], db), (B[h], db), (A[h], da)]
        q, uv = [(s * x, y, Z(d)) for (x, y), d in P4], [uvf(x, y, d) for (x, y), d in P4]
        if (s > 0) == dedans:
            q, uv = [q[1], q[0], q[3], q[2]], [uv[1], uv[0], uv[3], uv[2]]
        m.q(q, img, teinte, uv=uv, libre=libre)
    flanc = lambda x, y, d: FLANC_HELICO.abs((d - 6) / 86, 1 - (y - 2) / 36)
    plat = lambda x, y, d: TOLE_VERTE.abs((d % 40.01) / 40 if d < 78 else (d - 62) / 40, abs(x) / 20)
    for a in range(len(HELI) - 1):
        for k, h in PANS[0] if not m.niveau else ((1, 2), (2, 3), (3, 4), (4, 5)) if m.niveau == 1 else ((1, 3), (3, 5)):
            for s in (1, -1):
                if a == 2 and k in (3, 4):
                    continue                                         # la bulle, plus bas
                if k in (1, 2, 3) and a < 5 and h < 5:
                    seg(a, a + 1, k, s, FLANC_HELICO, flanc, h=h)
                else:
                    seg(a, a + 1, k, s, TOLE_VERTE, plat, h=h)
    for a in range(len(HELI) - 1) if m.niveau else ():                # de loin, le ventre d'une seule pièce
        (da, *A), (db, *B) = HELI[a], HELI[a + 1]
        A, B = _boite_ronde(*A)[1], _boite_ronde(*B)[1]
        q = [(-A[0], A[1], Z(da)), (A[0], A[1], Z(da)), (B[0], B[1], Z(db)), (-B[0], B[1], Z(db))]
        k = _sens(q, (0, -1, 0))
        m.q([q[i] for i in k], TOLE_VERTE, (0.8, 0.8, 0.8), uv=[plat(q[i][0], 0, 16 - q[i][2]) for i in k])
    if m.niveau:                                                     # de loin : la cabine vide est un fond sombre
        for s in (1, -1):
            q = [(s * 14.5, 5, Z(44)), (s * 14.5, 5, Z(76)), (s * 14.5, 34, Z(76)), (s * 14.5, 34, Z(44))]
            m.q([q[i] for i in _sens(q, (s, 0, 0))], TISSU, (0.15, 0.13, 0.10))
    N0 = _boite_ronde(*HELI[0][1:])                                    # bout du nez
    if m.niveau < 2:
        m.disque([(x, y, Z(6)) for x, y in N0 + [(-x, y) for x, y in N0[-2:0:-1]]], TOLE_VERTE)
    else:
        m.q([(-N0[2][0], N0[0][1], Z(6)), (N0[2][0], N0[0][1], Z(6)), (N0[4][0], N0[4][1], Z(6)), (-N0[4][0], N0[4][1], Z(6))], TOLE_VERTE, garde=True)
    # bulle : deux glaces de face, deux coins
    (d0, *A), (d1, *B) = HELI[2], HELI[3]
    A, B = _boite_ronde(*A), _boite_ronde(*B)
    ax = (0, -15, 15, 1, 20.5, 37.5)
    m.pan([(-A[3][0], A[3][1], Z(d0)), (A[3][0], A[3][1], Z(d0)), (B[4][0], B[4][1], Z(d1)), (-B[4][0], B[4][1], Z(d1))], VERRIERE_HELICO, (0, -14.0, 14.0, 1, 18.0, 37.6))
    m.q([(-A[3][0], A[3][1], Z(d0)), (-A[4][0], A[4][1], Z(d0)), (A[4][0], A[4][1], Z(d0)), (A[3][0], A[3][1], Z(d0))], NOIR, (1.5, 1.5, 1.5))
    for s in (1, -1):
        q = [(s * A[3][0], A[3][1], Z(d0)), (s * B[3][0], B[3][1], Z(d1)), (s * B[4][0], B[4][1], Z(d1)), (s * B[4][0], B[4][1], Z(d1))]
        m.q([q[i] for i in ((0, 1, 2, 2) if s > 0 else (1, 0, 2, 2))], GLACE)
    # dedans : plancher, plafond, cloison, parois
    sombre = (0.50, 0.50, 0.47)
    for s in (1, -1):
        for k in (1, 2, 3):
            seg(3, 4, k, s, FLANC_HELICO, flanc, sombre, True, True)
    m.pan([(-16.6, 7.4, Z(28)), (16.6, 7.4, Z(28)), (16.6, 7.4, Z(86)), (-16.6, 7.4, Z(86))], TOLE_VERTE, (0, -20, 20, 2, Z(86), Z(46)), teinte=(0.62, 0.60, 0.56), libre=True)
    m.q([(-13.4, 34.6, Z(80)), (13.4, 34.6, Z(80)), (13.4, 34.6, Z(36.5)), (-13.4, 34.6, Z(36.5))], TISSU, (0.20, 0.205, 0.16), libre=True)
    m.q([(-16.6, 7.4, Z(77.6)), (16.6, 7.4, Z(77.6)), (16.6, 36, Z(77.6)), (-16.6, 36, Z(77.6))], TISSU, (0.255, 0.265, 0.20), libre=True)
    for x in (-8.2, 8.2):                                            # sièges des pilotes, l'un de travers
        with m.t(x, 7.4, Z(41), ry=0 if x < 0 else 14, rz=0 if x < 0 else -6):
            m.b(-4.6, 0, -2.2, 4.6, 19, 0.6, NOIR, teinte=(1.35, 1.4, 1.3), f=SIEGE, sauf="b", libre=True)
            m.b(-4.4, 2.0, 0.6, 4.4, 5.6, 8.0, TISSU, sauf="ba", teinte=(0.235, 0.225, 0.150), libre=True)
    m.b(-16, 14.5, Z(76.5), 16, 16.4, Z(69.5), TISSU, sauf="ab", teinte=(0.34, 0.13, 0.095), libre=True)                 # banquette de toile
    m.q([(-16, 16.4, Z(76)), (16, 16.4, Z(76)), (16, 27.5, Z(77)), (-16, 27.5, Z(77))], TISSU, (0.31, 0.115, 0.085), libre=True)
    m.pan([(13, 13.5, Z(30.5)), (-13, 13.5, Z(30.5)), (-13, 21.0, Z(28.4)), (13, 21.0, Z(28.4))], BORD_AVION, (0, 13, -13, 1, 13.5, 21.0), libre=True)
    # moteur, prises d'air, échappement
    C0, C1 = [(-9.5, 36.6), (9.5, 36.6), (9.5, 41.5), (6.0, 46.0), (-6.0, 46.0), (-9.5, 41.5)], [(-6.0, 34.0), (6.0, 34.0), (6.0, 37.4), (4.0, 40.0), (-4.0, 40.0), (-6.0, 37.4)]
    for i in (1, 2, 3, 4):
        a, b = C0[i], C0[(i + 1) % 6]
        c, d = C1[i], C1[(i + 1) % 6]
        for (p, q_, dp, dq) in (((a, b), (a, b), 50, 82), ((a, b), (c, d), 82, 100)):
            q = [(*p[0], Z(dp)), (*q_[0], Z(dq)), (*q_[1], Z(dq)), (*p[1], Z(dp))]
            k = _sens(q, (p[0][0] + p[1][0], 4.0 if i == 3 else 1.0, 0))
            uv = [TOLE_VERTE.abs((d_ - 50) / 40 % 1.0 if d_ < 90 else 0.95, v) for d_, v in ((dp, 0.1 * i), (dq, 0.1 * i), (dq, 0.1 * i + 0.22), (dp, 0.1 * i + 0.22))]
            m.q([q[t] for t in k], TOLE_VERTE, uv=[uv[t] for t in k])
    m.q([(-9.5, 36.6, Z(50)), (9.5, 36.6, Z(50)), (9.5, 41.5, Z(50)), (-9.5, 41.5, Z(50))], NOIR, (0.8, 0.8, 0.8))
    m.q([(-9.5, 41.5, Z(50)), (9.5, 41.5, Z(50)), (6.0, 46.0, Z(50)), (-6.0, 46.0, Z(50))], TOLE_VERTE, uv=[TOLE_VERTE.abs(*p) for p in ((0, 0.5), (0.5, 0.5), (0.4, 0.4), (0.1, 0.4))])
    m.tube([(0, 40.5, Z(92)), (0.6, 43.2, Z(104))], 2.6, TOLE_USEE, 6, teinte=(0.24, 0.20, 0.165))
    if pose:
        for s in (1, -1):                                            # patins droits, bien écartés
            m.tube([(s * 20.5, -2.0, Z(13)), (s * 20.5, -4.4, Z(20)), (s * 20.5, -4.4, Z(88))], 0.95, TOLE, 4, teinte=(0.235, 0.25, 0.19), bouts=True)
            for d in (36, 74):
                m.tube([(s * 11, 2.6, Z(d)), (s * 17.6, 0.6, Z(d)), (s * 20.4, -4.0, Z(d))], 0.8, TOLE, 4, teinte=(0.235, 0.25, 0.19))
            m.solide(*sorted((s * 19.4, s * 21.6))[:1], -5.4, Z(88), sorted((s * 19.4, s * 21.6))[1], -3.4, Z(14))
        _collisions_cabine(m)
        return
    # cassure de la queue
    F = _boite_ronde(*HELI[-1][1:])
    F = [(x, y) for x, y in F] + [(-x, y) for x, y in F[-2:0:-1]]
    m.disque([(-x, y, Z(102.05)) for x, y in F], NOIR, (0.6, 0.55, 0.5), libre=not m.niveau)
    for i in range(len(F)) if not m.niveau else ():
        (xa, ya), (xb, yb) = F[i], F[(i + 1) % len(F)]
        if i % 2 == 0:
            m.q([(xa, ya, Z(102)), (xb, yb, Z(102)), (xb * 1.05, yb + 0.3, Z(105.5 + i % 3)), (xa * 1.12, ya - 0.3, Z(104.0 + i % 4))], TOLE_USEE, (0.24, 0.255, 0.19), double=True)
    # patins : l'un écrasé sous le ventre, l'autre écarté
    for s, dx, y in ((1, 3.0, 4.2), (-1, 1.0, 0.2)):
        x = s * (17.5 + dx)
        m.tube([(x, y + 2.4, Z(19)), (x, y, Z(25)), (x + s * 1.4, y, Z(84))], 0.95, TOLE, 4, teinte=(0.235, 0.25, 0.19), bouts=True)
        for d in (36, 72):
            m.tube([(s * 13, 4.2, Z(d)), (x + s * 0.5, y + 0.4, Z(d + 1))], 0.8, TOLE, 4, teinte=(0.235, 0.25, 0.19))
    _collisions_cabine(m)


def _collisions_cabine(m):
    m.solide(-15, 0, Z(32), 15, 20, Z(9))
    m.solide(-17, 0, Z(90), 17, 8.5, Z(26))
    m.solide(-17, 34, Z(90), 17, 46, Z(36))
    m.solide(-17, 0, Z(98), 17, 37, Z(77))
    for s in (1, -1):
        a, b = sorted((s * 13.5, s * 17.5))
        m.solide(a, 6, Z(46), b, 36, Z(27))


def _plaque(m, pts, ep, l, u0, teinte=None):
    """Pale : suite de panneaux plats le long d'une ligne brisée ; l : corde, dans le sens de z."""
    P_ = [np.asarray(p, float) for p in pts]
    u = u0
    for a, b in zip(P_, P_[1:]):
        d = b - a
        n = np.cross(d, [0, 0, 1.0])
        n = n / np.linalg.norm(n) * ep / 2
        n = n if n[1] > 0 or (abs(n[1]) < 1e-6 and n[0] > 0) else -n
        u1 = min(1.0, u + np.linalg.norm(d) / 50)
        z = np.array([0, 0, l / 2])
        for sg in (1, -1):
            q = [a + n * sg + z, b + n * sg + z, b + n * sg - z, a + n * sg - z]
            w = [PALE.abs(u, 1), PALE.abs(u1, 1), PALE.abs(u1, 0), PALE.abs(u, 0)]
            k = _sens(q, n * sg)
            m.q([q[i] for i in k], PALE, teinte, uv=[w[i] for i in k])
        for zz in (z, -z) if not m.niveau else ():
            q = [a - n + zz, b - n + zz, b + n + zz, a + n + zz]
            m.q([q[i] for i in _sens(q, zz)], TOLE, (0.20, 0.205, 0.20))
        u = u1


def _rotor(m, pose=False):
    m.cyl(0, 45.5, Z(60), 1.7, 53.0, 6, TOLE_USEE, teinte=(0.34, 0.33, 0.31), dessus=False)
    m.b(-4.6, 51.6, Z(63.4), 4.6, 53.6, Z(56.6), TOLE_USEE, teinte=(0.33, 0.325, 0.31))
    if pose:
        for a in (11, 101, 191, 281):                                # quatre pales entières, qui fléchissent un peu
            with m.t(0, 52.6, Z(60), ry=a):
                _plaque(m, [(4, 0, 0), (30, -1.2, 0), (53.5, -3.8, 0)], 0.9, 5.4, 0.0)
        m.solide(-2.5, 45, Z(63), 2.5, 53.5, Z(57))
        return
    with m.t(0, 52.6, Z(60)):
        _plaque(m, [(4, 0, 0), (15, -1.0, 0), (21, -4.5, 0)], 0.9, 5.4, 0.0)                               # cassée net
        _plaque(m, [(-4, 0, 0), (-22, -3.6, 0), (-29.5, -13, 0), (-38.5, -46.5, 0)], 0.9, 5.4, 0.0)       # pliée jusqu'au sol
        with m.t(ry=90):
            _plaque(m, [(-4, 0, 0), (-28, -2.2, 0), (-52, -8.4, 0)], 0.9, 5.4, 0.0)                       # vers l'arrière
        with m.t(ry=84):
            _plaque(m, [(4, 0, 0), (28, -2.0, 0), (50, -7.4, 0)], 0.9, 5.4, 0.0)                          # vers l'avant
    m.solide(-2.5, 45, Z(63), 2.5, 53.5, Z(57))
    m.solide(-39, 0, Z(63), -33, 30, Z(57))


def _queue(m, pose=False):
    """Queue (arrachée, au sol, ou en place) : poutre, dérive, petit rotor, empennage."""
    S = [(2, 6.6, 0.0, 14.0), (34, 5.0, 1.6, 13.0), (62, 3.2, 3.4, 12.0)]
    S = S if not m.niveau else [S[0], S[2]]
    prof = lambda w, yb, yt: [(0, yb), (0.72 * w, yb + 0.06 * (yt - yb)), (w, yb + 0.42 * (yt - yb)), (0.62 * w, yb + 0.92 * (yt - yb)), (0, yt)]
    for (da, *A), (db, *B) in zip(S, S[1:]):
        A, B = prof(*A), prof(*B)
        for k in range(4):
            for s in (1, -1):
                q = [(s * A[k][0], A[k][1], -da), (s * B[k][0], B[k][1], -db), (s * B[k + 1][0], B[k + 1][1], -db), (s * A[k + 1][0], A[k + 1][1], -da)]
                uv = [QUEUE_HELICO.abs(d / 70, 1 - v) for d, v in ((da, k / 4), (db, k / 4), (db, (k + 1) / 4), (da, (k + 1) / 4))]
                i = (0, 1, 2, 3) if s > 0 else (1, 0, 3, 2)
                m.q([q[t] for t in i], QUEUE_HELICO, uv=[uv[t] for t in i])
    # bout arraché, tôles retroussées
    A = prof(*S[0][1:])
    F = A + [(-x, y) for x, y in A[-2:0:-1]]
    if not pose:
        m.disque([(x, y, -2.05) for x, y in F], NOIR, (0.6, 0.55, 0.5), libre=not m.niveau)
    for i in range(0, len(F), 2) if not m.niveau and not pose else ():
        (xa, ya), (xb, yb) = F[i], F[(i + 1) % len(F)]
        m.q([(xa, ya, -2), (xb, yb, -2), (xb * 1.1, yb + 0.5, 1.4 + i % 3), (xa * 0.95, ya + 0.2, 0.2 + i % 4)], TOLE_USEE, (0.24, 0.255, 0.19), double=True)
    # dérive en flèche, empennage
    T = lambda y, d: TOLE_VERTE.abs((d - 44) / 40, 1 - (y - 6) / 40)
    for s in (1, -1):
        q = [(s * 1.5, 9.0, -50), (s * 1.1, 9.0, -66), (s * 0.5, 34.0, -70.5), (s * 0.7, 34.0, -61.5)]
        k = _sens(q, (s, 0, 0))
        uv = [T(9, 50), T(9, 66), T(34, 70.5), T(34, 61.5)]
        m.q([q[i] for i in k], TOLE_VERTE, uv=[uv[i] for i in k])
        q = [(s * 3.6, 9.2, -44), (s * 15.0, 9.6, -46.5), (s * 15.0, 9.6, -53.5), (s * 3.0, 9.2, -55)]
        for f in (1, -1):
            p = [(x, y + 0.45 * f, z) for x, y, z in q]
            m.q([p[i] for i in _sens(p, (0, f, 0))], TOLE, (0.255, 0.27, 0.20))
        p = [(s * 3.6, 8.75, -44), (s * 15.0, 9.15, -46.5), (s * 15.0, 10.05, -46.5), (s * 3.6, 9.65, -44)]
        m.q([p[i] for i in _sens(p, (0, 0, 1))], TOLE, (0.255, 0.27, 0.20))
    for a, b in (((9.0, -50), (34.0, -61.5)), ((34.0, -70.5), (9.0, -66))):
        q = [(-1.0, a[0], a[1]), (1.0, a[0], a[1]), (0.6, b[0], b[1]), (-0.6, b[0], b[1])]
        m.q([q[i] for i in _sens(q, (0, 0.2, 1 if a[1] == -50 else -1))], TOLE, (0.255, 0.27, 0.20))
    m.q([(-0.7, 34, -61.5), (0.7, 34, -61.5), (0.5, 34, -70.5), (-0.5, 34, -70.5)], TOLE, (0.50, 0.42, 0.13))
    # petit rotor : deux pales, l'une tordue
    m.tube([(1.0, 28.0, -65.0), (4.6, 28.0, -65.0)], 0.9, TOLE_USEE, 5, teinte=(0.34, 0.33, 0.31), bouts=True)
    with m.t(4.4, 28.0, -65.0, rx=28):
        for y0, y1, x1 in ((0.6, 13.5, 0.0), (-0.6, -12.0, 3.4) if not pose else (-0.6, -13.5, 0.0)):
            q = [(0, y0, 1.1), (0, y0, -1.1), (x1, y1, -1.1), (x1, y1, 1.1)]
            m.q(q, TOLE, (0.17, 0.175, 0.17), double=True)
    m.solide(-6, 0, -64, 6, 13, -1)
    m.solide(-2, 9, -71, 2, 34, -54)


# ==================================================================== petit avion à hélice
CREME, BANDE_ROUGE = (0.690, 0.680, 0.630), (0.420, 0.120, 0.100)


def _flanc_leger(h, w, L, H, g):
    """Flanc du petit avion : bande rouge passée, porte, vitres (vrais trous), capot moteur. u : du nez vers l'arrière."""
    D = Dessin(h, w, L, H, soleil(h, w, CREME, g, 0.25))
    D.peindre(np.abs(D.y - (12.0 + 0.02 * D.x)) - 1.7, BANDE_ROUGE)
    D.peindre(np.abs(D.y - (8.9 + 0.02 * D.x)) - 0.45, BANDE_ROUGE)
    porte = D.poly((29, 4.0), (45, 4.0), (45, 27.5), (34.5, 27.5), (29, 19))
    v1 = D.poly((31.6, 17.6), (43.6, 17.6), (43.6, 24.2), (34.9, 24.2))
    v2 = D.rect(46.8, 17.6, 53.2, 24.2, 0.9)
    D.joint(porte, 0.22, 0.40)
    for v in (v1, v2):
        D.bosse(v - 0.4, 0.2, 0.2)
    D.joint(D.x - 22.0, 0.22, 0.35)
    for i in range(4):
        D.bosse(D.rect(6 + i * 3.2, 5.0, 8.2 + i * 3.2, 8.5, 0.4), -0.5, 0.2)
    for x in (62, 74, 86, 98):
        D.joint(D.x - x, 0.17, 0.24)
        for i in range(10):
            D.rivet(x + 0.6, (i + 0.5) * H / 10, 0.15)
    D.bosse(D.rect(40.6, 13.2, 43.6, 14.2, 0.35), -0.5, 0.25)
    D.eclairer(0.5, 0.7)
    D.user(g, 0.36, 0.6, 0.65, 1.2)
    D.verre(v1, g + 2, (0.235, 0.285, 0.300), 1.4)
    D.fissures(v1, 39.5, 22.4, g + 3, 11, 5.5)
    D.a = P.meler(D.a, (0.055, 0.052, 0.050), P.lisse(26, 4, D.x + (P.bruit(h, w, D.k * 6, g + 7, 4) - 0.5) * 16) * P.lisse(16, 4, D.y) * 0.65)
    D.a = P.meler(D.a, (0.235, 0.26, 0.17), P.lisse(0.60, 0.85, P.bruit(h, w, D.k * 6, g + 8, 5)) * 0.35)
    D.rayer(g, 16, 0.12, 9)
    D.trou(v2)
    return D.rendu()


def _aile_legere(h, w, L, H, g):
    """Aile haute vue de dessus : tôle ondulée des volets (en bas), bande rouge au bout, mousse."""
    D = Dessin(h, w, L, H, soleil(h, w, CREME, g, 0.25))
    D.peindre(L - 7.0 - D.x, BANDE_ROUGE)
    for x in np.arange(8, L, 9.5):
        D.joint(D.x - x, 0.17, 0.24)
        for i in range(12):
            D.rivet(x + 0.6, 5.5 + (i + 0.5) * (H - 5.5) / 12, 0.15)
    D.joint(D.y - 5.4, 0.24, 0.42)
    D.joint(np.maximum(np.abs(D.x - L * 0.52), D.y - 5.4), 0.24, 0.42)
    D.z += 0.30 * np.sin(D.x * 2 * math.pi / 1.5) * (D.y < 5.0)
    D.eclairer(0.5, 0.65)
    D.user(g, 0.34, 0.0, 0.0, 1.2)
    D.a = P.meler(D.a, (0.235, 0.26, 0.17), P.lisse(0.52, 0.82, P.bruit(h, w, D.k * 7, g + 8, 5)) * 0.50)
    D.a = P.meler(D.a, (0.30, 0.27, 0.21), P.lisse(0.45, 0.95, P.bruit(h, w, D.k * 4, g + 9, 4, 0.7, 3)) * 0.35)
    D.rayer(g, 14, 0.12, 10)
    return D.rendu()


def _helice(h, w, L, H, g):
    """Pale d'hélice : métal sombre, bout jaune passé."""
    D = Dessin(h, w, L, H, soleil(h, w, (0.215, 0.215, 0.210), g, 0.3))
    D.peindre(L - 3.0 - D.x, (0.52, 0.43, 0.12), 0.85)
    D.bosse(np.abs(D.y - H * 0.45) - 0.2, 0.4, 0.9)
    D.eclairer(0.6, 0.6)
    D.user(g, 0.3, 0.0, 0.0)
    return D.rendu()


FLANC_LEGER = panneau("flanc_leger", 104, 30, 2.8, _flanc_leger, S=2, troue=True)
AILE_LEGERE = panneau("aile_legere", 58, 23, 2.8, _aile_legere, S=2)
HELICE = panneau("helice", 18, 3.4, 4, _helice)

LEGER = [(10, 6.0, 6.5, 17.5), (17, 8.6, 3.2, 19.6), (32, 9.4, 2.0, 20.6), (42, 9.4, 2.0, 30.4), (64, 9.0, 2.2, 30.0), (82, 6.4, 6.2, 24.6), (114, 2.0, 13.4, 19.6)]


def avion_leger_epave(m):
    """Petit avion de tourisme à aile haute, planté du nez : hélice tordue, une aile encore en place, l'autre arrachée."""
    m.finition = dict(portee=12.0, dur=0.55, souder=True, regard=34.0)
    with m.t(72, 0.6, -1.0, rz=-4.0, rx=4.2, ry=2.5, pivot=(0, 2, Z(22))):
        _fuselage_leger(m)
        _aile_haute(m, -1, 66.0)
        _aile_haute(m, 1, 14.0)
    # aile arrachée : au sol, appuyée sur son bord
    with m.t(104.0, 2.6, Z(25.6), ry=42, rz=1.5, rx=-6):
        _aile_haute(m, 1, 66.0, 22.0, sol=True)
    if m.niveau:
        return
    with m.t(88, 3.7, Z(20), rz=84, ry=25):                          # une roue arrachée
        N = 9
        c = lambda y, rr: [(rr * math.cos(2 * math.pi * i / N), y, -rr * math.sin(2 * math.pi * i / N)) for i in range(N)]
        m.anneau(c(-1.4, 3.6), c(1.4, 3.6), NOIR, teinte=(1.3, 1.3, 1.3))
        m.disque(c(1.4, 3.6), NOIR, (1.3, 1.3, 1.3))
        m.disque(c(1.45, 1.7), GALVA, (0.7, 0.7, 0.68))
        m.disque(c(-1.4, 3.6), NOIR, (1.3, 1.3, 1.3), dessous=True)
        m.disque(c(-1.45, 1.7), GALVA, (0.7, 0.7, 0.68), dessous=True)


def _fuselage_leger(m):
    prof = lambda w, yb, yt: [(0, yb), (0.76 * w, yb), (w, yb + 0.16 * (yt - yb)), (w, yb + 0.80 * (yt - yb)), (0.66 * w, yt), (0, yt)]
    flanc = lambda y, d: FLANC_LEGER.abs((d - 10) / 104, 1 - (y - 2) / 30)
    dos = lambda x, d: AILE_LEGERE.abs(0.05 + (d - 10) / 104 * 0.78, 0.30 + abs(x) / 9.4 * 0.35)
    for a in range(len(LEGER) - 1):
        (da, *A), (db, *B) = LEGER[a], LEGER[a + 1]
        A, B = prof(*A), prof(*B)
        for k, h in PANS[0] if not m.niveau else ((1, 2), (2, 3), (3, 4), (4, 5)) if m.niveau == 1 else ((1, 3), (3, 5)):
            if a == 2 and k in (3, 4):
                continue                                             # pare-brise
            for s in (1, -1):
                q = [(s * A[k][0], A[k][1], Z(da)), (s * B[k][0], B[k][1], Z(db)), (s * B[h][0], B[h][1], Z(db)), (s * A[h][0], A[h][1], Z(da))]
                cote = k in (1, 2) or (k == 3 and a > 3)
                uv = [flanc(p[1], 16 - p[2]) if cote else dos(p[0], 16 - p[2]) for p in q]
                i = (0, 1, 2, 3) if s > 0 else (1, 0, 3, 2)
                m.q([q[t] for t in i], FLANC_LEGER if cote else AILE_LEGERE, uv=[uv[t] for t in i])
                if a in (2, 3, 4) and k == 2:                        # parois vues de dedans
                    j = (1, 0, 3, 2) if s > 0 else (0, 1, 2, 3)
                    m.q([(q[t][0] * 0.96, q[t][1], q[t][2]) for t in j], FLANC_LEGER, (0.55, 0.54, 0.50), uv=[uv[t] for t in j], libre=True)
    for a in range(len(LEGER) - 1) if m.niveau else ():               # de loin, le ventre d'une seule pièce
        (da, *A), (db, *B) = LEGER[a], LEGER[a + 1]
        A, B = prof(*A)[1], prof(*B)[1]
        q = [(-A[0], A[1], Z(da)), (A[0], A[1], Z(da)), (B[0], B[1], Z(db)), (-B[0], B[1], Z(db))]
        k = _sens(q, (0, -1, 0))
        m.q([q[i] for i in k], AILE_LEGERE, (0.8, 0.8, 0.8), uv=[dos(q[i][0], 16 - q[i][2]) for i in k])
    (d0, *A), (d1, *B) = LEGER[2], LEGER[3]
    A, B = prof(*A), prof(*B)
    # avant du capot, prise d'air, cône et hélice tordue
    F = prof(*LEGER[0][1:])
    m.disque([(x, y, Z(10)) for x, y in F + [(-x, y) for x, y in F[-2:0:-1]]], AILE_LEGERE, (0.75, 0.74, 0.70))
    for s in (1, -1):
        a, b = sorted((s * 2.6, s * 5.2))
        m.q([(a, 11.2, Z(9.9)), (b, 11.2, Z(9.9)), (b, 14.6, Z(9.9)), (a, 14.6, Z(9.9))], NOIR, (0.5, 0.5, 0.5))
    with m.t(0, 12.4, Z(10)):
        N = 8
        c = lambda z, r: [(r * math.cos(2 * math.pi * (i + 0.5) / N), r * math.sin(2 * math.pi * (i + 0.5) / N), z) for i in range(N)]
        a, b = c(0, 2.5), c(3.4, 1.4)
        for i in range(N):
            j = (i + 1) % N
            m.q([a[i], a[j], b[j], b[i]], TOLE_USEE, BANDE_ROUGE)
        m.disque(b, TOLE_USEE, BANDE_ROUGE)
        for t, pts in ((62, [(1.6, 0.9), (9.5, 1.6), (17.0, 0.2)]), (242, [(1.6, 0.9), (7.5, 2.2), (10.0, 7.2)])):
            with m.t(rz=t):
                l = 0
                for (xa, za), (xb, zb) in zip(pts, pts[1:]):
                    q = [(xa, -1.5, za - 0.5), (xb, -1.35, zb - 0.45), (xb, 1.35, zb + 0.45), (xa, 1.5, za + 0.5)]
                    u0, u1 = xa / 17, min(1, xb / 17) if t < 100 else (0.55 if l == 0 else 1.0)
                    m.q(q, HELICE, uv=[HELICE.abs(u0, 1), HELICE.abs(u1, 1), HELICE.abs(u1, 0), HELICE.abs(u0, 0)], double=True)
                    l += 1
    # pare-brise étoilé, montants
    m.pan([(-A[3][0], A[3][1], Z(d0)), (A[3][0], A[3][1], Z(d0)), (B[4][0], B[4][1], Z(d1)), (-B[4][0], B[4][1], Z(d1))], GLACE, (0, -10, 10, 1, 16, 31), double=not m.niveau)
    for s in (1, -1):
        q = [(s * A[3][0], A[3][1], Z(d0)), (s * B[3][0], B[3][1], Z(d1)), (s * B[4][0], B[4][1], Z(d1)), (s * B[4][0], B[4][1], Z(d1))]
        m.q([q[i] for i in ((0, 1, 2, 2) if s > 0 else (1, 0, 2, 2))], GLACE, double=not m.niveau)
        m.tube([(s * A[3][0], A[3][1], Z(d0)), (s * B[4][0], B[4][1], Z(d1))], 0.42, TOLE, 3, teinte=CREME)
    m.q([(-A[3][0], A[3][1], Z(d0)), (-A[4][0], A[4][1], Z(d0)), (A[4][0], A[4][1], Z(d0)), (A[3][0], A[3][1], Z(d0))], NOIR, (1.4, 1.4, 1.4))
    # dedans : plancher, cloison, deux sièges, planche de bord
    m.q([(-7.7, 4.2, Z(30)), (7.7, 4.2, Z(30)), (7.7, 4.2, Z(66)), (-7.7, 4.2, Z(66))], NOIR, (1.3, 1.3, 1.2), libre=True)
    m.q([(-7.7, 4.2, Z(63.6)), (7.7, 4.2, Z(63.6)), (6.0, 29.6, Z(63.6)), (-6.0, 29.6, Z(63.6))], TISSU, (0.33, 0.29, 0.23), libre=True)
    m.q([(-6.0, 29.7, Z(64)), (6.0, 29.7, Z(64)), (6.0, 29.7, Z(42)), (-6.0, 29.7, Z(42))], TISSU, (0.36, 0.33, 0.27), libre=True)
    for x in (-4.5, 4.5):
        with m.t(x, 4.2, Z(52), rx=-8):
            m.b(-3.6, 0, -1.6, 3.6, 16.5, 0.2, SKAI, teinte=(0.36, 0.13, 0.10), sauf="b", libre=True)
        m.b(x - 3.6, 5.5, Z(51), x + 3.6, 8.4, Z(43), SKAI, teinte=(0.36, 0.13, 0.10), sauf="ab", libre=True)
    m.pan([(8.4, 12.8, Z(34.5)), (-8.4, 12.8, Z(34.5)), (-8.4, 19.6, Z(33.4)), (8.4, 19.6, Z(33.4))], BORD_AVION, (0, 8.4, -8.4, 1, 12.8, 19.6), libre=True)
    # dérive et empennage
    T = lambda y, d: AILE_LEGERE.abs(0.10 + (y - 16) / 60, 0.95 - (d - 92) / 30)
    for s in (1, -1):
        q = [(s * 1.4, 20.0, Z(92)), (s * 0.5, 18.4, Z(121)), (s * 0.35, 38.5, Z(125.5)), (s * 0.7, 38.5, Z(114))]
        k = _sens(q, (s, 0, 0))
        uv = [AILE_LEGERE.abs(0.62 + (y - 18) / 58, 0.95 - (d - 92) / 36) for y, d in ((20, 92), (18.4, 121), (38.5, 125.5), (38.5, 114))]
        m.q([q[i] for i in k], AILE_LEGERE, uv=[uv[i] for i in k])
    q = [(-1.0, 20.0, Z(92)), (1.0, 20.0, Z(92)), (0.6, 38.5, Z(114)), (-0.6, 38.5, Z(114))]
    m.q(q, TOLE, CREME)
    m.q([(-0.6, 38.5, Z(114)), (0.6, 38.5, Z(114)), (0.35, 38.5, Z(125.5)), (-0.35, 38.5, Z(125.5))], TOLE, BANDE_ROUGE)
    for s, rz in ((1, 0), (-1, 9)):
        with m.t(s * 2.0, 17.0, 0, rz=s * rz):
            for f in (1, -1):
                q = [(0, 0.55 * f, Z(103)), (s * 19.5, 0.35 * f, Z(108)), (s * 19.5, 0.35 * f, Z(118)), (0, 0.55 * f, Z(119))]
                uv = [AILE_LEGERE.abs(x / 58 + 0.62, 0.1 + (d - 103) / 24) for x, d in ((0, 103), (19.5, 108), (19.5, 118), (0, 119))]
                k = _sens(q, (0, f, 0))
                m.q([q[i] for i in k], AILE_LEGERE, None if f > 0 else (0.85, 0.85, 0.84), uv=[uv[i] for i in k])
            q = [(0, -0.55, Z(103)), (s * 19.5, -0.35, Z(108)), (s * 19.5, 0.35, Z(108)), (0, 0.55, Z(103))]
            m.q([q[i] for i in _sens(q, (0, 0, 1))], TOLE, CREME)
    # train : une jambe encore là
    m.tube([(-7.5, 3.2, Z(40)), (-13.0, 0.5, Z(41))], 0.7, TOLE_USEE, 4, teinte=(0.42, 0.41, 0.38), bouts=True)
    m.solide(-9, 0, Z(64), 9, 20.5, Z(12))
    m.solide(-8, 20, Z(64), 8, 30.5, Z(40))
    m.solide(-6.5, 5, Z(86), 6.5, 26, Z(64))
    m.solide(-3, 11, Z(120), 3, 21, Z(86))
    m.solide(-1.6, 18, Z(125), 1.6, 38, Z(106))


def _aile_haute(m, s, bout, debut=0.0, sol=False):
    """Aile rectangulaire à bord arrondi, au-dessus de la cabine ; debut, bout : x depuis l'axe. Le bord cassé montre ses nervures."""
    y0 = 0.0 if sol else 29.8
    a0, f0 = (Z(41), Z(63)) if not sol else (11.0, -11.0)
    X0 = debut if sol else 0.0
    PR = [(0.0, -0.2), (0.10, 1.5), (0.35, 2.1), (1.0, 0.3), (0.35, -0.9)]        # profil : position dans la corde, hauteur
    xs = [X0, bout] if bout < 30 or m.niveau == 2 or sol and m.niveau else [X0, (X0 + bout) / 2, bout]
    chute = lambda x: 0.0 if sol else -((max(0, x - 33) / 33) ** 1.4) * (5.0 if s < 0 else 0)       # l'aile restée en place fléchit vers le sol
    for xa, xb in zip(xs, xs[1:]):
        for i in range(5):
            (ta, ha), (tb, hb) = PR[i], PR[(i + 1) % 5]
            pt = lambda x, t, h_: ((x - X0 if sol else x) * s, y0 + h_ + chute(x), a0 + (f0 - a0) * t)
            q = [pt(xa, ta, ha), pt(xa, tb, hb), pt(xb, tb, hb), pt(xb, ta, ha)]
            haut = i in (0, 1, 2)
            uv = [AILE_LEGERE.abs((x - 8) / 58, t) for x, t in ((xa, ta), (xa, tb), (xb, tb), (xb, ta))]
            k = _sens(q, (0, 1 if haut else -1, 0) if i != 0 else (0, 0.4, 1))
            m.q([q[t] for t in k], AILE_LEGERE, None if haut else (0.86, 0.86, 0.85), uv=[uv[t] for t in k])
    for x, fin in ((bout, True), (X0, False)):
        if not fin and not sol:
            continue
        cassee = (fin and bout < 30) or (not fin)
        p = [((x - X0 if sol else x) * s, y0 + h_ + chute(x), a0 + (f0 - a0) * t) for t, h_ in PR]
        d = s if fin else -s
        for i in ((0, 1, 2, 4), (4, 2, 3, 3)):
            q = [p[t] for t in i]
            k = _sens(q, (d, 0, 0)) if i[2] != i[3] else ((0, 1, 2, 2) if np.cross(np.subtract(q[1], q[0]), np.subtract(q[2], q[0]))[0] * d > 0 else (1, 0, 2, 2))
            m.q([q[t] for t in k], NOIR if cassee else TOLE, (0.7, 0.68, 0.62) if cassee else BANDE_ROUGE)
        if cassee:                                                   # longeron et nervures à nu
            for t, l in ((0.22, 5.0), (0.62, 3.4)):
                z = a0 + (f0 - a0) * t
                m.tube([((x - X0 if sol else x) * s, y0 + 0.5, z), (((x - X0 if sol else x) + (l if fin else -l)) * s, y0 - 0.4, z - 0.6)], 0.5, GALVA, 4, teinte=(0.62, 0.60, 0.55))
    if not sol and s < 0:                                            # hauban
        m.tube([(s * 9.0, 5.0, Z(50)), (s * 34, 30.0, Z(50))], 0.65, TOLE, 4, teinte=CREME)
    if sol:
        m.solide(0, -2.4, -10, 43, 2.2, 10)
    elif s < 0:
        m.solide(-40, y0 - 2.4, Z(62), 0, y0 + 2.2, Z(42))
        m.solide(-65, y0 - 6.4, Z(62), -40, y0 + 0.6, Z(42))


AVION_LEGER = [("_avant", (3, 0, 0), (3, 3, 4), None), ("_arriere", (3, 0, 4), (3, 3, 4), None), ("_aile_gauche", (0, 0, 1), (3, 3, 3), None), ("_aile_droite", (6, 0, 1), (3, 2, 3), None)]
def helicoptere_pose(m):
    """Le même hélicoptère, entier, abandonné sur son aire : portes ouvertes, quatre pales, glaces étoilées."""
    m.finition = dict(portee=14.0, dur=0.55, souder=True, regard=34.0)
    with m.t(56, 5.4, -2.0):
        _cabine(m, True)
        _rotor(m, True)
    with m.t(56, 22.4, Z(99.8)):
        _queue(m, True)


HELICO_POSE = [("_cabine", (2, 0, 0), (3, 4, 6), None), ("_queue", (2, 0, 6), (3, 4, 5), None), ("_pale_gauche", (0, 3, 2), (2, 1, 3), None), ("_pale_droite", (5, 3, 2), (2, 1, 3), None)]
HELICO = [("_cabine", (2, 0, 0), (3, 4, 6), None), ("_queue", (2, 0, 6), (3, 3, 5), None), ("_pale_gauche", (0, 0, 2), (2, 3, 3), None), ("_pale_droite", (5, 0, 2), (2, 3, 3), None)]
CHASSE = [("_nez", (3, 0, 0), (3, 3, 5), None), ("_centre", (3, 0, 5), (3, 2, 5), None), ("_aile_gauche", (0, 0, 5), (3, 2, 5), None), ("_aile_droite", (6, 0, 5), (3, 2, 5), None),
          ("_queue", (2, 0, 10), (5, 4, 4), None)]
GRANDS = [(avion_chasse_abime, "avion_chasse_abime", (9, 4, 14), CHASSE, dict(rendu="cutout_mipped", son="metal")),
          (helicoptere_ecrase, "helicoptere_ecrase", (7, 4, 11), HELICO, dict(rendu="cutout_mipped", son="metal")),
          (helicoptere_pose, "helicoptere_pose", (7, 4, 11), HELICO_POSE, dict(rendu="cutout_mipped", son="metal")),
          (avion_leger_epave, "avion_leger_epave", (9, 3, 8), AVION_LEGER, dict(rendu="cutout_mipped", son="metal"))]

avions.ranger()
