"""Outils communs des planches « par zone », « animaux » et « démembrement v2 » : morsure en volume, matières dures, lettres, repères à l'écran.

Rendus de programme, jamais des captures du jeu. Dossier de travail : variable TRAVAIL (par défaut build/zombies_28dec à la racine du dépôt, jamais dans Git).
"""
import os
from contextlib import contextmanager
from zombies2 import *
import corps as _corps
import zombies2 as _zombies2

TRAVAIL = Path(os.environ.get("TRAVAIL", str(Path(__file__).resolve().parents[4] / "build" / "zombies_28dec")))
TRAVAIL.mkdir(parents=True, exist_ok=True)


# ------------------------------------------------------------------------------------------------ volume
def pos3(t):
    """Pour chaque zone d'une toile : la place de chaque point dans la boîte (X de 0 à w, Y de 0 à h, Z de 0 à d ; Z = 0 devant)."""
    w, h, d, out = t.w, t.h, t.d, []
    for z in t.zones:
        r, c = np.mgrid[0:z.a.shape[0], 0:z.a.shape[1]]
        u, v = (c + .5) / E, (r + .5) / E
        if z is t.tour:
            X = np.where(u < d, 0, np.where(u < d + w, u - d, np.where(u < 2 * d + w, w, 2 * w + 2 * d - u)))
            Z = np.where(u < d, d - u, np.where(u < d + w, 0, np.where(u < 2 * d + w, u - d - w, d)))
            out.append((X, v, Z))
        else:
            out.append((u, np.zeros_like(u) if z is t.dessus else np.full_like(u, h), d - v))
    return out


_T3 = {}


def bruit3(X, Y, Z, g, f=1., octaves=3):
    """Bruit en volume, centré sur 0 : le même dessin se continue d'une face à l'autre et d'une boîte à l'autre."""
    out, amp, tot = 0., 1., 0.
    for o in range(octaves):
        if (g, o) not in _T3:
            _T3[(g, o)] = np.random.default_rng(g * 17 + o).random((32, 32, 32)).astype(np.float32)
        t, k = _T3[(g, o)], f * 2 ** o
        x, y, z = X * k + 7.3, Y * k + 3.1, Z * k + 5.7
        i, j, l = np.floor(x).astype(int), np.floor(y).astype(int), np.floor(z).astype(int)
        a, b, c = x - i, y - j, z - l
        a, b, c = a * a * (3 - 2 * a), b * b * (3 - 2 * b), c * c * (3 - 2 * c)
        q = lambda di, dj, dl: t[(i + di) % 32, (j + dj) % 32, (l + dl) % 32]
        v = ((q(0, 0, 0) * (1 - a) + q(1, 0, 0) * a) * (1 - b) + (q(0, 1, 0) * (1 - a) + q(1, 1, 0) * a) * b) * (1 - c) \
            + ((q(0, 0, 1) * (1 - a) + q(1, 0, 1) * a) * (1 - b) + (q(0, 1, 1) * (1 - a) + q(1, 1, 1) * a) * b) * c
        out, tot, amp = out + amp * v, tot + amp, amp * .55
    return out / tot - .5


def boule(c, r):
    """Forme : boule (ou œuf si r a trois valeurs) ; négatif dedans, en unités."""
    r = np.array(r if np.ndim(r) else (r, r, r), float)
    return lambda x, y, z: (np.sqrt(((x - c[0]) / r[0]) ** 2 + ((y - c[1]) / r[1]) ** 2 + ((z - c[2]) / r[2]) ** 2) - 1) * r.min()


def pave(lo, hi):
    """Forme : pavé droit (coin bas, coin haut)."""
    lo, hi = np.array(lo, float), np.array(hi, float)
    c, e = (lo + hi) / 2, (hi - lo) / 2

    def f(x, y, z):
        q = np.stack([np.abs(x - c[0]) - e[0], np.abs(y - c[1]) - e[1], np.abs(z - c[2]) - e[2]])
        return np.sqrt((np.maximum(q, 0) ** 2).sum(0)) + np.minimum(q.max(0), 0)
    return f


def union(*F):
    return lambda x, y, z: np.min([f(x, y, z) for f in F], 0)


def grossir(f, k):
    """La même forme, plus grosse de k unités (plus petite si k < 0)."""
    return lambda x, y, z: f(x, y, z) - k


def mordre(t, o, f, g, rugueux=.9, chair=True, bord_=.55, fin_=1.):
    """Enlève de la boîte (posée au coin o de son os) tout ce qui est dans la forme f (repère de l'os). Bord déchiqueté ; autour, peau noircie puis bourrelet de chair."""
    for z, (X, Y, Z) in zip(t.zones, pos3(t)):
        x, y, zz = X + o[0], Y + o[1], Z + o[2]
        d = f(x, y, zz) + rugueux * 2 * bruit3(x, y, zz, g, .5) + .5 * fin_ * bruit3(x, y, zz, g + 1, 1.9, 2)
        if chair:
            z.c *= (1 - .5 * doux(bord_ * 2.6, bord_ * .7, d))[..., None]
            z.pose(doux(bord_, bord_ * .4, d), c255(86, 30, 26), .95)
            z.pose(doux(bord_ * .45, .05, d), c255(30, 9, 10), .92)
            z.r -= .25 * doux(bord_, 0, d)
        z.a = np.where(d < 0, 0, z.a)
    return t


def noyau(os_, x, y, z, w, h, d, peint, f=None, g=0, faces=COTES | DESSUS, nom="noyau", **k):
    """Boîte du dedans (cervelle, viscères, os) : on la voit par les trous de la boîte du dessus."""
    t = nu(w, h, d)
    peint(t)
    if f is not None:
        mordre(t, (x, y, z), f, g, chair=False, **k)
    return Bt(os_, x, y, z, t.w, t.h, t.d, fin(t), faces, nom=nom)


def cervelle(g):
    def p(t):
        for z in t.zones:
            n = np.abs(frac(z, g + 70, .8, .8, 3, .45))
            z.c[:] = c255(118, 70, 64); z.pose(doux(.10, .0, n), c255(46, 14, 15), .95); z.r += np.minimum(n, .12) * 2.2; z.b[:] = .3
            z.pose(doux(t.h * .6, t.h, z.y), c255(40, 12, 12), .8)
    return p


def tripes(g, k=.8):
    def p(t):
        viscere(t, g)
        for z in t.zones:
            z.c *= k
    return p


# ------------------------------------------------------------------------------------------------ matières et écritures
def dur(t, col, g, sale=.5, raye=.5, brille=.3):
    """Matière dure (casque, plastique, métal peint) : couleur franche, rayures claires, crasse dans les creux."""
    col = np.asarray(col, np.float32)
    for z in t.zones:
        n, m = frac(z, g, .5, .5, 4), frac(z, g + 1, 3, 3, 2)
        z.c[:] = col
        z.c *= (1 + .34 * n + .12 * m)[..., None]
        s = np.abs(frac(z, g + 2, 1.3, .5, 3))
        z.pose(doux(.012, .002, s) * doux(0, .1, frac(z, g + 4, .4, .4, 2)), col * .5 + c255(200, 196, 184) * .6, raye)
        z.pose(doux(.07, .25, frac(z, g + 3, .7, .7, 4)), c255(48, 38, 30), sale)
        z.b[:] = brille; z.r += .05 * n
    return t


_P35 = {"A": "010 101 111 101 101", "B": "110 101 110 101 110", "C": "111 100 100 100 111", "D": "110 101 101 101 110", "E": "111 100 111 100 111", "F": "111 100 110 100 100",
        "G": "111 100 101 101 111", "H": "101 101 111 101 101", "I": "111 010 010 010 111", "L": "100 100 100 100 111", "M": "101 111 111 101 101", "N": "110 101 101 101 101",
        "O": "111 101 101 101 111", "P": "111 101 111 100 100", "R": "110 101 110 101 101", "S": "111 100 111 001 111", "T": "111 010 010 010 010", "U": "101 101 101 101 111",
        "V": "101 101 101 101 010", "X": "101 101 010 101 101", "Z": "111 001 010 100 111", "K": "101 110 100 110 101", "J": "001 001 001 101 111", "Y": "101 101 010 010 010", "W": "101 101 111 111 101", "Q": "111 101 101 111 001", "0": "111 101 101 101 111", "1": "010 110 010 010 111", "2": "111 001 111 100 111", "3": "111 001 011 001 111",
        "4": "101 101 111 001 001", "5": "111 100 111 001 111", "6": "111 100 111 101 111", "7": "111 001 010 010 010", "8": "111 101 111 101 111", "9": "111 101 111 001 111", " ": "000 000 000 000 000"}


def mot(z, texte, x, y, h, c, k=1.):
    """Mot en capitales (pixels 3 x 5), centré en x."""
    p = h / 5
    l = len(texte) * 4 * p - p
    m = np.zeros_like(z.a)
    for i, ch in enumerate(texte):
        for r, ligne in enumerate(_P35[ch].split()):
            for q, v in enumerate(ligne):
                if v == "1":
                    x0 = x - l / 2 + (i * 4 + q) * p
                    m = np.maximum(m, rect(z, x0 - .004, y + r * p - .004, x0 + p + .004, y + (r + 1) * p + .004))
    z.pose(m, c, k)
    return m


def plan_lueur(os_, x, y, z, w, h, pts, col, face=AVANT, n=8):
    """Petits points qui luisent (plaies radioactives, lampe) : un plan d'une seule face, dessiné sans ombre."""
    a = np.zeros((int(h * n), int(w * n), 4), np.float32)
    c = np.array(col, np.float32) / 255
    for (u, v, r) in pts:
        i, j = int(v * n), int(u * n)
        a[max(0, i - r):i + r + 1, max(0, j - r):j + r + 1] = (*(c * .55), 1)
        a[i:i + max(1, r), j:j + max(1, r)] = (*c, 1)
    dw, dd = (w, .01) if face in (AVANT, ARRIERE) else (.01, w)
    return Bt(os_, x, y, z, dw, h, dd, {face: a}, face, lueur=True, nom="lueur")


# ------------------------------------------------------------------------------------------------ changer une pièce le temps d'un zombie
@contextmanager
def remplace(**k):
    """Remplace des fonctions de corps.py et zombies2.py le temps de fabriquer un zombie (peau spéciale, carrure)."""
    avant = {n: getattr(_corps, n) for n in k}
    for n, f in k.items():
        for m in (_corps, _zombies2):
            setattr(m, n, f)
        globals()[n] = f
    try:
        yield
    finally:
        for n, f in avant.items():
            for m in (_corps, _zombies2):
                setattr(m, n, f)
            globals()[n] = f


_peau2, _membre, _boite = peau2, membre, boite


def style(retouche):
    """Peau spéciale : la peau habituelle, puis une retouche (cloques, vase, parchemin)."""
    def p(t, ton, g, *a, **k):
        _peau2(t, ton, g, *a, **k)
        retouche(t, g)
    return remplace(peau2=p)


def carrure(k):
    """Bras et jambes plus fins (k < 1) ou plus gros (k > 1) ; les boîtes restent centrées sur leur os."""
    def m(w, h, d, *a, **kk):
        return _membre(w * k if w < 5 else w, h, d * k if w < 5 else d, *a, **kk)

    def b(os_, x, y, z, t, faces=TOUT, **kk):
        if kk.get("nom") in ("bras", "avbras", "cuisse", "tibia"):
            x, z = -t.w / 2, -t.d / 2
        return _boite(os_, x, y, z, t, faces, **kk)
    return remplace(membre=m, boite=b)


# ------------------------------------------------------------------------------------------------ vues et repères
def projeter(p, W, H, yaw=0., pitch=6., cadre=36., centre=(0, 8, 0), loin=95.):
    """Place à l'écran d'un point du monde, avec la même caméra que rendre()."""
    cam = rot(np.radians(pitch), 0, 0) @ rot(0, np.radians(yaw), 0)
    q = cam @ (np.asarray(p, float) - np.asarray(centre, float)) + (0, 0, loin)
    f = H / cadre * loin
    return W / 2 + f * q[0] / q[2], H / 2 + f * q[1] / q[2]


def vue(S, W, H, yaw, cadre=37, centre=(0, 7.8, 0), lum=JOUR, pitch=6, ss=3):
    """Image d'une liste de surfaces déjà posées dans le monde."""
    return rendre(S, W, H, yaw, pitch, cadre, centre, lum, ss)
