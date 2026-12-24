"""Finitions du terrain fini, sans toucher au relief des terres (python bord.py : retouche terrain.npz sur place, les trois premières sans effet la deuxième fois ; python bord.py nappes : la dernière aussi, une seule fois) :
- bord_de_carte : au bord de la carte calculée (x ou z = ±2048), le fond de la mer rejoint y 26, le fond posé partout au-delà, en pente douce (sinon : un mur sous-marin tout droit) ;
- parois : la roche nue seulement sur de vraies parois, hautes de 4 blocs et d'un seul tenant ; un bout de marche isolé redevient de l'herbe, du sable ou de la neige ;
- pointes : la falaise avance de quelques blocs sous un bâtiment posé au bord (sinon l'aplanissement laisse un coin de terre carré dans l'eau) ;
- nappes : les taches du sol (sable tassé des dunes, terre et cendre de la zone morte, herbe sèche, mousse) ont des bords en courbe douce ; plus de petite plaque isolée, plus de case seule de sa matière."""
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage as nd

ICI = Path(__file__).resolve().parent
sys.path[:0] = [str(ICI.parent), str(ICI)]
import matieres as MA  # noqa: E402
import plan as PL  # noqa: E402

FOND, LARGE = 26, 185


def lisse(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)  # noqa: E704


def bord_de_carte(T):
    """Modifie h, mat et bio ; jamais la terre, ni à moins de 30 blocs de la plateforme, du labo ou de l'épave. Renvoie le nombre de colonnes changées."""
    h = T["h"]; N = h.shape[0]; mer = (T["eau"] == PL.MER) & (h < PL.MER); c = np.arange(N); b = np.minimum(c, N - 1 - c); D = np.minimum(b[:, None], b[None, :]).astype(np.float32)
    if (h[0][mer[0]] == FOND).all() and (h[:, 0][mer[:, 0]] == FOND).all(): return 0
    w = lisse(LARGE, 3, D) * lisse(2, 70, nd.distance_transform_edt(mer).astype(np.float32)); x = (c - N // 2).astype(np.float32)
    for q in PL.LIEUX:
        if q["genre"] in ("mer", "plage"): w *= lisse(q["r"] + 30, q["r"] + 95, np.hypot(x[None, :] - q["x"], x[:, None] - q["z"]))
    w = np.where(D < 2, 1.0, w) * mer; n = np.rint(h + (FOND - h) * w).astype(np.int16); k = int((n != h).sum()); h[:] = n
    T["mat"][(w > 0.6) & (n < 50)] = MA.SABLE; T["bio"][(w > 0.5) & (n < 42)] = 1
    return k


def parois(T, mini=24):
    """Codes « bord de falaise » remis à neuf. Renvoie (cases gardées, cases redevenues ordinaires)."""
    h, eau, m, bio = T["h"].astype(np.int32), T["eau"], T["mat"], T["bio"]; ys = np.where(eau > -90, np.maximum(h, eau), h)
    chute = h - nd.minimum_filter(ys, footprint=np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]])); terre = (eau < -90) & (h >= 62); C = np.ones((3, 3)); del ys
    lab, n = nd.label(terre & (chute >= 4), structure=C); t = np.bincount(lab.ravel()); t[0] = 0; vraie = (t >= mini)[lab]; del lab
    vraie |= terre & (chute >= 3) & nd.binary_dilation(vraie, C, iterations=2)                  # les bouts d'une paroi, où elle n'a plus que trois blocs
    corn = np.isin(m, (MA.CORNICHE_HERBE, MA.CORNICHE_HERBE_BRUNE, MA.CORNICHE_NEIGE, MA.CORNICHE_NEIGE_BRUNE, MA.CORNICHE_SABLE)); faux = corn & ~vraie
    base = np.where(bio == 14, MA.HERBE_MORTE, np.where(bio == 15, MA.HERBE_SECHE, MA.HERBE)).astype(np.uint8)
    base = np.where(np.isin(m, (MA.CORNICHE_NEIGE, MA.CORNICHE_NEIGE_BRUNE)), MA.NEIGE, np.where(m == MA.CORNICHE_SABLE, MA.SABLE, base)); m[faux] = base[faux]
    # la roche posée sur une pente raide, loin de toute vraie paroi : pente ordinaire elle aussi (en haute montagne, la roche reste)
    pres = nd.binary_dilation(vraie, C, iterations=2); seul = terre & ~pres & ((m == MA.GRES) | (np.isin(m, (MA.FALAISE, MA.ROCHE_BRUNE)) & (h < 62 + 78))); sable = np.isin(bio, (8, 9)); neige = np.isin(bio, (10, 11))
    base = np.where(neige, MA.NEIGE, np.where(sable, MA.SABLE, np.where(bio == 14, MA.HERBE_MORTE, np.where(bio == 15, MA.HERBE_SECHE, MA.HERBE)))).astype(np.uint8); m[seul] = base[seul]
    return int((corn & vraie).sum()), int(faux.sum() + seul.sum())


POINTES = [(1496.5, -1192.5, 14.5, 75)]                                  # x, z, rayon, hauteur : mirador nord-ouest de la prison


def pointes(T):
    """Arrondit la falaise sous ces points : dessus au niveau du plateau, bord de roche nue, une marche au pied. Renvoie le nombre de colonnes relevées."""
    n = 0; O = T["h"].shape[0] // 2
    for cx, cz, R, y in POINTES:
        k = int(R + 3); z, x = np.mgrid[int(cz) - k:int(cz) + k + 1, int(cx) - k:int(cx) + k + 1]; a = np.arctan2(z - cz, x - cx); d = np.hypot(x - cx, z - cz) + 0.7 * np.sin(5 * a + 1.3) + 0.5 * np.sin(9 * a + 0.4)
        s = np.s_[z[0, 0] + O:z[-1, 0] + O + 1, x[0, 0] + O:x[0, -1] + O + 1]; h, eau, m = T["h"][s], T["eau"][s], T["mat"][s]
        cible = np.where(d <= R - 1, y, np.where(d <= R, y - 9 + (x * 7 + z * 5) % 5, 0)); q = cible > h; n += int(q.sum())
        h[q] = cible[q]; T["n"][s][q] = 0; eau[q] = -99; T["bio"][s][q] = 4; T["foret"][s][q] = 0; T["essence"][s][q] = 0; m[q] = MA.FALAISE
        haut = h >= y; rim = haut & (nd.minimum_filter(np.where(eau > -90, eau, h), 5) < y - 2); rocher = np.isin(m, (MA.FALAISE, MA.ROCHE_BRUNE)); m[haut & ~rim & rocher & (d < R + 1)] = MA.HERBE; m[rim & q] = MA.FALAISE
    return n


DURS = (MA.GRES, MA.FALAISE, MA.ROCHE_BRUNE, MA.CORNICHE_HERBE, MA.CORNICHE_HERBE_BRUNE, MA.CORNICHE_NEIGE, MA.CORNICHE_NEIGE_BRUNE, MA.CORNICHE_SABLE, MA.GLACE)            # parois : jamais changées, jamais recopiées
MOUS = (MA.HERBE, MA.HERBE_SECHE, MA.TERRE, MA.GRAVIER, MA.SABLE, MA.SABLE_TASSE, MA.HERBE_MORTE, MA.MOUSSE)
VOISINES = [(a, b) for a in (-1, 0, 1) for b in (-1, 0, 1) if a or b]


def seules(m, terre, mini=1):
    """Cases seules de leur matière, ou par deux (mini=1), hors parois."""
    k = np.zeros(m.shape, np.uint8)
    for q in VOISINES: k += np.roll(m, q, (0, 1)) == m
    return (k <= mini) & terre & ~np.isin(m, DURS)


def sans_case_seule(m, terre, tours=4):
    """Une case de sol seule de sa matière, ou par deux (un carré de sable dans l'herbe), prend celle de la majorité de ses voisines ; idée de l'équipe maritime."""
    for _ in range(tours):
        z, x = np.nonzero(seules(m, terre))
        if not len(z): break
        n = np.stack([m[(z - a) % m.shape[0], (x - b) % m.shape[1]] for a, b in VOISINES], 1); bon = ~np.isin(n, DURS) & np.stack([terre[(z - a) % m.shape[0], (x - b) % m.shape[1]] for a, b in VOISINES], 1)
        v = ((n[:, :, None] == n[:, None, :]) & bon[:, None, :]).sum(2) * bon; k = v.max(1) > 0; m[z[k], x[k]] = n[np.arange(len(z)), v.argmax(1)][k]
    return m


def nappes(T, crat=None, grande=700, petite=120):
    """Bords des taches en courbe douce, petites plaques et cases seules absorbées par la matière du tour. Jamais le relief, ni les parois et leurs pieds, les berges, les cratères ; Vertigny et le
    barrage gardent leur sol. crat : creux des cratères (0..1). Renvoie (cases changées, cases seules ou par deux avant, après)."""
    f32 = np.float32; m, bio, terre = T["mat"], T["bio"], T["eau"] < -90; N = m.shape[0]; O = N // 2; av = m.copy(); c = np.arange(N, dtype=f32) - O; avant = int(seules(m, terre).sum())
    libre = nd.distance_transform_edt(terre) > 7; libre &= ~nd.binary_dilation(np.isin(m, DURS + (MA.ROCHE, MA.GALETS, MA.NEIGE)) & terre, np.ones((3, 3)), iterations=3)
    if crat is not None: libre &= ~nd.binary_dilation(np.asarray(crat) > 0.02, iterations=3)
    for q in PL.ZONES:
        if q["id"] in ("vertigny", "barrage"): libre &= np.hypot(c[None, :] - q["x"], c[:, None] - q["z"]) > q["r"] + 40
    for q in PL.LIEUX:
        if q["id"] in ("vertigny", "barrage"): libre &= np.hypot(c[None, :] - q["x"], c[:, None] - q["z"]) > q["r"] + 40
    # lisières : la matière la plus présente alentour (3 blocs environ)
    best, qui = np.zeros((N, N), f32), m.copy()
    for k in MOUS: s = nd.gaussian_filter((m == k).astype(f32), 3.2, truncate=2.5); p = s > best; best[p] = s[p]; qui[p] = k
    m[libre] = qui[libre]; del best, qui, s, p
    # petites plaques : la matière du tour
    for _ in range(3):
        chg = 0
        for k in MOUS:
            lab, n = nd.label(m == k); t = np.bincount(lab.ravel(), minlength=n + 1); lim = grande if k in (MA.SABLE, MA.SABLE_TASSE) else petite
            for i, b in enumerate(nd.find_objects(lab), 1):
                if b is None or t[i] >= lim: continue
                b = tuple(slice(max(0, w.start - 1), w.stop + 1) for w in b); z = lab[b] == i
                if not libre[b][z].all(): continue
                v = m[b][nd.binary_dilation(z) & ~z]; v = v[np.isin(v, MOUS)]
                if len(v): m[b][z] = np.bincount(v).argmax(); chg += 1
        if not chg: break
    sans_case_seule(m, terre)
    # couleur de l'herbe : le biome de la case de même matière la plus proche qui n'a pas changé
    ch = m != av
    for k in np.unique(m[ch]):
        q = ch & (m == k); _, (i, j) = nd.distance_transform_edt(ch | (m != k), return_indices=True); bio[q] = bio[i[q], j[q]]; del i, j
    return int(ch.sum()), avant, int(seules(m, terre).sum())


if __name__ == "__main__":
    q = np.load(ICI / "terrain.npz"); T = {k: q[k].copy() for k in q.files}; av = T["h"].copy(); k = bord_de_carte(T); print(k, "colonnes changées ; terres intactes :", bool((T["h"][T["eau"] < -90] == av[T["eau"] < -90]).all()))
    for nom, l in (("nord", T["h"][0]), ("sud", T["h"][-1]), ("ouest", T["h"][:, 0]), ("est", T["h"][:, -1])): print("  bord", nom, "hauteurs", np.unique(l)[:6])
    a, f_ = parois(T); print("bords de paroi gardés :", a, "; morceaux isolés rendus à la pente :", f_); c = 0
    p = pointes(T); print("pointes de falaise :", p, "colonnes relevées")
    if "nappes" in sys.argv:
        r = ICI / "cache/relief/crat.npy"; c, d, e = nappes(T, np.load(r, mmap_mode="r") if r.exists() else None); print("sol : cases changées", c, "; cases seules ou par deux :", d, "->", e)
    if k or f_ or c or p: np.savez_compressed(ICI / "terrain.npz", **T)
