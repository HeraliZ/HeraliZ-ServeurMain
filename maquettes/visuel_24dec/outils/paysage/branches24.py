"""Vraies branches du 24/12 : à la place des portillons, barrières et trappes de sapin que la carte utilise dans ses arbres (40, 21 et 6
faces), un rameau d'écorce avec ses aiguilles ou ses feuilles (10 à 12 faces, 6 pour une trappe). Les blocs ne changent pas : c'est le jeu du joueur
(Branches.java) qui choisit ce dessin, et seulement pour un bloc qui flotte dans un arbre (règle essayée par regle_branches.py).

Modèles : <sorte>_<sens>_<hauteur>_<n>.json ; sorte = aiguilles, feuilles, nue (arbre mort) ; sens = x, z (couchée), croix, debout."""
import math
import sys
from pathlib import Path

import numpy as np
import scipy.ndimage as nd

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "visuel_23dec/outils"))
from commun import NS, octets  # noqa: E402

N, K = 32, 8
EPICEA, FEUILLE = np.array((97, 153, 97.0)), np.array((140, 176, 88.0))   # teintes de référence : épicéa ; bouleau et chêne (moyenne)
BOIS = np.array((92, 72, 50.0))
# hauteur du rameau dans le bloc : barres d'un portillon ou d'une barrière au milieu, trappe en haut ou en bas
HAUTEURS = {"milieu": 9.5, "haut": 14.0, "bas": 2.0}


# ------------------------------------------------------------------------------------------------ image
def rameau():
    """32 x 32, se raccorde de gauche à droite. Moitié haute : aiguilles ; moitié basse : petites feuilles. La tige est en bas de chaque
    moitié, le feuillage pousse vers le haut. Teintée par le jeu selon les feuilles voisines."""
    n, h = N * K, N * K // 2
    y, x = np.mgrid[0:h, 0:n] + 0.5
    out = []
    for quoi, teinte in (("aiguilles", EPICEA), ("feuilles", FEUILLE)):
        r = np.random.default_rng(5 if quoi == "aiguilles" else 9)
        c, a = np.zeros((h, n, 3)), np.zeros((h, n))

        def poser(cx, cy, ang, l, w, coul, pointu=0.5):
            ca, sa = math.cos(ang), math.sin(ang)
            dx, dy = (x - cx + n / 2) % n - n / 2, y - cy
            u, v = dx * ca + dy * sa, -dx * sa + dy * ca
            t = np.clip(u / l, 0, 1)
            m = (np.abs(v) < w / 2 * np.maximum(1 - np.abs(2 * t - 0.9), 0.02) ** pointu) & (u >= 0) & (u <= l)
            c[m] = coul * (1 + 0.10 * np.sign(-v[m]))[:, None]
            a[m] = 1
        rams = [(k + r.uniform(-0.25, 0.25)) * n / 7 for k in range(7)]
        for passe in (0, 1):                                              # du fond vers le devant
            for k, bx in enumerate(rams):
                if k % 2 != passe:
                    continue
                pente, l = -math.pi / 2 + r.uniform(0.15, 0.75), r.uniform(8.5, 13.5) * K
                clair = 0.84 if passe == 0 else 1.0
                pas, s = (0.95 if quoi == "aiguilles" else 2.1) * K, 0.0
                while s < l:
                    t = s / l
                    px, py = bx + math.cos(pente) * s, h - 1.2 * K + math.sin(pente) * s
                    if quoi == "aiguilles":
                        ton = (np.array((46, 78, 43.0)) * (1 - t) + np.array((76, 120, 64.0)) * t) * clair * r.uniform(0.88, 1.10)
                        for cote in (-1, 1):
                            poser(px, py, pente + cote * r.uniform(0.65, 0.95), r.uniform(2.6, 3.8) * K * (1 - 0.45 * t), 1.0 * K, ton * (1.0 if cote < 0 else 0.86))
                    else:
                        ton = (np.array((68, 97, 41.0)) * (1 - t) + np.array((104, 135, 58.0)) * t) * clair * r.uniform(0.86, 1.12)
                        for cote in (-1, 1):
                            poser(px, py, pente + cote * r.uniform(0.7, 1.1), r.uniform(3.4, 4.6) * K * (1 - 0.3 * t), 2.5 * K, ton * (1.0 if cote < 0 else 0.84), 0.42)
                    s += pas
                poser(bx, h - 1.2 * K, pente, l * 0.8, 0.9 * K, BOIS * clair, 0.1)
        m = y > h - 1.3 * K                                              # tige
        c[m], a[m] = BOIS * 0.95, 1
        al = a.reshape(N // 2, K, N, K).mean((1, 3))
        q = (c * a[..., None]).reshape(N // 2, K, N, K, 3).sum((1, 3)) / np.maximum(a.reshape(N // 2, K, N, K).sum((1, 3)), 1e-6)[..., None]
        vis = al > 0.40
        l = q.mean(-1)
        q = q * ((l + 0.5 * (l - nd.gaussian_filter(np.where(vis, l, l[vis].mean()), 0.8))) / np.maximum(l, 1e-3))[..., None]
        q = np.where(vis[..., None], q, q[vis].mean(0)) / teinte * 255
        out.append(np.dstack([octets(q), np.where(vis, 255, 0).astype(np.uint8)]))
    return np.concatenate(out, 0)


# ------------------------------------------------------------------------------------------------ modèles
def tige(axe, y, a=0.0, b=16.0, e=2.2, rot=None):
    """Rameau d'écorce à quatre faces (les bouts sont cachés dans le tronc ou la branche suivante)."""
    y0, y1, c0, c1 = y - e / 2, y + e / 2, 8 - e / 2, 8 + e / 2
    couche = lambda k: {"uv": [k, a, k + e, b], "texture": "#ecorce", "rotation": 90}   # le fil de l'écorce suit la branche  # noqa: E731
    droit = lambda k: {"uv": [k, a, k + e, b], "texture": "#ecorce"}  # noqa: E731
    if axe == "x":
        el = {"from": [a, y0, c0], "to": [b, y1, c1], "faces": {f: couche(k) for f, k in (("up", 2), ("down", 5), ("north", 8), ("south", 11))}}
    elif axe == "z":
        el = {"from": [c0, y0, a], "to": [c1, y1, b], "faces": {"up": droit(2), "down": droit(5), "west": couche(8), "east": couche(11)}}
    else:
        el = {"from": [c0, a, c0], "to": [c1, b, c1], "faces": {f: droit(k) for f, k in (("north", 2), ("south", 5), ("west", 8), ("east", 11))}}
    if rot:
        el["rotation"] = rot
    return el


def bande(sorte):
    return (0, 8) if sorte == "aiguilles" else (8, 16)


def voile(axe, y, cote, penche, sorte, large=10.0):
    """Demi-voile de feuillage d'un côté du rameau (2 faces) : cote -1 ou 1 ; penche > 0 : le bord extérieur descend."""
    v0, v1 = bande(sorte)
    p0, p1 = (8, 8 + large) if cote > 0 else (8 - large, 8)
    f = {"texture": "#rameau", "tintindex": 0}
    if axe == "x":                                                       # la tige (bas de l'image) au bord intérieur
        haut = [0, v1, 16, v0] if cote > 0 else [0, v0, 16, v1]
        bas = [0, v0, 16, v1] if cote > 0 else [0, v1, 16, v0]
        el = {"from": [0, y, p0], "to": [16, y, p1], "faces": {"up": {"uv": haut, **f}, "down": {"uv": bas, **f}}}
        angle = penche * cote
    else:
        r = 270 if cote > 0 else 90
        el = {"from": [p0, y, 0], "to": [p1, y, 16], "faces": {"up": {"uv": [0, v0, 16, v1], "rotation": r, **f}, "down": {"uv": [0, v0, 16, v1], "rotation": r, **f}}}
        angle = -penche * cote
    el["rotation"] = {"origin": [8, y, 8], "axis": axe, "angle": angle}
    el["shade"] = False                                                  # feuillage mince : la lumière le traverse, pas de dessous noir
    return el


def dresse(axe, y, sorte, haut=8.0, tourne=None):
    """Voile dressé au-dessus de la hauteur y (2 faces)."""
    v0, v1 = bande(sorte)
    f = {"uv": [0, v0, 16, v1], "texture": "#rameau", "tintindex": 0}
    a, b = ([0, y, 8], [16, y + haut, 8]) if axe == "x" else ([8, y, 0], [8, y + haut, 16])
    el = {"from": a, "to": b, "faces": {k: dict(f) for k in (("north", "south") if axe == "x" else ("west", "east"))}}
    el["shade"] = False
    if tourne:
        el["rotation"] = {"origin": [8, y, 8], "axis": "y", "angle": tourne}
    return el


def modele(elements, ecorce):
    return {"ambientocclusion": False, "render_type": "minecraft:cutout_mipped",
            "textures": {"ecorce": ecorce, "rameau": NS + ":block/branches/rameau", "particle": ecorce}, "elements": elements}


def faces(m):
    return sum(len(e["faces"]) for e in m["elements"])


ECORCES = {"aiguilles": NS + ":block/ecorces/rousse", "feuilles": NS + ":block/ecorces/pin", "nue": NS + ":block/ecorces/pin"}


def modeles():
    """nom -> modèle ; deux dessins (n) par cas, tirés d'après l'endroit."""
    o = {}
    for sorte, ec in ECORCES.items():
        for h, y in HAUTEURS.items():
            for axe in ("x", "z"):
                for n in (0, 1):
                    s = 1 if n == 0 else -1
                    if sorte == "nue":                                      # arbre mort : trois bouts de bois, rien de vert
                        r1 = {"origin": [8, y, 8], "axis": "y", "angle": 45 * s}
                        r2 = {"origin": [8, y, 8], "axis": "z" if axe == "x" else "x", "angle": 22.5 * s}
                        e = [tige(axe, y), tige(axe, y + 0.4, 8, 15, 1.3, r1), tige(axe, y + 0.6, 3, 12, 1.2, r2)][:3 if h == "milieu" else 1]
                    elif h == "milieu":                                     # portillon (40 faces), barrière : 10 faces
                        e = [tige(axe, y), voile(axe, y, 1, 22.5, sorte), voile(axe, y, -1, 22.5, sorte), dresse(axe, y, sorte, 7.0 if n == 0 else 5.5)]
                    else:                                                   # trappe (6 faces) : pas une face de plus
                        e = [tige(axe, y), voile(axe, y, s, 22.5, sorte)]
                    o["%s_%s_%s_%d" % (sorte, axe, h, n)] = modele(e, ec)
        y = HAUTEURS["milieu"]
        if sorte == "nue":
            o["nue_croix_milieu_0"] = modele([tige("x", y), tige("z", y - 0.3)], ec)
            o["nue_debout_milieu_0"] = modele([tige("y", 0, e=2.6)], ec)
        else:
            o[sorte + "_croix_milieu_0"] = modele([tige("x", y), tige("z", y - 0.3), voile("x", y, 1, 22.5, sorte), voile("x", y, -1, 22.5, sorte)], ec)
            o[sorte + "_debout_milieu_0"] = modele([tige("y", 0, e=2.6), dresse("x", 5.0, sorte, 9.0, 45)], ec)
    return o


def dessiner(lot):
    lot.image(NS + "/textures/block/branches/rameau", rameau())
    for nom, m in modeles().items():
        lot.json("%s/models/block/branches/%s.json" % (NS, nom), m)
    ec = NS + ":block/ecorces/sombre"                                    # andésite prise dans un tronc : même cube, en écorce
    lot.json("%s/models/block/branches/tronc.json" % NS, {"parent": "minecraft:block/cube_column", "textures": {"end": ec, "side": ec}})


if __name__ == "__main__":
    for k, m in modeles().items():
        print(k, faces(m))
