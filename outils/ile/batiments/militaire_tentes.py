"""Tentes militaires (kaki ou blanches), hélicoptère posé ; crash d'hélicoptère."""
from _militaire import *  # noqa: F401,F403
from _militaire import batiment, coin, taille  # noqa: F401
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
    # ravitaillement interrompu : fûts et pompe à l'arrière, blessé et matériel devant les portes ouvertes
    poser_grand(v, 7, 1, 8, "helicoptere_pose", "south")
    for x, z, n, f in ((5, 14, "t4_caisses_munitions", "west"), (6, 17, "t4_sac_infirmier", "south"), (13, 16, "t5_caisse_optiques", "east"), (14, 12, "t4_jerricans", "south"),
                       (4, 7, "t4_futs", "east"), (6, 6, "pompe_industrielle", "south"), (6, 10, "cables_au_sol", "south"), (4, 19, "brancard_renverse", "south"), (15, 18, "t5_sac_parachute", "south"),
                       (17, 21, "t5_projecteur_campagne", "north"), (12, 21, "papiers_au_sol", "south"), (16, 8, "t3_extincteur_chariot", "west")):
        coin(v, x, 1, z, n, f)
    v.entree(4, 16, "west")
    v.entree(16, 15, "east", principale=False)


@batiment("poste_crash_helico", "militaire", (34, 10, 34), niveau=5, zones=(), cave=3, variantes=2, note="crash d'hélicoptère : épave couchée au bout de sa traînée, queue arrachée, pale plantée, caisses éparpillées, deux corps ; à semer dans la campagne")
def poste_crash_helico(v, alea, o):
    v.notes["sol"] = "enterre"
    miroir = bool(o.get("miroir", alea.integers(2)))                 # la traînée arrive du nord-est ou du nord-ouest
    X = lambda x, l=1: v.l - x - l if miroir else x  # noqa: E731
    F = lambda f: {"east": "west", "west": "east"}.get(f, f) if miroir else f  # noqa: E731
    cx, cz = X(13), 22
    # épave couchée au fond de son trou
    for x in range(cx - 5, cx + 6):
        for z in range(15, 30):
            if math.hypot((x - cx) / 1.05, (z - cz) / 1.35) < 5.2:
                v.pose(x, 0, z, AIR)
                v.pose(x, -1, z, "coarse_dirt")
    poser_grand(v, cx - 3, 0, 17, "helicoptere_ecrase", "south")
    # traînée : sillon de terre retournée derrière l'épave, bourrelet du cratère
    al = v.alea
    for z in range(1, 33):
        for x in range(1, 33):
            t = (z - 2) / 24.0
            d = abs(x - X(24 - 11 * t)) / (1.8 + 2.6 * t) if 0 <= t <= 1.05 else 9
            e = math.hypot(x - cx, z - cz) / 8.0
            if min(d, e) < 1 + al.normal() * 0.12 and v.lire(x, 0, z) in (0, 1):
                q = min(d, e)
                if q < 0.45 and e > 0.75:
                    v.pose(x, 0, z, AIR)
                    v.pose(x, -1, z, "coarse_dirt")
                else:
                    v.pose(x, 0, z, "coarse_dirt" if q < 0.8 else "dirt")
    # morceaux de tôle et gravats semés le long de la traînée
    TO, PG, MG = "d:carlingue_kaki_dalle[type=bottom]", "d:gravats[taille=petit]", "d:gravats[taille=moyen]"
    for x, z, e in ((24, 6, TO), (25, 6, TO), (25, 7, TO), (23, 10, TO), (6, 12, TO), (7, 12, TO), (18, 13, PG), (19, 9, TO), (5, 24, PG), (22, 18, MG), (7, 28, TO), (17, 29, PG), (28, 12, PG)):
        if v.libre(X(x), 1, z):
            v.pose(X(x), 1, z, e)
    # butin : caisses éjectées, deux corps, une valise un peu à l'écart
    for x, z, n, f in ((18, 16, "t5_caisse_optiques", "west"), (18, 20, "t4_caisse_bois_longue", "west"), (8, 18, "t5_caisse_munitions_lourdes", "east"), (20, 23, "t4_caisses_militaires_renversees", "south"), (17, 11, "t4_sac_infirmier", "south"),
                       (21, 15, "t5_sac_parachute", "south"), (9, 28, "t4_loot_militaire_13", "south"), (27, 14, "t4_loot_militaire_14", "west"), (6, 21, "t3_valise_arme", "south"), (24, 20, "t4_caisse_medicale", "west")):
        l = taille(n)
        coin(v, X(x, l[2] if f in ("east", "west") else l[0]), 1, z, n, F(f))
    v.entree(X(19), 26, "south")
    v.entree(X(6), 16, F("west"), principale=False)
    v.entree(X(23), 9, "north", principale=False)
