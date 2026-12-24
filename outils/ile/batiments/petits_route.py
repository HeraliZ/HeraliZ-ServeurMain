"""Petits lieux de bord de route : accident, barrages, camions, convoi, station, motel, routier, aire, arrêt, cabine, passage à niveau, tunnel, hélicoptère, marché.
Ceux qui sont SUR la chaussée ont v.notes["sol"] = "pilotis" (rien n'est aplani, la route reste telle quelle) et v.notes["axe_route"] = z de l'axe ; tout y est posé à y >= 1."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from registre import batiment  # noqa: E402
from _petits import *  # noqa: E402,F401,F403
from volume import Volume  # noqa: E402
from _grands import poser_grand, emprise  # noqa: E402

R_ = ("route",)
VOITURES = ["vehicules_voiture_civile_5_bleue", "vehicules_voiture_civile_5_rouge", "vehicules_voiture_civile_1_verte", "vehicules_voiture_civile_1_rouge", "vehicules_voiture_civile_5_jaune", "vehicules_voiture_civile_1_jaune",
            "vehicules_voiture_civile_5_orange"]


def camion(brule=False, bache=True, couleur="d:carlingue_kaki", toile="d:bache_kaki", pneus=True):
    """Camion bâché de blocs, nez vers l'est : 9 x 4 x 3 (y = 0 : première case au-dessus de la route)."""
    c = Volume(9, 5, 3)
    k = "warped_planks" if brule else couleur
    kd, ke = ("warped_slab", "warped_stairs") if brule else (couleur + "_dalle", couleur + "_escalier")
    c.boite(0, 0, 1, 8, 0, 1, "polished_deepslate")
    for x in (1, 2, 7):
        for z in (0, 2):
            c.pose(x, 0, z, "d:pneu") if pneus else None
    c.boite(0, 1, 0, 5, 1, 2, k); c.boite(6, 1, 0, 8, 1, 2, k)              # plateau, capot
    c.boite(6, 2, 0, 7, 2, 2, "air"); c.boite(6, 2, 0, 6, 2, 2, k); c.boite(7, 2, 0, 7, 2, 2, "gray_stained_glass_pane" if not brule else "iron_bars"); c.boite(6, 3, 0, 7, 3, 2, kd)
    c.pose(8, 0, 0, st("polished_deepslate_stairs", "west", "top")); c.pose(8, 0, 2, st("polished_deepslate_stairs", "west", "top"))
    for z in (0, 2):                                                       # ridelles
        c.boite(0, 2, z, 5, 2, z, ("crimson_fence" if brule else toile) if bache else ("spruce_fence" if not brule else "crimson_fence"))
    if bache and not brule:
        c.boite(0, 3, 0, 5, 3, 0, st(toile + "_escalier", "south")); c.boite(0, 3, 2, 5, 3, 2, st(toile + "_escalier", "north")); c.boite(0, 4, 1, 5, 4, 1, sl(toile + "_dalle"))
    elif brule:
        for x in (0, 2, 5):
            c.pose(x, 3, 0, "crimson_fence"); c.pose(x, 3, 2, "crimson_fence")
    return c


def _tache_sang(v, x, z, forme="grande_flaque", f="south"):
    if v.lire(x, 1, z) == 0:
        v.pose(x, 1, z, "d:tache_sang[forme=%s,facing=%s,pose=sol]" % (forme, f))


@batiment("petit_accident", "petit", (19, 6, 15), niveau=1, zones=R_, note="accident : deux voitures encastrées, une sur le toit, valises éventrées")
def petit_accident(v, alea, o):
    v.notes["sol"], v.notes["axe_route"] = "pilotis", 7
    a, b, c = (VOITURES[int(i)] for i in alea.permutation(len(VOITURES))[:3])
    v.conteneur(6, 1, 4, a, "west")                                        # la voie du sud (z 7 à 10) reste libre d'un bout à l'autre : une voiture passe
    n_ = choix(v, o, "autre", ["vehicules_camionnette_rouge", "vehicules_camionnette_verte", b])
    for x, z in ((11, 3), (12, 3), (13, 3), (14, 3)):                      # venue du bas-côté nord, contre l'aile de la première (les grandes berlines font une case de plus)
        if v.conteneur(x, 1, z, n_, "north"):
            break
    v.avis[:] = [k for k in v.avis if "ne tient pas" not in k]
    v.pose(16, 1, 3, "u:epave_retournee[facing=%s]" % ("east" if alea.random() < .5 else "south"))
    # débris, valises, traînée de sang vers le fossé
    v.conteneur(8, 1, 2, "t1_valise_ouverte", "south"); v.conteneur(1, 1, 12, "t2_valise", "south"); v.conteneur(14, 1, 12, "t1_sac_a_main", "west"); v.conteneur(4, 1, 2, "t1_tas_vetements", "south")
    _tache_sang(v, 8, 9); _tache_sang(v, 7, 10, "trainee", "west"); _tache_sang(v, 6, 11, "trainee", "west"); _tache_sang(v, 5, 12, "gouttes")
    v.pose(14, 1, 5, "d:jonchee"); v.pose(9, 1, 11, "d:gravats[taille=petit]")
    v.pose(1, 1, 6, "d:barrage_routier[facing=west]"); v.pose(1, 1, 3, "d:barrage_routier[facing=west]")
    v.conteneur(3, 1, 13, "t1_cadavre_zombie_%d" % int(alea.integers(1, 6)), "south") if chance(v, None, "", .6) else None
    surprise(v, o, [(15, 1, 12, "t3_sac_secours", "north"), (17, 1, 6, "t3_sac_saisie", "west"), (16, 1, 12, "t3_valise_arme", "north")], 1, .6)
    v.entree(0, 7, "west"); v.entree(18, 7, "east", principale=False)


@batiment("petit_barrage", "petit", (21, 8, 17), niveau=3, zones=R_, note="barrage de police abandonné : chicane de béton, herse, voiture de patrouille, guérite")
def petit_barrage(v, alea, o):
    """La chicane se passe en voiture : trois blocs libres au sud du premier mur (z 9 à 11), trois au nord du second (z 5 à 7), neuf blocs entre les deux pour tourner."""
    v.notes["sol"], v.notes["axe_route"] = "pilotis", 8
    beton = "d:beton_banche_mur"
    for x, z0, z1 in ((4, 3, 8), (14, 8, 13)):                              # deux demi-barrages décalés
        v.boite(x, 1, z0, x, 1, z1, beton)
        for z in (z0, z1):
            v.pose(x, 2, z, sl("d:beton_banche_dalle"))
    for x, z, f in ((2, 3, "west"), (2, 7, "west"), (17, 9, "east"), (17, 13, "east")):
        v.pose(x, 1, z, "d:barrage_routier[facing=%s]" % f)
    v.conteneur(9, 1, 13, "vehicules_voiture_de_police", "west")
    # poste de garde contre l'accotement nord : sacs de sable, guérite de planches
    v.boite(8, 1, 1, 11, 1, 1, "c:sacs_sable"); v.pose(8, 1, 2, "c:sacs_sable"); v.pose(8, 1, 3, "c:sacs_sable"); v.pose(11, 1, 3, "c:sacs_sable"); v.boite(8, 2, 1, 11, 2, 1, "c:sacs_sable")
    for x, z in ((8, 1), (11, 1), (8, 4), (11, 4)):
        v.boite(x, 1 if v.lire(x, 1, z) == 0 else 2, z, x, 3, z, "spruce_fence") if v.lire(x, 2, z) == 0 else v.pose(x, 3, z, "spruce_fence")
    v.boite(7, 4, 0, 12, 4, 5, sl("d:bache_kaki_dalle"))
    v.conteneur(9, 1, 2, "t3_bureau_renverse", "south"); v.conteneur(9, 1, 3, "t3_caisse_police", "east")
    v.pose(16, 1, 11, "u:herisson[facing=north]") if "heralisz_utils:herisson" in B.DEFS else None
    for x, z in ((18, 11), (18, 14), (1, 5), (2, 5)):
        v.pose(x, 1, z, "u:herisson[facing=%s]" % ("east" if z % 4 else "north"))
    for z in (1, 2, 14, 15):
        v.pose(4 if z < 9 else 14, 1, z, "u:barbeles[facing=west]")
    v.conteneur(5, 1, 3, "t3_herse_cloutee", "east"); v.conteneur(15, 1, 10, "t3_boucliers", "east"); v.conteneur(15, 1, 13, "t1_poubelle_metal", "north")
    v.meuble(1, 1, 13, "panneau_stop", "west")
    _tache_sang(v, 10, 7); _tache_sang(v, 11, 7, "eclaboussures"); v.pose(6, 1, 4, "d:sac_mortuaire[facing=south]") if chance(v, None, "", .5) else None
    surprise(v, o, [(10, 1, 3, "t4_casier_militaire_ouvert", "south"), (10, 1, 3, "t4_caisses_munitions", "south"), (10, 1, 3, "t4_caisse_radio", "south")], 1)
    v.entree(0, 9, "west"); v.entree(20, 7, "east", principale=False)


@batiment("petit_bus_travers", "petit", (17, 8, 19), niveau=2, zones=R_, note="bus en travers de la route, campement de rescapés contre son flanc")
def petit_bus_travers(v, alea, o):
    """Le bus barre la chaussée mais laisse trois blocs au sud (z 13 à 15, sur l'accotement d'une nationale) : une voiture passe au ras de son nez."""
    v.notes["sol"], v.notes["axe_route"] = "pilotis", 9
    k = choix(v, o, "bus", ["autocar", "bleu", "autocar", "vert"])
    if k == "autocar":
        poser_grand(v, 5, 1, 3, "autocar_accidente", "south")
    else:
        v.conteneur(6, 1, 7, "vehicules_bus_" + k, "south")
    # barricade au nord du bus
    for z, e in ((2, "d:pneu"), (1, "orange_wool"), (0, "c:sacs_sable")):
        v.pose(6, 1, z, e) if v.lire(6, 1, z) == 0 else None; v.pose(7, 1, z, e if z != 1 else "d:pneu") if v.lire(7, 1, z) == 0 else None
    v.pose(6, 2, 1, "d:barricade[facing=west]") if v.lire(6, 2, 1) == 0 else None
    # auvent de bâche au levant
    for z in (4, 10):
        v.boite(12, 1, z, 12, 2, z, "spruce_fence")
    for x in range(8, 14):
        for z in range(3, 12):
            v.pose(x, 3, z, sl("d:bache_kaki_dalle", "top" if x < 11 else "bottom")) if not (x > 12 and z in (3, 11)) and v.lire(x, 3, z) == 0 else None
    v.pose(9, 1, 4, "gray_carpet"); v.pose(10, 1, 4, "gray_carpet"); v.pose(9, 1, 5, "green_carpet"); v.pose(10, 1, 5, "green_carpet")
    v.conteneur(11, 1, 9, "t1_canape", "west"); v.conteneur(13, 1, 7, "t1_fut_brule", "west"); v.pose(12, 1, 6, "d:pneu")
    v.conteneur(9, 1, 10, "t1_sacs_courses", "north"); v.conteneur(11, 1, 3, "t2_glaciere", "south"); v.conteneur(3, 1, 5, "t1_valise_ouverte", "west"); v.conteneur(2, 1, 9, "t1_sac_a_main", "west")
    v.pose(3, 1, 11, "d:jonchee"); v.pose(3, 1, 3, "d:jonchee")
    surprise(v, o, [(9, 1, 9, "t4_rations", "north"), (12, 1, 11, "t3_sac_police", "north"), (13, 1, 5, "t4_gilets_pare_balles", "west")], 1, .6)
    v.entree(0, 14, "west"); v.entree(16, 14, "east", principale=False)


@batiment("petit_camion_renverse", "petit", (25, 6, 17), niveau=2, zones=R_, note="semi-remorque couchée en travers de la chaussée, cargaison éparpillée")
def petit_camion_renverse(v, alea, o):
    v.notes["sol"], v.notes["axe_route"] = "pilotis", 8
    poser_grand(v, 3, 1, 5, "semi_remorque_couche", "west")                  # la voie du sud (z 9 à 11) reste libre
    v.vide(12, 1, 5, 16, 3, 8); v.conteneur(14, 1, 6, "t2_semi_remorque_couche_arriere", "west")          # l'arrière éventré se fouille
    _tache_sang(v, 1, 8); _tache_sang(v, 1, 9, "trainee", "south"); _tache_sang(v, 1, 10, "gouttes")
    # cargaison : elle s'est ouverte comme une boîte, tout a glissé vers l'est
    for x, z, e in ((18, 4, "orange_wool"), (22, 8, "orange_wool"), (19, 13, "orange_wool"), (23, 4, "orange_wool")):
        v.pose(x, 1, z, e)
    v.conteneur(20, 1, 6, "t1_palette_cartons", "south"); v.conteneur(21, 1, 12, "t1_cartons_demenagement", "south"); v.conteneur(18, 1, 7, "t2_cartons_eventres", "east"); v.conteneur(16, 1, 12, "t1_cartons_eventres", "south")
    v.conteneur(20, 1, 2, choix(v, o, "vivres", ["nourriture2_rayon_magasin_tombe", "nourriture3_loot_nourriture_1", "t2_etagere_garage_tombee", "nourriture2_etagere_conserves_tombee"]), "south")
    for x, z in ((21, 4), (23, 12), (17, 13), (17, 3)):
        v.pose(x, 1, z, "d:jonchee") if v.lire(x, 1, z) == 0 else None
    v.meuble(14, 1, 13, "papiers_au_sol", "south"); v.pose(4, 1, 3, "d:barrage_routier[facing=west]"); v.pose(12, 1, 3, "d:pneu")
    surprise(v, o, [(23, 1, 6, "t4_caisse_conserves", "west"), (23, 1, 13, "t3_caisse_douane", "west"), (22, 1, 14, "t5_aide_humanitaire", "south")], 1, .7)
    v.entree(24, 8, "east"); v.entree(0, 4, "west", principale=False)


@batiment("petit_convoi", "petit", (25, 6, 21), niveau=4, zones=R_, note="convoi militaire attaqué : deux camions criblés à fouiller, char ou voiture en tête, caisses ouvertes")
def petit_convoi(v, alea, o):
    v.notes["sol"], v.notes["axe_route"] = "pilotis", 10
    v.conteneur(5, 1, 7, "t4_camion_militaire_abime", "east")
    v.conteneur(13, 1, 13, "t4_camion_militaire_abime", "east" if alea.random() < .6 else "west")
    if chance(v, o, "char", .6):
        v.conteneur(19, 1, 6, "vehicules_char_t_34_detruit", "east")
    else:
        v.conteneur(19, 1, 7, "vehicules_pick_up", "west"); v.conteneur(21, 1, 3, "t5_mitrailleuse_trepied", "west")
    # impacts, corps, matériel tombé
    for x, z, t in ((9, 17, "moyen"), (17, 16, "grand"), (22, 13, "moyen")):
        v.pose(x, 1, z, "d:gravats[taille=%s]" % t)
    v.pose(7, 1, 15, "d:sac_mortuaire[facing=east]"); v.pose(5, 1, 16, "d:sac_mortuaire[facing=south]"); _tache_sang(v, 10, 8); _tache_sang(v, 8, 13); _tache_sang(v, 9, 12, "eclaboussures"); _tache_sang(v, 8, 14, "trainee", "south")
    for x, z in ((2, 14), (3, 14), (4, 14), (1, 15)):
        v.meuble(x, 1, z, "sacs_sable", "north")
    v.conteneur(3, 1, 16, "t4_caisses_munitions", "north"); v.conteneur(10, 1, 6, "t4_caisses_militaires_renversees", "south"); v.conteneur(12, 1, 17, "t4_sac_a_dos", "north"); v.conteneur(1, 1, 4, "t4_jerricans", "south")
    surprise(v, o, [(14, 1, 18, "t5_caisse_lance_roquettes", "south"), (16, 1, 3, "t5_casier_militaire_tombe", "south"), (18, 1, 18, "t5_caisse_optiques", "north")], 1, .75)
    v.entree(0, 11, "west"); v.entree(24, 11, "east", principale=False)


def _enseigne(v, x, z, h=6, l=3, e="polished_deepslate", panneau="white_concrete"):
    """Totem de bord de route sans nom : mât et caisson."""
    v.boite(x, 1, z, x, h - 1, z, e + "_wall"); v.boite(x, h, z, x + l - 1, h + 1, z, panneau); v.boite(x, h + 2, z, x + l - 1, h + 2, z, sl(e + "_slab"))


@batiment("petit_station_service", "commerce", (25, 9, 23), niveau=2, zones=R_, cave=3, note="station-service isolée : auvent, deux pompes, boutique pillée, réserve et atelier")
def petit_station_service(v, alea, o):
    mur, acc = choix(v, o, "mur", [("white_concrete", "red_concrete"), ("d:enduit_blanc", "polished_deepslate"), ("white_terracotta", "polished_deepslate")])
    # bâtiment : boutique, réserve, atelier
    x0, x1, z0, z1 = 2, 20, 2, 9
    v.piece(x0, 0, z0, x1, 4, z1, mur=mur, sol="white_wool", plafond="smooth_stone")
    v.murs(x0, 1, z0, x1, 1, z1, "stone_bricks")
    v.boite(x0 - 1, 5, z0 - 1, x1 + 1, 5, z1 + 1, sl("smooth_stone_slab")); v.murs(x0, 5, z0, x1, 5, z1, "polished_deepslate")
    v.boite(x0, 4, z1, 14, 4, z1, acc)
    # vitrine et porte
    for x in (4, 5, 6, 9, 10, 11):
        v.boite(x, 1, z1, x, 3, z1, "glass_pane")
    for i, x in enumerate((5, 10)):
        if alea.random() < .6:
            v.pose(x, 2 + i, z1, "air")
    v.porte(7, 1, z1, "d:porte_station_service", "south", ouverte=True); v.pose(8, 1, z1, "stone_bricks"); v.boite(8, 2, z1, 8, 3, z1, mur); v.pose(7, 3, z1, mur); v.entree(7, z1 + 1)
    v.boite(3, 1, z1, 3, 3, z1, mur); v.boite(12, 1, z1, 13, 3, z1, mur)
    # cloisons
    v.boite(14, 1, 3, 14, 3, 8, mur); v.boite(3, 1, 5, 13, 3, 5, "d:carrelage_blanc"); v.boite(9, 1, 3, 9, 3, 4, "d:carrelage_blanc")
    v.porte(11, 1, 5, "acacia_door", "north"); v.porte(5, 1, 5, "d:porte_sanitaires", "north")
    v.porte(12, 1, z0, "acacia_door", "north"); v.entree(12, z0 - 1, "north", principale=False)
    # boutique
    v.pose(4, 1, 7, "d:comptoir_caisse[facing=east]"); v.meuble(4, 1, 8, "comptoir_accueil", "east")
    v.conteneur(3, 1, 6, "t1_presentoir_journaux", "east"); v.pose(3, 1, 7, "d:chaise_metal[facing=east]")
    v.conteneur(9, 1, 7, "nourriture1_rayon_magasin", "east"); v.conteneur(7, 1, 7, "t1_rayon_magasin_tombe", "east")
    v.conteneur(12, 1, 6, "t1_frigo_boissons", "south"); v.conteneur(13, 1, 6, "t1_distributeur_snacks", "south"); v.pose(13, 1, 8, "d:presentoir_huile[facing=west]"); v.meuble(11, 1, 8, "rayon_magasin_vide", "north")
    v.meuble(12, 1, 8, "chariot_courses", "south"); v.pose(8, 1, 6, "d:jonchee"); v.pose(10, 1, 7, "d:jonchee")
    v.meuble(6, 3, 7, "neon_plafonnier_eteint", "south"); v.meuble(10, 3, 7, "neon_plafonnier", "south")
    # toilettes, réserve
    v.pose(4, 1, 3, "d:toilettes_sales[facing=south]"); v.pose(7, 1, 3, "d:lavabo_sale[facing=south]")
    v.conteneur(10, 1, 3, "t2_cartons", "south"); v.conteneur(13, 1, 3, "t2_etagere_garage_penchee", "west")
    # atelier : porte de garage relevée, pont, établi
    v.vide(16, 1, z1, 18, 3, z1); v.boite(15, 0, 3, 19, 0, 8, "smooth_stone"); v.boite(16, 4, z1, 18, 4, z1, "polished_deepslate"); v.entree(17, z1 + 1, principale=False)
    v.conteneur(15, 1, 3, "t2_etabli_outils", "south"); v.conteneur(18, 1, 3, "t2_servante", "south"); v.conteneur(19, 1, 5, "t2_etagere_atelier_penchee", "west"); v.pose(19, 1, 6, "d:pneu"); v.pose(19, 2, 6, "d:pneu"); v.conteneur(19, 1, 8, "t3_jerricans_essence", "west")
    v.pose(17, 1, 5, "u:epave_bleue[facing=south]") if chance(v, None, "", .5) else None
    fenetre(v, x1, 2, 5, "east", 2, 1)
    # auvent des pompes
    for x in (6, 16):
        v.boite(x, 1, 16, x, 5, 16, "polished_deepslate_wall"); v.boite(x - 1, 0, 14, x + 1, 0, 18, "smooth_stone")
    v.boite(3, 6, 13, 19, 6, 19, "white_concrete" if acc != "red_concrete" else acc); v.boite(4, 6, 14, 18, 6, 18, "smooth_stone"); v.boite(4, 7, 14, 18, 7, 18, sl("smooth_stone_slab"))
    for x in (6, 16):
        for z in (14, 18):
            v.pose(x, 1, z, "d:pompe_essence[facing=%s,partie=bas]" % ("north" if z == 14 else "south")); v.pose(x, 2, z, "d:pompe_essence[facing=%s,partie=haut]" % ("north" if z == 14 else "south"))
    for x in (9, 13):
        v.meuble(x, 5, 16, "neon_plafonnier_eteint" if x == 9 else "neon_plafonnier", "south")
    # aire goudronnée aux bords irréguliers
    n = champ(v, ech=3)
    for x in range(v.l):
        for z in range(10, 23):
            if v.lire(x, 0, z) == 0 and 1 + n[z, x] * 1.2 <= x <= 22 + n[z, x] * 1.2:
                v.pose(x, 0, z, "black_wool" if n[z, x] > -.62 else "gravel")
    v.conteneur(10, 1, 15, VOITURES[int(alea.integers(len(VOITURES)))], "west")
    _enseigne(v, 21, 21, 5, 3, panneau=mur); v.boite(21, 5, 21, 23, 5, 21, acc)
    v.conteneur(22, 1, 7, "t1_benne", "east"); v.conteneur(1, 1, 8, "t1_poubelle_metal", "west")
    surprise(v, o, [(3, 1, 8, "t3_valise_arme", "east"), (12, 1, 3, "t4_jerricans", "south"), (10, 1, 4, "t3_caisse_cartouches", "north")], 1)
    fondations(v, "stone_bricks")


@batiment("petit_motel", "commerce", (25, 9, 20), niveau=2, zones=R_, cave=3, note="motel de bord de route : réception, quatre chambres avec salle d'eau, coursive, parking")
def petit_motel(v, alea, o):
    mur = choix(v, o, "mur", ["d:enduit_blanc", "orange_concrete", "red_terracotta"])
    toit = choix(v, o, "toit", ["d:tuile_grise", "d:tuile_brune"])
    x0, x1, z0, z1 = 1, 23, 2, 10
    v.piece(x0, 0, z0, x1, 4, z1, mur=mur, sol="spruce_planks", plafond="spruce_planks"); v.murs(x0, 1, z0, x1, 1, z1, "stone_bricks")
    # toit débordant sur la coursive
    v.toit_pentes(x0, z0, x1, z1 + 2, 4, esc(toit), "x", pignon=mur, pente=.5)
    for x in range(x0, x1 + 1, 4):
        v.boite(x, 1, 12, x, 3, 12, "stripped_dark_oak_log")
    v.boite(x0, 0, 11, x1, 0, 13, "stone_bricks"); v.boite(x0, 4, z1 + 1, x1, 4, 12, "spruce_planks"); v.boite(x0, 4, 12, x1, 4, 12, "stripped_dark_oak_log[axis=x]")
    # quatre chambres de quatre blocs et la réception au bout
    ouvertes = alea.permutation(4)[:2]
    for i in range(4):
        a, b = x0 + 4 * i, x0 + 4 * i + 4
        v.boite(b, 1, z0 + 1, b, 3, z1 - 1, mur)
        ix = (a + 1, a + 2, a + 3)
        v.boite(ix[0], 0, z0 + 1, ix[2], 0, 4, "white_wool"); v.boite(ix[0], 1, 5, ix[2], 3, 5, "d:carrelage_blanc")   # salle d'eau au fond
        v.porte(ix[2], 1, 5, "d:porte_motel", "south"); v.pose(ix[0], 1, 3, "d:toilettes_sales[facing=south]"); v.pose(ix[1], 1, 3, "d:lavabo_sale[facing=south]"); v.meuble(ix[2], 1, 3, "douche", "west") if i % 2 else None
        fenetre(v, ix[1], 3, z0, "north", 1, 1)
        v.porte(ix[2], 1, z1, "d:porte_motel", "south", ouverte=bool(i in ouvertes)); v.entree(ix[2], z1 + 1, principale=(i == 0)); v.boite(ix[0], 2, z1, ix[1], 3, z1, "glass_pane")
        # lit face à la télé
        v.meuble(ix[0], 1, 8, "lit_simple" if i % 2 else "lit_double", "south")
        v.conteneur(ix[0], 1, 6, ["t1_table_chevet", "t1_valise_ouverte", "t1_tas_vetements", "t1_table_chevet"][i], "south")
        if i % 2:
            v.conteneur(ix[1], 1, 6, ["t2_valise", "t2_table_chevet", "t2_sac_sport", "t1_cartons_eventres"][i], "south")
        v.pose(ix[2], 1, 9, "red_carpet") if i < 2 else v.pose(ix[2], 1, 9, "gray_carpet")
        v.pose(ix[1], 3, 7, "d:lampe_suspendue[taille=petit]")
        v.pose(a + 4, 2, 11, "d:lanterne_fer[pose=mur,facing=south]") if i % 2 else None
    combles(v, 5)
    v.boite(18, 0, 3, 22, 0, 9, "white_wool"); v.boite(19, 1, 5, 22, 3, 5, "d:carrelage_blanc"); v.porte(20, 1, 5, "dark_oak_door", "north")
    v.porte(19, 1, z1, "birch_door", "south", ouverte=True); v.entree(19, z1 + 1, principale=False); v.boite(20, 1, z1, 22, 3, z1, "glass_pane")
    v.conteneur(21, 1, 7, "t1_comptoir_accueil", "west"); v.pose(21, 1, 6, "d:comptoir_caisse[facing=west]")
    v.conteneur(22, 1, 9, "t2_classeur_ouvert", "west"); v.conteneur(18, 1, 6, "t1_distributeur_snacks", "south"); v.conteneur(18, 1, 8, "t1_fauteuil", "east"); v.meuble(22, 1, 7, "chaise_bureau", "west")
    v.conteneur(19, 1, 3, "t1_chariot_menage", "south"); v.conteneur(22, 1, 3, "t1_machine_a_laver", "south"); v.conteneur(21, 1, 3, "t1_chariot_linge", "south"); v.porte(x1, 1, 4, "acacia_door", "east"); v.entree(x1 + 1, 4, "east", principale=False)
    # parking gravillonné, voiture, enseigne
    n = champ(v, ech=3)
    for x in range(v.l):
        for z in range(14, 20):
            if n[z, x] > -.7 and 0 < x < 24:
                v.pose(x, 0, z, "gravel" if n[z, x] < .35 else "coarse_dirt")
    v.conteneur(6, 1, 16, VOITURES[int(alea.integers(len(VOITURES)))], "south"); _enseigne(v, 20, 18, 5, 3, "polished_deepslate", mur)
    v.conteneur(11, 1, 11, "t1_corbeille_rue", "south"); v.pose(15, 1, 11, "d:chaise_metal[facing=south]")
    surprise(v, o, [(18, 1, 3, "t3_valise_arme", "south"), (18, 1, 4, "t3_sac_tactique", "east"), (18, 1, 3, "t4_sac_marin", "south")], 1)
    fondations(v, "stone_bricks")


@batiment("petit_routier", "commerce", (25, 9, 21), niveau=2, zones=R_, cave=3, note="restaurant routier : salle à banquettes, comptoir, cuisine, chambre froide, terrasse")
def petit_routier(v, alea, o):
    mur, acc = choix(v, o, "mur", [("gray_terracotta", "smooth_stone"), ("white_concrete", "polished_deepslate"), ("mangrove_planks", "stone_bricks")])
    x0, x1, z0, z1 = 2, 20, 2, 11
    v.piece(x0, 0, z0, x1, 5, z1, mur=mur, sol="smooth_quartz", plafond="smooth_stone"); v.murs(x0, 1, z0, x1, 1, z1, "stone_bricks")
    v.boite(x0, 5, z0, x1, 5, z1, acc); v.boite(x0 - 1, 6, z0 - 1, x1 + 1, 6, z1 + 1, sl("smooth_stone_slab")); v.murs(x0, 6, z0, x1, 6, z1, acc)
    # grande baie, sas d'entrée
    for x in list(range(4, 9)) + list(range(13, 19)):
        v.boite(x, 2, z1, x, 3, z1, "glass_pane")
    v.boite(9, 1, z1, 12, 4, z1, acc); (v.porte(10, 1, z1, "birch_door", "south", "left", True), v.porte(11, 1, z1, "birch_door", "south", "right", False))
    v.entree(10, z1 + 1); v.boite(8, 4, 12, 13, 4, 13, sl(acc + "_slab" if acc in ("smooth_stone", "polished_deepslate") else "stone_brick_slab", "bottom")); v.boite(8, 1, 13, 8, 3, 13, "polished_deepslate_wall"); v.boite(13, 1, 13, 13, 3, 13, "polished_deepslate_wall")
    v.boite(8, 0, 12, 13, 0, 13, "smooth_stone")
    # cuisine derrière, chambre froide, sanitaires
    v.boite(3, 1, 6, 19, 4, 6, "d:carrelage_blanc"); v.boite(13, 1, 3, 13, 4, 5, "d:carrelage_blanc"); v.boite(8, 2, 6, 11, 3, 6, "air")
    v.boite(3, 0, 3, 12, 0, 5, "polished_deepslate")
    v.porte(5, 1, 6, "acacia_door", "south"); v.porte(17, 1, 6, "d:porte_sanitaires", "south"); v.porte(4, 1, z0, "acacia_door", "north"); v.entree(4, z0 - 1, "north", principale=False)
    v.conteneur(6, 1, 3, "t1_cuisiniere", "south"); v.meuble(7, 1, 3, "cuisine_plaques", "south"); v.meuble(8, 1, 3, "cuisine_evier", "south"); v.conteneur(9, 1, 3, "nourriture1_cuisine_meuble_casse", "south"); v.meuble(10, 1, 3, "cuisine_meuble_bas", "south")
    v.conteneur(11, 1, 3, "t2_congelateur_coffre", "south"); v.conteneur(3, 1, 5, "nourriture2_etagere_conserves_penchee", "east"); v.conteneur(12, 1, 5, "nourriture2_refrigerateur_ouvert", "west")
    v.boite(8, 1, 6, 11, 1, 6, "smooth_quartz")
    v.pose(15, 1, 3, "d:toilettes_sales[facing=south]"); v.pose(19, 1, 3, "d:lavabo_sale[facing=west]"); v.pose(18, 1, 3, "d:toilettes_sales[facing=south]"); v.boite(16, 1, 3, 16, 3, 4, "d:carrelage_blanc")
    # comptoir et tabourets
    v.boite(7, 1, 8, 12, 1, 8, "dark_oak_planks"); v.pose(7, 1, 7, "dark_oak_planks"); v.pose(12, 1, 7, 1); v.pose(9, 2, 8, 1)
    v.pose(8, 1, 8, "d:comptoir_caisse[facing=south]")
    for x in (9, 10, 11, 12):
        v.meuble(x, 1, 9, "tabouret_bar", "north")
    v.conteneur(11, 1, 7, "t1_micro_ondes", "south")
    # banquettes près des vitres
    for x, f in ((4, 0), (7, 0), (14, 0), (17, 0)):
        v.pose(x, 1, 10, st("dark_oak_stairs", "west")); v.pose(x + 1, 1, 10, "d:table_bistrot"); v.pose(x + 2, 1, 10, st("dark_oak_stairs", "east")) if x != 7 else None
    v.pose(4, 1, 8, "d:table_bistrot"); v.pose(3, 1, 8, "d:chaise_bistrot[facing=east]"); v.pose(5, 1, 8, "d:chaise_bistrot[facing=west]")
    v.pose(15, 1, 8, "d:table_bistrot"); v.meuble(17, 1, 8, "chaise_bois_renversee", "west"); v.conteneur(19, 1, 8, "t1_distributeur_snacks", "west"); v.conteneur(3, 1, 9, "t1_sac_a_main", "east")
    for x in (5, 10, 16):
        v.pose(x, 4, 9, "d:lampe_suspendue[taille=moyen]")
    _tache_sang(v, 13, 9); _tache_sang(v, 13, 8, "trainee", "south")
    # parking, terrasse, benne
    n = champ(v, ech=3)
    for x in range(v.l):
        for z in range(12, 21):
            if v.lire(x, 0, z) == 0 and n[z, x] > -.72 and 1 <= x <= 23:
                v.pose(x, 0, z, "black_wool" if n[z, x] > -.3 else "gravel")
    v.conteneur(17, 1, 17, choix(v, o, "vehicule", ["vehicules_camionnette_verte", "vehicules_camionnette_rouge", "vehicules_camionnette_jaune"]), "west")
    v.pose(4, 1, 13, "d:table_bistrot"); v.pose(3, 1, 13, "d:chaise_metal[facing=east]"); v.meuble(5, 1, 14, "parasol", "south"); v.conteneur(22, 1, 5, "t1_benne", "east"); v.conteneur(1, 1, 5, "t1_caisses_biere", "west")
    _enseigne(v, 1, 19, 5, 3, "polished_deepslate", mur)
    surprise(v, o, [(9, 1, 7, "t3_valise_arme", "north"), (10, 1, 5, "t3_caisse_cartouches", "north"), (14, 1, 5, "t4_caisse_conserves", "north")], 1)
    fondations(v, "stone_bricks")


@batiment("petit_aire_repos", "petit", (25, 14, 19), niveau=1, zones=R_, cave=2, note="aire de repos : bloc sanitaire, tables sous les arbres, plan de l'île arraché")
def petit_aire_repos(v, alea, o):
    # sanitaires : petit pavillon de brique, toit sombre
    mur = choix(v, o, "mur", ["red_terracotta", "white_terracotta", "granite"])
    v.piece(3, 0, 2, 11, 4, 7, mur=mur, sol="white_wool", plafond="spruce_planks"); v.murs(3, 1, 2, 11, 1, 7, "stone_bricks")
    v.toit_pentes(3, 2, 11, 7, 4, "d:tuile_brune_escalier", "x", pignon=mur, pente=.5)
    v.boite(7, 1, 3, 7, 3, 6, "d:carrelage_blanc")
    for x, ch in ((5, 4), (9, 10)):
        v.porte(x, 1, 7, "d:porte_sanitaires", "south", ouverte=chance(v, None, "", .5)); v.entree(x, 8, principale=(x == 5))
        v.pose(ch, 1, 3, "d:toilettes_sales[facing=south]"); v.pose(x + (1 if x == 5 else -1), 1, 3, "d:lavabo_sale[facing=south]"); fenetre(v, x, 3, 2, "north", 1, 1)
    v.conteneur(4, 1, 6, "t1_chariot_menage", "east")
    v.boite(4, 0, 8, 10, 0, 9, "stone_bricks")
    # tables de pique-nique
    for x, z in ((15, 5), (20, 9), (15, 12)):
        if dessine("table_pique_nique"):
            v.meuble(x - 1, 1, z + 1, "table_pique_nique", "south")
            continue
        v.boite(x, 1, z, x + 1, 1, z, "d:table_rustique")
        for i in (0, 1):
            v.pose(x + i, 1, z - 1, st("spruce_stairs", "north")) ; v.pose(x + i, 1, z + 1, st("spruce_stairs", "south"))
    chene(v, 18, 4, 13, 1, .85); bouleau(v, 22, 8, 10, 1, .85); chene(v, 12, 13, 8, 1, .85)
    v.conteneur(17, 1, 8, "t1_corbeille_rue", "south"); v.conteneur(14, 1, 7, "t1_sacs_courses", "south"); v.conteneur(21, 1, 11, "t2_glaciere", "south")
    v.boite(8, 1, 12, 8, 2, 12, "spruce_fence"); v.boite(10, 1, 12, 10, 2, 12, "spruce_fence"); v.pose(9, 2, 12, "spruce_planks"); v.meuble(9, 2, 13, "tableau_liege", "south")
    # places de stationnement
    n = champ(v, ech=3)
    for x in range(v.l):
        for z in range(14, 19):
            if n[z, x] > -.72 and 1 <= x <= 23:
                v.pose(x, 0, z, "black_wool" if n[z, x] > -.35 else "gravel")
    v.conteneur(7, 1, 16, VOITURES[int(alea.integers(len(VOITURES)))], "west"); v.pose(18, 1, 16, "d:pneu") if chance(v, None, "", .5) else None
    chemin(v, [(5, 9), (9, 11), (14, 9), (19, 7)], "gravel", 1.4); chemin(v, [(9, 11), (11, 14)], "gravel", 1.6)
    surprise(v, o, [(3, 1, 11, "t3_coffre_pickup", "south"), (23, 1, 3, "t3_sac_tactique", "west"), (10, 1, 6, "t3_trousse_soins", "west")], 1, .45)
    fondations(v, "stone_bricks"); herbes(v, 16, ("grass", "grass", "dandelion"), (0, 0, 24, 13))


@batiment("petit_arret_bus", "petit", (11, 7, 9), niveau=1, zones=R_, cave=2, note="abribus de campagne en pierre et bois, banc, horaires, valise oubliée")
def petit_arret_bus(v, alea, o):
    mur, toit = choix(v, o, "mur", ["granite", "brown_concrete", "red_terracotta"]), choix(v, o, "toit", ["deepslate_tile", "d:tuile_brune", "d:bardeau"])
    v.boite(2, 0, 2, 8, 0, 6, "stone_bricks"); v.vide(2, 1, 2, 8, 3, 6)
    v.boite(2, 1, 2, 8, 3, 2, mur); v.boite(2, 1, 2, 2, 3, 4, mur); v.boite(8, 1, 2, 8, 3, 4, mur)
    for x in (2, 8):
        v.pose(x, 2, 3, "glass_pane" if x == 8 or alea.random() < .5 else "iron_bars"); v.boite(x, 1, 6, x, 3, 6, "stripped_dark_oak_log")
    (v.boite(2, 4, 6, 8, 4, 6, "stripped_dark_oak_log[axis=x]"), v.boite(2, 4, 2, 8, 4, 2, "stripped_dark_oak_log[axis=x]"))
    v.toit_pentes(2, 2, 8, 6, 4, esc(toit), "x", pignon=mur)
    combles(v, 5)
    for x in (3, 4, 5, 6):
        v.pose(x, 1, 3, st("spruce_stairs", "north"))
    v.meuble(5, 2, 3, "tableau_liege", "south") if v.libre(5, 2, 3) else None
    v.conteneur(7, 1, 3, choix(v, o, "oubli", ["t1_valise_ouverte", "t2_sacoche", "t1_cartable"]), "south"); v.conteneur(9, 1, 6, "t1_corbeille_rue", "south")
    v.meuble(1, 1, 7, choix(v, o, "panneau", ["panneau_limite", "panneau_virage"]), "south")
    v.pose(6, 1, 5, "d:jonchee"); surprise(v, o, [(7, 1, 4, "t3_sac_tactique", "west")], 1, .25)
    v.boite(2, 0, 7, 8, 0, 8, "stone_bricks"); v.entree(5, 8)
    fondations(v, "stone_bricks"); herbes(v, 10, ("grass", "fern", "dandelion"), contre=True)


@batiment("petit_cabine", "petit", (11, 7, 9), niveau=1, zones=R_, note="cabine téléphonique au bord d'un refuge gravillonné, banc, boîte aux lettres, combiné qui pend")
def petit_cabine(v, alea, o):
    tache(v, 5, 5, 4.6, 3.2, [("gravel", .85), ("coarse_dirt", 1)], flou=.35)
    v.pose(5, 0, 3, "smooth_stone"); v.meuble(5, 1, 3, "cabine_telephone", "south")
    v.boite(8, 1, 2, 8, 1, 2, "u:lampadaire_pied"); v.boite(8, 2, 2, 8, 4, 2, "u:lampadaire_mat"); v.pose(8, 5, 2, "u:lampadaire_tete[facing=south]")
    v.pose(2, 1, 4, "d:banc_parc_casse[facing=south]" if chance(v, None, "", .5) else "d:banc_parc[facing=south]"); v.meuble(3, 1, 3, "boite_lettres_pied", "south")
    v.conteneur(7, 1, 4, "t1_sac_a_main", "south") if chance(v, None, "", .6) else v.conteneur(7, 1, 4, "t1_presentoir_journaux", "south")
    v.conteneur(9, 1, 5, "t1_corbeille_rue", "west"); _tache_sang(v, 5, 4, "gouttes"); _tache_sang(v, 6, 5, "trainee")
    surprise(v, o, [(1, 1, 2, "t3_sac_police", "south"), (9, 1, 2, "t3_sac_tactique", "south")], 1, .35)
    for x, z in ((0, 1), (1, 1), (0, 2), (10, 1), (10, 3), (9, 1), (6, 1), (7, 1), (4, 1)):
        plante(v, x, z, "fern" if x % 2 else "grass")
    v.entree(5, 8)


def _maison_garde(v, alea, o):
    """Maison du garde-barrière : cuisine et registre des trains en bas, chambre sous le toit."""
    mur, toit = choix(v, o, "mur", ["brown_concrete", "gray_terracotta", "white_concrete"]), choix(v, o, "toit", ["deepslate_tile", "d:tuile_brune"])
    # maison du garde : cuisine en bas, chambre sous le toit
    x0, x1, z0, z1 = 2, 10, 2, 9
    v.piece(x0, 0, z0, x1, 4, z1, mur=mur, sol="spruce_planks", plafond="spruce_planks"); v.murs(x0, 1, z0, x1, 1, z1, "stone_bricks")
    v.vide(x0 + 1, 5, z0 + 1, x1 - 1, 8, z1 - 1); v.murs(x0, 5, z0, x1, 5, z1, mur)
    for x in (x0, x1):
        for z in (z0, z1):
            v.boite(x, 1, z, x, 5, z, "stone_bricks")
    v.toit_pentes(x0, z0, x1, z1, 5, esc(toit), "x", pignon=mur)
    v.porte(5, 1, z1, "dark_oak_door", "south", ouverte=True); v.entree(5, z1 + 1); v.porte(x1, 1, 5, "dark_oak_door", "east"); v.entree(x1 + 1, 5, "east", principale=False)
    for x in (3, 7):
        fenetre(v, x, 2, z1, "south", 1 if x == 3 else 2, 2, volet="dark_oak_trapdoor" if x == 7 else None, appui=None)
    fenetre(v, 5, 2, z0, "north", 2, 2); fenetre(v, x0, 6, 5, "west", 2, 2); fenetre(v, x1, 6, 5, "east", 2, 2)
    v.volee(4, 1, 3, "east", 4, "spruce_stairs")
    for x in range(4, 8):
        v.pose(x, 5, 4, "spruce_fence")
    v.conteneur(3, 1, 5, "t2_cuisiniere_bois", "east"); v.meuble(3, 1, 6, "cuisine_evier", "east"); v.conteneur(3, 1, 7, "nourriture1_refrigerateur_ouvert", "east"); v.meuble(8, 1, 6, "table_cuisine", "south"); v.meuble(8, 1, 7, "chaise_bois", "north")
    v.meuble(3, 5, 7, "lit_simple", "south"); v.conteneur(9, 5, 7, "t2_armoire_chambre", "west"); v.conteneur(4, 5, 8, "t1_table_chevet", "north"); v.conteneur(9, 5, 4, "t2_malle", "west")
    v.conteneur(8, 1, 3, "t2_etagere_archives_penchee", "south"); v.meuble(7, 1, 5, "papiers_au_sol", "south"); v.conteneur(6, 1, 8, "t2_classeur_ouvert", "north")
    v.pose(7, 3, 6, "lantern[hanging=true]")
    v.boite(x1 + 1, 0, 7, x1 + 1, 9, 7, "stone_bricks"); v.pose(x1 + 1, 10, 7, "stone_brick_wall")
    muret(v, [(1, 11), (3, 11)], "granite", "granite_slab", 1, 0); muret(v, [(7, 11), (11, 11)], "granite", "granite_slab", 1, .1)


@batiment("petit_passage_niveau", "petit", (25, 13, 25), niveau=1, zones=R_, cave=3, note="ancien passage à niveau : maison du garde, barrières levées, rails qui se perdent dans l'herbe")
def petit_passage_niveau(v, alea, o):
    v.notes["axe_rail"], v.notes["axe_route_x"] = 19, 18
    _maison_garde(v, alea, o)
    # la voie : ballast, traverses, rails de fer ; la route passe en travers (x = 15 à 21)
    n = champ(v, ech=3)
    for x in range(v.l):
        for z in range(17, 22):
            if abs(z - 19) < 2.2 + n[z, x] * .9 and not 15 <= x <= 21:
                v.pose(x, 0, z, "gravel" if n[z, x] > -.5 or 11 < x else "grass_block")
        if x < 4 and n[19, x] > .1 or x in (0,):
            continue
        for z in (18, 20):
            None
    for x in range(1, 25):
        r = x in (3, 4) and alea.random() < .7
        v.pose(x, 1, 19, "d:rail_mine[facing=east]") if not r and not 15 <= x <= 21 else None          # sous la route, les rails sont recouverts de goudron
    # barrières : lisses rayées sur potences, feux
    for x, z in ((14, 16), (22, 22)):
        v.pose(x, 1, z, "polished_deepslate"); v.boite(x, 2, z, x, 3, z, "polished_deepslate_wall"); v.pose(x, 4, z, "polished_deepslate_slab[type=bottom]")
    for i in range(1, 6):                                                  # une barrière baissée, l'autre brisée au sol
        None
    for x in (14, 15):                                                     # la chaussée (x = 15 à 21) reste ouverte : cinq cases libres en ligne droite
        v.pose(x, 1, 15, "d:barrage_routier[facing=north]")
    v.pose(22, 1, 24, "d:barrage_routier[facing=south]"); v.pose(12, 1, 22, "d:barrage_routier[facing=east]")
    v.boite(12, 1, 15, 12, 4, 15, "polished_deepslate_wall"); v.pose(12, 5, 15, "u:echaf_croix[facing=south]")
    v.conteneur(12, 1, 12, "t1_bac_roulant", "south"); v.conteneur(4, 1, 14, "t2_brouette", "south")
    surprise(v, o, [(3, 1, 8, "t3_caisse_cartouches", "north"), (8, 5, 3, "t3_sac_carabine", "south"), (9, 5, 3, "t4_cantine", "south")], 1)
    chemin(v, [(5, 10), (6, 13), (12, 14), (16, 12)], "gravel", 1.5)
    fondations(v, "stone_bricks"); herbes(v, 18, ("grass", "grass", "fern"), (0, 0, 13, 24))


def _maison_garde_desert(v, alea, o):
    """La même maison au désert : murs d'enduit sable sur un pied de pisé, toit-terrasse à acrotère, auvent de palmes, jarres. Mêmes portes, mêmes pièces."""
    mur = choix(v, o, "mur", ["d:enduit_sable", "d:enduit_ocre", "d:enduit_sable"])
    x0, x1, z0, z1 = 2, 10, 2, 9
    v.piece(x0, 0, z0, x1, 4, z1, mur=mur, sol="d:carreaux_terre_cuite", plafond="d:bois_palmier"); v.murs(x0, 1, z0, x1, 1, z1, "d:pise"); v.murs(x0, 4, z0, x1, 4, z1, mur)
    v.murs(x0, 5, z0, x1, 5, z1, mur)                                      # acrotère, coins relevés
    for x in (x0, x1):
        for z in (z0, z1):
            v.pose(x, 6, z, "d:enduit_sable_dalle[type=bottom]")
    v.porte(5, 1, z1, "dark_oak_door", "south", ouverte=True); v.entree(5, z1 + 1); v.porte(x1, 1, 5, "dark_oak_door", "east"); v.entree(x1 + 1, 5, "east", principale=False)
    for x, z, f in ((3, z1, "south"), (8, z1, "south"), (5, z0, "north"), (8, z0, "north"), (x0, 6, "west"), (x1, 8, "east")):
        fenetre(v, x, 2, z, f, 1, 2, volet="dark_oak_trapdoor" if x == 8 else None, appui=None)
    v.volee(4, 1, 3, "east", 4, "d:pierre_sable_escalier")
    for x in range(4, 8):
        v.pose(x, 5, 4, "d:enduit_sable_mur")
    for x in (x0, 6, x1):                                                  # auvent de palmes devant la porte
        v.boite(x, 1, 12, x, 3, 12, "oak_fence")
    v.boite(x0, 4, 12, x1, 4, 12, "stripped_oak_log[axis=x]"); v.boite(x0, 4, 10, x1, 4, 11, "d:palmes_sechees"); v.boite(x0, 0, 10, x1, 0, 12, "d:dallage_sable")
    for x, z in ((6, 5), (9, 5), (6, 8), (9, 8)):                          # sur le toit : un coin d'ombre où le garde dormait
        v.boite(x, 5, z, x, 6, z, "oak_fence")
    v.boite(6, 7, 5, 9, 7, 8, "d:palmes_sechees"); v.meuble(7, 5, 7, "lit_simple", "south"); v.conteneur(9, 5, 7, "t2_malle", "west") or v.conteneur(8, 5, 6, "t2_malle", "west")
    v.pose(3, 5, 8, "d:jarre[taille=grand]"); v.pose(4, 5, 8, "d:jarre[taille=petit]"); v.pose(8, 5, 5, "d:coussin_rouge")
    v.conteneur(3, 1, 5, "t2_cuisiniere_bois", "east"); v.meuble(3, 1, 6, "cuisine_evier", "east"); v.conteneur(3, 1, 7, "nourriture1_refrigerateur_ouvert", "east"); v.meuble(8, 1, 6, "table_cuisine", "south"); v.meuble(8, 1, 7, "chaise_bois", "north")
    v.conteneur(8, 1, 3, "t2_etagere_archives_penchee", "south"); v.meuble(7, 1, 5, "papiers_au_sol", "south"); v.conteneur(6, 1, 8, "t2_classeur_ouvert", "north"); v.pose(7, 3, 6, "lantern[hanging=true]")
    v.pose(3, 1, 10, "d:jarre[taille=grand]"); v.pose(4, 1, 11, "d:jarre[taille=moyen]"); v.pose(9, 1, 10, "d:jarre[taille=petit]"); v.pose(12, 1, 6, "d:jarre[taille=moyen]")
    muret(v, [(1, 13), (3, 13)], "d:pise", "d:pise_dalle", 1, 0); muret(v, [(7, 13), (12, 13)], "d:pise", "d:pise_dalle", 1, .2)


@batiment("petit_garde_barriere", "petit", (14, 13, 14), niveau=1, zones=R_, cave=3, note="maison de garde-barrière en service : registre des trains, potager, brouette ; à côté d'un vrai passage à niveau")
def petit_garde_barriere(v, alea, o):
    sec = o.get("climat") == "desert"
    (_maison_garde_desert if sec else _maison_garde)(v, alea, o)
    v.conteneur(12, 1, 11, "t1_jerricans" if sec else "t1_bac_roulant", "west"); v.conteneur(8, 1, 11 if sec else 12, "t2_outils_jardin", "north")
    v.pose(12, 1, 9, "d:signal_ferroviaire[facing=south]") if "heraliz_decors:signal_ferroviaire" in B.DEFS else None
    surprise(v, o, [(3, 1, 8, "t3_caisse_cartouches", "north"), (8, 5, 3, "t3_sac_carabine", "south"), (9, 5, 3, "t3_sac_chasse", "south")], 1)
    if sec:
        return fondations(v, "d:pierre_sable")
    chemin(v, [(5, 10), (6, 13)], "gravel", 1.5)
    fondations(v, "stone_bricks"); herbes(v, 10, ("grass", "grass", "fern"))


@batiment("petit_tunnel", "petit", (25, 15, 25), niveau=2, zones=R_, cave=3, note="tunnel routier effondré : voitures prises au piège, campement près de l'entrée")
def petit_tunnel(v, alea, o):
    v.notes["sol"] = "enterre"                                             # la galerie entre dans le vrai versant ; le rocher du modèle ne sert qu'à combler
    n, m2, mo = champ(v, ech=5, octaves=3), champ(v, ech=3), champ(v, ech=3)
    cx = 12
    for z in range(v.p):                                                   # le massif : plein nord, falaise au sud
        for x in range(v.l):
            dx = abs(x - cx) / 12.6
            t = min(1, max(0, (17.5 - z) / 3.2 + n[z, x] * .5)) * max(0, 1 - max(0, dx) ** 3.2)
            t *= min(1, (z + 1.5) / 5.0)
            g = 11.6 * t ** .55 + m2[z, x] * 1.3 * (t > .1)
            k = int(g)
            if k < 1:
                continue
            for y in range(-1, k + 1):
                v.pose(x, y, z, "stone" if mo[z, x] + .3 * math.sin(y * 1.1) < .2 else "andesite")
            if k >= 8:
                r8 = int((g - k) * 8); v.pose(x, k, z, "dirt" if r8 else "grass_block"); v.pose(x, k + 1, z, "d:couche_herbe[niveau=%d]" % r8) if r8 and v.dedans(x, k + 1, z) else None
    # galerie voûtée, neuf de large
    for z in range(2, 19):
        for x in range(cx - 5, cx + 6):
            a = abs(x - cx)
            h = {0: 6, 1: 6, 2: 6, 3: 5, 4: 4, 5: 0}[a]
            if a == 5:
                v.boite(x, -1, z, x, 5, z, "d:beton_banche") if v.lire(x, 1, z) > 1 or z > 15 else None
                continue
            v.boite(x, 1, z, x, h, z, "air"); v.pose(x, h + 1, z, "d:beton_banche")
            v.pose(x, 0, z, "black_wool" if a < 4 else "smooth_stone")
            if a == 0 and z % 6 < 3:
                v.pose(x, 0, z, "d:marquage_blanc")
    # portail de pierre
    v.boite(cx - 6, -1, 17, cx + 6, 8, 18, "stone_bricks")
    for z in (17, 18):
        for x in range(cx - 4, cx + 5):
            v.vide(x, 1, z, x, {0: 6, 1: 6, 2: 6, 3: 5, 4: 4}[abs(x - cx)], z)
    v.boite(cx - 7, 9, 17, cx + 7, 9, 18, sl("stone_brick_slab")); v.pose(cx, 7, 18, "chiseled_stone_bricks")
    for x in (cx - 6, cx + 6):
        v.boite(x, 1, 19, x, 5, 19, "stone_bricks"); v.pose(x, 6, 19, sl("stone_brick_slab"))
    # effondrement au fond : cône de gravats
    for z in range(2, 11):
        for x in range(cx - 4, cx + 5):
            h = int(round(6.5 - (z - 2) * 1.05 + m2[z, x] * 1.4 - abs(x - cx - 1) * .15))
            for y in range(1, min(h, {0: 6, 1: 6, 2: 6, 3: 5, 4: 4}[abs(x - cx)]) + 1):
                v.pose(x, y, z, ["cobblestone", "stone", "d:beton_banche", "gravel"][int(alea.integers(4))] if y == h else "cobblestone")
    # voitures prises, camp, lampes
    v.conteneur(9, 1, 14, VOITURES[int(alea.integers(len(VOITURES)))], "south"); v.conteneur(14, 1, 13, choix(v, o, "vehicule", ["vehicules_camionnette_jaune", "vehicules_ambulance", "vehicules_pick_up"]), "north") if v.libre(14, 1, 11) else None
    for z in (9, 16):
        v.pose(cx, 6, z, "d:lampe_urgence") if v.lire(cx, 6, z) == 1 else None
    v.pose(8, 1, 18, "gray_carpet"); v.pose(8, 1, 17, "gray_carpet")
    v.conteneur(12, 1, 11, "t1_valise_ouverte", "south") if v.libre(12, 1, 11) else None; v.conteneur(16, 1, 17, "t2_materiel_camping", "west"); v.conteneur(12, 1, 16, "t1_sacs_courses", "south"); v.pose(15, 1, 19, "d:barrage_routier[facing=south]"); v.pose(10, 1, 20, "d:barrage_routier[facing=south]")
    _tache_sang(v, 12, 13); _tache_sang(v, 12, 14, "trainee", "north")
    surprise(v, o, [(8, 1, 10, "t3_malle_pompier", "south"), (16, 1, 10, "t4_caisse_genie", "south"), (12, 1, 10, "t3_sac_secours", "south"), (16, 1, 9, "t3_malle_pompier", "south")], 1, .8)
    v.boite(cx - 5, -3, 19, cx + 5, -1, 24, "dirt")
    for z in range(19, 25):                                                # la tranchée d'accès, talus en gradins sur les côtés
        for x in range(cx - 7, cx + 8):
            a = abs(x - cx)
            for y in range(1 if a < 6 else 2 if a < 7 else 3, 9):
                if v.lire(x, y, z) == 0:
                    v.pose(x, y, z, "air")
    for x in range(cx - 4, cx + 5):
        for z in range(19, 25):
            v.pose(x, 0, z, "black_wool" if abs(x - cx) < 4 else "gravel")
            if x == cx and z % 6 < 3:
                v.pose(x, 0, z, "d:marquage_blanc")
    v.entree(12, 22); v.meuble(6, 1, 21, "panneau_stop", "south")
    herbes(v, 12, ("grass", "fern"), (0, 18, 24, 24))


def _sillon(v, x0, x1, cz, pente=.0, large=2.4, graine=None):
    """Terre labourée par une glissade d'ouest en est (x0 vers x1) : ornière creuse au fond, bourrelets de terre sur les bords."""
    n = champ(v, ech=3)
    for x in range(x0, x1):
        for z in range(v.p):
            t = (x - x0) / max(1, x1 - x0)
            d = abs(z - cz - (x - x0) * pente) / (large * (1.15 - .45 * t)) + n[z, x] * .35
            if d < .60:
                v.pose(x, 0, z, "coarse_dirt")
                if .12 < t < .8 and d < .36:
                    v.pose(x, 0, z, "air"); v.pose(x, 1, z, "air"); v.pose(x, -1, z, "coarse_dirt")
            elif d < 1:
                v.pose(x, 0, z, "dirt")
                if n[z, x] > .05 and d > .70 and v.lire(x, 1, z) == 0:
                    v.pose(x, 1, z, "d:couche_terre[niveau=%d]" % (2 + int(4 * v.alea.random())))


def _tronc_brise(v, x, z, h, l, f, e="spruce_wood"):
    """Arbre cassé net à h blocs, le haut couché vers f sur l blocs."""
    dx, dz = VEC[f]
    if not modele(v, x, z, "arbre_mort", h, 1, .5):                        # souche éclatée, modelée
        v.boite(x, 1, z, x, h, z, e)
    for i in range(1, l + 1):
        X, Z = x + dx * (i + 1), z + dz * (i + 1)
        if v.dedans(X, 1, Z) and v.lire(X, 1, Z) in (0, 1):
            v.pose(X, 1, Z, avec(e, axis="x" if dx else "z"))
    X, Z = x + dx * (l + 1), z + dz * (l + 1)                              # au bout : branches cassées
    for a, b in ((dz, dx), (-dz, -dx)):
        if v.dedans(X + a, 1, Z + b) and v.lire(X + a, 1, Z + b) in (0, 1):
            v.pose(X + a, 1, Z + b, ECORCE["oak"] if "oak" in e else ECORCE["spruce"])


@batiment("petit_helicoptere", "petit", (25, 9, 19), niveau=4, zones=("pre", "montagne", "foret"), cave=3, note="hélicoptère militaire écrasé au bout de son sillon, arbres fauchés, caisses éparpillées")
def petit_helicoptere(v, alea, o):
    poser_grand(v, 4, 1, 6, "helicoptere_ecrase", "west")
    _sillon(v, 13, 25, 9, .06)
    v.pose(17, 1, 5, "d:gravats[taille=moyen]"); v.pose(2, 1, 13, sl("d:carlingue_kaki_dalle")); v.pose(18, 1, 12, sl("d:carlingue_kaki_dalle")); v.pose(23, 1, 5, sl("d:carlingue_kaki_dalle"))
    v.conteneur(6, 1, 15, "t4_caisses_militaires_renversees", "south"); v.conteneur(12, 1, 3, "t4_caisse_radio", "south"); v.conteneur(3, 1, 4, "t4_sac_infirmier", "south"); v.conteneur(14, 1, 15, "t4_paquetage", "north")
    v.pose(9, 1, 15, "d:sac_mortuaire[facing=east]"); _tache_sang(v, 8, 14); _tache_sang(v, 10, 14, "trainee", "east")
    surprise(v, o, [(15, 1, 4, "t5_sac_parachute", "south"), (17, 1, 16, "t5_caisse_optiques", "north"), (2, 1, 15, "t6_boite_noire", "north"), (11, 1, 16, "t5_casier_militaire_tombe", "north")], 1, .8)
    _tronc_brise(v, 19, 3, 3, 4, "west"); _tronc_brise(v, 21, 15, 2, 4, "west", "oak_wood")
    v.entree(12, 18); herbes(v, 12, ("grass", "fern", "dead_bush"))


@batiment("petit_avion_leger", "petit", (25, 10, 19), niveau=2, zones=("pre", "foret", "plage"), cave=3, note="petit avion à hélice tombé dans une clairière : aile arrachée, bagages, pilote parti à pied")
def petit_avion_leger(v, alea, o):
    poser_grand(v, 4, 1, 5, "avion_leger_epave", "west")
    _sillon(v, 13, 25, 9, -.04, 1.9)
    e = choix(v, o, "arbres", ["spruce_wood", "oak_wood"])
    v.conteneur(3, 1, 13, "t2_valise", "north"); v.conteneur(14, 1, 5, "t1_valise_ouverte", "south"); v.conteneur(6, 1, 15, "t2_sac_randonnee", "north"); v.conteneur(12, 1, 14, "t1_sac_a_main", "north")
    _tache_sang(v, 2, 9); _tache_sang(v, 1, 10, "trainee", "south"); _tache_sang(v, 1, 12, "gouttes"); v.meuble(15, 1, 13, "papiers_au_sol", "south")
    feu(v, 9, 15) if chance(v, None, "", .5) else None
    surprise(v, o, [(2, 1, 6, "t3_sac_secours", "south"), (17, 1, 14, "t5_sac_parachute", "north"), (15, 1, 4, "t3_mallette_radar", "south"), (2, 1, 5, "t3_valise_arme", "south")], 1, .75)
    _tronc_brise(v, 20, 4, 4, 5, "west", e); _tronc_brise(v, 22, 14, 3, 3, "west", e)
    v.entree(11, 18); herbes(v, 12, ("grass", "fern", "grass"))


@batiment("petit_marche", "petit", (23, 7, 14), niveau=1, zones=R_, note="marché de bord de route : étals bâchés, camionnette, balance, cagettes renversées")
def petit_marche(v, alea, o):
    v.notes["sol"] = ""
    tache(v, 11, 8, 10.5, 4.6, [("gravel", .5), ("coarse_dirt", .8), ("dirt", 1)], flou=.3)
    toiles = [("d:toile_rayee_rouge", "red_carpet"), ("d:toile_rayee_bleue", "blue_carpet"), ("d:bache_kaki", "green_carpet"), ("yellow_wool", "yellow_carpet")]
    k = alea.permutation(4)
    def etal(x, z, t, casse=False):
        """Étal de quatre sur trois, ouvert au sud ; toile posée sur des lattes."""
        for a in (0, 3):
            v.boite(x + a, 1, z, x + a, 3, z, "spruce_fence"); v.boite(x + a, 1, z + 2, x + a, 2, z + 2, "spruce_fence")
        for a in range(0, 4):
            if casse and a > 1:
                continue
            v.pose(x + a, 3, z + 1, sl("spruce_slab", "top")); v.pose(x + a, 3, z + 2, sl("spruce_slab")); v.pose(x + a, 4, z, t[1]) ; v.pose(x + a, 4, z + 1, t[1])
            v.pose(x + a, 3, z, sl("spruce_slab", "top")) if a in (1, 2) else None
        if casse:                                                          # toile tombée d'un côté
            v.pose(x + 3, 3, z, 0); v.pose(x + 2, 2, z + 1, sl("spruce_slab")); v.pose(x + 3, 1, z + 1, sl("spruce_slab"))
    etal(1, 4, toiles[k[0]]); etal(7, 3, toiles[k[1]]); etal(13, 3, toiles[k[2]], True)
    v.conteneur(2, 1, 5, "t1_etal_marche", "south"); v.conteneur(4, 1, 5, "t1_cagettes_marche", "south")
    v.conteneur(8, 1, 4, "nourriture1_etal_bois", "south"); v.pose(10, 1, 4, "d:table_rustique"); v.conteneur(13, 1, 4, "t2_caisses_pommes", "south"); v.pose(14, 1, 4, "orange_wool")
    v.conteneur(6, 1, 7, "t2_panier", "west"); v.pose(11, 1, 7, "d:jonchee"); v.pose(12, 1, 8, "d:jonchee"); v.conteneur(12, 1, 6, "t1_caddie_renverse", "south"); v.pose(16, 1, 7, "d:pneu")
    v.conteneur(19, 1, 7, choix(v, o, "vehicule", ["vehicules_camionnette_verte", "vehicules_camionnette_jaune", "vehicules_tracteur_3_rouge"]), "north")
    _tache_sang(v, 9, 7); _tache_sang(v, 9, 8, "trainee", "south"); _tache_sang(v, 9, 9, "gouttes")
    v.conteneur(4, 1, 9, "t1_cadavre_zombie_%d" % int(alea.integers(9, 15)), "south") if chance(v, None, "", .5) else None
    surprise(v, o, [(11, 1, 4, "t3_caisse_douane", "south"), (21, 1, 3, "t3_sac_chasse", "south"), (16, 1, 4, "t4_rations", "south")], 1, .55)
    v.boite(1, 1, 11, 1, 2, 11, "spruce_fence")
    v.entree(11, 13); herbes(v, 14, ("grass", "dandelion", "grass"))
