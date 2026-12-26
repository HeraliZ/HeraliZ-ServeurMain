"""Le cargo échoué : caboteur de 56 blocs, couché sur le sable, proue vers l'est ; terre au sud, mer au nord et derrière la poupe.

Histoire : la tempête l'a jeté à la côte ; l'équipage a pris la chaloupe de tribord, l'autre pend encore à ses bossoirs. Un mât de charge est tombé en travers du
pavois. On entre par la déchirure de la coque (sud) ou par l'échelle de pilote (nord). Cale, machine, cabines, carré, passerelle, tout se visite."""
import math

from registre import batiment
from _maritime import AIR, Brouillon, Coque, Repere, cloison, liss, mouiller, pont
from _lumiere import eclairer as completer
from _maritime_meubles import echanger, fouiller, ranger
from _salles import porte_a_carte, salle

L_, B_ = 56.0, 13.0
FLOT, PONT, GAIL = 4, 8, 11                                             # flottaison ; dessus du pont principal ; dessus du gaillard
DX, DY, DZ = 2, -2, 10                                                  # repère du bateau -> volume (y = 0 du volume : le sable devant la brèche)
ROUGE, BLEU = "d:roche_rouge", "d:roche_sombre"
BLANC, HUBLOT, VITRE, ACIER, TOLE = "d:panneau_polaire_blanc", "d:hublot", "d:verriere", "d:carlingue_grise", "d:tole_larmee"
BOIS, BOIS2, PARQUET, LINO = "spruce_planks", "dark_oak_planks", "oak_planks", "d:sol_prison"
MAT, FER = "d:enduit_sable_mur", "d:tole_larmee_mur"


# ------------------------------------------------------------------ gabarit
def bord(w):
    h = 9.0 + 1.0 * max(0.0, (7 - w) / 7) ** 1.5 + 3.0 * liss(38.5, 45.5, w)
    return h + 1.7 * max(0.0, (w - 45) / 11) ** 1.4


def etrave(y):
    return 46.0 + 10.0 * (max(y, 0) / 13.4) ** 0.72


def poupe(y):
    return 0.0 if y >= 6.5 else 6.5 - y if y > 1 else 5.5


def demi(w, y):
    m = B_ / 2 - 2.6 * max(0.0, 1 - y / 2.4) ** 2.2                      # bouchain arrondi
    we, ws = etrave(y), poupe(y)
    if w < ws or w >= we or y < 0:
        return -1.0
    k = min(y / 11.0, 1.0)
    wm, b = 27 + 11 * k, m
    if w > wm:
        b = m * (1 - ((w - wm) / (we - wm)) ** (1.75 + 0.65 * k))
    q = liss(2.0, 6.5, y)
    wa = 21 - 12.5 * q
    if w < wa:
        x = (wa - w) / (wa - ws)
        b = min(b, m * (1 - x ** 1.7) * (1 - q) + m * math.sqrt(max(0.0, 1 - x ** 2.6)) * q)
    return b


def sable_fin(x, z):
    """Hauteur du sable contre la coque (repère du bateau), en continu : villes/maritime.py modèle la plage dessus, sans marche ni bord carré."""
    d = (x - 30) * 0.36 + z * 0.93
    return 1.55 + (0.11 if d > 0 else 0.30) * d


def sable(x, z):
    """Dernier bloc de sable : la plage descend vers la mer (nord) et vers la poupe (ouest)."""
    return int(round(sable_fin(x, z)))


# ------------------------------------------------------------------ gros œuvre
def chateau(D):
    for x in range(3, 18):                                                # niveau A, au pont principal
        for z in range(-4, 5):
            for y in range(8, 11):
                D.s(x, y, z, BLANC if x in (3, 17) or abs(z) == 4 else AIR)
    for x in range(2, 19):                                                # pont des embarcations
        for z in range(-5, 6):
            D.s(x, 11, z, "d:tole_larmee_dalle[type=top]" if x in (2, 18) or abs(z) == 5 else TOLE)
    for x in range(6, 18):                                                # niveau B, la passerelle
        for z in range(-4, 5):
            for y in range(12, 15):
                D.s(x, y, z, BLANC if x in (6, 17) or abs(z) == 4 else AIR)
    for x in range(5, 20):
        for z in range(-5, 6):
            D.s(x, 15, z, "d:tole_larmee_dalle[type=top]" if x in (5, 18, 19) or abs(z) == 5 else TOLE)
    for x in range(4, 17):
        for z in range(-3, 4):
            D.s(x, 7, z, LINO if x > 11 or (x < 6 and z > 1) else PARQUET)
            if x > 6:
                D.s(x, 11, z, PARQUET)
    # cloisons du niveau A : cabines à bâbord, douche et escalier à tribord, carré devant
    for y in range(8, 11):
        for x in range(4, 11):
            D.s(x, y, -1, BLANC)
            if x < 7:
                D.s(x, y, 1, BLANC)
        for z in (-3, -2):
            D.s(7, y, z, BLANC)
        for z in (2, 3):
            D.s(6, y, z, BLANC)
        for z in range(-3, 4):
            D.s(11, y, z, BLANC)
            D.s(11, y + 4, z, BLANC)
        for x in range(7, 11):
            D.s(x, y + 4, 0, BLANC)
    for x in (5, 9):
        D.s(x, 9, -4, HUBLOT)
    for x in (4, 9):
        D.s(x, 9, 4, HUBLOT)
    for x in (12, 16):
        D.s(x, 9, -4, HUBLOT)
        D.s(x, 9, 4, HUBLOT)
    for z in (-3, -1, 1, 3):
        D.s(17, 9, z, HUBLOT)
    for z in (-2, 2):
        D.s(3, 9, z, HUBLOT)
    for x, z in ((8, -4), (10, -4), (9, 4)):
        D.s(x, 13, z, HUBLOT)
    D.s(6, 13, -2, HUBLOT)
    for y in (13, 14):                                                    # grandes vitres de la passerelle, deux brisées
        for z in range(-3, 4):
            D.s(17, y, z, VITRE)
        for x in (12, 14, 15, 16):
            D.s(x, y, -4, VITRE)
            D.s(x, y, 4, VITRE)
    D.ote(17, 14, 2)
    D.ote(15, 13, 4)
    # escalier intérieur du niveau A au niveau B, le long du bordé tribord
    for i in range(4):
        for y in range(9 + i, 15):
            if y != 15:
                D.ote(10 - i, y, 3)
        D.s(10 - i, 8 + i, 3, "d:tole_larmee_escalier[facing=west]")


def cheminee(D):
    for y in range(12, 19):
        for x in range(3, 6):
            for z in range(-1, 2):
                D.s(x, y, z, "smooth_basalt" if (x, z) == (4, 0) else BLEU if y < 14 else BLANC if y in (14, 17) else ROUGE if y in (15, 16) else "smooth_basalt")
    for x in range(3, 6):
        for z in range(-1, 2):
            if (x, z) != (4, 0):
                D.s(x, 19, z, "blackstone_slab")


def pont_principal(D):
    for x in range(27, 39):                                               # panneau de cale : hiloire, prélart sur l'avant, ouverture à l'arrière
        for z in range(-4, 5):
            if x in (27, 38) or abs(z) == 4:
                D.s(x, 8, z, ACIER)
            else:
                D.ote(x, 7, z)
                if x >= 33:
                    D.s(x, 8, z, "d:bache_kaki_dalle[type=top]")
    for x, z in ((32, -3), (32, -2), (31, -3), (32, 1), (32, 2)):
        D.s(x, 8, z, "dark_oak_slab[type=top]")
    # portique de charge, mât de flèche, bigue rangée à bâbord, bigue tombée à tribord
    for z in (-3, 3):
        D.boite(40, 8, z, 40, 20, z, MAT)
    D.boite(40, 20, -3, 40, 20, 3, MAT)
    D.boite(40, 21, 0, 40, 25, 0, MAT)
    D.s(40, 26, 0, "lightning_rod[facing=up]")
    D.s(40, 19, 0, "d:tole_larmee_dalle[type=top]")
    D.boite(20, 12, -3, 39, 12, -3, MAT)
    D.boite(35, 10, 0, 35, 10, 10, MAT)
    for y in (9, 10, 11):
        D.s(29, y, -3, "chain")
    D.s(29, 8, -3, "d:crochet_grue")
    for y in (8, 9):
        D.s(35, y, 10, "chain")
    # escaliers du gaillard, de part et d'autre de la porte du magasin
    for z in (-3, -2, 2, 3):
        for i in range(3):
            D.boite(41 + i, 8, z, 41 + i, 7 + i, z, BLANC) if i else None
            D.s(41 + i, 8 + i, z, "d:tole_larmee_escalier[facing=east]")


def ancres(D, C):
    for s in (-1, 1):
        z = C.peau(D, 50, 10, s)
        D.s(50, 10, z, "polished_blackstone")
        for y in (9, 8, 7):
            C.rouille(D, 50, y, s)
        zc = z + s
        for y in range(sable(50, zc) + 1 if s > 0 else 8, 11):
            D.s(50, y, zc, "chain")
        if s > 0:                                                          # l'ancre à demi enfouie dans le sable
            for k in range(1, 5):
                D.s(50, sable(50, zc + k) + 1, zc + k, "chain[axis=z]")
            zo = zc + 5
            g = sable(50, zo) + 1
            D.boite(50, g, zo, 50, g + 2, zo, FER)
            for k in (-1, 1):
                D.s(50, g + 2, zo + k, FER)
            D.s(49, g, zo, "d:tole_larmee_escalier[facing=west]")
            D.s(51, g, zo, "d:tole_larmee_escalier[facing=east]")


def usure(D, C):
    """Dalots (l'eau du pont s'évacue) et leurs coulures ; jamais de rouille au hasard."""
    for x, n in ((9, 2), (17, 3), (33, 2), (40, 3)):                         # rien entre x 18 et 27 : la soute (salle à carte) est là
        for s in (-1, 1):
            if (x, s) == (33, 1):
                continue
            D.s(x, 8, C.peau(D, x, 8, s), "iron_bars")
            for y in range(7, 7 - n, -1):
                C.rouille(D, x, y, s)


def breche(D, C):
    # la déchirure donne dans la cale ouverte. La cloison de la soute (salle à carte) est en x 25 : rien d'abîmé à moins de deux blocs d'elle, ni trou ni rouille
    bas = {28: (2, 2), 29: (2, 4), 30: (2, 6), 31: (2, 5), 32: (2, 5), 33: (2, 4), 34: (2, 3), 35: (2, 3), 36: (2, 2)}
    trou = {(x, y) for x, (a, f) in bas.items() for y in range(a, f + 1)} | {(32, 7), (35, 5)}      # et deux petits trous plus haut
    for (x, y) in trou:
        for z in range(5, 8):
            if (x, y, z) in D.b:
                D.ote(x, y, z)
    for x, y in ((28, 3), (28, 4), (29, 5), (29, 6), (31, 6), (31, 7), (32, 6), (33, 5), (33, 6), (33, 7), (34, 4), (34, 5), (35, 4), (36, 3), (37, 2), (36, 5)):
        C.rouille(D, x, y, 1)
    for x, y0, y1 in ((28, 2, 6), (31, 6, 6), (34, 4, 6)):                 # les membrures : une debout au bord du trou, deux arrachées
        for y in range(y0, y1 + 1):
            if D.libre(x, y, 5):
                D.s(x, y, 5, FER)


def chaloupe(D):
    """À bâbord la chaloupe pend à ses bossoirs, bâchée ; à tribord les bossoirs sont vides."""
    E = "polished_diorite_stairs[facing=%s,half=top]"
    for x in range(8, 13):
        D.s(x, 12, -7, "polished_diorite")
        D.s(x, 13, -7, "d:bache_kaki")
        if 8 < x < 12:
            for z, f in ((-6, "north"), (-8, "south")):
                D.s(x, 12, z, E % f)
                D.s(x, 13, z, "d:bache_kaki_escalier[facing=%s]" % f)
    for x, f in ((7, "east"), (13, "west")):
        D.s(x, 12, -7, E % f)
        D.s(x, 13, -7, "d:bache_kaki_escalier[facing=%s]" % f)
    for s in (-1, 1):
        for x in (8, 12):
            D.boite(x, 12, 5 * s, x, 14, 5 * s, FER)
            D.boite(x, 15, 5 * s, x, 15, 7 * s, FER)
            for y in range(14 if s < 0 else 10 if x == 8 else 13, 15):
                D.s(x, y, 7 * s, "chain")


def helice(D):
    """Gouvernail et hélice sous la voûte arrière."""
    D.boite(2, 0, 0, 3, 3, 0, ROUGE)
    D.s(4, 2, 0, "d:roche_ocre")
    for z, f in ((-1, "south"), (1, "north")):
        D.s(4, 2, z, "d:roche_ocre_escalier[facing=%s,half=%s]" % (f, "top" if z < 0 else "bottom"))
    D.s(4, 1, 0, "d:roche_ocre_escalier[facing=east,half=top]")
    D.s(4, 3, 0, "d:roche_ocre_escalier[facing=east,half=bottom]")


# ------------------------------------------------------------------ dedans
def machine(R):
    """Moteur vert sur bâti gris, ligne d'arbre, échappement ; établi à bâbord, groupe et pupitre à tribord."""
    G = "d:panneau_polaire_gris"
    for x in range(12, 17):
        for z in (-1, 0, 1):
            R.pose(x, 2, z, G)
            R.pose(x, 3, z, "lime_wool")
            R.pose(x, 4, z, "d:tole_larmee_dalle" if z else "d:conduit[east=true,west=true]")
    R.pose(17, 2, 0, G)
    R.pose(17, 3, 0, "d:pneu[axis=x]")
    R.pose(17, 4, 0, "d:tole_larmee_dalle")
    R.pose(11, 2, 0, G)
    R.pose(11, 3, 0, "d:tole_larmee_dalle")
    R.pose(10, 2, 0, "polished_basalt[axis=x]")
    R.pose(9, 2, 0, "polished_basalt[axis=x]")
    R.pose(13, 4, 0, "d:gaine_calorifugee[up=true,east=true]")
    for y in (5, 6):
        R.pose(13, y, 0, "d:gaine_calorifugee[up=true,down=true]")
    for x in range(10, 19):
        R.pose(x, 6, 4, "d:conduit[east=true,west=true]")
    R.meuble(16, 2, 4, "groupe_electrogene_polaire", "north")
    R.meuble(15, 2, 4, "pompe_hydraulique", "north")
    R.meuble(18, 2, 1, "poste_commande_sous_marin", "west")
    R.meuble(18, 2, 2, "armoire_electrique", "west")
    R.meuble(12, 2, 3, "cables_au_sol", "north")
    R.meuble(14, 6, 2, "cables_pendants")
    R.meuble(13, 2, -3, "tas_fer", taille="petit")
    R.loot(17, 2, -4, "t2_etabli", "south")
    R.loot(15, 2, -4, "t2_servante", "south")
    R.loot(14, 2, 3, "t1_jerricans", "north")
    R.loot(18, 2, 4, "t3_jerricans_essence", "west")
    R.pose(17, 2, 3, "d:lanterne_fer[facing=west,pose=sol]")
    for p in ((12, 6, -3), (17, 6, 2), (11, 6, 1)):
        R.pose(*p, "d:lampe_urgence")


def soute(v, R):
    """Salle à carte bleue, au fond de la cale : la marchandise que personne ne devait voir."""
    porte_a_carte(v, 25 + DX, 2 + DY, 1 + DZ, "water_door", "east", lecteur=(1, 1, -2))
    R.loot(24, 2, -3, "t5_armoire_armes", "west")
    R.loot(23, 2, -3, "t5_casier_gris_18", "south")
    R.loot(22, 2, -3, "t5_casier_gris_27", "south")
    R.loot(20, 2, -1, "t4_caisse_fusils", "east")
    R.loot(20, 2, 1, "t5_caisse_transmissions", "east")
    R.loot(20, 2, 3, "t4_caisse_munitions_bois", "east")
    R.loot(21, 2, 5, "t4_cantine_officier", "north")
    R.loot(23, 2, 5, "t5_caisse_optiques", "north")
    R.loot(24, 2, 4, "t4_caisse_grenades", "west")
    R.meuble(22, 2, 5, "caisse_materiel_polaire", "north")
    R.meuble(22, 2, 1, "cartons_eventres", "east")
    R.pose(22, 6, 1, "d:lampe_urgence")
    salle(v, "Soute du cargo", (20 + DX, 2 + DY, -3 + DZ, 24 + DX, 6 + DY, 5 + DZ))


def cale(R):
    caisse = lambda x, y, z: "iron_block" if (x + 2 * z + y) % 7 == 0 else "orange_wool"  # noqa: E731
    def pile(x0, x1, z0, z1, h, sauf={}):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                for y in range(2, 2 + sauf.get((x, z), h)):
                    if R.libre(x, y, z):
                        R.pose(x, y, z, caisse(x, y, z))
    pile(28, 31, -5, -4, 2, {(28, -5): 3, (29, -5): 3, (31, -4): 1})
    pile(34, 36, -4, -3, 2, {(34, -4): 3, (36, -3): 1, (35, -3): 1})
    pile(36, 38, 2, 3, 2, {(36, 2): 1, (36, 3): 1, (37, 2): 1, (38, 3): 3})
    R.pose(33, 2, 1, caisse(0, 0, 1))
    R.pose(34, 2, 2, caisse(0, 0, 1))
    for x in range(26, 37):                                                # sable entré par la brèche
        for z in range(1, 7):
            f = (z - 1.6) * 0.5 - abs(x - 31) * 0.26
            if f > 0.25 and R.libre(x, 2, z) and x > 25:
                R.pose(x, 2, z, "sand")
    R.loot(37, 2, -3, "t1_palette_cartons", "south")
    R.loot(27, 2, -4, "t2_cartons", "east")
    R.loot(33, 2, -4, "t2_sacs_grain", "south")
    R.loot(39, 2, -2, "t2_bac_rangement", "west")
    R.loot(35, 2, 3, "t2_tonneau", "north")
    R.loot(41, 2, 2, "t2_caisse_bouteilles", "west")
    R.loot(41, 2, -2, "t3_caisse_douane", "west")
    R.loot(37, 2, 0, "t1_cadavre_zombie_4", "east")
    R.meuble(33, 2, -1, "cartons_eventres", "south")
    R.meuble(30, 2, -2, "papiers_au_sol", "south")
    for x in (27, 40):
        R.pose(x, 6, 0, "d:lampe_urgence")
    # puits de chaîne, derrière la cloison avant
    R.pose(43, 2, 0, AIR)
    R.loot(45, 3, 0, "t2_coffre_bois", "west") if R.libre(45, 3, 0) else None


def logements(R):
    # cabine 1 et cabine 2
    R.couchette(5, 8, -3, "east")
    R.loot(6, 8, -3, "t1_vestiaire", "south")
    R.loot(4, 8, -2, "t1_tas_vetements", "east")
    R.couchette(9, 8, -3, "east")
    R.loot(10, 8, -3, "t4_sac_marin", "west")
    R.meuble(8, 8, -2, "chaise_bois_renversee", "east")
    # douche, toilettes
    R.meuble(4, 8, 3, "toilettes", "north")
    R.meuble(5, 8, 3, "lavabo_colonne", "north")
    R.meuble(5, 9, 3, "miroir_mural", "north")
    R.loot(4, 8, 2, "t1_panier_linge", "east")
    # sous l'escalier
    R.loot(7, 8, 3, "t1_etagere_garage", "north")
    R.loot(8, 8, 3, "t3_extincteurs", "north")
    # carré et cuisine : la cuisine contre la cloison, les tables sous les hublots de l'avant
    R.meuble(12, 8, -3, "refrigerateur", "east")
    R.loot(12, 8, -2, "t1_element_cuisine", "east")
    R.loot(12, 8, 1, "t1_cuisiniere", "east")
    R.meuble(12, 8, 2, "cuisine_evier", "east")
    R.loot(12, 8, 3, "t2_etagere_conserves", "east")
    for z in (-3, -2, -1):
        R.meuble(16, 8, z, "table_rustique", "west")
    R.meuble(15, 8, -2, "chaise_bois", "east")
    R.meuble(15, 8, -1, "chaise_bois_renversee", "south")
    R.pose(16, 9, -2, "d:lanterne_fer[facing=west,pose=sol]")
    R.meuble(16, 8, 2, "table_rustique", "west")
    R.meuble(16, 8, 3, "chaise_bois", "north")
    R.loot(16, 8, 1, "nourriture2_loot_nourriture_4", "west")
    R.pose(14, 8, -1, "d:jonchee[taille=moyen]")
    for x, y, z in ((7, 10, 0), (14, 10, 0), (9, 14, 1), (14, 14, 0)):
        R.pose(x, y, z, "d:lampe_urgence")
    # passerelle : barre au milieu, consoles sous les vitres, table des cartes
    R.meuble(16, 12, 0, "habitacle_compas", "west")
    R.meuble(15, 12, 0, "barre_navire", "west")
    R.meuble(16, 12, 1, "transmetteur_ordres", "west")
    R.meuble(16, 12, -1, "console_navigation", "west")
    R.meuble(16, 12, -2, "console_sonar", "west")
    R.meuble(16, 12, -3, "radar_bord", "west")
    R.meuble(16, 12, 2, "console_navigation", "west")
    R.loot(16, 12, 3, "t3_malle_pompier", "west")
    R.meuble(12, 12, -2, "table_cartes_marines", "east")
    R.loot(12, 12, -3, "t1_bibliotheque", "south")
    R.meuble(14, 12, -1, "chaise_bureau_renversee", "south")
    R.loot(12, 12, 3, "t3_bouee_sauvetage", "north")
    R.pose(15, 12, 2, "d:jonchee[taille=petit]")
    # cabine du capitaine : lit, armoire à fusils, bureau
    R.meuble(8, 12, -3, "lit_simple", "east")
    R.meuble(9, 12, -3, "coffre_capitaine", "south")
    R.loot(10, 12, -3, "t3_armoire_fusils", "west")
    R.meuble(10, 12, -1, "table_metal", "west")
    R.loot(7, 12, -1, "t2_commode", "east")
    # radio sur le palier, garde-corps de la trémie
    R.meuble(10, 12, 2, "table_metal", "west")
    R.meuble(10, 13, 2, "radio_militaire", "west")
    R.rambarde({(8, 12, 2): "s", (9, 12, 2): "s"})


def magasin(R):
    """Magasin du bosco, sous le gaillard."""
    R.loot(45, 8, -3, "t1_etagere_garage", "south")
    R.loot(45, 8, 3, "t1_pots_peinture", "north")
    R.loot(46, 8, 2, "t2_caisse_peche", "north")
    R.meuble(47, 8, -1, "classeur_tombe", "south")
    R.loot(49, 8, 1, "t3_sac_secours", "west")
    R.meuble(47, 8, 1, "touret_cable", "west")
    R.pose(46, 9, -2, "d:lampe_urgence")


def dehors(R):
    for z in (-2, 2):
        R.meuble(39, 8, z, "treuil_cable", "west")
        R.meuble(18, 9, z, "bouee_sauvetage", "east")
    R.meuble(2, 9, -2, "bouee_sauvetage", "west")
    R.meuble(48, 11, 0, "treuil_cable", "west")
    for s in (-1, 1):
        R.pose(49, 11, s, "chain[axis=x]")
        R.pose(50, 11, s, "chain[axis=x]")
        R.meuble(46, 11, 3 * s, "bitte_amarrage", "west")
        R.meuble(1, 8, s, "bitte_amarrage", "west") if R.libre(1, 8, s) else None
    R.meuble(45, 11, 0, "groupe_ventilation")
    R.loot(46, 11, 1, "munitions1_loot_munitions_1", "west")
    R.loot(20, 8, -2, "t1_cadavre_zombie_14", "south")
    R.loot(22, 8, 5, "t2_trousse_secours", "north")
    R.loot(34, 8, -5, "t2_caisse_peche", "south")
    R.meuble(24, 8, -1, "filet_peche", "south")
    R.meuble(23, 8, 3, "casier_peche", "north")
    R.loot(5, 12, -3, "t2_glaciere", "west")
    # toit de la passerelle
    R.tour(5, -5, 19, 5, 16, sauf={(5, 3)})
    for y in range(16, 21):
        R.pose(10, y, 0, FER)
    for z in (-1, 1):
        R.pose(10, 19, z, FER)
    R.pose(10, 21, 0, "lightning_rod[facing=up]")
    R.meuble(10, 20, 1, "antenne_parabolique", "east")
    R.pose(17, 16, -3, "d:projecteur[facing=east,pose=sol]")
    R.loot(15, 16, 2, "t2_sac_randonnee", "west")
    R.tour(2, -5, 18, 5, 12, sauf={(2, 3)})


@batiment("cargo_echoue", "maritime", (62, 25, 23), niveau=2, zones=("epave",), cave=3, unique=True, variantes=1,
          note="caboteur de 56 blocs échoué : cale, machine, cabines, passerelle ; salle à carte bleue")
def cargo_echoue(v, alea, o):
    D = Brouillon()
    C = Coque(L_, demi, bord, FLOT)
    creux = C.poser(D)
    pont(D, creux, PONT - 1, BOIS, BOIS2)
    pont(D, creux, GAIL - 1, BOIS, BOIS2, x0=44)
    for (x, y, z) in creux:                                                # fond de cale en tôle
        if y == 2:
            D.s(x, 1, z, TOLE if x < 26 else ACIER)
    chateau(D)
    cheminee(D)
    pont_principal(D)
    for x in (8, 19, 25, 42):                                              # cloisons étanches ; derrière la machine, les fonds sont pleins
        cloison(D, creux, x, 2, 6, ACIER)
    for (x, y, z) in creux:
        if x < 8 and 2 <= y <= 6:
            D.s(x, y, z, ACIER)
    for x in range(20, 25):                                                # coursive à bâbord de la soute
        D.boite(x, 2, -4, x, 6, -4, ACIER)
    for (x, y, z) in creux:                                                # cloison du gaillard
        if x == 44 and y in (8, 9):
            D.s(x, y, z, BLANC)
        elif x == 44 and y == 10:
            D.s(x, y, z, TOLE)
    breche(D, C)
    usure(D, C)
    ancres(D, C)
    chaloupe(D)
    helice(D)
    D.ote(9, 7, 1)                                                         # descentes : machine (dans l'escalier), cale (devant le château)
    D.ote(26, 7, 4)
    # le sable au pied de la coque n'est pas dans le volume : c'est le terrain, modelé autour de l'épave (villes/maritime.py) ; ici, seulement devant la déchirure
    for x in range(25, 36):
        for z in range(4, 8):
            for y in range(-1, sable(x, z) + 1):
                if D[x, y, z] == "" and (x, y, z) not in creux and z > max(0, demi(x + .5, max(y, 0) + .5)):
                    D.s(x, y, z, "sand")
    D.verser(v, DX, DY, DZ)
    R = Repere(v, DX, DY, DZ)
    # portes
    R.porte(6, 8, -1, "d:porte_phare", "south")
    R.porte(9, 8, -1, "d:porte_phare", "south", ouverte=True)
    R.porte(5, 8, 1, "d:porte_phare", "north")
    R.porte(11, 8, 0, "d:porte_phare", "west", ouverte=True)
    R.porte(3, 8, 0, "d:porte_phare", "west")
    R.porte(14, 8, 4, "d:porte_phare", "south")
    R.porte(14, 8, -4, "d:porte_phare", "north", ouverte=True)
    R.porte(9, 12, 0, "d:porte_phare", "south")
    R.porte(11, 12, 1, "d:porte_phare", "west", ouverte=True)
    R.porte(6, 12, 2, "d:porte_phare", "west")
    R.porte(13, 12, 4, "d:porte_phare", "south")
    R.porte(13, 12, -4, "d:porte_phare", "north")
    R.porte(19, 2, -5, "d:porte_atelier", "west", ouverte=True)
    R.porte(25, 2, -5, "d:porte_atelier", "west")
    R.porte(42, 2, 0, "d:porte_atelier", "west", ouverte=True)
    R.porte(44, 8, 0, "d:porte_phare", "west", ouverte=True)
    # échelles
    R.echelle(9, 2, 7, 1, "east")
    R.echelle(26, 2, 7, 4, "east")
    R.echelle(2, 8, 11, 3, "west")
    R.echelle(5, 12, 15, 3, "west")
    zp = C.peau(D, 22, 5, -1) - 1
    R.echelle(22, 1, 8, zp, "north", "d:echelle_corde_desert")
    machine(R)
    logements(R)
    magasin(R)
    soute(v, R)
    cale(R)
    dehors(R)
    # meubles à fouiller : la soute est la pièce « signature » (étagères militaires, une penchée, caisses renversées)
    echanger(v, {"t5_casier_gris_18": "t5_casier_militaire_ouvert", "t5_casier_gris_27": "t5_casier_militaire", "t4_caisse_munitions_bois": "t5_etagere_militaire_penchee", "t4_cantine_officier": "t4_etagere_militaire",
                 "t4_caisse_grenades": None, "t2_etabli": "t3_etabli_outils", "t2_servante": "t3_etagere_atelier_penchee", "t2_caisse_bouteilles": "t3_etagere_scelles_penchee", "t2_bac_rangement": "t2_cartons_eventres", "t2_cartons": "t2_cartons_eventres",
                 "t1_element_cuisine": "nourriture2_cuisine_meuble_bas", "t1_bibliotheque": "t2_bibliotheque", "t1_vestiaire": "t2_casiers_ecole_ouverts", "nourriture2_loot_nourriture_4": None, "t1_tas_vetements": None,
                 "t1_etagere_garage": ("t1_etagere_garage", "t3_casier_peche"), "t2_caisse_peche": ("t2_caisse_peche", None), "t3_extincteurs": None,
                 "t2_coffre_bois": None, "t1_panier_linge": None, "t2_sac_randonnee": None})
    ranger(v, (22, 0, 7, 26, 15), ["munitions5_caisses_militaires_renversees"], milieu=True)
    fouiller(v, {"refrigerateur": "nourriture3", "classeur_tombe": "t3", "cartons_eventres": ("t3|t4", 2), "lavabo_colonne": "soins2"})
    completer(v, mini=6)
    v.entree(30 + DX, 6 + DZ, "south", y=1)
    v.entree(22 + DX, zp + DZ, "north", y=1, principale=False)
    v.notes["sol"] = "eau"                                                 # rien n'est aplani : la plage est celle du terrain, le sable au pied de la coque est posé ici
    mouiller(v, -1)
    v.notes["pose"] = {"y_monde": 63, "terre": "south", "mer": ["north", "west"],
                       "texte": "y = 0 du volume est le sable devant la brèche. Autour de la coque, le terrain (plage, bancs de sable, eau) vient de villes/maritime.py, fonction plage_cargo."}
