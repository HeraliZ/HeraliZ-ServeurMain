"""Greffe des villes et villages de l'ancienne carte (« Île 4 ») sur le nouveau terrain. Demande du propriétaire (28/12) : « tous nos anciens bâtiments étaient bons ».

Chaque entrée de `villes.json` est reprise bloc pour bloc : rues, bâtiments, objets, meubles à fouiller. Un bâtiment est pris entier ou pas du tout : ce qui toucherait
l'eau, la voie ferrée, une gare, une route générale, un lieu spécial gardé ou une ville voisine n'est pas repris ; l'ancienne voie ferrée et ses gares non plus. Le sol sous
la ville prend les hauteurs de l'ancienne carte (décalées de `dy`), fondues autour dans le nouveau terrain (0,3 bloc par bloc au plus). Les anciens arbres en blocs de
feuilles (refusés) sont remplacés par des arbres modelés, au même pied. Un ancien village (`"ancienne": "v_…"`) remplace un hameau du plan.

  python anciennes/greffer.py caler [N] [ville…]   cherche la place de chaque ville sur la nouvelle île (écrit villes.json ; N : montrer aussi N autres places)
  python anciennes/greffer.py extraire [ville…]    refait cache/ancienne/<ville>.npz (fait tout seul quand il manque)
Branché dans assembler.py : terrain() avant et après les routes, composer() (raccords, salle à carte reposée, hameaux remplacés), pris() pour écarter les bâtiments neufs,
blocs() et butin() à la fin du plan, recentrer() pour que le plan suive ; jeu.py lit recentrer(), masques() et SALLES. Règles et marche à suivre : LISEZMOI.md,
« Villes de l'ancienne carte ». ÉTEINT PAR DÉFAUT (28/12, 22 h) : HZ_GREFFES=toutes pose les 27 villes entières, HZ_GREFFES=a,b seulement celles-là ;
ces outils-ci (caler, extraire, controler.py, vues.py) se lancent donc avec HZ_GREFFES=toutes.
"""
import json
import os
import re
import sys
from collections import Counter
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
# Le plan tel qu'il est écrit (place des lieux neufs) : le calage et la réserve des lieux le lisent ; recentrer() déplace ensuite PLAN.ZONE pour le reste des outils.
ZONES0, LIEUX0, HAMEAUX0 = [dict(q) for q in PLAN.ZONES], [dict(q) for q in PLAN.LIEUX], [dict(q) for q in PLAN.HAMEAUX]
ZONE0 = {q["id"]: q for q in ZONES0 + LIEUX0 + HAMEAUX0}
FICHIER = ICI / "villes.json"
VILLES = json.loads(FICHIER.read_text()) if FICHIER.exists() else {}
# Éteint par défaut depuis le 28/12 à 22 h (le propriétaire : « je veux pas les villes en entier, juste les bâtiments ») : aucune ville entière n'est posée sans
# HZ_GREFFES=toutes (les 27) ou HZ_GREFFES=gaz,radio (celles-là). Les bâtiments seuls : anciennes/catalogue.py.
_G = os.environ.get("HZ_GREFFES", "")
if _G != "toutes":
    VILLES = {k: v for k, v in VILLES.items() if k in _G.split(",")}
BANDE = 30                                                             # raccord au nouveau terrain, en blocs, au moins
ESPECES = {"oak": ("tilleul", "platane", "chene"), "birch": ("bouleau",), "spruce": ("epicea",), "dark_oak": ("marronnier", "chene"), "jungle": ("platane",), "acacia": ("pin",),
           "azalea": ("pommier",), "flowering_azalea": ("pommier",), "mangrove": ("saule",), "cherry": ("pommier",), "mort": ("arbre_mort",)}
JEUNES = {"birch": ("jeune_bouleau",), "spruce": ("epicea",)}        # à la place d'un ancien arbrisseau ; les autres essences : jeune_tordu
VERSION = 4                                                            # à augmenter quand l'extraction change (cache/ancienne/<ville>.npz refait tout seul)
_E = {}


def reprise(ville):
    """Vrai si cette ville (un fichier de villes/) est reprise de l'ancienne carte : ses rues et bâtiments neufs ne sont alors pas posés."""
    return ville in VILLES


def _lieu(nom):
    """Lieu du plan (plan.py) que remplace cette greffe."""
    return VILLES[nom].get("lieu", nom)


def _village(v):
    """Un village (quelques maisons au bord d'un chemin) et non une ville en damier : repris maison par maison."""
    return v.get("ancienne", "").startswith("v_")


def _reseau():
    f = ILE / "routes" / "reseau.json"
    return json.loads(f.read_text()) if f.exists() else {}


def _trait(m, pts, rayon):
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


def _gares(m, large, marge):
    """Le quai et le bâtiment de chaque gare, du côté dit."""
    t = np.zeros_like(m)
    for g in _reseau().get("gares", ()):
        c, d = np.radians(g.get("cap", 0)), g.get("demi", 60) + marge
        u = np.array([np.cos(c), np.sin(c)])
        w = np.array([-u[1], u[0]]) * g.get("cote", 1)
        for k in range(0, large, 2):
            for e in np.linspace(-d, d, int(2 * d) + 1):
                p = np.rint(np.array([g["x"], g["z"]]) + u * e + w * k).astype(int) + DEMI
                if (p >= 0).all() and (p < 4096).all():
                    t[p[1], p[0]] = True
    m |= nd.binary_dilation(t, iterations=3)


def _couloirs():
    """Cases de la nouvelle île [4096, 4096] où l'on ne reprend rien : voie ferrée, gares, routes générales."""
    if "couloirs" not in _E:
        r = _reseau()
        m = np.zeros((4096, 4096), bool)
        for v in (r.get("rail") or {}).values():
            if isinstance(v, list) and v and isinstance(v[0], list):
                _trait(m, v, 8)
        _gares(m, 36, 0)
        for q in r.get("routes", ()):
            _trait(m, q["points"], 6)
        _E["couloirs"] = m
    return _E["couloirs"]


def _rail():
    """Cases de la voie ferrée et des gares de la nouvelle île (jamais traversées par une ville reprise)."""
    if "rail" not in _E:
        m = np.zeros((4096, 4096), bool)
        for v in (_reseau().get("rail") or {}).values():
            if isinstance(v, list) and v and isinstance(v[0], list):
                _trait(m, v, 10)
        _gares(m, 42, 6)
        _E["rail"] = m
    return _E["rail"]


def _sec():
    """Cases au sec du terrain d'origine de la nouvelle île (ni mer, ni lac, ni rivière)."""
    if "sec" not in _E:
        z = np.load(ILE / "terrain" / "terrain.npz")
        _E["sec"] = z["eau"] <= z["h"]
    return _E["sec"]


def _disque(m, x, z, r, v=True):
    a, b, c, d = max(0, int(z - r) + DEMI), min(4096, int(z + r) + DEMI + 1), max(0, int(x - r) + DEMI), min(4096, int(x + r) + DEMI + 1)
    zz, xx = np.mgrid[a:b, c:d]
    m[a:b, c:d][(xx - DEMI - x) ** 2 + (zz - DEMI - z) ** 2 <= r * r] = v


PETITS = ("petits_lieux", "zx_bord_route", "zz_decouvertes", "plages", "zy_replats", "hameaux", "zz_egouts", "nature_vues", "routes_vues", "routes_postes")


def _gardes():
    """[(x, z, largeur, profondeur)] des bâtiments neufs qui restent quoi qu'il arrive : lieux spéciaux des fichiers de villes/ qui ne sont ni une ville reprise ni
    une liste de petites scènes (bunkers des Bois et du Pic, barrage, observatoire, château, mine, gares, quais, plateforme, camping, casse…)."""
    if "gardes" not in _E:
        import importlib.util
        import registre as RG
        if not RG.TOUS:
            RG.charger()
        out = []
        for f in sorted((ILE / "villes").glob("*.py")):
            if f.name.startswith("_") or f.stem in PETITS or f.stem in VILLES:
                continue
            m = sys.modules.get("ville_" + f.stem)
            try:
                if m is None:
                    sp = importlib.util.spec_from_file_location("greffe_" + f.stem, f)
                    m = importlib.util.module_from_spec(sp)
                    sp.loader.exec_module(m)
            except Exception:  # noqa: BLE001
                continue
            for q in getattr(m, "POSES", ()):
                b = RG.TOUS.get(q[0])
                if b is None or (f.stem == "bunkers" and not q[0].startswith("bunker_")):
                    continue
                L, _, D = b["taille"]
                if q[4] % 2:
                    L, D = D, L
                out.append((int(q[2]), int(q[3]), L, D))
        _E["gardes"] = out
    return _E["gardes"]


def _reserve(sauf=""):
    """Cases [4096, 4096] gardées pour autre chose qu'une ville reprise : les lieux spéciaux qui restent neufs (bunkers, barrage, observatoire, château, mine…),
    bâtiment par bâtiment, et le cercle des autres lieux du plan (une ville ne s'installe pas chez sa voisine)."""
    k = "reserve_" + sauf
    if k not in _E:
        m = np.zeros((4096, 4096), bool)
        for x, z, l, p in _gardes():
            m[max(0, z + DEMI - 14):z + DEMI + p + 14, max(0, x + DEMI - 14):x + DEMI + l + 14] = True
        for q in LIEUX0:
            _disque(m, q["x"], q["z"], q["r"] + 36)
        for q in ZONES0 + HAMEAUX0:
            if q["id"] != sauf:
                _disque(m, q["x"], q["z"], q["r"] * (0.8 if q in ZONES0 else 1.0) + 10)
        _E[k] = m
    return _E[k]


def _fenetre(v):
    """Tranches de l'ancienne carte (résumé) et de la nouvelle île pour la boîte d'une ville."""
    x0, z0, x1, z1 = v["boite"]
    a = (slice(z0 - lire.Z0, z1 - lire.Z0), slice(x0 - lire.X0, x1 - lire.X0))
    X, Z = x0 + v["dx"] + DEMI, z0 + v["dz"] + DEMI
    return a, (slice(Z, Z + z1 - z0), slice(X, X + x1 - x0))


def _resume():
    """Le résumé de l'ancienne carte, plus « rail » : l'ancienne voie ferrée seule (longues lignes de blocs de voie ; un bloc de meuble disparu, isolé dans une
    maison, n'en est pas)."""
    if "resume" not in _E:
        R = lire.resume()
        lab, n = nd.label(R["voie"], structure=np.ones((3, 3)))
        R["rail"] = np.isin(lab, 1 + np.flatnonzero(nd.sum(R["voie"], lab, range(1, n + 1)) >= 80)) if n else R["voie"]
        _E["resume"] = R
    return _E["resume"]


def _batiments(b, route, d):
    """Numéro du bâtiment de chaque case (0 : aucun), pour « repris en entier ou pas du tout ». `b` : cases bâties, `d` : hauteur du plus haut bloc au-dessus du sol.
    Un bâtiment : un bloc couvert d'au moins 4 de haut et 3 de large (murs, toit et dedans, que le sol y soit dallé comme un trottoir ou non), avec ce qui le
    touche à 2 cases (perron, marches, clôture qui part du mur ; le bord de toit au-dessus d'un trottoir, lui, est traité à la pose). Le reste (clôtures, murets,
    objets, poteaux, câbles) : par petits morceaux entiers ; un grand morceau (longue clôture, mur d'enceinte) peut être coupé là où passe une route."""
    solide = nd.binary_opening(b & (d >= 4), iterations=1)
    bat, n = nd.label(solide)
    if n:
        _, (iz, ix) = nd.distance_transform_edt(~solide, return_indices=True)
        autour = b & ~solide & ~route & nd.binary_dilation(solide, iterations=2)
        bat[autour] = bat[iz[autour], ix[autour]]
    menu, m = nd.label(nd.binary_closing(b & ~route, iterations=1) & b & (bat == 0))
    if m:
        t = nd.sum(menu > 0, menu, range(1, m + 1))
        petit = np.isin(menu, 1 + np.flatnonzero(t < 300))
        bat[petit] = menu[petit] + n
    return bat


def empreinte0(v):
    """Ce qui fait la ville dans sa boîte, avant de savoir où elle sera posée : (cases [bool], bâtiments numérotés, cœur [bool]).
    Ville : les rues et tout ce qu'elles entourent, à moins de 30 blocs d'un meuble à fouiller de sa zone ; le cœur est son plus gros morceau, les autres sont
    des faubourgs. Village : ses maisons, cours et chemins ; tout est cœur. Jamais l'ancienne voie ferrée, ses gares ni ses quais, ni l'ancienne rivière."""
    k = "e0_%s_%s" % (v.get("ancienne", v.get("zone", "")), v["boite"])
    if k in _E:
        return _E[k]
    R = _resume()
    a, _ = _fenetre(dict(v, dx=0, dz=0))
    x0, z0, x1, z1 = v["boite"]
    voie = nd.binary_dilation(R["rail"][a], iterations=6)
    b = R["bati"][a] & ~voie
    pres = np.zeros(b.shape, bool)
    for x, _, z, _ in lire.conteneurs(v.get("ancienne", v.get("zone", ""))):
        if x0 <= x < x1 and z0 <= z < z1:
            pres[z - z0, x - x0] = True
    village = _village(v)
    pres = nd.distance_transform_edt(~pres) <= (22 if village else 30)
    riviere = (R["eau"][a] > R["base"][a]) & ~b                        # un pont garde sa place
    F = nd.binary_fill_holes(nd.binary_closing(b, iterations=3 if village else 5) & pres) & ~riviere & ~voie
    if not village:
        F = nd.binary_opening(F, iterations=2)
    tout, _ = nd.label(nd.binary_closing(b & ~R["route"][a], iterations=1) & F)                # tout ce qui se touche : murs, clôtures, quais
    gares = np.unique(tout[nd.binary_dilation(R["rail"][a], iterations=14) & (tout > 0)])     # anciennes gares, quais et abris au bord de l'ancienne voie
    if len(gares):
        F &= ~nd.binary_dilation(np.isin(tout, gares), iterations=2)
    del tout
    bat = _batiments(b & F, R["route"][a], R["haut"][a].astype(np.int32) - R["base"][a])
    lab, n = nd.label(F)
    t = nd.sum(F, lab, range(1, n + 1)) if n else np.zeros(0)
    F = np.isin(lab, 1 + np.flatnonzero(t >= (40 if village else 400)))
    bat[~F] = 0
    coeur = F if village or not n else lab == 1 + int(np.argmax(t))
    _E[k] = (F, bat, coeur)
    return _E[k]


def _autres(nom):
    """Cases [4096, 4096] déjà prises par les greffes rangées avant celle-ci dans villes.json."""
    m = np.zeros((4096, 4096), bool)
    for n, v in VILLES.items():
        if n == nom:
            break
        w = m[_fenetre(v)[1]]
        w |= nd.binary_dilation(empreinte0(dict(v, zone=n))[0], iterations=12)
    return m


def empreinte(nom, T=None):
    """Colonnes reprises [boîte]. Un bâtiment est repris en entier ou pas du tout : celui qui toucherait la voie ferrée, une gare, une route générale, l'eau, un
    lieu spécial ou une autre greffe ne l'est pas ; les rues s'arrêtent là. Un faubourg (ou une maison de village) qui tombe mal n'est pas repris du tout."""
    k = "emp_" + nom
    if k in _E:
        return _E[k]
    v = VILLES[nom]
    F, bat, C = empreinte0(dict(v, zone=nom))
    a, n = _fenetre(v)
    eau = ~_sec()[n]
    dur = _couloirs()[n] | _rail()[n] | _reserve(_lieu(nom))[n] | _autres(nom)[n]
    mal = dur | nd.binary_dilation(eau, iterations=1)
    perdus = np.unique(bat[mal & (bat > 0)])
    # un ruisseau (moins de 9 blocs de large) ne coupe pas une rue : elle passe dessus en remblai, comme sur une buse ; une vraie rivière, la mer, si
    gue = _resume()["route"][a] & nd.binary_dilation(eau, iterations=1) & ~nd.binary_dilation(nd.binary_opening(eau, iterations=4), iterations=2) & ~dur
    pb = np.isin(bat, perdus)                                          # bâtiments non repris, entiers (sols dallés compris) ; la rue qui les longe reste
    G = F & ~pb & ~(nd.binary_dilation(pb, iterations=2) & ~_resume()["route"][a] & (bat == 0)) & (~mal | gue)      # jamais une tranche d'un bâtiment voisin
    lab, nb = nd.label(F)
    village = _village(v)
    base = _resume()["base"][a]
    z = np.load(ILE / "terrain" / "terrain.npz")["h"][n].astype(np.float32)
    for i in range(1, nb + 1):                                         # faubourgs et maisons à l'écart
        m = lab == i
        if not village and (m & C).any():
            continue
        if (m & mal & ~gue).sum() > 0.03 * m.sum() or np.isin(bat[m], perdus).any() or np.abs(z[m] - base[m] - v["dy"]).mean() > (5 if village else 9):
            G &= ~m
    lab, nb = nd.label(G)
    G = np.isin(lab, 1 + np.flatnonzero(nd.sum(G, lab, range(1, nb + 1)) >= (30 if village else 60)))
    _E["bord_" + nom] = G & nd.binary_dilation(pb, iterations=2) & (bat == 0)      # rue gardée au pied d'un bâtiment non repris : son bord de toit ne reste pas en l'air (blocs)
    _E[k] = G
    return G


# ------------------------------------------------------------------------------------------------ extraction
def _arbres(W, K, base, noms, bas):
    """Arbres en blocs de feuilles : cases à ne pas reprendre [bool 3D] et pieds [(x, z, y du pied, essence, hauteur)]. `bas` : y de la première tranche."""
    f = K == lire.C_FEUILLE
    lab, n = nd.label(f, structure=np.ones((3, 3, 3)))
    t = np.array([s[0].stop - s[0].start for s in nd.find_objects(lab)])
    nb = nd.sum(f, lab, range(1, n + 1)) if n else np.zeros(0)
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
    del lab, tr, pres
    doutes, murets, sans = _arbres_en_murets(W, K, i0, noms, bas, arbre, pieds)
    return arbre, pieds, doutes, murets, sans


MURETS = re.compile(r"_(fence|fence_gate|wall|trapdoor)$")
RACINES = re.compile(r"^minecraft:((andesite|polished_andesite|cobblestone|mossy_cobblestone|stone)(_stairs|_slab)?|coarse_dirt|rooted_dirt|packed_mud|mud_bricks|\w+_wood|\w+_log)$")
TERRES = re.compile(r"^minecraft:(coarse_dirt|rooted_dirt|dirt_path|gravel|mud|moss_block|mycelium|farmland|clay|red_sand)$")
DOUTES = ("", "seul et haut, sans feuilles, sans la forme d'un arbre mort (un mât ?)", "clôture ou muret attaché au pied", "touche un bâtiment", "peu de feuilles et pas de tronc net",
          "petit, une ou deux feuilles seulement contre lui", "petit, touche autre chose que le sol et des feuilles (lanterne, panneau, mur)")


def _arbres_en_murets(W, K, i0, noms, bas, arbre, pieds):
    """Anciens arbres « dessinés » : tronc en murets posé au sol, branches en clôtures, portillons et trappes, quelques feuilles. Retirés (dans `arbre`) et notés
    dans `pieds` pour qu'un arbre modelé soit replanté au même pied, comme les arbres à tronc de bois. N'est pris pour un arbre que ce qui en est un : un amas isolé
    de murets et de clôtures (avec ses petites racines de pierre ou de bois), d'au moins 6 de haut et 12 blocs, qui part du sol, qui portait des feuilles à 3 blocs
    du sol ou plus (12 au moins, ou bien un tronc droit d'au moins 3), sans clôture ni muret courant à son pied, et qui ne touche aucun bâtiment par son tronc ni par
    plus de 3 blocs (un rocher ou un tas de pierres contre le tronc n'est pas un bâtiment). Il peut être posé sur un chemin ou un pavé d'une ou deux couches.
    Un petit (moins de 12 blocs ou de 6 de haut, dès 3 de haut) est pris avec une preuve plus stricte : 3 feuilles au moins, trois colonnes au plus au pied, un
    trait droit d'au moins 2, et rien d'autre que le sol et ses feuilles ne le touche ; un jeune arbre est replanté.
    Un pilier de portail, un poteau, un mur bas, une colonne de bâtiment ne partent donc pas. Sans feuilles, seul l'arbre mort voulu de l'ancienne carte (forêt
    morte de la zone radio : 30 blocs, 21 de haut, le même que des arbres feuillus d'ailleurs) est pris, et remplacé par un arbre mort modelé. Les mêmes branches
    et racines autour du tronc de bois d'un arbre déjà retiré partent avec lui, sans second arbre. Rend les cas laissés dans le doute [(x, z, y, blocs, raison)]
    les arbres pris [(x, z, y du pied, blocs, hauteur, tronc, feuilles, blocs de bâtiment touchés)], et les amas sans aucune feuille, qui ne sont pas des arbres
    (poteaux, piliers, mâts : [(x, z, y, blocs, hauteur, blocs touchés hors sol)]), gardés pour les comptes."""
    un = np.ones((3, 3, 3))
    base = np.array([n.split("[")[0] for n in noms])
    menu = np.array([bool(MURETS.search(b)) for b in base])[W]
    terre = np.array([bool(TERRES.match(b)) for b in base])[W]          # terre battue, gravier, mousse : du sol, même posé par-dessus le sol naturel
    dur = (K == lire.C_BATI) & ~menu & ~terre
    ld, n = nd.label(dur, structure=un)
    td = np.bincount(ld.ravel(), minlength=n + 1)
    tr = np.bincount(ld.ravel(), weights=np.array([bool(RACINES.match(b)) for b in base])[W].ravel(), minlength=n + 1)
    racine = (td <= 12) & (tr == td)
    racine[0] = False
    gros = (tr < td) & (td > 12)                                        # un vrai morceau de bâtiment (une lanterne, une caisse au pied ne comptent pas ;
    gros[0] = False                                                     # un amas de pierre seule, sans autre matière collée, est un rocher ou un muret de pierres)
    corps = (menu | (K == lire.C_TRONC) | racine[ld]) & ~arbre
    lab, n = nd.label(corps, structure=un)
    del corps
    feuille = K == lire.C_FEUILLE
    porte = (K == lire.C_SOL) | dur | terre                            # ce qui peut porter un arbre
    del terre
    doutes, murets, sans = [], [], []
    bois = nd.binary_dilation(arbre & (K == lire.C_TRONC), structure=un)   # contre le tronc de bois d'un arbre déjà retiré : ses racines et ses branches
    aubois = np.zeros(n + 1, bool)
    aubois[np.unique(lab[bois])] = True
    del bois
    for i, s in enumerate(nd.find_objects(lab), 1):
        if s is None or (s[0].stop - s[0].start < 3 and not aubois[i]):
            continue
        b = tuple(slice(max(0, q.start - 1), q.stop + 1) for q in s)
        c = lab[b] == i
        ys, zs, xs = np.nonzero(c)
        if 2 * int(menu[b][c].sum()) < len(ys):
            continue                                                   # surtout du bois : une cabane en rondins, pas un arbre dessiné
        Y, Z, X = ys + b[0].start, zs + b[1].start, xs + b[2].start
        haut = int(Y.max() - Y.min()) + 1
        if c.size > 200000 and int((Y - i0[Z, X] <= 1).sum()) > 12:
            continue                                                   # un long réseau de clôtures ou de murets : pas un arbre (et trop grand pour être regardé de près)
        autour = nd.binary_dilation(c, structure=un) & ~c
        contact = gros[ld[b]] & autour
        aupied = int((Y - i0[Z, X] <= 1).sum())                        # ce qui court au ras du sol : une clôture, un muret
        if aubois[i]:                                                  # branches et racines d'un arbre à tronc de bois : pas de second arbre à replanter
            if bool((Y <= i0[Z, X] + 2).any()):                        # (il touche le sol : le sol fait sous lui, chemin ou pavé, ne compte pas)
                contact &= np.arange(b[0].start, b[0].stop)[:, None, None] > int(Y.min())
            if int(contact.sum()) > 3 or aupied > 12:
                if len(ys) >= 12 and haut >= 6:
                    doutes.append((int(X[0]), int(Z[0]), int(Y.min()) + bas, len(ys), 2 if aupied > 12 else 3))
            elif haut >= 3 or len(ys) <= 4:                            # (une clôture de jardin contre un tronc court au ras du sol : gardée)
                arbre[b] |= c
            continue
        # part du sol : posé sur le sol naturel, ou sur un sol fait (chemin, pavé, terre battue) d'une ou deux couches ; jamais sur un toit ou un étage
        ausol = np.flatnonzero((Y <= i0[Z, X]) | ((Y <= i0[Z, X] + 2) & porte[np.maximum(Y - 1, 0), Z, X]))
        if not len(ausol):
            continue                                                   # ne part pas du sol : ce n'est pas un arbre debout (un reste en l'air est retiré par _tient)
        tronc, k = 0, int(ausol[0])
        for q in ausol.tolist():
            h = 0
            while ys[q] + h < c.shape[0] and c[ys[q] + h, zs[q], xs[q]]:
                h += 1
            if h > tronc:
                tronc, k = h, q
        fy, fz, fx = int(Y[k]), int(Z[k]), int(X[k])
        niveau = np.arange(b[0].start, b[0].stop)[:, None, None]
        couche = max(0, fy - int(i0[fz, fx]))                          # épaisseur du sol fait sous le pied
        contact &= niveau >= fy                                        # ce sur quoi il est posé ne compte pas
        aupied = int((Y - i0[Z, X] <= 1 + couche).sum())
        fe = feuille[b] & autour
        nf = int((fe & (niveau - fy >= 3)).sum())
        t0, t1 = fy - b[0].start, min(fy - b[0].start + tronc, c.shape[0])
        colle = bool(contact[t0:t1, max(0, fz - b[1].start - 1):fz - b[1].start + 2, max(0, fx - b[2].start - 1):fx - b[2].start + 2].any())
        raison = 0
        mort = False
        if len(ys) < 12 or haut < 6:
            # petit arbre (arbrisseau : un poteau de clôtures, deux ou trois branches) : la même preuve, plus stricte, puisque la taille ne dit plus rien. Il porte
            # des feuilles (3 au moins, à 2 blocs du sol ou plus), tient au sol par trois colonnes au plus (le tronc, une ou deux racines), monte d'au moins 2 blocs
            # d'un trait, et rien d'autre que le sol et ses feuilles ne le touche : ni lanterne, ni panneau, ni mur (un lampadaire, un poteau d'enseigne, une clôture sous un arbre restent).
            nf = int((fe & (niveau - fy >= 2)).sum())
            touche = int((dur[b] & autour & (niveau >= fy)).sum())
            pied = Y - i0[Z, X] <= 1 + couche
            raison = 5 if nf < 3 else 6 if touche else 2 if len(np.unique(Z[pied] * 8192 + X[pied])) > 3 else 4 if tronc < 2 else 0
            if raison == 5 and nf == 0:
                sans.append((fx, fz, fy + bas, len(ys), haut, touche)) # sans aucune feuille : un poteau, pas un arbre ; seulement compté
                continue
        elif nf < 2:
            if haut < 8 or len(ys) < 20 or contact.any() or aupied > 12:
                if nf == 0:                                            # ni feuilles ni allure d'arbre : poteau, pilier, pied de mirador, clôture haute
                    sans.append((fx, fz, fy + bas, len(ys), haut, int((dur[b] & autour & (niveau >= fy)).sum())))
                continue
            # seul, haut, sans feuilles : un arbre mort voulu (forêt morte de la zone radio) s'il en a toute la forme : rien que des murets et des clôtures, fin,
            # un tronc droit de murets qui finit en clôtures, des moignons de branches en portillons. Sinon (un mât, une antenne) : laissé et dit.
            q, mc = base[W[b][c]], menu[b][c]
            bas2 = Y - i0[Z, X] <= 1                                   # (une petite butte de terre au pied est permise)
            mort = bool((mc | bas2).all()) and int((~mc).sum()) <= 6 and haut >= 12 and tronc >= 5 and int((mc & bas2).sum()) <= 4 and \
                np.bincount(ys[mc]).max() <= 4 and \
                int(np.char.endswith(q, "_fence_gate").sum()) >= 3 and bool(np.char.endswith(q, "_wall").any()) and bool(np.char.endswith(q, "_fence").any())
            raison = 0 if mort else 1
        elif aupied > 12:
            raison = 2
        elif colle or int(contact.sum()) > 3:
            raison = 3
        elif tronc < 3 and nf < 12:
            raison = 4
        if raison:
            doutes.append((fx, fz, fy + bas, len(ys), raison))
            continue
        arbre[b] |= c | (fe & (niveau - fy >= 2))
        es = "mort" if mort else Counter(base[W[b][fe]].tolist()).most_common(1)[0][0].split(":")[1].replace("_leaves", "")
        if len(ys) < 12 or haut < 6:
            es = "petit_" + es                                         # un jeune arbre sera replanté, pas un grand
        pieds.append((fx, fz, fy + bas, es, haut))
        murets.append((fx, fz, fy + bas, len(ys), haut, tronc, nf, int(contact.sum())))
    return doutes, murets, sans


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
    retire, pieds, doutes, murets, sans = _arbres(W, K, base, noms, bas)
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
                        pieds=np.array([p[:3] + (p[4],) for p in pieds], np.int32).reshape(-1, 4), essences=np.array([p[3] for p in pieds] or [""]), boite=np.array(v["boite"]),
                        doutes=np.array(doutes, np.int32).reshape(-1, 5), murets=np.array(murets, np.int32).reshape(-1, 8), sans=np.array(sans, np.int32).reshape(-1, 6), version=np.array(VERSION))
    return len(px), len(pieds)


def donnees(nom):
    k = "don_" + nom
    if k not in _E:
        f = lire.CACHE / (nom + ".npz")
        if f.exists():
            q = np.load(f)
            if list(q["boite"]) != list(VILLES[nom]["boite"]) or "version" not in q.files or int(q["version"]) != VERSION:
                f.unlink()                                             # autre boîte, ou extraction d'avant un changement de règle
        if not f.exists():
            n, a = extraire(nom)
            print("[anciennes] %s : %d blocs repris, %d arbres à replanter" % (nom, n, a))
        _E[k] = dict(np.load(f))
    return _E[k]


# ------------------------------------------------------------------------------------------------ terrain
FROID = (10, 11)                                                       # biomes du froid (terrain/matieres.py)


def _surface(T):
    return T["h"].astype(np.float32) + 1 + T["n"].astype(np.float32) / 8


def _climat(nom):
    """(la ville est posée dans le froid, l'ancienne ville était sous la neige)."""
    k = "climat_" + nom
    if k not in _E:
        v, D, F = VILLES[nom], donnees(nom), empreinte(nom)
        bio = np.load(ILE / "terrain" / "terrain.npz")["bio"][_fenetre(v)[1]]
        sol = np.array([str(q) == "minecraft:snow_block" for q in D["sol"]])[D["isol"]]
        _E[k] = (bool(F.any() and np.isin(bio[F], FROID).mean() > 0.5), bool(F.any() and sol[F].mean() > 0.3))
    return _E[k]


def terrain(T, apres=False):
    """Sous chaque ville reprise : hauteurs de l'ancienne carte (+ dy), raccordées autour en pente douce ; matière du sol, eau, plus de forêt.
    `apres` : seulement sous la ville (les routes sont passées), et la place est notée prise (1 rue, 9 bâtiment, 7 cour ou jardin)."""
    import matieres as MA
    R = _resume()
    for nom, v in VILLES.items():
        D = donnees(nom)
        F = empreinte(nom)
        if not F.any():
            continue
        a, n = _fenetre(v)
        vieux = D["base"].astype(np.float32) + v["dy"] + 1             # dessus du sol voulu
        s = _surface(T)[n]
        if not apres:
            d, (iz, ix) = nd.distance_transform_edt(~F, return_indices=True)
            ecart = np.abs(s - vieux)[iz, ix]                           # ce qu'il faut rattraper au bord de la ville, vu d'ici
            large = np.clip(ecart * 5.0, BANDE, 170)                    # 0,3 bloc par bloc au plus : ni butte ni marche au bord d'une ville (28/12)
            w = np.clip(d / large, 0, 1)
            w = w * w * (3 - 2 * w)
            w = np.maximum(w, _couloirs()[n])                           # la voie ferrée et les routes générales gardent leur sol
            noye = (T["eau"][n] > T["h"][n]) & ~F
            w[nd.binary_dilation(noye, iterations=2)] = 1               # les rives ne bougent pas : ni flaque, ni rivière vidée
            w[T["occupe"][n] > 0] = 1
            cible = vieux[iz, ix] + (s - vieux[iz, ix]) * w             # on part de la hauteur du bord de la ville, jamais d'un sol de l'ancienne carte resté dehors
            cible = nd.gaussian_filter(np.where(F, vieux, cible), 2.0)   # pas d'arête entre deux côtés de la ville
            m = (w < 1) & ~F
            if m.any():
                T["h"][n][m] = np.floor(cible[m] - 1 - 1e-4).astype(np.int16)
                T["n"][n][m] = np.clip(np.round((cible[m] - 1 - T["h"][n][m]) * 8), 0, 7).astype(np.uint8)
        e, base = D["eau"], D["base"].astype(np.int16)
        fond = (e > -99) & (e - base > 2)                               # ancienne rivière ou mer sous un pont, un quai : la terre monte jusqu'à l'ancienne eau, plus de flaque
        h = np.where(fond, e, base) + v["dy"]
        niv = nd.maximum_filter(np.where((T["eau"][n] > T["h"][n]) & ~F, T["eau"][n], -99), size=5)     # au bord d'une eau de la nouvelle île : jamais plus bas qu'elle
        h = np.maximum(h, niv)
        T["h"][n][F] = h[F]
        T["n"][n][F] = 0
        T["eau"][n][F] = np.where((e[F] > -99) & ~fond[F] & (niv[F] < 0), e[F] + v["dy"], -99)        # bassins, fontaines, mares peu profondes
        froid, neige = _climat(nom)
        sol = np.array([{"minecraft:sand": MA.SABLE, "minecraft:snow_block": MA.NEIGE if froid else MA.HERBE, "minecraft:stone": MA.ROCHE, "minecraft:dirt": MA.TERRE,
                         "minecraft:podzol": MA.LITIERE, "minecraft:bedrock": MA.ROCHE}.get(str(q), MA.NEIGE if froid and not neige else MA.HERBE) for q in D["sol"]], np.uint8)
        T["mat"][n][F] = sol[D["isol"]][F]
        T["foret"][n][F] = 0
        if apres:
            oc = T["occupe"][n]
            oc[F] = np.where(R["route"][a], 1, np.where(R["bati"][a], 9, 7))[F]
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


def _hameaux():
    """Hameaux du plan remplacés par un ancien village : {id: (x, z, demi-côté du carré où plus rien de neuf n'est posé)}."""
    H = {q["id"]: q for q in HAMEAUX0}
    return {_lieu(n): (H[_lieu(n)]["x"], H[_lieu(n)]["z"], H[_lieu(n)]["r"] + 40) for n in VILLES if _lieu(n) in H}


def composer(villes):
    """[(fichier, VOIES, POSES)] de villes/ -> la même liste pour l'île greffée. Une ville reprise ne garde que ses raccords aux routes générales et, si elle
    en portait une, le bâtiment de sa salle à carte, reposé au bord de l'ancienne ville. Un hameau remplacé par un ancien village perd ses rues et ses maisons."""
    out, H = [], _hameaux()
    dans = lambda x, z: any(abs(x - a) < r and abs(z - b) < r for a, b, r in H.values())  # noqa: E731
    for n, l, p in villes:
        if reprise(n):
            l, p = voies(n), []
            q = annexe(n, villes)
            if q:
                l, p = l + q[0], [q[1]]
        elif H and n == "hameaux":
            l = [w for w in l if not dans(*np.mean(np.asarray(w["points"], float)[:, :2], axis=0))]
            p = [w for w in p if not dans(w[2], w[3])]
        out.append((n, l, p))
    l = [w for n in VILLES if _lieu(n) in H for w in voies(n)]
    if l:
        out.append(("anciens_villages", l, []))
    return out


# ------------------------------------------------------------------------------------------------ salles à carte
# Les seuls bâtiments neufs gardés dans une ville reprise : celui qui porte sa salle à carte (jeu.py, SALLES_VOULUES), reposé au bord de l'ancienne ville.
SALLES = {"aerodrome": "aero_hangar_charpente", "arctique": "arctique_labo_souterrain", "base_sentinelle": "sentinelle_depot_enterre", "belcourt": "sanatorium",
          "clairval": "ville_mairie", "port": "capitainerie", "prison": "prison_administration", "radio": "radio_labo", "silo": "silo_missile", "tcherno": "ville_commissariat"}


def _bord_rues(nom):
    """Cases de rue au bord de la ville reprise, en coordonnées de la nouvelle île : (x, z)."""
    v = VILLES[nom]
    a, _ = _fenetre(v)
    F = empreinte(nom)
    bord = F & ~nd.binary_erosion(F, iterations=3)
    rz, rx = np.nonzero(_resume()["route"][a] & bord)
    if not len(rz):                                                    # base sans rue (Arctique) : le bord libre de la base
        rz, rx = np.nonzero(bord & ~_resume()["bati"][a])
    return rx + v["boite"][0] + v["dx"], rz + v["boite"][1] + v["dz"]


def annexe(nom, villes):
    """([voies], pose) du bâtiment de la salle à carte d'une ville reprise, ou None : la place la plus plate au bord de l'ancienne ville, près d'une de ses rues,
    hors de l'eau, des routes, de la voie ferrée et des lieux voisins ; un bout de rue le relie à la ville."""
    k = "annexe_" + nom
    if k in _E:
        return _E[k]
    _E[k] = None
    bat = SALLES.get(nom)
    l = [q for n, _, p in villes if n == nom for q in p if q[0] == bat]
    F = empreinte(nom)
    if not bat or not l or not F.any():
        return None
    import registre as RG
    if not RG.TOUS:
        RG.charger()
    q = list(l[0])
    opts = {a: b for a, b in (q[5] if len(q) > 5 and q[5] else {}).items() if a not in ("y", "route", "chevauche")}
    from volume import VEC
    brut = RG.construire(bat, q[1], **opts)
    v = VILLES[nom]
    m = 240
    _, n = _fenetre(v)
    n = (slice(max(0, n[0].start - m), min(4096, n[0].stop + m)), slice(max(0, n[1].start - m), min(4096, n[1].stop + m)))
    h = np.load(ILE / "terrain" / "terrain.npz")["h"][n].astype(np.float32)
    mal = _couloirs()[n] | _rail()[n] | ~_sec()[n] | _reserve(_lieu(nom))[n]
    for n2, v2 in VILLES.items():                                      # toutes les greffes, celle-ci comprise
        w = np.zeros((4096, 4096), bool)
        w[_fenetre(v2)[1]] = empreinte(n2)
        mal |= nd.binary_dilation(w[n], iterations=5)
    liens = np.zeros((4096, 4096), bool)                               # les raccords de la ville aux routes générales passent avant
    for w in voies(nom):
        _trait(liens, w["points"], 9)
    mal |= liens[n]
    rx, rz = _bord_rues(nom)
    if not len(rx):
        return None
    rue = np.ones(h.shape, bool)
    rue[rz + DEMI - n[0].start, rx + DEMI - n[1].start] = False
    d, (iz, ix) = nd.distance_transform_edt(rue, return_indices=True)
    marge, mieux, cartes = 6, None, {}
    for quarts in range(4):                                            # les quatre sens : l'entrée principale regarde la ville
        vol = brut.tourne(quarts) if quarts else brut
        L, P = vol.l, vol.p
        if (L, P) not in cartes:
            ky, kx = P + 2 * marge, L + 2 * marge
            libre = nd.uniform_filter(mal.astype(np.float32), size=(ky, kx), mode="constant", cval=1.0) < 1e-6
            creux = nd.maximum_filter(h, size=(ky, kx)) - nd.minimum_filter(h, size=(ky, kx))
            cartes[L, P] = np.where(libre & (d < 200) & (creux <= 14), creux * 2.5 + np.maximum(d - (max(L, P) / 2 + 12), 0), 1e9), creux
        cout, creux = cartes[L, P]
        e = sorted(vol.notes.get("entrees", []), key=lambda e: not e.get("principale", True))
        face = VEC[e[0].get("face", "south")] if e else (0, 1)
        zz, xx = np.nonzero(cout < 1e9)
        if not len(zz):
            continue
        ex, ez = (e[0]["p"][0] - L / 2, e[0]["p"][2] - P / 2) if e else (0, 0)
        ux, uz = ix[zz, xx] - (xx + ex), iz[zz, xx] - (zz + ez)        # de l'entrée vers la rue la plus proche
        dos = 1 - (ux * face[0] + uz * face[1]) / np.maximum(np.hypot(ux, uz), 1)
        c = cout[zz, xx] + 25 * dos
        i = int(np.argmin(c))
        if mieux is None or c[i] < mieux[0]:
            mieux = (float(c[i]), quarts, vol, int(zz[i]), int(xx[i]), float(creux[zz[i], xx[i]]), e, face)
    if mieux is None:
        print("[anciennes] %s : aucune place pour %s (salle à carte) à moins de 200 blocs d'une rue" % (nom, bat))
        return None
    _, quarts, vol, cz, cx, pente, e, face = mieux
    L, P = vol.l, vol.p
    X, Z = cx + n[1].start - DEMI - L // 2, cz + n[0].start - DEMI - P // 2
    pose = [bat, q[1], int(X), int(Z), quarts, opts]
    voie = []
    if e:
        px, pz = e[0]["p"][0], e[0]["p"][2]
        k = {(0, -1): pz, (0, 1): P - 1 - pz, (-1, 0): px, (1, 0): L - 1 - px}[tuple(face)]       # de l'entrée au bord du bâtiment
        p0 = [X + px + face[0] * (k + 7), Z + pz + face[1] * (k + 7)]
        p1 = [X + px + face[0] * (k + 16), Z + pz + face[1] * (k + 16)]
        i = int(np.argmin(np.hypot(rx - p1[0], rz - p1[1])))
        voie = [{"classe": "rue", "points": [p0, p1, [int(rx[i]), int(rz[i])]]}]
    print("[anciennes] %s : %s (salle à carte) reposé en (%d, %d), tourné de %d quart(s), à %d blocs d'une rue, %d blocs de dénivelé" % (nom, bat, X, Z, quarts, d[cz, cx], pente))
    _E["annexe_" + nom] = (voie, pose)
    return voie, pose


# ------------------------------------------------------------------------------------------------ blocs
def _replanter(nom, v, D, F):
    """Un arbre modelé au pied de chaque ancien arbre : [(x, y, z, id)] dans la nouvelle île."""
    import _arbres3d as A3
    out = []
    g = np.random.default_rng(sum(map(ord, nom)))
    x0, z0 = v["boite"][0] + v["dx"], v["boite"][1] + v["dz"]
    for (x, z, y, h), es in zip(D["pieds"].tolist(), D["essences"].tolist()):
        if not F[z, x]:
            continue
        petit = es.startswith("petit_")                                # ancien arbrisseau : un jeune arbre de la même essence, ou le plus petit de l'espèce
        l = [e for e in (JEUNES.get(es[6:], ("jeune_tordu",)) if petit else ESPECES.get(es, ("tilleul",))) if e in A3.FICHES]
        if not l:
            continue
        e = l[int(g.integers(len(l)))]
        f = [i for i, q in enumerate(A3.FICHES[e]) if q["hauteur"] <= max(h + 5, 7)] or [int(np.argmin([q["hauteur"] for q in A3.FICHES[e]]))]
        if petit:
            f = [i for i in f if A3.FICHES[e][i]["hauteur"] <= max(h + 1, 5)] or [int(np.argmin([q["hauteur"] for q in A3.FICHES[e]]))]
        if es == "mort":                                               # forêt morte : un grand arbre mort debout, ni brûlé ni blanchi du désert
            f = [i for i in f if not A3.FICHES[e][i].get("brule") and A3.FICHES[e][i]["nom"] not in ("mort_6", "mort_10") and A3.FICHES[e][i]["hauteur"] >= 9] or f
        for dx, dy, dz, et in A3.blocs(e, f[int(g.integers(len(f)))], int(g.integers(4))):
            out.append((x0 + x + dx, y + v["dy"] + dy, z0 + z + dz, B.ID(et)))    # (y : le pied de l'ancien arbre, sur le sol ou sur un chemin)
    return np.array(out, np.int32).reshape(-1, 4)


def local3d(nom, r=120):
    """Les blocs repris autour du milieu de la ville : (A [y, z, x] numéro dans D["noms"] ou -1, y de la première tranche, z0, x0 de la fenêtre dans la boîte,
    milieu (z, x)), ou None."""
    v, D, F = VILLES[nom], donnees(nom), empreinte(nom)
    fz, fx = np.nonzero(F)
    if not len(fz):
        return None
    H, W = F.shape
    cz, cx = int(fz.mean()), int(fx.mean())
    z0, z1, x0, x1 = max(0, cz - r), min(H, cz + r), max(0, cx - r), min(W, cx + r)
    m = (D["pz"] >= z0) & (D["pz"] < z1) & (D["px"] >= x0) & (D["px"] < x1)
    if not m.any():
        return None
    bas = int(D["py"][m].min())
    A = np.full((int(D["py"][m].max()) - bas + 6, z1 - z0, x1 - x0), -1, np.int32)
    A[D["py"][m] - bas, D["pz"][m] - z0, D["px"][m] - x0] = D["pid"][m]
    return A, bas, z0, x0, (cz, cx)


def _recycleur(nom, v, D, F):
    """Place d'un recycleur de terrain dans une ville reprise : sur un trottoir (à défaut un sol plein, dehors), dos à un mur plein, face à la rue, loin d'une
    porte, au plus près du centre. Rend (x, y, z, face) dans la boîte de l'ancienne carte, ou None."""
    import recycleurs as RC
    a, _ = _fenetre(v)
    route = _resume()["route"][a] & F
    q = local3d(nom)
    if q is None:
        return None
    A, bas, z0, x0, (cz, cx) = q
    z1, x1 = z0 + A.shape[1], x0 + A.shape[2]
    nb = [str(q).split("[")[0] for q in D["noms"]]
    plein = np.array([bool(B.DEFS.get(b, {}).get("plein")) for b in nb] + [False])
    trottoir = np.array([b == "minecraft:smooth_stone" for b in nb] + [False])
    porte = np.array([("door" in b or "porte" in b or "gate" in b) for b in nb] + [False])
    base = D["base"]
    # le sol de chaque case : le dessus du pavé posé sur la terre (rue, trottoir, dalle), sinon la terre elle-même ; -1 : rien à ciel ouvert
    K = np.arange(A.shape[0])[:, None, None]
    yb = (base[z0:z1, x0:x1].astype(np.int32) + 1 - bas)[None]
    pave = np.take_along_axis(A, np.clip(yb, 0, A.shape[0] - 1), axis=0)[0]
    sol = np.where(pave == -1, yb[0], np.where(plein[pave], yb[0] + 1, -1))
    sol[((A >= 0) & (K >= sol[None])).any(0) | ~F[z0:z1, x0:x1] | (sol < 1) | (sol + 3 >= A.shape[0])] = -1
    mieux = None
    for z, x in zip(*np.nonzero(sol[3:-3, 3:-3] >= 0)):
        z, x = int(z) + 3, int(x) + 3                                  # indices dans la fenêtre
        y = int(sol[z, x])                                              # là où se pose la machine
        for face, (dx, dz) in RC.DEVANT.items():
            sx, sz = RC.DEVANT[RC.HORAIRE[face]]
            if sol[z + sz, x + sx] != y or not all(plein[A[y + k, c - dz, e - dx]] for c, e in ((z, x), (z + sz, x + sx)) for k in (0, 1)) \
                    or not all(sol[c + dz * k, e + dx * k] == y for c, e in ((z, x), (z + sz, x + sx)) for k in (1, 2)):
                continue
            if porte[A[y:y + 2, z - 3:z + 4, x - 3:x + 4]].any():
                continue
            d = float(np.hypot(x + x0 - cx, z + z0 - cz)) + (0 if trottoir[pave[z, x]] else 60 if pave[z, x] >= 0 else 120)      # un trottoir d'abord, puis un sol pavé
            if mieux is None or d < mieux[0]:
                mieux = (d, x + x0, y + bas, z + z0, face)
    return mieux and mieux[1:]


def recycleurs_voulus():
    """Villes reprises où recycleurs.py posait une machine dans un bâtiment neuf qui n'existe plus."""
    import recycleurs as RC
    return {z for b, z in RC.LIEUX if z in VILLES and not b.startswith("gare_")}


def _tient(D, m, noms):
    """Parmi les blocs repris (m), ceux qui tiennent à quelque chose : de proche en proche, même en diagonale, jusqu'au sol (ou à l'eau) de l'ancienne ville.
    Ce qui ne tenait qu'à un ancien arbre en blocs, retiré (branches en clôtures et murets, feuillage en trappes, portillons, dalles, lanternes), ne tient plus à
    rien : pas repris. Ce qui est accroché à un bâtiment (lampe sous un plafond, fil entre deux poteaux, enseigne, toit posé une demi-case au-dessus de ses
    poteaux) reste. Les lumières invisibles restent toujours et ne portent rien."""
    vide = np.array([q.split("[")[0] in ("minecraft:light", "minecraft:barrier", "minecraft:structure_void") for q in noms])[D["pid"]]
    i = np.flatnonzero(m & ~vide)
    if not len(i):
        return np.ones(len(m), bool)
    py, pz, px = D["py"][i].astype(np.int32), D["pz"][i].astype(np.int32), D["px"][i].astype(np.int32)
    y0 = int(py.min())
    V = np.zeros((int(py.max()) - y0 + 1,) + D["base"].shape, bool)
    V[py - y0, pz, px] = True
    lab, n = nd.label(V, structure=np.ones((3, 3, 3)))
    del V
    l = lab[py - y0, pz, px]
    del lab
    sol = np.maximum(D["base"], D["eau"]).astype(np.int32)[pz, px]      # dessus du sol, ou de l'eau d'un bassin
    tenu = np.zeros(n + 1, bool)
    tenu[l[py <= sol + 1]] = True
    out = np.ones(len(m), bool)
    out[i[~tenu[l]]] = False
    return out


def blocs():
    """{ville: [n, 4] (x, y, z, numéro de bloc)} : arbres replantés d'abord, puis l'ancienne ville par-dessus, sa neige, son recycleur."""
    import recycleurs as RC
    out = {}
    for nom, v in VILLES.items():
        D = donnees(nom)
        F = empreinte(nom)
        if not F.any():
            continue
        m = F[D["pz"], D["px"]]
        noms = [str(q) for q in D["noms"]]
        # petits arbres en blocs restés après l'extraction (couronne mince) : feuilles à 3 blocs du sol ou plus, hors d'un bâtiment, et le tronc dessous.
        # Les haies basses et les plantes des toits et des balcons restent.
        cl = np.array([lire.classe(q) for q in noms], np.uint8)[D["pid"]]
        dehors = ~_resume()["bati"][_fenetre(v)[0]][D["pz"], D["px"]]
        haut = D["py"].astype(np.int32) - D["base"][D["pz"], D["px"]].astype(np.int32)
        f = m & (cl == lire.C_FEUILLE) & (haut >= 3) & dehors
        col = np.zeros(F.shape, bool)
        col[D["pz"][f], D["px"][f]] = True
        col = nd.binary_dilation(col, iterations=1)
        m &= ~(f | ((cl == lire.C_TRONC) & dehors & col[D["pz"], D["px"]]))
        # rue gardée au pied d'un bâtiment non repris : ce qui ne tient pas au sol par la même colonne (bord de toit, enseigne, auvent) s'en va avec lui
        i = np.flatnonzero(m & _E["bord_" + nom][D["pz"], D["px"]])
        if len(i):
            c = D["pz"][i].astype(np.int64) * 8192 + D["px"][i]
            o = np.lexsort((D["py"][i], c))
            cs = c[o]
            debut = np.flatnonzero(np.r_[True, cs[1:] != cs[:-1]])
            rang = np.arange(len(o)) - np.repeat(debut, np.diff(np.r_[debut, len(o)])) + 1
            m[i[o[rang != haut[i[o]]]]] = False                        # le n-ième bloc de la colonne n'est pas à n blocs du sol : il y a un vide dessous
        m &= _tient(D, m, noms)
        _E["poses_" + nom] = m
        froid, neige = _climat(nom)
        if neige and not froid:                                         # ville de neige posée au chaud : plus de neige
            m &= ~np.array([q.split("[")[0] in ("minecraft:snow", "minecraft:powder_snow", "minecraft:ice", "minecraft:packed_ice") for q in noms])[D["pid"]]
        num = np.array([B.ID(q) for q in noms], np.int32)
        ox, oz = v["boite"][0] + v["dx"], v["boite"][1] + v["dz"]
        p = np.stack([D["px"][m].astype(np.int32) + ox, D["py"][m].astype(np.int32) + v["dy"], D["pz"][m].astype(np.int32) + oz, num[D["pid"][m]]], axis=1)
        plus = []
        if froid and not neige:                                         # ville verte posée dans le froid : une couche de neige sur les toits et les dessus pleins
            plein = np.array([bool(B.DEFS.get(q.split("[")[0], {}).get("plein")) for q in noms])
            rue = np.array([q.split("[")[0] in lire.ROUTE for q in noms])
            haut = np.full(F.shape, -999, np.int32)
            np.maximum.at(haut, (D["pz"][m], D["px"][m]), D["py"][m].astype(np.int32))
            t = m & (D["py"] == haut[D["pz"], D["px"]]) & plein[D["pid"]] & ~rue[D["pid"]]
            plus.append(np.stack([D["px"][t].astype(np.int32) + ox, D["py"][t].astype(np.int32) + v["dy"] + 1, D["pz"][t].astype(np.int32) + oz,
                                  np.full(int(t.sum()), B.ID("minecraft:snow[layers=1]"), np.int32)], axis=1))
        if nom in recycleurs_voulus():
            q = _recycleur(nom, v, D, F)
            if q:
                x, y, z, face = q
                sx, sz = RC.DEVANT[RC.HORAIRE[face]]
                plus.append(np.array([[x + ox, y + v["dy"], z + oz, B.ID("heraliz_quetes:recycleur_carte[facing=%s,marche=false]" % face)],
                                      [x + sx + ox, y + v["dy"], z + sz + oz, B.ID("heraliz_quetes:recycleur_carte_partie[facing=%s]" % face)]], np.int32))
                _E["rec_" + nom] = {"p": [x + ox, y + v["dy"], z + oz], "face": face}
            else:
                print("[anciennes] %s : aucune place pour le recycleur (trottoir contre un mur, face à la rue)" % nom)
        for x, z, y, n, r in D["doutes"].tolist():                     # amas de murets et de clôtures laissés dans le doute : dits à chaque plan
            if F[z, x]:
                print("[anciennes] %s : amas de murets laissé en (%d, %d, %d), %d blocs : %s" % (nom, x + ox, y + v["dy"], z + oz, n, DOUTES[r]))
        a = _replanter(nom, v, D, F)
        if len(a):                                                     # un arbre ne remplace jamais un bloc de la ville
            cle = lambda q: (q[:, 0].astype(np.int64) + 4096) * 2 ** 34 + (q[:, 1].astype(np.int64) + 64) * 2 ** 24 + q[:, 2] + 4096  # noqa: E731
            a = a[~np.isin(cle(a), cle(p))]
        out[nom] = np.concatenate([a, p] + plus)
    return out


def butin():
    """Meubles à fouiller repris, comme une entrée de sorties/poses.json par ville (à appeler après blocs() : le recycleur y est noté)."""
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
            q = (D["pid"] == i) & F[D["pz"], D["px"]] & _E.get("poses_" + nom, True)      # un meuble resté en l'air avec un ancien arbre n'est pas repris
            for x, y, z in zip(D["px"][q].tolist(), D["py"][q].tolist(), D["pz"][q].tolist()):
                l.append([x + v["boite"][0] + v["dx"], y + v["dy"], z + v["boite"][1] + v["dz"], b[13:]])
        notes = {"ancienne": v.get("ancienne", nom), "centre": centre(nom)}
        if "rec_" + nom in _E:
            notes["recycleur"] = [_E["rec_" + nom]]
        out.append({"nom": "ancienne_" + nom, "x": 0, "y": 0, "z": 0, "quarts": 0, "zone": _lieu(nom), "ville": nom, "genre": "petit", "taille": [0, 0, 0, 0], "loot": l, "notes": notes})
    return out


def centre(nom):
    """[x, z, rayon] de la ville reprise sur la nouvelle île : le milieu de ce qui est posé, et le rayon qui en tient neuf dixièmes."""
    v, F = VILLES[nom], empreinte(nom)
    fz, fx = np.nonzero(F)
    if not len(fz):
        q = ZONE0[_lieu(nom)]
        return [q["x"], q["z"], q["r"]]
    x, z = fx.mean() + v["boite"][0] + v["dx"], fz.mean() + v["boite"][1] + v["dz"]
    r = np.percentile(np.hypot(fx + v["boite"][0] + v["dx"] - x, fz + v["boite"][1] + v["dz"] - z), 90)
    return [int(round(x)), int(round(z)), int(round(r))]


def masques():
    """[(ville, x0, z0, cases posées [bool])] en coordonnées de la nouvelle île."""
    return [(n, v["boite"][0] + v["dx"], v["boite"][1] + v["dz"], empreinte(n)) for n, v in VILLES.items()]


def recentrer():
    """Le plan suit les villes et villages repris : centre et rayon de leur lieu (PLAN.ZONE, lu par niveaux.py et jeu.py : zones de loot, territoires, drapeaux,
    arrivées, noms sur la carte) deviennent ceux de ce qui est vraiment posé. À appeler une fois, quand les villes sont connues."""
    for nom in VILLES:
        q, c = PLAN.ZONE.get(_lieu(nom)), centre(nom)
        if q is not None and empreinte(nom).any():
            q["x"], q["z"] = c[0], c[1]
            q["r"] = int(min(ZONE0[q["id"]]["r"] * 1.3, max(ZONE0[q["id"]]["r"] * 0.7, c[2] + 20)))


def voies(nom):
    """Raccords : de chaque porte de la zone (où arrive une route générale) à la rue de l'ancienne ville la plus proche ; pour un village sans porte, de la
    route générale la plus proche à son chemin."""
    rx, rz = _bord_rues(nom)
    if not len(rx):
        return []
    out, res = [], _reseau()
    portes = [p for p in res.get("portes", ()) if p.get("zone") == _lieu(nom)]
    for p in portes:
        d = np.hypot(rx - p["x"], rz - p["z"])
        i = int(np.argmin(d))
        if 8 < d[i] < 300:
            c = np.radians(p.get("cap", 0))
            k = min(d[i] / 3, 40)
            out.append({"classe": "avenue" if p.get("classe") == "nationale" else "rue",
                        "points": [[p["x"], p["z"]], [round(p["x"] + np.cos(c) * k, 1), round(p["z"] + np.sin(c) * k, 1)], [int(rx[i]), int(rz[i])]]})
    if not portes:
        mieux = None
        for q in res.get("routes", ()):
            P = np.asarray(q["points"], float)[::4, :2]
            d = np.hypot(P[:, None, 0] - rx[None, ::3], P[:, None, 1] - rz[None, ::3])
            i, j = np.unravel_index(int(np.argmin(d)), d.shape)
            if mieux is None or d[i, j] < mieux[0]:
                mieux = (float(d[i, j]), P[i].tolist(), [int(rx[::3][j]), int(rz[::3][j])])
        if mieux and 6 < mieux[0] < 220:
            out.append({"classe": "chemin", "points": [mieux[1], mieux[2]]})
    return out


# ------------------------------------------------------------------------------------------------ calage
def _candidats(zo, nom, T, prises, L, pas=8):
    """Toutes les places essayées d'une ville : [(coût, dx, dz, dy, terre, au bord, part perdue, cases de rue sur la voie ferrée, distance)], les meilleures d'abord."""
    R = _resume()
    x0, z0, x1, z1 = zo["boite"]
    v = dict(zo, dx=0, dz=0, zone=nom)
    F, bat, C = empreinte0(v)
    a, _ = _fenetre(v)
    base = R["base"][a].astype(np.float32)
    rue = R["route"][a] & C
    q = ZONE0[zo.get("lieu", nom)]
    vx, vz = zo.get("vers", (q["x"], q["z"]))
    fz, fx = np.nonzero(C)
    cx, cz = x0 + int(fx.mean()), z0 + int(fz.mean())                  # le milieu du cœur se cale sur le milieu de sa nouvelle zone
    c, rail, res = _couloirs(), _rail(), _reserve(zo.get("lieu", nom))
    sec0, hh = T["_sec"], T["_h"]
    bord = C & ~nd.binary_erosion(C, iterations=3)
    batC = np.where(C, bat, 0)
    taille = np.bincount(batC.ravel())
    nC = C.sum()
    dedans = nd.binary_erosion(C, iterations=12)
    out = []
    for ex in range(-L, L + 1, pas):
        for ez in range(-L, L + 1, pas):
            X, Zn = x0 + vx - cx + ex + DEMI, z0 + vz - cz + ez + DEMI
            if X < 0 or Zn < 0 or X + F.shape[1] > 4096 or Zn + F.shape[0] > 4096:
                continue
            n = (slice(Zn, Zn + F.shape[0]), slice(X, X + F.shape[1]))
            sec = sec0[n]
            mal = C & (rail[n] | c[n] | ~sec | res[n] | prises[n])
            perdus = np.unique(batC[mal])
            perdu = (int(taille[perdus[perdus > 0]].sum()) + int((mal & (batC == 0)).sum())) / nC      # bâtiments entiers qui ne seraient pas repris, rues coupées
            if perdu > 0.30:
                continue
            bon = C & sec & ~mal
            ec = (hh[n] - base)[bon]
            dy = int(np.round(np.median(ec)))
            terre = float(np.abs(ec - dy).mean())
            eb = np.abs((hh[n] - base)[bord & bon] - dy) if (bord & bon).any() else np.array([terre])
            au_bord = float(eb.mean())
            pire = float(np.percentile(eb, 95))                        # le côté où la ville dépasse le plus du terrain : au-delà de 6 blocs, c'est une butte ou un trou
            coupe = int((rue & rail[n]).sum())
            cout = terre + 1.0 * au_bord + 0.8 * max(0.0, pire - 6) + 45 * perdu + 150 * float((dedans & ~sec).sum()) / nC      # une rivière ne traverse pas la ville (le bord de mer, lui, ne coûte que ce qu'il fait perdre) + 0.02 * coupe + 0.012 * float(np.hypot(ex, ez))
            out.append((cout, vx - cx + ex, vz - cz + ez, dy, terre, au_bord, perdu, coupe, float(np.hypot(ex, ez)), pire))
    return sorted(out)


def caler(noms=(), voir=0):
    """Place de chaque ville sur la nouvelle île. On cale le CŒUR de la ville (son plus gros morceau) : le moins de terre à déplacer, le moins possible de bâtiments
    perdus (ceux qui tomberaient dans l'eau, sur la voie ferrée, une gare, un lieu spécial ou chez une voisine ne sont pas repris), aucune rue coupée par la voie
    ferrée, aucun côté qui dépasse du terrain de plus de 6 blocs (ni butte ni trou : règle du 28/12), pas de rivière au milieu, et le plus près possible du centre de sa zone. Les morceaux à l'écart (faubourgs) suivent ; ceux qui tombent mal ne sont pas repris (empreinte).
    `voir` : montre aussi les meilleures autres places. Dans boites.json : "large" (jusqu'où chercher, 200 blocs), "vers" ([x, z] à viser au lieu du centre de la
    zone), "fixe" ([dx, dz] : place imposée, seul dy est calculé)."""
    T = dict(np.load(ILE / "terrain" / "terrain.npz"))
    T["_sec"], T["_h"] = T["eau"] <= T["h"], T["h"].astype(np.float32)
    zones = json.loads((ICI / "boites.json").read_text())
    prises = np.zeros((4096, 4096), bool)
    for nom in zones:
        if noms and nom not in noms and nom in VILLES:                  # déjà placée : sa place compte pour les suivantes
            prises[_fenetre(VILLES[nom])[1]] |= nd.binary_dilation(empreinte0(dict(VILLES[nom], zone=nom))[0], iterations=40)
    # les villes d'abord, les plus grandes en premier ; celles qu'on déplace loin de leur zone (« large » de plus de 300) passent après : elles ne prennent la place de personne
    ordre = sorted((n for n in zones if not noms or n in noms), key=lambda n: (_village(zones[n]), zones[n].get("large", 200) > 300,
                                                                               -(zones[n]["boite"][2] - zones[n]["boite"][0]) * (zones[n]["boite"][3] - zones[n]["boite"][1])))
    for nom in ordre:
        zo = zones[nom]
        l = _candidats(zo, nom, T, prises, zo.get("large", 200))
        if "fixe" in zo:
            l = [o for o in l if abs(o[1] - zo["fixe"][0]) <= 4 and abs(o[2] - zo["fixe"][1]) <= 4][:1]
        if not l:
            print("%-16s : aucune place, la ville n'est pas posée" % nom)
            VILLES.pop(nom, None)
            continue
        dit = lambda o: "place (%+5d, %+5d) dy %+3d : %4.1f blocs de terre en moyenne (%4.1f au bord, %4.1f au pire côté), %4.1f %% de la ville perdu, à %3d blocs du centre visé" \
            % (o[1], o[2], o[3], o[4], o[5], o[9], 100 * o[6], o[8])  # noqa: E731
        o = l[0]
        VILLES[nom] = {k: w for k, w in zo.items() if k in ("boite", "ancienne", "lieu")} | {"dx": int(o[1]), "dz": int(o[2]), "dy": int(o[3])}
        prises[_fenetre(VILLES[nom])[1]] |= nd.binary_dilation(empreinte0(dict(VILLES[nom], zone=nom))[0], iterations=40)
        print("%-16s %s" % (nom, dit(o)), flush=True)
        vus = [o]
        for o in l:
            if len(vus) > voir:
                break
            if all(np.hypot(o[1] - u[1], o[2] - u[2]) > 100 for u in vus):
                vus.append(o)
                print("%-16s   ou %s" % ("", dit(o)), flush=True)
    FICHIER.write_text(json.dumps({k: VILLES[k] for k in zones if k in VILLES}, indent=1))


if __name__ == "__main__":
    if sys.argv[1:2] == ["caler"]:
        caler([n for n in sys.argv[2:] if not n.isdigit()], voir=max([int(n) for n in sys.argv[2:] if n.isdigit()] or [0]))
    elif sys.argv[1:2] == ["extraire"]:
        for n in sys.argv[2:] or VILLES:
            print(n, extraire(n))
