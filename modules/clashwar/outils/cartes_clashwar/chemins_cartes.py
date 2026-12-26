"""Chemins des outils des cartes du ClashWar, relatifs au dépôt : données du module (structures/ et cartes/, où les
générateurs écrivent) et dossier de sortie des images et des mesures (build/, hors de Git).

Les cinq lieux ont été refaits, neufs et simples, le 24/12 (demande du propriétaire) : formes communes dans simple.py, un générateur par
lieu. Une moitié est écrite, l'autre est la même tournée d'un demi-tour (xl_lib.Sym).

Outils (Python 3.10 ou plus, avec numpy, scipy et Pillow : pip install numpy scipy pillow) :
    python generer_depot.py            refait la carte (structures/ et cartes/ du module) ; de même generer_kombinat.py, generer_port.py,
                                       generer_garnison.py et generer_salle.py
    python valider_xl.py               chaque bloc existe, rien d'interdit (butin, damier, toits colorés, cubes de feuilles), ni sable ni gravier
                                       au-dessus du vide, et les deux moitiés ont exactement la même forme
    python zones_xl.py                 endroits hauts atteignables ou fermés, chemin d'un départ à l'autre
    python contact.py generer_depot    en courant sur chaque ligne, quand les deux équipes se voient ; d'où l'on voit les sorties d'un départ
    python analyse.py                  mesures (blocs qui flottent, abris, lignes de vue)
Après un changement : générateur, valider_xl.py, zones_xl.py, contact.py et analyse.py, puis nettoyer_structures.py --verifier.
"""
from pathlib import Path

DEPOT = Path(__file__).resolve().parents[4]
DONNEES = DEPOT / "modules" / "clashwar" / "src" / "serveur" / "resources" / "data" / "heraliz_clashwar"
SORTIE = DEPOT / "build" / "cartes_clashwar"
POLICES = DEPOT / "modules" / "noyau" / "src" / "client" / "resources" / "assets" / "heraliz_noyau" / "font"
# les quatre cartes du tournoi (une par format)
CARTES = ["clashwar_1v1_depot", "clashwar_2v2_kombinat", "clashwar_3v3_port", "clashwar_4v4_garnison"]
