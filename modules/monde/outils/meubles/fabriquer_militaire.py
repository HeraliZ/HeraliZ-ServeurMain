#!/usr/bin/env python3
"""Refait les meubles militaires, d'atelier et de soins (militaire.py) : une image à eux, leurs maillages, modèles, états, objets, noms, et la table
BlocsMeubles3.java. Tout le travail est celui de fabriquer_meubles.py ; les autres familles ne sont pas touchées.

    python modules/monde/outils/meubles/fabriquer_militaire.py [--copie DOSSIER]"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fabriquer_meubles as F  # noqa: E402
import bureau  # noqa: E402,F401  (petits objets repris par militaire.py ; leurs meubles restent à leur famille)
import archives  # noqa: E402,F401

F.FAMILLES = [("militaire", ("militaire",), 512)]
F.JAVA = F.JAVA.with_name("BlocsMeubles3.java")

if __name__ == "__main__":
    F.main()
