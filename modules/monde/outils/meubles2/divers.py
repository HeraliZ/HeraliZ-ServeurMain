"""Fauteuils de théâtre et de cinéma (deux cents par salle : le moins de faces possible, tout le reste est dans l'image), salle de sport,
prison, station polaire."""
import math

import numpy as np

from dessin import Dessin
from planches import CHROME, DRAP, GALVA, INOX, NOIR, NOYER, P, PLAST, SKAI, TISSU, TOLE, TOLE_USEE, Planche, Troue, photo, salir, xy

LISTE = []


def meuble(*a, **k):
    def d(f):
        LISTE.append((f, a, k))
        return f
    return d


divers = Planche("divers", 512, 256)
VELOURS = (0.300, 0.046, 0.053)


def panneau(nom, L, H, dens, f, S=3, troue=False):
    """Image d'un panneau de L x H points de modèle ; f(hauteur, largeur, L, H, graine) la peint."""
    g = sum(map(ord, nom)) % 900 + 7
    p = lambda h, w: f(h, w, L, H, g)
    return divers(nom, int(round(L * dens)), int(round(H * dens)), Troue(p) if troue else p, dens, fit=True, S=S)


def _velours(h, w, g):
    """Velours : poil couché par plages, brillant là où on s'est frotté."""
    a = P.plat(h, w, VELOURS)
    n = P.bruit(h, w, w / 2.5, g, 4) - 0.5
    a = a * (1 + n * 0.55 + P.grain(h, w, g + 1, 0.9) * 0.035)[..., None]
    return np.clip(a, 0, 1)


def _dossier(h, w, L, H, g):
    """Dossier : velours capitonné en trois côtes, passepoil, haut lustré par les têtes."""
    D = Dessin(h, w, L, H, _velours(h, w, g))
    for x in (L * 0.335, L * 0.665):
        D.z -= 0.75 * np.exp(-((D.x - x) / 0.42) ** 2)
    D.z += 0.9 * np.clip(1 - np.abs(((D.x / L * 3) % 1) - 0.5) * 2, 0, 1) ** 0.5
    d = np.minimum(np.minimum(D.x, L - D.x), H - D.y)
    D.z += 0.5 * np.exp(-((d - 0.55) / 0.30) ** 2)
    D.eclairer(0.55, 0.8)
    D.a = P.meler(D.a, np.asarray(VELOURS, np.float32) * 1.5 + 0.03, P.lisse(0.72, 0.98, D.y / H + (P.bruit(h, w, w / 4, g + 3, 3) - 0.5) * 0.3) * 0.55)
    D.a = P.meler(D.a, (0.42, 0.37, 0.30), P.lisse(0.62, 0.92, P.bruit(h, w, w / 5, g + 5, 4)) * 0.22)
    return D.rendu()


def _dessous_assise(h, w, L, H, g):
    """Assise relevée : on voit sa coque, galbée, et le velours qui la borde."""
    D = Dessin(h, w, L, H, _velours(h, w, g))
    c = D.rect(1.3, 1.2, L - 1.3, H - 1.7, 1.4)
    b = np.asarray(photo("Wood076", h, w, 30, 10, 500)) * np.asarray((0.80, 0.62, 0.52), np.float32)
    D.a = P.meler(D.a, b, D.couv(c))
    D.bosse(c, 0.65, 0.5)
    D.z += 0.6 * np.exp(-((D.y - H + 0.9) / 0.5) ** 2)
    for x in (2.6, L - 2.6):
        D.rivet(x, 2.4, 0.45)
    D.eclairer(0.6, 0.8)
    D.rayer(g, 8, 0.10, 5)
    return salir(D.a, g + 4, 0.16)


def _coque(h, w, L, H, g):
    """Dos du dossier : coque de bois sombre, plaque de numéro illisible, chewing-gum séché."""
    b = np.asarray(photo("Wood076", h, w, 90, 40, 620)) * np.asarray((0.74, 0.58, 0.50), np.float32)
    D = Dessin(h, w, L, H, b)
    D.bosse(D.rect(0.7, 0.4, L - 0.7, H - 0.8, 1.0), 0.45, 0.5)
    D.bosse(D.rect(L / 2 - 1.5, H * 0.70, L / 2 + 1.5, H * 0.70 + 1.5, 0.3), 0.35, 0.2)
    D.eclairer(0.55, 0.8)
    D.peindre(D.rect(L / 2 - 1.3, H * 0.70 + 0.2, L / 2 + 1.3, H * 0.70 + 1.3, 0.2), (0.56, 0.47, 0.27))
    D.peindre(D.rect(L / 2 - 0.55, H * 0.70 + 0.45, L / 2 - 0.1, H * 0.70 + 1.05, 0.1), (0.16, 0.12, 0.07))
    D.peindre(D.rect(L / 2 + 0.1, H * 0.70 + 0.45, L / 2 + 0.55, H * 0.70 + 1.05, 0.1), (0.16, 0.12, 0.07))
    D.peindre(D.rond(L * 0.23, H * 0.30, 0.28), (0.56, 0.46, 0.45), 0.8)
    D.rayer(g, 12, 0.10, 5)
    return salir(D.a, g + 4, 0.22, 0.25)


def _joue(h, w, L, H, g):
    """Joue de fonte peinte en noir, liserés dorés passés ; en haut, l'accoudoir."""
    D = Dessin(h, w, L, H, P.peinture(h, w, (0.115, 0.110, 0.108), g, 0.02))
    D.bosse(D.rect(1.2, 1.4, L - 1.2, H - 2.3, 1.2), -0.45, 0.35)
    D.bosse(D.rect(2.4, 2.6, L - 2.4, H - 3.5, 0.9), 0.35, 0.35)
    D.eclairer(0.8, 0.8)
    t = np.abs(D.rect(1.9, 2.1, L - 1.9, H - 3.0, 1.0)) - 0.11
    D.peindre(t, (0.46, 0.35, 0.16), 0.75)
    D.a = P.meler(D.a, _velours(h, w, g + 9), D.couv(H - 1.6 - D.y))
    return salir(D.a, g + 4, 0.20, 0.35)


def _mousse(h, w, L, H, g):
    """Assise arrachée : velours fendu, mousse jaunie, deux ressorts."""
    D = Dessin(h, w, L, H, _velours(h, w, g))
    q = (P.bruit(h, w, D.k * 1.6, g + 1, 4) - 0.5) * 2.6
    d = D.poly((L * 0.18, H * 0.30), (L * 0.70, H * 0.12), (L * 0.88, H * 0.66), (L * 0.36, H * 0.86)) + q
    m = P.rampe(np.clip(P.bruit(h, w, D.k * 0.8, g + 2, 4) * 1.2 - 0.1, 0, 1), [(0, (0.24, 0.185, 0.11)), (0.5, (0.46, 0.385, 0.245)), (1, (0.62, 0.55, 0.39))])
    D.a = P.meler(D.a, m, D.couv(d))
    D.bosse(d, -0.7, 0.5)
    D.z += (P.bruit(h, w, D.k * 1.2, g + 6, 3) - 0.5) * 0.9
    D.eclairer(0.6, 0.8)
    for x, y in ((L * 0.46, H * 0.44), (L * 0.68, H * 0.52)):
        for r in (0.45, 0.85, 1.2):
            D.a = P.meler(D.a, (0.40, 0.36, 0.31), D.couv(np.abs(np.hypot(D.x - x, (D.y - y) * 1.25) - r) - 0.11) * 0.9)
    return salir(D.a, g + 4, 0.18)


DOSSIER = panneau("dossier_velours", 14.4, 10.6, 5, _dossier)
DESSOUS_ASSISE = panneau("dessous_assise", 13.6, 9.6, 5, _dessous_assise)
COQUE = panneau("coque_dos", 14.4, 10.6, 4, _coque)
JOUE = panneau("joue", 10.5, 10.4, 5, _joue)
MOUSSE = panneau("mousse", 13.6, 9.6, 5, _mousse)
VELOURS_NU = panneau("velours_nu", 14, 5, 4, lambda h, w, L, H, g: _velours(h, w, g))


def _joues(m, droite=True, coussin=True):
    """Deux joues de demi-épaisseur : bord à bord, deux fauteuils partagent un accoudoir."""
    for s, x0, x1 in ((-1, 0.0, 0.95), (1, 15.05, 16.0)):
        z0, z1, zb = 2.6, 13.0, 11.4
        ax = (2, z1, z0, 1, 0, 10.4)
        p = lambda x: [(x, 0, zb), (x, 0, z0), (x, 10.4, z0), (x, 10.4, z1)]
        a, b = p(x1), p(x0)
        m.pan(a, JOUE, ax)
        m.pan([b[1], b[0], b[3], b[2]], JOUE, ax)
        m.q([(x0, 0, zb), (x1, 0, zb), (x1, 10.4, z1), (x0, 10.4, z1)], TOLE, (0.14, 0.135, 0.13))
        m.q([(x1, 0, z0), (x0, 0, z0), (x0, 10.4, z0), (x1, 10.4, z0)], TOLE, (0.14, 0.135, 0.13))
        if s < 0 or coussin:
            m.q([(x0, 10.4, z1), (x1, 10.4, z1), (x1, 10.4, z0), (x0, 10.4, z0)], VELOURS_NU, (1.25, 1.2, 1.2))
        else:
            m.q([(x0, 10.4, z1), (x1, 10.4, z1), (x1, 10.4, z0), (x0, 10.4, z0)], NOYER, (0.9, 0.85, 0.8))


def _dos(m):
    """Dossier aux coins arrondis, dessiné droit : x 0,95..15,05, y 0..10,6, épais de 1,7."""
    c = [(0.95, 0), (15.05, 0), (15.05, 8.8), (13.2, 10.6), (2.8, 10.6), (0.95, 8.8)]
    f, a = [(x, y, 1.7) for x, y in c], [(x, y, 0.0) for x, y in c]
    ax = (0, 0.8, 15.2, 1, 0, 10.6)
    for i in ((0, 1, 2, 5), (5, 2, 3, 4)):
        m.pan([f[j] for j in i], DOSSIER, ax)
        m.pan([a[j] for j in (i[1], i[0], i[3], i[2])], COQUE, ax)
    for i, j in ((2, 3), (3, 4), (4, 5)):
        m.q([f[i], a[i], a[j], f[j]], VELOURS_NU, (1.15, 1.1, 1.1))


@meuble("fauteuil_spectacle", son="laine", boites=[(0, 0, 2.4, 16, 10.4, 12.4), (0.9, 10.4, 1.0, 15.1, 16, 4.4)])
def fauteuil_spectacle(m):
    """Fauteuil de théâtre ou de cinéma, assise relevée."""
    m.finition = dict(dur=0.5)
    _joues(m)
    with m.t(0, 5.5, 3.2, rx=-9):
        _dos(m)
    with m.t(0, 4.3, 5.5, rx=-13):
        m.b(1.2, 0, 0, 14.8, 9.2, 2.6, VELOURS_NU, sauf="ab", f=DESSOUS_ASSISE)


@meuble("fauteuil_spectacle_casse", son="laine", boites=[(0, 0, 2.4, 16, 10.4, 11), (0.9, 10.4, 0.2, 15.1, 15, 4.4)])
def fauteuil_spectacle_casse(m):
    """Le même, abîmé : dossier de travers, assise arrachée par terre, mousse à l'air."""
    m.finition = dict(dur=0.5)
    _joues(m, coussin=False)
    with m.t(0.2, 4.7, 3.6, rx=-15, rz=-5, pivot=(8, 0, 0)):
        _dos(m)
    with m.t(1.5, 2.1, 4.6, rx=19, ry=7, pivot=(6.8, 0, 4)):
        m.b(0, 0, 0, 13.4, 2.4, 9.4, VELOURS_NU, sauf="", h=MOUSSE, b=NOIR)
    m.tube([(1.2, 5.6, 6.2), (6.5, 5.2, 6.6), (14.8, 5.6, 6.2)], 0.35, TOLE, 3, teinte=(0.36, 0.35, 0.33))


# ==================================================================== sport, prison, station : images
def _tapis_roulant(h, w, L, H, g):
    """Bande de course : caoutchouc usé au milieu, ligne passée."""
    D = Dessin(h, w, L, H, (0.075, 0.076, 0.080))
    D.a = D.a * (1 + P.grain(h, w, g, 0.8) * 0.10)[..., None]
    D.a = P.meler(D.a, (0.215, 0.212, 0.205), P.lisse(3.6, 0.6, np.abs(D.x - L / 2)) * (0.35 + 0.5 * P.bruit(h, w, w / 2, g + 1, 4)))
    D.peindre(np.abs(D.x - L / 2) - 0.14, (0.42, 0.41, 0.37), 0.55)
    D.joint(D.y - H * 0.63, 0.16, 0.3)
    D.eclairer(0.5, 0.5)
    return salir(D.a, g + 2, 0.22)


def _console(h, w, L, H, g):
    """Console éteinte : écran noir fendu, touches, plots des mains."""
    D = Dessin(h, w, L, H, P.peinture(h, w, (0.215, 0.220, 0.230), g, 0.02))
    e = D.rect(L * 0.26, H * 0.44, L * 0.74, H * 0.90, 0.35)
    D.bosse(e, -0.4, 0.2)
    D.eclairer(0.6, 0.8)
    D.verre(e, g, (0.030, 0.036, 0.034), 0.5)
    D.fissures(e, L * 0.60, H * 0.68, g + 1, 9, 3.0, 0.16)
    for i in range(5):
        D.peindre(D.rect(L * (0.12 + i * 0.155), H * 0.14, L * (0.12 + i * 0.155) + 1.15, H * 0.29, 0.2), ((0.42, 0.10, 0.08), (0.52, 0.52, 0.50), (0.52, 0.52, 0.50), (0.52, 0.52, 0.50), (0.14, 0.34, 0.20))[i])
    return salir(D.a, g + 2, 0.24)


def _sac(h, w, L, H, g):
    """Sac de frappe déroulé : cuir rouge sombre, coutures, bande d'adhésif grise autour du milieu, une entaille. u : tour."""
    a, _ = P.cuir(h, w, g, (0.130, 0.028, 0.030), (0.300, 0.075, 0.070), 8.0)
    D = Dessin(h, w, L, H, a)
    for y in (H * 0.10, H * 0.90):
        D.joint(D.y - y, 0.18, 0.4)
        D.a = P.meler(D.a, (0.50, 0.44, 0.33), D.couv(np.maximum(np.abs(D.y - y - 0.45) - 0.07, np.abs((D.x % 0.9) - 0.45) - 0.24)) * 0.8)
    D.joint(D.x - L * 0.30, 0.18, 0.4)
    D.eclairer(0.6, 0.7)
    t = 0.5 * np.sin(D.x * 2 * math.pi / L)
    for y, e in ((H * 0.44, 1.35), (H * 0.54, 1.2)):
        d = np.abs(D.y - y - t) - e
        D.a = P.meler(D.a, np.asarray((0.47, 0.475, 0.47)) * (0.82 + 0.35 * P.bruit(h, w, w / 5, g + 3, 4, 3, 0.6))[..., None], D.couv(d))
        D.trait(d, 0.12, (0.22, 0.22, 0.22), 0.6)
    c = D.seg(L * 0.62, H * 0.24, L * 0.66, H * 0.37) - 0.22
    D.peindre(c - 0.18, (0.52, 0.44, 0.30))
    D.peindre(c, (0.045, 0.030, 0.025))
    D.a = P.meler(D.a, (0.42, 0.36, 0.28), P.lisse(0.52, 0.86, P.bruit(h, w, w / 4, g + 5, 4)) * 0.28)
    return D.rendu()


def _plateau_scelle(h, w, L, H, g):
    """Plateau d'acier : rayures gravées à la main, traits de comptage, ronds de gobelet."""
    a = P.brosse(h, w, g, [(0, (0.22, 0.23, 0.24)), (0.5, (0.44, 0.45, 0.46)), (1, (0.68, 0.69, 0.70))], 0.52, 0.07)
    D = Dessin(h, w, L, H, a)
    D.bosse(D.rect(0.5, 0.5, L - 0.5, H - 0.5, 0.9), 0.3, 0.35)
    D.eclairer(0.5, 0.6)
    D.rayer(g, 40, 0.16, 5)
    for i in range(3):
        for j in range(5):
            x, y = 3.0 + i * 2.3 + j * 0.34, 14.6 - i * 0.2
            D.peindre((D.seg(x, y, x + 0.05, y + 1.3) if j < 4 else D.seg(x - 1.45, y + 0.3, x - 0.1, y + 1.05)) - 0.055, (0.13, 0.13, 0.14), 0.85)
    for x, y, q in ((13.4, 5.0, 1.15), (14.6, 6.4, 1.15), (5.0, 4.6, 1.0)):
        D.trait(D.rond(x, y, q), 0.14, (0.27, 0.24, 0.19), 0.5)
    return salir(D.a, g + 2, 0.22)


def _telephone(h, w, L, H, g):
    """Poste mural : berceau vide, fente à pièces, touches usées, notice déchirée."""
    D = Dessin(h, w, L, H, P.peinture(h, w, (0.150, 0.165, 0.180), g, 0.03))
    D.bosse(D.rect(0.25, 0.25, L - 0.25, H - 0.25, 0.5), 0.3, 0.3)
    D.bosse(D.rect(0.8, H - 3.6, 2.5, H - 1.0, 0.3), -0.55, 0.25)
    D.bosse(D.rect(0.9, 1.0, L - 0.9, 2.5, 0.3), -0.5, 0.2)
    D.eclairer(0.7, 0.8)
    for i in range(3):
        for j in range(4):
            d = D.rect(3.05 + i * 1.02, 3.6 + j * 0.98, 3.85 + i * 1.02, 4.35 + j * 0.98, 0.14)
            D.peindre(d, (0.55, 0.555, 0.55))
            D.peindre(D.rond(3.45 + i * 1.02, 3.98 + j * 0.98, 0.13), (0.14, 0.14, 0.15), 0.8)
    D.peindre(D.rect(3.2, H - 2.1, 5.6, H - 1.2, 0.1), (0.58, 0.56, 0.48))
    D.peindre(D.rect(3.2, H - 1.75, 5.1, H - 1.6), (0.30, 0.29, 0.27), 0.8)
    D.peindre(D.rect(0.9, 3.9, 1.35, 5.8, 0.15), (0.02, 0.02, 0.022))
    D.peindre(D.rect(1.3, 1.25, L - 1.3, 2.2, 0.2), (0.025, 0.025, 0.028))
    D.rayer(g, 14, 0.14, 3)
    return salir(D.a, g + 1, 0.26, 0.2)


def _matelas(h, w, L, H, g):
    """Matelas brûlé vu de dessus : toile rayée, grandes brûlures bordées de brun, ressorts dans les trous."""
    D = Dessin(h, w, L, H, P.plat(h, w, (0.60, 0.575, 0.505)))
    D.a = P.meler(D.a, (0.215, 0.275, 0.345), D.couv(np.abs((D.x % 2.0) - 1.0) - 0.22) * 0.85)
    for x in np.arange(2.2, L, 3.2):
        for y in np.arange(2.4, H, 4.0):
            D.z -= 0.8 * np.exp(-(np.hypot(D.x - x, D.y - y) / 0.8) ** 2)
    D.z += (P.bruit(h, w, D.k * 5, g, 3) - 0.5) * 1.4
    D.eclairer(0.5, 0.6)
    b = P.bruit(h, w, D.k * 3.4, g + 2, 5) - 0.5
    d = np.minimum(np.hypot((D.x - L * 0.62) / 5.6, (D.y - H * 0.60) / 8.6), np.hypot((D.x - L * 0.22) / 3.4, (D.y - H * 0.20) / 4.4)) - 1 + b * 1.15
    D.a = P.meler(D.a, (0.330, 0.215, 0.120), P.lisse(0.46, 0.05, d) * 0.85)
    D.a = P.meler(D.a, (0.060, 0.048, 0.040), P.lisse(0.16, -0.10, d))
    t = P.lisse(-0.36, -0.46, d)
    D.a = P.meler(D.a, (0.028, 0.025, 0.024), t)
    s = np.hypot((D.x % 2.1) - 1.05, ((D.y % 2.1) - 1.05) * 1.1)
    for q in (0.42, 0.75):
        D.a = P.meler(D.a, (0.27, 0.215, 0.165), D.couv(np.abs(s - q) - 0.10) * t * 0.9)
    D.a = P.meler(D.a, (0.36, 0.35, 0.33), P.lisse(0.62, 0.80, P.bruit(h, w, D.k * 1.3, g + 4, 4)) * P.lisse(0.12, -0.1, d) * 0.5)
    return D.rendu()


def _suie(h, w, L, H, g):
    """Trace de suie au sol, bords irréguliers (image découpée)."""
    D = Dessin(h, w, L, H, (0.060, 0.055, 0.050))
    D.a = D.a * (0.75 + 0.6 * P.bruit(h, w, w / 5, g, 4))[..., None]
    d = np.maximum(np.abs(D.x - L / 2) / (L / 2), np.abs(D.y - H / 2) / (H / 2)) - 0.80 + (P.bruit(h, w, D.k * 2.4, g + 1, 5) - 0.5) * 0.62
    return D.a, (d < 0).astype(np.float32)


def _carottes(h, w, L, H, g):
    """Rangée de carottes de glace vues par le bout : tubes clairs, glace bleutée à bulles, étiquettes ; un tube vide."""
    D = Dessin(h, w, L, H, (0.045, 0.052, 0.060))
    n = 5
    for i in range(n):
        x, y, r = (i + 0.5) * L / n, H / 2, H / 2 - 0.25
        d = np.hypot(D.x - x, D.y - y)
        D.a = P.meler(D.a, (0.62, 0.68, 0.70), D.couv(d - r))
        D.a = P.meler(D.a, (0.30, 0.36, 0.40), D.couv(d - r + 0.30))
        if i == 3:
            D.a = P.meler(D.a, (0.045, 0.055, 0.065), D.couv(d - r + 0.48))
            continue
        gl = np.asarray((0.60, 0.74, 0.80)) * (0.80 + 0.40 * P.bruit(h, w, D.k * 1.4, g + i, 4))[..., None] + 0.10 * P.lisse(0.60, 0.72, P.bruit(h, w, D.k * 0.5, g + 9 + i, 3))[..., None]
        D.a = P.meler(D.a, np.clip(gl, 0, 1), D.couv(d - r + 0.48))
        D.a = P.meler(D.a, (0.93, 0.97, 0.98), D.couv(np.hypot(D.x - x + 0.7, (D.y - y - 0.8) * 1.6) - 0.42) * 0.5)
        D.peindre(D.rect(x - 0.85, y - r + 0.15, x + 0.85, y - r + 1.05, 0.1), (0.80, 0.76, 0.52) if i % 2 else (0.80, 0.80, 0.77))
        D.peindre(D.rect(x - 0.6, y - r + 0.5, x + 0.5, y - r + 0.68), (0.2, 0.2, 0.22), 0.8)
    return D.a


def _carotte(h, w, L, H, g):
    """Une carotte dans son tube, déroulée : couches annuelles, une bande de cendre, reflet. u : tour, v : longueur."""
    y = np.linspace(0, 1, h, dtype=np.float32)[:, None] * np.ones((1, w), np.float32)
    n = P.bruit(h, w, h / 3, g, 4, 3.0, 0.5)
    a = P.rampe(np.clip(0.5 + 0.35 * np.sin(y * 44 + n * 5) + (n - 0.5) * 0.7, 0, 1), [(0, (0.40, 0.55, 0.62)), (0.5, (0.60, 0.73, 0.78)), (1, (0.84, 0.90, 0.92))])
    a = P.meler(a, (0.20, 0.20, 0.21), P.lisse(0.022, 0.006, np.abs(y - 0.56 - (n - 0.5) * 0.03)) * 0.8)
    x = np.linspace(0, 1, w, dtype=np.float32)[None, :]
    r = np.exp(-((x - 0.28) / 0.05) ** 2) * 0.35 + np.exp(-((x - 0.72) / 0.03) ** 2) * 0.18
    return np.clip(a * (0.82 + 0.25 * np.sin(x * math.pi))[..., None] + r[..., None], 0, 1)


BANDE_COURSE = panneau("bande_course", 10, 24, 4, _tapis_roulant)
CONSOLE = panneau("console", 11.4, 4.8, 6, _console)
SAC = panneau("sac_frappe", 23, 17, 4, _sac)
PLATEAU = panneau("plateau_scelle", 20, 20, 4, _plateau_scelle)
TELEPHONE = panneau("telephone", 6.6, 10, 7, _telephone)
MATELAS = panneau("matelas_brule", 14, 29, 4, _matelas, S=2)
SUIE = panneau("suie", 16, 32, 2.5, _suie, troue=True)
CAROTTES = panneau("carottes", 28.6, 5.72, 5, _carottes)
CAROTTE = panneau("carotte", 8, 12, 4, _carotte)


# ==================================================================== sport
@meuble("tapis_course", 1, 1, 2, son="plastique", boites=[(1.2, 0, -15, 14.8, 3, 14.6), (1.2, 3, -15.4, 14.8, 16, -11)])
def tapis_course(m):
    """Tapis de course arrêté : bande usée, console éteinte et fendue, clé de sécurité qui pend. On y monte par devant."""
    g, n = (0.27, 0.275, 0.29), (1.5, 1.5, 1.55)
    m.b(1.4, 0.5, -14.6, 3.0, 2.6, 14.4, PLAST, sauf="b", teinte=g)
    m.b(13.0, 0.5, -14.6, 14.6, 2.6, 14.4, PLAST, sauf="b", teinte=g)
    m.pan([(3.0, 2.1, 13.6), (13.0, 2.1, 13.6), (13.0, 2.1, -10.4), (3.0, 2.1, -10.4)], BANDE_COURSE, (0, 3, 13, 2, 13.6, -10.4))
    m.q([(3.0, 0.7, 14.1), (13.0, 0.7, 14.1), (13.0, 2.1, 13.6), (3.0, 2.1, 13.6)], NOIR, n)
    # capot du moteur, arrondi
    P4 = [(2.6, -9.6), (4.9, -11.0), (5.3, -14.0), (0.6, -15.4)]
    for (ya, za), (yb, zb) in zip(P4, P4[1:]):
        m.q([(1.4, ya, za), (14.6, ya, za), (14.6, yb, zb), (1.4, yb, zb)], PLAST, (0.36, 0.365, 0.38))
    for s, x in ((-1, 1.4), (1, 14.6)):
        q = [(x, 2.6, -14.85), (x, 2.6, -9.6), (x, 4.9, -11.0), (x, 5.3, -14.0)]
        m.q(q if s < 0 else [q[1], q[0], q[3], q[2]], PLAST, (0.33, 0.335, 0.35))
    # montants, mains courantes, console
    for x in (2.2, 13.8):
        m.tube([(x, 2.4, -12.2), (x, 13.4, -14.2)], 0.62, TOLE, 4, teinte=(0.40, 0.405, 0.41))
        m.tube([(x, 11.6, -13.9), (x, 11.2, -5.0), (x, 9.6, -3.6)], 0.55, NOIR, 4, teinte=n, bouts=True)
    with m.t(8, 13.2, -13.6, rx=-28):
        m.b(-5.7, -2.2, -0.9, 5.7, 2.6, 0.9, PLAST, teinte=(0.25, 0.255, 0.27), f=CONSOLE)
    m.tube([(8.6, 11.6, -12.0), (9.2, 9.2, -11.6), (9.0, 7.2, -11.7)], 0.12, PLAST, 3, teinte=(0.55, 0.10, 0.08))
    m.b(8.5, 6.2, -12.1, 9.5, 7.3, -11.4, PLAST, teinte=(0.55, 0.10, 0.08), sauf="a")


@meuble("banc_musculation", 1, 1, 2, son="metal", boites=[(4.6, 0, -12, 11.4, 8.4, 11.4), (0.2, 9, -12, 15.8, 16, -5.4)])
def banc_musculation(m):
    """Banc et barre chargée sur ses crochets, revêtement fendu ; un haltère par terre."""
    c = (0.33, 0.335, 0.345)
    m.coussin(5.0, 6.8, -9.6, 11.0, 8.5, 11.2, SKAI, r=0.55, teinte=(0.16, 0.16, 0.17), sauf="")
    m.q([(7.0, 8.53, 3.4), (9.4, 8.53, 4.0), (9.0, 8.53, 1.0), (7.6, 8.53, 0.8)], TISSU, (0.72, 0.62, 0.42))          # mousse à nu
    m.b(7.2, 5.6, -8.6, 8.8, 6.8, 9.8, TOLE, sauf="h", teinte=c)
    for z, x0, x1 in ((9.0, 3.4, 12.6), (-8.6, 2.2, 13.8)):
        m.b(x0, 0, z - 0.7, x1, 1.3, z + 0.7, TOLE, sauf="b", teinte=c)
        m.b(7.3, 1.3, z - 0.6, 8.7, 5.6, z + 0.6, TOLE, sauf="hb", teinte=c)
    for x in (3.3, 12.7):
        m.b(x - 0.65, 1.3, -9.2, x + 0.65, 14.6, -7.9, TOLE, sauf="b", teinte=c)
        m.q([(x - 0.65, 12.0, -7.9), (x + 0.65, 12.0, -7.9), (x + 0.65, 13.2, -6.3), (x - 0.65, 13.2, -6.3)], TOLE, c, double=True)
    # barre et disques
    m.tube([(0.2, 13.0, -7.1), (15.8, 13.0, -7.1)], 0.36, CHROME, 5, bouts=True)
    for x0, x1 in ((1.0, 2.3), (13.7, 15.0)):
        with m.t(x0, 13.0, -7.1, rz=-90):
            m.cyl(0, 0, 0, 3.0, x1 - x0, 8, NOIR, teinte=(1.35, 1.35, 1.4), dessous=True)
    with m.t(12.4, 1.15, 13.4, ry=28):
        m.tube([(-2.6, 0, 0), (2.6, 0, 0)], 0.34, CHROME, 4)
        for x in (-2.6, 1.3):
            with m.t(x, 0, 0, rz=-90):
                m.cyl(0, 0, 0, 1.15, 1.3, 6, NOIR, teinte=(1.35, 1.35, 1.4), dessous=True)


@meuble("sac_frappe", 1, 2, 1, son="laine", boites=[(4.2, 3, 4.2, 11.8, 21, 11.8), (6.8, 0, 0.6, 9.2, 31, 2.8), (1.4, 0, 0.6, 14.6, 1.4, 13.6)])
def sac_frappe(m):
    """Sac de frappe sur son pied d'acier lesté de fonte (il tient partout, quelle que soit la hauteur du plafond), réparé à l'adhésif, qui perd son sable."""
    N, fer, fonte = 10, (0.255, 0.26, 0.27), (1.5, 1.5, 1.55)
    # pied : deux longerons, traverse arrière, montant, potence et sa jambe de force
    for x in (1.6, 12.8):
        m.b(x, 0, 2.6, x + 1.6, 1.2, 13.4, TOLE_USEE, sauf="ba", teinte=fer)
    m.b(1.6, 0, 0.8, 14.4, 1.2, 2.6, TOLE_USEE, sauf="b", teinte=fer)
    m.b(7.1, 1.2, 0.8, 8.9, 31.0, 2.6, TOLE_USEE, sauf="b", teinte=fer)
    m.b(7.1, 29.4, 2.6, 8.9, 31.0, 9.4, TOLE_USEE, sauf="a", teinte=fer)
    m.tube([(8, 23.6, 2.5), (8, 29.6, 6.6)], 0.62, TOLE_USEE, 4, teinte=fer)
    for x, h in ((3.6, 1.5), (12.4, 2.4)):                            # disques de fonte posés sur la traverse
        m.cyl(x, 1.2, 1.9 + 0.8, 1.9, 1.2 + h, 8, NOIR, teinte=fonte)
    with m.t(8, 0, 8, rz=2.0, pivot=(0, 30, 0)):
        c = lambda y, r: [(r * math.cos(2 * math.pi * (i + 0.5) / N), y, -r * math.sin(2 * math.pi * (i + 0.5) / N)) for i in range(N)]
        m.anneau(c(3.4, 3.62), c(20.4, 3.62), SAC)
        m.disque(c(20.4, 3.62), SKAI, (0.20, 0.055, 0.055))
        m.disque(c(3.4, 3.62), SKAI, (0.16, 0.045, 0.045), dessous=True)
        for i in range(4):
            a = math.pi / 4 + i * math.pi / 2
            m.tube([(3.1 * math.cos(a), 20.3, 3.1 * math.sin(a)), (0, 27.2, 0)], 0.17, CHROME, 3, libre=True)
        m.tube([(0, 27.0, 0), (0, 29.6, 0)], 0.30, CHROME, 4, libre=True)


# ==================================================================== prison
@meuble("table_scellee", 2, 1, 2, son="metal", boites=[(6, 11.6, -10, 26, 13.2, 10), (13.4, 0, -2.6, 18.6, 11.6, 2.6), (0.2, 0, -3.6, 6.6, 8.6, 3.6), (25.4, 0, -3.6, 31.8, 8.6, 3.6),
                                                       (12.4, 0, 9.2, 19.6, 8.6, 15.8), (12.4, 0, -15.8, 19.6, 8.6, -9.2)])
def table_scellee(m):
    """Table de prison scellée au sol, quatre tabourets soudés, gobelet et plateau abandonnés."""
    a = (0.44, 0.45, 0.46)
    m.b(6, 12.0, -10, 26, 13.0, 10, INOX, sauf="b", h=PLATEAU)
    m.b(14.2, 0.5, -1.8, 17.8, 12.0, 1.8, TOLE, sauf="hb", teinte=a)
    m.b(12.2, 0, -3.8, 19.8, 0.6, 3.8, TOLE_USEE, sauf="b", teinte=a)
    for k in range(4):
        with m.t(16, 0, 0, ry=90 * k):
            m.b(1.8, 3.0, -0.75, 12.6, 4.4, 0.75, TOLE, sauf="gb", teinte=a)
            m.b(11.6, 4.4, -0.75, 13.0, 7.4, 0.75, TOLE, sauf="hb", teinte=a)
            m.cyl(12.2, 7.4, 0, 3.5, 8.5, 8, INOX, dessous=False)
    with m.t(20.4, 13.0, 4.0, ry=17):
        m.b(-3.6, 0, -2.6, 3.6, 0.5, 2.6, INOX, sauf="b", teinte=(0.92, 0.92, 0.92))
        m.cyl(-1.6, 0.5, 0.4, 0.8, 2.3, 7, PLAST, r2=0.95, teinte=(0.60, 0.42, 0.16), dessus=NOIR)


@meuble("telephone_mural", 1, 1, 1, son="plastique", appui="mur", boites=[(4.6, 1, 0, 11.4, 14, 3.6)], traverse=True)
def telephone_mural(m):
    """Téléphone mural, le combiné pend au bout de son fil blindé."""
    t = (0.165, 0.180, 0.195)
    m.b(4.2, 2.8, 0, 11.8, 14.6, 0.7, TOLE_USEE, sauf="a", teinte=(0.40, 0.41, 0.42))
    m.b(4.7, 4.0, 0.7, 11.3, 14.0, 3.0, PLAST, sauf="a", teinte=t, f=TELEPHONE)
    for y in (11.9, 9.6):                                            # crochets du combiné
        m.b(5.1, y, 3.0, 6.6, y + 0.6, 3.9, PLAST, sauf="a", teinte=t)
    m.tube([(5.6, 4.2, 2.0), (5.0, 2.6, 2.6), (7.2, 1.5, 3.0), (9.4, 3.6, 2.9), (9.9, 6.2, 3.4)], 0.24, CHROME, 4, libre=True)
    with m.t(10.0, 6.1, 3.6, rz=192, rx=6):
        m.b(-0.55, 0.9, -0.5, 0.55, 4.4, 0.4, PLAST, teinte=t, sauf="hb")
        for y in (0.0, 4.2):
            m.b(-0.85, y, -0.6, 0.85, y + 1.3, 1.0, PLAST, teinte=t)


@meuble("matelas_brule", 1, 1, 2, rendu="cutout_mipped", son="laine", boites=[(1.0, 0, -14.4, 15, 2.8, 14.4)])
def matelas_brule(m):
    """Matelas noirci à plat, un coin fondu, traces de suie autour."""
    m.pan([(0.1, 0.12, 15.9), (15.9, 0.12, 15.9), (15.9, 0.12, -15.9), (0.1, 0.12, -15.9)], SUIE, (0, 0, 16, 2, 16, -16))
    x0, x1, z0, z1, y = 1.2, 14.8, -14.3, 14.3, 2.7
    b, n = (0.50, 0.47, 0.41), (0.16, 0.135, 0.115)
    ax = (0, x0, x1, 2, z1, z0)
    # dessus en trois pans, affaissé au milieu ; coin arrière gauche fondu
    zs = [z1, 4.0, -5.0, z0]
    ys = [y, y - 0.7, y - 0.9, y - 0.2]
    for za, zb, ya, yb in zip(zs, zs[1:], ys, ys[1:]):
        m.pan([(x0 + 0.6, ya, za), (x1 - 0.6, ya, za), (x1 - 0.6, yb, zb), (x0 + 0.6, yb, zb)], MATELAS, ax)
        m.q([(x1, 0.2, za), (x1, 0.2, zb), (x1 - 0.6, yb, zb), (x1 - 0.6, ya, za)], DRAP, b if za > 0 else n)
        m.q([(x0, 0.2, zb), (x0, 0.2, za), (x0 + 0.6, ya, za), (x0 + 0.6, yb, zb)], DRAP, b if zb > -6 else n)
    m.q([(x0, 0.2, z1 + 0.3), (x1, 0.2, z1 + 0.3), (x1 - 0.6, y, z1), (x0 + 0.6, y, z1)], DRAP, b)
    m.q([(x1, 0.2, z0 - 0.3), (x0, 0.2, z0 - 0.3), (x0 + 0.6, ys[-1], z0), (x1 - 0.6, ys[-1], z0)], DRAP, n)
    # couverture carbonisée, roulée dans un coin
    with m.t(10.2, 2.4, 9.6, ry=24):
        m.coussin(-4.2, 0, -2.6, 4.0, 1.9, 2.4, TISSU, r=0.9, teinte=(0.135, 0.115, 0.10))
    m.q([(4.6, 2.75, 13.6), (8.6, 2.78, 14.4), (8.0, 2.2, 7.4), (3.4, 2.3, 8.4)], TISSU, (0.20, 0.165, 0.135))


@meuble("douche_murale", 1, 2, 1, son="metal", appui="mur", boites=[(5, 14, 0, 11, 31, 5)], traverse=True)
def douche_murale(m):
    """Douche au mur, sans bac : colonne, pommeau entartré, mitigeur à deux volants, porte-savon, bonde au sol."""
    m.tube([(8, 17.2, 1.0), (8, 28.6, 1.0), (8, 30.2, 2.2), (8, 29.4, 5.4)], 0.42, CHROME, 5, libre=True)
    with m.t(8, 28.9, 5.9, rx=24):
        m.cyl(0, -0.9, 0, 2.05, 0.5, 9, INOX, r2=0.8, dessus=False, dessous=NOIR, teinte=(0.92, 0.91, 0.86), libre=True)
    m.b(4.6, 16.2, 0, 11.4, 17.6, 1.7, INOX, sauf="a", libre=True)
    for x, c in ((5.6, (0.50, 0.12, 0.10)), (10.4, (0.13, 0.24, 0.46))):
        with m.t(x, 16.9, 1.7, rx=90):
            m.cyl(0, 0, 0, 0.95, 1.3, 7, CHROME, libre=True)
            m.disque([(0.42 * math.cos(2 * math.pi * i / 6), 1.34, -0.42 * math.sin(2 * math.pi * i / 6)) for i in range(6)], PLAST, c, libre=True)
    m.b(3.4, 21.0, 0, 6.6, 21.5, 2.2, INOX, sauf="a", libre=True)
    m.b(4.0, 21.5, 0.5, 6.0, 22.2, 1.7, PLAST, sauf="b", teinte=(0.80, 0.72, 0.55), libre=True)
    m.q([(5.6, 0.10, 10.4), (10.4, 0.10, 10.4), (10.4, 0.10, 5.6), (5.6, 0.10, 5.6)], INOX, (0.62, 0.61, 0.57))
    for i in range(3):
        m.q([(6.2, 0.14, 9.5 - i * 1.6), (9.8, 0.14, 9.5 - i * 1.6), (9.8, 0.14, 8.9 - i * 1.6), (6.2, 0.14, 8.9 - i * 1.6)], NOIR)


# ==================================================================== station polaire
@meuble("rack_carottes", 2, 2, 1, son="metal", boites=[(0.6, 0, 1.6, 31.4, 30.4, 14.4)])
def rack_carottes(m):
    """Étagère de carottes de glace : tubes rangés par le bout, deux tirés, un posé dessus."""
    a = (0.50, 0.53, 0.55)
    for x in (0.7, 30.1):
        for z in (1.8, 13.0):
            m.b(x, 0, z, x + 1.2, 30.2, z + 1.2, GALVA, sauf="b", teinte=a)
    for k, y in enumerate((1.6, 8.6, 15.6, 22.6, 29.2)):
        m.b(1.0, y, 1.9, 31.0, y + 0.7, 14.1, GALVA, sauf="gd" if k < 4 else "", teinte=a)
        if k == 4:
            continue
        # la rangée de tubes : le bout devant, le dessus ondulé dans l'ombre
        fl = k % 2 == 1
        ax = (0, 1.7, 30.3, 1, y + 0.75, y + 6.4) if not fl else (0, 30.3, 1.7, 1, y + 0.75, y + 6.4)
        m.pan([(1.9, y + 0.75, 13.4), (30.1, y + 0.75, 13.4), (30.1, y + 6.4, 13.4), (1.9, y + 6.4, 13.4)], CAROTTES, ax)
        for s, x in ((-1, 1.9), (1, 30.1)):
            q = [(x, y + 0.75, 2.4), (x, y + 0.75, 13.4), (x, y + 6.0, 13.4), (x, y + 6.0, 2.4)]
            uv = [CAROTTE.abs(*p) for p in ((0.15, 0), (0.15, 1), (0.6, 1), (0.6, 0))]
            m.q(q if s < 0 else [q[1], q[0], q[3], q[2]], CAROTTE, (0.62, 0.66, 0.70), uv=uv if s < 0 else [uv[1], uv[0], uv[3], uv[2]])
        m.q([(1.9, y + 6.2, 13.4), (30.1, y + 6.2, 13.4), (30.1, y + 6.2, 2.4), (1.9, y + 6.2, 2.4)], GALVA, (0.40, 0.47, 0.52))
    N = 8
    def tube(x, y, z0, z1, r=2.45):
        c = lambda z: [(x + r * math.cos(2 * math.pi * i / N), y + r * math.sin(2 * math.pi * i / N), z) for i in range(N)]
        A, B = c(z0), c(z1)
        for i in range(N):
            j = (i + 1) % N
            m.q([B[i], A[i], A[j], B[j]], CAROTTE, uv=[CAROTTE.abs(*p) for p in ((i / N, 1), (i / N, 0.55), ((i + 1) / N, 0.55), ((i + 1) / N, 1))])
        m.disque(B, INOX, (0.80, 0.92, 0.98))
    tube(13.1, 11.9, 13.45, 15.8)
    tube(24.6, 18.9, 13.45, 15.9)


divers.ranger()
