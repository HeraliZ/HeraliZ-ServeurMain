"""Catalogue des bâtiments de l'ancienne carte (28/12, 22 h) : on ne reprend plus les villes entières, seulement leurs bâtiments, un par un.

Le propriétaire : « je veux vraiment juste les bâtiments, et après on met nos routes et tout, parce que la structure générale des anciennes villes était
horrible ». Chaque bâtiment est découpé seul : murs, toit, dedans, meubles à fouiller ; sans son terrain, ses rues ni son jardin (un perron, une marche d'entrée,
un auvent suivent). Il est rangé par genre (maison, immeuble, commerce, hangar, ferme, militaire, prison, industriel, annexe…) et par milieu d'origine (ville,
village, désert, neige, militaire, industriel, prison), tourné porte d'entrée au sud, sol de l'entrée à y = 0 : il se pose alors comme un bâtiment du registre.

  python anciennes/catalogue.py extraire [lieu…]      découpe (cache/ancienne/catalogue/<lieu>.npz et .json)
  python anciennes/catalogue.py compter               bâtiments par genre et par milieu

Un bâtiment : un bloc couvert d'au moins 4 de haut et 3 de large (la règle des villes reprises, `greffer._batiments`), qui a un toit au-dessus d'un vide où l'on
tient debout, et une entrée (une porte qui donne dehors, sinon une ouverture de plain-pied). Les anciens arbres sont retirés comme pour les villes reprises
(`greffer._arbres`), ce qui ne tient à rien aussi. Les couleurs sont revues à la reprise par la table `couleurs.json` (voir `couleurs.py`).
"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from scipy import ndimage as nd

ICI = Path(__file__).resolve().parent
ILE = ICI.parent
sys.path[:0] = [str(ILE), str(ICI)]
import lire  # noqa: E402

VERSION = 5                                                            # à augmenter quand la découpe change : le cache se refait
DOSSIER = lire.CACHE / "catalogue"
BOITES = json.loads((ICI / "boites.json").read_text())
MILIEUX = {"ville": ("tcherno", "port", "valmont", "belcourt", "marbois", "clairval", "vertigny"), "desert": ("mirage",), "neige": ("arctique",),
           "militaire": ("aerodrome", "base_sentinelle"), "industriel": ("gaz", "silo", "radio"), "prison": ("prison",)}        # les autres lieux : village
MILIEU = {l: m for m, ls in MILIEUX.items() for l in ls}
PORTES = re.compile(r"(_door$|:porte_(?!au_sol)|:door_|:metal_door$|:cellule_door$)")
MENUS = re.compile(r"_(fence|fence_gate|wall|trapdoor|pane|carpet|button|sign|banner|torch|lantern)$|:(ladder|chain|iron_bars|lever|vine|cobweb|light)$")
MARGE = 2                                                              # ce qui dépasse du bloc couvert : débord de toit, enseigne, auvent, marche
COTE_MAX = 70                                                          # au-delà : un îlot entier ou une usine, pas un bâtiment à poser sur une parcelle
VEC = {"north": (0, -1), "east": (1, 0), "south": (0, 1), "west": (-1, 0)}
QUARTS = {"south": 0, "east": 1, "north": 2, "west": 3}                # quarts de tour (sens des aiguilles d'une montre) qui amènent cette face au sud


def _debut_des_suites(m):
    """Vrai sur la case la plus basse de chaque suite verticale de vrais (axe 0)."""
    o = m.copy()
    o[1:] &= ~m[:-1]
    return o


def _toit(v, cave, nb, u):
    """Ce que l'on voit du ciel. v[y, z, x] : 0 rien, 1 air, sinon bloc (u : numéros, nb : noms sans état).
    trous : cases à ciel ouvert au milieu du toit (un creux d'au moins 3 blocs enfermé de tous côtés, de moins de 36 cases) ; cour : les mêmes en grand (cour fermée,
    puits de lumière) ; toit_pente : part des cases bâties coiffées d'un escalier ou d'une dalle (toit en pente) ; toit_objets : meubles et objets posés sur le toit."""
    plein = v[cave:] > 1
    H = plein.shape[0]
    haut = np.where(plein.any(0), H - 1 - plein[::-1].argmax(0), -1)
    bati = haut >= 3
    creux = np.zeros(haut.shape, bool)
    for L in range(3, int(haut.max()) + 1):
        m = haut >= L
        creux |= nd.binary_fill_holes(m) & (haut <= L - 3)
    lab, n = nd.label(creux)
    t = np.bincount(lab.ravel(), minlength=n + 1)
    petits = int(sum(q for q in t[1:] if q < 36))
    dessus = v[cave:][np.clip(haut, 0, H - 1), np.arange(haut.shape[0])[:, None], np.arange(haut.shape[1])[None, :]]
    forme = np.zeros(int(v.max()) + 1, np.uint8)
    for q in u.tolist():
        if q > 1:
            n_ = nb[q - 1]
            forme[q] = 1 if n_.endswith(("_stairs", "_escalier", "_slab", "_dalle")) else 2 if n_.startswith(("heraliz_loot:", "cfm:")) or (n_.startswith("heraliz_decors:") and not _MATIERE.search(n_)) else 0
    f_ = forme[dessus]
    nb_ = max(1, int(bati.sum()))
    return {"trous": petits, "cour": int(t[1:].sum()) - petits, "toit_pente": round(float((bati & (f_ == 1)).sum()) / nb_, 2), "toit_objets": int((bati & (f_ == 2)).sum())}


_MATIERE = re.compile(r"tuile|tole|bardeau|enduit|beton|brique|pierre|bardage|lambris|dallage|carreaux|mur_|panneau|bache|couche_|poutre|pise|sable|gravier|carrelage|parquet|plancher|toit|ardoise|chaume|zinc")


def decouper(lieu):
    """[(fiche, blocs [h, p, l] en numéros de la palette, palette)] des bâtiments d'un lieu de l'ancienne carte, dans leur sens d'origine."""
    import greffer as G
    x0, z0, x1, z1 = BOITES[lieu]["boite"]
    W, noms = lire.boite(x0, z0, x1, z1)
    cl = np.array([lire.classe(n) for n in noms], np.uint8)
    base = np.zeros(W.shape[1:], np.int16)
    haut = 0
    for z in range(0, W.shape[1], 64):
        k = cl[W[:, z:z + 64]]
        base[z:z + 64] = np.argmax(k != lire.C_SOL, axis=0) - 65
        q = np.flatnonzero((k != lire.AIR).any(axis=(1, 2)))
        haut = max(haut, int(q[-1]) + 1 if len(q) else 0)
    i0 = max(int(base.min()) + 64 - 1, 0)
    W = W[i0:haut + 1].copy()
    bas = i0 - 64
    K = cl[W]
    H, Z, X = W.shape
    retire = G._arbres(W, K, base, noms, bas)[0]                       # anciens arbres (feuilles, troncs, branches en clôtures) : jamais repris
    nb = np.array([n.split("[")[0] for n in noms])
    porte = np.array([bool(PORTES.search(b)) for b in nb])
    menu = np.array([bool(MENUS.search(b)) for b in nb])
    route = np.array([b in lire.ROUTE for b in nb])
    R = G._resume()
    a = (slice(z0 - lire.Z0, z1 - lire.Z0), slice(x0 - lire.X0, x1 - lire.X0))
    rail = nd.binary_dilation(R["rail"][a], iterations=10)
    rue = R["route"][a]
    bati = (K == lire.C_BATI) & ~retire
    dur = bati & ~menu[W] & ~porte[W]                                  # ce qui fait un mur, un sol, un toit
    yy = np.arange(H)[:, None, None] + bas
    b2 = bati.any(0)
    top = np.where(b2, H - 1 - np.argmax(bati[::-1], axis=0) + bas, -99)
    solide = nd.binary_opening(b2 & (top - base >= 4), iterations=1)
    lab, n = nd.label(solide)
    passe = (K == lire.AIR) | (K == lire.C_HERBE) | retire | porte[W] | (K == lire.C_PERDU)      # où l'on passe
    out, refus, vus = [], Counter(), {}
    for i, s in enumerate(nd.find_objects(lab), 1):
        blob = lab[s] == i
        aire = int(blob.sum())
        if aire < 16:
            refus["trop petit (moins de 16 cases)"] += 1
            continue
        if s[0].stop - s[0].start > COTE_MAX or s[1].stop - s[1].start > COTE_MAX:
            refus["trop grand (plus de %d de côté : îlot entier, usine)" % COTE_MAX] += 1
            continue
        if (rail[s] & blob).any():
            refus["ancienne gare ou abri de l'ancienne voie"] += 1
            continue
        if s[0].start < 3 or s[1].start < 3 or s[0].stop > Z - 3 or s[1].stop > X - 3:
            refus["coupé par le bord de la boîte"] += 1
            continue
        m = MARGE + 1
        c = (slice(max(0, s[0].start - m), min(Z, s[0].stop + m)), slice(max(0, s[1].start - m), min(X, s[1].stop + m)))
        B = np.zeros((c[0].stop - c[0].start, c[1].stop - c[1].start), bool)
        B[s[0].start - c[0].start:s[0].stop - c[0].start, s[1].start - c[1].start:s[1].stop - c[1].start] = blob
        k, w, pa, du, ba = K[:, c[0], c[1]], W[:, c[0], c[1]], passe[:, c[0], c[1]], dur[:, c[0], c[1]], bati[:, c[0], c[1]]
        bs = base[c]
        tour = nd.binary_dilation(B, iterations=2) & ~B
        g0 = int(np.median(bs[tour])) if tour.any() else int(np.median(bs[B]))
        # couvert : un vide où l'on tient debout, sur un plancher (au niveau du sol ou surélevé de quelques marches), sous un toit
        ig = g0 + 1 - bas
        if ig < 1 or ig + 9 >= H:
            refus["sol hors de la tranche lue"] += 1
            continue
        pied = np.full(B.shape, -1, np.int16)                           # y (tranche) où l'on se tient, par case
        for y in range(ig + 6, max(0, ig - 3), -1):
            ok = pa[y] & pa[y + 1] & ~pa[y - 1]
            pied[ok] = y
        debout = pied >= 0
        toit = np.zeros(B.shape, bool)
        for y in range(max(1, ig - 2), ig + 7):
            toit |= (pied == y) & du[y + 2:].any(0)
        couvert = B & debout & toit
        if int(couvert.sum()) < 6:
            refus["rien de couvert (mur, pilier, monument, cuve)"] += 1
            continue
        # entrées : une porte dont un côté sort du bloc couvert en 4 cases au plus, l'autre restant dedans
        ent = []
        pz, py, px = [], [], []
        dd = _debut_des_suites(porte[w]) & nd.binary_dilation(B, iterations=1)[None]
        for y, z, x in zip(*np.nonzero(dd)):
            if not (g0 - 1 <= y + bas <= g0 + 5):
                continue
            mieux = None
            for f, (dx, dz) in VEC.items():
                for d in range(1, 5):
                    a_, b_ = z + dz * d, x + dx * d
                    if not (0 <= a_ < B.shape[0] and 0 <= b_ < B.shape[1]):
                        break
                    if not (pa[y, a_, b_] and pa[min(y + 1, H - 1), a_, b_]):
                        break
                    if not B[a_, b_]:
                        e_, f_ = z - dz, x - dx                         # derrière la porte : dedans
                        if 0 <= e_ < B.shape[0] and 0 <= f_ < B.shape[1] and B[e_, f_] and pa[y, e_, f_] and (mieux is None or d < mieux[0]):
                            mieux = (d, f, a_, b_)
                        break
            if mieux:
                d, f, a_, b_ = mieux
                # le sol dehors, devant la porte : premier bloc où l'on ne passe pas, en descendant
                ys = y
                while ys > 0 and pa[ys - 1, a_, b_]:
                    ys -= 1
                dx, dz = VEC[f]
                vr = any(rue[c][min(max(z + dz * q, 0), B.shape[0] - 1), min(max(x + dx * q, 0), B.shape[1] - 1)] for q in range(1, 13))
                ent.append({"p": [int(x), int(y + bas), int(z)], "face": f, "sol": int(ys - 1 + bas), "rue": bool(vr), "recul": int(d)})
        ouverte = False
        if not ent:                                                    # pas de porte : la plus large ouverture de plain-pied (hangar, préau, échoppe)
            mieux = None
            for f, (dx, dz) in VEC.items():
                vois = np.roll(pied, (-dz, -dx), (0, 1))               # la case voisine du côté f
                bord = couvert & ~np.roll(B, (-dz, -dx), (0, 1)) & (vois >= 0) & (np.abs(vois - pied) <= 1)      # dehors, on tient debout au même niveau
                l2, n2 = nd.label(bord)
                for j, s2 in enumerate(nd.find_objects(l2), 1):
                    t = int((l2[s2] == j).sum())
                    if t >= 2 and (mieux is None or t > mieux[0]):
                        zz, xx = np.nonzero(l2 == j)
                        q = len(zz) // 2
                        mieux = (t, f, int(zz[q]), int(xx[q]), int(pied[zz[q], xx[q]]))
            if mieux:
                t, f, z, x, y = mieux
                ent.append({"p": [x, y + bas, z], "face": f, "sol": y - 1 + bas, "rue": False, "recul": 1, "large": t})
                ouverte = True
        if not ent:
            refus["aucune entrée (ni porte qui donne dehors, ni ouverture de plain-pied)"] += 1
            continue
        ent.sort(key=lambda e: (not e["rue"], abs(e["sol"] - g0), e["recul"]))
        e0 = ent[0]
        y0 = min(e0["sol"], e0["p"][1] - 1)                            # y = 0 du volume : le sol dehors, devant l'entrée
        if e0["p"][1] - 1 - y0 > 4:
            y0 = e0["p"][1] - 1
        # le volume : tout le bloc couvert ; autour (débord de toit, enseigne, auvent), seulement ce qui est à 3 blocs du sol ou plus ; les marches devant les portes
        M = nd.binary_dilation(B, iterations=MARGE)
        iy = y0 - bas
        cave = int(min(10, max(0, iy - max(0, int(bs[B].min()) + 1 - bas))))
        v = np.zeros((H - iy + cave, B.shape[0], B.shape[1]), np.uint16)   # 0 : rien (le terrain reste) ; sinon numéro de palette + 1
        src = slice(iy - cave, H)
        kk, ww, rr = k[src], w[src], retire[src, c[0], c[1]]
        niveau = np.arange(-cave, H - iy)[:, None, None]               # y du volume
        plein = (kk != lire.AIR) & (kk != lire.C_EAU) & (kk != lire.C_PERDU) & ~rr
        hautcol = np.where(ba[src].any(0), ba[src].shape[0] - 1 - np.argmax(ba[src][::-1], axis=0) - cave, -99)      # y (volume) du plus haut bloc construit
        dans = B[None] & (niveau <= hautcol[None])
        garde = dans & plein & ((niveau > 0) | (kk != lire.C_SOL))
        garde |= (M & ~B)[None] & plein & (kk == lire.C_BATI) & (niveau >= 3)
        for e in ent:                                                  # perron : ce qui est posé devant la porte, sous le seuil
            dx, dz = VEC[e["face"]]
            for d in range(1, e["recul"] + 2):
                for lat in (-1, 0, 1):
                    a_, b_ = e["p"][2] + dz * d + lat * abs(dx), e["p"][0] + dx * d + lat * abs(dz)
                    if 0 <= a_ < B.shape[0] and 0 <= b_ < B.shape[1] and not B[a_, b_]:
                        col = (niveau[:, 0, 0] >= 1) & (niveau[:, 0, 0] < e["p"][1] - y0) & (kk[:, a_, b_] == lire.C_BATI) & ~route[ww[:, a_, b_]]
                        garde[col, a_, b_] = True
        # rien en l'air : seul reste ce qui tient au bloc couvert
        l3, n3 = nd.label(garde, structure=np.ones((3, 3, 3)))
        tient = np.zeros(n3 + 1, bool)
        tient[np.unique(l3[(niveau <= 2) & B[None] & garde])] = True
        tient[0] = False
        garde &= tient[l3]
        v[garde] = ww[garde] + 1
        air = dans & ~garde & (niveau >= 1)                            # le dedans, air compris
        v[air] = 1                                                     # palette 0 = air
        zz, xx = np.nonzero((v > 0).any(0))
        yv = np.nonzero((v > 1).any((1, 2)))[0]
        if not len(zz) or not len(yv):
            refus["vide"] += 1
            continue
        za, zb, xa, xb = int(zz.min()), int(zz.max()) + 1, int(xx.min()), int(xx.max()) + 1
        cave = max(0, cave - int(yv.min()))
        v = v[int(yv.min()):int(yv.max()) + 1, za:zb, xa:xb]
        for e in ent:
            e["p"] = [e["p"][0] - xa, e["p"][1] - y0, e["p"][2] - za]
        u, inv = np.unique(v, return_inverse=True)
        pal = ["" if q == 0 else noms[q - 1] for q in u]
        inv = inv.reshape(v.shape).astype(np.uint16)
        # planchers : niveaux où l'on tient debout sur une bonne part du bâtiment (au moins 3 blocs entre deux)
        deb = (v[1:-1] == 1) & (v[2:] == 1) & (v[:-2] > 1) if v.shape[0] > 2 else np.zeros((0,) + v.shape[1:], bool)
        nd_ = deb.sum((1, 2)) if len(deb) else np.zeros(0, int)
        planchers = []
        for y in np.argsort(-nd_):
            if nd_[y] >= max(8, 0.3 * int(couvert.sum())) and all(abs(int(y) - q) >= 3 for q in planchers):
                planchers.append(int(y))
        # ce que l'on sait de lui
        cnt = Counter()
        for q, t in zip(u.tolist(), np.bincount(inv.ravel(), minlength=len(u)).tolist()):
            if q > 1:
                cnt[nb[q - 1]] += t
        loot = [(n_[13:], t) for n_, t in cnt.items() if n_.startswith("heraliz_loot:") and not n_.endswith(":partie")]
        gx, gz = x0 + c[1].start + xa, z0 + c[0].start + za
        sols = Counter(nb[w[np.clip(bs - bas, 0, H - 1), np.arange(B.shape[0])[:, None], np.arange(B.shape[1])[None, :]][tour]].tolist())
        toit = _toit(v, cave, nb, u)
        f = {"id": "ancien_%s_%s" % (("m%d" % -(gx + (xb - xa) // 2)) if gx + (xb - xa) // 2 < 0 else gx + (xb - xa) // 2, ("m%d" % -(gz + (zb - za) // 2)) if gz + (zb - za) // 2 < 0 else gz + (zb - za) // 2),
             "lieu": lieu, "x": int(gx), "y": int(y0), "z": int(gz), "l": int(xb - xa), "p": int(zb - za), "h": int(v.shape[0] - cave), "cave": int(cave),
             "aire": aire, "couvert": int(couvert.sum()), "entrees": [{k_: e[k_] for k_ in ("p", "face", "rue")} for e in ent[:6]], "ouvert": ouverte,
             "portes": sorted({nb[w[e["p"][1] + y0 - bas, e["p"][2] + za, e["p"][0] + xa]] for e in ent if not ouverte}),
             "loot": sorted(loot), "blocs": cnt.most_common(40), "autour": sols.most_common(3), "etages": max(1, len(planchers)), **toit,
             "grilles": int(sum(t for n_, t in cnt.items() if "iron_bars" in n_ or "barreau" in n_ or "grillage" in n_)),
             "feuilles": int(sum(t for n_, t in cnt.items() if n_.endswith("_leaves")))}
        cle = (tuple(sorted((f["l"], f["p"]))), f["h"], f["cave"], aire, tuple(sorted(cnt.items())))
        if cle in vus:
            vus[cle]["copies"] += 1
            continue
        f["copies"] = 1
        vus[cle] = f
        out.append((f, inv, pal))
    return out, refus


def extraire(lieux=None):
    DOSSIER.mkdir(parents=True, exist_ok=True)
    for lieu in lieux or list(BOITES):
        l, refus = decouper(lieu)
        fiches = []
        t = {}
        for i, (f, v, pal) in enumerate(l):
            f = dict(f, n=i)
            fiches.append(f)
            t["v%d" % i], t["p%d" % i] = v, np.array(pal)
        np.savez_compressed(DOSSIER / (lieu + ".npz"), **t)
        (DOSSIER / (lieu + ".json")).write_text(json.dumps({"version": VERSION, "boite": BOITES[lieu]["boite"], "fiches": fiches, "refus": dict(refus)}, ensure_ascii=False))
        print("%-16s %4d bâtiments ; laissés : %s" % (lieu, len(l), ", ".join("%d %s" % (n, r) for r, n in refus.most_common()) or "aucun"), flush=True)


_FICHES = None


def fiches():
    """{identifiant: fiche} de tous les bâtiments du catalogue (découpe faite si elle manque ou date d'une autre version). Le même modèle reposé dans un autre
    lieu de l'ancienne carte n'est gardé qu'une fois (« copies » : le nombre de fois où il y était)."""
    global _FICHES
    if _FICHES is None:
        import classer
        tous, groupes = [], {}
        for lieu in BOITES:
            f = DOSSIER / (lieu + ".json")
            d = json.loads(f.read_text()) if f.exists() else None
            if d is None or d.get("version") != VERSION or d.get("boite") != BOITES[lieu]["boite"]:
                extraire([lieu])
                d = json.loads(f.read_text())
            for q in d["fiches"]:
                gros = [b for b, _ in q["blocs"] if not b.startswith("heraliz_loot:")][:4]      # même taille, mêmes quatre matières principales : le même modèle
                groupes.setdefault((tuple(sorted((q["l"], q["p"]))), q["h"], tuple(sorted(gros))), []).append(q)
        _FICHES = {}
        for g in groupes.values():
            par = Counter()
            for q in g:
                par[classer.milieu(q)] += q["copies"]
            ordre = sorted(par, key=lambda m: (-par[m], m != "ville", m != "village", m))
            q = next(x for x in g if classer.milieu(x) == ordre[0])     # la fiche gardée : celle du milieu où le modèle était le plus posé
            q["copies"] = sum(par.values())
            q["pente"] = round(sum(n for b, n in q["blocs"] if b.endswith(("_stairs", "_escalier"))) / max(1, q["aire"]), 2)      # toit en pente : beaucoup d'escaliers
            q["milieu"], q["milieux"] = ordre[0], ordre
            q["genre"] = classer.genre(q)
            _FICHES[q["id"]] = q
        ecarter()
    return _FICHES


ECARTES = {}                                                            # {identifiant: raison} des modèles sortis du catalogue par ecarter()
SANS_TOIT_MAX = 36                                                      # cases d'étage à ciel ouvert : au-delà, le modèle sort (vu du ciel à Valmont le 29/12)
CLOS_MIN = 0.5                                                          # sans porte : au moins la moitié du pourtour du couvert doit être un mur


def _clos(ident):
    """Part du pourtour de la plus grande salle couverte fermée par un mur (0 : un préau, un pan de mur ; 1 : une pièce close), et sa surface."""
    v, pal = blocs(ident)
    nb = [p.split("[")[0] for p in pal]
    passe = ((v == 0) | np.array([p == "minecraft:air" or bool(PORTES.search(p)) or bool(MENUS.search(p)) for p in nb])[v])
    cave = _FICHES[ident]["cave"]
    mieux = (0, 0.0)
    for y in range(max(1, cave), min(v.shape[0] - 2, cave + 7)):
        sol = ~passe[y - 1] | ((v[y - 1] == 0) & (y - 1 <= cave))          # un plancher, ou le terrain sous le bâtiment
        cv = passe[y] & (v[y] != 0) & passe[y + 1] & sol & (~passe[y + 2:]).any(0)
        n = int(cv.sum())
        if n <= mieux[0]:
            continue
        mur = ouv = 0
        for dz, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            bord = cv & ~_decale(cv, dz, dx, False)
            plein = _decale(~passe[y] | ~passe[y + 1], dz, dx, False)
            mur += int((bord & plein).sum())
            ouv += int((bord & ~plein).sum())
        mieux = (n, round(mur / max(1, mur + ouv), 2))
    return mieux


def _sans_toit(ident):
    """Cases d'un étage (3 blocs au moins au-dessus du sol) à ciel ouvert entre des murs plus hauts : un toit qui manque, pas une cour (une cour est au sol)."""
    v, pal = blocs(ident)
    plein = (v > 0) & ~np.array([p in ("", "minecraft:air") or p.split("[")[0].endswith("_leaves") for p in pal])[v]
    plein = plein[_FICHES[ident]["cave"]:]
    H = plein.shape[0]
    haut = np.where(plein.any(0), H - 1 - plein[::-1].argmax(0), -1)
    creux = np.zeros(haut.shape, bool)
    for L in range(6, int(haut.max()) + 1):
        creux |= nd.binary_fill_holes(haut >= L) & (haut <= L - 3) & (haut >= 3)
    return int(creux.sum())


def _decale(a, dz, dx, bord):
    b = np.full(a.shape, bord, bool)
    b[max(0, -dz):a.shape[0] - max(0, dz), max(0, -dx):a.shape[1] - max(0, dx)] = a[max(0, dz):a.shape[0] - max(0, -dz), max(0, dx):a.shape[1] - max(0, -dx)]
    return b


def ecarter():
    """Sort du catalogue (revue du 29/12) : les modèles de `ecartes.json` (jugés un par un sur les photos du vrai jeu, avec leur raison), les jumeaux (le même
    bâtiment découpé deux fois sous deux noms : un seul reste), et, d'office, tout modèle sans porte dont le couvert n'est pas fermé par des murs sur la
    moitié de son pourtour (« ni porte ni pièce close » : un pan de mur, des miettes, un préau)."""
    d = json.loads((ICI / "ecartes.json").read_text())
    ECARTES.clear()
    for i, r in d["retires"].items():
        ECARTES[i] = r
    for i, garde in d["jumeaux"].items():
        ECARTES[i] = "jumeau de " + garde
    f = DOSSIER / "clos.json"
    c = json.loads(f.read_text()) if f.exists() else {}
    if c.get("version") != VERSION or set(c.get("clos", ())) != set(_FICHES) or any(len(q) != 3 for q in c["clos"].values()):
        c = {"version": VERSION, "clos": {i: list(_clos(i)) + [_sans_toit(i)] for i in _FICHES}}
        f.write_text(json.dumps(c))
    for i, (n, part, ciel) in c["clos"].items():
        _FICHES[i]["clos"], _FICHES[i]["sans_toit"] = part, ciel
        if _FICHES[i]["ouvert"] and part < CLOS_MIN and i not in ECARTES:
            ECARTES[i] = "ni porte ni pièce close (%d %% du pourtour fermé)" % round(part * 100)
        elif ciel >= SANS_TOIT_MAX and i not in ECARTES:
            ECARTES[i] = "toit manquant au-dessus d'un étage (%d cases à ciel ouvert)" % ciel
    for i in ECARTES:
        _FICHES.pop(i, None)
    # familles : deux découpes du même bâtiment (mêmes dimensions à deux blocs près, mêmes matières) comptent pour un seul modèle quand on évite les répétitions
    ids = sorted(_FICHES)
    cle = {i: (sorted((_FICHES[i]["l"], _FICHES[i]["p"])), _FICHES[i]["h"], dict(_FICHES[i]["blocs"])) for i in ids}
    norme = {i: sum(v * v for v in cle[i][2].values()) ** .5 for i in ids}
    for i in ids:
        _FICHES[i]["famille"] = i
    for k, a in enumerate(ids):
        (la, pa), ha, da = cle[a]
        for b in ids[k + 1:]:
            (lb, pb), hb, db = cle[b]
            if abs(la - lb) <= 2 and abs(pa - pb) <= 2 and abs(ha - hb) <= 2 and _FICHES[b]["famille"] == b:
                if sum(v * db.get(n, 0) for n, v in da.items()) >= 0.97 * norme[a] * norme[b]:
                    _FICHES[b]["famille"] = _FICHES[a]["famille"]


def famille(nom):
    """Le modèle dont celui-ci est une copie (lui-même le plus souvent) : pour ne jamais poser deux jumeaux côte à côte."""
    f = fiches().get(nom)
    return f["famille"] if f else nom


_NPZ = {}


def blocs(ident):
    """(numéros [h + cave, p, l], palette) d'un bâtiment, dans son sens d'origine ; 0 : rien, palette « minecraft:air » : le vide du dedans."""
    f = fiches()[ident]
    if f["lieu"] not in _NPZ:
        if len(_NPZ) > 3:
            _NPZ.pop(next(iter(_NPZ)))
        _NPZ[f["lieu"]] = np.load(DOSSIER / (f["lieu"] + ".npz"))
    z = _NPZ[f["lieu"]]
    return z["v%d" % f["n"]], [str(q) for q in z["p%d" % f["n"]]]


def compter():
    F = fiches()
    g = Counter((f["genre"], f["milieu"]) for f in F.values())
    genres = sorted({a for a, _ in g}, key=lambda a: -sum(n for (x, _), n in g.items() if x == a))
    milieux = sorted({b for _, b in g}, key=lambda b: -sum(n for (_, x), n in g.items() if x == b))
    print("%-12s" % "" + "".join("%11s" % m for m in milieux) + "%8s" % "total")
    for a in genres:
        print("%-12s" % a + "".join("%11s" % (g.get((a, m)) or "") for m in milieux) + "%8d" % sum(g.get((a, m), 0) for m in milieux))
    print("%-12s" % "total" + "".join("%11d" % sum(g.get((a, m), 0) for a in genres) for m in milieux) + "%8d" % len(F))
    refus = Counter()
    for lieu in BOITES:
        refus.update(json.loads((DOSSIER / (lieu + ".json")).read_text())["refus"])
    print("laissés hors du catalogue :", ", ".join("%d %s" % (n, r) for r, n in refus.most_common()))
    e = Counter("jumeau d'un autre modèle" if r.startswith("jumeau") else "ni porte ni pièce close" if r.startswith("ni porte") else "toit manquant au-dessus d'un étage" if r.startswith("toit manquant")
                else "jugé sur photo (ecartes.json)" for r in ECARTES.values())
    print("sortis ensuite (ecarter) :", ", ".join("%d %s" % (n, r) for r, n in e.most_common()))


if __name__ == "__main__":
    if sys.argv[1:2] == ["extraire"]:
        extraire(sys.argv[2:])
    elif sys.argv[1:2] == ["compter"]:
        compter()
    else:
        print(__doc__)
