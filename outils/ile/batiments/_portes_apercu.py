"""Dessine les grandes portes du module bunker (écluse ronde, portes à carte) dans l'aperçu : leurs modèles OBJ ne sont pas lus par le moteur commun.

    import apercu, _portes_apercu ; _portes_apercu.brancher(apercu)        # une fois, avant la première scène

Sens du jeu (LegacyAnimator.setupBlockTransform) : +x du modèle vers `facing`, largeur le long de z ; la porte blindée ronde recule vers l'intérieur."""
from pathlib import Path

import numpy as np

R = Path("modules/bunker/src/client/resources/assets/heralisz_bunker/models/block/doors")
T = "heralisz_bunker:block/doors/"
#  nom : (textures par matière, première et dernière case en largeur, largeur sur l'axe x du modèle ?, décalage en y)
P = {"round_airlock_door": ({}, -1, 2, False, 0), "vault_door": ({"default": T + "vault_door_3", "label": T + "label_101"}, -2, 2, False, 0),
     "large_vehicle_door": ({}, -3, 3, True, 0), "secure_access_door": ({}, -2, 2, False, 1), "qe_containment_door": ({}, -1, 1, False, 0),
     "qe_sliding_door": ({}, 0, 1, False, 0), "water_door": ({}, -1, 1, True, 0), "fire_door": ({}, -1, 2, True, 0), "cargo_door": ({}, -1, 1, False, 0),
     "sliding_seal_door": ({}, 0, 0, False, 0), "sliding_blast_door": ({}, -3, 3, False, 0)}
_garde = {}


def quads(nom, face, A):
    if (nom, face) in _garde:
        return _garde[nom, face]
    tex, x0, x1, large_x, dy = P[nom]
    vs, vt, faces, mat = [], [], [], None
    for l in (R / (nom + ".obj")).read_text().splitlines():
        t = l.split()
        if not t:
            continue
        if t[0] == "v":
            vs.append([float(q) for q in t[1:4]])
        elif t[0] == "vt":
            vt.append((float(t[1]), 1 - float(t[2])))
        elif t[0] == "usemtl":
            mat = t[1]
        elif t[0] == "f":
            faces.append((mat, [q.split("/") for q in t[1:]]))
    V = np.array(vs)
    if large_x:                                                      # modèles dessinés en largeur sur x
        V = np.stack([-V[:, 2], V[:, 1], V[:, 0]], 1)
    cadre = V if nom != "vault_door" else V[V[:, 2] <= 2.51]
    V[:, 2] += (x0 + x1) / 2 - (cadre[:, 2].min() + cadre[:, 2].max()) / 2
    V[:, 1] += dy
    # nord : x du monde = z du modèle, z du monde = -x du modèle ; puis quart de tour par quart de tour
    x, z = V[:, 2].copy(), -V[:, 0]
    for _ in range(("north", "east", "south", "west").index(face)):
        x, z = -z, x
    W = np.stack([x + 0.5, V[:, 1], z + 0.5], 1)
    out = []
    for m, f in faces:
        p = [W[int(q[0]) - 1] for q in f]
        uv = [vt[int(q[1]) - 1] if len(q) > 1 and q[1] else (0, 0) for q in f]
        for k in range(1, len(p) - 1, 2):
            a = [p[0], p[k], p[k + 1], p[min(k + 2, len(p) - 1)]]
            b = [uv[0], uv[k], uv[k + 1], uv[min(k + 2, len(p) - 1)]]
            out.append(A._Mo.Quad(a, b, tex.get(m, T + nom), -1, None, True, False, "cutout", 0))
    _garde[nom, face] = out
    return out


def brancher(A):
    if getattr(A, "_portes_branchees", False):
        return
    A._portes_branchees = True
    v0, m0 = A._variantes, A._maille

    def variantes(pile, k):
        n = k.split("[")[0].split("#")[0]
        c = n.split(":")[-1]
        if n.startswith("heralisz_bunker:") and c in P:
            e, _, o = k.partition("#")
            f = A._p0(e)[1].get("facing", "north")
            return [[(1, {"model": "@porte:%s,%s" % (c, f) + ("#" + o if o else "")})]]
        return v0(pile, k)

    def maille(nom, f):
        return quads(nom[6:], f, A) if nom.startswith("porte:") else m0(nom, f)
    A._variantes = A.Sc.variantes = variantes
    A._maille = maille
