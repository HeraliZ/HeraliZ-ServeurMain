"""Mini collines (28/12, 14 h, retour du propriétaire sur les collines D : « ça monte d'un coup, c'est pas une colline, c'est une falaise, c'est un pic ») :
deuxième passe, après terrain/collines.py. Les buttes gardées autour des lieux descendent, plus rien ne dépasse les collines, plus aucune pente raide.

    python terrain/coffre.py sortir ; python terrain/buttes.py [essai=dossier] ; python terrain/coffre.py ranger

- L'observatoire et le château descendent avec leur plateau (PLATEAUX : bâtiment, parvis, esplanade ; hauteurs écrites baissées d'autant dans villes/observatoire.py,
  villes/chateau.py et plan.py). Le passage secret du château n'est plus posé : il descendait 40 blocs dans une falaise qui n'existe plus.
- Ce qui n'a plus de raison de tenir l'ancien relief est lâché (tout ce qui est bâti au-dessus de y 104 hors des plateaux) : gare haute du téléphérique
  de Belcourt (la ville est reprise de l'ancienne carte), bouts de route perchés.
- Le terrain libre est plafonné en douceur (PLAFOND), puis aucune pente ne dépasse PENTE : on ne fait que baisser, à partir des points bas (mer, rivières, lieux bâtis).
  Une côte peut garder une petite falaise (COTE blocs), une rive RIVE blocs.
- Autour de ce qui est bâti, le sol ne descend jamais plus vite que JUPE : aucun mur de terre au pied d'une maison ou d'un plateau.
- L'eau ne bouge pas. Le Bunker du Pic descend aussi : sa terrasse est ramenée à y 86, 21 blocs plus bas (TERRASSES ; pas plus : le lac voisin est à y 92) ; le piton du Pic
  est devenu un dôme bas (batiments/bunker_pic.py, massif) : « jamais de vrai pic, des sortes de sphères qui montent un peu, un peu plat, et qui redescendent ».
Comme collines.py : une seule fois (refusé la deuxième), la voie ferrée garde son tracé et ses hauteurs sont recalées, matières et forêt refaites là où la roche a fondu."""
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage as nd

ICI = Path(__file__).resolve().parent
sys.path[:0] = [str(ICI.parent), str(ICI)]
import bruit as B  # noqa: E402
import collines as CO  # noqa: E402
import matieres as MA  # noqa: E402

MER, N, P = 62, 4096, 4
PLAFOND = (34.0, 7.0)                          # au-dessus de la mer : libre jusqu'à y 96, puis écrasé, jamais plus de 7 blocs au-dessus (y 103)
PENTE, JUPE = 0.42, 0.30                       # pente la plus forte d'une colline ; pente du sol qui descend d'un lieu bâti
COTE, RIVE = 10.0, 5.0                         # petite falaise permise au bord de la mer, berge permise au bord d'une rivière
# nom, boîte (x0, z0, x1, z1), hauteur du sol au-dessus de laquelle on est sur le plateau, blocs retirés
PLATEAUX = (("observatoire", (-500, -690, -320, -510), 130, -38), ("chateau", (-1150, 1180, -1053, 1254), 123, -28))
# nom, boîte où plus rien d'autre ne tient le relief, boîte de la terrasse, hauteur de la terrasse : tout ce qui y est bâti plus haut est ramené à ce niveau
TERRASSES = (("bunker_pic", (150, -700, 450, -470), (230, -645, 356, -525), 86),)
GARDES = ((-341, 178, 150),)                   # x, z, rayon : le Bunker des Bois garde sa cour et sa colline (elle ne monte que de 13 blocs)
HAUT = 104                                     # ailleurs, rien de bâti ne tient le relief au-dessus
SOMMET_AVANT = 125                             # garde-fou : après collines.py, le terrain monte à y 143
f32 = np.float32
lisse = CO.lisse


def grossir(a):
    c = np.arange(N, dtype=f32) / P
    return nd.map_coordinates(a.astype(f32), np.meshgrid(c, c, indexing="ij"), order=1, mode="nearest").astype(f32)


def ancres():
    """Ce qui est bâti et garde sa hauteur (tenu), et ce qui descend avec son plateau (desc, en blocs)."""
    q = np.load(ICI / "collines_tenus.npz"); tenu = np.unpackbits(q["tenu"]).reshape(N, N).astype(bool) | (q["descendu"] != 0)
    return tenu, q["descendu"]


def buttes(T):
    h0, n0, e0 = T["h"], T["n"], T["eau"]
    assert int(h0.max()) > SOMMET_AVANT, "déjà fait : le sommet est à y %d" % h0.max()
    hf = h0.astype(f32) + n0.astype(f32) / 8 - MER; E = e0 > -90; mer = (hf < 0) & ~E | (E & (e0 <= MER) & (hf < 0))
    zz, xx = np.mgrid[0:N, 0:N] - 2048
    tenu, _ = ancres(); desc = np.zeros((N, N), np.int16); garde = np.zeros((N, N), bool)
    for x, z, r in GARDES: garde |= np.hypot(xx - x, zz - z) < r
    for _, (x0, z0, x1, z1), y, d in PLATEAUX:
        b = (xx >= x0) & (xx <= x1) & (zz >= z0) & (zz <= z1); pl = b & tenu & (h0 >= y); desc[pl] = d; tenu &= ~b | pl
    for _, (x0, z0, x1, z1), (a0, c0, a1, c1), y in TERRASSES:
        b = (xx >= x0) & (xx <= x1) & (zz >= z0) & (zz <= z1); pl = tenu & (xx >= a0) & (xx <= a1) & (zz >= c0) & (zz <= c1) & (h0 > y)
        desc[pl] = (y - h0)[pl]; tenu &= ~b | pl
    tenu &= garde | (desc != 0) | (h0 <= HAUT); tenu &= ~E
    Ha = np.where(tenu, hf + desc, f32(0)).astype(f32)
    # ---------------------------------------------------------------- au pas de P blocs : plafond, pentes, jupes
    def petit(a, f): return f(a.reshape(N // P, P, N // P, P), axis=(1, 3))
    h = petit(hf, np.mean); anc = petit(tenu, np.any); ha = np.where(anc, petit(np.where(tenu, Ha, -1e3), np.max), 0).astype(f32)
    eau = petit(E, np.any); lv = petit(np.where(E, e0.astype(f32) - MER, -1e3), np.max); sea = petit(mer, np.mean) > 0.5
    y0, dy = PLAFOND; c = np.where(h > y0, y0 + dy * (1 - np.exp(-(h - y0) / dy)), h)
    c = np.where(petit(garde, np.any), h, c)                                                       # autour des deux bunkers, le plateau dessiné reste
    fixe = anc | eau | sea
    F = np.where(anc, ha, np.where(sea, COTE, np.where(eau, lv + RIVE, c))).astype(f32)             # les points bas d'où partent les pentes
    s1, s2 = f32(PENTE * P), f32(PENTE * P * 1.4142)
    for _ in range(400):                                                                           # on ne fait que baisser : F(x) = min F(y) + PENTE x distance
        G = F.copy()
        for dz, dx, s in ((0, 1, s1), (0, -1, s1), (1, 0, s1), (-1, 0, s1), (1, 1, s2), (1, -1, s2), (-1, 1, s2), (-1, -1, s2)):
            R = np.roll(F, (dz, dx), (0, 1)) + s
            if dz == 1: R[0] = 1e4
            if dz == -1: R[-1] = 1e4
            if dx == 1: R[:, 0] = 1e4
            if dx == -1: R[:, -1] = 1e4
            np.minimum(G, R, out=G)
        G = np.where(fixe, F, G)
        if float(np.abs(G - F).max()) < 0.01: break
        F = G
    F = np.minimum(F, c)
    dist, (iz, ix) = nd.distance_transform_edt(~anc, return_indices=True); jupe = ha[iz, ix] - JUPE * P * dist      # le sol descend doucement d'un lieu bâti
    baisse = F < h - 0.4
    F = np.where(baisse & ~fixe, np.minimum(h, np.maximum(F, jupe)), np.where(fixe, h, np.minimum(F, h)))
    libre = (~fixe).astype(f32)
    Fl = nd.gaussian_filter(np.where(fixe, 0, F), 1.2) / np.maximum(nd.gaussian_filter(libre, 1.2), 1e-3)           # arrondi (sans mélanger avec l'eau ni le bâti)
    F = np.where(fixe, F, np.minimum(Fl, h)); F = np.where(anc, ha, F)
    de, (jz, jx) = nd.distance_transform_edt(~(eau | sea), return_indices=True); nb = np.where(eau, lv, 0)[jz, jx]
    F = np.where(~fixe & (de * P < 24), np.maximum(F, np.minimum(h, nb + 1)), F)                                   # jamais sous l'eau voisine
    w = lisse(0.4, 2.5, h - F) * (~fixe); w = nd.gaussian_filter(w.astype(f32), 1.0)
    W, C = grossir(w), grossir(F); del h, c, G, R, dist, iz, ix, jupe, de, jz, jx, nb, Fl
    # ---------------------------------------------------------------- un point par bloc
    grain = np.clip(hf - nd.gaussian_filter(hf, 5), -1.0, 1.0) * 0.5
    dt = nd.distance_transform_edt(~tenu).astype(f32)
    S = hf + (np.minimum(C + grain, hf) - hf) * W
    pl = desc != 0; dp, (kz, kx) = nd.distance_transform_edt(~pl, return_indices=True); Hp = Ha[kz, kx]            # autour d'un plateau descendu : rien ne reste au-dessus de lui
    S = np.where(~tenu & (dp < 200), np.minimum(S, np.maximum(Hp + PENTE * dp, C)), S); del dp, kz, kx, Hp
    S = np.where(tenu, Ha, np.where(E | (hf < 0), hf, S)); del dt
    d2, (jz, jx) = nd.distance_transform_edt(~E, return_indices=True); pres = ~E & (d2 < 6) & (W > 0.01) & ~tenu
    S = np.where(pres, np.maximum(S, np.where(E, e0.astype(f32) - MER, -99)[jz, jx] + 0.125 * np.minimum(d2, 4)), S); del d2, jz, jx
    change = ~E & (hf >= 0) & (np.abs(S - hf) > 0.06)
    y = np.floor(S).astype(np.int16); n = np.floor((S - y) * 8 + 0.5).astype(np.int16); y[n == 8] += 1; n[n == 8] = 0
    yb = np.where(change, y + MER, h0).astype(np.int16); nn = np.where(change, n, n0).astype(np.uint8)
    croix = np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]])
    haute = nd.maximum_filter(np.where(E, e0, -99), footprint=croix); q = ~E & (haute > yb); yb[q] = haute[q]; nn[q] = 0
    # ---------------------------------------------------------------- matières, forêt, biomes là où la roche a fondu (comme collines.py)
    champ = lambda l, o, g: B.champ(N, 1.0, l, 7 + g, o)  # noqa: E731
    br, mo = champ(26.0, 4, 80), champ(170.0, 4, 81)
    Sn = yb.astype(f32) + nn / 8 - MER; pente = nd.uniform_filter(np.hypot(*np.gradient(Sn)), 3)
    m, bi, fo, es = T["mat"].copy(), T["bio"].copy(), T["foret"].copy(), T["essence"].copy()
    froid = np.isin(bi, (10, 11))
    nue = np.isin(m, (MA.ROCHE, MA.ROCHE_BRUNE, MA.FALAISE, MA.GRAVIER, MA.NEIGE, MA.CORNICHE_HERBE, MA.CORNICHE_HERBE_BRUNE, MA.CORNICHE_NEIGE, MA.CORNICHE_NEIGE_BRUNE))
    fondu = nue & ~E & ~froid & (hf - Sn > 1.0) & (pente < 0.8) & ~tenu
    dalle = fondu & (champ(60.0, 3, 131) + 0.25 * br > 0.40) & np.isin(m, (MA.ROCHE, MA.ROCHE_BRUNE, MA.FALAISE))
    m[fondu] = MA.HERBE; m[fondu & (champ(520.0, 3, 86) + 0.16 * br > 0.25)] = MA.HERBE_SECHE; m[dalle] = MA.ROCHE
    gagne = ~E & ~froid & (hf - Sn > 2) & ~dalle & ~tenu & np.isin(m, (MA.HERBE, MA.HERBE_SECHE, MA.MOUSSE))
    f = lisse(-0.10, 0.16, champ(330.0, 4, 82) + 0.15) * (0.65 + 0.6 * np.clip(champ(60.0, 3, 83) + 0.45, 0, 1)) * lisse(-0.02, 0.10, champ(34.0, 3, 140) + 0.22)
    f = (np.clip(f, 0, 1) * 255).astype(np.uint8); fo = np.where(gagne, np.maximum(fo, f), fo)
    e2 = np.full((N, N), 1, np.uint8); e2[champ(210.0, 3, 84) > 0.13] = 2; e2[champ(260.0, 3, 85) > 0.10] = 5; e2[Sn + 26 * mo > 34] = 3
    q = gagne & (es == 0) & (fo > 5); es[q] = e2[q]; es[fondu & (fo <= 5)] = 0
    q = (gagne | fondu) & np.isin(bi, (4, 5, 6, 15)); bi[q] = np.where(fo[q] > 64, np.where(es[q] == 2, 6, 5), np.where(m[q] == MA.HERBE_SECHE, 15, 4))
    terre = (hf >= 0) & ~E; g = np.hypot(*np.gradient(nd.gaussian_filter(Sn, 1.5))); g0 = np.hypot(*np.gradient(nd.gaussian_filter(hf, 1.5)))
    bilan = dict(terres_changees=round(100 * float((change & terre).sum()) / float(terre.sum()), 1), sommet_avant=int(h0.max()), sommet_apres=int(yb.max()),
                 baisse_max=int((h0 - yb).max()), hausse_max=int((yb - h0).max()), fondu=int(fondu.sum()), dalles=int(dalle.sum()),
                 raide_avant=round(100 * float((g0[terre] > 0.8).mean()), 2), raide_apres=round(100 * float((g[terre] > 0.8).mean()), 2),
                 au_dessus_de_y104=int((yb[terre] > 104).sum()))
    T.update(h=yb, n=nn, mat=m, bio=bi, foret=fo, essence=es)
    return bilan, tenu, desc


if __name__ == "__main__":
    essai = next((Path(a.split("=", 1)[1]) for a in sys.argv if a.startswith("essai=")), None)
    z = np.load(ICI / "terrain.npz"); T = {k: z[k] for k in z.files}; avant = {k: T[k].copy() for k in ("h", "n", "eau")}
    bilan, tenu, desc = buttes(T); print(bilan)
    for l in CO.controle(T, avant["eau"]) + CO.rail(avant, T, ecrire=not essai): print("  ", l)
    if essai: essai.mkdir(parents=True, exist_ok=True); np.savez_compressed(essai / "terrain.npz", **T)
    else:
        q = np.load(ICI / "collines_tenus.npz")
        np.savez_compressed(ICI / "collines_tenus.npz", tenu=np.packbits(tenu & (desc == 0)), descendu=(q["descendu"].astype(np.int16) * (desc != 0) + desc).astype(np.int8))
        np.savez_compressed(ICI / "terrain.npz", **T)
        from terrain import empreinte
        empreinte(T)
