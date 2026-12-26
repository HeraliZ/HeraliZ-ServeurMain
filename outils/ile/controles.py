"""Contrôles de l'île dans ses vrais blocs (régions écrites), lancés par « jeu.py --apres-regions » ; chacun rend des lignes pour controle.txt.

  voie_libre               le train traverse-t-il quelque chose ? les quais sont-ils à la hauteur de son plancher ?
  routes_ouvertes          une voiture passe-t-elle partout entre les villes ?
  salles_fermees           entre-t-on dans une salle à carte sans sa carte ?
  batiments_accessibles    arrive-t-on à pied à une porte de chaque bâtiment ?
  points_du_lot            drapeaux, extractions, warps, coffres T7 et recycleurs : bien posés, sur un sol, à l'air libre quand il le faut ?

Ils disent où regarder, ils ne corrigent rien. cm : outils/carte_monde.py (lecture des régions) ; monde : dossier qui contient region/ ; poses : sorties/poses.json."""
import json
import math
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from scipy import ndimage as nd

ICI = Path(__file__).resolve().parent
sys.path[:0] = [str(ICI), str(ICI / "routes")]


def liste(v):
    return v if isinstance(v, list) else [v] if v else []


class VraisBlocs:
    """Noms des blocs vraiment écrits dans les régions, pour les tronçons demandés (deux octets par bloc, sections utiles seulement)."""

    def __init__(self, cm, monde):
        self.cm, self.dossier, self.c = cm, monde / "region", {}

    def charger(self, troncons, bas=-64, haut=319):
        par = defaultdict(set)
        for x, z in troncons:
            if (x, z) not in self.c:
                par[x >> 5, z >> 5].add((z & 31) * 32 + (x & 31))
        for (rx, rz), ks in sorted(par.items()):
            f = self.dossier / ("r.%d.%d.mca" % (rx, rz))
            for k, data in self.cm.chunks_region(f) if f.exists() else ():
                if k in ks:
                    c = self.cm.lire_chunk(data)
                    self.c[c["xPos"], c["zPos"]] = {s["Y"]: (s["pal"], self.cm.indices(s["data"], len(s["pal"]), 4096, 4).astype(np.uint16)) for s in c["sections"] if bas >> 4 <= s["Y"] <= haut >> 4}
        return self

    def __call__(self, x, y, z):
        s = self.c.get((x >> 4, z >> 4), {}).get(y >> 4)
        return s[0][s[1][(y & 15) << 8 | (z & 15) << 4 | (x & 15)]] if s else "minecraft:air"


# ce qui n'arrête personne : l'air, l'eau, les plantes et les décors sans corps, les rails de mine à plat (12 cm), et la voie du train (collision invisible sous les rails dessinés)
PASSE = re.compile(r":(air|cave_air|void_air|water|snow|light|vine|rail|rail_mine|rail_mine_virage|ladder|lever|redstone_wire|(?:wall_)?torch|glow_lichen|hanging_roots|cobweb|dead_bush|grass|fern|tall_grass|large_fern|sugar_cane|voie_pleine|"
                   r"dandelion|poppy|cornflower|azure_bluet|oxeye_daisy|allium|lily_of_the_valley|.*(?:_carpet|_leaves|_button|_sign|_banner|pressure_plate|sapling|lierre.*|herbe.*|toile.*|fleur.*|tache.*|jonchee.*|"
                   r"papiers.*|tapis.*|cables_au_sol.*|flaque.*|passerelle_corde.*|cable_pente.*))$")
SILHOUETTE = [(1.0, 2.1), (1.6, 2.1), (2.3, 2.1), (3.0, 2.1), (3.7, 2.1), (4.4, 2.1), (4.7, 1.8), (4.95, 1.5)]       # train : (hauteur au-dessus du rail, demi-largeur) du modèle, moins 10 cm


def voie_libre(cm, monde, poses):
    """Le train passe-t-il partout ? Vrais blocs dans la silhouette du train le long de la voie, et hauteur des dix quais."""
    f = ICI / "routes/reseau.json"
    if not f.exists():
        return []
    reseau = json.loads(f.read_text(encoding="utf-8"))
    P = np.array(reseau["rail"]["points"], float).reshape(-1, 3)
    n = len(P)
    t = (np.roll(P, -1, 0) - np.roll(P, 1, 0))[:, [0, 2]]
    t /= np.maximum(1e-6, np.hypot(t[:, 0], t[:, 1]))[:, None]
    travers = np.stack([-t[:, 1], t[:, 0]], 1)
    bloc = VraisBlocs(cm, monde).charger({(int(x), int(z)) for q in (-5, -2.5, 0, 2.5, 5) for x, z in np.floor(P[:, [0, 2]] + travers * q) // 16}, int(P[:, 1].min()) - 6, int(P[:, 1].max()) + 8)
    if not bloc.c:
        return ["", "Voie du train : pas dans ces régions"]
    groupes = []
    for i, ((x, y, z), (a, b)) in enumerate(zip(P.tolist(), travers.tolist())):
        vus = {}
        for c in {(math.floor(x + a * q), math.floor(y + 0.32 + h), math.floor(z + b * q)) for h, w in SILHOUETTE for q in (-w, -w / 2, 0, w / 2, w)}:
            if not PASSE.search(bloc(*c)) and not (":couche_" in bloc(*c) and c[1] <= y + 1.32):      # une couche fine au pied du quai passe sous la caisse
                vus[c] = bloc(*c)
        if vus and groupes and i - groupes[-1][-1][0] < 8:
            groupes[-1].append((i, vus))
        elif vus:
            groupes.append([(i, vus)])
    gros = [g for g in groupes if len(g) > 2]
    out = ["", "Voie du train : %d blocs de voie relus dans les régions, %d vrai(s) obstacle(s), %d frôlement(s)" % (n, len(gros), len(groupes) - len(gros))]
    if len(groupes) > len(gros):
        out.append("- frôlés par le train sur un ou deux blocs (coin de voûte, de portique) : " + " ; ".join("%d %d %d" % tuple(P[g[0][0]]) for g in groupes if len(g) < 3))
    for g in gros:
        i, vus = g[len(g) // 2]
        k = Counter(b for _, v in g for b in v.values()).most_common(3)
        x, y, z = next(iter(vus))
        chez = [p["nom"] for p in poses if p["taille"][0] and p["x"] <= x < p["x"] + p["taille"][0] and p["z"] <= z < p["z"] + p["taille"][2]]
        out.append("- le train traverse %d blocs vers %d %d %d : %s%s" % (len(g), *P[i], ", ".join(b.split(":")[1] for b, _ in k), " ; bâtiment " + ", ".join(chez) if chez else ""))
    for g in reseau["gares"]:
        faux, i = Counter(), int(np.argmin(np.hypot(P[:, 0] - g["x"], P[:, 2] - g["z"])))
        for k in range(-20, 21, 4):
            j = (i + k) % n
            c = [math.floor(P[j, 0] + travers[j, 0] * 3.4 * g["cote"]), math.floor(P[j, 2] + travers[j, 1] * 3.4 * g["cote"])]
            h = next((y for y in range(g["yquai"] + 1, g["yquai"] - 5, -1) if not PASSE.search(bloc(c[0], y, c[1]))), None)
            faux[None if h is None else h + 1 - g["yquai"]] += 1
        if faux.most_common(1)[0][0] != 0:
            out.append("- quai de %s : à %s bloc(s) du plancher du train" % (g["nom"], faux.most_common(1)[0][0]))
    return out


OUVRE = re.compile(r"^minecraft:.*(?:_door|_trapdoor|_fence_gate)$|^heraliz_decors:porte_")                        # portes ordinaires : tout le monde les ouvre
CASSE = re.compile(r"^minecraft:.*glass(?:_pane)?$|^cfm:vb_4$")                                                     # vitres : une balle les casse (heralisz_tactical, [vitres])


def salles_fermees(cm, monde, poses):
    """Entre-t-on dans une salle à carte sans sa carte ? Eau qui coule dans les vrais blocs : trou, porte ordinaire, puis vitre qu'une balle casse. Un trou d'une seule case compte
    (on s'allonge, et on fouille à travers)."""
    out, bien = [], 0
    salles = [(p, s) for p in poses for s in liste(p["notes"].get("salle")) if s.get("boite")]
    bloc = VraisBlocs(cm, monde)
    M = 12
    boites = [[s["boite"][k] + (p["x"], p["y"], p["z"])[k % 3] for k in range(6)] for p, s in salles]
    bloc.charger({(x, z) for b in boites for x in range((b[0] - M) >> 4, ((b[3] + M) >> 4) + 1) for z in range((b[2] - M) >> 4, ((b[5] + M) >> 4) + 1)})
    for (p, s), b in zip(salles, boites):
        x0, y0, z0, x1, y1, z1 = b[0] - M, b[1] - 6, b[2] - M, b[3] + M, b[4] + 8, b[5] + M
        if not any((x >> 4, z >> 4) in bloc.c for x in (b[0], b[3]) for z in (b[2], b[5])):
            continue
        lect = [[u + o for u, o in zip(c, (p["x"], p["y"], p["z"]))] for c in ([s["lecteur"]] if isinstance(s.get("lecteur"), list) and not isinstance(s["lecteur"][0], list) else s.get("lecteur") or [])]
        for mot, plus in (("un trou", ()), ("une porte ordinaire", (OUVRE,)), ("une vitre cassée", (OUVRE, CASSE))):
            def passe(c):
                n = bloc(*c)
                return bool(PASSE.search(n)) or any(r.search(n) for r in plus)

            def dans(c):
                return b[0] <= c[0] <= b[3] and b[1] <= c[1] <= b[4] and b[2] <= c[2] <= b[5]
            depart = [(c[0] + a, c[1] + e, c[2] + d) for c in lect for a in (-1, 0, 1) for e in (-1, 0) for d in (-1, 0, 1)]
            depart += [(x, y, z) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1) for z in ((z0, z1) if x0 < x < x1 else range(z0, z1 + 1))]
            vus = {c for c in depart if not dans(c) and passe(c)}
            file, entree = list(vus), None
            while file and not entree:
                x, y, z = file.pop()
                for c in ((x + 1, y, z), (x - 1, y, z), (x, y, z + 1), (x, y, z - 1), (x, y - 1, z), (x, y + 1, z)):
                    if c not in vus and x0 <= c[0] <= x1 and y0 <= c[1] <= y1 and z0 <= c[2] <= z1 and passe(c):
                        vus.add(c)
                        file.append(c)
                        if dans(c):
                            entree = c
                            break
            if entree:
                out.append("- salle à carte de %s (%s) : on y entre sans la carte par %s vers %d %d %d" % (p["nom"], p["ville"], mot, *entree))
                break
        else:
            bien += 1
    return ["", "Salles à carte fermées dans les vrais blocs : %d sur %d" % (bien, bien + len(out))] + out if bien or out else []


ROUTE = re.compile(r":couche_(?:asphalte|asphalte_use|gravier|sable_tasse|terre|pave|paves_medina|dallage_sable|beton|neige)$")
SOL_AUTO = re.compile(r":(?:couche_.*|gravel|sand|sandstone|sable_tasse|stone|dirt|coarse_dirt|grass_block|snow_block|smooth_stone|stone_bricks|cracked_stone_bricks|beton_banche|tole_larmee|planches?.*|.*_planks|andesite|cobblestone|"
                      r"litiere|mousse_sol|moss_block|podzol|packed_mud)$")


def routes_ouvertes(cm, monde, poses):
    """Une voiture (3 blocs de large) passe-t-elle partout sur les routes entre les villes, en débordant sur le bas-côté s'il le faut ? Vrais blocs."""
    f = ICI / "routes/reseau.json"
    if not f.exists():
        return []
    from voirie import GENRES
    vu = {}

    def passe(n):
        if n not in vu:
            vu[n] = bool(PASSE.search(n))
        return vu[n]
    metres, fermees = 0, []
    for r in json.loads(f.read_text(encoding="utf-8"))["routes"]:
        P = np.array([q[:2] for q in r["points"]], float)
        d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
        s = np.arange(0, d[-1], 1.0)
        if len(s) < 3:
            continue
        Q = np.stack([np.interp(s, d, P[:, 0]), np.interp(s, d, P[:, 1])], 1)
        t = np.gradient(Q, axis=0)
        t /= np.maximum(1e-6, np.hypot(*t.T))[:, None]
        travers = np.stack([-t[:, 1], t[:, 0]], 1)
        W = GENRES[r["classe"]]["ch"] + GENRES[r["classe"]]["acc"]
        bloc = VraisBlocs(cm, monde).charger({(int(a) + i, int(b) + j) for a, b in np.floor(Q) // 16 for i in (-1, 0, 1) for j in (-1, 0, 1)}, 40, 210)
        if not bloc.c:
            continue
        y, serres, hauteur = None, [], []
        for i, (x, z) in enumerate(Q.tolist()):
            bx, bz = math.floor(x), math.floor(z)
            if y is None:
                y = next((k for k in range(209, 45, -1) if ROUTE.search(bloc(bx, k, bz))), None)
            else:
                l = [k for k in range(y + 5, y - 6, -1) if SOL_AUTO.search(bloc(bx, k, bz)) and not SOL_AUTO.search(bloc(bx, k + 1, bz))]
                y = min(l, key=lambda k: abs(k - y)) if l else y
            hauteur.append(y)
            if y is None:
                continue
            metres += 1
            m = k = 0
            for q in np.arange(-W, W + 0.01, 0.5):
                c = (math.floor(x + travers[i, 0] * q), math.floor(z + travers[i, 1] * q))
                k = k + 1 if all(passe(bloc(c[0], y + h, c[1])) or h == 1 and ":couche_" in bloc(c[0], y + h, c[1]) for h in (1, 2)) else 0
                m = max(m, k)
            if m < 5 and m < 4 * W:
                serres.append(i)
        lieux = []
        for i in serres:
            if lieux and i - lieux[-1][-1] <= 8:
                lieux[-1].append(i)
            else:
                lieux.append([i])
        for l in lieux:                                              # la chaussée est barrée : fait-on le tour ? (carré de 3 blocs, une marche au plus, 24 blocs avant et après)
            i0, i1 = max(0, l[0] - 24), min(len(Q) - 1, l[-1] + 24)
            x0, z0 = [int(v) - 14 for v in np.floor(Q[i0:i1 + 1].min(0))]
            n, m = [int(v) for v in np.ceil(Q[i0:i1 + 1].max(0)) - (x0, z0) + 15]
            base = [h for h in hauteur[i0:i1 + 1] if h is not None]
            H = np.full((n, m), -99)
            for u in range(n):
                for w in range(m):
                    j = i0 + int(np.argmin(np.abs(Q[i0:i1 + 1] - (x0 + u, z0 + w)).sum(1)))
                    ref = hauteur[j] if hauteur[j] is not None else base[0]
                    for k in sorted(range(ref - 6, ref + 7), key=lambda k: abs(k - ref)):
                        if not passe(bloc(x0 + u, k, z0 + w)) and passe(bloc(x0 + u, k + 1, z0 + w)) and passe(bloc(x0 + u, k + 2, z0 + w)):
                            H[u, w] = k if SOL_AUTO.search(bloc(x0 + u, k, z0 + w)) else -99
                            break
            haut, bas = nd.maximum_filter(H, 3), nd.minimum_filter(H, 3)
            tient = (bas > -99) & (haut - bas <= 1)
            tient[[0, -1]] = tient[:, [0, -1]] = False

            def pres(c):
                g = np.argwhere(tient[max(0, c[0] - 5):c[0] + 6, max(0, c[1] - 5):c[1] + 6])
                return tuple((g[np.argmin(np.abs(g - (min(5, c[0]), min(5, c[1]))).sum(1))] + (max(0, c[0] - 5), max(0, c[1] - 5))).tolist()) if len(g) else None
            a, b = [pres(tuple(int(v) for v in np.floor(Q[i]) - (x0, z0))) for i in (i0, i1)]
            vus, file = {a}, [a] if a and b else []
            while file and b not in vus:
                u, w = file.pop()
                for c in ((u + 1, w), (u - 1, w), (u, w + 1), (u, w - 1)):
                    if c not in vus and 0 < c[0] < n and 0 < c[1] < m and tient[c] and abs(int(H[c]) - int(H[u, w])) <= 1:
                        vus.add(c)
                        file.append(c)
            if b in vus and b:
                continue
            i = l[len(l) // 2]
            k = Counter(bloc(math.floor(Q[j, 0] + travers[j, 0] * q), hauteur[j] + 1, math.floor(Q[j, 1] + travers[j, 1] * q)) for j in l for q in np.arange(-W, W + 0.01, 1.0))
            quoi = [c.split(":")[1] for c, _ in k.most_common() if not passe(c) and ":couche_" not in c][:4]
            chez = sorted({p["nom"] for p in poses if p["taille"][0] and p["x"] - 2 <= Q[i, 0] <= p["x"] + p["taille"][0] + 2 and p["z"] - 2 <= Q[i, 1] <= p["z"] + p["taille"][2] + 2})
            fermees.append("- %s fermée aux voitures vers %d %d %d, sur %d blocs : %s%s" % (r["nom"], Q[i, 0], hauteur[i], Q[i, 1], l[-1] - l[0] + 1, ", ".join(quoi) or "pente trop raide", " ; bâtiment " + ", ".join(chez) if chez else ""))
    return ["", "Routes relues dans les régions : %.1f km, %d endroit(s) où une voiture ne passe pas" % (metres / 1000, len(fermees))] + fermees if metres else []


def batiments_accessibles(cm, monde, poses):
    """Arrive-t-on à pied à une porte de chaque bâtiment, depuis dehors, par des marches d'un bloc au plus ? Vrais blocs, portes ordinaires ouvertes."""
    genres = {}

    def genre(n):                                                    # 1 libre, 2 bas (on marche dans la case ou dessus), 0 plein
        if n not in genres:
            genres[n] = 2 if re.search(r":couche_|:snow$|_slab$|_stairs$|_dalle$|_escalier$", n) else 1 if PASSE.search(n) or OUVRE.search(n) else 0
        return genres[n]
    bats = [(p, [[c + o for c, o in zip(e["p"], (p["x"], p["y"], p["z"]))] for e in liste(p["notes"].get("entrees"))]) for p in poses if p["taille"][0] and not re.search("rempart|telepherique_cabine", p["nom"])]
    bloc = VraisBlocs(cm, monde).charger({((x + a) >> 4, (z + b) >> 4) for _, l in bats for x, _, z in l for a in (-13, 0, 13) for b in (-13, 0, 13)}, 0, 260)
    if not bloc.c:
        return []

    def pied(x, y, z):
        g = genre(bloc(x, y, z))
        return g and genre(bloc(x, y + 1, z)) == 1 and (g == 2 or genre(bloc(x, y - 1, z)) != 1 or re.search("ladder|echelle", bloc(x, y - 1, z)))
    out, n = [], 0
    for p, l in bats:
        x0, z0, x1, z1 = p["x"] - 1, p["z"] - 1, p["x"] + p["taille"][0], p["z"] + p["taille"][2]
        n += bool(l)
        for ex, ey, ez in l:
            file = [(ex + a, ey + h, ez + b) for a in (-1, 0, 1) for b in (-1, 0, 1) for h in (0, 1, -1) if pied(ex + a, ey + h, ez + b)]
            vus, dehors = set(file), False
            while file and not dehors:
                x, y, z = file.pop()
                loin = max(abs(x - ex), abs(z - ez))
                dehors = loin >= 9 or loin >= 5 and not (x0 <= x <= x1 and z0 <= z <= z1)
                for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    for h in (0, 1, -1, -2, -3):
                        c = (x + a, y + h, z + b)
                        if c not in vus and pied(*c) and (h < 1 or genre(bloc(x, y + 2, z)) == 1):
                            vus.add(c)
                            file.append(c)
                            break
                if re.search("ladder|echelle", bloc(x, y, z)):
                    for c in ((x, y + 1, z), (x, y - 1, z)):
                        if c not in vus and genre(bloc(*c)) == 1:
                            vus.add(c)
                            file.append(c)
            if dehors:
                break
        else:
            if l:
                out.append("- %s (%s) vers %d %d %d : aucun chemin à pied jusqu'à sa porte" % (p["nom"], p["ville"], *l[0]))
    return ["", "Bâtiments où l'on entre à pied : %d sur %d" % (n - len(out), n)] + out


def points_du_lot(cm, monde, pts):
    """Les places du lot de commandes, relues dans les vrais blocs : le terrain a pu changer depuis leur choix, un bâtiment ou une plante s'y poser. pts : points.json de jeu.py."""
    def bas(n):                                                      # on marche dans la case, ou dessus (« couche_herbe » a l'air d'une plante : à regarder avant PASSE)
        return bool(re.search(r":couche_|:snow$|_slab$|_stairs$|_dalle$|_escalier$", n))

    def plein(n):
        return not bas(n) and not PASSE.search(n) and not OUVRE.search(n)
    l = [("drapeau", i, x, y, z) for i, x, y, z, _ in pts.get("drapeaux", [])] + [("extraction", i, x, y, z) for i, _, x, y, z in pts.get("extractions", [])]
    l += [("warp", i, x, y, z) for i, _, x, y, z, _ in pts.get("warps", [])] + [("coffre T7", i, x, y, z) for i, _, x, y, z, _ in pts.get("t7", [])]
    l += [("recycleur", q, x, y, z) for x, y, z, _, _, q in pts.get("recycleurs", [])]
    bloc = VraisBlocs(cm, monde).charger({(math.floor(x) >> 4, math.floor(z) >> 4) for _, _, x, _, z in l})
    if not bloc.c:
        return []
    out = []
    for quoi, nom, x, y, z in l:
        x, z, k = math.floor(x), math.floor(z), math.ceil(y - 0.01)
        ici, sous = bloc(x, k, z), bloc(x, k - 1, z)
        if quoi == "recycleur":
            mal = "" if "recycleur" in ici else "pas de recycleur (%s)" % ici
        elif not plein(sous) and not bas(sous) or re.search("echelle|ladder|:pneu$|garde_corps|balustrade", sous):
            mal = "rien de solide dessous (%s)" % sous
        elif quoi == "drapeau":
            haut = [bloc(x, k + h, z) for h in range(1, 6)]
            mal = "place prise (%s)" % ici if not re.search(r":(?:air|cave_air|grass|fern|dead_bush|tall_grass)$", ici) else "mât dans %s" % next(n for n in haut if plein(n)) if any(map(plein, haut)) else ""
        elif plein(ici) or quoi in ("coffre T7", "warp") and bas(ici):    # posés au bas de la case : les pieds seraient dans le sol
            mal = "dans %s" % ici
        elif quoi != "coffre T7" and (plein(bloc(x, k + 1, z)) or ici == "minecraft:water"):
            mal = "tête dans %s" % bloc(x, k + 1, z) if ici != "minecraft:water" else "dans l'eau"
        else:
            toit = next((bloc(x, h, z) for h in range(k + 1, min(319, k + 60)) if plein(bloc(x, h, z)) or bas(bloc(x, h, z))), None) if quoi == "extraction" else None
            mal = "pas à ciel ouvert (%s)" % toit if toit else ""
        if mal:
            out.append("- %s %s en %d %d %d : %s" % (quoi, nom, x, k, z, mal))
    n = Counter(q[0] for q in l)
    return ["", "Places du lot relues dans les vrais blocs : %s ; %d à revoir" % (", ".join("%s %d" % q for q in n.items()), len(out))] + out
