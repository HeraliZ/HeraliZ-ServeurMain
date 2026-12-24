"""La pointe du phare : le phare (47 de haut, colimaçon, chambre de veille, lanterne), la maison du gardien, la remise à bateaux."""
import math

from registre import batiment
from _maritime import AIR, VEC, OPP, Repere, anneau, canot, cheminee, colimacon, fenetre, garde_ronde, gros_oeuvre, lucarne, rond, vers_centre
from _lumiere import eclairer as completer
from _maritime_meubles import echanger, eclairer, fouiller, ranger

BLANC, USE, ROUGE, PIERRE = "d:enduit_blanc", "d:enduit_blanc_use", "purple_concrete", "stone_bricks"


@batiment("phare", "maritime", (21, 50, 23), niveau=2, zones=("phare",), cave=4, unique=True, variantes=1, note="phare de 47 m : hall, colimaçon, chambre des gardiens, veille, lanterne et galerie")
def phare(v, alea, o):
    cx, cz = 10, 11
    ANG = {"east": 0, "south": 90, "west": 180, "north": 270}
    fut = lambda y: 7.4 if y <= 3 else 6.4 if y <= 18 else 5.4  # noqa: E731  rayon extérieur
    def dedans(y):                                                         # rayon intérieur ; 3.45 : la cage de l'escalier seule
        return 5.4 if 1 <= y <= 4 or 15 <= y <= 17 else 4.45 if 31 <= y <= 35 else 3.45 if 5 <= y <= 30 else 0
    for y in range(-4, 37):
        cr = rond(cx, cz, dedans(y)) if y >= 1 and y < 36 else set()
        ext = anneau(cx, cz, fut(y))
        for x, z in rond(cx, cz, fut(y)):
            if (x, z) in cr:
                v.pose(x, y, z, AIR)
            elif (x, z) in ext or y <= 3:
                v.pose(x, y, z, "smooth_stone" if y == 0 and (x, z) not in ext else PIERRE if y <= 3 else ROUGE if 9 <= y <= 13 or 24 <= y <= 28 else BLANC)
            else:
                v.pose(x, y, z, "oak_planks" if y in (14, 30) else "white_concrete" if y > 3 else PIERRE)
    for y, r in ((3, 6.4), (19, 5.4)):                                     # glacis du socle, cordon du retrait
        for x, z in rond(cx, cz, r + 1) - rond(cx, cz, r):
            v.pose(x, y, z, "stone_brick_stairs[facing=%s]" % vers_centre(x, z, cx, cz))
    for y in (8, 14, 23, 29):                                              # filets de pierre au bord des bandes rouges
        for x, z in anneau(cx, cz, fut(y)):
            v.pose(x, y, z, PIERRE)
    v.usure(0, 4, 0, 20, 34, 22, BLANC, USE, 0.08)
    # encorbellement et galerie
    for (y, a, b) in ((34, 6.4, 5.4), (35, 7.4, 6.4)):
        for x, z in rond(cx, cz, a) - rond(cx, cz, b):
            v.pose(x, y, z, "stone_brick_stairs[facing=%s,half=top]" % vers_centre(x, z, cx, cz))
    for x, z in rond(cx, cz, 6.4) - rond(cx, cz, 5.4):
        v.pose(x, 35, z, PIERRE)
    galerie = rond(cx, cz, 7.4)
    for x, z in galerie:
        v.pose(x, 36, z, "smooth_stone")
    garde_ronde(v, galerie, 37)
    # colimaçon, du hall à la chambre de veille : une demi-marche par pas, large de deux
    F, pas, depart = 30, 8.5, 100 - (30 / 8.5) * 360 % 360
    for y in range(1, F):
        for x, z in rond(cx, cz, 1.0):
            v.pose(x, y, z, PIERRE)
    H = colimacon(v, cx, cz, 1, F + 1, pas, 1.2, 3.45, "stone_brick_slab", PIERRE, depart)
    ouvert = {k for k, l in H.items() if F + 1 - 2.7 < max(l) < F + 0.4}
    for x, z in rond(cx, cz, 4.45):
        if (x, z) not in ouvert and not (max(H.get((x, z), [0])) > F + 0.4):
            v.pose(x, F, z, "oak_planks")
    for k in ouvert:                                                       # garde-corps de la trémie
        for f, (a, b) in VEC.items():
            q = (k[0] + a, k[1] + b)
            if q not in ouvert and q in rond(cx, cz, 4.45) and max(H.get(q, [0])) < F and v.libre(q[0], F + 1, q[1]):
                v.pose(q[0], F + 1, q[1], "d:garde_corps[%s=true]" % OPP[f])
    # fenêtres de l'escalier : dans l'épaisseur du mur, au niveau des marches, encadrées de pierre
    def baie(y, f, prof=9):
        a, b = VEC[f]
        r = int(fut(y))
        for d in range(2, r + 1):
            for j in (0, 1):
                if math.hypot(a * d, b * d) > dedans(y + j) - 0.6:
                    v.pose(cx + a * d, y + j, cz + b * d, AIR)
        fenetre(v, cx + a * r, y, cz + b * r, f, 1, 2, cadre=PIERRE, vitre="glass_pane")
    for f, l in (("south", (23,)), ("north", (10, 20, 27)), ("east", (12, 21)), ("west", (8, 25))):
        for y in l:
            baie(y, f)
    for f in ("east", "west", "north", "south"):
        baie(15, f)
        baie(32, f)
    # du palier de veille à la lanterne : une volée droite contre le mur nord
    v.volee(cx - 4, F + 1, cz - 2, "east", 6, "stone_brick_stairs", 1, None, 3)
    v.boite(cx - 2, 36, cz - 2, cx + 1, 36, cz - 2, AIR)
    v.pose(cx + 1, 36, cz - 2, "stone_brick_stairs[facing=east]")
    # lanterne : murette, vitrage, dôme
    for x, z in anneau(cx, cz, 4.4):
        v.pose(x, 37, z, PIERRE)
        for y in (38, 39, 40):
            v.pose(x, y, z, "d:verriere")
        v.pose(x, 41, z, "polished_deepslate")
    for x, z in rond(cx, cz, 5.4) - rond(cx, cz, 4.4):
        v.pose(x, 41, z, "polished_deepslate_slab[type=top]")
    for x, z in rond(cx, cz, 4.4) - anneau(cx, cz, 4.4):
        for y in range(37, 42):
            v.pose(x, y, z, AIR)
    for y, a, b in ((42, 4.4, 3.4), (43, 3.4, 2.4), (44, 2.4, 1.3)):
        for x, z in rond(cx, cz, a) - rond(cx, cz, b):
            v.pose(x, y, z, "polished_deepslate_stairs[facing=%s]" % vers_centre(x, z, cx, cz))
        for x, z in rond(cx, cz, b):
            v.pose(x, y, z, AIR if y < 44 else "polished_deepslate")
    for x, z in rond(cx, cz, 1.0):
        v.pose(x, 45, z, "polished_deepslate" if (x, z) == (cx, cz) else "polished_deepslate_slab")
    v.pose(cx, 46, cz, "polished_deepslate_wall")
    v.pose(cx, 47, cz, "lightning_rod[facing=up]")
    v.pose(cx, 37, cz, "smooth_stone")                                     # le feu, sur son socle
    v.pose(cx, 38, cz, "u:phare_lanterne")                                 # la seule lanterne qui tourne de l'île
    v.porte(cx, 37, cz + 4, "d:porte_phare", "south", ouverte=True)
    v.pose(cx, 39, cz + 4, "d:verriere")
    # entrée au sud : porche de pierre, marches
    v.vide(cx, 1, cz + 5, cx, 2, cz + 7)
    v.boite(cx - 1, 1, cz + 8, cx + 1, 3, cz + 8, PIERRE)
    v.vide(cx, 1, cz + 8, cx, 2, cz + 8)
    v.boite(cx - 1, 3, cz + 6, cx + 1, 3, cz + 8, PIERRE)
    v.boite(cx - 1, 1, cz + 7, cx - 1, 2, cz + 7, PIERRE)
    v.boite(cx + 1, 1, cz + 7, cx + 1, 2, cz + 7, PIERRE)
    v.boite(cx - 2, 4, cz + 7, cx + 2, 4, cz + 9, "stone_brick_slab")
    v.boite(cx - 2, 0, cz + 7, cx + 2, 0, cz + 9, "smooth_stone")
    v.boite(cx - 2, -3, cz + 8, cx + 2, -1, cz + 9, PIERRE)
    v.porte(cx, 1, cz + 7, "d:porte_phare", "south")
    v.boite(cx - 1, 0, cz + 10, cx + 1, 0, cz + 10, "stone_brick_stairs[facing=north]")
    for s in (-1, 1):
        v.pose(cx + s * 2, 1, cz + 9, "stone_brick_wall")
        v.pose(cx + s * 2, 2, cz + 9, "stone_brick_wall")
        v.pose(cx + s * 2, 3, cz + 9, "stone_brick_wall")
    v.entree(cx, cz + 10, "south")
    # ---- meubles : hall (matériel et énergie)
    M, C = v.meuble, v.conteneur
    M(cx - 5, 1, cz + 1, "groupe_electrogene_polaire", "east")
    M(cx - 5, 1, cz - 1, "armoire_electrique", "east")
    C(cx + 5, 1, cz + 1, "t1_etagere_garage", "west")
    C(cx + 5, 1, cz - 1, "t1_pots_peinture", "west")
    C(cx - 3, 1, cz - 4, "t1_jerricans", "south")
    C(cx - 4, 1, cz + 3, "t2_caisse_outils", "east")
    C(cx + 4, 1, cz + 3, "t3_extincteurs", "west")
    M(cx + 2, 1, cz + 5, "extincteur_mural", "north")
    v.pose(cx + 1, 4, cz + 4, "d:lampe_urgence")
    # chambre des gardiens, à mi-hauteur : couchettes et casiers contre le mur rond
    R = Repere(v, cx, 15, cz)
    R.couchette(-4, 0, -2, "south")
    C(cx - 3, 15, cz - 4, "t1_vestiaire", "south")
    C(cx + 4, 15, cz - 3, "t2_malle", "west")
    M(cx + 4, 15, cz + 2, "table_metal", "west")
    M(cx + 4, 15, cz + 3, "chaise_bois_renversee", "west")
    C(cx - 4, 15, cz + 3, "t2_etagere_conserves", "east")
    C(cx + 3, 15, cz + 4, "nourriture2_loot_nourriture_4", "north")
    v.pose(cx - 4, 17, cz, "d:lampe_urgence")
    # chambre de veille
    M(cx - 4, 31, cz + 1, "bureau_travail", "east")
    M(cx - 3, 31, cz + 1, "chaise_bureau", "west")
    C(cx + 3, 31, cz - 3, "t3_sac_secours", "west")
    C(cx + 4, 31, cz - 1, "t3_mirador_coffre", "west")
    M(cx - 2, 31, cz + 3, "radio_militaire", "north")
    C(cx - 1, 31, cz + 4, "t2_sac_randonnee", "north")
    v.pose(cx + 2, 35, cz, "d:lampe_urgence")
    # lanterne
    C(cx + 3, 37, cz + 1, "t3_caisse_cartouches", "west")
    C(cx - 3, 37, cz + 1, "munitions1_loot_munitions_1", "east")
    echanger(v, {"t1_etagere_garage": "t2_etagere_garage_penchee", "t1_pots_peinture": "t2_etagere_garage", "t1_vestiaire": "t2_casiers_ecole_ouverts", "t2_etagere_conserves": "nourriture2_etagere_conserves_penchee", "nourriture2_loot_nourriture_4": None})
    fouiller(v, {"bureau_travail": "t3"})
    ranger(v, (cx - 4, 31, cz - 4, cx + 4, cz + 4), ["t3_classeur_ouvert"])
    eclairer(v, (cx - 5, 1, cz - 5, cx + 5, 36, cz + 5), "d:lampe_urgence", 6, 10)
    completer(v, mini=6)


@batiment("maison_gardien", "maritime", (31, 18, 27), niveau=1, zones=("phare",), cave=3, unique=True, variantes=1,
          note="maison du gardien du phare : cuisine, séjour, deux chambres, salle de bain, atelier, jardin clos de murets")
def maison_gardien(v, alea, o):
    ARD = "deepslate_tile_stairs"
    X0, X1, Z0, Z1 = 8, 24, 5, 14                                           # corps de la maison ; l'étage est dans le toit
    gros_oeuvre(v, X0, Z0, X1, Z1, 5, BLANC, PIERRE, 1, PIERRE)
    gros_oeuvre(v, 1, 7, X0, 13, 4, PIERRE, PIERRE, 1, None, sol="smooth_stone")     # atelier, à l'ouest, plus bas
    v.murs(X0, 2, Z0, X0, 5, Z1, BLANC)
    v.murs(X0, 0, Z0, X0, 1, Z1, PIERRE)
    for y in range(2, 6):
        for z in (Z0, Z1):
            v.pose(X0, y, z, PIERRE)
    v.toit_pentes(1, 7, X0 - 1, 13, 5, ARD, "x", PIERRE, 1)
    v.boite(X0 + 1, 4, Z0 + 1, X1 - 1, 4, Z1 - 1, "oak_planks")
    v.toit_pentes(X0, Z0, X1, Z1, 6, ARD, "x", BLANC, 1)
    v.usure(X0, 2, Z0, X1, 9, Z1, BLANC, USE, 0.10)
    v.boite(X0 + 1, 8, 7, X1 - 1, 8, 12, "white_concrete")                 # plafond de l'étage ; les combles perdus restent fermés
    for z, h in ((8, 9), (9, 10), (10, 10), (11, 9)):
        v.boite(X0 + 1, 9, z, X1 - 1, h, z, "")
    # cloisons du bas : cuisine | entrée | séjour
    for x in (14, 18):
        v.boite(x, 1, Z0 + 1, x, 3, Z1 - 1, "white_concrete")
    v.boite(9, 0, Z0 + 1, 13, 0, Z1 - 1, "smooth_quartz")
    # façade sud : porte bleue au milieu, fenêtres à volets
    for x in (15, 17):
        v.boite(x, 1, Z1, x, 3, Z1, PIERRE)
    v.pose(16, 3, Z1, PIERRE)
    v.porte(16, 1, Z1, "d:porte_phare", "south")
    for x in (10, 21):
        fenetre(v, x, 2, Z1, "south", 2, 2, PIERRE, volet="dark_oak_trapdoor")
    for x in (11, 23):
        fenetre(v, x, 2, Z0, "north", 2, 2, PIERRE)
    v.porte(17, 1, Z0, "d:porte_phare", "north")
    fenetre(v, X1, 2, 7, "east", 1, 2, PIERRE)
    fenetre(v, X1, 2, 12, "east", 1, 2, PIERRE)
    v.boite(14, 4, Z1 + 1, 18, 4, Z1 + 1, "deepslate_tile_slab[type=top]")   # auvent
    v.boite(14, 4, Z1 + 2, 18, 4, Z1 + 2, "deepslate_tile_slab")
    for x in (14, 18):
        v.boite(x, 1, Z1 + 2, x, 3, Z1 + 2, "dark_oak_fence")
    v.boite(14, 0, Z1 + 1, 18, 0, Z1 + 2, "stone_bricks")
    # étage : lucarnes au sud et au nord, fenêtres de pignon
    for x in (10, 20):
        lucarne(v, x, Z1, 6, 7, BLANC, ARD, 3, PIERRE)
    lucarne(v, 15, Z0, 6, 7, BLANC, ARD, 3, PIERRE, "north")
    v.boite(X1, 6, 10, X1, 7, 11, "glass_pane")
    v.boite(X0, 6, 9, X0, 7, 10, "glass_pane")
    # cloisons de l'étage : chambre | palier | salle de bain et petite chambre
    def monte(x0, z0, x1, z1):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                for y in range(5, 9):
                    if v.libre(x, y, z):
                        v.pose(x, y, z, "white_concrete")
    monte(14, Z0 + 1, 14, Z1 - 1); monte(18, Z0 + 1, 18, Z1 - 1); monte(19, 9, X1 - 1, 9)
    v.boite(19, 4, Z0 + 1, X1 - 1, 4, 8, "smooth_quartz")
    # escalier : droit, contre la cloison de la cuisine
    v.volee(15, 1, 11, "north", 4, "oak_stairs", 1, "white_concrete")
    v.boite(15, 4, 9, 15, 4, 11, AIR); v.boite(15, 5, 8, 15, 7, 11, AIR)
    R = Repere(v, 0, 0, 0)
    R.rambarde({(16, 5, 9): "w", (16, 5, 10): "w", (16, 5, 11): "w", (15, 5, 12): "n"})
    P = "d:porte_motel"                                                    # portes intérieures
    v.porte(14, 1, 12, P, "west"); v.porte(18, 1, 12, P, "east", ouverte=True); v.porte(14, 5, 7, P, "west", ouverte=True)
    v.porte(18, 5, 7, P, "east"); v.porte(18, 5, 12, P, "east", ouverte=True)
    cheminee(v, X1, 8, 0, 12, PIERRE, 1, 2)
    # ---- cuisine
    M, C = v.meuble, v.conteneur
    M(9, 1, 6, "cuisine_meuble_bas", "south"); M(10, 1, 6, "cuisine_evier", "south"); C(11, 1, 6, "t1_cuisiniere", "south"); C(12, 1, 6, "t1_element_cuisine", "south"); M(13, 1, 6, "refrigerateur_ouvert", "south")
    M(9, 3, 6, "cuisine_meuble_haut", "south"); M(12, 3, 6, "cuisine_meuble_haut", "south")
    M(10, 1, 10, "table_cuisine", "south"); M(10, 1, 11, "chaise_bois", "north"); M(12, 1, 10, "chaise_bois_renversee", "west"); M(11, 1, 9, "chaise_bois", "south")
    C(9, 1, 13, "t2_vaisselier", "north"); C(9, 1, 8, "nourriture2_loot_nourriture_4", "east")
    M(13, 2, 9, "horloge_murale", "west")
    # ---- entrée
    M(17, 1, 8, "plante_morte", "west"); C(17, 1, 10, "t1_range_chaussures", "west"); M(17, 2, 11, "cadre_mural", "west"); v.pose(16, 3, 8, "d:lampe_suspendue[taille=petit]")
    # ---- séjour : poêle, canapé, fauteuil, bibliothèque
    M(23, 1, 9, "poele_a_bois_arctique", "west"); M(20, 1, 13, "canape_use", "north"); M(20, 1, 10, "table_basse", "north"); M(22, 1, 12, "fauteuil_use", "west")
    M(19, 1, 6, "bibliotheque", "south"); C(20, 1, 6, "t2_buffet", "south");
    M(20, 1, 8, "papiers_au_sol", "north"); C(19, 1, 8, "t2_coffre_bois", "east"); v.pose(21, 3, 10, "d:lampe_suspendue[taille=petit]")
    # ---- chambre du gardien
    M(10, 5, 10, "lit_defait", "east"); M(9, 5, 11, "table_chevet", "east"); C(11, 5, 7, "t2_armoire", "south"); C(13, 5, 12, "t2_commode", "west"); C(12, 5, 7, "t1_valise_ouverte", "south"); M(13, 5, 10, "miroir_mural", "west")
    # ---- salle de bain
    M(20, 5, 6, "baignoire", "south"); M(22, 5, 6, "lavabo_colonne", "south"); M(22, 6, 6, "miroir_mural", "south"); M(23, 5, 7, "toilettes", "west"); C(20, 5, 8, "t2_trousse_secours", "north"); C(21, 5, 8, "t1_panier_linge", "north")
    # ---- petite chambre
    M(22, 5, 12, "lit_simple", "west"); M(20, 5, 10, "bureau_chambre", "south"); C(23, 5, 10, "t1_tiroir_tombe", "west"); C(19, 5, 13, "t2_valises_anciennes", "north")
    # ---- atelier
    v.vide(4, 1, 13, 5, 2, 13); v.porte_double(5, 1, 13, "d:porte_grange", "south", ouverte=True)
    v.porte(X0, 1, 10, "d:porte_atelier", "west")
    fenetre(v, 1, 2, 9, "west", 2, 1, None)
    C(3, 1, 8, "t2_etabli", "south"); C(2, 1, 8, "t1_etagere_garage", "south"); C(6, 1, 8, "t2_servante", "south"); C(2, 1, 12, "t2_outils_jardin", "east"); C(7, 1, 12, "t1_pots_peinture", "north")
    M(7, 1, 8, "touret_cable", "south"); v.pose(5, 4, 10, "d:lampe_urgence")
    # ---- jardin clos : murets de pierre sèche, portillon, allée, potager, linge
    v.boite(0, 0, 15, 30, 0, 25, "grass_block"); v.boite(26, 0, 4, 30, 0, 14, "grass_block")
    v.boite(1, 0, 14, X0 - 1, 0, 14, "grass_block"); v.boite(X1 + 1, 0, 14, 25, 0, 14, "grass_block")
    for x in range(0, 31):
        if x not in (15, 16, 17):
            v.boite(x, -1, 25, x, 1, 25, "cobblestone"); v.pose(x, 2, 25, "cobblestone_slab")
    for z in range(15, 25):
        v.boite(0, -1, z, 0, 1, z, "cobblestone"); v.pose(0, 2, z, "cobblestone_slab")
    for z in range(4, 25):
        v.boite(30, -1, z, 30, 1, z, "cobblestone"); v.pose(30, 2, z, "cobblestone_slab")
    for x in range(X1 + 1, 30):
        v.boite(x, -1, 4, x, 1, 4, "cobblestone"); v.pose(x, 2, 4, "cobblestone_slab")
    v.boite(0, 0, 14, 0, 1, 14, "cobblestone"); v.pose(0, 2, 14, "cobblestone_slab")
    v.usure(0, 0, 4, 30, 2, 25, "cobblestone", "mossy_cobblestone", 0.25)
    for x in (14, 18):
        v.boite(x, 0, 25, x, 2, 25, PIERRE); v.pose(x, 3, 25, "stone_brick_slab")
    v.boite(15, 0, 17, 17, 0, 26, "gravel"); v.usure(15, 0, 17, 17, 0, 26, "gravel", "cobblestone", 0.3)
    v.boite(19, 0, 18, 28, 0, 23, "coarse_dirt"); v.usure(19, 0, 18, 28, 0, 23, "coarse_dirt", "dirt", 0.3)
    for x in range(20, 28, 2):
        for z in range(18, 24):
            if alea.random() < 0.55:
                v.pose(x, 1, z, "fern" if alea.random() < 0.5 else "dead_bush")
    for x in range(1, 30):
        for z in range(15, 25):
            if v.libre(x, 1, z) and v.nom_de(x, 0, z).startswith("minecraft:grass_block") and alea.random() < 0.10:
                v.pose(x, 1, z, "grass")
    M(3, 1, 20, "corde_linge", "south"); M(9, 1, 17, "banc_parc", "south"); M(24, 1, 16, "bouee_cardinale", "south"); C(28, 1, 6, "t2_brouette", "west"); M(28, 1, 12, "niche_chien", "west")
    M(6, 1, 23, "barbecue", "north"); C(11, 1, 24, "t1_poubelle_metal", "north"); M(27, 1, 24, "casier_peche", "north"); M(26, 1, 24, "casier_peche", "north")
    echanger(v, {"nourriture2_loot_nourriture_4": None, "t1_element_cuisine": "nourriture1_cuisine_meuble_bas", "t1_range_chaussures": None, "t1_panier_linge": None, "t1_valise_ouverte": None, "t2_servante": None, "t1_tiroir_tombe": None,
                 "t1_poubelle_metal": None, "t2_valises_anciennes": None, "t2_etabli": "t2_etabli_outils", "t1_etagere_garage": None})
    ranger(v, (2, 1, 8, 7, 12), ["t2_etagere_atelier_penchee"])
    fouiller(v, {"refrigerateur_ouvert": "nourriture2", "cuisine_meuble_haut": ("nourriture1", 1), "bibliotheque": "t2", "table_chevet": "t2", "bureau_chambre": "t2", "niche_chien": "t2"})
    completer(v, mini=6)
    v.entree(16, 26, "south"); v.entree(17, Z0 - 1, "north", principale=False)
    v.boite(16, 0, Z0 - 2, 18, 0, Z0 - 1, "stone_bricks")


@batiment("remise_bateaux", "maritime", (13, 11, 20), niveau=1, zones=("phare", "port"), cave=3, variantes=2, note="remise à bateaux en bois sur soubassement de pierre, cale de halage (façade sud = vers l'eau)")
def remise_bateaux(v, alea, o):
    X0, X1, Z0, Z1 = 2, 10, 1, 13
    BOIS, POT = "spruce_planks", "stripped_dark_oak_log"
    gros_oeuvre(v, X0, Z0, X1, Z1, 4, BOIS, "cobblestone", 1, None, sol="cobblestone")
    for x in (X0, X1):                                                     # poteaux et sablières
        for z in (Z0, 4, 7, 10, Z1):
            v.boite(x, 2, z, x, 4, z, POT)
    v.boite(X0, 5, Z0, X1, 5, Z0, POT + "[axis=x]"); v.boite(X0, 5, Z1, X1, 5, Z1, POT + "[axis=x]")
    v.toit_pentes(X0, Z0, X1, Z1, 5, "dark_oak_stairs", "z", BOIS, 1)
    for z in (4, 7, 10):                                                   # fermes de charpente
        v.boite(X0 + 1, 5, z, X1 - 1, 5, z, POT + "[axis=x]"); v.boite(6, 6, z, 6, 8, z, "dark_oak_fence")
    v.vide(4, 1, Z1, 8, 4, Z1)                                             # grande baie vers l'eau, un vantail resté
    v.boite(3, 1, Z1, 3, 4, Z1, POT); v.boite(9, 1, Z1, 9, 4, Z1, POT); v.boite(4, 5, Z1, 8, 5, Z1, POT + "[axis=x]")
    v.porte(6, 1, Z0, "d:porte_grange", "north"); fenetre(v, X0, 2, 5, "west", 2, 1, None); fenetre(v, X1, 2, 6, "east", 2, 1, None)
    # cale de halage : deux rails sur traverses, qui descendent vers l'eau
    for k, z in enumerate(range(Z1, 20)):
        y = -(k // 3)
        for x in range(3, 10):
            v.boite(x, -3, z, x, y, z, "cobblestone")
        for x in (5, 7):
            v.pose(x, y + 1, z, "polished_deepslate_slab")
        v.vide(4, y + 1, z, 4, y + 3, z); v.vide(6, y + 1, z, 6, y + 3, z); v.vide(8, y + 1, z, 8, y + 3, z)
    for z in range(3, Z1):
        for x in (5, 7):
            v.pose(x, 1, z, "polished_deepslate_slab")
    canot(v, 6, 2, 5, 6, "z", "spruce")                                    # canot sur son ber
    for z in (6, 9):
        for x in (5, 7):
            v.pose(x, 1, z, "dark_oak_planks")
        v.pose(6, 1, z, "dark_oak_planks")
    v.conteneur(3, 1, 2, "t1_etagere_garage", "south"); v.conteneur(8, 1, 2, "t2_etabli", "south"); v.conteneur(9, 1, 5, "t2_caisse_peche", "west"); v.conteneur(3, 1, 11, "t1_pots_peinture", "east")
    v.conteneur(9, 1, 11, "t3_bouee_sauvetage", "west"); v.meuble(3, 1, 7, "filet_peche", "east"); v.meuble(9, 1, 8, "casier_peche", "west"); v.meuble(9, 2, 8, "casier_peche", "west")
    v.meuble(3, 1, 9, "touret_cable", "east"); v.pose(6, 4, 7, "d:lampe_urgence")
    echanger(v, {"t2_etabli": "t2_etabli_outils"}); fouiller(v, {"casier_peche": ("t1", 1)})
    v.entree(6, Z0 - 1, "north", principale=False); v.entree(6, Z1 + 1, "south")
