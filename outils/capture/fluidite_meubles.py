#!/usr/bin/env python3
"""« Zéro lag » des meubles et des conteneurs neufs (24/12) : écrit le petit monde d'essai parcelles/meubles.zip et le script qui le mesure
(ci_fluidite_meubles.json), joué par outils/jeu_essai.py (option « carte_locale », monde plat autour).

    python outils/capture/fluidite_meubles.py [--ile DOSSIER]        (DOSSIER : régions de la nouvelle île, pour reprendre les deux extraits)

Le monde : une rue de 24 pièces meublées serré (bureaux, archives, serveurs, réserves) ; un morceau du vrai Bunker des Bois autour de sa salle
d'archives ; la vraie rue centrale de Bellerive, 192 x 192 blocs, avec ses meubles derrière les fenêtres. Les deux derniers sont copiés de l'île et gardés
dans donnees/extraits_ile.npz. Mesures dans la même partie, en alternant (/legers) : « legers » (ce que verront les joueurs), « entiers » (sans version
légère) et « sans » (aucun meuble dessiné : les mêmes lieux, vides). But : moins de 2 % d'écart entre « legers » et « sans ».

Les pièces ne prennent que des meubles présents dans le dépôt : à relancer quand d'autres arrivent. Besoin : numpy (et numba avec --ile)."""
import argparse
import json
import random
import sys
import tempfile
import zipfile
from pathlib import Path

import numpy as np

ICI = Path(__file__).resolve().parent
DEPOT = ICI.parents[1]
sys.path[:0] = [str(DEPOT / "outils/ile"), str(DEPOT / "maquettes/visuel_23dec/outils")]
import blocs as B  # noqa: E402
import monde as M  # noqa: E402
DECORS = DEPOT / "modules/monde/src/client/resources/assets/heraliz_decors/blockstates"
FOUILLE = DEPOT / "modules/loot/src/commun/resources/assets/heraliz_loot/meubles_fouillables.json"
X0, Z0, SOL = 40, 40, -61                       # rue : x croissant ; SOL : dernier bloc plein du monde plat
PAROIS = DEPOT / "outils/ile/donnees/conteneurs.json"
EXTRAITS = ICI / "donnees/extraits_ile.npz"
# morceaux copiés de l'île : région, coin (x et z multiples de 16), taille, et coin où ils sont posés ici
LIEUX = {"bunker": ((-1, 0), (-400, 70, 144), (96, 48, 96), (32, -64, 336)), "bellerive": ((-1, 2), (-416, 60, 1232), (192, 80, 192), (320, -64, 0))}
L, P, H, N = 10, 8, 4, 12                       # intérieur d'une pièce (x, z, y), pièces par côté
DROITE = {"south": (1, 0), "north": (-1, 0), "east": (0, -1), "west": (0, 1)}       # la droite de celui qui regarde le meuble
AVANT = {"south": (0, 1), "north": (0, -1), "east": (1, 0), "west": (-1, 0)}
# largeur, hauteur, profondeur des meubles qui ont plusieurs cases (les autres : une seule)
TAILLES = {"bureau_travail": (2, 1, 1), "bureau_metal": (2, 1, 1), "bureau_renverse": (2, 1, 1), "classeur_metal": (1, 2, 1), "classeur_ouvert": (1, 2, 1), "classeur_tombe": (1, 1, 2),
           "etagere_archives": (2, 2, 1), "etagere_archives_vide": (2, 2, 1), "etagere_archives_penchee": (2, 2, 1), "etagere_archives_tombee": (2, 1, 2), "baie_serveurs": (1, 2, 1),
           "baie_serveurs_eteinte": (1, 2, 1), "baie_serveurs_ouverte": (1, 2, 1), "baie_serveurs_tombee": (1, 1, 2)}


class Decor:
    """Le monde d'essai : une région (512 x 512), plate au départ."""

    def __init__(self):
        self.a = np.full((384, 512, 512), B.ID("minecraft:air"), np.uint16)
        for y, nom in ((0, "bedrock"), (1, "dirt"), (2, "dirt"), (3, "grass_block")):
            self.a[y] = B.ID("minecraft:" + nom)
        self.be, self.pris, self.compte = {}, set(), {"meubles": 0, "conteneurs": 0}
        self.parois = json.loads(PAROIS.read_text(encoding="utf-8"))

    def bloc(self, x, y, z, nom):
        self.a[y + 64, z, x] = B.ID(nom)

    def remplir(self, a, b, nom):
        self.a[a[1] + 64:b[1] + 65, a[2]:b[2] + 1, a[0]:b[0] + 1] = B.ID(nom)

    def cases(self, x, y, z, nom, vers):
        l, h, p = TAILLES.get(nom, (1, 1, 1))
        d, a = DROITE[vers], AVANT[vers]
        return [(x + d[0] * i - a[0] * k, y + j, z + d[1] * i - a[1] * k) for j in range(h) for k in range(p) for i in range(l)]

    def meuble(self, x, y, z, nom, vers, conteneur=None, piece=None):
        """Un meuble, ou le conteneur au même modèle ; rien si la place est prise ou s'il sort de la pièce."""
        c = self.cases(x, y, z, nom, vers)
        if not (DECORS / (nom + ".json")).exists() or any(q in self.pris for q in c):
            return False
        if piece and any(not (piece[0] <= q[0] <= piece[1] and piece[2] <= q[2] <= piece[3]) for q in c):
            return False
        self.pris.update(c)
        if conteneur:                                                                           # bloc principal et parties invisibles, comme sur l'île
            self.bloc(x, y, z, "heraliz_loot:%s[facing=%s]" % (conteneur, vers))
            d, a = DROITE[vers], AVANT[vers]
            for i, j, k in self.parois[conteneur]["cellules"]:
                dx, dz = d[0] * i + a[0] * k, d[1] * i + a[1] * k
                if (dx, j, dz) != (0, 0, 0):
                    self.bloc(x + dx, y + j, z + dz, "heraliz_loot:partie[dx=%d,dy=%d,dz=%d]" % (dx + 3, j, dz + 3))
            self.compte["conteneurs"] += 1
        else:
            for n, q in enumerate(c):
                self.bloc(*q, "heraliz_decors:%s[%sfacing=%s]" % (nom, "case=%d," % n if len(c) > 1 else "", vers))
            self.compte["meubles"] += 1
        return True

    def extrait(self, nom, o):
        """Un morceau de l'île, tel quel."""
        (_, _, _, (x, y, z)), a = LIEUX[nom], o[nom + "_a"]
        for e in map(str, o[nom + "_noms"]):                                                    # états déjà contrôlés par l'assembleur de l'île
            if e not in B._IDS:
                B._IDS[e] = len(B.NOMS)
                B.NOMS.append(e)
        noms = np.array([B._IDS[str(e)] for e in o[nom + "_noms"]], np.uint16)
        self.a[y + 64:y + 64 + a.shape[0], z:z + a.shape[1], x:x + a.shape[2]] = noms[a]
        for (i, j, k), d in json.loads(str(o[nom + "_be"])):
            d = {c: M.Octet(v) if c in ("state", "locked") else v for c, v in d.items()}
            if "ControllerPos" in d:
                d["ControllerPos"] = {"X": d["ControllerPos"][0] + x, "Y": d["ControllerPos"][1] + y, "Z": d["ControllerPos"][2] + z}
            self.be[(x + i, y + j, z + k)] = d

    def ecrire(self, zip_):
        with tempfile.TemporaryDirectory() as tmp:
            M.region(tmp, 0, 0, self.a, np.full((128, 128), "minecraft:plains", dtype=object), self.be, 9)
            zip_.parent.mkdir(exist_ok=True)
            with zipfile.ZipFile(zip_, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
                z.write(Path(tmp) / "r.0.0.mca", "essai/region/r.0.0.mca")


def copier_ile(regions):
    """Reprend les deux extraits dans les régions de l'île (dossier de fichiers r.<x>.<z>.mca)."""
    from rendu import anvil
    o = {}
    for nom, ((rx, rz), (x0, y0, z0), (l, h, p), _) in LIEUX.items():
        table, a, be = {"minecraft:air": 0}, np.zeros((h, p, l), np.uint16), []
        for px, pz, brut in anvil.troncons(Path(regions) / ("r.%d.%d.mca" % (rx, rz))):
            x, z = rx * 512 + px * 16 - x0, rz * 512 + pz * 16 - z0
            if not (0 <= x < l and 0 <= z < p):
                continue
            t = anvil.troncon(brut, (b"sections", b"block_entities"))
            for s in t["sections"]:
                y = s["Y"] * 16 - y0
                if "block_states" in s and y > -16 and y < h:
                    c = anvil.blocs_section(s, table).reshape(16, 16, 16)
                    a[max(0, y):min(h, y + 16), z:z + 16, x:x + 16] = c[max(0, -y):min(16, h - y)]
            for d in t.get("block_entities", []):
                q = (d.pop("x") - x0, d.pop("y") - y0, d.pop("z") - z0)
                if "ControllerPos" in d:
                    c = d["ControllerPos"]
                    d["ControllerPos"] = [c["X"] - x0, c["Y"] - y0, c["Z"] - z0]
                if 0 <= q[1] < h:
                    be.append((q, {k: v for k, v in d.items() if k != "keepPacked"}))
        o[nom + "_a"], o[nom + "_noms"], o[nom + "_be"] = a, np.array(sorted(table, key=table.get)), np.array(json.dumps(be))
        print("%s : %d états, %d entités de bloc" % (nom, len(table), len(be)))
    EXTRAITS.parent.mkdir(exist_ok=True)
    np.savez_compressed(EXTRAITS, **o)


def pieces(d, fouille):
    alea = random.Random(24)
    y = SOL + 1
    d.remplir((X0 - 20, SOL, Z0 - 4), (X0 + N * (L + 1) + 20, SOL, Z0 + 4), "minecraft:gray_concrete")
    for n in range(N):
        for cote in (-1, 1):
            x0, x1 = X0 + n * (L + 1) + 1, X0 + n * (L + 1) + L
            z0, z1 = (Z0 - 5 - P, Z0 - 6) if cote < 0 else (Z0 + 6, Z0 + 5 + P)               # intérieur
            d.remplir((x0 - 1, SOL, z0 - 1), (x1 + 1, y + H, z1 + 1), "minecraft:white_concrete")
            d.remplir((x0, SOL, z0), (x1, SOL, z1), "minecraft:%s_planks" % ("spruce", "oak", "dark_oak")[n % 3])
            d.remplir((x0, y, z0), (x1, y + H - 1, z1), "minecraft:air")
            f = z1 + 1 if cote < 0 else z0 - 1                                                # façade : porte au milieu, deux fenêtres
            d.remplir((x0 + 4, y, f), (x0 + 4, y + 1, f), "minecraft:air")
            for w in (x0 + 1, x0 + 7):
                d.remplir((w, y + 1, f), (w + 1, y + 2, f), "minecraft:glass_pane[east=true,west=true]")
            boite, vers, dos = (x0, x1, z0, z1), ("south", "north")[cote > 0], ("north", "south")[cote > 0]
            fond, devant = (z0, z1) if cote < 0 else (z1, z0)
            s = 1 if cote < 0 else -1                                                         # du fond vers la rue
            loot = [0]

            def mettre(x, dz, nom, face, chance=0.0):
                c = alea.choice(fouille[nom]) if nom in fouille and loot[0] < 24 and alea.random() < chance else None
                if d.meuble(x, y, fond + s * dz, nom, face, c, boite) and c:
                    loot[0] += 1

            def jeter(noms, essais):
                for nom in noms:
                    for _ in range(essais):
                        c = alea.choice(fouille[nom]) if nom in fouille and loot[0] < 24 else None
                        if d.meuble(alea.randint(x0, x1), y, alea.randint(z0, z1), nom, alea.choice(list(AVANT)), c, boite):
                            loot[0] += bool(c)
                            break
            genre = (n * 2 + (cote > 0)) % 4
            if genre == 0:                                                                    # bureaux
                for x in (x0, x0 + 1, x0 + 3, x0 + 4, x0 + 6, x0 + 8, x0 + 9):
                    mettre(x, 0, alea.choice(["classeur_metal", "classeur_ouvert"]), vers, 1.0)
                for x in (x0 + 1, x0 + 5):
                    for dz in (3, 5):
                        mettre(x if cote < 0 else x + 1, dz, alea.choice(["bureau_travail", "bureau_travail", "bureau_metal"]), vers, 1.0)
                        mettre(x + 3, dz, alea.choice(["chaise_bureau", "chaise_bureau_renversee"]), dos)
                jeter(("cartons_archives", "cartons_eventres", "papiers_au_sol", "papiers_au_sol", "bureau_renverse", "classeur_tombe", "cartons_archives", "cartons_eventres"), 8)
            elif genre == 1:                                                                  # archives
                for dz in (0, 2, 4):
                    for x in (x0, x0 + 2, x0 + 6, x0 + 8):
                        mettre(x if cote < 0 else x + 1, dz, alea.choice(["etagere_archives", "etagere_archives", "etagere_archives", "etagere_archives_vide", "etagere_archives_penchee"]), vers, 1.0)
                jeter(("etagere_archives_tombee", "cartons_archives", "cartons_eventres", "cartons_archives", "papiers_au_sol", "papiers_au_sol", "cartons_eventres"), 12)
            elif genre == 2:                                                                  # serveurs
                for dz, face in ((0, vers), (3, dos), (4, vers)):
                    for x in range(x0, x1 + 1):
                        if x - x0 in (4, 5):
                            continue
                        mettre(x, dz, alea.choice(["baie_serveurs", "baie_serveurs", "baie_serveurs_eteinte", "baie_serveurs_ouverte"]), face, 1.0)
                jeter(("baie_serveurs_tombee", "cables_au_sol", "cables_au_sol", "bureau_travail", "chaise_bureau", "cartons_eventres", "dalle_plafond_tombee"), 12)
            else:                                                                             # réserve en désordre
                noms = ["cartons_archives", "cartons_eventres", "etagere_archives", "etagere_archives_tombee", "etagere_archives_penchee", "classeur_tombe", "classeur_metal",
                        "bureau_metal", "bureau_renverse", "chaise_bureau_renversee", "papiers_au_sol", "baie_serveurs_tombee"]
                jeter([alea.choice(noms) for _ in range(60)], 1)
            for x in range(x0, x1 + 1):                                                       # plafond
                for z in range(z0, z1 + 1):
                    if (x + z) % 2 == 0:
                        i, j = x - x0, z - z0
                        nom = "neon_plafonnier" if i % 4 == 1 and j % 4 == 1 else "faux_plafond_casse" if alea.random() < 0.12 else "neon_decroche" if alea.random() < 0.03 else "faux_plafond"
                        d.meuble(x, y + H - 1, z, nom, "south", None, boite)


def etapes():
    E = []

    def console(*c):
        E.extend({"console": x} for x in c)

    def aller(x, y, z, lacet, tangage, attendre):
        console("execute in minecraft:overworld run tp @j %.2f %.2f %.2f %g %g" % (x, y, z, lacet, tangage))
        E.append({"attendre": attendre})
        E.append({"regard": [lacet, tangage]})
        console("cycle heure 12:00")

    def mesures(nom, modes):
        """Le même endroit, dans la même partie : ce que voient les joueurs, sans version légère, sans rien."""
        vus = {}
        for m in modes:
            E.append({"commande": "legers " + {"legers": "oui", "entiers": "non", "sans": "sans"}[m]})
            E.append({"attendre": 170})
            vus[m] = vus.get(m, 0) + 1
            E.append({"mesurer": "%s__%s_%d" % (nom, m, vus[m]), "secondes": 6})
            if vus[m] == 1:
                E.append({"capture": "m_%s_%s" % (nom, m)})

    def course(nom, x, y, z, lacet, ticks):
        """Courir : les pires images pendant les changements de version."""
        for m in ("legers", "sans", "legers", "sans"):
            E.append({"commande": "legers " + {"legers": "oui", "sans": "sans"}[m]})
            aller(x, y, z, lacet, 0, 170)
            k = sum(1 for e in E if str(e.get("mesurer", "")).startswith("%s__%s" % (nom, m))) + 1
            E.append({"maintenir": ["key.forward", "key.sprint"], "ticks": ticks})
            E.append({"mesurer": "%s__%s_%d" % (nom, m, k), "secondes": ticks // 20})
    E.append({"attendre": 60})
    E.append({"fermer": True})
    E.append({"attendre": 20})
    console("gamemode spectator @j")
    E.append({"cacher_hud": True})
    console("cycle pause", "cycle heure 12:00", "weather clear 100000", "gamerule doMobSpawning false", "gamerule randomTickSpeed 0")
    yeux, milieu, p6 = SOL + 1, X0 + N * (L + 1) / 2, X0 + 6 * (L + 1)
    (_, (bx, by, bz), _, (cx, cy, cz)), (_, (vx, vy, vz), _, (wx, wy, wz)) = LIEUX["bunker"], LIEUX["bellerive"]

    def bunker(x, y, z):
        return x - bx + cx, y - by + cy, z - bz + cz

    def ville(x, y, z):
        return x - vx + wx, y - vy + wy, z - vz + wz
    vues = [("rue_en_long", (milieu, yeux, Z0 + 0.5), -90, 0), ("rue_devant_fenetre", (p6 + 8.5, yeux, Z0 - 0.5), 180, 0), ("dans_les_bureaux", (X0 + 4 * (L + 1) + 9.5, yeux, Z0 - 6.5), 145, 12),
            ("dans_les_archives", (X0 + 4 * (L + 1) + 5.5, yeux, Z0 + 7), 0, 5), ("dans_les_serveurs", (X0 + 5 * (L + 1) + 5.5, yeux, Z0 - 6.5), 180, 5), ("bout_de_rue", (X0 - 14, yeux + 1, Z0 + 0.5), -90, 0),
            ("au_dessus", (X0 - 6, SOL + 14.4, Z0 + 0.5), -90, 28),
            ("bunker_archives", bunker(-369.5, 91, 205.5), -90, 6), ("bunker_couloir", bunker(-383, 91, 195.5), -90, 2),
            ("bellerive_rue", ville(-316.5, 71, 1374.5), 176, 0), ("bellerive_fenetre", ville(-319.5, 71, 1339.5), 90, 0), ("bellerive_dedans", ville(-326.8, 71, 1334.5), 25, 8),
            ("bellerive_dessus", ville(-312, 92, 1396), 172, 24)]
    for nom, (x, y, z), a, b in vues:
        aller(x, y, z, a, b, 200)
        E.append({"commande": "legers"})
        mesures(nom, ["legers", "sans", "entiers", "sans", "legers"])
    course("course_rue", X0 - 14, yeux, Z0 + 0.5, -90, 160)
    course("course_bellerive", *ville(-316.5, 71, 1400), 178, 160)
    E.append({"commande": "legers oui"})
    E.append({"attendre": 20})
    E.append({"fin": True})
    return E


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ile", type=Path, help="dossier des régions de l'île : reprendre les deux extraits")
    a = ap.parse_args()
    if a.ile:
        copier_ile(a.ile)
    fouille = {}                                                                              # meuble -> ses conteneurs
    for nom, (meuble, _) in json.loads(FOUILLE.read_text(encoding="utf-8"))["conteneurs"].items():
        fouille.setdefault(meuble, []).append(nom)
    d = Decor()
    pieces(d, fouille)
    with np.load(EXTRAITS) as o:
        for nom in LIEUX:
            d.extrait(nom, o)
    zip_ = ICI / "parcelles/meubles.zip"
    d.ecrire(zip_)
    s = {"_lisez_moi": ["« Zéro lag » des meubles et des conteneurs neufs (24/12) : une rue de %d pièces (%d meubles, %d conteneurs), la salle d'archives du Bunker des Bois et la rue centrale de Bellerive, mesurées avec les versions légères, sans, et vides, dans la même partie." % (2 * N, d.compte["meubles"], d.compte["conteneurs"]),
                        "Écrit par outils/capture/fluidite_meubles.py, jamais à la main. Tableau « même endroit, même partie » à la fin du journal de la tâche."],
         "options": {"monde": "plat", "carte_locale": "outils/capture/parcelles/meubles.zip", "vue": 10, "largeur": 1600}, "depart": 120, "etapes": etapes()}
    lignes = ",\n".join("  " + json.dumps(e, ensure_ascii=False) for e in s["etapes"])
    texte = json.dumps({k: v for k, v in s.items() if k != "etapes"}, ensure_ascii=False, indent=1).rstrip()[:-1].rstrip() + ',\n "etapes": [\n' + lignes + "\n ]\n}\n"
    json.loads(texte)
    (ICI / "scripts/ci_fluidite_meubles.json").write_text(texte, encoding="utf-8")
    print("%d pièces : %d meubles, %d conteneurs ; %d états de bloc ; %d étapes ; monde %d Ko" % (2 * N, d.compte["meubles"], d.compte["conteneurs"], len(np.unique(d.a)), len(s["etapes"]), zip_.stat().st_size // 1024))


if __name__ == "__main__":
    main()
