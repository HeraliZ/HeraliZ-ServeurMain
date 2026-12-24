"""Tentes militaires (kaki ou blanches), hélicoptère posé ; crash d'hélicoptère."""
from _militaire import *  # noqa: F401,F403
from _militaire import batiment, avec, coin, arche, pignon, profil, lampes, sacs, abimer, disque, alea_choix  # noqa: F401
import _militaire_avions as AV
import math

VUES = {"militaire_tente_tunnel": [("Dedans", 7.5, 2.62, 17.4, 180, 4), ("Le fond", 4.4, 2.62, 4.4, 320, 6)], "militaire_tente_carree": [("Dedans", 6.4, 2.62, 8.4, 160, 8)],
        "poste_crash_helico": [("L'épave", 5.0, 2.8, 25.0, 215, 6), ("La cabine", 13.0, 2.62, 21.5, 190, 6), ("La queue arrachée", 22.0, 2.62, 8.0, 100, 6)]}
KAKI_T, BLANC_T = "d:bache_kaki", "d:enduit_blanc"


def _toile(o, alea):
    return o.get("toile") or "kaki"


@batiment("militaire_tente_tunnel", "militaire", (15, 9, 22), niveau=4, zones=("base_sentinelle", "aerodrome"), cave=1, variantes=4,
          note="tente tunnel de 9 x 16 : dortoir, poste de commandement, infirmerie ou magasin selon la variante ; option toile=blanche pour le camp de l'ONU")
def militaire_tente_tunnel(v, alea, o):
    blanc = o.get("toile") == "blanche"
    T = "d:panneau_polaire_blanc" if False else ("quartz_block" if False else None)
    T = KAKI_T if not blanc else "quartz_bricks"
    esc = "d:bache_kaki_escalier" if not blanc else "quartz_stairs"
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
                v.pose(x, 1, z, "c:sacs_sable" if blanc is False or z % 3 else "c:sacs_sable")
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
                    if "bache" in v.nom_de(x, y, z) or "quartz" in v.nom_de(x, y, z):
                        if (x + y + z) % 4 or z in (10, 11, 12):
                            v.pose(x, y, z, AIR)
    abimer(v, o, dechire)


@batiment("militaire_tente_carree", "militaire", (13, 9, 13), niveau=4, zones=("base_sentinelle", "aerodrome"), cave=1, variantes=4, note="tente carrée à toit en pointe, quatre lits ou poste de garde ; option toile=blanche")
def militaire_tente_carree(v, alea, o):
    blanc = o.get("toile") == "blanche"
    T, esc = (KAKI_T, "d:bache_kaki_escalier") if not blanc else ("quartz_bricks", "quartz_stairs")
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


@batiment("militaire_helicoptere", "militaire", (21, 10, 27), niveau=5, zones=("base_sentinelle", "aerodrome"), cave=0, unique=False, variantes=2, note="hélicoptère de transport posé, portes ouvertes, soute à fouiller")
def militaire_helicoptere(v, alea, o):
    w = AV.helicoptere("entier")
    v.coller(w, 1, 0, 1)
    v.avis += w.avis
    for x, y, z, n, f in ((9, 2, 12, "t4_sac_infirmier", "south"), (11, 2, 12, "t5_caisse_optiques", "south"), (11, 2, 16, "t4_caisses_munitions", "west"), (13, 1, 21, "t4_jerricans", "south")):
        coin(v, x, y, z, n, f)
    v.entree(6, 14, "west")
    v.entree(14, 14, "east", principale=False)


@batiment("poste_crash_helico", "militaire", (34, 10, 34), niveau=5, zones=(), cave=3, variantes=2, note="crash d'hélicoptère : épave couchée au bout de sa traînée, queue arrachée, pale plantée, caisses éparpillées, deux corps ; à semer dans la campagne")
def poste_crash_helico(v, alea, o):
    v.notes["sol"] = "enterre"
    w = AV.helicoptere("ecrase")
    # épave tournée d'un quart, enfoncée d'un bloc ; brûlée à l'avant
    for y in range(w.h):
        for z in range(w.p):
            for x in range(w.l):
                i = w.lire(x, y, z)
                if i and z >= 6:
                    X, Z = 4 + x, 6 + z
                    v.pose(X, y - 1 if y else 0, Z, i) if y >= 1 else None
    a = v.a
    for x, y, z in ((13, 3, 22), (12, 3, 21), (14, 3, 23), (11, 2, 24), (12, 2, 25), (13, 4, 20), (15, 2, 22)):
        if v.lire(x, y, z) > 1:
            v.pose(x, y, z, "d:panneau_carlingue_brule")
    # traînée : sillon de terre retournée derrière l'épave, cratère, herbe brûlée
    al = v.alea
    for z in range(1, 33):
        for x in range(1, 33):
            t = (z - 2) / 24.0
            c = 24 - 11 * t
            d = abs(x - c) / (1.8 + 2.6 * t) if 0 <= t <= 1.05 else 9
            e = math.hypot(x - 13, z - 22) / 8.0
            if min(d, e) < 1 + al.normal() * 0.12 and v.lire(x, 0, z) in (0, 1):
                q = min(d, e)
                if q < 0.45 and e > 0.75:
                    v.pose(x, 0, z, AIR)
                    v.pose(x, -1, z, "coarse_dirt")
                else:
                    v.pose(x, 0, z, "coarse_dirt" if q < 0.8 else "rooted_dirt" if al.random() < 0.5 else "coarse_dirt")
    # queue arrachée plus loin, pale plantée dans le sol, morceaux de tôle
    K_ = "d:carlingue_kaki"
    for k in range(5):
        v.pose(25 + k // 2, 1, 6 + k, K_)
    for k in range(1, 4):
        v.pose(25, 1 + k, 6, K_ if k < 3 else K_ + "_dalle[type=bottom]")
    v.pose(24, 2, 6, K_ + "_dalle[type=bottom]")
    v.pose(26, 2, 6, K_ + "_dalle[type=bottom]")
    v.pose(25, 2, 7, K_ + "_escalier[facing=north]")
    for k in range(6):
        v.pose(20 + k // 2, 1 + k // 2, 27, "polished_deepslate_slab[type=%s]" % ("top" if k % 2 else "bottom")) if k < 5 else None
    for x, z, e in ((6, 12, K_ + "_dalle[type=bottom]"), (7, 12, K_ + "_dalle[type=bottom]"), (18, 13, "d:gravats[taille=petit]"), (19, 9, K_ + "_dalle[type=bottom]"), (5, 24, "d:gravats[taille=petit]"), (22, 18, "d:gravats[taille=moyen]"),
                    (7, 28, K_ + "_dalle[type=bottom]"), (17, 29, "d:gravats[taille=petit]"), (28, 12, "d:gravats[taille=petit]")):
        if v.libre(x, 1, z):
            v.pose(x, 1, z, e)
    # butin : caisses éjectées, deux corps, une caisse rare dans la cabine
    for x, y, z, n, f in ((13, 1, 18, "t5_caisse_optiques", "south"), (18, 1, 20, "t4_caisse_bois_longue", "west"), (8, 1, 18, "t5_caisse_munitions_lourdes", "east"), (20, 1, 23, "t4_caisses_militaires_renversees", "south"), (17, 1, 11, "t4_sac_infirmier", "south"),
                          (21, 1, 15, "t5_sac_parachute", "south"), (9, 1, 28, "t4_loot_militaire_13", "south"), (27, 1, 14, "t4_loot_militaire_14", "west"), (6, 1, 21, "t3_valise_arme", "south"), (24, 1, 20, "t4_caisse_medicale", "west")):
        coin(v, x, y, z, n, f)
    v.entree(19, 26, "south")
    v.entree(6, 16, "west", principale=False)
    v.entree(23, 9, "north", principale=False)
