"""Vertigny, immeubles de bureaux : la tour Miroir (verre) et le centre administratif en béton."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from vertigny_aides import *  # noqa: E402,F401,F403
from vertigny_aides import _disque  # noqa: E402

GRIS, NOIR, BETON = "light_gray_concrete", "polished_deepslate", "smooth_stone"


def ouvrir(v, o):
    """Brèches demandées par le plan de la ville : [[x, y, z, face, largeur, hauteur], ...] (repère du bâtiment)."""
    for q in o.get("breches", ()):
        x, y, z, f, l, h = q
        mur_ouvert(v, x, y, z, f, l, h, gravats=False)


OPEN_SPACE = {"b": "bureau_travail", "c": "chaise_bureau", "C": "l:t1_classeur_metal", "k": "l:t2_cartons", "r": "bureau_renverse", "t": "chaise_bureau_renversee", "p": "plante_morte", "f": "fontaine_eau",
              "F": "photocopieur", "u": "poubelle_bureau", "x": "papiers_au_sol", "s": "l:t2_sacoche", "a": "classeur_metal", "A": "classeur_ouvert", "T": "classeur_tombe", "S": "l:t1_distributeur_snacks",
              "v": "l:t3_valise_scientifique", "d": ""}


@batiment("vertigny_tour_miroir", "immeuble", (34, 84, 34), niveau=3, zones=ZONE, cave=4, unique=True, note="tour de bureaux en verre, 17 niveaux, hall double, open space, étage de direction, terrasse plantée")
def vertigny_tour_miroir(v, alea, o):
    R = (5, 5, 28, 28)
    ys = [0, 6] + [10 + 4 * i for i in range(15)]                    # 17 planchers, dernier à 66
    toit, retrait = 70, 50                                           # au-dessus de 50 : la façade sud recule de 7, terrasse plantée
    fondations(v, R, BETON)
    coupe = {(0, 0), (1, 0), (0, 1)}                                 # angles abattus

    def dans(x, z, y):
        a, b = min(x - 5, 28 - x), min(z - 5, (28 if y < retrait else 21) - z)
        return a >= 0 and b >= 0 and (a, b) not in coupe
    # planchers, vide, façade
    for y in range(0, toit + 1):
        etage = y in ys or y == toit
        for z in range(5, 29):
            for x in range(5, 29):
                if not dans(x, z, y) and not (y == retrait and dans(x, z, 0)):
                    continue
                bord = y != retrait and any(not dans(x + i, z + j, y) for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))) or y == retrait and any(not dans(x + i, z + j, 0) for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)))
                if etage:
                    v.pose(x, y, z, NOIR if bord else (GRIS if y else "polished_diorite"))
                elif bord:
                    v.pose(x, y, z, "gray_stained_glass")
                else:
                    v.pose(x, y, z, "air")
    return v
