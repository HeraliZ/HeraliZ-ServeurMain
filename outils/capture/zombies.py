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
    {"nom": "plage", "ici": [1646, 62, 443]},                                                                          # un bloc d'eau, à dix pas du bord
    {"nom": "pont", "ici": [-1165, 68, 545]},                                                                          # pont de la nationale, garde-corps
    {"nom": "toit", "ici": [172, 80, 632], "sol": [196, 75, 640]},                                                     # toit de la station-service : hors d'atteinte
    {"nom": "trou", "ici": [213, 76, -787], "trou": 3},                                                                # au fond d'un trou de trois blocs
    {"nom": "base", "ici": [-323, 68, 1108], "base": True},                                                            # petite base de clan, entrée sans porte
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


def ecrire(nom, lisez, etapes, course):
    script = {"_lisez_moi": lisez, "options": {"carte": "carte-ile", "lot": "ile_24dec", "banc": True, "difficulte": "easy", "vue": 6, "taille": "1280x720", "largeur": 1280, "bilan": "zombies",
              "fichiers": {"config/heraliz_banc/essai_zombies.json": {"zombies": 30, "immobile": 600, "course": course, "lieux": LIEUX}}}, "depart": 200, "etapes": DEBUT + etapes + FIN}
    (Path(__file__).resolve().parent / "scripts" / nom).write_text(json.dumps(script, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(nom, len(etapes), "étapes")


ecrire("ci_zombies_1.json", ["Déplacements des zombies sur la vraie île (26/12), écrit par outils/capture/zombies.py : quinze lieux, trente zombies chacun, joueur immobile puis qui court (environ 17 minutes).",
                             "Résultat : lignes « [zombies] » du journal, trajets dans essai_zombies/ du rapport."], [e for q in LIEUX for e in jouer(q)], 500)
# avant / après : chaque lieu deux fois de suite, corrections éteintes puis allumées, mêmes zombies aux mêmes places ; sans la maison fermée ni la base (personne n'y entre)
ecrire("ci_zombies_2.json", ["Le même essai deux fois dans la même partie : à chaque lieu, corrections de déplacement éteintes puis allumées (environ 23 minutes). Fichiers <lieu>_avant.json et <lieu>_apres.json."],
       [e for q in LIEUX if q["nom"] not in ("maison_fermee", "base") for oui in (False, True)
        for e in [{"console": "bots zombies corrections " + str(oui).lower()}, {"attendre": 10}] + jouer(q, "_apres" if oui else "_avant", False)], 300)
