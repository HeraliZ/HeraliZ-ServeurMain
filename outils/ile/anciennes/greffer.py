"""Greffe des villes de l'ancienne carte (« Île 4 ») sur le nouveau terrain. Demande du propriétaire (28/12) : « tous nos anciens bâtiments étaient bons ».

Chaque ville de `villes.json` est reprise bloc pour bloc : rues, bâtiments, objets, meubles à fouiller. Le sol naturel sous la ville prend les hauteurs de l'ancienne
carte (décalées de `dy`), raccordées en pente douce au nouveau terrain. Les anciens arbres en blocs de feuilles (refusés) sont remplacés par des arbres modelés, au
même pied. Ce qui tomberait sur la voie ferrée, une gare ou une route générale de la nouvelle île n'est pas repris.

  python anciennes/greffer.py caler [ville…]     cherche la place de chaque ville sur la nouvelle île (écrit villes.json)
  python anciennes/greffer.py extraire [ville…]  refait cache/ancienne/<ville>.npz (fait tout seul quand il manque)
Branché dans assembler.py : terrain() avant les routes, apres_routes(), pris() pour écarter les nouveaux bâtiments, blocs() et butin() à la fin du plan.
"""
import json
import os
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage as nd

ICI = Path(__file__).resolve().parent
ILE = ICI.parent
sys.path[:0] = [str(ILE), str(ICI), str(ILE / "terrain"), str(ILE / "batiments")]
import blocs as B  # noqa: E402
import lire  # noqa: E402
import plan as PLAN  # noqa: E402

DEMI = 2048
FICHIER = ICI / "villes.json"
VILLES = json.loads(FICHIER.read_text()) if FICHIER.exists() else {}
if os.environ.get("HZ_GREFFES") is not None:                           # essai : seulement ces villes (vide : aucune)
    VILLES = {k: v for k, v in VILLES.items() if k in os.environ["HZ_GREFFES"].split(",")}
BANDE = 30                                                             # raccord au nouveau terrain, en blocs, au moins
ESPECES = {"oak": ("tilleul", "platane", "chene"), "birch": ("bouleau",), "spruce": ("epicea",), "dark_oak": ("marronnier", "chene"), "jungle": ("platane",), "acacia": ("pin",),
           "azalea": ("pommier",), "flowering_azalea": ("pommier",), "mangrove": ("saule",), "cherry": ("pommier",)}
_E = {}


def reprise(ville):
    """Vrai si cette ville est reprise de l'ancienne carte (ses rues et bâtiments neufs ne sont alors pas posés)."""
    return ville in VILLES


def _reseau():
    f = ILE / "routes" / "reseau.json"
    return json.loads(f.read_text()) if f.exists() else {}


def _couloirs():
    """Cases de la nouvelle île [4096, 4096] où l'on ne reprend rien : voie ferrée, gares, routes générales."""
    if "couloirs" in _E:
        return _E["couloirs"]
    r = _reseau()
    m = np.zeros((4096, 4096), bool)

    def trait(pts, rayon):
        p = np.asarray(pts, float)
        if p.shape[1] == 3:
            p = p[:, [0, 2]]
        t = np.zeros_like(m)
        for a, b in zip(p[:-1], p[1:]):
            n = int(max(abs(b - a).max(), 1)) + 1
            q = np.rint(a + (b - a) * np.linspace(0, 1, n)[:, None]).astype(int) + DEMI
            q = q[(q >= 0).all(1) & (q < 4096).all(1)]
            t[q[:, 1], q[:, 0]] = True
        m[...] |= nd.binary_dilation(t, iterations=rayon)

    for v in (r.get("rail") or {}).values():
        if isinstance(v, list) and v and isinstance(v[0], list):
            trait(v, 8)
    for g in r.get("gares", ()):
        c, d = np.radians(g.get("cap", 0)), g.get("demi", 60)
        u = np.array([np.cos(c), np.sin(c)])
        w = np.array([-u[1], u[0]]) * g.get("cote", 1)
        a, b = np.array([g["x"], g["z"]]) - u * d, np.array([g["x"], g["z"]]) + u * d
        for k in range(0, 34, 4):
            trait([a + w * k, b + w * k], 3)
    for q in r.get("routes", ()):
        trait(q["points"], 6)
    _E["couloirs"] = m
    return m


def _fenetre(v):
    """Tranches de l'ancienne carte (résumé) et de la nouvelle île pour la boîte d'une ville."""
    x0, z0, x1, z1 = v["boite"]
    a = (slice(z0 - lire.Z0, z1 - lire.Z0), slice(x0 - lire.X0, x1 - lire.X0))
    X, Z = x0 + v["dx"] + DEMI, z0 + v["dz"] + DEMI
    return a, (slice(Z, Z + z1 - z0), slice(X, X + x1 - x0))


def _resume():
    if "resume" not in _E:
        _E["resume"] = lire.resume()
    return _E["resume"]


def empreinte0(v):
    """Le cœur bâti de la ville dans sa boîte (rues comprises, trous bouchés) : ce qui est à moins de 30 blocs d'un meuble à fouiller de sa zone, sans l'ancienne
    voie ferrée ni l'ancienne rivière ; et les bâtiments un par un (numéros)."""
    R = _resume()
    a, _ = _fenetre(v)
    x0, z0, x1, z1 = v["boite"]
    b = R["bati"][a] & ~nd.binary_dilation(R["voie"][a], iterations=5)
    pres = np.zeros(b.shape, bool)
    for x, _, z, _ in lire.conteneurs(v.get("ancienne", v.get("zone", ""))):
        if x0 <= x < x1 and z0 <= z < z1:
            pres[z - z0, x - x0] = True
    pres = nd.distance_transform_edt(~pres) <= 30
    F = nd.binary_fill_holes(nd.binary_closing(b, iterations=5) & pres) & ~((R["eau"][a] > R["base"][a]) & ~b)     # un pont garde son eau dessous
    F = nd.binary_opening(F, iterations=2)
    lab, n = nd.label(F)
    F = np.isin(lab, 1 + np.flatnonzero(nd.sum(F, lab, range(1, n + 1)) >= 400))
    bat, _ = nd.label(nd.binary_closing(b & ~R["route"][a], iterations=1) & F)
    return F, bat


def empreinte(nom, T=None):
    """Colonnes reprises [boîte] : l'empreinte moins les bâtiments qui tombent sur un couloir de la nouvelle île ou dans la mer."""
    k = "emp_" + nom
    if k in _E:
        return _E[k]
    v = VILLES[nom]
    F, bat = empreinte0(dict(v, zone=nom))
    _, n = _fenetre(v)
    c = _couloirs()[n]
    mal = c.copy()
    if T is not None:
        mal |= (T["eau"][n] - T["h"][n]) > 3                           # vraie mer ou lac : on ne remblaie pas des bâtiments entiers
    perdus = np.unique(bat[mal & (bat > 0)])
    F = F & ~nd.binary_dilation(np.isin(bat, perdus), iterations=2) & ~c
    lab, nb = nd.label(F)
    F = np.isin(lab, 1 + np.flatnonzero(nd.sum(F, lab, range(1, nb + 1)) >= 60))
    _E[k] = F
    return F


# ------------------------------------------------------------------------------------------------ extraction
def _arbres(W, K, base, noms, bas):
    """Arbres en blocs de feuilles : cases à ne pas reprendre [bool 3D] et pieds [(x, z, y du pied, essence, hauteur)]. `bas` : y de la première tranche."""
    f = K == lire.C_FEUILLE
    lab, n = nd.label(f, structure=np.ones((3, 3, 3)))
    if not n:
        return f, []
    t = np.array([s[0].stop - s[0].start for s in nd.find_objects(lab)])
    nb = nd.sum(f, lab, range(1, n + 1))
    arbre = np.isin(lab, 1 + np.flatnonzero((t >= 3) & (nb >= 12)))    # une haie fait un ou deux blocs de haut : gardée
    del lab, f
    pres = nd.binary_dilation(arbre, structure=np.ones((3, 3, 3)))
    pieds = []
    H = K.shape[0]
    i0 = np.clip(base + 1 - bas, 0, H - 1)                             # tranche du premier bloc au-dessus du sol
    zz, xx = np.nonzero(K[i0, np.arange(K.shape[1])[:, None], np.arange(K.shape[2])[None, :]] == lire.C_TRONC)
    for z, x in zip(zz.tolist(), xx.tolist()):
        y = int(i0[z, x])
        y1 = y
        while y1 < H - 1 and K[y1, z, x] == lire.C_TRONC:
            y1 += 1
        if y1 - y >= 3 and pres[y:y1 + 1, z, x].any():
            arbre[y:y1, z, x] = True
            pieds.append((x, z, y + bas, noms[W[y, z, x]].split("[")[0][10:].replace("stripped_", "").rsplit("_", 1)[0], y1 - y))
    tr = (K == lire.C_TRONC) & ~arbre                                  # branches et troncs épais collés à un arbre retiré
    lab, n = nd.label(tr, structure=np.ones((3, 3, 3)))
    if n:
        colle = np.unique(lab[tr & pres])
        arbre |= np.isin(lab, colle[colle > 0]) & nd.binary_dilation(arbre, structure=np.ones((3, 3, 3)), iterations=3)
    return arbre, pieds


def extraire(nom):
    """cache/ancienne/<ville>.npz : tout ce qui est repris, colonne par colonne."""
    v = VILLES[nom]
    x0, z0, x1, z1 = v["boite"]
    W, noms = lire.boite(x0, z0, x1, z1)
    c = np.array([lire.classe(n) for n in noms], np.uint8)
    base = np.zeros(W.shape[1:], np.int16)
    haut = 0
    for z in range(0, W.shape[1], 64):                                 # par bandes : la boîte entière ne tient pas en mémoire en plusieurs exemplaires
        k = c[W[:, z:z + 64]]
        base[z:z + 64] = np.argmax(k != lire.C_SOL, axis=0) - 65
        q = np.flatnonzero((k != lire.AIR).any(axis=(1, 2)))
        haut = max(haut, int(q[-1]) + 1 if len(q) else 0)
    base2 = nd.grey_opening(base, size=(7, 7)).astype(np.int16)        # un mur de pierre posé sur la roche n'est pas du terrain
    i0 = max(int(base2.min()) + 64, 0)
    W = W[i0:haut].copy()
    bas = i0 - 64                                                      # y de la première tranche gardée
    K = c[W]
    retire, pieds = _arbres(W, K, base, noms, bas)
    y = np.arange(W.shape[0])[:, None, None] + bas
    eau = np.where(((K == lire.C_EAU) & (y > base2[None])).any(axis=0), W.shape[0] - 1 - np.argmax((K == lire.C_EAU)[::-1], axis=0) + bas, -99).astype(np.int16)
    garde = (y > base2[None]) & (K != lire.AIR) & (K != lire.C_EAU) & (K != lire.C_PERDU) & ~retire
    del retire, K
    dessus = W[np.clip(base2 - bas, 0, W.shape[0] - 1), np.arange(W.shape[1])[:, None], np.arange(W.shape[2])[None, :]]
    py, pz, px = np.nonzero(garde)
    ids = W[py, pz, px]
    del W, garde
    u, inv = np.unique(ids, return_inverse=True)
    us, isol = np.unique(dessus, return_inverse=True)
    lire.CACHE.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(lire.CACHE / (nom + ".npz"), base=base2, eau=eau, sol=np.array([noms[i].split("[")[0] for i in us]), isol=isol.reshape(dessus.shape).astype(np.uint16),
                        px=px.astype(np.int16), py=(py + bas).astype(np.int16), pz=pz.astype(np.int16), pid=inv.astype(np.uint16), noms=np.array([noms[i] for i in u]),
                        pieds=np.array([p[:3] + (p[4],) for p in pieds], np.int32).reshape(-1, 4), essences=np.array([p[3] for p in pieds] or [""]), boite=np.array(v["boite"]))
    return len(px), len(pieds)


def donnees(nom):
    k = "don_" + nom
    if k not in _E:
        f = lire.CACHE / (nom + ".npz")
        if f.exists() and list(np.load(f)["boite"]) != list(VILLES[nom]["boite"]):
            f.unlink()
        if not f.exists():
            n, a = extraire(nom)
            print("[anciennes] %s : %d blocs repris, %d arbres à replanter" % (nom, n, a))
        _E[k] = dict(np.load(f))
    return _E[k]


# ------------------------------------------------------------------------------------------------ terrain
def _surface(T):
    return T["h"].astype(np.float32) + 1 + T["n"].astype(np.float32) / 8


def terrain(T, apres=False):
    """Sous chaque ville reprise : hauteurs de l'ancienne carte (+ dy), raccordées autour ; matière du sol, eau, plus de forêt. `apres` : seulement sous la ville
    (les routes sont passées), et la place est notée prise."""
    import matieres as MA
    for nom, v in VILLES.items():
        D = donnees(nom)
        F = empreinte(nom, T)
        _, n = _fenetre(v)
        vieux = D["base"].astype(np.float32) + v["dy"] + 1             # dessus du sol voulu
        s = _surface(T)[n]
        if not apres:
            d, (iz, ix) = nd.distance_transform_edt(~F, return_indices=True)
            ecart = np.abs(s - vieux)[iz, ix]                           # ce qu'il faut rattraper au bord de la ville, vu d'ici
            large = np.clip(ecart * 3.0, BANDE, 110)
            w = np.clip(d / large, 0, 1)
            w = w * w * (3 - 2 * w)
            w = np.maximum(w, _couloirs()[n])                           # la voie ferrée et les routes générales gardent leur sol
            noye = (T["eau"][n] > T["h"][n]) & ~F
            w[noye] = 1
            cible = vieux + (s - vieux) * w
            m = (w < 1) & ~F
            if m.any():
                T["h"][n][m] = np.floor(cible[m] - 1 - 1e-4).astype(np.int16)
                T["n"][n][m] = np.clip(np.round((cible[m] - 1 - T["h"][n][m]) * 8), 0, 7).astype(np.uint8)
                sec = m & (T["eau"][n] <= np.maximum(T["h"][n], PLAN.MER))
                T["eau"][n][sec & (T["eau"][n] > -99) & (T["eau"][n] > T["h"][n])] = -99
        T["h"][n][F] = D["base"][F] + v["dy"]
        T["n"][n][F] = 0
        e = D["eau"]
        T["eau"][n][F] = np.where(e[F] > -99, e[F] + v["dy"], -99)
        sol = np.array([{"minecraft:sand": MA.SABLE, "minecraft:snow_block": MA.NEIGE, "minecraft:stone": MA.ROCHE, "minecraft:dirt": MA.TERRE, "minecraft:podzol": MA.LITIERE,
                         "minecraft:bedrock": MA.ROCHE}.get(str(q), MA.HERBE) for q in D["sol"]], np.uint8)
        T["mat"][n][F] = sol[D["isol"]][F]
        T["foret"][n][F] = 0
        if apres:
            T["occupe"][n][F] = 9
            oc = T["occupe"][n]
            oc[nd.binary_dilation(F, iterations=2) & (oc == 0)] = 8    # pas d'arbre de forêt contre la ville
    return T


def pris(x, z, l, p):
    """Vrai si ce rectangle (nouvelle île) mord sur une ville reprise."""
    for nom, v in VILLES.items():
        x0, z0, x1, z1 = v["boite"]
        a, b, c, d = max(x, x0 + v["dx"]), min(x + l, x1 + v["dx"]), max(z, z0 + v["dz"]), min(z + p, z1 + v["dz"])
        if a < b and c < d and empreinte(nom)[c - z0 - v["dz"]:d - z0 - v["dz"], a - x0 - v["dx"]:b - x0 - v["dx"]].sum() > 4:
            return nom
    return ""


# ------------------------------------------------------------------------------------------------ blocs
def _replanter(nom, v, D, F):
    """Un arbre modelé au pied de chaque ancien arbre : [(x, y, z, id)] dans la nouvelle île."""
    import _arbres3d as A3
    out = []
    g = np.random.default_rng(abs(hash(nom)) % 2 ** 31 if False else sum(map(ord, nom)))
    x0, z0 = v["boite"][0] + v["dx"], v["boite"][1] + v["dz"]
    for (x, z, y, h), es in zip(D["pieds"].tolist(), D["essences"].tolist()):
        if not F[z, x]:
            continue
        l = [e for e in ESPECES.get(es, ("tilleul",)) if e in A3.FICHES]
        if not l:
            continue
        e = l[int(g.integers(len(l)))]
        f = [i for i, q in enumerate(A3.FICHES[e]) if q["hauteur"] <= max(h + 5, 7)] or [int(np.argmin([q["hauteur"] for q in A3.FICHES[e]]))]
        for dx, dy, dz, et in A3.blocs(e, f[int(g.integers(len(f)))], int(g.integers(4))):
            out.append((x0 + x + dx, int(D["base"][z, x]) + v["dy"] + 1 + dy, z0 + z + dz, B.ID(et)))
    return np.array(out, np.int32).reshape(-1, 4)


def blocs():
    """{ville: [n, 4] (x, y, z, numéro de bloc)} : arbres replantés d'abord, puis l'ancienne ville par-dessus."""
    out = {}
    for nom, v in VILLES.items():
        D = donnees(nom)
        F = empreinte(nom)
        m = F[D["pz"], D["px"]]
        num = np.array([B.ID(str(n)) for n in D["noms"]], np.int32)
        p = np.stack([D["px"][m].astype(np.int32) + v["boite"][0] + v["dx"], D["py"][m].astype(np.int32) + v["dy"], D["pz"][m].astype(np.int32) + v["boite"][1] + v["dz"],
                      num[D["pid"][m]]], axis=1)
        a = _replanter(nom, v, D, F)
        if len(a):                                                     # un arbre ne remplace jamais un bloc de la ville
            cle = lambda q: (q[:, 0].astype(np.int64) + 4096) * 2 ** 34 + (q[:, 1].astype(np.int64) + 64) * 2 ** 24 + q[:, 2] + 4096  # noqa: E731
            a = a[~np.isin(cle(a), cle(p))]
        out[nom] = np.concatenate([a, p])
    return out


def butin():
    """Meubles à fouiller repris, comme une entrée de sorties/poses.json par ville."""
    from volume import CONT
    out = []
    for nom, v in VILLES.items():
        D = donnees(nom)
        F = empreinte(nom)
        l = []
        noms = [str(n) for n in D["noms"]]
        for i, n in enumerate(noms):
            b = n.split("[")[0]
            if not b.startswith("heraliz_loot:") or b.endswith(":partie") or b[13:].startswith("vehicules_") or b[13:] not in CONT:
                continue
            q = (D["pid"] == i) & F[D["pz"], D["px"]]
            for x, y, z in zip(D["px"][q].tolist(), D["py"][q].tolist(), D["pz"][q].tolist()):
                l.append([x + v["boite"][0] + v["dx"], y + v["dy"], z + v["boite"][1] + v["dz"], b[13:]])
        out.append({"nom": "ancienne_" + nom, "x": 0, "y": 0, "z": 0, "quarts": 0, "zone": nom, "ville": nom, "genre": "petit", "taille": [0, 0, 0, 0], "loot": l, "notes": {"ancienne": 1}})
    return out


def voies(nom):
    """Raccords : de chaque porte de la zone (où arrive une route générale) à la rue de l'ancienne ville la plus proche."""
    v = VILLES[nom]
    R = _resume()
    a, _ = _fenetre(v)
    F = empreinte(nom)
    rz, rx = np.nonzero(R["route"][a] & F & ~nd.binary_erosion(F, iterations=3))    # rues qui arrivent au bord de la ville
    if not len(rz):
        return []
    rx, rz = rx + v["boite"][0] + v["dx"], rz + v["boite"][1] + v["dz"]
    out = []
    for p in _reseau().get("portes", ()):
        if p.get("zone") != nom:
            continue
        d = np.hypot(rx - p["x"], rz - p["z"])
        i = int(np.argmin(d))
        if 8 < d[i] < 260:
            c = np.radians(p.get("cap", 0))
            k = min(d[i] / 3, 40)
            out.append({"classe": "avenue" if p.get("classe") == "nationale" else "rue",
                        "points": [[p["x"], p["z"]], [round(p["x"] + np.cos(c) * k, 1), round(p["z"] + np.sin(c) * k, 1)], [int(rx[i]), int(rz[i])]]})
    return out


# ------------------------------------------------------------------------------------------------ calage
def caler(noms=()):
    """Place de chaque ville sur la nouvelle île : le moins de terre à déplacer, rien dans la mer ni sur une autre ville, le moins possible sur la voie ferrée."""
    T = dict(np.load(ILE / "terrain" / "terrain.npz"))
    R = _resume()
    Z = {z["id"]: z for z in PLAN.ZONES}
    zones = json.loads((ICI / "boites.json").read_text())
    c = _couloirs()
    prises = np.zeros((4096, 4096), bool)
    for nom in zones:
        if noms and nom not in noms and nom in VILLES:                  # déjà placée : sa place compte pour les suivantes
            prises[_fenetre(VILLES[nom])[1]] |= nd.binary_dilation(empreinte0(dict(VILLES[nom], zone=nom))[0], iterations=30)
    ordre = sorted((n for n in zones if not noms or n in noms), key=lambda n: -(zones[n]["boite"][2] - zones[n]["boite"][0]) * (zones[n]["boite"][3] - zones[n]["boite"][1]))
    for nom in ordre:
        x0, z0, x1, z1 = zones[nom]["boite"]
        v = {"boite": zones[nom]["boite"], "dx": 0, "dz": 0, "zone": nom}
        F, bat = empreinte0(v)
        a, _ = _fenetre(v)
        base = R["base"][a]
        q = Z[nom]
        fz, fx = np.nonzero(F)
        cx, cz = x0 + int(fx.mean()), z0 + int(fz.mean())              # le milieu de la ville se cale sur le milieu de sa nouvelle zone
        mieux = None
        for ex in range(-160, 161, 8):
            for ez in range(-160, 161, 8):
                X, Zn = x0 + q["x"] - cx + ex + DEMI, z0 + q["z"] - cz + ez + DEMI
                if X < 0 or Zn < 0 or X + F.shape[1] > 4096 or Zn + F.shape[0] > 4096:
                    continue
                n = (slice(Zn, Zn + F.shape[0]), slice(X, X + F.shape[1]))
                sec = T["eau"][n] <= T["h"][n]
                ec = (T["h"][n].astype(np.float32) - base)[F & sec]
                if len(ec) < F.sum() * 0.5:
                    continue
                dy = int(np.round(np.median(ec)))
                cout = np.abs(ec - dy).mean() * 60 + (F & ~sec).sum() * 0.5 + (F & c[n]).sum() * 0.3 + (F & prises[n]).sum() * 2 + (abs(ex) + abs(ez)) * 0.8
                if mieux is None or cout < mieux[0]:
                    mieux = (cout, q["x"] - cx + ex, q["z"] - cz + ez, dy, float(np.abs(ec - dy).mean()), int((F & ~sec).sum()), int((F & c[n]).sum()))
        VILLES[nom] = {"boite": zones[nom]["boite"], "dx": int(mieux[1]), "dz": int(mieux[2]), "dy": int(mieux[3])}
        prises[_fenetre(VILLES[nom])[1]] |= nd.binary_dilation(F, iterations=30)
        print("%-16s %6d cases, place (%+5d, %+5d) dy %+3d : %4.1f blocs de terre en moyenne, %5d cases dans l'eau, %5d sur un couloir" % (nom, F.sum(), mieux[1], mieux[2], mieux[3], mieux[4], mieux[5], mieux[6]))
    FICHIER.write_text(json.dumps({k: VILLES[k] for k in zones if k in VILLES}, indent=1))


if __name__ == "__main__":
    if sys.argv[1:2] == ["caler"]:
        caler(sys.argv[2:])
    elif sys.argv[1:2] == ["extraire"]:
        for n in sys.argv[2:] or VILLES:
            print(n, extraire(n))
