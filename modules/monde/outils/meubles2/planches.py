"""Planches d'images des meubles : rangement automatique et matières communes (bois, tôle, tissu, plastique...).

Les matières « neutres » (claires, presque sans couleur) servent à tout : c'est la teinte des sommets qui les colore. Les bois et
les métaux partent de matières photo libres (CC0, ambientCG), lues dans le dossier MATIERES ; le reste est calculé.
"""
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ICI = Path(__file__).resolve().parent
RACINE = ICI.parents[3]
sys.path.insert(0, str(RACINE / "modules/boutique/outils/tables"))
import peinture as P  # noqa: E402  (aides de dessin partagées avec les tables du casino)
from atelier import Image2  # noqa: E402

MARGE = 2


class Planche:
    """Images rangées par hauteur sur une planche ; chaque peintre reçoit (h, l) déjà agrandis de S et rend couleur (et transparence)."""

    def __init__(self, nom, larg=512, haut=512):
        self.nom, self.larg, self.haut, self.l = nom, larg, haut, []

    def __call__(self, nom, l, h, peintre, dens=4.0, fit=False, fil=False, S=3):
        im = Image2(nom, self.nom, (0, 0, l, h), (self.larg, self.haut), dens, fit, fil)
        self.l.append((im, peintre, S))
        return im

    def ranger(self):
        x = y = ligne = 0
        for im, _, _ in sorted(self.l, key=lambda t: (-t[0].pose[3], -t[0].pose[2])):
            _, _, l, h = im.pose
            if x + l + 2 * MARGE > self.larg:
                x, y, ligne = 0, y + ligne, 0
            if y + h + 2 * MARGE > self.haut:
                raise SystemExit("planche %s pleine : %s ne rentre pas" % (self.nom, im.nom))
            im.pose = (x + MARGE, y + MARGE, l, h)
            x, ligne = x + l + 2 * MARGE, max(ligne, h + 2 * MARGE)
        self.rempli = (y + ligne) / self.haut
        return self

    def peindre(self, chemin):
        a = np.zeros((self.haut, self.larg, 4), np.float32)
        for im, peintre, S in self.l:
            x, y, l, h = im.pose
            r = peintre(h * S, l * S)
            c, al = r if isinstance(r, tuple) else (r, None)
            c = P.reduire(np.clip(c, 0, 1), l, h) if al is None else _reduire_alpha(np.clip(c, 0, 1), al, l, h)
            if al is None:
                c = np.dstack([c, np.ones((h, l), np.float32)])
            # bords prolongés : pas de voisin qui bave quand l'image est vue de loin
            c = np.pad(c, ((MARGE, MARGE), (MARGE, MARGE), (0, 0)), mode="edge")
            a[y - MARGE:y + h + MARGE, x - MARGE:x + l + MARGE] = c
        trou = bool((a[..., 3] < 0.5).any() and any(isinstance(p, Troue) for _, p, _ in self.l))
        im = Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8))
        if not trou:
            im = im.convert("RGB")
        chemin.parent.mkdir(parents=True, exist_ok=True)
        im.save(chemin, optimize=True)


class Troue:
    """Peintre d'image trouée (rend couleur et transparence)."""

    def __init__(self, f):
        self.f = f

    def __call__(self, h, l):
        return self.f(h, l)


def _reduire_alpha(c, al, l, h):
    """Réduction sans liseré : la couleur du bord vient des points pleins ; transparence franche (0 ou 1)."""
    r = P.reduire(c * al[..., None], l, h)
    k = P.reduire(al[..., None], l, h)[..., 0]
    out = np.where(k[..., None] > 0.02, r / np.maximum(k, 0.02)[..., None], 0)
    plein = k > 0.5
    # couleur étendue autour des formes (sinon un liseré noir apparaît de loin)
    for _ in range(6):
        v = [np.roll(plein, d, a) for d, a in ((1, 0), (-1, 0), (1, 1), (-1, 1))]
        o = [np.roll(out, d, a) for d, a in ((1, 0), (-1, 0), (1, 1), (-1, 1))]
        n = sum(x.astype(np.float32) for x in v)
        m = sum(x * y[..., None] for x, y in zip(o, v)) / np.maximum(n, 1)[..., None]
        neuf = ~plein & (n > 0)
        out[neuf] = m[neuf]
        plein |= neuf
    return np.dstack([np.clip(out, 0, 1), (k > 0.5).astype(np.float32)])


# ==================================================================== aides
def photo(nom, h, w, x=0, y=0, larg=1024, tourne=False):
    """Morceau d'une matière photo CC0, en couleurs."""
    if tourne:
        return np.transpose(photo(nom, w, h, x, y, larg), (1, 0, 2))
    for motif in ("%s_1K-JPG_Color.jpg", "%s_Color.jpg"):
        f = P.MATIERES / nom / (motif % nom)
        if f.exists():
            im = Image.open(f).convert("RGB")
            haut = int(larg * h / w)
            t = Image.new("RGB", (larg, haut))
            for i in range(-1, larg // im.width + 2):
                for j in range(-1, haut // im.height + 2):
                    t.paste(im, (i * im.width - x % im.width, j * im.height - y % im.height))
            return np.asarray(t.resize((w, h), Image.LANCZOS), np.float32) / 255
    raise SystemExit("matière %s absente : donner le dossier MATIERES" % nom)


def neutre(a, moyenne=0.80, contraste=1.0):
    """Photo ramenée à une matière claire et presque sans couleur."""
    g = a.mean(-1)
    g = (g - P.flouter(g, max(g.shape) / 7)) * contraste
    c = a / np.maximum(a.mean((0, 1)), 1e-3)
    c = 1 + (c / np.maximum(c.mean(-1, keepdims=True), 1e-3) - 1) * 0.25
    return np.clip((moyenne + g)[..., None] * c, 0, 1)


def teinter(a, rgb, moyenne=None):
    m = a.mean((0, 1)) if moyenne is None else moyenne
    return np.clip(a / np.maximum(m, 1e-3) * np.asarray(rgb, np.float32), 0, 1)


def xy(h, w):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    return (xx + 0.5) / w, (yy + 0.5) / h


def salir(a, graine, force=0.10, bas=0.0, couleur=(0.30, 0.26, 0.20)):
    """Crasse légère : voile irrégulier, un peu plus en bas si demandé. Jamais de taches franches."""
    h, w = a.shape[:2]
    m = P.lisse(0.45, 0.95, P.bruit(h, w, max(h, w) / 2.5, graine, 4)) * force
    if bas:
        m = m + bas * np.linspace(0, 1, h, dtype=np.float32)[:, None] ** 3
    return P.meler(a, np.asarray(couleur, np.float32) * a.mean() * 1.6, np.clip(m, 0, 0.8))


def rayures(a, graine, n=14, force=0.10, long=0.35):
    """Fines rayures claires et sombres, dans tous les sens."""
    h, w = a.shape[:2]
    r = np.random.default_rng(graine)
    from PIL import ImageDraw
    for signe in (1, -1):
        im = Image.new("L", (w, h), 0)
        d = ImageDraw.Draw(im)
        for _ in range(n):
            x, y, t, l = r.random() * w, r.random() * h, r.random() * math.pi, (0.2 + r.random()) * long * w
            d.line([(x, y), (x + l * math.cos(t), y + l * math.sin(t) * 0.5)], fill=int(70 + r.random() * 150), width=1 + int(r.random() * h / 260))
        m = P.flouter(np.asarray(im, np.float32) / 255, 0.7)
        a = np.clip(a + signe * force * m[..., None], 0, 1)
    return a


def relief(a, e, clair=0.10, sombre=0.22):
    """Arêtes d'une pièce vue de face : haut éclairé, bas et côtés dans l'ombre (e = largeur, en points)."""
    h, w = a.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    b = lambda d: np.clip(1 - d / e, 0, 1) ** 1.5
    s = np.maximum(b(h - 1 - yy), np.maximum(b(xx), b(w - 1 - xx)) * 0.8) * sombre
    return np.clip(a * (1 - s[..., None]) + (b(yy) * clair)[..., None], 0, 1)


def pave(a, x, y, l, h, f=None, teinte=None, ombre=0.45, e=2.0, r=0.0, saillie=True):
    """Pose un panneau (coins arrondis r) sur une image : ombre portée autour, couleur ou fonction de couleur dedans ; coordonnées 0..1."""
    H, W = a.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = P.d_rect(xx + 0.5, yy + 0.5, (x + l / 2) * W, (y + h / 2) * H, l * W, h * H, r * W)
    if saillie:
        o = P.d_rect(xx + 0.5, yy + 0.5, (x + l / 2) * W, (y + h / 2) * H + e * 0.8, l * W, h * H, r * W)
        a = a * (1 - ombre * np.clip(1 - np.maximum(o, 0) / (e * 1.6), 0, 1) * (d > 0))[..., None]
    dedans = a if f is None and teinte is None else (P.plat(H, W, teinte) if f is None else f)
    if saillie:
        g = np.gradient(np.clip(-d, 0, e), axis=0) / 1.0
        dedans = np.clip(dedans * (1 + 0.22 * g[..., None]), 0, 1)
    else:                                                            # creux : ombre en haut, dedans
        g = np.clip(1 - ((yy + 0.5) - y * H) / (e * 2.5), 0, 1)
        dedans = dedans * (1 - ombre * g)[..., None]
    return P.meler(a, dedans, P.plein(d, 1.0))


# ==================================================================== matières communes
def _bois(nom, rgb, larg, graine, contraste=1.0, reflet=0.05):
    def f(h, w):
        a = photo(nom, h, w, graine * 211, graine * 97, larg)
        m = a.mean((0, 1))
        a = np.clip((a - m) * contraste + m, 0, 1)
        a = teinter(a, rgb, m)
        return np.clip(salir(a, graine, 0.10) + reflet * (P.bruit(h, w, w / 2, graine + 3, 2) - 0.5)[..., None], 0, 1)
    return f


def _tole(graine=5, rouille=0.0):
    def f(h, w):
        a = P.peinture(h, w, (0.82, 0.82, 0.81), graine, 0.022)
        a = salir(a, graine + 1, 0.16)
        a = rayures(a, graine + 2, 16, 0.07, 0.25)
        if rouille:
            n = P.bruit(h, w, w / 7, graine + 4, 5)
            m = P.lisse(1 - rouille, 1 - rouille + 0.05, n)
            r = photo("Rust009", h, w, 40, 90, 700) * 0.85
            a = P.meler(a, a * 0.55, np.clip(P.flouter(m, 2.2) * 1.2 - m, 0, 1) * 0.8)
            a = P.meler(a, r, m)
        return a
    return f


def _email(h, w):
    a = P.peinture(h, w, (0.90, 0.90, 0.875), 21, 0.012)
    return salir(a, 22, 0.13, 0.0, (0.42, 0.36, 0.25))


def _inox(h, w):
    a = P.brosse(h, w, 31, [(0, (0.24, 0.25, 0.26)), (0.5, (0.52, 0.53, 0.54)), (1, (0.84, 0.85, 0.86))], 0.56, 0.07)
    return rayures(salir(a, 32, 0.10), 33, 14, 0.07)


def _chrome(h, w):
    """u = tour du tube."""
    t = P.cylindre(w, None, ((0.16, 0.07, 0.62), (0.55, 0.12, 0.22), (0.84, 0.05, 0.30)), 0.30)[None, :] * np.ones((h, 1), np.float32)
    t = t + (P.bruit(h, w, w / 2, 41, 3) - 0.5) * 0.10
    return P.rampe(np.clip(t, 0, 1), [(0, (0.10, 0.105, 0.11)), (0.35, (0.36, 0.37, 0.38)), (0.7, (0.66, 0.67, 0.68)), (1, (0.95, 0.95, 0.94))])


def _plast(h, w):
    a = P.plat(h, w, (0.80, 0.80, 0.79)) * (1 + (P.bruit(h, w, w / 2, 51, 3)[..., None] - 0.5) * 0.08) + P.grain(h, w, 52, 0.8)[..., None] * 0.012
    return rayures(salir(a, 53, 0.14), 54, 8, 0.05)


def _noir(h, w):
    a = P.plat(h, w, (0.095, 0.095, 0.10)) * (1 + (P.bruit(h, w, w / 2, 61, 3)[..., None] - 0.5) * 0.35) + P.grain(h, w, 62, 0.8)[..., None] * 0.008
    return a


def _tissu(graine=71, fils=3.0, plis=0.16):
    def f(h, w):
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        tr = 0.5 + 0.25 * np.sin(xx * 2 * math.pi / fils) * np.sign(np.sin(yy * math.pi / fils)) + 0.25 * np.sin(yy * 2 * math.pi / fils) * np.sign(np.sin(xx * math.pi / fils))
        n = P.bruit(h, w, w / 3, graine, 4, 0.8, 1.6) - 0.5
        g = P.grain(h, w, graine + 1, 0.9)
        a = 0.80 + (tr - 0.5) * 0.10 + n * plis * 2 + g * 0.02
        return salir(np.repeat(np.clip(a, 0, 1)[..., None], 3, 2), graine + 2, 0.12)
    return f


def _drap(h, w):
    """Drap froissé : plis doux éclairés d'un côté."""
    r = np.zeros((h, w), np.float32)
    for k in range(5):
        n = P.bruit(h, w, w / (1.6 + k), 80 + k, 2, 1.5, 0.8)
        r += np.abs(n - 0.5) * (0.9 / (1 + k * 0.5))
    r = P.flouter(r, w / 120)
    gy, gx = np.gradient(r)
    l = np.clip((gy * 0.8 + gx * 0.6) * w / 9, -1, 1)
    a = 0.84 + l * 0.17 + (P.bruit(h, w, w / 2, 90, 3) - 0.5) * 0.10
    return salir(np.repeat(np.clip(a, 0, 1)[..., None], 3, 2), 91, 0.16)


def _skai(h, w):
    a, rel = P.cuir(h, w, 95, (0.62, 0.62, 0.61), (0.98, 0.98, 0.97), 9.0)
    return salir(np.clip(a * 1.02, 0, 1), 96, 0.12)


def _papier(h, w):
    a = P.plat(h, w, (0.86, 0.845, 0.79)) * (1 + (P.bruit(h, w, w / 2, 101, 3)[..., None] - 0.5) * 0.10)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    r = np.random.default_rng(102)
    for i in range(9):
        y, l = (0.12 + i * 0.09) * h, (0.45 + 0.4 * r.random()) * w
        if i % 4 == 3:
            continue
        m = P.trait(yy - y, h * 0.022, 1.2) * (xx > w * 0.10) * (xx < w * 0.10 + l) * (P.bruit(h, w, w / 14, 110 + i, 1, 1, 9) > 0.40)
        a = P.meler(a, (0.28, 0.28, 0.32), m * 0.62)
    return a


def _terre(h, w):
    n = P.bruit(h, w, w / 5, 121, 5)
    a = P.rampe(np.clip(n * 1.2 - 0.1 + P.grain(h, w, 122, 0.9) * 0.10, 0, 1), [(0, (0.075, 0.052, 0.036)), (0.5, (0.185, 0.130, 0.088)), (1, (0.33, 0.245, 0.170))])
    return a


def _terracuite(h, w):
    a = P.plat(h, w, (0.60, 0.315, 0.205)) * (1 + (P.bruit(h, w, w / 3, 131, 4, 3, 0.7)[..., None] - 0.5) * 0.26) + P.grain(h, w, 132, 1.0)[..., None] * 0.014
    return salir(a, 133, 0.22, 0.0, (0.72, 0.66, 0.56))


def _stratifie(h, w):
    a = P.plat(h, w, (0.80, 0.79, 0.765)) + P.grain(h, w, 141, 0.9)[..., None] * 0.009 + (P.bruit(h, w, w / 2, 142, 2)[..., None] - 0.5) * 0.045
    return rayures(salir(a, 143, 0.07), 144, 10, 0.045)


def _verre(h, w):
    """Vitre vue de près : fond sombre et bleuté, reflets en biais, un peu de poussière."""
    u, v = xy(h, w)
    d = (u + v * 0.55) % 1.55
    k = 0.10 + 0.20 * np.exp(-((d - 0.42) / 0.09) ** 2) + 0.11 * np.exp(-((d - 0.62) / 0.035) ** 2) + 0.12 * np.exp(-((d - 1.2) / 0.13) ** 2)
    k = k + (P.bruit(h, w, w / 2, 151, 4) - 0.5) * 0.06 + 0.05 * v ** 3
    return P.rampe(np.clip(k * 1.7, 0, 1), [(0, (0.055, 0.070, 0.075)), (0.5, (0.30, 0.36, 0.37)), (1, (0.74, 0.80, 0.80))])


def _carton(h, w):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    a = P.plat(h, w, (0.585, 0.445, 0.300)) * (1 + (P.bruit(h, w, w / 3, 161, 4)[..., None] - 0.5) * 0.16)
    return a * (1 + 0.025 * np.sin(yy * 2 * math.pi / 7))[..., None]


def _galva(h, w):
    n = P.bruit(h, w, w / 6, 171, 3)
    q = np.round(n * 7) / 7
    a = P.rampe(np.clip(0.52 + (q - 0.5) * 0.45 + (P.bruit(h, w, w / 2, 172, 3) - 0.5) * 0.2, 0, 1), [(0, (0.26, 0.275, 0.28)), (0.5, (0.50, 0.52, 0.525)), (1, (0.76, 0.78, 0.78))])
    return salir(a, 173, 0.16)


commun = Planche("commun")
PIN = commun("pin", 128, 96, _bois("Wood098", (0.62, 0.465, 0.305), 900, 1, 0.9), fil=True)
CHENE = commun("chene", 128, 128, _bois("Wood049", (0.475, 0.345, 0.220), 1000, 2, 1.05), fil=True)
NOYER = commun("noyer", 128, 128, _bois("Wood076", (0.260, 0.165, 0.105), 1000, 3, 1.35), fil=True)
BOIS_PEINT = commun("bois_peint", 128, 64, lambda h, w: P.meler(neutre(photo("Wood062", h, w, 30, 60, 900), 0.84, 0.55), photo("Wood098", h, w, 0, 0, 900) * 0.8,
                                                                 P.lisse(0.80, 0.86, P.bruit(h, w, w / 9, 11, 5, 3, 0.8)) * 0.8), fil=True)
TOLE = commun("tole", 128, 128, _tole())
TOLE_USEE = commun("tole_usee", 128, 64, _tole(7, 0.27))
EMAIL = commun("email", 128, 64, _email)
INOX = commun("inox", 128, 64, _inox)
CHROME = commun("chrome", 32, 32, _chrome, fit=True)
PLAST = commun("plast", 64, 64, _plast)
NOIR = commun("noir", 32, 32, _noir)
TISSU = commun("tissu", 128, 128, _tissu())
DRAP = commun("drap", 128, 96, _drap)
DRAP.clair = True
SKAI = commun("skai", 64, 64, _skai)
PAPIER = commun("papier", 48, 48, _papier, fit=True)
TERRE = commun("terre", 48, 48, _terre)
TERRACUITE = commun("terracuite", 64, 48, _terracuite)
STRATIFIE = commun("stratifie", 128, 64, _stratifie)
VERRE = commun("verre", 64, 64, _verre, fit=True)
CARTON = commun("carton", 64, 64, _carton)
GALVA = commun("galva", 64, 64, _galva)
commun.ranger()
