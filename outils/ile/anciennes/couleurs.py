"""Couleurs des bâtiments repris de l'ancienne carte : la table `couleurs.json` appliquée à la reprise (règles et goûts : en tête de ce fichier de données).

  python anciennes/couleurs.py verifier      chaque remplaçant existe et a la même forme (mêmes propriétés) que le bloc d'origine
  python anciennes/couleurs.py compter       blocs remplacés par règle et par milieu, dans tout le catalogue

Un bloc n'est jamais remplacé que par un bloc qui existe déjà et qui a la même forme : seul le nom change, les propriétés (sens, moitié, angle) restent.
"""
import json
import sys
import zlib
from collections import Counter
from pathlib import Path

ICI = Path(__file__).resolve().parent
sys.path[:0] = [str(ICI.parent), str(ICI)]
import blocs as B  # noqa: E402

FICHIER = ICI / "couleurs.json"
FORMES = ("escalier", "dalle", "mur")
_T = {}


def formes(nom):
    """{"": bloc plein, "escalier": …, "dalle": …, "mur": …} : les formes qui existent pour une matière."""
    o = {"": nom}
    ns, _, c = nom.partition(":")
    for f, (fr, en) in zip(FORMES, (("_escalier", "_stairs"), ("_dalle", "_slab"), ("_mur", "_wall"))):
        for r in (c, c[:-1] if c.endswith("s") else c, c[:-7] if c.endswith("_planks") else c):
            for s in (fr, en):
                if "%s:%s%s" % (ns, r, s) in B.DEFS:
                    o.setdefault(f, "%s:%s%s" % (ns, r, s))
    return o


def regles():
    return json.loads(FICHIER.read_text())["regles"]


def table(milieu, k=0, toit=False):
    """{bloc d'origine: remplaçant} pour un milieu ; `k` : numéro du bâtiment plus sa variante, qui choisit parmi les choix de chaque règle.
    toit : les règles qui ne valent que pour le dessus du toit (« ou » : « toit ») ; sinon toutes les autres."""
    if (milieu, k % 60, toit) in _T:
        return _T[(milieu, k % 60, toit)]
    t = {}
    for i, r in enumerate(regles()):
        if (r.get("ou") == "toit") != toit:
            continue
        choix = r["vers"].get(milieu) or r["vers"]["defaut"]
        c = choix[(k + i) % len(choix)]                               # deux règles voisines ne tombent pas sur la même matière quand elles ont les mêmes choix
        for a, b in zip(r["de"], c):
            if r.get("formes"):
                fa, fb = formes(a), formes(b)
                for f, n in fa.items():
                    if f in fb:
                        t[n] = fb[f]
            else:
                t[a] = b
    _T[(milieu, k % 60, toit)] = t
    return t


def numero(ident, graine=0):
    return zlib.crc32(ident.encode()) % 60 + graine


def appliquer(palette, milieu, k=0, toit=False):
    """La palette d'un bâtiment (états complets) avec ses nouvelles couleurs ; les propriétés de chaque état restent."""
    t = table(milieu, k, toit)
    out = []
    for e in palette:
        n, s, p = e.partition("[")
        out.append(t[n] + s + p if n in t else e)
    return out


def verifier():
    """Liste des fautes de la table (vide : tout va bien)."""
    fautes = []
    for r in regles():
        for m, choix in r["vers"].items():
            for c in choix:
                if len(c) != len(r["de"]):
                    fautes.append("%s (%s) : %d remplaçants pour %d blocs" % (r["nom"], m, len(c), len(r["de"])))
                    continue
                for a, b in zip(r["de"], c):
                    for n in (a, b):
                        if n not in B.DEFS:
                            fautes.append("%s (%s) : %s n'existe pas" % (r["nom"], m, n))
                    if a not in B.DEFS or b not in B.DEFS:
                        continue
                    fa, fb = formes(a), formes(b)
                    for f in (fa if r.get("formes") else [""]):
                        if f not in fb:
                            fautes.append("%s (%s) : %s n'a pas de forme « %s » comme %s" % (r["nom"], m, b, f, fa[f]))
                        elif sorted(B.DEFS[fa[f]]["p"]) != sorted(B.DEFS[fb[f]]["p"]):
                            fautes.append("%s (%s) : %s et %s n'ont pas la même forme" % (r["nom"], m, fa[f], fb[f]))
    return fautes


def compter():
    import catalogue as C
    F = C.fiches()
    tot, par = Counter(), Counter()
    touches = Counter()
    for ident, f in F.items():
        a, pal = C.blocs(ident)
        import numpy as np
        n = np.bincount(a.ravel(), minlength=len(pal))
        t = {**table(f["milieu"], numero(ident)), **table(f["milieu"], numero(ident), True)}      # (les règles du toit comptées sur tout le bâtiment : un majorant)
        change = False
        for e, q in zip(pal, n.tolist()):
            b = e.partition("[")[0]
            if b in t:
                change = True
                for r in regles():
                    if any(b in formes(x).values() for x in r["de"]):
                        tot[r["nom"]] += q
                        par[(r["nom"], f["milieu"])] += q
        touches[(f["milieu"], change)] += 1
    for r, q in tot.most_common():
        print("%-36s %7d blocs  (%s)" % (r, q, ", ".join("%s %d" % (m, par[(r, m)]) for m in sorted({m for _, m in par}) if par[(r, m)])))
    for m in sorted({m for m, _ in touches}):
        print("%-11s %4d bâtiments recolorés sur %4d" % (m, touches[(m, True)], touches[(m, True)] + touches[(m, False)]))


if __name__ == "__main__":
    if sys.argv[1:2] == ["verifier"]:
        f = verifier()
        print("\n".join(f) or "table des couleurs : %d règles, aucune faute" % len(regles()))
        sys.exit(1 if f else 0)
    elif sys.argv[1:2] == ["compter"]:
        compter()
    else:
        print(__doc__)
