"""Base arctique : garage des chenillettes (trois travées à portes orange, fosse, pont roulant, atelier, pièces détachées, mezzanine)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _arctique import *  # noqa: F401,F403,E402
from registre import batiment  # noqa: E402


@batiment("arctique_garage", "arctique", (43, 20, 35), niveau=4, zones=("arctique",), cave=5, unique=True, variantes=2,
          note="garage : trois travées, chenillettes et motoneiges, fosse, pont roulant, atelier, vestiaire, mezzanine de stockage")
@eclaire("d:neon_plafonnier", 5, hauteur=12)
def arctique_garage(v, alea, o):
    X0, X1, Z0, Z1 = 2, 40, 4, 27
    v.boite(X0, -3, Z0, X1, 0, Z1, BP)
    v.boite(X0 + 1, 0, Z0 + 1, X1 - 1, 0, Z1 - 1, "d:beton_piste")
    v.vide(X0 + 1, 1, Z0 + 1, X1 - 1, 8, Z1 - 1)
    v.murs(X0, 1, Z0, X1, 1, Z1, BP)
    v.murs(X0, 2, Z0, X1, 8, Z1, PB)
    v.toit_pentes(X0, Z0, X1, Z1, 9, "d:panneau_polaire_gris_escalier", axe="x", pignon=PB, debord=1, pente=0.5)
    fermer_pignon(v, (("x", X0), ("x", X1)), 9, 18)
    for x in range(X0, X1 + 1, 13):                                      # travées
        for z in (Z0 - 1, Z1 + 1):
            v.boite(x if x < X1 else X1, -3, z, x if x < X1 else X1, 8, z, PG)
    v.boite(X1, -3, Z0 - 1, X1, 8, Z0 - 1, PG); v.boite(X1, -3, Z1 + 1, X1, 8, Z1 + 1, PG)
    for z in (Z0, Z0 + 8, Z0 + 16, Z1):
        for x in (X0 - 1, X1 + 1):
            v.boite(x, -3, z, x, 8, z, PG)
    # ------------------------------------------------------------------ portes orange : fermée, ouverte, bloquée à mi-hauteur
    for k, a in enumerate((5, 18, 31)):
        b = a + 6
        v.boite(a - 1, 1, Z1, b + 1, 7, Z1, PG)
        v.boite(a, 1, Z1, b, 6, Z1, PO)
        bas = (1, 6, 3)[k]
        if bas > 1:
            v.vide(a, 1, Z1, b, bas - 1, Z1)
        v.boite(a, 0, Z1, b, 0, Z1 + 1, TL)
        v.boite(a - 1, 7, Z1 + 1, b + 1, 7, Z1 + 1, "d:panneau_polaire_gris_dalle[type=top]")
        v.pose((a + b) // 2, 8, Z1 + 1, "d:projecteur[facing=south,pose=mur]")
        if k != 1:
            v.boite(a + 1, 5, Z1, b - 1, 5, Z1, "glass_pane")
    v.entree(21, Z1 + 2, "south"); v.entree(34, Z1 + 2, "south", principale=False)
    # ------------------------------------------------------------------ locaux au nord (i = x - 2, j = z - 4), mezzanine par-dessus
    etage(v, 2, 0, 4, [
        "",
        " ...........+............+............ ",
        " ...........+............+............ ",
        " ...........+............+............ ",
        " ...........+............+............ ",
        " ...........+............+............ ",
        " +++++++D++++=========+++++III++D+++++ "], h=3, sol="d:beton_piste", cloison=PB, plafond=PG, sols=[(1, 1, 11, 5, TL), (26, 1, 37, 5, "smooth_stone")],
          portes={(8, 6): ("b:metal_door", "s"), (32, 6): ("b:door_office", "s")})
    v.boite(3, 5, 5, 39, 5, 10, TL)
    v.vide(3, 6, 5, 39, 8, 9)
    for x in range(3, 40):
        if x not in (26, 27):
            garde(v, x, 6, 10, "s")
    v.volee(27, 1, 15, "north", 5, "d:tole_larmee_escalier", 1) if False else None
    v.volee(26, 1, 15, "north", 5, "d:tole_larmee_escalier", 2)          # escalier de la mezzanine, entre deux travées
    for n in range(4):
        garde(v, 26, 2 + n, 15 - n, "o"); garde(v, 27, 2 + n, 15 - n, "e")
    # ------------------------------------------------------------------ fosse de visite dans la travée ouest, bandes de sécurité
    v.boite(6, -4, 16, 9, -1, 25, BP)
    v.vide(7, -2, 17, 8, 0, 24)
    v.boite(7, -3, 17, 8, -3, 24, "smooth_stone")
    v.volee(7, -2, 24, "north", 0, "d:beton_polaire_escalier", 2) if False else None
    for n in range(3):
        for x in (7, 8):
            v.pose(x, -2 + n, 22 + n, st("d:beton_polaire_escalier", "s"))
            v.vide(x, -1 + n, 22 + n, x, 2, 22 + n)
            if n:
                v.boite(x, -2, 22 + n, x, -3 + n, 22 + n, BP)
    for z in range(15, 26):
        v.pose(6, 0, z, "cyan_concrete"); v.pose(9, 0, z, "cyan_concrete")
    for x in range(6, 10):
        v.pose(x, 0, 15, "cyan_concrete"); v.pose(x, 0, 16, "cyan_concrete")
    v.meuble(7, -2, 17, "t", "s") if False else None
    # marquage des travées
    for a in (5, 18, 31):
        for z in range(13, 26, 1):
            if a != 5:
                v.pose(a - 1, 0, z, "d:marquage_jaune"); v.pose(a + 7, 0, z, "d:marquage_jaune")
    # ------------------------------------------------------------------ pont roulant : poutre est-ouest, palan
    for z in (12, 26):
        v.boite(3, 7, z, 39, 7, z, PG) if z == 26 else None
    v.boite(3, 8, 18, 39, 8, 18, "d:conteneur_paroi_orange[facing=south]")
    v.pose(11, 7, 18, "d:treuil_cable[facing=south]") if False else v.pose(11, 7, 18, "chain[axis=y]")
    v.pose(11, 6, 18, "chain[axis=y]"); v.pose(11, 5, 18, "d:crochet_grue")
    # ------------------------------------------------------------------ véhicules
    meubler(v, 0, 1, 0, """
        22 23 s chenillette ; 12 24 s chenillette ; 32 17 s d:motoneige ; 34 17 s d:motoneige ; 37 22 o d:motoneige ; 36 24 e d:traineau ; 20 14 n chenillette
        3 13 e t2_servante ; 3 15 e t2_etabli ; 3 19 e d:presentoir_huile ; 3 21 e t1_pneus ; 3 22 e t4_jerricans ; 3 24 e t4_futs ; 14 26 n t3_jerricans_essence ; 16 26 n touret_cable ; 11 20 s t4_caisse_genie ; 12 17 s d:gravats
        15 13 s t5_caisse_pieces_blinde ; 28 26 n d:fut_gele ; 29 26 n d:fut_gele ; 39 13 o t5_groupe_electrogene ; 39 18 o t4_caisse_lampes ; 39 26 o t5_coffre_vehicule ; 39 20 o casier_militaire ; 30 13 s d:caisse_materiel_polaire ; 17 26 n t3_extincteur_chariot""".replace("; 12 17 s d:gravats", ""))
    meubler(v, 0, -2, 0, "7 17 s t2_caisse_outils ; 8 18 o t5_robot_demineur ; 8 17 s d:lampe_mineur")
    # ------------------------------------------------------------------ meubles des locaux
    meubler(v, 2, 1, 4, """
        1 1 s t3_etagere_garage ; 3 1 s etagere_atelier ; 5 1 s t4_etagere_atelier_penchee ; 7 1 s t1_pneus ; 9 1 s t5_caisse_pieces_blinde ; 11 3 o t4_bobine_cable ; 1 5 e t5_cantine_onu ; 1 3 e d:pneu ; 11 5 o t4_caisse_explosifs ; 4 5 n cartons_eventres
        13 1 s t4_etabli_outils ; 15 1 s t2_servante ; 17 1 s t4_table_armurier ; 19 1 s armoire_electrique ; 21 1 s etabli_outils ; 24 1 s t4_caisse_genie ; 13 4 e d:poubelle_bureau ; 24 4 o d:extincteur_mural
        26 1 s casier_militaire ; 27 1 s t4_casier_militaire_ouvert ; 28 1 s t5_casier_gris_18 ; 29 1 s casier_militaire ; 26 4 e d:armoire_combinaisons ; 26 5 e t4_paquetage ; 33 1 s t4_bureau_militaire ; 33 2 n chaise_bureau ; 37 1 o t4_classeur_ouvert ; 37 4 o t4_poste_radio ; 37 5 o t4_cantine ; 31 1 s tableau_liege 1 ; 35 5 n fontaine_eau ; 34 3 s papiers_au_sol""".replace("1 3 e d:pneu ;", "1 3 . =d:pneu[axis=y] ;"))
    meubler(v, 2, 6, 4, """
        2 1 s t5_palette_largage ; 5 1 s d:caisse_materiel_polaire ; 6 1 s d:caisse_materiel_polaire ; 8 2 s t4_paquetage_tente ; 12 1 s touret_cable ; 14 1 s t5_caisse_fusees ; 17 1 s d:traineau ; 20 1 s t4_caisse_filet
        28 1 s t5_etagere_polaire ; 30 1 s t5_etagere_militaire_penchee ; 33 1 s cartons_archives ; 36 2 o t6_valise_drone ; 11 4 s d:skis_croises""")
    for x, z in ((8, 14), (21, 14), (34, 14), (14, 22), (29, 22)):
        v.pose(x, 8, z, "chain[axis=y]") if v.lire(x, 8, z) == 1 else None
        v.pose(x, 7, z, "d:lampe_suspendue[taille=grand]")
    for x, z in ((8, 7), (20, 7), (33, 7)):
        v.meuble(x, 3, z, "neon_plafonnier", "south")
    # fenêtres, porte de service à l'ouest
    for x in (8, 21, 34):
        v.boite(x - 1, 2, Z0, x + 1, 3, Z0, "glass_pane")
        v.boite(x - 1, 7, Z0, x + 1, 7, Z0, "glass_pane")
    for z in (15, 22):
        for x in (X0, X1):
            v.boite(x, 4, z, x, 5, z + 2, "glass_pane")
    v.porte(X0, 1, 11, "b:metal_door", "west"); v.pose(X0, 3, 11, PO); v.entree(X0 - 1, 11, "west", principale=False)
    # rampe de neige tassée devant les portes, traces
    hors_circulation(v, 3, 7, 11, 39, 15, 26)
    neige(v, 0, 0, 42, 34, 8, 0.6, 4)
