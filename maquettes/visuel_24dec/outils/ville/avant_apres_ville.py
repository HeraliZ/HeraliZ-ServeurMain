#!/usr/bin/env python3
"""
Images avant / après des textures de ville : vraie carte, hauteur d'yeux, couleurs et lumière du jeu (rendu logiciel, hors du jeu).

    python .../avant_apres_ville.py --regions DOSSIER/region --minecraft JAR_OU_DOSSIER --lots rues,facades --planche nom
        --titre "..." --texte "..." [--vues tcherno,belcourt] [--page] [--cache DOSSIER] [--neuf]

--page : en plus de la planche, chaque vue en deux images nues 1280 x 720 (maquettes/visuel_24dec/page/ville_<vue>_avant.jpg et _apres.jpg).
--neuf : ciel et lumière proposés par le lot « paysage » sur les deux images. Affiche la clarté et la saturation avant et après.
"""
import argparse
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
import vues as V  # noqa: E402
from etiquettes import coller, etiquette, titre  # noqa: E402

LOTS = ICI.parents[1]
# nom : (x, pieds, z, lacet, tangage, titre)
VUES = {
    "grande_ville_0": (-268.7, 71.7, 1656.3, 0.4, 0, "Grande ville, vers le sud"),
    "grande_ville_180": (-268.7, 71.7, 1656.3, 180.4, 0, "Grande ville, le trottoir"),
    "grande_ville_270": (-268.7, 71.7, 1656.3, 270.4, 0, "Grande ville, les immeubles"),
    "ville_voisine_90": (-609.7, 71.7, 1624.3, 90.4, 0, "Ville voisine, la cour"),
    "grande_ville_90": (-268.7, 71.7, 1656.3, 90.4, 0, "Grande ville, la vieille boutique"),
    "ville_voisine_0": (-609.7, 71.7, 1624.3, 0.4, 0, "Ville voisine, le mur de près"),
    "ville_voisine_180": (-609.7, 71.7, 1624.3, 180.4, 0, "Ville voisine, l'allée"),
    "ville_voisine_270": (-609.7, 71.7, 1624.3, 270.4, 0, "Ville voisine, la fenêtre"),
    "desert_0": (1235.3, 73.7, 152.3, 0.4, 0, "Ville du désert"),
    "tcherno": (-470.5, 71, 1703.5, 185, 2, "Tcherno, grande place"),
    "tcherno2": (-422.5, 71, 1658.5, 229, -1, "Tcherno, parking au pied des tours"),
    "belcourt": (-1049.5, 110, -722.5, 230, 0, "Belcourt, rue haute"),
    "belcourt2": (-913.5, 109, -816.5, 38, -3, "Belcourt, maisons rouges"),
    "valmont": (-1168.5, 70, 705.5, 277, -3, "Valmont, rue de la mairie"),
    "valmont2": (-1128.5, 70, 742.5, 218, 4, "Valmont, carrefour"),
    "valmont3": (-1000.5, 69, 770.5, 90, -4, "Valmont, rue du village"),
    "gaz": (565.5, 65, 1546.5, 90, 1, "Village du Gaz"),
    "gaz2": (358.5, 65, 1409.5, 6, 1, "Usine du Gaz"),
    "toit": (-415.5, 87, 1755.5, 177, 3, "Tcherno, sur un toit"),
    "cuisine": (-191.5, 86, 1550.5, 38, -2, "Un appartement de Tcherno"),
    "salle": (-304.5, 96, 1544.5, 54, -3, "Une salle d'eau"),
    "bureau": (-421.5, 86, 1745.5, 223, -1, "Un étage abandonné"),
    "refectoire": (-452.5, 81, 1770.5, 309, 6, "Un réfectoire"),
    "radio": (1305.5, 68, 1488.5, 317, 4, "Base Radio"),
    "radio2": (1496.5, 68, 1411.5, 46, 1, "Base Radio, bâtiments"),
}


def saturation(im):
    a, b = im.max(-1), im.min(-1)
    return float(np.where(a > 1e-6, (a - b) / np.maximum(a, 1e-6), 0).mean())


def deux(o, nom, piles, L=1280, H=720):
    """Les deux images d'une vue, même cadrage au point près."""
    x, y, z, lacet, tangage, _ = VUES[nom]
    c = (round(x / 64) * 64, round(z / 64) * 64)
    ims, m = [], []
    for i, p in enumerate(piles):
        f = o.cache / ("avant_%s_%g_%g_%g_%g.npz" % (nom, x, z, lacet, tangage)) if o.cache and not i else None
        if f and f.exists():                                             # le jeu d'aujourd'hui ne change pas : on ne le recalcule pas
            d = np.load(f)
            m.append(tuple(d["m"]))
            ims.append(Image.fromarray(d["im"]))
            continue
        sc = V.Scene(p, o.regions, *c, 144, o.cache)
        a = V.S.image(sc, (x, y + 1.62, z), lacet, tangage, L * 3 // 2, H * 3 // 2)
        m.append((float(a.mean()), saturation(a)))
        ims.append(V.S.en_image(a).resize((L, H), Image.LANCZOS))
        if f:
            np.savez_compressed(f, im=np.asarray(ims[-1]), m=m[-1])
    print("[ville] %-10s clarté %.3f -> %.3f (%+.0f %%)  saturation %.3f -> %.3f (%+.0f %%)" % (nom, m[0][0], m[1][0], 100 * (m[1][0] / m[0][0] - 1), m[0][1], m[1][1],
                                                                                          100 * (m[1][1] / m[0][1] - 1)), flush=True)
    return ims


def enregistrer(im, f, poids=690_000, qualite=90):
    """JPEG sous le poids demandé."""
    while True:
        im.save(f, quality=qualite, optimize=True, subsampling=0 if qualite > 84 else 2)
        if f.stat().st_size < poids or qualite < 60:
            return
        qualite -= 4


def main():
    ap = argparse.ArgumentParser(description="Avant / après des textures de ville")
    ap.add_argument("--regions", type=Path, required=True)
    ap.add_argument("--minecraft", type=Path)
    ap.add_argument("--lots", required=True)
    ap.add_argument("--vues", required=True)
    ap.add_argument("--planche", default="")
    ap.add_argument("--titre", default="")
    ap.add_argument("--texte", default="")
    ap.add_argument("--page", action="store_true")
    ap.add_argument("--cache", type=Path)
    o = ap.parse_args()
    piles = V.Pile(o.minecraft), V.Pile(o.minecraft, [LOTS / ("ville_" + n) / "assets" for n in o.lots.split(",")])
    lignes = []
    for v in o.vues.split(","):
        ims = deux(o, v, piles)
        if o.page:
            (LOTS / "page").mkdir(exist_ok=True)
            for im, s in zip(ims, ("avant", "apres")):
                im.save(LOTS / "page" / ("ville_%s_%s.jpg" % (v, s)), quality=85, optimize=True)
        p = [etiquette(i.resize((796, 448), Image.LANCZOS), t, 17) for i, t in zip(ims, ("AVANT", "APRÈS"))]
        lignes += [[titre(1600, VUES[v][5], hauteur=40)], [coller([p], 8)]]
    if o.planche:
        (LOTS / "planches").mkdir(exist_ok=True)
        note = " Image calculée hors du jeu sur la vraie carte, réglage Performance."
        enregistrer(coller([[titre(1600, o.titre, o.texte + note, 78)], *lignes], 0), LOTS / "planches" / (o.planche + ".jpg"))


if __name__ == "__main__":
    main()
