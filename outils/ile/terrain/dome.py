"""Le Bunker du Pic enterré dans une colline d'herbe (29/12, revue de la carte : « c'est une falaise, c'est un pic » ; le propriétaire veut « des sortes de sphères qui
montent un peu, un peu plat, et qui redescendent »). Les salles ont 23 blocs de haut : le dôme ne peut pas descendre, alors c'est le sol qui monte autour de lui.

    python terrain/coffre.py sortir ; python terrain/dome.py [essai=dossier] [de=dossier] ; python terrain/coffre.py ranger

La colline est l'enveloppe du dôme : de chaque case de son dessus, le sol redescend de PENTE par bloc, sur tous les côtés (rayon : 80 blocs environ au-delà de la roche).
Elle est écrite dans le terrain, y compris au-dessus du dôme (l'assembleur pose la roche et les salles dedans : il ne reste à l'air que ce qui dépasse). Elle s'efface :
- autour de la cour : le plafond de batiments/bunker_pic.py (`berges`), qui monte depuis le bord de la dalle (deux épaulements d'herbe, la roche seulement au bloc de la porte) ;
- le long du chemin d'accès C3 et du sentier qui en part vers le refuge : le sol ne monte que de BORD par bloc en s'éloignant d'eux (le sentier grimpe de RAMPE au plus) ;
- devant la baie de l'observatoire : rien plus haut que son appui, et la vue descend vers le lac ;
- près de l'eau : jamais plus de PENTE par bloc au-dessus d'une rive ; aucune case d'eau ne change ;
- au nord, la gorge garde un fond de GORGE blocs de large contre son versant d'en face (elle n'est pas barrée : aucune cuvette nouvelle, compté).
On ne fait que monter. Le refuge et son sentier, à l'ouest, montent avec le sol (ils suivent le terrain au plan suivant). Peut être relancé : une fois le dôme recouvert, la passe ne fait plus rien (pour la refaire, repartir du terrain d'avant)."""
import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage as nd

ICI = Path(__file__).resolve().parent
ILE = ICI.parent
sys.path[:0] = [str(ILE), str(ICI)]
import cotes as CT  # noqa: E402
import matieres as MA  # noqa: E402

N, D = 4096, 2048
f32 = np.float32
NOM = "bunker_pic"
MARGE = 120                                   # la colline est calculée jusqu'à MARGE blocs autour du volume
PENTE = 0.38                                  # pente de la colline (0,3 à 0,4 demandé)
BORD, RAMPE = 0.40, 0.20                      # au bord d'un chemin gardé à sa hauteur ; montée la plus forte du sentier (routes/voirie.py : 0,25 pour un sentier)
BAIE = (16.0, 0.28, 0.5)                      # devant la baie : dessus de son appui, pente de la vue vers le lac, évasement du vallon
BOMBE = 30.0                                  # la colline s'arrondit sur BOMBE blocs à partir du dessus du dôme avant de prendre sa pente
ONDE, ROND = 0.15, 6.0                        # la pente varie de ONDE d'un versant à l'autre ; arrondi du sommet et du pied (blocs)
JOINT = 35                                    # un sentier dont un bout est à moins de JOINT blocs du chemin d'accès le rejoint (l'assembleur le prolonge jusqu'à lui)
CREUX = 0.3                                   # une cuvette que la colline fermerait est comblée jusqu'à son seuil
LISSE = 2.5                                   # arrondi des plis que laissent le sentier et le vallon de la baie
DEJA = 0.5                                    # plus de la moitié du dôme déjà sous la colline : la passe est faite
GORGE, FOND = 14, 76.0                        # largeur du fond gardé au nord ; ce qui est plus bas que FOND est le fond de la gorge


def _pose():
    sys.path.insert(0, str(ILE / "villes"))
    import bunkers
    p = next(q for q in bunkers.POSES if q[0] == NOM)
    return {"graine": p[1], "x": p[2], "z": p[3], "quarts": p[4], "y": p[5]["y"]}


def _volume(p):
    import registre as R
    if NOM not in R.TOUS:
        R.charger([ILE / "batiments" / (NOM + ".py")])
    return R.construire(NOM, p["graine"])


def _vers_le_monde(a, quarts):
    """Un tableau [z, x] du repère du bâtiment, tourné comme Volume.tourne."""
    for _ in range(quarts % 4):
        a = np.rot90(a, -1)
    return a


def forme(p=None):
    """La colline voulue autour du volume, dans le monde : (dessus du sol au-dessus de la cour [z, x], coin x, coin z, cour, pied). Tout est calculé dans le repère du bâtiment,
    sur le volume construit, puis tourné."""
    import blocs as B
    p = p or _pose()
    v = _volume(p); b = v.berges; M = MARGE
    bat = next(q for k, q in sys.modules.items() if k.endswith(NOM) and hasattr(q, "NATURE"))
    a = v.a[v.cave:]; roc = np.isin(a, [B.ID(k) for k in bat.NATURE]); roc[:, b["cour"]] = False
    haut = np.where(roc.any(0), a.shape[0] - 1 - np.argmax(roc[::-1], 0), -99)
    G = np.full((v.p + 2 * M, v.l + 2 * M), -99, np.int32); G[M:M + v.p, M:M + v.l] = haut
    g = nd.gaussian_filter(np.random.default_rng(291231).random(G.shape), 28); doux = (PENTE * (1 - ONDE * (g - g.min()) / np.ptp(g))).astype(f32)
    env = np.full(G.shape, -99.0, f32)
    for L in range(1, int(haut.max()) + 1):                                      # enveloppe : de chaque case du dessus, PENTE par bloc vers le bas (un peu moins par endroits)
        d = nd.distance_transform_edt(G < L).astype(f32)                         # en dôme : presque plat près du dessus, la pleine pente à partir de BOMBE blocs
        env = np.maximum(env, L - doux * np.where(d < BOMBE, d * d / (2 * BOMBE), d - BOMBE / 2))
    env = np.maximum(nd.gaussian_filter(env, ROND), G)                           # sommet et pied arrondis : ni arête, ni pli au bas de la pente
    z, x = np.mgrid[-M:v.p + M, -M:v.l + M].astype(f32)
    cap = np.full(G.shape, 99.0, f32)
    for bx, bz, pente in b["bord"]:                                              # autour de la cour, au-delà du volume aussi : les mêmes cônes que le plafond du bâtiment
        cap = np.minimum(cap, pente * np.maximum(0, np.hypot(x - bx, z - bz) - 0.5))
    cap[M:M + v.p, M:M + v.l] = np.where(b["front"], haut + 1, b["plafond"])             # dans le volume : le plafond du bâtiment, à la case près ; un bloc d'herbe sur le bloc de la porte
    cour = np.zeros(G.shape, bool); cour[M:M + v.p, M:M + v.l] = b["cour"]; cap[cour] = 0
    h0, vue, evase = BAIE                                                        # la baie de l'observatoire : mur ouest du volume, z 26 à 52 ; devant elle, un vallon évasé
    V = (x < 9) & (np.abs(z - 39) <= 13 + evase * (8 - x)); d, (iz, ix) = nd.distance_transform_edt(~V, return_indices=True)
    cap = np.minimum(cap, np.where(G >= 0, 99, nd.gaussian_filter((h0 - vue * (8 - x))[iz, ix] + PENTE * d.astype(f32), ROND)))     # devant le mur seulement : le toit garde sa terre
    S = np.minimum(env, cap); pied = np.zeros(G.shape, bool); pied[M:M + v.p, M:M + v.l] = (v.a[max(0, v.cave - 9):v.cave + 1] != 0).any(0)
    q = p["quarts"]; S, cour, pied = (_vers_le_monde(t, q) for t in (S, cour, pied))
    return S, p["x"] - M, p["z"] - M, cour, pied, p["y"] + 1.0


def _axes(x0, z0, forme_):
    """Chemins de la fenêtre : (axe du chemin d'accès C3 [n, 2], sentiers des lieux qui touchent la fenêtre)."""
    P, L = forme_
    d = json.loads((ILE / "routes/reseau.json").read_text(encoding="utf8"))
    dans = lambda q: ((q[:, 0] >= x0) & (q[:, 0] < x0 + L) & (q[:, 1] >= z0) & (q[:, 1] < z0 + P))  # noqa: E731
    gen = [np.array(r["points"], float)[:, :2] for r in d["routes"] if dans(np.array(r["points"], float)[:, :2]).any()]
    sys.path.insert(0, str(ILE / "villes"))
    import petits_lieux
    sen = [np.array(q["points"], float) for q in getattr(petits_lieux, "VOIES", []) if q.get("classe") in ("sentier", "chemin") and dans(np.array(q["points"], float)).any()]
    return gen, sen


def _dense(P, pas=0.5):
    out = [P[:1]]
    for a, b in zip(P[:-1], P[1:]):
        k = max(1, int(np.hypot(*(b - a)) / pas)); out.append(a + (b - a) * (np.arange(1, k + 1) / k)[:, None])
    return np.concatenate(out)


def enterrer(T):
    S, x0, z0, cour, pied, cible = forme(); P, L = S.shape
    w = np.s_[z0 + D:z0 + D + P, x0 + D:x0 + D + L]
    hf, E, mer, lv = CT.lire(T, w); sol = (hf + 1).astype(f32)                   # dessus du sol
    voulu = (cible + S).astype(f32)
    haut = pied & ~cour & (S > 2)
    if (sol[haut] >= voulu[haut] - 1).mean() > DEJA:                             # déjà enterré : on ne recommence pas (les règles du chemin et de la gorge lisent le sol du moment)
        return "colline du %s : déjà faite, rien ne bouge" % NOM
    gen, sen = _axes(x0, z0, (P, L))

    def grille(pts):                                                             # cases traversées par un axe, et longueur parcourue à chaque case
        q = _dense(pts); s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(q, axis=0).T))])
        k, i = np.floor(q[:, 1]).astype(int) - z0, np.floor(q[:, 0]).astype(int) - x0; ok = (k >= 0) & (k < P) & (i >= 0) & (i < L)
        return k[ok], i[ok], s[ok]
    acces = np.zeros((P, L), bool)
    for pts in gen:                                                              # le chemin d'accès reste à sa hauteur : le sol ne monte que de BORD par bloc à partir de son bord
        k, i, _ = grille(pts); acces[k, i] = True
    da = nd.distance_transform_edt(~acces) if acces.any() else np.full((P, L), 999.0)
    for pts in sen:                                                              # un sentier qui part du chemin d'accès monte sur la colline de RAMPE par bloc au plus
        k, i, s = grille(pts)
        bouts = [j for j in (0, len(k) - 1) if len(k) and da[k[j], i[j]] < JOINT]
        if not bouts: continue                                                   # il ne touche pas le chemin d'accès : il monte avec le sol
        j0 = bouts[0]; g = sol[k[j0], i[j0]] + RAMPE * np.abs(s - s[j0]); axe = np.full((P, L), np.inf, f32); np.minimum.at(axe, (k, i), g.astype(f32))
        d, (iz, ix) = nd.distance_transform_edt(~np.isfinite(axe), return_indices=True)
        voulu = np.minimum(voulu, axe[iz, ix] + BORD * np.maximum(0, d - 2.5).astype(f32))
    voulu = np.where(pied, voulu, np.minimum(nd.gaussian_filter(voulu, LISSE), cible + S)).astype(f32)      # plis effacés hors du dôme, sans jamais dépasser la forme voulue
    if acces.any():
        d, (iz, ix) = nd.distance_transform_edt(~acces, return_indices=True)
        voulu = np.minimum(voulu, sol[iz, ix] + BORD * np.maximum(0, d - 3).astype(f32))
    if E.any():                                                                  # au-dessus d'une rive, jamais plus de PENTE par bloc
        d, (iz, ix) = nd.distance_transform_edt(~E, return_indices=True)
        voulu = np.minimum(voulu, lv[iz, ix] + 1.0 + PENTE * np.maximum(0, d - 1).astype(f32))
    # la gorge du nord n'est pas barrée : son fond reste libre sur GORGE blocs, contre le versant d'en face
    fond = ~E & (sol < FOND); lab, k = nd.label(fond)
    if k:
        t = np.bincount(lab.ravel()); t[0] = 0; fond = lab == int(np.argmax(t))
        loin = nd.distance_transform_edt(~pied)                                  # le versant d'en face : le bord du fond le plus loin du dôme
        bord = fond & ~nd.binary_erosion(fond, iterations=2); face = bord & (loin > np.quantile(loin[bord], 0.5))
        garde = fond & (nd.distance_transform_edt(~face) <= GORGE)
        d, (iz, ix) = nd.distance_transform_edt(~garde, return_indices=True)
        voulu = np.minimum(voulu, sol[iz, ix] + PENTE * d.astype(f32))
    monte = ~E & ~cour & (voulu > sol + 0.06)
    neuf = np.where(monte, voulu, sol)
    # une cuvette que la colline fermerait (le replat sous le niveau du lac, au sud) est comblée jusqu'à son seuil : le pied de la colline rejoint la rive de plain-pied
    m = 150; a, b, c, d_ = max(0, z0 + D - m), min(N, z0 + D + P + m), max(0, x0 + D - m), min(N, x0 + D + L + m); W = np.s_[a:b, c:d_]; ici = np.s_[z0 + D - a:z0 + D - a + P, x0 + D - c:x0 + D - c + L]
    hg, Eg, _, lg = CT.lire(T, W); s0 = np.where(Eg, np.maximum(lg, hg), hg).astype(f32) + 1; s1 = s0.copy(); s1[ici] = np.where(E, s1[ici], neuf)
    n0, n1 = CT._inonder(s0), CT._inonder(s1); creux = (n1 - s1 > CREUX) & (n1 > n0 + 0.2) & ~Eg
    C = np.zeros(creux.shape, bool); C[ici] = cour; lab, k = nd.label(creux)     # sauf le creux d'un bloc de la cour elle-même, que le chemin d'accès ouvre au plan suivant
    if k: creux &= ~np.isin(lab, np.unique(lab[nd.binary_dilation(C, iterations=3)]))
    comble = np.where(creux, n1, s1)
    bouge = ~Eg & (comble > s0 + 0.06)
    e8 = np.round((comble - 1) * 8).astype(np.int32)
    T["h"][W] = np.where(bouge, e8 // 8, T["h"][W]); T["n"][W] = np.where(bouge, e8 % 8, T["n"][W])
    nu = bouge & np.isin(T["mat"][W], (MA.ROCHE, MA.ROCHE_BRUNE, MA.FALAISE, MA.GRAVIER, MA.TERRE, MA.BOUE))
    T["mat"][W] = np.where(nu, MA.HERBE, T["mat"][W])
    return "colline du %s : %d cases montées (%.1f blocs au plus), dont %d au-dessus du dôme et %d d'un creux comblé ; sommet à %.0f, cour à %.0f" % (
        NOM, int(bouge.sum()), float((comble - s0).max()), int((monte & pied).sum()), int(creux.sum()), float(neuf.max()), cible)


if __name__ == "__main__":
    import collines as CO
    a = sys.argv[1:]; essai = next((Path(q.split("=", 1)[1]) for q in a if q.startswith("essai=")), None); source = next((Path(q.split("=", 1)[1]) for q in a if q.startswith("de=")), ICI)
    z = np.load(source / "terrain.npz"); T = {k: z[k] for k in z.files}; avant = {k: T[k].copy() for k in ("h", "n", "eau")}
    hf, E, mer, lv = CT.lire(T, np.s_[:, :]); f0 = CT.fonds(hf, E, lv)[0]
    print(enterrer(T)); bouge = (T["h"] != avant["h"]) | (T["n"] != avant["n"])
    hf, E, mer, lv = CT.lire(T, np.s_[:, :]); f1 = CT.fonds(hf, E, lv)[0]
    print("  cases d'eau changées : %d ; sol sous l'eau changé : %d ; cases de cuvette nouvelles : %d" % (
        int((T["eau"] != avant["eau"]).sum()), int(((avant["eau"] > -90) & bouge).sum()), int((f1 & ~f0).sum())))
    for l in CO.controle(T, avant["eau"]) + CO.rail(avant, T, ecrire=not essai): print("  ", l[:260])
    if essai: essai.mkdir(parents=True, exist_ok=True); np.savez_compressed(essai / "terrain.npz", **T)
    else:
        np.savez_compressed(ICI / "terrain.npz", **T)
        from terrain import empreinte
        empreinte(T)
