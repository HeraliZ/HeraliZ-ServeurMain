"""Aides de l'équipe désert : étages dessinés en lettres, arcades, fenêtres, terrasses, coupoles, toiles, bassins, palmiers.

Un étage se dessine comme un plan vu d'en haut (une ligne = un z, une lettre = un x) :
  #  mur extérieur      %  cloison      .  ,  :  ;  sols 1 à 4      ~  dehors (sol sans plafond)      ^  vide (patio vu de l'étage)      espace : rien
  toute autre lettre est expliquée par la légende : porte, fenêtre, arcade, meuble, conteneur, bloc… Le sol sous un meuble est celui de la pièce.
"""
import functools
import json
import sys
import textwrap
from pathlib import Path

for _p in (str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parent.parent)):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import numpy as np

import blocs as B
from blocs import avec
from volume import CONT, DROITE, GAUCHE, OPP, VEC, cellule
import _palmiers  # noqa: E402,F401  (déclare les états des palmiers dès le chargement du registre)
import _degats  # noqa: E402

# gravats du désert : terre, pierre de sable et sable, jamais de pavés gris (le reste de l'île garde les siens)
import registre  # noqa: E402
if not hasattr(_degats, "_gravats_desert"):
    _degats._gravats_desert = _degats.matieres_gravats

    def _gravats(mat):
        c = B.base(mat).split(":")[1]
        ici = registre._EN_COURS[0] if registre._EN_COURS else ""        # l'enduit blanc sert aussi aux maisons du nord : là, leurs gravats habituels
        if any(t in c for t in ("enduit_sable", "enduit_ocre", "brique_crue", "pierre_sable", "pise")) or "enduit_blanc" in c and ici.startswith(("desert", "mirage", "sentinelle")):
            return "d:brique_crue", "d:pierre_sable_dalle", "d:pierre_sable_escalier", _degats.variantes(mat)[0], "sand"
        return _degats._gravats_desert(mat)
    _degats.matieres_gravats = _gravats

SOLS = ".,:;~"
H4 = ("north", "east", "south", "west")


# ------------------------------------------------------------------------------------------------ matières : une seule grande matière par bâtiment
class Mat:
    def __init__(self, mur, use, bas, arc, muret, dalle, esc, cadre):
        self.mur, self.use, self.bas, self.arc, self.muret, self.dalle, self.esc, self.cadre = mur, use, bas, arc, muret, dalle, esc, cadre


SABLE = Mat("d:enduit_sable", "d:enduit_sable_use", "d:pierre_sable", "sable", "d:enduit_sable_mur", "d:enduit_sable_dalle", "d:pierre_sable_escalier", "d:pierre_sable")
OCRE = Mat("d:enduit_ocre", "d:enduit_ocre_use", "d:pise", "sable", "d:enduit_sable_mur", "d:pise_dalle", "d:pise_escalier", "d:pierre_sable")
BLANC = Mat("d:enduit_blanc", "d:enduit_blanc_use", "d:pierre_sable", "blanc", "d:pierre_sable_mur", "d:pierre_sable_dalle", "d:pierre_sable_escalier", "d:pierre_sable")
CREME = Mat("white_concrete", "d:enduit_blanc", "d:pierre_sable", "blanc", "d:pierre_sable_mur", "d:pierre_sable_dalle", "d:pierre_sable_escalier", "d:pierre_sable")
PISE = Mat("d:pise", None, "d:brique_crue", "sable", "mud_brick_wall", "d:pise_dalle", "d:pise_escalier", "d:brique_crue")
BRIQUE = Mat("d:brique_crue", "d:brique_crue_usee", "d:pierre_sable", "sable", "d:enduit_sable_mur", "d:pierre_sable_dalle", "d:brique_crue_escalier", "d:pierre_sable")
PIERRE = Mat("d:pierre_sable", None, "d:pierre_sable", "sable", "d:pierre_sable_mur", "d:pierre_sable_dalle", "d:pierre_sable_escalier", "d:enduit_sable")
GRIS = Mat("orange_concrete", "d:enduit_sable", "d:pierre_sable", "sable", "d:enduit_sable_mur", "d:enduit_sable_dalle", "d:pierre_sable_escalier", "d:pierre_sable")


def connu(nom):
    """Vrai si ce décor existe (ou est promis) : permet d'utiliser un nouveau meuble dès qu'il arrive."""
    return B.decouper("d:" + nom)[0] in B.DEFS


# ------------------------------------------------------------------------------------------------ éléments
def arcade(v, x, y, z, axe="x", teinte="sable", large=1):
    """Arcade de 3 de haut et d'un ou deux blocs de large : (x, y, z) = coin de plus petite coordonnée."""
    n = ("d:grande_arcade_" if large == 2 else "d:arcade_") + teinte
    for i in range(large):
        a, c = (x + i, z) if axe == "x" else (x, z + i)
        for k, r in enumerate(("bas", "milieu", "haut")):
            v.pose(a, y + k, c, avec(n, axis=axe, rang=r, cote=("gauche", "droite")[i]))


def fenetre(v, x, y, z, face, genre="moucharabieh", h=2):
    """Fenêtre orientale (moucharabieh, moucharabieh_blanc, arc, claustra, volets) de h blocs de haut, dans l'épaisseur du mur."""
    for k in range(h):
        p = "seule" if h == 1 else "bas" if k == 0 else "haut" if k == h - 1 else "milieu"
        v.pose(x, y + k, z, "d:fenetre_%s[facing=%s,partie=%s]" % (genre, face, p))


def baie(v, x, y, z, face, l=1, h=2, vitre="glass_pane", cadre=None, appui=None):
    """Baie vitrée simple de l x h ; cadre : linteau ; appui : dalle posée en avant."""
    dx, dz = VEC[DROITE[face]]
    fx, fz = VEC[face]
    for i in range(l):
        for k in range(h):
            v.pose(x + dx * i, y + k, z + dz * i, vitre)
        if cadre:
            v.pose(x + dx * i, y + h, z + dz * i, cadre)
        if appui:
            v.pose(x + dx * i + fx, y - 1, z + dz * i + fz, appui)


def anneau(v, x0, z0, x1, z1, y, bloc, y2=None):
    v.murs(x0, y, z0, x1, y if y2 is None else y2, z1, bloc)


def parapet(v, x0, z0, x1, z1, y, m, style="gradins", cotes="nesw"):
    """Garde-corps d'une terrasse dont le sol est à y - 1.
    styles : muret (léger), plein, chaperon (plein coiffé d'une dalle, coins relevés), gradins (coins montés en marches, façon casbah), merlons."""
    lignes = {"n": [(x, z0) for x in range(x0, x1 + 1)], "s": [(x, z1) for x in range(x0, x1 + 1)],
              "w": [(x0, z) for z in range(z0, z1 + 1)], "e": [(x1, z) for z in range(z0, z1 + 1)]}
    haut = {}
    for c in cotes:
        l = lignes[c]
        n = len(l) - 1
        for i, q in enumerate(l):
            d = min(i, n - i)
            k = 1
            if style == "gradins":
                k = 3 if d == 0 else 2 if d == 1 or n > 13 and abs(i - n / 2) < 1 else 1
            elif style == "chaperon":
                k = 2 if d == 0 else 1
            elif style == "merlons":
                k = 2 if i % 3 == 0 or i == n else 1
            haut[q] = max(haut.get(q, 0), k)
    for (x, z), k in haut.items():
        for j in range(k):
            v.pose(x, y + j, z, m.muret if style == "muret" and k == 1 else m.mur)
        if style in ("chaperon",):
            v.pose(x, y + k, z, m.dalle + "[type=bottom]")
        if style == "gradins" and k == 3:
            v.pose(x, y + 2, z, m.dalle + "[type=bottom]")


def poutres(v, x0, z0, x1, z1, y, face, pas=2, debut=0, bloc="d:rondin_palmier"):
    """Bouts de poutres en palmier qui sortent du mur sous la terrasse, d'un seul côté."""
    ax = "z" if face in ("north", "south") else "x"
    if ax == "z":
        z = z1 + 1 if face == "south" else z0 - 1
        for x in range(x0 + debut, x1 + 1, pas):
            v.pose(x, y, z, bloc + "[axis=z]")
    else:
        x = x1 + 1 if face == "east" else x0 - 1
        for z in range(z0 + debut, z1 + 1, pas):
            v.pose(x, y, z, bloc + "[axis=x]")


def bout(v, x, y, z, face):
    """Bout de poutre ronde qui sort du mur (nouveau décor fin ; à défaut rien : un bloc plein ferait des raies d'ombre sur la façade)."""
    if connu("bout_poutre"):
        v.pose(x, y, z, "d:bout_poutre[facing=%s]" % face)


def coupole(v, cx, cz, y, r, bloc, verre=None, creux=True, h=None, fleche=None, galbe=2.3):
    """Coupole posée sur y (centre cx, cz ; peut être à .5), rayon r, h étages de haut (par défaut un peu plus que r), galbe : 2 = ronde, plus = pleine d'épaules ;
    verre : quelques oculus ; fleche : bloc au sommet."""
    import math
    R2 = int(math.ceil(r)) + 1
    h = h or int(round(r * 1.05)) + 1
    for k in range(0, h):
        rk = r * max(0.0, 1 - (k / (h - 0.35)) ** galbe) ** (1 / galbe)
        r1 = r * max(0.0, 1 - ((k + 1) / (h - 0.35)) ** galbe) ** (1 / galbe) if k + 1 < h else -1
        for x in range(int(math.floor(cx - R2)), int(math.ceil(cx + R2)) + 1):
            for z in range(int(math.floor(cz - R2)), int(math.ceil(cz + R2)) + 1):
                d = math.hypot(x - cx, z - cz)
                if d > rk + 0.05:
                    continue
                if d > rk - 1.0 or d > r1 + 0.05 or not creux:
                    e = bloc
                    ax, az = abs(x - cx), abs(z - cz)
                    if verre and k == max(1, h // 2) and (ax < 0.8 or az < 0.8 or abs(ax - az) < 0.3):
                        e = verre
                    v.pose(x, y + k, z, e)
                else:
                    v.pose(x, y + k, z, "air")
    if fleche and cx == int(cx) and cz == int(cz):
        v.pose(int(cx), y + h, int(cz), fleche)


def toile(v, x0, z0, x1, z1, y, bloc="d:toile_safran", creux=False, axe="x"):
    """Toile tendue au-dessus d'une ruelle ou d'une terrasse ; creux : elle pend d'un bloc au milieu."""
    a0, a1 = (x0, x1) if axe == "x" else (z0, z1)
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            t = x if axe == "x" else z
            bas = creux and a1 - a0 >= 4 and a0 + 1 < t < a1 - 1
            v.pose(x, y - (1 if bas else 0), z, bloc)


def bassin(v, x0, z0, x1, z1, y, bord="d:pierre_sable", fond="d:zellige_bleu", margelle="d:pierre_sable_dalle[type=bottom]", prof=1):
    """Bassin : eau au ras du sol y, margelle en dalles posée au-dessus du bord."""
    v.boite(x0, y - prof, z0, x1, y - prof, z1, fond)
    v.murs(x0, y - prof, z0, x1, y, z1, bord)
    v.boite(x0 + 1, y - prof + 1, z0 + 1, x1 - 1, y, z1 - 1, "water")
    if margelle:
        v.murs(x0, y + 1, z0, x1, y + 1, z1, margelle)


def fontaine(v, x, y, z, r=1, zel="d:zellige_bleu", pierre="d:pierre_sable", dalle="d:pierre_sable_dalle[type=bottom]"):
    """Fontaine basse au ras du sol : bassin octogonal d'environ 2r+3 à margelle d'un demi-bloc, fond de zellige, vasque au milieu ; (x, z) au centre, y : sol."""
    R = r + 1
    for dx in range(-R, R + 1):
        for dz in range(-R, R + 1):
            if abs(dx) == R and abs(dz) == R:
                continue
            bord = abs(dx) == R or abs(dz) == R or (abs(dx) + abs(dz) == 2 * R - 1 and R > 2)
            v.pose(x + dx, y - 1, z + dz, pierre if bord else zel)
            v.pose(x + dx, y, z + dz, pierre if bord else "water")
            v.pose(x + dx, y + 1, z + dz, dalle if bord else "air")
    v.pose(x, y, z, pierre)
    v.pose(x, y + 1, z, "d:pierre_sable_mur")
    v.pose(x, y + 2, z, dalle)


def eboulis(v, x, z, r=3, y=1, passage="z", large=1):
    """Gravats bas sous un trou de voûte : rien dans l'axe du passage (2 x large + 1 cases), des morceaux sur les côtés."""
    for a in range(x - r, x + r + 1):
        for b in range(z - r, z + r + 1):
            d = ((a - x) ** 2 + (b - z) ** 2) ** .5
            t = abs(a - x) if passage == "z" else abs(b - z)
            if d > r + .3 or not v.libre(a, y, b) or v.lire(a, y - 1, b) < 2:
                continue
            u = v.alea.random()
            if t <= large:
                if u < .16:
                    v.pose(a, y, b, "d:gravats[taille=petit]")
            elif u < .8:
                v.pose(a, y, b, "d:gravats[taille=%s]" % ("grand" if d < r * .8 and u < .45 else "moyen" if u < .65 else "petit"))


def palmier(v, x, y, z, h=9, alea=None, courbe="?"):
    """Palmier dattier (modèles de l'équipe des props, _palmiers.py) ; (x, y, z) : premier bloc de tronc."""
    from _palmiers import palmier as P
    h = max(7, min(14, int(h)))
    if courbe == "?":
        r = float(alea.random()) if alea is not None else 0.0
        courbe = None if r < 0.5 else "leger" if r < 0.8 or h < 9 else "fort"
    P(v, x, y, z, hauteur=h, courbe=courbe, sens=H4[int(alea.integers(4))] if alea is not None else "east", couronne=int(alea.integers(3)) if alea is not None else 0, tour=int(alea.integers(4)) if alea is not None else 0)


def plafonner(v, x0, z0, x1, z1, y, bloc="d:bois_palmier"):
    """Pose un plafond en y là où il y a de l'air et un plancher juste au-dessus."""
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            n = v.nom_de(x, y, z)
            if any(k in n for k in ("lanterne", "lustre", "ampoule", "neon")) and v.libre(x, y - 1, z):      # la lampe descend sous le plafond
                v.pose(x, y - 1, z, n)
                v.pose(x, y, z, bloc)
            elif v.lire(x, y, z) == 1 and v.lire(x, y + 1, z) > 1:
                v.pose(x, y, z, bloc)


def tapis(v, x0, z0, x1, z1, y, genre="berbere"):
    for x in range(min(x0, x1), max(x0, x1) + 1):
        for z in range(min(z0, z1), max(z0, z1) + 1):
            if v.libre(x, y, z):
                v.pose(x, y, z, "d:tapis_" + genre)


def poser(v, x, y, z, nom, face="south", secours=None, **p):
    """Nouveau meuble s'il existe, sinon le bloc de secours."""
    if connu(nom):
        return v.meuble(x, y, z, nom, face, **p)
    if secours:
        v.pose(x, y, z, secours)
    return False


# ------------------------------------------------------------------------------------------------ étage dessiné en lettres
MURAUX = ("porte", "fen", "vide", "arc", "arc2", "bloc_mur", "garde", "trou")


class Etage:
    """Un étage : y = plancher, h = hauteur d'air, plafond posé à y + h + 1."""

    def __init__(self, v, x0, z0, y, h, texte, leg=None, mur="d:enduit_sable", sols=("d:carreaux_terre_cuite",), dehors="d:dallage_sable", plafond="d:bois_palmier",
                 cloison=None, sous=None, teinte="sable"):
        self.v, self.x0, self.z0, self.y, self.h, self.teinte = v, x0, z0, y, h, teinte
        L = [l.replace("`", " ") for l in textwrap.dedent(texte.strip("\n")).split("\n")]
        n = max(map(len, L))
        faux = [(j, len(l)) for j, l in enumerate(L) if len(l) != n]
        if faux:
            raise ValueError("plan de l'étage à y=%d : lignes de longueur différente de %d : %s" % (y, n, faux))
        self.L = L
        self.leg = leg or {}
        self.mur, self.cloison, self.plafond, self.sous = mur, cloison or mur, plafond, sous
        self.sol = {c: s for c, s in zip(".,:;", list(sols) + [sols[-1]] * 4)}
        self.sol["~"] = dehors
        self.places = {}
        self._poser()

    def c(self, i, j):
        return self.L[j][i] if 0 <= j < len(self.L) and 0 <= i < len(self.L[j]) else " "

    def _actes(self, ch):
        a = self.leg.get(ch)
        if a is None:
            raise ValueError("lettre sans légende : %r dans l'étage à y=%d" % (ch, self.y))
        return a if isinstance(a, list) else [a]

    def _mural(self, ch):
        return ch in "#%" or ch in self.leg and any(not callable(a) and a[0] in MURAUX for a in self._actes(ch))

    def _sol(self, i, j):
        """Sol de la pièce : la lettre de sol la plus proche, sans traverser un mur."""
        vus, f = {(i, j)}, [(i, j)]
        while f:
            a, b = f.pop(0)
            for da, db in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                p, q = a + da, b + db
                if (p, q) in vus or not (0 <= q < len(self.L) and 0 <= p < len(self.L[0])):
                    continue
                vus.add((p, q))
                ch = self.c(p, q)
                if ch in SOLS:
                    return ch
                if ch in " ^" or self._mural(ch):
                    continue
                f.append((p, q))
        return "."

    def _dehors(self, i, j):
        return self.c(i, j) in " ~^"

    def _face(self, i, j):
        """Côté « dehors » d'une ouverture dans un mur (les vrais murs comptent plus que les autres ouvertures)."""
        def poids(c):
            return 3 if c in "#%" else 1 if self._mural(c) else 0
        oe = poids(self.c(i - 1, j)) + poids(self.c(i + 1, j))
        ns = poids(self.c(i, j - 1)) + poids(self.c(i, j + 1))
        if oe > ns or oe == ns and not self._mural(self.c(i, j + 1)) and not self._mural(self.c(i, j - 1)):
            return "south" if self._dehors(i, j + 1) or not self._dehors(i, j - 1) else "north"
        return "east" if self._dehors(i + 1, j) or not self._dehors(i - 1, j) else "west"

    def _poser(self):
        v, y, h = self.v, self.y, self.h
        apres = []
        for j, l in enumerate(self.L):
            for i, ch in enumerate(l):
                x, z = self.x0 + i, self.z0 + j
                if ch == " ":
                    continue
                if ch == "^":
                    v.vide(x, y, z, x, y + h + 1, z)
                    continue
                if ch in "#%":
                    v.boite(x, y, z, x, y + h + 1, z, self.mur if ch == "#" else self.cloison)
                    continue
                if ch in SOLS:
                    s = ch
                elif self._mural(ch):
                    vo = [self.c(i - 1, j), self.c(i + 1, j), self.c(i, j - 1), self.c(i, j + 1)]
                    v.boite(x, y, z, x, y + h + 1, z, self.cloison if "%" in vo and "#" not in vo else self.mur)
                    apres.append((i, j, x, z, ch))
                    continue
                else:
                    s = self._sol(i, j)
                    apres.append((i, j, x, z, ch))
                v.vide(x, y + 1, z, x, y + h + 1, z)
                v.pose(x, y, z, self.sol[s])
                if s != "~" and self.plafond:
                    v.pose(x, y + h + 1, z, self.plafond)
                if self.sous and v.dedans(x, y - 1, z) and v.lire(x, y - 1, z) == 0:
                    v.pose(x, y - 1, z, self.sous)
        for i, j, x, z, ch in sorted(apres, key=lambda t: not self._mural(t[4])):
            self.places.setdefault(ch, []).append((x, z))
            for a in self._actes(ch):
                self._acte(a, i, j, x, z, ch)

    def _acte(self, a, i, j, x, z, ch):
        v, y, h = self.v, self.y, self.h
        if callable(a):
            a(v, x, y, z)
            return
        k, r = a[0], a[1:]
        if k == "porte":                                                     # ("porte", bloc, face=None, charnière=None, ouverte=False)
            f = r[1] if len(r) > 1 and r[1] else self._face(i, j)
            dx, dz = VEC[DROITE[f]]
            ch_ = r[2] if len(r) > 2 and r[2] else "left"
            if self.c(i - dx, j - dz) == ch:
                ch_ = "right"
            elif self.c(i + dx, j + dz) == ch:
                ch_ = "left"
            v.porte(x, y + 1, z, r[0], f, ch_, bool(r[3]) if len(r) > 3 else False)
        elif k == "fen":                                                     # ("fen", genre, hauteur=2, appui=1, face=None)
            fenetre(v, x, y + 1 + (r[2] if len(r) > 2 else 1), z, r[3] if len(r) > 3 and r[3] else self._face(i, j), r[0], r[1] if len(r) > 1 else 2)
        elif k == "vide":                                                    # ("vide", hauteur=2)
            v.vide(x, y + 1, z, x, y + (r[0] if r else 2), z)
        elif k in ("arc", "arc2"):                                           # ("arc", teinte)
            f = self._face(i, j)
            axe = "x" if f in ("north", "south") else "z"
            t = r[0] if r else self.teinte
            if k == "arc":
                arcade(v, x, y + 1, z, axe, t, 1)
            else:
                # la paire : premier ou second bloc
                n = 0
                a_, b_ = i, j
                while self.c(a_ - (axe == "x"), b_ - (axe == "z")) == ch:
                    a_ -= axe == "x"
                    b_ -= axe == "z"
                    n += 1
                for q, rg in enumerate(("bas", "milieu", "haut")):
                    v.pose(x, y + 1 + q, z, "d:grande_arcade_%s[axis=%s,rang=%s,cote=%s]" % (t, axe, rg, ("gauche", "droite")[n % 2]))
        elif k == "trou":                                                    # ("trou", hauteur, appui) : embrasure nue dans un mur épais
            v.vide(x, y + 1 + (r[1] if len(r) > 1 else 1), z, x, y + (r[1] if len(r) > 1 else 1) + (r[0] if r else 2), z)
        elif k == "garde":                                                   # ("garde", bloc, hauteur=1) : garde-corps de terrasse, ciel au-dessus
            v.vide(x, y + 1, z, x, y + h + 1, z)
            v.boite(x, y + 1, z, x, y + (r[1] if len(r) > 1 else 1), z, r[0])
        elif k == "bloc_mur":                                                # ("bloc_mur", bloc, y0, y1)
            v.boite(x, y + r[1], z, x, y + r[2], z, r[0])
        elif k == "m":                                                       # ("m", meuble, face, {propriétés})
            v.meuble(x, y + 1, z, r[0], r[1] if len(r) > 1 else "south", **(r[2] if len(r) > 2 else {}))
        elif k == "mh":                                                      # meuble mural à la hauteur dy
            v.meuble(x, y + r[2], z, r[0], r[1])
        elif k == "c":                                                       # ("c", conteneur, face)
            v.conteneur(x, y + 1, z, r[0], r[1] if len(r) > 1 else "south")
        elif k == "b":                                                       # ("b", bloc, dy=1)
            v.pose(x, y + (r[1] if len(r) > 1 else 1), z, r[0])
        elif k == "h":                                                       # accroché au plafond
            v.pose(x, y + h, z, r[0])
        elif k == "col":                                                     # colonne du sol au plafond
            v.boite(x, y + 1, z, x, y + (r[1] if len(r) > 1 else h), z, r[0])
        elif k == "sol":
            v.pose(x, y, z, r[0])
        elif k == "plante":
            v.plante(x, y + 1, z, r[0])
        else:
            raise ValueError("action inconnue : %r" % (a,))


LAMPE = ("h", "d:lanterne_orientale[pose=plafond]")
LUSTRE = ("h", "d:lustre_oriental")
LAMPE_SOL = ("b", "d:lampe_orientale_sol")
JARRE = ("b", "d:jarre[taille=grand]")
JARRE_M = ("b", "d:jarre[taille=moyen]")
JARRE_P = ("b", "d:jarre[taille=petit]")
COUSSINS = [("b", "d:coussin_rouge"), ("b", "d:coussin_bleu"), ("b", "d:coussin")]


# ------------------------------------------------------------------------------------------------ façades et toits
def socle(v, x0, z0, x1, z1, m, haut=1, bas=0, bloc=None):
    """Soubassement : le bas des quatre murs extérieurs change de matière (seulement là où il y a du mur)."""
    for a in ((x0, z0, x1, z0), (x0, z1, x1, z1), (x0, z0, x0, z1), (x1, z0, x1, z1)):
        v.remplacer(a[0], bas, a[1], a[2], bas + haut, a[3], m.mur, bloc or m.bas)


def bande(v, x0, z0, x1, z1, y, m, bloc):
    """Bandeau décoratif : une rangée du mur change de matière tout autour."""
    socle(v, x0, z0, x1, z1, m, 0, y, bloc)


def toit(v, x0, z0, x1, z1, y, m, style="gradins", cotes="nesw", bouts="s", pas=2, debut=1, sol=None):
    """Toit-terrasse : chape en y, garde-corps au-dessus, bouts de poutres en y - 1 sur les côtés de `bouts` (seulement contre un mur, là où c'est libre)."""
    v.boite(x0, y, z0, x1, y, z1, sol or m.mur)
    v.murs(x0, y, z0, x1, y, z1, m.mur)
    parapet(v, x0, z0, x1, z1, y + 1, m, style, cotes)
    for c in bouts:
        f = {"n": "north", "s": "south", "e": "east", "w": "west"}[c]
        dx, dz = VEC[f]
        l = [(x, z1 if c == "s" else z0) for x in range(x0 + debut, x1, pas)] if c in "ns" else [(x1 if c == "e" else x0, z) for z in range(z0 + debut, z1, pas)]
        for x, z in l:
            if v.dedans(x + dx, y - 1, z + dz) and v.libre(x + dx, y - 1, z + dz) and not v.libre(x, y - 1, z):
                bout(v, x + dx, y - 1, z + dz, f)


def oriel(v, x0, x1, z, y, h=3, bois="dark_oak", genre="moucharabieh", face="south"):
    """Balcon fermé en moucharabieh qui avance d'un bloc sur la rue (façade sud ou nord) : le mur derrière est ouvert de x0 à x1, tout le devant et les côtés sont ajourés."""
    s = 1 if face == "south" else -1
    a = z + s
    v.boite(x0, y, a, x1, y, a, bois + "_planks")
    v.boite(x0, y + 1, a, x1, y + h, a, "air")
    v.boite(x0, y + 1, z, x1, y + h, z, "air")
    for x in range(x0, x1 + 1):
        fenetre(v, x, y + 1, a, face, genre, h)
    v.boite(x0, y + h + 1, a, x1, y + h + 1, a, bois + "_slab[type=bottom]")
    for x in range(x0, x1 + 1):
        if x in (x0, x1) or (x - x0) % 2 == 0 and x1 - x0 > 3:
            v.pose(x, y - 1, a, avec(bois + "_stairs", facing="north" if face == "south" else "south", half="top"))


def portail(v, x, z, m, l=1, y=0, frise="d:pierre_sable_frise", pilier=None, face="south", haut=4):
    """Encadrement de porte qui avance d'un bloc : deux piliers, une arcade, une frise, une corniche. x : premier bloc de la porte (l de large)."""
    s = 1 if face == "south" else -1
    a = z + s
    p = pilier or m.cadre
    for q in (x - 1, x + l):
        v.boite(q, y - 3, a, q, y + haut, a, p)
    v.boite(x, y - 3, a, x + l - 1, y, a, "d:pierre_sable")
    v.boite(x, y + 1, a, x + l - 1, y + 3, a, "air")
    arcade(v, x, y + 1, a, "x", m.arc, l)
    v.boite(x, y + 4, a, x + l - 1, y + haut, a, frise)
    v.boite(x - 1, y + haut + 1, a, x + l, y + haut + 1, a, "d:pierre_sable_dalle[type=bottom]")


def auvent(v, x0, x1, z, y, face="south", couleur="rouge"):
    """Auvents de toile fine côte à côte, accrochés au mur."""
    for x in range(min(x0, x1), max(x0, x1) + 1):
        if v.libre(x, y, z):
            v.meuble(x, y, z, "auvent_toile_" + couleur, face)


def auvent_z(v, x, z0, z1, y, face="east", couleur="rouge"):
    for z in range(min(z0, z1), max(z0, z1) + 1):
        if v.libre(x, y, z):
            v.meuble(x, y, z, "auvent_toile_" + couleur, face)


def pergola(v, x0, z0, x1, z1, y, h=3, poteau="dark_oak_fence", lames="d:bois_palmier_dalle[type=bottom]", pas=2, axe="x", toile_=None):
    """Pergola légère : poteaux fins, lattes espacées à y + h ; toile_ : voile tendu juste sous les lattes."""
    px = sorted({x0, x1} | ({(x0 + x1) // 2} if x1 - x0 > 6 else set()))
    pz = sorted({z0, z1} | ({(z0 + z1) // 2} if z1 - z0 > 6 else set())) if z1 - z0 > 1 else [z1]                  # étroite : poteaux devant seulement, l'autre bord tient au mur
    for x in px:
        for z in pz:
            if x in (x0, x1) or z in (z0, z1):
                v.boite(x, y, z, x, y + h - 1, z, poteau)
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            k, fin = ((z - z0), z == z1) if axe == "x" else ((x - x0), x == x1)
            if k % pas == 0 or fin:
                v.pose(x, y + h, z, lames)
            if toile_ and v.libre(x, y + h - 1, z):
                v.pose(x, y + h - 1, z, "d:toile_tendue[facing=south]")


def massif(v, x0, z0, x1, z1, y, alea, bord=None, plantes=("azalea", "fern", "flowering_azalea", "dead_bush")):
    """Carré de terre planté ; bord : muret bas autour (à l'intérieur de la boîte)."""
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if bord and (x in (x0, x1) or z in (z0, z1)):
                v.pose(x, y, z, bord)
                continue
            v.pose(x, y, z, "grass_block")
            if alea.random() < 0.65 and v.libre(x, y + 1, z):
                v.plante(x, y + 1, z, plantes[int(alea.integers(len(plantes)))])


def puits(v, x, y, z, m, eau=3, treuil=True):
    """Puits rond de 3 x 3 (centre x, z ; y : sol) : margelle, eau en contrebas, deux poteaux, poulie et seau."""
    for dx in range(-1, 2):
        for dz in range(-1, 2):
            c = dx == 0 and dz == 0
            v.boite(x + dx, y - eau - 1, z + dz, x + dx, y, z + dz, "water" if c else m.bas)
            if not c:
                v.pose(x + dx, y + 1, z + dz, m.mur if abs(dx) + abs(dz) == 1 else m.dalle + "[type=bottom]")
    v.pose(x, y - eau - 1, z, m.bas)
    v.vide(x, y - eau + 2, z, x, y + 1, z)
    if treuil:
        for d in (-1, 1):
            v.pose(x + d, y + 2, z, "dark_oak_fence")
            v.pose(x + d, y + 3, z, "dark_oak_fence")
            v.pose(x + d, y + 4, z, "stripped_dark_oak_log[axis=x]")
        v.pose(x, y + 4, z, "stripped_dark_oak_log[axis=x]")
        v.pose(x, y + 3, z, "chain")
        v.pose(x, y + 2, z, "u:seau_corde[facing=south]")


def user(v, x0, y0, z0, x1, y1, z1, m, part=0.07):
    if m.use:
        v.usure(x0, y0, z0, x1, y1, z1, m.mur, m.use, part)


def abimer(v, n, *recettes):
    """Dégâts d'une variante : exécute les `n` premières recettes (0 à 3)."""
    for f in recettes[:int(n or 0)]:
        f()


def arbuste(v, x, y, z, tronc="oak_log", feuilles="oak_leaves[persistent=true]", h=2):
    """Petit arbre de cour (oranger, olivier) : houppier de trois étages, sans replat où l'on resterait perché."""
    v.boite(x, y, z, x, y + h - 1, z, tronc)
    t = y + h
    for dx in range(-1, 2):
        for dz in range(-1, 2):
            v.pose(x + dx, t, z + dz, feuilles)
            if abs(dx) + abs(dz) < 2:
                v.pose(x + dx, t + 1, z + dz, feuilles)
    v.pose(x, t + 2, z, feuilles)


# ======================================================================================================================= meubles à fouiller
# Le propriétaire veut fouiller de vrais meubles (24/12) : dans chaque bâtiment, la moitié du butin passe des anciens conteneurs aux meubles neufs, au même niveau et au même endroit ;
# un bâtiment trop pauvre en butin en reçoit dans ses meubles de décor.
_FOUILLE = json.loads((B.ICI / "donnees/meubles_fouillables.json").read_text())       # nom du conteneur -> [décor, préfixe]
_PAR_DECOR = {}
for _n, (_d, _p) in _FOUILLE.items():
    _PAR_DECOR.setdefault(_d, {})[_p] = _n
ECHANGES = {
    "t1_classeur_metal": ("t1_classeur_ouvert", "t1_classeur_metal_haut", "t1_classeur_tombe"), "t1_bibliotheque": ("t1_bibliotheque_haute", "t1_bibliotheque_renversee"),
    "t1_table_chevet": ("t1_table_chevet_lampe", "t2_table_chevet"), "t2_commode": ("t2_armoire_chambre", "t2_bureau_chambre", "t2_table_chevet"), "t2_armoire": ("t2_armoire_chambre", "t2_portant_vetements", "t2_armoire_renversee"),
    "t2_frigo": ("nourriture2_refrigerateur_ouvert", "nourriture2_refrigerateur"), "t1_frigo_boissons": ("nourriture1_refrigerateur_ouvert", "nourriture1_rayon_magasin"), "t1_mini_frigo": ("nourriture1_cuisine_meuble_bas",),
    "t2_etagere_conserves": ("nourriture2_etagere_conserves", "nourriture2_etagere_conserves_penchee", "nourriture2_rayon_magasin", "t2_etagere_poteries"), "t1_etagere_garage": ("t1_etagere_garage_double", "t1_etagere_garage_penchee"),
    "t2_etabli": ("t2_etabli_outils",), "t1_vestiaire": ("t1_casiers_ecole_ouverts", "t1_casiers_ecole"), "t2_vestiaire": ("t2_casiers_ecole_ouverts",), "t3_casier_police": ("t3_casier_militaire_ouvert", "t3_casier_militaire"),
    "t3_armoire_fusils": ("t3_armoire_fusils_ouverte",), "t5_armoire_armes": ("t5_armoire_fusils_ouverte",), "t3_ratelier_chasse": ("t3_armoire_fusils_ouverte",), "t3_bureau_police": ("t3_bureau_metal", "t3_bureau_renverse"),
    "t3_caisse_preuves": ("t3_caisse_scelles_ouverte",), "t4_cantine": ("t4_casier_militaire_ouvert",), "t4_cantine_officier": ("t4_bureau_militaire", "t4_casier_militaire_ouvert"), "t4_cantine_ouverte": ("t4_casier_militaire",),
    "t4_caisses_munitions": ("munitions4_casier_militaire_ouvert",), "t4_caisse_radio": ("t4_etagere_militaire", "t4_casier_militaire_ouvert"), "t4_poste_radio": ("t4_bureau_militaire",), "t4_table_armurier": ("t4_etabli_outils",),
    "t3_caisse_cartouches": ("munitions3_casier_militaire_ouvert", "munitions3_casier_militaire"), "t3_brancard": ("soins3_brancard_renverse",), "soins2_loot_medical_3": ("soins2_armoire_pharmacie", "soins2_cartons_medicaux_eventres"),
    "soins1_loot_medical_1": ("soins1_cartons_medicaux_eventres",), "t2_trousse_secours": ("soins2_armoire_pharmacie", "soins2_cartons_medicaux_eventres"), "t3_trousse_soins": ("soins3_armoire_pharmacie", "soins3_cartons_medicaux_eventres"),
    "t3_sac_secours": ("soins3_cartons_medicaux_eventres",), "t1_lave_linge": ("t1_machine_a_laver",), "t1_panier_linge": ("t1_chariot_linge",), "t1_meuble_tv": ("t1_meuble_tele",), "t1_cartons_demenagement": ("t1_cartons_eventres", "t1_cartons_archives"),
    "t1_cartons_ecrases": ("t1_cartons_eventres",), "t1_bureau_ecolier": ("t1_bureau_chambre", "t1_pupitre_ecole"), "t1_etal_marche": ("nourriture1_etal_bois",), "t1_cagettes_marche": ("nourriture1_sacs_epices",), "t2_sacs_grain": ("nourriture2_sacs_epices",),
    "t2_caisses_pommes": ("nourriture2_sacs_epices",), "t1_tas_vetements": ("t1_etagere_vetements", "t1_portant_vetements"), "t2_boites_chaussures": ("t2_etagere_vetements", "t2_portant_vetements"), "t2_valises_anciennes": ("t2_portant_vetements",),
    "t2_malle": ("t2_armoire_chambre", "t2_portant_vetements"), "t2_vaisselier": ("t2_etagere_poteries", "t2_bibliotheque"), "t2_buffet": ("t2_bureau_chambre", "t2_meuble_tele"), "t2_servante": ("t2_etagere_atelier", "t2_etagere_garage_penchee"),
    "t2_caisse_outils": ("t2_etabli_outils", "t2_etagere_atelier"), "t3_jerricans_essence": ("t3_etagere_garage",), "t1_poubelle_metal": ("t1_poubelle_bureau",), "t1_meuble_vasque": ("soins1_lavabo_colonne",), "t2_tonneau": ("t2_etagere_poteries",),
}
_BLOQUE = ("porte", "door", "arcade", "escalier", "stairs", "ladder", "echelle")
_FENETRES = ("glass", "claustra", "moucharabieh", "vitre", "volet", "fenetre")


def _cases(nom, x, y, z, face):
    return [(x + a, y + b, z + c) for a, b, c in (cellule(k, face) for k in CONT[nom]["cellules"])]


def _adosse(v, x, y, z, face, haut):
    """La case peut recevoir un bout de meuble de plus : libre, contre un mur sans fenêtre, sans porte à côté, passage libre devant."""
    dx, dz = VEC[face]
    if not v.libre(x, y, z) or v.lire(x, y - 1, z) < 2 or v.libre(x - dx, y, z - dz) or not v.libre(x + dx, y, z + dz) or not v.libre(x + dx, y + 1, z + dz):
        return False
    if haut and (not v.libre(x, y + 1, z) or v.libre(x - dx, y + 1, z - dz) or any(k in v.nom_de(x - dx, y + 1, z - dz) for k in _FENETRES)):
        return False
    return not any(k in v.nom_de(x + a, y + b, z + c) for a, c in VEC.values() for b in (0, 1) for k in _BLOQUE)


def _echanger(v, i, nouveaux, elargir):
    """Remplace le conteneur v.loot[i] par le premier meuble neuf qui tient. Rend vrai si c'est fait."""
    x, y, z, nom = v.loot[i]
    etat_ = v.nom_de(x, y, z)
    if not etat_.startswith("heraliz_loot:"):
        return False
    face = B.decouper(etat_)[1].get("facing", "south")
    vieux = _cases(nom, x, y, z, face)
    dx, dz = VEC[DROITE[face]]                                         # vers la gauche ou la droite de celui qui regarde : on essaie les deux
    for n in nouveaux:
        if n not in CONT:
            continue
        for k in ((0, 1, -1) if elargir else (0,)):
            c = _cases(n, x + k * dx, y, z + k * dz, face)
            plus = [q for q in c if q not in vieux]
            if not all(v.dedans(*q) and v.libre(*q) for q in plus):
                continue
            if any(q[1] > y and any(w in v.nom_de(q[0] - VEC[face][0], q[1], q[2] - VEC[face][1]) for w in _FENETRES) for q in plus):
                continue                                               # pas de meuble haut devant une fenêtre
            sol = [q for q in plus if q[1] == y]
            if sol and (not elargir or not all(_adosse(v, *q, face, True) for q in sol)):
                continue
            for q in vieux:
                v.pose(*q, "air")
            v.loot.pop(i)
            if v.conteneur(x + k * dx, y, z + k * dz, n, face):
                v.loot.insert(i, v.loot.pop())
                return True
            v.avis.pop()
            v.conteneur(x, y, z, nom, face)
            v.loot.insert(i, v.loot.pop())
    return False


def _niveau_decor(decor, niveau):
    """Le conteneur jumeau d'un décor, au niveau le plus proche de celui du bâtiment."""
    l = _PAR_DECOR.get(decor)
    if not l:
        return None
    for prefixe in ("nourriture", "soins", "t", "munitions"):
        q = sorted((abs(int(p[-1]) - niveau) + .1 * (int(p[-1]) > niveau), p) for p in l if p[:-1] == prefixe)
        if q:
            return l[q[0][1]]
    return None


def _alleger(v, alea, maxi):
    """Trop de butin : on retire les plus petits conteneurs (jamais ceux d'une salle à carte ni les meilleurs)."""
    salle = (v.notes.get("salle") or {}).get("boite")
    dedans = lambda x, y, z: salle and salle[0] <= x <= salle[3] and salle[1] <= y <= salle[4] and salle[2] <= z <= salle[5]  # noqa: E731
    l = [(int(n.split("_")[0][-1]) + .9 * alea.random(), n, x, y, z) for x, y, z, n in v.loot if n[0] == "t" and int(n[1]) < 5 and n not in _FOUILLE and not n.startswith("vehicules") and not dedans(x, y, z)]
    for _, n, x, y, z in sorted(l)[:max(0, len(v.loot) - maxi)]:
        for q in _cases(n, x, y, z, B.decouper(v.nom_de(x, y, z))[1].get("facing", "south")):
            v.pose(*q, "air")
        v.loot.remove((x, y, z, n))


def _retourner(v):
    """Un petit conteneur qui regarde un mur se tourne vers la pièce."""
    plein = lambda x, y, z: v.lire(x, y, z) > 1 and B.famille(v.lire(x, y, z))[1]  # noqa: E731
    for i, (x, y, z, nom) in enumerate(list(v.loot)):
        e = v.nom_de(x, y, z)
        if not e.startswith("heraliz_loot:") or nom.startswith("vehicules"):
            continue
        f = B.decouper(e)[1].get("facing", "south")
        c = _cases(nom, x, y, z, f)
        if any(q[0] != x or q[2] != z for q in c) or not plein(x + VEC[f][0], y, z + VEC[f][1]):
            continue
        for g in (OPP[f], DROITE[f], GAUCHE[f]):
            if v.libre(x + VEC[g][0], y, z + VEC[g][1]):
                for q in c:
                    v.pose(*q, "air")
                v.loot.pop(i)
                v.conteneur(x, y, z, nom, g)
                v.loot.insert(i, v.loot.pop())
                break


def renouveler(v, alea, niveau=2, mini=0, part=.5, maxi=None):
    """La moitié du butin dans les meubles neufs ; au moins `mini` conteneurs, au plus `maxi`. À appeler quand tout le bâtiment est posé."""
    if maxi and len(v.loot) > maxi:
        _alleger(v, alea, maxi)
    _retourner(v)
    garde, loot = v.a.copy(), list(v.loot)
    for elargir in (True, False):
        ordre = [i for i, (_, _, _, n) in enumerate(v.loot) if n in ECHANGES]
        alea.shuffle(ordre)
        neufs = sum(n in _FOUILLE for *_, n in v.loot)
        large = 0
        for i in ordre:
            if neufs >= part * len(v.loot):
                break
            l = list(ECHANGES[v.loot[i][3]])
            if len(l) > 1 and alea.random() < .4:
                l = l[1:] + l[:1]
            n0 = len(_cases(v.loot[i][3], 0, 0, 0, "south"))
            if _echanger(v, i, l, elargir):
                neufs += 1
                large += len(_cases(v.loot[i][3], 0, 0, 0, "south")) > n0
        if not elargir or not large or not v.controler(False):
            break
        v.a[:] = garde                                                 # un passage bouché : on recommence sans rien élargir
        v.loot[:] = loot
    if len(v.loot) < mini:                                             # bâtiment pauvre : on fouille aussi les meubles de décor
        l = []
        for u in np.unique(v.a):
            n = B.NOMS[int(u)]
            if n.startswith("heraliz_decors:"):
                d, p = B.decouper(n)
                d = d.split(":")[1]
                c = _niveau_decor(d, niveau) if p.get("case", "0") == "0" else None
                if c and c in CONT:
                    l += [(int(x), int(y) - v.cave, int(z), c, p.get("facing", "south")) for y, z, x in np.argwhere(v.a == u)]
        l.sort()
        alea.shuffle(l)
        pris = {}
        for x, y, z, c, f in l:
            x, y, z = int(x), int(y), int(z)
            if len(v.loot) >= mini:
                break
            if pris.get(c, 0) >= max(2, mini // 5):
                continue
            q = _cases(c, x, y, z, f)
            if len(q) != len({v.nom_de(*k) for k in q}) or any(B.decouper(v.nom_de(*k))[0] != B.decouper(v.nom_de(x, y, z))[0] for k in q):
                continue
            for k in q:
                v.pose(*k, "air")
            v.conteneur(x, y, z, c, f)
            pris[c] = pris.get(c, 0) + 1


def batiment(nom, genre, taille, niveau=1, mini=0, part=.5, maxi=None, **k):
    """Comme registre.batiment, puis les meubles à fouiller."""
    import registre

    def poser_(f):
        @functools.wraps(f)
        def g(v, alea, o):
            f(v, alea, o)
            renouveler(v, alea, niveau, mini, part, maxi)
        return registre.batiment(nom, genre, taille, niveau=niveau, **k)(g)
    return poser_
