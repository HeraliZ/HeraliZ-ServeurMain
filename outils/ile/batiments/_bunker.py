"""Aides des souterrains (bunkers, mine, abris, égouts) : salles à murs séparés, passages, portes en niche, escaliers, tubes au plafond,
meubles adossés aux murs. Côtés : "n", "s", "o" (ouest), "e". f = plancher ; on marche à f + 1 ; h = hauteur libre."""
import math

import numpy as np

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
    v.pose(x, y, z, "d:garde_corps[%s]" % ",".join("%s=%s" % (VERS[c], "true" if c in cotes else "false") for c in "nsoe"))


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
