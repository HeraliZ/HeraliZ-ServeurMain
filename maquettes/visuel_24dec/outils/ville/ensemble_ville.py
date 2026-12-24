#!/usr/bin/env python3
"""
Les villes avec TOUT ce qui est proposé le 24/12 : nos textures, celles du paysage, son ciel et sa lumière. Avant = le jeu en ligne.

    HZ_ESSAI=DOSSIER python .../ensemble_ville.py --minecraft JAR_OU_DOSSIER --cache DOSSIER --vues tcherno:midi,valmont:soir --planche ville_6_tout_ensemble [--page]

Moments : matin, midi, soir, couchant, pluie (ceux de outils/paysage/vues24.py).
"""
import argparse
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ICI = Path(__file__).resolve().parent
sys.path[:0] = [str(ICI), str(ICI.parent / "paysage")]
import ambiance24 as A  # noqa: E402
import verdure24  # noqa: E402
import vues as V  # noqa: E402
import vues24  # noqa: E402
from avant_apres_ville import LOTS, VUES, enregistrer, saturation  # noqa: E402
from etiquettes import coller, etiquette, titre  # noqa: E402

NOMS = {"matin": "le matin", "midi": "à midi", "soir": "le soir", "couchant": "au coucher du soleil", "pluie": "sous la pluie"}


def main():
    ap = argparse.ArgumentParser(description="Villes : toutes les propositions ensemble")
    ap.add_argument("--minecraft", type=Path)
    ap.add_argument("--cache", type=Path)
    ap.add_argument("--vues", required=True)
    ap.add_argument("--planche", default="")
    ap.add_argument("--titre", default="Villes : tout ensemble")
    ap.add_argument("--texte", default="Nos murs, rues et toits, avec le ciel, la lumière et la verdure proposés.")
    ap.add_argument("--page", action="store_true")
    o = ap.parse_args()
    R = Path(vues24.chemins()[0])
    zones, nuages, verts = A.Zones(R.parent / "data/heraliz_zones.json"), vues24.nuages_defaut(), verdure24.tables()
    tous = sorted(p / "assets" for p in LOTS.iterdir() if p.name.startswith(("paysage_", "ville_")) and (p / "assets").is_dir())
    piles, lignes = (V.Pile(o.minecraft), V.Pile(o.minecraft, tous)), []
    for q in o.vues.split(","):
        nom, moment = q.split(":")
        x, y, z, lacet, tangage, t = VUES[nom]
        ims, m = [], []
        for i, p in enumerate(piles):
            sc = V.Scene(p, R, round(x / 64) * 64, round(z / 64) * 64, 144, o.cache)
            e = vues24.etat(sc, x, z, zones, moment, bool(i))
            a = A.image(sc, (x, y + 1.62, z), lacet, tangage, e, L=1920, H=1080, tex_nuages=nuages, verdure=verts if i else None)
            m.append((float(a.mean()), saturation(a)))
            ims.append(V.S.en_image(a).resize((1280, 720), Image.LANCZOS))
        print("[ville] %-10s %-8s clarté %.3f -> %.3f (%+.0f %%)  saturation %.3f -> %.3f (%+.0f %%)" % (nom, moment, m[0][0], m[1][0], 100 * (m[1][0] / m[0][0] - 1), m[0][1], m[1][1],
                                                                                                   100 * (m[1][1] / m[0][1] - 1)), flush=True)
        if o.page:
            for im, s in zip(ims, ("avant", "apres")):
                im.save(LOTS / "page" / ("ville_tout_%s_%s_%s.jpg" % (nom, moment, s)), quality=85, optimize=True)
        lignes += [[titre(1600, "%s, %s" % (t, NOMS[moment]), hauteur=40)],
                   [coller([[etiquette(im.resize((796, 448), Image.LANCZOS), s, 17) for im, s in zip(ims, ("AVANT", "APRÈS"))]], 8)]]
    if o.planche:
        enregistrer(coller([[titre(1600, o.titre, o.texte + " Image calculée hors du jeu, vraie carte.", 78)], *lignes], 0), LOTS / "planches" / (o.planche + ".jpg"))


if __name__ == "__main__":
    main()
