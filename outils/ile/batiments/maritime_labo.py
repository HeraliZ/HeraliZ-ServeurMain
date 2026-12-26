"""Le labo sous-marin (y = 0 : plancher des modules, à poser à y 28 ; fond de sable vers y -5, dernier bloc d'eau à y 34).

Un dôme de verre au centre, des modules sur pieds autour, reliés par des tubes vitrés : labo au nord, bassin du sous-marin à l'est, quartier de vie au sud, contrôle et
serveurs à l'ouest. Au nord-ouest la chambre forte (salle à carte bleue) ; au sud-ouest un module à demi noyé, sans lumière ; au nord-est un dôme crevé où l'on n'entre qu'à la nage.
Histoire : le dôme nord-est a cédé, les portes étanches se sont fermées, l'eau a gagné la salle des machines ; les derniers ont vécu dans le quartier de vie, puis plus rien.
On descend par l'escalier vitré du ponton, on entre à la nage par le bassin du sous-marin ou par le sas de remontée (porte à même la mer, au sud-est)."""
import math

import numpy as np

import blocs as B
from diagonales import cable, poutre, treillis
from registre import batiment
from _maritime import AIR, OPP, VEC, Repere, colimacon, mouiller, rond
from _maritime_meubles import eclairer, ranger
from _salles import porte_a_carte, salle

BLANC, GRIS, ROUGE, SOMBRE, JAUNE = "d:panneau_polaire_blanc", "d:panneau_polaire_gris", "d:panneau_polaire_rouge", "smooth_red_sandstone", "yellow_terracotta"
VERRE, HUBLOT, TOLE, CAILL, FER = "d:verriere", "d:hublot", "d:tole_larmee", "obsidian", "d:tole_larmee_mur"
MARCHE, DALLE = "d:tole_larmee_escalier", "d:tole_larmee_dalle"
PORTE = "d:porte_arctique"
EAU, FOND, PONTON = 34, -5, 35
HX, HZ = 52, 50                                                         # axe du dôme central et du puits d'accès


class Corps:
    """Assemblage étanche de volumes : chaque corps a un plein S et un creux I (S sans sa peau). Le creux total est l'union des creux ; la peau, ce qui reste des pleins.
    Aucune case creuse ne touche jamais l'eau : elle est toujours entourée de peau ou d'un autre creux."""

    def __init__(self, v):
        self.v = v
        self.forme = v.a.shape
        self.creux = np.zeros(self.forme, bool)
        self.corps = []

    def ajouter(self, dedans, matiere, bornes, y_min=0):
        """dedans(x, y, z) : tableau de booléens (grilles numpy) ; matiere(x, y, z) -> bloc de la peau."""
        v = self.v
        x0, y0, z0, x1, y1, z1 = bornes
        Y, Z, X = np.mgrid[y0:y1 + 1, z0:z1 + 1, x0:x1 + 1]
        S = np.zeros(self.forme, bool)
        S[y0 + v.cave:y1 + v.cave + 1, z0:z1 + 1, x0:x1 + 1] = dedans(X, Y, Z) & (Y >= y_min)
        I = S.copy()
        for ax in range(3):
            for s in (1, -1):
                I &= np.roll(S, s, ax)
        self.corps.append((S, I, matiere))
        self.creux |= I
        return S, I

    def poser(self):
        v = self.v
        pris = np.zeros(self.forme, bool)
        for S, I, mat in self.corps:
            for y, z, x in np.argwhere(S & ~self.creux & ~pris):
                v.pose(int(x), int(y) - v.cave, int(z), mat(int(x), int(y) - v.cave, int(z)))
            pris |= S
        v.a[self.creux] = 1


def dome(C, cx, cz, r, haut, mat, y0=0, bas=0):
    """Coupole : rayon r au sol, hauteur haut ; un tambour vertical de `bas` blocs."""
    return C.ajouter(lambda x, y, z: ((x - cx) ** 2 + (z - cz) ** 2) / r ** 2 + (np.maximum(0, y - y0 - bas) / (haut - bas)) ** 2 <= 1.0, mat,
                     (int(cx - r) - 1, y0, int(cz - r) - 1, int(cx + r) + 1, y0 + haut + 1, int(cz + r) + 1), y0)


def tube(C, axe, a0, a1, c, mat, y0=0, r=2.6):
    """Tube vitré de section arrondie : 3 de large et 3 de haut dedans."""
    def f(x, y, z):
        q = (z if axe == "x" else x) - c
        return (np.abs(q) <= 2) & (y - y0 <= 4) & (np.abs(q) + np.maximum(0, y - y0 - 2) * 0.99 <= 3.0)
    b = (a0, y0, c - 3, a1, y0 + 5, c + 3) if axe == "x" else (c - 3, y0, a0, c + 3, y0 + 5, a1)
    return C.ajouter(f, mat, b, y0)


def voute(C, x0, z0, x1, z1, mur, haut, mat, axe="x", y0=0):
    """Module rectangulaire à toit cintré : murs droits de `mur` blocs, puis berceau jusqu'à `haut`."""
    cz, r = ((z0 + z1) / 2, (z1 - z0 + 1) / 2) if axe == "x" else ((x0 + x1) / 2, (x1 - x0 + 1) / 2)
    def f(x, y, z):
        q = np.abs((z if axe == "x" else x) - cz) / r
        return (x >= x0) & (x <= x1) & (z >= z0) & (z <= z1) & (np.maximum(0, y - y0 - mur) / (haut - mur) <= np.sqrt(np.maximum(0, 1 - np.minimum(q, 1) ** 2.4)) + 0.02)
    return C.ajouter(f, mat, (x0, y0, z0, x1, y0 + haut + 1, z1), y0)


def pieds(v, cases, y=-1):
    """Pieds d'acier jusqu'au sable, semelles jaunes."""
    for k, (x, z) in enumerate(cases):
        v.boite(x, FOND - 2, z, x, y, z, SOMBRE)
        if k % 2 == 0:
            v.pose(x, -3, z, "sea_lantern")                                # feu de pied : éclaire le sable et le dessous des modules
        for a, b in VEC.values():
            if v.dedans(x + a, FOND + 1, z + b) and v.lire(x + a, FOND + 1, z + b) == 0:
                v.pose(x + a, FOND + 1, z + b, JAUNE)


def cloison_etanche(v, x, z, axe, ouverte=False, bloc=GRIS, y=0):
    """Cloison au bout d'un tube (3 x 3) avec sa porte ronde au milieu ; axe : sens du passage."""
    for k in (-1, 0, 1):
        q = (x, z + k) if axe == "x" else (x + k, z)
        v.boite(q[0], y + 1, q[1], q[0], y + 3, q[1], bloc)
    v.porte(x, y + 1, z, PORTE, "east" if axe == "x" else "south", ouverte=ouverte)


# ------------------------------------------------------------------------------------------------ peaux
def peau_dome(cx, cz, haut, sol=TOLE, ns=8):
    def m(x, y, z):
        if y <= 0:
            return sol
        a = math.degrees(math.atan2(z - cz, x - cx)) % (360 / ns)
        d = math.hypot(x - cx, z - cz)
        cote = min(a, 360 / ns - a) * math.pi / 180 * d
        return GRIS if cote < 0.6 or y in (1, haut) or d < 1.6 else VERRE
    return m


def peau_tube(axe, pas=5, sol=CAILL, bris=()):
    def m(x, y, z):
        k = x if axe == "x" else z
        return sol if y <= 0 else GRIS if k % pas == 0 else VERRE
    return m


def peau_module(x0, z0, x1, z1, fen, sol=TOLE, mur=BLANC, bande=GRIS, axe="x", pas=6):
    """Tôle blanche nervurée ; fen(x, y, z) dit où sont les vitres et hublots (bloc) ou None."""
    def m(x, y, z):
        if y <= 0:
            return sol
        f = fen(x, y, z)
        if f:
            return f
        k = (x - x0) if axe == "x" else (z - z0)
        n = (x1 - x0) if axe == "x" else (z1 - z0)
        return bande if y == 1 or k in (0, n) or k % pas == 0 else mur
    return m


# ------------------------------------------------------------------------------------------------ assemblage
TUBES = [("z", 30, 42, 52), ("x", 60, 75, 50), ("z", 58, 73, 52), ("x", 28, 44, 50), ("z", 29, 42, 18), ("z", 58, 73, 18), ("x", 28, 40, 80), ("z", 62, 77, 84), ("x", 64, 80, 80), ("x", 88, 94, 80), ("x", 62, 71, 22), ("z", 28, 38, 90)]


def assembler(v):
    C = Corps(v)
    # labo : bandeau vitré au nord et aux pignons, verrière au faîte
    def f_labo(x, y, z):
        if z == 12 and 2 <= y <= 3 and (x - 40) % 6:
            return VERRE
        if x in (40, 64) and 2 <= y <= 4 and 15 <= z <= 19:
            return VERRE
        if y >= 7 and (x - 40) % 6 and x not in (40, 64):
            return VERRE
    voute(C, 40, 12, 64, 32, 4, 8, peau_module(40, 12, 64, 32, f_labo))
    def f_bassin(x, y, z):
        if y >= 9 and (x - 72) % 6 and x not in (72, 104):
            return VERRE
        if x == 104 and 3 <= y <= 9 and 42 <= z <= 58:
            return VERRE if (z - 50) % 4 else GRIS
        if z in (36, 64) and 3 <= y <= 4 and (x - 72) % 6 in (2, 3, 4):
            return VERRE
    voute(C, 72, 36, 104, 64, 5, 12, peau_module(72, 36, 104, 64, f_bassin))
    def f_vie(x, y, z):
        if z in (70, 90) and y in (2, 7) and (x - 38) % 6 == 3:
            return HUBLOT
        if x in (38, 66) and y in (2, 7) and z in (74, 86):
            return HUBLOT
    voute(C, 38, 70, 66, 90, 8, 11, peau_module(38, 70, 66, 90, f_vie))
    def f_ctrl(x, y, z):
        if x == 6 and 2 <= y <= 6 and 42 <= z <= 58:
            return VERRE if (z - 50) % 4 else GRIS
        if z in (40, 60) and 2 <= y <= 3 and 8 <= x <= 15:
            return VERRE if (x - 8) % 4 != 3 else GRIS
    voute(C, 6, 40, 30, 60, 4, 8, peau_module(6, 40, 30, 60, f_ctrl, axe="z"), "z")
    N = "netherite_block"
    C.ajouter(lambda x, y, z: (x >= 8) & (x <= 28) & (z >= 14) & (z <= 30) & (y <= 5), lambda x, y, z: "d:sol_technique" if y <= 0 and 8 < x < 28 and 14 < z < 30 else N, (8, 0, 14, 28, 5, 30))
    # module noyé : son plancher est cinq blocs plus bas
    voute(C, 6, 70, 30, 90, 9, 12, peau_module(6, 70, 30, 90, lambda x, y, z: HUBLOT if z == 90 and y == 2 and x in (12, 18, 24) else None, sol=GRIS, mur="d:tole_blanche", bande=SOMBRE), "x", -6)
    dome(C, HX, HZ, 10.5, 11, peau_dome(HX, HZ, 11, "d:sol_technique"), bas=1)
    dome(C, 84, 80, 6.5, 7, peau_dome(84, 80, 7, TOLE, 6), bas=1)
    for axe, a0, a1, c in TUBES:
        tube(C, axe, a0, a1, c, peau_tube(axe))
    # puits d'accès, du dôme central au ponton, et l'abri du ponton
    C.ajouter(lambda x, y, z: ((x - HX) ** 2 + (z - HZ) ** 2 <= 4.45 ** 2), lambda x, y, z: GRIS if y % 6 == 0 or x == HX or z == HZ else VERRE, (HX - 5, 8, HZ - 5, HX + 5, PONTON + 2, HZ + 5))
    C.ajouter(lambda x, y, z: (np.abs(x - HX) <= 7) & (np.abs(z - HZ) <= 6) & (y >= PONTON) & (y <= PONTON + 5), lambda x, y, z: CAILL if y <= PONTON else "d:tole_grise" if y >= PONTON + 5 else GRIS if y == PONTON + 1 or abs(x - HX) == 7 and abs(z - HZ) == 6 else BLANC,
              (HX - 7, PONTON, HZ - 6, HX + 7, PONTON + 5, HZ + 6), PONTON)
    C.poser()
    return C


def noyes(v, C):
    """Dôme crevé et ses deux tubes : des peaux seulement, l'eau est dedans."""
    cx, cz, r, h = 90, 18, 9.5, 10
    m = peau_dome(cx, cz, h, CAILL)
    S = {}
    for y in range(0, h + 1):
        for x in range(cx - 11, cx + 12):
            for z in range(cz - 11, cz + 12):
                S[x, y, z] = ((x - cx) ** 2 + (z - cz) ** 2) / r ** 2 + (max(0, y - 1) / (h - 1)) ** 2 <= 1.0
    def peau(d, x, y, z):
        return d.get((x, y, z)) and not all(d.get((x + a, y + b, z + c)) for a, b, c in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)))
    for (x, y, z) in S:
        if peau(S, x, y, z) and v.dedans(x, y, z):
            a = math.degrees(math.atan2(z - cz, x - cx)) % 360
            k = math.sin(a / 23.0) + 0.7 * math.sin(a / 11.0 + y * 0.9)
            e = m(x, y, z)
            if y > 0 and e == VERRE and (200 < a < 330 and y > 2 + k or y > 6 + 2 * k):
                continue                                                 # panneaux arrachés, les arceaux restent
            if y > 7 and 230 < a < 300:
                continue
            v.pose(x, y, z, e)
    for axe, a0, a1, c in (("x", 71, 83, 22), ("z", 25, 28, 90)):
        t = peau_tube(axe)
        for a in range(a0, a1 + 1):
            for q in range(-3, 4):
                for y in range(0, 6):
                    if abs(q) <= 2 and y <= 4 and abs(q) + max(0, y - 2) * 0.99 <= 3.0:
                        p = (a, y, c + q) if axe == "x" else (c + q, y, a)
                        bord = y == 0 or abs(q) == 2 or y == 4 or abs(q) == 1 and y == 4
                        if bord and v.lire(*p) == 0 and not (S.get(p) and not peau(S, *p)):
                            e = t(*p)
                            if e == VERRE and (a + 2 * q + y) % 7 in (1, 2):
                                continue
                            v.pose(*p, e)


def puits(v):
    """Escalier en colimaçon dans le tube de verre, du dôme central à l'abri du ponton."""
    F = PONTON
    for y in range(1, F + 1):
        for x, z in rond(HX, HZ, 1.0):
            v.pose(x, y, z, GRIS)
    ring = rond(HX, HZ, 4.45) - rond(HX, HZ, 3.45)
    for y in range(1, 12):                                                  # le tube descend jusqu'au sol du dôme ; ouvert au sud
        for x, z in ring:
            if v.lire(x, y, z) == 1:
                v.pose(x, y, z, AIR if z > HZ and abs(x - HX) <= 1 and y <= 3 else GRIS if y in (4, 10) or x == HX or z == HZ else VERRE)
    pas, depart = 8.5, 100.0
    H = colimacon(v, HX, HZ, 1, F + 1, pas, 1.2, 3.45, DALLE, TOLE, depart)
    ouvert = {k for k, l in H.items() if F + 1 - 2.7 < max(l) < F + 0.4}
    for x, z in rond(HX, HZ, 3.45):
        if (x, z) not in ouvert and not (max(H.get((x, z), [0])) > F + 0.4) and v.lire(x, F, z) == 1:
            v.pose(x, F, z, CAILL)
    for k in ouvert:
        for f, (a, b) in VEC.items():
            q = (k[0] + a, k[1] + b)
            if q not in ouvert and max(H.get(q, [0])) < F and v.libre(q[0], F + 1, q[1]):
                v.pose(q[0], F + 1, q[1], "d:garde_corps[%s=true]" % OPP[f])
    for y in range(8, F, 6):
        v.pose(HX + 1, y, HZ + 1, "d:lampe_urgence") if v.libre(HX + 1, y, HZ + 1) else None


def ponton(v):
    """Ponton flottant : abri, grue, mât, échelles, flotteurs."""
    F = PONTON
    x0, x1, z0, z1 = HX - 13, HX + 13, HZ - 10, HZ + 10
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if v.lire(x, F, z) == 0:
                v.pose(x, F, z, TOLE if x in (x0, x1) or z in (z0, z1) else CAILL)
    for z in (z0 + 2, z1 - 2):                                              # flotteurs
        for x in range(x0, x1 + 1):
            for y, b in rond(F - 2, z, 1.5 if x0 < x < x1 else 1.0):
                if v.lire(x, y, b) == 0:
                    v.pose(x, y, b, JAUNE)
    R = Repere(v, 0, 0, 0)
    R.tour(x0, z0, x1, z1, F + 1, {(HX + 9, z1), (HX + 10, z1), (HX - 9, z0), (HX - 10, z0)})
    for x, z, f in ((HX + 9, z1 + 1, "south"), (HX + 10, z1 + 1, "south"), (HX - 9, z0 - 1, "north"), (HX - 10, z0 - 1, "north")):
        for y in range(F - 3, F + 1):
            v.pose(x, y, z, "d:echelle_jaune[facing=%s]" % f)
        a, b = VEC[OPP[f]]
        for y in range(F - 3, F):
            v.pose(x + a, y, z + b, JAUNE)
    for x in (x0 + 3, x0 + 7, x1 - 7, x1 - 3):
        v.pose(x, F - 1, z1 + 1, "d:pneu[axis=z]"); v.pose(x, F, z1 + 1, "d:pneu[axis=z]")
    # abri : portes, fenêtres, auvent
    v.porte_double(HX, F + 1, HZ + 6, "d:porte_atelier", "south", ouverte=True); v.porte(HX - 7, F + 1, HZ, "d:porte_atelier", "west")
    for x in (HX - 5, HX + 3):
        v.boite(x, F + 2, HZ + 6, x + 2, F + 3, HZ + 6, VERRE); v.boite(x, F + 2, HZ - 6, x + 2, F + 3, HZ - 6, VERRE)
    v.boite(HX + 7, F + 2, HZ - 3, HX + 7, F + 3, HZ + 3, VERRE)
    v.boite(HX - 7, F + 5, HZ - 6, HX + 7, F + 5, HZ + 6, "d:tole_grise")
    # grue de service, mât et feu
    gx, gz = HX + 11, HZ - 5
    v.boite(gx, F + 1, gz, gx, F + 8, gz, JAUNE)
    treillis(v, gx - 8, F + 9, gz, "east", "plate", 9, "acier", True); cable(v, gx - 6, F + 10, gz, "east", "1x2", 6)
    v.boite(gx, F + 10, gz, gx, F + 13, gz, JAUNE)
    v.pose(gx - 8, F + 8, gz, "chain"); v.pose(gx - 8, F + 7, gz, "chain"); v.pose(gx - 8, F + 6, gz, "d:crochet_grue")
    v.boite(gx + 1, F + 9, gz, gx + 1, F + 9, gz, SOMBRE)
    treillis(v, HX - 5, F + 6, HZ - 4, "east", "droite", 7, "rouille")
    v.pose(HX - 5, F + 13, HZ - 4, "d:lampe_mineur[facing=south,pose=sol]"); v.pose(HX - 4, F + 10, HZ - 4, "d:antenne_parabolique[facing=east]")


# ------------------------------------------------------------------------------------------------ dedans
def lampes(v, l, bloc="d:lampe_urgence"):
    for x, y, z in l:
        if v.libre(x, y, z):
            v.pose(x, y, z, bloc)


def hub(v):
    """Dôme central : le puits au milieu, quatre portes étanches, l'accueil et ce qu'il reste de l'évacuation."""
    M, K = v.meuble, v.conteneur
    for x, z in rond(HX, HZ, 9.4) - rond(HX, HZ, 4.45):
        d = math.hypot(x - HX, z - HZ)
        if 6.4 <= d < 7.4:
            v.pose(x, 0, z, "d:beton_peint_bleu")
    cloison_etanche(v, 63, HZ, "x", True); cloison_etanche(v, 41, HZ, "x", True); cloison_etanche(v, HX, 39, "z", True); cloison_etanche(v, HX, 61, "z", True)
    for x, z, f in ((57, 44, "south"), (58, 44, "south"), (59, 45, "west")):
        M(x, 1, z, "comptoir_accueil", f) if (x, z) != (58, 44) else K(x, 1, z, "t3_comptoir_accueil", f)
    M(58, 1, 43, "chaise_bureau", "south"); M(46, 1, 43, "siege_gare", "south"); M(46, 1, 57, "siege_gare", "north"); M(59, 1, 56, "plante_morte", "west"); M(44, 1, 45, "plante_renversee", "east")
    M(48, 1, 58, "papiers_au_sol", "south"); K(58, 1, 56, "t4_caisse_radio", "west"); M(57, 1, 57, "caisse_materiel_polaire", "north"); M(46, 1, 55, "fauteuil_renverse", "south")
    M(44, 1, 54, "table_metal", "east"); M(44, 2, 54, "radio_militaire", "east"); M(46, 1, 45, "poubelle_bureau", "south"); M(57, 1, 46, "papiers_au_sol", "south")
    lampes(v, [(46, 6, 44), (58, 6, 56), (46, 6, 56), (58, 6, 44)])


def labo(v):
    """Labo : sas de décontamination, paillasses à l'ouest, cuves de spécimens à l'est, porte condamnée vers le dôme crevé."""
    M, K = v.meuble, v.conteneur
    v.boite(41, 0, 13, 63, 0, 31, "d:carrelage_blanc"); v.boite(54, 0, 13, 63, 0, 26, "d:sol_technique")
    # sas vitré
    v.murs(48, 1, 27, 56, 3, 31, VERRE); v.boite(48, 1, 32, 56, 3, 32, BLANC); v.boite(51, 1, 31, 53, 3, 32, AIR); v.boite(48, 4, 27, 56, 4, 31, DALLE + "[type=top]"); v.boite(49, 1, 28, 55, 3, 30, AIR)
    v.porte(52, 1, 27, PORTE, "north", ouverte=True); v.boite(51, 1, 31, 53, 3, 31, AIR)
    M(49, 1, 28, "douche", "south"); M(55, 1, 28, "douche", "south"); M(49, 1, 30, "combinaison_nrbc", "east"); M(55, 1, 30, "combinaison_nrbc", "west")
    # cloison vitrée entre paillasses et cuves
    v.boite(54, 1, 13, 54, 4, 26, GRIS); v.boite(54, 2, 14, 54, 3, 25, VERRE); v.boite(54, 1, 19, 54, 3, 20, AIR); v.boite(54, 4, 13, 54, 4, 26, "d:panneau_polaire_gris_dalle[type=top]")
    for z in (16, 19, 22):                                                  # trois rangées de paillasses
        for k, x in enumerate((44, 46, 48)):
            n = {(46, 19): "t5_paillasse_labo", (48, 22): "t6_paillasse_labo_cassee"}.get((x, z), "paillasse_labo" if (x + z) % 5 else "paillasse_labo_cassee")
            (K if n[0] == "t" and n[1].isdigit() else M)(x, 1, z, n, "south")
        M(45, 1, z + 1, "tabouret_bar", "north") if z != 19 else M(46, 1, z + 1, "chaise_bureau_renversee", "north")
    for x, z in ((45, 16), (48, 19)):
        v.pose(x, 2, z, "d:microscope_labo[facing=south]") if v.libre(x, 2, z) else None
    ranger(v, (41, 1, 13, 46, 31), ["t5_etagere_labo", "etagere_labo_penchee", "etagere_labo", "soins4_armoire_pharmacie", "t4_classeur_ouvert", "t6_frigo_labo"]); ranger(v, (42, 1, 24, 48, 30), ["t5_etagere_labo_tombee"], milieu=True)
    M(50, 1, 24, "papiers_au_sol", "south"); M(51, 1, 18, "chariot_repas", "south"); M(53, 2, 17, "tableau_blanc", "west"); M(51, 1, 14, "bureau_travail", "south"); M(51, 1, 13, "chaise_bureau", "south") if v.libre(51, 1, 13) else None
    ranger(v, (41, 1, 13, 53, 26), ["etagere_labo", "refrigerateur", "poubelle_bureau", "photocopieur"]); ranger(v, (55, 1, 13, 63, 26), ["moniteur_medical", "armoire_electrique", "etagere_labo"])
    for x, z, c in ((57, 14, "false"), (59, 14, "false"), (61, 14, "true"), (57, 25, "false"), (59, 25, "true"), (61, 25, "false")):   # cuves
        v.pose(x, 1, z, "d:cuve_specimen[cassee=%s,facing=%s]" % (c, "south" if z == 14 else "north"))
    v.pose(61, 1, 16, "d:flaque_toxique"); v.pose(59, 1, 23, "d:flaque_toxique")
    M(58, 1, 19, "pupitre_commande", "south"); M(60, 1, 19, "ecran_controle", "south") if v.libre(60, 1, 19) else None; K(58, 1, 21, "t6_capsule_echantillons", "north"); M(63, 1, 27, "armoire_electrique_ouverte", "west")
    # vers le dôme crevé : porte étanche fermée, au bout l'eau
    cloison_etanche(v, 66, 22, "x"); v.porte(71, 1, 22, PORTE, "east"); v.pose(65, 3, 22, "d:lampe_urgence") if v.libre(65, 3, 22) else None; M(63, 2, 20, "panneau_danger", "west") if v.libre(63, 2, 20) else None
    v.pose(68, 1, 23, "d:jonchee[taille=petit]"); v.pose(69, 1, 21, "d:jonchee[taille=petit]")          # jamais « eau_decor » au sol : un cube d'eau, un joueur à terre s'y noie (24/12)
    lampes(v, [(44, 6, 18), (44, 6, 26), (59, 6, 17), (59, 6, 24)], "d:neon_plafonnier"); lampes(v, [(51, 6, 22), (68, 3, 22), (52, 3, 29)])


def bassin(v):
    """Bassin du sous-marin : la mer affleure dans le plancher ; le sous-marin est resté à quai, sous le pont roulant."""
    M, K = v.meuble, v.conteneur
    v.boite(73, 0, 37, 103, 0, 63, TOLE); v.boite(78, 0, 45, 98, 0, 55, "magenta_concrete"); v.boite(79, 0, 46, 97, 0, 54, "water")
    # sous-marin de poche : cigare de treize blocs, kiosque, hublots ; on y entre par le kiosque
    x0, x1, zc = 82, 94, 50
    for x in range(x0, x1 + 1):
        k = min(x - x0, x1 - x)
        r = 1.0 if k == 0 else 2.0 if k == 1 else 2.45
        for y, z in rond(0, zc, r):
            creux = k >= 2 and (y, z) in rond(0, zc, 1.45)
            v.pose(x, y, z, AIR if creux else HUBLOT if y == 0 and abs(z - zc) == 2 and k in (3, 5) else JAUNE if y >= 0 else SOMBRE)
        if k >= 2:
            v.pose(x, -1, zc, TOLE); v.pose(x, -1, zc - 1, SOMBRE); v.pose(x, -1, zc + 1, SOMBRE)
    v.boite(81, 0, zc, 81, 0, zc, SOMBRE); v.boite(80, -1, zc - 1, 80, 1, zc - 1, SOMBRE); v.boite(80, -1, zc + 1, 80, 1, zc + 1, SOMBRE); v.pose(80, 0, zc, "d:tole_larmee_mur")
    v.boite(87, 3, zc - 1, 89, 3, zc + 1, JAUNE); v.boite(88, 2, zc, 88, 3, zc, AIR)
    for y in range(0, 4):
        v.pose(88, y, zc, "d:echelle_jaune[facing=east]")
    v.pose(87, 2, zc, JAUNE); v.pose(87, 1, zc, SOMBRE)
    v.pose(86, 3, zc, "d:tole_larmee_mur"); v.pose(86, 4, zc, "lightning_rod[facing=up]")
    M(92, 0, zc, "poste_commande_sous_marin", "west"); K(84, 0, zc, "t6_valise_diplomatique", "east"); [v.pose(x, 1, zc, "d:lampe_urgence") for x in (85, 90) if v.libre(x, 1, zc)]
    v.boite(87, 1, 53, 89, 1, 55, DALLE + "[type=top]"); v.boite(87, 1, 56, 89, 1, 56, DALLE)   # passerelle vers le kiosque
    # pont roulant
    poutre(v, 73, 8, 43, "east", "plate", 31, "acier", forcer=True); poutre(v, 73, 8, 57, "east", "plate", 31, "acier", forcer=True)
    for x in (91, 92):
        poutre(v, x, 9, 43, "south", "plate", 15, "jaune", forcer=True)
    v.boite(91, 7, 47, 91, 8, 47, "chain"); v.pose(91, 6, 47, "d:crochet_grue")
    # plongée au sud, atelier au nord
    for x, n, f in ((76, "rack_bouteilles_plongee", "north"), (77, "rack_bouteilles_plongee", "north"), (78, "scaphandre", "north"), (80, "rack_bouteilles_plongee", "north")):
        M(x, 1, 63, n, f)
    ranger(v, (74, 1, 57, 86, 63), ["t4_casier_militaire_ouvert", "casier_militaire", "t3_tenue_feu"]); M(82, 1, 60, "banc_eglise", "south"); M(79, 1, 60, "banc_eglise", "south")
    ranger(v, (74, 1, 37, 100, 43), ["t4_etabli_outils", "t3_etagere_atelier", "t4_etagere_atelier_penchee", "etabli_outils", "moteur_diesel", "pompe_industrielle", "pompe_industrielle"]); ranger(v, (76, 1, 38, 98, 43), ["t3_etagere_atelier_tombee"], milieu=True)
    ranger(v, (94, 1, 56, 103, 63), ["caisse_materiel_polaire", "t4_caisse_genie"]); M(101, 1, 50, "treuil_cable", "west"); M(101, 1, 47, "touret_cable", "west")
    M(76, 1, 47, "pupitre_commande", "west"); M(75, 1, 47, "chaise_bureau", "east"); M(99, 1, 60, "caisse_materiel_polaire", "north"); M(98, 1, 60, "caisse_materiel_polaire", "north"); M(98, 2, 60, "caisse_materiel_polaire", "north")
    M(86, 1, 60, "table_metal", "north"); M(87, 1, 60, "table_metal", "north"); M(87, 2, 60, "projecteur", "north", pose="sol"); M(90, 1, 61, "touret_cable", "north"); M(94, 1, 41, "tas_fer", taille="moyen"); M(76, 1, 54, "treuil_cable", "west")
    for x, y, z, e in ((100, 1, 40, "orange_wool"), (101, 1, 40, "iron_block"), (101, 2, 40, "orange_wool"), (100, 1, 41, "terracotta"), (102, 1, 59, "orange_wool")):
        v.pose(x, y, z, e) if v.libre(x, y, z) else None
    # vers le dôme crevé, au nord : condamné
    cloison_etanche(v, 90, 34, "z"); v.porte(90, 1, 28, PORTE, "north")
    lampes(v, [(80, 7, 43), (96, 7, 43), (80, 7, 57), (96, 7, 57)], "d:lampe_suspendue[taille=grand]"); lampes(v, [(90, 3, 31), (68, 3, 50)])


def vie(v):
    """Quartier de vie : infirmerie, cuisine et table en bas ; couchettes, douches et bureau du directeur à l'étage."""
    M, K, R = v.meuble, v.conteneur, Repere(v, 0, 0, 0)
    C = "d:enduit_gris"
    v.boite(39, 0, 71, 65, 0, 89, "d:linoleum_gris"); v.boite(39, 5, 71, 65, 5, 89, "d:moquette_grise"); v.boite(39, 4, 71, 65, 4, 89, "d:plafond_dalles")
    v.boite(39, 1, 78, 49, 3, 78, C); v.boite(39, 1, 82, 65, 3, 82, C); v.boite(49, 1, 71, 49, 3, 77, C); v.boite(60, 1, 71, 60, 3, 78, C); v.boite(61, 1, 78, 65, 3, 78, C)
    v.boite(39, 0, 71, 48, 0, 77, "d:linoleum_vert"); v.boite(39, 0, 83, 50, 0, 89, "d:carrelage_blanc"); v.boite(51, 0, 83, 65, 0, 89, "d:carrelage_damier"); v.boite(61, 0, 71, 65, 0, 77, "d:carrelage_blanc")
    v.porte(46, 1, 78, "d:porte_motel", "south", ouverte=True); v.boite(52, 1, 82, 54, 3, 82, AIR); v.porte(43, 1, 82, "d:porte_motel", "south"); v.porte(60, 1, 76, "d:porte_motel", "east"); v.boite(50, 1, 83, 50, 1, 86, "quartz_bricks")
    v.volee(58, 1, 72, "south", 5, MARCHE, 2)
    R.rambarde({(59, 6, z): "w" for z in range(73, 77)}); R.rambarde({(56, 6, z): "e" for z in range(73, 77)}); R.rambarde({(57, 6, 72): "s", (58, 6, 72): "s"})
    # en bas
    ranger(v, (39, 1, 71, 48, 77), ["soins4_etagere_medicale", "soins4_etagere_medicale_penchee", "lit_hopital", "lit_hopital", "moniteur_medical", "lavabo_colonne", "paravent_hopital"]); ranger(v, (40, 1, 72, 47, 76), ["soins3_chariot_soins_renverse"], milieu=True)
    for x, n in ((40, "cuisine_meuble_bas"), (41, "cuisine_evier"), (42, "cuisine_plaques"), (43, "cuisine_meuble_bas"), (44, "nourriture3_cuisine_meuble_bas")):
        (K if n[0] == "n" else M)(x, 1, 89, n, "north")
    K(46, 1, 89, "nourriture4_refrigerateur", "north"); K(39, 1, 85, "nourriture3_etagere_conserves_penchee", "east") if v.libre(39, 1, 85) and v.libre(39, 1, 84) else None; M(44, 1, 86, "table_metal", "south"); M(45, 1, 86, "table_metal", "south")
    for x in (53, 58):
        M(x, 1, 86, "table_cuisine", "south"); M(x + 2, 1, 86, "table_cuisine", "south") if x == 58 else None
        for dx in (0, 1):
            M(x + dx, 1, 87, "chaise_bois", "north"); M(x + dx, 1, 85, "chaise_bois" if x == 53 else "chaise_bois_renversee", "south") if (x + dx) % 3 else None
    M(62, 1, 84, "table_renversee", "south"); K(65, 1, 88, "t1_distributeur_snacks", "west"); M(56, 1, 83, "papiers_au_sol", "south"); M(63, 2, 89, "ecran_mural_casse", "north")
    M(61, 1, 71, "machine_a_laver", "south"); M(62, 1, 71, "machine_a_laver", "south"); M(64, 1, 71, "toilettes", "south"); M(65, 1, 73, "lavabo_colonne", "west"); M(65, 1, 75, "lavabo_colonne", "west")
    cloison_etanche(v, 36, 80, "x", True); cloison_etanche(v, 67, 80, "x", True)
    # étage : couloir au milieu, dortoirs au nord et au sud, douches, bureau du directeur
    v.boite(39, 6, 78, 55, 9, 78, C); v.boite(39, 6, 82, 65, 9, 82, C); v.boite(47, 6, 71, 47, 9, 77, C); v.boite(52, 6, 83, 52, 9, 89, C); v.boite(60, 6, 71, 60, 9, 77, C); v.boite(60, 6, 78, 65, 9, 78, C); v.boite(55, 6, 71, 55, 9, 78, C)
    v.boite(48, 5, 71, 54, 5, 77, "d:carrelage_blanc")
    for x, z, f, k in ((43, 78, "north", True), (51, 78, "north", False), (45, 82, "south", False), (57, 82, "south", True), (62, 78, "north", False)):
        v.porte(x, 6, z, "d:porte_motel", f, ouverte=k)
    for x in (40, 42, 44):
        R.couchette(x, 6, 72, "south")
    ranger(v, (39, 6, 71, 46, 77), ["casiers_ecole", "t3_casiers_ecole_ouverts", "chaise_bois_renversee"])
    for x in (40, 43, 46, 49):
        R.couchette(x, 6, 88, "north")
    ranger(v, (39, 6, 83, 51, 89), ["t3_armoire_chambre", "t2_table_chevet", "casiers_ecole", "bureau_chambre"]); M(47, 6, 84, "matelas_brule", "south") if v.libre(47, 6, 84) and v.libre(47, 6, 83) else None
    for x in (48, 50, 52):
        M(x, 6, 71, "douche", "south")
    M(54, 6, 73, "lavabo_colonne", "west"); M(54, 6, 75, "lavabo_colonne", "west"); M(48, 6, 77, "toilettes", "east")
    K(57, 6, 86, "t4_bureau_travail", "south"); M(57, 6, 85, "chaise_bureau", "south"); ranger(v, (53, 6, 83, 65, 89), ["t4_classeur_ouvert", "bibliotheque", "lit_simple", "fauteuil_use", "armoire_chambre"]); M(59, 6, 87, "papiers_au_sol", "south")
    ranger(v, (61, 6, 71, 65, 77), ["machine_a_laver", "portant_vetements", "t2_portant_vetements"])
    lampes(v, [(44, 3, 74), (53, 3, 75), (44, 3, 86), (58, 3, 86), (63, 3, 74), (45, 3, 80), (59, 3, 80)], "d:neon_plafonnier"); lampes(v, [(43, 9, 74), (45, 9, 85), (58, 9, 85), (50, 9, 80), (63, 9, 80), (52, 3, 67)])


def controle(v):
    """Contrôle : grande baie sur le fond marin ; serveurs au nord-est, archives au sud-est (pièce « signature »)."""
    M, K = v.meuble, v.conteneur
    C = "d:enduit_gris"
    v.boite(7, 0, 41, 29, 0, 59, "d:sol_technique"); v.boite(20, 1, 41, 20, 7, 59, "d:panneau_synoptique"); v.boite(21, 1, 48, 29, 6, 48, "d:mur_serveurs"); v.boite(21, 1, 52, 29, 6, 52, C)
    v.boite(20, 1, 49, 20, 3, 51, AIR); v.boite(20, 4, 48, 20, 4, 52, GRIS); v.porte(25, 1, 48, "d:porte_atelier", "north", ouverte=True); v.porte(23, 1, 52, "d:porte_motel", "south", ouverte=True)
    v.boite(21, 5, 41, 29, 5, 59, "d:plafond_dalles"); s = v.boite_vue(21, 6, 41, 29, 8, 59); s[s == 1] = B.ID(BLANC)   # au-dessus du faux plafond : plein (jamais une case vide sous la mer, ce serait de l'eau)
    for z in (43, 45, 48, 51, 54, 56):                                      # arc de pupitres devant la baie
        (K if z == 48 else M)(7 + (1 if z in (45, 54) else 2 if z in (48, 51) else 0), 1, z + 1, "t4_pupitre_commande" if z == 48 else "pupitre_commande" if z != 54 else "pupitre_commande_eteint", "east")
    for x, z, k in ((9, 43, ""), (11, 48, ""), (11, 52, "_renversee"), (9, 57, "")):
        M(x, 1, z, "chaise_bureau" + k, "west")
    M(14, 1, 50, "table_tactique", "south"); M(14, 1, 49, "chaise_bureau", "south"); M(19, 2, 44, "ecran_mural", "west"); M(19, 2, 56, "ecran_mural_casse", "west"); K(19, 1, 47, "t4_bureau_metal", "west") if v.libre(19, 1, 47) and v.libre(19, 1, 46) else None
    M(16, 1, 44, "bureau_metal", "south"); M(16, 1, 43, "chaise_bureau", "south"); M(16, 1, 56, "bureau_metal", "north"); M(15, 1, 57, "chaise_bureau_renversee", "north"); ranger(v, (7, 1, 41, 19, 59), ["fontaine_eau", "plante_morte", "poubelle_bureau", "baie_serveurs"])
    M(12, 1, 41, "console_radar", "south"); M(13, 1, 46, "papiers_au_sol", "south"); M(12, 1, 55, "cables_au_sol", "south")
    # serveurs : deux rangées, une baie au sol
    for x, n in ((21, "baie_serveurs"), (22, "t4_baie_serveurs_ouverte"), (23, "baie_serveurs"), (24, "baie_serveurs_eteinte"), (26, "baie_serveurs"), (27, "baie_serveurs"), (28, "t6_baie_serveurs_ouverte")):
        (K if n[0] == "t" else M)(x, 1, 41, n, "south")
    for x, n in ((22, "baie_serveurs"), (23, "baie_serveurs_eteinte"), (24, "baie_serveurs")):
        M(x, 1, 45, n, "north")
    K(28, 1, 45, "t5_baie_serveurs_tombee", "south"); M(26, 1, 44, "cables_au_sol", "south"); M(23, 1, 43, "cables_au_sol", "east")
    # archives
    for x, n in ((22, "t4_etagere_archives"), (24, "t4_etagere_archives_penchee"), (27, "etagere_archives"), (29, "etagere_archives_penchee")):
        (K if n[0] == "t" else M)(x, 1, 59, n, "north") if v.libre(x, 1, 59) else None
    M(25, 1, 56, "etagere_archives", "south"); K(27, 1, 56, "t4_etagere_archives_penchee", "south"); K(22, 1, 56, "t4_etagere_archives_tombee", "south"); M(24, 1, 57, "papiers_au_sol", "south") if v.libre(24, 1, 57) else None; M(29, 1, 54, "cartons_eventres", "west"); K(21, 1, 54, "t4_cartons_eventres", "east"); M(26, 1, 54, "papiers_au_sol", "south")
    cloison_etanche(v, 34, HZ, "x", True); cloison_etanche(v, 18, 36, "z", True); cloison_etanche(v, 18, 64, "z")
    lampes(v, [(25, 4, 43), (25, 4, 50), (25, 4, 57)], "d:neon_plafonnier"); lampes(v, [(13, 6, 45), (13, 6, 55), (18, 3, 38), (18, 3, 67)])


def chambre_forte(v):
    """Module blindé : poste de garde, porte étanche à carte bleue, réserve des prototypes."""
    M, K = v.meuble, v.conteneur
    N = "netherite_block"
    v.boite(9, 1, 25, 27, 4, 25, N); v.boite(9, 0, 25, 27, 0, 25, N)
    porte_a_carte(v, 18, 1, 25, "water_door", "south")
    M(12, 1, 28, "table_metal", "north"); M(13, 1, 28, "chaise_metal", "west"); K(10, 1, 26, "t4_casier_militaire", "south"); M(9, 1, 28, "ratelier_vide", "east"); M(23, 1, 27, "sacs_sable", "south"); M(24, 1, 27, "sacs_sable", "south"); M(22, 1, 27, "sacs_sable", "south"); K(26, 1, 28, "t4_gilets_pare_balles", "west")
    ranger(v, (9, 1, 15, 27, 24), ["t5_etagere_labo", "t6_etagere_labo_penchee", "t5_etagere_militaire", "t5_etagere_militaire_penchee", "t5_armoire_armes", "t6_terminal_biometrique", "munitions5_casier_militaire_ouvert"])
    for x, n in ((12, "etagere_labo"), (14, "etagere_labo_penchee"), (22, "etagere_militaire"), (24, "etagere_militaire")):      # rayonnages en travées, des caisses au milieu
        M(x, 1, 20, n, "south")
    M(20, 1, 16, "caisse_materiel_polaire", "south"); M(21, 1, 16, "caisse_materiel_polaire", "south"); M(20, 2, 16, "caisse_materiel_polaire", "south")
    ranger(v, (10, 1, 16, 26, 23), ["t5_etagere_militaire_tombee", "t6_table_tactique", "t6_caisse_prototype"], milieu=True); M(20, 1, 21, "papiers_au_sol", "south") if v.libre(20, 1, 21) else None
    lampes(v, [(13, 4, 19), (23, 4, 19), (18, 4, 27)])
    salle(v, "Chambre forte du labo", (9, 1, 15, 27, 4, 24))


def noye(v):
    """Module à demi noyé, sans lumière : passerelle rouillée au-dessus de l'eau noire, rayonnages au fond, une travée manque."""
    M, K, R = v.meuble, v.conteneur, Repere(v, 0, 0, 0)
    s = v.boite_vue(7, -5, 71, 29, -1, 89)
    s[s == 1] = B.ID("water")
    pl = [(x, z) for x in range(17, 20) for z in range(71, 82)] + [(x, z) for x in range(20, 30) for z in range(79, 82)] + [(x, z) for x in range(7, 17) for z in range(79, 82)] + [(x, z) for x in range(7, 11) for z in range(82, 90)]
    manque = {(24, 79), (25, 79), (24, 80), (25, 81), (24, 81), (25, 80), (13, 79), (13, 80), (12, 79)}
    for x, z in pl:
        if (x, z) not in manque:
            v.pose(x, 0, z, CAILL)
    v.pose(24, 0, 81, "spruce_slab[type=top]"); v.pose(25, 0, 81, "spruce_slab[type=top]")                  # planche posée par quelqu'un
    for x, z in ((17, 78), (19, 78), (17, 82), (22, 78), (27, 78), (15, 82), (10, 78), (7, 85)):
        v.boite(x, -5, z, x, -1, z, SOMBRE) if v.nom_de(x, 0, z) != "" else None
    cases = {p for p in pl if p not in manque}
    for x, z in cases:                                                      # garde-corps, un sur trois arraché
        q = [f for f, (a, b) in VEC.items() if (x + a, z + b) not in cases and v.nom_de(x + a, 1, z + b) in ("", "minecraft:air") and 7 <= x + a <= 29 and 71 <= z + b <= 89]
        if q and v.libre(x, 1, z) and (x * 7 + z * 5) % 3 and (x, z) not in ((23, 81), (26, 81), (8, 82), (14, 80)):
            v.pose(x, 1, z, "d:garde_corps[%s]" % ",".join("%s=true" % f for f in q))
    for i in range(5):                                                      # escalier noyé vers le fond
        v.pose(11 + i, -i, 87, MARCHE + "[facing=west]"); v.pose(11 + i, -i, 88, MARCHE + "[facing=west]")
    v.boite(11, 1, 87, 11, 2, 88, AIR)
    for x, z in ((21, 73), (23, 73), (27, 73), (21, 86), (24, 86)):         # rayonnages sous l'eau
        n = {(21, 86): "t5_etagere_labo", (27, 73): "t4_etagere_militaire_penchee"}.get((x, z), "etagere_garage" if x != 23 else "etagere_garage_penchee")
        (K if n[0] == "t" else M)(x, -5, z, n, "south", True)
    K(28, -5, 84, "t6_conteneur_securise", "west", True); M(25, -5, 80, "moteur_diesel", "south", True); M(14, -5, 75, "touret_cable", "south", True); K(8, 1, 88, "t5_caisse_optiques", "east")
    for x, z in ((18, 73), (28, 80), (9, 86), (18, 80)):                    # quatre lampes de secours, le reste dans le noir ; deux feux noyés éclairent l'eau par dessous
        y = 5
        while y > 2 and not v.libre(x, y, z):
            y -= 1
        while y < 5 and v.libre(x, y + 1, z):
            y += 1
        v.pose(x, y, z, "d:lampe_urgence")
    v.pose(25, -6, 75, "sea_lantern"); v.pose(23, -6, 85, "sea_lantern"); v.pose(13, -6, 76, "sea_lantern")
    cloison_etanche(v, 31, 80, "x")


def remontee(v):
    """Sas de remontée : bouteilles, casiers, vestibule, puis une porte qui donne à même la mer."""
    M, K = v.meuble, v.conteneur
    cloison_etanche(v, 90, 80, "x", True); v.porte(94, 1, 80, "d:porte_phare", "east"); cloison_etanche(v, 84, 68, "z", True)
    M(82, 1, 84, "rack_bouteilles_plongee", "north"); M(83, 1, 84, "rack_bouteilles_plongee", "north"); M(86, 1, 84, "scaphandre", "north"); K(85, 1, 84, "t4_casier_militaire_ouvert", "north"); K(81, 1, 76, "t3_bouee_sauvetage", "south"); M(87, 1, 77, "banc_eglise", "south") if v.libre(87, 1, 77) and v.libre(86, 1, 77) else None
    v.pose(92, 1, 79, "d:jonchee[taille=petit]"); lampes(v, [(84, 5, 80), (92, 3, 80), (72, 3, 80)])


def dome_creve(v):
    """Dans le dôme crevé, sous l'eau : ce que les plongeurs peuvent encore remonter."""
    M, K = v.meuble, v.conteneur
    K(94, 1, 14, "t6_caisse_labo", "west"); K(86, 1, 12, "t6_etagere_labo_tombee", "south"); K(95, 1, 20, "t5_kit_decontamination", "west"); M(84, 1, 18, "paillasse_labo_cassee", "east"); M(90, 1, 23, "etagere_labo_penchee", "north")
    for x, z in ((88, 15), (92, 21), (96, 17), (85, 21)):
        v.pose(x, 1, z, "d:gravats[taille=moyen]") if v.lire(x, 1, z) == 0 else None


@batiment("labo_sous_marin", "maritime", (110, 50, 98), niveau=4, zones=("labo",), cave=8, unique=True, variantes=1,
          note="labo sous-marin : dôme central et puits vitré jusqu'au ponton, labo, bassin du sous-marin, quartier de vie, contrôle, module noyé, dôme crevé ; salle à carte bleue")
def labo_sous_marin(v, alea, o):
    C = assembler(v)
    noyes(v, C)
    hub(v); labo(v); bassin(v); vie(v); controle(v); chambre_forte(v); noye(v); remontee(v); dome_creve(v)
    puits(v); ponton(v)
    v.conteneur(HX - 5, PONTON + 1, HZ - 3, "t3_malle_balisage", "south"); v.conteneur(HX + 5, PONTON + 1, HZ + 3, "t2_caisse_outils", "west"); v.meuble(HX + 3, PONTON + 1, HZ - 5, "table_metal", "south"); v.meuble(HX - 10, PONTON + 1, HZ + 6, "touret_cable", "east")
    # lumière : aucun jour à cette profondeur. Balisage au sol dans les tubes, le dôme et autour du bassin (les tubes se voient de loin), lampes au plafond dans chaque module
    for axe, a0, a1, c in TUBES:
        for a in range(a0 + 2, a1 - 1, 5):
            q = (a, 0, c) if axe == "x" else (c, 0, a)
            if v.nom_de(*q) == "minecraft:obsidian":
                v.pose(*q, "sea_lantern")
    for k in range(8):
        a = math.radians(22.5 + 45 * k)
        v.pose(HX + int(round(8 * math.cos(a))), 0, HZ + int(round(8 * math.sin(a))), "sea_lantern")
    for x in range(78, 99, 5):
        v.pose(x, 0, 45, "sea_lantern"); v.pose(x, 0, 55, "sea_lantern")
    for z in (50,):
        v.pose(78, 0, z, "sea_lantern"); v.pose(98, 0, z, "sea_lantern")
    pend, bas = "d:lampe_suspendue[taille=grand]", "d:lampe_suspendue[taille=petit]"          # plafonds hauts : la lampe descend au bout de sa chaîne
    pieces = [((42, 1, 40, 62, 9, 60), pend, 12, 0, 4), ((41, 1, 13, 63, 7, 31), pend, 16, 2, 3), ((73, 1, 37, 103, 11, 63), pend, 20, 2, 4), ((39, 1, 71, 65, 3, 89), "d:neon_plafonnier", 16, 2), ((39, 6, 71, 65, 10, 89), bas, 16, 2, 3),
              ((7, 1, 41, 19, 7, 59), pend, 10, 2, 3), ((21, 1, 41, 29, 4, 59), "d:neon_plafonnier", 9, 2), ((9, 1, 15, 27, 4, 24), "d:neon_plafonnier", 9, 2), ((9, 1, 26, 27, 4, 29), "d:neon_plafonnier", 4, 0), ((79, 1, 75, 93, 6, 85), "d:lampe_urgence", 8, 2, 3),
              ((48, 1, 46, 56, 38, 54), "d:lampe_urgence", 14, 0, 4), ((84, -1, 49, 92, 2, 51), "d:lampe_urgence", 4, 0), ((7, 0, 71, 29, 5, 89), "d:lampe_urgence", 14, 2, 3), ((46, 36, 45, 58, 39, 55), "d:lampe_urgence", 5, 2)]
    eclairer(v, pieces, seuil=7, mer=EAU)
    trous = C.creux & (v.a == 0)                                            # garde-fou : une case oubliée dans un module serait de l'eau de mer
    if trous.any():
        v.avis.append("%d cases vides dans les modules (de l'eau entrerait)" % int(trous.sum()))
    pieds(v, [(x, z) for x in (43, 52, 61) for z in (15, 29)] + [(x, z) for x in (75, 88, 101) for z in (39, 61)] + [(x, z) for x in (41, 52, 63) for z in (73, 87)] + [(x, z) for x in (9, 27) for z in (43, 57)]
          + [(x, z) for x in (11, 25) for z in (17, 27)] + [(HX + a, HZ + b) for a in (-6, 6) for b in (-6, 6)] + [(84 + a, 80 + b) for a in (-4, 4) for b in (-3, 3)] + [(90 + a, 18 + b) for a in (-6, 6) for b in (-5, 5)] + [(68, 22), (77, 22), (36, 50), (67, 50), (34, 80), (72, 80), (52, 65), (18, 35), (18, 65), (93, 80), (84, 70)])
    for x, y, z in ((40, 4, 12), (64, 4, 12), (72, 5, 36), (104, 5, 36), (72, 5, 64), (104, 5, 64), (38, 7, 70), (66, 7, 70), (38, 7, 90), (66, 7, 90), (6, 4, 40), (6, 4, 60), (6, 4, 90), (30, 4, 90), (6, 4, 70), (8, 4, 14), (28, 4, 14), (8, 4, 30),
                    (HX - 4, 14, HZ), (HX + 4, 20, HZ), (HX, 26, HZ - 4), (HX, 32, HZ + 4)):
        if v.lire(x, y, z) > 1:
            v.pose(x, y, z, "sea_lantern")                                 # feux de coque : on trouve le labo dans le noir
    v.entree(HX + 9, HZ + 10, "south", y=PONTON + 1)
    v.notes["sol"] = "eau"
    mouiller(v, EAU)
    v.notes["pose"] = {"y_monde": 28, "texte": "Sable vers y -5 du volume, dernier bloc d'eau à y 34. Les cases jamais posées restent de l'eau, y compris sous le bassin et dans le dôme crevé."}
