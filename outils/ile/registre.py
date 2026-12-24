"""Registre des bâtiments : chaque fichier de batiments/ déclare les siens avec @batiment ; les villes piochent dedans."""
import importlib.util
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
if str(ICI) not in sys.path:
    sys.path.insert(0, str(ICI))
if str(ICI / "batiments") not in sys.path:
    sys.path.insert(1, str(ICI / "batiments"))                       # aides communes : from _ville import *
from volume import Volume  # noqa: E402

TOUS = {}


def batiment(nom, genre, taille, niveau=1, zones=(), note="", cave=0, variantes=3, unique=False):
    """genre : maison, ferme, chalet, immeuble, commerce, public, industrie, militaire, desert, arctique, maritime, gare, bunker, ruine, petit.
    taille : (largeur est-ouest, hauteur, profondeur nord-sud) du volume, façade principale au sud. niveau : 1 à 6 (danger et butin).
    zones : ou l'utiliser (ids du plan) ; unique : un seul exemplaire sur la carte.
    La fonction décorée reçoit (v, alea, o) : v volume vide de cette taille, alea générateur aléatoire de la variante, o options (dict)."""
    def poser(f):
        TOUS[nom] = {"f": f, "nom": nom, "genre": genre, "taille": tuple(taille), "niveau": niveau, "zones": tuple(zones), "note": note, "cave": cave,
                     "variantes": variantes, "unique": unique, "fichier": getattr(f, "__module__", "")}
        return f
    return poser


def charger(fichiers=None):
    """Importe tous les fichiers de batiments/ (ou ceux donnés). Un fichier cassé est signalé, les autres restent."""
    l = [Path(f) for f in fichiers] if fichiers else sorted((ICI / "batiments").glob("*.py"))
    for f in l:
        if f.name.startswith("_"):
            continue
        n = "batiments_" + f.stem
        if n in sys.modules:
            continue
        s = importlib.util.spec_from_file_location(n, f)
        m = importlib.util.module_from_spec(s)
        sys.modules[n] = m
        try:
            s.loader.exec_module(m)
        except Exception as e:  # noqa: BLE001
            del sys.modules[n]
            print("[registre] %s ne se charge pas : %s: %s" % (f.name, type(e).__name__, e))
    return TOUS


def construire(nom, graine=0, **o):
    """Volume prêt à poser."""
    b = TOUS[nom]
    v = Volume(*b["taille"], cave=b["cave"], nom=nom, graine=graine)
    b["f"](v, v.alea, o)
    v.raccords()
    return v
