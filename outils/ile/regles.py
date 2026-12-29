"""Règles générales de pose issues de la revue de logique du 29/12 (voir aussi enceinte.py et epaves.py).

soutenir(a, bas)   jamais de gravier ni de sable au-dessus du vide (règle du propriétaire ; dans le jeu ils tombent à la première mise à jour d'un bloc voisin, et
                   le toit descend dans la pièce) : une dalle haute se glisse dans la case d'air juste dessous (toit plat en gravier d'une gare, gravats d'un
                   plancher crevé, sol au-dessus d'une galerie). Sur un Volume à sa construction (`assembler.volume`), puis sur chaque région une fois tout posé.
"""
import numpy as np

import blocs as B

TOMBE = {"minecraft:gravel": "smooth_stone_slab[type=top,waterlogged=false]", "minecraft:sand": "sandstone_slab[type=top,waterlogged=false]",
         "minecraft:red_sand": "red_sandstone_slab[type=top,waterlogged=false]"}


def soutenir(a, bas=1):
    """a : blocs [y, z, x], modifié sur place ; bas : première couche où une dalle peut être glissée. Renvoie le nombre de dalles posées."""
    n = 0
    ids = {B.ID(k): B.ID(v) for k, v in TOMBE.items()}
    for y in range(max(bas, 0) + 1, a.shape[0]):
        c = a[y]
        for f, dalle in ids.items():
            m = c == f
            if m.any():
                m &= a[y - 1] <= 1
                if m.any():
                    a[y - 1][m] = dalle
                    n += int(m.sum())
    return n


# ------------------------------------------------------------------------------------------------ portes dégagées, meubles au mur (bâtiments fabriqués)
"""
degager(v)   rien contre une porte : l'objet posé dans la case devant ou derrière une porte (aux pieds ou à la tête) glisse d'une à trois cases, dos à un mur s'il
             en trouve un, sinon il est retiré ; de même l'objet à deux cases dans l'axe quand on ne peut pas le contourner (cul-de-sac), et la barrière plantée au
             pied de la porte. Une cabine de WC ou de douche d'une case reste (c'est une cabine).
adosser(v)   meubles à adosser (étagères, armoires, casiers, réfrigérateurs, lavabos…) et objets accrochés (meubles hauts, pharmacies, radiateurs, miroirs…) :
             de profil ou face au mur, ils sont tournés dos au mur ; un objet accroché sans aucun mur est retiré ; un meuble seul au milieu d'une pièce va contre
             le mur le plus proche (trois cases au plus). Un comptoir, des rayonnages dos à dos, une rangée de meubles restent.
Mêmes familles et même mesure que les contrôles du juge (revue/c1_portes.py, revue/c3_meubles.py, classement de revue/classes.py). Seulement les meubles d'une
colonne (une case au sol) : un meuble large mal tourné reste à corriger dans son bâtiment.
"""
import re  # noqa: E402
import sys  # noqa: E402
from pathlib import Path  # noqa: E402

DIR = [(0, -1), (1, 0), (0, 1), (-1, 0)]
FACES = ["north", "east", "south", "west"]
DESORDRE = re.compile(r"penche|tombe|renvers|casse|couche|brule|au_sol|eventre|vide_tombe|suspendu")
ACCROCHE = re.compile(r"^(cuisine_meuble_haut|cuisine_hotte|armoire_pharmacie|ecran_mural|tableau_.*|cadre_mural|horloge_murale|miroir_mural|radiateur_mural|extincteur_mural|telephone_mural|"
                      r"carte_murale_tactique|porte_serviettes|douche_murale|ratelier_mural|ratelier_vide|panneau_synoptique|panneau_cadrans|lanterne_orientale_murale|tag_mur)$")
DOS_AU_MUR = re.compile(r"^(etagere_.*|bibliotheque.*|armoire_.*|armoire|casier.*|classeur.*|refrigerateur.*|vaisselier|baie_serveurs.*|machine_a_laver|cuisine_meuble_bas|cuisine_evier|"
                        r"cuisine_plaques|meuble_tele|etabli_outils|commode|coffre_fort.*|lavabo.*|toilettes.*|photocopieur|distributeur.*|vitrine_refrigeree|frigo.*|congelateur.*)$")
AUTRES = re.compile(r"^(rayon_magasin.*|rayonnage.*|lit_.*|.*_bed|bureau_.*|pupitre_.*)$")
PREFIXE = re.compile(r"^(t\d+|[a-z]+\d)_")
BARRIERE = re.compile(r"_fence$|_wall$|:grillage|:barricade|:sacs_sable|:garde_corps|:balustrade")
GENE = re.compile(r":(gravats|tas_|carlingue_|sacs_sable|pneu)")          # tas ou morceau posé au pied d'une porte : on monte dessus, on ne passe plus sous le linteau
_K, _CL = [], {}


LIES = {"cote", "part", "partie", "bout", "part_role", "rang", "annexe", "poteau", "half"}      # propriétés qui lient un bloc à son voisin : jamais déplacé ni retiré seul


def _classe(i):
    """(catégorie, face, case, partie, plat ou mural, dessus) d'un identifiant, d'après le classement du juge (revue/classes.py)."""
    c = _CL.get(i)
    if c is None:
        if not _K:
            sys.path.insert(0, str(Path(__file__).resolve().parent / "revue"))
            import classes
            _K.append(classes)
        K = _K[0]
        K.charger([B.NOMS[i] if i > 1 else "minecraft:air"], Path(K.__file__).resolve().parent / "modeles.json")
        c = _CL[i] = (int(K.CAT[0]), int(K.FACE[0]), int(K.CASE[0]), bool(K.PARTIE[0]), bool(K.MURAL[0] or K.PLAT[0] or K.PLAFOND[0]), float(K.TOP[0]))
    return c


class _Vue:
    """Un Volume lu comme le juge lit le monde."""

    def __init__(s, v):
        s.v, s.K = v, None
        _classe(1)
        s.K = _K[0]

    def i(s, x, y, z):
        v = s.v
        return int(v.a[y + v.cave, z, x]) if 0 <= x < v.l and 0 <= z < v.p and 0 <= y + v.cave < v.a.shape[0] else 0

    def nature(s, x, y, z):
        c = _classe(s.i(x, y, z))
        K = s.K
        if c[0] in (K.PLEIN, K.CLOTURE) or (c[0] == K.BAS and c[5] >= 0.75):
            return "mur"
        return "meuble" if c[0] == K.OBJET else "porte" if c[0] == K.PORTE else "vide"

    def passe(s, x, y, z):
        K = s.K
        return _classe(s.i(x, y, z))[0] in (K.VIDE, K.PORTE, K.ECHELLE, K.EAU, K.ARBRE)

    def objet(s, x, y, z):
        """L'objet entier qui tient cette case : {cases, origine, base, nom, face, colonne} ; None si ce n'est pas un objet."""
        from volume import CONT, cellule
        i = s.i(x, y, z)
        if i <= 1:
            return None
        b, pr = B.decouper(B.NOMS[i])
        if b == "heraliz_loot:partie":
            x, y, z = x - (int(pr["dx"]) - 3), y - int(pr["dy"]), z - (int(pr["dz"]) - 3)
            i = s.i(x, y, z)
            b, pr = B.decouper(B.NOMS[i]) if i > 1 else ("", {})
            if not b.startswith("heraliz_loot:") or b.endswith(":partie"):
                return None
        if LIES & set(pr) and not b.startswith("heraliz_loot:"):       # moitié d'un objet en deux blocs (lit de prison, lit superposé, lit du jeu…) : on n'y touche pas
            return None
        f = pr.get("facing", "south")
        if b.startswith("heraliz_loot:"):
            n = b[13:]
            cel = [tuple(k) for k in CONT.get(n, {}).get("cellules", [[0, 0, 0]])]
            cases = [(x + q[0], y + q[1], z + q[2]) for q in (cellule(k, f) for k in cel)]
            cases = [c for c in cases if c == (x, y, z) or B.base(s.i(*c)) == "heraliz_loot:partie"] if all(s.i(*c) > 1 for c in cases[:1]) else [(x, y, z)]
            return dict(cases=cases, origine=(x, y, z), base=b, nom=PREFIXE.sub("", n), face=f, colonne=all(k[0] == 0 and k[2] == 0 for k in cel), cont=n)
        if b.startswith("heraliz_decors:"):
            t = (B.PREVUS.get(b) or {}).get("taille") or [1, 1, 1]
            cd = [(a, j, -k) for j in range(t[1]) for k in range(t[2]) for a in range(t[0])]
            k = int(pr.get("case", 0)) + 10 * int(pr.get("dizaine", 0)) if "case" in pr else 0
            if k < len(cd):
                o = cellule(cd[k], f)
                x, y, z = x - o[0], y - o[1], z - o[2]
            cases = [c for c in ((x + q[0], y + q[1], z + q[2]) for q in (cellule(e, f) for e in cd)) if B.base(s.i(*c)) == b] or [(x, y, z)]
            return dict(cases=cases, origine=(x, y, z), base=b, nom=b[15:], face=f, colonne=t[0] == 1 and t[2] == 1 and "partie" not in pr, cont=None)
        return dict(cases=[(x, y, z)], origine=(x, y, z), base=b, nom=b.partition(":")[2], face=f, colonne=True, cont=None)

    def retirer(s, o):
        v = s.v
        for x, y, z in o["cases"]:
            v.a[y + v.cave, z, x] = 1
            v.donnees.pop((x, y, z), None)
        v.loot[:] = [q for q in v.loot if tuple(q[:3]) not in set(o["cases"])]

    def tourner(s, o, face):
        v = s.v
        for x, y, z in o["cases"]:
            n, pr = B.decouper(B.NOMS[s.i(x, y, z)])
            if "facing" in pr:
                v.a[y + v.cave, z, x] = B.ID(B.ecrire(n, dict(pr, facing=face)))
        o["face"] = face

    def bouger(s, o, dx, dz):
        v = s.v
        ids = [(c, s.i(*c)) for c in o["cases"]]
        for (x, y, z), _ in ids:
            v.a[y + v.cave, z, x] = 1
        for (x, y, z), i in ids:
            v.a[y + v.cave, z + dz, x + dx] = i
            if (x, y, z) in v.donnees:
                v.donnees[(x + dx, y, z + dz)] = v.donnees.pop((x, y, z))
        anc = set(o["cases"])
        v.loot[:] = [(q[0] + dx, q[1], q[2] + dz) + tuple(q[3:]) if tuple(q[:3]) in anc else q for q in v.loot]
        o["cases"] = [(x + dx, y, z + dz) for x, y, z in o["cases"]]
        o["origine"] = (o["origine"][0] + dx, o["origine"][1], o["origine"][2] + dz)

    def murs(s, o, cases=None):
        """Part de mur de chaque côté (nord, est, sud, ouest) d'un objet."""
        cases = cases or o["cases"]
        return [sum(s.nature(x + dx, y, z + dz) == "mur" for x, y, z in cases) / len(cases) for dx, dz in DIR]

    def place(s, o, interdit, loin=3):
        """Case libre la plus proche (à pied, `loin` cases au plus) où l'objet tient, de préférence contre un mur : (dx, dz, face ou None)."""
        x0, _, z0 = o["origine"]
        ys = sorted({c[1] for c in o["cases"]})
        vus, file, sans_mur = {(x0, z0)}, [(x0, z0, 0)], None
        while file:
            x, z, d = file.pop(0)
            for dx, dz in DIR:
                X, Z = x + dx, z + dz
                if (X, Z) in vus or not (0 < X < s.v.l - 1 and 0 < Z < s.v.p - 1):
                    continue
                vus.add((X, Z))
                if any(s.i(X, y, Z) > 1 for y in ys) or s.i(X, ys[-1] + 1, Z) > 1 and len(ys) == 1 and not s.passe(X, ys[-1] + 1, Z) or s.nature(X, ys[0] - 1, Z) != "mur":
                    continue
                if d + 1 < loin:
                    file.append((X, Z, d + 1))
                if (X, ys[0], Z) in interdit:
                    continue
                m = s.murs(o, [(X, y, Z) for y in ys])
                for k in (0, 1, 2, 3):
                    if m[k] >= 0.5 and m[(k + 2) % 4] < 0.99:
                        return X - x0, Z - z0, FACES[(k + 2) % 4]
                if sans_mur is None:
                    sans_mur = (X - x0, Z - z0, None)
        return sans_mur


def _famille(o):
    n = o["nom"]
    if DESORDRE.search(n) or n == "casier_peche" or AUTRES.search(n):
        return None
    return "accroche" if ACCROCHE.search(n) else "dos" if DOS_AU_MUR.search(n) else None


def degager(v):
    """Rien contre une porte. Renvoie {glissés, retirés, barrières}."""
    s = _Vue(v)
    K = s.K
    bilan = {"glisses": 0, "retires": 0, "barrieres": 0}
    portes = []
    for y, z, x in np.argwhere(v.a > 1):
        i = int(v.a[y, z, x])
        c = _classe(i)
        n = B.NOMS[i]
        if c[0] == K.PORTE and c[1] >= 0 and "half=lower" in n and ("door" in n or "porte_" in n) and "trapdoor" not in n:
            portes.append((int(x), int(y) - v.cave, int(z), c[1]))
    if not portes:
        return bilan
    interdit = set()
    for x, y, z, f in portes:
        dx, dz = DIR[f]
        for k in (-2, -1, 1, 2):
            interdit |= {(x + k * dx, y, z + k * dz), (x + k * dx, y + 1, z + k * dz)}

    def oter(c, loin=3):
        o = s.objet(*c)
        if o is None or "toilettes" in o["nom"] or "douche" in o["nom"]:
            return
        p = s.place(o, interdit, loin) if o["colonne"] else None
        if p:
            s.bouger(o, p[0], p[1])
            if p[2]:
                s.tourner(o, p[2])
            bilan["glisses"] += 1
        else:
            s.retirer(o)
            bilan["retires"] += 1
    for x, y, z, f in portes:
        dx, dz = DIR[f]
        for sg in (1, -1):
            ax, az = x + sg * dx, z + sg * dz
            cp, ct = _classe(s.i(ax, y, az))[0], _classe(s.i(ax, y + 1, az))[0]
            if cp == K.OBJET or ct == K.OBJET:                         # même derrière un seul battant d'une porte double (casier de `aero_carburant`)
                oter((ax, y, az) if cp == K.OBJET else (ax, y + 1, az))
                continue
            if (cp == K.CLOTURE and BARRIERE.search(B.base(s.i(ax, y, az))) or cp == K.PLEIN and GENE.search(B.base(s.i(ax, y, az)))) and s.passe(ax, y + 1, az):
                v.a[y + v.cave, az, ax] = 1
                bilan["barrieres"] += 1
                continue
            if not (s.passe(ax, y, az) and s.passe(ax, y + 1, az)):
                continue
            bx, bz = x + 2 * sg * dx, z + 2 * sg * dz
            for c in ((bx, y, bz), (bx, y + 1, bz)):
                if _classe(s.i(*c))[0] == K.OBJET and not any(s.passe(lx, y, lz) and s.passe(lx, y + 1, lz) for lx, lz in ((ax + dz, az + dx), (ax - dz, az - dx))):
                    o = s.objet(*c)
                    if o and not ("toilettes" in o["nom"] or "douche" in o["nom"] or "lavabo" in o["nom"]):
                        oter(c)
                    break
    return bilan


def adosser(v):
    """Meubles dos au mur, objets accrochés à un mur. Renvoie {tournés, déplacés, retirés, laissés}."""
    s = _Vue(v)
    K = s.K
    bilan = {"tournes": 0, "deplaces": 0, "retires": 0, "laisses": 0}
    plein = v.a > 1
    couvert = np.zeros(plein.shape, bool)                              # quelque chose de plein au-dessus : dedans
    couvert[:-1] = np.logical_or.accumulate(plein[::-1], axis=0)[::-1][1:]
    portes = set()
    for y, z, x in np.argwhere(plein):
        c = _classe(int(v.a[y, z, x]))
        if c[0] == K.PORTE and c[1] >= 0:
            dx, dz = DIR[c[1]]
            for k in (-2, -1, 1, 2):
                portes.add((int(x) + k * dx, int(y) - v.cave, int(z) + k * dz))
                portes.add((int(x) + k * dx, int(y) - v.cave - 1, int(z) + k * dz))
    vus = set()
    for y, z, x in np.argwhere(plein):
        i = int(v.a[y, z, x])
        c = _classe(i)
        b = B.base(i)
        if c[3] or c[1] < 0 or not b.startswith(("heraliz_decors:", "heraliz_loot:")) or (c[0] != K.OBJET and not c[4]):
            continue
        o = s.objet(int(x), int(y) - v.cave, int(z))
        if o is None or o["origine"] in vus:
            continue
        vus.add(o["origine"])
        g = _famille(o)
        if g is None:
            continue
        if not o["colonne"]:
            continue
        haut = max(q[1] for q in o["cases"])
        if g != "accroche" and not couvert[haut + v.cave, o["origine"][2], o["origine"][0]]:
            continue
        m = s.murs(o)
        f = FACES.index(o["face"])
        dos = (f + 2) % 4
        if m[dos] >= 0.5:
            continue
        bx, bz = DIR[dos]
        if g != "accroche" and sum(s.nature(q[0] + bx, q[1], q[2] + bz) in ("mur", "meuble") for q in o["cases"]) / len(o["cases"]) >= 0.5:
            continue                                                   # dos à un autre meuble
        choix = [k for k in ((f + 1) % 4, (f + 3) % 4, f) if m[k] >= 0.5 and (g == "accroche" or m[(k + 2) % 4] < 0.99)]
        if choix:
            s.tourner(o, FACES[(choix[0] + 2) % 4])
            bilan["tournes"] += 1
            continue
        if g == "accroche":
            x0, y0, z0 = o["origine"]
            if o["nom"] == "cuisine_hotte" and "cuisine_" in B.base(s.i(x0, y0 - 1, z0)):
                continue
            s.retirer(o)
            bilan["retires"] += 1
            continue
        gx, gz = DIR[(f + 1) % 4]
        if any(s.nature(q[0] + gx * e, q[1], q[2] + gz * e) == "meuble" for q in o["cases"] for e in (1, -1)):
            continue                                                   # une rangée (rayonnage, îlot, travée) : voulu
        p = s.place(o, portes, 4)
        if p and p[2]:
            s.bouger(o, p[0], p[1])
            s.tourner(o, p[2])
            bilan["deplaces"] += 1
        else:
            bilan["laisses"] += 1
    return bilan


COUPABLES = re.compile(r"^heraliz_decors:(transat|panneau_virage|panneau_stop|panneau_direction|panneau_ville|balise_polaire|banc_parc.*|abribus|table_pique_nique)$")


# ------------------------------------------------------------------------------------------------ marche d'accès devant la porte d'un ancien bâtiment
def seuils(P, zone):
    """Devant la porte d'entrée de chaque ancien bâtiment posé, là où la rue passe plus haut que le seuil : la couche de pavés ou de trottoir posée en plus sur le
    bloc de la rue est retirée (il reste une marche d'un bloc), et une dalle sert de demi-marche entre le seuil et la rue. Même lecture que le contrôle
    `anciennes/essai_ville.py ile anciens portes`. Rend les points [n, 4] à poser en dernier."""
    from volume import VEC
    import _urbain as U

    def nom(i):
        return B.NOMS[i].partition("[")[0] if 2 <= i < len(B.NOMS) else ""

    def libre(i):
        n = nom(i)
        return n == "" or not B.DEFS.get(n, {}).get("dur", True) or n.endswith(("_door", "_carpet", ":light", ":jonchee", ":tache_sang")) or ":porte_" in n
    pts = []
    for p in P["poses"]:
        if not p["nom"].startswith("ancien_"):
            continue
        f = U.fiche(p["nom"], p["graine"], p["quarts"], {k: w for k, w in p["opts"].items() if k not in ("chevauche", "route", "y", "recycleur")})
        if not f.entrees or not f.notes.get("entrees"):
            continue
        ex, ez, face, _ = f.entrees[0]
        dx, dz = VEC[face]
        X, Z, L = p["x"] + int(ex), p["z"] + int(ez), p["y"] + int(f.notes["entrees"][0]["p"][1]) + 64
        A, _ = zone(P, X - 4, Z - 4, 9, 9, False)
        hauts = []
        for j in (1, 2):
            col = A[:, 4 + dz * j, 4 + dx * j]
            t = L + 1
            while t > L - 4 and libre(int(col[t])):
                t -= 1
            if t - (L - 1) == 2 and ":couche_" in nom(int(col[t])) and libre(int(col[t + 1])) and libre(int(col[t + 2])) and not libre(int(col[t - 1])):
                pts.append((X + dx * j, t - 64, Z + dz * j, 1))        # la couche en plus : retirée
                t -= 1
            hauts.append(t - (L - 1))
        if hauts == [0, 1] and int(A[L, 4 + dz, 4 + dx]) <= 1 and int(A[L + 1, 4 + dz, 4 + dx]) <= 1 and int(A[L + 2, 4 + dz, 4 + dx]) <= 1:
            pts.append((X + dx, L - 64, Z + dz, B.ID("minecraft:stone_brick_slab[type=bottom,waterlogged=false]")))      # demi-marche
    return np.asarray(pts, np.int64).reshape(-1, 4)


# ------------------------------------------------------------------------------------------------ dehors : dernier filet à l'écriture d'une région
def dehors(A):
    """Sur les blocs assemblés A[y, z, x] d'une région : un lampadaire coupé par autre chose (sans pied ou sans tête) est retiré en entier, sauf les mâts
    d'éclairage de six fûts ou plus ; un panneau de ville ou
    publicitaire planté au milieu de la chaussée (de l'asphalte dessous et tout autour) aussi. Rend (lampadaires, panneaux) retirés."""
    import scipy.ndimage as nd
    n = len(B.NOMS)
    base = np.array([q.partition("[")[0] for q in B.NOMS], object)
    lamp = np.array([b.startswith("heralisz_utils:lampadaire_") for b in base])
    if not lamp.any() and not any("panneau_" in b or "transat" in b or "banc_parc" in b or "tag_mur" in b or "boite_lettres" in b or "balise_" in b for b in base):
        return 0, 0
    pied = np.array([b == "heralisz_utils:lampadaire_pied" for b in base])
    tete = np.array([b.startswith("heralisz_utils:lampadaire_tete") for b in base])
    L = lamp[A]
    nl = 0
    if L.any():
        bas = L & ~np.concatenate([np.zeros((1,) + L.shape[1:], bool), L[:-1]])      # premier bloc de chaque fût
        for y, z, x in np.argwhere(bas):
            h = y
            while h + 1 < A.shape[0] and L[h + 1, z, x]:
                h += 1
            if h - y + 1 >= 6 and not pied[A[y:h + 1, z, x]].any() and not tete[A[y:h + 1, z, x]].any():
                continue                                                 # un mât d'éclairage fait de fûts seuls (aérodrome) : ce n'est pas un lampadaire de rue
            if not (pied[A[y, z, x]] and tete[A[h, z, x]]):
                A[y:h + 1, z, x] = 1
                nl += 1
    # tag peint sur une façade, avec le mur du bâtiment voisin à une case devant lui : on ne le voit jamais -> retiré
    tags = [int(i) for i in np.unique(A) if i > 1 and base[int(i)] == "heraliz_decors:tag_mur"]
    if tags:
        plein_ = np.array([bool(B.DEFS.get(b, {}).get("plein")) for b in base])
        for i in tags:
            f = B.decouper(B.NOMS[i])[1].get("facing")
            if f not in FACES:
                continue
            dx, dz = DIR[FACES.index(f)]
            for y, z, x in np.argwhere(A == i):
                if 0 <= z + dz < A.shape[1] and 0 <= x + dx < A.shape[2] and plein_[A[y, z + dz, x + dx]]:
                    A[y, z, x] = 1
                    nl += 1
    # mobilier de rue d'une case : en l'air, ou une boîte aux lettres plantée sur l'asphalte -> retiré
    petit = np.array([b in ("heraliz_decors:banc_parc", "heraliz_decors:poubelle_ville", "heraliz_decors:boite_lettres_pied") for b in base])
    boite = np.array([b == "heraliz_decors:boite_lettres_pied" for b in base])
    asph0 = np.array(["asphalte" in b for b in base])
    for y, z, x in np.argwhere(petit[A]):
        if y >= 1 and (A[y - 1, z, x] <= 1 or boite[A[y, z, x]] and asph0[A[y - 1, z, x]]):
            A[y, z, x] = 1
            nl += 1
    # objet de rue en plusieurs cases coupé par autre chose (un transat sous une marche de pierre, un panneau dans une haie) : ses restes sont retirés
    from volume import cellule
    coupe = {}
    for i in np.unique(A):
        i = int(i)
        if i > 1 and COUPABLES.match(base[i]):
            bb, pr = B.decouper(B.NOMS[i])
            t = (B.PREVUS.get(bb) or {}).get("taille") or [1, 1, 1]
            if "case" in pr and t[0] * t[1] * t[2] > 1:
                coupe[i] = (bb, pr.get("facing", "south"), int(pr["case"]) + 10 * int(pr.get("dizaine", 0)), t)
    faits = set()
    for i, (bb, f, k, t) in coupe.items():
        cd = [cellule((a, j, -q), f) for j in range(t[1]) for q in range(t[2]) for a in range(t[0])]
        if k >= len(cd):
            continue
        for y, z, x in np.argwhere(A == i):
            o = (int(x) - cd[k][0], int(y) - cd[k][1], int(z) - cd[k][2])
            if (o, bb) in faits:
                continue
            faits.add((o, bb))
            cases = [(o[1] + d[1], o[2] + d[2], o[0] + d[0]) for d in cd]
            if any(not (0 <= c[0] < A.shape[0] and 0 <= c[1] < A.shape[1] and 0 <= c[2] < A.shape[2]) for c in cases):
                continue                                                 # à cheval sur deux régions : on ne juge pas
            la = [c for c in cases if A[c] > 1 and base[A[c]] == bb]
            if len(la) < len(cases) and any(A[c] > 1 for c in cases if c not in la):
                for c in la:
                    A[c] = 1
                nl += 1
    pan = np.array([b in ("heraliz_decors:panneau_ville", "heraliz_decors:panneau_publicitaire") for b in base])
    asph = np.array(["asphalte" in b for b in base])
    Pn = pan[A]
    npan = 0
    if Pn.any():
        lab, k = nd.label(Pn, np.ones((3, 3, 3)))
        for i, s in enumerate(nd.find_objects(lab), 1):
            m = lab[s] == i
            y0 = s[0].start
            zz, xx = np.nonzero(m[0])
            zz, xx = zz + s[1].start, xx + s[2].start
            def route(z, x):                                         # de l'asphalte à cette case, un bloc plus haut ou plus bas compris (rue en pente)
                return 0 <= z < A.shape[1] and 0 <= x < A.shape[2] and y0 >= 2 and asph[A[y0 - 2:y0 + 2, z, x]].any()
            if len(zz) and all(route(z, x) and all(route(z + a, x + b) for a, b in ((2, 0), (-2, 0), (0, 2), (0, -2))) for z, x in zip(zz, xx)):
                A[s][m] = 1
                npan += 1
    return nl, npan
