#!/usr/bin/env python3
"""Refait les meubles à fouiller des grands lieux : militaire, atelier et soins (militaire.py), police, pompiers, hôpital, pharmacie et banque
(secours.py), mine et navire (mine_navire.py). Une image par famille, les maillages, modèles, états, objets, noms, et la table BlocsMeubles3.java.
Tout le travail est celui de fabriquer_meubles.py ; les autres familles ne sont pas touchées.

    python modules/monde/outils/meubles/fabriquer_militaire.py [--copie DOSSIER]"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fabriquer_meubles as F  # noqa: E402
import bureau  # noqa: E402,F401  (petits objets repris ici ; leurs meubles restent à leur famille)
import archives  # noqa: E402,F401
import salon  # noqa: E402,F401

F.FAMILLES = [("militaire", ("militaire",), 512), ("secours", ("secours",), 512), ("mine_navire", ("mine_navire",), 512)]
F.JAVA = F.JAVA.with_name("BlocsMeubles3.java")

if __name__ == "__main__":
    F.main()
