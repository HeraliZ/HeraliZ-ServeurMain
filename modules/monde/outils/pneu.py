#!/usr/bin/env python3
"""Bloc « pneu » (heraliz_decors:pneu, identifiant et sens d'origine) : une pile de trois vrais pneus à la place du cube noir ; couché (axis x ou z), une défense
de quai ou une roue. Écrit les deux images (32 x 32, comme avant), les modèles de près et de loin (« _loin », pris tout seul au-delà de 32 blocs) et l'état.

    python modules/monde/outils/pneu.py
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from blocs_construction import A, C, F, X, Y, b, palette, reduire, uni  # noqa: E402
from peinture import doux, flou, mel, relief, rvb  # noqa: E402

GOMME, POUSSIERE, TROU = (68, 67, 68), (116, 101, 82), (26, 26, 28)
TALON = 3.9                                                                  # rayon du trou, en points de modèle (16 par bloc)


# ------------------------------------------------------------------------------------------------ images
def bandes():
    """Bandes de roulement de trois pneus, l'une sous l'autre (dix rangées de points chacune, une vide entre deux) : pavés usés, rainures, épaules sombres."""
    f, n, l = b(40, 40, 751, 2), b(6, 6, 752, 3), b(16, 16, 753, 3)
    c = uni(*GOMME) * (1 + (f - .5) * .16 + (l - .5) * .14)[..., None]
    H = np.zeros((C, C), np.float32)
    for i, (y0, pas) in enumerate(((0, 4), (11, 8), (22, 4))):
        y = Y - y0
        d = (y > -.5) & (y < 10.5)
        e = np.abs(y - 5)                                                    # 0 au milieu de la bande, 5 à l'épaule
        x = X + (e * .8 if i == 0 else (y - 5) * .8 if i == 1 else 2.0 * (y > 5))
        u = np.minimum(x % pas, pas - x % pas)
        t = np.maximum(doux(.62, .30, u) * (e < 4.2), doux(.55, .25, np.abs(e - (1.7, 1.2, 0)[i])))
        c = np.where(d[..., None], c * (1.18 - .10 * e / 5 - .60 * t - .36 * doux(3.9, 5.0, e))[..., None], c)
        H -= t * d
    c = mel(c, rvb(*POUSSIERE) * (.85 + .3 * f)[..., None], doux(.58, .80, n) * .30)
    return reduire(relief(c, flou(H * F, 1.0), .45))


def flanc():
    """Flanc vu de face : bourrelets en cercles, trou sombre au milieu."""
    r = np.hypot(X - 16, Y - 16) / 2
    f, l = b(40, 40, 755, 2), b(9, 9, 756, 3)
    c = uni(*GOMME) * (1 + (f - .5) * .12 + (l - .5) * .16)[..., None]
    c = c * np.interp(r, [3.6, 4.0, 4.5, 5.0, 5.4, 6.1, 6.5, 6.9, 7.4, 8.2], [.34, 1.32, 1.14, .78, 1.02, 1.10, .82, 1.20, 1.00, .74])[..., None]
    c = mel(c, rvb(*POUSSIERE), doux(.54, .80, l) * .28 * (r > TALON))
    return reduire(mel(c, uni(*TROU), doux(TALON + .05, TALON - .2, r)))


# ------------------------------------------------------------------------------------------------ modèle
class Modele:
    def __init__(self):
        self.f = {"bande": [], "flanc": []}

    def face(self, mat, p, uv, dehors):
        """Face vue du côté « dehors » (sinon le jeu ne la dessine pas) : l'ordre des points est retourné s'il le faut."""
        p = np.array(p, float)
        if np.dot(np.cross(p[1] - p[0], p[2] - p[0]) + np.cross(p[2] - p[0], p[3] - p[0]), dehors) < 0:
            p, uv = p[::-1], uv[::-1]
        self.f[mat].append((p, uv))

    def tour(self, h, n, tr=0.0):
        """Anneaux entre deux cercles (hauteur, rayon, v de l'image, décalage x, décalage z), vus de dehors ; bande de roulement répétée tous les quatre pans."""
        P = lambda i, q: (8 + q[3] + q[1] * math.cos(tr + 2 * math.pi * i / n), q[0], 8 + q[4] + q[1] * math.sin(tr + 2 * math.pi * i / n))  # noqa: E731
        for a, z in h:
            for i in range(n):
                u0, u1 = i % 4 / 4, i % 4 / 4 + .25
                m = tr + 2 * math.pi * (i + .5) / n
                self.face("bande", [P(i + 1, a), P(i, a), P(i, z), P(i + 1, z)], [(u1, a[2]), (u0, a[2]), (u0, z[2]), (u1, z[2])], (math.cos(m), 0, math.sin(m)))

    def bout(self, y, r, n, haut, fond):
        """Flanc (couronne un peu creuse) et paroi du trou, vus du dessus (haut) ou du dessous ; fond : hauteur où s'arrête le trou (None : paroi déjà faite)."""
        s = 1 if haut else -1
        P = lambda i, h, q: (8 + q * math.cos(2 * math.pi * i / n), h, 8 + q * math.sin(2 * math.pi * i / n))  # noqa: E731
        for i in range(n):
            q = [P(i, y - .3 * s, TALON), P(i + 1, y - .3 * s, TALON), P(i + 1, y, r), P(i, y, r)]
            self.face("flanc", q, [(p[0] / 16, p[2] / 16) for p in q], (0, s, 0))
            if fond is not None:
                m = 2 * math.pi * (i + .5) / n
                self.face("flanc", [q[0], q[1], P(i + 1, fond, TALON), P(i, fond, TALON)], [(.47, .47), (.53, .47), (.53, .53), (.47, .53)], (-math.cos(m), 0, -math.sin(m)))

    def disque(self, y, r, n, haut):
        """Flanc d'un seul tenant (de loin) : le trou est peint."""
        p = [(8 + r * math.cos(2 * math.pi * i / n), y, 8 + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
        for i in range(1, n - 1, 2):                                         # éventail de quadrilatères
            q = [p[0], p[i], p[i + 1], p[min(i + 2, n - 1)]]
            self.face("flanc", q, [(a[0] / 16, a[2] / 16) for a in q], (0, 1 if haut else -1, 0))

    def ecrire(self, nom):
        vs, vt, vn, L = {}, {}, {}, []
        rang = lambda d, x: d.setdefault(x, len(d) + 1)  # noqa: E731
        for mat, faces in self.f.items():
            L.append("usemtl " + mat)
            for p, uv in faces:
                n = np.cross(p[2] - p[0], p[3] - p[1])
                k = rang(vn, "%.4f %.4f %.4f" % tuple(n / np.linalg.norm(n) + 0.0))
                L.append("f " + " ".join("%d/%d/%d" % (rang(vs, "%.5f %.5f %.5f" % tuple(q / 16 + 0.0)), rang(vt, "%.5f %.5f" % t), k) for q, t in zip(p, uv)))
        t = ["# %s, écrit par modules/monde/outils/pneu.py" % nom, "mtllib pneu.mtl", "o " + nom] + ["v " + v for v in vs] + ["vt " + v for v in vt] + ["vn " + v for v in vn] + L
        (A / ("models/block/%s.obj" % nom)).write_text("\n".join(t) + "\n", encoding="utf-8", newline="\n")
        j = {"loader": "forge:obj", "model": "heraliz_decors:models/block/%s.obj" % nom, "flip_v": False, "automatic_culling": False, "shade_quads": True, "emissive_ambient": True,
             "ambientocclusion": False, "render_type": "minecraft:solid",
             "textures": {"bande": "heraliz_decors:block/pneu", "flanc": "heraliz_decors:block/pneu_bout", "particle": "heraliz_decors:block/pneu"}}
        (A / ("models/block/%s.json" % nom)).write_text(json.dumps(j, indent=1) + "\n", encoding="utf-8", newline="\n")
        return sum(map(len, self.f.values()))


def main():
    for nom, a in palette({"pneu": bandes(), "pneu_bout": flanc()}, 28).items():
        Image.fromarray(a, "RGB").save(A / ("textures/block/%s.png" % nom), "PNG", optimize=True)
    (A / "models/block/pneu.mtl").write_text("".join("newmtl %s\nmap_Kd #%s\nKa 0 0 0\n" % (m, m) for m in ("bande", "flanc")), encoding="utf-8", newline="\n")
    faces = {}
    for nom, couche in (("pneu", False), ("pneu_horizontal", True)):
        m = Modele()
        # du haut vers le bas ; deux pneus voisins partagent le même cercle (aucun jour entre eux, ni d'un bloc à l'autre), seuls leurs milieux sont décalés
        col = [(6.95, 0, 0), (6.8, .10, .05), (6.9, -.05, .10), (6.95, 0, 0)]
        for k, (r, dx, dz) in enumerate(((7.75, .30, -.20), (7.55, -.30, .25), (7.8, .15, .30))):
            y, v, h, bas = 16 - 16 * k / 3, 11 * k / 32, col[k], col[k + 1]
            q = (y - 8 / 3, r, v + 5 / 32, dx, dz)
            m.tour([((y, h[0], v, h[1], h[2]), q), (q, (y - 16 / 3, bas[0], v + 10 / 32, bas[1], bas[2]))], 12)
        m.bout(16, 6.95, 12, True, .3 if couche else 6)
        if couche:                                                                                            # l'autre flanc se voit aussi
            m.bout(0, 6.95, 12, False, None)
        faces[nom] = m.ecrire(nom)
        m = Modele()
        m.tour([((16, 7.5, 0, 0, 0), (0, 7.5, 1, 0, 0))], 8)
        m.disque(16, 7.5, 8, True)
        if couche:
            m.disque(0, 7.5, 8, False)
        faces[nom + "_loin"] = m.ecrire(nom + "_loin")
    print("[pneu] faces :", faces)


if __name__ == "__main__":
    main()
