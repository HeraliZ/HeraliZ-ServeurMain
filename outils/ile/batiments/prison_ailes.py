"""Prison : les deux ailes de cellules, trois niveaux de coursives autour d'un vide. Aile A : l'ancienne, brique beige, ardoise et verrière. Aile B : béton des années 70, brûlée et
en partie effondrée pendant la mutinerie. Construites d'ouest en est ; le bout EST donne sur la rotonde (aile B : posée avec un quart de tour, son bout regarde alors au sud)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _prison import *  # noqa: F401,F403,E402
from registre import batiment  # noqa: E402

BUTIN = ["t3_sac_saisie", "t3_sac_tactique", "t2_sacoche", "t3_trousse_soins", "t1_tas_vetements", "t3_caisse_preuves", "t2_boites_chaussures", "t4_sac_a_dos", "t3_sac_police", "munitions3_loot_munitions_4",
         "t1_matelas", "t3_gilet_caisse", "t2_valise", "t4_rations", "t3_valise_arme"]


def corps(v, alea, n, fronts, D=1, genres=None, plancher_coursive=TL):
    """Gros œuvre commun : n cellules par côté et par niveau. D : décalage nord (place des pilastres). Renvoie (L, niveaux)."""
    L = 9 + n * 4 + 8                                                    # x 0 .. L-1 (murs compris)
    z = lambda k: D + k  # noqa: E731
    Y = (0, 4, 8)
    v.boite(0, -3, z(0), L - 1, 0, z(18), PIERRE)
    v.vide(1, 1, z(1), L - 2, 12, z(17))
    v.boite(1, 0, z(1), L - 2, 0, z(17), SOL)
    for y in Y[1:]:
        for a, b in ((1, 7), (11, 17)):
            v.boite(1, y, z(a), L - 2, y, z(b), "smooth_stone")
            v.boite(1, y, z(6 if a == 1 else 11), L - 2, y, z(7 if a == 1 else 12), plancher_coursive)
        for x0, x1 in ((1, 8), (L - 8, L - 2)):                          # paliers des deux bouts
            v.boite(x0, y, z(1), x1, y, z(17), "smooth_stone")
    # cloisons des cellules et grilles
    for y in Y:
        for k in range(n + 1):
            x = 8 + 4 * k
            for a, b in ((1, 5), (13, 17)):
                v.boite(x, y + 1, z(a), x, y + 3, z(b), HAUT); v.boite(x, y + 1, z(a), x, y + 1, z(b), BAS)
        for k in range(n):
            for zz in (5, 13):
                fronts(v, 9 + 4 * k, y + 1, z(zz), "south" if zz == 5 else "north", k, Y.index(y))
    return L, Y, z


def escaliers(v, L, z, haut=2):
    """Escaliers des deux bouts : deux volées par bout, l'une vers le premier, l'autre vers le second ; trémies protégées."""
    for m, x0 in ((0, 2), (1, L - 4)):
        for niv, y in ((0, 1), (1, 5)):
            x = x0 if niv == 0 else (x0 + 3 if m == 0 else x0 - 3)
            sens = "south" if niv == 0 else "north"
            zz = z(3) if niv == 0 else z(15)
            s = 1 if sens == "south" else -1
            for n in range(4):
                for k in (0, 1):
                    v.vide(x + k, y + n + 1, zz + s * n, x + k, y + n + 3, zz + s * n)
                    v.pose(x + k, y + n, zz + s * n, st("d:tole_larmee_escalier", sens))
            for n in range(0, 4):                                        # garde-corps de la trémie, à l'étage
                garde(v, x + (2 if m == 0 or niv else 2), y + 4, zz + s * n, "o") if v.lire(x + 2, y + 3, zz + s * n) > 1 and v.lire(x + 2, y + 4, zz + s * n) in (1,) or v.nom_de(x + 2, y + 4, zz + s * n).endswith("]") and "garde" in v.nom_de(x + 2, y + 4, zz + s * n) else None
                garde(v, x - 1, y + 4, zz + s * n, "e") if v.lire(x - 1, y + 3, zz + s * n) > 1 and v.lire(x - 1, y + 4, zz + s * n) == 1 else None
            for k in (0, 1):
                a = zz - s
                if v.lire(x + k, y + 3, a) > 1 and v.lire(x + k, y + 4, a) == 1:
                    garde(v, x + k, y + 4, a, "s" if s == 1 else "n")


def coursives(v, L, Y, z):
    """Garde-corps le long du vide, sur les deux coursives et devant les paliers."""
    for y in Y[1:]:
        for x in range(9, L - 8):
            garde(v, x, y + 1, z(7), "s"); garde(v, x, y + 1, z(11), "n")
        for zz in (8, 9, 10):
            garde(v, 8, y + 1, z(zz), "e"); garde(v, L - 8, y + 1, z(zz), "o")


def reglettes(v, L, Y, z):
    """Réglettes sous les coursives et sous le toit, tous les huit blocs, de chaque côté du vide : une sur deux est encore allumée."""
    for iy, y in enumerate(Y):
        for c, rangs in enumerate(((6, 7, 5), (12, 11, 13))):
            for k, x in enumerate(range(6, L - 4, 8)):
                for r in rangs:
                    if v.lire(x, y + 3, z(r)) == 1 and plein(v.lire(x, y + 4, z(r))):
                        v.pose(x, y + 3, z(r), "d:neon_plafonnier%s[facing=south]" % ("" if (iy + c + k) % 2 == 0 else "_eteint"))
                        break


@batiment("prison_aile_a", "militaire", (57, 24, 25), niveau=3, zones=("prison",), cave=4, unique=True, variantes=1,
          note="aile ancienne : 60 cellules sur trois niveaux autour d'un vide, verrière ; une cellule cache l'entrée du tunnel")
def prison_aile_a(v, alea, o):
    n, D = 10, 2

    def fronts(v, x, y, z, f, k, niv):
        v.boite(x, y, z, x + 2, y + 2, z, BAR)
        r = alea.random()
        v.porte(x + 1, y, z, "d:cellule_door", f, "left" if k % 2 else "right", ouverte=r < 0.62)
    L, Y, z = corps(v, alea, n, fronts, D)
    # ------------------------------------------------------------------ murs : brique beige, soubassement et chaînes de pierre, fenêtres à barreaux
    for zz in (0, 18):
        v.boite(0, 1, z(zz), L - 1, 12, z(zz), BRIQUE); v.boite(0, 1, z(zz), L - 1, 2, z(zz), PIERRE)
    for x in (0, L - 1):
        v.boite(x, 1, z(0), x, 12, z(18), BRIQUE); v.boite(x, 1, z(0), x, 2, z(18), PIERRE)
    for x in range(0, L, 8):                                             # contreforts tous les deux cellules
        for zz, s in ((-1, -1), (19, 1)):
            v.boite(x, -3, z(zz), x, 10, z(zz), PIERRE); v.pose(x, 11, z(zz), st("stone_brick_stairs", "s" if s < 0 else "n"))
            v.boite(x, -3, z(zz) + s, x, 3, z(zz) + s, PIERRE); v.pose(x, 4, z(zz) + s, st("stone_brick_stairs", "s" if s < 0 else "n"))
    v.boite(0, 12, z(0), L - 1, 12, z(0), PIERRE); v.boite(0, 12, z(18), L - 1, 12, z(18), PIERRE)
    for y in Y:
        for k in range(n):
            for zz in (0, 18):
                x = 9 + 4 * k
                v.pose(x + 1, y + 3, z(zz), "iron_bars"); v.pose(x + 1, y + 2, z(zz), PIERRE)
    for y in Y:                                                          # fenêtres hautes et étroites des paliers, aux deux bouts
        for x in (3, 5, L - 6, L - 4):
            for zz in (0, 18):
                if plein(v.lire(x, y + 1, z(zz))) and plein(v.lire(x, y + 2, z(zz))):
                    v.boite(x, y + 1, z(zz), x, y + 2, z(zz), "iron_bars"); v.pose(x, y + 3, z(zz), PIERRE)
    # peinture intérieure des paliers et des cellules : le doublage est la brique elle-même, blanchie
    # ------------------------------------------------------------------ toit d'ardoise à demi-pente, verrière sur le vide, combles fermés
    v.boite(1, 12, z(1), L - 2, 12, z(6), LISSE); v.boite(1, 12, z(12), L - 2, 12, z(17), LISSE)
    v.toit_pentes(0, z(0), L - 1, z(18), 13, "deepslate_tile_stairs", axe="x", pignon=BRIQUE, debord=1, pente=0.5)
    fermer_pignon(v, (("x", 0), ("x", L - 1)), 13, 19)
    for x in range(1, L - 1):
        for zz in range(7, 12):
            for y in range(12, 20):
                e = v.nom_de(x, y, z(zz))
                if "deepslate_tile" in e:
                    v.pose(x, y, z(zz), "d:verriere" if 3 < x < L - 4 and x % 8 else "deepslate_tiles" if not 3 < x < L - 4 else PIERRE)
                elif y < 18 and v.lire(x, y, z(zz)) != 1 and "verriere" not in e and v.lire(x, y, z(zz)) == 0:
                    v.pose(x, y, z(zz), "air")
        for zz in (6, 12):
            for y in range(13, 17):
                if v.lire(x, y, z(zz)) in (0, 1):
                    v.pose(x, y, z(zz), HAUT)
    for x in range(8, L - 8, 8):                                         # fermes en travers du vide
        for zz in range(7, 12):
            v.pose(x, 13, z(zz), "stripped_dark_oak_log[axis=z]") if v.lire(x, 13, z(zz)) == 1 else None
    escaliers(v, L, z); coursives(v, L, Y, z)
    # ------------------------------------------------------------------ grand pignon ouest : baie en plein cintre, porte de secours dessous
    for zz, h in ((6, 9), (7, 10), (8, 11), (9, 11), (10, 11), (11, 10), (12, 9)):
        v.boite(0, 5, z(zz), 0, h, z(zz), "glass_pane")
    for zz, y in ((5, 5), (5, 6), (5, 7), (5, 8), (5, 9), (13, 5), (13, 6), (13, 7), (13, 8), (13, 9), (6, 10), (12, 10), (7, 11), (11, 11), (8, 12), (9, 12), (10, 12)):
        v.pose(0, y, z(zz), PIERRE)
    v.boite(0, 4, z(5), 0, 4, z(13), PIERRE)
    v.porte(0, 1, z(9), "b:metal_door", "west"); v.pose(0, 3, z(9), PIERRE); v.entree(-1 + 0, z(9), "west", principale=False)
    # bout est : passages vers la rotonde aux deux premiers niveaux
    for y in (1, 5):
        v.vide(L - 1, y, z(8), L - 1, y + 2, z(10))
        v.pose(L - 1, y + 2, z(8), BAR); v.pose(L - 1, y + 2, z(9), BAR); v.pose(L - 1, y + 2, z(10), BAR)
        v.pose(L - 1, y, z(8), BAR); v.pose(L - 1, y + 1, z(8), BAR); v.pose(L - 1, y, z(10), BAR); v.pose(L - 1, y + 1, z(10), BAR)
        v.porte(L - 1, y, z(9), "d:porte_grille", "east", ouverte=y == 1)
    v.entree(L - 1, z(9), "east")
    # ------------------------------------------------------------------ cellules
    genres = ["superpose", "murale", "superpose", "saccagee", "vide", "superpose", "brulee", "murale"]
    b = list(BUTIN) * 3
    alea.shuffle(b)
    m = 0
    for iy, y in enumerate(Y):
        for k in range(n):
            for zz, f in ((4, "south"), (14, "north")):
                g = genres[int(alea.integers(0, len(genres)))]
                if iy == 0 and k == 0 and f == "south":
                    continue                                             # la cellule du tunnel, à part
                but = None
                if (k * 2 + iy * 5 + (f == "north") * 3) % 7 in (0, 3, 5):
                    but = b[m]; m += 1
                meubler_cellule(v, y + 1, f, 9 + 4 * k, z(zz), 4, g, but, miroir=k % 2 == 1)
    # la cellule du tunnel : trou sous le lit basculé, terre, sacs
    v.vide(9, -4, z(1), 10, 0, z(1))
    meubler(v, 0, 1, 0, "11 %d o d:toilettes_sales ; 11 %d o d:lavabo_sale ; 9 %d e t3_caisse_pieges" % (z(1), z(2), z(4)))
    # ------------------------------------------------------------------ paliers : bureau du surveillant, tuyaux, histoire de la mutinerie
    meubler(v, 0, 1, D, """
        1 13 e t3_bureau_police ; 7 1 s casier_militaire ; 6 1 s t3_casier_police ; 7 17 n t1_chariot_menage ; 1 1 s fontaine_eau ; 53 16 o t3_extincteur_chariot ; 50 1 s banc_eglise ; 55 3 o telephone_mural 1 ; 55 5 o telephone_mural 1 ; 51 17 n t2_sacs_poubelle""".replace("51 17 n t2_sacs_poubelle", "51 17 n t1_sacs_poubelle"))
    meubler(v, 0, 1, D, "20 9 s table_renversee ; 23 8 s cartons_eventres ; 30 10 s d:jonchee ; 36 8 s matelas_brule ; 40 9 e chaise_bois_renversee ; 26 9 s papiers_au_sol".replace("30 10 s d:jonchee ; ", ""))
    for x in (10, 20, 30, 40, 50):                                       # grosses lampes au milieu du vide, au bout de longues chaînes
        y = next((k for k in range(9, 22) if v.lire(x, k, z(9)) > 1), 0)
        if y > 9 and x != 30:
            v.boite(x, 8, z(9), x, y - 1, z(9), "chain[axis=y]"); v.pose(x, 7, z(9), "d:lampe_suspendue[taille=grand]")
    for y in Y:
        for x in (4, L - 5):
            v.meuble(x, y + 3, z(9), "neon_plafonnier" if y != 4 else "neon_decroche", "east") if v.lire(x, y + 4, z(9)) > 1 and v.lire(x, y + 3, z(9)) == 1 else None
    hors_circulation(v, 1, 12, z(1), L - 2, 20, z(17))
    reglettes(v, L, Y, z)
    eclairer(v)


def decombres(v, alea, x0, x1, z0, z1, etages):
    """Ce que l'effondrement a laissé dans les étages restés debout : serré contre le trou (x0), puis de moins en moins vers x1. Les murs, les sols et les plafonds gardent chacun
    leur seule matière : seuls des gravats, une mince couche de gravillon au bord du trou et des fers tordus disent ce qui s'est passé."""
    from _degats import genre
    n = bruit(v, (v.p, v.l), 3.0)
    for y in (k + 1 for k in etages):
        for z in range(z0, z1 + 1):
            for x in range(x0, x1 + 1):
                if v.lire(x, y, z) != 1 or genre(v.lire(x, y - 1, z)) != "plein":
                    continue
                d = (x - x0) / (x1 - x0) + 0.16 * n[z, x]                # 0 : au bord du trou ; 1 : plus rien
                u = alea.random()
                if d < 0.16 and u < 0.6 or d < 0.34 and u < 0.26 or d < 0.55 and u < 0.07:
                    v.pose(x, y, z, "d:gravats[taille=%s]" % ("grand" if d < 0.16 and u < 0.3 and z0 + 6 <= z <= z1 - 6 else "moyen" if d < 0.34 else "petit"))
                elif d < 0.30:
                    v.pose(x, y, z, "d:couche_gravier[niveau=%d]" % (2 if d < 0.14 else 1))
    # fers à béton tordus et câbles, au bord cassé de chaque plancher
    for y in (4, 8, 12):
        for z in range(z0, z1 + 1):
            x = next((k for k in range(x0 - 4, x0 + 8) if genre(v.lire(k, y, z)) == "plein"), None)
            if x is None or v.lire(x - 1, y, z) != 1:
                continue
            u = alea.random()
            if u < 0.5:
                v.pose(x - 1, y, z, "chain[axis=x]")
                if u < 0.2 and v.lire(x - 2, y, z) == 1:
                    v.pose(x - 2, y, z, "chain[axis=x]")
            if u > 0.8 and v.lire(x, y - 1, z) == 1:
                v.pose(x, y - 1, z, "d:cables_pendants")


@batiment("prison_aile_b", "militaire", (53, 20, 25), niveau=4, zones=("prison",), cave=4, unique=True, variantes=1,
          note="aile de béton des années 70 : 54 cellules sur trois niveaux ; le bout ouest s'est effondré sur trois étages pendant la mutinerie")
def prison_aile_b(v, alea, o):
    n, D = 9, 2

    def fronts(v, x, y, z, f, k, niv):
        v.boite(x, y, z, x + 2, y + 2, z, HAUT); v.boite(x, y, z, x + 2, y, z, BAS)
        v.pose(x + 2, y + 1, z, "iron_bars")                             # un guichet grillagé à côté de la porte pleine
        v.porte(x + 1, y, z, "d:cellule_door", f, "left", ouverte=alea.random() < 0.7)
    L, Y, z = corps(v, alea, n, fronts, D, plancher_coursive="smooth_stone")
    # ------------------------------------------------------------------ murs de béton banché, bandeaux de plancher, lames verticales, fenêtres en longueur
    for zz in (0, 18):
        v.boite(0, 1, z(zz), L - 1, 13, z(zz), BET)
    for x in (0, L - 1):
        v.boite(x, 1, z(0), x, 13, z(18), BET)
    for y in (4, 8, 12):
        for zz in (0, 18):
            v.boite(0, y, z(zz), L - 1, y, z(zz), LISSE)
    for k in range(n + 1):
        x = 8 + 4 * k
        for zz in (-1, 19):
            v.boite(x, -3, z(zz), x, 13, z(zz), BET)
    for zz in (-1, 19):                                                  # casquette au-dessus des fenêtres de chaque niveau
        for y in (4, 8, 12):
            for x in range(8, 8 + 4 * n + 1):
                if v.lire(x, y, z(zz)) == 0:
                    v.pose(x, y, z(zz), "smooth_stone_slab[type=bottom]")
    for y in Y:
        for k in range(n):
            x = 9 + 4 * k
            for zz in (0, 18):
                v.boite(x, y + 3, z(zz), x + 1, y + 3, z(zz), "iron_bars")
    for y in Y:                                                          # lames de verre des paliers, aux deux bouts
        for x in (3, 5, L - 6, L - 4):
            for zz in (0, 18):
                if v.lire(x, y + 1, z(zz)) > 1:
                    v.boite(x, y + 1, z(zz), x, y + 2, z(zz), "glass_pane")
    # toit-terrasse : gravier, acrotère, trois lanterneaux au-dessus du vide
    v.boite(1, 12, z(1), L - 2, 12, z(17), BET); v.boite(1, 13, z(1), L - 2, 13, z(17), "gravel")
    v.murs(0, 14, z(0), L - 1, 14, z(18), LISSE)
    for x0 in (12, 23, 34):
        v.vide(x0, 12, z(8), x0 + 5, 13, z(10)); v.murs(x0 - 1, 12, z(7), x0 + 6, 14, z(11), BET); v.boite(x0, 14, z(8), x0 + 5, 14, z(10), "d:verriere")
    engin(v, 46, 14, z(4), "grand_groupe_ventilation", "s"); v.pose(46, 14, z(13), "d:groupe_ventilation"); v.pose(48, 14, z(13), "d:groupe_ventilation")
    escaliers(v, L, z); coursives(v, L, Y, z)
    v.porte(0, 1, z(9), "b:metal_door", "west"); v.entree(-1 + 0, z(9), "west", principale=False)
    for y in (1, 5):
        v.vide(L - 1, y, z(8), L - 1, y + 2, z(10))
        for zz in (8, 10):
            v.boite(L - 1, y, z(zz), L - 1, y + 2, z(zz), BAR)
        v.pose(L - 1, y + 2, z(9), BAR)
        v.porte(L - 1, y, z(9), "d:porte_grille", "east", ouverte=True)
    v.entree(L - 1, z(9), "east")
    # ------------------------------------------------------------------ cellules
    genres = ["superpose", "saccagee", "brulee", "vide", "superpose", "murale", "brulee"]
    b = list(BUTIN) * 3 + ["t4_caisse_munitions_bois", "t4_gilets_pare_balles", "t3_boucliers", "t4_sac_infirmier"]
    alea.shuffle(b)
    m = 0
    for iy, y in enumerate(Y):
        for k in range(n):
            for zz, f in ((4, "south"), (14, "north")):
                g = genres[int(alea.integers(0, len(genres)))] if k > 3 else ("vide", "brulee")[int(alea.integers(0, 2))]
                but = None
                if (k * 3 + iy * 4 + (f == "north") * 2) % 7 in (0, 2, 5):
                    but = b[m]; m += 1
                meubler_cellule(v, y + 1, f, 9 + 4 * k, z(zz), 4, g, but, miroir=k % 2 == 1)
    # ------------------------------------------------------------------ la mutinerie : barricade devant la rotonde, matelas brûlés, grille tordue
    meubler(v, 0, 1, D, """
        43 7 o table_renversee ; 43 11 o table_renversee ; 44 6 n casier_militaire_tombe ; 44 12 s t3_classeur_tombe ; 41 8 s matelas_brule ; 38 10 e chaise_bois_renversee ; 46 14 e t3_boucliers ; 47 15 n t4_caisse_fumigenes
        50 1 s t3_casier_police ; 49 1 s t3_casier_militaire_ouvert ; 50 17 n t3_extincteurs ; 46 17 n t1_sacs_poubelle ; 34 9 s papiers_au_sol ; 30 8 s cartons_eventres ; 27 10 s matelas_brule ; 22 9 s t3_sac_secours ; 45 1 s banc_eglise""")
    import _degats as G
    G.toit_effondre(v, 1, z(1), 13, z(17), vers="west", matiere=BET)
    G.mur_ouvert(v, 5, 5, z(18), "south", largeur=6, hauteur=5, matiere=BET)
    decombres(v, alea, 12, 30, z(1), z(17), Y)
    if v.lire(24, 12, z(8)) > 1 and v.lire(24, 11, z(8)) == 1:
        v.pose(24, 11, z(8), "d:cables_pendants")
    for y in Y:
        x = L - 5
        if v.lire(x, y + 4, z(9)) > 1 and v.lire(x, y + 3, z(9)) == 1:
            v.meuble(x, y + 3, z(9), "neon_plafonnier" if y != 8 else "neon_decroche", "east")
    for x in (22, 32, 42):
        y = next((k for k in range(9, 18) if v.lire(x, k, z(9)) > 1), 0)
        if y > 9 and v.lire(x, 7, z(9)) == 1:
            v.boite(x, 8, z(9), x, y - 1, z(9), "chain[axis=y]"); v.pose(x, 7, z(9), "d:lampe_suspendue[taille=grand]")
    reglettes(v, L, Y, z)
    eclairer(v)
