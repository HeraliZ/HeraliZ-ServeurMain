"""Tentes militaires, kaki ou blanches : dessin partagé par les tentes seules et par les camps."""
from _militaire import *  # noqa: F401,F403
from _militaire import coin, profil, abimer, alea_choix  # noqa: F401

KAKI_T, BLANC_T = "d:bache_kaki", "d:enduit_blanc"


def tente_tunnel(v, alea, o):
    """Tente tunnel de 9 x 16 (volume 15 x 9 x 22, cave 1). o : genre = dortoir, pc, soins ou magasin ; toile = blanche."""
    blanc = o.get("toile") == "blanche"
    T = KAKI_T if not blanc else "d:neige_tassee"
    esc = "d:bache_kaki_escalier" if not blanc else "d:neige_escalier"
    R, H, cx, z0, z1 = 5, 5, 7, 2, 18
    h = profil(R, H, 2.0)
    # plancher de caillebotis, un peu plus grand
    v.boite(cx - R + 1, 0, z0, cx + R - 1, 0, z1, "spruce_planks")
    for z in range(z0, z1 + 1):
        for d in range(-R, R + 1):
            a = abs(d)
            hv = h[a + 1] if a < R else 0
            for y in range(1, h[a] + 1):
                bout = z in (z0, z1)
                if y > hv or y == h[a]:
                    e = T
                    if y == h[a] and hv < y and a:
                        e = "%s[facing=%s,half=bottom]" % (esc, "west" if d > 0 else "east")
                    v.pose(cx + d, y, z, e)
                elif bout:
                    v.pose(cx + d, y, z, T)
                else:
                    v.pose(cx + d, y, z, AIR)
    # entrées : deux pans relevés, au sud et au nord ; arceaux
    for z in (z0, z1):
        v.boite(cx - 1, 1, z, cx + 1, 3, z, AIR)
        v.pose(cx - 2, 3, z, T)
    v.pose(cx - 1, 1, z0, T)
    v.boite(cx - 1, 1, z0, cx - 1, 3, z0, T)
    v.boite(cx - 2, 4, z1 + 1, cx + 2, 4, z1 + 1, "%s[facing=north,half=bottom]" % esc)
    for x in (cx - 2, cx + 2):
        v.boite(x, 1, z1 + 1, x, 3, z1 + 1, "spruce_fence")
    for z in (6, 10, 14):                                            # fenêtres de toile relevées
        for x in (cx - R, cx + R):
            v.pose(x, 2, z, AIR if z != 10 else "iron_bars")
    # sacs de sable au pied, haubans
    for z in range(z0 + 1, z1):
        for x in (cx - R - 1, cx + R + 1):
            if (z * 7 + x) % 5 != 0:
                v.pose(x, 1, z, "c:sacs_sable")
    genre = o.get("genre") or alea_choix(v, ["dortoir", "pc", "soins", "magasin"])
    g, d_ = cx - R + 1, cx + R - 1
    if genre == "dortoir":
        for z in (4, 7, 12, 15):
            coin(v, g, 1, z, "d:lit_camp_militaire", "east")
            coin(v, d_, 1, z, "d:lit_camp_militaire" if z != 12 else "t4_lit_picot", "west")
        for x, z, n, f in ((g, 5, "t4_cantine", "east"), (d_, 5, "t4_sac_marin", "west"), (g, 13, "t4_casier_militaire_ouvert", "east"), (d_, 16, "t4_paquetage", "west"), (cx, 9, "table_cuisine", "south"), (cx, 10, "chaise_bois", "north"),
                           (g, 9, "t4_sac_a_dos", "east"), (cx - 2, 3, "poubelle_bureau", "south")):
            coin(v, x, 1, z, n, f)
    elif genre == "pc":
        for x, z, n, f in ((cx - 1, 9, "t5_table_tactique", "south"), (cx - 1, 11, "table_tactique", "south"), (g, 4, "t5_poste_commandement", "east"), (g, 7, "t4_poste_radio", "east"), (d_, 4, "t5_sac_radio", "west"), (d_, 6, "t4_bureau_militaire", "west"),
                           (d_ - 1, 6, "chaise_bureau", "east"), (g, 13, "t4_etagere_militaire", "east"), (d_, 12, "t5_caisse_transmissions", "west"), (d_, 15, "t4_porte_cartes", "west"), (cx + 1, 10, "d:chaise_metal", "north")):
            coin(v, x, 1, z, n, f)
    elif genre == "soins":
        for x, z, n, f in ((g, 4, "lit_hopital", "east"), (g, 8, "lit_hopital", "east"), (g, 12, "lit_hopital_renverse", "east"), (d_, 4, "soins4_etagere_medicale", "west"), (d_, 7, "soins3_armoire_pharmacie", "west"), (d_, 9, "t5_table_operations", "west"),
                           (d_, 13, "soins3_cartons_medicaux_eventres", "west"), (d_, 15, "t5_glaciere_vaccins", "west"), (g, 6, "pied_perfusion", "east"), (g, 10, "moniteur_medical", "east"), (cx, 14, "soins3_chariot_soins_renverse", "south")):
            coin(v, x, 1, z, n, f)
    else:
        for x, z, n, f in ((g, 4, "t4_etagere_militaire", "east"), (g, 7, "etagere_militaire", "east"), (g, 10, "t4_etagere_militaire_penchee", "east"), (d_, 4, "t4_etagere_militaire", "west"), (d_, 7, "munitions5_etagere_militaire", "west"),
                           (cx - 1, 12, "t4_etagere_militaire_tombee", "south"), (d_, 11, "t4_caisses_munitions", "west"), (d_, 13, "t4_rations", "west"), (g, 13, "t4_caisse_filet", "east"), (d_, 15, "t4_jerricans", "west"), (g, 16, "t4_caisse_rangers", "east")):
            coin(v, x, 1, z, n, f)
    for z in (6, 13):
        v.pose(cx, h[0] - 1, z, "d:lampe_suspendue[taille=petit]")
    v.entree(cx, z1 + 1, "south")
    v.entree(cx + 1, z0 - 1, "north", principale=False)

    def dechire():
        for z in range(9, 14):
            for x in range(cx + 1, cx + R + 1):
                for y in range(2, 7):
                    if "bache" in v.nom_de(x, y, z) or "neige" in v.nom_de(x, y, z):
                        if (x + y + z) % 4 or z in (10, 11, 12):
                            v.pose(x, y, z, AIR)
    abimer(v, o, dechire)


def tente_carree(v, alea, o):
    """Tente carrée à toit en pointe (volume 13 x 9 x 13, cave 1). o : genre = lits ou garde ; toile = blanche."""
    blanc = o.get("toile") == "blanche"
    T, esc = (KAKI_T, "d:bache_kaki_escalier") if not blanc else ("d:neige_tassee", "d:neige_escalier")
    a, b = 2, 10
    v.boite(a + 1, 0, a + 1, b - 1, 0, b - 1, "spruce_planks")
    v.vide(a + 1, 1, a + 1, b - 1, 4, b - 1)
    v.murs(a, 1, a, b, 2, b, T)
    for k in range(5):                                               # toit en pointe
        x0, x1, y = a - (0 if k else 0) + k, b - k, 3 + k
        if x0 > x1:
            break
        for x in range(x0, x1 + 1):
            for z, f in ((x0, "south"), (x1, "north")):
                v.pose(x, y, z, "%s[facing=%s]" % (esc, f))
                v.pose(z, y, x, "%s[facing=%s]" % (esc, "east" if z == x0 else "west"))
        if x0 == x1:
            v.pose(x0, y, x0, T)
        elif x1 - x0 > 1:
            v.vide(x0 + 1, y, x0 + 1, x1 - 1, y, x1 - 1)
    v.vide(5, 1, b, 7, 2, b)
    v.vide(6, 1, a, 6, 2, a)
    v.boite(6, 1, 6, 6, 5, 6, "spruce_fence")
    v.pose(6, 4, 5, "d:lampe_suspendue[taille=petit]")
    for x, z in ((1, 1), (11, 1), (1, 11), (11, 11)):
        v.pose(x, 1, z, "spruce_fence")
    g = o.get("genre") or alea_choix(v, ["lits", "garde"])
    l = ((3, 4, "d:lit_camp_militaire", "east"), (3, 8, "d:lit_camp_militaire", "east"), (9, 4, "t4_lit_picot", "west"), (9, 8, "d:lit_camp_militaire", "west"), (3, 6, "t4_cantine_ouverte", "east"), (9, 7, "t4_sac_marin", "west"), (4, 3, "t4_casier_militaire", "south"),
         (8, 9, "t4_paquetage", "north")) if g == "lits" else ((3, 4, "t4_bureau_militaire", "east"), (4, 5, "chaise_bureau", "west"), (3, 7, "t4_ratelier_campagne", "east"), (9, 4, "t4_etagere_militaire", "west"), (9, 7, "t4_caisse_munitions_bois", "west"),
                                                              (4, 9, "t4_rations", "north"), (8, 9, "t4_sac_eau", "north"))
    for x, z, n, f in l:
        coin(v, x, 1, z, n, f)
    v.entree(6, b + 1, "south")
    v.entree(6, a - 1, "north", principale=False)
