"""Finitions du terrain fini (python bord.py : retouche terrain.npz sur place, sans effet la deuxième fois ; python bord.py onduler nappes : les deux dernières aussi, une seule fois ; sortie=cache/essai.npz : sans toucher à terrain.npz) :
- bord_de_carte : au bord de la carte calculée (x ou z = ±2048), le fond de la mer rejoint y 26, le fond posé partout au-delà, en pente douce (sinon : un mur sous-marin tout droit) ;
- parois : la roche nue seulement sur de vraies parois, hautes de 4 blocs et d'un seul tenant ; un bout de marche isolé redevient de l'herbe, du sable ou de la neige ;
- combler : les trous à murs droits que le calcul avait laissés sur les plateaux sont rebouchés, au niveau de leurs bords ;
- pointes : la falaise avance de quelques blocs sous un bâtiment posé au bord (sinon l'aplanissement laisse un coin de terre carré dans l'eau) ;
- onduler : une côte ou un ruisseau tout droit sur 26 blocs et plus (la source d'un ruisseau sur du plat ressemblait à un canal) prend des courbes, loin de ce qui est posé (après un plan : python voies.py plan, puis python bord.py onduler) ;
- cotes : deux côtes en arc de cercle parfait (silo, plage de la radio) deviennent irrégulières, sans toucher à ce qui est posé (python bord.py cotes, une seule fois : fait le 24/12) ;
- nappes : les taches du sol (sable tassé des dunes, terre et cendre de la zone morte, herbe sèche, mousse) ont des bords en courbe douce ; plus de petite plaque isolée, plus de case seule de sa matière."""
import heapq
import sys
from pathlib import Path

import numpy as np
from numba import njit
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


DURS = (MA.GRES, MA.FALAISE, MA.ROCHE_BRUNE, MA.CORNICHE_HERBE, MA.CORNICHE_HERBE_BRUNE, MA.CORNICHE_NEIGE, MA.CORNICHE_NEIGE_BRUNE, MA.CORNICHE_SABLE, MA.GLACE)            # parois : jamais changées, jamais recopiées
MOUS = (MA.HERBE, MA.HERBE_SECHE, MA.TERRE, MA.GRAVIER, MA.SABLE, MA.SABLE_TASSE, MA.HERBE_MORTE, MA.MOUSSE)
@njit(cache=True)
def remplir(s, mer):
    """Niveau où l'eau déborderait de chaque creux (parcours du plus bas au plus haut depuis la mer et les bords)."""
    H, W = s.shape; f = np.full((H, W), np.float32(1e9)); vu = np.zeros((H, W), np.uint8); t = [(np.float32(0.0), 0, 0)]; t.pop()
    for i in range(H):
        for j in range(W):
            if mer[i, j] or i == 0 or j == 0 or i == H - 1 or j == W - 1: f[i, j] = s[i, j]; vu[i, j] = 1; heapq.heappush(t, (s[i, j], i, j))
    while t:
        v, i, j = heapq.heappop(t)
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            p, q = i + a, j + b
            if 0 <= p < H and 0 <= q < W and not vu[p, q]: vu[p, q] = 1; f[p, q] = max(v, s[p, q]); heapq.heappush(t, (f[p, q], p, q))
    return f


@njit(cache=True)
def monter(S, m):
    """Cases atteintes en partant du creux et en ne faisant que monter (ou rester à plat) : l'intérieur jusqu'à la crête, jamais le versant d'en face."""
    H, W = S.shape; o = m.copy(); t = [(int(i), int(j)) for i, j in zip(*np.nonzero(m))]
    while t:
        i, j = t.pop()
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            p, q = i + a, j + b
            if 0 <= p < H and 0 <= q < W and not o[p, q] and S[p, q] >= S[i, j] - 0.13: o[p, q] = True; t.append((p, q))
    return o


def creux(T):
    """Creux fermés et secs : [(profondeur, cases, z, x, tranches, masque)], du plus profond au moins profond."""
    h, eau = T["h"], T["eau"]; e = eau > -90; s = np.where(e, np.maximum(h, eau), h).astype(np.float32) + np.where(e, 0, T["n"]) / np.float32(8)
    p = remplir(s, (eau == PL.MER) & (h < PL.MER)) - s; lab, k = nd.label(p > 0.9); l = []
    for i, b in enumerate(nd.find_objects(lab), 1):
        q = lab[b] == i; d = float(p[b][q].max())
        if d < 3.5 or (e[b] & q).any(): continue
        z, x = np.argwhere(q & (p[b] == d))[0]; l.append((d, int(q.sum()), int(z) + b[0].start, int(x) + b[1].start, b, q))
    return sorted(l, key=lambda t: -t[0])


def combler(T, profond=6.5):
    """Rebouche les trous à murs droits que le calcul des vallées a laissés sur les plateaux (sommet près de l'observatoire : 73 blocs) et les petits puits de la côte : le sol reprend le niveau des bords, en pente
    douce ; les grandes cuvettes naturelles restent. Renvoie [(x, z, profondeur, cases du creux)]."""
    N = T["h"].shape[0]; O = N // 2; faits = []
    for _ in range(3):
        l = [c for c in creux(T) if c[0] > profond or (c[0] > 4.5 and c[1] < 500) or c[1] < 60]
        if not l: break
        for prof, cases, z, x, b, masque in l:
            r = int(nd.distance_transform_edt(np.pad(masque, 1)).max()) + 5; M = 2 * r + 24; s = tuple(slice(max(0, w.start - M), min(N, w.stop + M)) for w in b); h, n, m = T["h"][s], T["n"][s], T["mat"][s]
            S = np.where(T["eau"][s] > -90, np.maximum(h, T["eau"][s]), h + n / 8.0); a, c = np.mgrid[-r:r + 1, -r:r + 1]; D = a * a + c * c <= r * r + r
            P = np.pad(S, r, mode="edge"); F = nd.minimum_filter(nd.maximum_filter(P, footprint=D), footprint=D)[r:-r, r:-r]; dedans = np.zeros(S.shape, bool); dedans[b[0].start - s[0].start:b[0].stop - s[0].start, b[1].start - s[1].start:b[1].stop - s[1].start] = masque
            lab, _k = nd.label((F - S > 0.6) & monter(S, dedans)); R = lab == lab[z - s[0].start, x - s[1].start]
            di = nd.distance_transform_edt(R); w = lisse(0, 5, di); G = nd.gaussian_filter(F, 3.0); neuf = np.maximum(S, F + (np.minimum(G, F + 1.5) - F) * w); e = np.rint(neuf * 8).astype(int); R &= T["eau"][s] < -90
            h[R] = (e // 8)[R]; n[R] = (e % 8)[R]; ys = np.where(T["eau"][s] > -90, np.maximum(h, T["eau"][s]), h); chute = h - nd.minimum_filter(ys, footprint=np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]])); tour = nd.binary_dilation(R, np.ones((3, 3)), iterations=7) & ~R; mous = tour & np.isin(m, MOUS + (MA.NEIGE,)) & (S > np.median(S[tour]) - 4)
            mt = np.bincount(m[mous]).argmax() if mous.any() else MA.HERBE; dur = R & (np.isin(m, DURS + (MA.ROCHE, MA.GRAVIER, MA.GALETS)) | (mt == MA.NEIGE)); m[dur] = mt; m[nd.binary_dilation(R, np.ones((3, 3)), iterations=5) & np.isin(m, DURS) & (chute < 3) & (T["eau"][s] < -90)] = mt          # l'ancien mur du trou n'est plus un mur
            if mt == MA.NEIGE and mous.any():
                p = np.argwhere(mous & (m == mt))[0]; T["foret"][s][R] = 0; T["essence"][s][R] = 0; T["bio"][s][R] = T["bio"][s][p[0], p[1]]
            faits.append((x - O, z - O, round(prof, 1), cases))
    return faits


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


def droites(T, mini=26):
    """Bords d'eau qui restent sur la même ligne : [(sens, ligne, début, fin)] ; sens 0 : nord-sud (x fixe), 1 : est-ouest (z fixe)."""
    e = T["eau"] > -90; l = []
    for sens in (0, 1):
        a = e if sens == 0 else e.T; d = a[:, 1:] != a[:, :-1]
        for k in np.flatnonzero(d.sum(0) >= mini):
            q = np.flatnonzero(np.diff(np.concatenate([[0], d[:, k].astype(np.int8), [0]]))); l += [(sens, int(k) + 1, int(u), int(v)) for u, v in zip(q[::2], q[1::2]) if v - u >= mini]
    return l


def filets(T):
    """Sources d'un bloc de large, presque droites (boîte trois fois et demie plus longue que large) : même forme que droites()."""
    e = (T["eau"] > -90) & (T["eau"] != PL.MER); lab, _ = nd.label(e & ~nd.binary_opening(e, np.ones((2, 2))), np.ones((3, 3))); l = []
    for b in nd.find_objects(lab):
        (a, c), (u, v) = ((w.start, w.stop) for w in b); H, L = c - a, v - u
        if max(H, L) >= 18 and max(H, L) >= 3.5 * min(H, L): l.append((0, (u + v) // 2, a, c) if H > L else (1, (a + c) // 2, u, v))
    return l


def relier(T, pris, loin=4.6):
    """Un filet d'eau coupé (deux bouts à moins de 5 blocs, ou qui ne se touchent que par un coin) redevient continu : cases d'eau en escalier entre les deux bouts, au niveau du plus bas."""
    h, eau, n = T["h"], T["eau"], 0
    for _ in range(12):
        e = (eau > -90) & (eau != PL.MER); lab, k = nd.label(e); t = np.bincount(lab.ravel()); fait = 0
        for c, b in enumerate(nd.find_objects(lab), 1):
            if t[c] > 4000 or b is None: continue
            s = tuple(slice(max(0, w.start - 6), w.stop + 6) for w in b); L = lab[s]; moi = L == c; autre = (eau[s] > -90) & ~moi
            if not autre.any(): continue
            d, (I, J) = nd.distance_transform_edt(~autre, return_indices=True); d = np.where(moi, d, 99); i, j = np.unravel_index(d.argmin(), d.shape)
            if d[i, j] > loin: continue
            p, q = int(I[i, j]), int(J[i, j]); E, H = eau[s], h[s]
            if abs(int(E[i, j]) - int(E[p, q])) > 2: continue
            nv = min(int(E[i, j]), int(E[p, q])); x, y = int(i), int(j); chemin = []
            while (x, y) != (p, q):
                if abs(p - x) > abs(q - y): x += 1 if p > x else -1
                else: y += 1 if q > y else -1
                chemin.append((x, y))
            chemin = [w for w in chemin if E[w] < -90]
            if not chemin or any(pris[s][w] or H[w] > nv + 4 for w in chemin): continue
            for w in chemin: E[w] = nv; H[w] = min(int(H[w]), nv - 1); T["n"][s][w] = 0; T["mat"][s][w] = T["mat"][s][i, j]; T["bio"][s][w] = T["bio"][s][i, j]
            fait += len(chemin)
        n += fait
        if not fait: break
    return n


def onduler(T, pris, graine=2412):
    """Donne des courbes aux côtes et aux ruisseaux tout droits : le terrain y est relu un peu à côté (5 blocs au plus), en vagues douces ; rien ne bouge à moins de 8 blocs d'une place prise (pris : tableau de
    vrai et faux). Renvoie [(sens, ligne, début, longueur)] en coordonnées du monde."""
    N = T["h"].shape[0]; O = N // 2; loin = nd.distance_transform_edt(~pris).astype(np.float32); faits = []; rg = np.random.default_rng(graine)
    for tour in range(3):
        l = droites(T) + (filets(T) if tour == 0 else [])
        if not l: break
        groupes = []                                                  # les deux rives d'un ruisseau, ou deux bouts d'une même côte : une seule vague
        for q in sorted(l, key=lambda t: t[2] - t[3]):
            for g in groupes:
                if g[0] == q[0] and abs(g[1] - q[1]) <= 8 and q[2] < g[3] + 12 and q[3] > g[2] - 12: g[2], g[3] = min(g[2], q[2]), max(g[3], q[3]); break
            else: groupes.append(list(q))
        for sens, k, u, v in groupes:
            a0, a1, b0, b1 = max(0, u - 45), min(N, v + 45), max(0, k - 60), min(N, k + 60); A, B = np.mgrid[a0:a1, b0:b1].astype(np.float32)      # A : le long de la ligne ; B : en travers
            t = np.arange(a0 - 80, a1 + 80); g = nd.gaussian_filter1d(rg.normal(size=len(t)), 9); g = g - nd.gaussian_filter1d(g, 40); g = np.clip(g / (np.abs(g[80:-80]).max() + 1e-6) * 1.25, -1, 1)[80:-80]
            tr = (slice(a0, a1), slice(b0, b1)); vue = (lambda M: M[tr]) if sens == 0 else (lambda M: M.T[tr])
            w = lisse(0, 16, np.minimum(A - (u - 30), (v + 30) - A)) * lisse(42, 12, np.abs(B - k)) * lisse(8, 24, vue(loin)); D = np.rint(5.0 * g[:, None] * w).astype(int); ii = A.astype(int); jj = np.clip(B.astype(int) + D, 0, N - 1)
            if not D.any(): continue
            for c in ("h", "n", "eau", "mat", "bio", "foret", "essence"): M = T[c] if sens == 0 else T[c].T; M[tr] = M[ii, jj].copy()
            faits.append(("nord-sud" if sens == 0 else "est-ouest", k - O, u - O, v - u))
    relier(T, pris)
    # une berge n'est jamais plus basse que l'eau qu'elle touche
    e = T["eau"] > -90; h, eau = T["h"], T["eau"]; haute = nd.maximum_filter(np.where(e, eau, -99), footprint=np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]])); q = ~e & (haute > h) & ~pris; h[q] = haute[q]; T["n"][q] = 0
    return faits


COTES_RONDES = (("silo", -1400, -860, 235, 15, 70.0, (-1480, -900, 220)), ("radio", 1230, 1330, 380, 16, 85.0, (1420, 1500, 240)))      # nom, centre x et z, demi-fenêtre, ampleur, longueur des vagues, cercle où elles agissent


def cotes(T, pris, sites=COTES_RONDES):
    """Casse les côtes en arc de cercle (elles se voyaient sur la carte des joueurs) : le terrain y est relu un peu à côté, 15 blocs au plus, en grandes vagues irrégulières. Rien ne bouge à moins de
    9 blocs d'une place prise (pris : tableau de vrai et faux), tout bouge à partir de 34. À ne faire qu'une fois, sur le terrain d'avant. Renvoie [(nom, décalage au plus en z, en x)]."""
    N = T["h"].shape[0]; O = N // 2; f32 = np.float32; faits = []; touche = np.zeros((N, N), bool)
    for nom, x, z, r, amp, lon, (u, v, c0) in sites:
        s = np.s_[z + O - r:z + O + r, x + O - r:x + O + r]; A, B = np.mgrid[s[0], s[1]]; loin = nd.distance_transform_edt(~pris[s]).astype(f32)

        def bruit(g):
            q = sum(a * nd.gaussian_filter(np.random.default_rng(g + k).normal(size=A.shape).astype(f32), lon / d) * (lon / d) for k, (a, d) in enumerate(((1.0, 4.4), (0.5, 9.0))))
            return q / (np.abs(q).max() + 1e-6)
        w = lisse(9, 34, loin) * lisse(c0, c0 - 45, np.hypot(A - v - O, B - u - O)); dz, dx = (1.5 * amp * bruit(g) * w for g in (71, 93))
        for tour in range(200):                                       # jamais de repli : là où deux cases voisines iraient relire presque la même (la falaise s'y répétait en damier), la vague s'aplatit
            (a1, a2), (a3, a4) = np.gradient(dz), np.gradient(dx); serre = (np.hypot(2 + a1 + a4, a2 - a3) - np.hypot(a1 - a4, a2 + a3)) / 2; large = (np.hypot(2 + a1 + a4, a2 - a3) + np.hypot(a1 - a4, a2 + a3)) / 2
            f = ((serre < 0.5) | (large > 1.6)) & (np.hypot(dz, dx) > 0.05)
            if not f.any(): break
            f = 1 - 0.12 * np.clip(nd.gaussian_filter(nd.maximum_filter(f, 9).astype(f32), 6) * 1.6, 0, 1); dz, dx = dz * f, dx * f
        U, W = A - A[0, 0] + dz, B - B[0, 0] + dx
        P, Q = (np.clip(np.rint(q).astype(int), 0, 2 * r - 1) for q in (U, W)); ici = (np.abs(dz) > 0.05) | (np.abs(dx) > 0.05); touche[s] |= ici; t = {k: T[k][s] for k in T}
        # pente douce, loin de l'eau : hauteur lue entre quatre cases, au huitième de bloc (relue case par case, elle se hachait en marches)
        y = t["h"] + t["n"] / f32(8); sec = nd.binary_erosion(t["eau"] < -90, np.ones((3, 3)), iterations=2, border_value=1); a0, b0 = (np.clip(np.floor(q).astype(int), 0, 2 * r - 2) for q in (U, W))
        C = [(a0 + i, b0 + j) for i in (0, 1) for j in (0, 1)]; H = np.stack([y[c] for c in C]); doux = ici & np.all([sec[c] for c in C], 0) & (np.ptp(H, axis=0) <= 4.5) & ~np.isin(t["mat"][P, Q], DURS)
        q = np.floor(nd.map_coordinates(y, [U, W], order=1, mode="nearest") * 8 + 0.5).astype(int)
        for k in T: t[k][:] = t[k][P, Q]
        t["h"][doux], t["n"][doux] = q[doux] >> 3, q[doux] & 7
        for _ in range(4):                                             # ni aiguille d'une case dans la mer, ni trou d'eau d'une case dans la côte
            mer = t["eau"] == PL.MER; k = nd.uniform_filter(mer.astype(f32), 3, mode="nearest") * 9; ote, met = ici & ~mer & (t["eau"] < -90) & (k > 5.5), ici & mer & (k < 3.5)
            if not (ote | met).any(): break
            i1, i2 = nd.distance_transform_edt(~(mer & ~met), return_distances=False, return_indices=True), nd.distance_transform_edt(mer | ote, return_distances=False, return_indices=True)
            for c in t: g = t[c].copy(); t[c][ote] = g[i1[0][ote], i1[1][ote]]; t[c][met] = g[i2[0][met], i2[1][met]]
        relier(t, pris[s]); m = sans_case_seule(t["mat"].copy(), t["eau"] < -90); t["mat"][ici] = m[ici]      # un ruisseau coupé par une vague est recousu ; plus de case de sol seule
        faits.append((nom, round(float(np.abs(dz).max()), 1), round(float(np.abs(dx).max()), 1), "tours", tour, "relecture", round(float(serre[ici].min()), 2), round(float(large[ici].max()), 2)))
    e = T["eau"] > -90; h, eau = T["h"], T["eau"]; haute = nd.maximum_filter(np.where(e, eau, -99), footprint=np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]]))
    q = ~e & (haute > h) & ~pris & nd.binary_dilation(touche, iterations=3); h[q] = haute[q]; T["n"][q] = 0      # une berge n'est jamais plus basse que l'eau qu'elle touche
    return faits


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
    p = combler(T); print("trous rebouchés (x, z, profondeur, cases) :", p); q = pointes(T); print("pointes de falaise :", q, "colonnes relevées"); p = len(p) + q
    a, f_ = parois(T); print("bords de paroi gardés :", a, "; morceaux isolés rendus à la pente :", f_); c = 0
    if "onduler" in sys.argv:
        o = onduler(T, np.unpackbits(np.load(ICI / "cache/occupe_plan.npz")["pris"]).reshape(T["h"].shape).astype(bool)); print("côtes et ruisseaux ondulés (sens, ligne, début, longueur) :", o); c += len(o)
    if "cotes" in sys.argv:
        o = cotes(T, np.unpackbits(np.load(ICI / "cache/occupe_plan.npz")["pris"]).reshape(T["h"].shape).astype(bool)); print("côtes trop rondes (nom, décalage au plus en z, en x) :", o); c += len(o)
    if "nappes" in sys.argv:
        r = ICI / "cache/crateres.npz"; k_, d, e = nappes(T, np.unpackbits(np.load(r)["crat"]).reshape(T["h"].shape) if r.exists() else None); c += k_; print("sol : cases changées", k_, "; cases seules ou par deux :", d, "->", e)
    out = next((w.split("=", 1)[1] for w in sys.argv if w.startswith("sortie=")), "terrain.npz")          # sortie=cache/terrain_neuf.npz : essai, terrain.npz n'est pas touché
    if k or f_ or c or p: np.savez_compressed(ICI / out, **T); print("écrit :", out)
