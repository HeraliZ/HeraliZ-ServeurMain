#!/usr/bin/env python3
"""
Textures proposées par l'étude visuelle du 23/12 : dessinées par programme, graines fixes, rien de copié.

    python maquettes/visuel_23dec/outils/fabriquer.py                 écrit chaque lot dans ../textures_proposees/<lot>/assets
    python maquettes/visuel_23dec/outils/fabriquer.py --verifier      contrôle que ces fichiers sont bien ceux du programme
    python maquettes/visuel_23dec/outils/fabriquer.py --lots A,B1 --vers DOSSIER/assets
                                                                      écrit des lots choisis dans un pack (heraliz_terrain)

Pour mettre un lot en ligne APRÈS accord du propriétaire : --vers
modules/monde/src/client/resources/resourcepacks/heraliz_terrain/assets, puis python outils/atlas_blocs.py --verifier.
Pour revenir en arrière : effacer les fichiers du lot (liste : --liste), sauf grass_block_side.png (lot E), à reprendre de
l'historique Git. Besoin : numpy, scipy, Pillow.
"""
import argparse
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
import eau  # noqa: E402
import ecorces  # noqa: E402
import feuillages  # noqa: E402
import sols  # noqa: E402
from commun import Lot  # noqa: E402

LOTS = {"A_feuillages": feuillages.dessiner, "B1_troncs": ecorces.dessiner_troncs, "B2_branches": ecorces.dessiner_branches,
        "C_eau": eau.dessiner, "D_sable": sols.dessiner_sable, "E_terre": sols.dessiner_terre, "F_litiere": sols.dessiner_litiere}


def choisir(codes):
    """« A,B1,C » -> noms des lots (B : les deux moitiés B1 et B2)."""
    c = [q.strip().upper() for q in codes.split(",") if q.strip()]
    return [n for n in LOTS if any(n.split("_")[0].startswith(q) for q in c)]


def main():
    ap = argparse.ArgumentParser(description="Textures proposées (étude visuelle du 23/12)")
    ap.add_argument("--verifier", action="store_true")
    ap.add_argument("--liste", action="store_true")
    ap.add_argument("--lots", default="A,B,C,D,E,F")
    ap.add_argument("--vers", type=Path)
    o = ap.parse_args()
    ecarts = 0
    for nom in choisir(o.lots):
        lot = Lot()
        LOTS[nom](lot)
        racine = o.vers or ICI.parent / "textures_proposees" / nom / "assets"
        for rel, b in sorted(lot.fichiers.items()):
            p = racine / rel
            if o.liste:
                print(nom, rel)
            elif o.verifier:
                if not p.is_file() or p.read_bytes() != b:
                    ecarts += 1
                    print("[visuel] différent ou absent :", nom, rel)
            else:
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_bytes(b)
        if not o.liste:
            print("[visuel] %-14s %3d fichiers, %5.1f Ko" % (nom, len(lot.fichiers), sum(map(len, lot.fichiers.values())) / 1024))
    return 1 if ecarts else 0


if __name__ == "__main__":
    sys.exit(main())
