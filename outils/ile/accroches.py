"""Contrôle des accroches : tout ce qui pend, relie ou soutient touche-t-il quelque chose de solide ? Lancé par « jeu.py --apres-regions » sur les vrais blocs de l'île (24/12).

    python accroches.py <dossier qui contient region/> [--poses sorties/poses.json] [--detail sorties/accroches.json] [--regions 0.0,0.1]

  en l'air       un groupe de blocs qui ne touche rien, ni sol, ni mur, ni plafond (la vraie forme des modèles, à deux points près)
  pend à rien    lampe, chaîne, câble, mousse, crochet… sans rien au-dessus
  bout libre     câble, chaîne couchée ou suspente dont un bout ne touche rien ; une poutre ou un treillis cassé peut finir dans le vide : compté à part

Les formes viennent de donnees/accroches.json (donnees/faire_accroches.py, à relancer quand un bloc nouveau arrive ; un bloc qu'il ne connaît pas est tenu pour bien accroché)."""
import argparse
import base64
import io
import json
import multiprocessing as mp
import os
import re
import struct
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from numba import njit

ICI = Path(__file__).resolve().parent
H0, H = -64, 384
FACES = ((0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1), (1, 0, 0), (-1, 0, 0))          # (x, y, z) : haut, bas, sud, nord, est, ouest
ARETES = [(x, y, z) for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1) if abs(x) + abs(y) + abs(z) == 2]      # l'opposée de la f-ième est la (11 - f)-ième
AIR = {"minecraft:air", "minecraft:cave_air", "minecraft:void_air", "minecraft:light", "minecraft:barrier", "minecraft:structure_void"}
TERRE = re.compile(r"^minecraft:(stone|deepslate|bedrock|dirt|grass_block|coarse_dirt|podzol|rooted_dirt|mud|clay|gravel|sand|red_sand|sandstone|red_sandstone|snow_block|powder_snow|ice|packed_ice|blue_ice|andesite|granite|diorite|tuff|calcite|"
                   r"water|lava|kelp|kelp_plant|seagrass|tall_seagrass|magma_block|terracotta|basalt|smooth_basalt|dripstone_block)$")
PLANTE = re.compile(r":(grass|tall_grass|fern|large_fern|dead_bush|vine|snow|.*(?:flower|fleur|tulip|orchid|bluet|daisy|dandelion|poppy|allium|lily|rose|peony|lilac|petals|sapling|mushroom|carpet|leaves|roots|sprouts|cane|wheat|carrots|potatoes|"
                    r"beetroots|lichen|herbe.*|touffe.*|fougere.*|lierre.*|jonc.*|roseau.*|palme.*|fronde.*|buisson.*|litiere.*|couche_.*))$")
PEND = re.compile(r":(lampe_suspendue|lanterne_orientale|ampoule_fil|crochet_grue|cables_pendants|lustre|lustre_oriental|neon_plafonnier|neon_plafonnier_eteint|neon_plafond|mousse_pendante|glacons|lampe_operation|corde|casier_mineur_suspendu|"
                  r"chandelier|hanging_roots|faux_plafond|horloge_gare|tableau_gare)$")
LONG = {"1x1": ((0, 0), (16, 16)), "1x2_bas": ((0, 0), (16, 8)), "1x2_haut": ((0, 8), (16, 16)), "2x1_bas": ((0, 0), (8, 16)), "2x1_haut": ((8, 0), (16, 16)), "plate": ((0, 8), (16, 8)), "droite": ((8, 0), (8, 16)),
        "plate_bas": ((0, 0), (16, 0)), "droite_bord": ((0, 0), (0, 16)), "plate_haut": ((0, 12), (16, 12)), **{"1x4_%d" % (i + 1): ((0, 4 * i), (16, 4 * i + 4)) for i in range(4)}}
DIRE = {"pend": "pend à rien", "bout": "bout libre", "suspente": "suspente dans le vide", "poutre": "poutre finie dans le vide"}


# ------------------------------------------------------------------------------------------------ lecture
def lire(cm, f):
    """Région entière : numéros d'états (haut, sud, est) et noms complets, propriétés comprises."""
    noms, rang = ["minecraft:air"], {"minecraft:air": 0}
    a = np.zeros((H, 512, 512), np.uint16)
    for _, data in cm.chunks_region(f):
        r = cm.Nbt(data)
        r.i = 1
        r.chaine()
        c = {}

        def entier(n, r=r, c=c):
            return lambda t: c.__setitem__(n, r.entier(t))

        def etat(r=r):
            nom, pr = ["minecraft:air"], []

            def props(t):
                while True:
                    tt = r.d[r.i]
                    r.i += 1
                    if tt == 0:
                        return
                    q = r.chaine()
                    pr.append(q + "=" + r.chaine())
            r.compose({"Name": lambda t: nom.__setitem__(0, r.chaine()), "Properties": props})
            return "minecraft:air" if nom[0] in AIR else nom[0] + ("[" + ",".join(sorted(pr)) + "]" if pr else "")

        def sections(t, r=r, c=c):
            r.i += 1
            n = struct.unpack_from(">i", r.d, r.i)[0]
            r.i += 4
            for _ in range(n):
                s = {"pal": [], "data": None}

                def palette(t, s=s):
                    r.i += 1
                    k = struct.unpack_from(">i", r.d, r.i)[0]
                    r.i += 4
                    for _ in range(k):
                        e = etat()
                        if e not in rang:
                            rang[e] = len(noms)
                            noms.append(e)
                        s["pal"].append(rang[e])

                def donnees(t, s=s):
                    s["data"] = r.longs()
                r.compose({"Y": lambda t, s=s: s.__setitem__("Y", r.entier(t)), "block_states": lambda t: r.compose({"palette": palette, "data": donnees})})
                c.setdefault("s", []).append(s)
        r.compose({"xPos": entier("x"), "zPos": entier("z"), "sections": sections})
        x, z = (c["x"] & 31) * 16, (c["z"] & 31) * 16
        for s in c.get("s", ()):
            y = s["Y"] * 16 - H0
            if s["pal"] and 0 <= y < H and s["pal"] != [0]:
                v = np.array(s["pal"], np.uint16)[cm.indices(s["data"], len(s["pal"]), 4096, 4)]
                a[y:y + 16, z:z + 16, x:x + 16] = v.reshape(16, 16, 16)
    return a, noms


# ------------------------------------------------------------------------------------------------ formes
class Formes:
    """Forme de chaque état : cases de 2 points touchées sur chaque face (près, au ras, dépasse, en retrait) et sur chaque arête ; grille de 16 points."""

    def __init__(self, f=ICI / "donnees/accroches.json"):
        q = json.loads(Path(f).read_text(encoding="utf-8"))
        d = np.load(io.BytesIO(base64.b64decode(q["formes"])), allow_pickle=False)
        self.rang = {n: i for i, n in enumerate(q["noms"])}
        self.pres, self.ras, self.sort, self.loin, self.coin, self.grille = (d[k] for k in ("pres", "ras", "sort", "loin", "coin", "grille"))
        self.inconnus = Counter()

    def tables(self, noms):
        n = len(noms)
        P, R, S, L, C = np.full((n, 6), ~np.uint64(0)), np.full((n, 6), ~np.uint64(0)), np.zeros((n, 6), np.uint64), np.full((n, 6), ~np.uint64(0)), np.full((n, 12), 255, np.uint8)
        T = np.zeros(n, np.int8)                                      # 0 air, 1 terre, 2 bloc, 3 arbre modelé (tenu : son dessin déborde de ses cases)
        for i, e in enumerate(noms):
            if not e or e == "minecraft:air":
                P[i], R[i], L[i], C[i] = 0, 0, 0, 0
                continue
            T[i] = 1 if TERRE.match(e.split("[")[0]) else 3 if ":arbre_" in e else 2
            k = self.rang.get(e)
            if k is not None and T[i] == 2:
                P[i], R[i], S[i], L[i], C[i] = self.pres[k], self.ras[k], self.sort[k], self.loin[k], self.coin[k]
            elif T[i] == 2:
                self.inconnus[e.split("[")[0]] += 1
        return P, R, S, L, C, T

    def touche(self, e, p, r=3):
        """L'état e a-t-il de la matière à moins de r points de p (points, repère de sa case) ?"""
        if e == "minecraft:air":
            return False
        a, b = [max(0, int(np.floor(q - r))) for q in p], [min(16, int(np.ceil(q + r))) for q in p]
        if any(u >= w for u, w in zip(a, b)):
            return False
        k = self.rang.get(e)
        if k is None:
            return True
        g = np.unpackbits(self.grille[k]).reshape(16, 16, 16)          # y, z, x
        return bool(g[a[1]:b[1], a[2]:b[2], a[0]:b[0]].any())


@njit(cache=True)
def _colle(i, j, f, g, P, R, S, L):
    return (P[i, f] & R[j, g]) != 0 or (R[i, f] & P[j, g]) != 0 or (S[i, f] & (L[j, g] | S[j, g])) != 0 or (L[i, f] & S[j, g]) != 0


@njit(cache=True)
def _inonder(a, P, R, S, L, C, T, F, G, y0):
    """1 : tenu (de proche en proche jusqu'au sol), 0 : rien, 2 : en l'air."""
    H_, D, W = a.shape
    vu = np.zeros((H_, D, W), np.uint8)
    pile = np.empty(1 << 22, np.int64)
    for y in range(H_):
        for z in range(D):
            for x in range(W):
                t = T[a[y, z, x]]
                if t == 3 or (t == 1 and (y <= y0 or vu[y - 1, z, x] == 1)) or (t != 0 and (z == 0 or z == D - 1 or x == 0 or x == W - 1 or y == 0)):
                    vu[y, z, x] = 1
    for y in range(H_):
        for z in range(D):
            for x in range(W):
                if vu[y, z, x] != 1:
                    continue
                bord = False
                for f in range(6):                                    # ne part que des cases au bord d'un bloc pas encore tenu
                    b, c, d = y + F[f, 1], z + F[f, 2], x + F[f, 0]
                    if 0 <= b < H_ and 0 <= c < D and 0 <= d < W and vu[b, c, d] == 0 and T[a[b, c, d]] != 0:
                        bord = True
                        break
                if not bord:
                    continue
                pile[0] = (y * D + z) * W + x
                n = 1
                while n > 0:
                    n -= 1
                    q = pile[n]
                    yy, zz, xx = q // (D * W), q // W % D, q % W
                    i = a[yy, zz, xx]
                    for f in range(6):
                        b, c, d = yy + F[f, 1], zz + F[f, 2], xx + F[f, 0]
                        if 0 <= b < H_ and 0 <= c < D and 0 <= d < W and vu[b, c, d] == 0 and T[a[b, c, d]] != 0 and _colle(i, a[b, c, d], f, f ^ 1, P, R, S, L):
                            vu[b, c, d] = 1
                            if n < pile.size:
                                pile[n] = (b * D + c) * W + d
                                n += 1
                    for f in range(12):
                        if C[i, f] == 0:
                            continue
                        b, c, d = yy + G[f, 1], zz + G[f, 2], xx + G[f, 0]
                        if 0 <= b < H_ and 0 <= c < D and 0 <= d < W and vu[b, c, d] == 0 and T[a[b, c, d]] != 0 and (C[i, f] & C[a[b, c, d], 11 - f]) != 0:
                            vu[b, c, d] = 1
                            if n < pile.size:
                                pile[n] = (b * D + c) * W + d
                                n += 1
    for y in range(H_):
        for z in range(D):
            for x in range(W):
                if vu[y, z, x] == 0 and T[a[y, z, x]] != 0:
                    vu[y, z, x] = 2
    return vu


def tourner(p, face):
    """Point d'une pièce qui monte vers l'est, tournée vers « face »."""
    x, y, z = p
    return {"east": (x, y, z), "south": (16 - z, y, x), "west": (16 - x, y, 16 - z), "north": (z, y, 16 - x)}[face]


def bouts(nom, pr):
    """[(point, sorte)] : ce qui doit toucher une autre pièce."""
    c = nom.split(":")[1]
    if c == "chain":
        x = pr.get("axis", "y")
        return [((8, 16, 8), "pend")] if x == "y" else [((0, 8, 8), "bout"), ((16, 8, 8), "bout")] if x == "x" else [((8, 8, 0), "bout"), ((8, 8, 16), "bout")]
    if c == "cable_pente" or c.startswith(("poutre_pente_", "treillis_pente_")):
        pe = pr["pente"]
        if pe == "croisee":
            return []
        (a, b), (d, e) = ((0, 0), (16, 0)) if c == "cable_pente" and pe == "plate" else LONG[pe]
        s = "bout" if c == "cable_pente" else "poutre"
        t = 7.9 if pe in ("plate", "droite") else 0                    # bout fermé : un tenon va jusqu'à l'axe de la poutre voisine
        bas, haut = t * (pr.get("bout") in ("bas", "deux")), t * (pr.get("bout") in ("haut", "deux"))
        a, b, d, e = (a - bas, b, d + haut, e) if pe != "droite" else (a, b - bas, d, e + haut)
        l = [((a, b, 8), s), ((d, e, 8), s)]
        if c == "cable_pente" and pr.get("suspente") == "true" and pe != "droite":
            l.append(((8, 0, 8), "suspente"))
        return [(tourner(p, pr["facing"]), s) for p, s in l]
    return []


def region(cm, f, F):
    """Défauts d'une région : [(x, y, z, sorte, nom, taille)]"""
    rx, rz = map(int, Path(f).name.split(".")[1:3])
    return [(x + rx * 512, y + H0, z + rz * 512, s, n, t) for y, z, x, s, n, t in defauts(*lire(cm, f), F)]


def _contact(a, noms, F, y, z, x, p, r=3):
    """Première case voisine dont la matière touche le point p (points) de la case (y, z, x) ; None : rien."""
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for dz in (-1, 0, 1):
                q = (p[0] - 16 * dx, p[1] - 16 * dy, p[2] - 16 * dz)
                if (dx or dy or dz) and all(-r < t < 16 + r for t in q) and 0 <= y + dy < a.shape[0] and 0 <= z + dz < a.shape[1] and 0 <= x + dx < a.shape[2] and F.touche(noms[a[y + dy, z + dz, x + dx]], q, r):
                    return y + dy, z + dz, x + dx
    return None


def fer_tordu(a, noms, F, y, z, x, libre):
    """Une tige (câble fin) de quatre cases au plus, plantée par l'autre bout dans du solide : un fer qui dépasse d'une ruine, voulu."""
    vus = {(y, z, x)}
    for _ in range(4):
        nom, _, r = noms[a[y, z, x]].partition("[")
        b = [p for p, _ in bouts(nom, dict(q.split("=") for q in r.rstrip("]").split(",")))[:2]] if "cable_pente" in nom else []
        suite = None
        for p in b:
            if (y, z, x) in vus and p == libre and len(vus) == 1:
                continue
            c = _contact(a, noms, F, y, z, x, p)
            if c and c not in vus:
                if "cable_pente" not in noms[a[c]]:
                    return True
                suite = c
        if not suite:
            return False
        y, z, x = suite
        vus.add(suite)
    return False


def defauts(a, noms, F):
    """[(haut, sud, est, sorte, nom, taille)] dans un tableau d'états."""
    if len(noms) < 4:
        return []
    P, R, S, L, C, T = F.tables(noms)
    vu = _inonder(a, P, R, S, L, C, T, np.array(FACES, np.int64), np.array(ARETES, np.int64), 62 - H0)
    out = []
    reste = set(map(tuple, np.argwhere(vu == 2).tolist()))             # groupes en l'air
    while reste:
        q = reste.pop()
        g, p = [q], [q]
        while p:
            y, z, x = p.pop()
            for dy in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    for dx in (-1, 0, 1):
                        k = (y + dy, z + dz, x + dx)
                        if k in reste:
                            reste.remove(k)
                            g.append(k)
                            p.append(k)
        n = Counter(noms[a[k]].split("[")[0] for k in g)
        if all(PLANTE.search(k) for k in n):
            out.append((*g[0], "plante", n.most_common(1)[0][0], len(g)))
        else:
            out.append((*min(g), "en l'air", ", ".join("%s %d" % (k.split(":")[1], c) for k, c in n.most_common(4)), len(g)))
    for i, e in enumerate(noms):                                       # pièces longues et choses pendues
        nom, _, r = e.partition("[")
        pr = dict(q.split("=") for q in r.rstrip("]").split(",")) if r else {}
        b = bouts(nom, pr)
        pend = bool(PEND.search(nom)) or nom.endswith("lantern") and pr.get("hanging") == "true"
        if not b and not pend or pr.get("case", "0") != "0" or pr.get("partie", "0") not in ("0", "haut"):
            continue
        for y, z, x in np.argwhere(a == i).tolist():
            if vu[y, z, x] == 2 or not (0 < z < 511 and 0 < x < 511 and 0 < y < H - 1):
                continue
            if pend:
                j = a[y + 1, z, x]
                if not (T[j] and _colle(i, j, 0, 1, P, R, S, L)):
                    out.append((y, z, x, "pend à rien", nom, 1))
                continue
            for p, sorte in b:
                if _contact(a, noms, F, y, z, x, p, 3 if sorte != "poutre" else 8 if "treillis" in nom else 5) is None and (sorte != "bout" or not fer_tordu(a, noms, F, y, z, x, p)):
                    out.append((y, z, x, DIRE[sorte], nom, 1))
    return out


def grouper(l, poses, pas=6):
    """Défauts rassemblés par endroit et par sorte, avec le nom du bâtiment."""
    g = []
    for d in sorted(l, key=lambda q: (q[3], q[0], q[2], q[1])):
        for k in reversed(g):
            if k["sorte"] == d[3] and any(abs(d[0] - q[0]) <= pas and abs(d[1] - q[1]) <= pas and abs(d[2] - q[2]) <= pas for q in k["l"][-40:]):
                k["l"].append(d)
                break
            if k["sorte"] != d[3] or d[0] - k["l"][-1][0] > 60:
                g.append({"sorte": d[3], "l": [d]})
                break
        else:
            g.append({"sorte": d[3], "l": [d]})
    B = []
    for p in poses:
        t = p["taille"]
        w, d = (t[0], t[2]) if p.get("quarts", 0) % 2 == 0 else (t[2], t[0])
        B.append((p["nom"], p["x"], p["y"], p["z"], w, t[1], d))
    for k in g:
        x, y, z = k["l"][0][:3]
        c = [b for b in B if b[1] - 1 <= x <= b[1] + b[4] + 1 and b[3] - 1 <= z <= b[3] + b[6] + 1 and b[2] - 60 <= y <= b[2] + b[5] + 2]
        k["lieu"] = min(c, key=lambda b: b[4] * b[6])[0] if c else "?"
    return g


_F = None


def _une(a):
    """Une région, dans un des programmes lancés côte à côte."""
    global _F
    sys.path.insert(0, str(Path(a[0]).parent))
    import carte_monde as cm
    _F = _F or Formes()
    _F.inconnus.clear()
    return region(cm, a[1], _F), dict(_F.inconnus)


def accroches(cm, monde, poses, fichier=None, regions=None):
    fs = [f for f in sorted((Path(monde) / "region").glob("r.*.mca")) if not regions or f.name[2:-4] in regions]
    n = int(os.environ.get("FILS", "4" if os.environ.get("CI") else "1"))
    l, inconnus = [], Counter()
    with mp.get_context("fork").Pool(n) as p:
        for q, k in p.imap_unordered(_une, [(cm.__file__, f) for f in fs]):
            l += q
            inconnus.update(k)
    g = grouper([q for q in l if q[3] != "plante"], poses)
    if fichier:
        Path(fichier).write_text(json.dumps([{"sorte": k["sorte"], "lieu": k["lieu"], "l": k["l"]} for k in g], ensure_ascii=False), encoding="utf-8")
    n = Counter(k["sorte"] for k in g)
    graves = [k for k in g if k["sorte"] != DIRE["poutre"]]
    out = ["", "Accroches (ce qui pend, relie ou soutient) : %d point(s) à revoir ; %d poutre(s) cassée(s) finissent dans le vide (voulu sur une ruine), %d plante(s) sans appui" % (len(graves), n[DIRE["poutre"]], sum(q[3] == "plante" for q in l))]
    for k in sorted(graves, key=lambda k: -len(k["l"]))[:80]:
        x, y, z, s, m, t = k["l"][0]
        out.append("- %d %d %d : %s, %s%s (%s)" % (x, y, z, s, m.replace("heraliz_decors:", "").replace("minecraft:", ""), " x %d" % len(k["l"]) if len(k["l"]) > 1 else " (%d blocs)" % t if t > 1 else "", k["lieu"]))
    c = Counter()
    for f in (Path(monde) / "asseoir").glob("*.json"):
        c.update(json.loads(f.read_text(encoding="utf-8")))
    if c:
        out.append("  dernière passe (asseoir.py) : " + ", ".join("%s %d" % q for q in c.most_common()))
    if inconnus:
        out.append("  formes inconnues (tenues pour bonnes) : " + ", ".join(q.split(":")[1] for q, _ in inconnus.most_common(12)) + (" …" if len(inconnus) > 12 else ""))
    return out


def main():
    p = argparse.ArgumentParser(description="Accroches de l'île")
    p.add_argument("monde", type=Path)
    p.add_argument("--poses", type=Path, default=ICI / "sorties/poses.json")
    p.add_argument("--detail", type=Path)
    p.add_argument("--regions")
    o = p.parse_args()
    d = ICI.parents[1] if (ICI.parents[1] / "outils/carte_monde.py").exists() else Path("/home/user/HeraliZ-ServeurMain")
    sys.path.insert(0, str(d / "outils"))
    import carte_monde as cm
    print("\n".join(accroches(cm, o.monde, json.loads(o.poses.read_text(encoding="utf-8")) if o.poses.exists() else [], o.detail, o.regions and o.regions.split(","))))


if __name__ == "__main__":
    main()
