"""Port-Margot, le travail : entrepôt de brique en dents de scie, vieux hangar à charpente (toit crevé), entrepôt frigorifique, halle aux poissons, atelier naval."""
import math
import re

from registre import batiment
from _maritime import AIR, abimer, Brouillon, Coque, Repere, canot, combles, fenetre, gabarit, gros_oeuvre
from _lumiere import eclairer as completer
from _maritime_meubles import echanger, eclairer, fouiller, ranger

G = "stone_bricks"
FER, TOLE, DALLE = "d:tole_larmee_mur", "d:tole_larmee", "d:tole_larmee_dalle"


def etagere(v, x, y, z, long, axe="x", niveaux=2, alea=None, bois="spruce_slab"):
    """Rayonnage à palettes : montants d'acier, plateaux de bois, caisses et cartons ; un vide de loin en loin."""
    def p(i, h, e):
        q = (x + i, y + h, z) if axe == "x" else (x, y + h, z + i)
        if v.libre(*q):
            v.pose(*q, e)
    for i in range(long):
        for n in range(niveaux):
            if i % 4 == 0:
                p(i, n * 2, FER); p(i, n * 2 + 1, FER)
            else:
                r = alea.random() if alea is not None else 0.5
                p(i, n * 2, "orange_wool" if r < 0.35 else "terracotta" if r < 0.6 else "iron_block" if r < 0.68 else "%s" % bois)
                p(i, n * 2 + 1, "%s[type=top]" % bois)


@batiment("entrepot_brique", "maritime", (34, 17, 25), niveau=2, zones=("port", "tcherno", "gaz"), cave=3, variantes=3,
          note="entrepôt de brique, toit en dents de scie vitrées, quai de chargement couvert, bureaux en mezzanine")
def entrepot_brique(v, alea, o):
    M, K = v.meuble, v.conteneur
    BR, PIL = "gray_terracotta", "green_wool"
    X0, X1, Z0, Z1 = 2, 31, 2, 19
    gros_oeuvre(v, X0, Z0, X1, Z1, 8, BR, G, 1, None, sol="d:beton_piste")
    v.boite(X0 + 1, 1, Z0 + 1, X1 - 1, 1, Z1 - 1, "d:beton_piste"); v.murs(X0, 0, Z0, X1, 1, Z1, G)     # plancher relevé d'un bloc, au niveau du quai
    for x in range(X0, X1 + 1, 5):                                          # pilastres
        for z, s in ((Z1, 1), (Z0, -1)):
            v.boite(x, 0, z + s, x, 8, z + s, PIL); v.pose(x, 9, z + s, "stone_brick_slab")
    for x in (X0 - 1, X1 + 1):
        for z in range(Z0, Z1 + 1, 5):
            v.boite(x, 0, z, x, 8, z, PIL); v.pose(x, 9, z, "stone_brick_slab")
    v.murs(X0, 8, Z0, X1, 8, Z1, G)
    # toit en dents de scie : quatre travées de sept, versant à l'ouest, vitrage à l'est
    for t in range(4):
        x0 = X0 + 1 + t * 7
        for i in range(7):
            x = x0 + i
            if x > X1 - 1:
                continue
            h = 9 + i // 2 if i < 6 else 11
            for z in range(Z0, Z1 + 1):
                e = "d:tole_grise_dalle[type=%s]" % ("bottom" if i % 2 == 0 else "top")
                if i < 6:
                    v.pose(x, h, z, e if Z0 < z < Z1 else e)
                    for y in range(9, h):
                        v.pose(x, y, z, BR if z in (Z0, Z1) else AIR)
                else:
                    for y in range(9, 12):
                        v.pose(x, y, z, BR if z in (Z0, Z1) else G if y == 11 else "glass_pane")
    v.boite(X1, 9, Z0, X1, 9, Z1, G) ; v.boite(X0, 9, Z0, X0, 9, Z1, "stone_brick_slab")
    # quai de chargement au sud, sous un auvent, trois portes à panneaux
    v.boite(X0, -2, Z1 + 1, X1, 0, Z1 + 3, G); v.boite(X0, 1, Z1 + 1, X1, 1, Z1 + 3, "smooth_stone")
    for x in range(X0, X1 + 1, 5):
        v.boite(x, 1, Z1 + 1, x, 8, Z1 + 1, PIL)
    for x in (X0, X0 + 1, X1 - 1, X1):
        v.pose(x, 1, Z1 + 4, "stone_brick_stairs[facing=north]"); v.boite(x, -1, Z1 + 4, x, 0, Z1 + 4, G)
    for x in range(X0, X1 + 1):
        v.pose(x, 6, Z1 + 1, "d:tole_grise_dalle[type=top]") if v.libre(x, 6, Z1 + 1) else None
        v.pose(x, 6, Z1 + 2, "d:tole_grise_dalle[type=top]"); v.pose(x, 6, Z1 + 3, "d:tole_grise_dalle"); v.pose(x, 6, Z1 + 4, "d:tole_grise_dalle")
    for x in range(X0, X1 + 1, 10):
        v.boite(x, 2, Z1 + 3, x, 5, Z1 + 3, FER)
    for k, x in enumerate((9, 19)):
        v.boite(x - 1, 2, Z1, x + 3, 5, Z1, G)
        v.boite(x, 2, Z1, x + 2, 4, Z1, AIR if k == 0 else "yellow_concrete")
        if k == 0:
            v.boite(x, 4, Z1, x + 2, 4, Z1, "yellow_concrete")               # restée coincée à mi-hauteur
        v.boite(x, 1, Z1 + 3, x + 2, 1, Z1 + 3, "magenta_concrete")
    v.porte(28, 2, Z1, "d:porte_atelier", "south")
    for x in (4, 14, 24):
        fenetre(v, x, 3, Z1, "south", 2, 2, None, "glass_pane", None, G)
    for x in (4, 9, 14, 19, 24, 29):                                         # fenêtres hautes à l'arrière
        fenetre(v, x + 1 if x < 29 else x, 5, Z0, "north", 2, 2, None, "glass_pane", None, G)
    v.porte(17, 2, Z0, "d:porte_atelier", "north"); v.boite(16, 0, Z0 - 2, 18, 0, Z0 - 1, G); v.boite(16, 1, Z0 - 1, 18, 1, Z0 - 1, "smooth_stone"); v.boite(16, 1, Z0 - 2, 18, 1, Z0 - 2, "stone_brick_stairs[facing=south]")
    # poteaux d'acier, bureaux et vestiaire dans l'angle nord-ouest, mezzanine dessus
    for x in (12, 22):
        for z in (7, 14):
            v.boite(x, 2, z, x, 8, z, FER)
    for x in range(X0 + 1, X1):
        for z in (7, 14):
            if v.libre(x, 8, z):
                v.pose(x, 8, z, "d:tole_larmee_dalle[type=top]")
    C = "white_concrete"
    v.boite(3, 5, 3, 10, 5, 10, "oak_planks"); v.boite(10, 2, 3, 10, 4, 10, C); v.boite(3, 2, 10, 10, 4, 10, C); v.boite(3, 2, 6, 9, 4, 6, C)
    v.boite(3, 1, 3, 9, 1, 9, "d:linoleum_gris")
    v.porte(10, 2, 8, "d:porte_motel", "east", ouverte=True); v.porte(6, 2, 6, "d:porte_motel", "south"); v.boite(10, 3, 4, 10, 3, 5, "glass_pane")
    M(4, 2, 8, "bureau_travail", "south"); M(5, 2, 9, "chaise_bureau", "north"); K(3, 2, 7, "t1_classeur_metal", "south"); M(9, 2, 7, "classeur_ouvert", "west"); M(7, 2, 9, "papiers_au_sol", "south"); K(3, 2, 3, "t1_vestiaire", "south"); K(4, 2, 3, "t1_vestiaire", "south"); M(6, 2, 3, "table_metal", "south"); K(9, 2, 3, "t1_distributeur_snacks", "west"); M(8, 2, 5, "chaise_metal", "north"); v.pose(6, 4, 8, "d:lampe_suspendue[taille=petit]"); v.pose(5, 4, 4, "d:lampe_urgence")
    v.volee(11, 2, 4, "south", 4, "d:tole_larmee_escalier", 1); v.boite(11, 5, 8, 11, 5, 10, TOLE)
    R = Repere(v, 0, 0, 0)
    R.rambarde({(x, 6, 10): "s" for x in range(3, 11)}); R.rambarde({(11, 6, 10): "se", (11, 6, 9): "e", (11, 6, 8): "e"}); R.rambarde({(10, 6, z): "e" for z in range(3, 8)})
    M(4, 6, 4, "etagere_archives", "south"); M(7, 6, 4, "etagere_archives_penchee", "south"); K(9, 6, 5, "t2_cartons", "south"); K(3, 6, 8, "t3_caisse_douane", "east"); M(6, 6, 7, "cartons_archives", "south"); K(5, 6, 9, "t3_caisse_cartouches", "north")
    # marchandises : deux rayonnages, un effondré, palettes, chariot élévateur, tapis roulant
    etagere(v, 14, 2, 4, 13, "x", 3, alea); etagere(v, 14, 2, 10, 9, "x", 3, alea)
    for x, y, z, e in ((24, 2, 10, "orange_wool"), (25, 2, 11, "terracotta"), (26, 2, 10, "orange_wool"), (25, 2, 9, "spruce_slab"), (26, 3, 10, "terracotta"), (24, 2, 12, "terracotta")):
        v.pose(x, y, z, e)
    M(27, 2, 12, "etagere_archives_tombee", "south"); K(29, 2, 4, "t1_palette_cartons", "west"); K(29, 2, 8, "t2_bac_rangement", "west"); K(30, 2, 13, "t1_etagere_garage", "west"); K(16, 2, 17, "t1_palette_cartons", "north"); K(24, 2, 17, "t2_sacs_grain", "north"); K(13, 2, 12, "t2_caisse_outils", "south"); K(5, 2, 17, "t3_extincteurs", "north")
    for k, (a, b, c, d) in enumerate(((0, 0, 0, "avant_bas"), (0, 1, 0, "avant_haut"), (0, 0, -1, "arriere_bas"), (0, 1, -1, "arriere_haut"))):
        v.pose(8 + a, 2 + b, 14 + c, "d:chariot_elevateur[facing=south,partie=%s]" % d)
    for x in range(18, 23):
        M(x, 2, 14, "convoyeur", "east") if v.libre(x, 2, 14) else None
    for x, z in ((16, 7), (26, 7), (7, 14), (26, 16)):
        v.pose(x, 8, z, "d:lampe_suspendue[taille=grand]") if v.libre(x, 8, z) else v.pose(x, 7, z, "d:lampe_suspendue[taille=grand]")
    echanger(v, {"t1_vestiaire": ("t2_casiers_ecole_ouverts", "t1_casiers_ecole"), "t1_palette_cartons": ("t1_palette_cartons", None), "t2_cartons": None, "t1_etagere_garage": "t2_etagere_atelier_penchee"})
    ranger(v, (23, 2, 3, 30, 18), ["t2_etagere_atelier", "t2_etagere_atelier"]); ranger(v, (23, 2, 3, 30, 18), ["t3_etagere_atelier_tombee"], milieu=True)
    fouiller(v, {"etagere_archives": "t3", "etagere_archives_penchee": "t3", "etagere_archives_tombee": "t2", "cartons_archives": "t2", "bureau_travail": "t2", "classeur_ouvert": "t2"})
    abimer(v, o, (18, 12, 4), (31, 2, 11, "east", 4, 4), "north")
    v.entree(X0 + 1, Z1 + 5, "south"); v.entree(17, Z0 - 2, "north", principale=False)


@batiment("hangar_charpente", "maritime", (38, 16, 24), niveau=1, zones=("port", "marbois"), cave=3, variantes=3,
          note="vieux hangar à charpente de bois apparente, toit crevé à l'est (poutres et bardeaux tombés, lierre), barques et filets")
def hangar_charpente(v, alea, o):
    M, K = v.meuble, v.conteneur
    BO, POT, BAR = "gold_block", "stripped_dark_oak_log", "d:bardeau_escalier"
    X0, X1, Z0, Z1 = 2, 35, 3, 19
    gros_oeuvre(v, X0, Z0, X1, Z1, 5, BO, "cobblestone", 1, None, sol="coarse_dirt")
    v.usure(X0 + 1, 0, Z0 + 1, X1 - 1, 0, Z1 - 1, "coarse_dirt", "gravel", 0.3)
    v.toit_pentes(X0, Z0, X1, Z1, 6, BAR, "x", BO, 1)
    v.usure(X0, 2, Z0, X1, 14, Z1, BO, "acacia_planks", 0.10)
    for x in range(X0, X1 + 1, 6):                                          # poteaux, entraits, poinçons et contrefiches de chaque ferme
        for z in (Z0, Z1):
            v.boite(x, 2, z, x, 5, z, POT)
        if X0 < x < X1:
            for z in (Z0 + 1, Z1 - 1):
                v.boite(x, 1, z, x, 5, z, POT)
            v.boite(x, 6, Z0 + 1, x, 6, Z1 - 1, POT + "[axis=z]")
            v.boite(x, 7, 11, x, 13, 11, "dark_oak_fence")
            for z, f in ((Z0 + 2, "north"), (Z1 - 2, "south")):
                v.pose(x, 5, z, "dark_oak_stairs[facing=%s,half=top]" % f)
            for z in (5, 8, 14, 17):
                for y in range(7, 14):
                    if not v.libre(x, y, z):
                        break
                    v.pose(x, y, z, "dark_oak_fence")
    # grandes portes coulissantes au sud et aux deux pignons
    for x in (9, 21):
        v.boite(x - 1, 1, Z1, x + 4, 5, Z1, POT); v.boite(x, 1, Z1, x + 3, 4, Z1, AIR); v.boite(x - 1, 5, Z1, x + 4, 5, Z1, POT + "[axis=x]")
        v.boite(x + (4 if x == 9 else -4), 1, Z1 + 1, x + (6 if x == 9 else -2), 4, Z1 + 1, "mangrove_planks")
    v.boite(X0, 1, 9, X0, 4, 13, AIR); v.boite(X0, 5, 8, X0, 5, 14, POT + "[axis=z]"); v.boite(X0, 1, 8, X0, 4, 8, POT); v.boite(X0, 1, 14, X0, 4, 14, POT)
    v.porte(17, 1, Z0, "d:porte_grange", "north")
    for x in (5, 11, 23, 29):
        fenetre(v, x, 3, Z0, "north", 2, 2, None)
    # toit crevé : un trou de forme irrégulière, une ferme cassée, le tas de débris dessous, le lierre qui descend
    for x in range(24, 33):
        for z in range(9, 19):
            d = ((x - 28) / 4.2) ** 2 + ((z - 14) / 4.6) ** 2 + 0.35 * math.sin(x * 1.7 + z * 0.9)
            for y in range(6, 15):
                n = v.nom_de(x, y, z)
                if d < 1 and ("bardeau" in n or (y > 6 and "dark_oak" in n)):
                    v.pose(x, y, z, AIR)
    for z in range(12, 17):
        v.pose(26, 6, z, AIR)
    for k, (x, y, z, e) in enumerate(((26, 1, 13, POT + "[axis=z]"), (26, 1, 14, POT + "[axis=z]"), (26, 2, 15, POT + "[axis=z]"), (26, 3, 16, POT + "[axis=z]"), (26, 4, 17, POT + "[axis=z]"), (27, 1, 14, "d:bardeau"), (28, 1, 13, "d:bardeau"), (28, 1, 14, "d:bardeau_escalier[facing=east]"),
                                      (28, 1, 15, "d:bardeau_escalier[facing=north]"), (29, 1, 14, "d:bardeau"), (29, 2, 14, "d:bardeau_dalle"), (30, 1, 13, "d:bardeau_dalle"), (27, 1, 12, "d:bardeau_dalle"), (30, 1, 16, "dark_oak_slab"), (25, 1, 16, "d:bardeau_dalle"), (29, 1, 12, "dark_oak_slab"))):
        v.pose(x, y, z, e)
    v.pose(32, 7, 14, "d:bardeau_dalle")                                   # un morceau de toit resté sur l'entrait
    v.pose(27, 1, 16, "d:gravats[taille=moyen]"); v.pose(31, 1, 14, "d:gravats[taille=petit]"); v.pose(28, 2, 13, "d:bardeau_dalle")
    for x, y0 in ((24, 4), (31, 3), (33, 5)):
        for y in range(y0, 7):
            if v.libre(x, y, Z1 + 1):
                v.pose(x, y, Z1 + 1, "vine[north=true]")
    for x, z in ((29, 11), (27, 10), (30, 15), (28, 11), (25, 12)):
        v.pose(x, 1, z, "fern") if v.libre(x, 1, z) else None
    # demi-étage à l'ouest : grenier à voiles, accessible par un escalier
    v.boite(3, 5, 4, 7, 5, 18, "spruce_planks") ; v.volee(8, 1, 5, "south", 5, "spruce_stairs", 1, None); v.boite(8, 5, 10, 8, 5, 18, "spruce_planks")
    R = Repere(v, 0, 0, 0); R.rambarde({(8, 6, z): "e" for z in range(11, 19) if v.libre(8, 6, z)}); R.rambarde({(7, 6, z): "e" for z in range(5, 10) if v.libre(7, 6, z)})
    K(4, 6, 6, "t2_caisse_peche", "south"); K(6, 6, 16, "t2_malle", "north"); K(4, 6, 12, "t3_coffre_chasse", "east"); M(5, 6, 14, "filet_peche", "south"); K(4, 6, 16, "t2_materiel_camping", "east")
    # barques, filets, atelier de voilerie
    canot(v, 12, 1, 7, 7, "x", "spruce"); canot(v, 13, 1, 13, 6, "x", "acacia")
    M(4, 1, 5, "filet_peche", "south"); M(6, 1, 12, "filet_peche", "east"); M(3, 1, 16, "casier_peche", "east"); M(3, 2, 16, "casier_peche", "east"); M(3, 1, 17, "casier_peche", "east"); M(4, 1, 17, "casier_peche", "north")
    K(21, 1, 4, "t2_etabli", "south"); K(23, 1, 4, "t1_etagere_garage", "south"); K(27, 1, 4, "t1_pots_peinture", "south"); K(33, 1, 5, "t2_tonneau", "west"); K(33, 1, 7, "t2_tonneau", "west"); K(31, 1, 18, "t1_pneus", "north"); K(16, 1, 18, "t2_caisse_outils", "north"); K(10, 1, 5, "t1_jerricans", "south")
    M(19, 1, 10, "touret_cable", "south"); v.pose(12, 5, 11, "d:lampe_suspendue[taille=grand]"); v.pose(20, 5, 11, "d:lampe_suspendue[taille=grand]"); v.pose(5, 4, 11, "d:lampe_urgence")
    echanger(v, {"t2_etabli": "t3_etabli_outils", "t1_etagere_garage": "t2_etagere_atelier", "t1_pots_peinture": "t2_etagere_atelier_penchee", "t2_tonneau": ("t2_tonneau", None)})
    ranger(v, (18, 1, 7, 26, 10), ["t2_etagere_garage_tombee"], milieu=True); ranger(v, (3, 6, 5, 7, 17), ["t2_etagere_vetements_penchee"])
    fouiller(v, {"casier_peche": ("t1|t2", 2)})
    completer(v, mini=6)
    v.entree(10, Z1 + 3, "south"); v.entree(17, Z0 - 1, "north", principale=False); v.entree(X0 - 1, 11, "west", principale=False)


@batiment("entrepot_frigo", "maritime", (32, 13, 25), niveau=2, zones=("port", "gaz"), cave=3, variantes=2,
          note="entrepôt frigorifique : quais fermés, couloir isotherme, trois chambres froides (une encore gelée), machines, vestiaire")
def entrepot_frigo(v, alea, o):
    M, K = v.meuble, v.conteneur
    W, S = "d:tole_blanche", "d:beton_banche"
    X0, X1, Z0, Z1 = 1, 30, 2, 19
    gros_oeuvre(v, X0, Z0, X1, Z1, 8, W, S, 1, None, sol="d:beton_piste")
    v.murs(X0, 6, Z0, X1, 6, Z1, "d:panneau_polaire_gris"); v.murs(X0, 8, Z0, X1, 8, Z1, S); v.murs(X0, 9, Z0, X1, 9, Z1, "d:beton_banche_dalle")
    v.boite(X0 + 1, 7, Z0 + 1, X1 - 1, 7, Z1 - 1, "d:panneau_polaire_blanc"); v.boite(X0 + 1, 8, Z0 + 1, X1 - 1, 8, Z1 - 1, "gravel")
    # quai fermé au sud : sas en saillie, quatre portes à butoirs, auvent
    v.boite(X0, 0, Z1 + 1, X1, 0, Z1 + 4, S); v.boite(X0, -2, Z1 + 1, X1, -1, Z1 + 4, S)
    for k, x in enumerate((4, 10, 16, 22)):
        v.boite(x - 1, 1, Z1 + 1, x + 3, 5, Z1 + 1, "d:panneau_polaire_gris"); v.boite(x, 1, Z1, x + 2, 4, Z1 + 1, AIR)
        if k != 1:
            v.boite(x, 1 if k != 2 else 3, Z1 + 1, x + 2, 4, Z1 + 1, "yellow_concrete")
        for a in (x - 1, x + 3):
            v.pose(a, 1, Z1 + 2, "polished_deepslate_wall")
        v.boite(x - 1, 6, Z1 + 1, x + 3, 6, Z1 + 1, "d:tole_grise_dalle[type=top]"); v.boite(x - 1, 6, Z1 + 2, x + 3, 6, Z1 + 2, "d:tole_grise_dalle")
        v.boite(x, 0, Z1 + 4, x + 2, 0, Z1 + 4, "magenta_concrete")
    v.porte(28, 1, Z1, "d:porte_atelier", "south"); v.porte(X1, 1, 5, "d:porte_atelier", "east")
    for z in (8, 11):
        fenetre(v, X1, 2, z + 1, "east", 2, 2, None)
    # dedans : couloir de réception devant, trois chambres derrière, machines et vestiaire à l'est
    I = "d:panneau_polaire_blanc"
    v.boite(X0 + 1, 1, 12, 23, 6, 12, I); v.boite(8, 1, Z0 + 1, 8, 6, 11, I); v.boite(16, 1, Z0 + 1, 16, 6, 11, I); v.boite(24, 1, Z0 + 1, 24, 6, Z1 - 1, I); v.boite(25, 1, 7, X1 - 1, 6, 7, "white_concrete"); v.boite(25, 1, 13, X1 - 1, 6, 13, "white_concrete")
    v.boite(X0 + 1, 5, Z0 + 1, 23, 5, 11, I)                                # plafond bas des chambres
    combles(v, X0 + 1, 6, Z0 + 1, 23, 6, 11)
    for k, x in enumerate((4, 12, 20)):
        v.boite(x - 1, 1, 12, x + 2, 3, 12, "d:panneau_polaire_gris"); v.porte_double(x + 1, 1, 12, "d:porte_chambre_froide", "south", ouverte=k != 1)
    v.porte(24, 1, 16, "d:porte_atelier", "west", ouverte=True); v.porte(27, 1, 13, "d:porte_motel", "south"); v.porte(28, 1, 7, "d:porte_motel", "south", ouverte=True)
    for x in range(2, 24):
        for z in range(3, 12):
            if x not in (8, 16):
                v.pose(x, 0, z, "d:tole_larmee")
    # chambre 1 : dégelée, caisses renversées ; chambre 2 : gelée ; chambre 3 : viande et rails à crochets
    for x, z in ((2, 3), (3, 3), (2, 4), (4, 3), (6, 3), (7, 4), (7, 3)):
        for y in range(1, 2 + int(alea.integers(0, 3))):
            v.pose(x, y, z, "terracotta" if alea.random() < 0.5 else "orange_wool")
    K(2, 1, 6, "t1_cagettes_marche", "east"); K(2, 1, 8, "t2_glaciere", "east"); K(7, 1, 7, "t2_congelateur_coffre", "west"); K(7, 1, 10, "nourriture3_loot_nourriture_1", "west"); M(5, 1, 7, "cartons_eventres", "south"); v.pose(4, 4, 6, "d:lampe_urgence")
    for x in range(9, 16):
        for z in range(3, 12):
            r = alea.random()
            if v.libre(x, 1, z) and not (11 <= x <= 13 and z > 5):
                v.pose(x, 1, z, "snow[layers=%d]" % int(alea.integers(1, 4))) if r < 0.7 else None
            if r < 0.18:
                v.pose(x, 4, z, "d:stalactite[pose=plafond,taille=%s]" % ("petit" if r < 0.1 else "moyen")) if v.libre(x, 4, z) else None
    for x, z, h in ((9, 3, 3), (10, 3, 2), (15, 3, 3), (15, 4, 2), (9, 4, 1)):
        for y in range(1, 1 + h):
            v.pose(x, y, z, "d:glace_sale" if (x + y) % 2 else "d:neige_tassee")
    for p, n, f in (((12, 1, 3), "nourriture4_loot_nourriture_3", "south"), ((9, 1, 8), "t2_congelateur_coffre", "east"), ((15, 1, 9), "nourriture3_loot_nourriture_2", "west"), ((15, 1, 7), "t3_glaciere_gibier", "west")):
        for a in (0, 1):
            q = (p[0], 1, p[2] + (a if n == "t2_congelateur_coffre" and f == "west" else -a if n == "t2_congelateur_coffre" else 0))
            if v.nom_de(*q).startswith("minecraft:snow["):
                v.pose(*q, AIR)
        K(*p, n, f)
    v.pose(12, 4, 8, "d:lampe_urgence") if v.libre(12, 4, 8) else None
    for z in (4, 7, 10):
        v.boite(17, 4, z, 23, 4, z, "d:tole_larmee_dalle[type=top]")
        for x in (18, 20, 22):
            if alea.random() < 0.7:
                v.pose(x, 3, z, "chain")
                if alea.random() < 0.6:
                    v.pose(x, 2, z, "bone_block")
    K(17, 1, 3, "t2_caisse_bouteilles", "south"); K(23, 1, 3, "nourriture2_loot_nourriture_4", "west"); K(23, 1, 8, "t2_caisse_lait", "west"); v.pose(20, 4, 5, "d:lampe_urgence")
    # réception : tapis, transpalette, piles de cagettes
    for x in range(9, 15):
        M(x, 1, 15, "convoyeur", "east")
    for x, y, z in ((3, 1, 14), (3, 2, 14), (4, 1, 14), (18, 1, 14), (19, 1, 14), (18, 2, 14)):
        v.pose(x, y, z, "terracotta" if y == 1 else "orange_wool")
    K(2, 1, 17, "t1_cagettes_marche", "east"); K(6, 1, 13, "t1_palette_cartons", "south"); K(22, 1, 14, "t2_bac_rangement", "west"); K(16, 1, 18, "t3_caisse_douane", "north")
    for y in range(2, 6):
        v.pose(8, y, 13, "d:gaine_calorifugee[up=true,down=true]"); v.pose(16, y, 13, "d:gaine_calorifugee[up=true,down=true]")
    for x in range(3, 24):
        v.pose(x, 6, 14, "d:gaine_calorifugee[east=true,west=true]")
    for x in (6, 14, 21):
        v.pose(x, 6, 16, "d:neon_plafonnier") if x != 14 else v.pose(x, 6, 16, "d:neon_decroche")
    # machines, bureau, vestiaire
    M(26, 1, 3, "moteur_diesel", "south")
    M(29, 1, 3, "armoire_electrique_ouverte", "west"); M(25, 1, 6, "pompe_industrielle", "north"); M(28, 1, 3, "vanne_volant", "south"); K(29, 1, 6, "t2_caisse_outils", "west") if v.libre(29, 1, 6) else None; v.pose(27, 6, 5, "d:lampe_urgence")
    M(26, 1, 12, "bureau_travail", "north"); M(27, 1, 11, "chaise_bureau", "south"); K(25, 1, 8, "t1_classeur_metal", "south"); M(29, 1, 9, "classeur_ouvert", "west"); M(26, 1, 10, "papiers_au_sol", "north"); v.pose(27, 6, 10, "d:lampe_suspendue[taille=moyen]")
    K(25, 1, 14, "t1_vestiaire", "south"); K(29, 1, 14, "t1_vestiaire", "west"); M(29, 1, 16, "lavabo_colonne", "west"); M(29, 1, 17, "toilettes", "west"); K(25, 1, 18, "t3_extincteurs", "north"); v.pose(27, 6, 16, "d:lampe_urgence")
    # toit : groupes froids, gaines, échelle
    for x, z in ((5, 6), (12, 6), (19, 6), (12, 14)):
        for dx, dz, p in ((0, 0, "no"), (1, 0, "ne"), (0, 1, "so"), (1, 1, "se")):
            v.pose(x + dx, 9, z + dz, "d:grand_groupe_ventilation[partie=%s]" % p)
    for z in range(8, 14):
        v.pose(12, 9, z, "d:gaine_calorifugee[north=true,south=true]")
    for y in range(1, 9):
        v.pose(X1 + 1, y, 16, "d:echelle_jaune[facing=east]")
    # façade nord : poteaux de béton, groupes froids au sol, collecteur et descentes, bandeau de petites vitres
    for x in range(X0, X1 + 1, 5):
        v.boite(x, 0, Z0 - 1, x, 7, Z0 - 1, S); v.pose(x, 8, Z0 - 1, "d:beton_banche_dalle"); v.boite(x, -3, Z0 - 1, x, -1, Z0 - 1, S)
    for x in range(X0 + 2, X1 - 1, 5):
        v.boite(x, 4, Z0, x + 1, 4, Z0, "glass_pane") if x < 22 else None
    for x in (7, 12, 22):
        v.boite(x, 0, 0, x + 1, 0, 1, S)
        for dx, dz, p in ((0, 0, "no"), (1, 0, "ne"), (0, 1, "so"), (1, 1, "se")):
            v.pose(x + dx, 1, dz, "d:grand_groupe_ventilation[partie=%s]" % p)
        v.boite(x, 2, 1, x, 5, 1, "d:gros_tuyau_gris")
    v.boite(X0, 5, 0, X1, 5, 0, "d:gros_tuyau_gris"); v.boite(X1, 1, 0, X1, 4, 0, "d:gros_tuyau_gris"); v.boite(7, 5, 1, 7, 5, 1, "d:gros_tuyau_gris")
    v.pose(18, 1, 1, "d:pneu[axis=y]"); v.pose(28, 1, 1, "d:gravats[taille=petit]")
    v.pose(X1, 9, 16, AIR); K(26, 9, 10, "t2_sac_randonnee", "south"); v.usure(X0, 1, Z0, X1, 5, Z1, W, "d:tole_blanche_givree", 0.05)
    # la première chambre froide est la pièce « signature » : rayonnages de conserves, un penché, un au sol
    echanger(v, {"t1_cagettes_marche": (None, "t1_cagettes_marche"), "nourriture3_loot_nourriture_1": None, "t2_congelateur_coffre": (None, "t2_congelateur_coffre"), "t1_vestiaire": ("t2_casiers_ecole_ouverts", None), "t2_glaciere": None})
    ranger(v, (2, 1, 3, 7, 11), ["nourriture3_etagere_conserves", "nourriture3_etagere_conserves_penchee", "nourriture2_etagere_conserves"]); ranger(v, (2, 1, 3, 7, 11), ["nourriture2_etagere_conserves_tombee"], milieu=True)
    fouiller(v, {"bureau_travail": "t2", "classeur_ouvert": "t2", "armoire_electrique_ouverte": "t3", "cartons_eventres": "t1"})
    eclairer(v, (2, 1, 3, 29, 6, 18), "d:lampe_urgence", 6, 8)
    v.entree(11, Z1 + 4, "south"); v.entree(X1 + 1, 5, "east", principale=False)


@batiment("halle_poissons", "maritime", (30, 16, 22), niveau=1, zones=("port", "tcherno"), cave=3, variantes=2,
          note="halle aux poissons : arcades de brique claire, charpente d'acier, lanterneau vitré, étals carrelés, criée en gradins, glacière")
def halle_poissons(v, alea, o):
    M, K = v.meuble, v.conteneur
    BR, P = "red_terracotta", "stone_bricks"
    X0, X1, Z0, Z1 = 2, 27, 2, 17
    gros_oeuvre(v, X0, Z0, X1, Z1, 6, BR, P, 1, P, harpe=False, sol="smooth_quartz")
    v.murs(X0, 6, Z0, X1, 6, Z1, P)
    v.usure(X0 + 1, 0, Z0 + 1, X1 - 1, 0, Z1 - 1, "smooth_quartz", "smooth_stone", 0.15)
    # arcades au sud (cinq) et sur les pignons, en plein cintre
    def arche(x, z, f, l=3, h=4, ferme=None):
        rx = 1 if f in ("south", "north") else 0
        rz = 1 - rx
        for i in range(l):
            for y in range(1, h + 1):
                v.pose(x + rx * i, y, z + rz * i, AIR if ferme is None or y > ferme else "pink_wool")
        e = "stone_brick_stairs[facing=%s,half=top]"
        v.pose(x, h, z, e % ("west" if rx else "north")); v.pose(x + rx * (l - 1), h, z + rz * (l - 1), e % ("east" if rx else "south"))
        for i in range(-1, l + 1):
            v.pose(x + rx * i, h + 1, z + rz * i, P)
        for y in range(2, h + 1):
            v.pose(x - rx, y, z - rz, P); v.pose(x + rx * l, y, z + rz * l, P)
    for k, x in enumerate((3, 8, 13, 18, 23)):
        arche(x, Z1, "south", 3, 4, 4 if k == 3 else None)
    for z in (5, 11):
        arche(X0, z, "west", 3, 4, None if z == 11 else 3)
    # toit d'ardoise, lanterneau vitré sur toute la longueur
    v.toit_pentes(X0, Z0, X1, Z1, 7, "deepslate_tile_stairs", "x", BR, 1)
    for x in range(X0 + 2, X1 - 1):
        for z in range(7, 13):
            for y in range(11, 16):
                if "deepslate_tile" in v.nom_de(x, y, z):
                    v.pose(x, y, z, AIR)
    for x in range(X0 + 1, X1):
        b = x in (X0 + 1, X1 - 1)
        for z in (7, 12):
            for y in (12, 13):
                v.pose(x, y, z, P if b else "d:verriere")
        v.boite(x, 11, 7, x, 11, 7, P); v.boite(x, 11, 12, x, 11, 12, P)
        for z in range(8, 12):
            v.boite(x, 11, z, x, 13, z, BR if b else AIR)
        v.pose(x, 14, 6, "deepslate_tile_slab"); v.pose(x, 14, 13, "deepslate_tile_slab")
        for z in range(7, 13):
            v.pose(x, 14, z, "deepslate_tiles")
        v.boite(x, 15, 8, x, 15, 11, "deepslate_tile_slab")
    # colonnes de fonte et fermes
    for x in (7, 12, 17, 22):
        for z in (6, 13):
            v.boite(x, 1, z, x, 9, z, FER)
        v.boite(x, 7, Z0 + 1, x, 7, Z1 - 1, "d:tole_larmee_dalle[type=top]")
    # arrière : glacière, bureau de la criée, sanitaires, contre le mur nord
    C = "smooth_quartz"
    v.boite(3, 1, 7, 8, 4, 7, C); v.boite(8, 1, 3, 8, 4, 7, C); v.boite(3, 5, 3, 8, 5, 7, C); v.porte(6, 1, 7, "d:porte_chambre_froide", "south", ouverte=True)
    v.boite(21, 1, 7, 26, 4, 7, C); v.boite(21, 1, 3, 21, 4, 7, C); v.boite(21, 5, 3, 26, 5, 7, C); v.porte(23, 1, 7, "d:porte_motel", "south"); v.boite(25, 2, 7, 25, 3, 7, "glass_pane")
    combles(v, 3, 6, 3, 8, 8, 7); combles(v, 21, 6, 3, 26, 8, 7)
    v.porte(15, 1, Z0, "d:porte_atelier", "north")
    for x in (10, 18):
        fenetre(v, x + 1, 3, Z0, "north", 2, 2, None, "glass_pane", None, P)
    for z in (4,):
        fenetre(v, X1, 2, z + 1, "east", 2, 2, None, "glass_pane", None, P)
    for x in (7, 12, 17, 22):                                               # chaînages du mur nord, au droit des colonnes
        v.boite(x, 1, Z0, x, 6, Z0, P)
    # étals carrelés : deux rangées, glace et cagettes
    for z in (10, 14):
        for x in list(range(4, 7)) + list(range(9, 12)) + list(range(18, 21)) + list(range(23, 26)):
            v.pose(x, 1, z, "quartz_bricks"); r = alea.random()
            v.pose(x, 2, z, "snow[layers=2]" if r < 0.45 else "smooth_quartz_slab" if r < 0.7 else AIR)
    K(12, 1, 10, "t1_cagettes_marche", "south"); K(7, 1, 14, "t1_cagettes_marche", "south"); K(21, 1, 14, "t1_etal_marche", "south"); K(26, 1, 10, "t2_glaciere", "west"); M(5, 2, 10, "casier_peche", "south") if v.libre(5, 2, 10) else None; K(17, 1, 10, "t2_seau", "south"); M(3, 1, 12, "table_renversee", "east") if v.libre(3, 1, 11) else None; K(26, 1, 13, "t1_poubelle_metal", "west")
    # criée : trois gradins au nord, au milieu, face au tableau
    for i, z in enumerate((5, 4, 3)):
        for x in range(10, 20):
            for y in range(1, 1 + i):
                v.pose(x, y, z, "spruce_planks")
            v.pose(x, 1 + i, z, "spruce_slab")
    for x in (14, 15, 16):
        for i, z in enumerate((5, 4, 3)):
            v.boite(x, 1, z, x, 4, z, AIR)
    v.pose(18, 4, 3, "d:horloge_gare[facing=south]") if v.libre(18, 4, 3) else None
    # glacière et bureau
    K(3, 1, 3, "t2_congelateur_coffre", "south"); K(7, 1, 3, "nourriture3_loot_nourriture_1", "west"); K(3, 1, 5, "nourriture2_loot_nourriture_4", "east"); v.pose(5, 1, 3, "d:glace_sale"); v.pose(5, 2, 3, "d:neige_tassee"); v.pose(5, 4, 5, "d:lampe_urgence")
    M(25, 1, 4, "bureau_travail", "west"); M(24, 1, 4, "chaise_bureau", "east"); K(22, 1, 3, "t1_classeur_metal", "south"); K(26, 1, 6, "t2_sacoche", "west"); M(23, 1, 5, "papiers_au_sol", "south"); v.pose(24, 4, 5, "d:lampe_suspendue[taille=petit]")
    for x in (10, 19):
        v.pose(x, 6, 12, "d:lampe_suspendue[taille=grand]")
    v.boite(X0, 0, Z1 + 1, X1, 0, Z1 + 3, "cobblestone"); v.boite(X0, -2, Z1 + 1, X1, -1, Z1 + 3, P)
    M(7, 1, Z1 + 2, "casier_peche", "south"); M(17, 1, Z1 + 2, "jardiniere", "south"); K(27, 1, Z1 + 2, "t1_bac_roulant", "south")
    echanger(v, {"nourriture2_loot_nourriture_4": None, "t2_sacoche": None, "t1_classeur_metal": "t2_classeur_ouvert"})
    ranger(v, (3, 1, 3, 7, 6), ["nourriture2_vitrine_refrigeree"]); ranger(v, (22, 1, 3, 26, 6), ["t2_etagere_archives_penchee"]); ranger(v, (3, 1, 8, 26, 16), ["nourriture3_vitrine_refrigeree", "nourriture1_etal_bois"]) ; ranger(v, (3, 1, 11, 26, 13), ["nourriture2_etal_bois"], milieu=True)
    fouiller(v, {"bureau_travail": "t2", "casier_peche": "t1"})
    v.entree(14, Z1 + 3, "south"); v.entree(15, Z0 - 1, "north", principale=False)
    abimer(v, o, (20, 6, 3), (27, 1, 9, "east", 4, 4), "north")


@batiment("atelier_naval", "maritime", (26, 19, 38), niveau=2, zones=("port",), cave=4, variantes=1, unique=True,
          note="chantier naval : coque en construction sur sa cale (membrures et premiers bordés), pont roulant, menuiserie, forge ; façade sud ouverte vers l'eau")
def atelier_naval(v, alea, o):
    M, K = v.meuble, v.conteneur
    B, P, ST = "d:bardage_gris", "stone_bricks", "stripped_spruce_log"
    X0, X1, Z0, Z1 = 2, 23, 2, 30
    gros_oeuvre(v, X0, Z0, X1, Z1, 9, B, P, 1, None, sol="d:beton_banche")
    v.toit_pentes(X0, Z0, X1, Z1, 10, "d:tole_grise_escalier", "z", B, 1, pente=0.5)
    combles(v, X0 + 1, 12, Z0 + 1, X1 - 1, 18, Z1 - 1)
    for z in range(Z0, Z1 + 1, 7):                                          # portiques d'acier
        for x in (X0 + 1, X1 - 1):
            v.boite(x, 1, z, x, 9, z, FER) if z not in (Z0, Z1) else None
        v.boite(X0 + 1, 9, z, X1 - 1, 9, z, "d:tole_larmee_dalle[type=top]") if z not in (Z0, Z1) else None
    # façade sud grande ouverte, portes coulissantes rangées sur les côtés, fronton vitré
    v.boite(X0 + 4, 1, Z1, X1 - 4, 8, Z1, AIR); v.boite(X0 + 3, 9, Z1, X1 - 3, 9, Z1, "d:tole_larmee")
    for x in (X0 + 6, X0 + 9, X0 + 12):
        v.boite(x, 11, Z1, x + 1, 12, Z1, "glass_pane")
    for z in (6, 12, 19, 25):
        fenetre(v, X0, 5, z, "west", 3, 2, None); fenetre(v, X1, 5, z + 2, "east", 3, 2, None)
    v.porte(X0, 1, 9, "d:porte_atelier", "west"); v.porte(12, 1, Z0, "d:porte_atelier", "north")
    # cale : fosse en pente douce vers l'eau, rails et tins
    for z in range(9, 38):
        y = 0 if z < 24 else -((z - 21) // 4)
        for x in range(8, 18):
            v.boite(x, -4, z, x, y, z, "d:beton_banche"); v.vide(x, y + 1, z, x, max(0, y + 1), z)
        for x in (10, 15):
            v.pose(x, y, z, "polished_deepslate")
        if z > Z1:
            for x in (7, 18):
                v.boite(x, -4, z, x, 0, z, P)
    v.boite(8, -3, 37, 17, -3, 37, "water")                                # la mer remonte sur le bas de la cale
    # coque en construction : quille, étambot, membrures tous les deux blocs, trois virures de bordé posées en bas
    L, BB, H = 24, 8.6, 6
    demi, bord = gabarit(L, BB, H, av=2.0, ar=0.5, elan=0.14, tableau=0.6, fin_av=0.48, fin_ar=0.32)
    C = Coque(L, demi, bord, 99, haut=("spruce_planks", "spruce_stairs"), bas=("spruce_planks", "spruce_stairs"), lisere=None)
    D = Brouillon(); cr = C.poser(D, 0)
    XQ, YQ, ZQ = 12, 2, 5                                                  # étrave vers l'eau (sud)
    for (x, y, z), e in D.b.items():
        if (x, y, z) in cr or e in ("", AIR):
            continue
        couple = x % 2 == 0
        garde = couple or y <= 1 or (y == 2 and x < 17) or (y == 3 and x < 9) or x >= L - 2
        if not garde:
            continue
        m = "stripped_spruce_log" if couple and y > 1 else e
        if "_stairs" in e:                                                 # tourné d'un quart : +x devient +z
            f = {"east": "south", "south": "west", "west": "north", "north": "east"}
            m = re.sub(r"facing=(\w+)", lambda q: "facing=" + f[q.group(1)], e)
        q = (XQ - z, YQ + y, ZQ + x)
        if v.dedans(*q):
            v.pose(*q, m)
    for z in range(ZQ + 1, ZQ + L - 2, 3):                                  # tins sous la quille, étais
        v.pose(XQ, 1, z, "dark_oak_planks"); v.pose(XQ - 4, 1, z, "dark_oak_fence"); v.pose(XQ + 4, 1, z, "dark_oak_fence"); v.pose(XQ - 4, 2, z, "dark_oak_fence"); v.pose(XQ + 4, 2, z, "dark_oak_fence")
    v.pose(XQ, YQ + 6, ZQ, "spruce_fence")                                 # jambette restée debout sur le tableau arrière
    # échafaudage à l'ouest de la coque, avec escalier
    for z in range(9, 25):
        v.pose(6, 5, z, "spruce_slab[type=top]"); v.pose(7, 5, z, "spruce_slab[type=top]")
        if z % 4 == 1:
            v.boite(6, 1, z, 6, 4, z, "spruce_fence")
    for i in range(5):
        v.boite(6, 1, 8 - 4 + i, 6, i, 8 - 4 + i, "spruce_planks") if i else None
        v.pose(6, 1 + i, 4 + i, "spruce_stairs[facing=south]")
    R = Repere(v, 0, 0, 0); R.rambarde({(6, 6, z): "w" for z in range(9, 25)}); R.rambarde({(6, 6, 24): "ws", (7, 6, 24): "s"})
    # pont roulant
    for z in range(4, 29):
        v.pose(X0 + 1, 8, z, "polished_deepslate_slab[type=top]") if v.libre(X0 + 1, 8, z) else None; v.pose(X1 - 1, 8, z, "polished_deepslate_slab[type=top]") if v.libre(X1 - 1, 8, z) else None
    v.boite(X0 + 2, 8, 21, X1 - 2, 8, 22, "yellow_terracotta"); combles(v, X0 + 1, 9, 21, X1 - 1, 11, 22); v.boite(13, 5, 21, 13, 7, 21, "chain"); v.pose(13, 4, 21, "d:crochet_grue")
    # menuiserie à l'est : établis, scie, piles de bois ; forge et peinture au nord
    for z, l in ((8, 5), (14, 6)):
        for i in range(l):
            for y in range(1, 3 if i % 2 else 4):
                v.pose(21, y, z + i, "stripped_oak_log[axis=z]" if y == 1 else "oak_slab" if y == 3 else "oak_planks")
    K(22, 1, 20, "t2_etabli", "west"); K(22, 1, 25, "t2_servante", "west"); K(20, 1, 3, "t1_etagere_garage", "south"); K(8, 1, 3, "t1_etagere_garage", "south"); K(18, 1, 3, "t1_pots_peinture", "south"); K(17, 1, 3, "t2_caisse_outils", "south"); K(22, 1, 28, "t1_jerricans", "west")
    M(19, 1, 26, "table_metal", "west"); M(19, 1, 27, "touret_cable", "west"); M(3, 1, 4, "poele_a_bois_arctique", "east"); K(3, 1, 13, "t2_tonneau", "east"); K(3, 1, 21, "t1_palette_cartons", "east"); K(4, 1, 27, "t3_extincteurs", "north"); K(7, 6, 11, "t3_caisse_cartouches", "south"); K(7, 6, 20, "t2_sac_randonnee", "west"); M(4, 1, 24, "filet_peche", "east")
    v.boite(3, 1, 6, 4, 1, 6, "d:tas_charbon[taille=moyen]") if v.libre(3, 1, 6) else None
    for x, z in ((8, 12), (17, 12), (8, 26), (17, 26)):
        v.pose(x, 8, z, "d:lampe_suspendue[taille=grand]")
    echanger(v, {"t2_etabli": "t3_etabli_outils", "t1_etagere_garage": ("t2_etagere_atelier", "t3_etagere_atelier_penchee"), "t1_palette_cartons": "t2_etabli_outils"})
    ranger(v, (18, 1, 3, 22, 29), ["t2_etagere_atelier"]); ranger(v, (18, 1, 20, 22, 29), ["t2_etagere_atelier_tombee"], milieu=True)
    completer(v, mini=6)
    v.entree(5, Z1 + 1, "south"); v.entree(X0 - 1, 9, "west", principale=False); v.entree(12, Z0 - 1, "north", principale=False)
    v.vide(3, 1, Z1, 5, 3, Z1) ; v.boite(3, 0, Z1 + 1, 6, 0, Z1 + 2, "d:beton_banche")
