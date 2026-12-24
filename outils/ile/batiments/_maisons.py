"""Aides des maisons : plans en texte, double peau (façade + doublage par pièce), fenêtres en retrait, toits, lucarnes, cheminées, jardins."""
import json

import blocs as B
from blocs import avec, etat, NOMS
from volume import VEC, OPP, DROITE, GAUCHE, CONT


def st(m, f, h="bottom"):
    return "%s[facing=%s,half=%s]" % (m, f, h)


def sl(m, t="bottom"):
    return "%s[type=%s]" % (m, t)


class Mat:
    """Une matière de toit ou d'accent : bloc plein, escalier, dalle."""
    def __init__(s, plein, esc=None, dalle=None):
        s.p, s.e, s.d = plein, esc or plein + "_stairs", dalle or plein + "_slab"


ARDOISE = Mat("deepslate_tiles", "deepslate_tile_stairs", "deepslate_tile_slab")
BARDEAU = Mat("acacia_planks", "acacia_stairs", "acacia_slab")                       # bardeaux gris
LAUZE = Mat("polished_andesite")
BRUN = Mat("dark_oak_planks", "dark_oak_stairs", "dark_oak_slab")                    # tuiles de bois brunes
ZINC = Mat("polished_deepslate")
BITUME = Mat("smooth_red_sandstone")
NOIR = Mat("crimson_planks", "crimson_stairs", "crimson_slab")                       # planches noircies
SOMBRE = Mat("nether_bricks", "nether_brick_stairs", "nether_brick_slab")            # tuile presque noire
TERRE = Mat("mud_bricks", "mud_brick_stairs", "mud_brick_slab")                      # tuile brun clair
PIERRE = Mat("stone_bricks", "stone_brick_stairs", "stone_brick_slab")
TUILE_BRUNE = Mat("d:tuile_brune", "d:tuile_brune_escalier", "d:tuile_brune_dalle")
TUILE_GRISE = Mat("d:tuile_grise", "d:tuile_grise_escalier", "d:tuile_grise_dalle")
ARGENT = Mat("d:bardeau", "d:bardeau_escalier", "d:bardeau_dalle")                   # bardeaux de bois gris argenté
TOLE = Mat("d:tole_grise", "d:tole_grise_escalier", "d:tole_grise_dalle")
CHAUME = Mat("d:chaume", "d:chaume_escalier", "d:chaume_dalle")
CARREAUX = ("d:carrelage_blanc", "d:carrelage_vert", "d:lambris_blanc")                # murs de salle de bain et de cuisine : jamais sur une cloison de couloir
CHENE = Mat("oak_planks", "oak_stairs", "oak_slab")
SAPIN = Mat("spruce_planks", "spruce_stairs", "spruce_slab")


class Pal:
    """Une façade : un mur, un soubassement, un encadrement ; un toit ; un bois pour les menuiseries."""
    def __init__(s, mur, soub, enc, toit, volet=None, porte="dark_oak_door", bois="dark_oak", cloison="white_concrete", plancher="oak_planks", vitre="glass_pane",
                 use=None, soub_use=None, chainage=True, appui="stone_brick_slab", hsoub=1):
        s.__dict__.update({k: v for k, v in locals().items() if k != "s"})


MURS = "#wWhEGB"
STRUCT = "#|.wWhDEOoGrv,<>^V :B"


class Etage:
    """Étage en texte : lignes = z (nord en haut), colonnes = x ; le contour « # » est la peau INTÉRIEURE, la façade est ajoutée autour (double=True).
      # mur   | cloison   : cloison carrelée   . plancher   w fenêtre (2 de haut)   W baie (3 de haut)   h petite fenêtre haute   B fenêtre bouchée
      E porte d'entrée   D porte intérieure   O passage   o grande ouverture   G porte de garage   v trémie   r garde-corps
      < > ^ V marches (sens de la montée)   , dehors   autres signes : meubles (table m)
      pieces : [(nom, x0, z0, x1, z1, sol, mur)] en cases du plan."""

    def __init__(s, v, x0, z0, y, g, p, h=4, m=None, pieces=(), portes=None, double=True, porte_int="bamboo_door", marches="oak_stairs", mur=None, cloison2="d:carrelage_blanc",
                 base=None, volets=True, bande=None, hf=2):
        s.v, s.x0, s.z0, s.y, s.p, s.h, s.m, s.pieces, s.portes, s.double = v, x0, z0, y, p, h, m or {}, pieces, portes or {}, double
        s.porte_int, s.marches, s.mur, s.cloison2, s.base, s.volets, s.bande, s.hf = porte_int, marches, mur or p.mur, cloison2, base, volets, bande, hf
        L = max(len(k) for k in g)
        s.g = [k.ljust(L) for k in g]
        s.L, s.P = L, len(g)
        s._gros()
        s._ouvertures()

    def c(s, i, j):
        return s.g[j][i] if 0 <= i < s.L and 0 <= j < s.P else " "

    def piece_de(s, i, j):
        for q in s.pieces:
            if q[1] <= i <= q[3] and q[2] <= j <= q[4]:
                return q
        return None

    def dehors(s, i, j):
        """Côté extérieur d'une case du contour."""
        for f in ("south", "north", "east", "west"):
            dx, dz = VEC[f]
            if s.c(i + dx, j + dz) in " ," and s.c(i - dx, j - dz) not in " ,":
                return f
        return "south"

    def _gros(s):
        v, y, h, p = s.v, s.y, s.h, s.p
        s.ext = {}                                                       # cases de façade -> « angle » ou non
        for j in range(-1, s.P + 1):
            for i in range(-1, s.L + 1):
                k = s.c(i, j)
                x, z = s.x0 + i, s.z0 + j
                if k in " ,":
                    if s.double and any(s.c(i + a, j + b) in MURS and s.c(i + a, j + b) != " " for a in (-1, 0, 1) for b in (-1, 0, 1)):
                        voisins = [f for f in VEC if s.c(i + VEC[f][0], j + VEC[f][1]) in MURS and s.c(i + VEC[f][0], j + VEC[f][1]) != " "]
                        s.ext[i, j] = not voisins
                    continue
                q = s.piece_de(i, j)
                if k in MURS:
                    e = None
                    if s.double:
                        for a, b in list(VEC.values()) + [(1, 1), (1, -1), (-1, 1), (-1, -1)]:
                            r = s.c(i + a, j + b) not in MURS + " ," and s.piece_de(i + a, j + b)
                            if r and len(r) > 6 and r[6]:
                                e = r[6]
                                break
                        s._paroi(x, y, z, e)
                        v.pose(x, y, z, p.plancher if y > 0 else "stone_bricks")
                    else:
                        s.ext[i, j] = sum(s.c(i + a, j + b) in " ," for a, b in VEC.values()) >= 2
                elif k in "|:DO":
                    v.pose(x, y, z, p.plancher)
                    e = None
                    if k == ":":
                        e = s.cloison2
                    elif k == "|":                                       # papier peint entre deux chambres ; côté couloir (pièce sans papier) : cloison unie
                        r = [q_ for q_ in (s.c(i + a, j + b) not in MURS + " ,|:DO" and s.piece_de(i + a, j + b) for a, b in VEC.values()) if q_]
                        m_ = [q_[6] for q_ in r if len(q_) > 6 and q_[6] and q_[6] not in CARREAUX]
                        if m_ and all(len(q_) > 6 and q_[6] for q_ in r):
                            e = m_[0]
                    s._paroi(x, y, z, e)
                elif k == "v":
                    v.boite(x, y, z, x, y + h - 1, z, "air")
                else:
                    fond = q[5] if q and q[5] else p.plancher
                    v.pose(x, y, z, "d:carrelage_blanc" if y > 1 and fond in ("d:carrelage_damier", "d:carrelage_vert") else fond)       # vu d'en dessous, un carrelage de couleur fait un drôle de plafond
                    v.boite(x, y + 1, z, x, y + h - 1, z, "air")
        for (i, j), angle in s.ext.items():
            x, z = s.x0 + i, s.z0 + j
            for q in range(y, y + h):
                e = s.mur
                if q <= (p.hsoub if s.base is None else s.base):
                    e = p.soub
                elif angle and p.chainage and p.enc:
                    e = p.enc
                elif s.bande and q == y:
                    e = s.bande
                v.pose(x, q, z, e)

    def _paroi(s, x, y, z, e):
        """Paroi intérieure d'une case, du plancher au plafond ; e : matière, ou (bas, haut) pour un soubassement en lambris."""
        e = e or s.p.cloison
        bas, haut = e if isinstance(e, tuple) else (e, e)
        s.v.boite(x, y + 1, z, x, y + s.h - 1, z, haut)
        if bas != haut:
            s.v.pose(x, y + 1, z, bas)

    def _ouvertures(s):
        v, y, p = s.v, s.y, s.p
        fait = set()
        for j in range(s.P):
            for i in range(s.L):
                k = s.c(i, j)
                x, z = s.x0 + i, s.z0 + j
                if k in "wWhB" and k != " " and (i, j) not in fait:
                    f = s.dehors(i, j)
                    dx, dz = (1, 0) if f in ("north", "south") else (0, 1)
                    n = 1
                    while s.c(i + dx * n, j + dz * n) == k:
                        n += 1
                    fait |= {(i + dx * q, j + dz * q) for q in range(n)}
                    bas, ht = {"w": (y + 2, s.hf), "B": (y + 2, s.hf), "W": (y + 1, s.hf + 1), "h": (y + 1 + s.hf, 1)}[k]
                    s.fenetre(x, bas, z, f, n, ht, volet=s.volets and k == "w" and n <= 2, bouche=k == "B", appui=k != "W")
                elif k == "D":
                    vert = s.c(i, j - 1) in "|:#DOw" and s.c(i, j + 1) in "|:#DOw"
                    f = s.portes.get((i, j)) or ("east" if vert else "south")
                    nom, ch = s.porte_int, "left"
                    if isinstance(f, tuple):
                        f, nom, *r = f
                        ch = r[0] if r else ch
                    v.porte(x, y + 1, z, nom, f, ch, ouverte=(i * 7 + j * 3 + y) % 3 == 0)
                elif k == "E":
                    f = s.dehors(i, j)
                    q = s.portes.get((i, j))
                    nom = q[0] if isinstance(q, tuple) else p.porte
                    ch = q[1] if isinstance(q, tuple) and len(q) > 1 else "left"
                    if s.c(i + VEC[GAUCHE[f]][0], j + VEC[GAUCHE[f]][1]) == "E":
                        ch = "right"
                    v.porte(x, y + 1, z, nom, f, ch)
                    dx, dz = VEC[f]
                    d = 1
                    if s.double:
                        v.vide(x + dx, y + 1, z + dz, x + dx, y + 2, z + dz)
                        if p.enc:
                            v.pose(x + dx, y + 3, z + dz, p.enc)
                        d = 2
                    if y <= 1:
                        v.entree(x + dx * d, z + dz * d, f, 1, f == "south" and not any(k["principale"] for k in v.notes.get("entrees", [])))
                elif k == "O":
                    v.vide(x, y + 1, z, x, y + 2, z)
                elif k == "o":
                    v.vide(x, y + 1, z, x, y + s.h - 1, z)
                elif k == "G":
                    f = s.dehors(i, j)
                    dx, dz = VEC[f]
                    for q in range(2 if s.double else 1):
                        v.vide(x + dx * q, y + 1, z + dz * q, x + dx * q, y + 3, z + dz * q)
                        v.pose(x + dx * q, y, z + dz * q, "smooth_stone")
                elif k == "r":
                    v.pose(x, y + 1, z, p.bois + "_fence")

    def fenetre(s, x, y, z, f, l, h, volet=False, bouche=False, appui=True):
        """(x, z) : première case de la peau intérieure ; vitre en retrait d'un bloc quand le mur est double."""
        v, p = s.v, s.p
        dx, dz = (1, 0) if f in ("north", "south") else (0, 1)
        ox, oz = VEC[f]
        large = s.double and l >= 3 and not bouche
        for i in range(l):
            X, Z = x + dx * i, z + dz * i
            for j in range(h):
                v.pose(X, y + j, Z, "air" if large else p.vitre)
            if appui and "papier_peint" in v.nom_de(X, y - 1, Z):         # sous une fenêtre : lambris peint, jamais du papier sur l'appui
                v.pose(X, y - 1, Z, "d:lambris_blanc")
            if s.double:
                A, C = X + ox, Z + oz
                for j in range(h):
                    v.pose(A, y + j, C, p.vitre if large else "air")
                    if bouche and j < 2:
                        v.pose(A, y + j, C, "d:barricade[facing=%s]" % f)
                if p.enc:
                    v.pose(A, y + h, C, p.enc)
                    if appui:
                        v.pose(A, y - 1, C, p.enc)
            elif p.enc:
                v.pose(X, y + h, Z, p.enc)
        if volet and p.volet:
            q = 2 if s.double else 1
            for X, Z in ((x - dx, z - dz), (x + dx * l, z + dz * l)):
                A, C = X + ox * q, Z + oz * q
                if v.dedans(A, y, C) and all(v.libre(A, y + j, C) for j in range(h)) and v.lire(A - ox, y, C - oz) > 1:
                    for j in range(h):
                        v.pose(A, y + j, C, "%s[facing=%s,half=bottom,open=true]" % (p.volet, f))

    def volees(s, sous=None):
        """Escaliers repérés par < > ^ V : à appeler quand l'étage du dessus est posé."""
        F = {"<": "west", ">": "east", "^": "north", "V": "south"}
        fait = set()
        for j in range(s.P):
            for i in range(s.L):
                k = s.c(i, j)
                if k not in F or (i, j) in fait:
                    continue
                f = F[k]
                dx, dz = VEC[f]
                rx, rz = VEC[DROITE[f]]
                a, b = i, j
                while s.c(a - dx, b - dz) == k:
                    a, b = a - dx, b - dz
                while s.c(a - rx, b - rz) == k:
                    a, b = a - rx, b - rz
                n = l = 1
                while s.c(a + dx * n, b + dz * n) == k:
                    n += 1
                while s.c(a + rx * l, b + rz * l) == k:
                    l += 1
                fait |= {(a + dx * q + rx * r, b + dz * q + rz * r) for q in range(n) for r in range(l)}
                s.v.volee(s.x0 + a, s.y + 1, s.z0 + b, f, n, s.marches, l, sous=sous, degager=3)

    def meubler(s):
        """Meubles du plan : m = {signe: (nom, face)} ; « l:… » conteneur de loot, « b:… » bloc tel quel, sinon décor ; face None : dos au mur."""
        fait = set()
        for j in range(s.P):
            for i in range(s.L):
                k = s.c(i, j)
                if k in STRUCT or (i, j) in fait:
                    continue
                if k not in s.m:
                    s.v.avis.append("plan : signe %r inconnu en %d,%d" % (k, i, j))
                    continue
                grp, q = [(i, j)], [(i, j)]
                fait.add((i, j))
                while q:
                    a, b = q.pop()
                    for dx, dz in VEC.values():
                        n = (a + dx, b + dz)
                        if n not in fait and s.c(*n) == k:
                            fait.add(n)
                            grp.append(n)
                            q.append(n)
                for e in s.m[k] if isinstance(s.m[k], list) else [s.m[k]]:
                    s._un(e, grp)
                if k in "kqQ":
                    s._haut_cuisine(k, i, j)
        return s

    def _haut_cuisine(s, k, i, j):
        """Placard au-dessus d'un plan de travail, hotte au-dessus de la cuisinière, s'il y a un vrai mur derrière."""
        v, x, y, z = s.v, s.x0 + i, s.y + 1, s.z0 + j
        n = v.nom_de(x, y, z)
        f = B.decouper(n)[1].get("facing") if n else None
        if not f or not v.libre(x, y + 1, z) or not v.libre(x, y + 2, z):
            return
        dx, dz = VEC[f]
        a = v.lire(x - dx, y + 1, z - dz)
        if a > 1 and B.DEFS[B.base(a)]["plein"] and v.lire(x, y + 2, z) == 1:
            v.meuble(x, y + 1, z, "cuisine_hotte" if k in "qQ" else "cuisine_meuble_haut", f)

    def _un(s, e, grp):
        v = s.v
        if e is None:
            return
        nom, face, *r = e if isinstance(e, tuple) else (e, None)
        dy = r[0] if r else 0
        mur = "#|:wWhBDO"
        if face is None:
            for f in ("south", "north", "east", "west"):
                dx, dz = VEC[f]
                if all(s.c(a - dx, b - dz) in mur or (a - dx, b - dz) in grp for a, b in grp) and s.c(grp[0][0] + dx, grp[0][1] + dz) not in mur:
                    face = f
                    break
            else:
                face = "south"
        if nom.startswith("b:"):
            for a, b in grp:
                v.pose(s.x0 + a, s.y + 1 + dy, s.z0 + b, nom[2:].replace("{f}", face))
            return
        dx, dz = VEC[face]
        gx, gz = VEC[DROITE[face]]                                       # gauche de celui qui regarde
        a, b = max(grp, key=lambda t: (t[0] * dx + t[1] * dz) * 100 + (t[0] * gx + t[1] * gz))
        if nom.startswith("l:"):
            v.conteneur(s.x0 + a, s.y + 1 + dy, s.z0 + b, nom[2:], face)
        else:
            v.meuble(s.x0 + a, s.y + 1 + dy, s.z0 + b, nom, face)


def fondations(v, y=-1, bas=None):
    """Prolonge vers le bas tout ce qui est plein au niveau y+1 (murs, dalle) jusqu'au fond du volume."""
    bas = -v.cave if bas is None else bas
    for z in range(v.p):
        for x in range(v.l):
            i = v.lire(x, y + 1, z)
            if i > 1 and B.DEFS[B.base(i)]["plein"] and B.base(i) not in ("minecraft:grass_block", "minecraft:dirt", "minecraft:gravel", "minecraft:coarse_dirt", "minecraft:farmland"):
                for q in range(bas, y + 1):
                    if v.lire(x, q, z) == 0:
                        v.pose(x, q, z, "stone_bricks")


# ------------------------------------------------------------------------------------------------ toits
def _col(v, x, z, y, e, bas=None):
    """Toit d'une colonne : rien au-dessus ; de l'air dessous (à partir de bas) là où il n'y avait rien. Deux toits qui se croisent : le plus haut gagne."""
    if not v.dedans(x, y, z):
        return False
    t = v.__dict__.setdefault("toits", {})
    if t.get((x, z), -99) >= y:
        return False
    if (x, z) in t and v.dedans(x, t[x, z], z):
        v.pose(x, t[x, z], z, "air")                                     # l'ancien toit, plus bas, disparaît
    t[x, z] = y
    v.a[y + v.cave + 1:, z, x] = 0
    v.pose(x, y, z, e)
    if bas is not None and bas is not False:
        s = v.a[bas + v.cave:y + v.cave, z, x]
        s[s == 0] = 1
    return True


def toit2(v, x0, z0, x1, z1, y, m, axe="x", deb=1, debp=1, rive=None, pignon=None, bas=None):
    """Deux pans, pente 1. x0..z1 : façades ; y : première rangée posée sur le mur ; bas : plancher du comble + 1. Renvoie la hauteur du faîte."""
    u0, u1, w0, w1 = (x0, x1, z0, z1) if axe == "x" else (z0, z1, x0, x1)
    a, b = ("south", "north") if axe == "x" else ("east", "west")
    n, top = w1 - w0 + 1 + 2 * deb, y
    for u in range(u0 - debp, u1 + debp + 1):
        r = rive if rive and u in (u0 - debp, u1 + debp) else m
        for k in range((n + 1) // 2):
            yy = y - deb + k
            top = max(top, yy)
            for w, f in ((w0 - deb + k, a), (w1 + deb - k, b)):
                X, Z = (u, w) if axe == "x" else (w, u)
                ded = u0 <= u <= u1 and w0 <= w <= w1
                e = sl(r.d) if w0 - deb + k == w1 + deb - k else st(r.e, f)
                ok = _col(v, X, Z, yy, e, (bas if bas is not None else y) if ded else None)
                if ok and ded and u in (u0, u1) and pignon:
                    for q in range(y, yy):
                        if v.libre(X, q, Z):
                            v.pose(X, q, Z, pignon)
    return top


def toit4(v, x0, z0, x1, z1, y, m, deb=1, coupe=99, plat=None, bas=None):
    """Quatre pans, pente 1 ; coupe : nombre de rangées avant un dessus plat."""
    X0, X1, Z0, Z1, top = x0 - deb, x1 + deb, z0 - deb, z1 + deb, y
    for x in range(X0, X1 + 1):
        for z in range(Z0, Z1 + 1):
            d = {"east": x - X0, "west": X1 - x, "south": z - Z0, "north": Z1 - z}
            k = min(d.values())
            f = [q for q in ("south", "north", "east", "west") if d[q] == k]
            b = (bas if bas is not None else y) if x0 <= x <= x1 and z0 <= z <= z1 else None
            if k >= coupe:
                _col(v, x, z, y - deb + coupe - 1, plat or m.p, b)
                continue
            top = max(top, y - deb + k)
            _col(v, x, z, y - deb + k, sl(m.d) if any(d[OPP[q]] == k for q in f) else st(m.e, f[0]), b)
    return top


def toit_doux(v, x0, z0, x1, z1, y, m, axe="x", deb=1, debp=1, rive=None, pignon=None, bas=None, pas=1):
    """Deux pans, pente douce (un demi-bloc par « pas » blocs), en dalles."""
    u0, u1, w0, w1 = (x0, x1, z0, z1) if axe == "x" else (z0, z1, x0, x1)
    top = y
    for u in range(u0 - debp, u1 + debp + 1):
        r = rive if rive and u in (u0 - debp, u1 + debp) else m
        for w in range(w0 - deb, w1 + deb + 1):
            h = min(w - w0, w1 - w)
            h = (h + deb) // pas - (deb if pas == 1 else 0)
            yy, t = y + (h >> 1), "top" if h & 1 else "bottom"
            X, Z = (u, w) if axe == "x" else (w, u)
            ded = u0 <= u <= u1 and w0 <= w <= w1
            top = max(top, yy)
            if ded and u in (u0, u1) and pignon:
                for q in range(y, yy):
                    if v.libre(X, q, Z):
                        v.pose(X, q, Z, pignon)
                if t == "top":
                    t = "double"
            _col(v, X, Z, yy, sl(r.d, t) if t != "double" else r.p, (bas if bas is not None else y) if ded else None)
    return top


def toit4_doux(v, x0, z0, x1, z1, y, m, deb=1, bas=None, pas=1):
    """Quatre pans, pente douce, en dalles ; pas : blocs d'avancée par demi-bloc de montée."""
    top = y
    for x in range(x0 - deb, x1 + deb + 1):
        for z in range(z0 - deb, z1 + deb + 1):
            h = min(x - x0, x1 - x, z - z0, z1 - z)
            ded, h = h >= 0, (h + deb) // pas - (deb if pas == 1 else 0)
            yy = y + (h >> 1)
            top = max(top, yy)
            _col(v, x, z, yy, sl(m.d, "top" if h & 1 else "bottom"), (bas if bas is not None else y) if ded else None)
    return top


def mansarde(v, x0, z0, x1, z1, y, m, raide=4, bas=None):
    """Toit à la Mansart : bas presque droit (raide blocs de haut) à l'aplomb des façades, dessus en quatre pans doux."""
    top = y
    for x in range(x0 - 1, x1 + 2):
        for z in range(z0 - 1, z1 + 2):
            d = {"east": x - x0, "west": x1 - x, "south": z - z0, "north": z1 - z}
            k = min(d.values())
            f = [q for q in ("south", "north", "east", "west") if d[q] == k][0]
            if k == -1:
                _col(v, x, z, y - 1, st(m.e, f))
            elif k == 0:
                for q in range(y, y + raide - 1):
                    v.pose(x, q, z, m.p)
                _col(v, x, z, y + raide - 1, st(m.e, f))
            else:
                h = k - 1
                yy = y + raide + (h >> 1)
                top = max(top, yy)
                _col(v, x, z, yy, sl(m.d, "top" if h & 1 else "bottom"), bas if bas is not None else y)
    return top


def appentis(v, x0, z0, x1, z1, y, m, vers="south", raide=False, bas=None):
    """Toit à une pente ; vers : côté du bord bas ; y : hauteur du bord bas."""
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            k = {"south": z1 - z, "north": z - z0, "east": x1 - x, "west": x - x0}[vers]
            _col(v, x, z, y + k if raide else y + (k >> 1), st(m.e, OPP[vers]) if raide else sl(m.d, "top" if k & 1 else "bottom"), bas)


def lucarne(v, x, z, y, f, p, l=3, h=3, prof=4, mur=None, m=None, vitre=None):
    """Lucarne à fronton. (x, z) : milieu de sa façade ; y : bas de sa façade ; l impair (largeur hors tout) ; prof : profondeur jusqu'au toit."""
    m, mur, r = m or p.toit, mur or p.mur, l // 2
    ox, oz = VEC[f]
    dx, dz = VEC[DROITE[f]]
    tuile = [etat(q).split("[")[0] for q in (m.e, m.d, m.p)]
    toit_h = {}
    for d in range(-1, prof + r + 2):
        for i in range(-r - 1, r + 2):
            X, Z = x + dx * i - ox * d, z + dz * i - oz * d
            if v.dedans(X, y, Z):
                c = [q for q in range(y - 2, v.h) if B.base(v.lire(X, q, Z)) in tuile]
                toit_h[d, i] = max(c) if c else -99
    for d in range(prof + 1):
        for i in range(-r, r + 1):
            X, Z = x + dx * i - ox * d, z + dz * i - oz * d
            if not v.dedans(X, y, Z):
                continue
            for q in range(h):
                if toit_h.get((d, i), -99) > y + q and d > 0:
                    continue                                             # encore sous le grand toit
                if d == 0 or abs(i) == r:
                    v.pose(X, y + q, Z, mur)
                else:
                    v.pose(X, y + q, Z, "air")
            if d > 0 and abs(i) < r:                                     # on ouvre le grand toit dessous
                for q in range(y, y + h):
                    if B.base(v.lire(X, q, Z)) == tuile[0]:
                        v.pose(X, q, Z, "air")
    for i in range(-r + 1, r):
        for q in range(1, h):
            v.pose(x + dx * i, y + q, z + dz * i, vitre or p.vitre)
    for d in range(-1, prof + r + 2):
        for i in range(-r - 1, r + 2):
            X, Z = x + dx * i - ox * d, z + dz * i - oz * d
            yy = y + h + r - abs(i)
            if not v.dedans(X, yy, Z) or toit_h.get((d, i), -99) >= yy:
                continue
            v.pose(X, yy, Z, sl(m.d) if i == 0 else st(m.e, DROITE[f] if i < 0 else GAUCHE[f]))
            if abs(i) <= r and d >= 0:
                for q in range(y + h, yy):
                    if d == 0:
                        v.pose(X, q, Z, mur)
                    elif toit_h.get((d, i), -99) <= q:
                        v.pose(X, q, Z, "air")


def cheminee(v, x, z, y0, y1, m="stone_bricks", chap="stone_brick_slab", l=1, p=1):
    v.boite(x, y0, z, x + l - 1, y1, z + p - 1, m)
    v.boite(x, y1 + 1, z, x + l - 1, y1 + 1, z + p - 1, sl(chap))


def foyer(v, x, z, y, face, m="stone_bricks", l=3):
    """Cheminée de salon contre un mur : (x, z) milieu, face : côté pièce."""
    dx, dz = VEC[DROITE[face]]
    for i in range(-(l // 2), l // 2 + 1):
        X, Z = x + dx * i, z + dz * i
        if i:
            v.boite(X, y, Z, X, y + 1, Z, m)
        else:
            v.pose(X, y, Z, "campfire[lit=false,facing=%s]" % face)
            v.pose(X, y + 1, Z, "air")
        v.pose(X, y + 2, Z, m)


# ------------------------------------------------------------------------------------------------ dehors
TERRES = ("", "minecraft:air", "minecraft:grass_block", "minecraft:dirt", "minecraft:coarse_dirt")


def sol(v, x0, z0, x1, z1, e, y=0, seulement=True):
    """Sol extérieur posé là où il n'y a rien, avec un peu de terre dessous."""
    for x in range(min(x0, x1), max(x0, x1) + 1):
        for z in range(min(z0, z1), max(z0, z1) + 1):
            if v.dedans(x, y, z) and (not seulement or v.lire(x, y, z) == 0):
                v.pose(x, y, z, e)
                if v.lire(x, y - 1, z) == 0:
                    v.pose(x, y - 1, z, "dirt")


def allee(v, pts, e, usee=None, large=2, part=.25):
    """Allée qui passe par des points (x, z) ; usee : seconde matière très proche."""
    for (a, b), (c, d) in zip(pts, pts[1:]):
        n = max(abs(c - a), abs(d - b), 1)
        for k in range(n + 1):
            x, z = round(a + (c - a) * k / n), round(b + (d - b) * k / n)
            for i in range(large):
                X, Z = (x + i, z) if abs(d - b) >= abs(c - a) else (x, z + i)
                if v.dedans(X, 0, Z) and B.base(v.lire(X, 0, Z)) in TERRES:
                    v.pose(X, 0, Z, usee if usee and v.alea.random() < part else e)
                    if v.lire(X, 1, Z) > 1:
                        v.pose(X, 1, Z, "air")


def cloture(v, pts, bloc, y=1, trous=()):
    """Clôture le long de segments droits (x, z)."""
    for (a, b), (c, d) in zip(pts, pts[1:]):
        n = max(abs(c - a), abs(d - b), 1)
        for k in range(n + 1):
            x, z = round(a + (c - a) * k / n), round(b + (d - b) * k / n)
            if (x, z) not in trous and v.dedans(x, y, z) and v.libre(x, y, z):
                v.pose(x, y, z, bloc)


def herbes(v, x0, z0, x1, z1, part=.10, fleurs=(), y=1):
    """Quelques herbes sur la pelouse posée."""
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if v.dedans(x, y, z) and v.lire(x, y, z) == 0 and B.base(v.lire(x, y - 1, z)) == "minecraft:grass_block" and v.alea.random() < part:
                v.pose(x, y, z, fleurs[int(v.alea.integers(len(fleurs)))] if len(fleurs) and v.alea.random() < .3 else "grass")


# ------------------------------------------------------------------------------------------------ meubles usuels : un signe = toujours le même meuble
MEUBLES = {
    # cuisine
    "k": "cuisine_meuble_bas", "e": "cuisine_evier", "q": "l:t1_cuisiniere", "Q": "cuisine_plaques", "f": "l:t2_frigo", "F": "refrigerateur", "t": "table_cuisine", "c": "chaise_bois",
    "y": "l:t2_buffet", "Y": "l:t2_vaisselier", "x": "l:t2_etagere_conserves", "u": "l:t1_poubelle_cuisine", "K": "l:t1_element_cuisine",
    # séjour
    "S": "canape_use", "A": "fauteuil_use", "b": "bibliotheque", "j": "l:t1_bibliotheque", "T": "meuble_tele", "J": "l:t1_meuble_tv", "m": "table_basse", "p": "plante_pot", "P": "plante_morte",
    # chambre
    "L": "lit_double", "l": "lit_simple", "n": "table_chevet", "N": "l:t1_table_chevet", "a": "armoire_chambre", "H": "l:t2_armoire", "d": "l:t2_commode", "i": "bureau_chambre",
    "g": "l:t1_coffre_jouets", "s": "chaise_bureau",
    # salle de bain
    "X": "baignoire", "U": "douche", "Z": "toilettes", "z": "lavabo_colonne", "M": "l:t1_lave_linge", "R": "l:t1_panier_linge", "I": "l:t2_trousse_secours", "$": "l:t1_meuble_vasque",
    # entrée, cave, garage
    "C": "l:t1_range_chaussures", "1": "l:t2_malle", "2": "l:t2_valises_anciennes", "3": "l:t1_cartons_demenagement", "4": "l:t1_etagere_garage", "5": "l:t2_etabli", "6": "l:t2_caisse_outils",
    "7": "l:t2_casier_vin", "8": "l:t2_cartons", "9": "l:t2_outils_jardin",
}


def meubles(**k):
    """Dictionnaire des meubles usuels avec quelques changements : meubles(S=("canape_use", "east"), _1=None)."""
    m = dict(MEUBLES)
    m.update({a.lstrip("_"): b for a, b in k.items()})
    return m


def chaises(v, x0, y, z0, x1, z1):
    """Tourne chaque chaise vers la table la plus proche."""
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            n = v.nom_de(x, y, z)
            if any(k in n for k in ("chaise_bois[", "chaise_paillee[", "chaise_bistrot[", "chaise_bureau[")):
                for f, (dx, dz) in VEC.items():
                    if any(k in v.nom_de(x + dx, y, z + dz) for k in ("table_cuisine", "table_rustique", "table_bistrot", "bureau_")):
                        v.pose(x, y, z, avec(n, facing=f))
                        break


def lampes(v, pts, quoi="d:lampe_suspendue"):
    for x, y, z in pts:
        if v.lire(x, y, z) == 1 and v.lire(x, y + 1, z) > 1:
            v.pose(x, y, z, quoi)


ABIMES = {"chaise_bois": "chaise_bois_renversee", "table_chevet": None, "plante_pot": "plante_renversee", "cuisine_meuble_bas": "cuisine_meuble_casse", "refrigerateur": "refrigerateur_ouvert",
          "chaise_bureau": "chaise_bureau_renversee", "lit_double": "lit_defait"}


def vieillir(v, dose=1.0, vitres=2, chutes=.22, papiers=.012, toiles=4):
    """Départ précipité : quelques vitres cassées ou condamnées, des chaises et des tiroirs au sol, papiers, toiles d'araignée. Tout suit v.alea."""
    r = v.alea
    A = v.a
    idx = {}
    for i in set(int(k) for k in __import__("numpy").unique(A)):
        idx[i] = NOMS[i]
    for i, n in idx.items():
        b = n.split("[")[0].split(":")[-1]
        if b in ABIMES and ABIMES[b]:
            for y, z, x in __import__("numpy").argwhere(A == i):
                if r.random() < chutes * dose:
                    pr = B.decouper(n)[1]
                    neuf = "heraliz_decors:" + ABIMES[b]
                    if B.DEFS.get(neuf) and set(pr) == set(B.DEFS[neuf]["p"]):
                        if "case" in pr:
                            continue
                        v.a[y, z, x] = B.ID(B.ecrire(neuf, pr))
    # lits défaits : tout le lit d'un coup
    vit = [i for i, n in idx.items() if n.startswith("minecraft:glass_pane")]
    np = __import__("numpy")
    w = np.argwhere(np.isin(A, vit))
    for k in range(min(len(w), int(r.integers(0, vitres + 1)))):
        y, z, x = w[int(r.integers(len(w)))]
        v.a[y, z, x] = 1
    sol = np.argwhere(A[1:-2] == 1)
    ids = {k: B.ID(k) for k in ("d:papiers_au_sol[facing=south]", "d:jonchee[taille=petit]", "cobweb")}
    r.shuffle(sol)
    n_p, n_t = int(len(sol) * papiers * .35 * dose), int(toiles * dose)
    for y, z, x in sol:
        y += 1
        if n_p <= 0 and n_t <= 0:
            break
        d, h = A[y - 1, z, x], A[y + 1, z, x]
        if d < 2 or not B.DEFS[B.base(int(d))]["plein"] or not (A[y + 1:, z, x] > 1).any():
            if n_t > 0 and h > 1 and B.DEFS[B.base(int(h))]["plein"]:
                w = sum(A[y, z + dz, x + dx] > 1 and B.DEFS[B.base(int(A[y, z + dz, x + dx]))]["plein"] for dx, dz in VEC.values() if 0 <= z + dz < v.p and 0 <= x + dx < v.l)
                pres = [NOMS[A[y, z + dz, x + dx]] for dx, dz in VEC.values() if 0 <= z + dz < v.p and 0 <= x + dx < v.l]
                if w >= 2 and not any("pane" in k or "door" in k or "porte" in k or k == "" for k in pres):
                    A[y, z, x] = ids["cobweb"]
                    n_t -= 1
            continue
        if n_p > 0 and h == 1:
            A[y, z, x] = ids["d:papiers_au_sol[facing=south]"] if r.random() < .5 else ids["d:jonchee[taille=petit]"]
            n_p -= 1


def choix(alea, o, cle, liste):
    """Option forcée (o) ou tirage au sort."""
    if cle in o:
        return liste[o[cle] % len(liste)]
    return liste[int(alea.integers(len(liste)))]


def colombages(v, x0, z0, x1, z1, y0, y1, bois="stripped_dark_oak_log", torchis="white_concrete", pas=3, faces=("south", "north", "east", "west")):
    """Pans de bois sur la peau extérieure : poteaux, sablières, écharpes. Ne touche que les blocs pleins déjà posés (les fenêtres restent)."""
    def met(x, y, z, e):
        i = v.lire(x, y, z)
        if i > 1 and B.DEFS[B.base(i)]["plein"]:
            v.pose(x, y, z, e)
    for f in faces:
        ns = f in ("south", "north")
        a0, a1, w = (x0, x1, z1 if f == "south" else z0) if ns else (z0, z1, x1 if f == "east" else x0)
        n = a1 - a0
        for a in range(a0, a1 + 1):
            k = a - a0
            poteau = k == 0 or k == n or (k % pas == 0 and n - k > 1)
            for y in range(y0, y1 + 1):
                x, z = (a, w) if ns else (w, a)
                if y in (y0, y1):
                    e = bois + "[axis=%s]" % ("x" if ns else "z")
                elif poteau:
                    e = bois + "[axis=y]"
                else:
                    e = torchis
                met(x, y, z, e)


PAPIERS = ["d:papier_peint_fleurs", "d:papier_peint_rayures", "d:papier_peint_vert"]


def papiers(alea, n=3, enfant=None):
    """n papiers peints différents pour les chambres et le séjour ; enfant : rang de la chambre d'enfant."""
    l = [PAPIERS[int(i)] for i in alea.permutation(len(PAPIERS))]
    l = (l * 3)[:n]
    if enfant is not None:
        l[enfant] = "d:papier_peint_enfant"
    return l


def descente(v, x, z, y, face="north", n=4, m="cobblestone_stairs", sous="cobblestone"):
    """Escalier de cave SOUS une volée droite de n marches qui part en (x, z) vers `face` : on y entre par le dessous de la dernière marche."""
    dx, dz = VEC[face]
    v.volee(x - dx, y - n, z - dz, face, n, m, 1, sous=sous)


def lucarne_mansarde(v, x, z, y, f, p, l=1, m=None, cadre=None):
    """Fenêtre dans le brisis d'un toit à la Mansart : (x, z) case de façade (à l'ouest ou au nord) ; cadre au nu du toit, petit auvent."""
    m, cadre = m or p.toit, cadre or p.enc or p.mur
    ox, oz = VEC[f]
    dx, dz = (1, 0) if f in ("north", "south") else (0, 1)
    for i in range(-1, l + 1):
        X, Z = x + dx * i, z + dz * i
        for q in range(3):
            bord = i in (-1, l) or q == 2
            v.pose(X, y + q, Z, cadre if bord else p.vitre)
            if not bord:
                v.pose(X - ox, y + q, Z - oz, "air")
        v.pose(X + ox, y + 2, Z + oz, sl(m.d))


def galerie(v, x0, z0, x1, z1, p, haut=3, pas=4, bois=None, plancher="spruce_planks", marches=None, rampe="d:balustrade_bois", y=0):
    """Galerie couverte au sud d'une façade : plancher, poteaux, rampe ; marches : (x0, x1) laissées ouvertes. Le toit se pose à part."""
    b = bois or p.bois
    v.boite(x0, y, z0, x1, y, z1, plancher)
    xs = list(range(x0, x1, pas)) + [x1]
    for x in xs:
        v.boite(x, y + 1, z1, x, y + haut, z1, b + "_fence")
    if rampe:
        for x in range(x0, x1 + 1):
            if x not in xs and not (marches and marches[0] <= x <= marches[1]):
                v.pose(x, y + 1, z1, rampe)
        for x in (x0, x1):
            for z in range(z0, z1):
                v.pose(x, y + 1, z, rampe)


# ------------------------------------------------------------------------------------------------ dégâts : o["degats"] de 0 (intacte) à 3 (ruine)
def _etat(v):
    return v.a.copy(), list(v.loot), dict(v.donnees), list(v.avis), json.loads(json.dumps(v.notes))


def _remettre(v, e):
    v.a, v.loot, v.donnees, v.avis, v.notes = e[0].copy(), list(e[1]), dict(e[2]), list(e[3]), json.loads(json.dumps(e[4]))


def abimer(v, alea, n, essais=6):
    """Abîme la maison : 1 trou dans le toit et lierre ; 2 toit effondré et mur ouvert ; 3 ruine (étage crevé, deux brèches, feu ou arbre couché, végétation). Garde l'essai où l'on circule le mieux."""
    import numpy as np
    import _degats as D
    n = max(0, min(3, int(n)))
    toits = {k: y for k, y in v.__dict__.get("toits", {}).items()}
    if not n:
        return
    av, meilleur = _etat(v), None
    ent = [tuple(e["p"]) for e in v.notes.get("entrees", [])]
    xs, zs = [k[0] for k in toits] or [2, v.l - 3], [k[1] for k in toits] or [2, v.p - 3]
    x0, x1, z0, z1 = min(xs) + 1, max(xs) - 1, min(zs) + 1, max(zs) - 1
    colle = str(v.nom).startswith(("mitoyenne", "bourg_"))                           # murs collés aux voisines : on n'y touche pas
    for k in range(essais):
        _remettre(v, av)
        cote = -1 if alea.random() < .5 else 1                           # l'angle de façade qui souffre : ouest ou est, toujours côté rue
        cx, cz = (x0 + x1) // 2, (z0 + z1) // 2
        if n == 1:
            D.trou_toit(v, cx + cote * int(alea.integers(2, max(3, (x1 - x0) // 3 + 1))), min(z1 - 2, cz + int(alea.integers(2, max(3, (z1 - z0) // 3 + 1)))), rayon=2.4 + alea.random(), poutres=False)
        else:
            r = min(3.6 if n == 2 else 5.0, max(2.0, (x1 - x0) / 2 - (1.2 if n == 2 else 0)))
            x, z = (x0 + (3 if n == 3 else 4)) if cote < 0 else (x1 - (3 if n == 3 else 4)), z1 - (2 if n == 3 else 4)
            if colle:
                x = cx + cote
            D.trou_toit(v, x, z, rayon=r, percer=n - 1, vegetal=.25 * (n - 1), poutres=False)
            if n == 3:                                                   # la façade s'est couchée à cet angle, sur la hauteur de l'étage
                D.mur_ouvert(v, x, 5, z1, "south", largeur=5, hauteur=4, gravats=False)
                D.mur_ouvert(v, x, 1, z1, "south", largeur=3, hauteur=3, vegetal=.4) if all(abs(x - e[0]) > 3 or abs(z1 - e[2]) > 4 for e in ent) else None
        faces = ["north"] if colle else ["west", "east", "north"]
        alea.shuffle(faces)
        for f in faces[:max(0, n - 1)]:                                  # brèches au rez-de-chaussée, loin des portes
            for _ in range(8):
                ns = f in ("north", "south")
                lo, hi = (x0 + 3, x1 - 2) if ns else (z0 + 3, z1 - 2)
                if hi <= lo:
                    break
                u = int(alea.integers(lo, hi))
                p = (u, 1, z1 if f == "south" else z0) if ns else (x1 if f == "east" else x0, 1, u)
                if all(abs(p[0] - e[0]) + abs(p[2] - e[2]) > 5 for e in ent):
                    D.mur_ouvert(v, p[0], 1, p[2], f, largeur=3 + n // 3, hauteur=3 + n // 3, vegetal=.15 * n)
                    break
        if n == 3 and alea.random() < .4:
            a = int(alea.integers(x0 + 2, max(x0 + 3, x1 - 6)))
            D.incendie(v, a, 0, z0, min(x1, a + 7), min(v.h - 1, 9), z1, force=.55)
        d = len(v.controler(False))
        if meilleur is None or d < meilleur[0]:
            meilleur = (d, _etat(v))
        if d == 0:
            break
    _remettre(v, meilleur[1])
    for i in [int(i) for i in np.unique(v.a) if i > 1]:                  # un meuble resté au bord du trou garde le bout de plancher qui le porte
        c = B.NOMS[i].split(":")[1].split("[")[0]
        if B.NOMS[i].startswith("heraliz_decors:") and (c in FOUILLE or c.startswith("lit_")):
            for y, z, x in np.argwhere(v.a == i):
                x, y, z = int(x), int(y) - v.cave - 1, int(z)
                if v.dedans(x, y, z) and v.lire(x, y, z) == 1:
                    sols = [v.nom_de(x + a, y, z + b) for a, b in ((-1, 0), (1, 0), (0, -1), (0, 1)) if v.dedans(x + a, y, z + b) and D.g_de(v, x + a, y, z + b) == "plein"]
                    v.pose(x, y, z, sols[0] if sols else "oak_planks")
    D.lierre(v, ("south", "north") if colle else [("south", "west"), ("east", "north"), ("west", "north"), ("south", "east")][int(alea.integers(4))], densite=(.18, .3, .45)[n - 1])
    if n > 1:
        D.verdure(v, x0, 0, z0, x1, min(v.h - 1, 9), z1, densite=.2 * n)


# ------------------------------------------------------------------------------------------------ meubles à fouiller et pièce « signature »
FOUILLE = {                                                              # prop de décor -> le même, à fouiller
    "cuisine_meuble_bas": ("nourriture1_cuisine_meuble_bas", "t1_cuisine_meuble_bas", "nourriture2_cuisine_meuble_bas"), "cuisine_meuble_casse": ("nourriture1_cuisine_meuble_casse", "t1_cuisine_meuble_casse"),
    "cuisine_evier": ("t1_cuisine_evier",), "refrigerateur": ("nourriture2_refrigerateur",), "refrigerateur_ouvert": ("nourriture1_refrigerateur_ouvert", "nourriture2_refrigerateur_ouvert"),
    "table_chevet": ("t1_table_chevet_lampe", "t2_table_chevet"), "armoire_chambre": ("t2_armoire_chambre", "t1_armoire_chambre"), "bibliotheque": ("t1_bibliotheque_haute", "t2_bibliotheque"),
    "meuble_tele": ("t1_meuble_tele", "t2_meuble_tele"), "bureau_chambre": ("t1_bureau_chambre", "t2_bureau_chambre"), "bureau_travail": ("t2_bureau_travail",), "canape_use": ("t1_canape_use",),
    "lavabo_colonne": ("soins1_lavabo_colonne",), "cartons_archives": ("t1_cartons_archives", "t2_cartons_archives"), "cartons_eventres": ("t1_cartons_eventres", "t2_cartons_eventres"),
    "rayon_magasin": ("nourriture1_rayon_magasin", "nourriture2_rayon_magasin", "t1_rayon_magasin"), "caisse_supermarche": ("t1_caisse_supermarche",), "casier_peche": ("t1_casier_peche", "nourriture1_casier_peche"),
    "niche_chien": ("t1_niche_chien",)}
ANCIENS = {"t2_frigo": "nourriture2_refrigerateur", "t1_table_chevet": "t1_table_chevet_lampe", "t1_lave_linge": "t1_machine_a_laver", "t1_meuble_vasque": "soins1_lavabo_colonne", "t1_element_cuisine": "t1_cuisine_meuble_bas"}
NEUFS = {k for k, c in CONT.items() if "prop" in c}
PETITS = ("papiers_au_sol", "jonchee", "cobweb", "tache_sang")
# thème : (rangées debout, penchées, au sol, petits cartons)
THEMES = {
    "conserves": (("nourriture2_etagere_conserves", "nourriture1_etagere_conserves"), ("nourriture2_etagere_conserves_penchee",), ("nourriture1_etagere_conserves_tombee",), ("t1_cartons_eventres", "nourriture1_cuisine_meuble_casse")),
    "garage": (("t1_etagere_garage_double", "t2_etabli_outils", "t2_etagere_garage"), ("t2_etagere_garage_penchee",), ("t1_etagere_garage_tombee",), ("t1_cartons_eventres", "t2_cartons_archives")),
    "atelier": (("t2_etabli_outils", "t2_etagere_atelier"), ("t2_etagere_atelier_penchee",), ("t2_etagere_atelier_tombee",), ("t2_cartons_eventres",)),
    "grenier": (("t1_etagere_vetements", "t2_etagere_archives"), ("t2_etagere_vetements_penchee",), ("t1_etagere_vetements_tombee",), ("t1_cartons_eventres", "t2_cartons_archives")),
    "livres": (("t1_bibliotheque_haute", "t2_bibliotheque", "t2_classeur_ouvert"), ("t2_etagere_archives_penchee",), ("t1_bibliotheque_renversee",), ("t2_cartons_eventres", "t1_cartons_archives")),
    "chambre": (("t2_armoire_chambre",), (), ("t2_armoire_renversee",), ("t1_cartons_eventres",)),
    "bureau": (("t2_bureau_travail", "t1_bibliotheque_haute", "t2_classeur_ouvert", "t1_classeur_metal_haut"), ("t2_etagere_archives_penchee",), ("t1_bibliotheque_renversee", "t2_classeur_tombe"), ("t2_cartons_eventres", "t1_cartons_archives")),
    "magasin": (("nourriture1_rayon_magasin", "nourriture2_rayon_magasin", "t1_rayon_magasin"), (), ("nourriture1_rayon_magasin_tombe", "t1_rayon_magasin_tombe"), ("t1_chariot_courses", "t1_cartons_eventres")),
}
# butin visé et pièces signature de chaque bâtiment : (x0, z0, x1, z1, y où l'on marche), thème, réglages
REGLAGES = {
    "maison_village_lucarnes": (14, [((2, 4, 15, 10, 9), "grenier", dict(debout=2, penche=1, tombe=1, cartons=2, ilot=1))]),
    "maison_brique_equerre": (13, [((3, 10, 8, 13, 1), "livres", dict(debout=0, penche=0, tombe=1, cartons=2)), ((3, 8, 8, 13, 5), "bureau", dict(debout=1, penche=0, tombe=1, cartons=1))]),
    "maison_plain_pied": (12, [((17, 3, 21, 13, 1), "garage", dict(debout=1, penche=1, tombe=1, cartons=2))]),
    "maison_colombages": (15, [((3, 4, 11, 12, -4), "conserves", dict(debout=3, penche=1, tombe=1, cartons=2))]),
    "pavillon_sous_sol": (15, [((10, 3, 14, 11, 1), "garage", dict(debout=1, penche=1, tombe=1, cartons=2)), ((3, 7, 5, 11, 1), "conserves", dict(debout=1, penche=0, tombe=0, cartons=1))]),
    "maison_de_maitre": (20, [((3, 3, 16, 13, -3), "conserves", dict(debout=3, penche=1, tombe=1, cartons=3, ilot=2)), ((3, 3, 16, 6, 11), "grenier", dict(debout=1, penche=0, tombe=1, cartons=1))]),
    "villa_tour": (16, [((13, 3, 16, 6, 1), "bureau", dict(vider=True, debout=3, penche=1, tombe=1, cartons=2))]),
    "maison_bois_galerie": (12, [((3, 7, 11, 10, 5), "grenier", dict(debout=1, penche=1, tombe=1, cartons=1))]),
    "mitoyenne_brique": (13, [((2, 11, 7, 15, 9), "grenier", dict(debout=1, penche=0, tombe=1, cartons=2))]),
    "mitoyenne_oriel": (14, [((5, 12, 8, 13, 5), "bureau", dict(vider=True, debout=2, penche=0, tombe=1, cartons=1)), ((5, 8, 8, 9, 9), "grenier", dict(debout=1, penche=0, tombe=0, cartons=1))]),
    "mitoyenne_boutique": (18, [((5, 3, 9, 5, 1), "conserves", dict(vider=True, debout=2, penche=1, tombe=0, cartons=1)), ((5, 7, 9, 13, 1), "magasin", dict(debout=2, penche=0, tombe=1, cartons=2))]),
    "mitoyenne_redents": (14, [((2, 11, 6, 13, 1), "atelier", dict(vider=True, debout=2, penche=1, tombe=0, cartons=1))]),
    "mitoyenne_porche": (13, [((2, 7, 9, 13, 6), "livres", dict(debout=0, penche=0, tombe=1, cartons=2))]),
    "ferme_longere_seule": (12, [((3, 3, 9, 8, 5), "grenier", dict(debout=1, penche=1, tombe=1, cartons=1))]),
    "ferme_maison_seule": (11, [((10, 3, 11, 6, 1), "conserves", dict(vider=True, debout=1, penche=1, tombe=0, cartons=1))]),
    "ferme_grange": (9, [((2, 2, 11, 16, 1), "atelier", dict(debout=1, penche=1, tombe=0, cartons=1)), ((3, 2, 10, 7, 7), "atelier", dict(debout=0, penche=0, tombe=1, cartons=1))]),
    "ferme_etable": (7, [((17, 2, 19, 8, 1), "conserves", dict(debout=1, penche=1, tombe=0, cartons=1))]),
    "ferme_hangar": (8, [((2, 2, 14, 9, 1), "garage", dict(debout=1, penche=1, tombe=1, cartons=1))]),
    "ferme_poulailler": (3, []), "ferme_silo": (2, []), "ferme_pigeonnier": (5, [((2, 2, 6, 6, 6), "atelier", dict(debout=1, penche=0, tombe=0, cartons=1))]),
    "chalet_rondins": (11, [((4, 8, 14, 13, 1), "livres", dict(debout=0, penche=0, tombe=1, cartons=1))]),
    "chalet_pointu": (9, [((4, 3, 11, 7, 5), "chambre", dict(debout=0, penche=0, tombe=1, cartons=1))]),
    "maison_bucheron": (13, [((3, 3, 13, 10, 5), "atelier", dict(debout=1, penche=1, tombe=1, cartons=2))]),
    "chalet_montagne": (18, [((13, 8, 16, 13, 1), "grenier", dict(debout=1, penche=1, tombe=1, cartons=1)), ((13, 4, 16, 6, 1), "conserves", dict(debout=1, penche=0, tombe=0, cartons=1))]),
    "pecheur_ponton": (10, []),
    "pecheur_pierre": (13, [((3, 3, 5, 6, 1), "conserves", dict(vider=True, debout=1, penche=1, tombe=0, cartons=1)), ((3, 7, 13, 10, 1), "atelier", dict(debout=1, penche=0, tombe=1, cartons=1))]),
    "pecheur_haute": (15, [((6, 3, 10, 5, 1), "atelier", dict(vider=True, debout=1, penche=1, tombe=0, cartons=1)), ((6, 7, 10, 11, 1), "magasin", dict(debout=1, penche=0, tombe=1, cartons=1))]),
    "jardin_garage": (6, [((2, 2, 8, 10, 1), "garage", dict(debout=1, penche=0, tombe=1, cartons=1))]),
}


def _cellules(nom, x, y, z, face):
    from volume import cellule
    return [(x + c[0], y + c[1], z + c[2]) for c in (cellule(k, face) for k in CONT[nom]["cellules"])]


def _poser_fouille(v, x, y, z, nom, face):
    """Pose un meuble à fouiller si la place est vide (papiers et toiles exceptés)."""
    cel = _cellules(nom, x, y, z, face)
    for c in cel:
        if not v.dedans(*c):
            return False
        n = v.nom_de(*c)
        if v.lire(*c) != 1 and not any(k in n for k in PETITS):
            return False
    for c in cel:
        v.pose(*c, "air")
    return v.conteneur(x, y, z, nom, face)


def signature(v, alea, boite, theme, debout=2, penche=1, tombe=1, cartons=2, ilot=0, vider=False):
    """Pièce « signature » façon salle d'archives : une rangée d'étagères serrées contre un mur, la dernière penchée sur sa voisine, un îlot au milieu si la pièce est grande, une étagère
    au sol dans l'allée, cartons éventrés et papiers ; on passe toujours. boite : (x0, z0, x1, z1, y où l'on marche)."""
    import _degats as D
    x0, z0, x1, z1, y = boite
    if vider:
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                for k in (0, 1):
                    n = v.nom_de(x, y + k, z)
                    if v.lire(x, y + k, z) > 1 and D.genre(v.lire(x, y + k, z)) == "objet" and not any(q in n for q in ("lampe", "porte", "door", "lanterne")):
                        D.enlever(v, x, y + k, z)
    base = len(v.controler(False))
    T = THEMES[theme]
    dur = lambda x, yy, z: v.lire(x, yy, z) > 1 and D.genre(v.lire(x, yy, z)) == "plein"  # noqa: E731
    porte = lambda x, z: any(("door" in v.nom_de(x + a, y, z + b) or "porte" in v.nom_de(x + a, y, z + b)) for a, b in list(VEC.values()) + [(0, 0)] if v.dedans(x + a, y, z + b))  # noqa: E731
    poses, rang = [], []                                                 # rang : (x, z, face, largeur) des étagères debout

    def voisins(cote):
        """Places serrées contre la rangée déjà posée : à droite et à gauche (cote : "gauche" seulement pour une étagère qui s'appuie à droite)."""
        r = []
        for x, z, f, l in reversed(rang):
            a, b = VEC[GAUCHE[f]]                                        # vers la droite de celui qui regarde
            r += [(x - 2 * a, z - 2 * b, f)] + ([(x + l * a, z + l * b, f)] if cote != "gauche" else [])
        return r

    def devant():
        r = []
        for x, z, f, l in rang:
            (a, b), (dx, dz) = VEC[GAUCHE[f]], VEC[f]
            for d in (3, 2, 4):
                for k in (0, 1, -1, 2):
                    for g in (f, GAUCHE[f], DROITE[f]):
                        r.append((x + a * k + dx * d, z + b * k + dz * d, g))
        return r

    def essayer(noms, mur, avant=(), libre_dos=False):
        lieux = [(x, z, f) for x in range(x0, x1 + 1) for z in range(z0, z1 + 1) for f in VEC]
        alea.shuffle(lieux)
        for x, z, f in list(avant) + lieux[:260]:
            x, z, f = int(x), int(z), str(f)
            nom = noms[int(alea.integers(len(noms)))]
            cel = _cellules(nom, x, y, z, f)
            if any(not (x0 <= c[0] <= x1 and z0 <= c[2] <= z1) or porte(c[0], c[2]) or not dur(c[0], y - 1, c[2]) for c in cel if c[1] == y):
                continue
            dx, dz = VEC[f]
            bas = [c for c in cel if c[1] == y]
            front = all(v.libre(c[0] + dx, y, c[2] + dz) or (c[0] + dx, y, c[2] + dz) in cel for c in bas)
            if mur and not (front and all(dur(c[0] - dx, y, c[2] - dz) or (c[0] - dx, y, c[2] - dz) in cel for c in bas)):
                continue
            if libre_dos and not (front and all(v.libre(c[0] - dx * k, y, c[2] - dz * k) for c in bas for k in (1, 2))):
                continue
            if not mur and not libre_dos and sum(v.libre(c[0] + a, y, c[2] + b) for c in bas for a, b in VEC.values()) < 3:
                continue
            e = _etat(v)
            if not _poser_fouille(v, x, y, z, nom, f) or len(v.controler(False)) > base:
                _remettre(v, e)
                continue
            poses.append((x, z))
            if mur or libre_dos:
                rang.append((x, z, f, len({(c[0], c[2]) for c in bas}) if len({c[0] * dz + c[2] * dx for c in bas}) > 1 else 1))
            return True
        return False
    for _ in range(debout):
        essayer(T[0], True, voisins(""))
    for _ in range(penche if T[1] else 0):
        essayer(T[1], True, voisins("gauche"))
    if ilot:
        garde, rang[:] = list(rang), []
        for _ in range(ilot):
            essayer(T[0], False, voisins(""), libre_dos=True)
        rang.extend(garde)
    for _ in range(tombe):
        essayer(T[2], False, devant())
    for _ in range(cartons):
        essayer(T[3], False, devant() if rang else ())
    sale = {"bureau": ("d:papiers_au_sol[facing=%s]", 3), "livres": ("d:papiers_au_sol[facing=%s]", 2), "grenier": ("d:papiers_au_sol[facing=%s]", 1), "magasin": ("d:papiers_au_sol[facing=%s]", 1),
            "garage": ("d:tas_fer[taille=petit]", 1), "atelier": ("d:tas_fer[taille=petit]", 1)}.get(theme, ("d:jonchee[taille=petit]", 1))
    for x, z in poses:                                                   # ce qui traîne autour : papiers, ferraille ou débris, selon le lieu
        for _ in range(sale[1]):
            a, b = x + int(alea.integers(-2, 3)), z + int(alea.integers(-2, 3))
            if x0 <= a <= x1 and z0 <= b <= z1 and v.lire(a, y, b) == 1 and dur(a, y - 1, b) and alea.random() < .7:
                v.pose(a, y, b, sale[0] % ("north", "east", "south", "west")[int(alea.integers(4))] if "%s" in sale[0] else sale[0])
    return len(poses)


def fouiller(v, alea, cible):
    """Répartit le butin : au plus `cible` conteneurs, la moitié au moins dans les meubles neufs (cuisine, chevets, bureaux, bibliothèques, cartons…)."""
    import _degats as D
    neufs = [l for l in v.loot if l[3] in NEUFS]
    anciens = [l for l in v.loot if l[3] not in NEUFS]
    moitie = (cible + 1) // 2
    # 1. anciens qui ont leur jumeau neuf
    alea.shuffle(anciens)
    for l in list(anciens):
        x, y, z, n = int(l[0]), int(l[1]), int(l[2]), l[3]
        if n in ANCIENS and len(neufs) < moitie:
            f = B.decouper(v.nom_de(x, y, z))[1].get("facing", "south")
            D.enlever(v, x, y, z)
            if v.conteneur(x, y, z, ANCIENS[n], f):
                neufs.append(v.loot[-1])
            anciens.remove(l)
    # 2. décors qui deviennent fouillables
    lieux = []
    for i in __import__("numpy").unique(v.a):
        n, pr = B.decouper(NOMS[int(i)] or "air")
        c = n.split(":")[1]
        if n.startswith("heraliz_decors:") and c in FOUILLE and pr.get("case", "0") == "0":
            for y, z, x in __import__("numpy").argwhere(v.a == i):
                lieux.append((int(x), int(y) - v.cave, int(z), c, pr.get("facing", "south")))
    alea.shuffle(lieux)
    vus = {}
    lieux.sort(key=lambda q: vus.setdefault(q[3], len(vus)) and 0)       # mélange gardé
    faits = {}
    base = len(v.controler(False))
    for tour in (0, 1):
        for x, y, z, c, f in lieux:
            x, y, z = int(x), int(y), int(z)
            if len(neufs) >= moitie:
                break
            if faits.get(c, 0) > tour or B.base(v.lire(x, y, z)) != "heraliz_decors:" + c:
                continue
            e = _etat(v)
            D.enlever(v, x, y, z)
            nom = FOUILLE[c][int(alea.integers(len(FOUILLE[c])))]
            if v.conteneur(x, y, z, nom, f) and len(v.controler(False)) <= base:
                neufs.append(v.loot[-1])
                faits[c] = faits.get(c, 0) + 1
            else:
                _remettre(v, e)
    # 3. trop de butin : on retire d'anciens conteneurs, en gardant la variété
    while len(v.loot) > cible and anciens:
        l = anciens.pop()
        D.enlever(v, int(l[0]), int(l[1]), int(l[2]))


# ------------------------------------------------------------------------------------------------ neige sur les toits
def _neige():
    return Mat("snow_block", "d:neige_escalier", "d:neige_dalle")


VERTS = ("minecraft:grass_block", "minecraft:dirt", "minecraft:coarse_dirt", "minecraft:podzol", "minecraft:moss_block", "heraliz_decors:mousse_sol", "heraliz_decors:litiere", "minecraft:farmland", "minecraft:rooted_dirt")
HERBES_ = ("grass", "fern", "tall_grass", "large_fern", "poppy", "dandelion", "oxeye_daisy", "azure_bluet", "cornflower", "rose_bush", "lilac", "peony", "allium", "white_tulip", "red_tulip", "wheat", "carrots", "potatoes",
           "beetroots", "sweet_berry_bush", "moss_carpet", "vine")
_VITRES = ("glass", "verre", "vitr", "_door", "porte", "fenetre", "volet", "trapdoor", "lucarne")


def _racine(c):
    """« tuile_brune_escalier », « tuile_brune_dalle » et « tuile_brune » : même matière."""
    for q in ("_stairs", "_slab", "_escalier", "_dalle", "_planks"):
        if c.endswith(q):
            return c[:-len(q)]
    return c[:-1] if c.endswith(("bricks", "tiles")) else c


def enneiger(v, alea, dose=2):
    """Neige sur tout ce qui voit le ciel. Toit en pente : une couverture d'un bloc d'épaisseur posée SUR le toit (la charpente garde sa couleur dessous, la rive et l'égout restent nus), avec de grandes trouées
    là où la neige a glissé et autour des cheminées ; toit en dalles : dalles de neige ; terrasses et murs : couches fines ; sol du jardin : neige. dose 1 à 3 : 50, 88 ou 98 % des toits."""
    import numpy as np
    from collections import Counter
    from scipy import ndimage as nd
    m, A, P, L = _neige(), v.a, v.p, v.l
    part = {1: .50, 2: .88, 3: .98}[int(dose)]
    haut, nat, inf = np.full((P, L), -9), np.zeros((P, L), np.int8), {}
    for z in range(P):
        for x in range(L):
            c = np.flatnonzero(A[:, z, x] > 1)
            if not len(c):
                continue
            y = int(c[-1]) - v.cave
            b_, pr = B.decouper(v.nom_de(x, y, z))
            while y > 0 and b_.split(":")[-1] in HERBES_:                  # plantes d'été : enlevées
                v.pose(x, y, z, "air")
                y -= 1
                b_, pr = B.decouper(v.nom_de(x, y, z)) if v.lire(x, y, z) > 1 else ("", {})
            if not b_:
                continue
            c = b_.split(":")[-1]
            haut[z, x] = y
            inf[z, x] = (b_, c, pr)
            nat[z, x] = 1 if c.endswith(("_stairs", "_escalier")) and pr.get("half") == "bottom" else 2 if c.endswith(("_slab", "_dalle")) and "type" in pr else \
                3 if B.DEFS[b_]["plein"] and "leaves" not in c and "loot" not in b_ and not any(q in c for q in _VITRES) else 4
    # ---- le toit : les matières d'escaliers et de dalles les plus vues d'en haut, plus les blocs pleins de même matière qui les touchent
    vus = Counter(_racine(inf[k][1]) for k in inf if haut[k] >= 2 and nat[k] in (1, 2))
    fam = {k for k, n in vus.items() if n >= max(12, .10 * sum(vus.values()))}
    pente = np.zeros((P, L), bool)
    for k in inf:
        pente[k] = haut[k] >= 2 and nat[k] in (1, 2) and _racine(inf[k][1]) in fam
    croix = nd.generate_binary_structure(2, 1)
    large = nd.binary_dilation(pente, croix)
    for k in inf:
        if large[k] and nat[k] == 3 and haut[k] >= 2 and _racine(inf[k][1]) in fam:
            pente[k] = True
    colle = v.nom.replace("neige_", "").startswith(("mitoyenne", "bourg_", "ville_immeuble"))
    Hb = np.pad(haut, 1, constant_values=-9)
    if colle:                                                            # mur mitoyen : le toit continue chez le voisin (est et ouest seulement)
        Hb[1:-1, 0], Hb[1:-1, -1] = haut[:, 0], haut[:, -1]
    bas = np.minimum(np.minimum(Hb[:-2, 1:-1], Hb[2:, 1:-1]), np.minimum(Hb[1:-1, :-2], Hb[1:-1, 2:]))
    rive = haut - bas >= 3
    med = np.median(haut[haut >= 0]) if (haut >= 0).any() else 0
    feu = np.zeros((P, L), bool)                                         # la neige fond autour d'une souche de cheminée
    for z, x in inf:
        if haut[z, x] > med + 2:
            w = haut[max(0, z - 2):z + 3, max(0, x - 2):x + 3]
            feu[z, x] = haut[z, x] >= w.max() and (w < haut[z, x] - 1).mean() > .6
    chaud = nd.binary_dilation(feu, croix, iterations=2)
    b = nd.gaussian_filter(alea.normal(size=(P + 30, L + 30)), 3.6)[15:-15, 15:-15]
    b = b / max(1e-6, b.std())
    dedans = pente & ~rive
    for x0, z0, x1, z1 in v.notes.pop("sans_neige", ()):                 # passages déneigés (escalier public…)
        dedans[z0:z1 + 1, x0:x1 + 1] = False
        b[z0:z1 + 1, x0:x1 + 1] = -9
    couvert = dedans
    if dedans.any():
        bt = b + .05 * np.minimum(nd.distance_transform_edt(~(rive & pente)), 6)        # la neige glisse d'abord près du bord
        couvert = dedans & (bt >= np.quantile(bt[dedans], 1 - part)) & ~(chaud & (dose < 3))
        for _ in range(3):                                               # ni marche seule, ni trou d'un bloc
            f = nd.uniform_filter(couvert.astype(float), 3) / np.maximum(nd.uniform_filter(dedans.astype(float), 3), 1e-6)
            couvert = dedans & (f > .5) & ~(chaud & (dose < 3))
        lot, n = nd.label(couvert)                                       # ni plaque isolée de quelques blocs
        if n:
            couvert &= np.bincount(lot.ravel())[lot] >= 7
    s = np.quantile(b, 1 - part)
    V4 = ((1, 0), (-1, 0), (0, 1), (0, -1))

    def vitre(x, y, z):
        return any(any(q in v.nom_de(x + dx, y, z + dz) for q in _VITRES) for dx, dz in V4 if v.lire(x + dx, y, z + dz) > 1)

    pose = np.full((P, L), -9)                                           # dessus de la couverture posée sur les marches
    for z, x in zip(*np.nonzero(couvert & (nat == 1))):
        z, x = int(z), int(x)
        y, (b_, c, pr) = int(haut[z, x]), inf[z, x]
        dx, dz = VEC[pr["facing"]][0], VEC[pr["facing"]][-1]
        zz, xx, t = z + dz, x + dx, y + 1
        if 0 <= zz < P and 0 <= xx < L and pente[zz, xx] and haut[zz, xx] - y == 2 and (nat[zz, xx] != 1 or inf[zz, xx][2].get("facing") == pr["facing"]):
            t = y + 2                                                    # toit raide, deux blocs de haut par bloc d'avancée
        if t >= v.h or any(not v.libre(x, q, z) for q in range(y + 1, t + 1)) or any(vitre(x, q, z) for q in range(y + 1, t + 1)):
            continue
        for q in range(y + 1, t):
            v.pose(x, q, z, m.p)
        v.pose(x, t, z, avec(m.e, facing=pr["facing"], half="bottom", shape=pr.get("shape", "straight")))
        pose[z, x] = t
    for z, x in inf:
        y, (b_, c, pr) = int(haut[z, x]), inf[z, x]
        if b_ in VERTS:
            v.pose(x, y, z, "snow_block")
            n = int((b[z, x] - .5) * 2.5)
            if n > 0 and y + 1 < v.h and v.lire(x, y + 1, z) == 0:
                v.pose(x, y + 1, z, "d:couche_neige[niveau=%d]" % min(3, n))
            continue
        if y < 1 or nat[z, x] in (0, 1, 4) or (chaud[z, x] and dose < 3):
            continue
        cotes = [int(pose[z + dz, x + dx]) for dx, dz in V4 if 0 <= z + dz < P and 0 <= x + dx < L and pose[z + dz, x + dx] > -9]
        if pente[z, x] and nat[z, x] == 2:
            if cotes and pr["type"] == "bottom" and max(cotes) == y:     # dalle de faîtage entre deux pans couverts
                v.pose(x, y, z, m.p)
            elif cotes and pr["type"] != "bottom" and y + 1 < v.h and v.libre(x, y + 1, z):
                v.pose(x, y + 1, z, "d:couche_neige[niveau=3]")
            elif couvert[z, x]:
                v.pose(x, y, z, avec(m.d, type=pr["type"]) if pr["type"] != "double" else m.p)
                if v.libre(x, y - 1, z) and v.libre(x, y - 2, z) and v.libre(x, y - 3, z):                     # vu de dessous, le toit garde sa matière
                    v.pose(x, y - 1, z, avec(b_, type="top"))
            continue
        if couvert[z, x] and nat[z, x] == 3 and not cotes and any(0 <= z + dz < P and 0 <= x + dx < L and couvert[z + dz, x + dx] and nat[z + dz, x + dx] == 2 for dx, dz in V4):
            v.pose(x, y, z, m.p)                                         # bloc plein pris dans un toit en dalles (au droit d'un pignon)
            continue
        if y + 1 >= v.h or not v.libre(x, y + 1, z):
            continue
        if nat[z, x] == 2:
            if b[z, x] >= s:
                v.pose(x, y, z, avec(m.d, type=pr["type"]) if pr["type"] != "double" else m.p)
        elif cotes and max(cotes) == y + 1 and pente[z, x]:
            v.pose(x, y + 1, z, m.p)
        elif cotes or b[z, x] >= s:
            v.pose(x, y + 1, z, "d:couche_neige[niveau=%d]" % (3 if cotes else 2 if rive[z, x] else int(1 + min(4, max(0, (b[z, x] - s) * 2.2)))))


def repeindre(v, bloc):
    """Change la matière dominante des façades (faces vues du dehors seulement : les pièces gardent leurs murs). Encadrements, soubassement et toit ne changent pas."""
    import numpy as np
    from collections import Counter
    from scipy import ndimage as nd
    A = v.a[v.cave + 1:]
    noms = [B.NOMS[i] or "" for i in range(len(B.NOMS))]
    plein, ferme = np.zeros(len(noms), bool), np.zeros(len(noms), bool)
    for i in np.unique(A):
        if i > 1:
            b_ = noms[int(i)].split("[")[0]
            plein[i] = bool(B.DEFS[b_]["plein"]) and "loot" not in b_
            ferme[i] = plein[i] or any(q in b_ for q in _VITRES)
    P = np.pad(~ferme[A], ((0, 1), (1, 1), (1, 1)), constant_values=True)
    lot, _ = nd.label(P)
    dehors = lot == lot[-1, 0, 0]
    vu = np.zeros(A.shape, bool)
    for a, b in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        vu |= np.roll(dehors, (-a, -b), (1, 2))[:-1, 1:-1, 1:-1]
    vu &= plein[A]
    base = lambda i: noms[i].split("[")[0].replace("_use", "")
    c = Counter()
    for i, n in zip(*np.unique(A[vu], return_counts=True)):
        if not any(q in noms[int(i)] for q in ("tuile", "deepslate_tile", "tole", "bardeau", "_log", "snow", "neige")):
            c[base(int(i))] += int(n)
    if not c:
        return 0
    mur = c.most_common(1)[0][0]
    ids = [int(i) for i in np.unique(A[vu]) if base(int(i)) == mur]
    m = vu & np.isin(A, ids)
    A[m] = B.ID(bloc)
    return int(m.sum())


def maison(nom, genre, taille, butin=None, scenes=None, **k):
    """Comme @batiment, avec : pièces signature (scenes : [(boite, thème, réglages)]), butin réparti dans les meubles neufs, et l'option degats (0 à 3)."""
    from registre import batiment
    b = batiment(nom, genre, taille, **k)
    r = REGLAGES.get(nom, (0, []))
    butin, scenes = r[0] if butin is None else butin, r[1] if scenes is None else scenes

    def poser(f):
        def g(v, alea, o):
            f(v, alea, o)
            for q in scenes:
                signature(v, alea, q[0], q[1], **(q[2] if len(q) > 2 else {}))
            if butin:
                fouiller(v, alea, butin)
            if o.get("degats"):
                abimer(v, alea, o["degats"])
            if o.get("facade"):
                repeindre(v, o["facade"])
            if o.get("neige"):
                enneiger(v, alea, o["neige"])
        g.__module__, g.__name__ = f.__module__, f.__name__
        b(g)
        return f
    return poser


# ------------------------------------------------------------------------------------------------ murs de rondins, bois de chauffage
def rondins(v, x0, z0, x1, z1, y0, y1, m="spruce_log", croises=True):
    """Murs de rondins couchés déjà posés en `m` : chaque rondin suit son mur, et les bouts se croisent aux angles."""
    nom = etat(m).split("[")[0]
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                ns, eo = z in (z0, z1), x in (x0, x1)
                if (ns or eo) and B.base(v.lire(x, y, z)) == nom:
                    a = ("x" if y % 2 else "z") if ns and eo else "x" if ns else "z"
                    v.pose(x, y, z, "%s[axis=%s]" % (m, a))
        if croises:
            bouts = [(x0, z, -1, 0) for z in (z0, z1)] + [(x1, z, 1, 0) for z in (z0, z1)] if y % 2 else [(x, z0, 0, -1) for x in (x0, x1)] + [(x, z1, 0, 1) for x in (x0, x1)]
            for x, z, dx, dz in bouts:
                if B.base(v.lire(x, y, z)) == nom and v.dedans(x + dx, y, z + dz) and v.libre(x + dx, y, z + dz):
                    v.pose(x + dx, y, z + dz, "%s[axis=%s]" % (m, "x" if dx else "z"))


def buches(v, x0, y0, z0, x1, y1, z1, m="spruce_log", axe="z"):
    """Tas de bûches bien rangé, un peu plus bas aux bouts."""
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            u, a, b = (x, x0, x1) if axe == "z" else (z, z0, z1)
            h = y1 - (1 if u in (a, b) and y1 > y0 else 0)
            for y in range(y0, h + 1):
                if v.libre(x, y, z):
                    v.pose(x, y, z, "%s[axis=%s]" % (m, axe))
