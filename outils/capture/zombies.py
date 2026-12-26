"""Écrit outils/capture/scripts/ci_zombies_1.json et ci_zombies_2.json (avant / après) : les déplacements des zombies jugés à quinze endroits de la vraie île (banc, /bots zombies jouer).

  python outils/capture/zombies.py

Un bot est posé à chaque endroit, trente zombies autour de lui ; il reste immobile 30 s, puis court 25 s. Résultat dans le journal (« [zombies] LIEU », « RÉUSSI » ou « A_REVOIR ») et trajets de
chaque zombie dans le rapport (essai_zombies/<lieu>.json). Les places viennent de la carte du 26/12 : à revoir si l'île change à ces endroits. « ici » : la case des pieds du joueur.
"""
import json
from pathlib import Path

DEDANS = 2.2                                       # caméra dans la pièce, juste au-dessus de la tête du joueur
LIEUX = [
    {"nom": "rue_bellerive", "ici": [-330, 69, 1480]},                                                                 # rue de ville, voitures et mobilier
    {"nom": "place_mirage", "ici": [1330, 71, 250]},                                                                   # place du désert, étals
    {"nom": "cloture", "ici": [80, 74, 371], "portes": "fermees"},                                                     # collé à une clôture, l'ouverture est sept blocs plus loin
    {"nom": "maison_rdc", "ici": [82, 75, 390], "portes": "ouvertes", "distance": [8, 40]},                            # pièce meublée, portes ouvertes
    {"nom": "maison_fermee", "ici": [82, 75, 390], "portes": "fermees", "sol": [95, 74, 385]},                         # la même, portes fermées : personne ne peut entrer
    {"nom": "maison_etage", "ici": [82, 80, 377], "portes": "ouvertes", "distance": [8, 45]},                          # premier étage, escalier intérieur
    {"nom": "immeuble_etage", "ici": [209, 84, 435], "portes": "ouvertes", "distance": [8, 48]},                       # deuxième étage d'un immeuble
    {"nom": "supermarche", "ici": [280, 76, 612], "portes": "ouvertes", "distance": [8, 40]},                          # rayons
    {"nom": "foret_fourres", "ici": [231, 70, 832]},                                                                   # troncs et fourrés
    {"nom": "pente", "ici": [-988, 78, 229]},                                                                          # colline en couches, dix-neuf blocs de dénivelé
    {"nom": "plage_sable", "ici": [1634, 63, 443]},                                                                    # au bord de l'eau, sur le sable
    {"nom": "plage_eau", "ici": [1646, 62, 443], "sol": [1630, 64, 443], "fuite": [1616, 68, 443], "course": 800},     # dans l'eau : hors d'atteinte (choix du propriétaire, 26/12 : pas plus vite dans l'eau) ; puis il s'en va sur le sable
    {"nom": "plage_bord", "ici": [1639, 62, 443]},                                                                     # dans l'eau, à deux ou trois blocs du bord : ils y entrent, comme avant, très lentement
    {"nom": "pont", "ici": [-1165, 68, 545]},                                                                          # pont de la nationale, garde-corps
    {"nom": "toit", "ici": [172, 80, 632], "sol": [196, 75, 640]},                                                     # toit de la station-service : hors d'atteinte
    {"nom": "trou", "ici": [213, 76, -787], "trou": 3},                                                                # au fond d'un trou de trois blocs
    {"nom": "base", "ici": [-323, 68, 1108], "base": True, "sol": [-312, 68, 1108]},                                   # petite base de clan : ouverte, mais les zombies n'y entrent pas (choix du 26/12)
]

DEBUT = [{"console": c} for c in ("gamerule doMobSpawning false", "gamerule doDaylightCycle false", "time set 5000", "weather clear", "gamemode spectator @j")] + [{"cacher_hud": True}, {"attendre": 40}]
FIN = [{"console": "bots zombies bilan"}, {"attendre": 40}, {"console": "zombies stats"}, {"attendre": 40}]


def jouer(q, suffixe="", tout=True):
    x, y, z = q["ici"]
    if q["nom"] in ("maison_rdc", "maison_fermee", "maison_etage", "immeuble_etage", "supermarche"):
        q["vue"] = [x + 0.5, y + DEDANS, z + 0.5, 90, 25]
    n = q["nom"] + suffixe
    e = [{"console": "bots zombies jouer %s @j" % q["nom"]}, {"attendre_niveau": 0, "max": 200}, {"attendre_niveau": 1, "max": 1800}]
    e += [{"attendre": 10}, {"capture": n + "_1_depart"}, {"attendre_niveau": 2, "max": 600}, {"capture": n + "_2_dix_secondes"}] if tout else []
    e += [{"attendre_niveau": 3, "max": 1500}, {"capture": n + "_3_trente_secondes"}]
    e += [{"attendre_niveau": 4, "max": 600}, {"capture": n + "_4_course"}] if tout else []
    return e + [{"attendre_niveau": 5, "max": 900}, {"attendre": 10}]


def ecrire(nom, lisez, etapes, course, fichiers=None, reglages=None):
    script = {"_lisez_moi": lisez, "options": {"carte": "carte-ile", "lot": "ile_24dec", "banc": True, "difficulte": "easy", "vue": 6, "taille": "1280x720", "largeur": 1280, "bilan": "zombies",
              "fichiers": dict({"config/heraliz_banc/essai_zombies.json": {"zombies": 30, "immobile": 600, "course": course, "lieux": LIEUX}}, **(fichiers or {}))}, "depart": 200, "etapes": DEBUT + etapes + FIN}
    if reglages:
        script["options"]["reglages"] = reglages
    (Path(__file__).resolve().parent / "scripts" / nom).write_text(json.dumps(script, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(nom, len(etapes), "étapes")


ecrire("ci_zombies_1.json", ["Déplacements des zombies sur la vraie île (26/12), écrit par outils/capture/zombies.py : quinze lieux, trente zombies chacun, joueur immobile puis qui court (environ 17 minutes).",
                             "Résultat : lignes « [zombies] » du journal, trajets dans essai_zombies/ du rapport."], [e for q in LIEUX for e in jouer(q)], 500)
# avant / après : chaque lieu deux fois de suite, corrections éteintes puis allumées, mêmes zombies aux mêmes places ; sans la maison fermée, la base ni l'eau (ci_zombies_3)
ecrire("ci_zombies_2.json", ["Le même essai deux fois dans la même partie : à chaque lieu, corrections de déplacement éteintes puis allumées (environ 23 minutes). Fichiers <lieu>_avant.json et <lieu>_apres.json."],
       [e for q in LIEUX if q["nom"] not in ("maison_fermee", "base", "plage_eau", "plage_bord") for oui in (False, True)
        for e in [{"console": "bots zombies corrections " + str(oui).lower()}, {"attendre": 10}] + jouer(q, "_apres" if oui else "_avant", False)], 300)

# ---- attente devant une cible hors d'atteinte, joueur immobile, distance d'affichage dans une lunette
PISTE = (213.5, 76.3, -786.5)                      # aérodrome, 75 blocs plats et dégagés vers l'est
FUSIL = ('item replace entity @j weapon.mainhand with tacz:modern_kinetic_gun{GunId:\\"tacz:aiawp\\",GunCurrentAmmoCount:5,GunFireMode:\\"SEMI\\",HasBulletInBarrel:1b,'
         'AttachmentSCOPE:{id:\\"tacz:attachment\\",Count:1b,tag:{AttachmentId:\\"tacz:scope_lpvo_1_6\\"}}}').replace('\\\\"', '"').replace('\\"', '"')
rang = [(d, (k % 5 - 2) * 1.6) for k, d in enumerate(range(28, 73, 2))]
vue = [{"console": "gamemode creative @j"}, {"console": "execute in minecraft:overworld run tp @j %.1f %.1f %.1f -90 0" % PISTE}, {"attendre": 200}]
vue += [{"console": "execute in minecraft:overworld run summon heralisz_utils:zombie_survie %.1f 76.3 %.1f {NoAI:1b,PersistenceRequired:1b,Rotation:[90f,0f]}" % (PISTE[0] + d, PISTE[2] + z)} for d, z in rang]
vue += [{"attendre": 60}] + [{"entites": "affiches_a_moins_de_%d" % r, "rayon": r} for r in (30, 34, 36, 38, 39, 40, 42, 44, 48, 60, 80)] + [{"regard": [-90, 1]}, {"attendre": 10}, {"capture": "affichage_oeil_nu"}]
vue += [{"console": FUSIL}, {"attendre": 60}, {"appui": "key.tacz.aim.desc", "ticks": 80}, {"attendre": 50}, {"entites": "affiches_dans_la_lunette", "rayon": 90}, {"capture": "affichage_lunette"}, {"attendre": 50}]
vue += [{"console": "kill @e[type=heralisz_utils:zombie_survie]"}, {"console": "item replace entity @j weapon.mainhand with air"}, {"console": "gamemode spectator @j"}, {"attendre": 20}]
fixes = [{"nom": n, "joueurs": k, "vitesse": 0, "points": [[x, z], [x + 4, z]]} for n, k, x, z in (("piste_seul", 1, 213.5, -786.5), ("foret_seul", 1, 520.0, 900.0), ("nationale_seul", 1, 726.7, -307.5), ("champ_a_cinq", 5, 1165.0, 1407.0),
                                                                                              ("rue_a_cinq", 5, -330.0, 1480.0))]
# là où le rôdeur ne doit jamais venir : dans une base (posée juste avant), à vingt blocs d'une extraction ouverte
fixes += [{"nom": "base_seul", "joueurs": 1, "vitesse": 0, "y": 70, "points": [[-322.5, 1107.5], [-318.5, 1107.5]]}, {"nom": "extraction_seul", "joueurs": 1, "vitesse": 0, "points": [[16.0, 1183.5], [20.0, 1183.5]]}]
# deux zombies de front dans la même porte : corrections livrées, sans puis avec ceder_passage
porte = [e for oui in (False, True) for e in [{"console": "bots zombies ceder " + str(oui).lower()}, {"attendre": 10}]
         + jouer(next(q for q in LIEUX if q["nom"] == "maison_etage"), "_cede" if oui else "_sans_ceder", False)] + [{"console": "bots zombies ceder true"}]
ecrire("ci_zombies_3.json", ["Distance d'affichage des zombies à l'œil nu et dans une lunette ; attente devant une base, un toit, une maison fermée, un joueur dans l'eau, corrections éteintes puis allumées ; deux zombies dans la même porte. Environ 17 minutes."],
       vue + [e for n in ("base", "toit", "maison_fermee", "plage_eau", "plage_bord") for oui in (False, True) for e in [{"console": "bots zombies corrections " + str(oui).lower()}, {"attendre": 10}]
              + jouer(next(q for q in LIEUX if q["nom"] == n), "_apres" if oui else "_avant", False)] + porte, 0)

# ---- le rôdeur : huit minutes de joueurs immobiles sans lui, puis avec lui, mêmes places de zombies ; dont un dans une base et un près d'une extraction ouverte
immobiles = [{"attendre_niveau": 0, "max": 400}, {"attendre_niveau": 5, "max": 13000}, {"attendre": 60}]
ecrire("ci_zombies_rodeur.json", ["Joueurs immobiles huit minutes sans le rôdeur puis huit minutes avec, dans la même partie : zombies rencontrés, plus long moment sans en voir, apparitions à la vue. Environ 22 minutes.",
                                  "Attendu : des rencontres seulement avec le rôdeur ; aucun rôdeur pour base_seul ni extraction_seul ; dans zombies stats, « cible prise sans la voir : 0 »."],
       [{"console": "extraction open prairie_bellerive 60"}] + jouer(next(q for q in LIEUX if q["nom"] == "base"), "_pose", False)
       + [e for oui in (False, True) for e in [{"console": "bots zombies rodeur " + str(oui).lower()}, {"attendre": 10}, {"console": "bots zombies marcher @j"}] + immobiles + [{"console": "zombies stats"}, {"attendre": 20}]],
       0, {"config/heraliz_banc/marche_zombies.json": {"minutes": 8, "groupes": fixes}})

# ---- le rôdeur et les bases : un joueur dans sa base (avec une vraie armoire, les bases des bots n'en ont pas), seul, puis avec un autre joueur dehors à 26 blocs
DANS = {"nom": "dans_sa_base", "joueurs": 1, "vitesse": 0, "y": 70, "points": [[-322.5, 1107.5], [-318.5, 1107.5]]}
TEMOIN = {"nom": "temoin_piste", "joueurs": 1, "vitesse": 0, "points": [[213.5, -786.5], [217.5, -786.5]]}
DEHORS = {"nom": "dehors_a_26_blocs", "joueurs": 1, "vitesse": 0, "points": [[-298.0, 1098.5], [-294.0, 1098.5]]}
ecrire("ci_zombies_rodeur_base.json", ["Le rôdeur et les bases. Première partie : un joueur seul dans sa base (armoire posée), un témoin en plein champ. Deuxième partie : le même, et un autre joueur dehors à 26 blocs. Environ 17 minutes.",
                                       "Attendu : aucun rôdeur pour dans_sa_base (« aucun rôdeur permis ici »), aucun joueur hors des groupes, deux ou trois pour le témoin et pour celui de dehors."],
       jouer(next(q for q in LIEUX if q["nom"] == "base"), "_pose", False) + [{"console": "bots zombies armoire -323 70 1107"}, {"attendre": 20}, {"console": "bots zombies rodeur true"}, {"attendre": 10}]
       + [{"console": "bots zombies marcher @j marche_base"}] + immobiles + [{"console": "zombies stats"}, {"attendre": 20}] + [{"console": "bots zombies marcher @j marche_voisin"}] + immobiles,
       0, {"config/heraliz_banc/marche_base.json": {"minutes": 7, "groupes": [DANS, TEMOIN]}, "config/heraliz_banc/marche_voisin.json": {"minutes": 7, "groupes": [DANS, DEHORS]}})

# ---- distance d'affichage (38, 48, 64 blocs) : images par seconde chez le joueur ; et l'apparition en fondu, image par image
def endroit(nom, x, y, z, lacet, n):
    """n zombies de 20 à 75 blocs devant le joueur ; chaque distance mesurée trois fois, dans la même partie"""
    e = [{"console": "execute in minecraft:overworld run tp @j %.1f %.1f %.1f %d 0" % (x, y, z, lacet)}, {"attendre": 260}, {"console": "bots zombies devant @j %d 20 75" % n}, {"attendre": 60}]
    for k in (1, 2, 3):
        for d in (0, 48, 64):
            m = "%s__%s_%d" % (nom, {0: "a38", 48: "a48", 64: "a64"}[d], k)
            e += [{"console": "bots zombies affichage %d" % d}, {"attendre": 40}, {"regard": [lacet, 0]}, {"entites": m, "rayon": 90}, {"mesurer": m, "secondes": 8}, {"attendre": 170}] + ([{"capture": m}] if k == 1 else [])
    return e + [{"console": "kill @e[type=heralisz_utils:zombie_survie]"}, {"console": "bots zombies affichage 0"}, {"attendre": 20}]


fondu = [{"console": "execute in minecraft:overworld run tp @j %.1f 77.9 %.1f -90 0" % (PISTE[0] - 24, PISTE[2])}, {"attendre": 200}]
fondu += [{"console": "execute in minecraft:overworld run summon heralisz_utils:zombie_survie %.1f 76.3 %.1f {NoAI:1b,PersistenceRequired:1b,Rotation:[90f,0f]}" % (PISTE[0] + 20 + k, PISTE[2] + (k - 1) * 2)} for k in range(3)]
fondu += [{"attendre": 40}, {"fov": 30}, {"attendre": 10}, {"capture": "fondu_0_avant"}, {"console": "execute in minecraft:overworld run tp @j %.1f 77.9 %.1f -90 0" % (PISTE[0] - 12, PISTE[2])}]
fondu += [e for k in range(1, 9) for e in ({"attendre": 2}, {"capture": "fondu_%d" % k})] + [{"attendre": 20}, {"capture": "fondu_9_fini"}, {"fov": 70}, {"console": "kill @e[type=heralisz_utils:zombie_survie]"}]
ecrire("ci_zombies_affichage.json", ["Zombies affichés à 38, 48 ou 64 blocs : images par seconde en ville et sur la route, dans la même partie, puis l'apparition en fondu image par image (zombies_fondu). Environ 9 minutes.",
                                     "Paquets et temps du serveur à 150 joueurs : « Banc de charge », champ des commandes du diagnostic : bots zombies affichage 64; diag profil {s}; diag mesure {s300}"],
       endroit("ville", -329.5, 70.6, 1480.5, 180, 60) + endroit("route", 726.7, 78.5, -307.5, 0, 60) + fondu, 0, reglages={"heraliz_affichage-server.toml": {"zombies_fondu": "true"}})
