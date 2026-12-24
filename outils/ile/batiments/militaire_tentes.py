"""Tentes militaires (kaki ou blanches), hélicoptère posé ; crash d'hélicoptère."""
from _militaire import *  # noqa: F401,F403
from _militaire import batiment, avec, coin, arche, pignon, profil, lampes, sacs, abimer, disque, alea_choix  # noqa: F401
import _militaire_avions as AV
import _militaire_tentes as TT
from _grands import poser_grand
import math

VUES = {"militaire_tente_tunnel": [("Dedans", 7.5, 2.62, 17.4, 180, 4), ("Le fond", 4.4, 2.62, 4.4, 320, 6)], "militaire_tente_carree": [("Dedans", 6.4, 2.62, 8.4, 160, 8)],
        "poste_crash_helico": [("L'épave", 6.0, 2.8, 30.0, 220, 10), ("Le flanc", 20.5, 2.8, 23.0, 90, 12), ("La traînée", 26.0, 3.2, 3.0, 35, 8)]}


@batiment("militaire_tente_tunnel", "militaire", (15, 9, 22), niveau=4, zones=("base_sentinelle", "aerodrome"), cave=1, variantes=4,
          note="tente tunnel de 9 x 16 : dortoir, poste de commandement, infirmerie ou magasin selon la variante ; option toile=blanche pour le camp de l'ONU")
def militaire_tente_tunnel(v, alea, o):
    TT.tente_tunnel(v, alea, o)


@batiment("militaire_tente_carree", "militaire", (13, 9, 13), niveau=4, zones=("base_sentinelle", "aerodrome"), cave=1, variantes=4, note="tente carrée à toit en pointe, quatre lits ou poste de garde ; option toile=blanche")
def militaire_tente_carree(v, alea, o):
    TT.tente_carree(v, alea, o)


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
    # épave couchée au fond de son trou, nez vers le sud-ouest de la traînée
    for x in range(8, 19):
        for z in range(15, 30):
            if math.hypot((x - 13) / 1.05, (z - 22) / 1.35) < 5.2:
                v.pose(x, 0, z, AIR)
                v.pose(x, -1, z, "coarse_dirt")
    poser_grand(v, 10, 0, 17, "helicoptere_ecrase", "south")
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
                    v.pose(x, 0, z, "coarse_dirt" if q < 0.8 else "dirt")
    # morceaux de tôle semés le long de la traînée
    K_ = "d:carlingue_kaki"
    for x, z in ((24, 6), (25, 6), (25, 7), (23, 10)):
        v.pose(x, 1, z, K_ + "_dalle[type=bottom]")
    for x, z, e in ((6, 12, K_ + "_dalle[type=bottom]"), (7, 12, K_ + "_dalle[type=bottom]"), (18, 13, "d:gravats[taille=petit]"), (19, 9, K_ + "_dalle[type=bottom]"), (5, 24, "d:gravats[taille=petit]"), (22, 18, "d:gravats[taille=moyen]"),
                    (7, 28, K_ + "_dalle[type=bottom]"), (17, 29, "d:gravats[taille=petit]"), (28, 12, "d:gravats[taille=petit]")):
        if v.libre(x, 1, z):
            v.pose(x, 1, z, e)
    # butin : caisses éjectées, deux corps, une caisse rare dans la cabine
    for x, y, z, n, f in ((18, 1, 16, "t5_caisse_optiques", "west"), (18, 1, 20, "t4_caisse_bois_longue", "west"), (8, 1, 18, "t5_caisse_munitions_lourdes", "east"), (20, 1, 23, "t4_caisses_militaires_renversees", "south"), (17, 1, 11, "t4_sac_infirmier", "south"),
                          (21, 1, 15, "t5_sac_parachute", "south"), (9, 1, 28, "t4_loot_militaire_13", "south"), (27, 1, 14, "t4_loot_militaire_14", "west"), (6, 1, 21, "t3_valise_arme", "south"), (24, 1, 20, "t4_caisse_medicale", "west")):
        coin(v, x, y, z, n, f)
    v.entree(19, 26, "south")
    v.entree(6, 16, "west", principale=False)
    v.entree(23, 9, "north", principale=False)
