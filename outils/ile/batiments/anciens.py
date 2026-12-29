"""Bâtiments de l'ancienne carte, repris un par un (28/12, 22 h) : chacun entre dans le registre sous son nom `ancien_<x>_<z>` (le milieu de sa place sur l'ancienne
carte), avec sa vraie emprise, porte d'entrée au sud. Catalogue : anciennes/catalogue.py ; couleurs : anciennes/couleurs.json ; reprise : anciennes/reprise.py.
Par défaut depuis le 29/12 : les villes et hameaux de l'île en sont faits. Il faut donc l'ancienne carte (cache/ancienne/, Release « carte-loot ») : sans elle, ou
avec HZ_ANCIENS=0, rien n'est inscrit, et le plan ne tient qu'avec les villes fabriquées (HZ_ANCIENS=0 HZ_VILLES=villes/fabriques)."""
import os
import sys
from pathlib import Path

import registre as R

_A = Path(__file__).resolve().parent.parent / "anciennes"
if os.environ.get("HZ_ANCIENS", "1") not in ("", "0", "non"):
    if (_A.parent / "cache/ancienne").exists():
        if str(_A) not in sys.path:
            sys.path.insert(0, str(_A))
        import reprise
        reprise.inscrire(R)
    else:
        print("ANCIENNE CARTE ABSENTE (cache/ancienne) : les anciens bâtiments des villes ne peuvent pas être posés. La télécharger (Release « carte-loot », voir ile.yml), "
              "ou revenir aux bâtiments fabriqués : HZ_ANCIENS=0 HZ_VILLES=villes/fabriques", flush=True)
