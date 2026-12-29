"""Couleurs des bâtiments repris de l'ancienne carte : la table `couleurs.json` appliquée à la reprise (règles et goûts : en tête de ce fichier de données).

  python anciennes/couleurs.py verifier      chaque remplaçant existe et a la même forme (mêmes propriétés) que le bloc d'origine
  python anciennes/couleurs.py compter       blocs remplacés par règle et par milieu, dans tout le catalogue
  python anciennes/couleurs.py rapiecages    contrôle chiffré : petits amas d'une autre matière pris dans un mur ou un sol, avant et après la règle « une seule matière par mur »
  python anciennes/couleurs.py restes        contrôle chiffré : blocs orange, bleu vif, vert vif (et rouge vif) encore visibles dehors après la table (toit et façades)

Un bloc n'est jamais remplacé que par un bloc qui existe déjà et qui a la même forme : seul le nom change, les propriétés (sens, moitié, angle) restent.
"""
import json
import sys
import zlib
from collections import Counter
from pathlib import Path

ICI = Path(__file__).resolve().parent
sys.path[:0] = [str(ICI.parent), str(ICI)]
import blocs as B  # noqa: E402

FICHIER = ICI / "couleurs.json"
FORMES = ("escalier", "dalle", "mur")
_T = {}


def formes(nom):
    """{"": bloc plein, "escalier": …, "dalle": …, "mur": …} : les formes qui existent pour une matière."""
    o = {"": nom}
    ns, _, c = nom.partition(":")
    for f, (fr, en) in zip(FORMES, (("_escalier", "_stairs"), ("_dalle", "_slab"), ("_mur", "_wall"))):
        for r in (c, c[:-1] if c.endswith("s") else c, c[:-7] if c.endswith("_planks") else c):
            for s in (fr, en):
                if "%s:%s%s" % (ns, r, s) in B.DEFS:
                    o.setdefault(f, "%s:%s%s" % (ns, r, s))
    return o


def regles():
    return json.loads(FICHIER.read_text())["regles"]


def table(milieu, k=0, toit=False):
    """{bloc d'origine: remplaçant} pour un milieu ; `k` : numéro du bâtiment plus sa variante, qui choisit parmi les choix de chaque règle.
    toit : les règles qui ne valent que pour le dessus du toit (« ou » : « toit ») ; sinon toutes les autres."""
    if (milieu, k % 60, toit) in _T:
        return _T[(milieu, k % 60, toit)]
    t = {}
    for i, r in enumerate(regles()):
        if (r.get("ou") == "toit") != toit:
            continue
        choix = r["vers"].get(milieu) or r["vers"].get("defaut")
        if not choix:                                                 # règle d'un seul milieu (le désert fond les murs gris dans le sable) : rien ailleurs
            continue
        c = choix[(k + i) % len(choix)]                               # deux règles voisines ne tombent pas sur la même matière quand elles ont les mêmes choix
        for a, b in zip(r["de"], c):
            if r.get("formes"):
                fa, fb = formes(a), formes(b)
                for f, n in fa.items():
                    if f in fb and f not in r.get("sauf", ()):
                        t[n] = fb[f]
            else:
                t[a] = b
    _T[(milieu, k % 60, toit)] = t
    return t


def numero(ident, graine=0):
    return zlib.crc32(ident.encode()) % 60 + graine


def appliquer(palette, milieu, k=0, toit=False):
    """La palette d'un bâtiment (états complets) avec ses nouvelles couleurs ; les propriétés de chaque état restent."""
    t = table(milieu, k, toit)
    out = []
    for e in palette:
        n, s, p = e.partition("[")
        out.append(t[n] + s + p if n in t else e)
    return out


def verifier():
    """Liste des fautes de la table (vide : tout va bien)."""
    fautes = []
    for r in regles():
        for m, choix in r["vers"].items():
            for c in choix:
                if len(c) != len(r["de"]):
                    fautes.append("%s (%s) : %d remplaçants pour %d blocs" % (r["nom"], m, len(c), len(r["de"])))
                    continue
                for a, b in zip(r["de"], c):
                    for n in (a, b):
                        if n not in B.DEFS:
                            fautes.append("%s (%s) : %s n'existe pas" % (r["nom"], m, n))
                    if a not in B.DEFS or b not in B.DEFS:
                        continue
                    fa, fb = formes(a), formes(b)
                    for f in (fa if r.get("formes") else [""]):
                        if f in r.get("sauf", ()):                     # forme laissée à une règle d'avant (le muret de brique reste un muret)
                            continue
                        if f not in fb:
                            fautes.append("%s (%s) : %s n'a pas de forme « %s » comme %s" % (r["nom"], m, b, f, fa[f]))
                        elif sorted(B.DEFS[fa[f]]["p"]) != sorted(B.DEFS[fb[f]]["p"]):
                            fautes.append("%s (%s) : %s et %s n'ont pas la même forme" % (r["nom"], m, fa[f], fb[f]))
    return fautes


def compter():
    import catalogue as C
    F = C.fiches()
    tot, par = Counter(), Counter()
    touches = Counter()
    for ident, f in F.items():
        a, pal = C.blocs(ident)
        import numpy as np
        n = np.bincount(a.ravel(), minlength=len(pal))
        t = {**table(f["milieu"], numero(ident)), **table(f["milieu"], numero(ident), True)}      # (les règles du toit comptées sur tout le bâtiment : un majorant)
        change = False
        for e, q in zip(pal, n.tolist()):
            b = e.partition("[")[0]
            if b in t:
                change = True
                for r in regles():
                    if any(b in formes(x).values() for x in r["de"]):
                        tot[r["nom"]] += q
                        par[(r["nom"], f["milieu"])] += q
        touches[(f["milieu"], change)] += 1
    for r, q in tot.most_common():
        print("%-36s %7d blocs  (%s)" % (r, q, ", ".join("%s %d" % (m, par[(r, m)]) for m in sorted({m for _, m in par}) if par[(r, m)])))
    for m in sorted({m for m, _ in touches}):
        print("%-11s %4d bâtiments recolorés sur %4d" % (m, touches[(m, True)], touches[(m, True)] + touches[(m, False)]))


# ------------------------------------------------------------------------------------------------ contrôle chiffré : ce qui reste de vif
import re  # noqa: E402

# permis, donc pas comptés : le bois, la terre et les plantes, et ce que le propriétaire laisse (bâches, auvents, conteneurs maritimes) ; le butin et les portes
PERMIS = re.compile(r"planks|_log|_wood|_door|fence|trapdoor|_sign|ladder|barrel|bois_|rondin|echelle|poutre|palissade|bookshelf|chest|composter|lectern|scaffolding|"
                    r"dirt|farmland|_path|sand|sable|moss|vine|grass|fern|leaves|palmier|fronde|bouquet|tulip|poppy|dandelion|orchid|azalea|bush|mousse|lierre|gravel|clay|podzol|"
                    r"hay_block|pumpkin|melon|cactus|bamboo|ice|snow|pise|brique_crue|soul_|sugar_cane|sapling|wheat|carrots|potatoes|beetroots|flower|allium|bluet|daisy|cornflower|"
                    r"bache|auvent|toile_|tapis|coussin|conteneur_|lantern|lanterne|guirlande|jarre|projecteur|chaise|barricade|balustrade|cheval_|barre_carrousel|tag_|pompe_|store_|tente|parasol|banne|pylone_|nacelle|wagonnet|(oak|spruce|birch|jungle|acacia|mangrove|cherry)_|arbre_|heraliz_loot:|heralizcasino:|porte_|couche_|jonchee|tache_|flaque|marquage")
# blocs dont la couleur moyenne cache l'allure dans le pack du jeu (regardés sur un nuancier le 29/12)
PIEGES = {"minecraft:light_blue_terracotta": "orange", "minecraft:gray_terracotta": "orange", "minecraft:blue_terracotta": "bleu", "minecraft:purple_terracotta": "rouge",
          "minecraft:weathered_cut_copper": "vert"}
_TEINTE = {}


def teintes(nom):
    """[(part, teinte en degrés, saturation, clarté)] des images que le jeu met sur ce bloc, toutes faces et toutes variantes comptées (le béton gris du pack a le dessus
    gris et les côtés en brique : la couleur du dessus seule ne dit rien d'un mur)."""
    if nom not in _TEINTE:
        import colorsys
        import numpy as np
        sys.path.insert(0, str(ICI.parent / "villes"))
        import apercu as AP
        out = []
        try:
            c = Counter()
            for l in AP._variantes(AP.pile(), B.etat(nom)):
                for _, v in l:
                    for q in AP._cuire(AP.pile(), v["model"], v.get("x", 0), v.get("y", 0), brut=True):
                        c[q.tex] += q.aire * (v.get("weight") or 1)
                break
            tot = sum(c.values()) or 1
            for tex, w in c.items():
                x = AP.pile().texture(tex)
                if x is None or w / tot < .12:
                    continue
                t = np.asarray(x[0])
                t = t[:t.shape[1]]
                m = t[..., 3] > 128 if t.shape[2] == 4 else np.ones(t.shape[:2], bool)
                if m.mean() >= .3:
                    h, s_, v_ = colorsys.rgb_to_hsv(*(t[..., :3][m].mean(0) / 255))
                    out.append((w / tot, h * 360, s_, v_))
        except Exception:  # noqa: BLE001
            pass
        _TEINTE[nom] = out
    return _TEINTE[nom]


def famille(nom):
    """« orange », « bleu », « vert », « rouge » pour un bloc dont une des images est de couleur vive, sinon None."""
    if PERMIS.search(nom):
        return None
    if nom in PIEGES:
        return PIEGES[nom]
    for _, h, s, v in teintes(nom):
        if 5 <= h <= 38 and ((s >= .36 and v >= .5) or (s >= .44 and v >= .45)):
            return "orange"
        if 185 <= h <= 265 and s >= .35 and v >= .4:
            return "bleu"
        if 75 <= h <= 165 and s >= .4 and v >= .35:
            return "vert"
        if (h >= 340 or h < 5) and s >= .45 and v >= .4:
            return "rouge"
    return None


def dehors(a):
    """Cases vues de dehors d'un volume a[y, z, x] : le premier bloc touché en venant du ciel et des quatre côtés."""
    import numpy as np
    plein = a > 1
    vu = np.zeros(a.shape, bool)
    for axe, sens in ((0, -1), (1, 1), (1, -1), (2, 1), (2, -1)):
        p = plein if sens == 1 else np.flip(plein, axe)
        k = p.argmax(axe)
        ok = p.any(axe)
        idx = list(np.nonzero(ok))
        pos = k[ok] if sens == 1 else a.shape[axe] - 1 - k[ok]
        idx.insert(axe, pos)
        vu[tuple(idx)] = True
    return vu


def restes(milieu=None, detail=False):
    """Blocs de couleur vive encore visibles dehors dans chaque modèle du catalogue, après la table. Rend {famille: {bloc: nombre}} et {bloc: [modèles]}."""
    import numpy as np
    import catalogue as C
    import reprise
    tot, ou = {}, {}
    for ident, f in C.fiches().items():
        v = reprise.volume(ident, milieu=milieu)
        a = v.a[v.cave:]
        ids, n = np.unique(a[dehors(a)], return_counts=True)
        for i, q in zip(ids.tolist(), n.tolist()):
            nom = B.NOMS[i].partition("[")[0]
            for fo in ("_escalier", "_dalle", "_mur", "_stairs", "_slab", "_wall"):
                if nom.endswith(fo) and nom[:-len(fo)] in B.DEFS:
                    nom = nom[:-len(fo)]
            fa = famille(nom)
            if fa:
                tot.setdefault(fa, Counter())[nom] += q
                ou.setdefault(nom, []).append((q, ident))
    return tot, ou


# ------------------------------------------------------------------------------------------------ une seule matière par mur (revue du 29/12)
# Les anciens murs étaient « salis » de carrés d'une autre matière ; dans le vrai jeu, cela fait un damier (refusé). Règle : un petit amas d'une matière minoritaire,
# pris dans un mur ou un sol d'une autre matière, prend la matière qui l'entoure. Restent : une nuance usée de la même matière (fissurée, moussue, « _use »), les lignes
# (linteau, appui, bandeau, pilier), ce qui dépasse du mur (plus de la moitié de ses faces à l'air), le bois de charpente, les vitres, les objets.
PAS_MUR = re.compile(r"toile_|bache|auvent|tapis|store_|glass|lamp|light|glowstone|lantern|shelf|crafting|furnace|smoker|chest|barrel|_ore$|heraliz_loot|_bed$|tnt|hay_block|pumpkin|melon|command|spawner|note_block|jukebox|"
                     r"piston|dispenser|dropper|observer|sponge|ice$|snow|leaves|_log$|_wood$|_stem$|hyphae|grass_block|farmland|podzol|mycelium|moss|bedrock|water|lava|poutre|rondin|"
                     r"conteneur_|voie_|rail|cauldron|composter|loom|target|beacon|slime|honey|scaffolding|sea_lantern|shroomlight|magma|bookshelf|redstone_lamp")
SOL_BRUT = re.compile(r":(dirt|coarse_dirt|rooted_dirt|sand|red_sand|gravel|clay|mud|soul_sand|soul_soil|dirt_path)$")      # jamais la matière d'un mur, mais une plaque de terre dans un plancher se remplace
NUANCE = re.compile(r"^(cracked_|mossy_|chiseled_|polished_|smooth_|cut_)|(_use|_usee|_usees|_tache|_fissure|_fissuree|_sale|_moussu|_moussue|_abime|_abimee)$")
AMAS_MAX = 24
_MAT = {}


def matiere(i):
    """Numéro de matière d'un identifiant de bloc (0 : ni mur ni sol plein), les nuances usées d'une même matière réunies ; < 0 : sol brut (terre, sable)."""
    m = _MAT.get(i)
    if m is None:
        nom = B.NOMS[i].partition("[")[0] if i > 1 else ""
        d = B.DEFS.get(nom)
        if not nom or d is None or not d.get("plein") or PAS_MUR.search(nom) or "[" in B.NOMS[i] and "axis=" not in B.NOMS[i]:
            m = 0
        else:
            ns, _, c = nom.partition(":")
            while NUANCE.search(c):
                c = NUANCE.sub("", c, 1)
            m = _MAT.setdefault("m:" + c, len([k for k in _MAT if isinstance(k, str)]) + 1)
            if SOL_BRUT.search(nom):
                m = -m
        _MAT[i] = m
    return m


def amas(a):
    """[(cases, identifiant du remplaçant)] : les petits amas d'une matière minoritaire pris dans un mur ou un sol d'une autre matière."""
    import numpy as np
    import scipy.ndimage as nd
    ids = np.unique(a)
    table = np.zeros(int(ids.max()) + 1, np.int32)
    for i in ids.tolist():
        table[i] = matiere(i)
    M = table[a]
    if not (M != 0).any():
        return []
    plein = np.zeros(a.shape, bool)
    pl = np.array([i > 1 and bool((B.DEFS.get(B.NOMS[i].partition("[")[0]) or {}).get("plein")) for i in range(len(table))])
    plein = pl[a]
    air = np.zeros(a.shape, np.int8)                                  # faces à l'air de chaque case
    P = np.pad(plein, 1, constant_values=False)
    for dy, dz, dx in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
        air += ~P[1 + dy:P.shape[0] - 1 + dy, 1 + dz:P.shape[1] - 1 + dz, 1 + dx:P.shape[2] - 1 + dx]
    compte = Counter(dict(zip(*[q.tolist() for q in np.unique(np.abs(M[M != 0]), return_counts=True)])))
    out = []
    for m in sorted(compte, key=lambda k: compte[k]):
        lab, n = nd.label(np.abs(M) == m)
        if not n:
            continue
        tailles = np.bincount(lab.ravel())
        for k, s in enumerate(nd.find_objects(lab), 1):
            t = int(tailles[k])
            if t > AMAS_MAX:
                continue
            d = sorted(q.stop - q.start for q in s)
            if d[0] == 1 and d[1] == 1 and d[2] >= 3:                # une ligne : linteau, appui, bandeau, pilier
                continue
            g = tuple(slice(max(0, q.start - 2), q.stop + 2) for q in s)
            c = lab[g] == k
            if air[g][c].mean() > 2.5:                                # dépasse du mur, ou posé sur le sol : un détail, un meuble en blocs
                continue
            coque = nd.binary_dilation(c, iterations=2) & ~c
            v = M[g][coque]
            v = v[v > 0]                                              # un sol brut n'est jamais la matière qui gagne
            if len(v) < max(3, t // 2):
                continue
            mm, nn = np.unique(v, return_counts=True)
            j = int(np.argmax(nn))
            if mm[j] == m or nn[j] * 5 < len(v) * 2 or nn[j] < max(3, t // 2):
                continue
            if compte[int(mm[j])] < compte[m] or (compte[int(mm[j])] == compte[m] and int(mm[j]) > m):      # la matière du mur est la plus posée des deux (damier : une seule gagne)
                continue
            vo = a[g][coque & (M[g] == mm[j])]
            ii, qq = np.unique(vo, return_counts=True)
            zz, yy, xx = np.nonzero(c)
            out.append(((zz + g[0].start, yy + g[1].start, xx + g[2].start), int(ii[np.argmax(qq)])))
    return out


def unifier(a, tours=8):
    """Applique la règle « une seule matière par mur » à un volume a[y, z, x] (sur place). Rend le nombre de blocs changés."""
    n = 0
    for _ in range(tours):
        l = amas(a)
        if not l:
            break
        for c, i in l:
            a[c] = i
            n += len(c[0])
    return n


def rapiecages():
    """Contrôle chiffré : par modèle du catalogue, petits amas d'une autre matière dans un mur, avant et après la règle."""
    import catalogue as C
    import reprise
    avant = apres = 0
    touches, restes_ = [], []
    for ident in C.fiches():
        v0 = reprise.volume(ident, unir=False)
        v1 = reprise.volume(ident)
        n0, n1 = len(amas(v0.a)), len(amas(v1.a))
        avant += n0
        apres += n1
        if n0:
            touches.append((n0, ident))
        if n1:
            restes_.append((n1, ident))
    return avant, apres, sorted(touches, reverse=True), sorted(restes_, reverse=True)


if __name__ == "__main__":
    if sys.argv[1:2] == ["rapiecages"]:
        __import__("os").environ.setdefault("HZ_ANCIENS", "1")
        import registre as R
        R.charger()
        av, ap, t, r = rapiecages()
        print("amas d'une autre matière pris dans un mur ou un sol : %d avant la règle (%d modèles), %d après (%d modèles)" % (av, len(t), ap, len(r)))
        print("les plus rapiécés avant :", ", ".join("%s %d" % (i, n) for n, i in t[:12]))
        if r:
            print("restent :", ", ".join("%s %d" % (i, n) for n, i in r[:20]))
        sys.exit(0)
    if sys.argv[1:2] == ["restes"]:
        os_ = __import__("os")
        os_.environ.setdefault("HZ_ANCIENS", "1")
        import registre as R
        R.charger()
        tot, ou = restes()
        n = 0
        for fa in ("orange", "bleu", "vert", "rouge"):
            for nom, q in tot.get(fa, Counter()).most_common():
                n += q if fa != "rouge" else 0
                print("%-7s %-44s %6d blocs dans %3d modèles (surtout %s)" % (fa, nom, q, len(ou[nom]), ", ".join(i for _, i in sorted(ou[nom], reverse=True)[:3])))
        print("%d blocs orange, bleu vif ou vert vif encore visibles dehors (hors bois, terre, plantes, bâches, auvents, conteneurs maritimes, portes)" % n)
        sys.exit(0)
    if sys.argv[1:2] == ["verifier"]:
        f = verifier()
        print("\n".join(f) or "table des couleurs : %d règles, aucune faute" % len(regles()))
        sys.exit(1 if f else 0)
    elif sys.argv[1:2] == ["compter"]:
        compter()
    else:
        print(__doc__)
