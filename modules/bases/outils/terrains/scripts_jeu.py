"""Écrit les scripts du « Vrai jeu automatique » pour les bâtiments en modèle 3D des terrains de clan : outils/capture/scripts/ci_bases3d_vues.json (photos)
et ci_bases3d_fps.json (images par seconde). Les bases sont montrées par /terrain vitrine, leurs portes et fenêtres par /terrain ouvrants.

    python modules/bases/outils/terrains/scripts_jeu.py"""
import json
from pathlib import Path

RACINE = Path(__file__).resolve().parents[4]
FICHES = RACINE / "modules/bases/src/serveur/resources/data/crac/terrains"
SCRIPTS = RACINE / "outils/capture/scripts"
SOL = -61                                                                                 # dernière couche du monde plat : y 0 du terrain
CX, CZ = 400, 400
YEUX = 1.62


def lieu(x, y, z):
    """Repère du terrain (entrée au sud) -> monde, pour le terrain des photos."""
    return (CX - 15 + x, SOL + y, CZ - 15 + z)


def dans(nom, cote=None):
    """Repère de la fiche d'un bâtiment -> repère du terrain."""
    f = json.loads((FICHES / (nom + ".json")).read_text(encoding="utf8"))
    o, t = f["origine"], f["taille"]
    if cote is None:
        return lambda x, y, z: lieu(o[0] + x, o[1] + y, o[2] + z)
    o = o[cote]
    tour = {90: lambda x, z: (t[2] - z, x), 270: lambda x, z: (z, t[0] - x)}[f["rotation"][cote]]
    return lambda x, y, z: lieu(o[0] + tour(x, z)[0], o[1] + y, o[2] + tour(x, z)[1])


def console(l):
    return [{"console": c} for c in l]


def creer(nom, x, z):
    return console(["execute positioned %d %d %d rotated 0 0 run terrain creer %s confirmer" % (x, SOL + 1, z, nom)])


def vitrine(nom, maison, cloture, gauche="rien", droite="rien", meuble=False):
    return console(["terrain vitrine %s %d %d %s %s%s" % (nom, maison, cloture, gauche, droite, " meuble" if meuble else "")])


def debut(x, y, z):
    return [*console(["rg flag __global__ -w dayz_map passthrough allow", "rg flag __global__ -w dayz_map build allow", "gamerule doDaylightCycle false", "gamerule doMobSpawning false", "time set 5000", "weather clear",
                      "gamemode spectator @j", "tp @j %s %s %s 0 0" % (x, y, z)]),
            {"vue": 10}, {"fov": 70}, {"attendre": 80}, {"fermer": True}, {"cacher_hud": True}]


def ecrire(nom, script):
    script["options"] = {"monde": "plat", "difficulte": "peaceful", **script["options"], "reglages": {"crac-bases.toml": {"systeme": '"TERRAINS"'}}}
    (SCRIPTS / nom).write_text(json.dumps(script, ensure_ascii=False, indent=1) + "\n", encoding="utf8", newline="\n")


def vues():
    e = debut(400, -57, 430) + creer("t1", CX, CZ) + vitrine("t1", 2, 2, "garage", "garage", True) + [{"attendre": 260}]

    def photo(nom, de, vers, fov=70, attendre=30):
        """{de} : les yeux ; {vers} : le point regardé."""
        e.extend([{"fov": fov}, {"console": "tp @j %.2f %.2f %.2f" % (de[0], de[1] - YEUX, de[2])}, {"attendre": attendre}, {"viser": [round(v, 2) for v in vers]},
                  {"attendre": 15}, {"fermer": True}, {"capture": nom}])

    def ouvrants(etat, attendre=20):
        e.extend(console(["terrain ouvrants t1 %d" % etat]) + [{"attendre": attendre}])

    m, g, d = dans("maison_2"), dans("garage", "gauche"), dans("garage", "droite")
    # maison 2, dehors
    photo("01_maison_devant", m(10.5, 3.8, 20.5), m(7, 3, 9), attendre=60)
    photo("02_maison_galerie", m(4, 3.7, 16.5), m(7.5, 3, 10))
    photo("03_maison_derriere", m(-5.5, 4.5, -1.2), m(6, 3, 5))
    photo("04_maison_cote", m(19, 4, 8), m(12, 3, 5))
    # chaque pièce, meublée, stores levés
    ouvrants(1)
    photo("10_sejour", m(8.6, 3.7, 9.6), m(1, 2.7, 6.2), fov=80)
    photo("11_cuisine", m(6.2, 3.7, 9.6), m(3, 2.9, 5), fov=80)
    photo("12_coin_du_coeur", m(3, 3.7, 9), m(8, 2.7, 5), fov=80)
    photo("13_chambre", m(5.6, 3.7, 4.6), m(1.3, 2.6, 1.3), fov=80)
    photo("14_salle_de_bains", m(8.6, 3.7, 4.7), m(6.6, 2.6, 1.2), fov=80)
    photo("15_atelier", m(9.7, 3.7, 9.7), m(13.2, 2.8, 5), fov=80)
    photo("16_reserve", m(10.4, 3.7, 4.8), m(12.6, 2.9, 1), fov=80)
    # la fenêtre du séjour, dans ses trois états
    for i, etat in enumerate(("fermee", "store_leve", "ouverte")):
        ouvrants(i)
        photo("2%d_fenetre_%s_dedans" % (i, etat), m(4, 3.6, 7.3), m(4, 3.4, 10.5))
        photo("2%d_fenetre_%s_dehors" % (i, etat), m(4.6, 3.6, 13.4), m(4, 3.4, 10.5))
    photo("23_salle_de_bains_ouverte", m(7.5, 3.6, 4), m(7.5, 3.5, 0), attendre=20)
    photo("24_porte_ouverte", m(7.5, 3.6, 14), m(7.5, 3, 9))
    photo("25_reserve_store_et_fenetre", m(12.5, 3.6, 8.6), m(14.5, 3.5, 7))
    # garages
    for nom, r in (("gauche", g), ("droite", d)):
        ouvrants(0, 80)
        photo("30_garage_%s_ferme" % nom, r(8.5, 3.2, 17.5), r(4.5, 2, 9))
        photo("31_garage_%s_cote" % nom, r(15, 3.2, 12), r(8.5, 2, 5))
        ouvrants(2)
        photo("32_garage_%s_ouvert" % nom, r(6, 2.8, 17.5), r(4.3, 1.8, 5))
        photo("33_garage_%s_dedans" % nom, r(1.6, 2.8, 2.2), r(6, 1.6, 9.5), fov=80)
        photo("34_garage_%s_fond" % nom, r(4.5, 2.8, 8.8), r(4.5, 1.8, 1), fov=80)
        # une vraie voiture, conduite depuis la cour jusqu'au fond du garage
        bord = -1 if nom == "gauche" else 1
        modele = "fourgon" if nom == "gauche" else "buggy"
        e.extend(console(["op @j", "gamemode creative @j", "tp @j %.1f -60 406.5 %d 30" % (400.5 - 4.5 * bord, -90 * bord), "clear @j", "vehicules donner @j %s" % modele])
                 + [{"case": 0}, {"attendre": 40}, {"regard": [-90 * bord, 30]}, {"attendre": 10}, {"bloc": [400 - bord, -61, 406]}, {"attendre": 40}]
                 + console(["clear @j", "deop @j", "gamemode survival @j", "effect give @j minecraft:resistance 600 4 true", "tp @j 400.5 -60 411.5 180 0"])
                 + [{"attendre": 60}, {"plein": 50, "vehicule": modele, "cote": "gauche"}, {"attendre": 10}, {"monter": modele, "cote": "gauche"}, {"attendre": 60},
                    {"capture": "34_garage_%s_conduite" % nom}, {"maintenir": "key.ywzj_vehicle.forward.desc", "ticks": 90}, {"attendre": 60}, {"position": "en route"},
                    {"capture": "34_garage_%s_conduite_2" % nom}, {"attendre": 30}, {"maintenir": "key.ywzj_vehicle.backward.desc", "ticks": 14}, {"attendre": 20}, {"position": "garé"}, {"capture": "34_garage_%s_conduite_3" % nom}, {"entites": "voiture_" + nom, "rayon": 12}, {"descendre": True},
                    {"attendre": 20}, {"position": "sorti_" + nom}]
                 + console(["gamemode spectator @j", "clear @j"]))
        photo("35_garage_%s_voiture" % nom, r(6.5, 2.8, 17), r(4.3, 1.8, 5))
        photo("36_garage_%s_voiture_dedans" % nom, r(1.5, 2.9, 1.8), r(5, 1.6, 7), fov=80)
        ouvrants(0, 80)
        photo("37_garage_%s_referme" % nom, r(1.5, 2.9, 1.8), r(5, 1.6, 9), fov=80)
    # les quatre clôtures, portail fermé puis ouvert
    for n, nom in enumerate(("bois", "grillage", "tole", "beton"), 1):
        e.extend(vitrine("t1", 2, n, "garage", "garage", True) + [{"attendre": 200}])
        photo("4%d_cloture_%s_ferme" % (n, nom), lieu(11, 3, 38), lieu(16, 2.3, 30), attendre=40)
        ouvrants(2)
        photo("4%d_cloture_%s_ouvert" % (n, nom), lieu(11, 3, 38), lieu(16, 2.3, 30))
        photo("4%d_cloture_%s_dedans" % (n, nom), lieu(19, 2.8, 24), lieu(15, 2, 30))
        ouvrants(0, 80)
        photo("4%d_cloture_%s_coin" % (n, nom), lieu(36, 4, 38), lieu(27, 2.5, 27))
    # le terrain entier
    photo("50_terrain_dessus", lieu(15.5, 34, 15.6), lieu(15.5, 0, 15.5), attendre=60)
    photo("51_terrain_trois_quarts", lieu(37, 19, 44), lieu(15, 1, 14))
    photo("52_terrain_derriere", lieu(-6, 17, -12), lieu(15, 1, 14))
    # le dedans est-il là dès que la porte s'ouvre, à 14 blocs, puis en approchant ? Une image par tick
    photo("60_avant", m(7.5, 3.6, 25), m(7.5, 3, 9), fov=30, attendre=120)
    e.extend(console(["terrain ouvrants t1 2"]))
    for i in range(14):
        e.extend([{"attendre": 1}, {"capture": "60_ouvre_%02d" % i}])
    e.append({"attendre": 20})
    photo("60_ouvre_fin", m(7.5, 3.6, 25), m(7.5, 3, 9), fov=30)
    ouvrants(0, 100)
    # de loin, puis la nuit
    for k in (40, 80, 120):
        photo("7_loin_%03d" % k, lieu(20, 5, 30 + k), lieu(15, 3, 12), attendre=120)
        photo("7_loin_%03d_zoom" % k, lieu(20, 5, 30 + k), lieu(15, 3, 12), fov=30)
    e.extend(console(["time set 18000"]))
    ouvrants(1, 60)
    photo("80_nuit_devant", m(10.5, 3.8, 20.5), m(7, 3, 9), attendre=60)
    photo("81_nuit_sejour", m(8.6, 3.7, 9.6), m(1, 2.7, 6.2), fov=80)
    ouvrants(2, 40)
    photo("82_nuit_porte_ouverte", m(4, 3.7, 16.5), m(7.5, 3, 10))
    photo("83_nuit_garage", g(6, 2.8, 17.5), g(4.3, 1.8, 5))
    e.append({"fin": True})
    ecrire("ci_bases3d_vues.json", {"_lisez_moi": ["Bâtiments en modèle 3D des terrains de clan (02/01) : maison 2 dehors, chaque pièce meublée, fenêtre dans ses trois états, garages à gauche et à",
                                                   "droite avec une vraie voiture, les quatre clôtures portail fermé et ouvert, terrain entier, une image par tick quand la porte s'ouvre, de loin, de nuit.",
                                                   "Écrit par modules/bases/outils/terrains/scripts_jeu.py."],
                                    "options": {"vue": 10, "largeur": 1600}, "depart": 120, "etapes": e})


MODES = [("sans", None), ("caravane_grillage", (1, 2)), ("maison_1", (1, 0)), ("bois", (1, 1)), ("tole", (1, 3)), ("beton", (1, 4)), ("maison_2", (2, 0)),
         ("sans_2", None), ("maison_2_garages", (2, 0, "garage", "garage")), ("complet", (2, 4, "garage", "garage", True)), ("complet_dedans", 1)]


def fps():
    centres = [(400 + dx, 400 - dz) for dz in (0, 34, 68) for dx in (-51, -17, 17, 51)]
    noms = ["b%d" % i for i in range(12)]
    devant = (417, 400)                                                                       # le terrain montré seul : juste devant le joueur
    un = noms[centres.index(devant)]
    lieux = {"pres": ((418.5, -59, 420), (416, -58.5, 400)), "loin": ((400, -54, 462), (400, -60, 380))}
    e = debut(418, -59, 420) + console(["scoreboard objectives add essai dummy"]) + [{"illimite": True}]

    def mesures(mode, tour):
        for cle, (de, vers) in lieux.items():
            e.extend([{"console": "tp @j %s %s %s" % de}, {"attendre": 300 if "boucle" in mode else 100}, {"viser": list(vers)}, {"attendre": 20}])
            if tour == 1:
                e.extend([{"capture": "%s_%s" % (cle, mode)}, {"legers": "%s_%s" % (cle, mode)}])
            e.extend([{"mesurer": "%s__%s_%d" % (cle, mode, tour), "secondes": 9}, {"peindre": False}, {"mesurer": "cpu_%s__%s_%d" % (cle, mode, tour), "secondes": 6},
                      {"peindre": True}])

    def vider(l):
        e.extend(console(["terrain supprimer %s confirmer" % n for n, c in l]) + [{"attendre": 200}]
                 + console(["fill %d %d %d %d %d %d minecraft:grass_block" % (x - 16, SOL, z - 16, x + 16, SOL, z + 16) for n, (x, z) in l]) + [{"attendre": 40}])

    for tour in (1, 2):
        la = False
        for mode, quoi in MODES:
            if quoi is None:
                if la:
                    vider([(un, devant)])
                la = False
            elif quoi == 1:
                e.extend(console(["terrain ouvrants %s 1" % un]) + [{"attendre": 80}])
            else:
                if not la:
                    e.extend(creer(un, *devant))
                    la = True
                e.extend(vitrine(un, *quoi) + [{"attendre": 200}])
            mesures(mode, tour)
        e.extend(console(["scoreboard players set mode essai 1"]))
        mesures("complet_boucle", tour)
        e.extend(console(["scoreboard players set mode essai 0"]))
        for i, (n, c) in enumerate(zip(noms, centres)):
            if c != devant:
                e.extend(creer(n, *c))
            e.extend(vitrine(n, 1 + i % 2, 1 + i % 4, "garage" if i % 3 else "rien", "garage" if i % 3 == 1 else "rien", True))
        e.append({"attendre": 600})
        mesures("douze", tour)
        vider(list(zip(noms, centres)))
    mesures("sans", 3)
    e.append({"fin": True})
    fichiers = {"dayz_map/datapacks/essai/pack.mcmeta": {"pack": {"pack_format": 15, "description": "portes et fenetres en boucle"}},
                "dayz_map/datapacks/essai/data/essai/functions/tic.mcfunction": "\n".join([
                    "scoreboard players add t essai 1", "execute if score t essai matches 20.. run scoreboard players set t essai 0",
                    "execute if score mode essai matches 1 if score t essai matches 0 run terrain ouvrants %s 2" % un,           # Mohist ne connaît pas « function » dans une fonction
                    "execute if score mode essai matches 1 if score t essai matches 10 run terrain ouvrants %s 0" % un]) + "\n",
                "dayz_map/datapacks/essai/data/minecraft/tags/functions/tick.json": {"values": ["essai:tic"]}}
    ecrire("ci_bases3d_fps.json", {"_lisez_moi": [
        "Bâtiments en modèle 3D des terrains de clan (02/01), « zéro lag » : même partie, même endroit, alterné deux fois, de près (20 blocs) et de loin (60 à 130) : rien posé",
        "(« sans », trois fois), caravane et grillage, la caravane seule puis avec chaque clôture, la maison 2 seule, avec ses deux garages, un terrain complet et meublé (dedans",
        "caché), le même stores levés (« complet_dedans » : dedans dessiné), ses ouvrants manœuvrés deux fois par seconde (« complet_boucle », bien plus qu'en vrai), douze terrains",
        "mélangés. Lignes « cpu_ » : sans rien peindre, à comparer entre elles. Écrit par modules/bases/outils/terrains/scripts_jeu.py."],
        "options": {"vue": 10, "largeur": 1600, "fichiers": fichiers}, "depart": 120, "etapes": e})


vues()
fps()
