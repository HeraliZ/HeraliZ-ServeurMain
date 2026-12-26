"""Égouts de Bellerive : dalles de 16 x 16 qui s'assemblent toutes seules (droit, coude, té, croix, bassin, refuge, pompes, sortie), et le réseau de la ville tout monté.

Un plan est une liste de lignes ; une lettre par dalle : . rien ; x galerie ; B bassin d'orage ; R refuge de survivants ; P pompes ; E sortie (échelle et regard) ; D déversoir (grille au bout).
Deux dalles voisines se raccordent d'elles-mêmes. Galerie : cunette de 2 au milieu, trottoir de 2 de chaque côté, voûte à 4. Plancher à FOND : le dessus des voûtes reste sous les caves.
`v.notes["sol"] = "souterrain"` : l'assembleur ne touche pas au terrain ; `v.notes["regards"]` : pied des cheminées à prolonger jusqu'à la rue (villes/bunkers.py s'en charge)."""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import blocs as B  # noqa: E402
from registre import batiment  # noqa: E402
from volume import VEC, OPP, DROITE, GAUCHE, Volume  # noqa: E402,F401
from _bunker import Salle, objet, bruit, porte, garde, cellules, eclairer_noirs, clarte  # noqa: E402,F401

D = 16                                                                          # côté d'une dalle
FOND = -13                                                                      # plancher des trottoirs (on marche à FOND + 1)
MUR, MUR2, VOUTE = "stone_bricks", "mossy_stone_bricks", "gray_terracotta"
SOL, BORD, LIT = "smooth_stone", "d:beton_banche", "gravel"
GRILLE, LARME = "d:grille_toit", "d:tole_larmee"
COTES = (("n", 0, -1), ("s", 0, 1), ("o", -1, 0), ("e", 1, 0))
FACE = {"n": "north", "s": "south", "o": "west", "e": "east"}


def cunette(c):
    """La galerie occupe les cases 5 à 10 d'une dalle ; l'eau, les cases 7 et 8."""
    return 7 <= c <= 8


class Reseau:
    def __init__(s, v, plan, ox=0, oz=0, al=None):
        s.v, s.ox, s.oz, s.al = v, ox, oz, al or v.alea
        s.g = [list(l) for l in plan]
        s.H, s.W = len(s.g), max(map(len, s.g))
        s.n = bruit(s.al, (v.p, v.l), 5)
        s.bassins = 0

    def t(s, i, j):
        return s.g[j][i] if 0 <= j < s.H and 0 <= i < len(s.g[j]) else "."

    def ouvert(s, i, j):
        return [c for c, dx, dz in COTES if s.t(i + dx, j + dz) != "."]

    def creuser(s):
        """Tout l'air d'abord, puis les murs, le sol et l'eau autour."""
        v = s.v
        s.air = np.zeros((9, v.p, v.l), bool)                                    # hauteurs FOND+1 .. FOND+9
        s.eau = np.zeros((v.p, v.l), bool)
        for j in range(s.H):
            for i in range(s.W):
                c = s.t(i, j)
                if c == ".":
                    continue
                X, Z = s.ox + i * D, s.oz + j * D
                o = s.ouvert(i, j)
                for k in range(D):                                               # demi-galeries du centre vers chaque côté ouvert
                    for w in range(5, 11):
                        h = 4 if 6 <= w <= 9 else 3
                        for q, ok in (("n", k <= 10), ("s", k >= 5), ("o", k <= 10), ("e", k >= 5)):
                            if q in o and ok:
                                x, z = (X + w, Z + k) if q in "ns" else (X + k, Z + w)
                                s.air[:h, z, x] = True
                                if cunette(w) and (k <= 8 if q in "no" else k >= 7):
                                    s.eau[z, x] = True
                if c == "B":                                                     # bassin d'orage : 14 x 14, haut de 7, eau au centre
                    s.air[:7, Z + 1:Z + 15, X + 1:X + 15] = True
                    s.eau[Z + 4:Z + 12, X + 4:X + 12] = True
                elif c == "P":
                    s.air[:5, Z + 2:Z + 14, X + 2:X + 14] = True
                    s.eau[Z + 5:Z + 11, X + 5:X + 11] = True
        a = s.air
        for k in range(9):
            w = v.a[FOND + 1 + k + v.cave]
            w[a[k]] = 1

    def murer(s):
        """Un bloc de maçonnerie autour de l'air : murs de pierre moussus en bas, voûte de brique, trottoirs, lit de gravier sous l'eau."""
        from scipy import ndimage as nd
        v = s.v
        a = np.zeros((12, v.p, v.l), bool)
        a[2:11] = s.air                                                          # indice 0 : FOND - 1
        gros = nd.binary_dilation(a, structure=np.ones((3, 3, 3), bool))
        coque = gros & ~a
        for k in range(12):
            y = FOND - 1 + k
            w = v.a[y + v.cave]
            m = coque[k] & (w == 0)
            if y <= FOND:
                w[m] = B.ID(SOL if y == FOND else "stone")
            else:
                h = y - FOND
                w[m] = np.where((h <= 1) & (s.n > -0.2) | (s.n > 0.9), B.ID(MUR2), B.ID(MUR))[m] if h <= 3 else B.ID(VOUTE)
        # sol au ras des trottoirs, eau dans la cunette
        t = v.a[FOND + v.cave]
        b = v.a[FOND - 1 + v.cave]
        t[s.eau] = B.ID("water")
        b[s.eau] = B.ID(LIT)
        bord = nd.binary_dilation(s.eau, structure=np.ones((3, 3), bool)) & ~s.eau & s.air[0]
        t[bord] = B.ID(BORD)
        s.arcs()

    def arcs(s):
        """Arcs doubleaux aux joints des dalles et au milieu : deux pilastres et leur cintre, pour rythmer la galerie et offrir un couvert."""
        v = s.v
        for j in range(s.H):
            for i in range(s.W):
                if s.t(i, j) == ".":
                    continue
                X, Z = s.centre(i, j)
                for q, k in (("s", 15), ("e", 15), ("n", 3), ("o", 3)):
                    if q not in s.ouvert(i, j) or s.t(i, j) in "BP" and k == 3 or (i * 3 + j * 5 + k) % 4 == 1:
                        continue
                    for w in range(5, 11):
                        x, z = (X + w, Z + k) if q in "ns" else (X + k, Z + w)
                        for h in range(1, 5):
                            if (w in (5, 10) or h == 4) and v.lire(x, FOND + h, z) == 1:
                                v.pose(x, FOND + h, z, MUR if h < 4 or w in (5, 10) else VOUTE)

    def centre(s, i, j):
        return s.ox + i * D, s.oz + j * D

    # -------------------------------------------------------------- ce qu'il y a dedans
    def mettre(s, x, y, z, nom, face="south"):
        """Objet posé si toutes ses cases sont libres et portées."""
        v = s.v
        c = cellules(nom, face) if "[" not in nom and not nom.startswith(("c:", "u:")) else [(0, 0, 0)]
        if all(v.dedans(x + a, y + b, z + d) and v.libre(x + a, y + b, z + d) and (b > 0 or v.lire(x + a, y - 1, z + d) > 1 and "water" not in v.nom_de(x + a, y - 1, z + d)) for a, b, d in c):
            return objet(v, x, y, z, nom, face)
        return False

    def habiller(s):
        v, al = s.v, s.al
        k = 0
        for j in range(s.H):
            for i in range(s.W):
                c = s.t(i, j)
                if c == ".":
                    continue
                X, Z = s.centre(i, j)
                o = s.ouvert(i, j)
                k += 1
                {"x": s.galerie, "E": s.sortie, "B": s.bassin, "R": s.refuge, "P": s.pompes, "D": s.deversoir}[c](X, Z, o, k)

    def lampes(s, X, Z, o, k):
        """Une lampe grillagée au mur dans chaque branche, une sur trois éteinte."""
        v = s.v
        for q, x, z, f in (("n", 5, 2, "east"), ("s", 10, 13, "west"), ("o", 2, 10, "north"), ("e", 13, 5, "south"), ("n", 10, 5, "west"), ("s", 5, 10, "east"), ("o", 5, 5, "south"), ("e", 10, 10, "north")):
            if q in o:
                dx, dz = VEC[OPP[f]]
                if v.lire(X + x + dx, FOND + 3, Z + z + dz) > 1 and v.libre(X + x, FOND + 3, Z + z):
                    v.pose(X + x, FOND + 3, Z + z, "c:lampe_grillagee[facing=%s,lit=%s]" % (f, "false" if (k + x + z) % 5 == 0 else "true"))

    def ponts(s, X, Z, o, k):
        """Passerelle de caillebotis en travers de l'eau."""
        v = s.v
        for q, cases in (("n", [(7, 3), (8, 3)]), ("s", [(7, 12), (8, 12)]), ("o", [(3, 7), (3, 8)]), ("e", [(12, 7), (12, 8)])):
            if q in o and (k + ord(q)) % 2 == 0:
                for x, z in cases:
                    if "water" in v.nom_de(X + x, FOND, Z + z):
                        v.pose(X + x, FOND + 1, Z + z, "d:tole_larmee_dalle[type=bottom]")

    def tuyaux(s, X, Z, o, k):
        """Gros tuyau sous la voûte, d'un côté de la galerie."""
        v = s.v
        if "n" in o and "s" in o:
            c = [(10, q) for q in range(16)]
        elif "o" in o and "e" in o:
            c = [(q, 10) for q in range(16)]
        else:
            return
        for x, z in c:
            if v.lire(X + x, FOND + 3, Z + z) == 1 and v.lire(X + x, FOND + 4, Z + z) > 1:
                v.pose(X + x, FOND + 3, Z + z, "d:gros_tuyau_gris")

    def galerie(s, X, Z, o, k):
        v = s.v
        s.lampes(X, Z, o, k)
        s.ponts(X, Z, o, k)
        s.tuyaux(X, Z, o, k)
        y = FOND + 1
        T = {0: [(5, 5, "d:gravats[taille=petit]", "south"), (10, 9, "t1_sacs_poubelle", "west")], 1: [(5, 9, "d:tache_sang[forme=trainee,pose=sol]", "north"), (9, 4, "t2_caisse_outils", "west")],
             2: [(9, 11, "papiers_au_sol", "south"), (5, 6, "t1_pneus", "east")], 3: [(6, 10, "d:sac_mortuaire", "south"), (10, 5, "chaise_bois_renversee", "west")], 4: [(9, 9, "t2_valise", "north"), (5, 5, "poubelle_ville", "east")]}
        for x, z, n, f in T[k % 5]:
            if k % 2 or not n.startswith("t"):
                s.mettre(X + x, y, Z + z, n, f)

    def sortie(s, X, Z, o, k):
        """Niche à échelle contre un mur fermé, cheminée ronde jusqu'à la rue."""
        v = s.v
        s.lampes(X, Z, o, k)
        s.ponts(X, Z, o, k)
        for q, x, z, f in (("e", 11, 6, "west"), ("o", 4, 9, "east"), ("n", 9, 4, "south"), ("s", 6, 11, "north")):
            if q not in o:
                dx, dz = VEC[OPP[f]]
                for y in range(FOND + 1, 0):
                    v.pose(X + x, y, Z + z, "d:echelle_jaune[facing=%s]" % f)
                    for a in range(-1, 2):
                        for b in range(-1, 2):
                            if (a, b) != (0, 0) and y > FOND + 3 and v.lire(X + x + a, y, Z + z + b) == 0:
                                v.pose(X + x + a, y, Z + z + b, MUR)
                    if v.lire(X + x + dx, y, Z + z + dz) < 2:
                        v.pose(X + x + dx, y, Z + z + dz, MUR)
                v.pose(X + x, FOND, Z + z, SOL)
                v.notes.setdefault("regards", []).append({"p": [X + x, -1, Z + z], "face": f})
                break
        s.mettre(X + 5, FOND + 1, Z + 5, "t2_caisse_outils", "south")
        s.mettre(X + 9, FOND + 1, Z + 10, "d:gravats[taille=moyen]", "south")

    def bassin(s, X, Z, o, k):
        """Bassin d'orage : quatre piliers dans l'eau, passerelles en croix, vannes et machinerie sur la galerie."""
        v = s.v
        v.notes.setdefault("pieces", []).append({"p": [X + 1, FOND + 1, Z + 1], "q": [X + 14, FOND + 7, Z + 14], "nom": "Bassin d'orage"})
        y = FOND + 1
        for x, z in ((5, 5), (10, 5), (5, 10), (10, 10)):
            v.boite(X + x, FOND - 1, Z + z, X + x, FOND + 7, Z + z, MUR)
            v.pose(X + x, FOND + 3, Z + z, VOUTE)
        for z in range(4, 12):                                                   # fond plus creux
            for x in range(4, 12):
                if "water" in v.nom_de(X + x, FOND, Z + z):
                    v.pose(X + x, FOND - 1, Z + z, "water")
                    v.pose(X + x, FOND - 2, Z + z, LIT)
        for c in range(4, 12):                                                   # deux passerelles en croix
            for w in (7, 8):
                for x, z in ((c, w), (w, c)):
                    if v.libre(X + x, y, Z + z):
                        v.pose(X + x, y, Z + z, "d:tole_larmee_dalle[type=bottom]")
        MACHINES = ((2, 2, "pompe_industrielle", "east"), (13, 2, "vanne_volant", "west"), (2, 12, "t3_etagere_atelier", "east"), (12, 13, "t2_caisse_outils", "north"), (13, 11, "armoire_electrique", "west"),
                    (3, 1, "t2_casiers_ecole_ouverts", "south"), (11, 1, "touret_cable", "south"), (4, 14, "papiers_au_sol", "north"), (13, 4, "cables_au_sol", "west"))
        DECHETS = ((2, 2, "t1_sacs_poubelle", "south"), (13, 13, "t2_sac_randonnee", "north"), (2, 13, "d:gravats[taille=grand]", "south"), (13, 2, "chariot_courses", "west"), (12, 1, "t1_pneus", "south"), (1, 11, "matelas_brule", "south"),
                   (14, 11, "poubelle_ville", "west"), (4, 13, "d:gravats[taille=petit]", "south"), (3, 3, "chaise_bois_renversee", "east"), (11, 14, "t2_cartons_eventres", "north"))
        CAMP = ((1, 1, "tente_igloo", "south"), (12, 1, "d:lit_camp_militaire", "south"), (3, 13, "c:baril_feu[lit=false]", "south"), (1, 12, "t3_sac_chasse", "east"), (13, 12, "nourriture2_etagere_conserves", "west"), (12, 14, "t2_valise", "north"),
                (4, 14, "chaise_bois", "north"), (13, 4, "papiers_au_sol", "west"), (4, 1, "t3_trousse_soins", "south"))
        jeu = (MACHINES, DECHETS, CAMP)[s.bassins % 3]
        miroir = s.bassins % 2
        s.bassins += 1
        for x, z, n, f in jeu:
            if miroir:                                                           # deux bassins ne se ressemblent jamais
                c = cellules(n, f) if "[" not in n and not n.startswith(("c:", "u:")) else [(0, 0, 0)]
                x, f = 15 - x - (0 if f in ("east", "west") else 0), {"east": "west", "west": "east"}.get(f, f)
                del c
            s.mettre(X + x, y, Z + z, n, f)
        if jeu is DECHETS:                                                       # un pilier s'est effondré dans l'eau
            v.boite(X + 10, FOND + 3, Z + 10, X + 10, FOND + 7, Z + 10, "air")
            v.pose(X + 10, FOND + 7, Z + 10, "%s_stairs[facing=west,half=top]" % MUR.replace("bricks", "brick"))
            for x, z in ((9, 10), (10, 11), (11, 9), (11, 11)):
                if "water" in v.nom_de(X + x, FOND, Z + z):
                    v.pose(X + x, FOND, Z + z, "cobblestone")
            v.pose(X + 11, FOND + 1, Z + 11, "d:gravats[taille=moyen]") if v.libre(X + 11, FOND + 1, Z + 11) else None
        for x, z, a in ((4, 2, "true"), (11, 13, "true"), (2, 10, "false"), (13, 6, "true")):
            if v.libre(X + x, FOND + 7, Z + z):
                v.pose(X + x, FOND + 7, Z + z, "d:neon_plafonnier[facing=south]" if a == "true" else "d:neon_plafonnier_eteint[facing=south]")

    def refuge(s, X, Z, o, k):
        """Salle sèche habitée derrière une porte de tôle : couchettes, réserve, établi, guirlande de lampes."""
        v = s.v
        s.lampes(X, Z, o, k)
        s.tuyaux(X, Z, o, k)
        coin = next(((x0, z0, q) for x0, z0, q in ((12, 1, "e"), (12, 9, "e"), (-1, 1, "o")) if q not in o), None)
        if coin is None or coin[2] != "e":
            return s.galerie(X, Z, o, k)
        S = Salle(v, X + 13, Z + 2, X + 18, Z + 13, FOND, 3, mur=MUR, bas=None, sol="d:parquet_sombre", plafond=VOUTE, nom="Refuge des égouts")
        for x in (11, 12):
            for h in (1, 2):
                v.pose(X + x, FOND + h, Z + 7, "air")
            v.pose(X + x, FOND, Z + 7, SOL)
        v.porte(X + 12, FOND + 1, Z + 7, "d:porte_atelier", "west", ouverte=True)
        S.adosse("n", 0, "lit_simple")
        S.adosse("n", 2, "lit_simple")
        S.adosse("n", 4, "nourriture2_etagere_conserves")
        S.adosse("e", 4, "t3_etabli_outils")
        S.adosse("e", 7, "t2_coffre_bois")
        S.adosse("s", 0, "t4_sac_a_dos")
        S.adosse("s", 2, "table_cuisine")
        S.a(2, 10, "chaise_bois", "south")
        S.adosse("s", 5, "refrigerateur_ouvert")
        S.a(3, 5, "tapis_salon", "south")
        S.adosse("o", 8, "soins3_armoire_pharmacie")
        S.a(1, 9, "papiers_au_sol", "south")
        for x, z in ((1, 2), (4, 6), (1, 9)):
            S.plafond(x, z, "d:lampe_suspendue[taille=petit]")

    def pompes(s, X, Z, o, k):
        v = s.v
        v.notes.setdefault("pieces", []).append({"p": [X + 2, FOND + 1, Z + 2], "q": [X + 13, FOND + 5, Z + 13], "nom": "Pompes de relevage"})
        y = FOND + 1
        for x, z, n, f in ((3, 3, "pompe_industrielle", "south"), (3, 12, "pompe_industrielle", "north"), (12, 3, "pompe_industrielle", "south"), (12, 11, "t3_armoire_electrique_ouverte", "west"), (12, 12, "armoire_electrique", "west"),
                           (2, 6, "t3_etagere_atelier", "east") if "o" not in o else (4, 13, "t3_etagere_atelier", "north"), (11, 13, "vanne_volant", "north")):
            s.mettre(X + x, y, Z + z, n, f)
        for x, z in ((3, 3), (3, 12), (12, 3)):
            for h in range(2, 6):
                if v.lire(X + x, FOND + h, Z + z) == 1:
                    v.pose(X + x, FOND + h, Z + z, "d:gros_tuyau_gris")
        for c in range(5, 11):
            for w in (7, 8):
                if v.libre(X + c, y, Z + w) and "water" in v.nom_de(X + c, FOND, Z + w):
                    v.pose(X + c, y, Z + w, "d:tole_larmee_dalle[type=bottom]")
        for x, z in ((4, 4), (11, 11)):
            if v.libre(X + x, FOND + 5, Z + z):
                v.pose(X + x, FOND + 5, Z + z, "d:neon_plafonnier[facing=south]")

    def deversoir(s, X, Z, o, k):
        """Fin de galerie : grille épaisse, éboulis, un corps."""
        s.lampes(X, Z, o, k)
        s.ponts(X, Z, o, k)
        s.mettre(X + 5, FOND + 1, Z + 6, "t2_sac_randonnee", "south")
        s.mettre(X + 9, FOND + 1, Z + 9, "d:gravats[taille=grand]", "south")


def monter(v, plan, al, ox=0, oz=0):
    r = Reseau(v, plan, ox, oz, al)
    r.creuser()
    r.murer()
    r.habiller()
    v.notes["sol"] = "souterrain"
    # l'entrée du contrôle : le pied d'une cheminée
    for e in v.notes.get("regards", []):
        x, _, z = e["p"]
        v.notes.setdefault("entrees", []).append({"p": [x, 0, z], "face": e["face"], "principale": not v.notes.get("entrees")})

    def lampe(x, y, z, h):                                                       # au mur le plus proche, sinon sous la voûte
        for f, (dx, dz) in VEC.items():
            if v.lire(x - dx, FOND + 3, z - dz) > 1 and v.libre(x, FOND + 3, z) and B.famille(v.lire(x - dx, FOND + 3, z - dz))[1]:
                v.pose(x, FOND + 3, z, "c:lampe_grillagee[facing=%s,lit=true]" % f)
                return True
        v.pose(x, y, z, "d:neon_plafonnier[facing=south]")
        return True
    v.notes["lampes_ajoutees"] = eclairer_noirs(v, 3, lampe, maxi=110)
    clarte(v, {"Refuge": 11, "Pompes": 9, "Bassin": 8}, ailleurs=7)
    return r


# ================================================================================================ dalles à assembler
def _dalle(nom, note, plan):
    """Dalle du milieu d'un petit plan de 3 x 3 : ses bouts restent ouverts, prêts à toucher la dalle voisine."""
    @batiment(nom, "souterrain", (D, 2, D), niveau=2, zones=("tcherno",), cave=17, variantes=2, note=note)
    def f(v, al, o):
        w = Volume(3 * D, v.h, 3 * D, v.cave)
        w.alea = al
        monter(w, plan, al)
        v.a[:] = w.a[:, D:2 * D, D:2 * D]
        v.loot += [(x - D, y, z - D, n) for x, y, z, n in w.loot if D <= x < 2 * D and D <= z < 2 * D]
        v.donnees.update({(x - D, y, z - D): d for (x, y, z), d in w.donnees.items() if D <= x < 2 * D and D <= z < 2 * D})
        v.notes["sol"] = "souterrain"
        for q in ("n", "s", "o", "e"):
            x, z = {"n": (6, 0), "s": (6, 15), "o": (0, 6), "e": (15, 6)}[q]
            if v.lire(x, FOND + 1, z) == 1:
                v.entree(x, z, FACE[q], FOND + 1)
    f.__name__ = nom
    return f


_dalle("egout_droit", "égouts : dalle droite nord-sud", [".x.", ".x.", ".x."])
_dalle("egout_coude", "égouts : coude sud-est", ["...", ".xx", ".x."])
_dalle("egout_te", "égouts : té nord-sud-est", [".x.", ".xx", ".x."])
_dalle("egout_croix", "égouts : croisement", [".x.", "xxx", ".x."])
_dalle("egout_bassin", "égouts : bassin d'orage", [".x.", "xBx", ".x."])
_dalle("egout_sortie", "égouts : dalle nord-sud avec échelle vers la rue", [".x.", ".E.", ".x."])

PLAN = ["ExxBx..xxE..",                                                              # sous le boulevard, la rue du port et la promenade de Bellerive ; jamais deux longues lignes droites
        "...x.xBx.x..",
        "..xx.x...xxB",
        "..x..xx..R.x",
        "..xxBxP.xx.x",
        "...x...xx.xE",
        "..Ex...x..x.",
        "...BxxEBxxx.",
        "...E........"]


@batiment("egouts_bellerive", "souterrain", (192, 2, 144), niveau=2, zones=("tcherno",), cave=17, unique=True, variantes=1,
          note="réseau d'égouts de Bellerive : quatre bassins d'orage, refuge, pompes, sept sorties ; option plan = liste de lignes")
def egouts_bellerive(v, al, o):
    monter(v, o.get("plan") or PLAN, al)
