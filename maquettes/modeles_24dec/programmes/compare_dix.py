"""Contrôle à l'écran des versions lointaines : 1920 x 1080, champ 70, à 24 blocs, à l'oeil nu et en lunette x4, lumière du jeu. Mesure l'écart avec la version de près.
python3 compare_dix.py <dossier> [tenues] [image de sortie]"""
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, "TRAVAIL/modeles/moteur")
import moteur as M  # noqa: E402

import jeu  # noqa: E402
from jeu import PIVOTS, zyx  # noqa: E402
from loin_dix import DIX, PIECES  # noqa: E402

PIV = {k: np.array([-v[0], 24 - v[1], v[2]], float) for k, v in PIVOTS.items()}
TIR = {"head": (-3, -8, 0), "right_arm": (80, 9, 0), "left_arm": (80, -54, 0), "right_leg": (-14, 0, 1), "left_leg": (14, 0, -1)}
VISAGE = "TRAVAIL/modeles/armures/cuit/tete_base.png"
_im = {}


def image(f):
    f = str(f)
    if f not in _im:
        _im[f] = np.asarray(Image.open(f).convert("RGBA"), np.uint8).copy()
    return _im[f]


def tourne(q, part, pose):
    if part not in pose:
        return q
    return (q - PIV[part]) @ zyx(pose[part]).T + PIV[part]


def corps(m, pose):
    peau, haut, bas = (0.68, 0.51, 0.42), (0.20, 0.22, 0.24), (0.20, 0.24, 0.32)
    blanc = np.full((4, 4, 4), 255, np.uint8)
    U = np.array([(0, 0), (1, 0), (1, 1), (0, 1)], float)

    def boite(a, b, c, part):
        (x0, y0, z0), (x1, y1, z1) = a, b
        for q in ([(x1, y1, z0), (x0, y1, z0), (x0, y0, z0), (x1, y0, z0)], [(x0, y1, z1), (x1, y1, z1), (x1, y0, z1), (x0, y0, z1)], [(x0, y1, z0), (x0, y1, z1), (x0, y0, z1), (x0, y0, z0)],
                  [(x1, y1, z1), (x1, y1, z0), (x1, y0, z0), (x1, y0, z1)], [(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)], [(x0, y0, z1), (x1, y0, z1), (x1, y0, z0), (x0, y0, z0)]):
            q = np.array(q, float)
            n = np.cross(q[1] - q[0], q[3] - q[0])
            n = n / np.linalg.norm(n)
            n = n if n @ (q.mean(0) - (np.array(a) + b) / 2) >= 0 else -n
            m.face(tourne(q, part, pose), U, blanc, coul=c)
            m.nn.append(np.tile(n, (4, 1)) @ (zyx(pose[part]).T if part in pose else np.eye(3)))
    boite((-4, 12, -2), (4, 24, 2), haut, "body")
    for s, k in ((1, "right"), (-1, "left")):
        a, b = sorted((s * 4, s * 8))
        boite((a, 12, -2), (b, 24, 2), peau, k + "_arm")
        a, b = sorted((s * -0.1, s * 3.9))
        boite((a, 0, -2), (b, 12, 2), bas, k + "_leg")
    t, k = image(VISAGE), 3.99
    R = lambda x, y: np.array([(x, y), (x + 0.5, y), (x + 0.5, y + 0.5), (x, y + 0.5)], float)
    for q, u in (([(k, 32, -k), (-k, 32, -k), (-k, 24, -k), (k, 24, -k)], R(0, 0)), ([(k, 32, k), (k, 32, -k), (k, 24, -k), (k, 24, k)], R(0.5, 0)), ([(-k, 32, -k), (-k, 32, k), (-k, 24, k), (-k, 24, -k)], R(0, 0.5)),
                 ([(-k, 32, k), (k, 32, k), (k, 24, k), (-k, 24, k)], R(0.5, 0.5)), ([(k, 32, k), (-k, 32, k), (-k, 32, -k), (k, 32, -k)], R(0.5, 0.5))):
        q = np.array(q, float)
        n = q.mean(0) - (0, 28, 0)
        m.face(tourne(q, "head", pose), u, t)
        m.nn.append(np.tile(n / np.linalg.norm(n), (4, 1)) @ zyx(pose["head"]).T)


def personnage(tenue, racines, loin, pose=TIR):
    """Maille du joueur équipé ; racines : dossiers essayés dans l'ordre."""
    m = M.Maille()
    m.nn = []
    corps(m, pose)
    jeu.LOIN = loin
    n = 0
    for p in PIECES:
        r = next((Path(r) for r in racines if (Path(r) / f"armor/{tenue}/{p}.json").exists()), None)
        if r is None:
            continue
        P, img = jeu.piece_n(r / f"armor/{tenue}/{p}.json", r)
        for part, l in P.items():
            for q, u, nn in l:
                m.face(tourne(q, part, pose), u, image(next(f for f in [img] + [Path(x) / Path(img).relative_to(r) for x in racines] if f.exists())))
                m.nn.append(nn @ (zyx(pose[part]).T if part in pose else np.eye(3)))
                n += 1
    return m, n


def tourner(m, a, b=0.0):
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    R = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
    o = M.Maille()
    o.ajouter(m, R)
    N = np.array(m.nn) @ R.T                                                    # lumières d'entité du jeu, point par point
    o.lum = list(np.minimum(1, 0.4 + 0.6 * (np.maximum(0, N @ M.L0) + np.maximum(0, N @ M.L1))))
    return o


def voir(m, grossi=1.0, blocs=24.0, hauteur=0.0, sur=1, fond=None):
    """Morceau d'écran 1080p autour du joueur, à blocs de distance."""
    champ = 2 * math.degrees(math.atan(math.tan(math.radians(35)) / grossi))
    k = 1080 / (2 * math.tan(math.radians(35)) * blocs * 16) * grossi               # points d'écran par unité
    W, H = int(round(34 * k / 2) * 2), int(round(40 * k / 2) * 2)
    c = 2 * math.degrees(math.atan(H / 1080 * math.tan(math.radians(champ / 2))))
    oeil = np.array([0, 17 + hauteur * 16, -blocs * 16.0])
    return M.vue(m, oeil, (0, 17, 0), (W, H), c, sur=sur, fond=fond)


ANGLES = (0, 35, 90, 145, 180, 235, 270, 325)


def ecart(a, b, ref):
    """Écart moyen de couleur sur le joueur (0-255) et part de silhouette différente. ref : fond uni."""
    A, B = np.asarray(a).astype(float), np.asarray(b).astype(float)
    f = np.array(ref, float)
    ma, mb = np.abs(A - f).sum(2) > 12, np.abs(B - f).sum(2) > 12
    u = ma | mb
    return np.abs(A - B).mean(2)[u].mean(), (ma ^ mb).sum() / max(1, ma.sum())


FOND = (96, 128, 88)


def mesurer(t, neuf, vieux):
    pres, n0 = personnage(t, vieux, False)
    lod, n1 = personnage(t, vieux, True)
    loin, n2 = personnage(t, neuf, True)
    R = []
    for g in (1.0, 4.0):
        e = []
        for a in ANGLES:
            i = [voir(tourner(m, a), g, sur=1 if g > 1 else 2, fond=FOND) for m in (pres, lod, loin)]
            e.append([*ecart(i[0], i[1], FOND), *ecart(i[0], i[2], FOND)])
        R.append(np.mean(e, 0))
    print(f"{t:11s} près {n0} | loin auj. {n1} | loin neuf {n2} || oeil nu : auj. couleur {R[0][0]:.1f} silhouette {R[0][1]:.1%} ; neuf {R[0][2]:.1f} {R[0][3]:.1%} || x4 : auj. {R[1][0]:.1f} {R[1][1]:.1%} ; neuf {R[1][2]:.1f} {R[1][3]:.1%}", flush=True)
    return pres, lod, loin, (n0, n1, n2)


if __name__ == "__main__":
    neuf = [Path(sys.argv[1]) / "assets/heraliz_armory", jeu.EQ]
    vieux = [Path(p) for p in sys.argv[4:]] + [jeu.EQ]                          # pièces de près de référence (les nouvelles d'abord)
    T = sys.argv[2].split(",") if len(sys.argv) > 2 and sys.argv[2] != "tout" else [t for t in DIX if (neuf[0] / f"armor/{t}").exists()]
    lignes = []
    for t in T:
        ms = mesurer(t, neuf, vieux)
        l = [voir(tourner(m, a), 4.0, sur=2, fond=FOND) for a in (-34, 146) for m in ms[:3]]
        s = [voir(tourner(m, a), 1.0, sur=1, fond=FOND) for a in (-34, 146) for m in ms[:3]]
        w, h = l[0].size
        im = Image.new("RGB", (6 * w + 6 * s[0].size[0] + 40, h), (30, 32, 36))
        for i, x in enumerate(l):
            im.paste(x, (i * w, 0))
        for i, x in enumerate(s):
            im.paste(x, (6 * w + 20 + i * s[0].size[0], h - s[0].size[1]))
        ImageDraw.Draw(im).text((6, 4), t, fill=(255, 255, 255))
        lignes.append(im)
    o = Image.new("RGB", (lignes[0].size[0], sum(i.size[1] for i in lignes)), (30, 32, 36))
    y = 0
    for i in lignes:
        o.paste(i, (0, y))
        y += i.size[1]
    f = sys.argv[3] if len(sys.argv) > 3 else "TRAVAIL/modeles/tmp/dix.png"
    o.save(f)
    print(f, o.size)
