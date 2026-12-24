"""Station-service, stade, village, bord de route, hangar : totem, mât d'éclairage, buts de football, panneaux, kiosque à journaux, escabeau de
piste. Aucune marque, aucun texte lisible."""
import math

import numpy as np

from dehors import HERBES, touffe
from dessin import Dessin, soleil
from planches import BOIS_PEINT, CHENE, GALVA, NOIR, P, PAPIER, PLAST, TISSU, TOLE, TOLE_USEE, Planche, Troue, photo, salir

LISTE, GRANDS = [], []
enseignes = Planche("enseignes", 512, 384)
Z = lambda d: 16.0 - d


def meuble(*a, **k):
    def d(f):
        LISTE.append((f, a, k))
        return f
    return d


def grand(nom, l, h, p, centre=None, **k):
    """Grand objet d'un seul tenant : cases porteuses choisies toutes seules, versions de loin."""
    def d(f):
        GRANDS.append((f, nom, (l, h, p), [("", (0, 0, 0), (l, h, p), centre)], {"rendu": "cutout_mipped", "son": "metal", **k}))
        return f
    return d


def panneau(nom, L, H, dens, f, S=3, troue=False, fit=True, fil=False):
    g = sum(map(ord, nom)) % 900 + 7
    p = lambda h, w: f(h, w, L, H, g)
    return enseignes(nom, int(round(L * dens)), int(round(H * dens)), Troue(lambda h, w: _deux(p(h, w))) if troue else p, dens, fit=fit, fil=fil, S=S)


def _deux(r):
    return r if isinstance(r, tuple) else (r, np.ones(r.shape[:2], np.float32))


# ==================================================================== images : station
def _enseigne(h, w, L, H, g):
    """Enseigne de station : fond crème, large bande rouge passée, dessin de pompe, coin crevé où l'on voit les tubes."""
    D = Dessin(h, w, L, H, soleil(h, w, (0.660, 0.640, 0.575), g, 0.25))
    D.a = P.meler(D.a, soleil(h, w, (0.420, 0.105, 0.085), g + 1, 0.35), D.couv(np.abs(D.y - H * 0.20) - H * 0.085))
    D.joint(D.x - L / 3, 0.45, 0.5)
    D.joint(D.x - L * 2 / 3, 0.45, 0.5)
    D.bosse(D.rect(1.4, 1.4, L - 1.4, H - 1.4, 1.4), 0.5, 0.7)
    D.eclairer(0.5, 0.6)
    n, x, y, s = (0.120, 0.135, 0.150), L * 0.5, H * 0.36, H / 44     # pompe à essence, dessinée simplement
    D.peindre(D.rect(x - 9 * s, y, x + 4 * s, y + 21 * s, 1.4 * s), n)
    D.peindre(D.rect(x - 7 * s, y + 11 * s, x + 2 * s, y + 18 * s, 0.6 * s), (0.60, 0.58, 0.52))
    D.peindre(np.abs(D.rect(x + 3 * s, y + 3 * s, x + 10 * s, y + 17 * s, 2.6 * s)) - 0.9 * s, n)
    D.peindre(D.rect(x - 11 * s, y - 2.2 * s, x + 6 * s, y + 0.6 * s, 0.4 * s), n)
    D.user(g, 0.42, 0.9, 0.25, 2.2)
    d = D.poly((L * 0.80, H * 0.62), (L * 0.97, H * 0.55), (L * 0.985, H * 0.95), (L * 0.86, H * 0.97)) + (P.bruit(h, w, D.k * 4, g + 3, 4) - 0.5) * 6
    D.a = P.meler(D.a, (0.045, 0.045, 0.050), D.couv(d))
    for i in range(3):
        D.peindre(np.maximum(np.abs(D.x - L * (0.84 + i * 0.05)) - 0.5, d), (0.40, 0.40, 0.38))
    D.trait(d, 0.5, (0.36, 0.34, 0.30), 0.7)
    D.rayer(g, 14, 0.10, 16)
    return D.rendu()


def _prix(h, w, L, H, g):
    """Panneau de prix éteint : lignes de chiffres à segments morts, une ligne arrachée, une vitre fendue."""
    D = Dessin(h, w, L, H, soleil(h, w, (0.155, 0.165, 0.175), g, 0.3))
    pas = (H - 5) / 4
    ligne = lambda i: D.rect(3, 3 + i * pas, L - 3, 3 + (i + 1) * pas - 2.4, 0.8)
    for i in range(4):
        D.bosse(ligne(i), -0.6, 0.4)
    D.eclairer(0.5, 0.7)
    for i in range(4):
        y, hh, d = 3 + i * pas, pas - 2.4, ligne(i)
        D.a = P.meler(D.a, (0.030, 0.032, 0.034), D.couv(d))
        D.peindre(D.rect(5, y + hh * 0.24, 18, y + hh * 0.76, 0.6), ((0.12, 0.30, 0.17), (0.52, 0.42, 0.13), (0.13, 0.20, 0.36), (0.40, 0.11, 0.09))[i])
        if i == 2:
            for x in np.arange(24, L - 6, 6.5):                       # ligne arrachée : montage à nu
                D.peindre(np.maximum(np.abs(D.x - x) - 0.4, d), (0.30, 0.30, 0.28))
            continue
        for j in range(4):
            x0, y0, lx, ly = L - 40 + j * 9.2 + (2.2 if j else 0), y + hh * 0.16, 5.6, hh * 0.68
            for xa, ya, xb, yb in ((0, 0, 1, 0), (0, 0.5, 1, 0.5), (0, 1, 1, 1), (0, 0, 0, 0.5), (1, 0, 1, 0.5), (0, 0.5, 0, 1), (1, 0.5, 1, 1)):
                D.peindre(D.seg(x0 + xa * lx, y0 + ya * ly, x0 + xb * lx, y0 + yb * ly) - 0.5, (0.125, 0.130, 0.125))
    D.fissures(ligne(3), L * 0.62, H * 0.86, g, 13, 16.0, 0.9)
    D.user(g + 3, 0.30, 0.6, 0.3, 2.0)
    return D.rendu()


# ==================================================================== images : stade
def _projecteur(h, w, L, H, g):
    """Projecteur de stade : six lampes éteintes dans leur réflecteur, une éclatée."""
    D = Dessin(h, w, L, H, soleil(h, w, (0.200, 0.210, 0.215), g, 0.3))
    R = min(L / 6, H / 4)
    for i in range(3):
        for j in range(2):
            x, y = (i + 0.5) * L / 3, (j + 0.5) * H / 2
            r = np.hypot(D.x - x, D.y - y) / R
            c = np.clip(0.30 + 0.55 * np.exp(-((r - 0.55) / 0.16) ** 2) + 0.35 * (D.y - y) / H, 0, 1)[..., None] * np.asarray((0.84, 0.87, 0.84), np.float32)
            if (i, j) == (2, 0):
                c = np.zeros_like(c) + np.asarray((0.06, 0.06, 0.065), np.float32)
            D.a = P.meler(D.a, c, D.couv((r - 0.90) * R))
            D.trait((r - 0.92) * R, 0.25, (0.09, 0.09, 0.09))
    return salir(D.a, g, 0.24)


def _echelle(h, w, L, H, g):
    """Échelle de mât (image découpée) : deux montants, barreaux tous les cinq points."""
    D = Dessin(h, w, L, H, soleil(h, w, (0.40, 0.41, 0.41), g, 0.3))
    d = np.minimum(np.abs(np.abs(D.x - L / 2) - L / 2 + 0.45) - 0.42, np.abs((D.y % 5.0) - 2.5) - 0.38)
    D.user(g, 0.5, 0.3, 0.0, 0.6)
    D.trou(-d)
    return D.rendu()


def _filet(h, w, L, H, g):
    """Filet de but : mailles carrées, grands accrocs, fils qui pendent (image découpée)."""
    D = Dessin(h, w, L, H, (0.62, 0.615, 0.575))
    D.a = D.a * (0.75 + 0.45 * P.bruit(h, w, w / 5, g, 4))[..., None]
    dx, dy, pas = D.x + 0.5 * np.sin(D.y * 0.35), D.y + 0.6 * np.sin(D.x * 0.22), 2.7
    d = np.minimum(np.abs((dx % pas) - pas / 2), np.abs((dy % pas) - pas / 2)) - 0.21
    n = P.bruit(h, w, D.k * 5, g + 1, 4) - 0.5
    trou = np.minimum.reduce([np.hypot((D.x - L * a) / b, (D.y - H * c) / e) - 1 + n * 0.9 for a, b, c, e in ((0.30, 8, 0.42, 9), (0.72, 6, 0.62, 5), (0.55, 5, 0.12, 5))])
    fils = np.minimum.reduce([D.seg(L * a, H * b, L * c, H * e) - 0.2 for a, b, c, e in ((0.22, 0.55, 0.27, 0.36), (0.36, 0.60, 0.34, 0.40), (0.70, 0.70, 0.74, 0.56), (0.52, 0.22, 0.56, 0.04))])
    D.trou(-np.minimum(np.maximum(d, -trou), fils))
    return D.rendu()


# ==================================================================== images : village et route
def _affiches(h, w, L, H, g):
    """Panneau d'affichage : liège passé, avis jaunis illisibles, une affiche de fête, punaises."""
    D = Dessin(h, w, L, H, P.rampe(np.clip(P.bruit(h, w, w / 26, g, 4) * 1.1, 0, 1), [(0, (0.150, 0.100, 0.060)), (1, (0.330, 0.240, 0.150))]))
    r, k = np.random.default_rng(g), L / 26
    F = [(1.0, 5.6, 6.4, 13.4, (0.66, 0.60, 0.46)), (7.4, 7.4, 12.0, 13.8, (0.60, 0.58, 0.52)), (12.8, 3.4, 19.6, 12.8, None), (20.4, 6.6, 25.2, 13.2, (0.62, 0.585, 0.50)),
         (2.4, 1.0, 6.6, 5.0, (0.44, 0.47, 0.42)), (8.0, 1.2, 11.8, 6.2, (0.64, 0.57, 0.40)), (20.8, 0.9, 24.6, 5.4, (0.55, 0.38, 0.34))]
    for x0, y0, x1, y1, c in F:
        x0, x1, t = x0 * k, x1 * k, r.normal() * 0.05
        X, Y = D.x + (D.y - y0) * t, D.y - (D.x - x0) * t
        d = P.d_rect(X, Y, (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0)
        o = P.d_rect(X - 0.2, Y + 0.3, (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0)
        D.a = D.a * (1 - 0.40 * np.clip(1 - np.maximum(o, 0) / 0.5, 0, 1) * (d > 0))[..., None]
        D.a = P.meler(D.a, np.asarray(c or (0.47, 0.30, 0.14)) * (0.85 + 0.3 * P.bruit(h, w, w / 5, int(x0 * 9) + g, 4))[..., None], D.couv(d))
        if c is None:                                                 # affiche de fête : un soleil
            q, a = np.hypot(X - (x0 + x1) / 2, Y - 8.4), np.arctan2(Y - 8.4, X - (x0 + x1) / 2)
            D.peindre(np.maximum(np.abs(np.sin(a * 6)) * q - 0.45, np.maximum(q - 2.9, 1.35 - q)), (0.62, 0.50, 0.18), 0.9)
            D.peindre(q - 1.15, (0.64, 0.54, 0.24))
        else:
            for i in range(1, int((y1 - y0) / 0.75)):
                l = (x1 - x0) * (0.45 + 0.4 * r.random())
                D.peindre(np.maximum(np.maximum(np.abs(Y - y1 + i * 0.75) - 0.14, x0 + 0.6 - X), X - x0 - l), (0.24, 0.23, 0.24), 0.75)
        D.peindre(np.hypot(X - (x0 + x1) / 2, Y - y1 + 0.45) - 0.26, ((0.44, 0.09, 0.07), (0.12, 0.20, 0.34))[int(x0) % 2])
    D.a = P.meler(D.a, (0.17, 0.15, 0.11), P.lisse(0.55, 0.95, P.bruit(h, w, w / 3, g + 3, 4)) * 0.45)
    return D.rendu()


def _reclame(h, w, L, H, g):
    """Grande affiche en lambeaux : un bord de mer au couchant, passé ; dessous, une affiche plus ancienne et le contreplaqué."""
    D = Dessin(h, w, L, H, np.asarray(photo("Wood098", h, w, 40, 20, 900)) * np.asarray((0.62, 0.58, 0.50), np.float32))
    for x in (L / 3, L * 2 / 3):
        D.joint(D.x - x, 0.35, 0.6)
    D.joint(D.y - H / 2, 0.35, 0.6)
    D.eclairer(0.5, 0.7)
    n, f = P.bruit(h, w, D.k * 13, g, 5), P.bruit(h, w, D.k * 3, g + 1, 4) - 0.5
    vieux = np.where((((D.x * 0.5 + D.y) % 9) < 4.5)[..., None], np.asarray((0.47, 0.44, 0.36)), np.asarray((0.34, 0.37, 0.36)))
    D.a = P.meler(D.a, vieux * (0.8 + 0.4 * P.bruit(h, w, D.k * 6, g + 2, 4))[..., None], P.lisse(0.30, 0.34, n + f * 0.10))
    v = D.y / H
    m = P.rampe(np.clip(v, 0, 1), [(0, (0.50, 0.42, 0.28)), (0.16, (0.55, 0.47, 0.32)), (0.19, (0.17, 0.30, 0.33)), (0.40, (0.27, 0.41, 0.42)), (0.43, (0.60, 0.42, 0.27)), (0.70, (0.52, 0.38, 0.33)), (1, (0.30, 0.31, 0.37))])
    s = np.hypot(D.x - L * 0.36, D.y - H * 0.50)
    m = P.meler(m, (0.74, 0.61, 0.36), P.lisse(7.2, 6.6, s) * (v > 0.415))
    m = P.meler(m, (0.68, 0.56, 0.36), np.clip(1 - np.abs(D.x - L * 0.36) / 6, 0, 1) * (v < 0.41) * (v > 0.19) * (np.sin(D.y * 3.4) > 0.1) * 0.6)
    ombre = (0.070, 0.080, 0.078)
    for x0, y0, hh, k in ((L * 0.80, H * 0.08, H * 0.62, 1), (L * 0.89, H * 0.06, H * 0.46, -1)):              # deux palmiers en ombre
        c = x0 + k * 3.0 * np.clip((D.y - y0) / hh, 0, 1) ** 2
        m = P.meler(m, ombre, D.couv(np.maximum(np.abs(D.x - c) - 0.62 + 0.28 * np.clip((D.y - y0) / hh, 0, 1), np.maximum(y0 - D.y, D.y - y0 - hh))))
        tx, ty = x0 + k * 3.0, y0 + hh
        for i in range(9):
            a = math.pi * (-0.10 + i * 0.15)
            px, py = tx, ty
            for t in range(6):                                        # palme qui retombe, plus large au milieu, bord dentelé
                qx, qy = px + 1.9 * math.cos(a), py + 1.9 * math.sin(a) - t * 0.42
                dent = 0.55 + 0.45 * np.abs(np.sin((D.x * math.sin(a) - D.y * math.cos(a)) * 0.6 + (D.x + D.y) * 2.3))
                m = P.meler(m, ombre, D.couv(D.seg(px, py, qx, qy) - (0.22 + 1.05 * math.sin(math.pi * (t + 0.6) / 6.4)) * dent))
                px, py = qx, qy
    dech = 0.47 + 0.10 * np.sin(D.x * 0.12) + 0.10 * v
    k = P.lisse(dech, dech + 0.012, n + f * 0.16)
    D.a = P.meler(D.a, (0.70, 0.68, 0.62), P.lisse(dech - 0.022, dech, n + f * 0.16) * (1 - k))
    D.a = P.meler(D.a, np.asarray(m) * (0.86 + 0.22 * P.bruit(h, w, D.k * 5, g + 4, 4))[..., None], k)
    D.a = P.meler(D.a, (0.20, 0.18, 0.14), P.lisse(0.58, 0.95, P.bruit(h, w, D.k * 2.5, g + 5, 3, 0.35, 7.0)) * 0.42)
    return D.rendu()


# ==================================================================== images : kiosque, escabeau
def _kiosque(h, w, L, H, g):
    """Panneau de kiosque : tôle vert sombre moulurée, filets dorés passés, vieilles affiches collées."""
    D = Dessin(h, w, L, H, soleil(h, w, (0.085, 0.165, 0.125), g, 0.4))
    D.bosse(D.rect(1.4, 1.4, L - 1.4, H * 0.36, 0.5), -0.5, 0.4)
    D.bosse(D.rect(1.4, H * 0.41, L - 1.4, H - 1.6, 0.5), -0.5, 0.4)
    D.eclairer(0.65, 0.8)
    for d in (D.rect(2.3, 2.3, L - 2.3, H * 0.36 - 0.9, 0.4), D.rect(2.3, H * 0.41 + 0.9, L - 2.3, H - 2.5, 0.4)):
        D.trait(d, 0.22, (0.46, 0.36, 0.17), 0.8)
    D.user(g, 0.40, 0.6, 0.6)
    for x0, y0, x1, y1, c in ((3.2, H * 0.46, L * 0.46, H * 0.86, (0.52, 0.44, 0.30)), (L * 0.52, H * 0.52, L - 3.4, H * 0.90, (0.36, 0.40, 0.42)), (L * 0.30, H * 0.44, L * 0.62, H * 0.60, (0.48, 0.24, 0.17))):
        d = D.rect(x0, y0, x1, y1) + (P.bruit(h, w, D.k * 2.4, int(x0 * 7) + g, 4) - 0.5) * 2.4
        D.a = P.meler(D.a, np.asarray(c) * (0.8 + 0.4 * P.bruit(h, w, D.k * 3, int(y0 * 3) + g, 4))[..., None], D.couv(d) * 0.92)
        for i in range(1, 5):
            D.peindre(np.maximum(np.maximum(np.abs(D.y - y1 + i * (y1 - y0) / 6) - 0.24, x0 + 1 - D.x), np.maximum(D.x - x1 + 1.6, d + 0.3)), (0.16, 0.15, 0.15), 0.6)
    return D.rendu()


def _revues(h, w, L, H, g):
    """Présentoir : revues et journaux jaunis, couvertures passées, sans titre lisible ; des vides."""
    D = Dessin(h, w, L, H, (0.070, 0.072, 0.075))
    r = np.random.default_rng(g)
    C = [(0.50, 0.17, 0.13), (0.20, 0.31, 0.40), (0.55, 0.45, 0.20), (0.26, 0.36, 0.24), (0.56, 0.53, 0.46), (0.42, 0.29, 0.38)]
    n, m = max(1, int(round(H / 5.4))), max(1, int(round(L / 3.7)))
    for j in range(n):
        for i in range(m):
            if r.random() < 0.20:
                continue
            x, y = (i + 0.5) * L / m + r.normal() * 0.12, (j + 0.48) * H / n
            d = P.d_rect(D.x + (D.y - y) * r.normal() * 0.05, D.y, x, y, L / m * 0.88, H / n * 0.86)
            c = np.asarray(C[int(r.integers(6))])
            D.a = P.meler(D.a, c * (0.75 + 0.45 * P.bruit(h, w, w / 6, g + i * 7 + j, 3))[..., None], D.couv(d))
            D.peindre(np.maximum(np.abs(D.y - y - H / n * 0.30) - 0.42, d + 0.25), np.clip(c * 0.4 + 0.42, 0, 1), 0.85)
            D.peindre(np.maximum(np.hypot(D.x - x, (D.y - y + 0.5) * 0.9) - 0.95, d + 0.2), np.clip(c * 1.35 + 0.08, 0, 1), 0.7)
        D.peindre(np.abs(D.y - (j * H / n + 0.12)) - 0.24, (0.36, 0.36, 0.34))
    return salir(D.a, g, 0.26)


def _rideau(h, w, L, H, g):
    """Rideau de fer : lames, serrure forcée, bas tordu."""
    D = Dessin(h, w, L, H, soleil(h, w, (0.42, 0.43, 0.42), g, 0.3))
    D.z += 0.55 * np.abs(np.sin(D.y * math.pi / 1.7))
    D.eclairer(0.7, 0.8)
    return D.user(g, 0.45, 0.8, 0.2, 0.9).rendu()


def _marche(h, w, L, H, g):
    """Marche d'escabeau : tôle à larmes usée, nez jaune."""
    D = Dessin(h, w, L, H, np.asarray(photo("DiamondPlate008C", h, w, 20, 30, 520)) * 0.80)
    D.a = P.meler(D.a, soleil(h, w, (0.50, 0.395, 0.105), g, 0.3), D.couv(D.y - H * 0.24))
    D.user(g, 0.5, 0.0, 0.3, 0.7)
    return salir(D.a, g, 0.3)


ENSEIGNE = panneau("enseigne", 90, 46, 2, _enseigne)
PRIX = panneau("prix", 70, 58, 2, _prix)
PROJECTEUR = panneau("projecteur", 12, 9, 4, _projecteur)
ECHELLE = panneau("echelle", 5, 40, 4, _echelle, troue=True)
FILET = panneau("filet", 54, 40, 3, _filet, troue=True, S=2)
AFFICHES = panneau("affiches", 24, 15, 5, _affiches)
RECLAME = panneau("reclame", 92, 48, 2.5, _reclame)
KIOSQUE = panneau("kiosque", 40, 30, 3, _kiosque)
REVUES = panneau("revues", 22, 16, 4, _revues)
RIDEAU = panneau("rideau", 30, 12, 3, _rideau)
MARCHE = panneau("marche", 22, 8, 3, _marche)


# ==================================================================== station-service
FERRAILLE = (0.40, 0.41, 0.41)


@grand("totem_station", 6, 11, 1)
def totem_station(m):
    """Totem de station-service sans marque : enseigne crevée, panneau de prix éteint, deux mâts sur leurs massifs de béton."""
    m.finition = dict(portee=12.0, regard=40.0)
    c = (0.44, 0.44, 0.43)
    for x in (17.0, 79.0):
        m.b(x - 2.2, 4.2, 5.8, x + 2.2, 128, 10.2, TOLE_USEE, sauf="bh", teinte=c, garde=True)
        m.b(x - 5.2, 0, 2.6, x + 5.2, 4.2, 13.4, TOLE, sauf="b", teinte=(0.55, 0.54, 0.51))
        if not m.niveau:
            m.b(x - 3.4, 4.2, 4.6, x + 3.4, 4.9, 11.4, TOLE_USEE, sauf="b", teinte=c)
    m.b(3, 127.6, 4.6, 93, 173.6, 11.4, TOLE_USEE, teinte=(0.50, 0.47, 0.42), f=ENSEIGNE, a=ENSEIGNE)
    m.b(1.8, 173.6, 3.6, 94.2, 175.6, 12.4, TOLE_USEE, teinte=(0.36, 0.11, 0.09))
    with m.t(rz=-0.8, pivot=(48, 126, 8)):                            # le panneau de prix a glissé d'un côté
        m.b(13, 66.5, 5.2, 83, 124.5, 11.0, TOLE_USEE, teinte=(0.17, 0.18, 0.19), f=PRIX, a=PRIX)
    if not m.niveau:
        m.tube([(66, 80, 11.2), (68, 60, 12.6), (66.5, 47, 12.0), (69, 38, 13.0)], 0.4, NOIR, 3)
        m.b(19.2, 17, 6.4, 22.0, 26, 9.8, TOLE_USEE, teinte=(0.45, 0.45, 0.43), sauf="g")
    touffe(m, 11.5, 9.4, 12, 9, 10)
    touffe(m, 85.0, 7.0, 12, 8, 60)
    m.couper(0, 48)
    for x in (17.0, 79.0):
        m.solide(x - 5.2, 0, 2.6, x + 5.2, 4.2, 13.4)
        m.solide(x - 2.2, 4.2, 5.8, x + 2.2, 68, 10.2)
    m.solide(12, 65.5, 5.2, 84, 125.5, 11.0)
    m.solide(3, 127.6, 4.6, 93, 175.6, 11.4)


# ==================================================================== stade
@grand("mat_stade", 3, 18, 1)
def mat_stade(m):
    """Mât d'éclairage de stade : fût conique, échelle, trois projecteurs dont un décroché, coffret au pied."""
    m.finition = dict(portee=10.0, regard=40.0)
    c, n = (0.46, 0.47, 0.47), (6, 4, 3)[m.niveau]
    Y = [0, 48, 96, 144, 192, 240, 274]
    r = lambda y: 3.1 - 1.5 * y / 274
    A = [[(24 + r(y) * math.cos(2 * math.pi * (i + 0.5) / n), y, 7.4 - r(y) * math.sin(2 * math.pi * (i + 0.5) / n)) for i in range(n)] for y in Y]
    for a, b in zip(A, A[1:]):
        m.anneau(a, b, TOLE_USEE, c)
    if not m.niveau:
        for a, b in zip(Y[:-1], Y[1:]):
            a = max(a, 14)
            u = (b - a) / 40 if b - a < 40 else 1
            for k in range(1 if b - a <= 40 else 2):
                y0, y1 = (a, b) if b - a <= 40 else ((a, a + 24), (a + 24, b))[k]
                v = (y1 - y0) / 40
                m.q([(26.4, y0, 3.4), (21.6, y0, 3.4), (21.6, y1, 3.4), (26.4, y1, 3.4)], ECHELLE, uv=[ECHELLE.abs(0, v), ECHELLE.abs(1, v), ECHELLE.abs(1, 0), ECHELLE.abs(0, 0)], double=True)
    m.b(17, 0, 0.8, 31, 5, 14.4, TOLE, sauf="b", teinte=(0.55, 0.54, 0.51))
    m.b(20.2, 5, 3.6, 27.8, 6, 11.2, TOLE_USEE, sauf="b", teinte=c)
    m.b(21.0, 17, 10.0, 27.0, 26, 13.4, TOLE_USEE, teinte=(0.40, 0.42, 0.40))
    m.b(3, 262, 6.0, 45, 265, 9.0, TOLE_USEE, teinte=c)
    m.b(9, 274, 6.4, 39, 276.4, 8.6, TOLE_USEE, teinte=c)
    for x, y, rx, rz in ((9.2, 258.0, 30, 0), (38.8, 258.0, 30, 0), (24.6, 272.0, 26, 0)):
        with m.t(x, y + (0 if x != 38.8 else -2.6), 10.2, rx=rx, rz=rz if x != 38.8 else -24):
            m.b(-6.2, -4.8, -2.6, 6.2, 4.8, 2.4, TOLE_USEE, teinte=(0.30, 0.31, 0.32), f=PROJECTEUR)
    m.solide(17, 0, 0.8, 31, 5, 14.4)
    m.solide(21, 5, 4.4, 27, 274, 10.4)
    m.solide(3, 250, 5, 45, 278, 14)


BLANC_BUT = (0.86, 0.86, 0.82)


def _but(m, ballon):
    """But de football, repère : poteaux sur la ligne z = 0, filet vers le fond, jeu vers l'avant."""
    r = 1.05
    m.dedans = 1                                                      # le filet se voit de loin
    if m.niveau == 2:
        for x0, y0, x1, y1 in ((1.9, 0, 4.1, 40), (107.9, 0, 110.1, 40), (4.1, 37.9, 107.9, 40)):
            m.q([(x0, y0, 0), (x1, y0, 0), (x1, y1, 0), (x0, y1, 0)], TOLE, BLANC_BUT, double=True)
        return
    for x in (3, 109):
        m.b(x - r, 0, -r, x + r, 38, r, TOLE_USEE, sauf="bh", teinte=BLANC_BUT, garde=True)
        m.tube([(x, 38.6, -r), (x, 36.4, -12.0), (x, 0.8, -26.8)], 0.7, TOLE_USEE, 3 if m.niveau else 4, teinte=BLANC_BUT)
    m.b(3 - r, 38, -r, 109 + r, 40.1, r, TOLE_USEE, teinte=BLANC_BUT, garde=True, sauf="" if not m.niveau else "gd")
    m.b(3, 0.2, -27.6, 109, 1.5, -26.2, TOLE_USEE, sauf="gd", teinte=BLANC_BUT)
    t = (1.0, 1.0, 0.97)
    for x0, x1, u0, u1 in ((3, 56, 0, 1), (56, 109, 1, 0)):
        m.q([(x0, 0.6, -26.6), (x1, 0.6, -26.6), (x1, 36.2, -12.0), (x0, 36.2, -12.0)], FILET, t, uv=[FILET.abs(u0, 1), FILET.abs(u1, 1), FILET.abs(u1, 0), FILET.abs(u0, 0)], double=True, libre=True)
        m.q([(x0, 36.2, -12.0), (x1, 36.2, -12.0), (x1, 38.4, -1.0), (x0, 38.4, -1.0)], FILET, t, uv=[FILET.abs(u0, 0.30), FILET.abs(u1, 0.30), FILET.abs(u1, 0), FILET.abs(u0, 0)], double=True, libre=True)
    for x in (3.0, 109.0):
        m.q([(x, 0.4, -26.6), (x, 0.4, -0.5), (x, 38.4, -0.5), (x, 36.2, -12.0)], FILET, t, uv=[FILET.abs(0.02, 1), FILET.abs(0.50, 1), FILET.abs(0.50, 0.02), FILET.abs(0.29, 0.06)], double=True, libre=True)
    m.dedans = 0
    if ballon and not m.niveau:
        with m.t(*ballon, rz=20, rx=15):
            A = [[(q * math.cos(2 * math.pi * i / 6), y, -q * math.sin(2 * math.pi * i / 6)) for i in range(6)] for q, y in ((0.9, -1.45), (1.75, -0.5), (1.75, 0.5), (0.9, 1.1))]
            for i, (a, b) in enumerate(zip(A, A[1:])):
                m.anneau(a, b, PLAST, (0.80, 0.78, 0.70) if i != 1 else (0.30, 0.30, 0.30))
            m.disque(A[-1], PLAST, (0.72, 0.70, 0.62))


@grand("but_football", 7, 3, 2)
def but_football(m):
    """But de football : peinture écaillée, filet déchiré, un ballon dégonflé resté dedans."""
    m.finition = dict(portee=8.0, dur=0.45)
    with m.t(0, 0, 13.4):
        _but(m, (72, 1.7, -19))
    touffe(m, 9, 13.0, 5, 6, 30)
    touffe(m, 103, -8.0, 10, 7, -20)
    touffe(m, 40, -11.0, 9, 5, 10)
    m.couper(0, 48, 96)
    for x in (3, 109):
        m.solide(x - 1.2, 0, 12.2, x + 1.2, 40, 14.6)
    m.solide(3, 37.6, 12.2, 109, 40, 14.6)


@grand("but_football_couche", 7, 2, 3)
def but_football_couche(m):
    """Le même, basculé vers l'avant : le cadre à plat dans l'herbe, le filet en tente au-dessus."""
    m.finition = dict(portee=8.0, dur=0.45)
    with m.t(0, 1.2, -26.6, rx=88.6):
        _but(m, None)
    touffe(m, 24, -8.0, 13, 9, 30)
    touffe(m, 66, 4.0, 14, 8, -20)
    touffe(m, 92, -16.0, 13, 10, 10)
    m.couper(0, 48, 96)
    m.solide(3, 0, 11.4, 109, 3.4, 14.4)
    for x in (3, 109):
        m.solide(x - 1.2, 0, -27, x + 1.2, 3.4, 14)


# ==================================================================== panneaux
GRIS_BOIS = (0.500, 0.450, 0.360)


@meuble("panneau_affichage", 2, 2, 1, son="bois", rendu="cutout_mipped", boites=[(2.4, 0, 6, 29.6, 31, 10)])
def panneau_affichage(m):
    """Panneau d'affichage de village : deux poteaux, petit toit, liège couvert d'avis passés."""
    for x in (2.6, 27.0):
        m.b(x, 0, 6.6, x + 2.4, 28.6, 9.0, BOIS_PEINT, sauf="b", teinte=GRIS_BOIS)
    m.b(5.0, 9.0, 7.0, 27.0, 26.0, 8.0, BOIS_PEINT, teinte=(0.42, 0.37, 0.29), sauf="gdf")
    m.q([(5.0, 10.2, 8.0), (27.0, 10.2, 8.0), (27.0, 24.8, 8.0), (5.0, 24.8, 8.0)], AFFICHES)
    for y in (9.0, 24.8):
        m.b(5.0, y, 8.0, 27.0, y + 1.2, 9.4, BOIS_PEINT, teinte=GRIS_BOIS, sauf="gda")
    for s in (1, -1):
        with m.t(16, 31.6, 7.8, rx=s * 33):
            z = sorted((0, s * 6.6))
            m.b(-15.55 - s * 0.05, -0.9, z[0], 15.55 + s * 0.05, 0, z[1], BOIS_PEINT, teinte=(0.36, 0.33, 0.255), sauf="a" if s > 0 else "f")
    with m.t(20.4, 13.6, 8.3, rz=9, rx=7):                            # une feuille qui se décolle, une autre au sol
        m.q([(-2.6, -3.6, 1.2), (2.6, -3.6, 0.9), (2.6, 0, 0), (-2.6, 0, 0)], PAPIER, double=True, libre=True)
    with m.t(9, 0.25, 12.2, ry=24):
        m.q([(-2.4, 0, 3.2), (2.4, 0, 3.2), (2.4, 0, -3.2), (-2.4, 0, -3.2)], PAPIER, (0.90, 0.88, 0.82), libre=True)
    touffe(m, 27.5, 8.0, 8, 7, 30)


@grand("panneau_publicitaire", 6, 5, 1)
def panneau_publicitaire(m):
    """Grand panneau au bord de la route : affiche de vacances en lambeaux, un morceau qui pend, passerelle et projecteurs."""
    m.finition = dict(portee=11.0, regard=36.0)
    c = (0.42, 0.42, 0.41)
    for x in (13.0, 80.0):
        m.b(x, 0, 3.6, x + 3.6, 77, 8.4, TOLE_USEE, sauf="bh", teinte=c, garde=True)
        m.b(x - 2.4, 0, 1.4, x + 6.0, 2.4, 10.6, TOLE, sauf="b", teinte=(0.55, 0.54, 0.51))
    m.b(2, 31, 8.4, 94, 79, 10.0, BOIS_PEINT, teinte=(0.40, 0.35, 0.28), f=RECLAME, a=(TOLE_USEE, (0.44, 0.43, 0.40)))
    for y in (40.0, 66.0) if not m.niveau else ():                    # traverses derrière
        m.b(3, y, 6.6, 93, y + 2.4, 8.4, TOLE_USEE, sauf="gdf", teinte=c)
    m.b(6, 26.6, 8.6, 90, 27.6, 15.4, GALVA, teinte=(0.62, 0.62, 0.61))
    for x in (13.8, 80.8):
        m.tube([(x + 1, 18.0, 8.2), (x + 1, 26.8, 14.6)], 0.9, TOLE_USEE, 4, teinte=c)
    for i, x in enumerate((20, 48, 76)):
        with m.t(x, 28.6, 14.0, rx=-52 if i != 1 else 20, rz=0 if i != 1 else 30):
            m.b(-3.2, -1.2, -1.4, 3.2, 1.8, 1.4, TOLE_USEE, teinte=(0.26, 0.27, 0.28), h=(PLAST, (0.60, 0.62, 0.60)))
    if m.niveau < 2:                                                  # lambeau décollé qui pend vers l'avant
        t = lambda u, v: RECLAME.abs(0.60 + u * 0.13, 0.05 + v * 0.42)
        L = [(58.0, 70.6, 10.3), (58.4, 61.0, 13.2), (59.6, 50.0, 12.6), (60.8, 42.6, 14.4)]
        for i, ((xa, ya, za), (xb, yb, zb)) in enumerate(zip(L, L[1:])):
            m.q([(xb, yb, zb), (xb + 9.5 - i * 1.4, yb + 1.0, zb - 0.4), (xa + 11.0 - i * 1.4, ya + 1.0, za - 0.2), (xa, ya, za)], RECLAME, (0.95, 0.95, 0.95),
                uv=[t(0, (i + 1) / 3), t(1, (i + 1) / 3), t(1, i / 3), t(0, i / 3)], double=True, libre=True)
    touffe(m, 21, 8.0, 14, 10, 20)
    touffe(m, 74, 6.0, 13, 9, -35)
    m.couper(0, 48)
    for x in (13.0, 80.0):
        m.solide(x, 0, 3.6, x + 3.6, 31, 8.4)
    m.solide(2, 31, 6.6, 94, 79, 10.2)
    m.solide(6, 26.6, 8.6, 90, 27.6, 15.4)


# ==================================================================== kiosque à journaux
VERT = (0.115, 0.205, 0.160)


@grand("kiosque_journaux", 3, 3, 3, son="metal")
def kiosque_journaux(m):
    """Kiosque à journaux : rideau de fer forcé, présentoirs encore garnis, toit de zinc, journaux au sol."""
    m.finition = dict(portee=12.0, dur=0.6)
    x0, x1, z0, z1, k = 3.0, 45.0, -28.0, 11.0, 8.0                   # murs ; k : pans coupés
    T = lambda e: [(x0 + k - e * 0.4, z1 + e), (x1 - k + e * 0.4, z1 + e), (x1 + e, z1 - k + e * 0.4), (x1 + e, z0 + k - e * 0.4), (x1 - k + e * 0.4, z0 - e), (x0 + k - e * 0.4, z0 - e),
                   (x0 - e, z0 + k - e * 0.4), (x0 - e, z1 - k + e * 0.4)]
    O = lambda e, y: [(x, y, z) for x, z in T(e)]
    m.anneau(O(1.0, 0), O(1.0, 2.6), TOLE, (0.40, 0.40, 0.38))        # socle
    if not m.niveau:
        A, B = O(1.0, 2.6), O(0, 2.6)
        for i in range(8):
            j = (i + 1) % 8
            m.q([A[i], A[j], B[j], B[i]], TOLE, (0.46, 0.46, 0.44))
    A, B = O(0, 2.6), O(0, 36.4)
    for i in range(1, 8):                                             # murs, sauf devant
        j = (i + 1) % 8
        l = math.dist(A[i], A[j])
        u = (0, 1) if l > 20 else (0.04, 0.40)
        m.q([A[i], A[j], B[j], B[i]], KIOSQUE, uv=[KIOSQUE.abs(u[0], 1), KIOSQUE.abs(u[1], 1), KIOSQUE.abs(u[1], 0), KIOSQUE.abs(u[0], 0)])
    a, b = x0 + k, x1 - k
    m.pan([(a, 2.6, z1), (b, 2.6, z1), (b, 14.0, z1), (a, 14.0, z1)], KIOSQUE, (0, a - 3, b + 3, 1, 2.6, 35))
    m.q([(a, 32.0, z1), (b, 32.0, z1), (b, 36.4, z1), (a, 36.4, z1)], TOLE, VERT)
    m.b(a - 1.6, 13.2, z1 - 6, b + 1.6, 14.4, z1 + 4.6, CHENE, teinte=(0.72, 0.68, 0.62), sauf="a")                 # comptoir
    # dedans : fond et côtés garnis, plafond sombre, rideau de fer resté à mi-hauteur
    m.q([(a, 14.0, z1 - 12), (b, 14.0, z1 - 12), (b, 34.6, z1 - 12), (a, 34.6, z1 - 12)], REVUES, (0.78, 0.78, 0.78))
    m.q([(a, 14.0, z1), (a, 14.0, z1 - 12), (a, 34.6, z1 - 12), (a, 34.6, z1)], REVUES, (0.60, 0.60, 0.60))
    m.q([(b, 14.0, z1 - 12), (b, 14.0, z1), (b, 34.6, z1), (b, 34.6, z1 - 12)], REVUES, (0.60, 0.60, 0.60))
    m.q([(a, 14.0, z1 - 5.9), (b, 14.0, z1 - 5.9), (b, 14.0, z1 - 12), (a, 14.0, z1 - 12)], NOIR, (1.3, 1.3, 1.2))
    m.q([(a, 34.6, z1 - 12), (b, 34.6, z1 - 12), (b, 34.6, z1), (a, 34.6, z1)], NOIR, (1.0, 1.0, 1.0))
    m.q([(a, 27.6, z1 - 0.6), (b, 24.8, z1 + 0.6), (b, 32.4, z1 - 0.4), (a, 32.4, z1 - 0.4)], RIDEAU, double=True)
    # présentoirs rabattus sur les pans coupés, étagère à terre
    for s in (1, -1):
        X = lambda v: 24 + s * v
        c, d = (X(21 - k + 0.6), z1 + 0.5), (X(21 + 0.5), z1 - k + 0.6)
        q = [(c[0], 9.0, c[1] + 0.3), (d[0] + s * 0.3, 9.0, d[1]), (d[0], 27.0, d[1]), (c[0], 27.0, c[1])]
        m.q(q if s > 0 else [q[1], q[0], q[3], q[2]], REVUES)
    # corniche, lambrequin, toit de zinc, lanterneau
    m.anneau(O(0, 36.4), O(2.6, 36.0), TOLE, (0.075, 0.135, 0.105))
    m.anneau(O(2.6, 36.0), O(2.6, 38.6), KIOSQUE, v0=0.02, v1=0.11)
    zinc = (0.60, 0.63, 0.64)
    S = lambda f, y: [(24 + (x - 24) * f, y, -8.5 + (z + 8.5) * f) for x, z in T(2.6)]
    m.anneau(S(1.0, 38.6), S(0.60, 42.6), GALVA, zinc)
    m.anneau(S(0.60, 42.6), S(0.20, 44.6), GALVA, zinc)
    if m.niveau < 2:
        m.cyl(24, 44.2, -8.5, 3.8, 46.2, 8, GALVA, r2=4.3, teinte=(0.42, 0.44, 0.45), dessus=False)
        m.cyl(24, 46.2, -8.5, 4.3, 48.2, 8, GALVA, r2=0.4, teinte=zinc, dessus=False)
    else:
        m.disque(S(0.20, 44.6), GALVA, zinc)
    # journaux : une pile ficelée devant, des feuilles au sol
    with m.t(39.0, 0, 12.6, ry=-18):
        m.b(-3.6, 0, -2.4, 3.6, 3.4, 2.4, PAPIER, sauf="b", teinte=(0.80, 0.77, 0.68))
        m.b(-0.3, -0.05, -2.45, 0.3, 3.45, 2.45, NOIR, sauf="bdg", teinte=(1.8, 1.7, 1.4))
    for x, z, r in ((14.0, 13.6, 20), (22.6, 13.2, -35)):
        with m.t(x, 0.22, z, ry=r):
            m.q([(-2.6, 0, 1.7), (2.6, 0, 1.7), (2.6, 0, -1.7), (-2.6, 0, -1.7)], PAPIER, (0.86, 0.83, 0.75), libre=True)
    m.solide(x0, 0, z0 + 5, x1, 38, z1 - 5)
    m.solide(x0 + 5, 0, z0, x1 - 5, 14.4, z1 + 1)
    m.solide(x0 + 5, 0, z0, x1 - 5, 38, z1 - 11)
    m.solide(x0, 35, z0, x1, 44, z1)
    m.solide(12, 44, -20, 36, 47, 4)


# ==================================================================== escabeau de piste
JAUNE = (0.660, 0.530, 0.170)


@grand("escabeau_piste", 2, 3, 4)
def escabeau_piste(m):
    """Escabeau roulant de hangar : cinq marches, plate-forme, garde-corps jaune, quatre roulettes. On y monte."""
    m.finition = dict(portee=8.0, dur=0.5)
    g, W0, W1 = (0.42, 0.42, 0.41), 4.6, 27.4
    M = [(6, 7.0), (12, -0.6), (18, -8.2), (24, -15.8)]               # marches : hauteur du dessus, bord de derrière
    for y, z in M:
        m.b(W0 + 0.8, y - 1.1, z - 0.6, W1 - 0.8, y, z + 7.0, TOLE_USEE, teinte=g, h=MARCHE, sauf="gd")
    m.b(W0, 28.8, -45, W1, 30, -15.8, TOLE_USEE, teinte=JAUNE, h=None)
    for z in (-15.8, -30.4):
        m.pan([(W0, 30, z), (W1, 30, z), (W1, 30, z - 14.6), (W0, 30, z - 14.6)], MARCHE, (0, W0, W1, 2, z + 4.5, z - 14.6))
    for s, x in ((-1, W0), (1, W1)):
        a, b = sorted((x, x - s * 0.9))
        P0, P1 = (3.0, 15.0), (30.0, -17.6)                           # limons : plats inclinés
        for xx, v in ((a - 0.12, -1), (b + 0.12, 1)):
            q = [(xx, P0[0], P0[1]), (xx, P1[0], P1[1]), (xx, P1[0] - 3.4, P1[1]), (xx, P0[0] - 1.8, P0[1] - 3.0)]
            m.q(q if v < 0 else [q[1], q[0], q[3], q[2]], TOLE_USEE, JAUNE)
        for z in (-16.6, -44.0):                                      # montants
            m.b(a, 4.4 if not m.niveau else 0.4, z - 0.6, b, 28.8, z + 0.6, TOLE_USEE, sauf="bh", teinte=JAUNE, garde=True)
        m.b(a, 3.0, -44.6, b, 4.4, 13.0, TOLE_USEE, teinte=JAUNE, garde=m.niveau == 1, sauf="" if not m.niveau else "fa")
        n = 4 if not m.niveau else 3
        m.tube([(x, 4.4, -17.4), (x, 28.8, -43.4)], 0.45, TOLE_USEE, 3, teinte=JAUNE)
        m.tube([(x, 6.0, 11.6), (x, 23.4, 11.0), (x, 46.4, -16.4), (x, 46.4, -44.0), (x, 30.0, -44.0)], 0.62, TOLE_USEE, n, teinte=JAUNE)
        m.tube([(x, 30.0, -16.4), (x, 45.8, -16.4)], 0.56, TOLE_USEE, n, teinte=JAUNE)
        m.tube([(x, 38.0, -17.1), (x, 38.0, -43.3)], 0.45, TOLE_USEE, 3, teinte=JAUNE)
        for z in (9.6, -42.0):
            with m.t(x - s * 0.4, 1.9, z, rz=90):
                m.cyl(0, -0.8, 0, 1.9, 0.8, 7, NOIR, dessus=NOIR, dessous=NOIR, teinte=(1.2, 1.2, 1.2))
            m.b(min(x - s * 1.4, x + s * 0.6), 2.2, z - 0.7, max(x - s * 1.4, x + s * 0.6), 3.0, z + 0.7, TOLE_USEE, sauf="hb", teinte=g)
    for y in (46.4, 38.0):
        m.tube([(W0, y, -44.0), (W1, y, -44.0)], 0.55, TOLE_USEE, 3, teinte=JAUNE)
    m.b(W0 + 0.9, 3.1, -44.5, W1 - 0.9, 4.3, -43.5, TOLE_USEE, teinte=JAUNE, sauf="gd")
    with m.t(20.5, 30.0, -38.5, ry=30):                               # caisse à outils oubliée là-haut
        m.b(-4.2, 0, -2.0, 4.2, 3.6, 2.0, TOLE_USEE, sauf="b", teinte=(0.46, 0.10, 0.075))
        m.tube([(-1.8, 3.6, 0), (-1.4, 4.9, 0), (1.4, 4.9, 0), (1.8, 3.6, 0)], 0.25, NOIR, 3)
    y0 = 0
    for y, z in M:
        m.solide(W0, y0, z - 0.6, W1, y, z + 7.0)
        y0 = y - 6
    m.solide(W0, 26, -45, W1, 30, -15.8)
    m.solide(W0, 0, -45, W1, 4.4, -43)
    for x in (W0, W1):
        m.solide(x - 0.8, 30, -44.6, x + 0.8, 46.8, -16)
        m.solide(x - 0.8, 0, -45, x + 0.8, 26, -16)
    m.solide(W0, 30, -44.8, W1, 46.8, -43.4)


enseignes.ranger()
