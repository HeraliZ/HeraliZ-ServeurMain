"""Reprise d'un bâtiment de l'ancienne carte comme un bâtiment du registre : un volume, porte d'entrée au sud, sol devant la porte à y = 0, couleurs revues.

    import reprise ; v = reprise.volume("ancien_151_294")               le volume (recoloré ; couleurs=False : tel qu'il était)
    reprise.inscrire(registre)                                           tous les bâtiments du catalogue entrent dans le registre (batiments/anciens.py)
    reprise.choix("maison", "ville")                                     noms du catalogue d'un genre et d'un milieu, pour le plan d'une ville

Rien n'est ajouté au bâtiment : ni meuble, ni lampe (il garde les siens) ; ses meubles à fouiller redeviennent des conteneurs du jeu.
"""
import sys
from pathlib import Path

import numpy as np

ICI = Path(__file__).resolve().parent
sys.path[:0] = [str(ICI.parent), str(ICI)]
import blocs as B  # noqa: E402
import catalogue as C  # noqa: E402
import couleurs as K  # noqa: E402
from volume import Volume, CONT  # noqa: E402

QUARTS = {"south": 0, "east": 1, "north": 2, "west": 3}                # quarts de tour (sens des aiguilles d'une montre) qui amènent cette face au sud
GENRES = {"maison": "maison", "immeuble": "immeuble", "commerce": "commerce", "public": "public", "ferme": "ferme", "hangar": "industrie", "industriel": "industrie",
          "militaire": "militaire", "prison": "militaire", "annexe": "petit"}                                        # genre du catalogue -> genre du registre
INCONNUS = set()


def _brut(ident, couleurs=True, graine=0, milieu=None):
    """Volume dans le sens de l'ancienne carte. `milieu` : celui du lieu où il est posé (ses couleurs en dépendent) ; sinon son milieu d'origine."""
    f = C.fiches()[ident]
    a, pal = C.blocs(ident)
    pal0 = pal
    if couleurs:
        pal = K.appliquer(pal, milieu or f["milieu"], K.numero(ident, graine))
    ids = np.zeros(len(pal), np.uint16)
    for i, e in enumerate(pal):
        if e == "":
            continue
        if e.partition("[")[0].endswith("_leaves"):                    # plus aucun bloc de feuilles (haie, lierre, reste d'arbre collé au mur)
            ids[i] = 1
            continue
        try:
            ids[i] = B.ID(e)
        except B.BlocInconnu:
            INCONNUS.add(e.partition("[")[0])
            ids[i] = 1                                                 # un bloc que la nouvelle île ne connaît pas : de l'air
    v = Volume(f["l"], f["h"], f["p"], cave=f["cave"], nom=ident, graine=graine)
    v.a = ids[a]
    if couleurs:                                                       # règles du toit : seulement les blocs à ciel ouvert
        pt = K.appliquer(pal0, milieu or f["milieu"], K.numero(ident, graine), toit=True)
        dif = [i for i, (x, y) in enumerate(zip(pal0, pt)) if x != y]
        if dif:
            plein = v.a > 1
            dessus = np.zeros(plein.shape, bool)                       # un bloc plein quelque part au-dessus
            dessus[:-1] = np.logical_or.accumulate(plein[::-1], axis=0)[::-1][1:]
            for i in dif:
                v.a[(a == i) & ~dessus] = B.ID(pt[i])
    for i, e in enumerate(pal):
        n = e.partition("[")[0]
        if n.startswith("heraliz_loot:") and not n.endswith(":partie") and not n[13:].startswith("vehicules_") and n[13:] in CONT:
            for y, z, x in zip(*np.nonzero(a == i)):
                v.loot.append((int(x), int(y) - f["cave"], int(z), n[13:]))
    for j, e in enumerate(f["entrees"]):
        v.notes.setdefault("entrees", []).append({"p": list(e["p"]), "face": e["face"], "principale": j == 0})
    v.notes["sombre"] = True                                           # ses lampes sont les siennes : aucune n'est ajoutée
    v.notes["ancien"] = {"lieu": f["lieu"], "genre": f["genre"], "milieu": f["milieu"]}
    return v, f


def volume(ident, couleurs=True, graine=0, milieu=None):
    v, f = _brut(ident, couleurs, graine, milieu)
    q = QUARTS[f["entrees"][0]["face"]]
    return v.tourne(q) if q else v


def taille(f):
    """(largeur, hauteur, profondeur) une fois la porte tournée au sud."""
    q = QUARTS[f["entrees"][0]["face"]]
    return (f["p"], f["h"], f["l"]) if q % 2 else (f["l"], f["h"], f["p"])


def _fabrique(ident):
    def f(v, alea, o):
        w = volume(ident, graine=int(o.get("couleur", 0)), milieu=o.get("milieu"))
        v.a[...] = w.a
        v.loot[:] = w.loot
        v.notes.update(w.notes)
    f.__module__ = "batiments_anciens"
    return f


def niveau(f):
    """1 à 6, d'après les meubles à fouiller que le bâtiment contient."""
    t = [int(n[1]) for n, k in f["loot"] for _ in range(k) if len(n) > 2 and n[0] == "t" and n[1].isdigit()]
    return int(min(6, max(1, round(float(np.median(t)))))) if t else 1


def inscrire(R):
    """Tous les bâtiments du catalogue dans le registre des bâtiments."""
    for ident, f in C.fiches().items():
        R.batiment(ident, GENRES[f["genre"]], taille(f), niveau=niveau(f), cave=f["cave"], variantes=3, garnir=False,
                   note="ancienne carte, %s (%s, %s)" % (f["lieu"], f["genre"], f["milieu"]))(_fabrique(ident))


def choix(genres, milieux, mini=0, maxi=999):
    """Noms du catalogue de ces genres et de ces milieux (largeur de façade entre mini et maxi), du plus souvent posé sur l'ancienne carte au plus rare."""
    genres, milieux = ([genres] if isinstance(genres, str) else list(genres)), ([milieux] if isinstance(milieux, str) else list(milieux))
    l = [f for f in C.fiches().values() if f["genre"] in genres and set(f["milieux"]) & set(milieux) and mini <= taille(f)[0] <= maxi]
    return [f["id"] for f in sorted(l, key=lambda f: (-f["copies"], f["id"]))]
