"""Bâtiments propres à Belcourt : départ du téléphérique, pylône, cabine bloquée en ligne, gare d'en haut, sanatorium."""
import sys

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from _maisons import *  # noqa: E402,F401,F403
from _maisons import maison, REGLAGES, THEMES, avec, B, VEC, etat, enneiger, signature  # noqa: E402

ZL = ("belcourt",)
_F = {"n": "north", "e": "east", "s": "south", "o": "west"}


def garnir(v, l):
    """« x y z côté nom ; … » : meuble de décor, ou conteneur de butin si le nom commence par son niveau (t1_, soins2_…)."""
    for q in l.replace("\n", " ").split(";"):
        q = q.split()
        if q:
            x, y, z = map(int, q[:3])
            f = v.conteneur if q[4][:2] in ("t1", "t2", "t3", "t4", "t5", "t6") or q[4].startswith(("soins", "nourriture", "munitions")) else v.meuble
            f(x, y, z, q[4], _F[q[3]])


def neige_soufflee(v, y, x0, z0, x1, z1, force, fond=1):
    """Neige entrée par le vent sur un sol couvert : épaisse au bord (nord), de plus en plus rare vers le fond ; ni sur un meuble, ni sous une porte."""
    import numpy as np
    from scipy import ndimage as nd
    b = nd.gaussian_filter(v.alea.normal(size=(z1 - z0 + 21, x1 - x0 + 21)), 1.8)[10:-10, 10:-10]
    b = b / b.std()
    for z in range(z0, z1 + 1):
        for x in range(x0, x1 + 1):
            n = int(round(force * (1 - (z - z0) / max(1, z1 - z0) * fond) + 1.1 * b[z - z0, x - x0]))
            if n > 0 and v.libre(x, y, z) and v.lire(x, y - 1, z) > 1 and B.DEFS[v.nom_de(x, y - 1, z).split("[")[0]]["plein"]:
                v.pose(x, y, z, "d:couche_neige[niveau=%d]" % min(4, n))


def barriere(v, y, *lignes, trous=()):
    """Barrières de file d'attente : (x0, z0, x1, z1) droites ; trous : cases renversées."""
    for x0, z0, x1, z1 in lignes:
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                if (x, z) not in trous and v.libre(x, y, z):
                    v.pose(x, y, z, "d:barriere_file_attente")
THEMES["skis"] = (("t2_etagere_vetements", "t2_etagere_garage"), ("t2_etagere_vetements_penchee",), ("t1_etagere_vetements_tombee",), ("t2_cartons_eventres",))
THEMES["soins"] = (("soins3_etagere_medicale", "soins4_etagere_medicale", "soins3_armoire_pharmacie"), ("soins3_etagere_medicale_penchee",), ("soins3_etagere_medicale_tombee",), ("soins2_cartons_medicaux_eventres", "soins3_cartons_medicaux_eventres"))
THEMES["archives_soins"] = (("t3_etagere_archives", "t3_classeur_metal", "t3_classeur_ouvert"), ("t3_etagere_archives_penchee",), ("t3_etagere_archives_tombee", "t3_classeur_tombe"), ("t3_cartons_eventres", "t3_cartons_archives"))
REGLAGES.update({
    "telepherique": (26, [((2, 5, 25, 17, 1), "atelier", dict(debout=2, penche=1, tombe=1, cartons=1)), ((2, 27, 8, 31, 6), "soins", dict(debout=1, penche=1, tombe=0, cartons=1))]),
    "telepherique_pylone": (1, []), "telepherique_cabine": (3, []), "telepherique_haut": (6, []),
})
CABINE, BANDE = "white_concrete", "red_concrete"
CABLE = "d:cable_pente[facing=south,pente=plate,suspente=false]"                # câble lisse, au ras du bas de la case


def cabine(v, x0, y0, z0, alea, ouverte=True, butin=()):
    """Cabine de téléphérique de 6 x 9, 5 de haut : caisse blanche à bande rouge, vitres tout autour, portes au sud, bras vers le câble. (x0, y0, z0) : coin bas nord-ouest, plancher en y0."""
    x1, z1 = x0 + 5, z0 + 8
    v.boite(x0, y0, z0, x1, y0, z1, "d:tole_larmee"); v.boite(x0 + 1, y0 + 1, z0 + 1, x1 - 1, y0 + 3, z1 - 1, "air")
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if x in (x0, x1) or z in (z0, z1):
                angle = x in (x0, x1) and z in (z0, z1)
                v.pose(x, y0 + 1, z, BANDE if not angle else CABINE)
                for y in (y0 + 2, y0 + 3):
                    v.pose(x, y, z, CABINE if angle else "glass_pane")
            v.pose(x, y0 + 4, z, CABINE)
    if ouverte:
        v.vide(x0 + 2, y0 + 1, z1, x0 + 3, y0 + 2, z1)
    for z in (z0 + 2, z0 + 5):
        v.pose(x0 + 1, y0 + 1, z, "d:siege_gare[facing=east]"); v.pose(x1 - 1, y0 + 1, z, "d:siege_gare[facing=west]")
    xc, zc = x0 + 2, z0 + 4
    v.boite(xc, y0 + 5, zc, xc, y0 + 7, zc, "polished_andesite"); v.boite(xc, y0 + 8, zc - 2, xc, y0 + 8, zc + 2, "d:tole_larmee")
    for x, z, n, f in butin:
        v.conteneur(x0 + x, y0 + 1, z0 + z, n, f)
    return xc, y0 + 9


@maison("telepherique", "public", (28, 24, 37), niveau=3, zones=ZL, cave=4, unique=True,
        note="départ du téléphérique : hall et guichets, salle de la grande roue et des moteurs, quai couvert ouvert sur la montagne avec une cabine à quai, poste de secours, salle de commande")
def telepherique(v, alea, o):
    beton, bois = "d:beton_banche", "d:bardage_gris"
    p = Pal(beton, beton, None, TOLE, None, "d:porte_atelier", bois="spruce", cloison="white_concrete", plancher="smooth_stone", chainage=False)
    h = Pal(bois, bois, None, TOLE, None, "d:porte_atelier", bois="spruce", cloison="spruce_planks", plancher="smooth_stone", chainage=False)
    # ---- salle des machines (nord) et hall (sud)
    machines = Etage(v, 1, 3, 0, [
        "####hh######hh######hh####",
        "#..22.................22.#",
        "#........................#",
        "#........................#",
        "#........................#",
        "h........................h",
        "h........................h",
        "#........................#",
        "#........................#",
        "#........................#",
        "#........................#",
        "#.....................11.#",
        "#........................#",
        "#.44.PP...........PP..33.#",
        "#........................#",
        "##########D###############"], p, h=5, double=False, m=meubles(_2=("moteur_diesel", "south"), _4=("armoire_electrique_ouverte", "north"), _3=("armoire_electrique", "north"), P=("pupitre_commande_eteint", "north"), _1=("touret_cable", "west")),
        pieces=[("machines", 1, 1, 24, 14, "smooth_stone")])
    hall = Etage(v, 1, 18, 0, [
        "##########D###############",
        "#K.a.K..|................#",
        "#..ii...|............^^..#",
        "#..s....|............^^..#",
        "#.......D............^^..#",
        "#000.000|............^^..#",
        "#....................^^..#",
        "#........................#",
        "#..qqqq.......qqqq.......#",
        "#........................#",
        "#X.......................#",
        "#V.tt..cc...........q..p.#",
        "##WWWW##WWW#EE#WWW##WWWW##"], p, h=5, double=False, m=meubles(_0=("comptoir_accueil", "south"), K=("l:t2_classeur_metal", "south"), a=("l:t3_caisse_securite_civile", "south"), i=("l:t2_bureau_travail", "south"), s=("chaise_bureau", "north"),
        q="b:d:siege_gare[facing=south]", X=("l:t1_distributeur_snacks", "east"), V=("l:t1_vestiaire", "east"), t=("table_cuisine", "south"), c="chaise_bois"),
        pieces=[("guichets", 1, 1, 7, 4, "d:linoleum_gris"), ("hall", 9, 1, 24, 11, "d:parquet_sombre"), ("hall", 1, 6, 8, 11, "d:parquet_sombre")])
    # ---- quai à l'étage : plancher de béton, ouvert au nord, parois de bois
    v.boite(1, 5, 3, 26, 5, 17, "d:beton_banche"); v.vide(2, 6, 0, 25, 14, 23)
    for z in range(3, 31):
        for x in (1, 26):
            v.boite(x, 5, z, x, 9 + (33 - z) // 4, z, bois)
            if z % 5 in (0, 1) and z < 26:
                v.boite(x, 8, z, x, 9, z, "glass_pane")
    haut = Etage(v, 1, 18, 5, [
        "#........................#",
        "#........................#",
        "#........1..........rvvr.#",
        "#...................rvvr.#",
        "#...................rvvr.#",
        "#...................rvvr.#",
        "#...................rvvr.#",
        "#||||D|||wwwwwwD||||||||D#",
        "#.......|.......|........#",
        "#ll..M..D.PP.PP.|8..zZ...#",
        "#ll.....|.s...s.|......j.#",
        "#ll.H.I.|K.....T|..tt....#",
        "##WWWW##WWWWWWWWW##WWWW###"], h, base=-1, h=4, double=False, m=meubles(l=("lit_hopital", "north"), H=("l:soins3_armoire_pharmacie", "north"), I=("l:t3_sac_secours", "north"), M=("l:t3_brancard", "south"), P=("pupitre_commande_eteint", "south"), s=("chaise_bureau", "north"),
        K=("l:t2_classeur_ouvert", "north"), T=("l:t4_poste_radio", "west"), _8=("l:t3_malle_balisage", "south"), z="chaise_bois", Z=("chaise_bois_renversee", "south"), j=("l:t3_sac_secours", "west"), t=("table_cuisine", "south"), _1="d:skis_croises"),
        pieces=[("quai", 1, 0, 24, 6, "smooth_stone"), ("secours", 1, 8, 7, 11, "d:linoleum_vert"), ("commande", 9, 8, 15, 11, "d:linoleum_gris"), ("pisteurs", 17, 8, 24, 11, "spruce_planks")])
    v.boite(1, 9, 25, 26, 9, 30, "spruce_planks"); v.boite(2, 10, 25, 25, 11, 29, "spruce_planks")
    # ---- grand toit d'une seule pente, qui monte vers la montagne
    for z in range(1, 34):
        k = 34 - z
        for x in range(0, 28):
            v.pose(x, 10 + k // 4, z, sl("d:tole_grise_dalle", "top" if k % 4 > 1 else "bottom"))
            if 1 < x < 26 and z > 2:
                for y in range(6, 10 + k // 4):
                    if v.lire(x, y, z) == 0:
                        v.pose(x, y, z, "air")
        for x in (1, 26):
            for y in range(6, 10 + k // 4):
                if 2 < z < 31 and v.libre(x, y, z):
                    v.pose(x, y, z, bois)
    for x in range(1, 27):
        for y in range(9, 12):
            if v.libre(x, y, 30) and y < 10 + 4 // 4:
                v.pose(x, y, 30, bois)
    for x in (1, 9, 18, 26):                                             # portiques de bois lamellé
        v.boite(x, 6, 3, x, 16, 3, "stripped_spruce_log[axis=y]")
        for z in range(3, 31):
            y = 9 + (34 - z) // 4
            if v.libre(x, y, z) or x in (1, 26):
                v.pose(x, y, z, "stripped_spruce_log[axis=z]")
    # ---- grande roue couchée au plafond de la salle des machines, câbles qui montent
    cx, cz = 13, 10
    for x in range(cx - 5, cx + 6):
        for z in range(cz - 5, cz + 6):
            r = ((x - cx) ** 2 + (z - cz) ** 2) ** .5
            if 3.7 < r <= 5.1 or (r <= 3.7 and (x == cx or z == cz)):
                v.pose(x, 4, z, "d:tole_larmee_dalle[type=bottom]")
    v.boite(cx, 1, cz, cx, 4, cz, "polished_deepslate"); v.boite(cx - 1, 1, cz - 1, cx + 1, 1, cz + 1, "polished_andesite")
    for x in (7, 19):                                                    # câbles porteurs, du sabot de béton vers la montagne
        v.boite(x, 14, 0, x, 14, 13, CABLE); v.boite(x, 6, 14, x, 13, 14, "polished_andesite"); v.pose(x, 14, 14, "d:tole_larmee")
    # ---- cabine à quai, butoirs, garde-corps
    cabine(v, 5, 5, 2, alea, True, [(1, 1, "t3_sac_secours", "east"), (4, 6, "t2_sac_randonnee", "west")])
    v.vide(5, 6, 0, 10, 13, 1)
    v.boite(10, 6, 11, 10, 9, 11, "ladder[facing=south]")                # on peut monter sur la cabine
    for x in (12, 13, 14, 15, 23, 24):
        v.pose(x, 6, 3, "d:garde_corps")
    for x in range(2, 5):
        v.pose(x, 6, 3, "d:garde_corps")
    v.conteneur(23, 6, 15, "t2_materiel_camping", "west"); v.conteneur(3, 6, 16, "t2_valises_anciennes", "east"); v.conteneur(14, 6, 16, "t1_sac_a_main", "south"); v.conteneur(24, 6, 8, "t3_extincteurs", "west")
    v.boite(11, 0, 31, 16, 0, 35, "stone_bricks"); v.boite(12, 0, 36, 15, 0, 36, "stone_brick_slab[type=bottom]")
    v.boite(9, 5, 31, 18, 5, 33, "spruce_slab[type=top]")
    for x in (9, 18):
        v.boite(x, 1, 33, x, 4, 33, "stripped_spruce_log[axis=y]")
    v.entree(13, 31, "south", 1)
    v.vide(26, 1, 6, 26, 2, 6); v.porte(26, 1, 6, "d:porte_atelier", "east"); v.entree(27, 6, "east", 1, False)
    hall.volees("smooth_stone")
    for e in (machines, hall, haut):
        e.meubler()
    lampes(v, [(5, 4, 9), (21, 4, 9), (13, 4, 15), (13, 4, 24), (20, 4, 26), (5, 4, 21), (5, 8, 28), (13, 8, 28), (21, 8, 28)])
    # ---- salle des machines : établi, treuil de secours, bobines
    garnir(v, """8 1 4 s t3_etabli_outils ; 11 1 4 s t2_servante ; 18 1 4 s t2_etagere_garage ; 21 1 7 o pompe_hydraulique ; 21 1 8 o pompe_hydraulique ; 5 1 13 e treuil_cable ; 20 1 14 n t4_bobine_cable ;
        24 1 9 o t2_caisse_outils ; 16 1 5 e fut_renverse ; 3 1 7 e t1_fut_brule ; 9 1 16 n t1_jerricans ; 17 1 13 s cables_au_sol ; 8 1 7 s cables_au_sol""")
    # ---- hall : file des guichets, location de skis derrière son comptoir, salle d'attente quittée en hâte
    v.boite(12, 0, 19, 20, 0, 22, "spruce_planks")
    garnir(v, """13 1 21 s comptoir_accueil ; 14 1 21 s comptoir_accueil ; 15 1 21 s t1_comptoir_accueil ; 17 1 21 s comptoir_accueil ; 13 1 19 s t2_etagere_vetements ; 15 1 19 s t1_range_chaussures ;
        17 1 19 s t2_etagere_vetements ; 19 1 19 s skis_croises ; 20 1 19 s skis_croises ; 20 1 21 o t1_etagere_vetements_tombee ; 17 1 23 s t1_tas_vetements ; 12 1 23 s chaise_bois_renversee ;
        2 1 26 e t1_frigo_boissons ; 9 1 26 s t1_valise_ouverte ; 13 1 26 s t2_valises_anciennes ; 5 1 28 n t1_sac_a_main ; 19 1 26 e t1_poussette ; 25 1 25 o cabine_telephone ; 21 1 28 o t1_poubelle_ville ;
        25 1 22 o t1_presentoir_journaux ; 25 1 20 o t2_sac_sport ; 11 1 28 n plante_renversee ; 14 1 28 s gaine_tombee ; 16 1 24 s papiers_au_sol ; 6 1 25 s papiers_au_sol""")
    barriere(v, 1, (5, 24, 5, 25), (9, 23, 9, 25), (10, 25, 12, 25), trous=((9, 24),))
    for x, y, z, n, f in ((14, 3, 19, "panneau_departs", "south"), (17, 3, 19, "horloge_gare", "south"), (2, 2, 24, "tableau_liege", "east"), (10, 2, 20, "tableau_liege", "east")):
        if v.libre(x, y, z):
            v.pose(x, y, z, "d:%s[facing=%s]" % (n, f))
    # ---- quai : files en chicane jusqu'à la cabine, bagages abandonnés, ravitaillement du refuge, motoneige des pisteurs ; toit crevé sous le poids de la neige, tas de neige dessous
    import _degats as D
    D.trou_toit(v, 19, 8, rayon=2.6, poutres=True, dessus=None)
    for z in range(4, 13):
        for x in range(14, 25):
            r = ((x - 19.2) ** 2 + ((z - 8) * 1.1) ** 2) ** .5 + .5 * float(alea.random())
            if v.libre(x, 6, z) and r < 4.2:
                if r < 1.7 and v.libre(x, 7, z):
                    v.pose(x, 6, z, "snow_block")
                    v.pose(x, 7, z, "d:couche_neige[niveau=%d]" % max(1, int(6 - 3 * r)))
                else:
                    v.pose(x, 6, z, "d:couche_neige[niveau=%d]" % max(1, min(7, int(9 - 2 * r))))
    garnir(v, """12 6 6 e t1_palette_cartons ; 12 6 8 e t2_tonneau ; 13 6 9 n t2_caisse_bouteilles ; 14 6 5 o nourriture2_loot_nourriture_4 ; 12 6 21 o motoneige ; 14 6 21 o traineau ; 15 6 22 n t3_malle_balisage ;
        25 6 10 o siege_gare ; 25 6 11 o siege_gare ; 25 6 12 o siege_gare ; 25 6 13 o siege_gare ; 25 6 14 o t2_sac_sport ; 23 6 12 o t1_valise_ouverte ; 2 6 13 e skis_croises ; 2 6 15 e skis_croises ; 2 6 18 e skis_croises ;
        2 6 20 e t2_etagere_vetements ; 5 6 22 s t1_etagere_vetements_tombee ; 10 6 24 n t1_vestiaire ; 13 6 24 n t2_portant_vetements ; 6 6 13 s t1_sac_a_main ; 11 6 15 s t1_valise_ouverte ; 9 6 18 e t2_sac_sport ;
        16 6 12 s brancard_renverse ; 19 6 16 s soins2_cartons_medicaux_eventres ; 7 6 17 s papiers_au_sol ; 17 6 19 o chaise_bois_renversee ; 3 6 24 n touret_cable""")
    barriere(v, 6, (10, 12, 15, 12), (3, 14, 13, 14), (5, 16, 15, 16), trous=((12, 12), (8, 14), (13, 16)))
    for x, y, z, n, f in ((13, 8, 24, "panneau_departs", "north"), (18, 8, 24, "horloge_gare", "north"), (8, 7, 24, "tableau_liege", "north")):
        if v.libre(x, y, z):
            v.pose(x, y, z, "d:%s[facing=%s]" % (n, f))
    neige_soufflee(v, 6, 2, 3, 25, 9, 3.2)
    fondations(v)
    vieillir(v, vitres=3)


@maison("telepherique_pylone", "public", (17, 34, 9), niveau=3, zones=ZL, cave=9, note="pylône de téléphérique : tour en treillis d'acier, échelle intérieure, plate-forme d'entretien ; option haut : hauteur du câble")
def telepherique_pylone(v, alea, o):
    haut = int(o.get("haut", 22))
    acier, x0, x1, z0, z1 = "d:treillis_acier", 6, 10, 2, 6
    for y in range(-9, haut):
        for x, z in ((x0, z0), (x1, z0), (x0, z1), (x1, z1)):
            v.pose(x, y, z, acier if y > 0 else "d:beton_banche")
        if y > 0 and y % 5 == 0:
            for x in range(x0, x1 + 1):
                for z in range(z0, z1 + 1):
                    if x in (x0, x1) or z in (z0, z1):
                        v.pose(x, y, z, acier)
                    elif y % 10 == 0 and not (x == 8 and z == 3):
                        v.pose(x, y, z, "d:tole_larmee_dalle[type=bottom]")
    for x, z in ((x0 - 1, z0 - 1), (x1 + 1, z0 - 1), (x0 - 1, z1 + 1), (x1 + 1, z1 + 1)):
        v.boite(min(x, x0), 0, min(z, z0), max(x, x0) if x < x0 else x, 0, max(z, z0) if z < z0 else z, "d:beton_banche")
    # traverse, sabots des deux câbles, plate-forme et garde-corps
    v.boite(1, haut, 3, 15, haut, 5, "d:tole_larmee")
    for x in (2, 14):
        v.boite(x, haut + 1, 2, x, haut + 1, 6, "polished_deepslate"); v.boite(x, haut + 2, 0, x, haut + 2, 8, CABLE)
    for x in range(x0 - 2, x1 + 3):
        for z in range(z0 - 1, z1 + 2):
            v.pose(x, haut, z, "d:tole_larmee")
            if x in (x0 - 2, x1 + 2) and z not in (3, 4, 5) or z in (z0 - 1, z1 + 1):
                v.pose(x, haut + 1, z, "d:garde_corps")
    for y in range(1, haut + 1):                                         # échelle au milieu, dos à un montant
        v.pose(8, y, 2, acier); v.pose(8, y, 3, "ladder[facing=south]")
    for x in (7, 8, 9):
        v.pose(x, 1, z1, "air")
    v.conteneur(9, haut + 1, 5, "t4_caisse_lampes" if alea.random() < .5 else "t3_sac_tactique", "west")
    v.boite(6, haut + 1, 6, 6, haut + 4, 6, "iron_bars"); v.pose(6, haut + 5, 6, "d:lampe_rouge_fixe") if "heraliz_decors:lampe_rouge_fixe" in B.DEFS else None
    v.entree(8, 7, "south", 1)
    v.notes["sol"] = "pilotis"


@maison("telepherique_cabine", "public", (8, 14, 11), niveau=4, zones=ZL, cave=0, unique=True, note="cabine bloquée en ligne à côté du pylône : on y descend par la trappe du toit ; petit butin de valeur")
def telepherique_cabine(v, alea, o):
    x, y = cabine(v, 1, 0, 1, alea, False, [(1, 1, "t4_sac_a_dos", "east"), (4, 7, "t3_sac_secours", "west"), (1, 7, "t4_caisse_fumigenes", "east")])
    v.boite(4, 5, 5, 4, 7, 5, "ladder[facing=east]")                     # le long du bras, pour remonter vers le pylône ; le câble est tendu par la ville
    v.pose(5, 4, 2, "air")                                               # trappe du toit et échelle
    v.boite(5, 1, 2, 5, 4, 2, "ladder[facing=west]")
    v.entree(5, 2, "south", 5)
    v.notes["sol"] = "pilotis"


@maison("telepherique_haut", "public", (26, 17, 20), niveau=4, zones=ZL, cave=27, unique=True, note="gare d'arrivée du téléphérique, en ruine : roue rouillée, salle panoramique crevée, abri des pisteurs, terrasse au-dessus du vide")
def telepherique_haut(v, alea, o):
    beton = "d:beton_banche"
    v.boite(1, -27, 2, 20, -1, 18, beton); v.boite(1, 0, 0, 20, 0, 19, beton)
    for z in range(20):                                                  # de l'air sous le toit seulement
        v.vide(1, 1, z, 20, 6 + (19 - z) // 6, z)
    v.boite(2, 0, 9, 19, 0, 17, "d:carreaux_terre_cuite")
    # façade nord ouverte sur le câble, salle au sud
    for x in (2, 19):
        v.boite(x, 1, 1, x, 8, 18, beton)
        for z in (11, 12, 14, 15):
            v.boite(x, 2, z, x, 4, z, "glass_pane")
    v.boite(2, 1, 18, 19, 8, 18, beton)
    for a, b in ((4, 7), (9, 12), (14, 17)):
        v.boite(a, 2, 18, b, 4, 18, "glass_pane")
    v.boite(3, 1, 9, 18, 7, 9, "d:bardage_gris"); v.vide(10, 1, 9, 11, 2, 9)
    for a, b in ((4, 7), (14, 17)):
        v.boite(a, 2, 9, b, 3, 9, "glass_pane")
    for z in range(0, 20):
        for x in range(1, 21):
            k = 19 - z
            v.pose(x, 7 + k // 6, z, "d:tole_grise_dalle[type=%s]" % ("top" if k % 6 > 2 else "bottom"))
    v.boite(3, 6, 10, 18, 6, 17, "spruce_planks")
    for x in (7, 13):
        v.boite(x, 1, 6, x, 10, 6, "polished_andesite")
    cx, cz = 10, 4
    for x in range(cx - 4, cx + 5):
        for z in range(cz - 4, cz + 5):
            r = ((x - cx) ** 2 + (z - cz) ** 2) ** .5
            if (2.7 < r <= 4.1 or r <= 2.7 and (x == cx or z == cz)) and v.dedans(x, 6, z) and v.libre(x, 6, z):
                v.pose(x, 6, z, "d:tole_larmee_dalle[type=top]")
    for x in (7, 13):                                                    # les câbles entrent sous le toit jusqu'à leur sabot
        for z in range(6):
            if v.libre(x, 8, z):
                v.pose(x, 8, z, CABLE)
    v.boite(cx, 1, cz, cx, 6, cz, "polished_deepslate")
    for x in range(3, 19):
        if x not in (cx, 9, 11):
            v.pose(x, 1, 0, "d:garde_corps")
    # abri des pisteurs : couchettes, poêle, radio ; bar renversé
    v.boite(8, 1, 10, 8, 5, 17, "spruce_planks"); v.vide(8, 1, 12, 8, 2, 12)
    v.meuble(3, 1, 11, "lit_superpose_bois", "south"); v.meuble(5, 1, 11, "lit_superpose_bois", "south"); v.pose(6, 1, 16, "campfire[lit=false]"); v.conteneur(3, 1, 16, "t4_poste_radio", "north"); v.conteneur(4, 1, 14, "nourriture3_caisse_nourriture", "south")
    v.meuble(11, 1, 14, "table_renversee", "south"); v.meuble(14, 1, 12, "table_cuisine", "south"); v.meuble(14, 1, 13, "chaise_bois", "north"); v.meuble(16, 1, 14, "chaise_bois_renversee", "south")
    v.conteneur(18, 1, 11, "t3_malle_balisage", "west"); v.conteneur(18, 1, 16, "t4_caisse_optiques" if "t4_caisse_optiques" in CONT else "t5_caisse_optiques", "west"); v.conteneur(12, 1, 17, "t2_sac_randonnee", "north"); v.conteneur(15, 1, 2, "t3_devidoir_lances", "south")
    for x in range(9, 19, 3):
        v.meuble(x, 1, 17, "tabouret_bar", "north") if v.libre(x, 1, 17) else None
    v.vide(19, 1, 13, 19, 2, 13); v.porte(19, 1, 13, "d:porte_atelier", "east"); v.entree(20, 13, "east", 1)
    for i in range(4):                                                   # perron vers la crête, trois blocs plus bas
        v.boite(21 + i, -9, 13, 21 + i, -i - 1, 14, "stone_bricks"); v.vide(21 + i, 1 - i, 13, 21 + i, 4, 14)
        v.boite(21 + i, -i, 13, 21 + i, -i, 14, "stone_brick_stairs[facing=west,half=bottom]")
        for z in (12, 15):
            v.boite(21 + i, -9, z, 21 + i, 1 - i, z, "stone_bricks" if i < 3 else "stone_brick_wall")
    lampes(v, [(5, 5, 13), (13, 5, 13)])
    v.notes["sol"] = "enterre"
    vieillir(v, vitres=6)
    import _degats as D
    D.trou_toit(v, 15, 13, rayon=3.0, poutres=False)


# ------------------------------------------------------------------------------------------------ sanatorium
REGLAGES["sanatorium"] = (0, [])                                         # butin réglé pièce par pièce (aides de _scenes.py)


@maison("sanatorium", "public", (70, 30, 34), niveau=4, zones=ZL, cave=8, unique=True,
        note="sanatorium abandonné : longue bâtisse blanche à galeries de cure, hall et grand escalier, réfectoire, soins, chambres, archives et morgue au sous-sol, pharmacie centrale (carte verte), aile ouest effondrée")
def sanatorium(v, alea, o):
    import _degats as D
    import _scenes as SC
    from _salles import porte_a_carte, salle
    BLANC, ENC, BAS, HAUT = "d:enduit_blanc", "smooth_stone", "d:beton_peint_vert", "white_concrete"
    X0, X1, Z0, Zc, Z1 = 2, 67, 7, 11, 19                                # murs ouest et est, mur nord, cloison du couloir, façade sud ; galeries jusqu'à z = 22
    BO, BE = (2, 7, 12, 17, 22, 26), (43, 47, 52, 57, 62, 67)             # murs entre les chambres de chaque aile
    NIV = (0, 5, 10)

    def mur(x0, z0, x1, z1, y, h=4):                                     # mur intérieur : bas vert, haut clair
        v.boite(x0, y + 1, z0, x1, y + 2, z1, BAS); v.boite(x0, y + 3, z0, x1, y + h, z1, HAUT)

    def porte(x, y, z, f, nom="d:porte_sanitaires", ouverte=False):
        v.porte(x, y + 1, z, nom, f, ouverte=ouverte)
    # ---- coque : trois niveaux, avant-corps central plus haut
    for y in NIV:
        v.boite(X0, y, Z0, X1, y, Z1, "smooth_stone"); v.vide(X0 + 1, y + 1, Z0 + 1, X1 - 1, y + 4, Z1 - 1)
        for z in (Z0, Z1):
            v.boite(X0, y + 1, z, X1, y + 4, z, BLANC)
        for x in (X0, X1):
            v.boite(x, y + 1, Z0, x, y + 4, Z1, BLANC)
        v.boite(X0, y, Z0, X1, y, Z0, ENC); v.boite(X0, y, Z1, X1, y, Z1, ENC)
        sol_c = "d:carrelage_damier" if y == 0 else "d:linoleum_gris"
        v.boite(X0 + 1, y, Z0 + 1, X1 - 1, y, Zc - 1, sol_c)
        mur(X0 + 1, Zc, X1 - 1, Zc, y)
        for x in range(5, 66, 4):                                        # fenêtres du couloir, au nord
            if not 28 <= x <= 41:
                v.boite(x, y + 2, Z0, x + 1, y + 3, Z0, "glass_pane")
        for x, zs in ((X0, (9, 14, 16)), (X1, (9, 14, 16))):
            for z in zs:
                v.boite(x, y + 2, z, x, y + 3, z, "glass_pane")
        for B_ in (BO, BE):
            for a, b in zip(B_, B_[1:]):
                mur(a, Zc + 1, a, Z1 - 1, y) if a not in (X0,) else None
                mur(b, Zc + 1, b, Z1 - 1, y) if b not in (X1,) else None
                v.boite(a + 1, y, Zc + 1, b - 1, y, Z1 - 1, "d:linoleum_vert" if y else "d:linoleum_gris")
        for x in (26, 43):                                               # portes battantes du couloir
            mur(x, Z0 + 1, x, Zc - 1, y)
            v.vide(x, y + 1, 9, x, y + 3, 9)
        # galerie de cure : dalle, poteaux, balustrade ; une porte vitrée par chambre
        v.boite(X0, y, Z1 + 1, X1, y, Z1 + 3, ENC)
        for x in list(BO) + list(BE):
            v.boite(x, y + 1, Z1 + 3, x, y + 4, Z1 + 3, BLANC)
        if y:
            for x in range(X0, X1 + 1):
                if v.libre(x, y + 1, Z1 + 3) and not 27 <= x <= 42:
                    v.pose(x, y + 1, Z1 + 3, "d:balustrade_fer")
            for x in (X0, X1):
                v.boite(x, y + 1, Z1 + 1, x, y + 1, Z1 + 2, "d:balustrade_fer")
        for B_ in (BO, BE):
            for a, b in zip(B_, B_[1:]):
                n = b - a - 1
                v.boite(a + 1, y + 1, Z1, a + 1, y + 3, Z1, "air")
                v.boite(a + 1, y + 3, Z1, a + 1, y + 3, Z1, "glass_pane")
                porte(a + 1, y, Z1, "south", "dark_oak_door", (a + y) % 3 == 0)
                if n >= 3:
                    v.boite(a + 2, y + 2, Z1, b - 1, y + 3, Z1, "glass_pane")
                porte(a + 1 + (a + y) % 2, y, Zc, "north", ouverte=(a * 3 + y) % 5 == 0)
    # ---- centre : hall sur deux niveaux, escalier, bureau en haut
    v.boite(27, 0, 3, 42, 20, 3, BLANC)
    for x in (27, 42):
        v.boite(x, 0, 3, x, 20, Z0, BLANC)
    v.vide(28, 1, 4, 41, 19, Z0); v.boite(27, 15, Z0, 42, 15, Z1, "smooth_stone")
    for y in (0, 5, 10, 15):
        v.boite(28, y, 4, 41, y, Zc - 1, "d:carrelage_damier" if y == 0 else "d:linoleum_gris")
        v.vide(28, y + 1, 4, 41, y + 4, Zc - 1)
    for y in NIV:
        v.boite(28, y + 1, Zc, 41, y + 4, Zc, "air") if y < 10 else None
        mur(27, Zc, 27, Z1 - 1, y); mur(42, Zc, 42, Z1 - 1, y)
        v.boite(28, y, Zc, 41, y, Z1 - 1, "d:carrelage_damier" if y == 0 else "d:parquet_sombre")
        for x in (30, 39):
            v.boite(x, y + 2, 3, x, y + 3, 3, "glass_pane")
        v.boite(34, y + 2, 3, 35, y + 4, 3, "glass_pane")
    # avant-corps : façade avancée, porche, fronton
    v.boite(27, 0, Z1, 42, 20, Z1, BLANC)
    for x in (27, 32, 37, 42):
        v.boite(x, 0, Z1 + 1, x, 19, Z1 + 1, ENC)
    for y in (5, 10, 15):
        for a, b in ((28, 31), (33, 36), (38, 41)):
            v.boite(a, y + 2, Z1, b, y + 3, Z1, "glass_pane")
    v.boite(28, 2, Z1, 31, 3, Z1, "glass_pane"); v.boite(38, 2, Z1, 41, 3, Z1, "glass_pane")
    v.vide(34, 1, Z1, 35, 2, Z1); v.porte_double(35, 1, Z1, "d:porte_cloutee_sombre", "south"); v.boite(34, 3, Z1, 35, 3, Z1, "glass_pane")
    v.boite(31, 0, Z1 + 1, 38, 0, Z1 + 6, "stone_bricks"); v.boite(31, 4, Z1 + 1, 38, 4, Z1 + 5, "smooth_stone")
    for x in (31, 38):
        v.boite(x, 1, Z1 + 5, x, 3, Z1 + 5, ENC)
    v.vide(33, 1, Z1 + 1, 36, 3, Z1 + 1)
    for k in range(3):
        v.boite(32, 0, Z1 + 7 + k, 37, 0, Z1 + 7 + k, "stone_brick_slab[type=%s]" % ("top" if k == 0 else "bottom")) if k < 2 else None
    # dernier étage du centre : bureau du médecin-chef
    v.vide(28, 16, 4, 41, 19, Z1 - 1); v.boite(28, 15, 4, 41, 15, Z1 - 1, "d:parquet_sombre")
    mur(28, Zc, 41, Zc, 15); porte(37, 15, Zc, "north", "dark_oak_door")
    for x in (27, 42):
        v.boite(x, 15, Z0, x, 20, Z1, BLANC); v.boite(x, 17, 13, x, 18, 15, "glass_pane")
    # ---- toits : croupes d'ardoise sur les ailes, fronton au centre
    for a, b in ((X0, 25), (44, X1)):
        toit4_doux(v, a, Z0, b, Z1 + 3, 15, ARDOISE, 1, bas=False)
    for x in (27, 42):                                                   # les murs du centre passent au-dessus des ailes
        v.boite(x, 15, 3, x, 20, Z1, BLANC); v.boite(x, 17, 13, x, 18, 15, "glass_pane")
    toit_doux(v, 27, 3, 42, Z1 + 1, 20, ARDOISE, "z", deb=1, debp=1, pignon=BLANC, bas=False)
    for x, y in ((34, 21), (35, 21), (34, 22), (35, 22)):
        v.pose(x, y, Z1 + 1, "glass_pane")
    for x in (9, 58):
        cheminee(v, x, 9, 15, 21, "d:brique_claire", "stone_brick_slab", 1, 2)
    # ---- escaliers : sous-sol, étages
    v.volee(31, 1, 4, "east", 5, "stone_brick_stairs", 2, sous="stone_bricks")
    v.volee(35, 6, 8, "west", 5, "stone_brick_stairs", 2, sous="stone_bricks")
    v.volee(31, 11, 4, "east", 5, "stone_brick_stairs", 2, sous="stone_bricks")
    for y in (5, 15):
        for x in range(31, 36):
            v.pose(x, y + 1, 6, "d:balustrade_fer")
        v.pose(30, y + 1, 4, "d:balustrade_fer"); v.pose(30, y + 1, 5, "d:balustrade_fer")
    for x in range(31, 36):
        v.pose(x, 11, 6, "d:balustrade_fer")
        v.pose(x, 11, 9, "d:balustrade_fer")
    # ---- sous-sol : archives, chaufferie, morgue
    v.boite(26, -7, 6, 68, -1, 20, "stone_bricks"); v.vide(28, -6, 7, 42, -2, 18); v.vide(44, -6, 7, 55, -2, 18); v.vide(57, -6, 7, 66, -2, 18)
    v.boite(28, -7, 7, 42, -7, 18, "cobblestone"); v.boite(44, -7, 7, 55, -7, 18, "d:carrelage_blanc"); v.boite(57, -7, 7, 66, -7, 18, "cobblestone")
    v.vide(28, -6, 7, 42, -2, 9); v.boite(28, -6, 10, 42, -2, 10, "stone_bricks"); porte(34, -7, 10, "north", "d:porte_atelier")
    v.vide(43, -6, 8, 43, -5, 8); v.vide(56, -6, 12, 56, -5, 12)
    v.volee(36, -6, 7, "west", 7, "stone_brick_stairs", 2)
    SC.archives(v, *SC.piece_de(v, 32, -6, 14), "archives", niveau=3, butin=7, alea=alea)
    SC.atelier(v, *SC.piece_de(v, 60, -6, 13), "atelier", niveau=2, butin=4, alea=alea)
    for k, x in enumerate((46, 49, 52)):
        v.meuble(x, -6, 15, "table_autopsie", "south") if k != 1 else v.meuble(x, -6, 13, "brancard_renverse", "south")
    v.boite(54, -6, 8, 55, -3, 10, "iron_block"); v.conteneur(45, -6, 18, "soins3_armoire_pharmacie", "north"); v.conteneur(48, -6, 18, "t3_classeur_metal", "north"); v.conteneur(50, -6, 7, "t3_brancard", "south"); v.meuble(53, -6, 18, "chariot_linge", "north")
    v.pose(47, -6, 17, "d:sac_mortuaire") if "facing" not in B.DEFS["heraliz_decors:sac_mortuaire"]["p"] else v.pose(47, -6, 17, "d:sac_mortuaire[facing=east]")
    # ---- rez-de-chaussée ouest : cuisine et réfectoire (une seule grande salle, cloisons tombées)
    for x in (7, 12, 17):
        v.vide(x, 1, Zc + 1, x, 4, Z1 - 1)
    v.boite(3, 0, Zc + 1, 21, 0, Z1 - 1, "d:carrelage_damier")
    for x in (4, 9, 14):
        v.meuble(x, 1, 14, "table_cuisine", "south"); v.meuble(x, 1, 15, "chaise_bois" if x != 9 else "chaise_bois_renversee", "north"); v.meuble(x + 1, 1, 13, "chaise_bois", "south")
        v.meuble(x, 1, 17, "table_cuisine" if x != 14 else "table_renversee", "south")
    v.conteneur(19, 1, 13, "t2_vaisselier", "south") if v.libre(19, 1, 13) else None
    SC.cuisine(v, *SC.piece_de(v, 24, 1, 15), niveau=3, style="collective", butin=3, alea=alea)
    # ---- hall : accueil, bancs, fauteuils roulants
    for x in (30, 31, 32):
        v.meuble(x, 1, 13, "comptoir_accueil", "south")
    v.conteneur(30, 1, 12, "t3_classeur_ouvert", "south"); v.conteneur(32, 1, 12, "t2_classeur_metal", "south"); v.meuble(38, 1, 17, "fauteuil_roulant_renverse", "west"); v.meuble(29, 1, 17, "fauteuil_roulant", "south")
    for x in (38, 39, 40):
        v.pose(x, 1, 13, "d:siege_gare[facing=south]")
    v.meuble(40, 1, 16, "lit_hopital_renverse", "west"); v.conteneur(41, 1, 18, "t2_valises_anciennes", "north"); v.conteneur(28, 1, 18, "soins2_cartons_medicaux_eventres", "north")
    # ---- rez-de-chaussée est : médecin, soins, pharmacie centrale (carte verte)
    v.vide(52, 1, Zc + 1, 52, 4, Z1 - 1); v.boite(48, 0, Zc + 1, 56, 0, Z1 - 1, "d:linoleum_vert")
    SC.bureau(v, *SC.piece_de(v, 45, 1, 15), niveau=3, butin=2, alea=alea)
    SC.infirmerie(v, *SC.piece_de(v, 50, 1, 15), niveau=3, butin=4, alea=alea)
    v.vide(62, 1, Zc + 1, 62, 4, Z1 - 1); v.boite(58, 0, Zc + 1, 66, 0, Z1 - 1, "d:carrelage_blanc")
    for x in range(58, 67):                                              # salle aveugle : ouvertures murées
        v.boite(x, 1, Z1, x, 4, Z1, BLANC if x % 5 else "stone_bricks")
    v.boite(X1, 1, Zc, X1, 4, Z1, BLANC); mur(58, Zc, 66, Zc, 0); mur(57, Zc + 1, 57, Z1 - 1, 0)
    porte_a_carte(v, 61, 1, Zc, "qe_sliding_door", "north")
    SC.archives(v, 58, 1, Zc + 1, 9, Z1 - Zc - 1, "medicale", niveau=4, butin=9, alea=alea, lampes=True)
    salle(v, "Pharmacie centrale", (58, 1, Zc + 1, 66, 4, Z1 - 1))
    # ---- étages : chambres de malades, dortoir, linge, salle de garde
    for y in (5, 10):
        for B_ in (BO, BE):
            for a, b in zip(B_, B_[1:]):
                if b - a < 5:                                            # local étroit : linge ou toilettes
                    v.conteneur(a + 1, y + 1, Z1 - 2, "t2_sacoche", "north"); v.meuble(a + 2, y + 1, Zc + 2, "chariot_linge", "south")
                    continue
                v.meuble(a + 4, y + 1, Zc + 3, "lit_hopital", "south") if v.libre(a + 4, y + 1, Zc + 2) else None
                v.meuble(a + 4, y + 1, Zc + 6, "lit_hopital" if alea.random() < .6 else "lit_hopital_renverse", "south")
                r = alea.random()
                if r < .5:
                    v.conteneur(a + 1, y + 1, Zc + 4, ("t2_table_chevet", "t1_table_chevet_lampe", "t3_table_chevet")[int(alea.integers(3))], "east")
                if r > .35:
                    v.meuble(a + 1, y + 1, Zc + 5, ("fauteuil_roulant", "pied_perfusion", "fauteuil_roulant_renverse")[int(alea.integers(3))], "east")
                if alea.random() < .35:
                    v.conteneur(a + 1, y + 1, Zc + 2 if v.libre(a + 1, y + 1, Zc + 2) and (a + y) % 2 else Zc + 6, ("t2_armoire_chambre", "t2_valise", "t1_tas_vetements")[1 + int(alea.integers(2))], "east")
    for y in (5, 10):
        for x in (44, 5):
            v.conteneur(x if x == 5 else 65, y + 1, Z0 + 1, "t2_classeur_metal" if y == 5 else "soins3_moniteur_medical", "south") if v.libre(x if x == 5 else 65, y + 1, Z0 + 1) else None
    # salon des malades au premier, salle de radiologie au second
    for x, z, n, f in ((30, 15, "canape_use", "south"), (34, 15, "table_basse", "south"), (38, 15, "fauteuil_use", "west"), (36, 17, "plante_morte", "north"), (29, 12, "bibliotheque", "south"), (40, 12, "lampadaire_salon", "south")):
        v.meuble(x, 6, z, n, f)
    v.conteneur(31, 6, 12, "t2_bibliotheque", "south"); v.conteneur(33, 6, 17, "t2_bibliotheque_renversee", "north"); v.conteneur(41, 6, 17, "t1_meuble_tele", "west")
    mur(28, Zc, 41, Zc, 10); porte(35, 10, Zc, "north"); v.boite(28, 10, Zc + 1, 41, 10, Z1 - 1, "d:linoleum_gris")
    v.conteneur(29, 11, 18, "soins4_armoire_pharmacie", "north"); v.conteneur(41, 11, 12, "t3_valise_scientifique", "west"); v.conteneur(29, 11, 12, "soins3_moniteur_medical", "south")
    # bureau du médecin-chef, sous le fronton
    SC.bureau(v, *SC.piece_de(v, 33, 16, 15), niveau=4, butin=5, alea=alea)
    v.conteneur(29, 16, 12, "t4_cantine_officier", "south") if v.libre(29, 16, 12) else None
    # ---- grand hall : tapis usé de la porte à l'escalier, accueil bousculé, lits et fauteuils laissés dans la fuite, plafond qui tombe
    v.boite(34, 0, Zc, 35, 0, Z1 - 1, "moquette_rouge" if "minecraft:moquette_rouge" in B.DEFS else "d:moquette_rouge")
    garnir(v, """30 1 16 e t3_etagere_archives_tombee ; 33 1 12 o chaise_bureau_renversee ; 32 1 15 s lit_hopital ; 37 1 15 e lit_hopital_renverse ; 37 1 12 s dalle_plafond_tombee ; 32 1 18 s dalle_plafond_tombee ;
        36 1 18 n t1_valise_ouverte ; 39 1 15 o t2_portant_vetements ; 41 1 14 o plante_renversee ; 33 1 17 s soins1_cartons_medicaux_eventres ; 30 1 18 n plante_morte ; 39 1 18 n t1_sac_a_main ; 41 1 13 o fontaine_eau ;
        31 1 14 s papiers_au_sol ; 36 1 13 s papiers_au_sol""")
    for x, y, z, n, f in ((28, 2, 17, "tableau_liege", "east"), (41, 2, 16, "tableau_liege", "west"), (28, 3, 13, "horloge_murale", "east"), (38, 4, 14, "neon_decroche", "south"), (31, 4, 16, "faux_plafond_casse", "south")):
        if v.libre(x, y, z):
            v.pose(x, y, z, "d:%s[facing=%s]" % (n, f) if "facing" in B.DEFS["heraliz_decors:" + n]["p"] else "d:" + n)
    # ---- lumières de secours
    for y in NIV:
        for x in (8, 18, 34, 50, 60):
            if v.lire(x, y + 4, 9) == 1:
                v.pose(x, y + 4, 9, "d:lampe_suspendue")
    lampes(v, [(36, -2, 14), (50, -2, 12), (61, -2, 12), (35, 4, 16), (35, 9, 16), (35, 14, 16), (35, 19, 15)])
    # ---- aile ouest : le toit et le plancher du second sont tombés sous la neige
    D.toit_effondre(v, 4, 9, 13, 18, vers="west", matiere="deepslate_tiles")
    D.plancher_effondre(v, 4, 12, 11, 17, 10, vers="west")
    D.mur_ouvert(v, 2, 11, 14, "west", largeur=6, hauteur=4, gravats=False)
    # ---- terrasse et entrées
    v.boite(X0, 0, Z1 + 1, X1, 0, Z1 + 3, "stone_bricks")
    v.entree(35, Z1 + 7, "south", 1); v.vide(10, 1, Z0, 10, 2, Z0); porte(10, 0, Z0, "north", "d:porte_atelier"); v.entree(10, Z0 - 1, "north", 1, False)
    v.vide(56, 1, Z0, 56, 2, Z0); porte(56, 0, Z0, "north", "d:porte_atelier"); v.entree(56, Z0 - 1, "north", 1, False)
    fondations(v)
    D.lierre(v, ("south", "west"), densite=.12)
    vieillir(v, vitres=8, chutes=.1)


# ------------------------------------------------------------------------------------------------ grand escalier de la gare
REGLAGES["escalier_gare"] = (0, [])


@maison("escalier_gare", "public", (15, 26, 40), niveau=1, zones=ZL, cave=7, unique=True,
        note="grand escalier de pierre entre la grand-rue et la gare : quatre volées, trois paliers à bancs et lampadaires, un sapin au milieu, bagages abandonnés dans la montée")
def escalier_gare(v, alea, o):
    from _arbres3d import arbre as modele
    sols, y = {}, 0                                                      # z -> (hauteur du sol, marche ?) ; le nord (z = 0) est au ras de la rue
    volees = {4: 3, 14: 3, 24: 4, 35: 4}
    z = 0
    while z < 40:
        if z in volees:
            for k in range(volees[z]):
                y += 1
                sols[z + k] = (y, True)
            z += volees[z]
        else:
            sols[z] = (y, False)
            z += 1
    for z, (y, marche) in sols.items():
        v.boite(1, -7, z, 13, y - 1, z, "stone_bricks")
        for x in range(2, 13):
            if marche:
                v.pose(x, y, z, "stone_brick_stairs[facing=south,half=bottom]")
            else:
                v.pose(x, y, z, "stone_bricks" if x in (2, 12) or (x + z) % 9 else "cracked_stone_bricks")
        v.vide(2, y + 1, z, 12, y + 4, z)
        for x in (1, 13):                                                # murs d'échiffre et couronnement
            v.boite(x, y, z, x, y + 1, z, "d:pierre_seche"); v.pose(x, y + 2, z, "stone_brick_slab")
        if marche:
            v.pose(7, y + 1, z, "d:garde_corps")
    for z in (8, 13, 18, 23, 29, 34):                                    # lampadaires sur les murs, un sur deux allumé
        y = sols[z][0]
        for x, f in ((1, "east"), (13, "west")):
            v.pose(x, y + 2, z, "stone_bricks"); v.pose(x, y + 3, z, "u:lampadaire_pied[facing=%s]" % f); v.pose(x, y + 4, z, "u:lampadaire_mat[facing=%s]" % f)
            v.pose(x, y + 5, z, "u:lampadaire_tete%s[facing=%s]" % ("_allumee" if (z + x) % 3 == 0 else "", f))
    for x, z, f in ((2, 10, "east"), (12, 11, "west"), (2, 31, "east"), (12, 31, "west"), (2, 20, "east")):
        v.meuble(x, sols[z][0] + 1, z, "banc_parc", f)
    y = sols[20][0]                                                      # sapin du palier du milieu, dans son carré de pierre
    v.boite(6, y + 1, 19, 8, y + 1, 21, "stone_brick_slab"); v.pose(7, y, 20, "coarse_dirt"); v.pose(7, y + 1, 20, "air")
    modele(v, 7, y + 1, 20, "epicea_neige", 3, 0)
    for x, z, n, f in ((4, 12, "t2_valises_anciennes", "south"), (10, 22, "t1_valise_ouverte", "west"), (9, 32, "t1_poussette", "north"), (4, 29, "t2_sac_randonnee", "east"), (11, 38 - 4, "t3_sac_police", "west"), (3, 22, "t1_tas_vetements", "south")):
        v.conteneur(x, sols[z][0] + 1, z, n, f)
    v.entree(7, 0, "north", 1); v.entree(7, 39, "south", 15, False)
    v.notes["sans_neige"] = [(4, 0, 10, 39)]                             # le milieu est dégagé, la neige est poussée sur les côtés
    v.notes["sol"] = "enterre"
