"""Petits éléments du désert : puits, fontaine, étals, tente nomade, campement, muret, ruine, arche, citerne, pergola, voiture ensablée, pompe à pétrole, abri de berger."""
import math
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import _desert as D  # noqa: E402
from _desert import BLANC, BRIQUE, SABLE  # noqa: E402,F401
from _degats import tas  # noqa: E402
from _desert import batiment  # noqa: E402

Z = ("mirage",)
PS, DAL = "d:pierre_sable", "d:pierre_sable_dalle[type=bottom]"


@batiment("desert_puits", "petit", (7, 9, 7), niveau=1, zones=Z, cave=6, variantes=2, note="puits de place : emmarchement rond, margelle, toit de palmes sur quatre poteaux")
def desert_puits(v, alea, o):
    for x in range(7):
        for z in range(7):
            d = math.hypot(x - 3, z - 3)
            if d <= 3.4:
                v.boite(x, -2, z, x, 0, z, PS)
            if 2.3 < d <= 3.4:
                v.pose(x, 1, z, "air")
    D.puits(v, 3, 0, 3, SABLE, 4, treuil=False)
    for x in (1, 5):
        for z in (1, 5):
            v.boite(x, 1, z, x, 4, z, "dark_oak_fence")
    v.boite(0, 5, 0, 6, 5, 6, "air")
    v.murs(1, 5, 1, 5, 5, 5, "dark_oak_slab[type=top]")
    v.boite(0, 6, 0, 6, 6, 6, "d:palmes_sechees"); v.boite(1, 7, 1, 5, 7, 5, "d:palmes_sechees"); v.boite(2, 8, 2, 4, 8, 4, "d:bois_palmier_dalle[type=bottom]")
    v.vide(2, 5, 2, 4, 5, 4)
    v.vide(2, 6, 2, 4, 6, 4)
    v.boite(2, 5, 3, 4, 5, 3, "dark_oak_slab[type=top]")
    v.pose(3, 4, 3, "chain"); v.pose(3, 3, 3, "chain"); v.pose(3, 2, 3, "u:seau_corde[facing=south]")
    v.pose(1, 1, 3, "d:jarre[taille=moyen]"); v.pose(5, 1, 3, "d:jarre[taille=petit]")
    v.entree(3, 6)


@batiment("desert_fontaine", "petit", (9, 6, 9), niveau=1, zones=Z, cave=2, variantes=3, note="fontaine publique octogonale à zelliges, colonne et vasque")
def desert_fontaine(v, alea, o):
    zel = ["d:zellige_bleu", "d:zellige_vert", "d:zellige_ocre"][int(alea.integers(3))]
    for x in range(9):
        for z in range(9):
            a, b = abs(x - 4), abs(z - 4)
            if a + b > 6:
                continue
            v.boite(x, -1, z, x, 0, z, PS)
            dedans = a <= 2 and b <= 2 and a + b <= 3
            bord = not dedans and a <= 3 and b <= 3 and a + b <= 5
            if dedans:
                v.pose(x, 0, z, zel); v.pose(x, 1, z, "water")
            elif bord:
                v.pose(x, 1, z, PS)
            else:
                v.vide(x, 1, z, x, 2, z)
    v.boite(4, 1, 4, 4, 2, 4, PS); v.pose(4, 3, 4, "d:stuc_sculpte"); v.pose(4, 4, 4, DAL)
    for f, x, z in (("north", 4, 3), ("south", 4, 5), ("west", 3, 4), ("east", 5, 4)):
        v.pose(x, 2, z, "d:pierre_sable_escalier[facing=%s,half=top]" % {"north": "south", "south": "north", "west": "east", "east": "west"}[f])
    v.entree(4, 8)


@batiment("desert_etal", "petit", (6, 5, 5), niveau=1, zones=Z, variantes=6, note="étal de marché sous sa toile : fruits, épices, poteries, tissus, étal vide ou bricole")
def desert_etal(v, alea, o):
    g = int(o.get("genre", v.alea.integers(6)))
    coul = ("rouge", "safran", "bleue")[int(alea.integers(3))]
    toile = {"rouge": "d:toile_rayee_rouge", "safran": "d:toile_safran", "bleue": "d:toile_rayee_bleue"}[coul]
    v.vide(0, 1, 0, 5, 4, 4)
    for x in (0, 5):
        v.boite(x, 1, 1, x, 3, 1, "dark_oak_fence"); v.boite(x, 1, 3, x, 2, 3, "dark_oak_fence")
    v.boite(0, 4, 1, 5, 4, 1, toile)
    for x in range(6):
        v.meuble(x, 4, 2, "auvent_toile_" + coul, "south")
    if g == 0:
        v.conteneur(1, 1, 2, "t1_etal_marche", "south"); v.meuble(3, 1, 2, "etal_bois", "south"); v.conteneur(4, 1, 0, "t2_caisses_pommes", "south"); v.pose(1, 1, 0, "barrel[facing=up]")
    elif g == 1:
        for x in range(1, 5):
            v.meuble(x, 1, 2, "sacs_epices", "south")
        v.conteneur(2, 1, 0, "t2_sacs_grain", "south"); v.pose(4, 1, 0, "d:jarre[taille=grand]")
    elif g == 2:
        for x, k in ((1, "grand"), (2, "moyen"), (3, "grand"), (4, "petit"), (1, "petit")):
            v.pose(x, 1, 2 if x != 1 or k == "grand" else 3, "d:jarre[taille=%s]" % k)
        v.meuble(2, 1, 0, "etagere_poteries", "south"); v.meuble(3, 1, 0, "etagere_poteries", "south"); v.conteneur(4, 1, 0, "t1_cartons_demenagement", "south")
    elif g == 3:
        v.meuble(1, 1, 2, "portant_vetements", "south"); v.meuble(3, 1, 2, "rouleaux_tapis", "south"); v.meuble(4, 1, 2, "rouleaux_tapis", "south"); v.conteneur(2, 1, 0, "t1_tas_vetements", "south")
        D.tapis(v, 1, 3, 4, 3, 1, "kilim")
    elif g == 4:
        v.meuble(1, 1, 2, "table_renversee", "south"); v.conteneur(4, 1, 1, "t1_cagettes_marche", "south"); v.pose(3, 1, 3, "d:jonchee[taille=moyen]")
    else:
        v.meuble(1, 1, 2, "comptoir_accueil", "south"); v.meuble(2, 1, 2, "comptoir_accueil", "south"); v.conteneur(4, 1, 2, "t2_caisse_outils", "south"); v.meuble(2, 1, 0, "touret_cable", "south"); v.pose(3, 1, 0, "d:chaise_paillee[facing=south]")
    v.entree(3, 4)


def _tente(v, x0, z0, l, p, face="south", toile="brown_wool"):
    """Tente nomade basse et large : toile sombre à deux pans, fond et côtés tombants, devant ouvert sur des poteaux, tapis. Ouverture au sud."""
    x1, z1 = x0 + l - 1, z0 + p - 1
    m = (z0 + z1) // 2
    for z in range(z0, z1 + 1):
        h = 2 if z == z0 else 4 if z == m else 3
        v.boite(x0, 1, z, x1, 5, z, "air")
        v.boite(x0 + (h == 4), h, z, x1 - (h == 4), h, z, toile)
        if h == 4:
            v.pose(x0, 3, z, toile); v.pose(x1, 3, z, toile)
        if z not in (z1,):
            for x in (x0, x1):
                v.boite(x, 1, z, x, 2, z, toile)
    v.boite(x0, 1, z0, x1, 1, z0, toile)
    v.boite(x0, 3, z0, x1, 5, z0, ""); v.boite(x0, 4, z0 + 1, x1, 5, m - 1, ""); v.boite(x0, 4, m + 1, x1, 5, z1, ""); v.boite(x0, 5, m, x1, 5, m, "")      # rien au-dessus de la toile
    v.pose(x0, 4, m, ""); v.pose(x1, 4, m, "")
    for x in (x0, x0 + l // 3, x1 - l // 3, x1):
        v.boite(x, 1, z1, x, 2, z1, "dark_oak_fence")
    for x in (x0 + 2, x1 - 2):
        v.boite(x, 1, m, x, 3, m, "dark_oak_fence")
    D.tapis(v, x0 + 1, z0 + 1, x1 - 1, z1 - 1, 1, "berbere")


def _poser_dans(v, x, z, f):
    """Retire le tapis de la case puis pose."""
    v.pose(x, 1, z, "air")
    f()


@batiment("desert_tente", "petit", (9, 5, 9), niveau=2, zones=Z, variantes=3, note="grande tente nomade : tapis, coussins, coffre, table à thé")
def desert_tente(v, alea, o):
    _tente(v, 0, 0, 9, 7)
    for x, z, n, f in ((1, 1, "banquette_orientale", "south"), (2, 1, "banquette_orientale", "south"), (4, 3, "table_plateau", "south")):
        _poser_dans(v, x, z, lambda n=n, f=f, x=x, z=z: v.meuble(x, 1, z, n, f))
    for x, z, n, f in ((7, 1, ["t2_malle", "t3_coffre_chasse", "t2_coffre_bois"][int(alea.integers(3))], "south"), (7, 3, "t2_sacoche", "west")):
        _poser_dans(v, x, z, lambda n=n, f=f, x=x, z=z: v.conteneur(x, 1, z, n, f))
    for x, z, b in ((5, 3, "d:coussin_rouge"), (3, 3, "d:coussin_bleu"), (4, 2, "d:coussin"), (1, 5, "d:jarre[taille=moyen]"), (5, 1, "d:lampe_orientale_sol")):
        v.pose(x, 1, z, b)
    v.pose(4, 1, 7, "campfire[lit=false]") if o.get("feu", 1) else None
    v.pose(2, 1, 7, "d:jarre[taille=petit]")
    v.entree(5, 8)


@batiment("desert_campement", "petit", (25, 7, 23), niveau=3, zones=Z, variantes=2, note="campement de nomades abandonné : trois tentes, foyer, enclos, pick-up ; une caisse militaire oubliée")
def desert_campement(v, alea, o):
    v.boite(0, 0, 0, 24, 0, 22, "")
    _tente(v, 1, 1, 9, 7)
    _tente(v, 13, 0, 9, 7)
    for x, z, n, f in ((2, 2, "banquette_orientale", "south"), (3, 2, "banquette_orientale", "south"), (5, 4, "table_plateau", "south"), (14, 1, "banquette_orientale", "south"), (15, 1, "rouleaux_tapis", "south")):
        _poser_dans(v, x, z, lambda n=n, f=f, x=x, z=z: v.meuble(x, 1, z, n, f))
    for x, z, n, f in ((8, 2, "t2_malle", "south"), (20, 1, "t2_valises_anciennes", "south"), (19, 3, "t4_cantine_ouverte", "west"), (16, 1, "t2_sac_randonnee", "south")):
        _poser_dans(v, x, z, lambda n=n, f=f, x=x, z=z: v.conteneur(x, 1, z, n, f))
    v.pose(11, 1, 10, "campfire[lit=false]")
    for x, z in ((9, 10), (13, 10), (11, 12), (10, 8)):
        v.pose(x, 1, z, ["d:coussin_rouge", "d:coussin_bleu", "d:coussin", "d:jarre[taille=petit]"][(x + z) % 4])
    v.pose(12, 1, 12, "stripped_oak_log[axis=x]"); v.pose(13, 1, 12, "stripped_oak_log[axis=x]")
    for x in range(1, 8):                                             # enclos des bêtes, vide
        for z in (13, 20):
            v.pose(x, 1, z, "oak_fence")
    for z in range(13, 21):
        v.pose(1, 1, z, "oak_fence"); v.pose(7, 1, z, "oak_fence") if z != 17 else v.pose(7, 1, z, "oak_fence_gate[facing=west,open=true]")
    v.pose(2, 1, 14, "hay_block"); v.pose(3, 1, 14, "hay_block"); v.conteneur(5, 1, 19, "t2_seau", "north")
    v.conteneur(17, 1, 15, "vehicules_pick_up", "west"); v.conteneur(12, 1, 17, "t3_jerricans_essence", "south"); v.conteneur(22, 1, 11, "t4_caisse_bois_longue", "south"); v.conteneur(22, 1, 18, "t2_glaciere", "west")
    v.boite(0, 0, 0, 0, 0, 0, "")
    v.entree(11, 22)


@batiment("desert_muret", "petit", (11, 4, 3), niveau=1, zones=Z, cave=2, variantes=5, note="vieux muret de brique crue, à moitié effondré")
def desert_muret(v, alea, o):
    p = float(alea.random() * 6)
    for x in range(11):
        h = max(0, min(3, int(round(1.6 + 1.2 * math.sin(x * .7 + p) + .5 * math.sin(x * 1.9)))))
        v.boite(x, -2, 1, x, h, 1, "d:brique_crue" if (x + int(p)) % 5 else "d:brique_crue_usee")
        if h in (1, 2) and x % 2:
            v.pose(x, h + 1, 1, "d:pierre_sable_dalle[type=bottom]") if alea.random() < .3 else None
        if h == 0:
            v.pose(x, 1, 1, "air"); v.pose(x, 1, 2, "d:gravats[taille=petit]") if alea.random() < .6 else None
    v.entree(5, 2)


@batiment("desert_ruine_pise", "ruine", (14, 9, 13), niveau=2, zones=Z, cave=2, variantes=3, note="maison de terre écroulée, à moitié mangée par le sable ; un coin encore couvert")
def desert_ruine_pise(v, alea, o):
    m = "d:brique_crue"
    ph = alea.random(4) * 6
    def h(k, i):
        return int(max(1, min(6, 3.4 + 2.2 * math.sin(i * .55 + ph[k]) + .9 * math.sin(i * 1.7 + ph[k]))))
    v.boite(1, 0, 1, 12, 0, 11, "d:sable_tasse")
    for i in range(1, 13):
        for k, z in ((0, 1), (1, 11)):
            v.boite(i, -2, z, i, h(k, i), z, m)
    for i in range(1, 12):
        for k, x in ((2, 1), (3, 12)):
            v.boite(x, -2, i, x, h(k, i), i, m)
    v.boite(8, 1, 1, 12, 5, 6, "air"); v.murs(8, 0, 1, 12, 4, 6, m); v.boite(8, 5, 1, 12, 5, 6, "d:palmes_sechees")            # le coin encore debout
    v.vide(9, 1, 6, 9, 2, 6); D.fenetre(v, 12, 2, 4, "east", "claustra", 1)
    v.vide(5, 1, 11, 6, 6, 11)
    v.usure(1, 1, 1, 12, 6, 11, m, "d:brique_crue_usee", .3)
    tas(v, 3, 1, 4, 2.8, 1.8, m); tas(v, 9, 1, 9, 2.2, 1.2, m)
    for x, z in ((4, 7), (5, 7), (6, 7)):
        v.pose(x, 1, z, "stripped_oak_log[axis=x]") if v.libre(x, 1, z) else None
    v.conteneur(11, 1, 2, ["t3_housse_fusil", "t2_malle", "t3_sac_chasse"][int(alea.integers(3))], "south"); v.conteneur(9, 1, 2, "t2_seau", "south"); v.meuble(11, 1, 4, "lit_simple", "north")
    v.pose(4, 1, 9, "d:jarre[taille=grand]") if v.libre(4, 1, 9) else None
    v.entree(5, 12)


@batiment("desert_arche", "petit", (13, 12, 6), niveau=1, zones=Z, cave=3, variantes=2, note="arche antique isolée, un pilier tombé en morceaux")
def desert_arche(v, alea, o):
    for x0 in (1, 9):
        v.boite(x0, -3, 1, x0 + 2, 1, 4, PS); v.boite(x0, 2, 2, x0 + 2, 6, 3, PS); v.boite(x0, 7, 1, x0 + 2, 7, 4, "d:pierre_sable_frise")
        v.boite(x0 + 1, 2, 1, x0 + 1, 6, 1, "d:pilier_sable"); v.boite(x0 + 1, 2, 4, x0 + 1, 6, 4, "d:pilier_sable")
    for z in (2, 3):
        for x, y, f in ((4, 7, "west"), (8, 7, "east"), (5, 8, "west"), (7, 8, "east")):
            v.pose(x, y, z, "d:pierre_sable_escalier[facing=%s,half=top]" % f)
        v.boite(3, 8, z, 4, 9, z, PS); v.boite(8, 8, z, 10, 9, z, PS); v.boite(5, 9, z, 7, 9, z, PS); v.boite(4, 10, z, 7, 10, z, "d:pierre_sable_frise"); v.pose(3, 10, z, DAL); v.boite(5, 11, z, 6, 11, z, DAL)
    v.pose(11, 9, 3, "air"); v.boite(11, 7, 3, 11, 7, 4, "air")
    for x, z in ((0, 5), (6, 0), (12, 5)):
        v.pose(x, 1, z, "d:gravats[taille=%s]" % ("grand", "moyen")[x % 2])
    v.boite(4, 1, 5, 6, 1, 5, "d:pilier_sable[axis=x]")
    v.usure(0, 2, 0, 12, 9, 5, PS, "d:brique_crue", .06)
    v.entree(6, 5)


@batiment("desert_citerne", "petit", (15, 10, 15), niveau=2, zones=Z, cave=8, variantes=2, note="citerne à coupole à demi enterrée : escalier, quai autour de l'eau, banquettes de pierre")
def desert_citerne(v, alea, o):
    m = "d:enduit_blanc"
    cx, cz = 7, 6
    for x in range(15):
        for z in range(15):
            d = math.hypot(x - cx, z - cz)
            if d <= 6.4:
                v.boite(x, -8, z, x, 0, z, PS)
            if d <= 5.3:
                v.vide(x, -4, z, x, 1, z)
                v.pose(x, -5, z, "d:dallage_sable")
            if d <= 3.2:
                v.pose(x, -5, z, "water"); v.pose(x, -6, z, "water"); v.pose(x, -7, z, "d:zellige_bleu")
            if 5.3 < d <= 6.4:
                v.boite(x, 1, z, x, 2, z, m)
    D.coupole(v, cx, cz, 3, 6.3, m, "white_stained_glass", h=5)
    v.pose(cx, 7, cz, "air")
    # escalier dans un petit porche au sud
    v.boite(5, -5, 11, 9, 0, 14, PS); v.boite(5, 1, 11, 9, 4, 14, m); v.boite(5, 5, 11, 9, 5, 14, DAL)
    v.vide(6, 1, 11, 8, 3, 14)
    v.volee(7, -4, 10, "south", 5, "d:pierre_sable_escalier", sous=PS)
    v.volee(6, -4, 10, "south", 5, "d:pierre_sable_escalier", sous=PS)
    v.vide(6, 1, 14, 8, 3, 14); D.arcade(v, 7, 1, 14, "x", "blanc"); v.boite(6, 1, 14, 6, 4, 14, m); v.boite(8, 1, 14, 8, 4, 14, m)
    v.boite(8, 0, 10, 8, 0, 13, PS); v.boite(8, 1, 11, 8, 3, 13, m)
    v.conteneur(3, -4, 6, "t2_materiel_camping", "east"); v.conteneur(11, -4, 5, ["t4_sac_eau", "t3_sac_secours"][int(alea.integers(2))], "west")
    v.pose(7, -4, 2, "d:jarre[taille=grand]"); v.pose(4, -4, 9, "d:jarre[taille=moyen]")
    v.pose(3, -4, 4, "d:lampe_orientale_sol"); v.pose(11, -4, 8, "d:lampe_orientale_sol")
    v.entree(7, 14)


@batiment("desert_pergola", "petit", (10, 5, 7), niveau=1, zones=Z, cave=1, variantes=2, note="pergola de bois et de toile, bancs de pierre")
def desert_pergola(v, alea, o):
    v.boite(0, 0, 0, 9, 0, 6, "d:dallage_sable")
    v.vide(0, 1, 0, 9, 4, 6)
    D.pergola(v, 1, 1, 8, 5, 1, 3, toile_=True)
    v.boite(2, 1, 1, 7, 1, 1, DAL); v.meuble(4, 1, 3, "table_plateau", "south"); v.pose(3, 1, 3, "d:coussin_rouge"); v.pose(5, 1, 3, "d:coussin_bleu"); v.pose(8, 1, 3, "d:jarre[taille=grand]")
    v.entree(5, 6)


@batiment("desert_voiture_ensablee", "petit", (11, 4, 11), niveau=2, zones=Z, cave=1, variantes=4, note="voiture à moitié avalée par une dune ; coffre à fouiller")
def desert_voiture_ensablee(v, alea, o):
    n = ["vehicules_voiture_civile_1_orange", "vehicules_voiture_civile_5_bleue", "vehicules_voiture_civile_1_verte", "vehicules_pick_up"][int(alea.integers(4))]
    v.vide(3, 0, 1, 7, 2, 9)
    v.boite(3, -1, 1, 7, -1, 9, "sand")
    v.conteneur(5, 0, 5, n, "south")
    c = (float(alea.uniform(6.5, 8.5)), float(alea.uniform(3, 6)))
    for x in range(11):
        for z in range(11):
            d = math.hypot((x - c[0]) / 1.2, z - c[1])
            t = max(0.0, 2.6 - d * .62)
            if x in (3, 4, 5, 6, 7) and 1 <= z <= 9 and d > 2.6:
                t = min(t, .5)
            e = int(round(t * 8))
            if e <= 0:
                continue
            y = 1
            if v.libre(x, 0, z):
                v.pose(x, 0, z, "sand")
            while e >= 8 and v.libre(x, y, z):
                v.pose(x, y, z, "sand"); y += 1; e -= 8
            if e > 0 and v.libre(x, y, z) and v.lire(x, y - 1, z) > 1:
                v.pose(x, y, z, "d:couche_sable[niveau=%d]" % e)
    v.conteneur(2, 1, 8, ["t2_valise", "t1_jerricans", "t3_sac_tactique", "t2_sac_sport"][int(alea.integers(4))], "west") if v.libre(2, 1, 8) else None
    v.pose(2, 0, 8, "sand")
    v.entree(1, 9, "west")


@batiment("desert_pompe_petrole", "petit", (15, 14, 11), niveau=3, zones=Z, cave=2, variantes=2, note="pompe à pétrole arrêtée : balancier rouillé, moteur, cuve, tuyaux, clôture")
def desert_pompe_petrole(v, alea, o):
    be, fe = "d:beton_banche", "d:tole_larmee"
    v.boite(1, -2, 3, 12, 0, 7, be)
    rouille = "d:carlingue_kaki"
    # chevalet en A
    for k in range(6):
        for z in (4, 6):
            v.pose(6 - (5 - k) // 2, 1 + k, z, fe); v.pose(7 + (5 - k) // 2, 1 + k, z, fe)
    v.boite(6, 7, 4, 7, 7, 6, fe)
    # balancier incliné, tête de cheval, contrepoids
    for i, (x, y) in enumerate(((2, 9), (3, 9), (4, 9), (5, 8), (6, 8), (7, 8), (8, 8), (9, 7), (10, 7), (11, 7))):
        v.pose(x, y, 5, rouille)
    v.boite(1, 8, 5, 1, 10, 5, rouille); v.pose(2, 10, 5, rouille); v.pose(1, 7, 5, "chain"); v.boite(1, 2, 5, 1, 6, 5, "chain")
    v.boite(10, 4, 5, 10, 6, 5, "chain")
    for z in (3, 7):
        v.boite(10, 2, z, 11, 3, z, "blackstone"); v.pose(12, 2, z, "blackstone")
    v.pose(1, 1, 5, "u:vanne[facing=south]")
    v.meuble(11, 1, 6, "moteur_diesel", "south")
    # cuve et tuyaux
    v.meuble(12, 1, 2, "cuve_inox", "south") if v.libre(12, 1, 2) else None
    for x in range(2, 5):
        v.pose(x, 1, 8, "u:tuyau[axis=x]")
    # enceinte : trois blocs de haut, ouverte seulement au portail (29/12 : un bloc de haut et des trous tirés au sort avant)
    for x, z in [(x, z) for x in range(0, 15) for z in (0, 10) if not (x in (6, 7) and z == 10)] + [(x, z) for z in range(1, 10) for x in (0, 14)]:
        for k, q in enumerate(("d:grillage", "d:grillage", "d:grillage_haut")):
            v.pose(x, 1 + k, z, q)
    v.conteneur(4, 1, 1, "t3_jerricans_essence", "south"); v.conteneur(8, 1, 9, "t2_servante", "north"); v.conteneur(12, 1, 9, "t1_fut_brule", "north")
    v.entree(6, 10)


@batiment("desert_abri_berger", "petit", (10, 7, 9), niveau=2, zones=Z, cave=2, variantes=3, note="abri de berger en pierre sèche : une pièce basse, feu dehors ; parfois une bonne surprise dans le coffre")
def desert_abri_berger(v, alea, o):
    m = "brown_concrete"
    v.boite(1, -2, 1, 8, 0, 6, m); v.boite(1, 1, 1, 8, 3, 6, m); v.boite(1, 0, 1, 8, 0, 6, m); v.boite(2, 0, 2, 7, 0, 5, "d:sable_tasse"); v.vide(2, 1, 2, 7, 3, 5)
    v.boite(1, 4, 1, 8, 4, 6, "d:palmes_sechees"); v.boite(0, 4, 3, 9, 4, 3, "stripped_oak_log[axis=x]")
    v.vide(4, 1, 6, 4, 2, 6); v.pose(6, 2, 6, "air"); v.pose(1, 2, 3, "air")
    v.meuble(2, 1, 3, "lit_simple", "south"); v.conteneur(7, 1, 2, ["t4_sac_a_dos", "t3_ratelier_chasse", "t2_coffre_bois"][int(alea.integers(3))], "south"); v.conteneur(7, 1, 5, "t2_glaciere", "west"); v.pose(4, 1, 2, "d:jarre[taille=moyen]")
    v.pose(4, 3, 4, "d:lanterne_orientale[pose=plafond]")
    v.pose(6, 1, 8, "campfire[lit=false]"); v.pose(4, 1, 8, "stripped_oak_log[axis=x]")
    v.entree(4, 8)
