"""Accidents du relief dans les terres (29/12, revue de la carte) : marches de roche, colonnes, trous et crevasses isolés, ravines sèches, ruisseaux d'un bloc au fond d'une
fente (« c'est pas une colline, c'est une falaise » ; « c'est très chiant, les reliefs »). Une règle générale, sans liste d'endroits, partout où rien n'est bâti.

    python terrain/coffre.py sortir ; python terrain/accidents.py [essai=dossier] ; python terrain/coffre.py ranger
    python terrain/revue.py mesurer [dossier] [--ou]      les chiffres avant et après

1. Trous et crevasses : un creux où un carré de LARGE cases ne tient pas est comblé jusqu'à CREUX blocs sous ses bords (plus de puits, plus de fente sèche).
2. Marches et parois : le sol ne monte plus de plus de RAIDE par bloc (une pente qu'on monte à pied, sans sauter) ; ce qui dépasse descend, colonnes et dents comprises.
   À RIVE cases d'un ruisseau, d'une rivière ou d'un lac, pas plus de BERGE par bloc : le ruisseau au fond d'une fente coule dans un vallon ouvert.
3. La roche des parois fondues redevient de l'herbe, de la neige ou du sable selon le pays (comme terrain/cotes.py).
Ne bougent pas : l'eau (aucune case d'eau ne change, une berge n'est jamais plus basse que son eau), le bâti tenu, la voie ferrée, les bouts des ponts (cotes.fixes) ; au
pied de ce qui ne bouge pas, le terrain d'avant reste en appui. Routes et chemins suivent le sol au plan suivant (un chemin porté par un mur de roche se retrouve sur une
pente). Les falaises voulues par gradins.py et murs.py sont posées par l'assembleur sur les versants de plus d'un bloc par bloc : il n'en reste plus hors du bâti.
Aucune cuvette fermée n'est créée (compté). Peut être relancé : la deuxième fois, rien ne bouge."""
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage as nd

ICI = Path(__file__).resolve().parent
sys.path[:0] = [str(ICI.parent), str(ICI)]
import collines as CO  # noqa: E402
import cotes as CT  # noqa: E402
import matieres as MA  # noqa: E402

MER, N = 62, 4096
f32 = np.float32
LARGE, CREUX = 5, 2.0                          # un creux plus étroit que LARGE cases ne descend pas à plus de CREUX blocs sous ses bords
RAIDE = 0.75                                   # pente la plus forte dans les terres (en dessous de celle où gradins.py taille une falaise : 1 bloc par bloc)
RIVE, BERGE = 5, 0.5                           # à RIVE cases d'une eau douce, la berge ne monte que de BERGE par bloc
NUE = (MA.ROCHE, MA.ROCHE_BRUNE, MA.FALAISE, MA.GRAVIER, MA.CORNICHE_HERBE, MA.CORNICHE_HERBE_BRUNE, MA.CORNICHE_NEIGE, MA.CORNICHE_NEIGE_BRUNE, MA.CORNICHE_SABLE)


def adoucir(T):
    h0, n0, e0 = T["h"], T["n"], T["eau"]; hf, E, mer, lv = CT.lire(T, np.s_[:, :]); oc = CT.ocean(T); bati = CT.fixes() & ~E; libre = ~E & ~bati & (hf >= MER)
    # 1. trous et crevasses
    surf = np.where(E, np.maximum(lv, hf), hf).astype(f32); C = nd.grey_closing(surf, size=(LARGE, LARGE))
    S = np.where(libre, np.maximum(hf, C - CREUX), hf).astype(f32); comble = S - hf > 0.13
    # 2. marches, parois, colonnes ; berges des eaux douces
    dr, (iz, ix) = nd.distance_transform_edt(~(E & ~oc), return_indices=True); pente = np.where(dr <= RIVE, BERGE, RAIDE).astype(f32); pres = (dr <= RIVE) & ~E
    G = CT._detendre(np.where(E, lv + 0.75, np.where(bati, 1e4, S)).astype(f32), E | bati, pente)
    tient = np.maximum(CT.appui(bati, hf, RAIDE), CT.appui(pres, np.where(pres, lv[iz, ix] + 0.125 * np.minimum(dr, 4), 0).astype(f32), RAIDE)); del dr, iz, ix
    S = np.maximum(np.minimum(S, G), np.minimum(S, tient))                                                # au pied du bâti, le terrain d'avant reste en appui ; une eau garde sa levée (cascades)
    S = np.where(libre, S, hf); change = np.abs(S - hf) > 0.13
    y = np.floor(S).astype(np.int16); n = np.floor((S - y) * 8 + 0.5).astype(np.int16); y[n == 8] += 1; n[n == 8] = 0
    yb = np.where(change, y, h0); nn = np.where(change, n, n0).astype(np.uint8)
    haute = nd.maximum_filter(np.where(E, e0, -99), footprint=np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]])); k = ~E & ~bati & (haute > yb); yb[k] = haute[k]; nn[k] = 0   # jamais plus bas que son eau
    f0, v0 = CT.fonds(hf, E, lv)
    for _ in range(5):                                                                                    # une cuvette d'avant ne s'étend pas : ce qui la ferait grandir revient à sa hauteur
        Sn = yb.astype(f32) + nn.astype(f32) / 8; f1, v1 = CT.fonds(Sn, E, lv); pire = f1 & ~f0
        if not pire.any(): break
        pire = nd.binary_dilation(pire, iterations=3) & (Sn < hf); yb[pire] = h0[pire]; nn[pire] = n0[pire]
    ecart = Sn - hf
    # 3. matières
    m = T["mat"].copy(); bio = T["bio"]; raide = nd.uniform_filter(np.hypot(*np.gradient(np.where(E, np.maximum(lv, Sn), Sn))), 3); nue = np.isin(m, NUE)
    fondu = nue & ~E & (np.abs(ecart) > 0.6) & (raide < 0.8); fondu |= nue & ~E & ~bati & (raide < 0.8) & nd.binary_dilation(fondu, iterations=3)
    froid = np.isin(bio, (10, 11)) | np.isin(m, (MA.CORNICHE_NEIGE, MA.CORNICHE_NEIGE_BRUNE)); sec = np.isin(bio, (8, 9)) | (m == MA.CORNICHE_SABLE)
    m[fondu] = np.where(froid, MA.NEIGE, np.where(sec, MA.SABLE, np.where(bio == 14, MA.HERBE_MORTE, np.where(bio == 15, MA.HERBE_SECHE, MA.HERBE))))[fondu]
    bilan = dict(cases_comblees=int((ecart > 0.13).sum()), comble_max=round(float(ecart.max()), 1), cases_baissees=int((ecart < -0.13).sum()), baisse_max=round(float(-ecart.min()), 1),
                 pres_d_une_eau_douce=int(((ecart < -0.13) & (pente == BERGE)).sum()), roche_fondue=int(fondu.sum()), bati_change=int((bati & (ecart != 0)).sum()),
                 cuvettes_avant=int(f0.sum()), cuvettes_apres=int(f1.sum()), cuvettes_nouvelles=int((f1 & ~f0).sum()))
    T.update(h=yb, n=nn, mat=m)
    return bilan


if __name__ == "__main__":
    a = sys.argv[1:]; essai = next((Path(q.split("=", 1)[1]) for q in a if q.startswith("essai=")), None); source = next((Path(q.split("=", 1)[1]) for q in a if q.startswith("de=")), ICI)
    z = np.load(source / "terrain.npz"); T = {k: z[k] for k in z.files}; avant = {k: T[k].copy() for k in ("h", "n", "eau")}
    print(adoucir(T)); bouge = (T["h"] != avant["h"]) | (T["n"] != avant["n"])
    print("  cases d'eau changées : %d ; sol sous l'eau changé : %d" % (int((T["eau"] != avant["eau"]).sum()), int(((avant["eau"] > -90) & bouge).sum())))
    for l in CO.controle(T, avant["eau"]) + CO.rail(avant, T, ecrire=not essai): print("  ", l[:260])
    if essai: essai.mkdir(parents=True, exist_ok=True); np.savez_compressed(essai / "terrain.npz", **T)
    else:
        np.savez_compressed(ICI / "terrain.npz", **T)
        from terrain import empreinte
        empreinte(T)
