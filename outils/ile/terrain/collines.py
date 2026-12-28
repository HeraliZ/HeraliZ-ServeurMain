"""Collines rondes (28/12, choix du propriétaire : version D de maquettes/relief_28dec) : les montagnes deviennent des collines basses, douces et arrondies ; le reste de l'île ne bouge pas.

    python terrain/coffre.py sortir ; python terrain/collines.py [essai=dossier] ; python terrain/coffre.py ranger

Le terrain n'est calculé qu'une fois (coffre.py) : on retouche donc terrain.npz, une seule fois (refusé la deuxième : le sommet est déjà bas).
- Ce qui bouge : le terrain haut et ses versants (masque à grande échelle), loin des parties bâties des zones et des hameaux, loin de la mer et des rivières de plaine.
- Tout ce qui dépasse le lac du barrage (y 92) est écrasé au-dessus de lui (PART), puis arrondi sur une quarantaine de blocs. Le lac, le barrage et toute l'eau jusqu'à y 92
  gardent leur niveau : aucun ouvrage à refaire. Les torrents plus hauts descendent avec la même règle que le sol, donc l'eau coule toujours vers le bas.
- Ce qui est bâti ne bouge pas (collines_tenus.npz, écrit par « python terrain/collines.py tenus » après un « assembler.py plan ») : rues et bâtiments des zones et des hameaux, et les
  lieux à hauteur fixe (château, bunker du Bois, mine, éoliennes, gares, téléphérique de Belcourt) : ils gardent leur butte, fondue dans les collines sur une centaine de blocs.
  L'observatoire (100 blocs au-dessus de tout) et le bunker du Pic descendent d'un bloc avec leur sommet (DESCENDUS), bâtiment, parvis et bout de route compris : leur hauteur
  écrite a été baissée d'autant dans villes/observatoire.py, villes/bunkers.py et plan.py.
- Une berge n'est jamais plus basse que l'eau qu'elle touche (comme terrain.finir).
- Là où la roche, les éboulis et la neige d'altitude n'ont plus de raison d'être : herbe, quelques dalles de roche, et de la forêt (jamais une grande vue libre : règle du 26/12).
Les routes, les lieux et les arbres se recalent tout seuls sur le nouveau sol (assembler.py) ; la voie ferrée garde son tracé, ses hauteurs sont recalées ici (rail).
Fait à la main le même jour : deux ponts fixes retirés de routes/reseau.json (C2 « bois » et D4 « viaduc » : leur ravin n'existe plus) et la hauteur écrite de quatre scènes de
villes/petits_lieux.py (trois sur la route, un poste enterré). Contrôle : « assembler.py plan » sans nouveau message [routes] et 0 avis."""
import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage as nd

ICI = Path(__file__).resolve().parent
sys.path[:0] = [str(ICI.parent), str(ICI)]
import bruit as B  # noqa: E402
import matieres as MA  # noqa: E402
import plan as PL  # noqa: E402

MER, N, P = 62, 4096, 4
SEUIL, PART, RAYON = 30.0, 0.12, 11           # au-dessus de la mer ; part de hauteur gardée au-dessus du seuil ; arrondi, en cases de P blocs
DESCENDUS = (("observatoire", -410, -600, 80, -70), ("bunker_pic", 293, -585, 95, -24))   # sommets trop hauts pour des collines : nom, x, z, rayon de ce qui descend d'un bloc (bâtiment, parvis, bout de route), hauteur retirée
SUIVENT = ("petits_lieux", "zx_bord_route", "zz_decouvertes", "zy_replats", "plages", "routes_postes", "industrie_lieux", "observatoire")   # lieux posés à la hauteur du sol ou de la route : ils suivent
SOMMET_AVANT = 150                             # garde-fou : le terrain d'origine monte à y 214
f32 = np.float32


def lisse(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def grossir(a):
    """Tableau au pas de P blocs -> un point par bloc, en fondu."""
    c = np.arange(N, dtype=f32) / P
    return nd.map_coordinates(a.astype(f32), np.meshgrid(c, c, indexing="ij"), order=1, mode="nearest").astype(f32)


def eau_nouvelle(L):
    """Niveau d'une eau (au-dessus de la mer) : inchangé jusqu'au seuil, écrasé au-dessus comme le sol."""
    return np.where(L > SEUIL, SEUIL + np.floor((L - SEUIL) * PART + 0.5), L)


def collines(T):
    h0, n0, e0 = T["h"], T["n"], T["eau"]
    assert int(h0.max()) > SOMMET_AVANT, "déjà fait : le sommet est à y %d" % h0.max()
    hf = h0.astype(f32) + n0.astype(f32) / 8 - MER; E = e0 > -90
    # ---------------------------------------------------------------- masque et surface arrondie, au pas de P blocs (comme la maquette validée)
    h = hf[::P, ::P]; eau = E[::P, ::P]; lv = e0[::P, ::P].astype(f32) - MER; M = h.shape[0]; terre = (h >= 0) & ~eau
    zz, xx = np.mgrid[0:M, 0:M] * P - 2048
    bati = np.full((M, M), 1e4, f32)
    for z in PL.ZONES + PL.HAMEAUX:                                      # la partie bâtie seulement : le cercle de l'aérodrome mord sur la montagne
        y = z.get("y"); r = np.hypot(xx - z["x"], zz - z["z"]) < z["r"] + 40
        if y is None: y = float(np.median(h[np.hypot(xx - z["x"], zz - z["z"]) < 30])) + MER
        plate = nd.binary_opening(r & (np.abs(h - (y - MER)) < 13), iterations=3)
        if plate.any(): bati = np.minimum(bati, nd.distance_transform_edt(~plate) * P)
    haut = nd.gaussian_filter(np.maximum(h, 0), 6)
    mont = nd.gaussian_filter(np.where(terre, lisse(24, 36, nd.maximum_filter(haut, 31)), 0).astype(f32), 8)
    dist, (iz, ix) = nd.distance_transform_edt(~eau | (h < -40), return_indices=True); niveau = np.where(eau, lv, 0)[iz, ix]
    bas = nd.distance_transform_edt(~((h < 0) | (eau & (lv < 16)))) * P / 4            # mer et rivières de plaine : fixes
    w = mont * lisse(0, 90, bati) * lisse(0, 10, bas)
    c = np.where(h > SEUIL, SEUIL + (h - SEUIL) * PART, h); sol = (h >= 0).astype(f32)
    for r in (RAYON, RAYON * 0.5): c = np.where(h >= 0, nd.gaussian_filter(np.maximum(c, 0) * sol, r) / np.maximum(nd.gaussian_filter(sol, r), 1e-3), c)
    nb = eau_nouvelle(niveau); c = np.where(dist * P < 24, np.maximum(np.minimum(c, nb + 1 + dist * P * .35), nb + 1), c)   # près de l'eau : berge douce, jamais sous elle
    W, C = grossir(w), grossir(np.maximum(c, 1)); del h, eau, lv, haut, mont, dist, iz, ix, niveau, bas, c, nb
    q = np.load(ICI / "collines_tenus.npz"); tenu = np.unpackbits(q["tenu"]).reshape(N, N).astype(bool); desc = q["descendu"]; obs = desc != 0
    dt = nd.distance_transform_edt(~tenu).astype(f32); do, (jz, jx) = nd.distance_transform_edt(~obs, return_indices=True); do = do.astype(f32)
    W *= lisse(8, 100, np.minimum(dt, do)); D0 = np.where((do < 110) & (do < dt), desc[jz, jx].astype(f32), f32(0)); del dt, do, jz, jx      # au-delà de 100 blocs, W vaut 1 : D0 ne compte plus
    # ---------------------------------------------------------------- un point par bloc
    L = e0.astype(f32) - MER; Ln = eau_nouvelle(L); baisse = np.where(E, L - Ln, 0)                       # torrents au-dessus du lac du barrage
    grain = np.clip(hf - nd.gaussian_filter(hf, 5), -1.2, 1.2) * 0.5                                     # un reste du petit relief d'origine
    S = np.where(E, hf - baisse, hf + D0 + (C + grain - hf - D0) * W)
    S = np.where(~E & (hf < 0), hf, S)                                                                    # fonds marins
    d2, (jz, jx) = nd.distance_transform_edt(~E, return_indices=True); pres = ~E & (d2 < 6) & ((W > 0.01) | (D0 < 0))
    S = np.where(pres, np.maximum(S, np.where(E, Ln, -99)[jz, jx] + 0.125 * np.minimum(d2, 4)), S); del d2, jz, jx
    change = (~E & (np.abs(S - hf) > 0.06) & ((W > 0.01) | (D0 < 0))) | (baisse > 0)
    y = np.floor(S).astype(np.int16); n = np.floor((S - y) * 8 + 0.5).astype(np.int16); y[n == 8] += 1; n[n == 8] = 0
    y = np.where(E, np.floor(S + 0.5), y).astype(np.int16); n[E] = 0
    en = np.where(E, (Ln + MER), -99).astype(np.int16)
    yb = (y + MER).astype(np.int16); yb = np.where(change, yb, h0); nn = np.where(change, n, n0).astype(np.uint8); en = np.where(E, en, e0)
    croix = np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]])                                                   # berge : jamais plus basse que l'eau voisine
    haute = nd.maximum_filter(np.where(E, en, -99), footprint=croix); q = ~E & (haute > yb); yb[q] = haute[q]; nn[q] = 0
    # ---------------------------------------------------------------- matières, forêts, biomes là où la montagne a fondu
    champ = lambda l, o, g: B.champ(N, 1.0, l, 7 + g, o)  # noqa: E731
    br, mo = champ(26.0, 4, 80), champ(170.0, 4, 81)
    Sn = yb.astype(f32) + nn / 8 - MER; pente = nd.uniform_filter(np.hypot(*np.gradient(Sn)), 3)
    m, bi, fo, es = T["mat"].copy(), T["bio"].copy(), T["foret"].copy(), T["essence"].copy()
    froid = np.isin(bi, (10, 11))
    nue = np.isin(m, (MA.ROCHE, MA.ROCHE_BRUNE, MA.FALAISE, MA.GRAVIER, MA.NEIGE, MA.CORNICHE_HERBE, MA.CORNICHE_HERBE_BRUNE, MA.CORNICHE_NEIGE, MA.CORNICHE_NEIGE_BRUNE))
    fondu = nue & ~E & ~froid & ((W > 0.3) | (D0 < 0)) & (pente < 1.2) & (hf - Sn > 2) & ~tenu & ~obs
    dalle = fondu & (champ(60.0, 3, 131) + 0.25 * br > 0.34) & np.isin(m, (MA.ROCHE, MA.ROCHE_BRUNE, MA.FALAISE))       # quelques dalles de roche à fleur de sol
    m[fondu] = MA.HERBE; m[fondu & (champ(520.0, 3, 86) + 0.16 * br > 0.25)] = MA.HERBE_SECHE; m[dalle] = MA.ROCHE
    for a, b in ((MA.NEIGE, MA.HERBE), (MA.CORNICHE_NEIGE, MA.CORNICHE_HERBE), (MA.CORNICHE_NEIGE_BRUNE, MA.CORNICHE_HERBE_BRUNE)): m[(m == a) & ~froid & ~E] = b   # plus de neige sur des collines, même sur une butte gardée
    m[(T["mat"] == MA.NEIGE) & ~froid & ~E & (pente >= 1.2)] = MA.ROCHE; es[(es == 8) & ~froid] = 4
    # forêt : l'altitude et la pente ne la retiennent plus ; mêmes grandes taches que le reste de l'île, clairières gardées pour les bases
    gagne = ~E & ~froid & (W > 0.3) & (hf - Sn > 2) & ~dalle & np.isin(m, (MA.HERBE, MA.HERBE_SECHE, MA.MOUSSE))
    f = lisse(-0.10, 0.16, champ(330.0, 4, 82) + 0.15) * (0.65 + 0.6 * np.clip(champ(60.0, 3, 83) + 0.45, 0, 1)) * lisse(-0.02, 0.10, champ(34.0, 3, 140) + 0.22)
    f = (np.clip(f, 0, 1) * 255 * lisse(0.3, 0.8, W)).astype(np.uint8); fo = np.where(gagne, np.maximum(fo, f), fo)
    e2 = np.full((N, N), 1, np.uint8); e2[champ(210.0, 3, 84) > 0.13] = 2; e2[champ(260.0, 3, 85) > 0.10] = 5; e2[Sn + 26 * mo > 34] = 3
    q = gagne & (es == 0) & (fo > 5); es[q] = e2[q]; es[fondu & (fo <= 5)] = 0
    q = (gagne | fondu) & np.isin(bi, (4, 5, 6, 15)); bi[q] = np.where(fo[q] > 64, np.where(es[q] == 2, 6, 5), np.where(m[q] == MA.HERBE_SECHE, 15, 4))
    bilan = dict(terres_changees=round(100 * float((change & ~E).sum()) / float((hf >= 0).sum()), 1), sommet_avant=int(h0.max()), sommet_apres=int(yb.max()),
                 baisse_max=int((h0 - yb).max()), hausse_max=int((yb - h0).max()), eau_baissee=int((baisse > 0).sum()), fondu=int(fondu.sum()), dalles=int(dalle.sum()), foret_gagnee=int((gagne & (fo > 64) & (T["foret"] <= 64)).sum()))
    T.update(h=yb, n=nn, eau=en, mat=m, bio=bi, foret=fo, essence=es)
    return bilan, W


def tenus():
    """Écrit collines_tenus.npz : ce qui est bâti et ne doit pas bouger, relevé sur le plan de l'île (cache/plan.pkl et sorties/poses.json d'un « assembler.py plan »)."""
    import pickle
    occ = pickle.load(open(ICI.parent / "cache/plan.pkl", "rb"))["T"]["occupe"]; zz, xx = np.mgrid[0:N, 0:N] - 2048; cercles = np.zeros((N, N), bool); pres = np.zeros((N, N), bool)
    for z in PL.ZONES + PL.HAMEAUX: cercles |= np.hypot(xx - z["x"], zz - z["z"]) < z["r"] + 45
    for p in json.load(open(ICI.parent / "sorties/poses.json")):
        if p["ville"] in SUIVENT or not p["taille"][0]: continue
        m = max(p["taille"][0], p["taille"][2]); pres[max(0, p["z"] + 2048 - 16):p["z"] + 2048 + m + 16, max(0, p["x"] + 2048 - 16):p["x"] + 2048 + m + 16] = True
    desc = np.zeros((N, N), np.int8)
    tenu = ((occ > 0) & cercles) | (np.isin(occ, (7, 8, 9)) & pres)
    for _, x, z, r, d in DESCENDUS: q = np.hypot(xx - x, zz - z); desc[(occ > 0) & (occ != 4) & (q < r)] = d; tenu &= q > r + 60        # autour d'un sommet descendu, rien d'autre ne retient l'ancien relief
    np.savez_compressed(ICI / "collines_tenus.npz", tenu=np.packbits(tenu), descendu=desc); print("tenu : %d cases ; descendu : %d cases" % (tenu.sum(), (desc != 0).sum()))


def poser_rail(T):
    """Hauteurs et genres de la voie ferrée (routes/completer.hauteurs, réglages du dernier tracé) sur le terrain T, au même endroit."""
    sys.path.insert(0, str(ICI.parent / "routes"))
    import completer as C
    d = json.loads((ICI.parent / "routes/reseau.json").read_text(encoding="utf8")); v = C.Voie.lire(d["rail"], d["gares"]); s = C.Sol()
    s.y = T["h"].astype(f32) + 1 + T["n"].astype(f32) / 8; s.eau = T["eau"].astype(np.int16); s.mer = (s.eau == MER) & (T["h"] < MER); s.riv = (s.eau >= 0) & (T["h"] < s.eau) & ~s.mer; s._f = {}
    P = v.P; mer = s.masque(s.mer, P); riv = s.masque(s.riv, P); ye = np.where(mer | riv, s.masque(s.eau.astype(f32) + 1, P), 63.0)
    v.poser(s.lire(P, 8), (mer | riv, np.maximum(ye, 63.0)), pente=.042, tirant=4.0)
    return v, d


def rail(avant, apres, ecrire=True):
    """La voie ferrée garde son tracé ; ses hauteurs suivent le nouveau sol. Seul l'écart entre les deux poses est reporté sur la voie figée : rien ne bouge loin des collines."""
    a, d = poser_rail(avant); b, _ = poser_rail(apres); Q = np.array(d["rail"]["points"]); G = np.array(list(d["rail"]["genre"]))
    dy = np.where(np.abs(b.h - a.h) > 0.01, b.h - a.h, 0.0); h = Q[:, 1] + dy
    pres = nd.maximum_filter1d((np.abs(b.solv - a.solv) > 0.5).astype(np.uint8), 121, mode="wrap") > 0; Gn = np.where(pres, b.G, G)        # genres refaits là où le sol a bougé, à 60 points près
    Gn[pres & (G == "x")] = "x"                                                                                                           # passages à niveau : gardés
    for L, autre in (("T", "r"), ("P", "t")):                                                                                             # pas de bout d'ouvrage de quelques blocs à la couture
        m = Gn == L; lab, k = nd.label(np.r_[m, m]); court = np.isin(lab, [i + 1 for i, t in enumerate(nd.sum(np.r_[m, m], lab, range(1, k + 1))) if t < 10]); Gn[(court[:len(m)] | court[len(m):]) & m & pres] = autre
    def suites(g, L):
        m = g == L; k = np.flatnonzero(m & ~np.roll(m, 1)); return [(int(i), int(np.argmin(np.r_[m[i:], m[:i]]))) for i in k]
    o = ["voie ferrée : %d points sur %d changent de hauteur (de %.1f à %+.1f blocs) ; pente la plus forte %.3f (avant %.3f)" % ((dy != 0).sum(), len(dy), dy.min(), dy.max(), np.abs(np.diff(h)).max(), np.abs(np.diff(Q[:, 1])).max())]
    for L, nom in (("T", "viaducs"), ("P", "tunnels")):
        o.append("%s : %s -> %s" % (nom, [(l, int(Q[(i + l // 2) % len(Q), 0]), int(Q[(i + l // 2) % len(Q), 2])) for i, l in suites(G, L)], [(l, int(Q[(i + l // 2) % len(Q), 0]), int(Q[(i + l // 2) % len(Q), 2])) for i, l in suites(Gn, L)]))
    if ecrire:
        d["rail"] = dict(points=[[x, round(float(y), 3), z] for (x, _, z), y in zip(d["rail"]["points"], h)], genre="".join(Gn))
        json.dump(d, open(ICI.parent / "routes/reseau.json", "w", encoding="utf8"), ensure_ascii=False, separators=(",", ":"))
    return o


def controle(T, eau_avant):
    """Eau plus haute qu'une berge ; marches d'eau (une chute de plus d'un bloc entre deux cases d'eau voisines)."""
    o = []; E = T["eau"] > -90; croix = np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]])
    haute = nd.maximum_filter(np.where(E, T["eau"], -99), footprint=croix); o.append("berges plus basses que leur eau : %d" % int((~E & (haute > T["h"])).sum()))
    for nom, e in (("avant", eau_avant), ("après", T["eau"])):
        F = e > -90; bas = nd.minimum_filter(np.where(F, e, 999), footprint=croix); o.append("marches d'eau de plus d'un bloc, %s : %d" % (nom, int((F & (e - bas > 1)).sum())))
    return o


if __name__ == "__main__":
    if "tenus" in sys.argv: tenus(); raise SystemExit
    essai = next((Path(a.split("=", 1)[1]) for a in sys.argv if a.startswith("essai=")), None)
    z = np.load(ICI / "terrain.npz"); T = {k: z[k] for k in z.files}; avant = {k: T[k].copy() for k in ("h", "n", "eau")}
    bilan, W = collines(T); print(bilan)
    for l in controle(T, avant["eau"]) + rail(avant, T, ecrire=not essai): print("  ", l)
    if essai: essai.mkdir(parents=True, exist_ok=True); np.savez_compressed(essai / "terrain.npz", **T); np.save(essai / "masque.npy", W[::4, ::4])
    else:
        np.savez_compressed(ICI / "terrain.npz", **T)
        from terrain import empreinte
        empreinte(T)
