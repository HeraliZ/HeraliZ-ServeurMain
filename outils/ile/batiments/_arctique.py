"""Aides communes de la base arctique et de la prison : plans en lettres, meubles en texte, coques sur pilotis, fenêtres en retrait, escaliers de métal, neige."""
import math
import re
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
for _p in (str(ICI), str(ICI.parent)):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import numpy as np  # noqa: E402

import blocs as B  # noqa: E402
from blocs import avec, ID, NOMS  # noqa: E402,F401
from volume import CONT, DROITE, GAUCHE, OPP, VEC, Volume, cellule  # noqa: E402,F401

# contrôle de circulation : un garde-corps est au bord de la case, on y passe (volume.controler arrête la marche sur un bloc « dur »)
for _n in ("heraliz_decors:garde_corps",):
    B.DEFS[_n]["dur"] = False

FA = dict(n="north", s="south", e="east", o="west")
PB, PG, PR, PO = "d:panneau_polaire_blanc", "d:panneau_polaire_gris", "d:panneau_polaire_rouge", "d:panneau_polaire_orange"
TB, TG, BP, TL, GIV = "d:tole_blanche", "d:tole_blanche_givree", "d:beton_polaire", "d:tole_larmee", "d:panneau_givre"
NEIGE, TASSEE = "snow_block", "d:neige_tassee"
COUCHE = "d:couche_neige[niveau=%d]" if "heraliz_decors:couche_neige" in B.DEFS else "snow[layers=%d]"      # couches de neige sans côté sombre
if "heraliz_decors:couche_neige" in B.DEFS:
    B.DEFS["heraliz_decors:couche_neige"]["dur"] = False                 # une fine couche ne barre pas le passage (contrôle de volume.py : comme la neige de Minecraft)
COUCHE_NOM = "heraliz_decors:couche_neige[" if COUCHE[0] == "d" else "minecraft:snow["
PONT = 5                                   # plancher commun de tous les modules reliés par les passerelles


def st(m, f, h="bottom"):
    return "%s[facing=%s,half=%s]" % (m, FA.get(f, f), h)


def sl(m, t="bottom"):
    return "%s[type=%s]" % (m, t)


# ---------------------------------------------------------------------------------------------- objets de plusieurs blocs
PARTIES = {
    "chenillette": {"avant_gauche": (0, 0, 0), "avant_droite": (1, 0, 0), "milieu_gauche": (0, 0, 1), "milieu_droite": (1, 0, 1), "arriere_gauche": (0, 0, 2), "arriere_droite": (1, 0, 2)},
    "tracteur_portuaire": {"avant_gauche": (0, 0, 0), "avant_droite": (1, 0, 0), "arriere_gauche": (0, 0, 1), "arriere_droite": (1, 0, 1)},
    "chariot_elevateur": {"avant_bas": (0, 0, 0), "avant_haut": (0, 1, 0), "arriere_bas": (0, 0, 1), "arriere_haut": (0, 1, 1)},
    "lit_superpose": {"pied": (0, 0, 0), "tete": (0, 0, 1)},
}


def engin(v, x, y, z, nom, face):
    """Objets de plusieurs blocs de Décors (position : avant gauche ; la suite va à droite de celui qui le regarde et vers le fond)."""
    f = FA.get(face, face)
    r, a = VEC[GAUCHE[f]], VEC[OPP[f]]
    if nom == "lit_prison":
        cases = {"gauche": (0, 0, 0), "droite": (1, 0, 0)}
        pr = "cote"
    elif nom == "grand_groupe_ventilation":
        for q, (dx, dz) in {"no": (0, 0), "ne": (1, 0), "so": (0, 1), "se": (1, 1)}.items():
            v.pose(x + dx, y, z + dz, "d:grand_groupe_ventilation[partie=%s]" % q)
        return
    else:
        cases, pr = PARTIES[nom], "partie"
        if nom != "lit_superpose":
            r = VEC[DROITE[f]]
    for p, (dx, dy, dz) in cases.items():
        q = (x + r[0] * dx + a[0] * dz, y + dy, z + r[1] * dx + a[1] * dz)
        if not v.dedans(*q) or not v.libre(*q):
            v.avis.append("%s ne tient pas en %s : place prise en %s par %s" % (nom, (x, y, z), q, v.nom_de(*q)))
        v.pose(*q, "d:%s[facing=%s,%s=%s]" % (nom, f, pr, p))


_LOOT = re.compile(r"^(t[1-6]|soins\d|munitions\d|nourriture\d|vehicules)_")


def _suite(t):
    """« 3 » ou « 3-9/2 » -> liste de nombres."""
    r = []
    for q in t.split(","):
        m = re.fullmatch(r"(-?\d+)-(-?\d+)(?:/(\d+))?", q)
        if m:
            a, b, p = int(m[1]), int(m[2]), int(m[3] or 1)
            r += list(range(a, b + 1, p))
        else:
            r.append(int(q))
    return r


def meubler(v, ox, oy, oz, texte):
    """Une ligne (ou un « ; ») par meuble : x z face nom [+hauteur]. Face n s e o ou « . ». nom : prop, conteneur (t4_…), engin, ou bloc brut « =nom »."""
    for l in re.split(r"[;\n]", texte):
        l = l.split("//")[0].split()
        if not l:
            continue
        f, nom, h = l[2], l[3], int(l[4]) if len(l) > 4 else 0
        for z in _suite(l[1]):
            for x in _suite(l[0]):
                poser(v, ox + x, oy + h, oz + z, nom, f)


def poser(v, x, y, z, nom, f="s"):
    face = FA.get(f, f)
    if nom[0] == "=":
        e = nom[1:]
        d = B.DEFS[B.decouper(e)[0]]["p"]
        if "facing" in d and "facing=" not in e and f != ".":
            e = avec(e, facing=face)
        if not v.libre(x, y, z):
            v.avis.append("%s en %s : place prise par %s" % (e, (x, y, z), v.nom_de(x, y, z)))
        v.pose(x, y, z, e)
    elif _LOOT.match(nom):
        v.conteneur(x, y, z, nom, face)
    elif nom in PARTIES or nom in ("lit_prison", "grand_groupe_ventilation"):
        engin(v, x, y, z, nom, face)
    else:
        v.meuble(x, y, z, nom, face)


# ---------------------------------------------------------------------------------------------- plans en lettres
MURS = "#+DIW"


def etage(v, x0, y, z0, lignes, h=3, mur=PB, cloison=PB, sol="smooth_stone", plafond=PB, sols=(), murs=(), porte="b:door_office", portes=None):
    """Plan en lettres (lignes = nord vers sud, colonnes = ouest vers est). y : plancher ; h : hauteur libre ; plafond posé à y + h + 1 (None : rien).
      espace rien   # mur   + cloison   . sol   _ passage (2 de haut)   = grande ouverture (toute la hauteur)   D porte   I cloison vitrée   v trémie (pas de plancher)   , sol sans air (dehors)
      sols, murs : [(i0, j0, i1, j1, matière)], en cases du plan ; murs : habille les murs et cloisons de cette boîte. portes : {(i, j): (bloc, face, charnière, ouverte)}."""
    L = max(len(k) for k in lignes)
    g = [k.ljust(L) for k in lignes]
    P = len(g)
    portes = portes or {}

    def c(i, j):
        return g[j][i] if 0 <= i < L and 0 <= j < P else " "

    def matiere(i, j, k):
        m = mur if k == "#" else cloison
        for a, b, a2, b2, q in murs:
            if a <= i <= a2 and b <= j <= b2:
                m = q
        return m
    for j in range(P):
        for i in range(L):
            k = g[j][i]
            if k == " ":
                continue
            x, z = x0 + i, z0 + j
            s = sol
            for a, b, a2, b2, q in sols:
                if a <= i <= a2 and b <= j <= b2:
                    s = q
            if k == "v":
                v.vide(x, y, z, x, y + h, z)
                continue
            v.pose(x, y, z, s)
            if k == ",":
                continue
            if k in "#+":
                v.boite(x, y + 1, z, x, y + h, z, matiere(i, j, k))
            elif k == "_":
                v.boite(x, y + 1, z, x, y + h, z, matiere(i, j, "+"))
                v.vide(x, y + 1, z, x, y + 2, z)
            elif k == "I":
                v.boite(x, y + 1, z, x, y + h, z, matiere(i, j, "+"))
                v.boite(x, y + 2, z, x, y + min(3, h), z, "glass_pane")
            elif k == "D":
                v.boite(x, y + 1, z, x, y + h, z, matiere(i, j, "+"))
                q = portes.get((i, j)) or ()
                q = (q,) if isinstance(q, str) else q
                vert = c(i, j - 1) in MURS and c(i, j + 1) in MURS
                nom = q[0] if q and q[0] else porte
                f = FA.get(q[1], q[1]) if len(q) > 1 and q[1] else ("east" if vert else "south")
                v.porte(x, y + 1, z, nom, f, q[2] if len(q) > 2 and q[2] else "left", q[3] if len(q) > 3 else False)
            else:
                v.vide(x, y + 1, z, x, y + h, z)
            if plafond:
                v.pose(x, y + h + 1, z, plafond)


def plafond(v, x0, y, z0, x1, z1, mat):
    v.boite(x0, y, z0, x1, y, z1, mat)


# ---------------------------------------------------------------------------------------------- bruit doux
def bruit(v, forme, taille=5.0):
    """Champ doux de moyenne 0 (écart type 1)."""
    g = v.alea.normal(size=[int(n / taille) + 3 for n in forme])
    o = g
    for ax, n in enumerate(forme):
        i = np.arange(n) / taille + v.alea.random()
        k = np.floor(i).astype(int)
        f = i - k
        f = (f * f * (3 - 2 * f)).reshape([-1 if j == ax else 1 for j in range(o.ndim)])
        o = np.take(o, k, ax) * (1 - f) + np.take(o, k + 1, ax) * f
    return (o - o.mean()) / (o.std() + 1e-6)


# ---------------------------------------------------------------------------------------------- coques, fenêtres, pilotis
def anneau(v, x0, y, z0, x1, z1, esc, h):
    """Un tour d'escaliers dont le plein est vers l'intérieur : arête biseautée (h=bottom : bord de toit, h=top : dessous)."""
    v.boite(x0, y, z0, x1, y, z0, st(esc, "s", h))
    v.boite(x0, y, z1, x1, y, z1, st(esc, "n", h))
    v.boite(x0, y, z0, x0, y, z1, st(esc, "e", h))
    v.boite(x1, y, z0, x1, y, z1, st(esc, "o", h))
    for x, z, f in ((x0, z0, "s"), (x1, z0, "s"), (x0, z1, "n"), (x1, z1, "n")):
        v.pose(x, y, z, st(esc, f, h))


def pilotis(v, x0, z0, x1, z1, y, pas=6, bas=-8, poteau=PG, marge=1):
    """Poteaux sous un plancher (de y-2 vers le bas), sur deux rangs au moins, avec poutres sous le plancher."""
    def rangs(a, b):
        a, b = a + marge, b - marge
        n = max(1, round((b - a) / pas))
        return sorted({round(a + (b - a) * i / n) for i in range(n + 1)})
    X, Z = rangs(x0, x1), rangs(z0, z1)
    for z in Z:
        v.boite(x0 + marge, y - 1, z, x1 - marge, y - 1, z, poteau)
    for x in X:
        v.boite(x, y - 1, z0 + marge, x, y - 1, z1 - marge, poteau)
        for z in Z:
            v.boite(x, bas, z, x, y - 2, z, "d:panneau_polaire_gris_mur")
            v.boite(x, bas, z, x, 0, z, BP)
    return X, Z


def coque(v, x0, z0, x1, z1, y=PONT, h=3, mur=PB, bord=PG, accent=None, dedans=PB, sol=TL, toit=PG, esc=None, sous=True):
    """Module fermé : plancher y, murs y+1..y+h (dehors `mur`, doublage `dedans` un bloc derrière), bandeau y+h+1, toit biseauté y+h+2."""
    esc = esc or bord + "_escalier"
    v.vide(x0 + 1, y + 1, z0 + 1, x1 - 1, y + h, z1 - 1)
    v.boite(x0, y, z0, x1, y, z1, sol)
    if sous:
        anneau(v, x0, y, z0, x1, z1, esc, "top")
    v.murs(x0, y + 1, z0, x1, y + h, z1, mur)
    v.murs(x0, y + h + 1, z0, x1, y + h + 1, z1, accent or bord)
    v.boite(x0 + 1, y + h + 1, z0 + 1, x1 - 1, y + h + 1, z1 - 1, dedans)
    v.murs(x0 + 1, y + 1, z0 + 1, x1 - 1, y + h, z1 - 1, dedans)
    v.boite(x0, y + h + 2, z0, x1, y + h + 2, z1, toit)
    anneau(v, x0, y + h + 2, z0, x1, z1, esc, "bottom")


def fenetre(v, x, y, z, f, l=2, h=2, cadre=None, vitre="glass_pane", retrait=1, casse=0.0, montant=True):
    """Fenêtre en retrait dans un mur double : (x, y, z) = case de dehors en bas à gauche vue de dehors ; l vers la droite de celui qui regarde."""
    f = FA.get(f, f)
    rx, rz = VEC[GAUCHE[f]]
    ox, oz = VEC[OPP[f]]
    for i in range(l):
        for j in range(h):
            a, c = x + rx * i, z + rz * i
            for k in range(retrait):
                v.pose(a + ox * k, y + j, c + oz * k, "air")
            v.pose(a + ox * retrait, y + j, c + oz * retrait, "air" if v.alea.random() < casse else vitre)
        if cadre:
            v.pose(x + rx * i, y - 1, z + rz * i, cadre)
            v.pose(x + rx * i, y + h, z + rz * i, cadre)
    if cadre and montant:
        for j in range(-1, h + 1):
            v.pose(x - rx, y + j, z - rz, cadre)
            v.pose(x + rx * l, y + j, z + rz * l, cadre)


def passage_porte(v, x, y, z, f, bloc="d:porte_arctique", cadre=None, double=False, charniere="left", ouverte=False, prof=2):
    """Porte extérieure dans un mur double : battant sur la peau du dehors, passage libre derrière. (x, z) : case du dehors."""
    f = FA.get(f, f)
    ox, oz = VEC[OPP[f]]
    rx, rz = VEC[DROITE[f]]
    for i in range(2 if double else 1):
        a, c = x + rx * i, z + rz * i
        for k in range(prof):
            v.vide(a + ox * k, y, c + oz * k, a + ox * k, y + 1, c + oz * k)
        if cadre:
            v.pose(a, y + 2, c, cadre)
    if cadre:
        for a, c in ((x - rx, z - rz), (x + rx * (2 if double else 1), z + rz * (2 if double else 1))):
            v.boite(a, y, c, a, y + 2, c, cadre)
    if double:
        v.porte_double(x, y, z, bloc, f, ouverte)
    else:
        v.porte(x, y, z, bloc, f, charniere, ouverte)


def garde(v, x, y, z, cotes):
    """Garde-corps sur les côtés donnés (« ns », « e »…) d'une case ; complète s'il y en a déjà un."""
    pr = {FA[k]: "true" for k in cotes}
    e = v.nom_de(x, y, z)
    if e.startswith("heraliz_decors:garde_corps"):
        v.pose(x, y, z, avec(e, **pr))
    else:
        v.pose(x, y, z, avec("d:garde_corps", **pr))


def escalier_metal(v, x, y0, z, f, y1, largeur=2, palier=2, bas=0, marche="d:tole_larmee_escalier", plat=TL):
    """Escalier extérieur qui DESCEND vers `f` depuis un palier au niveau y1 (plancher). (x, z) : case du palier contre la porte, à gauche en sortant.
    Garde-corps des deux côtés, limons de tôle sous les marches. bas : hauteur du sol (plancher)."""
    f = FA.get(f, f)
    dx, dz = VEC[f]
    rx, rz = VEC[DROITE[f]]
    lettre = {b: a for a, b in FA.items()}
    g, d = lettre[GAUCHE[f]], lettre[DROITE[f]]
    for i in range(palier):
        for k in range(largeur):
            a, c = x + dx * i + rx * k, z + dz * i + rz * k
            v.pose(a, y1, c, plat)
            v.vide(a, y1 + 1, c, a, y1 + 3, c)
        garde(v, x + dx * i, y1 + 1, z + dz * i, g)
        garde(v, x + dx * i + rx * (largeur - 1), y1 + 1, z + dz * i + rz * (largeur - 1), d)
    for n, yy in enumerate(range(y1, bas, -1)):
        i = palier + n
        for k in range(largeur):
            a, c = x + dx * i + rx * k, z + dz * i + rz * k
            v.pose(a, yy, c, st(marche, OPP[f]))
            v.vide(a, yy + 1, c, a, yy + 3, c)
            if yy - 1 > bas:
                v.pose(a, yy - 1, c, st(marche, f, "top"))
        garde(v, x + dx * i, yy + 1, z + dz * i, g) if yy < y1 else None
        garde(v, x + dx * i + rx * (largeur - 1), yy + 1, z + dz * i + rz * (largeur - 1), d) if yy < y1 else None
    for k in (0, largeur - 1):
        a, c = x + dx * (palier - 1) + rx * k, z + dz * (palier - 1) + rz * k
        v.boite(a, -8, c, a, y1 - 1, c, "d:panneau_polaire_gris_mur")
    n = palier + (y1 - bas)
    return x + dx * n, z + dz * n


# ---------------------------------------------------------------------------------------------- neige
_PLEINS = {}


def plein(i):
    if i not in _PLEINS:
        n = NOMS[i]
        d = B.DEFS[B.base(int(i))] if i > 1 else None
        _PLEINS[i] = bool(d and d["plein"] and d["opaque"] and "leaves" not in n)
    return _PLEINS[i]


def neige(v, x0, z0, x1, z1, ymin=2, part=0.75, epais=4, taille=5.0, sauf=()):
    """Neige posée sur ce qui voit le ciel (toits, terrasses), en couches douces. part : surface couverte. Une demi-dalle de toit sous la neige devient pleine."""
    A = v.a
    b = bruit(v, (v.p, v.l), taille)
    s = np.quantile(b, 1 - part)
    for z in range(max(0, z0), min(v.p, z1 + 1)):
        for x in range(max(0, x0), min(v.l, x1 + 1)):
            if any(a <= x <= c and d <= z <= e for a, d, c, e in sauf):
                continue
            col = np.nonzero(A[:, z, x] > 1)[0]
            if not len(col):
                continue
            y = int(col[-1]) - v.cave
            if y < ymin or y + 1 >= v.h:
                continue
            q = b[z, x] - s
            if q <= 0:
                continue
            n = v.nom_de(x, y, z)
            if "type=bottom" in n and n.split("[")[0].endswith(("_slab", "_dalle")):
                v.pose(x, y, z, avec(n, type="double"))
            elif not ("type=top" in n or plein(int(A[y + v.cave, z, x]))):
                continue
            v.pose(x, y + 1, z, COUCHE % int(min(epais, 1 + q * epais * 0.75)))


def octogone(cx, cz, r, k=None):
    """Cases d'un octogone régulier de rayon r (demi-largeur) : ensemble de (x, z)."""
    k = k if k is not None else int(round(r * 0.586))
    return {(x, z) for x in range(cx - r, cx + r + 1) for z in range(cz - r, cz + r + 1) if abs(x - cx) + abs(z - cz) <= 2 * r - k}


def bord_de(s):
    """Contour (4 voisins et diagonales) d'un ensemble de cases."""
    return {(x, z) for x, z in s if any((x + a, z + b) not in s for a in (-1, 0, 1) for b in (-1, 0, 1))}


def retrecir(s, n=1):
    for _ in range(n):
        s = s - bord_de(s)
    return s


def colonne(v, s, y0, y1, e):
    for x, z in s:
        v.boite(x, y0, z, x, y1, z, e)


# ---------------------------------------------------------------------------------------------- coque d'une forme quelconque
def rect(x0, z0, x1, z1):
    return {(x, z) for x in range(x0, x1 + 1) for z in range(z0, z1 + 1)}


def _vers_dedans(S, x, z):
    """Côté du plein pour une case de bord (4 voisins) : vers l'intérieur de la forme ; None si la case n'est pas au bord."""
    dehors = [f for f in ("south", "north", "east", "west") if (x + VEC[f][0], z + VEC[f][1]) not in S]
    return OPP[dehors[0]] if dehors else None


def arete(v, S, y, esc, h, plein=None):
    """Bord biseauté d'une forme quelconque à la hauteur y ; plein : matière de l'intérieur (None : inchangé)."""
    for x, z in S:
        f = _vers_dedans(S, x, z)
        if f:
            v.pose(x, y, z, st(esc, f, h))
        elif plein:
            v.pose(x, y, z, plein)


def coque_forme(v, S, y=PONT, h=3, mur=PB, bord=PG, accent=None, dedans=PB, sol=TL, plaf=None, toit=PG, esc=None, sous=True, toiture=True, montants=0):
    """Module de forme S (cases). Plancher y ; murs doubles y+1..y+h ; bandeau y+h+1 ; toit biseauté y+h+2. sous : arête biseautée dessous.
    montants : un poteau gris dans la façade tous les n blocs."""
    esc = esc or bord + "_escalier"
    b1 = bord_de(S)
    d1 = S - b1
    b2 = bord_de(d1)
    colonne(v, S, y, y, sol)
    if sous:
        arete(v, S, y, esc, "top")
    else:
        colonne(v, b1, y, y, bord)
    colonne(v, b1, y + 1, y + h, mur)
    if montants:
        for x, z in b1:
            f = _vers_dedans(S, x, z)
            if f and ((x if f in ("north", "south") else z) % montants == 0):
                v.boite(x, y + 1, z, x, y + h, z, bord)
    colonne(v, b1, y + h + 1, y + h + 1, accent or mur)
    colonne(v, b2, y + 1, y + h, dedans)
    colonne(v, d1 - b2, y + 1, y + h, "air")
    colonne(v, d1, y + h + 1, y + h + 1, plaf or dedans)
    if toiture:
        arete(v, S, y + h + 2, esc, "bottom", toit)
    return b1, b2, d1 - b2


def habiller(v, x0, y0, z0, x1, y1, z1, mat):
    """Change la matière des murs qui entourent une pièce (boîte intérieure de la pièce, sans les murs) : faces vues du dedans seulement."""
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            for z in (z0 - 1, z1 + 1):
                if plein(v.lire(x, y, z)):
                    v.pose(x, y, z, mat)
        for z in range(z0, z1 + 1):
            for x in (x0 - 1, x1 + 1):
                if plein(v.lire(x, y, z)):
                    v.pose(x, y, z, mat)


def pieds(v, S, y, pas=6, bas=-8, marge=1, poteau=PG, sauf=()):
    """Poteaux sous une forme quelconque, sur une trame ; poutres sous le plancher."""
    X, Z = [p[0] for p in S], [p[1] for p in S]
    d = retrecir(S, marge)
    def rangs(a, b):
        a, b = a + marge, b - marge
        n = max(1, round((b - a) / pas))
        return sorted({round(a + (b - a) * i / n) for i in range(n + 1)})
    for x in rangs(min(X), max(X)):
        for z in range(min(Z), max(Z) + 1):
            if (x, z) in d:
                v.pose(x, y - 1, z, "d:carlingue_grise")
    for z in rangs(min(Z), max(Z)):
        for x in range(min(X), max(X) + 1):
            if (x, z) in d:
                v.pose(x, y - 1, z, "d:carlingue_grise")
        for x in rangs(min(X), max(X)):
            if (x, z) in d and (x, z) not in sauf:
                v.boite(x, bas, z, x, y - 2, z, "d:panneau_polaire_gris_mur")
                v.boite(x, bas, z, x, 0, z, BP)
    RX, RZ = rangs(min(X), max(X)), rangs(min(Z), max(Z))
    for x, z in d - set(sauf):                                           # sous-face entre les poutres : une travée de tôle rivetée, une travée de panneaux
        if v.lire(x, y - 1, z) == 0:
            i, j = sum(x > a for a in RX), sum(z > a for a in RZ)
            v.pose(x, y - 1, z, ("d:carlingue_grise_dalle" if (i + j) % 2 else "d:panneau_polaire_gris_dalle") + "[type=top]")
    # dessous technique : treillis d'une travée sur deux le long des rives, conduite calorifugée au milieu avec sa descente, câbles qui pendent
    R = {(x, z) for x in RX for z in RZ if (x, z) in d and (x, z) not in sauf}
    for z in (RZ[0], RZ[-1]):
        for k, (a, b) in enumerate(zip(RX, RX[1:])):
            if k % 2 == 0 and (a, z) in R and (b, z) in R:
                v.boite(a + 1, y - 2, z, b - 1, y - 2, z, "d:treillis_acier")
    for x in (RX[0], RX[-1]):
        for k, (a, b) in enumerate(zip(RZ, RZ[1:])):
            if k % 2 == 1 and (x, a) in R and (x, b) in R:
                v.boite(x, y - 2, a + 1, x, y - 2, b - 1, "d:treillis_acier")
    if len(RZ) > 1 and len(RX) > 1:
        m = len(RZ) // 2
        c = (RZ[m - 1] + RZ[m]) // 2
        l = [x for x in range(min(X), max(X) + 1) if (x, c) in d and (x, c) not in sauf]
        if len(l) > 5 and l == list(range(l[0], l[-1] + 1)):
            for x in l[1:-1]:
                if v.lire(x, y - 2, c) == 0:
                    v.pose(x, y - 2, c, "d:gros_tuyau_gris")
            x = l[-2]
            for yy in range(-1, y - 2):
                if v.lire(x, yy, c) == 0:
                    v.pose(x, yy, c, "d:gros_tuyau_gris")
        if "heraliz_decors:glacons" in B.DEFS:                            # glaçons sous les rives (prop demandé ; rien tant qu'il n'existe pas)
            for x, z in sorted(bord_de(S)):
                if (x * 5 + z * 11) % 7 == 0 and v.lire(x, y, z) > 1 and v.lire(x, y - 1, z) == 0:
                    v.pose(x, y - 1, z, "d:glacons")
        for k, (x, z) in enumerate(sorted(d - set(sauf))):
            if (x * 7 + z * 13) % 61 == 0 and v.lire(x, y - 2, z) == 0:
                v.pose(x, y - 2, z, "d:cables_pendants")


def sortie_test(v):
    """Contrôle rapide en cours de travail."""
    d = v.controler(True)
    print(v.bilan(), "défauts :", len(d))
    return d


def habiller_forme(v, S, y0, y1, mat, garder=("glass_pane", "air")):
    """Doublage intérieur d'une forme quelconque (S : cases de la forme) : le deuxième rang de blocs, là où il est plein."""
    for x, z in bord_de(S - bord_de(S)):
        for y in range(y0, y1 + 1):
            if plein(v.lire(x, y, z)):
                v.pose(x, y, z, mat)


def plinthe(v, x0, z0, x1, z1, y, mat=PG):
    """Bas de mur (une hauteur) d'une autre matière tout autour d'une pièce ou d'un couloir (boîte intérieure)."""
    habiller(v, x0, y, z0, x1, y, z1, mat)


def voute(v, c0, demi, a0, a1, y, haut, mat, axe="z", expo=2.4, epais=1, vider=True, toit=None, esc=None, murs=2):
    """Voûte en berceau : axe « z » = nord-sud. c0 : milieu ; demi : demi-largeur ; a0..a1 : longueur ; y : plancher (la voûte part de y + 1) ; haut : flèche.
    mat : bas des côtés (les `murs` derniers rangs de chaque côté) ; toit, esc : couverture et ses escaliers, qui adoucissent les ressauts. Renvoie {décalage: hauteur}."""
    f = lambda d: haut * max(0.0, 1 - (abs(d) / (demi + 0.5)) ** expo) ** (1 / expo)  # noqa: E731
    H = {d: max(1, int(round(f(d)))) for d in range(-demi, demi + 1)}
    toit = toit or mat
    for a in range(a0, a1 + 1):
        for d, h in H.items():
            dehors = H.get(d + (1 if d >= 0 else -1), 0)
            bas = 1 if abs(d) == demi else min(h, dehors + 1)
            for k in range(1, h + 1):
                q = (c0 + d, y + k, a) if axe == "z" else (a, y + k, c0 + d)
                if k >= bas - (epais - 1):
                    e = mat if abs(d) > demi - murs else toit
                    if esc and k == h and h > dehors:
                        e = st(esc, ("e" if d < 0 else "o") if axe == "z" else ("s" if d < 0 else "n"))
                    v.pose(*q, e)
                elif vider:
                    v.pose(*q, "air")
    return H


def fermer_pignon(v, plans, y0, y1):
    """Toit à demi-pente : sous une demi-dalle haute, le pignon laisse un jour ; elle devient pleine dans le plan du mur. plans : ("x", valeur) ou ("z", valeur)."""
    for axe, c in plans:
        for y in range(y0, y1 + 1):
            for k in range(v.p if axe == "x" else v.l):
                q = (c, y, k) if axe == "x" else (k, y, c)
                n = v.nom_de(*q)
                if "type=top" in n:
                    v.pose(*q, avec(n, type="double"))


def butte(v, hs, mat=NEIGE, fond=0):
    """Butte de neige : hs(x, z) = hauteur (réelle) au-dessus du sol ; ne remplit que les cases encore vides, finit en couches."""
    for z in range(v.p):
        for x in range(v.l):
            h = hs(x, z)
            if h <= 0.05:
                continue
            n = int(h)
            haut = 0
            for y in range(1, n + 1):
                if y < v.h and v.lire(x, y, z) == 0:
                    v.pose(x, y, z, mat)
                    haut = y
                elif v.lire(x, y, z) != 0:
                    haut = -1
                    break
            k = int(round((h - n) * 8))
            if haut >= 0 and k > 0 and n + 1 < v.h and v.lire(x, n + 1, z) == 0:
                v.pose(x, n + 1, z, COUCHE % min(8, k) if k < 8 else mat)


def hors_circulation(v, x0, y0, z0, x1, y1, z1):
    """Dessus d'ailes, d'armoires, de cabanes… où l'on ne va pas à pied : l'air juste au-dessus devient « cave_air » (le même air dans le jeu), que le contrôle
    ne compte pas comme une pièce sans accès. À appeler en dernier ; ne touche que ce que le contrôle signale dans cette boîte."""
    v.vu = None
    n = len(v.avis)
    v.controler(False)
    del v.avis[n:]
    A = v.a
    for y in range(y0, y1 + 1):
        for z in range(z0, z1 + 1):
            for x in range(x0, x1 + 1):
                j = y + v.cave
                if v.dedans(x, y, z) and A[j, z, x] == 1 and not v.vu[j, z, x] and A[j - 1, z, x] > 1:
                    A[j, z, x] = ID("cave_air")


# ---------------------------------------------------------------------------------------------- plan d'ensemble de la base reliée
# coin nord-ouest de chaque module dans le repère du cœur ; origine du cœur dans le monde ; tout le monde à la même hauteur
COEUR = dict(origine=(-378, -1432), y=65, modules={
    "arctique_vie": (60, 52), "arctique_serre": (16, 57), "arctique_commandement": (35, 18), "arctique_labo": (98, 13), "arctique_dome": (48, -12),
    "arctique_infirmerie": (96, -38), "arctique_generateurs": (127, 53), "arctique_labo_souterrain": (126, 12)})
PASSERELLES = (45, -8)                                                   # coin du volume des passerelles dans le même repère


def parabole(v, s0, azimut, inclinaison, R, creux, plein="d:tole_grise", dalle="d:tole_grise_dalle", dos="d:carlingue_grise", dos_dalle="d:carlingue_grise_dalle", epais=1.5, source=PR, pieds=True):
    """Parabole lisse : calculée au demi-bloc, donc faite de blocs pleins et de dalles, sans marches d'escalier. s0 : fond de la coupole (x, y, z réels) ; azimut : 0 = est, 90 = sud ;
    inclinaison : écart à la verticale (moins de 40) ; R : rayon ; creux : profondeur au bord. Deux blocs d'épaisseur au milieu, un demi-bloc au bord. Renvoie le foyer."""
    from diagonales import poutre
    a, t = math.radians(azimut), math.radians(inclinaison)
    ax = np.array([math.sin(t) * math.cos(a), math.cos(t), math.sin(t) * math.sin(a)])
    e1 = np.array([math.cos(t) * math.cos(a), -math.sin(t), math.cos(t) * math.sin(a)])
    e2 = np.cross(ax, e1)
    haut, bas = {}, {}
    n = int(R * 9)
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            u, w = i / 9.0, j / 9.0
            r = math.hypot(u, w)
            if r > R:
                continue
            q = np.array(s0) + e1 * u + e2 * w + ax * (creux * (r / R) ** 2)
            d = q - ax * (0.5 + (epais - 0.5) * (1 - (r / R) ** 3))
            k = (int(math.floor(q[0])), int(math.floor(q[2])))
            haut[k] = max(haut.get(k, -99.0), q[1])
            k = (int(math.floor(d[0])), int(math.floor(d[2])))
            bas[k] = min(bas.get(k, 999.0), d[1])
    for (x, z), h in haut.items():                                       # dessus clair, dessous et bord en tôle grise : on ne voit jamais l'envers de la tôle claire
        y1 = int(math.floor(h * 2))                                      # dernière demi-case pleine
        y0 = min(y1, int(math.ceil(bas.get((x, z), h - 0.5) * 2)))
        if y1 == y0 + 1 and y0 % 2 == 0:
            y0 -= 1
        for y in range(y0 // 2, y1 // 2 + 1):
            lo, hi = y0 <= 2 * y <= y1, y0 <= 2 * y + 1 <= y1
            dessous = y == y0 // 2
            if lo and hi:
                v.pose(x, y, z, dos if dessous else plein)
            elif lo or hi:
                v.pose(x, y, z, (dos_dalle if dessous else dalle) + "[type=%s]" % ("bottom" if lo else "top"))
    f = np.array(s0) + ax * (R * R / (4 * creux)) * 0.9
    fx, fy, fz = (int(math.floor(q)) for q in f)
    if source:
        v.pose(fx, fy, fz, source); v.pose(fx, fy + 1, fz, "d:panneau_polaire_gris_dalle[type=bottom]")
        for face, (dx, dz) in (("east", (1, 0)), ("west", (-1, 0)), ("south", (0, 1)), ("north", (0, -1))):       # trépied : poutres en pente du fond vers la source
            g = {"east": "west", "west": "east", "south": "north", "north": "south"}[face]
            for k in range(1, 9):                                        # de la source vers le bord, en descendant d'un bloc par case
                x, y, z = fx + dx * k, fy - k + 1, fz + dz * k
                if not v.dedans(x, y, z) or v.lire(x, y, z) > 1:
                    if k > 2 and pieds:
                        poutre(v, x - dx, y + 1, z - dz, g, "1x1", k - 1, "acier", bouts=(True, False))
                    break
    return fx, fy, fz


def eclaire(lampe="d:neon_plafonnier", mini=6, **k):
    """À mettre sous @batiment(…) : ajoute les lampes manquantes quand le bâtiment est fini."""
    from functools import wraps

    def deco(f):
        @wraps(f)
        def g(v, alea, o):
            r = f(v, alea, o)
            eclairer(v, lampe, mini, **k)
            return r
        return g
    return deco


# ------------------------------------------------------------------------------------------------ lumière du vrai jeu (24/12 : les photos étaient bien plus sombres que l'aperçu)
LUM = {"heraliz_decors:" + a: b for a, b in dict(neon_plafonnier=13, lampadaire_salon=13, pupitre_commande=5, console_radar=7, lanterne_fer=14, projecteur=15, lanterne_orientale=14, lampe_urgence=11,
                                                 lampe_mineur=15, lampe_suspendue=15, guirlande=11, poele_a_bois_arctique=7, lampe_orientale_sol=14, lustre_oriental=14).items()}
LUM.update({"heralizcasino:" + a: b for a, b in dict(ampoule_fil=12, neon_plafond=13, lampe_grillagee=13, lustre=15, lampe_banquier=10, applique_laiton=11, neon_mural=11).items()})
_TRANSPARENT = ("glass", "verriere", "hublot", "treillis", "barreaux", "grillage", "iron_bars")


def _tables_lumiere(v):
    """Pour chaque identifiant du volume : (niveau émis, arrête la lumière, laisse passer le jour sans perte)."""
    n = int(v.a.max()) + 1
    em, op, jour = np.zeros(n, np.int16), np.zeros(n, bool), np.ones(n, bool)
    for i in np.unique(v.a):
        i = int(i)
        if i < 2:
            continue
        e = NOMS[i]
        b = e.split("[")[0]
        c = b.split(":")[1]
        d = B.DEFS[b]
        em[i] = 0 if "lit=false" in e else LUM.get(b, d["lum"] if b.startswith("minecraft:") else 0)
        if any(t in c for t in _TRANSPARENT):
            jour[i] = c not in ("verriere", "hublot")                    # ces deux-là affaiblissent le jour d'un cran, puis il se perd en descendant
            continue
        op[i] = d["plein"] or c.endswith(("_slab", "_dalle", "_stairs", "_escalier", "farmland", "dirt_path"))
        jour[i] = not op[i]
    return em, op, jour


def _etendre(L, op):
    """Propage une lumière déjà posée (un cran de perte par bloc), à travers tout ce qui n'arrête pas la lumière."""
    for _ in range(15):
        M = L.copy()
        for ax in range(3):
            for s in (1, -1):
                a, b = [slice(None)] * 3, [slice(None)] * 3
                a[ax], b[ax] = (slice(1, None), slice(None, -1)) if s == 1 else (slice(None, -1), slice(1, None))
                np.maximum(M[tuple(a)], L[tuple(b)] - 1, out=M[tuple(a)])
        M[op & (L == 0)] = 0
        if (M == L).all():
            break
        L = M
    return L


def lumiere(v):
    """(lumière des lampes, lumière du jour à midi) case par case, comme dans le jeu. Sous le sol, une case vide = le terrain."""
    em, op, jour = _tables_lumiere(v)
    A = v.a
    O = op[A]
    O[:v.cave + 1] |= A[:v.cave + 1] == 0
    lampes = _etendre(em[A].astype(np.int16), O)
    J = jour[A] & ~O
    ciel = np.zeros(A.shape, np.int16)
    libre = np.ones(A.shape[1:], bool)
    for y in range(A.shape[0] - 1, -1, -1):
        libre &= J[y]
        ciel[y][libre] = 15
        if y + 1 < A.shape[0]:                                           # verrière : le jour entre avec un cran de moins
            t = ~libre & ~O[y] & ~jour[A[y]] & (ciel[y + 1] == 15)
            ciel[y][t] = 14
    return lampes, _etendre(ciel, O)


def eclairer(v, lampe="d:neon_plafonnier", mini=6, boite=None, maxi=40, hauteur=6, verbeux=False):
    """Ajoute des lampes au plafond tant qu'un endroit où l'on marche, à l'abri, reçoit moins de `mini` des lampes. Une lampe existante compte. `lampe` : bloc de plafond (réglette, cage, ampoule)."""
    v.controler(False)
    vu = v.vu
    H, P, L = v.a.shape
    niveau = LUM.get(NOMS[ID(lampe)].split("[")[0], 13)
    ln, ciel = lumiere(v)
    _, op, _ = _tables_lumiere(v)
    O = op[v.a]
    O[:v.cave + 1] |= v.a[:v.cave + 1] == 0
    air = v.a == 1
    plafonds = np.zeros_like(air)
    cube = np.array([i > 1 and B.DEFS[NOMS[i].split("[")[0]]["plein"] for i in range(int(v.a.max()) + 1)])
    plafonds[:-1] = air[:-1] & cube[v.a[1:]]
    # yeux : la case au-dessus des pieds
    yeux = np.zeros_like(vu)
    yeux[1:] = vu[:-1]
    abri = np.zeros_like(vu)
    couvert = np.zeros((P, L), bool)
    for y in range(H - 1, -1, -1):
        abri[y] = couvert
        couvert |= O[y]
    M = np.zeros_like(vu)
    if boite:
        x0, y0, z0, x1, y1, z1 = boite
        M[y0 + v.cave:y1 + v.cave + 1, z0:z1 + 1, x0:x1 + 1] = True
    else:
        M[:] = True
    noir = yeux & abri & M & (v.a <= 1) & (ln < mini) & (ciel < 11)
    pose = 0
    portee = niveau - mini
    while noir.any() and pose < maxi:
        q = np.argwhere(noir)
        y, z, x = q[np.lexsort((q[:, 2], q[:, 1], q[:, 0], ln[tuple(q.T)]))[0]]
        w = np.s_[max(0, y - 9):y + 10, max(0, z - 12):z + 13, max(0, x - 12):x + 13]
        o = np.array([w[0].start, w[1].start, w[2].start])
        s = np.zeros(noir[w].shape, np.int16)
        s[tuple(np.array([y, z, x]) - o)] = portee + 1
        D = _etendre(s, O[w])
        c = np.argwhere(plafonds[w] & (D > 0))
        c = [k for k in c if any(vu[tuple(k + o + (-h, 0, 0))] for h in range(2, hauteur + 1) if k[0] + o[0] - h >= 0)]
        if not c:
            noir[y, z, x] = False
            continue
        c.sort(key=lambda k: (abs(int(D[tuple(k)]) - (portee + 1) // 2), int(k[1] * 31 + k[2] * 17) % 7))
        best, bk = -99, None
        for k in c[:: max(1, len(c) // 14)][:16]:
            t = np.zeros_like(s)
            t[tuple(k)] = niveau
            g = int((noir[w] & (_etendre(t, O[w]) >= mini)).sum())
            bord = min(1, sum(bool(O[w][k[0], k[1] + a, k[2] + b2]) for a, b2 in ((1, 0), (-1, 0), (0, 1), (0, -1)) if 0 <= k[1] + a < s.shape[1] and 0 <= k[2] + b2 < s.shape[2]))
            if g - 2 * bord > best:
                best, bk = g - 2 * bord, k
        if best < 0:                                                     # rien à gagner ici (recoin d'une case)
            noir[y, z, x] = False
            continue
        Y, Z, X = (int(a) for a in bk + o)
        libreX = sum(1 for a in range(-6, 7) if 0 <= X + a < L and not O[Y, Z, X + a])
        libreZ = sum(1 for a in range(-6, 7) if 0 <= Z + a < P and not O[Y, Z + a, X])
        if "facing" in B.DEFS[NOMS[ID(lampe)].split("[")[0]]["p"] and "[" not in lampe:
            v.pose(X, Y - v.cave, Z, "%s[facing=%s]" % (lampe, "south" if libreX >= libreZ else "east"))
        else:
            v.pose(X, Y - v.cave, Z, lampe)
        plafonds[Y, Z, X] = False
        pose += 1
        f = np.s_[max(0, Y - 13):Y + 14, max(0, Z - 13):Z + 14, max(0, X - 13):X + 14]
        t = np.zeros(ln[f].shape, np.int16)
        t[Y - f[0].start, Z - f[1].start, X - f[2].start] = niveau
        ln[f] = np.maximum(ln[f], _etendre(t, O[f]))
        noir &= ln < mini
    if verbeux:
        print("  %s : %d lampes ajoutées, %d cases encore sombres" % (v.nom, pose, int((yeux & abri & M & (v.a <= 1) & (ln < mini) & (ciel < 11)).sum())))
    return pose
