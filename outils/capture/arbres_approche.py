"""Arbres à cheval sur plusieurs morceaux de carte, vus de près par le vrai jeu : on s'en approche et on s'en éloigne, une image tous les 1/25 de seconde.

    python outils/capture/arbres_approche.py ecrire
        écrit outils/capture/scripts/ci_arbres_approche.json (« Vrai jeu automatique », environ 20 minutes)
    python outils/capture/arbres_approche.py lire <dossier des plans .mp4> <carte_ile.zip> [--planche trous.jpg]
        cherche dans les vidéos un arbre qui perd un morceau (changements_film.py) : 0 attendu
Le journal de la partie donne aussi le compte exact du jeu, sur chaque ligne « mesure » : « ARBRES COUPES 0 sur N » (fr.heraliz.noyau.client.leger.Temoin).

Chaque arbre : son pied, sa hauteur, la direction d'où il se voit en entier de 16 à 92 blocs (vérifiée dans la carte le 24/12) et la hauteur de l'œil.
Vitesses : marche 4,3, course 5,6, voiture 20 blocs par seconde. Les deux seuils sont passés dans les deux sens : 32 et 72 blocs (ReglagesLegers)."""
import json
import math
import re
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent.parent
sys.path[:0] = [str(RACINE / "outils"), str(RACINE / "outils/capture")]
import film_ile as F  # noqa: E402

F.TAILLE = (960, 540)
import changements_film as C  # noqa: E402

LOIN, PRES = 92, 16
VITESSES = {"marche": 4.3, "course": 5.6, "voiture": 20.0}
# nom : pied, hauteur en blocs, direction (degrés, 0 : sud, 90 : est), hauteur de l'œil au-dessus du pied, vitesses
ARBRES = {
    "camping_hetre": ((-13, 79, 897), 14, 0, 20, ("marche", "course", "voiture")),
    "marbois_sapin": ((-1289, 81, -169), 21, 70, 20, ("course", "voiture")),
    "vertigny_platane": ((453, 71, 280), 13, 30, 20, ("marche", "course", "voiture")),
    "vertigny_geant": ((420, 111, 282), 12, 20, 2, ("course",)),
    "clairval_tilleul": ((215, 77, 404), 7, 20, 9, ("course",)),
    "camping_platane": ((-56, 72, 867), 13, 90, 14, ("course",)),
    "belcourt_pin": ((-988, 94, -710), 15, 120, 20, ("course",)),
}


def plans():
    l = []
    for nom, ((x, y, z), h, az, oeil, vitesses) in ARBRES.items():
        dx, dz = math.sin(math.radians(az)), math.cos(math.radians(az))
        bout = lambda d: [round(x + 0.5 + dx * d, 2), y + oeil, round(z + 0.5 + dz * d, 2)]  # noqa: E731
        for v in vitesses:
            for sens, a, b in (("vers", LOIN, PRES), ("depuis", PRES, LOIN)):
                l.append({"nom": "%s_%s_%s" % (nom, v, sens), "secondes": round((LOIN - PRES) / VITESSES[v], 2), "elan": 0.5, "bout": 1, "heure": "12:00", "nuages": 0,
                          "points": [bout(a), bout(b)], "vers": [[x + 0.5, y + 0.45 * h, z + 0.5]]})
    return l


def ecrire():
    e = [{"attendre": 60}, {"fermer": True}, {"attendre": 20}, {"console": "gamemode spectator @j"}, {"cacher_hud": True}, {"console": "cycle pause"},
         {"console": "cycle heure 12:00"}, {"console": "weather clear 100000"}, {"profil": "performance"}, {"attendre": 40}]
    for p in plans():
        e += [{"travelling": p["nom"], **{k: v for k, v in p.items() if k != "nom"}, "taille": list(F.TAILLE), "vue": F.VUE, "pose": 200},
              {"mesurer": p["nom"], "secondes": 1}]
    # en temps réel, avec le retard d'une vraie machine : tout droit au-dessus des arbres (11 puis 22 blocs par seconde), demi-tours, regard qui tourne
    for nom, x, y, z, cap in (("foret", -1546.1, 92, 58.7, 45), ("camping", -13, 100, 800, 0), ("marbois", -1289, 104, -80, 180)):
        e += [{"console": "execute in minecraft:overworld run tp @j %s %s %s %d 12" % (x, y, z, cap)}, {"attendre": 260}, {"regard": [cap, 12]}, {"mesurer": nom + "_depart", "secondes": 1}]
        for touches, vitesse in ((["key.forward"], "lent"), (["key.forward", "key.sprint"], "vite")):
            for n, c in (("aller", cap), ("retour", cap + 180)):
                c = (c + 180) % 360 - 180
                e += [{"regard": [c, 12]}, {"maintenir": touches, "ticks": 200}, {"mesurer": "%s_%s_%s" % (nom, vitesse, n), "secondes": 9}]
        for n in range(4):                                              # se retourner d'un coup, plusieurs fois
            e += [{"regard": [(cap + 180 * n) % 360 - 180, 6]}, {"attendre": 30}]
        e += [{"mesurer": nom + "_demi_tours", "secondes": 2}]
    s = {"_lisez_moi": ["Arbres à cheval sur plusieurs morceaux de carte : on s'en approche et on s'en éloigne à pied, en courant et en voiture (24/12). « ARBRES COUPES 0 » attendu sur chaque mesure.",
                        "Écrit par outils/capture/arbres_approche.py ecrire : changer les plans là-bas, jamais ici. Les vidéos se lisent avec la sous-commande « lire »."],
         "options": {"vue": F.VUE, "largeur": 960, "carte": "carte-ile", "taille": "960x540"}, "depart": 120, "etapes": e + [{"fin": True}]}
    f = RACINE / "outils/capture/scripts/ci_arbres_approche.json"
    f.write_text(re.sub(r"\n {4,}|\n {3}(?=[\]}])", " ", json.dumps(s, ensure_ascii=False, indent=1)) + "\n", encoding="utf-8")
    print("%s : %d plans, %d images, %d mesures" % (f.name, len(plans()), sum(round(p["secondes"] * F.IPS) for p in plans()), sum("mesurer" in q for q in e)))
    return 0


def main():
    if sys.argv[1:2] == ["ecrire"]:
        return ecrire()
    if sys.argv[1:2] == ["lire"] and len(sys.argv) >= 4:
        F.PLANS = plans()
        return C.arbres(sys.argv[2], sys.argv[3], sys.argv[5] if sys.argv[4:5] == ["--planche"] else None, [])
    raise SystemExit(__doc__)


if __name__ == "__main__":
    sys.exit(main())
