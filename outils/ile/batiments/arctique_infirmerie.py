"""Base arctique : infirmerie sous une voûte de tôle, sur pilotis (accueil, soins, salle à quatre lits, pharmacie, quarantaine, bloc opératoire)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _arctique import *  # noqa: F401,F403,E402
from registre import batiment  # noqa: E402


@batiment("arctique_infirmerie", "arctique", (21, 20, 56), niveau=4, zones=("arctique",), cave=8, unique=True, variantes=1,
          note="infirmerie voûtée : accueil, salle de soins, salle commune, pharmacie, quarantaine, bloc opératoire")
@eclaire("d:neon_plafonnier", 7)
def arctique_infirmerie(v, alea, o):
    v.notes["sol"] = "pilotis"
    c, y, z0, z1 = 10, PONT, 9, 43
    S = rect(c - 7, z0, c + 7, z1)
    v.boite(c - 7, y, z0, c + 7, y, z1, "quartz_block")
    arete(v, S, y, "d:panneau_polaire_gris_escalier", "top")
    pieds(v, S, y, 6)
    H = voute(v, c, 7, z0, z1, y, 7.6, PB, toit=PG, esc="d:panneau_polaire_gris_escalier")
    for z in (z0, z1):                                                   # pignons blancs, rive grise
        for d, h in H.items():
            dehors = H.get(d + (1 if d >= 0 else -1), 0)
            v.boite(c + d, y + 1, z, c + d, max(y + 1, y + min(h, dehors + 1) - 1), z, PB) if abs(d) < 7 else v.boite(c + d, y + 1, z, c + d, y + h - 1, z, PG)
    # ------------------------------------------------------------------ plan : i = x - 4 (0..12), j = z - 3 (0..32)
    P = ["............."] * 5 + ["+++++_=_+++++"] + ["....+...+...."] * 7 + ["+++++...+++++"] + ["....+...+...."] * 4 + ["....+...+++++"] + ["....+...+...."] * 4 + ["+++++...+++++"]
    P = [
        ".............",
        ".............",
        ".............",
        ".............",
        ".............",
        "+++++DD.+++++",
        "....I...+....",
        "....I...+....",
        "....D...+....",
        "....I...D....",
        "....I...+....",
        "....I...+....",
        "+++++...+++++",
        "....+...+....",
        "....+...+....",
        "....+...D....",
        "....D...+....",
        "....+...+++++",
        "....+...+....",
        "....+...+....",
        "....+...D....",
        "....+...+....",
        "+++++...+++++",
        "....+...+....",
        "....+...+....",
        "....D...D....",
        "....+...+....",
        "+++++DD.+++++",
        ".............",
        ".............",
        ".............",
        ".............",
        "............."]
    P[5] = "+++++DDI+++++"
    P[27] = "+++++DDI+++++"
    etage(v, 4, y, z0 + 1, P, h=7, cloison="quartz_bricks", sol="quartz_block", plafond=None, porte="bamboo_door", sols=[(0, 28, 12, 32, "smooth_stone"), (5, 5, 7, 27, "smooth_stone")],
          portes={(5, 5): ("d:porte_sanitaires", "s", "right"), (6, 5): ("d:porte_sanitaires", "s", "left"), (5, 27): ("d:porte_sanitaires", "s", "right"), (6, 27): ("d:porte_sanitaires", "s", "left"),
                  (4, 8): ("d:porte_chambre_froide", "e")})
    voute(v, c, 7, z0 + 1, z1 - 1, y, 7.6, PB, vider=False, toit=PG, esc="d:panneau_polaire_gris_escalier")   # la voûte par-dessus les cloisons
    # rien ne dépasse au-dessus de la voûte
    for z in range(z0, z1 + 1):
        for d, h in H.items():
            for k in range(h + 1, 9):
                if v.lire(c + d, y + k, z) > 0:
                    v.a[y + k + v.cave, z, c + d] = 0
    # ------------------------------------------------------------------ fenêtres : dans le bas droit de la voûte
    for z in (13, 19, 26, 32, 37, 40):
        for x in (c - 7, c + 7):
            if not (x == c - 7 and z == 40):
                v.boite(x, y + 2, z, x, y + 3, z + 1, "glass_pane")
    # ------------------------------------------------------------------ pignon sud : porte, croix blanche sur panneau rouge, escalier ; port ouest (accueil)
    passage_porte(v, c + 1, y + 1, z1, "s", "d:porte_arctique", double=True, prof=1)
    v.boite(c - 2, y + 3, z1, c + 2, y + 7, z1, "d:mur_prison_bas")    # croix blanche dans un carré vert
    for a, b in ((0, 4), (0, 5), (0, 6), (-1, 5), (1, 5)):
        v.pose(c + a, y + b, z1, "quartz_pillar")
    for x in (c - 5, c + 4):
        v.boite(x, y + 2, z1, x + 1, y + 3, z1, "glass_pane")
    escalier_metal(v, c + 1, 0, z1 + 1, "s", y, 2, 2)
    v.entree(c, z1 + 9, "south")
    v.boite(c - 8, y, 39, c - 8, y, 41, TL); v.murs(c - 8, y + 1, 38, c - 8, y + 4, 42, PG)
    v.vide(c - 8, y + 1, 40, c - 6, y + 2, 40)
    v.porte(c - 8, y + 1, 40, "d:porte_arctique", "west")
    v.notes["ports"] = [{"p": [c - 9, y, 40], "face": "west"}]
    # sortie de secours au nord, dans le bloc
    v.porte(c, y + 1, z0, "b:metal_door", "north"); v.pose(c, y + 3, z0, "d:mur_prison_bas")
    escalier_metal(v, c, 0, z0 - 1, "n", y, 1, 2)
    v.entree(c, z0 - 8, "north", principale=False)
    # ------------------------------------------------------------------ meubles
    meubler(v, 4, y + 1, z0 + 1, """
        6 2 s lit_hopital ; 6 2 s lampe_operation 3 ; 4 1 s moniteur_medical ; 8 2 o pied_perfusion ; 0 1 e soins5_armoire_pharmacie ; 0 3 e lavabo_colonne ; 12 1 o t5_table_operations ; 12 4 o soins5_armoire_pharmacie ; 2 4 n t3_brancard ; 10 0 s t5_caisse_medicale_onu ; 9 4 e d:tache_sang
        1 7 e lit_hopital ; 1 9 e soins3_loot_medical_8 ; 3 11 n t5_kit_decontamination ; 0 11 e d:combinaison_nrbc ; 3 6 s pied_perfusion ; 0 6 e moniteur_medical
        12 6 o t6_paillasse_labo ; 12 8 o paillasse_labo_cassee ; 9 6 s d:microscope_labo ; 12 10 o t6_frigo_labo ; 9 11 n t5_glaciere_vaccins ; 12 11 o t5_glaciere_vaccins ; 9 7 e tabouret_bar
        1 14 e lit_hopital ; 1 16 e lit_hopital ; 1 19 e lit_hopital_renverse ; 1 21 e lit_hopital ; 0 13 e table_chevet ; 0 17 e pied_perfusion ; 3 13 o d:lavabo_sale ; 3 21 n soins4_cartons_medicaux_eventres ; 3 19 o fauteuil_roulant ; 0 20 e moniteur_medical ; 0 18 s paravent_hopital
        11 13 s soins5_etagere_medicale ; 9 13 s soins4_armoire_pharmacie ;  12 16 o soins5_cartons_medicaux_eventres ; 9 16 n t4_caisse_medicale
        12 18 o bureau_travail ; 11 18 e chaise_bureau ; 9 18 s t4_classeur_ouvert ; 9 21 n t3_trousse_soins ; 12 21 o t5_caisse_medicale_onu ; 10 21 n bibliotheque
        0 23 e toilettes ; 0 26 e douche ; 3 23 s lavabo_colonne ; 3 23 s miroir_mural 1 ; 9 23 s soins3_etagere_medicale_penchee ; 12 26 n machine_a_laver ; 11 26 n t1_panier_linge
        0 28 e d:siege_gare ; 2 28 s d:siege_gare ; 4 28 s fontaine_eau ; 3 30 s chariot_soins_renverse ; 9 29 s comptoir_accueil ; 10 29 s comptoir_accueil ; 11 29 s comptoir_accueil ; 12 28 o classeur_metal ; 10 28 s chaise_bureau_renversee ; 12 31 o fauteuil_roulant ; 8 32 n plante_morte ; 1 32 n t3_sac_secours ; 6 30 s papiers_au_sol
        5 12 s d:tache_sang ; 7 22 o d:extincteur_mural ; 6 17 s jonchee""".replace("; 6 17 s jonchee", "; 6 17 . =d:jonchee[taille=grand]").replace("0 18 s paravent_hopital", "0 18 s paravent_hopital"))
    for k in (4, 5, 6, 7):                                                 # la tige de la lampe d'opération, jusqu'au plafond
        if v.libre(10, y + 1 + k, z0 + 3) and v.lire(10, y + 1 + k, z0 + 3) < 2:
            v.pose(10, y + 1 + k, z0 + 3, "chain[axis=y]")
    for i, j in ((6, 2), (2, 9), (10, 9), (2, 17), (10, 15), (6, 9), (6, 17), (6, 24), (6, 30), (10, 20), (2, 25), (10, 25)):
        for k in range(8, 3, -1):
            if v.lire(4 + i, y + k, z0 + 1 + j) == 1:
                v.pose(4 + i, y + k, z0 + 1 + j, "c:ampoule_fil") if i != 6 else v.meuble(4 + i, y + k, z0 + 1 + j, "neon_plafonnier" if j != 17 else "neon_decroche", "east")
                break
    neige(v, 0, 0, 20, 55, y + 4, 0.7, 3)
