"""Écrit les deux scripts d'essai des animaux zombies (28/12), sur le modèle de ci_zombies_28dec.json et ci_zombies_fps.json :

    scripts/ci_animaux_28dec.json   les neuf animaux immobiles : de face, de profil, de dos, de près, à 14 et 30 blocs, puis blessés
    scripts/ci_animaux_fps.json     « zéro lag » : 0 animal, 40 animaux, 40 zombies du 28/12, alternés dans la même partie

    python3 outils/capture/animaux.py

Les espèces sont celles de fr.heralisz.utils.zombies.animaux.Espece ; les commandes sont celles de CommandeZombies
(/zombies animal_corps <cibles> <morceau|tout> <intact|os|parti>).
"""
import json
from pathlib import Path

ESPECES = ["CHEVRE", "BOUC", "MOUTON", "GAZELLE", "CERF", "CHIEN", "LOUP", "SANGLIER", "VACHE"]
MONDE = "execute in minecraft:overworld run "
ANIMAL = "heralisz_utils:animal_zombie"
ZOMBIE = "heralisz_utils:zombie_survie"
SCRIPTS = Path(__file__).resolve().parent / "scripts"
CONTROLE_FICHIERS = [
    {"nom": "fichiers des animaux lus (joueur)", "dans": "joueur", "motif": r"\[zombies\] animaux\.(json|bin) illisible", "fois": [0, 0]},
    {"nom": "fichiers des animaux lus (serveur)", "motif": r"\[zombies\] animaux\.json illisible", "fois": [0, 0]},
]


def console(c):
    return {"console": c}


def poser(espece, x, z, lacet, *tags):
    t = (",Tags:[%s]" % ",".join('"%s"' % n for n in tags)) if tags else ""
    return console(MONDE + 'summon %s %.1f -60 %.1f {NoAI:1b,Silent:1b,PersistenceRequired:1b,HeralizEspece:"%s",Rotation:[%df,0f]%s}' % (ANIMAL, x, z, espece, lacet, t))


def regarder(x, y, z, vers, attente=20):
    """Le joueur va là et regarde ce point ; visé deux fois, comme pour les zombies (la première ne tombe pas toujours juste)."""
    return [console(MONDE + "tp @j %.1f %.2f %.1f 0 0" % (x, y, z)), {"attendre": attente}, {"viser": list(vers)}, {"attendre": 3},
            {"viser": [vers[0], round(vers[1] - 0.03, 2), vers[2]]}, {"attendre": 12}]


def debut(x0, z0, x1, z1):
    return [console("gamerule doDaylightCycle false"), console("gamerule doMobSpawning false"), console("time set 5000"), console("weather clear"),
            console("gamemode spectator @j"), {"cacher_hud": True}, {"fov": 70}, console(MONDE + "tp @j 403 -59 400 0 0"), {"attendre": 80},
            {"fermer": True}, {"cacher_hud": True},
            console(MONDE + "fill %d -60 %d %d -52 %d minecraft:air" % (x0, z0, x1, z1)),
            console(MONDE + "fill %d -61 %d %d -61 %d minecraft:smooth_stone" % (x0, z0, x1, z1)), {"attendre": 20},
            console("execute in minecraft:overworld positioned 403 -60 410 run kill @e[type=!minecraft:player,distance=..150]"), {"attendre": 20}]


def ecrire(nom, lisez, options, etapes):
    lignes = ["{", ' "_lisez_moi": ' + json.dumps(lisez, ensure_ascii=False) + ",", ' "options": ' + json.dumps(options, ensure_ascii=False) + ",",
              ' "depart": 120,', ' "etapes": [']
    lignes += ["  " + json.dumps(e, ensure_ascii=False) + ("," if i < len(etapes) - 1 else "") for i, e in enumerate(etapes)]
    (SCRIPTS / nom).write_text("\n".join(lignes + [" ]", "}"]) + "\n", encoding="utf-8", newline="\n")
    json.loads((SCRIPTS / nom).read_text(encoding="utf-8"))
    print(nom, len(etapes), "étapes")


# ------------------------------------------------------------------------------------------------ les neuf animaux en images
PAS = 3.6                       # écart entre deux animaux d'un rang (le cerf de profil fait 2,6 blocs)
RANGS = [("face", 410, 180), ("profil", 422, 90), ("dos", 434, 0)]
Z_BLESSES = 446


def x_de(i):
    return 403 + (i - 4) * PAS


def planche():
    e = debut(384, 392, 422, 470)
    for nom, z, lacet in RANGS:
        e += [poser(esp, x_de(i), z, lacet) for i, esp in enumerate(ESPECES)]
    e += [poser(esp, x_de(i), Z_BLESSES, 135, "hz_a", "hz_a%d" % i) for i, esp in enumerate(ESPECES)]
    e += [{"attendre": 60}]
    # chaque rang en trois vues, puis chaque animal de près (face et profil)
    for nom, z, lacet in RANGS:
        for k, cote in enumerate(("gauche", "milieu", "droite")):
            x = x_de(1 + 3 * k)
            e += regarder(x, -59.4, z - 6.5, (x, -59.2, z)) + [{"capture": "animaux_%s_%s" % (nom, cote)}]
    for nom, z, lacet in RANGS[:2]:
        for i, esp in enumerate(ESPECES):
            e += regarder(x_de(i) + 0.5, -59.7, z - 3.4, (x_de(i), -59.3, z), 16) + [{"capture": "animal_%s_%s" % (esp.lower(), nom)}]
    # de loin : 14 blocs (image deux fois moins fine), 30 blocs (quatre fois, plus de côtes ni d'oreilles)
    for d in (14, 30):
        e += regarder(403, -58.6, 410 - d, (403, -59.2, 410), 30) + [{"capture": "animaux_a_%d_blocs" % d}]
        e += [{"fov": 25}, {"attendre": 10}, {"capture": "animaux_a_%d_blocs_jumelles" % d}, {"fov": 70}, {"attendre": 10}]
    # blessures : posées par /zombies animal_corps, du crâne à nu jusqu'à la tête partie (l'animal tombe)
    e += [console("say MARQUE animaux 1")]
    etats = [("crane_a_nu", ["tete os"]), ("pattes_a_l_os", ["patte_avant_d os", "patte_arriere_g os"]),
             ("une_patte_partie", ["patte_avant_d parti"]), ("deux_pattes_parties", ["patte_arriere_g parti"]),
             ("comme_neuf", ["tout intact"])]
    for nom, commandes in etats:
        e += [console("zombies animal_corps @e[tag=hz_a] " + c) for c in commandes] + [{"attendre": 4}, {"capture": "blesses_%s_a_l_instant" % nom}, {"attendre": 40}]
        for k, cote in enumerate(("gauche", "milieu", "droite")):
            x = x_de(1 + 3 * k)
            e += regarder(x, -59.4, Z_BLESSES - 6.5, (x, -59.2, Z_BLESSES)) + [{"capture": "blesses_%s_%s" % (nom, cote)}]
    # tête partie : l'animal tombe sur le flanc puis disparaît ; trois images de la chute
    x = x_de(4)
    e += regarder(x, -59.0, Z_BLESSES - 9.0, (x, -59.2, Z_BLESSES)) + [console("zombies animal_corps @e[tag=hz_a] tete parti")]
    for k, t in enumerate((3, 8, 8)):
        e += [{"attendre": t}, {"capture": "blesses_sans_tete_%d" % (k + 1)}]
    e += [console("say MARQUE animaux 2"), console("zombies stats"), {"attendre": 10}, {"fin": True}]
    return e


ecrire("ci_animaux_28dec.json",
       ["Animaux zombies du 28/12 dans le vrai jeu, écrit par outils/capture/animaux.py : chèvre, bouc, mouton, gazelle, cerf, chien, loup, sanglier, vache, immobiles, "
        "de face, de profil et de dos, chacun de près, puis le rang à 14 et 30 blocs (œil nu et jumelles), puis les blessures posées par /zombies animal_corps "
        "(crâne à nu, pattes à l'os, une puis deux pattes parties, retour à neuf, tête partie : l'animal tombe). Les animaux sont immobiles (NoAI) : la marche, "
        "la boiterie en mouvement, la meute, la charge et les vraies balles se jugent en jeu."],
       {"monde": "plat", "vue": 8, "largeur": 1920, "difficulte": "easy", "reglages": {"heraliz_zombies-server.toml": {"chance_essai": "0.0"}},
        "controles": CONTROLE_FICHIERS + [
            {"nom": "commandes /zombies animal_corps acceptées", "motif": r"9 animal\(aux\) zombie\(s\) : corps chang", "apres": "MARQUE animaux 1",
             "avant": "MARQUE animaux 2", "fois": [7, None]},
            {"nom": "aucune commande refusée", "motif": "Unknown or incomplete command|Incorrect argument|Inconnu : |Aucun animal zombie", "apres": "MARQUE animaux 1",
             "avant": "MARQUE animaux 2", "fois": [0, 0]}]},
       planche())

# ------------------------------------------------------------------------------------------------ zéro lag
VUES = [("pres", (403, -59.6, 405.0)), ("moyen", (403, -59.0, 391.0)), ("loin", (403, -58.0, 371.0))]
GRILLE = [(396 + 2 * i, 410 + 3 * j) for j in range(5) for i in range(8)]          # 40 places ; les animaux sont longs : 3 blocs entre deux rangs


def vue(nom):
    x, y, z = dict(VUES)[nom]
    return [console(MONDE + "tp @j %s %s %s 0 0" % (x, y, z)), {"attendre": 30}, {"viser": [403, -59.0, 416]}, {"attendre": 10}]


def mesures(variante, n, cpu=False):
    e = []
    for nom, _ in (VUES[:2] if cpu else VUES):
        e += vue(nom) + [{"mesurer": "%s%s__%s_%d" % ("cpu_" if cpu else "", nom, variante, n), "secondes": 6 if cpu else 8}]
    return e


def quarante(quoi):
    if quoi == "animaux":
        return [poser(ESPECES[k % len(ESPECES)], x, z, 180, "hz_fps") for k, (x, z) in enumerate(GRILLE)] + [{"attendre": 80}]
    if quoi == "zombies":
        return [console(MONDE + 'summon %s %d -60 %d {NoAI:1b,Silent:1b,PersistenceRequired:1b,HeralizTenue:%d,HeralizTenueChoisie:1b,Rotation:[180f,0f],Tags:["hz_fps"]}'
                        % (ZOMBIE, x, z, 10 + k % 28)) for k, (x, z) in enumerate(GRILLE)] + [{"attendre": 80}]
    return [{"attendre": 20}]


def fps():
    e = debut(378, 360, 428, 430)
    ordre = ("sans", "animaux", "zombies")
    for n in (1, 2):
        for quoi in ordre:
            e += quarante(quoi) + mesures(quoi, n)
            if n == 1 and quoi != "sans":
                e += vue("pres") + [{"capture": "fps_%s_pres" % quoi}] + vue("moyen") + [{"capture": "fps_%s_moyen" % quoi}]
            e += [{"peindre": False}] + mesures(quoi, n, True) + [{"peindre": True}]
            if quoi != "sans":
                e += [console("kill @e[tag=hz_fps]"), {"attendre": 40}]
    # ce que le dessin crée en mémoire, puis les 40 animaux abîmés, puis une rafale de blessures
    e += quarante("animaux") + vue("pres") + [{"creations": "quarante_animaux_pres", "secondes": 10}, {"attendre": 230}]
    e += [console("say MARQUE animaux 1"), console("zombies animal_corps @e[tag=hz_fps] tete os"), console("zombies animal_corps @e[tag=hz_fps] patte_avant_d parti"),
          console("zombies animal_corps @e[tag=hz_fps] patte_arriere_g os"), {"attendre": 80}, console("say MARQUE animaux 2")]
    for n in (1, 2):
        e += mesures("abimes", n)
    e += vue("pres") + [{"capture": "fps_abimes_pres"}] + vue("moyen") + [{"capture": "fps_abimes_moyen"}]
    e += [{"peindre": False}] + mesures("abimes", 1, True) + mesures("abimes", 2, True) + [{"peindre": True}]
    e += vue("pres") + [{"creations": "quarante_abimes_pres", "secondes": 10}, {"attendre": 230}] + vue("pres")
    rafale = ["patte_arriere_d os", "patte_avant_g os", "patte_arriere_d parti", "patte_avant_g parti", "patte_arriere_g parti", "patte_avant_g intact"]
    for n in (1, 2):
        for c in rafale[(n - 1) * 3:n * 3]:
            e += [console("zombies animal_corps @e[tag=hz_fps,limit=10,sort=random] " + c), {"attendre": 2}]
        e += [{"mesurer": "pres__rafale_%d" % n, "secondes": 2}]
    return e + [{"capture": "fps_rafale"}, {"fin": True}]


ecrire("ci_animaux_fps.json",
       ["Animaux zombies du 28/12, « zéro lag », écrit par outils/capture/animaux.py : durée d'une image devant 0 animal (« sans »), 40 animaux zombies (les neuf espèces) "
        "et 40 zombies du 28/12 aux mêmes places, deux fois chacun dans la même partie, de près (tout le détail), à mi-distance (image deux fois moins fine) et de loin ; "
        "puis les 40 animaux abîmés (crâne à nu, une patte partie, une à l'os) et une rafale de blessures. Un animal prend la place d'un zombie, jamais une place de plus : "
        "il ne doit pas coûter plus cher que lui. Le tableau « même endroit, même partie » donne l'écart de chaque variante avec « sans ». Les lignes « cpu_ » sont mesurées "
        "sans rien peindre (travail du processeur seul) : la machine de GitHub n'a pas de carte graphique, comparer les « cpu_ » entre elles et les autres entre elles. "
        "« creations » dit ce que le dessin crée en mémoire (rien d'attendu par image). Animaux immobiles (NoAI) : la marche coûte le même calcul de pose."],
       {"monde": "plat", "vue": 8, "largeur": 1600, "difficulte": "easy", "reglages": {"heraliz_zombies-server.toml": {"chance_essai": "0.0"}},
        "controles": CONTROLE_FICHIERS + [
            {"nom": "les 40 animaux abîmés", "motif": r"40 animal\(aux\) zombie\(s\) : corps chang", "apres": "MARQUE animaux 1", "avant": "MARQUE animaux 2",
             "fois": [3, None]}]},
       fps())
