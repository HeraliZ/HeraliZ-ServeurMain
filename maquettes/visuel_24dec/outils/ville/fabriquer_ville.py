#!/usr/bin/env python3
"""
Textures des villes, par famille : dessinées par programme à partir de photos CC0 (ambientCG), graines fixes.

    python maquettes/visuel_24dec/outils/ville/fabriquer_ville.py                     écrit chaque famille dans maquettes/visuel_24dec/ville_<famille>/assets
    python .../fabriquer_ville.py --familles rues,facades --vers DOSSIER/assets       écrit des familles choisies dans un pack (heraliz_terrain)
    python .../fabriquer_ville.py --liste | --verifier

Photos : dossier donné par --matieres (une sous-dossier par matière ambientCG, 1K JPG ; liste dans matieres.txt). Besoin : numpy, scipy, Pillow.
"""
import argparse
import importlib
import re
import shutil
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
import atelier  # noqa: E402

REFAITS = re.compile(r"/(enduit_(blanc|bleu|sable|ocre)(_use)?|mur_prison(_bas)?)(_\d+m?)?\.(json|png)$")
FAMILLES = ["rues", "facades", "toits", "interieurs", "industrie"]


def main():
    ap = argparse.ArgumentParser(description="Textures des villes (24/12)")
    ap.add_argument("--familles", default=",".join(FAMILLES))
    ap.add_argument("--vers", type=Path)
    ap.add_argument("--matieres", type=Path)
    ap.add_argument("--liste", action="store_true")
    ap.add_argument("--verifier", action="store_true")
    o = ap.parse_args()
    if o.matieres:
        atelier.MATIERES.insert(0, o.matieres)
    ecarts = 0
    for nom in o.familles.split(","):
        if not (ICI / (nom + ".py")).is_file():
            continue
        lot = atelier.Lot()
        importlib.import_module(nom).dessiner(lot)
        lot.fichiers = {k: v for k, v in lot.fichiers.items() if not REFAITS.search(str(k))}      # repeints le 26/12 par modules/monde/outils/rue2/interieurs.py
        fin = o.vers or ICI.parents[1] / ("ville_" + nom) / "assets"
        seul = not (o.liste or o.verifier or o.vers)                      # dossier de cette famille seulement : refait à côté, puis échangé d'un coup
        racine = fin.with_name("assets.neuf") if seul else fin
        if seul and racine.is_dir():
            shutil.rmtree(racine)
        for rel, b in sorted(lot.fichiers.items()):
            p = racine / rel
            if o.liste:
                print(nom, rel)
            elif o.verifier:
                if not p.is_file() or p.read_bytes() != b:
                    ecarts += 1
                    print("[ville] différent ou absent :", nom, rel)
            else:
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_bytes(b)
        if seul:
            vieux = fin.with_name("assets.vieux")
            if fin.is_dir():
                fin.rename(vieux)
            racine.rename(fin)
            if vieux.is_dir():
                shutil.rmtree(vieux)
        if not o.liste:
            print("[ville] %-12s %3d fichiers, %6.1f Ko" % (nom, len(lot.fichiers), sum(map(len, lot.fichiers.values())) / 1024))
    return 1 if ecarts else 0


if __name__ == "__main__":
    sys.exit(main())
