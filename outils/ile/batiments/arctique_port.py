"""Base arctique : petit port pris par la glace (quai, entrepôt, grue, ponton) et le ravitailleur polaire coincé contre le quai, que l'on visite de la cale à la passerelle."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _arctique import *  # noqa: F401,F403,E402
from registre import batiment  # noqa: E402

ROUGE, FOND = "red_concrete", "polished_deepslate"


def navire(v, x0, cz):
    """Ravitailleur polaire de 40 m, étrave à l'est. x0 : arrière ; cz : axe. Flottaison y = -2, pont principal y = 3."""
    L = 40

    def demi(i, y):
        """Demi-largeur de la coque à l'abscisse i et à la hauteur y (muraille évasée, étrave élancée)."""
        w = 4.6
        if i > L - 14:
            t = (i - (L - 14)) / 14.0
            w = 4.6 * (1 - t ** 1.9) + (0.09 * (y + 6)) * (t > 0.3)
        if i < 3:
            w -= (3 - i) * 0.35
        if y < -3:
            w -= (-3 - y) * 0.9
        return w
    haut = lambda i: 3 + (1 if i > L - 14 else 0) + (1 if i > L - 7 else 0)  # noqa: E731  pont qui monte vers l'étrave
    coque = {}
    for i in range(L + 2):
        for y in range(-6, haut(min(i, L)) + 2):
            if i > L - 2 + (y + 6) * 0.35:
                continue
            w = demi(min(i, L), y)
            for d in range(-5, 6):
                if abs(d) <= w:
                    coque[i, y, d] = True
    for (i, y, d) in coque:
        x, z = x0 + i, cz + d
        h = haut(min(i, L))
        peau = any((i + a, y, d + b) not in coque for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))) or y == -6 or (i, y - 1, d) not in coque
        if y == h + 1:                                                   # pavois
            if peau:
                v.pose(x, y, z, PB)
            continue
        if peau:
            v.pose(x, y, z, FOND if y < -2 else (PB if y == h else ROUGE))
        else:
            v.pose(x, y, z, TL if y == h else "air")
    # ------------------------------------------------------------------ cloisons et ponts intérieurs : machine (arrière), cale (milieu), avant-pic
    for i in (2, 15, 31):
        for y in range(-5, haut(i)):
            for d in range(-4, 5):
                if v.lire(x0 + i, y, cz + d) == 1:
                    v.pose(x0 + i, y, cz + d, PG)
    for i in range(3, 31):
        for d in range(-4, 5):
            if v.lire(x0 + i, -5, cz + d) == 1:
                v.pose(x0 + i, -5, cz + d, TL)
    v.vide(x0 + 15, -4, cz + 2, x0 + 15, -3, cz + 2); v.porte(x0 + 15, -4, cz + 2, "b:door_bunker", "east")
    # ------------------------------------------------------------------ château arrière : trois ponts, cheminée orange
    def pont(y, a, b, w):
        v.piece(x0 + a, y, cz - w, x0 + b, y + 4, cz + w, mur=PB, sol=TL if y == 3 else "spruce_planks", plafond=PG)
        for d in (-w, w):
            for i in range(a + 2, b - 1, 3):
                v.pose(x0 + i, y + 2, cz + d, "glass_pane")
    pont(3, 3, 15, 3)
    pont(7, 4, 14, 3)
    for i in range(3, 16):                                               # balcon du pont supérieur
        for d in (-4, 4):
            v.pose(x0 + i, 7, cz + d, "d:tole_larmee_dalle[type=top]")
            garde(v, x0 + i, 8, cz + d, "n" if d < 0 else "s")
    for d in range(-4, 5):
        v.pose(x0 + 15, 7, cz + d, "d:tole_larmee_dalle[type=top]"); garde(v, x0 + 15, 8, cz + d, "e")
        v.pose(x0 + 3, 7, cz + d, "d:tole_larmee_dalle[type=top]"); garde(v, x0 + 3, 8, cz + d, "o")
    # passerelle de navigation, vitrée, ailerons
    y = 11
    v.piece(x0 + 7, y, cz - 4, x0 + 14, y + 4, cz + 4, mur=PB, sol="d:sol_prison", plafond=PG)
    v.boite(x0 + 14, y + 2, cz - 3, x0 + 14, y + 3, cz + 3, "glass_pane")
    for d in (-4, 4):
        v.boite(x0 + 9, y + 2, cz + d, x0 + 13, y + 3, cz + d, "glass_pane")
    v.boite(x0 + 6, y + 4, cz - 5, x0 + 15, y + 4, cz + 5, PG)
    arete(v, rect(x0 + 6, cz - 5, x0 + 15, cz + 5), y + 4, "d:panneau_polaire_gris_escalier", "bottom")
    v.boite(x0 + 4, 11, cz - 3, x0 + 6, 11, cz + 3, PG)
    v.boite(x0 + 4, 12, cz - 1, x0 + 6, 16, cz + 1, PO); v.boite(x0 + 4, 16, cz - 1, x0 + 6, 16, cz + 1, "smooth_red_sandstone")
    v.boite(x0 + 9, y + 5, cz, x0 + 9, y + 9, cz, "d:panneau_polaire_gris_mur")
    for k in (-1, 1):
        v.pose(x0 + 9, y + 8, cz + k, "d:antenne_parabolique[facing=%s]" % ("north" if k < 0 else "south"))
    v.pose(x0 + 9, y + 10, cz, "lightning_rod[facing=up]")
    # ------------------------------------------------------------------ escaliers intérieurs : machine -> pont -> cabines -> passerelle
    def volee(i, y0, n, f, d):
        for k in range(n):
            s = 1 if f == "east" else -1
            x = x0 + i + s * k
            for q in range(1, 4):
                if v.dedans(x, y0 + k + q, cz + d):
                    v.pose(x, y0 + k + q, cz + d, "air")
            v.pose(x, y0 + k, cz + d, st("d:tole_larmee_escalier", f))
    volee(13, -4, 8, "west", -2)                                         # de la machine au pont 3 (arrive en i = 5)
    volee(7, 4, 4, "east", 2)                                            # du pont 3 au pont 7
    volee(12, 8, 4, "west", -2)                                          # du pont 7 à la passerelle (y 11)
    v.porte(x0 + 13, 4, cz + 3, "d:porte_arctique", "south"); v.porte(x0 + 15, 4, cz + 1, "d:porte_arctique", "east")
    for i in range(6, 10):
        garde(v, x0 + i, 4, cz - 1, "n")
    v.porte(x0 + 14, 8, cz + 1, "d:porte_arctique", "east")
    # ------------------------------------------------------------------ cale : panneau ouvert, échelle, grue de bord
    for i in range(18, 29):
        for d in range(-3, 4):
            bord = i in (18, 28) or abs(d) == 3
            v.pose(x0 + i, 3, cz + d, PG if bord else "air")
            if bord:
                v.pose(x0 + i, 4, cz + d, PG)
            elif i > 23:
                v.pose(x0 + i, 4, cz + d, PO)
    for y in range(-4, 5):
        v.pose(x0 + 19, y, cz - 3, PG)
        v.pose(x0 + 19, y, cz - 2, "d:echelle_jaune[facing=south]")
    v.pose(x0 + 19, 4, cz - 3, "air")
    v.boite(x0 + 16, 4, cz, x0 + 16, 9, cz, PO)                          # grue de bord : fût, flèche, crochet
    for k in range(1, 9):
        v.pose(x0 + 16 + k, 9 + (k // 4), cz, PO)
    v.pose(x0 + 24, 10, cz, "chain[axis=y]"); v.pose(x0 + 24, 9, cz, "chain[axis=y]"); v.pose(x0 + 24, 8, cz, "d:crochet_grue")
    meubler(v, x0, 0, cz, "33 0 e d:treuil_cable 5 ; 30 -3 e bitte_amarrage 5 ; 30 3 e bitte_amarrage 5 ; 36 0 o t4_bobine_cable 6")


@batiment("arctique_port", "arctique", (100, 34, 70), niveau=5, zones=("arctique",), cave=14, unique=True, variantes=1,
          note="port pris par la glace : quai, entrepôt, bureau, grue, ponton, ravitailleur polaire coincé (cale, machine, cabines, passerelle), banquise")
@eclaire("c:lampe_grillagee", 6, hauteur=9)
def arctique_port(v, alea, o):
    v.notes["sol"] = "eau"
    X0, X1, Z0, Z1 = 14, 87, 6, 22                                       # quai
    v.boite(X0, 0, Z0, X1, 0, Z1, "d:beton_piste")
    v.boite(X0, -4, Z0, X1, -1, Z1, BP)
    v.boite(X0, -13, Z1, X1, -1, Z1, BP); v.boite(X0, -13, Z0, X0, -1, Z1, BP); v.boite(X1, -13, Z0, X1, -1, Z1, BP)
    v.boite(X0, 0, Z1, X1, 0, Z1, BP)
    for x in range(X0 + 2, X1 - 1, 7):                                   # défenses et bollards
        v.boite(x, -2, Z1 + 1, x, -1, Z1 + 1, "d:pneu[axis=z]")
        v.meuble(x + 3, 1, Z1 - 1, "bitte_amarrage", "south")
    for x in (X0 + 24, X1 - 5):
        for y in range(-3, 1):
            v.pose(x, y, Z1 + 1, "d:echelle_givree[facing=south]")
    for x in range(X0, X1 + 1):
        v.pose(x, 0, Z1 - 2, "d:marquage_jaune") if x % 4 else None
    navire(v, 18, 28)
    # coupée : du quai au pont du navire
    for k, z in enumerate((20, 21, 22)):
        for x in (34, 35):
            v.boite(x, 1, z, x, k + 1, z, PG)
            v.pose(x, k + 1, z, st("d:tole_larmee_escalier", "s")); v.vide(x, k + 2, z, x, k + 4, z)
        garde(v, 34, k + 2, z, "o"); garde(v, 35, k + 2, z, "e")
    for x in (34, 35):
        v.pose(x, 3, 23, "d:tole_larmee_dalle[type=top]"); v.vide(x, 4, 23, x, 6, 24)
    v.entree(38, Z0 + 1, "north")
    # ------------------------------------------------------------------ meubles du navire
    N = 18
    meubler(v, N, 0, 28, """
        3 -1 e t5_groupe_electrogene -4 ; 4 2 e pupitre_commande -4 ; 7 1 s moteur_diesel -4 ; 7 2 s moteur_diesel -4 ; 10 1 s moteur_diesel -4 ; 10 2 s moteur_diesel -4 ; 3 1 e armoire_electrique -4 ; 13 2 n t3_etabli_outils -4 ; 5 2 n t4_caisse_genie -4
        19 2 n t5_palette_largage -4 ; 21 2 n t5_etagere_militaire -4 ; 24 2 n t5_etagere_polaire_penchee -4 ; 26 2 n d:caisse_materiel_polaire -4 ; 28 2 n t6_caisse_missiles -4 ; 30 1 o t6_conteneur_securise -4 ; 30 -1 o t5_caisse_lance_roquettes -4 ; 22 -2 s t4_futs -4
        25 -2 s t5_etagere_polaire -4 ; 27 -2 s etagere_polaire -4 ; 17 -2 s t4_caisse_bois_longue -4 ; 22 0 s t4_caisses_militaires_renversees -4
        4 1 e table_cuisine 4 ; 5 0 o chaise_bois 4 ; 10 -2 s cuisine_evier 4 ; 11 -2 s cuisine_plaques 4 ; 12 -2 s nourriture4_refrigerateur 4 ; 13 -2 s nourriture4_loot_nourriture_3 4 ; 14 -2 s cuisine_meuble_bas 4 ; 14 -1 o t4_cantine 4 ; 11 2 n casier_militaire 4 ; 4 -2 s t4_sac_eau 4
        5 -1 s lit_simple 8 ; 5 1 e t5_cantine_onu 8 ; 6 2 n t5_bureau_militaire 8 ; 8 -2 s t4_cantine_officier 8 ; 13 -1 o t5_casier_militaire_ouvert 8 ; 7 -2 s casier_militaire 8 ; 13 2 n t4_sac_marin 8 ; 7 0 s papiers_au_sol 8
        13 -1 o =d:console_navigation 12 ; 13 0 o =d:barre_navire 12 ; 13 1 o =d:console_sonar 12 ; 13 2 o =d:transmetteur_ordres 12 ; 13 -2 o =d:radar_bord 12 ; 9 3 n t5_table_tactique 12 ; 10 3 n t5_caisse_optiques 12 ; 8 -3 s t5_caisse_transmissions 12 ; 10 -3 s d:radio_militaire 12 ; 12 0 e fauteuil_use 12""")
    for x, y in ((N + 9, 6), (N + 9, 10), (N + 11, 14)):
        v.pose(x, y, 28, "c:ampoule_fil")
    for x, y in ((N + 8, 1), (N + 22, 1)):
        v.pose(x, y + 1, 28, "d:lampe_urgence") if v.lire(x, y + 2, 28) > 1 else None
    # ------------------------------------------------------------------ entrepôt du quai
    a, b, c, d = 50, 68, 6, 15
    v.piece(a, 0, c, b, 6, d, mur=PB, sol="d:beton_piste", plafond=None)
    v.murs(a, 1, c, b, 1, d, BP)
    for x in range(a, b + 1, 6):
        v.boite(x, 1, d + 1, x, 6, d + 1, PG); v.boite(x, 1, c, x, 6, c, PG)
    v.toit_pentes(a, c, b, d, 7, "d:panneau_polaire_gris_escalier", axe="x", pignon=PB, debord=1, pente=0.5)
    fermer_pignon(v, (("x", a), ("x", b)), 7, 12)
    v.vide(a + 1, 6, c + 1, b - 1, 6, d - 1)
    for k, e in ((a + 2, 4), (a + 8, 0)):
        v.boite(k, 1, d, k + 3, 4, d, PO)
        if e:
            v.vide(k, 1, d, k + 3, e - 1, d)
    v.porte(b, 1, 11, "b:metal_door", "east"); v.entree(b + 2, 11, "east", principale=False)
    v.boite(a + 14, 2, d, a + 16, 3, d, "glass_pane")
    meubler(v, a, 1, c, """
        2 1 s t5_etagere_polaire ; 4 1 s etagere_polaire ; 6 1 s t5_etagere_polaire_penchee ; 10 1 s etagere_polaire ; 13 1 s t5_palette_largage ; 16 1 s d:caisse_materiel_polaire ; 17 3 o t4_caisse_explosifs ; 1 4 e t4_futs ; 1 7 e t3_jerricans_essence
        8 5 s chariot_elevateur ; 11 5 s t4_caisse_bois_longue ; 13 8 n t3_etabli_outils ; 9 8 n cartons_eventres ; 12 4 s t5_cantine_onu""")
    v.pose(a + 6, 6, c + 4, "d:lampe_suspendue[taille=grand]"); v.pose(a + 13, 6, c + 4, "d:lampe_suspendue[taille=grand]")
    # ------------------------------------------------------------------ bureau du port : cabine sur un conteneur
    e0, e1 = 74, 81
    v.boite(e0, 1, 8, e1, 3, 13, "d:conteneur_paroi_gris[facing=south]"); v.boite(e0, 1, 8, e0, 3, 13, "d:conteneur_porte_gris[facing=west]")
    v.piece(e0, 4, 8, e1, 8, 13, mur=PB, sol=TL, plafond=PG)
    arete(v, rect(e0 - 1, 7, e1 + 1, 14), 8, "d:panneau_polaire_gris_escalier", "bottom", PG)
    v.boite(e0 + 1, 6, 13, e1 - 1, 7, 13, "glass_pane"); v.boite(e1, 6, 9, e1, 7, 12, "glass_pane")
    v.boite(e0 - 1, 4, 10, e0 - 1, 4, 13, TL)
    v.porte(e0, 5, 11, "d:porte_arctique", "west"); v.pose(e0, 7, 11, PO)
    for n in range(4):
        v.pose(e0 - 1, 4 - n, 14 + n, st("d:tole_larmee_escalier", "n"))
        if n < 3:
            v.boite(e0 - 1, 1, 14 + n, e0 - 1, 3 - n, 14 + n, PG)
        if n:
            garde(v, e0 - 1, 5 - n, 14 + n, "o")
    for z in (10, 11, 12, 13):
        garde(v, e0 - 1, 5, z, "o" + ("n" if z == 10 else ""))
    meubler(v, e0, 5, 8, "2 1 s t4_bureau_travail ; 2 2 n chaise_bureau ; 6 1 s d:radio_militaire ; 5 1 s t5_classeur_ouvert ; 1 4 n t4_porte_cartes ; 6 3 o t5_poste_observation ; 4 1 s tableau_liege 1 ; 6 4 n d:poele_a_bois_arctique ; 4 3 s papiers_au_sol")
    v.pose(e0 + 4, 7, 10, "c:ampoule_fil")
    # ------------------------------------------------------------------ grue du quai : quatre jambes de treillis, cabine orange, flèche au-dessus du navire
    gx, gz = 42, 14
    for x in (gx, gx + 4):
        for z in (gz, gz + 4):
            v.boite(x, 1, z, x, 9, z, "d:treillis_acier"); v.pose(x, 0, z, BP)
    for k in range(5):
        for q in (0, 4):
            v.pose(gx + k, 9, gz + q, "d:treillis_acier"); v.pose(gx + q, 9, gz + k, "d:treillis_acier")
    v.boite(gx, 10, gz, gx + 4, 10, gz + 4, TL)
    v.piece(gx + 1, 10, gz, gx + 3, 14, gz + 3, mur=PO, sol=TL, plafond=PG)
    v.boite(gx + 1, 12, gz + 3, gx + 3, 13, gz + 3, "glass_pane")
    v.vide(gx + 3, 11, gz + 2, gx + 3, 12, gz + 2)
    for z in range(gz - 3, gz + 18):
        v.pose(gx + 2, 15, z, "d:treillis_acier")
    v.boite(gx + 1, 14, gz - 5, gx + 3, 15, gz - 3, BP)
    v.boite(gx + 2, 8, gz + 16, gx + 2, 14, gz + 16, "chain[axis=y]"); v.pose(gx + 2, 7, gz + 16, "d:crochet_grue")
    for y in range(1, 11):
        if v.lire(gx + 4, y, gz + 2) in (0, 1):
            v.pose(gx + 4, y, gz + 2, PG)
        v.pose(gx + 5, y, gz + 2, "d:echelle_jaune[facing=east]")
    v.pose(gx + 4, 10, gz + 2, TL)
    for z in range(gz, gz + 5):
        if z != gz + 2:
            garde(v, gx + 4, 11, z, "e")
        garde(v, gx, 11, z, "o")
    v.conteneur(gx + 2, 11, gz + 1, "t5_caisse_optiques", "south")
    # ------------------------------------------------------------------ ponton sur pieux, au bout : une plate-forme
    for z in range(Z1 + 1, Z1 + 25):
        for x in range(80, 84):
            v.pose(x, 0 if z < Z1 + 3 else -1, z, "spruce_planks")
        if z % 5 == 0:
            for x in (80, 83):
                v.boite(x, -13, z, x, 0, z, "stripped_spruce_log")
    v.boite(76, -1, Z1 + 25, 87, -1, Z1 + 28, "spruce_planks")
    for x in (76, 87):
        for z in (Z1 + 25, Z1 + 28):
            v.boite(x, -13, z, x, 0, z, "stripped_spruce_log")
    meubler(v, 0, 0, 0, "78 48 s d:caisse_materiel_polaire ; 85 48 s t4_caisse_filet ; 86 50 n t3_bouee_sauvetage ; 78 50 n t5_reservoir_souple ; 81 33 e bitte_amarrage ; 82 43 o bitte_amarrage")
    # ------------------------------------------------------------------ sur le quai : conteneurs, caisses, engins
    for (x, z, col) in ((16, 8, "rouge"), (16, 13, "gris")):
        v.boite(x, 1, z, x + 5, 3, z + 2, "d:conteneur_paroi_%s[facing=south]" % col); v.boite(x + 5, 1, z, x + 5, 3, z + 2, "d:conteneur_porte_%s[facing=east]" % col)
    v.vide(17, 1, 14, 21, 2, 14)
    v.conteneur(17, 1, 14, "t5_caisse_fusees", "east")
    meubler(v, 0, 1, 0, """
        33 9 s chenillette ; 38 12 s t5_reservoir_souple ; 24 9 s d:fut_gele ; 25 9 s d:fut_gele ; 24 10 s d:fut_gele ; 70 18 s t4_caisse_genie ; 38 17 e d:traineau ; 58 19 o d:motoneige ; 84 16 n t4_bobine_cable
        85 9 o d:caisse_materiel_polaire ; 71 8 s t4_jerricans""")
    # ------------------------------------------------------------------ banquise : plaques de glace (Voronoï), soudées près du quai et du navire, en floes au large
    pas = 7.5
    rg = v.alea
    G = {(i, j): ((i + rg.random()) * pas, (j + rg.random()) * pas, rg.random()) for i in range(-1, int(v.l / pas) + 2) for j in range(-1, int(v.p / pas) + 2)}
    n1, n2 = bruit(v, (v.p, v.l), 9.0), bruit(v, (v.p, v.l), 2.6)
    for z in range(v.p):
        for x in range(v.l):
            if v.lire(x, -2, z) != 0:
                continue
            i, j = int(x // pas), int(z // pas)
            D = sorted((math.hypot(x - G[i + a, j + b][0], z - G[i + a, j + b][1]), G[i + a, j + b][2]) for a in (-1, 0, 1) for b in (-1, 0, 1) if (i + a, j + b) in G)
            bord = min(x, v.l - 1 - x, v.p - 1 - z)
            loin = max(0.0, (z - 26) / 36.0) + 0.10 * n1[z, x]
            fuite = max(0.0, 1 - bord / 11.0)
            coque = abs(z - 28) - 5 if 16 < x < 62 else 99
            w = 2.6 * max(0, loin) + 3.2 * fuite - (1.5 if coque < 5 else 0)
            if D[1][0] - D[0][0] < w or D[0][1] < max(0, loin - 0.55) * 1.1 + fuite * 0.9:
                continue                                                 # eau libre entre les plaques
            v.pose(x, -2, z, "d:glace_sale" if n2[z, x] > 1.6 else ("packed_ice" if n2[z, x] > 0.5 or D[1][0] - D[0][0] < w + 0.8 else NEIGE))
            if v.lire(x, -3, z) == 0:
                v.pose(x, -3, z, "packed_ice")
            crete = (coque in (0, 1, 2) and n2[z, x] > -0.3) or (n1[z, x] > 1.15 and D[1][0] - D[0][0] < 1.6)
            if crete:                                                    # bourrelets de compression
                for k in range(1 + (n2[z, x] > 0.6) + (coque == 0 and n2[z, x] > 1.0)):
                    if v.lire(x, -1 + k, z) == 0:
                        v.pose(x, -1 + k, z, "blue_ice" if (n2[z, x] * 7) % 1 > 0.7 else "packed_ice")
            elif n1[z, x] > -0.4 and v.lire(x, -1, z) == 0 and D[1][0] - D[0][0] > w + 1.0:
                v.pose(x, -1, z, "snow[layers=%d]" % int(1 + min(4, max(0, n1[z, x] * 1.5 + n2[z, x] * 0.6))))
    hors_circulation(v, 14, 4, 6, 90, 30, 34)
    neige(v, 0, 0, v.l - 1, 34, 1, 0.42, 3, sauf=[(33, 19, 36, 24)])
