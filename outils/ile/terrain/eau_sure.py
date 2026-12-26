"""Aucun trou dans l'eau (24/12) : une case à sec, plus basse que l'eau qu'elle touche, serait une colonne d'air entre des murs d'eau ; au premier bloc changé, tout s'y déverserait.

Cause des 47 trous de l'île de 16 h 41 : au départ d'un pont, routes/appliquer.py rabote la rive ou l'îlot qui dépasse sous le tablier (sol abaissé jusqu'au fond de la mer) sans y mettre l'eau
d'à côté ; aux Étangs, une mare creusée à cheval sur un lac déjà là prenait un autre niveau (villes/hameaux.py, corrigé). combler(T) passe donc deux fois dans l'assembleur : juste après les
routes, et tout à la fin comme sûreté. Une petite cuvette se remplit au niveau voisin ; une grande (vallée sous un cours d'eau) ne se noie pas : la rive est remontée au ras de l'eau.
Jamais sous un bâtiment (cale sèche, barrage, labo, plateforme, silo, caves : leurs blocs décident), ni sur une chaussée, un trottoir ou la voie ferrée."""
import numpy as np
from scipy import ndimage as nd

CUVETTE = 700                                                       # cases d'une cuvette remplie ; au-delà, c'est une vallée
CROIX = np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]], bool)
FIGE = (1, 2, 4, 9)                                                 # chaussée, trottoir, voie ferrée, bâtiment


def trous(T):
    """Cases à sec plus basses que l'eau voisine, et la hauteur du mur d'eau."""
    h, eau = T["h"].astype(np.int16), T["eau"].astype(np.int16)
    v = np.where(eau > h, eau, -99).astype(np.int16)
    m = nd.maximum_filter(v, footprint=CROIX)
    return (eau <= h) & (h < m), m - h, m


def ouvertures(T, poses, volume):
    """Cases d'un bâtiment où son volume ne dit rien entre le sol et l'eau (pilotis d'un carrelet : ses poteaux restent) : le terrain s'y voit, l'eau doit y être."""
    t, _, niv = trous(T)
    out = np.zeros(t.shape, bool)
    t &= T["occupe"] == 9
    for p in poses:
        a, b = p["z"] + 2048, p["x"] + 2048
        c = np.s_[max(0, a):a + p["p"], max(0, b):b + p["l"]]
        if not t[c].any():
            continue
        v = volume(p["nom"], p["graine"], p["quarts"], p["opts"]).a
        for z, x in np.argwhere(t[c]).tolist():
            y0, y1 = int(T["h"][c][z, x]) + 1 - (p["y"] - p["cave"]), int(niv[c][z, x]) - (p["y"] - p["cave"])
            q = v[max(0, y0):max(0, y1 + 1), z, x]
            if not q.any() or p.get("genre") == "petit" and (q == 0).mean() >= .4:
                out[c][z, x] = True
    return out


def combler(T, dire=print, etape="", poses=None, volume=None):
    t, prof, niv = trous(T)
    bati = np.isin(T["occupe"], FIGE)
    if poses is not None:
        bati &= ~ouvertures(T, poses, volume)
    h, eau = T["h"], T["eau"]
    remplies = relevees = 0
    faits, noye = [], np.zeros(eau.shape, bool)
    M = CUVETTE // 14
    for L in sorted(set(niv[t & ~bati].tolist()), reverse=True):
        graines = t & ~bati & (niv == L)
        lab, n = nd.label(nd.binary_dilation(graines, np.ones((3, 3), bool)), np.ones((3, 3)))
        for k_, s in enumerate(nd.find_objects(lab), 1):
            c = tuple(slice(max(0, q.start - M), min(4096, q.stop + M)) for q in s)
            v = eau[c] > h[c]
            sec = ~v & (h[c] < L) & ~bati[c]
            touche = nd.binary_dilation(v & (eau[c] == L), CROIX) & sec
            if not touche.any():
                continue
            g_, _ = nd.label(sec, CROIX)
            for i in np.unique(g_[touche & (lab[c] == k_)]).tolist():    # seulement les cuvettes de ce groupe : une autre, au bord de la fenêtre, a la sienne
                if i == 0:
                    continue
                g = g_ == i
                zz, xx = np.nonzero(g)
                bord = zz.min() == 0 or xx.min() == 0 or zz.max() == g.shape[0] - 1 or xx.max() == g.shape[1] - 1
                # la cuvette descend aussi vers une eau plus basse (seuil entre deux bras de rivière) : remplie, elle ferait un mur d'eau de l'autre côté (26/12 : 8 blocs en 463, -860)
                plus_bas = (nd.binary_dilation(g, CROIX) & v & (eau[c] < L)).any()
                if len(zz) <= CUVETTE and not bord and not plus_bas:
                    eau[c][g] = L
                    T["n"][c][g] = 0
                    noye[c] |= g
                    remplies += len(zz)
                    faits.append((len(zz), L, int(xx.mean()) + c[1].start - 2048, int(zz.mean()) + c[0].start - 2048))
                else:
                    r = g & touche                                    # la rive seule remonte
                    h[c][r], T["n"][c][r] = L, 0
                    relevees += int(r.sum())
                    zz, xx = np.nonzero(r)
                    faits.append((-len(zz), L, int(xx.mean()) + c[1].start - 2048, int(zz.mean()) + c[0].start - 2048))
    ilots = _ilots(T, noye) if remplies else 0
    if remplies or relevees:
        dire("[eau] %s : %d cases d'air sous l'eau remplies, %d cases de rive remontées ; il reste %d cases contre un bâtiment ou une voie ; %d îlots oubliés noyés" % (etape, remplies, relevees, int(trous(T)[0].sum()), ilots))
    return faits


def _ilots(T, noye, grand=80, haut=3):
    """Petit bout de rive resté debout au milieu de l'eau remise (une dalle d'herbe à bords droits, vue en jeu le 26/12) : noyé, à la hauteur du fond d'à côté. Jamais s'il porte quelque chose."""
    h, eau = T["h"], T["eau"]
    sec = eau <= h
    lab, n = nd.label(sec, CROIX)
    t = np.bincount(lab.ravel(), minlength=n + 1)
    pres = np.unique(lab[nd.binary_dilation(noye, np.ones((3, 3), bool), iterations=2) & sec])
    k = 0
    for i, s in enumerate(nd.find_objects(lab), 1):
        if t[i] > grand or i not in pres:
            continue
        c = tuple(slice(max(0, q.start - 3), min(4096, q.stop + 3)) for q in s)
        g = lab[c] == i
        bord = nd.binary_dilation(g, np.ones((3, 3), bool), iterations=2) & ~g & ~sec[c]
        if not bord.any() or not np.isin(T["occupe"][c][g], (0, 3)).all():
            continue
        L = int(np.median(eau[c][bord]))
        if h[c][g].max() > L + haut or (eau[c][bord] != L).any():
            continue
        fond = int(np.median(h[c][bord]))
        d = nd.distance_transform_edt(g)
        h[c][g] = np.minimum(L - 2, fond + np.minimum(1, d[g] / 3).astype(int))
        T["n"][c][g], eau[c][g] = 0, L
        k += 1
    return k
