"""Les versants très raides (plus d'un bloc par bloc) deviennent de vraies falaises : corniches douces et parois droites de 4 à 8 blocs. En dessous, le talus reste tel quel : l'assembleur
lui donne des couches pleines, sans côté sombre (plus de damier).

    gradins(o, voies) modifie o["h"] et ajoute o["banc"] (rang de la paroi : une seule roche par banc), o["pied"] (0..1, éboulis au pied), o["falaise"] (0..1, part de falaise).
Rien dans les zones gelées, au bord de l'eau ni le long des routes (voies : tableau 0/1)."""
import numpy as np
from scipy import ndimage as nd

import bruit as B

f32 = np.float32


def lisse(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)  # noqa: E704


def gradins(o, voies=None, graine=7):
    h = np.array(o["h"], f32); N = h.shape[0]; b = lambda l, oc, g: B.champ(N, 1.0, l, graine + g, oc)  # noqa: E731
    S = nd.gaussian_filter(h, 4.0); D = nd.gaussian_filter(h, 5.0); g = np.hypot(*np.gradient(D)).astype(f32); del D
    eau = nd.distance_transform_edt(o["eau"] < -90).astype(f32); mur = nd.distance_transform_edt(voies == 0).astype(f32) if voies is not None and voies.any() else None
    w = lisse(0.93, 1.06, g + 0.10 * b(26.0, 3, 110)) * lisse(3.6, 2.6, g) * o["libre"] * lisse(3, 10, eau) * lisse(3, 12, o["d"]); del eau
    if mur is not None: w *= lisse(5, 13, mur); del mur
    # hauteur des bancs : petits sur les collines, grands dans les hautes montagnes ; par grandes nappes
    G = nd.gaussian_filter(np.where(w > 0.05, g, 0), 40) / np.maximum(nd.gaussian_filter((w > 0.05).astype(f32), 40), 1e-3); q = G + 0.8 * b(300.0, 2, 111)
    K = np.where(q < 1.30, f32(9.0), np.where(q < 1.65, f32(11.5), f32(14.0))).astype(f32); del G, q
    u = (S + K * (0.62 * b(74.0, 3, 112) + 0.34 * b(23.0, 2, 113))) / K; k = np.floor(u); fr = (u - k).astype(f32); del u, S
    a = np.clip(0.50 / np.maximum(g, 0.5), 0.16, 0.50).astype(f32)
    pied = lisse(0.70, 0.97, fr) * lisse(0.35, 0.8, w) * np.clip(0.75 + 1.3 * b(17.0, 2, 114), 0, 1.2)
    T = K * (k + a * fr + (1 - a) * 0.5) + 1.15 * pied
    o["h"] = np.where(o["eau"] > -90, h, h + (T - h) * w).astype(f32); o["falaise"], o["pied"], o["banc"] = w.astype(f32), pied.astype(f32), k.astype(np.int16)
    return o
