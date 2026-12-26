#!/usr/bin/env python3
"""Fabrique les tenues (24/12) : pièces, images, icônes de l'inventaire et versions de loin, écrites dans les ressources du mod.

    python modules/equipement/outils/tenues/fabriquer.py [tenue ...]                tout (ou ces tenues)
    python modules/equipement/outils/tenues/fabriquer.py --vers DOSSIER [tenue ...]  la même chose dans un autre dossier (maquettes, essais)

Un fichier par tenue (citadin.py, ours.py...) : volumes simples et facettes peintes point par point, au grain de la peau du joueur (8 points par unité).
Jamais de retouche à la main dans les .json ni les .png. Demande numpy, Pillow et moderngl (icônes)."""
import importlib
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
RES = ICI.parents[1] / "src/client/resources/assets/heraliz_armory"
TENUES = ("citadin", "ranger", "gardien", "cobra", "siberie", "vipere", "belier", "blizzard", "ours", "mastodonte")
PIV = {"head": (0, 0, 0), "body": (0, 0, 0), "right_arm": (-5, 2, 0), "left_arm": (5, 2, 0), "right_leg": (-1.9, 12, 0), "left_leg": (1.9, 12, 0)}
# volumes de base, sans aucune face : le jeu y lit l'épaisseur du haut pour poser une ghillie ou un brassard par-dessus (ArmorModels.Fit)
MESURES = {"chest": {"body": [-4.55, 0.0, -2.62, 9.1, 13.1, 5.24], "right_arm": [-3.45, -2.0, -2.42, 4.6, 10.5, 4.84], "left_arm": [-1.15, -2.0, -2.42, 4.6, 10.5, 4.84]},
           "legs": {"right_leg": [-2.46, -0.2, -2.42, 4.4, 7.6, 4.84], "left_leg": [-1.94, -0.2, -2.42, 4.4, 7.6, 4.84]}}


def mesures(o):
    """Mesures du haut, avec la vraie grosseur de la manche à la hauteur du brassard : sans elle, il disparaît sous les manches matelassées (Sibérie, Blizzard, Mastodonte)."""
    M = {k: {p: list(b) for p, b in v.items()} for k, v in MESURES.items()}
    P = [q for (partie, q, *_), item in zip(o.f, o.items) if item == "chest" and partie == "right_arm" and q[:, 1].max() > 18.3 and q[:, 1].min() < 20.9]
    if P:
        P = np.concatenate(P)
        P = P[(P[:, 1] > 12) & (P[:, 1] < 23)]
        x, z = max(3.45, round(float(P[:, 0].max()) - 5, 2)), max(2.42, round(float(np.abs(P[:, 2]).max()), 2))      # dehors et devant, depuis l'épaule
        if x > 3.55 or z > 2.52:
            M["chest"]["right_arm"] = [-x, -2.0, -z, round(x + 1.15, 2), 10.5, 2 * z]
            M["chest"]["left_arm"] = [-1.15, -2.0, -z, round(x + 1.15, 2), 10.5, 2 * z]
    return M


def exporter(nom, racine):
    o = importlib.import_module(nom).tenue(8)
    o.reserve = 128                                                               # place libre dans l'image pour la version de loin
    Q = o.quads()
    H, W = o.image.shape[:2]
    f = racine / f"textures/models/armor/{nom}.png"
    f.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(o.image).save(f, optimize=True)
    P = {}
    for (q, n, u, verre, partie), item in zip(Q, o.items):
        n, pv, i = np.broadcast_to(n, (4, 3)), PIV[partie], [0, 3, 2, 1]          # haut gauche, haut droite, bas droite, bas gauche : le sens du jeu
        v = np.stack([-q[i, 0] - pv[0], 24 - q[i, 1] - pv[1], q[i, 2] - pv[2]], 1)
        m = np.stack([-n[i, 0], -n[i, 1], n[i, 2]], 1)
        d = {"v": [round(float(x), 3) for x in v.ravel()], "uv": [round(float(x), 2) for x in (u[i] * (W, H)).ravel()], "n": [round(float(x), 3) for x in m.ravel()]}
        P.setdefault(item, {"faces": {}, "verre": False})["faces"].setdefault(partie, []).append(d)
        P[item]["verre"] |= bool(verre)
    for item, p in P.items():
        j = {"texture": f"heraliz_armory:textures/models/armor/{nom}.png", "texture_size": [W, H],
             "parts": {k: [{"name": "mesure", "uv": [0, 0], "from": b[:3], "size": b[3:], "faces": []}] for k, b in mesures(o).get(item, {}).items()}, "slim_parts": {}, "faces": p["faces"]}
        if p["verre"]:
            j["translucent"] = True
        if item in ("head", "face"):
            j["hide_hat"] = True
        g = racine / f"armor/{nom}/{item}.json"
        g.parent.mkdir(parents=True, exist_ok=True)
        g.write_text(json.dumps(j, separators=(",", ":")) + "\n", encoding="utf-8", newline="\n")
    n = {k: sum(len(l) for l in v["faces"].values()) for k, v in P.items()}
    print(f"[tenues] {nom:11s} {sum(n.values())} faces {n} image {W} x {H}", flush=True)
    return o, Q


def main():
    a = sys.argv[1:]
    racine = RES
    if a[:1] == ["--vers"]:
        racine, a = Path(a[1]).resolve(), a[2:]
    noms = a or list(TENUES)
    import icones
    for n in noms:
        o, Q = exporter(n, racine)
        icones.ecrire(n, o, Q, racine / "textures/item")
    loin = [sys.executable, str(ICI.parent / "tenues_loin.py"), ",".join(noms)]
    subprocess.run(loin + (["--installer"] if racine == RES else ["--source", str(racine), "--sortie", str(racine)]), check=True)


if __name__ == "__main__":
    main()
