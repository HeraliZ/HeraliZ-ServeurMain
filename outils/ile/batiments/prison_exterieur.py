"""Prison, dehors : la cour de promenade (terrain de basket, coin musculation, préau, guérite) où un hélicoptère d'évasion s'est écrasé ; le petit cimetière aux numéros ; le quai de débarquement."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _prison import *  # noqa: F401,F403,E402
from registre import batiment  # noqa: E402

CAR, CARB, CARF, CARG = "d:panneau_carlingue", "d:panneau_carlingue_bande", "d:panneau_carlingue_brule", "d:carlingue_grise"
SUIE = "smooth_red_sandstone"                                            # ici : bloc noir de suie


def helico(v, x0, y, cz):
    """Hélicoptère écrasé, nez à l'est, poutre de queue pliée jusqu'au sol. x0 : milieu de la poutre ; y : sol ; cz : axe. Longueur 26, rotor 18. Porte coulissante ouverte au sud."""
    e, g, V = CARG + "_escalier", CARG + "_dalle", "gray_stained_glass_pane"
    b = y + 2
    for i in range(7, 15):                                               # cabine : ventre, flancs, toit arrondi
        x = x0 + i
        v.boite(x, b, cz - 1, x, b, cz + 1, CARG)
        v.pose(x, b, cz - 2, st(e, "s", "top")); v.pose(x, b, cz + 2, st(e, "n", "top"))
        for s in (-2, 2):
            v.pose(x, b + 1, cz + s, CARB); v.pose(x, b + 2, cz + s, V if i in (8, 9, 12, 13, 14) else CAR)
        v.vide(x, b + 1, cz - 1, x, b + 2, cz + 1)
        v.boite(x, b + 3, cz - 1, x, b + 3, cz + 1, CAR if i > 12 else CARF); v.pose(x, b + 3, cz - 2, st(e, "s")); v.pose(x, b + 3, cz + 2, st(e, "n"))
    v.boite(x0 + 7, b + 1, cz - 1, x0 + 7, b + 2, cz + 1, CARF)          # cloison arrière brûlée
    x = x0 + 15                                                          # verrière et nez en pente
    v.boite(x, b, cz - 2, x, b, cz + 2, CARG); v.boite(x, b + 1, cz - 2, x, b + 1, cz + 2, CARB); v.boite(x, b + 2, cz - 2, x, b + 2, cz + 2, V); v.boite(x, b + 3, cz - 1, x, b + 3, cz + 1, st(e, "o"))
    v.pose(x, b + 2, cz - 1, "air"); v.pose(x, b + 2, cz, "air")
    v.boite(x + 1, b, cz - 1, x + 1, b, cz + 1, CARG); v.boite(x + 1, b + 1, cz - 1, x + 1, b + 1, cz + 1, CAR); v.boite(x + 1, b + 2, cz - 1, x + 1, b + 2, cz + 1, st(e, "o"))
    v.pose(x + 1, b + 1, cz - 2, st(e, "s")); v.pose(x + 1, b + 1, cz + 2, st(e, "n"))
    v.pose(x + 2, b, cz, CARG); v.pose(x + 2, b + 1, cz, st(e, "o")); v.pose(x + 2, b, cz - 1, st(e, "s", "top")); v.pose(x + 2, b, cz + 1, st(e, "n", "top"))
    # porte coulissante ouverte au sud, marchepied
    v.vide(x0 + 10, b + 1, cz + 2, x0 + 11, b + 2, cz + 2); v.boite(x0 + 10, b, cz + 2, x0 + 11, b, cz + 2, CARG); v.boite(x0 + 10, b - 1, cz + 3, x0 + 11, b - 1, cz + 3, st(e, "n"))
    v.boite(x0 + 8, b + 1, cz + 3, x0 + 9, b + 2, cz + 3, 0)
    # turbine, mât, moyeu, quatre pales : deux entières qui s'affaissent, une cassée, un moignon
    v.boite(x0 + 8, b + 4, cz - 1, x0 + 11, b + 4, cz + 1, CARF); v.boite(x0 + 12, b + 4, cz - 1, x0 + 12, b + 4, cz + 1, st(e, "o")); v.boite(x0 + 7, b + 4, cz - 1, x0 + 7, b + 4, cz + 1, st(e, "e"))
    v.pose(x0 + 10, b + 5, cz, "polished_blackstone_wall"); v.pose(x0 + 10, b + 6, cz, CARG)
    for dx, dz, n in ((0, -1, 9), (1, 0, 9), (0, 1, 4), (-1, 0, 2)):
        for k in range(1, n + 1):
            v.pose(x0 + 10 + dx * k, b + 6 - (k > 5), cz + dz * k, g + "[type=%s]" % ("top" if 5 < k < 8 else "bottom"))
    # poutre de queue pliée, dérive et petit rotor au sol
    v.boite(x0 + 6, b + 1, cz - 1, x0 + 6, b + 2, cz + 1, CAR); v.boite(x0 + 6, b + 3, cz - 1, x0 + 6, b + 3, cz + 1, st(e, "e")); v.boite(x0 + 6, b, cz - 1, x0 + 6, b, cz + 1, st(e, "e", "top"))
    v.boite(x0 + 5, b + 1, cz, x0 + 5, b + 2, cz, CAR); v.pose(x0 + 5, b + 2, cz - 1, st(e, "s")); v.pose(x0 + 5, b + 2, cz + 1, st(e, "n")); v.pose(x0 + 5, b + 1, cz - 1, st(e, "s", "top")); v.pose(x0 + 5, b + 1, cz + 1, st(e, "n", "top"))
    for i, yy in ((4, 2), (3, 2), (2, 2), (1, 2), (0, 1), (-1, 1), (-2, 1), (-3, 0), (-4, 0), (-5, 0)):
        v.pose(x0 + i, b + yy, cz, CARB if i in (1, -3) else CAR)
        if i in (1, -2):
            v.pose(x0 + i, b + yy + 1, cz, st(e, "e"))
    v.pose(x0, b + 2, cz, "d:cables_pendants") if False else None
    for s in (-2, -1, 1, 2):
        v.pose(x0 - 2, b + 1, cz + s, g + "[type=bottom]")
    v.boite(x0 - 6, b - 1, cz, x0 - 5, b - 1, cz, CAR); v.boite(x0 - 6, b, cz, x0 - 6, b + 2, cz, CARB); v.pose(x0 - 5, b + 1, cz, CARB); v.pose(x0 - 5, b + 2, cz, st(e, "o")); v.pose(x0 - 6, b + 3, cz, CAR)
    v.meuble(x0 - 7, b - 1, cz + 1, "helice_avion", "south")
    # patins : l'un tient encore, l'autre est arraché
    v.boite(x0 + 8, y + 1, cz - 3, x0 + 14, y + 1, cz - 3, "d:tole_larmee_dalle[type=bottom]"); v.boite(x0 + 4, y + 1, cz + 7, x0 + 10, y + 1, cz + 7, "d:tole_larmee_dalle[type=bottom]")
    v.boite(x0 + 15, y + 1, cz + 6, x0 + 20, y + 1, cz + 6, g + "[type=bottom]")
    meubler(v, x0, b + 1, cz, "8 -1 e t4_sac_a_dos ; 8 0 e t5_sac_radio ; 8 1 e t4_caisse_grenades ; 13 -1 e d:siege_avion ; 13 1 e d:siege_avion ; 10 -1 s d:siege_avion_double ; 14 -1 o d:tableau_bord".replace(" ; 14 -1 o d:tableau_bord", ""))


def guerite(v, cx, cz, porte="east"):
    """Petite guérite octogonale de béton, vitrée, au toit d'ardoise ; intérieur 5 x 5 moins les coins."""
    S = octogone(cx, cz, 3, 1) if False else {(x, z) for x in range(cx - 3, cx + 4) for z in range(cz - 3, cz + 4) if abs(x - cx) + abs(z - cz) < 6}
    h = bord_de(S)
    colonne(v, S, -2, 0, PIERRE); colonne(v, S - h, 0, 0, SOL); colonne(v, S - h, 1, 4, "air")
    colonne(v, h, 1, 4, BET); colonne(v, h, 1, 1, PIERRE); colonne(v, S, 5, 5, LISSE)
    for x, z in h:
        if (abs(x - cx) <= 1 and abs(z - cz) == 3) or (abs(z - cz) <= 1 and abs(x - cx) == 3):
            v.boite(x, 2, z, x, 3, z, "glass_pane")
    T = {(x + a, z + b) for x, z in S for a in (-1, 0, 1) for b in (-1, 0, 1)}
    for i in range(3):
        colonne(v, T, 6 + i // 2, 6 + i // 2, "deepslate_tile_slab[type=%s]" % ("bottom" if i % 2 == 0 else "top")); T = retrecir(T)
    dx, dz = VEC[porte]
    v.vide(cx + 3 * dx, 1, cz + 3 * dz, cx + 3 * dx, 3, cz + 3 * dz); v.pose(cx + 3 * dx, 3, cz + 3 * dz, BET)
    v.porte(cx + 3 * dx, 1, cz + 3 * dz, "b:metal_door", porte, ouverte=True)
    v.entree(cx + 4 * dx, cz + 4 * dz, porte, principale=False)


def cloture(v, cases, trous=()):
    for x, z in cases:
        if (x, z) in trous:
            continue
        v.pose(x, 0, z, LISSE); v.boite(x, 1, z, x, 2, z, "d:grillage"); v.pose(x, 3, z, "d:grillage_haut")


@batiment("prison_cour", "militaire", (62, 18, 54), niveau=4, zones=("prison",), cave=3, unique=True, variantes=1,
          note="cour de promenade : basket, musculation, préau, guérite ; un hélicoptère d'évasion s'est écrasé au milieu")
def prison_cour(v, alea, o):
    L, P = v.l, v.p
    v.boite(0, -1, 0, L - 1, -1, P - 1, "dirt")
    n, m = bruit(v, (P, L), 5.0), bruit(v, (P, L), 2.2)
    cx, cz, rx, rz = 32, 27, 27.0, 22.5
    for x in range(L):
        for z in range(P):
            d = (abs((x - cx) / rx) ** 3 + abs((z - cz) / rz) ** 3) ** (1 / 3)
            bord = min(x, z, L - 1 - x, P - 1 - z)
            if d < 1.0 + n[z, x] * 0.03:                                 # sol battu gris, mangé par l'herbe
                e = "gravel" if 0.84 < d else ("d:couche_beton[niveau=8]" if False else "d:beton_piste")
                if d < 0.84 and n[z, x] + m[z, x] * 0.5 > 1.15:
                    e = "grass_block"
            else:
                e = "grass_block" if n[z, x] + m[z, x] * 0.4 < 0.9 else "coarse_dirt"
            v.pose(x, 0, z, e)
            if e == "grass_block" and bord > 0 and m[z, x] > 0.35:
                v.pose(x, 1, z, "grass" if m[z, x] < 1.2 else "fern")
    # ------------------------------------------------------------------ terrain de basket 28 x 15 : asphalte, lignes blanches, deux paniers (l'un arraché)
    X0, X1, Z0, Z1 = 18, 46, 14, 28
    for x in range(X0, X1 + 1):
        for z in range(Z0, Z1 + 1):
            v.pose(x, 0, z, "d:couche_asphalte[niveau=8]"); v.pose(x, 1, z, 0)
            mx, mz = (X0 + X1) // 2, (Z0 + Z1) // 2
            r = math.hypot(x - mx, z - mz)
            raquette = (abs(z - mz) == 3 and (x < X0 + 7 or x > X1 - 7)) or (abs(z - mz) <= 3 and x in (X0 + 6, X1 - 6))
            if x in (X0, X1) or z in (Z0, Z1) or x == mx or 2.5 < r < 3.5 or raquette:
                v.pose(x, 0, z, "d:marquage_blanc")
    mz = (Z0 + Z1) // 2
    v.pose(X0 - 1, 1, mz, "d:poteau_basket[facing=east]"); v.boite(X0 - 1, 1, mz, X0 - 1, 3, mz, "d:poteau_basket[facing=east]"); v.pose(X0, 3, mz, 0); v.pose(X0 - 1, 4, mz, "d:panier_basket[facing=east]")
    v.boite(X1 + 1, 1, mz, X1 + 1, 3, mz, "d:poteau_basket[facing=west]"); v.pose(X1 + 1, 4, mz, "d:panier_basket[facing=west]")
    # ------------------------------------------------------------------ l'hélicoptère, en travers du terrain, suie et éclats
    hx, hz = 27, 20
    for x in range(hx - 11, hx + 24):
        for z in range(hz - 8, hz + 10):
            d = math.hypot((x - hx - 9) / 1.5, z - hz) + m[z, x] * 1.1
            if d < 5.2 and v.lire(x, 0, z) > 0:
                v.pose(x, 0, z, SUIE); v.pose(x, 1, z, 0)
    helico(v, hx, 0, hz)
    for x, z, t in ((hx + 19, hz + 1, "moyen"), (hx + 18, hz - 3, "petit"), (hx + 15, hz + 4, "petit"), (hx - 2, hz + 1, "petit"), (hx + 4, hz - 3, "petit")):
        if v.lire(x, 1, z) in (0, 1):
            v.pose(x, 1, z, "d:gravats[taille=%s]" % t)
    meubler(v, 0, 1, 0, "%d %d s t4_loot_militaire_14 ; %d %d e t4_caisse_medicale" % (hx + 14, hz + 5, hx + 1, hz - 5))
    # ------------------------------------------------------------------ préau au nord : toit de tôle grise sur poteaux de béton, bancs, téléphone, lavabos
    a, b, c, d = 20, 46, 2, 7
    v.boite(a, 0, c, b, 0, d, LISSE); v.boite(a, 1, c, b, 1, d, 0)
    v.boite(a, 1, c, b, 4, c, "d:enduit_gris"); v.boite(a, 1, c, b, 1, c, PIERRE)
    for x in range(a, b + 1, 13):
        v.boite(x, 1, d, x, 3, d, BET); v.boite(x, 1, c, x, 4, c, BET); v.boite(x, 4, c, x, 4, d, BET)
    for x in range(a - 1, b + 2):
        for k, z in enumerate(range(c - 1, d + 2)):
            v.pose(x, 5 - (k > 3), z, "d:tole_grise_dalle[type=%s]" % ("top" if k in (0, 1, 4, 5) else "bottom"))
        v.pose(x, 4, d, BET)
    meubler(v, 0, 1, 0, """
        23 3 s banc_eglise ; 26 3 s d:telephone_mural ; 28 3 s d:lavabo_sale ; 29 3 s d:lavabo_sale ; 30 3 s d:lavabo_sale ; 35 3 s banc_eglise ; 39 3 s t2_sac_sport ; 42 4 s table_renversee ; 44 3 s t1_poubelle_metal ; 24 5 s papiers_au_sol
        37 5 e t3_loot_prison_2""".replace("26 3 s d:telephone_mural", "26 3 s telephone_mural 1"))
    # ------------------------------------------------------------------ musculation au sud-ouest : dalle, bancs, sac de frappe sous un portique, barres
    for x in range(12, 28):
        for z in range(34, 43):
            if ((x - 19.5) / 8.2) ** 4 + ((z - 38) / 4.7) ** 4 < 1:
                v.pose(x, 0, z, LISSE); v.pose(x, 1, z, 0)
    meubler(v, 0, 1, 0, "14 37 e banc_musculation ; 14 40 e banc_musculation ; 18 36 s banc_musculation ; 25 40 n t2_sac_sport ; 22 41 n t1_poubelle_metal ; 17 41 s t3_loot_prison_4")
    for x in (21, 25):
        v.boite(x, 1, 36, x, 3, 36, "d:treillis_acier")
    v.boite(21, 4, 36, 25, 4, 36, "d:treillis_acier"); v.meuble(23, 2, 36, "sac_frappe", "south")
    v.boite(19, 1, 40, 19, 2, 40, "iron_bars"); v.boite(20, 2, 40, 20, 2, 40, "iron_bars"); v.boite(21, 1, 40, 21, 2, 40, "iron_bars")
    # ------------------------------------------------------------------ tables scellées au sud-est, braséro, matelas brûlés, barricade
    for x, z in ((33, 35), (39, 37), (45, 34), (36, 41)):
        v.meuble(x, 1, z, "table_scellee", "south" if x % 2 else "east")
    meubler(v, 0, 1, 0, """
        42 41 s t1_fut_brule ; 43 40 s matelas_brule ; 45 42 e matelas_brule ; 48 38 s d:barricade ; 49 38 s d:barricade ; 50 37 s table_renversee ; 52 24 s t1_sacs_poubelle ; 53 25 e d:chariot_repas ; 11 22 e t3_boucliers ; 12 24 s t3_loot_police_3""")
    # ------------------------------------------------------------------ guérite, clôtures nord et ouest, portillons
    guerite(v, 6, 8, "south")
    meubler(v, 0, 1, 0, "4 7 e t3_casier_police ; 6 6 s t4_poste_radio ; 8 8 o t3_caisse_police ; 6 8 s chaise_bureau_renversee")
    g = [(x, 0) for x in range(L)] + [(0, z) for z in range(1, P)]
    cloture(v, g, {(12, 0), (13, 0), (0, 26), (0, 27), (0, 28)})
    for x, z in ((12, 0), (13, 0), (0, 26), (0, 27), (0, 28)):
        v.pose(x, 0, z, LISSE); v.boite(x, 1, z, x, 3, z, 0)
    v.porte(12, 1, 0, "d:porte_grille", "north", "left", True); v.porte(13, 1, 0, "d:porte_grille", "north", "right", True)
    v.boite(0, 1, 28, 0, 2, 28, "air")
    v.entree(0, 27, "west"); v.entree(12, 0, "north", principale=False); v.entree(L - 1, 30, "east", principale=False); v.entree(30, P - 1, "south", principale=False)
    # projecteurs sur mâts aux deux coins éloignés
    for x, z, f in ((58, 4, "south"), (57, 49, "north"), (4, 50, "north")):
        v.boite(x, 0, z, x, 0, z, LISSE); v.boite(x, 1, z, x, 9, z, "d:treillis_acier"); v.pose(x, 10, z, LISSE); v.pose(x, 11, z, "d:projecteur[facing=%s,pose=sol]" % f)
    hors_circulation(v, hx - 7, 4, hz - 3, hx + 18, 10, hz + 3)


@batiment("prison_cimetiere", "petit", (23, 12, 19), niveau=3, zones=("prison",), cave=4, unique=True, variantes=1, note="petit cimetière de la prison : tombes sans nom, un trou resté ouvert")
def prison_cimetiere(v, alea, o):
    L, P = v.l, v.p
    v.boite(0, -4, 0, L - 1, -1, P - 1, "dirt")
    n = bruit(v, (P, L), 2.5)
    for x in range(L):
        for z in range(P):
            allee = abs(x - 11 - 1.2 * math.sin(z / 4.0)) < 1.3
            v.pose(x, 0, z, "gravel" if allee else ("grass_block" if n[z, x] < 1.2 else "podzol"))
            if not allee and n[z, x] > 0.3 and 0 < x < L - 1 and 0 < z < P - 1:
                v.pose(x, 1, z, "grass" if n[z, x] < 1.0 else "fern")
    for x in range(L):                                                   # muret de pierre, entrée au sud
        for z in (0, P - 1):
            if not (z == P - 1 and 10 <= x <= 12):
                v.pose(x, 0, z, PIERRE); v.pose(x, 1, z, "stone_brick_wall")
    for z in range(1, P - 1):
        for x in (0, L - 1):
            v.pose(x, 0, z, PIERRE); v.pose(x, 1, z, "stone_brick_wall")
    for x in (9, 13):
        v.boite(x, 0, P - 1, x, 2, P - 1, PIERRE); v.pose(x, 3, P - 1, "stone_brick_slab[type=bottom]")
    for z in (3, 7, 11, 15):                                             # quatre rangs de tombes : stèle à marche, dalle ou terre
        for x in (2, 5, 8, 15, 18, 20):
            if (x, z) in ((18, 7), (20, 7), (8, 15), (15, 3)):
                continue
            k = int(alea.integers(0, 6))
            for a in (-1, 0, 1):
                for d in (0, 1, 2, 3):
                    if v.lire(x + a, 1, z + d) > 1 and "wall" not in v.nom_de(x + a, 1, z + d):
                        v.pose(x + a, 1, z + d, 0)
            v.pose(x, 1, z, ("polished_andesite_stairs[facing=north]", "stone_brick_stairs[facing=north]")[k % 2])
            for d in (1, 2):
                v.pose(x, 0, z + d, "podzol")
                v.pose(x, 1, z + d, "smooth_stone_slab[type=bottom]" if k in (0, 1, 3) else "d:couche_terre[niveau=%d]" % (3 if d == 1 else 2))
    # tombe ouverte : trou, tas de terre, pelle ; au fond, ce que cherchait l'évadé
    v.vide(18, -2, 7, 19, 1, 9); v.pose(18, -2, 9, "coarse_dirt"); v.pose(19, -2, 9, "coarse_dirt"); v.pose(18, -1, 9, "coarse_dirt")
    v.conteneur(18, -2, 7, "t4_cantine", "south"); v.conteneur(19, -2, 7, "t4_sac_marin", "south")
    v.boite(20, 1, 7, 21, 1, 9, "coarse_dirt"); v.pose(20, 2, 8, "d:couche_terre[niveau=5]"); v.pose(21, 2, 8, "d:couche_terre[niveau=3]")
    v.pose(19, -3, 8, "dirt")
    meubler(v, 0, 1, 0, "13 2 s d:banc_parc ; 14 13 o t2_outils_jardin")
    v.entree(11, P - 1, "south")
