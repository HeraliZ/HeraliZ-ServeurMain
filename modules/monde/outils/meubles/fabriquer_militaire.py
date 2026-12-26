#!/usr/bin/env python3
"""Refait les meubles à fouiller des grands lieux : militaire, atelier et soins (militaire.py), police, pompiers, hôpital, pharmacie et banque
(secours.py), mine et navire (mine_navire.py), silo et réfectoires (silo_cantine.py). Une image par famille, les maillages, modèles, états, objets,
noms, et la table BlocsMeubles3.java. Tout le travail est celui de fabriquer_meubles.py ; les autres familles ne sont pas touchées.

    python modules/monde/outils/meubles/fabriquer_militaire.py [--familles secours,...] [--copie DOSSIER]"""
import importlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fabriquer_meubles as F  # noqa: E402
import bureau  # noqa: E402,F401  (petits objets repris ici ; leurs meubles restent à leur famille)
import archives  # noqa: E402,F401
import salon  # noqa: E402,F401


def meubles_de(programme):
    """Noms des meubles déclarés par ce programme, et pas par ceux qu'il reprend."""
    avant = set(F.A.FACES)
    importlib.import_module(programme)
    return tuple(n for n in F.A.FACES if n not in avant)


F.FAMILLES = [(p, (p,), t, meubles_de(p)) for p, t in (("militaire", 512), ("secours", 512), ("mine_navire", 512), ("silo_cantine", 256))]
F.JAVA = F.JAVA.with_name("BlocsMeubles3.java")

if __name__ == "__main__":
    F.main()
