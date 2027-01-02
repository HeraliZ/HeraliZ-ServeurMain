"""Écrit les scripts du « Vrai jeu automatique » pour les bâtiments en modèle 3D des terrains de clan : outils/capture/scripts/ci_bases3d_vues.json (photos)
et ci_bases3d_fps.json (images par seconde). Les cases des portes et fenêtres viennent des fiches livrées.

    python modules/bases/outils/terrains/scripts_jeu.py"""
import json
from pathlib import Path

RACINE = Path(__file__).resolve().parents[4]
FICHES = RACINE / "modules/bases/src/serveur/resources/data/crac/terrains"
SCRIPTS = RACINE / "outils/capture/scripts"
GAUCHE = {"south": "west", "north": "east", "east": "south", "west": "north"}            # côté de la case principale, pour qui regarde la face
PAS = {"south": (0, 1), "north": (0, -1), "east": (1, 0), "west": (-1, 0)}
SOL = -61                                                                                 # dernière couche du monde plat


def ouvrants(nom, x, z):
    """[(bloc, face, cases)] d'un terrain d'entrée sud dont le centre est en x, z ; la case principale en premier."""
    f = json.loads((FICHES / (nom + ".json")).read_text(encoding="utf8"))
    o, l = f["origine"], []
    for p in f["portes"] + f["fenetres"]:
        (px, py, pz), (lg, ht), face = p["pos"], p["taille"], p["face"]
        gx, gz = PAS[GAUCHE[face]]
        cases = [(px + (i if gx else 0), py + j, pz + (0 if gx else i)) for j in range(ht) for i in range(lg)]
        debut = max(cases, key=lambda c: (-c[1], c[0] * gx + c[2] * gz))
        cases.sort(key=lambda c: c != debut)
        l.append((p["bloc"], face, [(x - 15 + o[0] + a, SOL + b, z - 15 + o[2] + c) for a, b, c in cases]))
    return l


def poser(l, etat, ouvert=None):
    """Commandes qui mettent ces fenêtres (et ces portes d'un bloc) dans un état."""
    r = []
    for bloc, face, cases in l:
        if "portail" in bloc or "porte" in bloc and ouvert is None or "fenetre" in bloc and etat is None:
            continue
        reste = "open=%s" % str(ouvert).lower() if "porte" in bloc else "etat=%s" % etat
        r += ["setblock %d %d %d %s[facing=%s,principal=%s,%s]" % (*c, bloc, face, str(i == 0).lower(), reste) for i, c in enumerate(cases)]
    return r


def portail(l, ouvert):
    """Le portail : poteaux, milieu, et les deux cases de vantail rangées derrière chaque poteau."""
    bloc, face, cases = next(o for o in l if "portail" in o[0])
    xs, r = sorted({c[0] for c in cases}), []
    for i, (x, y, z) in enumerate(cases):
        bord, p = x in (xs[0], xs[-1]), "true" if i == 0 else "false"
        r.append("setblock %d %d %d %s[facing=%s,principal=%s,open=%s,partie=%s]" % (x, y, z, bloc, face, p, str(ouvert).lower(), "poteau" if bord else "milieu"))
        r += ["setblock %d %d %d %s[facing=%s,principal=false,open=%s,partie=vantail]" % (x, y, z - k, bloc, face, str(ouvert).lower()) for k in (1, 2) if bord]
    return r


def console(l):
    return [{"console": c} for c in l]


def creer(nom, x, z, maison, cloture):
    return console(["execute positioned %d %d %d rotated 0 0 run terrain creer %s confirmer" % (x, SOL + 1, z, nom), "terrain vitrine %s %d %d" % (nom, maison, cloture)])


def debut(x, y, z):
    return [*console(["gamerule doDaylightCycle false", "gamerule doMobSpawning false", "time set 5000", "weather clear",
                      "gamemode spectator @j", "tp @j %s %s %s 0 0" % (x, y, z)]),
            {"vue": 10}, {"fov": 70}, {"attendre": 80}, {"fermer": True}, {"cacher_hud": True}]


def ecrire(nom, script):
    script["options"] = {"monde": "plat", "difficulte": "peaceful", **script["options"], "reglages": {"crac-bases.toml": {"systeme": '"TERRAINS"'}}}
    (SCRIPTS / nom).write_text(json.dumps(script, ensure_ascii=False, indent=1) + "\n", encoding="utf8", newline="\n")


def vues():
    l = ouvrants("maison_1", 400, 400) + ouvrants("contour_grillage", 400, 400)
    e = debut(400, -57, 430) + creer("t1", 400, 400, 1, 2) + [{"attendre": 200}]

    def photo(nom, de, vers, fov=70, attendre=30):
        e.extend([{"fov": fov}, {"console": "tp @j %s %s %s" % de}, {"attendre": attendre}, {"viser": list(vers)}, {"attendre": 15}, {"fermer": True}, {"capture": nom}])

    photo("01_dehors_entree", (404, -59.5, 424), (399, -58.5, 402), attendre=60)
    photo("02_dehors_cour", (409, -59.5, 408), (399, -58, 399))
    photo("03_dehors_derriere", (390, -58, 389), (400, -58.5, 398))
    photo("04_dehors_dessus", (416, -48, 420), (399, -60, 399))
    photo("05_dedans_gauche", (403.6, -58.95, 398.6), (394, -58.2, 397))
    photo("06_dedans_droite", (397.4, -58.95, 398.6), (405, -58.2, 397))
    fen, dedans, dehors = (403, -57.5, 400.5), (402.2, -58.95, 397.3), (404.5, -59.3, 403.6)
    for i, etat in enumerate(("fermee", "store_leve", "ouverte")):
        e.extend(console(poser(l, etat)) + [{"attendre": 20}])
        photo("1%d_fenetre_%s_dedans" % (i, etat), dedans, fen)
        photo("1%d_fenetre_%s_dehors" % (i, etat), dehors, fen)
    e.extend(console(poser(l, "fermee", True)) + [{"attendre": 20}])
    photo("20_porte_ouverte", (400.5, -59.4, 404.5), (400.3, -58.6, 399))
    e.extend(console(poser(l, None, False)))
    photo("21_portail_ferme", (397, -59.6, 419), (400.5, -59.2, 414))
    photo("21_portail_boitier", (404, -59.9, 417), (402.3, -58.4, 414.8))
    e.extend(console(portail(l, True)) + [{"attendre": 20}])
    photo("22_portail_ouvert", (397, -59.6, 419), (400.5, -59.2, 414))
    photo("23_portail_ouvert_dedans", (403, -59.6, 407), (400.5, -59.2, 414))
    e.extend(console(portail(l, False)) + [{"attendre": 20}])
    for d in (10, 40, 80, 120):
        photo("3_loin_%03d" % d, (407, -57.5, 402 + d), (400, -58.5, 402), attendre=120)
        photo("3_loin_%03d_zoom" % d, (407, -57.5, 402 + d), (400, -58.5, 402), fov=30)
    e.extend(console(["time set 18000"] + poser(l, "store_leve")) + [{"attendre": 40}])
    photo("40_nuit_dehors", (405, -59.5, 408), (400, -58.3, 400), attendre=60)
    photo("41_nuit_dedans", (403.6, -58.95, 398.6), (394, -58.2, 397))
    photo("42_nuit_entree", (404, -59.5, 424), (399, -58.5, 402))
    e.append({"fin": True})
    ecrire("ci_bases3d_vues.json", {"_lisez_moi": ["Bâtiments en modèle 3D des terrains de clan (02/01) : la caravane et le grillage dehors, dedans, fenêtre dans ses trois états, porte,",
                                                   "portail, à 10, 40, 80 et 120 blocs (versions près, loin, horizon), de nuit. Écrit par modules/bases/outils/terrains/scripts_jeu.py."],
                                    "options": {"vue": 10, "largeur": 1600}, "depart": 120, "etapes": e})


def fps():
    centres = [(400 + dx, 400 - dz) for dz in (0, 34, 68) for dx in (-51, -17, 17, 51)]
    noms = ["b%d" % i for i in range(12)]
    devant = (417, 400)                                                                       # le terrain montré seul : juste devant le joueur
    lieux = {"pres": ((418.5, -59, 420), (416, -58.5, 400)), "loin": ((400, -54, 462), (400, -60, 380))}
    e = debut(418, -59, 420) + console(["scoreboard objectives add essai dummy"])

    def mesures(mode, tour):
        for lieu, (de, vers) in lieux.items():
            e.extend([{"console": "tp @j %s %s %s" % de}, {"attendre": 300 if "boucle" in mode else 100}, {"viser": list(vers)}, {"attendre": 20}])
            if tour == 1:
                e.append({"capture": "%s_%s" % (lieu, mode)})
            e.extend([{"mesurer": "%s__%s_%d" % (lieu, mode, tour), "secondes": 10}, {"peindre": False}, {"mesurer": "cpu_%s__%s_%d" % (lieu, mode, tour), "secondes": 8},
                      {"peindre": True}])

    def vider():
        e.extend(console(["terrain supprimer %s confirmer" % n for n in noms]) + [{"attendre": 200}]
                 + console(["fill %d %d %d %d %d %d minecraft:grass_block" % (x - 16, SOL, z - 16, x + 16, SOL, z + 16) for x, z in centres]) + [{"attendre": 40}])

    for tour in (1, 2):
        mesures("sans", tour)
        e.extend(creer(noms[centres.index(devant)], *devant, 1, 2) + [{"attendre": 160}])
        mesures("un", tour)
        for n, c in zip(noms, centres):
            if c != devant:
                e.extend(creer(n, *c, 1, 2))
        e.append({"attendre": 400})
        mesures("douze", tour)
        for qui, mode in ((1, "boucle_un"), (12, "boucle_douze")):
            e.extend(console(["scoreboard players set mode essai %d" % qui]))
            mesures(mode, tour)
            e.extend(console(["scoreboard players set mode essai 0"]))
        vider()
    e.append({"fin": True})
    fichiers = {"dayz_map/datapacks/essai/pack.mcmeta": {"pack": {"pack_format": 15, "description": "portes et fenetres en boucle"}}}
    tic = ["scoreboard players add t essai 1", "execute if score t essai matches 20.. run scoreboard players set t essai 0"]
    for qui, l in ((1, [devant]), (12, centres)):
        tous = [ouvrants("maison_1", *c) + ouvrants("contour_grillage", *c) for c in l]
        for quand, etat, ouvert in ((0, "ouverte", True), (10, "fermee", False)):
            tic += ["execute if score mode essai matches %d if score t essai matches %d run %s" % (qui, quand, c)      # Mohist ne connaît pas « function » dans une fonction
                    for t in tous for c in poser(t, etat, ouvert) + portail(t, ouvert)]
    fichiers["dayz_map/datapacks/essai/data/essai/functions/tic.mcfunction"] = "\n".join(tic) + "\n"
    fichiers["dayz_map/datapacks/essai/data/minecraft/tags/functions/tick.json"] = {"values": ["essai:tic"]}
    ecrire("ci_bases3d_fps.json", {"_lisez_moi": [
        "Bâtiments en modèle 3D des terrains de clan (02/01), « zéro lag » : même partie, même endroit, alterné deux fois, de près (20 blocs) et de loin (60 à 130) : rien posé",
        "(« sans »), un terrain en caravane et grillage (« un »), douze terrains visibles (« douze »), puis portes, portails et fenêtres d'un terrain, et des douze, manœuvrés",
        "deux fois par seconde (« boucle_un », « boucle_douze » : bien plus qu'en vrai), pour le coût du redessin. Lignes « cpu_ » : sans rien peindre, à comparer entre elles.",
        "Comparer aussi le nombre « C: » : « pres__boucle_douze » en a moins (les morceaux du lointain arrivent plus tard après le déplacement), sa durée ne se compare donc pas.",
        "Écrit par modules/bases/outils/terrains/scripts_jeu.py."],
        "options": {"vue": 10, "largeur": 1600, "fichiers": fichiers}, "depart": 120, "etapes": e})


vues()
fps()
