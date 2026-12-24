#!/usr/bin/env python3
"""« Zéro lag » des meubles, des conteneurs neufs et des arbres modelés (24/12) : écrit le script de mesure ci_fluidite_meubles.json et son décor
(donnees/fluidite_meubles.json.gz), posé d'un coup par le serveur d'essai (option « decor » de outils/jeu_essai.py).

    python outils/capture/fluidite_meubles.py [--parcelles DOSSIER]      (DOSSIER : parcelle_neuve.json et parcelle_ancienne.json, 200 arbres)

Décor, dans un monde plat : une rue de 24 pièces meublées (bureaux, archives, serveurs, réserves), puis deux parcelles de 96 x 96 avec les mêmes 200
arbres, modelés d'un côté, en blocs (la forêt d'avant) de l'autre. Mesures à plusieurs endroits, dans la même partie, en alternant (/legers) :
« legers » (ce que verront les joueurs), « entiers » (sans version légère) et « sans » (rien n'est dessiné : les mêmes pièces, vides).
But : moins de 2 % d'écart entre « legers » et « sans » dans la rue ; en forêt, pas plus cher que les arbres en blocs.

Les pièces ne prennent que des meubles présents dans le dépôt : à relancer quand d'autres arrivent."""
import argparse
import gzip
import json
import random
from pathlib import Path

ICI = Path(__file__).resolve().parent
DEPOT = ICI.parents[1]
DECORS = DEPOT / "modules/monde/src/client/resources/assets/heraliz_decors/blockstates"
FOUILLE = DEPOT / "modules/loot/src/commun/resources/assets/heraliz_loot/meubles_fouillables.json"
X0, Z0, SOL = 1000, 1000, -61                   # rue : x croissant ; SOL : dernier bloc plein du monde plat
L, P, H, N = 10, 8, 4, 12                       # intérieur d'une pièce (x, z, y), pièces par côté
DROITE = {"south": (1, 0), "north": (-1, 0), "east": (0, -1), "west": (0, 1)}       # la droite de celui qui regarde le meuble
AVANT = {"south": (0, 1), "north": (0, -1), "east": (1, 0), "west": (-1, 0)}
# largeur, hauteur, profondeur des meubles qui ont plusieurs cases (les autres : une seule)
TAILLES = {"bureau_travail": (2, 1, 1), "bureau_metal": (2, 1, 1), "bureau_renverse": (2, 1, 1), "classeur_metal": (1, 2, 1), "classeur_ouvert": (1, 2, 1), "classeur_tombe": (1, 1, 2),
           "etagere_archives": (2, 2, 1), "etagere_archives_vide": (2, 2, 1), "etagere_archives_penchee": (2, 2, 1), "etagere_archives_tombee": (2, 1, 2), "baie_serveurs": (1, 2, 1),
           "baie_serveurs_eteinte": (1, 2, 1), "baie_serveurs_ouverte": (1, 2, 1), "baie_serveurs_tombee": (1, 1, 2)}


class Decor:
    def __init__(self):
        self.palette, self.rang, self.blocs, self.avant, self.pris, self.compte = [], {}, [], [], set(), {"meubles": 0, "conteneurs": 0}

    def bloc(self, x, y, z, nom):
        if nom not in self.rang:
            self.rang[nom] = len(self.palette)
            self.palette.append(nom)
        self.blocs += [x, y, z, self.rang[nom]]

    def remplir(self, a, b, nom):
        self.avant.append("fill %d %d %d %d %d %d %s" % (*a, *b, nom))

    def cases(self, x, y, z, nom, vers):
        l, h, p = TAILLES.get(nom, (1, 1, 1))
        d, a = DROITE[vers], AVANT[vers]
        return [(x + d[0] * i - a[0] * k, y + j, z + d[1] * i - a[1] * k) for j in range(h) for k in range(p) for i in range(l)]

    def meuble(self, x, y, z, nom, vers, niveau=None, piece=None):
        """Un meuble, ou son conteneur (niveau) ; rien si la place est prise ou s'il sort de la pièce."""
        c = self.cases(x, y, z, nom, vers)
        if not (DECORS / (nom + ".json")).exists() or any(q in self.pris for q in c):
            return False
        if piece and any(not (piece[0] <= q[0] <= piece[1] and piece[2] <= q[2] <= piece[3]) for q in c):
            return False
        self.pris.update(c)
        if niveau:
            self.bloc(x, y, z, "heraliz_loot:%s_%s[facing=%s]" % (niveau, nom, vers))          # ses autres cases se posent toutes seules
            self.compte["conteneurs"] += 1
        else:
            for n, q in enumerate(c):
                self.bloc(*q, "heraliz_decors:%s[%sfacing=%s]" % (nom, "case=%d," % n if len(c) > 1 else "", vers))
            self.compte["meubles"] += 1
        return True


def pieces(d, fouille):
    alea = random.Random(24)
    y = SOL + 1
    d.remplir((X0 - 20, SOL, Z0 - 4), (X0 + N * (L + 1) + 20, SOL, Z0 + 4), "minecraft:gray_concrete")
    for n in range(N):
        for cote in (-1, 1):
            x0, x1 = X0 + n * (L + 1) + 1, X0 + n * (L + 1) + L
            z0, z1 = (Z0 - 5 - P, Z0 - 6) if cote < 0 else (Z0 + 6, Z0 + 5 + P)               # intérieur
            for a in range(0, 1):
                d.remplir((x0 - 1, SOL, z0 - 1), (x1 + 1, y + H, z1 + 1), "minecraft:white_concrete")
                d.remplir((x0, SOL, z0), (x1, SOL, z1), "minecraft:%s_planks" % ("spruce", "oak", "dark_oak")[n % 3])
                d.remplir((x0, y, z0), (x1, y + H - 1, z1), "minecraft:air")
                f = z1 + 1 if cote < 0 else z0 - 1                                             # façade : porte au milieu, deux fenêtres
                d.remplir((x0 + 4, y, f), (x0 + 4, y + 1, f), "minecraft:air")
                for w in (x0 + 1, x0 + 7):
                    d.remplir((w, y + 1, f), (w + 1, y + 2, f), "minecraft:glass_pane[east=true,west=true]")
            boite, vers, dos = (x0, x1, z0, z1), ("south", "north")[cote > 0], ("north", "south")[cote > 0]
            fond, devant = (z0, z1) if cote < 0 else (z1, z0)
            s = 1 if cote < 0 else -1                                                         # du fond vers la rue
            loot = [0]

            def mettre(x, dz, nom, face, chance=0.0):
                niveaux = fouille.get(nom)
                niv = alea.choice(niveaux) if niveaux and loot[0] < 17 and alea.random() < chance else None
                if d.meuble(x, y, fond + s * dz, nom, face, niv, boite) and niv:
                    loot[0] += 1
            genre = (n * 2 + (cote > 0)) % 4
            if genre == 0:                                                                    # bureaux
                for x in (x0, x0 + 1, x0 + 3, x0 + 4, x0 + 6, x0 + 8, x0 + 9):
                    mettre(x, 0, alea.choice(["classeur_metal", "classeur_ouvert"]), vers, 0.8)
                for x in (x0 + 1, x0 + 5):
                    for dz in (3, 5):
                        mettre(x if cote < 0 else x + 1, dz, alea.choice(["bureau_travail", "bureau_travail", "bureau_metal"]), vers, 0.6)
                        mettre(x + 3, dz, alea.choice(["chaise_bureau", "chaise_bureau_renversee"]), dos)
                for nom in ("cartons_archives", "cartons_eventres", "papiers_au_sol", "papiers_au_sol", "bureau_renverse", "classeur_tombe", "cartons_archives", "cartons_eventres"):
                    for _ in range(8):
                        if d.meuble(alea.randint(x0, x1), y, alea.randint(z0, z1), nom, alea.choice(list(AVANT)), "t2" if nom in fouille and loot[0] < 17 else None, boite):
                            loot[0] += nom in fouille
                            break
            elif genre == 1:                                                                  # archives
                for dz in (0, 2, 4):
                    for x in (x0, x0 + 2, x0 + 6, x0 + 8):
                        mettre(x if cote < 0 else x + 1, dz, alea.choice(["etagere_archives", "etagere_archives", "etagere_archives", "etagere_archives_vide", "etagere_archives_penchee"]), vers, 0.9)
                for nom in ("etagere_archives_tombee", "cartons_archives", "cartons_eventres", "cartons_archives", "papiers_au_sol", "papiers_au_sol", "cartons_eventres"):
                    for _ in range(12):
                        if d.meuble(alea.randint(x0, x1), y, alea.randint(z0, z1), nom, alea.choice(list(AVANT)), "t3" if nom in fouille and loot[0] < 17 else None, boite):
                            loot[0] += nom in fouille
                            break
            elif genre == 2:                                                                  # serveurs
                for dz, face in ((0, vers), (3, dos), (4, vers)):
                    for x in range(x0, x1 + 1):
                        if x - x0 in (4, 5):
                            continue
                        mettre(x, dz, alea.choice(["baie_serveurs", "baie_serveurs", "baie_serveurs_eteinte", "baie_serveurs_ouverte"]), face, 0.9)
                for nom in ("baie_serveurs_tombee", "cables_au_sol", "cables_au_sol", "bureau_travail", "chaise_bureau", "cartons_eventres", "dalle_plafond_tombee"):
                    for _ in range(12):
                        if d.meuble(alea.randint(x0, x1), y, alea.randint(z0, z1), nom, alea.choice(list(AVANT)), "t4" if nom in fouille and loot[0] < 17 else None, boite):
                            loot[0] += nom in fouille
                            break
            else:                                                                             # réserve en désordre
                noms = ["cartons_archives", "cartons_eventres", "etagere_archives", "etagere_archives_tombee", "etagere_archives_penchee", "classeur_tombe", "classeur_metal",
                        "bureau_metal", "bureau_renverse", "chaise_bureau_renversee", "papiers_au_sol", "baie_serveurs_tombee"]
                for _ in range(60):
                    nom = alea.choice(noms)
                    niv = alea.choice(fouille[nom]) if nom in fouille and loot[0] < 17 else None
                    if d.meuble(alea.randint(x0, x1), y, alea.randint(z0, z1), nom, alea.choice(list(AVANT)), niv, boite):
                        loot[0] += bool(niv)
            for x in range(x0, x1 + 1):                                                       # plafond
                for z in range(z0, z1 + 1):
                    if (x + z) % 2 == 0:
                        i, j = x - x0, z - z0
                        nom = "neon_plafonnier" if i % 4 == 1 and j % 4 == 1 else "faux_plafond_casse" if alea.random() < 0.12 else "neon_decroche" if alea.random() < 0.03 else "faux_plafond"
                        d.meuble(x, y + H - 1, z, nom, "south", None, boite)


def parcelle(d, fichier, x0, z0):
    o = json.loads(Path(fichier).read_text(encoding="utf-8"))
    for x, y, z, b in o["blocs"]:
        d.bloc(x0 + x, SOL + 1 + y, z0 + z, b)
    return o["taille"]


def etapes(foret):
    E = []

    def console(*c):
        E.extend({"console": x} for x in c)

    def aller(x, y, z, lacet, tangage, attendre):
        console("execute in minecraft:overworld run tp @j %.2f %.2f %.2f %g %g" % (x, y, z, lacet, tangage))
        E.append({"attendre": attendre})
        E.append({"regard": [lacet, tangage]})
        console("time set 6000")

    def mesures(nom, modes, photo=True):
        """Le même endroit, dans la même partie : ce que voient les joueurs, sans version légère, sans rien."""
        vus = {}
        for m in modes:
            E.append({"commande": "legers " + {"legers": "oui", "entiers": "non", "sans": "sans"}[m]})
            E.append({"attendre": 170})
            vus[m] = vus.get(m, 0) + 1
            E.append({"mesurer": "%s__%s_%d" % (nom, m, vus[m]), "secondes": 6})
            if photo and vus[m] == 1:
                E.append({"capture": "m_%s_%s" % (nom, m)})
    console("difficulty peaceful", "gamerule doDaylightCycle false", "gamerule doWeatherCycle false", "gamerule doMobSpawning false", "gamerule randomTickSpeed 0", "gamerule sendCommandFeedback true",
            "time set 6000", "weather clear", "gamemode spectator @j")
    E.append({"cacher_hud": True})
    yeux, milieu = SOL + 1 + 1.62, X0 + N * (L + 1) / 2
    aller(milieu, yeux + 3, Z0, -90, 0, 160)
    console("execute in minecraft:overworld run function essai:rue")
    E.append({"attendre": 260})
    ordre = ["legers", "sans", "entiers", "sans", "legers", "sans", "legers"]
    p6 = X0 + 6 * (L + 1)
    for nom, x, y, z, a, b in (("rue_en_long", milieu, yeux, Z0 + 0.5, -90, 0), ("rue_devant_fenetre", p6 + 8.5, yeux, Z0 - 0.5, 180, 0), ("dans_les_bureaux", X0 + 4 * (L + 1) + 9.5, yeux, Z0 - 6.5, 145, 12),
                               ("dans_les_archives", X0 + 4 * (L + 1) + 5.5, yeux, Z0 + 7, 0, 5), ("dans_les_serveurs", X0 + 5 * (L + 1) + 5.5, yeux, Z0 - 6.5, 180, 5), ("bout_de_rue", X0 - 14, yeux + 1, Z0 + 0.5, -90, 0),
                               ("au_dessus", X0 - 6, SOL + 16, Z0 + 0.5, -90, 28)):
        aller(x, y, z, a, b, 60)
        E.append({"commande": "legers"})
        mesures(nom, ordre)
    # courir d'un bout à l'autre de la rue : les pires images pendant les changements de version
    for m in ("legers", "sans", "legers", "sans"):
        E.append({"commande": "legers " + {"legers": "oui", "sans": "sans"}[m]})
        aller(X0 - 14, yeux, Z0 + 0.5, -90, 0, 170)
        k = sum(1 for e in E if str(e.get("mesurer", "")).startswith("course__" + m)) + 1
        E.append({"maintenir": ["key.forward", "key.sprint"], "ticks": 165})
        E.append({"mesurer": "course__%s_%d" % (m, k), "secondes": 8})
    if foret:
        (nx, nz), (ax, az), t = foret
        aller(nx + t / 2, SOL + 30, nz + t / 2, -90, 20, 160)
        console("execute in minecraft:overworld run function essai:foret_neuve")
        E.append({"attendre": 200})
        aller(ax + t / 2, SOL + 30, az + t / 2, -90, 20, 160)
        console("execute in minecraft:overworld run function essai:foret_ancienne")
        E.append({"attendre": 400})
        for nom, dx, y, dz, a, b in (("foret_dedans", 48.5, yeux, 40.5, -90, -8), ("foret_lisiere", -8, yeux, 48.5, -90, -6), ("foret_de_loin", -60, yeux + 6, 48.5, -90, 0), ("foret_cimes", -10, SOL + 26, 48.5, -90, 14)):
            aller(nx + dx, y, nz + dz, a, b, 80)
            E.append({"commande": "legers"})
            mesures(nom, ["legers", "sans", "entiers", "sans", "legers"])
            E.append({"commande": "legers oui"})
            aller(ax + dx, y, az + dz, a, b, 220)
            E.append({"mesurer": "%s__blocs_1" % nom, "secondes": 6})
            E.append({"capture": "m_%s_blocs" % nom})
            aller(nx + dx, y, nz + dz, a, b, 220)
            E.append({"mesurer": "%s__legers_3" % nom, "secondes": 6})
            aller(ax + dx, y, az + dz, a, b, 220)
            E.append({"mesurer": "%s__blocs_2" % nom, "secondes": 6})
    E.append({"commande": "legers oui"})
    E.append({"attendre": 20})
    E.append({"fin": True})
    return E


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--parcelles", type=Path, help="dossier de parcelle_neuve.json et parcelle_ancienne.json (forêt) ; sans lui : celles du décor déjà écrit")
    a = ap.parse_args()
    donnees = ICI / "donnees/fluidite_meubles.json.gz"
    avant = json.loads(gzip.decompress(donnees.read_bytes())) if donnees.exists() else {}
    fouille = {k: v["niveaux"] for k, v in json.loads(FOUILLE.read_text(encoding="utf-8")).items()} if FOUILLE.exists() else {}
    rue = Decor()
    pieces(rue, fouille)
    F = {"rue": rue}
    foret = None
    if a.parcelles:
        for nom, f, x in (("foret_neuve", "parcelle_neuve.json", X0 + 400), ("foret_ancienne", "parcelle_ancienne.json", X0 + 800)):
            F[nom] = Decor()
            t = parcelle(F[nom], a.parcelles / f, x, Z0)
            foret = ((X0 + 400, Z0), (X0 + 800, Z0), t[0])
    o = {n: {"avant": d.avant, "palette": d.palette, "blocs": d.blocs} for n, d in F.items()}
    for n in ("foret_neuve", "foret_ancienne"):
        if n not in o and n in avant.get("fonctions", {}):
            o[n] = avant["fonctions"][n]
            foret = ((X0 + 400, Z0), (X0 + 800, Z0), 96)
    donnees.parent.mkdir(exist_ok=True)
    donnees.write_bytes(gzip.compress(json.dumps({"fonctions": o}, separators=(",", ":")).encode(), 9, mtime=0))
    s = {"_lisez_moi": ["« Zéro lag » des meubles neufs, des conteneurs neufs et des arbres modelés (24/12) : une rue de %d pièces (%d meubles, %d conteneurs) et une forêt de 200 arbres, mesurées avec les versions légères, sans, et vides, dans la même partie." % (2 * N, rue.compte["meubles"], rue.compte["conteneurs"]),
                        "Écrit par outils/capture/fluidite_meubles.py, jamais à la main. Tableau « même endroit, même partie » à la fin du journal de la tâche."],
         "options": {"monde": "plat", "vue": 10, "largeur": 1600, "decor": "donnees/fluidite_meubles.json.gz"}, "depart": 120, "etapes": etapes(foret)}
    lignes = ",\n".join("  " + json.dumps(e, ensure_ascii=False) for e in s["etapes"])
    texte = json.dumps({k: v for k, v in s.items() if k != "etapes"}, ensure_ascii=False, indent=1).rstrip()[:-1].rstrip() + ',\n "etapes": [\n' + lignes + "\n ]\n}\n"
    json.loads(texte)
    (ICI / "scripts/ci_fluidite_meubles.json").write_text(texte, encoding="utf-8")
    print("%d pièces : %d meubles, %d conteneurs ; forêt : %s ; %d étapes ; décor %d Ko" % (2 * N, rue.compte["meubles"], rue.compte["conteneurs"], "oui" if foret else "non", len(s["etapes"]), donnees.stat().st_size // 1024))


if __name__ == "__main__":
    main()
