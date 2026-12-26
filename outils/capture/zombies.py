"""Écrit outils/capture/scripts/ci_zombies_1.json : les déplacements des zombies jugés à quinze endroits de la vraie île (banc, /bots zombies jouer).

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

etapes = [{"console": c} for c in ("gamerule doMobSpawning false", "gamerule doDaylightCycle false", "time set 5000", "weather clear", "gamemode spectator @j")]
etapes += [{"cacher_hud": True}, {"attendre": 40}]
for q in LIEUX:
    x, y, z = q["ici"]
    if q["nom"] in ("maison_rdc", "maison_fermee", "maison_etage", "immeuble_etage", "supermarche"):
        q["vue"] = [x + 0.5, y + DEDANS, z + 0.5, 90, 25]
    etapes += [{"console": "bots zombies jouer %s @j" % q["nom"]}, {"attendre_niveau": 0, "max": 200}, {"attendre_niveau": 1, "max": 1800}, {"attendre": 10}, {"capture": "%s_1_depart" % q["nom"]},
               {"attendre_niveau": 2, "max": 600}, {"capture": "%s_2_dix_secondes" % q["nom"]}, {"attendre_niveau": 3, "max": 900}, {"capture": "%s_3_trente_secondes" % q["nom"]},
               {"attendre_niveau": 4, "max": 600}, {"capture": "%s_4_course" % q["nom"]}, {"attendre_niveau": 5, "max": 700}, {"attendre": 10}]
etapes += [{"console": "bots zombies bilan"}, {"attendre": 40}, {"console": "zombies stats"}, {"attendre": 40}]

script = {
    "_lisez_moi": ["Déplacements des zombies sur la vraie île (26/12), écrit par outils/capture/zombies.py : quinze lieux, trente zombies chacun, joueur immobile puis qui court (environ 17 minutes).",
                   "Résultat : lignes « [zombies] » du journal, trajets dans essai_zombies/ du rapport."],
    "options": {"carte": "carte-ile", "lot": "ile_24dec", "banc": True, "difficulte": "easy", "vue": 6, "taille": "1280x720", "largeur": 1280, "bilan": "zombies",
                "fichiers": {"config/heraliz_banc/essai_zombies.json": {"zombies": 30, "immobile": 600, "course": 500, "lieux": LIEUX}}},
    "depart": 200,
    "etapes": etapes,
}
f = Path(__file__).resolve().parent / "scripts" / "ci_zombies_1.json"
f.write_text(json.dumps(script, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(f.name, len(LIEUX), "lieux")
