"""Aides des souterrains (bunkers, mine, abris, égouts) : salles à murs séparés, passages, portes en niche, escaliers, tubes au plafond,
meubles adossés aux murs. Côtés : "n", "s", "o" (ouest), "e". f = plancher ; on marche à f + 1 ; h = hauteur libre."""
import math

import numpy as np
from numba import njit

import blocs as B
from blocs import avec
from volume import CONT, PROPS, VEC, OPP, DROITE, cellule

REGARD = {"n": "south", "s": "north", "o": "east", "e": "west"}          # adossé à ce mur, un meuble regarde de l'autre côté
VERS = {"n": "north", "s": "south", "o": "west", "e": "east"}


def _nom(nom):
    return nom.split(":")[-1]


def cellules(nom, face):
    """Cases prises par un conteneur ou un décor, décalages depuis sa case d'ancrage, une fois tourné."""
    n = _nom(nom)
    if n in CONT:
        c = CONT[n]["cellules"]
    else:
        k = "heraliz_decors:" + n
        t = (B.PREVUS.get(k) or PROPS.get(k) or {}).get("taille") or [1, 1, 1]
        c = [(i, j, -q) for j in range(t[1]) for q in range(t[2]) for i in range(t[0])]
    return [cellule(tuple(q), face) for q in c]


def objet(v, x, y, z, nom, face="south", **pr):
    """Conteneur, décor ou simple bloc, tourné vers `face`."""
    n = _nom(nom)
    if n in CONT:
        return v.conteneur(x, y, z, n, face)
    if "[" not in nom and (":" not in nom or nom.startswith("d:")) and "heraliz_decors:" + n in B.DEFS:
        return v.meuble(x, y, z, n, face, **pr)
    d = B.DEFS[B.decouper(nom)[0]] if B.decouper(nom)[0] in B.DEFS else B.etat(nom)
    if "facing" in d["p"] and "facing" not in pr and "facing=" not in nom:
        pr["facing"] = face
    if not v.dedans(x, y, z) or not v.libre(x, y, z):
        v.avis.append("%s ne tient pas en %s : %s" % (nom, (x, y, z), v.nom_de(x, y, z) or "le bord"))
        return False
    v.pose(x, y, z, avec(nom, **pr) if pr else nom)
    return True


class Salle:
    """Pièce creusée : intérieur x0..x1, z0..z1 (bornes comprises), un rang de murs À ELLE autour (deux pièces voisines : deux blocs entre elles)."""

    def __init__(self, v, x0, z0, x1, z1, f, h=4, mur="d:mur_prison", bas="d:mur_prison_bas", sol="d:sol_prison", plafond="gray_wool", nom="", haut=None):
        self.v, self.x0, self.z0, self.x1, self.z1, self.f, self.h, self.nom = v, x0, z0, x1, z1, f, h, nom
        self.murs, self.bas, self.dalle = mur, bas, sol
        v.vide(x0, f + 1, z0, x1, f + h, z1)
        v.murs(x0 - 1, f + 1, z0 - 1, x1 + 1, f + h, z1 + 1, mur)
        if bas:
            v.murs(x0 - 1, f + 1, z0 - 1, x1 + 1, f + 1, z1 + 1, bas)
        if haut:
            v.murs(x0 - 1, f + h, z0 - 1, x1 + 1, f + h, z1 + 1, haut)
        v.boite(x0 - 1, f, z0 - 1, x1 + 1, f, z1 + 1, sol)
        v.boite(x0 - 1, f + h + 1, z0 - 1, x1 + 1, f + h + 1, z1 + 1, plafond)
        if nom:
            v.notes.setdefault("pieces", []).append({"p": [x0, f + 1, z0], "q": [x1, f + h, z1], "nom": nom})

    # -------------------------------------------------------------- places
    def adosse(self, cote, pos, nom, haut=1, face=None, recul=0, **pr):
        """Objet dos au mur `cote` ; pos : case de départ le long du mur, comptée depuis l'ouest (n, s) ou le nord (o, e) ; négatif : depuis l'autre bout."""
        f = face or REGARD[cote]
        c = cellules(nom, f)
        ax, az = min(q[0] for q in c), min(q[2] for q in c)
        bx, bz = max(q[0] for q in c), max(q[2] for q in c)
        if cote in "ns":
            n = self.x1 - self.x0 + 1
            x = self.x0 + pos - ax if pos >= 0 else self.x0 + n + pos - bx
            z = self.z0 - az + recul if cote == "n" else self.z1 - bz - recul
        else:
            n = self.z1 - self.z0 + 1
            z = self.z0 + pos - az if pos >= 0 else self.z0 + n + pos - bz
            x = self.x0 - ax + recul if cote == "o" else self.x1 - bx - recul
        return objet(self.v, x, self.f + haut, z, nom, f, **pr)

    def rang(self, cote, pos, noms, pas=None, haut=1, **pr):
        """Plusieurs objets côte à côte contre un mur ; None laisse un trou d'une case."""
        for n in noms:
            if n is None:
                pos += 1
                continue
            c = cellules(n, REGARD[cote])
            l = (max(q[0] for q in c) - min(q[0] for q in c) if cote in "ns" else max(q[2] for q in c) - min(q[2] for q in c)) + 1
            self.adosse(cote, pos, n, haut, **pr)
            pos += pas or l
        return pos

    def a(self, x, z, nom, face="south", haut=1, **pr):
        """Objet au milieu : (x, z) = coin nord-ouest de sa place, compté depuis le coin nord-ouest de la pièce (négatif : depuis l'autre bout)."""
        c = cellules(nom, face)
        x = self.x0 + x if x >= 0 else self.x1 + 1 + x
        z = self.z0 + z if z >= 0 else self.z1 + 1 + z
        return objet(self.v, x - min(q[0] for q in c), self.f + haut, z - min(q[2] for q in c), nom, face, **pr)

    def plafond(self, x, z, nom, face="south", **pr):
        x = self.x0 + x if x >= 0 else self.x1 + 1 + x
        z = self.z0 + z if z >= 0 else self.z1 + 1 + z
        return objet(self.v, x, self.f + self.h, z, nom, face, **pr)

    def tubes(self, points, etats, face="south"):
        """Tubes au plafond : etats = une lettre par point ; A allumé, E éteint, D décroché, U lampe d'urgence rouge, . rien."""
        for (x, z), e in zip(points, etats):
            if e != ".":
                self.plafond(x, z, {"A": "d:neon_plafonnier", "E": "d:neon_plafonnier_eteint", "D": "d:neon_decroche", "U": "d:lampe_urgence"}[e],
                             **({} if e == "U" else {"face": face}))

    def dallage(self, x0, z0, x1, z1, bloc):
        """Change le sol (coordonnées de la pièce)."""
        X = lambda x: self.x0 + x if x >= 0 else self.x1 + 1 + x  # noqa: E731
        Z = lambda z: self.z0 + z if z >= 0 else self.z1 + 1 + z  # noqa: E731
        self.v.boite(X(x0), self.f, Z(z0), X(x1), self.f, Z(z1), bloc)

    def bureau(self, x, z, face, bureau="d:bureau_travail", chaise="d:chaise_bureau"):
        """Bureau et sa chaise : `face` = côté où l'on s'assoit ; (x, z) = coin nord-ouest du bureau dans la pièce."""
        self.a(x, z, bureau, face)
        if chaise:
            c = cellules(bureau, face)
            dx, dz = VEC[face]
            lx, lz = max(q[0] for q in c) - min(q[0] for q in c), max(q[2] for q in c) - min(q[2] for q in c)
            cx = x + (lx if dx > 0 else 0) + dx if dx else x + lx // 2
            cz = z + (lz if dz > 0 else 0) + dz if dz else z + lz // 2
            self.a(cx, cz, chaise, OPP[face] if "renversee" not in chaise else DROITE[face])


# ------------------------------------------------------------------------------------------------ passages
def passage(v, x0, z0, x1, z1, f, h=3, sol=None, linteau=None):
    """Ouverture libre à travers les murs (bornes comprises)."""
    v.vide(x0, f + 1, z0, x1, f + h, z1)
    if sol:
        v.boite(x0, f, z0, x1, f, z1, sol)
    if linteau:
        v.boite(x0, f + h + 1, z0, x1, f + h + 1, z1, linteau)


def porte(v, x, z, f, vers, bloc="b:door_bunker", charniere="left", ouverte=False, double=False, prof=2, h=2, cote=1, sol=None):
    """Porte à travers un double mur. (x, z) : première case du mur, côté couloir ; vers : « n s o e », sens dans lequel on ENTRE.
    cote : rang du mur qui porte la porte (0 : côté couloir, 1 : au fond de la niche, au ras de la pièce)."""
    dx, dz = VEC[VERS[vers]]
    rx, rz = VEC[DROITE[VERS[vers]]]
    n = 2 if double else 1
    for i in range(prof):
        for k in range(n):
            a, c = x + dx * i + rx * k, z + dz * i + rz * k
            v.vide(a, f + 1, c, a, f + h, c)
            if sol:
                v.pose(a, f, c, sol)
    a, c = x + dx * cote, z + dz * cote
    face = OPP[VERS[vers]]
    if double:
        # vu en sortant (vers `face`), le battant de gauche est à droite de celui qui entre
        v.porte(a + rx, f + 1, c + rz, bloc, face, "left", ouverte)
        v.porte(a, f + 1, c, bloc, face, "right", ouverte)
    else:
        v.porte(a, f + 1, c, bloc, face, charniere, ouverte)


def cadre(v, x0, z0, x1, z1, f, h, bloc):
    """Encadrement en relief autour d'une ouverture : montants et linteau (l'ouverture x0..x1, z0..z1 est dans un seul axe)."""
    if z0 == z1:
        v.boite(x0 - 1, f + 1, z0, x0 - 1, f + h + 1, z0, bloc)
        v.boite(x1 + 1, f + 1, z0, x1 + 1, f + h + 1, z0, bloc)
        v.boite(x0, f + h + 1, z0, x1, f + h + 1, z0, bloc)
    else:
        v.boite(x0, f + 1, z0 - 1, x0, f + h + 1, z0 - 1, bloc)
        v.boite(x0, f + 1, z1 + 1, x0, f + h + 1, z1 + 1, bloc)
        v.boite(x0, f + h + 1, z0, x0, f + h + 1, z1, bloc)


def garde(v, x, y, z, *cotes):
    """Garde-corps de métal sur un ou plusieurs bords de la case (« n », « s », « o », « e »)."""
    n = "d:garde_corps_gris" if "heraliz_decors:garde_corps_gris" in B.DEFS else "d:garde_corps"
    v.pose(x, y, z, "%s[%s]" % (n, ",".join("%s=%s" % (VERS[c], "true" if c in cotes else "false") for c in "nsoe")))


def lit_superpose(v, x, y, z, face):
    """Lit superposé en métal : (x, z) = pied du lit, `face` = vers celui qui le regarde ; la tête est derrière."""
    dx, dz = VEC[OPP[face]]
    for p, a, c in (("pied", x, z), ("tete", x + dx, z + dz)):
        if not v.dedans(a, y, c) or not v.libre(a, y, c) or not v.libre(a, y + 1, c):
            v.avis.append("lit superposé : place prise en %s" % ((a, y, c),))
            return
        v.pose(a, y, c, "d:lit_superpose[facing=%s,partie=%s]" % (face, p))


def ligne(v, x0, y, z0, x1, z1, e):
    """Suite de blocs le long d'un axe (tuyaux, chemins de câbles)."""
    v.boite(x0, y, z0, x1, y, z1, e)


# ------------------------------------------------------------------------------------------------ relief
def bruit(alea, forme, taille):
    """Bruit doux entre -1 et 1 environ (bicubique léger)."""
    n0, n1 = int(math.ceil(forme[0] / taille)) + 4, int(math.ceil(forme[1] / taille)) + 4
    g = alea.normal(size=(n0, n1))
    a = (np.arange(forme[0]) / taille + alea.random())[:, None]
    b = (np.arange(forme[1]) / taille + alea.random())[None, :]
    i, j = np.floor(a).astype(int), np.floor(b).astype(int)
    u, w = a - i, b - j
    u, w = u * u * (3 - 2 * u), w * w * (3 - 2 * w)
    q = lambda p, r: g[np.broadcast_to(i + p, forme), np.broadcast_to(j + r, forme)]  # noqa: E731
    return (q(0, 0) * (1 - u) + q(1, 0) * u) * (1 - w) + (q(0, 1) * (1 - u) + q(1, 1) * u) * w


def butte(v, h, sol=0, dessus="grass_block", terre="dirt", roche="stone", garder=None):
    """Remplit une colline sous le relief h[z, x] (hauteur du dernier bloc) sans toucher aux blocs déjà posés. garder : masque [z, x] des colonnes à laisser vides."""
    for y in range(sol, v.h):
        s = v.a[y + v.cave]
        libre = s == 0
        if garder is not None:
            libre &= ~garder
        s[libre & (h == y)] = B.ID(dessus)
        s[libre & (h > y) & (h <= y + 3)] = B.ID(terre)
        s[libre & (h > y + 3)] = B.ID(roche)


# ------------------------------------------------------------------------------------------------ couloirs
def couloirs(v, f, rects, h=4, mur="d:mur_prison", bas="d:mur_prison_bas", sol="d:sol_prison", plafond="gray_wool", nom="Couloir"):
    """Réseau de couloirs qui se croisent : murs de tous, puis intérieurs de tous (les croisements restent ouverts)."""
    l = [Salle(v, *r, f, h, mur, bas, sol, plafond, "%s %d" % (nom, i + 1)) for i, r in enumerate(rects)]
    for s in l:
        v.vide(s.x0, f + 1, s.z0, s.x1, f + h, s.z1)
    return l


def escalier_droit(v, x0, x1, zbas, zhaut, fbas, fhaut, bloc, sous="d:beton_banche"):
    """Volée droite le long de z, de (zbas, plancher fbas) à (zhaut, plancher fhaut) ; largeur x0..x1 ; une marche par bloc ; un rang de béton dessous."""
    n = fhaut - fbas
    s = 1 if zhaut > zbas else -1
    face = "south" if s > 0 else "north"
    for i in range(n):
        z, y = zbas + s * i, fbas + 1 + i
        v.boite(x0, y, z, x1, y, z, avec(bloc, facing=face, half="bottom"))
        if sous and v.lire(x0, y - 1, z) < 2:
            v.boite(x0, y - 1, z, x1, y - 1, z, sous)


# ------------------------------------------------------------------------------------------------ ossature et lumière d'une pièce
def ossature(s, axe, places, bloc="d:beton_banche", pilastres=True, haut=None):
    """Poutres de béton sous le plafond (axe "x" : d'est en ouest, à ces z de la pièce ; "z" : du nord au sud, à ces x), avec un pilastre à chaque bout
    quand le mur est plein et la place libre. À appeler APRÈS les meubles et les tubes."""
    v, f, h = s.v, s.f, haut or s.h
    n = (s.z1 - s.z0 if axe == "x" else s.x1 - s.x0) + 1
    for p in places:
        p = p if p >= 0 else n + p
        c = [(x, s.z0 + p) for x in range(s.x0, s.x1 + 1)] if axe == "x" else [(s.x0 + p, z) for z in range(s.z0, s.z1 + 1)]
        for x, z in c:
            if v.libre(x, f + h, z):
                v.pose(x, f + h, z, bloc)
        if not pilastres:
            continue
        for (x, z), (dx, dz) in zip((c[0], c[-1]), ((-1, 0), (1, 0)) if axe == "x" else ((0, -1), (0, 1))):
            if all(v.libre(x, f + k, z) for k in range(1, h)) and all(B.famille(v.lire(x + dx, f + k, z + dz))[1] for k in (1, 2)) and \
                    not any("door" in v.nom_de(x + a, f + 1, z + b) or "porte" in v.nom_de(x + a, f + 1, z + b) for a in (-1, 0, 1) for b in (-1, 0, 1)):
                v.boite(x, f + 1, z, x, f + h - 1, z, bloc)


def grille(s, nx, nz, etats, face="south", sauf=()):
    """Tubes régulièrement espacés : nx par nz, une lettre par tube (A allumé, E éteint, D décroché, U urgence, . rien), rang par rang depuis le nord-ouest."""
    L, P = s.x1 - s.x0 + 1, s.z1 - s.z0 + 1
    pts = [(int((i + 0.5) * L / nx), int((j + 0.5) * P / nz)) for j in range(nz) for i in range(nx)]
    e = "".join(c for c in etats if c in "AEDU.")
    for (x, z), c in zip(pts, e):
        if (x, z) not in sauf and s.v.libre(s.x0 + x, s.f + s.h, s.z0 + z):
            s.tubes([(x, z)], c, face)


def vitre(v, x0, z0, x1, z1, y0, y1, bloc="glass_pane"):
    """Baie vitrée à travers un double mur : la première épaisseur (x0/z0) reçoit le verre, l'autre s'ouvre."""
    v.vide(x0, y0, z0, x1, y1, z1)
    if x1 - x0 < z1 - z0:
        v.boite(x0, y0, z0, x0, y1, z1, bloc)
    else:
        v.boite(x0, y0, z0, x1, y1, z0, bloc)


# ------------------------------------------------------------------------------------------------ colline en couches fines, boisée
_FORMES = {}
_RAYONS = {}                                                                     # rayon de couronne de chaque forme (même règle d'écart que toute l'île)


def formes():
    """Arbres, buissons, rochers et troncs couchés de l'équipe du terrain : {famille: [tableaux dx, dy, dz, bloc, rang]} ; rang 0 feuillage, 1 branche, 2 tronc, 3 racine.
    Passe par terrain/vegetation.py (mêmes arbres que toute l'île, modèles 3D compris) ; à défaut, terrain/arbres.py."""
    if _FORMES:
        return _FORMES
    import importlib.util
    from pathlib import Path
    ici = Path(B.__file__).resolve().parent / "terrain"

    def module(nom):
        s = importlib.util.spec_from_file_location("ile_bunker_" + nom, ici / (nom + ".py"))
        m = importlib.util.module_from_spec(s)
        s.loader.exec_module(m)
        return m
    try:
        F = module("vegetation").formes()
        for k, l in F["idx"].items():
            d3 = k in F["modeles"]
            for i in l:
                for q in range(int(F["quarts"][i])):
                    a = F["b"][F["deb"][i + q]:F["deb"][i + q + 1]].copy()
                    if d3:
                        a[a[:, 4] == 1, 4] = 0
                    _FORMES.setdefault(k, []).append(a)
                    _RAYONS[id(a)] = float(F["ray"][i])
    except Exception as e:  # noqa: BLE001
        print("[bunker] vegetation.py indisponible (%s) : arbres en blocs" % e)
        _FORMES.clear()
        _FORMES.update(module("arbres").tout())
    return _FORMES


def butte_fine(v, s, matiere, garder=None, fond=0):
    """Colline au huitième de bloc. s[z, x] : hauteur du dessus du sol (1.0 = dessus du bloc y 0) ; 1.0 et moins : rien. matiere[z, x] : 0 herbe, 1 litière,
    2 mousse, 3 roche, 4 terre. fond : profondeur de l'assise sous le sol (0 : aucune). Ne touche pas aux blocs déjà posés. -> dessus[z, x], dernier bloc plein de la butte (-99 : rien)."""
    q = np.round(s * 8).astype(int)
    plein, reste = q // 8 - 1, q % 8                                             # dernier bloc plein, huitièmes au-dessus
    ok = q > 8
    if garder is not None:
        ok &= ~garder
    pleins = ("grass_block[snowy=false]", "d:litiere", "d:mousse_sol", "stone", "dirt")
    fines = ("d:couche_herbe", "d:couche_litiere", "d:couche_mousse", "d:couche_roche", "d:couche_terre")
    for y in range(fond, 0):                                                     # assise : la butte ne flotte pas au-dessus d'un creux du terrain
        t = v.a[y + v.cave]
        t[(t == 0) & ok] = B.ID("stone" if y < -3 else "dirt")
    for y in range(0, v.h):
        t = v.a[y + v.cave]
        libre = (t == 0) & ok
        if not libre.any():
            continue
        t[libre & (y < plein) & (y >= plein - 3)] = B.ID("dirt")
        t[libre & (y < plein - 3)] = B.ID("stone")
        for m in range(5):
            w = libre & (matiere == m)
            t[w & (y == plein)] = B.ID(pleins[m])
            for n in range(1, 8):
                r = w & (y == plein + 1) & (reste == n)
                if r.any():
                    t[r] = B.ID("%s[niveau=%d]" % (fines[m], n))
    return np.where(ok, plein, -99)


def _poser_forme(v, forme, x, z, dessus, dur=True):
    """Pose une plante au pied (x, z). Faux si son bois rencontre du bâti."""
    y0 = int(dessus[z, x]) + 1
    if y0 < 0:
        return False
    vus = []
    for dx, dy, dz, i, r in forme:
        X, Z = x + int(dx), z + int(dz)
        Y = y0 + int(dy)
        if r == 3 and 0 <= Z < v.p and 0 <= X < v.l:
            Y = int(dessus[Z, X]) + 1 if dessus[Z, X] > -50 else y0
        if not v.dedans(X, Y, Z):
            if r in (1, 2):
                return False
            continue
        e = v.lire(X, Y, Z)
        mou = e < 2 or "couche_" in B.NOMS[e] or "leaves" in B.NOMS[e] or any(k in B.NOMS[e] for k in ("grass[", ":grass", "fern", "bush"))
        if not mou:
            if r == 2 and dur:
                return False
            continue
        if r == 0 and e >= 2 and "leaves" not in B.NOMS[e] and "couche_" not in B.NOMS[e]:
            continue
        vus.append((X, Y, Z, int(i), int(r)))
    for X, Y, Z, i, r in vus:
        if r == 0 and v.lire(X, Y, Z) >= 2:
            continue
        v.a[Y + v.cave, Z, X] = i
    return True


def _au_hasard(v, F, alea, familles, x, z, dessus):
    """Pose une forme prise dans la première famille qui existe (nom exact, sinon début de nom)."""
    for k in familles:
        l = F.get(k) or [f for q in sorted(F) if q.startswith(k) for f in F[q]]
        if l:
            return _poser_forme(v, l[int(alea.integers(len(l)))], int(x), int(z), dessus)
    return False


def planter(v, alea, dessus, permis, essences, espace=4.6, sousbois=0.05, rochers=0.0012):
    """Forêt sur la butte. permis[z, x] : pied d'arbre possible ; essences : {famille: poids} ; espace : distance entre troncs. -> nombre d'arbres."""
    F = formes()
    essences = {k: w for k, w in essences.items() if F.get(k)} or {next(iter(F)): 1.0}      # les familles changent : on prend celles qui existent
    noms, poids = list(essences), np.array(list(essences.values()), float)
    poids /= poids.sum()
    pts = np.argwhere(permis & (dessus > -50))
    alea.shuffle(pts)
    pris, n = [], 0
    serre = bruit(alea, dessus.shape, 13)
    for z, x in pts:
        e = espace * (1.0 + 0.35 * serre[z, x])
        if any((z - a) ** 2 + (x - b) ** 2 < e * e for a, b, _ in pris):
            continue
        f = F[noms[int(alea.choice(len(noms), p=poids))]]
        k = int(np.clip(alea.normal(len(f) * 0.52, len(f) * 0.26), 0, len(f) - 1))
        c = min(_RAYONS.get(id(f[k]), espace * 0.6), 5.5)
        if any((z - a) ** 2 + (x - b) ** 2 < (0.72 * (c + q)) ** 2 for a, b, q in pris):
            continue
        if _poser_forme(v, f[k], int(x), int(z), dessus):
            pris.append((z, x, c))
            n += 1
    for z, x in pts:
        r = alea.random()
        if v.lire(int(x), int(dessus[z, x]) + 1, int(z)) >= 2 and "couche_" not in v.nom_de(int(x), int(dessus[z, x]) + 1, int(z)):
            continue
        y = int(dessus[z, x]) + 1
        if r < rochers:
            _au_hasard(v, F, alea, ("rocher_moussu", "rocher"), x, z, dessus)
        elif r < rochers + 0.0012:
            _au_hasard(v, F, alea, ("souche", "couche_oak", "couche"), x, z, dessus)
        elif r < rochers + 0.004:
            _au_hasard(v, F, alea, ("buisson_vert", "buisson"), x, z, dessus)
        elif r < rochers + 0.004 + sousbois and v.lire(int(x), y, int(z)) == 0:
            v.pose(int(x), y, int(z), "fern" if alea.random() < 0.45 else "grass")
    return n


# ------------------------------------------------------------------------------------------------ murs habités
def nervures(s, pas=4, bloc="c:beton_bunker", debut=2, cotes="nsoe", haut=None):
    """Coffrages marqués : une bande verticale de béton boulonné tous les `pas` blocs dans l'épaisseur des murs (jamais sur une porte, une vitre ou une ouverture)."""
    v, f, h = s.v, s.f, haut or s.h
    i = B.ID(bloc)
    for c in cotes:
        n = (s.x1 - s.x0 if c in "ns" else s.z1 - s.z0) + 1
        for p in range(debut, n, pas):
            x, z = {"n": (s.x0 + p, s.z0 - 1), "s": (s.x0 + p, s.z1 + 1), "o": (s.x0 - 1, s.z0 + p), "e": (s.x1 + 1, s.z0 + p)}[c]
            col = [v.lire(x, f + k, z) for k in range(1, h + 1)]
            if all(e > 1 and B.famille(e)[1] and "carrelage" not in B.NOMS[e] for e in col):
                v.a[f + 1 + v.cave:f + h + 1 + v.cave, z, x] = i


def panneau(s, cote, p0, p1, y0, y1, bloc):
    """Panneau pris dans l'épaisseur du mur : cadrans, synoptique, cartes (p0..p1 le long du mur, y0..y1 au-dessus du plancher)."""
    v = s.v
    for p in range(p0, p1 + 1):
        x, z = {"n": (s.x0 + p, s.z0 - 1), "s": (s.x0 + p, s.z1 + 1), "o": (s.x0 - 1, s.z0 + p), "e": (s.x1 + 1, s.z0 + p)}[cote]
        for y in range(y0, y1 + 1):
            e = v.lire(x, s.f + y, z)
            if e > 1 and B.famille(e)[1]:
                v.pose(x, s.f + y, z, bloc)


def suspension(s, x, z, y, long=3, axe="x", etat="A"):
    """Luminaire suspendu : une tôle de `long` blocs tenue par deux chaînes, un tube dessous. y : hauteur du tube au-dessus du plancher."""
    v = s.v
    X, Z, Y = s.x0 + x, s.z0 + z, s.f + y
    c = [(X + i, Z) if axe == "x" else (X, Z + i) for i in range(long)]
    for a, b in c:
        v.pose(a, Y + 1, b, "d:tole_larmee_dalle[type=bottom]")
    for a, b in (c[0], c[-1]):
        for q in range(Y + 2, s.f + s.h + 1):
            if v.libre(a, q, b):
                v.pose(a, q, b, "chain[axis=y]")
    for k, (a, b) in enumerate(c):
        if k % 2 == 1 or long == 1:
            objet(v, a, Y, b, {"A": "d:neon_plafonnier", "E": "d:neon_plafonnier_eteint", "D": "d:neon_decroche"}[etat], "south" if axe == "x" else "east")


# ------------------------------------------------------------------------------------------------ roche : piton, grottes
def bruit3(alea, forme, taille):
    """Bruit doux [y, z, x] entre -1 et 1 environ. taille : nombre ou (y, z, x)."""
    t = (taille,) * 3 if not isinstance(taille, tuple) else taille
    g = alea.normal(size=[int(math.ceil(n / k)) + 3 for n, k in zip(forme, t)]).astype(np.float32)
    o = g
    for ax, (n, k) in enumerate(zip(forme, t)):
        i = np.arange(n) / k + alea.random()
        j = np.floor(i).astype(int)
        u = (i - j).astype(np.float32)
        u = (u * u * (3 - 2 * u)).reshape([-1 if q == ax else 1 for q in range(3)])
        o = np.take(o, j, ax) * (1 - u) + np.take(o, j + 1, ax) * u
    return o


def roche(alea, forme):
    """Tableau d'identifiants de roche de falaise [y, z, x] : pierre, andésite, tuf par grandes veines (mêmes matières que les falaises de l'île)."""
    n = bruit3(alea, forme, (4, 11, 11)) + 0.35 * bruit3(alea, forme, 3)
    a, b = np.quantile(n[::2, ::3, ::3], (0.62, 0.90))
    return np.where(n < a, B.ID("stone"), np.where(n < b, B.ID("andesite"), B.ID("tuff"))).astype(np.uint16)


def grotte(v, alea, x0, z0, x1, z1, f, h, amp=2.0, dome=3.0, sol=None, bord="gravel", nom=""):
    """Salle taillée dans la roche : contour irrégulier autour du rectangle (jusqu'à `amp` blocs au-delà), voûte qui se resserre en haut. Renvoie une Salle (rectangle utile)."""
    m = int(math.ceil(amp)) + 1
    X0, X1, Z0, Z1 = x0 - m, x1 + m, z0 - m, z1 + m
    z, x = np.mgrid[Z0:Z1 + 1, X0:X1 + 1]
    d = np.maximum(np.maximum(x0 - x, x - x1), np.maximum(z0 - z, z - z1)).astype(float)
    coin = np.hypot(np.maximum(np.maximum(x0 + 2.5 - x, x - x1 + 2.5), 0), np.maximum(np.maximum(z0 + 2.5 - z, z - z1 + 2.5), 0)) - 2.5
    d = np.maximum(d, coin)
    n = bruit3(alea, (h + 1, Z1 - Z0 + 1, X1 - X0 + 1), (3.5, 5.0, 5.0))
    for k in range(1, h + 1):
        ouvert = d <= amp * (0.45 + 0.75 * n[k]) - dome * (k / h) ** 4
        if k <= 3:
            ouvert |= d <= 0
        s = v.a[f + k + v.cave, Z0:Z1 + 1, X0:X1 + 1]
        s[ouvert] = 1
        if k == 1:
            bas = ouvert.copy()
    s = v.a[f + v.cave, Z0:Z1 + 1, X0:X1 + 1]
    if sol:
        s[bas] = B.ID(bord)
        s[bas & (d <= -0.6 + 0.8 * n[0])] = B.ID(sol)
    g = Salle.__new__(Salle)
    g.v, g.x0, g.z0, g.x1, g.z1, g.f, g.h, g.nom, g.murs, g.bas, g.dalle = v, x0, z0, x1, z1, f, h, nom, "stone", None, sol
    if nom:
        v.notes.setdefault("pieces", []).append({"p": [x0, f + 1, z0], "q": [x1, f + h, z1], "nom": nom})
    return g


def suspendu(v, x, y, z, etat="A", face="south", plafond=40):
    """Tube sous une plaque de tôle pendue par une chaîne jusqu'à la roche."""
    if not v.libre(x, y, z):
        return
    v.pose(x, y + 1, z, "d:tole_larmee_dalle[type=bottom]")
    q = y + 2
    while q < y + plafond and v.dedans(x, q, z) and v.libre(x, q, z):
        v.pose(x, q, z, "chain[axis=y]")
        q += 1
    objet(v, x, y, z, {"A": "d:neon_plafonnier", "E": "d:neon_plafonnier_eteint", "D": "d:neon_decroche", "U": "d:lampe_urgence"}[etat], face)


def combler(v, tours=4, maxi=70, matiere=None):
    """Comble les corniches de roche où l'on tiendrait sans pouvoir y monter (caprices des parois de grotte) : le contrôle ne trouve plus d'endroit sans accès."""
    ok = [B.ID(k) for k in ("stone", "andesite", "tuff", "gravel", "cobblestone", "deepslate")] + [B.ID(k) for k in ((matiere,) if isinstance(matiere, str) else matiere or ())]
    for _ in range(tours):
        v.avis_garde = list(v.avis)
        v.controler(False)
        A = v.a
        H = A.shape[0]
        plein = np.array([B.famille(i)[1] for i in range(len(B.NOMS))])
        sol = np.zeros(A.shape, bool)
        sol[1:] = plein[A[:-1]]
        t = (A == 1) & sol & ~v.vu
        t[:-1] &= A[1:] == 1
        from scipy import ndimage as nd
        lab, n = nd.label(t, structure=np.array([[[0, 0, 0], [0, 0, 0], [0, 0, 0]], [[0, 1, 0], [1, 1, 1], [0, 1, 0]], [[0, 0, 0], [0, 0, 0], [0, 0, 0]]]))
        if not n:
            return
        taille = np.bincount(lab.ravel())
        fait = 0
        for y, z, x in np.argwhere(t):
            if taille[lab[y, z, x]] <= maxi and y > 0 and int(A[y - 1, z, x]) in ok:
                A[y, z, x] = A[y - 1, z, x]
                fait += 1
        if not fait:
            return


def oublier(v, x0, y0, z0, x1, y1, z1):
    """Rend au terrain l'air posé dans cette boîte (dessus d'un toit, vide devant une falaise)."""
    s = v.boite_vue(x0, y0, z0, x1, y1, z1)
    s[s == 1] = 0


def etancher(v, x0, y0, z0, x1, y1, z1, epais=3, matiere="stone"):
    """Aucun jour dans la voûte : autour de l'air creusé dans cette boîte, tout ce qui n'a jamais été posé devient de la roche (sur `epais` blocs)."""
    from scipy import ndimage as nd
    a = v.a[max(0, y0 + v.cave):y1 + v.cave + 1, max(0, z0):z1 + 1, max(0, x0):x1 + 1]
    pres = nd.binary_dilation(a == 1, iterations=epais)
    a[pres & (a == 0)] = B.ID(matiere)


def paroi(v, x0, y0, z0, x1, y1, z1, table, epais=1):
    """Dans cette boîte, les roches qui touchent l'air creusé changent de matière (table : {ancienne: nouvelle}) : parois intérieures plus froides que la falaise."""
    from scipy import ndimage as nd
    a = v.a[max(0, y0 + v.cave):y1 + v.cave + 1, max(0, z0):z1 + 1, max(0, x0):x1 + 1]
    pres = nd.binary_dilation(a == 1, iterations=epais)
    b = a.copy()
    for k, w in table.items():
        a[pres & (b == B.ID(k))] = B.ID(w)


def sans_flottants(v, x0, y0, z0, x1, y1, z1):
    """Retire les morceaux de roche restés en l'air au milieu d'une grotte (rien ne les relie au bord de la boîte)."""
    from scipy import ndimage as nd
    a = v.a[max(0, y0 + v.cave):y1 + v.cave + 1, max(0, z0):z1 + 1, max(0, x0):x1 + 1]
    lab, n = nd.label(a != 1)
    bord = np.zeros(n + 1, bool)
    for f in (lab[0], lab[-1], lab[:, 0], lab[:, -1], lab[:, :, 0], lab[:, :, -1]):
        bord[np.unique(f)] = True
    a[~bord[lab] & (lab > 0)] = 1


def rallumer(v, boite, ecart=5.5):
    """Remet en marche les tubes éteints trop loin d'un tube allumé (boîte x0, y0, z0, x1, y1, z1) : la pièce garde ses pannes sans jamais devenir illisible."""
    x0, y0, z0, x1, y1, z1 = boite
    eteints, allumes = [], []
    for y, z, x in np.argwhere(v.a[y0 + v.cave:y1 + v.cave + 1, z0:z1 + 1, x0:x1 + 1] > 1):
        n = v.nom_de(int(x) + x0, int(y) + y0, int(z) + z0)
        if "neon_plafonnier" in n:
            (eteints if "eteint" in n else allumes).append((int(x) + x0, int(y) + y0, int(z) + z0, n))
    for x, y, z, n in eteints:
        if all(math.dist((x, y, z), q[:3]) > ecart for q in allumes):
            v.pose(x, y, z, n.replace("neon_plafonnier_eteint", "neon_plafonnier"))
            allumes.append((x, y, z, n))


def rehausser(v, x0, z0, x1, z1, y0, y1, mat):
    """Prolonge vers le haut le mur intérieur d'une halle (pourtour x0..x1, z0..z1) là où il n'y a que de l'air sous le toit : pas de rebord où tenir debout."""
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                if (x in (x0, x1) or z in (z0, z1)) and v.lire(x, y, z) == 1:
                    v.pose(x, y, z, mat)


def alleger(v, total, ecart=5.0, garder=("t4", "t5", "t6")):
    """Trop de coffres serrés : au-delà de `total`, un meuble à fouiller voisin d'un autre conteneur redevient un simple meuble (même modèle)."""
    from _degats import enlever
    import json
    from pathlib import Path
    F = json.loads((Path(B.__file__).resolve().parent / "donnees/meubles_fouillables.json").read_text())
    ordre = [v.loot[int(k)] for k in v.alea.permutation(len(v.loot))]
    for serre in (ecart, ecart * 1.8, 99):
        for l in ordre:
            if len(v.loot) <= total:
                return
            x, y, z, n = l
            if l not in v.loot or n not in F or n[:2] in garder:
                continue
            if serre < 99 and not any(q is not l and q != l and math.dist(q[:3], l[:3]) < serre for q in v.loot):
                continue
            face = B.decouper(v.nom_de(x, y, z))[1].get("facing", "south")
            enlever(v, x, y, z)
            v.meuble(x, y, z, F[n][0], face)


# ------------------------------------------------------------------------------------------------ lumière : jamais un endroit où l'on ne voit pas où aller
EMIS = {"neon_plafonnier": 13, "lampe_suspendue": 12, "lampe_mineur": 12, "lampe_urgence": 11, "lampe_rouge_fixe": 7, "projecteur": 13, "lampe_operation": 12, "glowstone": 15, "sea_lantern": 15, "lampe_grillagee": 11,
        "neon_plafond": 13, "neon_mural": 11, "ampoule_fil": 11, "lampadaire_tete_allumee": 13, "cuve_specimen": 8, "baie_serveurs": 3, "lampadaire_salon": 12}


@njit(cache=True)
def _propager(L, op):
    """Descend la lumière de 1 par bloc, sans traverser ce qui est opaque."""
    H, P, W = L.shape
    for n in range(15, 1, -1):
        for y in range(H):
            for z in range(P):
                for x in range(W):
                    if L[y, z, x] == n:
                        for d in range(6):
                            a, b, c = y + (d == 0) - (d == 1), z + (d == 2) - (d == 3), x + (d == 4) - (d == 5)
                            if 0 <= a < H and 0 <= b < P and 0 <= c < W and op[a, b, c] == 0 and L[a, b, c] < n - 1:
                                L[a, b, c] = n - 1
    return L


def lumiere(v):
    """Lumière des lampes seules, case par case [y, z, x], comme dans le jeu (le jour n'est pas compté)."""
    n = len(B.NOMS)
    em, op = np.zeros(n, np.uint8), np.zeros(n, np.uint8)
    for i in np.unique(v.a):
        i = int(i)
        if i < 2:
            op[i] = 1 if i == 0 else 0                                           # rien : c'est le terrain
            continue
        nom, pr = B.decouper(B.NOMS[i])
        k = nom.split(":")[1]
        op[i] = 1 if B.DEFS[nom]["opaque"] else 0
        if "lit=false" in B.NOMS[i] or "allume=false" in B.NOMS[i] or "cassee=true" in B.NOMS[i]:
            continue
        em[i] = EMIS.get(k, B.DEFS[nom].get("lum", 0) or 0)
    o = op[v.a]
    o[v.cave + 1:][v.a[v.cave + 1:] == 0] = 0                                    # au-dessus du sol, « rien » est de l'air
    return _propager(em[v.a].copy(), o)


def clarte(v, voulu, ailleurs=None):
    """Règle la lumière d'ambiance pièce par pièce : {début du nom de la pièce: clarté voulue à hauteur d'yeux (0 à 15)}. Les lampes visibles font les taches vives ; entre elles, des points
    de lumière invisibles (minecraft:light, au-dessus de la tête, une case sur treize ; un second rang à mi-hauteur dans les salles hautes). Rien à calculer en jeu. À appeler en dernier.
    ailleurs : clarté voulue dans tout le reste du souterrain (galeries, passages), sous le niveau du sol."""
    from _lumiere import lumiere as niveaux
    garde = list(v.avis)
    v.controler(False)
    v.avis[:] = garde
    N, J = niveaux(v)
    L = np.maximum(N, J)
    a, c, n = v.a, v.cave, 0
    for p in v.notes["pieces"]:
        but = next((q for k, q in voulu.items() if p["nom"].startswith(k)), None)
        if but is None:
            continue
        ident = B.ID("minecraft:light[level=%d,waterlogged=false]" % min(15, but + 3))
        (x0, y0, z0), (x1, y1, z1) = p["p"], p["q"]
        for z in range(z0, z1 + 1):
            for x in range(x0, x1 + 1):
                if (2 * x + 3 * z) % 13:
                    continue
                pieds = [y for y in range(y0, min(y1, y0 + 3) + 1) if v.vu[y + c, z, x]]
                if not pieds:
                    continue
                y = pieds[0]
                for k in range(y + 2, y1 + 1, 5):                                # au-dessus de la tête, puis plus haut dans les grandes salles
                    if a[k + c, z, x] == 1 and L[max(y + 1, k - 2) + c, z, x] < but:
                        a[k + c, z, x] = ident
                        n += 1
    if ailleurs:
        N, J = niveaux(v)
        L = np.maximum(N, J)
        ident = B.ID("minecraft:light[level=%d,waterlogged=false]" % min(15, ailleurs + 3))
        for y, z, x in np.argwhere(v.vu[:max(0, c - 2)]):
            if (2 * x + 3 * z) % 13 == 0 and L[y + 1, z, x] < ailleurs:
                for k in (y + 2, y + 1):
                    if a[k, z, x] == 1:
                        a[k, z, x] = ident
                        n += 1
                        break
    return n


def eclairer_noirs(v, seuil=4, poser=None, boite=None, maxi=120, sauf=()):
    """Ajoute une lampe là où l'on marcherait dans le noir (lumière < seuil, hors du jour), en commençant par le plus grand trou noir. poser(x, y, z, plafond) -> bool : pose la lampe
    (y : case la plus haute sous le plafond, plafond : hauteur libre). sauf : boîtes (x0, y0, z0, x1, y1, z1) laissées sombres exprès. Renvoie le nombre de lampes ajoutées."""
    from scipy import ndimage as nd
    v.avis_garde = list(v.avis)
    v.controler(False)
    a = v.a
    couvert = np.zeros(a.shape, bool)                                            # quelque chose au-dessus : pas de jour
    couvert[:-1] = np.maximum.accumulate((a > 1)[::-1], 0)[::-1][1:]
    couvert[:v.cave] = True
    vu = v.vu & couvert
    if boite:
        m = np.zeros(a.shape, bool)
        x0, y0, z0, x1, y1, z1 = boite
        m[max(0, y0 + v.cave):y1 + v.cave + 1, z0:z1 + 1, x0:x1 + 1] = True
        vu &= m
    for x0, y0, z0, x1, y1, z1 in sauf:
        vu[max(0, y0 + v.cave):y1 + v.cave + 1, z0:z1 + 1, x0:x1 + 1] = False
    rate = np.zeros(a.shape, bool)
    n = 0
    while n < maxi:
        noir = vu & (lumiere(v) < seuil) & ~rate
        if noir.sum() < 4:
            break
        g = nd.uniform_filter(noir.astype(np.float32), (3, 9, 9))
        g[~noir] = 0
        y, z, x = np.unravel_index(int(g.argmax()), g.shape)
        fait = False
        for r in range(0, 4):                                                    # sous le plafond le plus proche
            for dz in range(-r, r + 1):
                for dx in range(-r, r + 1):
                    if max(abs(dx), abs(dz)) != r or fait:
                        continue
                    X, Z = int(x) + dx, int(z) + dz
                    if not v.dedans(X, int(y) - v.cave, Z) or not v.libre(X, int(y) - v.cave, Z):
                        continue
                    k = int(y)
                    while k + 1 < a.shape[0] and a[k + 1, Z, X] == 1:
                        k += 1
                    h = k - int(y) + 1
                    if k + 1 >= a.shape[0] or a[k + 1, Z, X] < 2 or h < 3 or not B.famille(int(a[k + 1, Z, X]))[1]:
                        continue
                    fait = bool(poser(X, k - v.cave, Z, h))
            if fait:
                break
        if fait:
            n += 1
        else:
            rate[max(0, y - 1):y + 2, max(0, z - 2):z + 3, max(0, x - 2):x + 3] = True
    return n
