#!/usr/bin/env python3
"""
Lots de textures du paysage (24/12) : dessinés par programme, graines fixes, rien de copié.

    python maquettes/visuel_24dec/outils/paysage/fabriquer24.py [--lots paysage_feuillages,...]    écrit maquettes/visuel_24dec/<lot>/assets
    python maquettes/visuel_24dec/outils/paysage/fabriquer24.py --verifier                          contrôle ces fichiers
    python maquettes/visuel_24dec/outils/paysage/fabriquer24.py --lots X --vers DOSSIER/assets       pose un lot dans un pack
Retirer un lot : effacer ses fichiers (--liste) et reprendre les anciens dans l'historique Git.
"""
import argparse
import importlib
import shutil
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
sys.path[:0] = [str(ICI), str(ICI.parents[2] / "visuel_23dec/outils")]
from commun import Lot  # noqa: E402

LOTS = {"paysage_teintes": "teintes24", "paysage_feuillages": "feuilles24", "paysage_feuilles": "touffes24", "paysage_herbes": "herbes24", "paysage_sols": "sols24", "paysage_troncs": "troncs24", "paysage_branches": "branches24", "paysage_pluie": "pluie24"}


PACK = ICI.parents[3] / "modules/monde/src/client/resources/resourcepacks/heraliz_terrain/assets"
# fichiers du pack en ligne qui ne servent plus une fois le lot posé : même dossier, absents du lot
MENAGE = {n: ("heralisz_utils/textures/block/leaves", "heralisz_utils/models/block/leaves") for n in ("paysage_feuillages", "paysage_feuilles")}


def retirer(nom, fichiers):
    """Anciens fichiers à effacer quand on pose le lot (retirer.txt)."""
    # paysage_feuilles remplace paysage_feuillages : ses fichiers en trop partent aussi
    packs = [PACK] + ([ICI.parents[1] / "paysage_feuillages/assets"] if nom == "paysage_feuilles" else [])
    vus = sorted({str(p.relative_to(k)) for k in packs for d in MENAGE.get(nom, ()) if (k / d).is_dir() for p in (k / d).iterdir()})
    return [v for v in vus if v not in fichiers]


def main():
    ap = argparse.ArgumentParser(description="Lots de textures du paysage (24/12)")
    ap.add_argument("--lots", default="")
    ap.add_argument("--verifier", action="store_true")
    ap.add_argument("--liste", action="store_true")
    ap.add_argument("--vers", type=Path)
    o = ap.parse_args()
    ecarts = 0
    for nom, module in LOTS.items():
        if (o.lots and nom not in o.lots.split(",")) or not (ICI / (module + ".py")).exists():
            continue
        lot = Lot()
        importlib.import_module(module).dessiner(lot)
        racine = o.vers or ICI.parents[1] / nom / "assets"
        if not (o.vers or o.verifier or o.liste) and racine.exists():
            shutil.rmtree(racine)
        for rel, b in sorted(lot.fichiers.items()):
            p = racine / rel
            if o.liste:
                print(nom, rel)
            elif o.verifier:
                if not p.is_file() or p.read_bytes() != b:
                    ecarts += 1
                    print("[paysage] différent ou absent :", nom, rel)
            else:
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_bytes(b)
        vieux = retirer(nom, lot.fichiers)
        if o.vers:                                                       # pose : l'ancien ménage est fait en même temps
            for v in vieux:
                (o.vers / v).unlink(missing_ok=True)
        elif not (o.verifier or o.liste) and nom in MENAGE and vieux:
            (racine.parent / "retirer.txt").write_text("\n".join(vieux) + "\n", encoding="utf8")
        if not o.liste:
            print("[paysage] %-20s %3d fichiers, %5.1f Ko" % (nom, len(lot.fichiers), sum(map(len, lot.fichiers.values())) / 1024))
    return 1 if ecarts else 0


if __name__ == "__main__":
    sys.exit(main())
