"""Végétation de l'île : arbres et palmiers modelés, buissons, rochers, troncs couchés, roseaux, herbes, feuilles mortes au pied des arbres. Réglages : TRONCS, ROSEAUX (0 : aucun).

    planter(T, x0, z0, L, D) -> tableau [x, y, z, identifiant de blocs.py] pour ce rectangle (coordonnées du monde)
T : les tableaux de terrain.npz et T["occupe"] (0 libre, 1 à 5 voies, 8 autour d'un bâtiment, 9 bâtiment).
Même résultat quel que soit le découpage : les places sont tirées une fois pour toute l'île (disposer), les herbes de la position de chaque bloc.
    python vegetation.py : chiffres (arbres, feuilles par tronçon) sur le terrain seul."""
import math
import sys
from pathlib import Path

import numpy as np
from numba import njit
from scipy import ndimage as nd

ICI = Path(__file__).resolve().parent
for _p in (str(ICI.parent), str(ICI)):
    if _p not in sys.path: sys.path.insert(0, _p)
import arbres as AR  # noqa: E402
import blocs as B  # noqa: E402
import bosquets as BQ  # noqa: E402
import bruit as BR  # noqa: E402
import matieres as MA  # noqa: E402
import plan as PL  # noqa: E402

N, O = 4096, 2048
f32 = np.float32
PAYSAGE = (ICI / "paysage.py").exists()                               # icebergs, banquise, aiguilles de roche, arches
# part de l'espace laissée aux arbres isolés dans chaque lieu (le reste : 0,02) ; Vertigny est envahie par la végétation
LIEUX = {"vertigny": 0.30, "marbois": 0.10, "belcourt": 0.05, "aerodrome": 0.0, "arctique": 0.0, "silo": 0.03, "prison": 0.004, "base_sentinelle": 0.0, "gaz": 0.008, "radio": 0.05, "mirage": 0.004}
MELANGE = {1: [("chene", .60), ("hetre", .32), ("bouleau", .08)], 2: [("bouleau", .84), ("chene", .16)], 3: [("pin", .80), ("sapin", .12), ("bouleau", .08)], 4: [("sapin", .86), ("pin", .10), ("mort", .04)],
           5: [("chene", .30), ("hetre", .26), ("bouleau", .16), ("pin", .16), ("sapin", .12)], 6: [("mort", .60), ("brule", .40)], 7: [("palmier", 1.0)], 10: [("mort_desert", 1.0)],
           # arbres isolés des villes et des hameaux, là où les équipes n'ont rien prévu : fruitiers et arbres de rue ; au sud des cyprès ; à Mirage des palmiers ; tordus au bord des falaises
           11: [("pommier", .40), ("tilleul", .26), ("platane", .12), ("marronnier", .10), ("chene", .12)], 12: [("cypres", .42), ("platane", .22), ("tilleul", .14), ("pommier", .10), ("chene", .12)],
           13: [("palmier", .72), ("cypres", .28)], 14: [("tordu", 1.0)], 8: [("sapin_neige", .92), ("mort", .08)],
           9: [("saule", .62), ("bouleau", .20), ("chene", .18)]}


def lisse(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)  # noqa: E704


@njit(cache=True, inline="always")
def hasard(x, z, g):
    """0..1 tiré de la position (toujours le même)."""
    v = np.uint32(np.uint32(x + 40000) * np.uint32(374761393) + np.uint32(z + 40000) * np.uint32(668265263) + np.uint32(g) * np.uint32(2246822519))
    v = np.uint32((v ^ (v >> np.uint32(13))) * np.uint32(1274126177)); v = np.uint32((v ^ (v >> np.uint32(16))) * np.uint32(2654435761))
    return float(np.uint32(v ^ (v >> np.uint32(15)))) / 4294967296.0


@njit(cache=True)
def tirages(pas, g, n):
    a = np.empty((n, n), np.float32)
    for i in range(n):
        for j in range(n): a[i, j] = hasard(j, i, g)
    return a


# ------------------------------------------------------------------------------------------------ formes
_F = None
# mes familles -> espèces de batiments/_arbres3d.py (équipe des props), mélangées et rangées par hauteur : les petites en lisière et dans les trous, les grandes au cœur du bois.
# Pas ici : jeune_bouleau et arbuste_penche (faits pour les bâtiments), geant (figuier de Vertigny, posé par son équipe).
MODELES = {"chene": ("chene",), "hetre": ("hetre",), "bouleau": ("bouleau",), "pin": ("pin",), "sapin": ("epicea",), "sapin_neige": ("epicea_neige",), "saule": ("saule",), "palmier": ("palmier",),
           "mort": ("arbre_mort",), "brule": ("arbre_mort",), "mort_desert": ("arbre_mort",), "pommier": ("pommier",), "tilleul": ("tilleul",), "platane": ("platane",), "marronnier": ("marronnier",), "cypres": ("cypres",),
           "tordu": ("jeune_tordu",), "buisson_vert": ("buisson", "arbuste"), "buisson_clair": ("buisson", "arbuste"), "buisson_fleuri": ("buisson", "arbuste"), "buisson_sombre": ("buisson",), "buisson_bouleau": ("buisson", "arbuste"),
           # pierres et berges : posées entières (_entiers), jamais coupées ; tant qu'elles ne sont pas dans le mod : les rochers en blocs d'arbres.py, et pas de roseaux
           "buisson_neige": ("arbuste_neige",), "rocher_gris": ("rocher",), "rocher_moussu": ("rocher",), "rocher_sable": ("rocher_sable",), "rocher_neige": ("rocher_neige",), "tronc_feuillu": ("tronc_couche",), "tronc_resineux": ("tronc_couche",),
           "roseau": ("roseau",), "roseau_eau": ("roseau",)}
FOURRES = ("noisetier", "ronce", "houx", "jeune_sapin", "fougere", "haie", "jeune_sapin_neige", "fourre_neige", "fourre_sec")              # sous-bois (sous_bois.py) : une famille « fourre_… » par espèce, lue dans donnees/fourres.json
INERTES = ("rocher", "roseau", "tronc_couche", "arbuste_neige") + tuple(FOURRES)          # modèles qui ne sont pas des arbres : jamais dans la liste de la récolte


def _livre(nom, bloc=None):
    """Ce modèle est-il déjà dans les ressources du mod ? Une espèce annoncée mais pas encore dans le dépôt n'est pas posée : le jeu ne la connaîtrait pas."""
    for r in (ICI.parents[2] / "modules/monde/src/client/resources/assets/heraliz_decors/blockstates", Path("modules/monde/src/client/resources/assets/heraliz_decors/blockstates")):
        if r.is_dir(): return (r / ((bloc or "arbre_%s" % nom) + ".json")).exists()
    return True


def _module(nom):
    """batiments/<nom>.py s'il existe et se charge, sinon None."""
    import importlib.util
    f = ICI.parent / "batiments" / (nom + ".py")
    if str(f.parent) not in sys.path: sys.path.append(str(f.parent))        # _palmiers.py et _arbres3d.py s'importent l'un l'autre
    if not f.exists(): return None
    try:
        m = importlib.util.spec_from_file_location("ile_" + nom, f); q = importlib.util.module_from_spec(m); m.loader.exec_module(q); return q
    except Exception as e:  # noqa: BLE001
        print("[végétation] %s ne se charge pas : %s" % (nom, e)); return None


def _tableau(l, tronc):
    """[(dx, dy, dz, état)] -> [dx, dy, dz, identifiant, rang] : rang 2 pour les cases du tronc (posées en dernier, jamais écrasées), 1 pour le feuillage."""
    return np.array([(a, b, c, B.ID(e), 2 if (a, b, c) in tronc else 1) for a, b, c, e in l], np.int32)


def modeles():
    """Arbres modelés en 3D : {famille: [(rayon de couronne, faces, [tableau pour chaque quart de tour])]}, du plus petit au plus grand."""
    o = {}; q = _module("_arbres3d")
    if q is None: return o
    f = ICI.parent / "donnees/fourres.json"                              # fourrés du sous-bois (équipe des arbres, 26/12) : cases vers le nord, tournées comme celles des arbres
    for d in __import__("json").loads(f.read_text()) if f.exists() else ():
        if not _livre(d["nom"]): continue
        B.DEFS.setdefault("heraliz_decors:arbre_" + d["nom"], {"p": {"facing": ["north", "east", "south", "west"], "case": [str(i) for i in range(len(d["cases"]))]}, "lum": 0, "plein": False, "opaque": False, "dur": False, "be": False})      # on les traverse
        tour = lambda x, z, r: ((x, z), (-z, x), (-x, -z), (z, -x))[r]  # noqa: E731
        v = [_tableau([(tour(x, z, r)[0], y, tour(x, z, r)[1], "d:arbre_%s[facing=%s,case=%d]" % (d["nom"], ("north", "east", "south", "west")[r], k)) for k, (x, y, z) in enumerate(d["cases"])], ()) for r in range(4)]
        o.setdefault("fourre_" + d["espece"], []).append((float(d["couronne"]), int(d["faces"][0]), v))
    for nom, especes in MODELES.items():
        l = [(esp, k, d) for esp in especes for k, d in enumerate(q.FICHES.get(esp, ())) if _livre(d["nom"])]
        if especes == ("arbre_mort",):                                    # trois familles : brûlés, blanchis du désert, les autres
            sorte = lambda d: "brule" if d.get("brule") else "mort_desert" if d["nom"] in ("mort_6", "mort_10") else "mort"  # noqa: E731
            l = [t for t in l if sorte(t[2]) == nom]
        if nom.startswith("roseau"): l = [t for t in l if bool(t[2].get("eau")) == (nom == "roseau_eau")]      # les pieds dans l'eau, ou sur la berge
        if nom.startswith("tronc_"): l = [t for t in l if (t[2]["nom"] == "tronc_couche_3") == (nom == "tronc_resineux")]
        v = []
        for esp, k, d in sorted(l, key=lambda t: t[2]["hauteur"]):
            try:
                fa = d.get("faces", 0); c = [tuple(b_) for b_ in d["cases"][:d["troncs"]]] if d.get("troncs") else d.get("tronc_blocs") or [(0, 0, 0)]
                v.append((float(d["couronne"]), int(fa[0] if isinstance(fa, (list, tuple)) else fa), [_tableau(q.blocs(esp, k, r), {_quart(*b_, r) for b_ in c}) for r in range(4)]))
            except Exception as e:  # noqa: BLE001
                print("[végétation] arbre 3D %s %d : %s : %s" % (esp, k, type(e).__name__, e))
        if v: o[nom] = v
    f = ICI.parent / "donnees/palmiers.json"
    if "palmier" not in o and f.exists():                                 # en attendant les palmiers à couper : les 48 premiers palmiers, dont les blocs sont déjà dans le jeu
        import json
        _module("_palmiers")                                              # déclare les états de ces blocs
        o["palmier"] = [(None, d["faces"], [_tableau([tuple(b_) for b_ in d["blocs"]], {tuple(b_[:3]) for b_ in d["blocs"] if "stipe" in b_[3]})]) for d in sorted(json.loads(f.read_text()), key=lambda d: d["hauteur"])]
    return o


def tronc_couche():
    """Le tronc couché modelé (d:tronc_couche, 6 x 2 x 2 cases) dans ses quatre directions : [tableau]. Rien s'il n'est pas dans les ressources du mod."""
    if not _livre("", "tronc_couche"): return []
    from volume import cellule
    return [_tableau([(*cellule((i, j, -k), f), "d:tronc_couche[facing=%s,case=%d]" % (f, i + 6 * (k + 2 * j))) for j in range(2) for k in range(2) for i in range(6)], ()) for f in ("south", "west", "north", "east")]


def _quart(x, y, z, r):
    for _ in range(r % 4): x, z = -z, x
    return x, y, z


def formes():
    """Toutes les formes bout à bout : blocs, début et fin de chacune, rayon, hauteur, rayon du bas (à moins de 4 blocs du sol), indices par famille ; tour : la forme se
    tourne et se retourne (arbres en blocs) ; quarts : nombre de versions tournées qui se suivent (modèles 3D, dont les états portent la direction)."""
    global _F
    if _F is None:
        f = AR.tout(); d3 = modeles(); L, deb, ray, bas, haut, idx, quarts, tour, face = [], [0], [], [], [], {}, [], [], []
        def ajouter(a, r, nq, t, fa):
            L.append(a); deb.append(deb[-1] + len(a)); d = np.hypot(a[:, 0], a[:, 2]); ray.append(max(r or d.max(), 0.5)); haut.append(a[:, 1].max() + 1); q = (a[:, 1] < 4) & (a[:, 4] < 2); bas.append(d[q].max() if q.any() else 0.0); quarts.append(nq); tour.append(t); face.append(fa)
        for k in list(dict.fromkeys(list(f) + list(d3))):
            idx[k] = []
            if k in d3:
                for r, fa, v in d3[k]:
                    idx[k].append(len(ray))
                    for a in v: ajouter(a, r, len(v), 0, fa)
            else:
                for a in f[k]: idx[k].append(len(ray)); ajouter(a, None, 1, 1, 0)
        idx["tronc"] = []
        for a in tronc_couche(): idx["tronc"].append(len(ray)); ajouter(a, None, 1, 0, 170)
        premier = np.zeros(len(ray), np.int32)
        for l in idx.values():
            for i in l: premier[i:i + quarts[i]] = np.arange(quarts[i]) + l[0]
        _F = dict(deb_famille=premier, b=np.concatenate(L).astype(np.int32), deb=np.array(deb, np.int64), ray=np.array(ray, f32), bas=np.array(bas, f32), haut=np.array(haut, f32), idx=idx, quarts=np.array(quarts, np.int32), tour=np.array(tour, np.int32),
                  faces=np.array(face, np.int32), modeles=sorted(d3))
    return _F


# ------------------------------------------------------------------------------------------------ places
@njit(cache=True)
def _glouton(ordre, x, z, r, tete, suite, cote):
    """Du plus prioritaire au moins prioritaire : on garde un arbre s'il ne serre aucun arbre déjà gardé (écart : moyenne des deux espaces, 4 au moins)."""
    garde = np.zeros(len(x), np.uint8)
    for k in ordre:
        a, b = z[k] // 16, x[k] // 16; ok = True
        for i in range(max(0, a - 1), min(cote, a + 2)):
            for j in range(max(0, b - 1), min(cote, b + 2)):
                q = tete[i, j]
                while q >= 0:
                    d = (x[k] - x[q]) ** 2 + (z[k] - z[q]) ** 2; e = max(4.0, 0.5 * (r[k] + r[q]))
                    if d < e * e: ok = False; break
                    q = suite[q]
                if not ok: break
            if not ok: break
        if ok: garde[k] = 1; suite[k] = tete[a, b]; tete[a, b] = k
    return garde


def _choisir(es, u, taille, F):
    """Indice de forme pour chaque plant : essence -> famille (tirage u) -> taille 0..1."""
    out = np.full(len(es), -1, np.int32)
    for e, l in MELANGE.items():
        c = 0.0
        for nom, p in l:
            m = (es == e) & (u >= c) & (u < c + p + 1e-6); c += p
            if nom not in F["modeles"]: continue                          # pas encore modelé : pas d'arbre du tout, plus jamais d'arbre en blocs
            q = np.array(F["idx"][nom]); out[m] = q[np.clip((taille[m] * len(q)).astype(int), 0, len(q) - 1)]
    return out


def _tourner(P, u, F):
    """Rotation tirée au hasard : version tournée d'un modèle 3D, ou quart de tour et miroir d'un arbre en blocs."""
    q = (u * 8).astype(np.int32); f = P[:, 2]; P[:, 3] = np.where(F["tour"][f] > 0, q, 0); P[:, 2] = f + np.where(F["tour"][f] > 0, 0, q % F["quarts"][f]); return P


def _candidats(T, F, C, passe):
    """Un arbre possible par case de 4 blocs. Passage 0 : tous les arbres ; 1 à 5, au cœur des forêts seulement : des moyens puis des jeunes dans les trous (forêt serrée) ;
    les lisières et les clairières restent dégagées pour les bases."""
    M = 1024; h, n8, eau, oc, mat, es, fo = (T[k] for k in ("h", "n", "eau", "occupe", "mat", "essence", "foret")); s = 1000 * passe
    z0, x0 = np.mgrid[0:M, 0:M].astype(np.int32) * 4
    x, z = x0 + (tirages(4, s + 1, M) * 4).astype(np.int32), z0 + (tirages(4, s + 2, M) * 4).astype(np.int32)
    d = fo[z, x] / f32(255); e = es[z, x].copy(); m = mat[z, x]; bio = T["bio"][z, x]; u1, u2, u3, u4 = (tirages(4, s + k, M) for k in (3, 4, 5, 6)); de = C["deau"][z, x]
    vert = np.isin(m, VERT); alt = h[z, x] - 62
    # probabilité d'un arbre
    p = lisse(0.08, 0.50, d) + 0.02 * (d > 0.02)
    p = np.maximum(p, np.where(vert & (C["bos"] > 0.21), 0.42 * lisse(0.21, 0.32, C["bos"]), np.where(vert, 0.010, 0)))
    rive = lisse(9, 3, de) * (alt < 45); p = np.maximum(p, np.where(vert, 0.16 * rive * lisse(-0.05, 0.15, C["saules"]), 0))      # saules et aulnes le long de l'eau
    des = (np.isin(m, (MA.SABLE, MA.SABLE_TASSE)) & np.isin(bio, (8, 9))) | ((bio == 9) & (de < 20)); p = np.where(des, np.maximum(0.30 * lisse(16, 5, de) * lisse(-0.10, 0.10, C["palmes"]), 0.0006), p)
    sec = des & (de > 24); p = np.where(sec, 0.0022, p)                   # désert loin de l'eau : quelques arbres morts blanchis
    pla = (bio == 2) & (m == MA.SABLE) & (C["chaud"] > 0.03); p = np.where(pla, 0.075 * lisse(-0.05, 0.15, C["plage"]), p); des = des | pla          # plages chaudes, près du désert
    mo = (m == MA.HERBE_MORTE) | ((bio == 14) & (m == MA.TERRE)); p = np.where(mo, np.maximum(0.55 * lisse(0.04, 0.30, C["morts"]), 0.015), p)
    # neige : sapins enneigés partout où le sol est enneigé (Arctique, Belcourt, sommets) ; bord fondu : quelques-uns du côté vert, quelques arbres sans neige du côté blanc
    ne = m == MA.NEIGE; nf = C["neige"]; p = np.where(ne, 0.62 * lisse(0.02, 0.20, C["bois_neige"]) * lisse(48, 30, alt), p)
    bq = C["bosquets"][z, x] * (passe == 0)                               # bosquets semés dans les étendues nues (terrain/bosquets.py, 29/12) : quelques arbres de l'essence du pays
    sec = sec & ~((bq > 0.05) & (u4 < 0.4))                                # au désert, loin de l'eau : des palmiers parmi les arbres morts
    e = np.where(des, np.where(sec & ~pla, 10, 7), np.where(mo, 6, np.where(ne, np.where(nf + 0.7 * u4 > 0.55, 8, 4), e)))
    e = np.where((e == 0) | ((d < 0.10) & (rive < 0.4) & vert), np.where((nf > 0.06) | (alt > 42), 4, np.where(alt > 30, 3, np.where(C["bouleaux"] > 0.12, 2, 1))), e); e = np.where((rive > 0.35) & vert & (d < 0.4) & (u4 < 0.8), 9, e)
    e = np.where(vert & (nf > 0.08) & (u4 < 1.6 * nf), 8, e)
    for q in PL.ZONES:
        w = lisse(q["r"] + 26, q["r"] - 16, np.hypot(x - O - q["x"], z - O - q["z"])); p = p * (1 - w) + (LIEUX.get(q["id"], 0.022) if passe == 0 else 0) * w * (vert | mo | des | ne)
        if q["id"] in RUE and RUE_LA(F): e = np.where((w > 0.5) & (vert | (des & (RUE[q["id"]] == 13))), RUE[q["id"]], e)
    for q in PL.HAMEAUX:
        w = lisse(q["r"] + 10, q["r"] * 0.55, np.hypot(x - O - q["x"], z - O - q["z"])); p = p * (1 - w) + (0.05 if passe == 0 else 0) * w * vert
        if RUE_LA(F): e = np.where((w > 0.5) & vert, 11, e)
    p = np.maximum(p, 0.55 * bq)                                           # après les lieux : un bosquet semé au large de la piste de l'aérodrome pousse aussi
    if passe == 0 and "tordu" in F["modeles"]: k = vert & C["paroi"][z, x] & (u4 < 0.30); p = np.where(k, np.maximum(p, 0.30), p); e = np.where(k, 14, e)
    rv = RIVES * lisse(32, 13, C["deau2"][z, x])                          # le long des rivières et des lacs : moins d'arbres, plus espacés (l'eau et les roseaux coûtent déjà cher à dessiner)
    if passe: p = p * (1 - rv) * ((d > (0.30 if passe < 3 else 0.55)) | (ne & (p > (0.3 if passe < 3 else 0.5))))
    # taille : grands arbres au cœur des bois, petits en lisière ; quelques vieux chênes isolés
    ta = 0.12 + 0.50 * lisse(0.15, 0.95, d) + 0.66 * (u2 - 0.35); ta = np.where(d < 0.10, 0.10 + 0.85 * u2 ** 0.8, ta); ta = np.clip(ta - 0.35 * lisse(26, 52, alt), 0, 0.999) * TAILLES[passe]
    fm = _choisir(e.ravel(), u3.ravel(), ta.ravel(), F).reshape(M, M); ray, bas = F["ray"][fm], F["bas"][fm]
    ok = (fm >= 0) & (u1 < p) & (eau[z, x] < -90) & (oc[z, x] == 0) & (C["g"][z, x] < 0.95) & (h[z, x] >= 62) & (de > 2.5) & (C["dbat"][z, x] > ray * 0.92 + 0.5) & (C["dvoie"][z, x] > np.maximum(2.6, bas + 1.2)) & ~np.isin(m, NU)
    ok &= (x > 24) & (z > 24) & (x < N - 24) & (z < N - 24)
    r = 1.5 * np.where(np.isin(fm[ok], F["idx"].get("palmier", [-9])), np.minimum(F["ray"][fm[ok]], 3.9), F["ray"][fm[ok]])                                          # écart entre deux troncs : 0,75 fois la somme des rayons de couronne (les cimes se lisent)
    if passe == 0: r = r * (1 + 0.45 * (1 - lisse(0.05, 0.45, d[ok])))
    r = r * (1 + 0.6 * rv[ok]) * np.where(np.isin(fm[ok], BOULEAUX(F)), BOULEAU, 1.0)
    return x[ok], z[ok], fm[ok], r.astype(np.float64), len(TAILLES) - passe + 0.55 * ta[ok] + 0.45 * u4[ok], tirages(4, s + 7, M)[ok]


RIVES, BOULEAU = 0.85, 1.07                                             # force de l'éclaircie au bord de l'eau douce (0 : aucune) ; écart entre bouleaux, leur cime est devenue plus étroite
def BOULEAUX(F): return [i + q for i in F["idx"].get("bouleau", []) for q in range(4)]  # noqa: E302


RUE = {"clairval": 11, "valmont": 11, "port": 11, "tcherno": 12, "mirage": 13}      # essences des arbres isolés dans ces villes, dès que ces modèles sont livrés
def RUE_LA(F): return "tilleul" in F["modeles"]  # noqa: E302


TAILLES = (1.0, 0.62, 0.26, 0.16, 0.12, 0.10)                         # taille des arbres de chaque passage
VERT = (MA.HERBE, MA.HERBE_SECHE, MA.LITIERE, MA.MOUSSE)
NU = (MA.FALAISE, MA.GLACE, MA.GRES, MA.CORNICHE_HERBE, MA.CORNICHE_HERBE_BRUNE, MA.CORNICHE_NEIGE, MA.CORNICHE_NEIGE_BRUNE, MA.CORNICHE_SABLE)


@njit(cache=True)
def _peindre(M, x, z, r):
    """Marque les cases à moins de r de chaque point."""
    H, W = M.shape
    for k in range(len(x)):
        n = int(r[k]) + 1
        for a in range(max(0, z[k] - n), min(H, z[k] + n + 1)):
            for b in range(max(0, x[k] - n), min(W, x[k] + n + 1)):
                if (a - z[k]) ** 2 + (b - x[k]) ** 2 <= r[k] * r[k]: M[a, b] = 1


def _entiers(T, F, bas, x, z, forme, loin, ecart=1, replis=()):
    """Grands objets posés entiers ou pas du tout (une case manquante ferait un trou) : pied au plus haut du sol de leur emprise, qui varie d'un bloc au plus. forme : version tournée voulue ;
    replis : pas à soustraire à cette version pour essayer plus petit. bas : places interdites, complété ; loin : voies, bâtiments et leurs abords. Renvoie (gardés, formes)."""
    h, eau = T["h"], T["eau"]; pris = np.zeros(len(x), bool); fin = forme.copy()
    for moins in (0, *replis):
        for f in np.unique(forme[~pris]):
            g = f - moins
            if g < F["deb_famille"][f]: continue
            m = np.flatnonzero((forme == f) & ~pris); a, b = x[m], z[m]; C = F["b"][F["deb"][g]:F["deb"][g + 1], :3]; bon = np.ones(len(m), bool); haut, creux = np.full(len(m), -99), np.full(len(m), 999)
            for dx, dy, dz in C:
                X, Z = a + dx, b + dz; bon &= (eau[Z, X] < -90) & ~loin[Z, X] & (bas[Z, X] == 0)
                if dy == 0: haut, creux = np.maximum(haut, h[Z, X]), np.minimum(creux, h[Z, X])
            bon &= haut - creux <= ecart
            for dx, dy, dz in C:
                if dy: bon &= h[b + dz, a + dx] < haut + 1 + dy
            for i in np.flatnonzero(bon):                             # un par un : deux voisins ne prennent jamais la même case
                X, Z = a[i] + C[:, 0], b[i] + C[:, 2]
                if bas[Z, X].any(): continue
                bas[Z, X] = 1; pris[m[i]] = True; fin[m[i]] = g
    return pris, fin


def disposer(T):
    """Places de toutes les plantes en volume. Gardé dans T["_plantes"] : (x, z, forme, rotation, sorte) et T["_pris"] (pieds : pas d'herbe dessus)."""
    if "_plantes" in T: return T["_plantes"]
    F = formes(); h, n8, eau, oc, mat, es, fo = (T[k] for k in ("h", "n", "eau", "occupe", "mat", "essence", "foret"))
    sec = eau < -90; S = h.astype(f32) + n8 / f32(8); g = np.maximum(np.abs(np.diff(S, axis=0, append=S[-1:])), np.abs(np.diff(S, axis=1, append=S[:, -1:]))); del S; g = nd.maximum_filter(g, 3)
    dbat = nd.distance_transform_edt(oc != 9).astype(f32) if (oc == 9).any() else np.full((N, N), 999, f32)
    dvoie = nd.distance_transform_edt((oc < 1) | (oc > 7)).astype(f32) if ((oc > 0) & (oc < 8)).any() else np.full((N, N), 999, f32)
    deau = nd.distance_transform_edt(sec).astype(f32); deau2 = nd.distance_transform_edt(eau <= PL.MER).astype(f32)
    ch = lambda l, gr, o=3: BR.champ(1024, 4.0, l, gr, o)  # noqa: E731
    C = dict(paroi=nd.maximum_filter(g, 9) > 3.0, g=g, dbat=dbat, dvoie=dvoie, deau=deau, deau2=deau2, bos=ch(95.0, 301), saules=ch(60.0, 302), palmes=ch(70.0, 303), morts=ch(110.0, 304), bois_neige=ch(150.0, 305, 4), bouleaux=ch(240.0, 306), plage=ch(80.0, 307), bosquets=BQ.champ(),
             chaud=nd.gaussian_filter((T["bio"][2::4, 2::4] == 8).astype(f32), 26), neige=nd.gaussian_filter((mat[2::4, 2::4] == MA.NEIGE).astype(f32), 3.5))
    X, Z, FM, r, pri, tir = (np.concatenate(q) for q in zip(*(_candidats(T, F, C, k) for k in range(len(TAILLES)))))
    gar = _glouton(np.argsort(-pri, kind="stable"), X, Z, r, np.full((256, 256), -1, np.int64), np.full(len(X), -1, np.int64), 256).astype(bool); k = int(gar.sum())
    P = [_tourner(np.stack([X[gar], Z[gar], FM[gar], np.zeros(k, np.int32), np.zeros(k, np.int32)], 1).astype(np.int32), tir[gar], F)]
    pris = np.zeros((N, N), np.uint8); pris[P[0][:, 1], P[0][:, 0]] = 1; pris = nd.maximum_filter(pris, 3)
    loin = nd.distance_transform_edt(pris == 0).astype(f32)

    # ---- buissons, rochers, souches, troncs couchés : une case de 5 blocs, un plant au plus
    M2 = 819; z0, x0 = np.mgrid[0:M2, 0:M2].astype(np.int32) * 5; x, z = x0 + (tirages(5, 11, M2) * 5).astype(np.int32), z0 + (tirages(5, 12, M2) * 5).astype(np.int32)
    ch = lambda l, gr, o=3: BR.champ(M2, 5.0, l, gr, o)  # noqa: E731
    u, v, w4 = tirages(5, 13, M2), tirages(5, 14, M2), tirages(5, 15, M2); d = fo[z, x] / f32(255); m = mat[z, x]; bio = T["bio"][z, x]; alt = h[z, x] - 62
    vert = np.isin(m, VERT); lis = np.exp(-((d - 0.22) / 0.16) ** 2)
    base = sec[z, x] & (oc[z, x] == 0) & (loin[z, x] > 1.6) & (h[z, x] >= 62) & (dbat[z, x] > 3.5) & (dvoie[z, x] > 2.4) & (x > 24) & (z > 24) & (x < N - 24) & (z < N - 24)
    fm = np.full((M2, M2), -1, np.int32); so = np.zeros((M2, M2), np.int32)
    def poser(cond, nom, t, sorte=1):
        q = np.array(F["idx"][nom]); k = np.clip((t * len(q)).astype(int), 0, len(q) - 1); c = cond & (fm < 0) & base; fm[c] = q[k][c]; so[c] = sorte
    tr = ch(70.0, 311); zone = np.zeros((M2, M2), bool)
    for q in PL.ZONES: zone |= np.hypot(x - O - q["x"], z - O - q["z"]) < q["r"]
    ve = PL.ZONE["vertigny"]; env = np.hypot(x - O - ve["x"], z - O - ve["z"]) < ve["r"] + 10
    pb = np.where(vert, 0.09 * d + 0.24 * lis * lisse(-0.1, 0.15, tr) + 0.02 * lisse(0.12, 0.25, tr) + 0.10 * lisse(8, 3, deau[z, x]), 0) * np.where(zone, 0.35, 1.0); pb = np.where(env & vert, 0.22, pb)
    plat = g[z, x] < 0.95; esp = es[z, x]
    c = (u < pb) & plat; con = np.isin(esp, (3, 4)); fl = ch(130.0, 312) > 0.17
    poser(c & con, "buisson_sombre", v); poser(c & (esp == 2), "buisson_bouleau", v); poser(c & fl, "buisson_fleuri", v); poser(c & (w4 < 0.5), "buisson_vert", v); poser(c, "buisson_clair", v)
    # rochers : au pied des parois, en montagne, sur les côtes rocheuses, quelques-uns dans les prés
    paroi = nd.maximum_filter(g, 13)[z, x] > 1.4; t = np.clip(v ** 1.7, 0, 0.999); q = u - 0.35
    pr = np.where(paroi, 0.085, 0.004) + 0.045 * lisse(0.70, 1.0, g[z, x]) * lisse(0.2, 0.5, d) + 0.02 * lisse(35, 60, alt) + 0.10 * BQ.champ()[z, x]; sab = np.isin(m, (MA.SABLE, MA.SABLE_TASSE, MA.GRES)) & np.isin(bio, (8, 9)); nei = m == MA.NEIGE
    if "rocher_gris" in F["modeles"]:                                 # rochers modelés : aussi en lisière, et par groupes sur les plages (grès) et les côtes de galets
        gr = lisse(-0.02, 0.18, ch(48.0, 313)); mer = nd.distance_transform_edt((eau != PL.MER) | (h >= PL.MER)).astype(f32)[z, x]; cote = lisse(22, 10, mer) * gr; pr = pr + np.where(vert, 0.010 * lis, 0) + np.where(m == MA.GALETS, 0.05 * cote, 0)
        plage = (m == MA.SABLE) & ~sab; pr = np.where(plage, 0.035 * cote, pr); sab = sab | plage
    pr = np.where(zone, pr * 0.25, pr); c = (q >= 0) & (q < pr) & (g[z, x] < 1.6)
    poser(c & sab, "rocher_sable", t, 2); poser(c & nei, "rocher_neige", t, 2); poser(c & ((d > 0.25) | (m == MA.MOUSSE)), "rocher_moussu", t, 2); poser(c & (m != MA.SABLE), "rocher_gris", t, 2)
    if "buisson_neige" in F["modeles"]: poser((u < 0.02) & nei & plat & (alt < 60), "buisson_neige", v)
    tour = tirages(5, 16, M2); bas = pris.copy(); _peindre(bas, P[0][:, 0].astype(np.int64), P[0][:, 1].astype(np.int64), (F["bas"][P[0][:, 2]] + 0.7).astype(np.float64)); roc = np.zeros((N, N), bool)      # bas : pieds et branches basses
    k = (fm >= 0) & (so == 2) & ("rocher_gris" in F["modeles"])
    if k.any():                                                       # rochers modelés, entiers ; plus petits là où le sol est trop en pente
        X, Z, G = x[k], z[k], fm[k] + (tour[k] * 4).astype(np.int32); av = bas.copy(); g, G = _entiers(T, F, bas, X, Z, G, nd.maximum_filter(oc, 5) > 0, 1, (4, 8, 12, 16, 20, 24)); P.append(np.stack([X[g], Z[g], G[g], X[g] * 0, X[g] * 0 + 4], 1).astype(np.int32)); fm[k] = -1; roc = bas > av
    k = (fm >= 0) & ~nd.maximum_filter(roc, 3)[z, x]; P.append(_tourner(np.stack([x[k], z[k], fm[k], so[k] * 0, so[k]], 1).astype(np.int32), tour[k], F))
    q = np.zeros((N, N), np.uint8); q[P[-1][:, 1], P[-1][:, 0]] = 1; q = nd.maximum_filter(q, 3); pris |= q; pris |= roc; bas |= q
    if "roseau" in F["modeles"]: P.append(_roseaux(T, F, pris, bas, np.concatenate(P)))
    P.append(_troncs(T, F, pris, bas))
    import sous_bois as SB                                            # bosquets de fourrés entre les arbres : plus de longue ligne de tir en forêt (26/12)
    ville = np.zeros((N, N), bool); zz, xx = np.ogrid[-O:O, -O:O]
    for q in PL.ZONES: ville |= (xx - q["x"]) ** 2 + (zz - q["z"]) ** 2 < q["r"] ** 2
    T["_ville"] = ville; g = np.maximum(np.abs(np.diff(h + n8 / f32(8), axis=0, append=h[-1:] + n8[-1:] / f32(8))), np.abs(np.diff(h + n8 / f32(8), axis=1, append=h[:, -1:] + n8[:, -1:] / f32(8)))).astype(f32)
    q = np.concatenate(P); pris[q[:, 1], q[:, 0]] = 1; T["_arbres"] = q[q[:, 4] == 0]
    f = SB.placer(T, F, pris, lambda l, gr: BR.champ(1024, 4.0, l, gr, 3), dvoie, dbat, deau, nd.maximum_filter(g, 3)); del T["_ville"], T["_arbres"]
    if len(f): P.append(f); pris[f[:, 1], f[:, 0]] = 1
    T["_plantes"], T["_pris"] = np.concatenate(P), pris
    return T["_plantes"]


TRONCS = 0.60                                                         # part des places plates du cœur des bois qui portent un tronc couché (0 : aucun)


PLAFOND = 1000                                                        # faces de près d'un tronçon de rive, roseaux compris : au-delà, pas de roseau de plus
ROSEAUX = 0.36                                                        # part des cases de rive qui portent des roseaux au cœur des touffes (0 : aucun)


def _roseaux(T, F, pris, bas, P):
    """Roseaux et quenouilles par touffes au bord des lacs et des rivières calmes : sur la berge, et les pieds dans l'eau là où elle fait un bloc de profondeur ; moins, ou aucun, là où le tronçon porte déjà
    beaucoup d'arbres et de rochers (P : les plantes déjà posées ; PLAFOND faces de près par tronçon en tout). Marque leur place dans pris."""
    vide = np.zeros((0, 5), np.int32); h, eau, oc, bio, mat = (T[k] for k in ("h", "eau", "occupe", "bio", "mat"))
    if ROSEAUX <= 0: return vide
    douce = (eau > PL.MER) & (eau < PL.MER + 45); n = np.where(douce, eau, -99); C = np.ones((3, 3)); haute = nd.maximum_filter(n, 3)
    berge = (eau < -90) & (haute > -90) & (h >= haute) & (h <= haute + 1) & (T["n"] <= 2) & np.isin(mat, VERT + (MA.SABLE, MA.GALETS, MA.GRAVIER, MA.BOUE))
    fond = douce & (eau - h == 1); rive = nd.binary_dilation(eau < -90, C, iterations=2)
    froid = np.isin(bio, (10, 11, 14)); z, x = np.nonzero((berge | (fond & rive)) & ~froid & (oc == 0) & (bas == 0) & (pris == 0)); k = (x > 24) & (z > 24) & (x < N - 24) & (z < N - 24); x, z = x[k], z[k]
    t = BR.champ(1024, 4.0, 52.0, 331, 3)[z // 4, x // 4]; u = np.array(_hasards(x, z, 61)); v = np.array(_hasards(x, z, 62)); g = u < ROSEAUX * lisse(-0.02, 0.14, t); x, z, v = x[g], z[g], v[g]; dans = eau[z, x] > -90
    l, e = (np.array(F["idx"].get(c, [])) for c in ("roseau", "roseau_eau"))
    if not len(l) or not len(e): return vide
    f = np.where(dans, e[(v * len(e)).astype(int) % len(e)], l[(v * len(l)).astype(int) % len(l)]); f = f + (v * 997 % 1 * 4).astype(int) % F["quarts"][f]; charge = np.zeros((N // 16, N // 16)); np.add.at(charge, (P[:, 1] >> 4, P[:, 0] >> 4), F["faces"][P[:, 2]]); t = (z >> 4) * (N // 16) + (x >> 4)
    o = np.lexsort((np.array(_hasards(x, z, 63)), t)); fa = F["faces"][f][o]; cu = np.cumsum(fa); d_ = np.flatnonzero(np.r_[True, np.diff(t[o]) > 0]); g = np.zeros(len(x), bool)
    g[o] = cu - np.repeat(cu[d_] - fa[d_], np.diff(np.r_[d_, len(x)])) <= PLAFOND - charge.ravel()[t[o]]; x, z, f, dans = x[g], z[g], f[g], dans[g]; pris[z, x] = 1; bas[z, x] = 1
    return np.stack([x, z, f, x * 0, np.where(dans, 6, 1)], 1).astype(np.int32)


@njit(cache=True)
def _hasards(x, z, g):
    o = np.empty(len(x), np.float64)
    for k in range(len(x)): o[k] = hasard(x[k], z[k], g)
    return o


def _troncs(T, F, pris, bas):
    """Quelques gros troncs couchés dans les bois : entiers, sur un sol plat à deux huitièmes près, jamais contre un arbre, une voie ou un bâtiment ; de feuillu, ou de résineux dans les bois de résineux.
    Marque leur place dans pris."""
    vide = np.zeros((0, 5), np.int32); sens = lambda n: [[i + r for r in range(4)] for i in F["idx"].get(n, [])]  # noqa: E731
    feuillus = ([F["idx"]["tronc"]] if F["idx"].get("tronc") else []) + sens("tronc_feuillu"); K = feuillus + sens("tronc_resineux")
    if not K or TRONCS <= 0: return vide
    M = 372; h, n8, eau, oc, mat, fo = (T[k] for k in ("h", "n", "eau", "occupe", "mat", "foret")); z, x = np.mgrid[0:M, 0:M].astype(np.int32) * 11
    x, z = x + (tirages(11, 21, M) * 11).astype(np.int32), z + (tirages(11, 22, M) * 11).astype(np.int32); u, v, w = tirages(11, 23, M), tirages(11, 24, M), tirages(11, 25, M)
    ok = (x > 24) & (z > 24) & (x < N - 24) & (z < N - 24); x, z, u, v, w = x[ok], z[ok], u[ok], v[ok], w[ok]
    ok = (u < TRONCS * lisse(0.30, 0.70, fo[z, x] / f32(255))) & np.isin(mat[z, x], VERT); x, z, u, v, w = x[ok], z[ok], u[ok], v[ok], w[ok]; forme, sorte = np.full(len(x), -1, np.int32), np.full(len(x), 4, np.int32)
    res = np.isin(T["essence"][z, x], (3, 4)); nf, nr = len(feuillus), len(K) - len(feuillus); quel = np.where(res & (nr > 0) | (nf == 0), nf + (w * max(nr, 1)).astype(int), (w * max(nf, 1)).astype(int))
    for m_, sens_ in enumerate(K):
        for q in range(4):                                            # la première direction qui tient, en partant d'une direction au hasard
            for i, f in enumerate(sens_):
                m = (forme < 0) & (quel == m_) & (((v * 4).astype(int) + q) % 4 == i)
                if not m.any(): continue
                a, b = x[m], z[m]; bon = np.ones(len(a), bool); creux, haut, plein = np.full(len(a), 9e9), np.full(len(a), -9e9), np.full(len(a), -99)
                for dx, dy, dz, *_ in F["b"][F["deb"][f]:F["deb"][f + 1]]:
                    if dy: continue
                    X, Z = a + dx, b + dz; s = h[Z, X] + n8[Z, X] / 8.0; creux, haut, plein = np.minimum(creux, s), np.maximum(haut, s), np.maximum(plein, h[Z, X]); bon &= (eau[Z, X] < -90) & (oc[Z, X] == 0) & (bas[Z, X] == 0) & (pris[Z, X] == 0) & np.isin(mat[Z, X], VERT)
                y = np.rint((creux + haut) / 2); bon &= (haut - y <= 0.26) & (y - creux <= 0.26) & (y >= plein) & (y <= plein + 1); i = np.flatnonzero(m)[bon]; forme[i] = f; sorte[i] = 4 + (y - plein)[bon]
    k = forme >= 0; x, z, u, forme, sorte = x[k], z[k], u[k], forme[k], sorte[k]
    g = _glouton(np.argsort(u, kind="stable"), x, z, np.full(len(x), 15.0), np.full((256, 256), -1, np.int64), np.full(len(x), -1, np.int64), 256).astype(bool); x, z, forme, sorte = x[g], z[g], forme[g], sorte[g]
    for f in np.unique(forme):
        for dx, dy, dz, *_ in F["b"][F["deb"][f]:F["deb"][f + 1]]: pris[z[forme == f] + dz, x[forme == f] + dx] = 1
    return np.stack([x, z, forme, x * 0, sorte], 1).astype(np.int32)


# ------------------------------------------------------------------------------------------------ blocs
@njit(cache=True)
def _blocs(P, fb, deb, h, n8, eau, oc, x0, z0, L, D, out, sable, ecrire):
    """Blocs des plantes dans le rectangle (x0, z0, L, D : indices du terrain). Deux passages : compter, puis écrire (x, y, z, id, rang)."""
    c = 0; H, W = h.shape
    for p in range(len(P)):
        px, pz, f, rot, sorte = P[p, 0], P[p, 1], P[p, 2], P[p, 3], P[p, 4]
        h0 = h[pz, px]
        if sorte == 1 and n8[pz, px] >= 5: h0 += 1                         # buisson : posé sur la couche si elle est haute, à sa place sinon
        if sorte == 4 or sorte == 5 or sorte == 2:                         # rocher ou tronc modelé, entier (4 ; 5 : posé un bloc plus haut, sur des couches presque pleines) ; 2 : rocher en blocs : posé au plus bas de son pied
            hb, hh = 999, -999
            for q in range(deb[f], deb[f + 1]):
                if fb[q, 1] > 0: continue
                a, b = fb[q, 0], fb[q, 2]
                if rot & 4: a = -a
                for _ in range(rot & 3): a, b = -b, a
                y = h[pz + b, px + a]
                hb, hh = min(hb, y), max(hh, y)
            if sorte >= 4:
                if hh - hb > 1: continue
                h0 = hh + sorte - 4
            else: h0 = max(hb, h0 - 2)
        for q in range(deb[f], deb[f + 1]):
            a, dy, b, i, rg = fb[q, 0], fb[q, 1], fb[q, 2], fb[q, 3], fb[q, 4]
            if rot & 4: a = -a
            for _ in range(rot & 3): a, b = -b, a
            X, Z = px + a, pz + b
            if X < x0 or Z < z0 or X >= x0 + L or Z >= z0 + D: continue
            s = h[Z, X]; w = eau[Z, X]; o = oc[Z, X]; y = h0 + 1 + dy; bas = y
            if sorte == 0 or sorte == 1:
                if rg <= 1:
                    top = s + (1 if n8[Z, X] > 0 else 0)
                    if y <= s or y <= w or (y <= top and n8[Z, X] > 4): continue
                    if o == 9 or (o == 8 and y < top + 4) or (o > 0 and o < 8 and y < top + 6): continue
                elif rg == 2:
                    if y <= s: continue
                    if dy == 0: bas = max(s + 1, y - 4)
                else:                                                     # racine : au ras de son propre sol
                    if abs(s - h0) > 1 or w > -90 or o != 0: continue
                    y = s + 1 + dy; bas = y
            elif sorte == 2:
                if y <= s or o != 0: continue
                if dy <= -1: bas = max(s + 1, y - 5)
                if rg == 0 and y <= w: continue
            elif sorte == 6:                                              # roseau les pieds dans l'eau : il prend la place du bloc d'eau posé sur le fond
                if o != 0: continue
            else:
                if y <= s or o != 0 or w > -90: continue
                if rg >= 3 and sorte == 3: y = s + 1; bas = y
            for t in range(bas, y + 1):
                if ecrire: out[c, 0], out[c, 1], out[c, 2], out[c, 3], out[c, 4] = X, t, Z, i, rg if rg != 4 else 0
                c += 1
    return c


@njit(cache=True, inline="always")
def met(out, c, x, y, z, i): out[c, 0] = x; out[c, 1] = y; out[c, 2] = z; out[c, 3] = i  # noqa: E702


@njit(cache=True)
def _litiere(P, ray, x0, z0, L, D, h, n8, eau, oc, mat, sol, ids, out, ecrire):
    """Feuilles mortes au pied de chaque arbre, bord irrégulier ; sol : tableau local marqué 1 là où il y en a."""
    c = 0; HH, WW = h.shape
    for p in range(len(P)):
        px, pz = P[p, 0], P[p, 1]; u = hasard(px, pz, 43)                 # 29/12 : plus le même losange sous chaque arbre : un sur cinq sans tapis, taille et allongement tirés par arbre
        if u < 0.2: continue
        r = (0.40 * ray[P[p, 2]] + 0.9) * (0.6 + 0.9 * u); et = 0.7 + 0.7 * hasard(px, pz, 44); k = int(1.45 * r + 1.5)
        for Z in range(max(z0, pz - k, 0), min(z0 + D, pz + k + 1, HH)):
            for X in range(max(x0, px - k, 0), min(x0 + L, px + k + 1, WW)):
                if sol[Z - z0, X - x0] or oc[Z, X] != 0 or eau[Z, X] > -90: continue
                m = mat[Z, X]
                if m != 0 and m != 1 and m != 15: continue
                if math.sqrt(((X - px) * et) ** 2 + ((Z - pz) / et) ** 2) > r + 1.7 * (hasard(X, Z, 41) - 0.55): continue
                sol[Z - z0, X - x0] = 1
                if ecrire: met(out, c, X, h[Z, X], Z, ids[0])
                c += 1
                if n8[Z, X] > 0:
                    if ecrire: met(out, c, X, h[Z, X] + 1, Z, ids[n8[Z, X]])
                    c += 1
    return c


@njit(cache=True)
def _herbes(x0, z0, L, D, h, n8, eau, oc, mat, bio, foret, pris, touffe, fleur, ids, out, ecrire, sol):
    """Herbes, fleurs, fougères, nénuphars, herbiers marins. Sur une couche fine : la case est remise à plat (bloc plein ou sol nu), à trois huitièmes près."""
    c = 0
    HA, HH0, HH1, FO, GF0, GF1, PI, BO, PA, CO, MB, MR, BM, CA0, CAC, NEN, ZO, ZH0, ZH1, GR, LI, MO = [ids[k] for k in range(22)]
    for Z in range(max(z0, 2), min(z0 + D, 4094)):
        for X in range(max(x0, 2), min(x0 + L, 4094)):
            y, w = h[Z, X], eau[Z, X]; u = hasard(X, Z, 21)
            if w > y:                                                     # dans l'eau
                pr = w - y
                if w == 62 and pr >= 2 and pr < 15 and foret[Z, X] == 0:
                    t = touffe[Z // 4, X // 4]
                    if t > 0.10 and u < 0.22 * min(1.0, (t - 0.10) * 6):
                        if pr >= 4 and oc[Z, X] == 0 and hasard(X, Z, 22) < 0.3:
                            if ecrire: met(out, c, X, y + 1, Z, ZH0); met(out, c + 1, X, y + 2, Z, ZH1)
                            c += 2
                        else:
                            if ecrire: met(out, c, X, y + 1, Z, ZO)
                            c += 1
                elif w > 62 and pr >= 1 and u < 0.16 and fleur[Z // 4, X // 4] > 0.10 and oc[Z, X] == 0:
                    ok = True
                    for a in range(-2, 3):
                        for b in range(-2, 3):
                            if eau[Z + a, X + b] > -90 and eau[Z + a, X + b] != w: ok = False
                    if ok:
                        if ecrire: met(out, c, X, w + 1, Z, NEN)
                        c += 1
                continue
            if oc[Z, X] != 0 or pris[Z, X] or y < 62: continue
            m, k = mat[Z, X], n8[Z, X]
            if sol[Z - z0, X - x0]: m = 8
            if m == 5 or m == 10:                                         # désert
                if bio[Z, X] != 8: continue
                if u < 0.0035:
                    if k and ecrire: met(out, c, X, y + 1, Z, BM)
                    elif ecrire: met(out, c, X, y + 1, Z, BM)
                    c += 1
                elif u > 0.99935 and k == 0 and h[Z, X + 1] <= y and h[Z, X - 1] <= y and h[Z + 1, X] <= y and h[Z - 1, X] <= y and n8[Z, X + 1] + n8[Z, X - 1] + n8[Z + 1, X] + n8[Z - 1, X] == 0:
                    q = 1 + int(hasard(X, Z, 24) * 3)
                    if ecrire:
                        for a in range(q): met(out, c + a, X, y + 1 + a, Z, CAC)
                    c += q
                continue
            if m == 11 or (bio[Z, X] == 14 and m == 2):                    # zone morte
                if u < 0.012: i, j = BM, 0
                elif m == 11 and u < 0.012 + 0.16 * min(1.0, max(0.0, touffe[Z // 4, X // 4] * 4)): i, j = HA, 0
                else: continue
            elif m == 0 or m == 1 or m == 8 or m == 15 or m == 17 or m == 18:
                t, f = touffe[Z // 4, X // 4], foret[Z, X] / 255.0
                d = (0.026 + 0.17 * min(1.0, max(0.0, (t + 0.02) * 3.4))) * (1 - 0.35 * f) + 0.035 * f
                b = (h[Z, X] * 8 + n8[Z, X]) - min(h[Z, X + 1] * 8 + n8[Z, X + 1], h[Z, X - 1] * 8 + n8[Z, X - 1], h[Z + 1, X] * 8 + n8[Z + 1, X], h[Z - 1, X] * 8 + n8[Z - 1, X])
                if b >= 5: d += 0.09                                      # au bord d'une marche : des touffes cassent la ligne
                if u >= d: continue
                v = hasard(X, Z, 25); i, j = HA, 0
                if f > 0.35: i, j = (FO, 0) if v < 0.50 else (GF0, GF1) if v < 0.58 else (MB, 0) if v < 0.592 else (MR, 0) if v < 0.598 else (HA, 0)
                elif v < 0.10 and t > 0.06: i, j = HH0, HH1
                else:
                    q = fleur[Z // 4, X // 4]
                    if q > 0.12 and v > 0.72: i = PI if q < 0.20 else BO if q < 0.27 else PA if (X // 3 + Z // 3) % 2 else CO
            else: continue
            if h[Z, X + 1] > y + 1 or h[Z, X - 1] > y + 1 or h[Z + 1, X] > y + 1 or h[Z - 1, X] > y + 1: continue
            dessous = LI if m == 8 else MO if m == 15 else GR
            if m == 2: dessous = ids[23]
            yy = y
            if ids[24] > 0 and j == 0 and m != 15 and i != MB and i != MR and i != BM:        # couche et touffe dans le même bloc (d:couche_touffe) ; sol plein : niveau 8 à la place du bloc du dessus
                if ecrire: met(out, c, X, y + 1 if k else y, Z, ids[24 + (k - 1 if k else 7) + 8 * ((4 if m == 8 else 0) + (1 if i == FO else 2 if i == PI else 3 if i == BO or i == PA or i == CO else 0))])
                c += 1
                continue
            if k > 2: continue                                            # une marche se verrait : pas d'herbe là
            if j and b >= 8: continue                                     # grande herbe au bord d'une marche : le bloc plein qu'il lui faut ferait une tache sombre
            if True:                                                      # creux d'un ou deux huitièmes au plus ; sous une plante de Minecraft, il faut un vrai bloc d'herbe
                if ecrire: met(out, c, X, yy, Z, dessous)
                c += 1
            if ecrire: met(out, c, X, yy + 1, Z, i)
            c += 1
            if j:
                if ecrire: met(out, c, X, yy + 2, Z, j)
                c += 1
    return c


_IDS = None


def _LIT(): return np.array([B.ID("d:couche_litiere[niveau=8]")] + [B.ID("d:couche_litiere[niveau=%d]" % k) for k in range(1, 8)], np.int64)


def _touffes():
    """d:couche_touffe[niveau, sol, plante] s'il existe (couche fine et sa touffe dans le même bloc) : 8 niveaux x 2 sols x 4 plantes ; sinon des zéros."""
    if "heraliz_decors:couche_touffe" not in B.DEFS: return [0] * 64
    return [B.ID("d:couche_touffe[niveau=%d,sol=%s,plante=%s]" % (k, sol, pl)) for sol in ("herbe", "litiere") for pl in ("herbe", "fougere", "fleur_jaune", "fleur_blanche") for k in range(1, 9)]


def _ids():
    global _IDS
    if _IDS is None:
        _IDS = np.array([B.ID(k) for k in ("grass", "tall_grass[half=lower]", "tall_grass[half=upper]", "fern", "large_fern[half=lower]", "large_fern[half=upper]", "dandelion", "azure_bluet", "oxeye_daisy", "cornflower",
                                           "brown_mushroom", "red_mushroom", "dead_bush", "sugar_cane", "cactus", "lily_pad", "seagrass", "tall_seagrass[half=lower]", "tall_seagrass[half=upper]", "grass_block", "d:litiere",
                                           "d:mousse_sol", "sand", "dirt")] + _touffes(), np.int64)
    return _IDS


def planter(T, x0, z0, L, D, herbes=True):
    P, F = disposer(T), formes()
    a, b = x0 + O, z0 + O; m = F["ray"][P[:, 2]] + 1
    P = P[(P[:, 0] + m >= a) & (P[:, 0] - m < a + L) & (P[:, 1] + m >= b) & (P[:, 1] - m < b + D)]
    k = (T["h"].astype(np.int64), T["n"].astype(np.int64), T["eau"].astype(np.int64), T["occupe"].astype(np.int64)) if False else (T["h"], T["n"], T["eau"], T["occupe"])
    vide = np.zeros((1, 5), np.int64); q = _blocs(P, F["b"], F["deb"], *k, a, b, L, D, vide, 0, False); A = np.zeros((q, 5), np.int64); _blocs(P, F["b"], F["deb"], *k, a, b, L, D, A, 0, True)
    A = A[np.argsort(A[:, 4], kind="stable")]
    if herbes:
        if "_touffe" not in T: T["_touffe"], T["_fleur"] = BR.champ(1024, 4.0, 46.0, 321, 4), BR.champ(1024, 4.0, 75.0, 322, 3)
        w = (a, b, L, D, *k, T["mat"], T["bio"], T["foret"], T["_pris"], T["_touffe"], T["_fleur"], _ids())
        Q = P[(P[:, 4] == 0) & ~np.isin(P[:, 2], F["idx"].get("palmier", []))]; sol = np.zeros((D, L), np.uint8); v = (Q, F["ray"], a, b, L, D, *k, T["mat"]); q = _litiere(*v, sol, _LIT(), vide, False); K = np.zeros((q, 5), np.int64); sol[:] = 0; _litiere(*v, sol, _LIT(), K, True)
        q = _herbes(*w, vide, False, sol); H = np.zeros((q, 5), np.int64); _herbes(*w, H, True, sol); A = np.concatenate([K, H, A])
    A[:, 0] -= O; A[:, 2] -= O
    if PAYSAGE:                                                           # icebergs, banquise, aiguilles de roche, arches (paysage.py)
        import paysage as PA
        return np.concatenate([PA.paysage(T, x0, z0, L, D), A[:, :4]])
    return A[:, :4]


def liste_arbres(T):
    """Tous les arbres modelés de l'île, pour la récolte : [[x, y, z, nom du modèle, quarts], ...] ; y = premier bloc au-dessus du sol. Même ordre à chaque passage."""
    P, F = disposer(T), formes(); q = _module("_arbres3d"); out = []
    if q is None: return out
    nom = {}
    for i in np.unique(P[:, 2]):
        b = F["b"][F["deb"][i]]; e = B.NOMS[b[3]]
        if e.startswith("heraliz_decors:arbre_") and not e.split(":arbre_")[1].startswith(INERTES): n, p = B.decouper(e); nom[int(i)] = (n.split(":arbre_")[1], ("north", "east", "south", "west").index(p["facing"]))
    for x, z, f, _, _ in P.tolist():
        if f in nom: out.append([x - O, int(T["h"][z, x]) + 1, z - O, *nom[f]])
    return out


def chiffres(T):
    """Plantes par famille, feuilles et herbes par tronçon sur toute l'île (ancienne carte : 90 % des tronçons boisés à moins de 599 feuilles, 99 % à moins de 1061)."""
    P, F = disposer(T), formes(); inv = {i + q: k for k, l in F["idx"].items() for i in l for q in range(F["quarts"][i])}; c = {}
    for i, n in zip(*np.unique(P[:, 2], return_counts=True)): c[inv[i]] = c.get(inv[i], 0) + int(n)
    print(len(P), "plantes :", c)
    fe, he, ar, fa = (np.zeros((256, 256), np.int64) for _ in range(4)); t = P[(P[:, 4] == 0)]; np.add.at(ar, (t[:, 1] >> 4, t[:, 0] >> 4), 1); np.add.at(fa, (P[:, 1] >> 4, P[:, 0] >> 4), F["faces"][P[:, 2]])
    for z in range(-O, O, 512):
        for x in range(-O, O, 512):
            A = planter(T, x, z, 512, 512); f = np.array(["_leaves" in B.NOMS[i] for i in range(len(B.NOMS))]); g = np.array([B.NOMS[i].split("[")[0].split(":")[-1] in ("grass", "fern", "tall_grass", "large_fern", "dandelion", "azure_bluet", "oxeye_daisy", "cornflower", "dead_bush", "seagrass", "tall_seagrass", "couche_touffe") for i in range(len(B.NOMS))])
            i, j = (A[:, 2] + O) >> 4, (A[:, 0] + O) >> 4; np.add.at(fe, (i, j), f[A[:, 3]]); np.add.at(he, (i, j), g[A[:, 3]])
    for n, v in (("arbres", ar), ("feuilles", fe), ("herbes", he), ("faces des modèles 3D", fa)):
        if not v.any(): continue
        w = v[v > 0]; print("%s par tronçon : total %d, tronçons %d, médiane %.0f, 90 %% %.0f, 99 %% %.0f, max %d" % (n, v.sum(), len(w), np.median(w), np.percentile(w, 90), np.percentile(w, 99), w.max()))
        q = nd.uniform_filter(v.astype(np.float64), 7); i, j = np.unravel_index(q.argmax(), q.shape); print("    le plus dense (carré de 7 tronçons, 112 blocs) : %.1f par tronçon en moyenne, autour de (%d, %d)" % (q.max(), j * 16 + 8 - O, i * 16 + 8 - O))


def decoupage(T, x=-1200, z=1350):
    """Le même endroit en un seul morceau, en quatre et en tranches décalées : mêmes blocs."""
    def cube(l):
        A = np.zeros((384, 128, 128), np.int64)
        for a, b, L, D in l: p = planter(T, a, b, L, D); A[p[:, 1] + 64, p[:, 2] - z, p[:, 0] - x] = p[:, 3]
        return A
    u = cube([(x, z, 128, 128)]); v = cube([(x + a, z + b, 64, 64) for a in (0, 64) for b in (0, 64)]); w = cube([(x + a, z, 16, 128) for a in range(0, 128, 16)])
    print("découpage :", "identique" if (u == v).all() and (u == w).all() else "DIFFÉRENT", int((u > 0).sum()), "blocs")


if __name__ == "__main__":
    import time
    t = time.time(); q = np.load(ICI / "terrain.npz"); T = {k: q[k] for k in q.files}; T["occupe"] = np.zeros_like(T["mat"], np.uint8)
    chiffres(T); decoupage(T); print("%.0f s" % (time.time() - t))
