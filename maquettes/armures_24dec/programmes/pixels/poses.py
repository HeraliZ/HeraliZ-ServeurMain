import sys, importlib
import numpy as np
from PIL import Image
import rendu
from rendu import image
import jeu
from mannequin import tete, corps
PIV = {k: np.array([-v[0], 24 - v[1], v[2]], float) for k, v in jeu.PIVOTS.items()}
POSES = {"viser": {"head": (-3, -11, 0), "right_arm": (80, 6, 0), "left_arm": (80, -57, 0), "right_leg": (-28, 0, 0), "left_leg": (28, 0, 0)},
         "courir": {"right_arm": (-48, 0, 4), "left_arm": (48, 0, -4), "right_leg": (45, 0, 0), "left_leg": (-45, 0, 0)},
         "baisse": {"head": (25, 0, 0), "right_arm": (10, 0, 8), "left_arm": (-10, 0, -8)}}


def tourne(q, n, part, pose):
    if part not in pose:
        return q, n
    R, c = jeu.zyx(pose[part]), PIV[part]
    return (q - c) @ R.T + c, n @ R.T


def corps_partie(i):
    Q, im = corps(i)
    noms = ["body"] * 6 + ["right_arm"] * 6 + ["left_arm"] * 6 + ["right_leg"] * 6 + ["left_leg"] * 6
    return Q, noms, im


if __name__ == "__main__":
    nom = sys.argv[1]
    o = importlib.import_module(nom).tenue(8)
    Q = o.quads()
    vues = [("viser", 25), ("viser", 115), ("viser", 205), ("courir", 60), ("courir", 240), ("baisse", 40)]
    I = Image.new("RGB", (430 * len(vues), 700))
    for x, (p, a) in enumerate(vues):
        P = POSES[p]
        C = [([(*tourne(q, n, k, P), u) for q, n, u, v, k in Q], Image.fromarray(o.image))]
        tq, ti = tete(1)
        cq, noms, ci = corps_partie(1)
        C = [([(*tourne(q, n, "head", P), u) for q, n, u in tq], ti), ([(*tourne(q, n, k, P), u) for (q, n, u), k in zip(cq, noms)], ci)] + C
        I.paste(image(C, 430, 700, (0, 17.2, 0), 38, yaw=a, pitch=10, fond=(46, 49, 55)), (430 * x, 0))
    I.save(f"TRAVAIL/vues/{nom}_poses.png")
