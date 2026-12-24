"""Atelier des textures de ville : photos CC0 (ambientCG) ramenées à l'échelle d'un bloc, relief, ombres dans les creux, usure,
mousse, puis réduction à la taille du jeu. Tout se raccorde d'un bord à l'autre ; graines fixes (relancer redonne les mêmes images).

Les dessins sont faits K fois plus grands que l'image finale, en couleurs linéaires quand on moyenne (comme les mipmaps du jeu)."""
import io
import json
import warnings
from functools import lru_cache
from pathlib import Path

import numpy as np
import scipy.ndimage as nd
from PIL import Image

K = 8                      # suréchantillonnage : une image de 32 points est dessinée en 256
NS = "heralisz_utils"      # espace de noms des textures et modèles nouveaux (celui du pack heraliz_terrain)
MATIERES = [Path("/tmp/claude-0/s/673933148454/scratchpad/ville/matieres"), Path("/tmp/claude-0/s/673933148454/scratchpad/blender/matieres")]


# ------------------------------------------------------------------------------------------------ couleurs
def lin(c):
    c = np.asarray(c, float) / 255
    return np.where(c <= 0.04045, c / 12.92, ((np.maximum(c, 0) + 0.055) / 1.055) ** 2.4)


def srgb(l):
    l = np.clip(l, 0, 1)
    return 255 * np.where(l <= 0.0031308, l * 12.92, 1.055 * np.power(np.maximum(l, 1e-12), 1 / 2.4) - 0.055)


_M1 = np.array([[0.4122214708, 0.5363325363, 0.0514459929], [0.2119034982, 0.6806995451, 0.1073969566], [0.0883024619, 0.2817188376, 0.6299787005]])
_M2 = np.array([[0.2104542553, 0.7936177850, -0.0040720468], [1.9779984951, -2.4285922050, 0.4505937099], [0.0259040371, 0.7827717662, -0.8086757660]])
_I1, _I2 = np.linalg.inv(_M1), np.linalg.inv(_M2)


def oklab(c):
    """Couleur 0..255 -> clarté, axe vert-rouge, axe bleu-jaune (réguliers pour l'œil)."""
    return np.cbrt(np.maximum(lin(c) @ _M1.T, 0)) @ _M2.T


def rvb(q):
    return srgb(((np.asarray(q) @ _I2.T) ** 3) @ _I1.T)


def teinter(c, cible, force=1.0, garde=0.5):
    """Déplace la couleur moyenne vers « cible » ; garde : part des écarts de couleur de la photo que l'on conserve."""
    q, t = oklab(c), oklab(np.asarray(cible, float))
    m = q.reshape(-1, 3).mean(0)
    d = q - m
    d[..., 1:] *= garde
    return rvb(m + (t - m) * force + d)


def melange(a, b, k):
    """a -> b selon k (0..1), en lumière réelle."""
    k = np.asarray(k, float)
    k = k[..., None] if k.ndim == 2 else k
    return srgb(lin(a) * (1 - k) + lin(b) * k)


def eclat(c, k):
    """Multiplie la lumière (k > 1 : plus clair)."""
    k = np.asarray(k, float)
    return srgb(lin(c) * (k[..., None] if k.ndim == 2 else k))


# ------------------------------------------------------------------------------------------------ bruit et formes qui se raccordent
def champ(g, n, sy, sx=None):
    """Bruit doux, moyenne 0, écart 1. sy, sx : taille des taches en points de la grande image."""
    r = g if isinstance(g, np.random.Generator) else np.random.default_rng(g)
    a = nd.gaussian_filter(r.standard_normal((n, n)), (sy, sy if sx is None else sx), mode="wrap")
    return (a - a.mean()) / (a.std() + 1e-9)


def lisse(a, b, x):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def fenetre(n, m):
    """0 au bord de l'image, 1 à m points du bord : pour que les variantes d'un bloc se touchent sans raccord visible."""
    d = np.minimum(np.arange(n) + 0.5, n - np.arange(n) - 0.5)
    w = lisse(0, m, d)
    return w[:, None] * w[None, :]


def variante(commun, propre, n, m):
    w = fenetre(n, m)
    if commun.ndim == 3:
        w = w[..., None]
    v = commun * (1 - w) + propre * w
    return v


def ombre(h, force=1.0, rayon=1.0, angle=(-0.6, -0.8)):
    """Relief -> facteur de lumière : soleil en haut à gauche. h en points (hauteur) ; rayon : adoucit."""
    a = nd.gaussian_filter(h, rayon, mode="wrap") if rayon else h
    gx = (np.roll(a, -1, 1) - np.roll(a, 1, 1)) / 2
    gy = (np.roll(a, -1, 0) - np.roll(a, 1, 0)) / 2
    nz = 1 / np.sqrt(1 + (force * gx) ** 2 + (force * gy) ** 2)
    lx, ly = angle
    lz = np.sqrt(max(0.05, 1 - 0.36 * (lx * lx + ly * ly)))
    e = (0.6 * lx * -force * gx + 0.6 * ly * -force * gy + lz) * nz / lz
    return np.clip(e, 0.25, 1.9)


def creux(h, rayon, force):
    """Ombre dans les creux : plus sombre là où le voisinage est plus haut."""
    d = nd.gaussian_filter(h, rayon, mode="wrap") - h
    return 1 / (1 + force * np.maximum(d, 0))


# ------------------------------------------------------------------------------------------------ photos
@lru_cache(maxsize=64)
def _photo(nom, carte):
    for d in MATIERES:
        f = d / nom / ("%s_1K-JPG_%s.jpg" % (nom, carte))
        if f.is_file():
            im = Image.open(f)
            if carte in ("Displacement", "AmbientOcclusion"):
                a = np.asarray(im, float)
                a = a[..., 0] if a.ndim == 3 else a
                return (a - a.min()) / max(np.ptp(a), 1e-6)
            return np.asarray(im.convert("RGB"), float)
    raise FileNotFoundError("matière CC0 absente : %s %s (outils/ville/matieres.txt)" % (nom, carte))


def _redim(a, n):
    """Réduction par moyenne (en lumière réelle pour les couleurs), agrandissement doux ; bords raccordés."""
    if a.shape[0] == n:
        return a
    f = a.shape[0] / n
    x = lin(a) if a.ndim == 3 else a
    if f > 1:
        x = nd.gaussian_filter(x, (f * 0.45, f * 0.45) + ((0,) if a.ndim == 3 else ()), mode="wrap")
    p = (np.arange(n) + 0.5) * f - 0.5
    i = np.floor(p).astype(int)
    t = p - i
    H = a.shape[0]
    y = x[i % H] * (1 - t).reshape((-1, 1) + (1,) * (x.ndim - 2)) + x[(i + 1) % H] * t.reshape((-1, 1) + (1,) * (x.ndim - 2))
    s = (1, -1) + (1,) * (x.ndim - 2)
    z = y[:, i % H] * (1 - t).reshape(s) + y[:, (i + 1) % H] * t.reshape(s)
    return srgb(z) if a.ndim == 3 else z


def photo(nom, n, part=1.0, ou=(0.0, 0.0), carte="Color", tourne=0, marge=0.25):
    """Morceau carré d'une photo (part : fraction du côté de la photo) réduit à n points et rendu sans raccord."""
    a = _photo(nom, carte)
    if tourne:
        a = np.rot90(a, tourne)
    H = a.shape[0]
    a = np.roll(a, (-int(ou[0] * H), -int(ou[1] * H)), (0, 1))
    if part >= 0.999:
        return _redim(a, n)
    c, m = int(round(H * part)), int(round(H * part * marge))
    q = a[:c + m, :c + m]
    for axe in (0, 1):                                                   # fondu qui garde le contraste
        q = np.moveaxis(q, axe, 0)
        mu = q.mean(0, keepdims=True)
        w = lisse(0, 1, (np.arange(m) + 0.5) / m).reshape((-1,) + (1,) * (q.ndim - 1))
        d, f = q[:m] - mu, q[c:c + m] - mu
        k = (w * d + (1 - w) * f) / np.sqrt(w * w + (1 - w) ** 2)
        q = np.concatenate([k + mu, q[m:c]], 0)
        q = np.moveaxis(q, 0, axe)
    return _redim(np.clip(q, 0, 255) if a.ndim == 3 else q, n)


def grain(nom, n, part=1.0, ou=(0.0, 0.0), rayon=None, **o):
    """Détail d'une photo : écarts de clarté autour de la moyenne locale (moyenne 0, écart 1)."""
    l = oklab(photo(nom, n, part, ou, **o))[..., 0]
    l = l - (nd.gaussian_filter(l, rayon, mode="wrap") if rayon else l.mean())
    return l / (l.std() + 1e-9)


# ------------------------------------------------------------------------------------------------ appareils (briques, dalles, planches)
def appareil(n, rangs, par_rang, decal=0.5, joint=1.0, arrondi=1.0, gigue=0.0, g=0, hauteurs=None, ondule=0.0, creuse=0.0):
    """Mur de briques qui se raccorde. Rend (numéro de brique, distance au joint en points, u, v dans la brique 0..1, bord : la
    brique touche le bord de l'image). hauteurs : hauteur de chaque rang (parts), sinon égales ; gigue : joints verticaux décalés ; ondule : bords
    usés, plus droits (points) ; creuse : joints plus ou moins larges et profonds."""
    r = np.random.default_rng(g)
    hs = np.array(hauteurs if hauteurs is not None else [1.0] * rangs, float)
    ys = np.concatenate([[0], np.cumsum(hs / hs.sum())]) * n
    yy, xx = np.mgrid[0:n, 0:n] + 0.5
    if ondule:
        yy = (yy + ondule * (0.75 * champ(700 + g, n, 13) + 0.45 * champ(701 + g, n, 5))) % n
        xx = (xx + ondule * (0.75 * champ(702 + g, n, 13) + 0.45 * champ(703 + g, n, 5))) % n
    rang = np.clip(np.searchsorted(ys, yy, side="right") - 1, 0, rangs - 1)
    num, dist = np.zeros((n, n), int), np.zeros((n, n))
    U, V, bord = np.zeros((n, n)), np.zeros((n, n)), np.zeros((n, n), bool)
    k = 0
    for j in range(rangs):
        l = rang == j
        nb = par_rang[j % len(par_rang)] if hasattr(par_rang, "__len__") else par_rang
        d0 = (decal[j % len(decal)] if hasattr(decal, "__len__") else (decal if j % 2 else 0.0)) * n / nb
        xs = d0 + np.arange(nb) * n / nb + (r.uniform(-gigue, gigue, nb) * n / nb if gigue else 0)
        x = xx[l]
        rel = (x[..., None] - xs) % n
        i = rel.argmin(-1)
        suiv = (np.sort(xs % n)[(np.searchsorted(np.sort(xs % n), xs % n) + 1) % nb] - xs) % n
        suiv = np.where(suiv == 0, n, suiv)
        dx, w = np.take_along_axis(rel, i[..., None], -1)[..., 0], suiv[i]
        dy, hh = yy[l] - ys[j], ys[j + 1] - ys[j]
        a, b = np.minimum(dx, w - dx) - joint / 2, np.minimum(dy, hh - dy) - joint / 2
        if arrondi:
            q = arrondi
            e = np.where((a < q) & (b < q), q - np.hypot(np.maximum(q - a, 0), np.maximum(q - b, 0)), np.minimum(a, b))
        else:
            e = np.minimum(a, b)
        num[l], dist[l], U[l], V[l] = k + i, e, dx / w, dy / hh
        fin = (xs[i] % n) + w > n + 1e-6
        bord[l] = fin
        k += nb
    if creuse:                                                           # joint tantôt plein, tantôt vidé, coins mangés
        dist = dist - creuse * (0.6 * champ(704 + g, n, 9) + 0.5 * champ(705 + g, n, 3.5))
    return num, dist, U, V, bord


def par_brique(num, bord, commun, propre):
    """Une valeur par brique : la même pour toutes les variantes si la brique passe d'un bloc à l'autre."""
    return np.where(bord[..., None] if commun.ndim == 2 else bord, commun[num], propre[num])


# ------------------------------------------------------------------------------------------------ fin : réduire, rendre net, ranger les tons
def reduire(a, n):
    """Grande image -> n points, moyenne en lumière réelle."""
    k = a.shape[0] // n
    x = lin(a) if a.ndim == 3 else a
    y = x.reshape(n, k, n, k, *a.shape[2:]).mean((1, 3))
    return srgb(y) if a.ndim == 3 else y


def net(a, force=0.5, rayon=0.7):
    """Un peu de netteté sur la clarté seulement (la réduction adoucit)."""
    q = oklab(a)
    q[..., 0] += force * (q[..., 0] - nd.gaussian_filter(q[..., 0], rayon, mode="wrap"))
    return rvb(q)


def aplatir(a, rayon, force=0.8):
    """Retire les grandes taches (ce qui se voit quand le bloc se répète cent fois)."""
    q = oklab(a)
    g = np.dstack([nd.gaussian_filter(q[..., c], rayon, mode="wrap") for c in range(3)])
    return rvb(q - force * (g - g.reshape(-1, 3).mean(0)))


def tons(a, nb=40, g=0, poids=(1.0, 1.4, 1.4)):
    """Range l'image en nb couleurs franches (moins de bruit, dessin plus net)."""
    from scipy.cluster.vq import kmeans2
    q = oklab(a[..., :3]).reshape(-1, 3) * poids
    o = np.argsort(q[:, 0])
    d = q[o[np.linspace(0, len(o) - 1, nb).astype(int)]]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")                                  # un ton sans aucun point : sans importance
        c, i = kmeans2(q, d, iter=25, minit="matrix")
    r = rvb((c / poids)[i]).reshape(a.shape[:2] + (3,))
    return np.dstack([r, a[..., 3]]) if a.shape[-1] == 4 else r


def regler(a, moyenne, contraste=None):
    """Pose la couleur moyenne exacte (et l'écart de clarté) de l'image finale : c'est elle que l'on voit de loin."""
    q = oklab(a[..., :3])
    m, t = q.reshape(-1, 3).mean(0), oklab(np.asarray(moyenne, float))
    d = q - m
    if contraste is not None:
        d[..., 0] *= contraste / (d[..., 0].std() + 1e-9)
    return rvb(t + d)


def octets(a):
    return np.clip(a, 0, 255).round().astype(np.uint8)


class Lot:
    """Fichiers d'une famille, rangés comme dans le pack (chemins sous « assets »)."""

    def __init__(self):
        self.fichiers = {}

    def image(self, chemin, a):
        o = io.BytesIO()
        Image.fromarray(octets(a), "RGBA" if a.shape[-1] == 4 else "RGB").save(o, "PNG", optimize=True)
        self.fichiers[chemin + ".png"] = o.getvalue()

    def json(self, chemin, d):
        self.fichiers[chemin] = (json.dumps(d, indent=1, ensure_ascii=False) + "\n").encode()

    def bloc(self, nom, images, miroir=False, tours=False, espace="minecraft", cotes=None, dessous=None, fois=1):
        """Bloc plein à plusieurs dessins : images = [(poids, image), ...] ; la première garde le nom d'origine (escaliers, dalles et murets s'en
        servent). miroir : chaque dessin aussi retourné ; tours : chaque dessin tourné sur quatre côtés (sols). cotes : dessins des quatre
        côtés quand le bloc sert de sol ET de mur (images = alors le dessus seulement), en gros selon leurs parts ; dessous : plafond (sinon le
        premier des côtés) ; fois : chaque dessin de sol servi avec plusieurs côtés différents (aucune image en plus)."""
        def poser(suffixe, a, i=0):
            if isinstance(a, str):                                       # image déjà écrite par un autre bloc
                return a
            chemin = "%s:block/%s" % (espace, nom) if not suffixe and not i else "%s:block/ville/%s%s" % (NS, nom, suffixe or "_%d" % (i + 1))
            self.image(chemin.replace(":", "/textures/", 1), a)
            return chemin

        def modele(suffixe, parent, textures):
            m = "%s:block/ville/%s%s" % (NS, nom, suffixe)
            self.json(m.replace(":", "/models/", 1) + ".json", {"parent": parent, "textures": textures})
            return m
        tex = [(p, poser("", a, i)) for i, (p, a) in enumerate(images)]
        tirages = []
        if cotes:
            tc = [(p, poser("_mur" + ("" if not i else "_%d" % (i + 1)), a)) for i, (p, a) in enumerate(cotes)]
            bas = poser("_plafond", dessous) if dessous is not None else tc[0][1]
            places = [(p, i, y, f) for i, (p, t) in enumerate(tex) for y in ((0, 90, 180, 270) if tours else (0,)) for f in range(fois)]
            tot, voulu = sum(q[0] for q in places), [p / sum(q[0] for q in tc) for p, _ in tc]
            choix, fait = {}, [0.0] * len(tc)
            for q in sorted(places, key=lambda q: -q[0]):                 # le côté le plus en retard sur sa part passe d'abord
                k = max(range(len(tc)), key=lambda k: voulu[k] - fait[k])
                choix[q], fait[k] = k, fait[k] + q[0] / tot
            for k in range(len(tc)):                                     # un côté rare prend la place la moins tirée : aucune image inutile
                if k not in choix.values():
                    choix[min((q for q in places if list(choix.values()).count(choix[q]) > 1), key=lambda q: (q[0], -q[1], q[2], q[3]))] = k
            for q in places:
                p, i, y, f = q
                m = modele("_%d%s%s" % (i + 1, "" if not tours else "nesw"[y // 90], "" if fois == 1 else "abcd"[f]), "minecraft:block/cube_bottom_top",
                           {"top": tex[i][1], "bottom": bas, "side": tc[choix[q]][1]})
                tirages.append({"model": m, **({"y": y} if y else {}), **({"weight": p} if p != 1 else {})})
        else:
            for i, (p, t) in enumerate(tex):
                m = "%s:block/%s" % (espace, nom) if not i else modele("_%d" % (i + 1), "minecraft:block/cube_all", {"all": t})
                poids = {"weight": p} if p != 1 else {}
                tirages += [{"model": m, **({"y": y} if y else {}), **poids} for y in ((0, 90, 180, 270) if tours else (0,))]
                if miroir:
                    tirages.append({"model": modele("_%dm" % (i + 1), "minecraft:block/cube_mirrored_all", {"all": t}), **poids})
        self.json("%s/blockstates/%s.json" % (espace, nom), {"variants": {"": tirages if len(tirages) > 1 else tirages[0]}})


# ------------------------------------------------------------------------------------------------ dégradés de tons et matières de base
def rampe(v, etapes):
    """Valeur (écart à la moyenne) -> couleur, sur un dégradé choisi : [(valeur, (r, v, b)), ...]. Pas de couleur parasite."""
    x = np.array([e[0] for e in etapes], float)
    q = np.array([oklab(np.array(e[1], float)) for e in etapes])
    return rvb(np.stack([np.interp(v, x, q[:, c]) for c in range(3)], -1))


def degrade(couleur, ecart=0.16, froid=0.012, nb=5):
    """Dégradé autour d'une couleur : ombres un peu plus froides et plus denses, lumières un peu plus chaudes."""
    q = oklab(np.asarray(couleur, float))
    out = []
    for t in np.linspace(-1, 1, nb):
        k = 1 - 0.10 * t                                                  # les ombres gardent leur couleur
        out.append((2.6 * t, rvb(q * (1, k, k) + (ecart * t, 0.15 * froid * t, froid * t))))
    return out


def plaques(r, n, taille, seuil, centre=None, etire=1.0):
    """Tache aux bords déchiquetés (0..1) loin du bord de l'image : écaille d'enduit, éclat."""
    f = champ(r, n, taille, taille * etire) + 0.42 * champ(r, n, taille / 3.2) + 0.16 * champ(r, n, taille / 8)
    if centre is not None:
        y, x = np.mgrid[0:n, 0:n] + 0.5
        d = np.hypot((y - centre[0]), (x - centre[1]) / etire)
        f = f * 0.55 + 2.2 - d / centre[2] * 2.2
    f = f - 4.0 * (1 - fenetre(n, 26))
    return lisse(seuil - 0.05, seuil + 0.05, f), f


def entaille(img, trou, k, fond, epais=3):
    """Pose « fond » dans le trou, avec l'ombre du bord haut-gauche et le filet clair du bord bas-droit de la couche écaillée."""
    ombre_ = np.clip(k - np.roll(k, (epais, epais), (0, 1)), 0, 1)
    clair = np.clip(np.roll(k, (-epais, -epais), (0, 1)) - k, 0, 1)
    bord = np.clip(np.roll(k, (epais, epais), (0, 1)) - k, 0, 1)
    out = melange(img, eclat(fond, 1 - 0.42 * nd.gaussian_filter(ombre_, 1.0, mode="wrap")), k)
    out = eclat(out, 1 + 0.16 * clair)
    return eclat(out, 1 - 0.10 * bord)


def coulures(r, n, nb, long=(60, 150), larg=(4, 12)):
    """Traînées de pluie verticales qui se raccordent (0..1), plus fortes en haut."""
    t = np.zeros((n, n))
    y = np.arange(n) + 0.5
    for _ in range(nb):
        x, y0, L, w = r.uniform(0, n), r.uniform(0, n), r.uniform(*long), r.uniform(*larg)
        dy = (y - y0) % n
        a = np.where(dy < L, np.minimum(dy / 10, 1) * np.maximum(1 - dy / L, 0) ** 0.8, 0)
        cx = x + 3 * np.sin(y / 31 + r.uniform(0, 6))
        dx = np.abs((np.arange(n)[None, :] + 0.5 - cx[:, None] + n / 2) % n - n / 2)
        t = np.maximum(t, a[:, None] * np.exp(-(dx / w) ** 2))
    return t


# ------------------------------------------------------------------------------------------------ pierres sans rangs
def cellules(n, nb, g, commun=0, aplati=1.0, ondule=3.0, marge=0.16):
    """Pierres irrégulières (moellons) qui se raccordent : numéro, distance au joint, position dans la pierre (u, v de -1 à 1), pierre du bord.
    Les pierres du bord viennent de la graine « commun » : les variantes d'un même bloc se touchent sans rupture."""
    def semer(r, k, dans=None):
        pts, e, t = [], (n * n / nb) ** 0.5 * 0.86, 0
        while len(pts) < k and t < 30000:
            t += 1
            if t % 1200 == 0:
                e *= 0.94
            c = r.uniform(0, n, 2)
            if dans is not None and not dans(c):
                continue
            tous = pts if dans is None else pts + bords
            if all(((min(abs(c[0] - d[0]), n - abs(c[0] - d[0])) * aplati) ** 2 + min(abs(c[1] - d[1]), n - abs(c[1] - d[1])) ** 2) > e * e for d in tous):
                pts.append(c)
        return pts
    bords = [p for p in semer(np.random.default_rng(3000 + commun), nb) if min(p[0], n - p[0]) < n * marge or min(p[1], n - p[1]) < n * marge]
    dedans = semer(np.random.default_rng(4000 + g), max(nb - len(bords), 1), lambda c: n * marge <= c[0] <= n * (1 - marge) and n * marge <= c[1] <= n * (1 - marge))
    P = np.array(bords + dedans)
    yy, xx = np.mgrid[0:n, 0:n] + 0.5
    yy = yy + ondule * champ(3100 + commun, n, 10)
    xx = xx + ondule * champ(3101 + commun, n, 10)
    dy, dx = (yy[..., None] - P[:, 0] + n / 2) % n - n / 2, (xx[..., None] - P[:, 1] + n / 2) % n - n / 2
    d = np.hypot(dy * aplati, dx)
    o = np.argsort(d, -1)[..., :2]
    a, b = np.take_along_axis(d, o[..., :1], -1)[..., 0], np.take_along_axis(d, o[..., 1:2], -1)[..., 0]
    i, j = o[..., 0], o[..., 1]
    ey, ex = ((P[j, 0] - P[i, 0] + n / 2) % n - n / 2) * aplati, (P[j, 1] - P[i, 1] + n / 2) % n - n / 2
    joint = (b * b - a * a) / (2 * np.hypot(ey, ex) + 1e-6)                # distance à la frontière entre les deux pierres
    r0 = (n * n / nb) ** 0.5 / 2
    return i, joint, np.take_along_axis(dx, o[..., :1], -1)[..., 0] / r0, np.take_along_axis(dy, o[..., :1], -1)[..., 0] / r0, i < len(bords)
