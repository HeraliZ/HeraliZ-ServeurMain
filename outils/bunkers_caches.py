"""Les bunkers ne doivent se repérer sur rien de ce que reçoivent les joueurs (24/12, décision du propriétaire).

    python outils/bunkers_caches.py --verifier                          les fichiers du dépôt (outils/verifier.py)
    python outils/bunkers_caches.py --verifier --crac <dossier> --fond <dossier>    ceux d'une île qu'on vient de fabriquer (ile.yml)

Deux contrôles, dans le rond qui contient tout le bâti de chaque lieu secret (« secrets » de zones_construction.json) :
  - zones_construction_carte.png : aucun contour de grand lieu, sauf celui d'un vrai voisin, écrit avec le masque (« voisins » : son nom, ses points, leur
    distance) ; les maisons voisines, en trait fin, sont permises. Un contour d'aérodrome qui passe là se verrait pareil sans le bunker ;
  - vue du ciel : ses couleurs se retrouvent juste autour, et aucune dalle grise d'un seul tenant (béton, toit) ; les rochers sont beiges et mêlés.
Le 24/12, le butin d'un bunker rangé dans l'aérodrome redessinait son contour, et l'héliport se voyait du ciel. Besoin : numpy et Pillow.
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

DEPOT = Path(__file__).resolve().parent.parent
CRAC = DEPOT / "serveur/config/crac"
FOND = DEPOT / "modules/monde/src/client/resources/assets/heraliz_carte/carte"
GRAND = 170           # contour de grand lieu dans l'image de la carte (outils/zones_construction.py)
VOISIN_MINI = 40      # blocs : comme dans outils/zones_construction.py
AUTOUR = 60           # blocs de nature comparés autour du rond
PAS = 12              # deux couleurs à moins d'un pas sont la même
ETRANGERES = 0.6      # % de points sans pareil autour : au-delà, quelque chose de construit se voit
GRIS, DALLE = 16, 20  # écart entre rouge, vert et bleu d'un gris ; points permis au milieu d'un carré de 7 presque tout gris


def secrets(j):
    """[(nom, x, z, rayon du bâti)] : le rayon écrit dans le fichier, sans sa marge."""
    par = {(l["x"], l["z"]): l["rayon"] - l["marge"] for l in j["lieux"]}
    return [(s["nom"], s["x"], s["z"], par[s["x"], s["z"]]) for s in j.get("secrets", [])]


def rond(x0, z0, l, h, pas, x, z, r):
    zz, xx = np.ogrid[:h, :l]
    return (x0 + pas * (xx + 0.5) - x) ** 2 + (z0 + pas * (zz + 0.5) - z) ** 2 <= r * r


def contours(crac, j):
    fautes = []
    carte = np.array(Image.open(crac / j["carte"]).convert("L"))
    masque = np.array(Image.open(crac / j["masque"]).convert("L")) > 127
    if carte.shape != masque.shape or not ((carte > 0) == masque).all():
        fautes.append("l'image de la carte et le masque du serveur ne sont pas du même calcul : relancer outils/zones_construction.py")
    voisins = {(s["x"], s["z"]): s.get("voisins", []) for s in j.get("secrets", [])}
    for nom, x, z, r in secrets(j):
        reste = rond(j["x0"], j["z0"], carte.shape[1], carte.shape[0], j["pas"], x, z, r) & (carte == GRAND)
        for v in voisins[x, z]:
            if v["distance"] < VOISIN_MINI:
                fautes.append("%s : « %s » a un point à %d blocs de lui (%d au moins), sans doute au bunker" % (nom, v["nom"], v["distance"], VOISIN_MINI))
                continue
            for a, b in v["points"]:
                reste &= ~rond(j["x0"], j["z0"], carte.shape[1], carte.shape[0], j["pas"], a, b, v["marge"] + 2 * j["pas"])
        n = int(reste.sum())
        if n:
            c, l = np.nonzero(reste)[1].mean(), np.nonzero(reste)[0].mean()
            px, pz = j["x0"] + j["pas"] * c, j["z0"] + j["pas"] * l
            pres = min((((q["x"] - px) ** 2 + (q["z"] - pz) ** 2) ** 0.5 - q["rayon"], q["nom"]) for q in j["lieux"] if q["genre"] != "maison" and (q["x"], q["z"]) != (x, z))
            fautes.append("%s : %d case(s) de contour de grand lieu chez lui sans voisin qui les explique, vers (%d, %d), à %d blocs de son milieu ; grand lieu le plus proche : %s"
                          % (nom, n, px, pz, ((px - x) ** 2 + (pz - z) ** 2) ** 0.5, pres[1]))
    return fautes


def morceau(fond, info, x0, z0, x1, z1):
    """Vue du ciel de ce rectangle de blocs."""
    t, img = info["tuile"], Image.new("RGB", (x1 - x0, z1 - z0))
    a, b = x0 - info["x0"], z0 - info["z0"]
    for i in range(max(0, a // t), min(info["colonnes"] - 1, (x1 - info["x0"] - 1) // t) + 1):
        for k in range(max(0, b // t), min(info["lignes"] - 1, (z1 - info["z0"] - 1) // t) + 1):
            img.paste(Image.open(fond / ("satellite_%d_%d.png" % (i, k))).convert("RGB"), (i * t - a, k * t - b))
    return np.array(img).astype(int)


def dalles(im, dedans):
    """Points du rond au milieu d'un carré de 7 x 7 gris aux quatre cinquièmes."""
    g = ((im.max(2) - im.min(2) < GRIS) & (im.mean(2) > 70)).astype(int)
    c = np.cumsum(np.cumsum(np.pad(g, ((4, 3), (4, 3))), 0), 1)
    return int(((c[7:, 7:] - c[:-7, 7:] - c[7:, :-7] + c[:-7, :-7] >= 0.8 * 49) & dedans).sum())


def ciel(fond, j):
    fautes, dit = [], []
    info = json.loads((fond / "carte.json").read_text(encoding="utf-8"))
    if info["blocsParPixel"] != 1:
        return ["vue du ciel à %d blocs par point : ce contrôle en veut un" % info["blocsParPixel"]], dit
    for nom, x, z, r in secrets(j):
        d = r + AUTOUR
        im = morceau(fond, info, x - d, z - d, x + d, z + d)
        dedans = rond(x - d, z - d, 2 * d, 2 * d, 1, x, z, r)
        c = im // PAS + 1
        # une couleur vue moins de trois fois autour ne compte pas ; les couleurs voisines comptent
        n = np.zeros((25, 25, 25), int)
        np.add.at(n, tuple(c[~dedans].T), 1)
        vues = np.zeros(n.shape, bool)
        for q in np.ndindex(3, 3, 3):
            vues |= np.roll(n >= 3, [v - 1 for v in q], (0, 1, 2))
        part, gris = 100.0 * (~vues[tuple(c[dedans].T)]).mean(), dalles(im, dedans)
        dit.append("%s %.2f %% de couleurs étrangères et %d point(s) de dalle" % (nom, part, gris))
        if part > ETRANGERES or gris > DALLE:
            fautes.append("%s se voit du ciel : %.2f %% de couleurs étrangères (%.1f au plus), %d points de dalle grise (%d au plus)" % (nom, part, ETRANGERES, gris, DALLE))
    return fautes, dit


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--verifier", action="store_true")
    p.add_argument("--crac", type=Path, default=CRAC)
    p.add_argument("--fond", type=Path, default=FOND)
    a = p.parse_args()
    j = json.loads((a.crac / "zones_construction.json").read_text(encoding="utf-8"))
    fautes = contours(a.crac, j)
    if not j.get("secrets"):
        fautes.append("aucun lieu secret dans zones_construction.json")
    f, dit = ciel(a.fond, j)
    fautes += f
    for l in fautes:
        print("[bunkers_caches] " + l)
    print("[bunkers_caches] %d problème(s) ; %s" % (len(fautes), ", ".join(dit) or "vue du ciel pas mesurée"))
    sys.exit(1 if fautes else 0)


if __name__ == "__main__":
    main()
