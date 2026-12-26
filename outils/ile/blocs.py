"""États de blocs de la nouvelle carte : noms courts, valeurs d'origine, contrôle des fautes, rotation, miroir, raccords.

  etat("oak_stairs[facing=east]")  -> "minecraft:oak_stairs[facing=east,half=bottom,shape=straight,waterlogged=false]"
  d:xxx = heraliz_decors:xxx, l:xxx = heraliz_loot:xxx, u:xxx = heralisz_utils:xxx, b:xxx = heralisz_bunker:xxx, c:xxx = heralizcasino:xxx
  ID(etat) -> entier commun ; NOMS[i] -> état ; 0 = « rien » (ne touche pas à ce qui est là), 1 = air (creuse).
"""
import json
import re
from pathlib import Path

import numpy as np

ICI = Path(__file__).resolve().parent
COURTS = {"d": "heraliz_decors", "l": "heraliz_loot", "u": "heralisz_utils", "b": "heralisz_bunker", "c": "heralizcasino", "m": "minecraft"}
DEFS = json.loads((ICI / "donnees/blocs_minecraft.json").read_text())
_m = ICI / "donnees/blocs_mods.json"
if _m.exists():
    DEFS.update(json.loads(_m.read_text()))
# blocs promis par l'équipe des props, pas encore dans le jeu : acceptés, dessinés en boîte provisoire
_f = ICI / "donnees/props_prevus.json"
PREVUS = json.loads(_f.read_text()) if _f.exists() else {}
for _k, _v in PREVUS.items():
    DEFS.setdefault(_k, {"p": _v.get("p", {"facing": ["north", "east", "south", "west"]}), "lum": _v.get("lum", 0), "plein": False, "opaque": False,
                         "dur": True, "be": False})
# nouveaux blocs de construction, texture en cours : posables, montrés avec un bloc proche en attendant (« apercu »)
_g = ICI / "donnees/blocs_neufs.json"
NEUFS = json.loads(_g.read_text()) if _g.exists() else {}
for _k, _v in NEUFS.items():
    DEFS.setdefault(_k, {"p": _v["p"], "lum": 0, "plein": _v["plein"], "opaque": _v["opaque"], "dur": True, "be": False})
# meubles neufs à fouiller : heraliz_loot:<niveau>_<prop>, dessinés comme le prop
_c = ICI / "donnees/conteneurs.json"
FOUILLABLES = {"heraliz_loot:" + k: "heraliz_decors:" + v["prop"] for k, v in json.loads(_c.read_text()).items() if "prop" in v} if _c.exists() else {}
for _k in FOUILLABLES:
    DEFS.setdefault(_k, {"p": {"facing": ["north", "east", "south", "west"]}, "lum": 0, "plein": False, "opaque": False, "dur": True, "be": False})
# fourrés du sous-bois (terrain/sous_bois.py) : connus de tous les programmes, même de ceux qui ne lisent que le plan ou les blocs écrits ; on les traverse
_b = ICI / "donnees/fourres.json"
for _d in json.loads(_b.read_text()) if _b.exists() else ():
    DEFS.setdefault("heraliz_decors:arbre_" + _d["nom"], {"p": {"facing": ["north", "east", "south", "west"], "case": [str(i) for i in range(len(_d["cases"]))]}, "lum": 0, "plein": False, "opaque": False,
                                                         "dur": False, "be": False})
RIEN, AIR = 0, 1
NOMS = ["", "minecraft:air"]
_IDS = {"": 0, "minecraft:air": 1}
_CACHE = {}
HOR = ("north", "east", "south", "west")


class BlocInconnu(ValueError):
    pass


# blocs refusés par le propriétaire (damiers), remplacés partout sans toucher aux programmes des bâtiments
REMPLACES = {"heralizcasino:damier_marbre": "heraliz_decors:carrelage_damier"}


def decouper(s):
    """(nom complet, {prop: val}) d'un état écrit court ou long."""
    n, _, p = s.partition("[")
    a, _, c = n.partition(":")
    n = "minecraft:" + a if not c else COURTS.get(a, a) + ":" + c
    n = REMPLACES.get(n, n)
    pr = dict(kv.split("=") for kv in p.rstrip("]").split(",")) if p else {}
    return n, pr


def ecrire(n, pr):
    return n + ("[" + ",".join("%s=%s" % (k, pr[k]) for k in sorted(pr)) + "]" if pr else "")


_DITS = set()


def etat(s):
    """État complet et contrôlé (faute de frappe : BlocInconnu avec les noms proches)."""
    r = _CACHE.get(s)
    if r is not None:
        return r
    n, pr = decouper(s)
    d = DEFS.get(n)
    if d is None:
        import difflib
        raise BlocInconnu("%s : bloc inconnu ; proches : %s" % (s, ", ".join(difflib.get_close_matches(n, DEFS, 6, 0.5))))
    if n.startswith("heraliz_decors:"):                               # nos blocs neufs évoluent : une propriété retirée est ignorée (dite une fois)
        for k in [k for k in pr if k not in d["p"]]:
            if (n, k) not in _DITS:
                _DITS.add((n, k))
                print("! %s : propriété %s ignorée (il a : %s)" % (n, k, ", ".join(d["p"]) or "aucune"))
            pr.pop(k)
    for k, v in pr.items():
        if k not in d["p"]:
            raise BlocInconnu("%s : pas de propriété %s (%s)" % (s, k, ", ".join(d["p"]) or "aucune"))
        if v not in d["p"][k]:
            raise BlocInconnu("%s : %s=%s impossible (%s)" % (s, k, v, ",".join(d["p"][k])))
    r = ecrire(n, {k: pr.get(k, v[0]) for k, v in d["p"].items()})
    _CACHE[s] = r
    return r


def ID(s):
    if isinstance(s, (int, np.integer)):
        return int(s)
    if s in ("", None):
        return 0
    e = etat(s)
    i = _IDS.get(e)
    if i is None:
        i = _IDS[e] = len(NOMS)
        NOMS.append(e)
        if i > 65000:
            raise ValueError("trop d'états")
    return i


def avec(s, **k):
    """Le même état avec d'autres propriétés : avec("oak_stairs", facing="east")."""
    n, pr = decouper(s)
    pr.update({a: str(b).lower() if isinstance(b, bool) else str(b) for a, b in k.items()})
    return etat(ecrire(n, pr))


def base(i):
    """Nom sans propriétés d'un identifiant ou d'un état."""
    return (NOMS[i] if isinstance(i, (int, np.integer)) else etat(i)).partition("[")[0]


# ------------------------------------------------------------------------------------------------ rotation et miroir
_TOUR = {"north": "east", "east": "south", "south": "west", "west": "north", "up": "up", "down": "down"}
_DIAG = {"nord_est": "sud_est", "sud_est": "sud_ouest", "sud_ouest": "nord_ouest", "nord_ouest": "nord_est"}
_RAIL = {"north_south": "east_west", "east_west": "north_south", "ascending_east": "ascending_south", "ascending_south": "ascending_west",
         "ascending_west": "ascending_north", "ascending_north": "ascending_east", "south_east": "south_west", "south_west": "north_west",
         "north_west": "north_east", "north_east": "south_east"}
_MIR = {"east": "west", "west": "east"}
_TOURNES, _MIROIRS = {}, {}


def _un_quart(e):
    n, pr = decouper(e)
    q = dict(pr)
    if "facing" in pr:
        q["facing"] = _TOUR[pr["facing"]]
    if pr.get("axis") in ("x", "z"):
        q["axis"] = "z" if pr["axis"] == "x" else "x"
    if "north" in pr and "east" in pr:
        for k in HOR:
            if k in pr:
                q[_TOUR[k]] = pr[k]
    for k in _DIAG:
        if k in pr:
            q[_DIAG[k]] = pr[k]
    if "rotation" in pr:
        q["rotation"] = str((int(pr["rotation"]) + 4) % 16)
    if pr.get("shape") in _RAIL:
        q["shape"] = _RAIL[pr["shape"]]
    if "dx" in pr and "dz" in pr:                                   # parties invisibles : décalage + 3
        x, z = int(pr["dx"]) - 3, int(pr["dz"]) - 3
        q["dx"], q["dz"] = str(-z + 3), str(x + 3)
    if "cote" in pr and "axis" in pr and pr["axis"] == "z":         # arcades : le côté suit le sens de l'axe
        q["cote"] = {"droite": "gauche", "gauche": "droite"}.get(pr["cote"], pr["cote"])
    return ecrire(n, q)


def _miroir(e):
    """Miroir est-ouest."""
    n, pr = decouper(e)
    q = dict(pr)
    if "facing" in pr:
        q["facing"] = _MIR.get(pr["facing"], pr["facing"])
    if "north" in pr and "east" in pr:
        q["east"], q["west"] = pr["west"], pr["east"]
    for a, b in (("nord_est", "nord_ouest"), ("sud_est", "sud_ouest")):
        if a in pr:
            q[a], q[b] = pr[b], pr[a]
    if "hinge" in pr:
        q["hinge"] = "left" if pr["hinge"] == "right" else "right"
    if "rotation" in pr:
        q["rotation"] = str(-int(pr["rotation"]) % 16)
    if "shape" in pr:
        s = pr["shape"]
        q["shape"] = s.replace("left", "@").replace("right", "left").replace("@", "right").replace("east", "@").replace("west", "east").replace("@", "west") \
            if s != "east_west" else s
    if "dx" in pr:
        q["dx"] = str(6 - int(pr["dx"]))
    if "cote" in pr:
        q["cote"] = {"droite": "gauche", "gauche": "droite"}.get(pr["cote"], pr["cote"])
    if "partie" in pr:
        p = pr["partie"]
        q["partie"] = p.replace("gauche", "@").replace("droite", "gauche").replace("@", "droite") if "gauche" in p or "droite" in p else p
        if q["partie"] not in DEFS[n]["p"]["partie"]:
            q["partie"] = p
    return ecrire(n, q)


def tourner_id(i, q):
    """Identifiant du même bloc tourné de q quarts de tour dans le sens des aiguilles d'une montre (vu d'en haut)."""
    q %= 4
    if q == 0 or i < 2:
        return i
    k = (i, q)
    if k not in _TOURNES:
        e = NOMS[i]
        for _ in range(q):
            e = _un_quart(e)
        _TOURNES[k] = ID(e)
    return _TOURNES[k]


def miroir_id(i):
    if i < 2:
        return i
    if i not in _MIROIRS:
        _MIROIRS[i] = ID(_miroir(NOMS[i]))
    return _MIROIRS[i]


def table_tour(q):
    return np.array([tourner_id(i, q) for i in range(len(NOMS))], np.uint16)


# ------------------------------------------------------------------------------------------------ familles et raccords
_FAM = {}


def famille(i):
    """vitre, cloture, mur, escalier, portillon, grillage, conduit ou None ; et « plein » (face solide où l'on s'accroche)."""
    f = _FAM.get(i)
    if f is not None:
        return f
    if i < 2:
        _FAM[i] = (None, False)
        return _FAM[i]
    n = base(i)
    c = n.split(":")[1]
    d = DEFS[n]
    p = d["p"]
    t = None
    if c.endswith("_pane") or c == "iron_bars":
        t = "vitre"
    elif c in ("grillage", "grillage_haut"):
        t = "grillage"
    elif c in ("conduit", "gaine_calorifugee", "gros_tuyau_jaune", "gros_tuyau_gris"):
        t = "conduit"
    elif c.endswith(("_fence_gate",)):
        t = "portillon"
    elif c.endswith("_wall") and "up" in p or c.endswith("_mur") and "up" in p and "low" in p.get("north", []):
        t = "mur"
    elif c.endswith("_fence") or (n.startswith("heraliz_decors") and set(p) >= {"north", "east", "south", "west"} and c.startswith(("balustrade", "barriere"))):
        t = "cloture"
    elif "shape" in p and "half" in p and "facing" in p:
        t = "escalier"
    plein = bool(d["plein"]) and not c.endswith("_leaves") and c not in ("barrier", "pumpkin", "carved_pumpkin", "jack_o_lantern", "melon") and "shulker" not in c
    _FAM[i] = (t, plein)
    return _FAM[i]


def raccorder(a, x0=0, z0=0):
    """Vitres, clôtures, murets, escaliers d'angle, grillages, conduits : comme si un joueur les avait posés. a : [y, z, x], modifié sur place."""
    u = np.unique(a)
    fam = {}
    plein = np.zeros(len(NOMS), bool)
    for i in u:
        t, p = famille(int(i))
        plein[i] = p
        if t:
            fam.setdefault(t, []).append(int(i))
    if not fam:
        return a
    H, D, L = a.shape
    g = np.pad(a, 1, mode="constant")
    est = {t: np.zeros(len(NOMS), bool) for t in ("vitre", "cloture", "mur", "portillon", "grillage", "conduit", "escalier")}
    for t, l in fam.items():
        est[t][l] = True
    dirs = {"north": (0, -1, 0), "east": (0, 0, 1), "south": (0, 1, 0), "west": (0, 0, -1), "up": (1, 0, 0), "down": (-1, 0, 0)}

    def lieux(t):
        y, z, x = np.nonzero(np.isin(a, fam[t]))
        return y, z, x, a[y, z, x]

    def vois(y, z, x, d):
        return g[y + 1 + d[0], z + 1 + d[1], x + 1 + d[2]]

    def poser(y, z, x, ids, bits, noms_props, vals=("false", "true")):
        """bits : [n, k] ; remplace les propriétés nommées."""
        cle = np.concatenate([ids[:, None].astype(np.int64), bits.astype(np.int64)], 1)
        un, inv = np.unique(cle, axis=0, return_inverse=True)
        inv = inv.ravel()
        nv = np.empty(len(un), np.uint16)
        for k, r in enumerate(un):
            n, pr = decouper(NOMS[int(r[0])])
            for j, q in enumerate(noms_props):
                v = vals[int(r[1 + j])]
                if q in DEFS[n]["p"] and v in DEFS[n]["p"][q]:
                    pr[q] = v
            nv[k] = ID(ecrire(n, pr))
        a[y, z, x] = nv[inv]

    # portillons : le côté des clôtures où ils s'accrochent
    porte_ns = np.zeros(len(NOMS), bool)                             # portillon tourné nord ou sud : s'accroche est et ouest
    for i in fam.get("portillon", ()):
        porte_ns[i] = decouper(NOMS[i])[1]["facing"] in ("north", "south")
    # escaliers (forme d'angle), avant le reste : les murets regardent les blocs pleins seulement
    if "escalier" in fam:
        y, z, x, ids = lieux("escalier")
        nb = len(NOMS)
        F, HA = np.full(nb, -1, np.int8), np.zeros(nb, np.int8)
        for i in fam["escalier"]:
            pr = decouper(NOMS[i])[1]
            F[i], HA[i] = HOR.index(pr["facing"]), pr["half"] == "top"
        DV = np.array([dirs[k] for k in HOR])
        f, h = F[ids], HA[ids]

        def voisin(dd):
            v = DV[dd]
            return g[y + 1, z + 1 + v[:, 1], x + 1 + v[:, 2]]
        dev, der, gau, dro = voisin(f), voisin((f + 2) % 4), voisin((f + 3) % 4), voisin((f + 1) % 4)
        forme = np.zeros(len(ids), np.int8)                         # 0 droit, 1 outer_left, 2 outer_right, 3 inner_left, 4 inner_right
        fd, fr = F[dev], F[der]

        def autre(cote):                                             # canTakeShape : le voisin de ce côté n'est pas le même escalier
            v = voisin(cote)
            return ~((F[v] == f) & (HA[v] == h) & (F[v] >= 0))
        ok = (fd >= 0) & (HA[dev] == h) & (fd % 2 != f % 2)
        ok &= autre(np.where(fd >= 0, (fd + 2) % 4, 0))
        forme[ok] = np.where(fd[ok] == (f[ok] + 3) % 4, 1, 2)
        ok2 = ~ok & (fr >= 0) & (HA[der] == h) & (fr % 2 != f % 2)
        ok2 &= autre(np.where(fr >= 0, fr, 0))
        forme[ok2] = np.where(fr[ok2] == (f[ok2] + 3) % 4, 3, 4)
        poser(y, z, x, ids, forme[:, None], ["shape"], ("straight", "outer_left", "outer_right", "inner_left", "inner_right"))
        g[1:-1, 1:-1, 1:-1] = a
        plein = np.array([famille(i)[1] for i in range(len(NOMS))])
        for t in est:
            est[t] = np.concatenate([est[t], np.zeros(len(NOMS) - len(est[t]), bool)])
        porte_ns = np.concatenate([porte_ns, np.zeros(len(NOMS) - len(porte_ns), bool)])
        est["escalier"][[i for i in range(len(NOMS)) if famille(i)[0] == "escalier"]] = True
    for t in ("vitre", "cloture"):
        if t not in fam:
            continue
        y, z, x, ids = lieux(t)
        bits = np.zeros((len(ids), 4), bool)
        for j, k in enumerate(HOR):
            v = vois(y, z, x, dirs[k])
            b = plein[v] | est[t][v]
            if t == "vitre":
                b |= est["mur"][v]
            else:
                b |= est["portillon"][v] & (porte_ns[v] == (k in ("east", "west")))
            bits[:, j] = b
        poser(y, z, x, ids, bits, HOR)
    if "mur" in fam:
        y, z, x, ids = lieux("mur")
        des = vois(y, z, x, dirs["up"])
        bits = np.zeros((len(ids), 5), np.int8)
        for j, k in enumerate(HOR):
            v = vois(y, z, x, dirs[k])
            b = plein[v] | est["mur"][v] | est["vitre"][v] | (est["portillon"][v] & (porte_ns[v] == (k in ("east", "west"))))
            haut = plein[des] | (est["mur"][des] & (est["mur"][g[y + 2, z + 1 + dirs[k][1], x + 1 + dirs[k][2]]] | plein[g[y + 2, z + 1 + dirs[k][1], x + 1 + dirs[k][2]]]))
            bits[:, j] = np.where(b, np.where(haut, 2, 1), 0)
        n_, e_, s_, w_ = (bits[:, j] for j in range(4))
        droit = ((n_ > 0) & (n_ == s_) & (e_ == 0) & (w_ == 0)) | ((e_ > 0) & (e_ == w_) & (n_ == 0) & (s_ == 0))
        bits[:, 4] = np.where(droit & ~est["mur"][des] & (des < 2) | droit & plein[des] | droit & est["mur"][des], 3, 4)
        poser(y, z, x, ids, bits, list(HOR) + ["up"], ("none", "low", "tall", "false", "true"))
    if "conduit" in fam:
        y, z, x, ids = lieux("conduit")
        six = list(dirs)
        bits = np.stack([plein[vois(y, z, x, dirs[k])] | est["conduit"][vois(y, z, x, dirs[k])] for k in six], 1)
        poser(y, z, x, ids, bits, six)
    if "grillage" in fam:
        y, z, x, ids = lieux("grillage")
        G = est["grillage"]
        n, e, s, w = (G[vois(y, z, x, dirs[k])] for k in HOR)
        di = lambda dz, dx: G[g[y + 1, z + 1 + dz, x + 1 + dx]]  # noqa: E731
        ne, se, sw, nw = ~n & ~e & di(-1, 1), ~s & ~e & di(1, 1), ~s & ~w & di(1, -1), ~n & ~w & di(-1, -1)
        X, Z = x + x0, z + z0
        rd = ~(ne | se | sw | nw)
        po = np.ones(len(ids), bool)
        m = e & w & ~n & ~s & rd
        po[m] = X[m] % 3 == 0
        m2 = n & s & ~e & ~w & rd
        po[m2] = Z[m2] % 3 == 0
        m3 = ~(n | e | s | w) & ((ne & sw & ~nw & ~se) | (nw & se & ~ne & ~sw))
        po[m3] = X[m3] % 2 == 0
        poser(y, z, x, ids, np.stack([n, e, s, w, ne, se, sw, nw, po], 1), list(HOR) + ["nord_est", "sud_est", "sud_ouest", "nord_ouest", "poteau"])
    return a
