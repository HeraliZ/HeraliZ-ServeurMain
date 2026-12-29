"""Contrôle des villes reprises, après « assembler.py regions » : les blocs écrits dans sorties/monde/region sont-ils bien ceux de l'ancienne carte ?

  python anciennes/controler.py [ville…] [--ou] [--quoi=mot]     (sans nom : toutes les villes dont les régions sont écrites ; --ou : où sont les différences)
  python anciennes/controler.py --en-l-air [lieu…] [--ou]        (après « plan », sans région : les amas de blocs qui ne tiennent à rien, par lieu ;
                                                                  sans ville entière reprise : autour de chaque ancien bâtiment posé un par un)

Pour chaque colonne reprise, chaque bloc bâti de l'ancienne carte (murs, toits, rues, objets, meubles) est comparé au bloc écrit à la même place (décalée de dx, dy, dz).
Ne sont pas comptés : les anciens arbres en blocs et l'ancienne voie ferrée (retirés exprès), la neige ajoutée ou retirée, les meubles dont le niveau a été relevé.
"""
import gzip
import sys
import zlib
from collections import Counter
from pathlib import Path

import numpy as np

ICI = Path(__file__).resolve().parent
ILE = ICI.parent
sys.path[:0] = [str(ILE), str(ICI)]
import comparer_cartes as CC  # noqa: E402
import greffer as G  # noqa: E402
import lire  # noqa: E402

CM = CC.CM

MONDE = ILE / "sorties" / "monde" / "region"


def region(rx, rz, idx):
    """Blocs [384, 512, 512] d'une région écrite, ou None si elle ne l'est pas."""
    f = MONDE / ("r.%d.%d.mca" % (rx, rz))
    if not f.exists():
        return None
    b = f.read_bytes()
    W = np.zeros((384, 512, 512), np.uint16)
    for i in range(1024):
        o = int.from_bytes(b[4 * i:4 * i + 3], "big") * 4096
        if not o:
            continue
        n, c = int.from_bytes(b[o:o + 4], "big"), b[o + 4]
        d = b[o + 5:o + 4 + n]
        q = CC.sections(zlib.decompress(d) if c == 2 else gzip.decompress(d) if c == 1 else d)
        cx, cz = q["x"] % 32, q["z"] % 32
        for s in q["s"]:
            if s["p"] and -4 <= s["Y"] < 20:
                t = np.array([idx.setdefault(p, len(idx)) for p in s["p"]], np.uint16)
                y = (s["Y"] + 4) * 16
                W[y:y + 16, cz * 16:cz * 16 + 16, cx * 16:cx * 16 + 16] = t[CM.indices(s["d"], len(t), 4096, 4)].reshape(16, 16, 16) if s["d"] is not None and len(t) > 1 else t[0]
    return W


def une(nom):
    """(blocs comparés, identiques état compris, même bloc mais état différent, différents, {(ancien, écrit): nombre}) ou None si les régions manquent."""
    v, F = G.VILLES[nom], G.empreinte(nom)
    if not F.any():
        return None
    x0, z0, x1, z1 = v["boite"]
    X0, Z0 = x0 + v["dx"], z0 + v["dz"]
    idx = {"minecraft:air": 0}
    N = np.zeros((384, z1 - z0, x1 - x0), np.uint16)
    for rx in range(X0 >> 9, ((X0 + x1 - x0 - 1) >> 9) + 1):
        for rz in range(Z0 >> 9, ((Z0 + z1 - z0 - 1) >> 9) + 1):
            ax, az, bx, bz = max(X0, rx * 512), max(Z0, rz * 512), min(X0 + x1 - x0, rx * 512 + 512), min(Z0 + z1 - z0, rz * 512 + 512)
            if not F[az - Z0:bz - Z0, ax - X0:bx - X0].any():
                continue
            R = region(rx, rz, idx)
            if R is None:
                return None
            N[:, az - Z0:bz - Z0, ax - X0:bx - X0] = R[:, az - rz * 512:bz - rz * 512, ax - rx * 512:bx - rx * 512]
    A, noms = lire.boite(x0, z0, x1, z1)
    cl = np.array([lire.classe(n) for n in noms], np.uint8)
    D = G.donnees(nom)
    base = D["base"].astype(np.int32)
    dy = v["dy"]
    Y = np.arange(384)[:, None, None] - 64
    garde = (cl[A] == lire.C_BATI) & F[None] & (Y > base[None])        # ce que la greffe emporte : le bâti au-dessus du sol
    garde &= (Y + dy >= -64) & (Y + dy < 320)
    ys, zs, xs = np.nonzero(garde)
    a = np.array(noms, object)[A[ys, zs, xs]]
    b = np.array(list(idx), object)[N[ys + dy, zs, xs]]
    nu = lambda t: np.array([q.split("[")[0] for q in t], object)  # noqa: E731
    pareil = a == b
    an, bn = nu(a), nu(b)
    meme = (an == bn) & ~pareil
    autre = ~pareil & ~meme
    voulu = np.array([q.startswith("heraliz_loot:") and r.startswith("heraliz_loot:") or r in ("heraliz_quetes:recycleur_carte", "heraliz_quetes:recycleur_carte_partie")
                      or q in ("minecraft:snow", "minecraft:ice", "minecraft:packed_ice", "minecraft:powder_snow") for q, r in zip(an[autre], bn[autre])], bool)
    voulu |= G._E["bord_" + nom][zs[autre], xs[autre]] & (bn[autre] == "minecraft:air")      # bord de toit d'un bâtiment non repris, au-dessus d'une rue gardée
    c = Counter(zip(an[autre][~voulu].tolist(), bn[autre][~voulu].tolist()))
    if "--ou" in sys.argv:                                              # où sont les différences (coordonnées de la nouvelle île)
        quoi = [q[7:] for q in sys.argv if q.startswith("--quoi=")]         # --quoi=tole : seulement les blocs dont le nom contient ce mot
        i = np.flatnonzero(autre)[~voulu]
        i = [k for k in i if not quoi or quoi[0] in a[k]][:40 if quoi else 12]
        for k in i:
            print("   %s -> %s en %d %d %d (sol de la ville à y %d)" % (a[k], b[k], xs[k] + X0, ys[k] - 64 + dy, zs[k] + Z0, base[zs[k], xs[k]] + dy))
    return len(a), int(pareil.sum()), int(meme.sum()), int(autre.sum()) - int(voulu.sum()), int(voulu.sum()), c


def en_l_air(nom, P, AS, ou=False):
    """Amas de blocs qui ne tiennent à rien dans l'emprise d'une ville reprise, comptés sur le plan (aucune région à écrire) : la zone est construite comme pour une
    région (blocs, raccords, dernière passe), puis tout ce qui se touche, même en diagonale, est groupé ; un amas tient s'il touche le sol, l'eau ou le bord de la
    fenêtre. Les arbres modelés (leurs cases ne se touchent pas toutes) et les lumières invisibles ne comptent pas, ni comme amas ni comme appui.
    Rend (amas, blocs, {bloc: nombre}, [(x, y, z, blocs, noms)])."""
    import accroches as AC
    import asseoir
    from scipy import ndimage as nd
    B = AS.B
    M = 6
    if isinstance(nom, tuple):                                          # (x0, z0, masque) : les emprises des anciens bâtiments d'un lieu
        X0, Z0, F = nom[0] - M, nom[1] - M, nom[2]
    else:
        v, F = G.VILLES[nom], G.empreinte(nom)
        if not F.any():
            return None
        X0, Z0 = v["boite"][0] + v["dx"] - M, v["boite"][1] + v["dz"] - M
    L, D = F.shape[1] + 2 * M, F.shape[0] + 2 * M
    anc = []
    A, _ = AS.zone(P, X0, Z0, L, D, anciens=anc)
    B.raccorder(A, X0, Z0)
    AS.finitions(A)
    a = np.array(A, np.int32)
    del A
    asseoir.asseoir(a, B.NOMS, B.ID, anc[0] if anc else None)
    h = P["T"]["h"][Z0 + 2048:Z0 + 2048 + D, X0 + 2048:X0 + 2048 + L].astype(np.int32) + 64
    y0 = max(0, int(h.min()) - 1)
    y1 = int(np.flatnonzero((a != 0).any(axis=(1, 2)))[-1]) + 2
    a = a[y0:y1]
    noms = [q or "minecraft:air" for q in B.NOMS]
    vide = np.array([q.split("[")[0] in AC.AIR or ":arbre_" in q for q in noms])
    eau = np.array([q.split("[")[0] == "minecraft:water" for q in noms])
    plein = ~vide[a]
    lab, n = nd.label(plein, structure=np.ones((3, 3, 3)))
    Y = np.arange(y0, y1)[:, None, None]
    tenu = np.zeros(n + 1, bool)
    tenu[np.unique(lab[plein & ((Y <= h[None] + 1) | eau[a])])] = True
    for bord in (lab[:, 0], lab[:, -1], lab[:, :, 0], lab[:, :, -1]):
        tenu[np.unique(bord)] = True
    Fm = np.zeros((D, L), bool)
    Fm[M:-M, M:-M] = F
    Fm = nd.binary_dilation(Fm, iterations=3)
    ys, zs, xs = np.nonzero(plein & ~tenu[lab] & Fm[None])
    if not len(ys):
        return 0, 0, Counter(), []
    l = lab[ys, zs, xs]
    u, inv, nb = np.unique(l, return_inverse=True, return_counts=True)
    c = Counter(noms[i].split("[")[0].split(":")[1] for i in a[ys, zs, xs].tolist())
    ex = []
    if ou:
        for k in np.argsort(-nb)[:12]:
            i = np.flatnonzero(inv == k)
            ex.append((int(xs[i].mean()) + X0, int(ys[i].min()) + y0 - 64, int(zs[i].mean()) + Z0, int(nb[k]),
                       ", ".join("%s %d" % q for q in Counter(noms[j].split("[")[0].split(":")[1] for j in a[ys[i], zs[i], xs[i]].tolist()).most_common(3))))
    return len(u), len(ys), c, ex


def tout_en_l_air(villes, ou=False):
    sys.path.insert(0, str(ILE / "villes"))
    import assembler as AS
    P = AS.charger_plan()
    ta = tb = 0
    lieux = {}
    if not G.VILLES or any(q not in G.VILLES for q in villes):          # anciens bâtiments posés un par un (29/12) : par lieu, leurs emprises et 3 cases autour
        AS.R.charger()
        import essai_lieux
        for p in P["poses"]:
            if p["nom"].startswith("ancien_"):
                lieux.setdefault(essai_lieux.lieu_de(p), []).append(p)
        cibles = []
        for l in sorted(lieux):
            if villes and l not in villes:
                continue
            ps = lieux[l]
            x0, z0 = min(p["x"] for p in ps), min(p["z"] for p in ps)
            F = np.zeros((max(p["z"] + p["p"] for p in ps) - z0, max(p["x"] + p["l"] for p in ps) - x0), bool)
            for p in ps:
                F[p["z"] - z0:p["z"] - z0 + p["p"], p["x"] - x0:p["x"] - x0 + p["l"]] = True
            cibles.append((l, (x0, z0, F)))
    else:
        cibles = [(q, q) for q in villes or list(G.VILLES)]
    for nom, quoi in cibles:
        r = en_l_air(quoi, P, AS, ou)
        if r is None:
            continue
        ta, tb = ta + r[0], tb + r[1]
        print("%-16s %4d amas en l'air, %5d blocs%s" % (nom, r[0], r[1], " : " + ", ".join("%s %d" % q for q in r[2].most_common(6)) if r[1] else ""), flush=True)
        for x, y, z, k, quoi in r[3]:
            print("      %d %d %d : %d bloc(s), %s" % (x, y, z, k, quoi))
    print("TOTAL %d amas en l'air, %d blocs" % (ta, tb))


if __name__ == "__main__":
    if "--en-l-air" in sys.argv:
        tout_en_l_air([q for q in sys.argv[1:] if not q.startswith("--")], "--ou" in sys.argv)
        sys.exit(0)
    tout = [0, 0, 0, 0, 0]
    for nom in [q for q in sys.argv[1:] if not q.startswith("--")] or list(G.VILLES):
        r = une(nom)
        if r is None:
            if sys.argv[1:]:
                print("%-16s régions pas écrites" % nom)
            continue
        n, p, m, a, w, c = r
        tout = [t + q for t, q in zip(tout, (n, p, m, a, w))]
        print("%-16s %8d blocs bâtis comparés : %8d identiques (%.2f %%), %6d même bloc tourné ou raccordé autrement, %5d changés exprès (butin relevé, recycleur, neige, bord de toit sans bâtiment), %5d différents"
              % (nom, n, p, 100 * p / max(1, n), m, w, a) + ("" if not a else " : " + ", ".join("%s -> %s × %d" % (k[0].split(":")[1], k[1].split(":")[1], q) for k, q in c.most_common(5))), flush=True)
    if tout[0]:
        print("TOTAL %d blocs comparés, %d identiques (%.2f %%), %d autrement raccordés, %d changés exprès, %d différents" % (tout[0], tout[1], 100 * tout[1] / tout[0], tout[2], tout[4], tout[3]))
