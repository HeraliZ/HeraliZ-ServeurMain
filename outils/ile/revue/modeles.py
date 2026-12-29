"""Mesure des modèles des blocs (en blocs) à partir des fichiers du dépôt : blockstates -> modèles (.obj de Forge, « elements » de Minecraft, composites).

  python3 -I modeles.py            écrit cache/modeles.json : pour chaque bloc connu des blockstates,
                                   {"min": [x, y, z], "max": [x, y, z], "cases": n, "taille": [l, h, p], "sommets": n}
Repère : celui du bloc « facing=south » (x = largeur, y = hauteur, z = profondeur, le dos vers z petit). Les objets de plusieurs cases
(propriété « case » des décors, cellules des conteneurs) sont mesurés entiers.
"""
import json
import os
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
DEPOT = Path(os.environ.get("HZ_DEPOT", Path(__file__).resolve().parents[3]))
ICI = Path(__file__).resolve().parent
M = DEPOT / "modules"
RACINES = {
    "heraliz_decors": [M / "monde/src/client/resources/assets/heraliz_decors", M / "monde/src/commun/resources/assets/heraliz_decors"],
    "heralisz_utils": [M / "monde/src/client/resources/assets/heralisz_utils", M / "monde/src/client/resources/resourcepacks/heraliz_terrain/assets/heralisz_utils"],
    "heraliz_loot": [M / "loot/src/client/resources/assets/heraliz_loot"],
    "heralizcasino": [M / "boutique/src/client/resources/assets/heralizcasino"],
    "heralisz_bunker": [M / "bunker/src/client/resources/assets/heralisz_bunker"],
    "heraliz_quetes": [M / "pnj/src/client/resources/assets/heraliz_quetes"],
    "cfm": [M / "interface/src/main/resources/resourcepacks/textures/assets/cfm"],
}
CUBE = np.array([[x, y, z] for x in (0, 1) for y in (0, 1) for z in (0, 1)], float)
PREVUS = json.loads((DEPOT / "outils/ile/donnees/props_prevus.json").read_text())
CONT = json.loads((DEPOT / "outils/ile/donnees/conteneurs.json").read_text())


def fichier(modid, chemin):
    for r in RACINES.get(modid, ()):
        f = r / chemin
        if f.exists():
            return f
    return None


def _boite(a, b):
    a, b = np.array(a, float) / 16, np.array(b, float) / 16
    return np.array([[x, y, z] for x in (a[0], b[0]) for y in (a[1], b[1]) for z in (a[2], b[2])])


MC = {"slab": _boite((0, 0, 0), (16, 8, 16)), "slab_top": _boite((0, 8, 0), (16, 16, 16)), "carpet": _boite((0, 0, 0), (16, 1, 16)),
      "template_wall_post": _boite((4, 0, 4), (12, 16, 12)), "template_wall_side": _boite((5, 0, 0), (11, 14, 8)), "template_wall_side_tall": _boite((5, 0, 0), (11, 16, 8)),
      "wall_inventory": _boite((4, 0, 0), (12, 16, 16))}


@lru_cache(maxsize=None)
def sommets(ref):
    """Sommets (n, 3) d'un modèle « modid:block/… », en blocs ; None s'il est introuvable."""
    modid, _, chemin = ref.partition(":")
    if not _:
        modid, chemin = "minecraft", ref
    if modid == "minecraft":
        n = chemin.split("/")[-1]
        return MC.get(n, CUBE)
    f = fichier(modid, "models/" + chemin + ".json")
    if f is None:
        return None
    return _modele(json.loads(f.read_text(encoding="utf-8")), modid)


def _modele(d, modid):
    if d.get("loader") == "forge:obj":
        m, _, c = d["model"].partition(":")
        o = fichier(m, c)
        if o is None:
            return None
        s = [[float(t) for t in l.split()[1:4]] for l in o.read_text().splitlines() if l.startswith("v ")]
        return np.array(s, float) if s else np.zeros((0, 3))
    if d.get("loader") == "forge:composite":
        l = [_modele(c, modid) for c in d.get("children", {}).values()]
        l = [x for x in l if x is not None and len(x)]
        return np.concatenate(l) if l else None
    if "elements" in d:
        l = [_boite(e["from"], e["to"]) for e in d["elements"]]
        return np.concatenate(l) if l else np.zeros((0, 3))
    if d.get("parent"):
        return sommets(d["parent"])
    return None


def tourne(s, y):
    for _ in range((y // 90) % 4):
        s = np.stack([1 - s[:, 2], s[:, 1], s[:, 0]], 1)
    return s


@lru_cache(maxsize=None)
def etats(bloc):
    modid, nom = bloc.split(":")
    f = fichier(modid, "blockstates/" + nom + ".json")
    return json.loads(f.read_text(encoding="utf-8")) if f else None


def _un(m):
    m = m[0] if isinstance(m, list) else m
    s = sommets(m["model"])
    return None if s is None else tourne(s, int(m.get("y", 0)))


def cases_decor(nom):
    t = PREVUS.get(nom, {}).get("taille") or (1, 1, 1)
    l, h, p = t
    return [(i, j, -k) for j in range(h) for k in range(p) for i in range(l)]


def mesure(bloc):
    """Sommets de l'objet entier dans le repère « facing=south » (case 0 en 0,0,0), et nombre de cases."""
    e = etats(bloc)
    if e is None:
        return None, 0
    pts = []
    n = 1
    if "variants" in e:
        cases = cases_decor(bloc)
        vus = set()
        for cle, m in e["variants"].items():
            q = dict(x.split("=") for x in cle.split(",") if "=" in x)
            if q.get("facing", "south") != "south":
                continue
            if q.get("fouille", "false") != "false" or q.get("open", "false") != "false" or q.get("half", "lower") not in ("lower", "bottom"):
                continue
            k = int(q["case"]) if q.get("case", "x").isdigit() else 0
            autres = tuple(sorted((a, b) for a, b in q.items() if a not in ("facing", "case", "dizaine")))
            if "dizaine" in q:
                k += 10 * int(q["dizaine"])
            if (k,) in vus and autres:                        # une seule variante par case (les autres propriétés : première rencontrée)
                continue
            s = _un(m)
            if s is None or not len(s):
                continue
            vus.add((k,))
            c = cases[k] if k < len(cases) else (0, 0, 0)
            pts.append(s + np.array(c, float))
        n = max(len(cases), len(vus))
        if not pts:                                           # pas de « facing » : toutes les variantes ensemble
            for cle, m in e["variants"].items():
                s = _un(m)
                if s is not None and len(s):
                    pts.append(s)
                    break
    elif "multipart" in e:
        for part in e["multipart"]:
            s = _un(part["apply"])
            if s is not None and len(s) and "when" not in part:
                pts.append(s)
        if not pts:
            for part in e["multipart"][:1]:
                s = _un(part["apply"])
                if s is not None and len(s):
                    pts.append(s)
    if bloc.startswith("heraliz_loot:"):
        c = CONT.get(bloc.split(":")[1])
        if c:
            n = len(c["cellules"])
    if not pts:
        return None, n
    return np.concatenate(pts), n


def tout():
    out = {}
    for modid, rs in RACINES.items():
        for r in rs:
            for f in sorted((r / "blockstates").glob("*.json")) if (r / "blockstates").exists() else ():
                b = modid + ":" + f.stem
                if b in out:
                    continue
                try:
                    s, n = mesure(b)
                except Exception as x:                        # noqa: BLE001
                    out[b] = {"erreur": repr(x)[:80]}
                    continue
                if s is None:
                    out[b] = {"cases": n}
                    continue
                a, z = s.min(0), s.max(0)
                out[b] = {"min": [round(float(v), 3) for v in a], "max": [round(float(v), 3) for v in z], "taille": [round(float(v), 2) for v in z - a], "cases": n, "sommets": len(s)}
    return out


if __name__ == "__main__":
    o = tout()
    travail = Path(os.environ.get("HZ_REVUE", ICI))
    (travail / "cache").mkdir(exist_ok=True)
    json.dump(o, open(travail / "cache" / "modeles.json", "w"), indent=0)
    print(len(o), "blocs mesurés ;", sum("min" not in v for v in o.values()), "sans modèle lisible")
