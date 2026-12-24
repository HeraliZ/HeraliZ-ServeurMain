"""Commerces et services du désert : café blanc et bleu à terrasses, hammam à coupoles, station-service et garage au bord de la route."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import _desert as D  # noqa: E402
from _desert import BLANC, JARRE, JARRE_M, LAMPE, LUSTRE, SABLE, Etage, Mat  # noqa: E402
from _degats import incendie, mur_ouvert, trou_toit  # noqa: E402
from _desert import batiment  # noqa: E402

Z = ("mirage",)
PS, DAL = "d:pierre_sable", "d:pierre_sable_dalle[type=bottom]"


# ======================================================================================================================= café
@batiment("desert_cafe", "commerce", (23, 15, 23), niveau=2, mini=13, zones=Z, cave=3, variantes=2, note="café blanc et bleu : bar, salle ouverte sur la place par des arcades, salon à l'étage, deux terrasses ombragées")
def desert_cafe(v, alea, o):
    m = BLANC
    v.boite(1, -3, 1, 21, -1, 15, PS)
    com = {"d": ("porte", "dark_oak_door"), "G": ("porte", "d:porte_orientale_bleue"), "D": ("porte", "d:porte_orientale_bleue"), "K": ("fen", "claustra", 1, 2), "M": ("fen", "moucharabieh_blanc", 2, 1), "A": ("arc2", "blanc"),
           "W": ("arc", "blanc"), "L": LAMPE, "u": LUSTRE, "j": JARRE_M, "J": JARRE, "Q": ("b", "d:tapis_kilim"), "g": ("garde", m.mur)}
    Etage(v, 1, 1, 0, 4, """
##K###K####K##K##D###
#123425%6.7%8.9.%...#
#......%...%....%...#
#.t....d..b%..c.d..j#
#%%d%%%%%d%%%d%%%%W%#
#ssssss.L..oooooo...#
#..........p..p..QQ.#
#CCCCCC$..........LQ#
#hhhhhh..T.....T....#
K...........u.......K
#.T....T.......T....#
#..L.........L......#
K....T......T.......K
#i.........i......e.#
##AA##AA##GG##AA##AA#
""", dict(com, **{
        "1": ("c", "t2_frigo", "south"), "2": ("m", "cuisine_meuble_bas", "south"), "3": ("m", "cuisine_evier", "south"), "4": ("c", "t1_cuisiniere", "south"), "5": ("m", "etagere_poteries", "south"), "t": ("m", "table_cuisine", "south"),
        "6": ("m", "toilettes", "south"), "7": ("m", "lavabo_colonne", "south"), "b": ("c", "t1_poubelle_metal", "north"), "8": ("c", "t1_caisses_biere", "south"), "9": ("m", "etagere_archives_vide", "south"), "c": ("c", "t2_caisse_bouteilles", "north"),
        "s": ("m", "rayon_magasin_vide", "south"), "o": ("m", "banquette_orientale", "south"), "p": ("m", "table_plateau", "south"), "C": ("m", "comptoir_accueil", "south"), "$": ("b", "d:comptoir_caisse[facing=south]"),
        "h": ("m", "tabouret_bar", "north"), "T": ("b", "d:table_bistrot[facing=south]"), "i": ("m", "plante_pot", "north"), "e": ("c", "t1_frigo_boissons", "north"),
    }), mur=m.mur, sols=("d:zellige_bleu", "white_wool"), plafond="d:bois_palmier", teinte="blanc")
    v.boite(2, 0, 2, 20, 0, 4, "white_wool")
    for x, z, f in ((3, 11, "east"), (9, 11, "west"), (6, 13, "west"), (9, 9, "east"), (11, 9, "west"), (15, 9, "east"), (17, 11, "west"), (13, 14, "north")):
        if v.libre(x, 1, z):
            v.pose(x, 1, z, "d:chaise_bistrot[facing=%s]" % f)
    v.conteneur(5, 1, 10, "t1_sac_a_main", "south")
    Etage(v, 1, 1, 5, 3, """
##M##M###M###M##M####
#Oooo..QQQQ..7777..x#
#......QpQQ........x#
#..P...QQQQ..8..8...#
#.......u.....u.....#
#..p..............y.#
#i........i.........#
###DD######DD########
g~~~~~~~~~~~~~~~~~~~g
g~~~~~~~~~~~~~~~~~~~g
g~~~~~~~~~~~~~~~~~~~g
g~~~~~~~~~~~~~~~~~~~g
g~~~~~~~~~~~~~~~~~~~g
g~~~~~~~~~~~~~~~~~~~g
ggggggggggggggggggggg
""", dict(com, **{
        "O": ("m", "banquette_orientale_angle", "south"), "o": ("m", "banquette_orientale", "south"), "p": ("m", "table_plateau", "south"), "P": ("b", "d:coussin_bleu"), "7": ("m", "banquette_orientale", "south"),
        "8": ("m", "table_plateau", "south"), "x": ("m", "bibliotheque", "west"), "y": ("c", "t2_commode", "west"), "i": ("m", "plante_pot", "north"),
    }), mur=m.mur, sols=("d:bois_palmier",), dehors="d:carreaux_terre_cuite", plafond="d:bois_palmier", teinte="blanc")
    for z in (3, 4, 5, 6):                                            # banquette le long du mur ouest
        v.meuble(2, 6, z, "banquette_orientale", "east")
    D.plafonner(v, 2, 9, 20, 14, 4)
    v.volee(20, 1, 14, "north", 5, m.esc, sous=m.mur)
    for z in range(10, 15):
        v.pose(19, 6, z, "d:balustrade_bois")
    v.boite(1, 7, 9, 1, 7, 15, m.dalle + "[type=bottom]"); v.boite(21, 7, 9, 21, 7, 15, m.dalle + "[type=bottom]"); v.boite(1, 7, 15, 21, 7, 15, m.dalle + "[type=bottom]")
    D.toit(v, 1, 1, 21, 8, 10, m, "chaperon", bouts="s", pas=2)
    D.pergola(v, 3, 10, 12, 13, 6, 3, toile_=True)
    for x, z in ((5, 11), (9, 12), (15, 11), (15, 13)):
        v.pose(x, 6, z, "d:table_bistrot[facing=south]"); v.pose(x + 1, 6, z, "d:chaise_bistrot[facing=west]"); v.pose(x - 1, 6, z, "d:chaise_bistrot[facing=east]")
    v.conteneur(17, 6, 14, "t2_glaciere", "north")
    # terrasse de rue sous ses toiles, pots, lanternes
    v.boite(1, 0, 16, 21, 0, 22, "d:dallage_sable")
    v.vide(1, 1, 16, 21, 5, 22)
    for x in range(1, 22):
        if not 10 <= x <= 13:
            v.meuble(x, 4, 16, "auvent_toile_bleue", "south")
    for x, z in ((3, 18), (6, 20), (9, 18), (15, 18), (18, 20)):
        v.pose(x, 1, z, "d:table_bistrot[facing=south]"); v.pose(x + 1, 1, z, "d:chaise_bistrot[facing=west]"); v.pose(x - 1, 1, z, "d:chaise_bistrot[facing=east]")
    v.pose(20, 1, 18, "d:jarre[taille=grand]"); v.pose(1, 1, 17, "d:jarre[taille=grand]"); v.meuble(12, 1, 20, "parasol", "south"); v.conteneur(21, 1, 21, "t1_sacs_poubelle", "north")
    for x in (10, 13):
        v.pose(x, 3, 16, "d:lanterne_orientale_murale[facing=south]")
    D.socle(v, 1, 1, 21, 15, m, 1)
    v.entree(11, 22); v.entree(18, 0, "north", principale=False)
    D.abimer(v, o.get("degats"), lambda: trou_toit(v, 15, 4, 2.6), lambda: mur_ouvert(v, 1, 1, 9, "west", 3, 4), lambda: incendie(v, 1, 0, 1, 12, 4, 5, .6))


# ======================================================================================================================= hammam
@batiment("desert_hammam", "public", (27, 15, 25), niveau=1, mini=12, zones=Z, cave=3, variantes=2, note="hammam : vestiaire à fontaine, salles froide, tiède et chaude sous coupoles percées d'étoiles, chaufferie")
def desert_hammam(v, alea, o):
    m = SABLE
    bl = "d:enduit_blanc"
    zel = ["d:zellige_vert", "d:zellige_bleu"][int(alea.integers(2))]
    v.boite(1, -3, 1, 25, -1, 21, PS)
    com = {"d": ("porte", "dark_oak_door"), "D": ("porte", "d:porte_orientale_verte"), "K": ("fen", "claustra", 1, 2), "W": ("arc", "blanc"), "A": ("arc2", "blanc"), "J": JARRE, "j": JARRE_M, "L": LAMPE,
           "w": lambda v, x, y, z: (v.pose(x, y - 1, z, zel), v.pose(x, y, z, "water"))}
    Etage(v, 1, 1, 0, 4, """
####K####K#####K#####K###
#b.b...b.%m...e.e.%hhh..#
#........%........%.....#
#........%........d.....#
#........W........%.....D
#........%...pp...%.....#
#........%........%.....#
#B.B...B.%j......c%h...r#
#%%%AA%%%%%%%AA%%%%%%%%%#
#..............a.a.a.%.7#
#.wwwwww....L........d..#
#.wwwwww......s.s.s..%.8#
#..............L.....%%%#
#%%%%AA%%%%%%%%%%%%d%%..#
#o........%1.2.1.2......#
#o........%.............#
#o........%......E......#
#.........W.......L..CCC#
#o........%.............#
#o.i......%3...4......y.#
###MM##MM######DD###MM###
""", dict(com, **{
        "M": ("fen", "moucharabieh", 2, 1), "b": ("m", "lavabo_colonne", "south"), "B": ("m", "lavabo_colonne", "north"), "m": ("m", "banc_eglise", "south"), "e": ("m", "porte_serviettes", "south"), "p": ("b", DAL), "c": ("c", "t1_panier_linge", "north"),
        "h": ("b", "oak_log[axis=x]"), "r": ("c", "t2_caisse_outils", "north"), "a": ("m", "douche", "south"), "s": ("m", "tabouret_bar", "south"), "7": ("m", "toilettes", "west"), "8": ("m", "toilettes", "west"),
        "o": ("m", "banquette_orientale", "east"), "i": ("c", "t1_tas_vetements", "north"), "1": ("m", "casiers_ecole", "south"), "2": ("c", "t1_vestiaire", "south"), "C": ("m", "comptoir_accueil", "south"), "E": ("c", "t1_etagere_vetements_tombee", "south"),
        "3": ("m", "plante_pot", "north"), "4": ("m", "banquette_orientale", "north"), "y": ("c", "t2_sacoche", "north"),
    }), mur=m.mur, cloison=bl, sols=("white_wool", zel), plafond=bl)
    # chaufferie : foyer contre la salle chaude, cheminée, cuve
    v.boite(23, 1, 6, 24, 3, 7, "d:brique_crue"); v.pose(23, 1, 7, "campfire[lit=false]"); v.pose(23, 2, 7, "air"); v.boite(24, 4, 6, 24, 9, 7, "d:brique_crue"); v.pose(24, 10, 6, DAL); v.pose(24, 10, 7, DAL)
    # estrade chauffée au milieu de la salle chaude, fontaine du vestiaire
    v.boite(4, 1, 4, 7, 1, 6, PS)
    D.fontaine(v, 6, 0, 17, 1, zel)
    # coupoles : grande salle chaude, tiède, vestiaire ; étoiles de verre
    verre = "white_stained_glass"
    for cx, cz, r, h in ((5.5, 5, 3.9, 5), (14.5, 5, 3.9, 5), (6, 17, 3.9, 5)):
        for x in range(int(cx - r) - 1, int(cx + r) + 2):
            for z in range(int(cz - r) - 1, int(cz + r) + 2):
                if (x - cx) ** 2 + (z - cz) ** 2 <= (r - .9) ** 2:
                    v.pose(x, 5, z, "air")
        D.coupole(v, cx, cz, 6, r, bl, verre, h=h)
    for x in (5, 9, 13, 17):                                          # oculus de la salle froide
        v.pose(x, 5, 11, verre)
    for k in range(1, 26):                                            # garde-corps bas autour du toit
        for x, z in ((k, 1), (k, 21), (1, k), (25, k)):
            if z <= 21 and v.libre(x, 6, z):
                v.pose(x, 6, z, m.mur); v.pose(x, 7, z, m.dalle + "[type=bottom]")
    D.portail(v, 16, 21, m, l=2, haut=6)
    for x in range(2, 25, 2):
        if v.libre(x, 4, 22) and not 13 <= x <= 20:
            D.bout(v, x, 4, 22, "south")
    v.pose(14, 3, 22, "d:lanterne_orientale_murale[facing=south]"); v.pose(19, 3, 22, "d:lanterne_orientale_murale[facing=south]")
    v.pose(3, 1, 22, "d:jarre[taille=grand]"); v.pose(22, 1, 22, "d:jarre[taille=moyen]")
    D.socle(v, 1, 1, 25, 21, m, 1); D.user(v, 1, 1, 1, 25, 6, 21, m, .07)
    v.entree(16, 23); v.entree(26, 5, "east", principale=False)
    D.abimer(v, o.get("degats"), lambda: trou_toit(v, 15, 5, 3, dessus=12), lambda: mur_ouvert(v, 1, 1, 17, "west", 4, 4), lambda: trou_toit(v, 20, 18, 2.6))


# ======================================================================================================================= station-service et garage
@batiment("desert_station", "commerce", (33, 13, 30), niveau=2, mini=15, zones=Z, cave=4, variantes=2, note="station-service du désert : auvent de tôle, deux îlots de pompes, boutique, atelier à fosse, réservoir sur pieds")
def desert_station(v, alea, o):
    m = Mat("d:enduit_blanc", "d:enduit_blanc_use", "d:beton_banche", "blanc", "d:beton_banche_mur", "d:beton_banche_dalle", "d:beton_banche_escalier", "d:beton_banche")
    beton, dalle, bande = "d:beton_banche", "d:beton_banche_dalle[type=bottom]", "purple_concrete"
    v.boite(1, -3, 1, 31, -1, 13, beton)
    v.boite(1, 0, 14, 31, 0, 28, "d:beton_piste")
    v.vide(1, 1, 14, 31, 9, 28)
    com = {"d": ("porte", "d:porte_atelier"), "S": ("porte", "d:porte_station_service"), "s": ("porte", "d:porte_sanitaires"), "K": ("fen", "claustra", 1, 2), "g": ("bloc_mur", "glass_pane", 1, 3), "V": ("vide", 4),
           "l": ("h", "c:neon_plafond[lit=true]"), "L": ("h", "c:ampoule_fil[lit=true]")}
    Etage(v, 1, 1, 0, 4, """
###K####K####K####K####K####K##
#a..b%6.%r.r.r.f%1..2..3.44.5.#
#....%..s.......%.............#
#....%7.%.......%.............#
#.c..%%%%.R.R...%7............#
#....d..........%...........8.#
#....%.....l....d.............#
#%d%%%.R.R......%.........T...#
#....%..........%L...........L#
#e...%.....R.R..%.............#
#h..i%C$C.....p.%9....w.......#
#....%..........%.............#
###K###ggg#SS#ggg##VVVV##VVVV##
""", dict(com, **{
        "a": ("m", "bureau_metal", "south"), "b": ("c", "t1_classeur_metal", "south"), "c": ("m", "chaise_bureau_renversee", "south"), "6": ("m", "toilettes", "south"), "7": ("m", "lavabo_colonne", "north"),
        "r": ("m", "rayon_magasin", "south"), "f": ("c", "t1_frigo_boissons", "south"), "R": ("m", "rayon_magasin_vide", "south"), "C": ("m", "comptoir_accueil", "south"), "$": ("b", "d:comptoir_caisse[facing=south]"), "p": ("b", "d:presentoir_huile[facing=west]"),
        "1": ("c", "t2_etabli_outils", "south"), "2": ("c", "t1_etagere_garage_double", "south"), "3": ("c", "t2_etagere_garage_penchee", "south"), "4": ("c", "t1_pneus", "south"), "5": ("c", "t2_servante", "south"),
        "8": ("m", "touret_cable", "west"), "9": ("c", "t3_jerricans_essence", "east"), "T": ("m", "etagere_garage_tombee", "south"), "w": ("m", "table_renversee", "south"), "e": ("m", "table_chevet", "east"), "h": ("c", "t1_vestiaire", "east"), "i": ("c", "t1_mini_frigo", "north"),
    }), mur=m.mur, cloison=m.mur, sols=("d:beton_piste", "white_wool"), plafond=beton)
    v.boite(7, 0, 2, 16, 0, 12, "white_wool"); v.boite(2, 0, 2, 5, 0, 12, "d:bois_palmier")
    v.vide(22, -2, 7, 26, 0, 7); v.boite(22, -3, 7, 26, -3, 7, beton); v.volee(26, -2, 7, "east", 3, "d:beton_banche_escalier", sous=beton)      # fosse de l'atelier
    # toit plat, bandeau de couleur passée
    v.boite(1, 5, 1, 31, 5, 13, beton)
    v.murs(1, 6, 1, 31, 6, 13, m.mur); v.murs(1, 7, 1, 31, 7, 13, dalle)
    v.boite(1, 5, 13, 31, 5, 13, bande)
    # auvent des pompes
    v.boite(3, 6, 15, 19, 6, 26, "d:tole_blanche"); v.murs(3, 6, 15, 19, 6, 26, bande); v.boite(3, 7, 15, 19, 7, 26, dalle); v.boite(3, 8, 15, 19, 9, 26, "")
    for z in (18, 23):
        v.boite(6, 1, z, 16, 1, z, dalle)
        for x in (7, 15):
            v.boite(x, 1, z, x, 5, z, beton)
        for x in (10, 12):
            v.pose(x, 1, z, beton)
            v.pose(x, 2, z, "d:pompe_essence[facing=south,partie=bas]"); v.pose(x, 3, z, "d:pompe_essence[facing=south,partie=haut]")
    for x, z in ((9, 20), (13, 20), (11, 25)):
        v.pose(x, 5, z, "c:neon_plafond[lit=true]")
    # enseigne muette, pneus, épave, réservoir sur pieds derrière l'atelier
    v.boite(29, 1, 26, 29, 6, 26, "d:tole_larmee"); v.boite(28, 7, 26, 30, 9, 26, bande); v.boite(28, 8, 26, 30, 8, 26, "d:enduit_blanc")
    v.conteneur(25, 1, 20, "vehicules_voiture_civile_5_orange", "south")
    for x, z, n, f in ((21, 14, "t1_pneus", "south"), (2, 16, "t1_fut_brule", "east"), (30, 15, "t1_bac_roulant", "west")):
        v.conteneur(x, 1, z, n, f)
    for x in (24, 29):
        for z in (3, 7):
            v.boite(x, 6, z, x, 8, z, "d:tole_larmee_mur")
    v.boite(24, 9, 3, 29, 9, 7, "d:tole_larmee"); v.murs(24, 10, 3, 29, 11, 7, "d:tole_blanche"); v.boite(25, 10, 4, 28, 11, 6, "water"); v.boite(24, 12, 3, 29, 12, 7, "d:tole_larmee_dalle[type=bottom]")
    v.meuble(10, 6, 5, "parabole_sol", "south")
    v.meuble(14, 4, 14, "climatiseur", "south") if v.libre(14, 4, 14) else None
    v.usure(1, 1, 1, 31, 4, 13, "d:enduit_blanc", "d:enduit_blanc_use", .07)
    v.usure(1, 0, 14, 31, 0, 28, "d:beton_piste", "d:sable_tasse", .14)
    v.entree(12, 28); v.entree(22, 28)
    D.abimer(v, o.get("degats"), lambda: trou_toit(v, 21, 5, 3), lambda: mur_ouvert(v, 1, 1, 9, "west", 3, 4), lambda: incendie(v, 7, 0, 1, 17, 5, 13, .7))
