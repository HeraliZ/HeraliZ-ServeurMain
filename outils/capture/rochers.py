#!/usr/bin/env python3
"""Rochers, troncs moussus, roseaux et arbustes sous la neige dans le vrai jeu : écrit le petit monde d'essai parcelles/rochers.zip et le script qui s'en sert
(ci_rochers.json), joué par outils/jeu_essai.py (option « carte_locale »).

    python outils/capture/rochers.py                     écrit le monde et le script
    python outils/capture/rochers.py --lire journal.txt  compare ce qu'a fait le vrai joueur (journal de la capture, ou du jeu) à ce qui est attendu

Quatre choses à voir : un vrai joueur marche contre chaque rocher et chaque tronc, tourné des quatre côtés, et s'arrête où il faut ; il traverse les roseaux et
les arbustes ; ses balles s'arrêtent dans la roche (un villageois derrière ne perd pas de vie, un autre sans rocher en perd) ; les roseaux dans l'eau ne font
pas de trou à la surface. Les cases et les collisions sont lues dans FormesArbres.java : rien à changer ici quand une forme change."""
import argparse
import json
import re
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
DEPOT = ICI.parents[1]
sys.path[:0] = [str(ICI)]
from fluidite_meubles import B, Decor  # noqa: E402
JAVA = DEPOT / "modules/monde/src/commun/java/fr/heraliz/decors/bloc/FormesArbres.java"
SOL, SENS = -60, ("north", "east", "south", "west")                      # première case libre au-dessus du monde plat
ROCHERS = [e + "_%d" % n for e in ("rocher", "rocher_sable", "rocher_neige") for n in range(1, 10)]
TRONCS, PASSE = ["tronc_couche_%d" % n for n in (1, 2, 3)], ["roseau_1", "arbuste_neige_1"]
TIRS = [e + "_%d" % n for e in ("rocher", "rocher_sable", "rocher_neige") for n in (2, 5, 8)]      # un petit, un moyen, un grand de chaque
VIE, OEIL, PAS = 1000, 1.62, 60                                         # vie du villageois ; yeux du joueur ; durée d'une marche, en ticks
JUSTE = 0.12                                                            # écart permis entre le vrai joueur et le joueur simulé, en blocs


def formes():
    """{nom: [((x, y, z), boîte de collision [x0, z0, x1, z1, hauteur] en blocs ou None)]}, vers le nord."""
    o = {}
    for m in re.finditer(r'new Forme\("(\w+)", "\w+", Taille\.\w+, \d+, \d+, "[^"]*",\s*((?:"[^"]*"\s*\+?\s*)+)', JAVA.read_text(encoding="utf-8")):
        l = []
        for c in "".join(re.findall(r'"([^"]*)"', m[2])).split(";"):
            v = c.replace("!", "").replace("~", "").split(",")
            b = [float(q) / 16 for q in v[3:]]
            l.append((tuple(int(q) for q in v[:3]), b[:4] + [b[4] if len(b) > 4 else 1.0] if b else None))
        o[m[1]] = l
    return o


def tourner(c, b, q):
    """Case et boîte tournées de q quarts de tour (nord -> est), comme Arbre.java."""
    (x, y, z) = c
    for _ in range(q):
        x, z = -z, x
        if b:
            b = [1 - b[3], b[0], 1 - b[1], b[2], b[4]]
    return (x, y, z), b


def boites(l, q, x, z):
    """Boîtes de collision [x0, y0, z0, x1, y1, z1] dans le monde (y depuis le sol)."""
    o = []
    for c, b in l:
        c, b = tourner(c, b, q)
        if b:
            o.append((x + c[0] + b[0], c[1], z + c[2] + b[1], x + c[0] + b[2], c[1] + b[4], z + c[2] + b[3]))
    return o


def marche(B_, x, z, longueur):
    """Joueur (0,6 x 1,8, monte 0,6) qui avance vers le nord : (z, y) d'arrivée."""
    touche = lambda y, w: [b for b in B_ if b[0] < x + 0.3 and b[3] > x - 0.3 and b[2] < w + 0.3 and b[5] > w - 0.3 and b[1] < y + 1.8 - 1e-6 and b[4] > y + 1e-6]  # noqa: E731
    y, fin = 0.0, z - longueur
    while z > fin:
        w = z - 0.005
        t = touche(y, w)
        if t:
            haut = max(b[4] for b in t)
            if haut - y > 0.6 or touche(haut, w):
                break
            y = haut
        else:                                                            # redescend sur ce qui le porte
            y = max([b[4] for b in B_ if b[0] < x + 0.3 and b[3] > x - 0.3 and b[2] < w + 0.3 and b[5] > w - 0.3 and b[4] <= y + 1e-6] or [0.0])
        z = w
    return z, y


def arrete(B_, a, b):
    """Le segment a -> b rencontre-t-il la roche ?"""
    for q in B_:
        t0, t1 = 0.0, 1.0
        for i in range(3):
            d = b[i] - a[i]
            if abs(d) < 1e-9:
                if not q[i] < a[i] < q[i + 3]:
                    t0 = 2
                continue
            u, v = sorted(((q[i] - a[i]) / d, (q[i + 3] - a[i]) / d))
            t0, t1 = max(t0, u), min(t1, v)
        if t1 - t0 > 0.004:
            return True
    return False


def places(F):
    """{nom: (x, z, quarts)} : une rangée par matière, chacun tourné d'un quart de plus que le précédent."""
    o = {}
    for r, noms in enumerate((ROCHERS[:9], ROCHERS[9:18], ROCHERS[18:], TRONCS + PASSE + ["chene_1", "epicea_1"])):
        for i, n in enumerate(noms):
            o[n] = (50 + 18 * i, 60 + 40 * r, 1 if n in TRONCS else 0 if n in PASSE else i % 4)      # les troncs : on arrive par le côté
    return o


def essais(F, P):
    """[(nom, départ (x, z), arrivée prévue (z, y))] pour les marches ; [(nom, œil, cible, hauteur cachée)] pour les tirs."""
    m, t = [], []
    for n in ROCHERS + TRONCS + PASSE:
        x, z, q = P[n]
        l = boites(F[n], q, x, z)
        z0 = max([b[5] for b in l] or [z + 1]) + 3.0
        m.append((n, (x + 0.5, z0), marche(l, x + 0.5, z0, 0.2158 * (PAS - 4))))
    for n in TIRS:
        x, z, q = P[n]
        l = boites(F[n], q, x, z)
        oeil, zc = (x + 0.5, OEIL, max(b[5] for b in l) + 5.0), min(b[2] for b in l) - 1.0
        # jusqu'où la roche cache le villageois ; on vise au milieu de ce qu'elle cache : un pistolet tenu à la hanche disperse un peu
        h = max((k / 20 for k in range(4, 36) if all(arrete(l, oeil, (x + 0.5 + dx, k / 20 + 0.12, zc)) for dx in (-0.12, 0, 0.12))), default=None)
        assert h is not None, "%s ne cache rien" % n
        t.append((n, oeil, (x + 0.5, round(0.55 * h, 2), zc), h))
    return m, t


def tp(x, y, z, lacet=180, tangage=0):
    return {"console": "execute in minecraft:overworld run tp @j %.2f %.2f %.2f %g %g" % (x, y, z, lacet, tangage)}


def tir(nom, etiquette, oeil, cible, attendu):
    """Trois balles vers un point du villageois, puis sa vie dans le journal."""
    qui = "@e[tag=%s,limit=1]" % etiquette
    e = [{"console": "execute in minecraft:overworld run summon minecraft:villager %.2f %d %.2f {NoAI:1b,Silent:1b,Tags:[\"%s\"],Rotation:[0f,0f],"
                     "Attributes:[{Name:\"minecraft:generic.max_health\",Base:%d.0}],Health:%df}" % (cible[0], SOL, cible[2], etiquette, VIE, VIE)},
         tp(oeil[0], SOL, oeil[2]), {"attendre": 50}, {"viser": [cible[0], round(SOL + cible[1], 3), cible[2]]}, {"attendre": 8}, {"capture": "tir_%s" % nom}]
    for _ in range(3):
        e += [{"appui": "key.tacz.shoot.desc", "ticks": 2}, {"attendre": 9}, {"viser": [cible[0], round(SOL + cible[1], 3), cible[2]]}, {"attendre": 2}]
    return e + [{"attendre": 10}, {"console": "scoreboard players set @j vie -1"}, {"console": "execute store result score @j vie run data get entity %s Health" % qui},
                {"console": "tellraw @j [{\"text\": \"RESULTAT tir %s : \"}, {\"score\": {\"name\": \"@j\", \"objective\": \"vie\"}}, {\"text\": \" de vie ; attendu : %s\"}]" % (nom, attendu)},
                {"attendre": 6}, {"console": "kill %s" % qui}]


def scenario(F, P):
    m, t = essais(F, P)
    e = [{"attendre": 60}, {"fermer": True}, {"attendre": 10}, {"console": "difficulty peaceful"}, {"console": "gamerule doDaylightCycle false"}, {"console": "gamerule doMobSpawning false"},
         {"console": "gamerule randomTickSpeed 0"}, {"console": "cycle pause"}, {"console": "cycle heure 10:30"}, {"console": "weather clear 100000"}, {"console": "gamemode spectator @j"},
         {"cacher_hud": True}, {"fov": 70}, tp(130, SOL + 2, 130), {"attendre": 260}]
    for n, nom in (("rangee_1_rochers", ROCHERS[4]), ("rangee_2_gres", ROCHERS[13]), ("rangee_3_neige", ROCHERS[22])):         # les neuf formes d'une matière
        x, z, _ = P[nom]
        e += [tp(x + 0.5, SOL + 9, z + 34, 180, 14), {"attendre": 60}, {"capture": n}]
    x, z, _ = P["rocher_8"]
    for d in (14, 30, 50, 90):                                          # versions de loin : 32 et 72 blocs ; vu du nord, sans les autres rangées
        e += [{"fov": 30}, tp(x + 0.5, SOL + 1, z - d, 0), {"attendre": 70}, {"viser": [x + 0.5, SOL + 1.6, z]}, {"attendre": 20}, {"capture": "loin_%02d" % d}]
    x, z = MARE                                                         # la mare : roseaux de berge et roseaux dans l'eau
    e += [{"fov": 70}, tp(x + 6.5, SOL, z + 14.5, 180, 8), {"attendre": 80}, {"capture": "roseaux_berge"}, tp(x + 6.5, SOL + 3, z + 11.5, 180, 38), {"attendre": 40}, {"capture": "roseaux_surface"},
          tp(x + 6.5, SOL - 2.3, z + 8.5, 180, -6), {"attendre": 40}, {"capture": "roseaux_sous_l_eau"}]
    e += [{"console": "gamemode survival @j"}, {"console": "clear @j"}, {"console": "effect give @j minecraft:resistance infinite 4 true"},
          {"console": "effect give @j minecraft:saturation infinite 4 true"}]
    for n, (x, z0), _ in m:                                             # marcher droit dedans
        e += [tp(x, SOL, z0), {"attendre": 30}, {"regard": [180, 6]}, {"attendre": 2}, {"maintenir": ["key.forward"], "ticks": PAS}, {"attendre": PAS + 12}, {"position": "marche " + n}]
        if n.endswith(("_1", "_5", "_8")):
            e.append({"capture": "marche_" + n})
    for n in ("rocher_2", "rocher_5"):                                  # accroupi juste derrière : ce que voit celui qui se cache
        x, z, q = P[n]
        e += [tp(x + 0.5, SOL, max(b[5] for b in boites(F[n], q, x, z)) + 0.7), {"attendre": 20}, {"maintenir": ["key.sneak"], "ticks": 40}, {"attendre": 15}, {"position": "accroupi " + n},
              {"capture": "accroupi_derriere_" + n}, {"attendre": 40}]
    e += [{"cacher_hud": False}, {"console": "scoreboard objectives add vie dummy"},
          {"console": "item replace entity @j weapon.mainhand with tacz:modern_kinetic_gun{GunId:\"tacz:glock_17\",GunCurrentAmmoCount:17,GunFireMode:\"SEMI\",HasBulletInBarrel:1b}"},
          {"case": 0}, {"attendre": 40}, {"tir_cible": "personne", "nom": "fenetre active, aucune cible"}]
    n, oeil, cible, _ = t[0]
    charger = {"console": e[-4]["console"]}
    e += tir("temoin_sans_rocher", "temoin", (24.5, OEIL, oeil[2]), (24.5, 0.9, cible[2]), "moins de %d" % VIE)
    for k, (n, oeil, cible, _) in enumerate(t):
        e += [charger, {"attendre": 25}] + tir(n, "cible%d" % k, oeil, cible, "%d" % VIE)
    return e + [{"fin": True}]


MARE = (300, 90)


def lire(journal, F, P):
    t = Path(journal).read_text(encoding="utf-8", errors="replace")
    rates = 0
    for n, (x, z0), (z, y) in essais(F, P)[0]:
        q = re.search(r"position marche %s : (\S+) (\S+) (\S+)" % n, t)
        if not q:
            print("ABSENT marche", n)
            rates += 1
            continue
        a = (float(q[1]) - x, float(q[2]) - SOL, float(q[3]))
        ok = abs(a[2] - z) <= JUSTE and abs(a[1] - y) <= JUSTE and abs(a[0]) <= JUSTE
        rates += not ok
        print("%s marche %-16s arrêté en z %.2f, hauteur %.2f ; prévu %.2f, %.2f" % ("ok  " if ok else "RATÉ", n, a[2], a[1], z, y))
    for n in ["temoin_sans_rocher"] + TIRS:
        q = re.search(r"RESULTAT tir %s : (-?\d+) de vie" % n, t)
        v = int(q[1]) if q else -1
        ok = 0 <= v < VIE if n.startswith("temoin") else v == VIE
        rates += not ok
        print("%s tir    %-16s vie %s" % ("ok  " if ok else "RATÉ", n, v if q else "absente"))
    print("%d essai(s) raté(s)" % rates)
    return rates


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--lire", help="journal de la partie : contrôle des arrêts et des tirs")
    a = ap.parse_args()
    F = formes()
    P = places(F)
    if a.lire:
        sys.exit(1 if lire(a.lire, F, P) else 0)
    d = Decor()

    def poser(nom, x, y, z, q):
        B.DEFS.setdefault("heraliz_decors:arbre_" + nom, {"p": {"facing": list(SENS), "case": [str(i) for i in range(len(F[nom]))]}, "lum": 0, "plein": False, "opaque": False, "dur": True, "be": False})
        for k, (c, _) in enumerate(F[nom]):
            c, _ = tourner(c, None, q)
            d.bloc(x + c[0], y + c[1], z + c[2], "heraliz_decors:arbre_%s[facing=%s,case=%d]" % (nom, SENS[q], k))
    for z, sol in ((100, "sand"), (140, "snow_block")):                  # chaque matière sur son sol
        d.remplir((36, SOL - 1, z - 16), (210, SOL - 1, z + 16), sol)
    for nom, (x, z, q) in P.items():
        poser(nom, x, SOL, z, q)
    x, z = MARE
    d.remplir((x, SOL - 2, z), (x + 13, SOL - 2, z + 9), "gravel")       # un bloc d'eau sur du gravier
    d.remplir((x, SOL - 1, z), (x + 13, SOL - 1, z + 9), "water[level=0]")
    for i, (dx, dz) in enumerate(((1, 1), (3, 2), (5, 1), (8, 2), (10, 1), (12, 3), (2, 5), (11, 6), (6, 4))):
        poser("roseau_%d" % (4 + i % 2), x + dx, SOL - 1, z + dz, i % 4)
    for i, (dx, dz) in enumerate(((0, -1), (3, -1), (7, -1), (11, -1), (-1, 3), (14, 5), (1, 10), (12, 10))):
        poser("roseau_%d" % (1 + i % 3), x + dx, SOL, z + dz, i % 4)
    zip_ = ICI / "parcelles/rochers.zip"
    d.ecrire(zip_)
    s = {"_lisez_moi": ["Rochers, troncs moussus, roseaux et arbustes sous la neige (24/12) : on marche contre chacun, on tire dessus, on regarde les roseaux dans l'eau. "
                        "Écrit par outils/capture/rochers.py, jamais à la main.", "Après la partie : python outils/capture/rochers.py --lire <journal du jeu ou de la capture>"],
         "options": {"monde": "plat", "carte_locale": "outils/capture/parcelles/rochers.zip", "vue": 10, "largeur": 1280}, "depart": 120, "etapes": scenario(F, P)}
    f = ICI / "scripts/ci_rochers.json"
    f.write_text(json.dumps(s, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    ticks = sum(q.get("attendre", 0) + (q.get("ticks", 0) if "appui" in q else 0) for q in s["etapes"])
    print("%d formes, %d étapes, %d photos, %d s environ ; %s (%d Ko)" % (len(P), len(s["etapes"]), sum("capture" in q for q in s["etapes"]), ticks / 20, zip_.name, zip_.stat().st_size // 1024))
    m, t = essais(F, P)
    print("arrêts prévus :", ", ".join("%s à %.2f bloc(s) du départ%s" % (n, z0 - z, " (hauteur %.2f)" % y if y else "") for n, (_, z0), (z, y) in m))
    print("cache, à un bloc derrière, un corps jusqu'à :", ", ".join("%s %.2f" % (n, h) for n, _, _, h in t))


if __name__ == "__main__":
    main()
