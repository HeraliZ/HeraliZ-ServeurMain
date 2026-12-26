"""Port-Margot, les bâtiments publics du port : capitainerie (salle à carte verte), douane, bar du port."""

from registre import batiment
from _maritime import AIR, VEC, OPP, Repere, abimer, anneau, cheminee, colimacon, combles, fenetre, gros_oeuvre, rond
from _lumiere import eclairer as completer
from _maritime_meubles import echanger, eclairer, fouiller, ranger
from _salles import porte_a_carte, salle

BLANC, USE, PIERRE = "d:enduit_blanc", "d:enduit_blanc_use", "smooth_stone"


def mur_bande(v, x0, z0, x1, z1, y, e, deb=None):
    """Bandeau autour d'un volume ; deb : dalle en saillie d'un bloc."""
    v.murs(x0, y, z0, x1, y, z1, e)
    if deb:
        for x in range(x0 - 1, x1 + 2):
            for z in range(z0 - 1, z1 + 2):
                if (x in (x0 - 1, x1 + 1) or z in (z0 - 1, z1 + 1)) and v.dedans(x, y, z) and v.libre(x, y, z):
                    v.pose(x, y, z, deb)


@batiment("capitainerie", "maritime", (29, 28, 21), niveau=3, zones=("port",), cave=3, unique=True, variantes=1,
          note="capitainerie des années trente : hall, bureaux, salle de réunion, dortoir, tour ronde en colimaçon, vigie vitrée ; salle à carte verte")
def capitainerie(v, alea, o):
    cx, cz = 20, 10
    X0, X1, Z0, Z1 = 1, 19, 3, 16
    gros_oeuvre(v, X0, Z0, X1, Z1, 10, BLANC, PIERRE, 1, None)
    v.boite(X0 + 1, 5, Z0 + 1, X1 - 1, 5, Z1 - 1, "oak_planks")
    v.boite(X0 + 1, 10, Z0 + 1, X1 - 1, 10, Z1 - 1, "gravel")               # toit-terrasse
    v.boite(X0 + 1, 9, Z0 + 1, X1 - 1, 9, Z1 - 1, "white_concrete")
    v.usure(X0, 2, Z0, X1, 9, Z1, BLANC, USE, 0.07)
    mur_bande(v, X0, Z0, X1, Z1, 5, PIERRE, "smooth_stone_slab[type=top]")
    mur_bande(v, X0, Z0, X1, Z1, 10, PIERRE, "smooth_stone_slab[type=top]")
    v.murs(X0, 11, Z0, X1, 11, Z1, BLANC); v.murs(X0, 12, Z0, X1, 12, Z1, "smooth_stone_slab")
    # ---- tour ronde : colimaçon d'un étage par tour, vigie vitrée en encorbellement
    F = 15
    for y in range(-3, F):
        for x, z in rond(cx, cz, 5.4):
            v.pose(x, y, z, AIR if y >= 1 and (x, z) in rond(cx, cz, 4.45) else PIERRE if y <= 1 or y in (5, 10) else BLANC if y > 0 else "stone_bricks")
        if y == 0:
            for x, z in rond(cx, cz, 4.45):
                v.pose(x, y, z, "d:carreaux_terre_cuite")
    for y in range(1, F + 1):
        for x, z in rond(cx, cz, 1.0):
            v.pose(x, y, z, "white_concrete")
    H = colimacon(v, cx, cz, 1, F + 1, 5.0, 1.2, 3.45, "smooth_stone_slab", PIERRE, 180.0)
    for y in (5, 10):                                                       # paliers côté couloir, planchers autour de la cage
        for x, z in rond(cx, cz, 4.45) - rond(cx, cz, 3.45):
            v.pose(x, y, z, PIERRE)
    for x, z in rond(cx, cz, 6.4) - rond(cx, cz, 5.4):
        v.pose(x, F - 1, z, "smooth_stone_slab[type=top]")
    ouvert = {k for k, l in H.items() if F + 1 - 2.7 < max(l) < F + 0.4}
    for x, z in rond(cx, cz, 6.4):
        if (x, z) not in ouvert and not max(H.get((x, z), [0])) > F + 0.4 and (x, z) not in rond(cx, cz, 1.0):
            v.pose(x, F, z, "oak_planks" if (x, z) not in anneau(cx, cz, 6.4) else PIERRE)
    for k in ouvert:
        for f, (a, b) in VEC.items():
            q = (k[0] + a, k[1] + b)
            if q not in ouvert and max(H.get(q, [0])) < F and v.libre(q[0], F + 1, q[1]) and q not in rond(cx, cz, 1.0):
                v.pose(q[0], F + 1, q[1], "d:garde_corps[%s=true]" % OPP[f])
    for x, z in anneau(cx, cz, 6.4):
        v.pose(x, F + 1, z, BLANC); v.boite(x, F + 2, z, x, F + 3, z, "d:verriere"); v.pose(x, F + 4, z, PIERRE)
    for x, z in rond(cx, cz, 7.4):
        e = (x, z) not in rond(cx, cz, 6.4)
        v.pose(x, F + 5, z, "smooth_stone_slab" if e else PIERRE)
        if not e and (x, z) not in anneau(cx, cz, 6.4):
            for y in range(F + 1, F + 5):
                if v.nom_de(x, y, z) in ("", "minecraft:air"):
                    v.pose(x, y, z, AIR)
    v.boite(cx, F + 1, cz, cx, F + 4, cz, "white_concrete")
    for y in range(F + 6, F + 11):                                          # mât : radar, antennes
        v.pose(cx, y, cz, "d:tole_larmee_mur")
    v.boite(cx - 1, F + 9, cz, cx + 1, F + 9, cz, "d:tole_larmee_mur"); v.pose(cx, F + 11, cz, "lightning_rod[facing=up]"); v.meuble(cx - 2, F + 6, cz + 3, "antenne_parabolique", "south"); v.meuble(cx + 3, F + 6, cz - 2, "groupe_ventilation")
    for y in range(2, F - 1):                                               # bande vitrée de la cage d'escalier, à l'est
        if y not in (5, 10):
            for z in (-1, 0, 1):
                v.pose(cx + 5, y, cz + z, "d:verriere")
    # passages couloir / tour aux trois niveaux
    for y in (1, 6, 11):
        for z in (9, 10):
            v.boite(15, y, z, 16, y + 2, z, AIR)
        v.boite(15, y - 1, 9, 16, y - 1, 10, PIERRE)
    v.boite(15, 13, 8, 15, 13, 11, BLANC)
    # ---- cloisons
    C = "white_concrete"
    for y0 in (1, 6):
        v.boite(X0 + 1, y0, 8, 14, y0 + 3, 8, C); v.boite(X0 + 1, y0, 11, 14 if y0 == 6 else 7, y0 + 3, 11, C)
        v.boite(15, y0, Z0 + 1, 15, y0 + 3, 7, C); v.boite(15, y0, 12, 15, y0 + 3, Z1 - 1, C)
        v.boite(7, y0, 12, 7, y0 + 3, Z1 - 1, C)
    v.boite(4, 1, 4, 4, 4, 7, C); v.boite(8, 1, 4, 8, 4, 7, C); v.boite(7, 6, 4, 7, 9, 7, C)
    for y0 in (1, 6):                                                       # locaux perdus entre les murs droits et la tour : pleins
        for x in range(16, 19):
            for z in list(range(Z0 + 1, 8)) + list(range(12, Z1)):
                if (x, z) not in rond(cx, cz, 5.4):
                    v.boite(x, y0, z, x, y0 + 3, z, C)
    # sols
    v.boite(8, 0, 9, 14, 0, 15, "d:carreaux_terre_cuite"); v.boite(2, 0, 9, 7, 0, 10, "d:carreaux_terre_cuite"); v.boite(2, 0, 4, 3, 0, 7, "smooth_quartz"); v.boite(5, 0, 4, 7, 0, 7, "smooth_stone"); v.boite(9, 0, 4, 14, 0, 7, "d:beton_piste")
    v.boite(8, 5, 4, 14, 5, 7, "smooth_quartz")
    # ---- ouvertures : entrée au sud sous un auvent, sortie à l'ouest
    v.boite(9, 1, Z1, 13, 3, Z1, PIERRE)
    v.porte_double(12, 1, Z1, "d:porte_station_service", "south"); v.pose(10, 1, Z1, PIERRE)
    v.boite(10, 2, Z1, 10, 3, Z1, "d:verriere")
    v.boite(8, 4, Z1 + 1, 14, 4, Z1 + 2, PIERRE); v.boite(8, 5, Z1 + 1, 14, 5, Z1 + 2, "smooth_stone_slab"); v.boite(8, 4, Z1 + 3, 14, 4, Z1 + 3, "smooth_stone_slab[type=top]")
    for x in (8, 14):
        v.boite(x, 1, Z1 + 2, x, 3, Z1 + 2, "d:beton_banche_mur")
    v.boite(7, 0, Z1 + 1, 15, 0, Z1 + 3, PIERRE); v.boite(7, -3, Z1 + 1, 15, -1, Z1 + 3, "stone_bricks")
    v.porte(X0, 1, 9, "d:porte_phare", "west")
    v.meuble(16, 7, Z1 + 1, "horloge_gare", "south")
    fv = lambda x, y, z, f, l, h=2: fenetre(v, x, y, z, f, l, h, None, "glass_pane")  # noqa: E731
    for x, l in ((3, 3),):
        fv(x, 2, Z1, "south", l)
    for x, l in ((3, 3), (9, 5)):
        fv(x, 7, Z1, "south", l)
    fv(7, 2, Z0, "north", 2); fv(6, 7, Z0, "north", 3); fv(13, 7, Z0, "north", 4); fv(3, 3, Z0, "north", 1, 1)
    v.boite(X0, 2, 13, X0, 3, 14, "glass_pane"); v.boite(X0, 7, 13, X0, 8, 14, "glass_pane"); v.boite(X0, 7, 5, X0, 8, 6, "glass_pane")
    # portes intérieures
    P = "d:porte_motel"
    v.porte(3, 1, 8, P, "south"); v.porte(6, 1, 8, P, "south", ouverte=True); v.porte(5, 1, 11, P, "north"); v.porte(5, 6, 8, P, "south", ouverte=True); v.porte(10, 6, 8, P, "south"); v.porte(5, 6, 11, P, "north"); v.porte(11, 6, 11, P, "north", ouverte=True)
    # ---- salle à carte verte : les saisies du port
    porte_a_carte(v, 12, 1, 8, "qe_sliding_door", "south")
    M, K = v.meuble, v.conteneur
    K(9, 1, 4, "t3_cage_scelles", "south"); K(10, 1, 4, "t3_caisse_douane", "south"); K(11, 1, 4, "t4_caisse_radio", "south"); K(13, 1, 4, "t3_armoire_fusils", "south"); K(14, 1, 4, "t4_caisses_munitions", "west"); K(14, 1, 6, "t3_sac_tactique", "west"); K(9, 1, 6, "t4_rations", "east"); K(9, 1, 7, "t3_caisse_preuves", "east")
    v.pose(12, 4, 6, "d:lampe_urgence"); salle(v, "Coffre de la capitainerie", (9, 1, 4, 14, 4, 7))
    # ---- hall : comptoir, bancs, panneau
    M(9, 1, 11, "comptoir_accueil", "east"); M(9, 1, 12, "comptoir_accueil", "east"); M(9, 1, 13, "comptoir_accueil", "east"); M(8, 1, 12, "chaise_bureau_renversee", "east")
    M(14, 1, 12, "siege_gare", "west"); M(14, 1, 14, "siege_gare", "west"); M(14, 2, 13, "tableau_liege", "west"); K(8, 1, 14, "t1_classeur_metal", "east"); M(13, 1, 11, "plante_morte", "west"); v.pose(11, 4, 12, "d:lampe_suspendue[taille=moyen]")
    M(11, 1, 13, "papiers_au_sol", "south"); K(14, 1, 15, "t1_presentoir_journaux", "west")
    # bureau des mouvements
    M(3, 1, 14, "bureau_travail", "north"); M(3, 1, 13, "chaise_bureau", "south"); M(2, 1, 12, "classeur_ouvert", "south") ; K(6, 1, 12, "t1_classeur_metal", "west"); M(6, 1, 14, "bureau_renverse", "west") if v.libre(6, 1, 13) else None; M(4, 1, 13, "papiers_au_sol", "south"); v.pose(4, 4, 13, "d:lampe_suspendue[taille=petit]")
    # toilettes, archives
    M(2, 1, 4, "toilettes", "south"); M(3, 1, 4, "lavabo_colonne", "south"); K(2, 1, 7, "t1_chariot_menage", "east")
    M(5, 1, 4, "etagere_archives", "south"); M(7, 1, 5, "etagere_archives_penchee", "west"); M(5, 1, 6, "cartons_eventres", "east"); v.pose(6, 4, 6, "d:lampe_urgence")
    M(2, 1, 10, "plante_renversee", "east"); v.pose(4, 4, 9, "d:lampe_urgence")
    # ---- étage : bureau du capitaine du port, salle de réunion, dortoir, office
    M(3, 6, 13, "bureau_travail", "north") ; M(4, 6, 12, "chaise_bureau", "south"); M(2, 6, 15, "bibliotheque", "north"); K(6, 6, 12, "t2_commode", "west"); K(6, 6, 15, "t3_armoire_fusils", "north"); v.pose(4, 9, 13, "d:lampe_suspendue[taille=petit]")
    M(10, 6, 13, "table_cuisine", "south"); M(12, 6, 13, "table_tactique", "south"); M(10, 6, 14, "chaise_bois", "north"); M(10, 6, 12, "chaise_bois", "south"); M(13, 6, 14, "chaise_bois_renversee", "east"); M(9, 6, 14, "chaise_bois", "east") ; M(14, 7, 14, "carte_murale_tactique", "west"); K(8, 6, 12, "t1_bibliotheque", "east"); K(14, 6, 12, "t2_sacoche", "west"); v.pose(11, 9, 13, "d:lampe_suspendue[taille=moyen]")
    R = Repere(v, 0, 0, 0)
    R.couchette(3, 6, 4, "east"); R.couchette(3, 6, 7, "east") if v.libre(3, 6, 7) and v.libre(2, 6, 7) else None; K(6, 6, 4, "t1_vestiaire", "south"); K(6, 6, 6, "t4_sac_marin", "west")
    M(8, 6, 4, "cuisine_meuble_bas", "south"); M(9, 6, 4, "cuisine_evier", "south"); M(10, 6, 4, "cuisine_plaques", "south"); K(14, 6, 4, "t1_frigo_boissons", "south"); K(8, 6, 6, "nourriture2_loot_nourriture_4", "east"); M(12, 6, 6, "table_cuisine", "south"); M(12, 6, 5, "chaise_bois", "south"); M(14, 6, 6, "chaise_bois", "west"); v.pose(11, 9, 6, "d:lampe_suspendue[taille=petit]")
    v.pose(4, 9, 9, "d:lampe_urgence"); K(2, 6, 9, "t3_extincteurs", "east")
    # terrasse
    K(4, 11, 6, "t2_materiel_camping", "south"); M(9, 11, 6, "groupe_ventilation"); M(12, 11, 13, "transat", "south"); K(3, 11, 14, "t2_sac_randonnee", "east")
    # vigie : consoles sous les vitres
    y = F + 1
    for dx, dz, f, n in ((-1, -5, "south", "console_navigation"), (0, -5, "south", "console_sonar"), (1, -5, "south", "radar_bord"), (5, -1, "west", "console_navigation"), (5, 0, "west", "poste_commande_sous_marin"), (5, 1, "west", "table_cartes_marines")):
        M(cx + dx, y, cz + dz, n, f)
    M(cx - 1, y, cz - 4, "chaise_bureau", "north") if v.libre(cx - 1, y, cz - 4) else None
    for dx, dz, f, n in ((0, 5, "north", "t3_malle_pompier"), (-2, 5, "north", "t4_poste_radio"), (2, 5, "north", "t3_mirador_coffre")):
        K(cx + dx, y, cz + dz, n, f)
    v.pose(cx - 1, F + 4, cz, "d:lampe_urgence")
    # meubles à fouiller : la salle à carte et les archives sont les pièces « signature »
    echanger(v, {"t3_cage_scelles": "t3_etagere_scelles", "t4_caisse_radio": "t4_caisse_radio", "t3_armoire_fusils": ("t3_armoire_fusils", "t4_armoire_fusils_ouverte"), "t4_caisses_munitions": "t4_etagere_militaire_penchee", "t3_caisse_douane": None,
                 "t4_rations": None, "t3_caisse_preuves": None, "t1_frigo_boissons": "nourriture2_refrigerateur_ouvert", "nourriture2_loot_nourriture_4": None, "t1_bibliotheque": "t2_bibliotheque", "t1_vestiaire": "t2_casiers_ecole_ouverts", "t2_materiel_camping": None})
    v.conteneur(9, 1, 7, "t3_etagere_scelles_tombee", "south")
    fouiller(v, {"etagere_archives": "t3", "etagere_archives_penchee": "t3", "cartons_eventres": "t2", "bureau_travail": "t2|t3", "classeur_ouvert": "t2", "comptoir_accueil": ("t2", 1), "table_tactique": "t4"})
    ranger(v, (cx - 5, F + 1, cz - 5, cx + 5, cz + 5), ["t3_pupitre_commande"])
    eclairer(v, (cx - 5, 1, cz - 5, cx + 5, F + 4, cz + 5), "d:lampe_urgence", 6, 10); eclairer(v, (2, 1, 4, 14, 9, 15), "d:lampe_urgence", 6, 8)
    completer(v, mini=6)
    v.entree(12, Z1 + 3, "south"); v.entree(0, 9, "west", principale=False)


@batiment("douane", "maritime", (21, 18, 18), niveau=3, zones=("port", "tcherno"), cave=3, variantes=2, note="bureau des douanes, pierre et ardoise : guichet, bureaux, fouille des bagages, cellule, réserve des saisies, logement du receveur sous les combles")
def douane(v, alea, o):
    M, K = v.meuble, v.conteneur
    P, G, ARD = "brown_concrete", "stone_bricks", "deepslate_tile_stairs"
    X0, X1, Z0, Z1 = 1, 19, 2, 14
    gros_oeuvre(v, X0, Z0, X1, Z1, 9, P, G, 1, G, harpe=False)
    v.boite(X0 + 1, 5, Z0 + 1, X1 - 1, 5, Z1 - 1, "oak_planks")
    mur_bande(v, X0, Z0, X1, Z1, 5, G); mur_bande(v, X0, Z0, X1, Z1, 9, G, "stone_brick_slab[type=top]")
    # avant-corps du milieu, fronton, perron
    v.boite(8, 0, Z1 + 1, 12, 9, Z1 + 1, P)
    for x in (8, 12):
        v.boite(x, 0, Z1 + 1, x, 9, Z1 + 1, G)
    v.boite(8, 5, Z1 + 1, 12, 5, Z1 + 1, G); v.boite(8, 9, Z1 + 1, 12, 9, Z1 + 1, G)
    v.boite(9, 1, Z1, 11, 4, Z1, AIR)
    for i, y in enumerate((10, 11)):
        v.boite(8 + i, y, Z1 + 1, 12 - i, y, Z1 + 1, P)
        v.pose(7 + i, y, Z1 + 1, "stone_brick_stairs[facing=east]"); v.pose(13 - i, y, Z1 + 1, "stone_brick_stairs[facing=west]")
    v.pose(9, 12, Z1 + 1, "stone_brick_stairs[facing=east]"); v.pose(11, 12, Z1 + 1, "stone_brick_stairs[facing=west]"); v.pose(10, 12, Z1 + 1, G); v.pose(10, 13, Z1 + 1, "stone_brick_slab")
    v.meuble(10, 10, Z1 + 2, "horloge_gare", "south")
    # toit d'ardoise à quatre pans
    for i in range(6):
        y = 10 + i
        a, b, c, d = X0 - 1 + i, X1 + 1 - i, Z0 - 1 + i, Z1 + 1 - i
        for x in range(a, b + 1):
            for z, f in ((c, "south"), (d, "north")):
                if not (8 + i <= x <= 12 - i and z >= Z1):
                    v.pose(x, y, z, "%s[facing=%s]" % (ARD, f))
        for z in range(c + 1, d):
            v.pose(a, y, z, "%s[facing=east]" % ARD); v.pose(b, y, z, "%s[facing=west]" % ARD)
    v.boite(6, 15, 7, 14, 15, 9, "deepslate_tiles"); v.boite(7, 16, 8, 13, 16, 8, "deepslate_tile_slab")   # terrasson et faîtage
    for z in range(Z1 - 3, Z1 + 1):                                         # petit toit du fronton vers l'arrière
        v.pose(10, 13, z, "deepslate_tile_slab"); v.pose(9, 12, z, ARD + "[facing=east]"); v.pose(11, 12, z, ARD + "[facing=west]")
    cheminee(v, 4, 5, 10, 16, G, 1, 2); cheminee(v, 16, 5, 10, 16, G, 1, 2)
    # portes et fenêtres : grandes au rez-de-chaussée, à l'étage au-dessus
    v.boite(9, 1, Z1 + 1, 11, 3, Z1 + 1, G); v.porte_double(11, 1, Z1 + 1, "d:porte_douane", "south"); v.pose(9, 1, Z1 + 1, G)
    v.boite(8, 0, Z1 + 2, 12, 0, Z1 + 2, "smooth_stone"); v.boite(8, -2, Z1 + 2, 12, -1, Z1 + 2, G); v.boite(8, 0, Z1 + 3, 12, 0, Z1 + 3, "stone_brick_stairs[facing=north]")
    v.porte(X0, 1, 8, "d:porte_douane", "west")
    for x in (3, 15):
        fenetre(v, x, 2, Z1, "south", 2, 2, None, "iron_bars" if x == 15 else "glass_pane", "stone_brick_slab[type=top]", G); fenetre(v, x, 7, Z1, "south", 2, 2, None, "glass_pane", "stone_brick_slab[type=top]", G)
    fenetre(v, 9, 7, Z1 + 1, "south", 3, 2, None); v.boite(9, 6, Z1, 11, 8, Z1, AIR)
    for x in (5, 11, 17):
        fenetre(v, x, 2, Z0, "north", 2, 2, None, "iron_bars" if x > 12 else "glass_pane", None, G); fenetre(v, x, 7, Z0, "north", 2, 2, None, "glass_pane", None, G)
    for z in (5, 11):
        fenetre(v, X1, 7, z, "east", 2, 2, None, "glass_pane", None, G); fenetre(v, X1, 2, z, "east", 2, 2, None, "iron_bars", None, G); fenetre(v, X0, 7, z, "west", 2, 2, None, "glass_pane", None, G)
    # cloisons du bas : hall au milieu, bureaux à l'ouest, fouille et cellule à l'est, réserve au nord-est
    C = "white_concrete"
    v.boite(7, 1, Z0 + 1, 7, 4, Z1 - 1, C); v.boite(13, 1, Z0 + 1, 13, 4, Z1 - 1, C); v.boite(X0 + 1, 1, 9, 6, 4, 9, C); v.boite(14, 1, 7, X1 - 1, 4, 7, C)
    v.boite(8, 0, 3, 12, 0, 14, "d:carreaux_terre_cuite"); v.boite(14, 0, 8, X1 - 1, 0, 13, "smooth_stone"); v.boite(14, 0, 3, X1 - 1, 0, 6, "d:beton_piste")
    v.boite(17, 1, 8, 17, 3, 13, "d:barreaux"); v.boite(17, 4, 8, 17, 4, 13, C); v.porte(17, 1, 10, "d:cellule_door", "west")
    Q = "d:porte_motel"
    v.porte(7, 1, 11, Q, "east"); v.porte(7, 1, 7, Q, "east", ouverte=True); v.porte(13, 1, 11, "d:porte_douane", "west", ouverte=True); v.porte(15, 1, 7, "d:porte_douane", "south")
    # escalier au fond du hall, étage
    v.volee(12, 1, 7, "north", 4, "oak_stairs", 1, C) ; v.boite(12, 5, 4, 12, 5, 7, AIR); v.pose(12, 4, 4, "oak_stairs[facing=north]"); v.boite(12, 6, 3, 12, 8, 7, AIR); v.pose(12, 5, 3, "oak_planks")
    R = Repere(v, 0, 0, 0); R.rambarde({(11, 6, z): "e" for z in (4, 5, 6, 7)}); R.rambarde({(12, 6, 8): "n"})
    v.boite(7, 6, Z0 + 1, 7, 8, Z1 - 1, C); v.boite(13, 6, Z0 + 1, 13, 8, Z1 - 1, C); v.boite(8, 6, 9, 12, 8, 9, C); v.boite(14, 6, 8, X1 - 1, 8, 8, C); v.boite(X0 + 1, 6, 8, 6, 8, 8, C)
    v.boite(X0 + 1, 9, Z0 + 1, X1 - 1, 9, Z1 - 1, "white_concrete")
    v.boite(14, 5, 3, X1 - 1, 5, 7, "smooth_quartz")
    v.porte(7, 6, 5, Q, "east"); v.porte(13, 6, 3, Q, "west", ouverte=True); v.porte(9, 6, 9, Q, "north"); v.porte(7, 6, 11, Q, "east", ouverte=True); v.porte(13, 6, 11, Q, "west")
    # ---- hall : guichet, file d'attente, bancs
    for x in (8, 9, 10):
        M(x, 1, 8, "comptoir_accueil", "south")
    M(9, 1, 6, "chaise_bureau", "south"); K(8, 1, 4, "t1_classeur_metal", "east"); K(8, 1, 5, "t1_classeur_metal", "east"); M(9, 1, 3, "photocopieur", "south"); M(8, 1, 12, "siege_gare", "east"); M(12, 1, 12, "siege_gare", "west"); M(12, 2, 9, "tableau_liege", "west")
    M(10, 1, 11, "papiers_au_sol", "south"); K(12, 1, 13, "t1_valise_ouverte", "west"); v.pose(10, 4, 11, "d:lampe_suspendue[taille=moyen]"); v.pose(10, 4, 5, "d:lampe_suspendue[taille=petit]")
    # bureau du receveur, archives
    M(3, 1, 12, "bureau_travail", "north"); M(3, 1, 11, "chaise_bureau", "south"); M(2, 1, 10, "bibliotheque", "south"); K(6, 1, 13, "t2_commode", "north"); M(5, 1, 10, "plante_morte", "south"); v.pose(4, 4, 11, "d:lampe_suspendue[taille=petit]")
    M(2, 1, 3, "etagere_archives", "south"); M(4, 1, 3, "etagere_archives_vide", "south"); M(3, 1, 6, "etagere_archives_tombee", "east"); K(6, 1, 3, "t2_cartons", "west"); K(6, 1, 5, "t2_sacoche", "west"); M(5, 1, 7, "cartons_eventres", "west"); v.pose(4, 4, 6, "d:lampe_urgence")
    # fouille des bagages, cellule
    M(15, 1, 12, "table_metal", "north"); M(16, 1, 12, "table_metal", "north"); K(14, 1, 9, "t2_valises_anciennes", "east"); K(14, 1, 13, "t1_valise_ouverte", "north"); v.pose(15, 4, 10, "d:lampe_urgence")
    M(18, 1, 13, "toilettes_sales", "north"); M(18, 1, 8, "lit_camp_militaire", "west")
    # réserve des saisies
    K(14, 1, 3, "t3_cage_scelles", "south"); K(15, 1, 3, "t3_caisse_douane", "south"); K(16, 1, 3, "t3_caisse_douane", "south"); K(18, 1, 3, "t3_armoire_fusils", "west"); K(18, 1, 5, "t3_caisse_cartouches", "west"); K(17, 1, 6, "t3_sac_saisie", "north"); v.pose(16, 4, 5, "d:lampe_urgence")
    # étage : bureaux, salle de pause, chambre de garde
    M(3, 6, 12, "bureau_travail", "north"); M(4, 6, 11, "chaise_bureau_renversee", "north"); K(2, 6, 9, "t1_classeur_metal", "south"); M(5, 6, 13, "plante_pot", "north"); v.pose(4, 8, 11, "d:lampe_suspendue[taille=petit]")
    M(10, 6, 13, "table_basse", "north"); M(12, 6, 13, "fauteuil_use", "west"); K(8, 6, 13, "t1_distributeur_snacks", "east"); K(12, 6, 10, "t1_mini_frigo", "west")
    R.couchette(16, 6, 13, "west") if v.libre(16, 6, 13) else None; K(14, 6, 13, "t1_vestiaire", "north"); K(18, 6, 9, "t3_casier_police", "south"); K(14, 6, 9, "t3_gilet_caisse", "east"); v.pose(16, 8, 11, "d:lampe_suspendue[taille=petit]")
    M(14, 6, 7, "douche", "north"); M(16, 6, 3, "toilettes", "south"); M(18, 6, 4, "lavabo_colonne", "west"); K(18, 6, 6, "t2_trousse_secours", "west")
    M(3, 6, 3, "lit_simple", "east"); K(2, 6, 7, "t2_armoire", "east"); K(5, 6, 7, "t1_tiroir_tombe", "north")
    # meubles à fouiller : réserve des saisies et archives
    echanger(v, {"t3_cage_scelles": "t3_etagere_scelles", "t3_caisse_douane": (None, "t3_etagere_scelles_penchee"), "t3_caisse_cartouches": None, "t3_sac_saisie": None, "t1_valise_ouverte": None, "t1_tiroir_tombe": None, "t2_cartons": None,
                 "t1_vestiaire": "t3_casier_militaire_ouvert", "t1_classeur_metal": ("t2_classeur_ouvert", "t1_classeur_metal", None)})
    ranger(v, (14, 1, 3, 18, 6), ["t3_etagere_scelles_tombee"], milieu=True)
    fouiller(v, {"etagere_archives": "t3", "etagere_archives_tombee": "t3", "cartons_eventres": "t2", "bibliotheque": "t2", "bureau_travail": "t2|t3", "photocopieur": "t1", "comptoir_accueil": ("t2", 1), "lavabo_colonne": "soins2"})
    v.entree(10, Z1 + 3, "south"); v.entree(0, 8, "west", principale=False)
    abimer(v, o, (16, 5, 3), (19, 1, 11, "east", 3, 3), "north")


@batiment("bar_port", "maritime", (15, 17, 18), niveau=1, zones=("port", "tcherno", "gaz"), cave=5, variantes=3, note="bar du port : devanture en bois, comptoir, billard renversé, arrière-salle, cave à bières, logement du patron à l'étage, terrasse")
def bar_port(v, alea, o):
    M, K = v.meuble, v.conteneur
    dev = ("d:bardage_rouge", "mangrove_planks", "acacia_planks")[int(alea.integers(0, 3))]
    MUR, G, TOIT = "red_terracotta", "stone_bricks", "d:tuile_grise_escalier"
    X0, X1, Z0, Z1 = 1, 13, 1, 12
    gros_oeuvre(v, X0, Z0, X1, Z1, 8, MUR, G, 1, None, cave=5, sol="d:parquet_sombre")
    v.boite(X0 + 1, 4, Z0 + 1, X1 - 1, 4, Z1 - 1, "oak_planks")
    v.toit_pentes(X0, Z0, X1, Z1, 9, TOIT, "x", MUR, 1)
    v.boite(X0 + 1, 9, Z0 + 1, X1 - 1, 9, Z1 - 1, "white_concrete")
    combles(v, X0, 10, Z0, X1, 16, Z1)
    # devanture en bois : panneaux, grandes vitres, porte au milieu, enseigne sans nom, store
    v.boite(X0, 0, Z1, X1, 4, Z1, dev)
    v.boite(3, 2, Z1, 5, 3, Z1, "glass_pane"); v.boite(9, 2, Z1, 11, 3, Z1, "glass_pane")
    v.boite(X0, 4, Z1 + 1, X1, 4, Z1 + 1, "dark_oak_slab[type=top]")
    v.porte(7, 1, Z1, "birch_door", "south", ouverte=True)
    for x in (3, 7, 11):
        fenetre(v, x, 6, Z1, "south", 1 if x == 7 else 2, 2, None, "glass_pane", "dark_oak_slab[type=top]")
    for x in (4, 10):
        fenetre(v, x, 6, Z0, "north", 2, 2, None)
    fenetre(v, 4, 2, Z0, "north", 2, 1, None); v.porte(9, 1, Z0, "d:porte_atelier", "north")
    for z in (4, 8):
        fenetre(v, X1, 6, z + 1, "east", 2, 2, None)
    cheminee(v, X1 - 1, 6, 9, 15, "bricks", 1, 2)
    # plan : salle devant, comptoir au fond, arrière-salle (cuisine) et escalier au nord
    v.boite(X0 + 1, 1, 5, X1 - 1, 3, 5, "white_concrete"); v.porte(3, 1, 5, "d:porte_motel", "south", ouverte=True)
    v.boite(8, 1, Z0 + 1, 8, 3, 4, "white_concrete"); v.porte(8, 1, 4, "d:porte_motel", "west")
    v.boite(X0 + 1, 0, Z0 + 1, 7, 0, 4, "smooth_quartz")
    for x in range(5, 12):                                                  # comptoir en L
        v.pose(x, 1, 8, "dark_oak_planks") if x < 11 else None
    v.boite(5, 2, 8, 10, 2, 8, AIR)
    for x in (5, 7, 9):
        M(x, 1, 9, "tabouret_bar", "north")
    K(5, 1, 6, "t1_caisses_biere", "south"); K(6, 1, 6, "t2_casier_vin", "south"); K(8, 1, 6, "t1_frigo_boissons", "south"); K(10, 1, 6, "t2_caisse_bouteilles", "south"); M(11, 1, 6, "comptoir_caisse", "west"); M(7, 2, 6, "horloge_murale", "south") if v.libre(7, 2, 6) else None
    M(3, 1, 10, "table_bistrot", "south"); M(2, 1, 10, "chaise_bistrot", "east"); M(3, 1, 11, "chaise_bistrot", "north")
    M(11, 1, 10, "table_renversee", "south"); M(10, 1, 11, "chaise_bois_renversee", "south"); M(12, 1, 8, "poele_a_bois_arctique", "west"); K(2, 1, 7, "t1_distributeur_snacks", "east"); v.pose(9, 1, 10, "d:jonchee[taille=moyen]")
    v.pose(4, 3, 9, "d:lampe_suspendue[taille=petit]"); v.pose(9, 3, 9, "d:lampe_suspendue[taille=petit]")
    # cuisine, arrière-porte, escalier
    M(2, 1, 2, "cuisine_evier", "south"); K(3, 1, 2, "t1_cuisiniere", "south"); M(4, 1, 2, "cuisine_meuble_bas", "south") ; M(5, 1, 2, "cuisine_meuble_casse", "south"); K(7, 1, 2, "t2_frigo", "west"); K(2, 1, 4, "nourriture2_loot_nourriture_4", "east"); v.pose(4, 3, 3, "d:lampe_urgence")
    # cave : une volée droite sous l'escalier de l'étage
    v.vide(X0 + 1, -4, Z0 + 1, X1 - 1, -1, 7); v.boite(X0 + 1, -5, Z0 + 1, X1 - 1, -5, 7, "cobblestone"); v.murs(X0, -5, Z0, X1, -1, 8, "stone_bricks")
    v.volee(12, 1, 4, "north", 3, "oak_stairs", 1, "oak_planks"); v.boite(10, 4, 2, 12, 4, 4, AIR); v.boite(10, 5, 2, 12, 7, 4, AIR)
    # palier tournant vers l'ouest : trois marches puis une
    v.boite(12, 1, 2, 12, 3, 2, "oak_planks"); v.pose(11, 4, 2, "oak_stairs[facing=west]"); v.pose(11, 3, 2, "oak_planks")
    v.boite(10, 4, 2, 10, 4, 4, "oak_planks"); v.pose(11, 4, 3, AIR); v.pose(11, 4, 4, AIR)
    # descente de cave au milieu de la cuisine
    for i in range(5):
        v.pose(6 - i, -i, 4, "stone_brick_stairs[facing=east]") if i else None
    v.boite(3, 0, 4, 6, 0, 4, AIR); v.pose(6, 0, 4, "stone_brick_stairs[facing=east]")
    for i in range(1, 5):
        v.pose(6 - i, -i, 4, "stone_brick_stairs[facing=east]"); v.boite(6 - i, -i + 1, 4, 6 - i, 0, 4, AIR)
        for y in range(-4, -i):
            v.pose(6 - i, y, 4, "stone_bricks")
    v.boite(3, 1, 4, 6, 1, 4, AIR)
    K(11, -4, 2, "t1_caisses_biere", "west"); K(11, -4, 3, "t2_tonneau", "west"); K(11, -4, 5, "t2_tonneau", "west"); K(8, -4, 2, "t2_casier_vin", "south"); K(9, -4, 7, "t2_etagere_conserves", "north"); K(6, -4, 7, "t3_caisse_pieges", "north"); v.pose(8, -1, 5, "d:lampe_urgence"); v.pose(3, -1, 6, "d:lampe_urgence")
    # étage : séjour, chambre, salle de bain
    v.boite(X0 + 1, 5, 5, X1 - 1, 7, 5, "white_concrete"); v.boite(7, 5, 6, 7, 7, Z1 - 1, "white_concrete"); v.boite(6, 5, 2, 6, 7, 4, "white_concrete"); v.boite(X0 + 1, 4, 2, 5, 4, 4, "smooth_quartz")
    v.porte(9, 5, 5, "d:porte_motel", "north", ouverte=True); v.porte(7, 5, 7, "d:porte_motel", "east"); v.porte(6, 5, 3, "d:porte_motel", "east")
    R = Repere(v, 0, 0, 0); R.rambarde({(10, 5, 3): "e", (10, 5, 4): "e"})
    M(9, 5, 11, "canape_use", "north"); M(9, 5, 9, "table_basse", "north"); K(12, 5, 6, "t1_meuble_tv", "west"); K(12, 5, 10, "t2_buffet", "west"); v.pose(10, 7, 8, "d:lampe_suspendue[taille=petit]")
    M(3, 5, 9, "lit_defait", "east"); M(2, 5, 10, "table_chevet", "east"); K(2, 5, 6, "t2_armoire", "south"); K(5, 5, 11, "t2_commode", "north"); K(6, 5, 9, "t1_valise_ouverte", "west")
    M(3, 5, 2, "baignoire", "south"); M(5, 5, 2, "lavabo_colonne", "south"); M(2, 5, 4, "toilettes", "east"); K(5, 5, 4, "t1_panier_linge", "north")
    # terrasse : tonneaux et bancs
    v.boite(X0, 0, Z1 + 1, X1, 0, Z1 + 4, "cobblestone")
    v.boite(X0, -2, Z1 + 1, X1, -1, Z1 + 4, G)
    M(3, 1, Z1 + 3, "table_bistrot", "south"); M(2, 1, Z1 + 3, "chaise_bistrot", "east"); M(4, 1, Z1 + 3, "chaise_bistrot", "west"); M(11, 1, Z1 + 3, "parasol", "south"); M(12, 1, Z1 + 3, "chaise_bistrot", "west"); K(1, 1, Z1 + 1, "t1_poubelle_metal", "south"); M(13, 1, Z1 + 1, "jardiniere", "south")
    # meubles à fouiller : la cave aux conserves
    echanger(v, {"t2_etagere_conserves": "nourriture2_etagere_conserves_penchee", "t1_caisses_biere": ("t1_caisses_biere", None), "t1_panier_linge": None, "t1_valise_ouverte": None, "nourriture2_loot_nourriture_4": None, "t1_poubelle_metal": None,
                 "t2_tonneau": ("t2_tonneau", None), "t2_casier_vin": ("t2_casier_vin", "t2_casier_vin"), "t2_commode": None})
    ranger(v, (6, -4, 2, 11, 7), ["nourriture3_etagere_conserves"]); ranger(v, (6, -4, 2, 11, 7), ["nourriture1_etagere_conserves_tombee"], milieu=True)
    fouiller(v, {"cuisine_meuble_bas": "nourriture2", "cuisine_evier": "t1", "cuisine_meuble_casse": "nourriture1", "table_chevet": "t2"})
    eclairer(v, (2, -4, 2, 12, 7, 11), "d:lampe_urgence", 6, 5)
    v.entree(7, Z1 + 4, "south"); v.entree(9, 0, "north", principale=False)
    abimer(v, o, (4, 5, 2.5), (1, 1, 9, "west", 3, 3), "west")
