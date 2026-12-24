"""Feuillages du 24/12 (32 points) : verts vivants, un dessus au soleil, trois côtés différents, sans noir ni gris (le dessous reprend
un côté : le jeu l'assombrit déjà de moitié).

Mêmes dessins de feuilles que l'étude du 23/12 (rosettes, rameaux d'aiguilles), mais les couleurs sont choisies telles que le joueur
les verra en plein jour, puis divisées par la teinte que le jeu applique à chaque arbre. Mêmes faces, mêmes tailles, et moins
d'images qu'en ligne. Le chemin contient « leaves » : sinon Embeddium remplace la couleur des trous (SpriteContentsMixin)."""
import math
import sys
from pathlib import Path

import numpy as np
import scipy.ndimage as nd

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "visuel_23dec/outils"))
from commun import N, NS, octets, reduire  # noqa: E402
from feuillages import bouquets, rameaux  # noqa: E402

FEUILLAGE = (158, 186, 92)                                               # teinte des feuilles en plaine (carte de couleurs du lot « teintes »)
BOULEAU, EPICEA, AUCUNE = (128, 167, 85), (97, 153, 97), (255, 255, 255)  # teintes fixes du jeu ; azalée : pas teintée

# espèce : (teinte du jeu, tons au soleil du plus sombre au plus clair, tons à l'ombre, couleur des pointes, part de pointes)
TONS = {
    "bouleau": (BOULEAU, [(70, 104, 46), (84, 120, 51), (98, 135, 57), (110, 148, 63), (120, 158, 70), (127, 165, 78), (128, 167, 84)],
                [(52, 82, 46), (62, 94, 49), (74, 106, 52)], (128, 157, 60), 0.14),
    "chene": (FEUILLAGE, [(62, 88, 38), (78, 107, 44), (95, 125, 50), (112, 142, 56), (128, 156, 63), (144, 169, 72), (157, 180, 84)],
              [(48, 71, 38), (58, 83, 41), (69, 95, 45)], (144, 156, 60), 0.10),
    "chene_noir": (FEUILLAGE, [(48, 74, 36), (61, 90, 41), (75, 107, 45), (90, 123, 50), (105, 138, 56), (121, 151, 64), (138, 163, 75)],
                   [(36, 58, 36), (45, 69, 39), (55, 81, 42)], (136, 140, 54), 0.10),
    "epicea": (EPICEA, [(38, 68, 40), (48, 83, 46), (59, 98, 52), (70, 112, 58), (80, 126, 66), (90, 139, 75), (97, 150, 86)],
               [(28, 52, 36), (36, 63, 40), (44, 74, 44)], (94, 134, 66), 0.12),
    "jungle": (FEUILLAGE, [(46, 84, 34), (58, 102, 39), (72, 120, 44), (87, 137, 50), (104, 153, 57), (122, 167, 67), (142, 180, 80)],
               [(34, 65, 35), (43, 77, 38), (54, 90, 41)], (140, 156, 54), 0.08),
    "acacia": (FEUILLAGE, [(78, 92, 42), (93, 108, 47), (109, 124, 53), (124, 139, 60), (138, 152, 68), (150, 164, 77), (158, 174, 88)],
               [(58, 72, 40), (69, 84, 43), (81, 97, 46)], (158, 142, 60), 0.18),
    "azalee": (AUCUNE, [(58, 92, 38), (72, 109, 43), (87, 127, 48), (103, 144, 55), (120, 160, 64), (138, 175, 76), (157, 189, 92)],
               [(44, 74, 37), (53, 85, 40), (63, 96, 43)], (150, 172, 64), 0.08),
}
ROSE = [(178, 84, 142), (206, 112, 168), (228, 146, 194), (246, 190, 220)]
# face du bloc : (clarté, vers le chaud (+) ou le froid (-))
FACES = {"dessus": (1.07, 0.35), "cote": (1.0, 0.0), "dessous": (0.93, -0.45)}


def tons(v, table):
    """Clarté 0..1 -> couleur du ton le plus proche (dessin net)."""
    t = np.array(table, float)
    return t[np.clip((v * len(t)).astype(int), 0, len(t) - 1)]


def finir(devant, derriere, espece, face="cote", couvert=0.76, nettete=1.2, contraste=0.23, rng=None):
    """Feuillage complet : devant opaque, trous transparents dont la couleur est celle des feuilles à l'ombre (profil Performance)."""
    teinte, soleil, ombre, pointe, part = TONS[espece]
    clarte, chaud = FACES[face]
    al = reduire(devant.a)
    vis = al >= max(np.quantile(al, 1 - couvert), 0.35)
    v, c, f = (reduire(z * devant.a) / np.maximum(al, 1e-3) for z in (devant.v, devant.c, devant.f))
    fleur = vis & (f > 0.5)
    vert = vis & ~fleur
    v = np.where(vis, v, v[vis].mean())
    v = v + nettete * (v - nd.gaussian_filter(v, 0.8, mode="wrap"))
    v = v - 0.55 * (nd.gaussian_filter(v, N / 5.0, mode="wrap") - v.mean())   # pas de grande tache qui se répète
    v = 0.5 + (v - v[vert].mean()) / v[vert].std() * contraste
    img = tons(v, soleil)
    # quelques pointes jaunies, bien réparties : les feuilles les plus chaudes et les plus claires de chaque coin de l'image
    q = c + 0.6 * (v - 0.5)
    q = q - nd.gaussian_filter(q, 4.0, mode="wrap")
    img[vert & (q > np.quantile(q[vert], 1 - part))] = np.array(pointe, float)
    img = img * (1 + 0.10 * chaud * np.array((1.0, 0.15, -1.2)))
    if fleur.any():
        img[fleur] = tons(0.5 + (v[fleur] - v[fleur].mean()) / (v[fleur].std() + 1e-6) * 0.24, ROSE)
    d = reduire(derriere.v)
    d = d - 0.5 * nd.gaussian_filter(d, N / 5.0, mode="wrap")
    fond = tons(0.5 + (d - d.mean()) / d.std() * 0.26, ombre) * (1 + 0.08 * chaud * np.array((1.0, 0.1, -1.0)))
    out = np.where(vis[..., None], img, fond) * clarte / np.array(teinte, float) * 255.0
    return np.dstack([octets(out), np.where(vis, 255, 0).astype(np.uint8)])


# ------------------------------------------------------------------------------------------------ dessins
def bouleau(g, face):
    r = np.random.default_rng(g)
    return finir(bouquets(r, 24, 6.0, (3, 4), (5.0, 6.6), (3.4, 4.4), etale=0.22, relief=0.45, ombre=0.42, nervure=0.0),
                 bouquets(r, 30, 5.0, (5, 7), (5.0, 6.6), (3.4, 4.2)), "bouleau", face)


def chene(g, face):
    r = np.random.default_rng(g)
    return finir(bouquets(r, 14, 7.8, (5, 6), (6.2, 8.0), (4.0, 5.2), etale=0.16, relief=0.45, ombre=0.40, nervure=0.08, dents=0.12),
                 bouquets(r, 20, 6.2, (5, 7), (6.2, 8.0), (4.0, 5.2)), "chene", face)


def chene_noir(g, face):
    r = np.random.default_rng(g)
    return finir(bouquets(r, 16, 7.2, (4, 6), (5.4, 7.2), (3.6, 4.6), etale=0.14, relief=0.42, ombre=0.40, nervure=0.10),
                 bouquets(r, 24, 5.6, (5, 7), (5.4, 7.2), (3.6, 4.6)), "chene_noir", face)


def epicea(g, face):
    r = np.random.default_rng(g)
    return finir(rameaux(r, 19, 5.7), rameaux(r, 30, 4.6), "epicea", face, couvert=0.78, nettete=0.9)


def jungle(g, face):
    r = np.random.default_rng(g)
    return finir(bouquets(r, 24, 5.6, (3, 4), (8.5, 12.0), (2.6, 3.4), etale=0.30, relief=0.50, ombre=0.45, nervure=0.0, pointe=0.60, sens=math.pi / 2, bout=0.10),
                 bouquets(r, 26, 5.2, (4, 5), (8.0, 11.0), (2.4, 3.2), sens=math.pi / 2), "jungle", face, couvert=0.82)


def acacia(g, face):
    r = np.random.default_rng(g)
    return finir(bouquets(r, 26, 5.6, (5, 7), (3.6, 4.8), (2.2, 3.0), etale=0.2, relief=0.35, ombre=0.40, nervure=0.0),
                 bouquets(r, 34, 4.8, (5, 7), (3.6, 4.8), (2.0, 2.8)), "acacia", face, couvert=0.80)


def azalee(g, face, fleurs=0):
    from feuillages import K, semis
    r = np.random.default_rng(g)
    T = bouquets(r, 24, 5.8, (4, 5), (4.6, 6.0), (3.0, 3.8), etale=0.2, chaud=0.35, relief=0.45, ombre=0.42, nervure=0.0)
    for x, y in semis(r, N, fleurs, 7.0):
        b = r.uniform(0, 2 * math.pi)
        for q in range(5):
            a = b + q * 2 * math.pi / 5
            T.forme((x + 1.7 * math.cos(a)) * K, (y + 1.7 * math.sin(a)) * K, a, 3.5 * K, 2.7 * K, 0.62, relief=0.3, nervure=0, bout=0.12, ombre=0.35 if q < 2 else 0.12, fleur=1.0)
        T.forme(x * K, y * K, 0, 1.2 * K, 1.2 * K, 0.95, relief=0, nervure=0, bout=0, ombre=0, fleur=1.0)
    return finir(T, bouquets(r, 32, 4.8, (5, 7), (4.6, 6.0), (3.0, 3.8)), "azalee", face, couvert=0.80)


# bloc -> (nom court, dessin, teinté, [(face, graine)...]) : la première image garde le nom du bloc (icône de l'objet, particules)
ESPECES = {
    "birch_leaves": ("bouleau", bouleau, True, [("cote", 3), ("cote", 11), ("cote", 8), ("dessus", 5)]),
    "spruce_leaves": ("epicea", epicea, True, [("cote", 1), ("cote", 2), ("cote", 7), ("dessus", 5)]),
    "oak_leaves": ("chene", chene, True, [("cote", 3), ("cote", 5), ("cote", 9), ("dessus", 7)]),
    "azalea_leaves": ("azalee", azalee, False, [("cote", 4), ("cote", 9), ("cote", 6), ("dessus", 2)]),
    "flowering_azalea_leaves": ("azalee_fleurs", lambda g, f: azalee(g, f, 6), False, [("cote", 4), ("cote", 7)]),
    "dark_oak_leaves": ("chene_noir", chene_noir, True, [("cote", 2), ("cote", 8), ("cote", 5)]),
    "jungle_leaves": ("jungle", jungle, True, [("cote", 3), ("cote", 6), ("cote", 9)]),
    "acacia_leaves": ("acacia", acacia, True, [("cote", 3)]),
    "mangrove_leaves": ("paletuvier", chene_noir, True, [("cote", 11)]),
}
COTES = ("north", "south", "west", "east")


def dessiner(lot, simple=False):
    """simple : une seule image de côté par arbre (lot des vraies feuilles : les cubes ne servent plus qu'au spawn et dans les arènes). Images, modèles et états de bloc. Chaque modèle garde 6 faces ; les dessins de côté changent d'une face et d'un bloc à l'autre."""
    faces = {f: {"uv": [0, 0, 16, 16], "texture": "#" + t, "tintindex": 0, "cullface": f}
             for f, t in (("down", "b"), ("up", "haut"), ("north", "a"), ("south", "b"), ("west", "c"), ("east", "a"))}
    corps = {"parent": "block/block", "textures": {"particle": "#a"}, "elements": [{"from": [0, 0, 0], "to": [16, 16, 16], "faces": faces}]}
    lot.json(NS + "/models/block/leaves/feuillage.json", corps)
    nu = {**corps, "elements": [{**corps["elements"][0], "faces": {f: {k: v for k, v in d.items() if k != "tintindex"} for f, d in faces.items()}}]}
    lot.json(NS + "/models/block/leaves/feuillage_nu.json", nu)
    for bloc, (court, dessin, teinte, images) in ESPECES.items():
        cotes, haut = [], None
        for k, (face, g) in enumerate(images):
            if simple and k and face == "cote":
                continue
            t = "minecraft:block/" + bloc if k == 0 else "%s:block/leaves/%s_%d" % (NS, court, k + 1)
            lot.image(t.replace(":", "/textures/"), dessin(g, face))
            if face == "cote":
                cotes.append(t)
            else:
                haut = t
        tirages, parent, n = [], NS + ":block/leaves/feuillage" + ("" if teinte else "_nu"), len(cotes)
        for k in range(n):
            a, b, c = (cotes[(k + q) % n] for q in range(3))
            lot.json("%s/models/block/leaves/%s_m%d.json" % (NS, court, k + 1), {"parent": parent, "textures": {"a": a, "b": b, "c": c, "haut": haut or c}})
            tirages += [{"model": "%s:block/leaves/%s_m%d" % (NS, court, k + 1), **({"y": y} if y else {})} for y in (0, 90, 180, 270)]
        lot.json("minecraft/blockstates/%s.json" % bloc, {"variants": {"": tirages}})
