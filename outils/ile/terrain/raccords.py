"""Raccords de matières (29/12, revue de la carte) : plus de limite au cordeau entre la neige, l'herbe, l'herbe sèche et le sable, plus de plaque au contour net posée sur
une autre matière ; jamais de damier. Une règle générale, sans liste d'endroits. Les hauteurs et l'eau ne changent pas : seulement « mat » et « bio ».

    python terrain/coffre.py sortir ; python terrain/raccords.py [essai=dossier] [de=dossier] ; python terrain/coffre.py ranger

1. Poches au chaud dans la neige : une plage ou un pré entouré de pays froid (plus de FROID de la terre à 30 blocs à la ronde) passe au froid, neige comprise ;
   de même un bout de terre au chaud de moins de POCHE cases pris entre la neige et la mer (« du sable jaune et de l'herbe verte au milieu de la neige »).
2. Limites mêlées : chaque case de sol meuble (MEUBLES) prend la matière et le biome d'une case voisine, tirée par deux bruits lisses : un grand (la limite ondule, GRAND
   blocs sur une soixantaine) et un petit (elle s'effiloche en taches de quelques cases, PETIT blocs). De part et d'autre, une bande où les deux matières se mêlent.
3. Miettes : une tache d'une ou deux cases perdue dans une autre matière, et un semis de roche de moins de MIETTE cases sur une pente douce, reprennent la matière autour.
Ne changent pas : l'eau et ses rives (BORD cases autour de toute eau : plages, berges, galets), le bâti tenu, la roche des parois, les chemins. Tiré de la position seule,
avec une graine fixe : relancé sur le même terrain, le résultat est le même ; relancé sur son propre résultat, il mêle un peu plus (à ne faire qu'une fois par version)."""
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage as nd

ICI = Path(__file__).resolve().parent
sys.path[:0] = [str(ICI.parent), str(ICI)]
import cotes as CT  # noqa: E402
import matieres as MA  # noqa: E402

N = 4096
f32 = np.float32
MEUBLES = (MA.HERBE, MA.HERBE_SECHE, MA.SABLE, MA.NEIGE, MA.SABLE_TASSE, MA.HERBE_MORTE)
PAYS = (4, 5, 6, 7, 8, 9, 10, 13, 14, 15)      # biomes de terre qui se mêlent (ni plage, ni rivière, ni mer)
GRAND, PETIT = (7.0, 15.0), (4.0, 2.2)         # écart en blocs, largeur du bruit (sigma)
BORD = 3                                       # cases gardées autour de toute eau
FROID, POCHE = 0.62, 5000                      # part de pays froid autour d'une poche ; ou un bout de terre au chaud de moins de POCHE cases qui ne touche que la neige
MIETTE = 6
ROCHE = (MA.ROCHE, MA.ROCHE_BRUNE, MA.FALAISE, MA.GRAVIER)


def _bruit(g, sigma, ampli):
    a = nd.gaussian_filter(g.standard_normal((N, N), dtype=f32), sigma, mode="wrap"); return a * (ampli / (a.std() * 1.6))        # presque tout tient dans ± ampli


def limites(m, bio):
    """Longueur des limites entre deux matières meubles (cases), et part de cette longueur en traits droits d'au moins 8 cases."""
    me = np.isin(m, MEUBLES); L = D = 0
    for ax in (0, 1):
        a, b = (np.s_[1:, :], np.s_[:-1, :]) if ax == 0 else (np.s_[:, 1:], np.s_[:, :-1])
        q = (m[a] != m[b]) & me[a] & me[b]; L += int(q.sum()); r = nd.minimum_filter1d(q.astype(np.uint8), 8, axis=1 - ax); D += int(nd.maximum_filter1d(r, 8, axis=1 - ax).sum())
    return L, D


def meler(T):
    m0, b0 = T["mat"], T["bio"]; E = T["eau"] > -90; bati = CT.fixes() & ~E; m = m0.copy(); bio = b0.copy()
    de = nd.distance_transform_edt(~E); libre = ~E & ~bati & (de > BORD)
    # 1. poches au chaud dans la neige
    froid = np.isin(b0, (10, 11)); terre = ~E; part = nd.gaussian_filter((froid & terre).astype(f32), 30) / np.maximum(nd.gaussian_filter(terre.astype(f32), 30), 1e-3)
    lab, k = nd.label(terre & ~froid, np.ones((3, 3))); t = np.bincount(lab.ravel()); t[0] = N * N; touche = np.zeros(k + 1, bool); touche[np.unique(lab[nd.binary_dilation(froid & terre, np.ones((3, 3)))])] = True
    ilot = (t < POCHE)[lab] & touche[lab]; del lab                                                         # un bout de terre au chaud qui ne tient au reste de l'île que par la neige
    poche = terre & ~froid & ~bati & ((part > FROID) | ilot) & np.isin(m0, (MA.SABLE, MA.HERBE, MA.HERBE_SECHE, MA.SABLE_TASSE, MA.GALETS))
    bio[poche] = np.where(b0 == 2, 11, 10)[poche]; m[poche & (m0 != MA.GALETS)] = MA.NEIGE
    # 2. limites mêlées
    g = np.random.default_rng(291229); zz, xx = np.mgrid[0:N, 0:N].astype(np.int32)
    sz = np.clip(zz + np.rint(_bruit(g, GRAND[1], GRAND[0]) + _bruit(g, PETIT[1], PETIT[0])).astype(np.int32), 0, N - 1)
    sx = np.clip(xx + np.rint(_bruit(g, GRAND[1], GRAND[0]) + _bruit(g, PETIT[1], PETIT[0])).astype(np.int32), 0, N - 1); del zz, xx
    m2, b2 = m[sz, sx], bio[sz, sx]; ok = libre & libre[sz, sx] & np.isin(m, MEUBLES) & np.isin(m2, MEUBLES) & (m2 != m); del sz, sx
    pays = ok & np.isin(bio, PAYS) & np.isin(b2, PAYS); m[ok] = m2[ok]; bio[pays] = b2[pays]
    # 3. miettes : case seule dans une autre matière ; semis de roche sur pente douce
    croix = np.array([[0, 1, 0], [1, 0, 1], [0, 1, 0]], bool)
    for _ in range(2):
        seul = np.ones((N, N), bool); v = None
        for dz, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            w = np.roll(m, (dz, dx), (0, 1)); seul &= w != m; v = w if v is None else v
        seul &= libre & np.isin(m, MEUBLES) & np.isin(v, MEUBLES) & (nd.minimum_filter(v, footprint=croix) == nd.maximum_filter(v, footprint=croix)); m[seul] = v[seul]
    hf = T["h"].astype(f32) + T["n"].astype(f32) / 8; raide = nd.uniform_filter(np.hypot(*np.gradient(hf)), 3); ro = np.isin(m, ROCHE) & ~E
    lab, k = nd.label(ro, np.ones((3, 3))); t = np.bincount(lab.ravel()); t[0] = N * N; semis = (t < MIETTE)[lab] & libre & (raide < 0.6)
    _, (iz, ix) = nd.distance_transform_edt(~np.isin(m, MEUBLES), return_indices=True); m[semis] = m[iz, ix][semis]
    l0, d0 = limites(m0, b0); l1, d1 = limites(m, bio)
    bilan = dict(poches_au_froid=int(poche.sum()), cases_melees=int(ok.sum()), biome_change=int((bio != b0).sum()), roche_en_semis=int(semis.sum()), matiere_changee=int((m != m0).sum()),
                 limites_avant=l0, en_traits_droits_avant=d0, limites_apres=l1, en_traits_droits_apres=d1, eau_ou_bati_change=int(((m != m0) & (E | bati)).sum()))
    T.update(mat=m, bio=bio)
    return bilan


if __name__ == "__main__":
    a = sys.argv[1:]; essai = next((Path(q.split("=", 1)[1]) for q in a if q.startswith("essai=")), None); source = next((Path(q.split("=", 1)[1]) for q in a if q.startswith("de=")), ICI)
    z = np.load(source / "terrain.npz"); T = {k: z[k] for k in z.files}
    print(meler(T))
    if essai: essai.mkdir(parents=True, exist_ok=True); np.savez_compressed(essai / "terrain.npz", **T)
    else:
        np.savez_compressed(ICI / "terrain.npz", **T)
        from terrain import empreinte
        empreinte(T)
