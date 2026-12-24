"""Aperçu hors du jeu des vraies branches : fait dans une scène ce que Branches.java fait dans le jeu (même règle, même choix du
dessin, même teinte). Rien de tout cela n'est un fichier du jeu : l'état « apercu_branche » n'existe qu'ici."""
import json

import numpy as np

import regle_branches as R
from rendu import scene as S

_ANCIENNE = S._teinte
ETAT = "heralisz_utils:apercu_branche"
TEINTES = {"bouleau": 3, "epicea": 4, "autre": 2, "nue": 0}


def _teinte(n, ti):
    return TEINTES.get(n.split("_")[-1], 0) if n.startswith("apercu_branche") and ti >= 0 else _ANCIENNE(n, ti)


S._teinte = _teinte


def feuille_voisine(b, essence, y, z, x):
    """0 aucune, 1 épicéa, 2 bouleau, 3 autre : d'abord les six voisins, puis à deux blocs (ordre de Branches.feuille)."""
    H, N, X = b.shape
    for dy, dz, dx in ((1, 0, 0), (0, -1, 0), (0, 1, 0), (0, 0, -1), (0, 0, 1), (-1, 0, 0)):
        yy, zz, xx = y + dy, z + dz, x + dx
        if 0 <= yy < H and 0 <= zz < N and 0 <= xx < X and essence[b[yy, zz, xx]]:
            return int(essence[b[yy, zz, xx]])
    for dy in (0, 1, -1, 2, -2):
        for dz in range(-2, 3):
            for dx in range(-2, 3):
                yy, zz, xx = y + dy, z + dz, x + dx
                if 0 <= yy < H and 0 <= zz < N and 0 <= xx < X and essence[b[yy, zz, xx]]:
                    return int(essence[b[yy, zz, xx]])
    return 0


def nom_modele(cle, sorte, x, y, z):
    """Dessin choisi pour cet état à cet endroit (Branches.modele)."""
    n = cle.split("[")[0].split(":")[1]
    p = dict(q.split("=") for q in cle.split("[")[1][:-1].split(",")) if "[" in cle else {}
    k = (x * 73856093 ^ y * 19349663 ^ z * 83492791) >> 4 & 1
    if n.endswith("_fence_gate"):
        return "%s_%s_milieu_%d" % (sorte, "x" if p["facing"] in ("north", "south") else "z", k)
    if n.endswith("_trapdoor"):
        return "%s_%s_%s_%d" % (sorte, "z" if p["facing"] in ("north", "south") else "x", "haut" if p["half"] == "top" else "bas", k)
    ns, eo = p["north"] == "true" or p["south"] == "true", p["east"] == "true" or p["west"] == "true"
    if ns and eo:
        return sorte + "_croix_milieu_0"
    return "%s_%s_milieu_%d" % (sorte, "x" if eo else "z", k) if ns or eo else sorte + "_debout_milieu_0"


def en_ecorce(pile, cle):
    """Le même bloc (andésite, escalier, dalle), toutes ses faces en écorce : un état d'aperçu."""
    n = cle.split("[")[0].split(":")[1]
    ec = "heralisz_utils:block/ecorces/" + ("pin" if n.startswith("spruce") else "sombre")
    nom = "heralisz_utils/blockstates/apercu_ecorce_%s.json" % n
    if nom not in pile._json:
        bs = json.loads(json.dumps(pile.json("minecraft/blockstates/%s.json" % n)))
        for v in bs["variants"].values():
            for q in v if isinstance(v, list) else [v]:
                m = q["model"].split(":")[-1]
                neuf = "heralisz_utils:apercu_ecorce/" + m.split("/")[-1]
                tex, k = {}, q["model"]
                while k and not k.split(":")[-1].startswith("builtin"):
                    j = pile.json("%s/models/%s.json" % tuple(pile.loc(k))) or {}
                    tex.update({c: ec for c in j.get("textures", {}) if c not in tex})
                    k = j.get("parent")
                pile._json["heralisz_utils/models/apercu_ecorce/%s.json" % m.split("/")[-1]] = {"parent": q["model"], "textures": tex}
                q["model"] = neuf
        pile._json[nom] = bs
    return "heralisz_utils:apercu_ecorce_" + n + ("[" + cle.split("[")[1] if "[" in cle else "")


def poser(sc):
    """Remplace dans la scène les blocs que le jeu dessinera en branches ; renvoie (nombre, faces avant, faces après)."""
    b, noms = sc.b, list(sc.noms)
    cats, genres = np.array([R.categorie(k) for k in noms]), np.array([R.genre(k) for k in noms])
    ess = np.array([0 if not k.split("[")[0].endswith("_leaves") else 1 if "spruce_leaves" in k else 2 if "birch_leaves" in k else 3 for k in noms])
    m = R.appliquer(b, cats, genres)
    b2, ids, var = b.copy(), {}, {}
    for y, z, x in np.argwhere(m):
        if genres[b[y, z, x]] >= 4:
            cle = noms[b[y, z, x]]
            if cle not in ids:
                ids[cle] = len(noms)
                noms.append(en_ecorce(sc.pile, cle))
            b2[y, z, x] = ids[cle]
            continue
        q = 0 if m[y, z, x] == 2 else feuille_voisine(b, ess, y, z, x)
        sorte, teinte = ("nue", "nue") if q == 0 else ("aiguilles", "epicea") if q == 1 else ("feuilles", "bouleau" if q == 2 else "autre")
        mod = "nue_debout_milieu_0" if m[y, z, x] == 2 else nom_modele(noms[b[y, z, x]], sorte, int(x) + sc.org[0], int(y) + sc.org[1], int(z) + sc.org[2])
        cle = "%s_%s[m=%s]" % (ETAT, teinte, mod)
        if cle not in ids:
            ids[cle] = len(noms)
            noms.append(cle)
            var.setdefault(teinte, {})["m=" + mod] = {"model": "heralisz_utils:block/branches/" + mod}
        b2[y, z, x] = ids[cle]
    for t, v in var.items():
        sc.pile._json["heralisz_utils/blockstates/apercu_branche_%s.json" % t] = {"variants": v}
    sc.b, sc.noms = b2, noms
    return int((m > 0).sum())
