#!/usr/bin/env python3
"""Grands objets de la nouvelle carte (véhicules, épaves, rue, campagne) dans le vrai jeu : écrit le petit monde d'essai parcelles/grands_objets.zip et le
script qui le photographie (ci_grands_objets.json), joué par outils/jeu_essai.py (option « carte_locale »).

    python outils/capture/grands_objets.py                     écrit le monde et le script
    python outils/capture/grands_objets.py --lire journal.txt  compare les positions du joueur (journal de la capture) à celles attendues

Trois choses à voir : chaque objet de près, sous deux angles ; la même rangée de plus en plus loin (versions de loin à 44 et 96 blocs) ; un vrai joueur qui
marche dans l'autocar, la remorque, la caravane, la benne du camion et sur l'escabeau. Les trajets et les arrivées sont ceux de
modules/monde/outils/meubles2/entrees.py."""
import argparse
import json
import math
import re
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
DEPOT = ICI.parents[1]
sys.path[:0] = [str(ICI), str(DEPOT / "modules/monde/outils/meubles2")]
import entrees  # noqa: E402
from fluidite_meubles import Decor  # noqa: E402
PREVUS = json.loads((DEPOT / "outils/ile/donnees/props_prevus.json").read_text(encoding="utf-8"))
GRANDS = json.loads((DEPOT / "outils/ile/donnees/grands_objets.json").read_text(encoding="utf-8"))
PAROIS = json.loads((DEPOT / "outils/ile/donnees/conteneurs.json").read_text(encoding="utf-8"))
SOL, ECART = -60, 8                              # première case libre au-dessus du monde plat ; blocs entre deux objets
VUE = 12                                         # distance de vue des photos de loin, en tronçons
JUSTE = 1.5                                      # écart permis entre le vrai joueur et le joueur simulé, en points (16 = un bloc)
# trois rangées qui regardent le sud (z = place du devant) ; un nom en t1_ à t7_ : le conteneur à fouiller
RANGEES = [(60, ["t4_camion_militaire_abime", "t1_caravane_abandonnee", "t2_barque_peche", "t2_semi_remorque_couche_arriere"]),
           (200, ["autocar_accidente", "semi_remorque_couche", "camion_militaire_abime", "caravane_abandonnee", "charrette_foin", "tracteur_rouille", "barque_peche", "barque_retournee",
                  "helicoptere_ecrase", "helicoptere_pose", "avion_leger_epave", "avion_chasse_abime", "bimoteur_verins", "voile_parachute"]),
           (340, ["totem_station", "panneau_publicitaire", "kiosque_journaux", "mat_stade", "but_football", "but_football_couche", "cheminee_brique", "cheminee_brique_petite",
                  "table_pique_nique", "tronc_couche", "barriere_levante_baissee", "barriere_levante_levee", "cible_tir", "croix_pharmacie_mat", "escabeau_piste", "panneau_affichage"]),
           (450, ["canot_sauvetage", "toboggan_evacuation", "voilier_echoue", "barque_a_flot"])]
LOIN = [("autocar_accidente", (24, 42, 47, 70, 94, 99, 125)), ("avion_chasse_abime", (42, 47, 94, 99)), ("voile_parachute", (42, 47, 94, 99)), ("totem_station", (42, 47, 94, 99)),
        ("but_football", (42, 47, 94, 99))]


def taille(nom):
    if nom in GRANDS:
        return GRANDS[nom]["taille"]
    return PREVUS["heraliz_decors:" + re.sub(r"^t\d_", "", nom)]["taille"]


def poser(d, nom, x, z):
    """Objet qui regarde le sud ; (x, z) : coin gauche de sa rangée de devant."""
    l, h, p = taille(nom)
    if re.match(r"t\d_", nom):                                        # conteneur : bloc principal au milieu, parties invisibles autour
        mx, mz = x + l // 2, z - p // 2
        d.bloc(mx, SOL, mz, "heraliz_loot:%s[facing=south]" % nom)
        for i, j, k in PAROIS[nom]["cellules"]:
            if (i, j, k) != (0, 0, 0):
                d.bloc(mx + i, SOL + j, mz + k, "heraliz_loot:partie[dx=%d,dy=%d,dz=%d]" % (i + 3, j, k + 3))
        return
    for n, i0, j0, k0 in GRANDS[nom]["objets"] if nom in GRANDS else [[nom, 0, 0, 0]]:
        a, b, c = PREVUS["heraliz_decors:" + n]["taille"]
        for q in range(a * b * c):
            i, k, j = q % a, q // a % c, q // (a * c)
            d.bloc(x + i0 + i, SOL + j0 + j, z - k0 - k, "heraliz_decors:%s[%sfacing=south]" % (n, "case=%d," % q if a * b * c > 1 else ""))


def places():
    out = {}
    for z, noms in RANGEES:
        x = 40
        for nom in noms:
            out[nom] = (x, z)
            x += taille(nom)[0] + ECART
        assert x < 500, "rangée trop longue"
    return out


def tp(x, y, z):
    return {"console": "execute in minecraft:overworld run tp @j %.2f %.2f %.2f 0 0" % (x, y, z)}


def photo(nom, oeil, cible, attendre=50):
    """Le joueur (spectateur) se place, regarde, et la photo est prise ; deux visées : la première fait charger les morceaux de carte."""
    return [tp(oeil[0], oeil[1] - 1.62, oeil[2]), {"attendre": attendre}, {"viser": [round(c, 2) for c in cible]}, {"attendre": 4}, {"viser": [round(cible[0], 2), round(cible[1] + 0.02, 2), round(cible[2], 2)]},
            {"attendre": 16}, {"capture": nom}]


def scenario(P):
    e = [{"attendre": 60}, {"fermer": True}, {"console": "difficulty peaceful"}, {"console": "gamerule doDaylightCycle false"}, {"console": "gamerule doMobSpawning false"},
         {"console": "gamerule randomTickSpeed 0"}, {"console": "cycle pause"}, {"console": "cycle heure 10:30"}, {"console": "weather clear 100000"}, {"console": "gamemode spectator @j"},
         {"cacher_hud": True}, {"fov": 60}, tp(-600, SOL + 2, -600), {"attendre": 60}, {"vue": VUE}, {"attendre": 40}, tp(120, SOL + 2, 230), {"attendre": 260}]
    for nom, (x, z) in P.items():                                     # de près : trois quarts avant gauche, trois quarts arrière droit
        l, h, p = taille(nom)
        c = (x + l / 2, SOL + h * 0.45, z + 1 - p / 2)
        r = 0.5 * math.sqrt(l * l + p * p + h * h) / math.tan(math.radians(30)) * 0.92 + 0.8
        for vue, dx, dz in (("avant", -0.62, 0.78), ("arriere", 0.70, -0.71)):
            y = SOL + max(1.75, h * 0.62)
            e += photo("%s_%s" % (nom, vue), (c[0] + dx * r, y, c[2] + dz * r), c)
    e.append({"fov": 30})
    for nom, distances in LOIN:                                       # la même chose de plus en plus loin, au zoom
        (x, z), (l, h, p) = P[nom], taille(nom)
        for q in distances:
            e += photo("loin_%s_%03d" % (nom, q), (x + l / 2 - 0.25 * q, SOL + 3.0, z + 0.97 * q), (x + l / 2, SOL + h * 0.45, z + 1 - p / 2), 70)
    e += [{"fov": 70}, {"console": "gamemode adventure @j"}]
    for n, (nom, quoi, depart, trajets, sauts, haut, _) in enumerate(entrees.ESSAIS):
        x, z = P[nom]
        e += [tp(x + depart[0] / 16, SOL, z + 1 - depart[2] / 16), {"attendre": 60}]
        for i, (dx, dd, ticks) in enumerate(trajets):
            touches = ["key.forward"] + (["key.jump"] if i in sauts else []) + (["key.sneak"] if haut < 1.8 else [])
            # « maintenir » rend la main tout de suite : on attend la fin de la marche, puis l'arrêt du joueur
            e += [{"regard": [{(1, 0): -90, (-1, 0): 90, (0, 1): 180, (0, -1): 0}[(dx, dd)], 8]}, {"attendre": 2}, {"maintenir": touches, "ticks": ticks}, {"attendre": ticks + entrees.ARRET}]
        e += [{"position": "essai %d" % n}, {"capture": "marche_%d_%s" % (n, nom)}]
    return e + [{"fin": True}]


def lire(journal, P):
    """Compare les positions du journal à celles du joueur simulé (entrees.py) : le passage est bon si le vrai joueur arrive au même endroit, dans l'arrivée voulue."""
    t = Path(journal).read_text(encoding="utf-8", errors="replace")
    blocs, grands = entrees.tables()
    rates = 0
    for n, essai in enumerate(entrees.ESSAIS):
        nom, quoi, (x0, y0, d0, x1, y1, d1) = essai[0], essai[1], essai[6]
        prevu, _ = entrees.arrivee(essai, blocs, grands)
        q = re.search(r"position essai %d : (\S+) (\S+) (\S+)" % n, t)
        if not q:
            print("ABSENT", nom, quoi)
            rates += 1
            continue
        x, z = P[nom]
        a = ((float(q[1]) - x) * 16, (float(q[2]) - SOL) * 16, (z + 1 - float(q[3])) * 16)
        ecart = max(abs(i - j) for i, j in zip(a, prevu))
        ok = x0 - 1 <= a[0] <= x1 + 1 and y0 - 1 <= a[1] <= y1 + 1 and d0 - 1 <= a[2] <= d1 + 1 and ecart <= JUSTE
        rates += not ok
        print("%s  %-24s %-62s x %.1f, y %.1f, d %.1f ; simulé x %.1f, y %.1f, d %.1f (écart %.1f)" % ("ok  " if ok else "RATÉ", nom, quoi, *a, *prevu, ecart))
    return rates


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--lire", help="journal de la capture : contrôle des entrées par le vrai joueur")
    a = ap.parse_args()
    P = places()
    if a.lire:
        sys.exit(1 if lire(a.lire, P) else 0)
    d = Decor()
    for z, noms in RANGEES:                                           # une dalle de béton sous chaque rangée
        d.remplir((34, SOL - 1, z - 18), (P[noms[-1]][0] + 12, SOL - 1, z + 6), "gray_concrete")
    x, z = P["barque_a_flot"]
    d.remplir((x - 3, SOL - 1, z - 9), (x + 5, SOL - 1, z + 3), "water")
    for nom, (x, z) in P.items():
        poser(d, nom, x, z)
    zip_ = ICI / "parcelles/grands_objets.zip"
    d.ecrire(zip_)
    s = {"_lisez_moi": ["Grands objets de la nouvelle carte (24/12) : de près, de loin, et un joueur qui entre dedans. Écrit par outils/capture/grands_objets.py, jamais à la main.",
                        "Après la partie : python outils/capture/grands_objets.py --lire <journal de la capture>"],
         "options": {"monde": "plat", "carte_locale": "outils/capture/parcelles/grands_objets.zip", "vue": VUE, "largeur": 1280}, "depart": 120, "etapes": scenario(P)}
    f = ICI / "scripts/ci_grands_objets.json"
    f.write_text(json.dumps(s, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("%d objets, %d étapes, %d photos ; %s (%d Ko)" % (len(P), len(s["etapes"]), sum("capture" in q for q in s["etapes"]), zip_.name, zip_.stat().st_size // 1024))


if __name__ == "__main__":
    main()
