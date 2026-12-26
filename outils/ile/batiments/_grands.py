"""Grands objets en plusieurs morceaux (épaves d'avions, d'hélicoptère, semi-remorque couchée, autocar) : posés d'un coup, bien assemblés.

    from _grands import poser_grand, emprise
    poser_grand(v, x, y, z, "avion_chasse_abime", "south")        # y : première case au-dessus du sol

(x, z) = coin NORD-OUEST de l'emprise au sol, quel que soit le sens ; `face` = le côté vers lequel regarde l'avant de l'engin.
emprise(nom, face) -> (est-ouest, hauteur, nord-sud) en blocs. Un objet pas encore dessiné paraît en boîtes grises dans l'aperçu : même taille, rien à changer après.
Noms : camion_militaire_abime, semi_remorque_couche, autocar_accidente, avion_chasse_abime, helicoptere_ecrase, helicoptere_pose (entier, sur son aire), avion_leger_epave, voile_parachute, bimoteur_verins, voilier_echoue (donnees/grands_objets.json)."""
import json
from pathlib import Path

from volume import cellule

GRANDS = json.loads((Path(__file__).resolve().parents[1] / "donnees/grands_objets.json").read_text(encoding="utf-8"))


def _cases(nom, face):
    return [(cellule((i, j, -k), face), o) for o, i, j, k in GRANDS[nom]["objets"]]


def _coins(nom, face):
    l, h, p = GRANDS[nom]["taille"]
    c = [cellule((i, 0, -k), face) for i in (0, l - 1) for k in (0, p - 1)]
    return min(a[0] for a in c), min(a[2] for a in c), max(a[0] for a in c), max(a[2] for a in c), h


def emprise(nom, face="south"):
    x0, z0, x1, z1, h = _coins(nom, face)
    return x1 - x0 + 1, h, z1 - z0 + 1


def poser_grand(v, x, y, z, nom, face="south", forcer=False):
    x0, z0 = _coins(nom, face)[:2]
    ok = True
    for (a, b, c), o in _cases(nom, face):
        ok &= bool(v.meuble(x - x0 + a, y + b, z - z0 + c, o, face, forcer))
    return ok
