"""Base arctique : laboratoire de glaciologie sur pilotis, avec sa halle de forage (derrick bardé, puits qui descend dans la glace)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _arctique import *  # noqa: F401,F403,E402
from registre import batiment  # noqa: E402


@batiment("arctique_labo", "arctique", (55, 36, 38), niveau=5, zones=("arctique",), cave=20, unique=True, variantes=1,
          note="laboratoire de glaciologie : carothèque, salle de découpe, labo, halle de forage et son puits de 18 m")
@eclaire("d:neon_plafonnier", 6)
def arctique_labo(v, alea, o):
    v.notes["sol"] = "pilotis"
    y = PONT
    corps = rect(3, 14, 31, 29)
    halle = rect(31, 12, 45, 26)
    # ------------------------------------------------------------------ halle de forage : base carrée, tour qui se resserre, tête orange
    v.boite(31, y, 12, 45, y, 26, TL)
    arete(v, halle, y, "d:panneau_polaire_gris_escalier", "top")
    pieds(v, halle, y, 6, sauf={(x, z) for x in range(35, 42) for z in range(16, 23)})
    v.murs(31, y + 1, 12, 45, y + 8, 26, PB)
    v.vide(32, y + 1, 13, 44, y + 8, 25)
    for x, z in ((31, 12), (45, 12), (31, 26), (45, 26)):
        v.boite(x, y + 1, z, x, y + 8, z, PG)
    v.boite(31, y + 9, 12, 45, y + 9, 26, PG)
    arete(v, halle, y + 9, "d:panneau_polaire_gris_escalier", "bottom")
    v.vide(35, y + 9, 16, 41, y + 9, 22)
    t0 = y + 10
    v.murs(34, t0, 15, 42, t0 + 7, 23, TB)
    v.vide(35, t0, 16, 41, t0 + 7, 22)
    for x, z in ((34, 15), (42, 15), (34, 23), (42, 23)):
        v.boite(x, t0, z, x, t0 + 7, z, PG)
    v.murs(34, t0 + 5, 15, 42, t0 + 7, 23, PO)
    v.boite(34, t0 + 8, 15, 42, t0 + 8, 23, PG)
    arete(v, rect(34, 15, 42, 23), t0 + 8, "d:panneau_polaire_gris_escalier", "bottom")
    v.murs(36, t0 + 9, 17, 40, t0 + 11, 21, PO)                          # tête : local de la poulie
    v.vide(37, t0 + 8, 18, 39, t0 + 11, 20)
    v.boite(36, t0 + 12, 17, 40, t0 + 12, 21, PG)
    arete(v, rect(36, 17, 40, 21), t0 + 12, "d:panneau_polaire_gris_escalier", "bottom")
    for x, z, f in ((38, 17, "n"), (38, 21, "s"), (36, 19, "o"), (40, 19, "e")):
        v.pose(x, t0 + 10, z, "glass_pane")
    for z, f in ((15, "n"), (23, "s")):                                  # fenêtres hautes de la tour
        for x in (36, 37, 39, 40):
            v.boite(x, t0 + 2, z, x, t0 + 3, z, "glass_pane")
    for x in (34, 42):
        for z in (17, 18, 20, 21):
            v.boite(x, t0 + 2, z, x, t0 + 3, z, "glass_pane")
    # le derrick : quatre montants de treillis, le câble, la poulie, le carottier au-dessus du puits
    for x, z in ((36, 17), (40, 17), (36, 21), (40, 21)):
        v.boite(x, y + 1, z, x, t0 + 7, z, "d:pylone_montagnes_russes")
    v.boite(38, y + 5, 19, 38, t0 + 11, 19, "chain[axis=y]")
    v.pose(38, y + 4, 19, "d:crochet_grue")
    # ------------------------------------------------------------------ puits : 3 x 3 dans la glace, échelle givrée
    v.vide(37, -18, 18, 39, y, 20)
    v.murs(36, -19, 17, 40, y - 1, 21, "packed_ice")
    v.murs(36, -1, 17, 40, y - 1, 21, TB)
    v.boite(36, -19, 17, 40, -19, 21, "packed_ice")
    v.usure(36, -19, 17, 40, -2, 21, "packed_ice", "blue_ice", 0.25)
    for x, z in rect(36, 17, 40, 21) - rect(37, 18, 39, 20):
        v.pose(x, y, z, "cyan_concrete")                                 # bande de sécurité jaune et noire
    v.pose(38, y + 3, 19, "d:carottier_glace[facing=south]")
    for x in (37, 38, 39):
        garde(v, x, y + 1, 17, "s"); garde(v, x, y + 1, 21, "n") if x != 38 else None
    for z in (18, 19, 20):
        garde(v, 36, y + 1, z, "e"); garde(v, 40, y + 1, z, "o")
    for yy in range(-18, y + 1):
        v.pose(38, yy, 20, "d:echelle_givree[facing=north]")
    v.notes["puits"] = [38, -18, 19]
    # ------------------------------------------------------------------ passerelle haute autour de la halle (y + 5), escalier droit
    m = y + 5
    for x, z in rect(32, 13, 44, 25) - rect(34, 15, 42, 23):
        v.pose(x, m, z, "d:tole_larmee_dalle[type=top]")
    for x, z in bord_de(rect(33, 14, 43, 24)):
        co = ("s" if z == 14 else "n" if z == 24 else "") + ("e" if x == 33 else "o" if x == 43 else "")
        garde(v, x, m + 1, z, co)
    v.vide(38, m, 24, 42, m + 1, 25)
    v.volee(38, y + 1, 24, "east", 5, "d:tole_larmee_escalier", 2)
    # ------------------------------------------------------------------ corps du laboratoire
    coque_forme(v, corps, y, 3)
    pieds(v, corps, y, 7)
    for x, z in bord_de(corps):
        if x <= 8:
            v.pose(x, y + 4, z, PO)
    etage(v, 4, y, 15, [
        "                           ",
        " ...........+.......+..... ",
        " ...........+.......+..... ",
        " ...........+.......+..... ",
        " ...........+.......+..... ",
        " +++++D+++++++++D+++++D+++ ",
        " ......................... ",
        " ......................... ",
        " +DD+++++D+++++++D++++++++ ",
        " ....+.......+............ ",
        " ....+.......+............ ",
        " ....+.......+............ ",
        " ....+.......+............ "], sol="smooth_stone",
          sols=[(1, 1, 11, 4, TASSEE), (13, 1, 19, 4, TL), (21, 1, 25, 4, TL), (1, 9, 4, 12, TL), (6, 9, 12, 12, "oak_planks"), (14, 9, 25, 12, "quartz_block")],
          portes={(6, 5): ("d:porte_chambre_froide", "s"), (2, 8): ("d:porte_arctique", "s", "right"), (3, 8): ("d:porte_arctique", "s", "left"), (22, 5): ("b:metal_door", "s")})
    habiller(v, 5, y + 1, 16, 15, y + 3, 19, GIV)
    # passage large vers la halle, porte ouest vers la passerelle, entrée au sud
    v.vide(30, y + 1, 21, 31, y + 2, 22)
    v.boite(30, y, 21, 31, y, 22, TL)
    v.porte(30, y + 1, 21, "d:porte_arctique", "east", "left", True); v.porte(30, y + 1, 22, "d:porte_arctique", "east", "right", True)
    passage_porte(v, 3, y + 1, 21, "o", "d:porte_arctique")
    v.notes["ports"] = [{"p": [2, y, 21], "face": "west"}]
    passage_porte(v, 7, y + 1, 29, "s", "d:porte_arctique", cadre=PO, double=True)
    escalier_metal(v, 7, 0, 30, "s", y, 2, 2)
    v.entree(6, 37, "south")
    F = lambda x, z, f, l=2, h=2: fenetre(v, x, y + 2, z, f, l, h)  # noqa: E731
    F(20, 14, "n", 3); F(27, 14, "n")
    F(11, 29, "s", 3); F(18, 29, "s", 3); F(23, 29, "s", 3)
    for x in (33, 42):                                                   # halle : fenêtres hautes, grande porte de service
        v.boite(x, y + 7, 12, x + 1, y + 8, 12, "glass_pane"); v.boite(x, y + 7, 26, x + 1, y + 8, 26, "glass_pane")
    v.boite(36, y + 1, 12, 40, y + 4, 12, TG)
    v.boite(35, y + 1, 12, 35, y + 5, 12, PG); v.boite(41, y + 1, 12, 41, y + 5, 12, PG); v.boite(35, y + 5, 12, 41, y + 5, 12, PG)
    v.boite(33, y + 2, 26, 36, y + 3, 26, "glass_pane"); v.boite(45, y + 2, 14, 45, y + 3, 16, "glass_pane")
    v.porte(45, y + 1, 20, "b:metal_door", "east")                       # deuxième sortie, côté est
    escalier_metal(v, 46, 0, 20, "e", y, 1, 2)
    v.entree(53, 20, "east", principale=False)
    # ------------------------------------------------------------------ meubles : carothèque (froid), découpe, local technique
    meubler(v, 4, y + 1, 15, """
        1 1 s t6_rack_carottes ; 3 1 s rack_carottes ; 5 1 s rack_carottes ; 7 1 s t5_rack_carottes ; 9 1 s rack_carottes ; 11 4 n t6_caisse_labo ; 1 4 e t6_dewar_azote ; 2 4 n d:caisse_materiel_polaire ; 9 4 n t5_caisse_optiques ; 4 3 e d:traineau ; 11 1 o rack_carottes
        13 1 s t5_paillasse_labo ; 15 1 s d:carottier_glace ; 17 1 s paillasse_labo_cassee ; 19 4 n t3_valise_scientifique ; 13 4 e t2_servante ; 13 3 e d:poubelle_bureau
        21 1 s armoire_electrique ; 22 1 s armoire_electrique_ouverte ; 25 1 s t5_bloc_batteries ; 25 4 o t4_caisse_genie ; 21 4 e t4_bobine_cable
        1 9 e d:armoire_combinaisons ; 1 11 e casier_militaire ; 1 12 e t5_casier_gris_27 ; 4 12 o t4_paquetage ; 4 9 o extincteur_mural
        6 9 e t5_classeur_ouvert ; 6 10 e classeur_metal ; 12 12 o plante_morte ; 10 9 s tableau_blanc 1 ; 7 12 n t4_bureau_travail ; 10 12 n bureau_travail ; 7 11 s chaise_bureau ; 10 11 s chaise_bureau_renversee ; 12 10 o t4_porte_cartes ; 12 9 o bibliotheque ; 8 10 s papiers_au_sol
        14 9 s t6_etagere_labo ; 18 9 s paillasse_labo ; 20 9 s d:microscope_labo ; 21 9 s t6_frigo_labo ; 22 9 s t6_capsule_echantillons ; 25 9 o t5_glaciere_vaccins
        15 12 n paillasse_labo ; 17 12 n t6_caisse_labo ; 19 12 n paillasse_labo_cassee ; 21 12 n lavabo_colonne ; 25 12 o t6_mallette_ouverte ; 25 11 o armoire_pharmacie ; 23 11 e chaise_bureau_renversee
        19 10 n tabouret_bar ; 15 11 s tabouret_bar ; 5 6 s radiateur_mural ; 18 7 n d:extincteur_mural ; 11 7 n fontaine_eau""")
    for i, j in ((5, 6), (13, 6), (21, 6), (16, 10), (22, 10), (9, 10), (6, 2), (16, 2), (23, 2), (2, 10)):
        v.meuble(4 + i, y + 3, 15 + j, "neon_plafonnier" if (i, j) not in ((22, 10), (23, 2)) else "neon_decroche", "east")
    meubler(v, 0, y + 1, 0, """
        33 14 s d:treuil_cable ; 32 16 e pupitre_commande ; 32 19 e t2_etabli ; 32 24 e t4_caisse_genie ; 33 25 n t4_jerricans ; 35 25 n d:caisse_materiel_polaire ; 36 25 n t5_caisse_fusees
        44 13 o t5_groupe_electrogene ; 44 16 o d:fut_gele ; 44 17 o d:fut_gele ; 42 13 s d:fut_gele ; 40 13 s t4_futs ; 44 22 o t6_caisse_scellee ; 35 13 s touret_cable ; 37 13 s t4_caisse_explosifs""")
    meubler(v, 0, y + 6, 0, "32 13 e t5_caisse_optiques ; 44 13 o t5_poste_observation ; 32 25 n t4_sac_a_dos ; 36 13 s d:caisse_materiel_polaire")
    for x, z in ((33, 18), (43, 18)):
        v.pose(x, y + 8, z, "d:lampe_suspendue[taille=moyen]")
    t = y + 6
    engin(v, 12, t, 18, "grand_groupe_ventilation", "s")
    v.pose(25, t, 25, "d:antenne_parabolique[facing=west]")
    v.boite(18, t, 17, 18, t + 2, 17, "d:gaine_calorifugee")
    neige(v, 0, 0, 54, 37, 9, 0.62, 4)
