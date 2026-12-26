"""Preuve « aucune trace sur la carte » (cargo en mer, 26/12) : relit les fichiers de région d'un serveur et les compare, case par case, à la carte livrée, autour de chaque mouillage du cargo.
LECTURE SEULE des deux côtés.
    python outils/preuve_carte.py <dossier du monde> <carte.zip> [cargo_mouillages.json]      code de sortie 1 si une case du navire a changé
Appelé par outils/jeu_essai.py (option « preuve ») après un enregistrement forcé, une coupure brutale, un arrêt normal, un départ normal.
Deux zones : la boîte du navire (112 × 34 × 20 cases : 0 différence exigée, et aucun bloc avec contenu), et ses tronçons entiers plus un de marge (le reste de la mer : ce qui y change est listé ; des
algues qui poussent toutes seules sont normales). Un tronçon de la carte livrée qui manque sur le serveur compte comme une trace."""
import gzip
import json
import sys
import zipfile
import zlib
from collections import Counter
from pathlib import Path

import numpy as np

RACINE = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(RACINE / "outils"), str(RACINE / "outils" / "ile")]
import carte_monde as CM  # noqa: E402
from comparer_cartes import sections  # noqa: E402

MOUILLAGES = RACINE / "modules/evenements/src/serveur/resources/heraliz_evenements/cargo_mouillages.json"
NIVEAU, OX, OY, OZ, NX, NY, NZ = 63, -56, -8, -10, 112, 34, 20           # boîte du navire (outils/cargo/grille.py, Coque.java)
POUSSE = ("minecraft:kelp", "minecraft:kelp_plant", "minecraft:seagrass", "minecraft:tall_seagrass")


def boite(m):
    """Boîte du navire à ce mouillage, dans le monde (bornes comprises) : même calcul que Coque.versMonde."""
    def monde(x, z):
        q = m["cap"] // 90 % 4
        return [(m["x"] + x, m["z"] + z), (m["x"] - z - 1, m["z"] + x), (m["x"] - x - 1, m["z"] - z - 1), (m["x"] + z, m["z"] - x - 1)][q]
    a, b = monde(OX, OZ), monde(OX + NX - 1, OZ + NZ - 1)
    return min(a[0], b[0]), NIVEAU + OY, min(a[1], b[1]), max(a[0], b[0]), NIVEAU + OY + NY - 1, max(a[1], b[1])


def troncon(brut, cx, cz):
    """Volume (320, 16, 16) de noms de blocs (numéros) et leur table, ou None ; brut : octets du fichier de région."""
    if not brut or len(brut) < 8192:
        return None
    i = 4 * ((cz & 31) * 32 + (cx & 31))
    o = int.from_bytes(brut[i:i + 3], "big") * 4096
    if not o:
        return None
    n, c = int.from_bytes(brut[o:o + 4], "big"), brut[o + 4]
    d = brut[o + 5:o + 4 + n]
    nbt = zlib.decompress(d) if c == 2 else gzip.decompress(d) if c == 1 else d
    q = sections(nbt)
    noms, W = {"minecraft:air": 0}, np.zeros((320, 16, 16), np.int32)
    for s in q["s"]:
        if s["p"] and s["Y"] is not None and 0 <= s["Y"] < 20:
            t = np.array([noms.setdefault(p, len(noms)) for p in s["p"]], np.int32)
            y = s["Y"] * 16
            W[y:y + 16] = t[CM.indices(s["d"], len(t), 4096, 4)].reshape(16, 16, 16) if s["d"] is not None and len(t) > 1 else t[0]
    return W, list(noms), nbt.count(b"heraliz_evenements:cargo_coque"), nbt


def comparer(monde, carte, mouillages=MOUILLAGES, dire=print):
    """Rend (cases du navire différentes, cases différentes ailleurs dans les tronçons, tronçons absents, lignes du compte rendu)."""
    monde, L = Path(monde), json.loads(Path(mouillages).read_text(encoding="utf-8"))
    z = zipfile.ZipFile(carte)
    noms = {n.rsplit("/", 1)[-1]: n for n in z.namelist() if "/region/" in "/" + n and "DIM" not in n and n.endswith(".mca")}
    cache, dedans, dehors, absents, lignes = {}, 0, 0, 0, []

    def region(cote, rx, rz):
        k = cote, rx, rz
        if k not in cache:
            f = "r.%d.%d.mca" % (rx, rz)
            if cote == "avant":
                cache[k] = z.read(noms[f]) if f in noms else b""
            else:
                p = monde / "region" / f
                cache[k] = p.read_bytes() if p.exists() else b""
        return cache[k]

    for m in L:
        x0, y0, z0, x1, y1, z1 = boite(m)
        a, b, trop, vus, traces = 0, 0, Counter(), 0, 0
        for cx in range((x0 >> 4) - 1, (x1 >> 4) + 2):
            for cz in range((z0 >> 4) - 1, (z1 >> 4) + 2):
                p, q = troncon(region("avant", cx >> 5, cz >> 5), cx, cz), troncon(region("apres", cx >> 5, cz >> 5), cx, cz)
                if p is None:                                         # hors de la carte livrée
                    absents += 1
                    continue
                if q is None:                                         # il y était : perdu ou effacé, c'est une trace
                    absents += 1
                    a += 1
                    trop["NAVIRE tronçon (%d, %d) absent du serveur" % (cx, cz)] += 1
                    continue
                vus += 1
                traces += q[2]
                T = {n: i for i, n in enumerate(p[1])}
                t = np.array([T.get(n, 100000 + i) for i, n in enumerate(q[1])])
                D = p[0] != t[q[0]]
                if not D.any():
                    continue
                M = np.zeros_like(D)
                ax, bx, az, bz = max(x0, cx * 16) - cx * 16, min(x1, cx * 16 + 15) - cx * 16, max(z0, cz * 16) - cz * 16, min(z1, cz * 16 + 15) - cz * 16
                if bx >= ax and bz >= az:
                    M[y0:y1 + 1, az:bz + 1, ax:bx + 1] = True
                a += int((D & M).sum())
                b += int((D & ~M).sum())
                for y, k, i in np.argwhere(D)[:4000]:
                    trop["%s%s -> %s" % ("NAVIRE " if M[y, k, i] else "", p[1][p[0][y, k, i]].split("[")[0], q[1][q[0][y, k, i]].split("[")[0])] += 1
        # un bloc du navire nommé quelque part dans ces tronçons, même hors de la boîte : une trace
        a += traces
        algues = sum(n for t, n in trop.items() if not t.startswith("NAVIRE") and any(p in t for p in POUSSE))
        dedans += a
        dehors += b - algues
        lignes.append("%s : %d case(s) du navire différente(s), %d ailleurs%s, %d tronçon(s) relus%s" % (
            m["nom"], a, b, " (dont %d d'algues qui poussent)" % algues if algues else "", vus, "" if not trop else " ; " + ", ".join("%s × %d" % t for t in trop.most_common(8))))
    for l in lignes:
        dire("[preuve]   " + l)
    return dedans, dehors, absents, lignes


def main():
    a, b, c, _ = comparer(*sys.argv[1:4])
    print("[preuve] %d case(s) du navire différente(s), %d ailleurs, %d tronçon(s) absent(s)" % (a, b, c))
    return 1 if a else 0


if __name__ == "__main__":
    sys.exit(main())
