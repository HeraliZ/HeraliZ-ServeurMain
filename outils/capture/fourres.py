#!/usr/bin/env python3
"""Fourrés du sous-bois (26/12) dans le vrai jeu : ce qu'ils coûtent et ce qu'ils cachent. Écrit le petit monde parcelles/foret_fourres.zip et trois scripts, joués par outils/jeu_essai.py :

    python outils/capture/fourres.py

ci_foret_fourres.json : la forêt de ci_foret.json (640 arbres, en blocs puis modelés), et la même, modelée, avec des bosquets de fourrés ; mêmes points de vue, même partie. À la fin, les
dix-sept formes en rangées.
ci_fourres_balles.json : un vrai joueur traverse un fourré et tire à travers sur la cible du banc (à relire dans le journal : « tir … », « marche … »).
ci_fourres.json : la nouvelle île (option carte-ile) ; quatre forêts photographiées telles quelles, puis avec des bosquets posés par commandes, au même endroit, le temps de la partie.

Les cases viennent de FormesArbres.java : rien à changer ici quand un dessin change."""
import json
import math
import random
import sys
import zipfile
import tempfile
from pathlib import Path

import numpy as np

ICI = Path(__file__).resolve().parent
DEPOT = ICI.parents[1]
sys.path[:0] = [str(ICI), str(DEPOT / "maquettes/visuel_23dec/outils")]
import rochers as R  # noqa: E402
from fluidite_meubles import B, Decor  # noqa: E402
SOL, SENS = R.SOL, R.SENS
FORET = ["noisetier_1", "noisetier_2", "houx_1", "houx_2", "ronce_1", "ronce_2", "jeune_sapin_1", "jeune_sapin_2", "fougere_1", "fougere_2"]
TOUS = FORET + ["haie_1", "haie_2", "jeune_sapin_neige_1", "jeune_sapin_neige_2", "fourre_neige_1", "fourre_sec_1", "fourre_sec_2"]
ESSAIS = (("noisetier_1", 215), ("haie_1", 240), ("fougere_1", 265))      # ceux que l'on traverse et que l'on crible
PAS, DECALE = 13.0, 300                                                  # un bosquet tous les treize blocs environ, en quinconce : 150 fourrés par hectare ; copie de la forêt, plus au sud


def ident(e):
    if e not in B._IDS:
        B._IDS[e] = len(B.NOMS)
        B.NOMS.append(e)
    return B._IDS[e]


def cases(F, nom, q):
    """[((dx, dy, dz), état)] d'une forme tournée de q quarts."""
    return [(R.tourner(c, None, q)[0], "heraliz_decors:arbre_%s[case=%d,facing=%s]" % (nom, k, SENS[q])) for k, (c, _) in enumerate(F[nom])]


def bosquets(alea, noms, x0, z0, x1, z1):
    """[(nom, x, z, quarts)] : trois ou quatre fourrés serrés par bosquet, bosquets en quinconce."""
    o, j = [], 0
    z = z0 + PAS / 2
    while z < z1:
        x = x0 + PAS * (0.5 + 0.5 * (j % 2))
        while x < x1:
            cx, cz, a = x + alea.uniform(-3, 3), z + alea.uniform(-3, 3), alea.uniform(0, 6.28)
            l = alea.sample(noms, 2)
            for i in range(alea.choice((2, 3, 3))):                      # une ligne un peu courbe : elle coupe la vue sur cinq à sept blocs
                o.append((l[i % 2], int(cx + math.cos(a) * 2.3 * (i - 1)), int(cz + math.sin(a) * 2.3 * (i - 1) + alea.uniform(-0.6, 0.6)), alea.randrange(4)))
            x += PAS
        z += PAS * 0.87
        j += 1
    return o


def monde(F):
    from rendu import anvil
    d, table = Decor(), {"minecraft:air": 0}
    a = np.zeros((384, 512, 512), np.uint16)
    with tempfile.TemporaryDirectory() as tmp:
        with zipfile.ZipFile(ICI / "parcelles/foret.zip") as z:
            z.extract("essai/region/r.0.0.mca", tmp)
        for px, pz, brut in anvil.troncons(Path(tmp) / "essai/region/r.0.0.mca"):
            for s in anvil.troncon(brut, (b"sections",))["sections"]:
                if "block_states" in s:
                    y = s["Y"] * 16 + 64
                    a[y:y + 16, pz * 16:pz * 16 + 16, px * 16:px * 16 + 16] = anvil.blocs_section(s, table).reshape(16, 16, 16)
    noms = sorted(table, key=table.get)
    d.a[:] = np.array([ident(e) for e in noms], np.uint16)[a]
    y = SOL + 64
    arbre = np.array(["heraliz_decors:arbre_" in e for e in B.NOMS])
    m = arbre[d.a[y:y + 40, 0:200, 312:512]]                              # la forêt modelée, recopiée plus au sud
    q = d.a[y:y + 40, DECALE:DECALE + 200, 312:512]
    q[m] = d.a[y:y + 40, 0:200, 312:512][m]
    libre = B._IDS["minecraft:air"]
    n = faces = 0
    for nom, x, z, k in bosquets(random.Random(26), FORET, 326, DECALE + 8, 508, DECALE + 188):
        l = [(x + c[0], c[1], z + c[2], e) for c, e in cases(F, nom, k)]
        if all(0 <= u < 512 and 0 <= w < 512 and d.a[y + v, w, u] == libre for u, v, w, _ in l):
            for u, v, w, e in l:
                d.a[y + v, w, u] = ident(e)
            n += 1
    for i, nom in enumerate(TOUS):                                       # les dix-sept formes, en trois rangées, loin de tout
        x, z = rangee(i)
        for c, e in cases(F, nom, i % 4):
            d.a[y + c[1], z + c[2], x + c[0]] = ident(e)
    for nom, (x, z) in ((n, (x, 330)) for n, x in ESSAIS):      # à traverser et à cribler
        for c, e in cases(F, nom, 0):
            d.a[y + c[1], z + c[2], x + c[0]] = ident(e)
    d.ecrire(ICI / "parcelles/foret_fourres.zip")
    print("%d fourrés dans la forêt" % n)


def rangee(i):
    return 228 + 7 * (i % 6), 440 + 9 * (i // 6)                       # loin des forêts et du champ vide que l'on mesure


def script_cout():
    s = json.loads((ICI / "scripts/ci_foret.json").read_text(encoding="utf-8"))
    e, o, bloc = s["etapes"], [], []
    for p in e:                                                          # après chaque série « modeles », la même dans la copie aux fourrés
        t = json.dumps(p)
        if bloc and "tp @j" in t and "tp @j 416.5" not in t:
            o += bloc
            bloc = []
        o.append(p)
        if "tp @j 416.5" in t or bloc:
            q = json.loads(t.replace("modeles_", "fourres_"))
            if "tp @j 416.5" in t:
                m = q["console"].split(" ")
                m[m.index("416.5") + 2] = "%g" % (float(m[m.index("416.5") + 2]) + DECALE)
                q["console"] = " ".join(m)
            bloc.append(q)
    o += bloc
    tp = R.tp
    o += [{"fov": 70}, {"console": "cycle heure 12:00"}]
    for r in range(3):                                                   # les formes, rangée par rangée, de près puis de loin
        x, z = rangee(r * 6)
        o += [tp(x + 17.5, SOL, z - 8.5, 0, 4), {"attendre": 100 if r == 0 else 30}, {"regard": [0, 4]}, {"attendre": 12}, {"capture": "formes_%d" % (r + 1)}]
    o += [tp(245, SOL + 3, 400, 0, 5), {"attendre": 40}, {"regard": [0, 5]}, {"attendre": 12}, {"capture": "formes_45_blocs"}, tp(245, SOL + 3, 362, 0, 3), {"attendre": 60}, {"regard": [0, 3]}, {"attendre": 12}, {"capture": "formes_85_blocs"}]
    s["etapes"] = o
    s["_lisez_moi"] = ["Forêt en blocs, forêt modelée, et la même avec des bosquets de fourrés (150 par hectare) : durée des images dans la même partie ; puis les dix-sept formes. "
                       "Écrit par outils/capture/fourres.py."]
    s["options"]["carte_locale"] = "outils/capture/parcelles/foret_fourres.zip"
    (ICI / "scripts/ci_foret_fourres.json").write_text(json.dumps(s, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("ci_foret_fourres.json : %d étapes" % len(o))


def script_balles():
    tp = R.tp
    o = [{"attendre": 60}, {"fermer": True}, {"attendre": 10}, {"console": "difficulty peaceful"}, {"console": "gamerule doMobSpawning false"}, {"console": "cycle pause"}, {"console": "cycle heure 10:30"}, {"console": "weather clear 100000"},
         {"console": "gamemode spectator @j"}, {"cacher_hud": True}, {"fov": 70}, tp(240, SOL + 2, 345), {"attendre": 260}]
    o += [{"console": "gamemode survival @j"}, {"console": "clear @j"}, {"console": "effect give @j minecraft:resistance infinite 4 true"}, {"console": "effect give @j minecraft:saturation infinite 4 true"}]
    for n, x in ESSAIS:      # on passe à travers : il doit arriver huit blocs plus loin
        o += [tp(x + 0.5, SOL, 334.5), {"attendre": 40}, {"regard": [180, 6]}, {"attendre": 2}, {"maintenir": ["key.forward"], "ticks": 45}, {"attendre": 57}, {"position": "marche " + n}]
        o += [tp(x + 0.5, SOL, 331.5, 180, 0), {"attendre": 20}, {"regard": [180, 0]}, {"attendre": 6}, {"capture": "dedans_" + n}]
    o += [{"cacher_hud": False}, {"console": "scoreboard objectives add balles dummy"}, {"console": "execute as @e[type=!minecraft:player] at @s run kill @s"}, {"case": 0}, {"reseau": [0, 0]}, {"attendre": 30},
          {"console": "bots cible ping @j 0"}, {"attendre": 10}]
    for k, (n, x) in enumerate((("temoin", 290), *ESSAIS)):
        t = R.tir(n, (x + 0.5, R.OEIL, 336.0), (x + 0.5, 1.1, 326.5))
        o += t if k else t[:3] + [{"attendre": 140}] + t[4:]
    s = {"_lisez_moi": ["Un vrai joueur traverse trois fourrés, regarde dehors depuis le milieu, puis tire à travers sur la cible du banc (témoin : rien devant). Écrit par outils/capture/fourres.py."],
         "options": {"monde": "plat", "banc": True, "reseau": True, "carte_locale": "outils/capture/parcelles/foret_fourres.zip", "vue": 10, "largeur": 1280}, "depart": 200, "etapes": o}
    (ICI / "scripts/ci_fourres_balles.json").write_text(json.dumps(s, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("ci_fourres_balles.json : %d étapes" % len(o))


NEIGE = ["jeune_sapin_neige_1", "jeune_sapin_neige_2", "fourre_neige_1"]
LIEUX = (("sapins", -1633.7, -210.8, 168, -3, 90, ["jeune_sapin_1", "jeune_sapin_2", "houx_1", "ronce_1", "fougere_1"]), ("chenes", -595.3, 1188.8, 127, -4, 85, ["noisetier_1", "noisetier_2", "houx_1", "ronce_1", "fougere_1"]),
         ("neige", 520.1, -1297.1, 65, -3, 110, NEIGE), ("bouleaux", 1635.2, 577.8, 154, -4, 80, ["noisetier_1", "noisetier_2", "ronce_1", "fougere_1", "ronce_2"]))


def script_photos(F, arbres):
    """arbres : [(x, z)] des troncs de l'île, pour ne pas planter un fourré dans un arbre."""
    e = [{"attendre": 60}, {"fermer": True}, {"attendre": 20}, {"console": "gamemode spectator @j"}, {"cacher_hud": True}, {"console": "cycle pause"}, {"console": "cycle heure 12:00"}, {"console": "weather clear 100000"}]
    total = 0
    for nom, x, z, la, ta, y, noms in LIEUX:
        alea = random.Random(len(nom))
        vue = [{"console": "execute in minecraft:overworld positioned %.1f 0 %.1f positioned over motion_blocking_no_leaves run tp @j ~ ~0.08 ~ %g %g" % (x, z, la, ta)}, {"attendre": 24}, {"regard": [la, ta]}, {"attendre": 14}]
        e += [{"console": "execute in minecraft:overworld run tp @j %.1f %g %.1f %g %g" % (x, y, z, la, ta)}, {"attendre": 160}] + vue + [{"capture": "avant_" + nom}]
        a = math.radians(la)
        av, dr = (-math.sin(a), math.cos(a)), (-math.cos(a), -math.sin(a))
        poses = []
        for f, xx, zz, q in bosquets(alea, noms, int(x) - 70, int(z) - 70, int(x) + 70, int(z) + 70):
            u, v = xx + 0.5 - x, zz + 0.5 - z
            d, c = u * av[0] + v * av[1], u * dr[0] + v * dr[1]
            if 7 < d < 62 and abs(c) < 4 + d * 0.85 and all(math.hypot(xx + 0.5 - p, zz + 0.5 - r) > 2.2 for p, r in arbres[nom]):
                poses.append((f, xx, zz, q))
        for f, xx, zz, q in poses:
            for c, s in cases(F, f, q):
                e.append({"console": "execute in minecraft:overworld positioned %d.5 0 %d.5 positioned over motion_blocking_no_leaves run setblock ~%d ~%d ~%d %s" % (xx, zz, *c, s)})
        total += len(poses)
        e += [{"attendre": 80}] + vue + [{"capture": "apres_" + nom}]
    s = {"_lisez_moi": ["Quatre forêts de la nouvelle île, telles quelles puis avec des bosquets de fourrés posés par commandes, le temps de la partie. Écrit par outils/capture/fourres.py."],
         "options": {"vue": 8, "largeur": 1600, "carte": "carte-ile"}, "depart": 120, "etapes": e}
    (ICI / "scripts/ci_fourres.json").write_text(json.dumps(s, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("ci_fourres.json : %d fourrés posés, %d étapes" % (total, len(e)))


if __name__ == "__main__":
    F = R.formes()
    monde(F)
    script_cout()
    script_balles()
    f = ICI / "donnees/troncs_fourres.json"                              # troncs de l'île autour des quatre points de vue
    script_photos(F, json.loads(f.read_text(encoding="utf-8")))
