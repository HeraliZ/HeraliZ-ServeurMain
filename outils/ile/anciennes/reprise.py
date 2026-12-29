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
# première marche d'un escalier extérieur restée en l'air à la découpe (la rue de l'ancienne carte montait jusqu'à elle) : (x, y, z de la marche, vers où il descend).
# `ancien_m1236_1657` : posée 29 fois, son étage et ses 8 conteneurs étaient perdus (2,5 blocs entre le sol et la première marche).
ESCALIERS = {"ancien_m1236_1657": ((5, 3, 0, 1, 0), (5, 3, 1, 1, 0))}


def _asseoir(v, cave):
    """Un conteneur d'une case resté en l'air (plancher disparu de l'ancienne carte, toile d'araignée dessous) descend jusqu'au premier appui s'il n'y a que de
    l'air entre les deux, sinon il est retiré avec son butin. Ceux du rez-de-chaussée reposent sur le terrain de l'île : laissés."""
    garde = []
    for q in v.loot:
        x, y, z = q[:3]
        k = y + cave
        i = int(v.a[k, z, x])
        dessous = int(v.a[k - 1, z, x]) if k >= 1 else 0
        if k <= cave + 1 or dessous > 1 and B.DEFS.get(B.base(dessous), {}).get("dur", True) or "case=" in B.NOMS[i] or "partie=" in B.NOMS[i]:
            garde.append(q)
            continue
        v.a[k, z, x] = 1
        if dessous > 1:                                                # posé sur une toile, une plante : retiré
            continue
        while k - 1 > cave and int(v.a[k - 1, z, x]) <= 1:
            k -= 1
        d = int(v.a[k - 1, z, x])
        if k - 1 > cave and not B.DEFS.get(B.base(d), {}).get("dur", True):
            continue
        v.a[k, z, x] = i
        garde.append((x, k - cave, z) + tuple(q[3:]))
    v.loot[:] = garde


def _sol_dedans(v):
    """Un bâtiment sans plancher laissait voir le terrain de l'île dans ses pièces (de l'herbe au sol à l'intérieur) : sous chaque case couverte où l'on marche et
    où rien n'est posé, le sol du modèle (le plus posé sous ses autres pièces), sinon de la terre battue."""
    c = v.cave
    if v.a.shape[0] < c + 4:
        return 0
    plein = v.a > 1
    toit = plein[c + 2:].any(0)
    trou = (v.a[c] == 0) & (v.a[c + 1] == 1) & toit
    if not trou.any():
        return 0
    mur = plein[c + 1] | plein[c + 2]                                  # dedans : un mur (ou une porte) de trois côtés au moins ; sous un débord de toit, dehors, un seul
    cotes = np.zeros(trou.shape, np.int8)
    cotes += np.logical_or.accumulate(mur, axis=0)
    cotes += np.logical_or.accumulate(mur[::-1], axis=0)[::-1]
    cotes += np.logical_or.accumulate(mur, axis=1)
    cotes += np.logical_or.accumulate(mur[:, ::-1], axis=1)[:, ::-1]
    trou &= cotes >= 3
    if not trou.any():
        return 0
    sols = v.a[c][(v.a[c + 1] == 1) & toit & plein[c]]
    sols = [int(i) for i in sols if K.matiere(int(i)) > 0]
    i = max(set(sols), key=sols.count) if len(sols) >= 8 else B.ID("minecraft:coarse_dirt")
    v.a[c][trou] = i
    return int(trou.sum())


def _brut(ident, couleurs=True, graine=0, milieu=None, unir=True):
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
    for x, y, z, dx, dz in ESCALIERS.get(ident, ()):                   # escalier extérieur coupé au-dessus du sol : ses marches du bas reviennent (revue du 29/12)
        e, appui = int(v.a[y + v.cave, z, x]), int(v.a[y - 1 + v.cave, z - dz, x - dx])      # la marche, et la maçonnerie sous la marche du dessus
        k = 0
        while y - k >= 1 and v.dedans(x + dx * k, y - k, z + dz * k) and (k == 0 or v.libre(x + dx * k, y - k, z + dz * k)):
            v.a[y - k + v.cave, z + dz * k, x + dx * k] = e
            for q in range(1, y - k):                                  # plein dessous, comme le reste de la volée
                if v.libre(x + dx * k, q, z + dz * k) and appui > 1:
                    v.a[q + v.cave, z + dz * k, x + dx * k] = appui
            k += 1
    if couleurs:                                                       # règles du toit : seulement les blocs à ciel ouvert
        pt = K.appliquer(pal0, milieu or f["milieu"], K.numero(ident, graine), toit=True)
        dif = [i for i, (x, y) in enumerate(zip(pal0, pt)) if x != y]
        if dif:
            plein = v.a > 1
            dessus = np.zeros(plein.shape, bool)                       # un bloc plein quelque part au-dessus
            dessus[:-1] = np.logical_or.accumulate(plein[::-1], axis=0)[::-1][1:]
            for i in dif:
                v.a[(a == i) & ~dessus] = B.ID(pt[i])
    if couleurs and unir:
        _sol_dedans(v)                                                 # plus d'herbe au sol dans une pièce
        K.unifier(v.a)                                                 # une seule matière par mur : un rapiéçage prend la couleur du mur qui l'entoure
    for i, e in enumerate(pal):
        n = e.partition("[")[0]
        if n.startswith("heraliz_loot:") and not n.endswith(":partie") and not n[13:].startswith("vehicules_") and n[13:] in CONT:
            for y, z, x in zip(*np.nonzero(a == i)):
                v.loot.append((int(x), int(y) - f["cave"], int(z), n[13:]))
    _asseoir(v, f["cave"])                                             # plus de conteneur posé sur rien
    for j, e in enumerate(f["entrees"]):
        v.notes.setdefault("entrees", []).append({"p": list(e["p"]), "face": e["face"], "principale": j == 0})
    v.notes["sombre"] = True                                           # ses lampes sont les siennes : aucune n'est ajoutée
    v.notes["ancien"] = {"lieu": f["lieu"], "genre": f["genre"], "milieu": f["milieu"]}
    return v, f


def volume(ident, couleurs=True, graine=0, milieu=None, unir=True):
    v, f = _brut(ident, couleurs, graine, milieu, unir)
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
