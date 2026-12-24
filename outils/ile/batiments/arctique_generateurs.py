"""Base arctique : centrale électrique au sol (trois groupes diesel, salle de contrôle vitrée, tableaux, atelier) ; le troisième groupe a explosé."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _arctique import *  # noqa: F401,F403,E402
from registre import batiment  # noqa: E402


@batiment("arctique_generateurs", "arctique", (35, 20, 31), niveau=4, zones=("arctique",), cave=4, unique=True, variantes=2,
          note="centrale : trois groupes diesel, salle de contrôle, tableaux électriques, atelier ; toit crevé au-dessus du groupe qui a brûlé")
@eclaire("c:lampe_grillagee", 6, hauteur=9)
def arctique_generateurs(v, alea, o):
    X0, X1, Z0, Z1 = 2, 32, 4, 25
    v.boite(X0, -3, Z0, X1, 0, Z1, BP)
    v.boite(X0 + 1, 0, Z0 + 1, X1 - 1, 0, Z1 - 1, "d:beton_piste")
    v.vide(X0 + 1, 1, Z0 + 1, X1 - 1, 8, Z1 - 1)
    v.murs(X0, 1, Z0, X1, 1, Z1, BP)
    v.murs(X0, 2, Z0, X1, 6, Z1, PB)
    v.murs(X0, 7, Z0, X1, 7, Z1, PO)
    for x in range(X0, X1 + 1, 6):                                       # poteaux en saillie
        for z in (Z0 - 1, Z1 + 1):
            v.boite(x, -3, z, x, 7, z, PG)
    for z in (Z0, Z0 + 7, Z0 + 14, Z1):
        for x in (X0 - 1, X1 + 1):
            v.boite(x, -3, z, x, 7, z, PG)
    # toit à faible pente, lanterneau
    v.toit_pentes(X0, Z0, X1, Z1, 8, "d:panneau_polaire_gris_escalier", axe="x", pignon=PB, debord=1, pente=0.5)
    fermer_pignon(v, (("x", X0), ("x", X1)), 8, 16)
    for z in range(12, 18):
        for x in range(X0, X1 + 1):
            for yy in range(9, 16):
                if yy < 13 and Z0 < z < Z1:
                    v.pose(x, yy, z, "air") if X0 < x < X1 else None
    v.boite(4, 13, 11, 30, 15, 18, "air")
    v.murs(4, 12, 11, 30, 14, 18, PB)
    v.boite(5, 11, 12, 29, 14, 17, "air")
    for x in range(5, 30):
        if x % 4:
            v.pose(x, 13, 11, "iron_bars"); v.pose(x, 13, 18, "iron_bars")
    v.boite(3, 15, 10, 31, 15, 19, PG)
    arete(v, rect(3, 10, 31, 19), 15, "d:panneau_polaire_gris_escalier", "bottom")
    # ------------------------------------------------------------------ plan (i = x - 2, j = z - 4) : locaux au nord, halle au sud
    etage(v, 2, 0, 4, [
        "",
        " .........+.......+.......... ",
        " .........+.......+.......... ",
        " .........+.......+.......... ",
        " .........+.......+.......... ",
        " II+DDII++++++D+++++++++D++++ ".replace("II+DDII++", "+III+D+++"),
        "", ], h=3, sol="d:beton_piste", cloison=PB, plafond=PG, sols=[(1, 1, 9, 5, "d:sol_prison"), (11, 1, 17, 5, TL)],
          portes={(5, 5): ("b:door_office", "s"), (14, 5): ("b:metal_door", "s"), (24, 5): ("d:porte_atelier", "s")})
    v.boite(3, 5, 5, 31, 5, 9, TL)                                       # dessus des locaux : mezzanine ouverte sur la halle
    for x in range(3, 32):
        garde(v, x, 6, 9, "s") if x not in (29, 30) else None
    v.vide(3, 6, 5, 31, 7, 8)
    # ------------------------------------------------------------------ trois groupes, sur socle, avec leur échappement
    for n, x in enumerate((6, 14, 22)):
        mort = n == 2
        v.boite(x - 1, 0, 13, x + 4, 0, 19, "smooth_stone")
        for z in range(12, 21):
            for xx in (x - 2, x + 5):
                v.pose(xx, 0, z, "cyan_concrete")
        if not mort:
            meubler(v, 0, 1, 0, "%d 14 s moteur_diesel ; %d 15 s moteur_diesel ; %d 16 s moteur_diesel ; %d 18 s transformateur ; %d 19 s pupitre_commande%s" % (x, x, x, x, x, "" if n == 0 else "_eteint"))
            v.boite(x, 3, 15, x, 4, 15, "d:gaine_calorifugee")
        else:
            meubler(v, 0, 1, 0, "%d 14 s moteur_diesel ; %d 15 s moteur_diesel ; %d 18 s =d:gravats[taille=grand] ; %d 17 s =d:gravats[taille=moyen] ; %d 19 s =d:tas_fer[taille=moyen]" % (x, x, x, x + 1, x + 1))
        for yy in range(5, 18):                                          # cheminée d'échappement
            if not (mort and 9 < yy < 13):
                v.pose(x, yy, 15, "d:gaine_calorifugee")
        v.pose(x, 17, 15, PO) if not mort else v.pose(x, 17, 15, "air")
        v.pose(x, 16, 15, PO) if not mort else v.pose(x, 16, 15, "air")
    # le groupe brûlé : suie, tôles arrachées, neige qui tombe dans la halle
    b = bruit(v, (v.h, v.p, v.l), 2.6)
    for yy in range(7, 17):
        for z in range(9, 22):
            for x in range(18, 31):
                if v.lire(x, yy, z) > 1 and math.sqrt((x - 24) ** 2 + (z - 15) ** 2 + ((yy - 12) * 0.7) ** 2) + b[yy, z, x] * 0.9 < 4.2:
                    v.pose(x, yy, z, "air")
    for z in range(11, 22):
        for x in range(18, 31):
            d = math.hypot(x - 23.5, z - 16)
            if v.lire(x, 0, z) > 1 and d + b[0, z, x] * 0.7 < 4.5:
                v.pose(x, 0, z, "black_concrete_powder" if False else "smooth_red_sandstone")
            if v.lire(x, 1, z) == 1 and 1.5 < d + b[1, z, x] < 3.8:
                v.pose(x, 1, z, "snow[layers=%d]" % int(max(1, 5 - d)))
    for x, z in ((21, 14), (25, 17), (26, 13)):
        v.pose(x, 7, z, "d:cables_pendants") if v.lire(x, 7, z) == 1 and v.lire(x, 8, z) > 1 else None
    # ------------------------------------------------------------------ portes : grande porte coulissante au sud (ouverte à moitié), portes de service
    v.vide(14, 1, 25, 19, 5, 25)
    v.boite(17, 1, 25, 19, 5, 25, TG)
    v.boite(13, 1, 26, 13, 6, 26, PG); v.boite(20, 1, 26, 20, 6, 26, PG); v.boite(13, 6, 26, 20, 6, 26, PG)
    v.boite(14, 0, 25, 16, 0, 26, TL)
    v.entree(15, 27, "south")
    v.porte(2, 1, 14, "b:metal_door", "west"); v.entree(1, 14, "west", principale=False)
    v.pose(2, 3, 14, PO)
    v.porte(32, 1, 21, "b:metal_door", "east")
    v.notes["ports"] = [{"p": [1, 0, 14], "face": "west"}]
    for x in (5, 11, 23, 29):
        v.boite(x - 1, 3, 25, x + 1, 4, 25, "glass_pane")
    for x in (5, 11, 17, 23, 29):
        v.boite(x - 1, 2, 4, x + 1, 3, 4, "glass_pane") if x != 11 else None
    for z in (17, 21):
        v.boite(2, 3, z, 2, 4, z + 1, "glass_pane")
    v.volee(26, 1, 11, "east", 5, "d:tole_larmee_escalier", 1)           # vers la mezzanine, contre les locaux
    v.boite(31, 5, 10, 31, 5, 11, TL); garde(v, 31, 6, 11, "s"); garde(v, 31, 6, 10, "s")
    # ------------------------------------------------------------------ meubles
    meubler(v, 2, 1, 4, """
        2 4 n pupitre_commande ; 2 3 s chaise_bureau ; 1 1 s armoire_electrique ; 4 1 s t4_bureau_travail ; 4 2 n chaise_bureau_renversee ; 9 1 o t4_classeur_ouvert ; 9 3 o t4_poste_radio ; 7 1 s tableau_liege 1 ; 9 4 o t5_caisse_transmissions ; 6 3 s papiers_au_sol
        11 1 s armoire_electrique ; 12 1 s armoire_electrique ; 13 1 s armoire_electrique_ouverte ; 14 1 s armoire_electrique ; 15 1 s armoire_electrique ; 17 1 s t5_bloc_batteries ; 17 3 o t5_bloc_batteries ; 11 4 e t4_bobine_cable ; 13 2 s cables_au_sol
        19 1 s t4_etabli_outils ; 21 1 s t2_servante ; 22 1 s t4_etagere_atelier ; 26 1 s t4_table_armurier ; 28 1 s t4_caisse_genie ; 28 4 o t4_caisses_munitions ; 19 4 e touret_cable ; 27 1 s casier_militaire
        1 8 e d:fut_gele ; 1 11 e t4_futs ; 1 18 e t4_jerricans ; 1 20 e t3_extincteur_chariot ; 29 14 o t5_groupe_electrogene ; 29 20 n t4_caisse_explosifs ; 28 20 n d:fut_gele ; 27 20 n d:fut_gele
        12 12 e extincteur_mural ; 10 20 n t3_jerricans_essence""".replace("12 12 e extincteur_mural ;", ""))
    meubler(v, 2, 6, 4, """
        2 1 s t5_palette_largage ; 6 1 s d:caisse_materiel_polaire ; 9 1 s t4_caisse_lampes ; 12 2 s t2_bac_rangement ; 15 1 s touret_cable ; 18 1 s t5_caisse_nrbc ; 21 1 s etagere_atelier_penchee ; 25 1 s t5_cantine_onu ; 28 2 o t4_sac_marin""")
    for x, z in ((9, 11), (17, 11), (6, 22), (24, 22)):
        v.pose(x, 7, z, "d:lampe_suspendue[taille=grand]") if v.lire(x, 7, z) == 1 else None
        v.pose(x, 8, z, "chain[axis=y]") if v.lire(x, 8, z) == 1 else None
    for x, z in ((6, 7), (15, 7), (25, 7)):
        v.meuble(x, 3, z, "neon_plafonnier", "south")
    # cuve journalière et tuyaux, dehors à l'est
    neige(v, 0, 0, 34, 30, 7, 0.55, 4)
