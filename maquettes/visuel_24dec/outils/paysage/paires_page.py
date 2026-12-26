#!/usr/bin/env python3
"""
Paires d'images avant / après sans texte (1280 x 720, même cadrage au point près) pour la page de validation.

    python maquettes/visuel_24dec/outils/paysage/paires_page.py [noms séparés par des virgules]
"""
import sys
from pathlib import Path

import numba
import numpy as np
from PIL import Image

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
import ambiance24 as A  # noqa: E402
import vues24 as V  # noqa: E402
import verdure24  # noqa: E402
from planches24 import BRANCHES, OUEST, VEGETATION  # noqa: E402

FEUILLES = BRANCHES + ("paysage_feuilles",)
# nom : (vue, réglages du ciel après, lots posés avant, lots posés après) ; avant = jeu en ligne sauf si des lots sont donnés
PAIRES = {
    "ciel_plage_midi": ("plage", {"tick": 6000}, (), ()), "ciel_riviere_couchant": ("riviere_ouest", {"tick": 12600}, (), ()),
    "ciel_ville_soir": ("ville_ouest", {"tick": 12200}, (), ()), "ciel_riviere_pluie": ("riviere", {"tick": 6000, "pluie": 1.0}, (), ()),
    "ciel_foret_midi": ("foret", {"tick": 6000}, (), ()),
    "vegetation_foret_midi": ("foret", {"tick": 6000}, (), VEGETATION), "vegetation_foret_matin": ("foret_est", {"tick": 1000, "brume": 0.8}, (), VEGETATION),
    "vegetation_pente": ("pente", {"tick": 6000}, (), VEGETATION), "vegetation_rocher": ("rocher", {"tick": 6000}, (), VEGETATION),
    "neige_soir": ("neige_ouest", {"tick": 12000, "froid": 1.0}, (), VEGETATION),
    "branches_foret_midi": ("rameaux4", {"tick": 6000}, VEGETATION, BRANCHES), "branches_sous_les_arbres": ("houppier", {"tick": 6000}, VEGETATION, BRANCHES),
    # vraies feuilles : le même décor, seules les feuilles changent
    "feuilles_dans_la_foret": ("rameaux2", {"tick": 6000}, BRANCHES, FEUILLES), "feuilles_sous_les_arbres": ("houppier", {"tick": 6000}, BRANCHES, FEUILLES),
    "feuilles_lisiere": ("lisiere2", {"tick": 6000}, BRANCHES, FEUILLES), "feuilles_buissons": ("buisson", {"tick": 6000}, BRANCHES, FEUILLES),
    # tout à la fois : le jeu d'avant le 24/12, puis ciel, lumière, herbe, troncs, branches et feuilles ensemble
    "tout_foret_midi": ("foret", {"tick": 6000}, (), FEUILLES), "tout_foret_matin": ("foret_est", {"tick": 1000, "brume": 0.8}, (), FEUILLES),
    "tout_sous_les_arbres": ("houppier", {"tick": 6000}, (), FEUILLES), "tout_pente": ("pente", {"tick": 6000}, (), FEUILLES),
    "tout_riviere_couchant": ("riviere_ouest", {"tick": 12600}, (), FEUILLES), "tout_neige_soir": ("neige_ouest", {"tick": 12000, "froid": 1.0}, (), FEUILLES),
}


def main():
    voulues = sys.argv[1].split(",") if len(sys.argv) > 1 else list(PAIRES)
    numba.set_num_threads(2)
    R, MC, cache = V.chemins()
    zones, nuages, sortie = A.Zones(R.replace("region", "data/heraliz_zones.json")), V.nuages_defaut(), ICI.parents[1] / "page"
    verts = verdure24.tables()
    sortie.mkdir(parents=True, exist_ok=True)
    for nom in voulues:
        vue, reg, lots0, lots1 = PAIRES[nom]
        x, z, lacet, tangage = {**V.VUES, **OUEST}[vue]
        for i, lots in enumerate((lots0, lots1)):
            sc = V.SceneRapide(V.pile(MC, lots), R, int(x), int(z), cache=cache, branches="paysage_branches" in lots)
            neuf = bool(i or lots0)
            dessine = A.image
            if "paysage_feuilles" in lots:
                import touffes24
                dessine = lambda sc, *k, **o: touffes24.SceneTouffes(sc).image(*k, **o)  # noqa: E731
            a = dessine(sc, (x, sc.sol(x, z) + 1.62, z), lacet, tangage, A.Etat(neuf=neuf, zone=zones.niveau(x, z), **reg), L=1920, H=1080, tex_nuages=nuages,
                        verdure=verts if neuf and nom[:4] != "ciel" else None)
            im = Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8)).resize((1280, 720), Image.LANCZOS)
            f = sortie / ("%s_%s.jpg" % (nom, ("avant", "apres")[i]))
            im.save(f, quality=85, optimize=True)
            print("[page] %-34s %4d Ko  clarté %.3f saturation %.3f" % (f.name, f.stat().st_size // 1024, *A.mesures(a)), flush=True)


if __name__ == "__main__":
    main()
