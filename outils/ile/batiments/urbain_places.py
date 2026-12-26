"""Au milieu des places et des parcs : fontaine, monument, kiosque à musique, poste de secours abandonné, camp de réfugiés."""
import math

from registre import batiment

TOUTES = ("clairval", "tcherno", "valmont", "marbois", "belcourt", "port")


@batiment("urbain_fontaine", "petit", (11, 9, 11), niveau=1, zones=TOUTES, cave=2, variantes=2, note="fontaine de place : bassin rond, vasque sur fût, eau verdie")
def fontaine(v, al, o):
    c = 5
    for z in range(11):
        for x in range(11):
            d = math.hypot(x - c, z - c)
            if d <= 5.3:
                v.pose(x, 0, z, "stone_bricks")
                v.pose(x, -1, z, "stone_bricks")
            if 3.6 < d <= 4.6:
                v.pose(x, 1, z, "stone_bricks")
                v.pose(x, 2, z, "stone_brick_slab[type=bottom]")
            elif d <= 3.6:
                v.pose(x, 0, z, "mossy_stone_bricks")
                v.pose(x, 1, z, "water")
    v.boite(c, 1, c, c, 4, c, "polished_andesite")
    v.pose(c, 1, c, "stone_bricks")
    for dx, dz, f in ((1, 0, "west"), (-1, 0, "east"), (0, 1, "north"), (0, -1, "south")):
        v.pose(c + dx, 4, c + dz, "stone_brick_stairs[facing=%s,half=top]" % f)
    v.boite(c - 1, 5, c - 1, c + 1, 5, c + 1, "stone_brick_slab[type=bottom]")
    v.pose(c, 5, c, "stone_bricks")
    v.pose(c, 6, c, "stone_brick_wall")
    v.pose(c, 7, c, "stone_brick_slab[type=bottom]")
    for x, z in ((c - 1, c - 1), (c + 1, c + 1), (c - 1, c + 1), (c + 1, c - 1)):
        v.pose(x, 1, z, "water")
    v.entree(5, 10)
    if al.random() < .5:
        v.conteneur(9, 1, 9, "t2_seau", "south") if v.libre(9, 1, 9) else None


@batiment("urbain_monument", "petit", (9, 13, 9), niveau=1, zones=TOUTES, cave=2, variantes=2, note="monument : obélisque sur trois marches, bornes et chaînes, gerbes fanées")
def monument(v, al, o):
    v.boite(0, -1, 0, 8, 0, 8, "stone_bricks")
    v.boite(2, 1, 2, 6, 1, 6, "stone_bricks")
    for k in range(2, 7):
        v.pose(k, 1, 6, "stone_brick_stairs[facing=north,half=bottom]")
        v.pose(k, 1, 2, "stone_brick_stairs[facing=south,half=bottom]")
        v.pose(2, 1, k, "stone_brick_stairs[facing=east,half=bottom]")
        v.pose(6, 1, k, "stone_brick_stairs[facing=west,half=bottom]")
    pierre = "quartz_block" if o.get("clair") else "brown_concrete"      # une seule pierre claire du socle à la pointe
    v.boite(3, 2, 3, 5, 3, 5, pierre)
    v.boite(3, 4, 3, 5, 4, 5, "smooth_stone_slab[type=bottom]")
    v.boite(4, 4, 4, 4, 8, 4, pierre)
    for f, x, z in (("south", 4, 3), ("north", 4, 5), ("east", 3, 4), ("west", 5, 4)):      # pied du fût évasé
        v.pose(x, 4, z, "smooth_stone_slab[type=double]" if False else "stone_brick_stairs[facing=%s,half=bottom]" % f)
    v.pose(4, 9, 4, "stone_brick_wall")
    v.pose(4, 10, 4, "stone_brick_wall")
    for x, z in ((0, 0), (8, 0), (0, 8), (8, 8), (4, 0), (0, 4), (8, 4)):
        v.pose(x, 1, z, "stone_brick_wall")
    for x in (1, 2, 3, 5, 6, 7):
        v.pose(x, 1, 0, "d:balustrade_fer")
    for z in (1, 2, 3, 5, 6, 7):
        v.pose(0, 1, z, "d:balustrade_fer")
        v.pose(8, 1, z, "d:balustrade_fer")
    for x in (3, 5):
        v.pose(x, 1, 7, "potted_dead_bush") if al.random() < .6 else v.meuble(x, 1, 7, "jardiniere", "south")
    v.entree(4, 8)


@batiment("urbain_kiosque", "petit", (13, 11, 13), niveau=1, zones=TOUTES, cave=2, variantes=2, note="kiosque à musique : estrade ronde, poteaux de fer, toit pointu")
def kiosque(v, al, o):
    c = 6
    toit = ["d:tuile_grise", "deepslate_tile"][int(al.integers(2))]
    pl = toit if ":" in toit else "deepslate_tiles"
    da = toit + "_dalle" if ":" in toit else toit + "_slab"
    dist = lambda x, z: max(abs(x - c), abs(z - c), (abs(x - c) + abs(z - c)) * .72)  # noqa: E731
    for z in range(13):
        for x in range(13):
            d = dist(x, z)
            if d <= 5.05:
                v.pose(x, 0, z, "stone_bricks")
                v.pose(x, 1, z, "spruce_planks" if d <= 4.1 else "stone_bricks")
                v.vide(x, 2, z, x, 5, z)
            for k in range(5):                                         # toit en gradins
                r0, r1 = 5.9 - k * 1.35, 5.9 - (k + 1) * 1.35
                if r1 < d <= r0:
                    v.pose(x, 6 + k, z, (da + "[type=bottom]") if k == 0 else pl)
                    if k and d > r0 - 1:
                        v.pose(x, 6 + k, z, da + "[type=top]") if False else None
    v.pose(c, 11 - 1, c, "lightning_rod[facing=up]")
    for x, z in ((2, 4), (2, 8), (10, 4), (10, 8), (4, 2), (8, 2), (4, 10), (8, 10)):
        v.boite(x, 2, z, x, 5, z, "d:balustrade_fer")
    for z in range(13):
        for x in range(13):
            d = dist(x, z)
            if 3.9 < d <= 4.6 and v.lire(x, 2, z) == 1 and not (z > 8 and abs(x - c) <= 1):
                v.pose(x, 2, z, "d:balustrade_fer")
    for x in range(c - 1, c + 2):
        v.pose(x, 1, 11, "stone_brick_stairs[facing=north,half=bottom]")
    v.pose(c, 5, c, "d:lampe_suspendue")
    v.meuble(c - 2, 2, c - 1, "chaise_bois_renversee", "south")
    v.meuble(c + 1, 2, c - 2, "chaise_bois", "south")
    v.conteneur(c + 2, 2, c, ["t2_valise", "t2_malle", "t2_sac_randonnee"][int(al.integers(3))], "west")
    v.entree(c, 12)


@batiment("urbain_poste_secours", "petit", (17, 7, 13), niveau=3, zones=TOUTES, cave=1, variantes=2, note="poste de secours abandonné : deux tentes, brancards, barrières, groupe électrogène")
def poste_secours(v, al, o):
    toile = "d:bache_kaki"
    for x0, l in ((1, 7), (9, 7)):
        v.vide(x0, 1, 1, x0 + l - 1, 4, 7)
        for x in range(x0, x0 + l):
            k = min(x - x0, x0 + l - 1 - x)
            h = min(3, 2 + k // 1) if k < 2 else 4 if k >= 3 else 3
            for z in range(1, 8):
                if k == 0:
                    v.boite(x, 1, z, x, 2, z, toile)
                else:
                    v.pose(x, h, z, toile)
        for x in range(x0 + 1, x0 + l - 1):
            for y in range(1, 4):
                if v.lire(x, y, 1) < 2:
                    v.pose(x, y, 1, toile)
        v.pose(x0 + 3, 3, 4, "d:lampe_suspendue")
    v.meuble(2, 1, 3, "lit_hopital", "south")
    v.conteneur(6, 1, 2, "t3_trousse_soins", "south")
    v.conteneur(4, 1, 2, "t3_sac_secours", "south")
    v.meuble(6, 1, 5, "paravent_hopital", "west") or v.meuble(6, 1, 6, "pied_perfusion", "west")
    v.conteneur(10, 1, 2, "t5_etagere_medicale" if False else "soins2_loot_medical_3", "south")
    v.conteneur(12, 1, 2, "t4_caisse_medicale", "south")
    v.meuble(13, 1, 5, "lit_hopital_renverse", "south")
    v.conteneur(10, 1, 6, "t3_brancard", "south")
    for x in (1, 2, 5, 6, 10, 13, 14):
        v.pose(x, 1, 10, "d:barrage_routier[facing=south]") if x % 3 else v.meuble(x, 1, 10, "sacs_sable", "south")
    v.conteneur(8, 1, 9, "t3_caisse_securite_civile", "south")
    v.pose(16, 1, 5, "u:generateur[facing=west]") if v.libre(16, 1, 5) else None
    v.entree(4, 9)
    v.entree(12, 9, principale=False)


@batiment("urbain_refugies", "petit", (19, 6, 15), niveau=2, zones=TOUTES, cave=1, variantes=3, note="camp de réfugiés : tentes, feux dans des fûts, valises, linge")
def refugies(v, al, o):
    p = [(2, 3), (7, 2), (13, 3), (3, 10), (14, 10)]
    for k, (x, z) in enumerate(p):
        if al.random() < .85:
            v.meuble(x, 1, z, "tente_igloo", ["south", "east", "west", "north"][int(al.integers(4))])
    v.pose(9, 1, 7, "c:baril_feu")
    for x, z, f in ((8, 9, "north"), (11, 7, "west"), (7, 6, "east")):
        v.meuble(x, 1, z, "chaise_bois" if al.random() < .6 else "chaise_bois_renversee", f)
    l = ["t2_valise", "t1_valise_ouverte", "t2_sac_randonnee", "t1_tas_vetements", "t2_glaciere", "t2_materiel_camping", "t1_poussette", "nourriture1_loot_nourriture_10"]
    for k, (x, z) in enumerate(((5, 5), (11, 4), (6, 11), (12, 11), (16, 6), (10, 12))):
        v.conteneur(x, 1, z, l[int(al.integers(len(l)))], "south") if v.libre(x, 1, z) else None
    if al.random() < .5:
        v.conteneur(17, 1, 12, "t3_sac_secours", "west")
    v.meuble(15, 1, 13, "corde_linge", "south")
    v.entree(9, 14)


@batiment("urbain_presse", "petit", (7, 7, 7), niveau=1, zones=TOUTES, cave=1, variantes=2, note="kiosque à journaux : guichet ouvert, présentoirs, piles de journaux jaunis")
def presse(v, al, o):
    m = "d:bardage_gris" if al.random() < .5 else "d:lambris_blanc"
    v.boite(1, 0, 1, 5, 0, 5, "stone_bricks")
    v.piece(1, 0, 1, 5, 4, 5, mur=m, sol="spruce_planks")
    for x, z in ((1, 1), (5, 1), (1, 5), (5, 5)):
        v.boite(x, 1, z, x, 3, z, "stripped_dark_oak_log[axis=y]")
    v.vide(2, 1, 5, 4, 3, 5)                                           # guichet au sud
    for x in (2, 3, 4):
        v.pose(x, 1, 5, "dark_oak_slab[type=top]")
    v.porte(3, 1, 1, "dark_oak_door", face="north", ouverte=True)
    v.boite(0, 4, 0, 6, 4, 6, "d:tuile_grise_dalle[type=bottom]")
    v.boite(1, 4, 1, 5, 4, 5, "d:tuile_grise")
    v.boite(2, 5, 2, 4, 5, 4, "d:tuile_grise_dalle[type=bottom]")
    v.pose(3, 5, 3, "d:tuile_grise")
    v.pose(3, 6, 3, "lightning_rod[facing=up]")
    v.vide(2, 1, 2, 4, 3, 4)
    v.conteneur(2, 1, 3, "t1_paquets_journaux", "east")
    v.conteneur(4, 1, 3, "t1_cartons_ecrases", "west")
    v.conteneur(1, 1, 6, "t1_presentoir_journaux", "south")
    v.conteneur(5, 1, 6, "t1_presentoir_journaux", "south")
    v.pose(3, 3, 3, "d:lampe_suspendue")
    v.entree(3, 0, "north")
    v.entree(3, 6, "south", principale=False)


@batiment("urbain_sanisette", "petit", (6, 6, 7), niveau=1, zones=TOUTES, cave=1, variantes=2, note="toilettes publiques en béton, tags, porte battante")
def sanisette(v, al, o):
    v.boite(1, -1, 1, 4, -1, 5, "stone_bricks")
    v.piece(1, 0, 1, 4, 4, 5, mur="d:beton_banche", sol="d:carrelage_blanc", plafond="d:beton_banche")
    v.boite(0, 4, 0, 5, 4, 6, "d:beton_banche_dalle[type=bottom]")
    v.vide(2, 1, 2, 3, 3, 4)
    v.porte(2, 1, 5, "d:porte_sanitaires", face="south", ouverte=al.random() < .6)
    v.meuble(3, 1, 2, "toilettes", "south")
    v.meuble(2, 1, 2, "lavabo_colonne", "south")
    v.pose(3, 3, 1, "iron_bars")
    v.pose(4, 2, 6, "d:tag_mur[facing=south]") if v.libre(4, 2, 6) else None
    v.conteneur(4, 1, 6, "t1_poubelle_metal", "south")
    v.entree(2, 6)
