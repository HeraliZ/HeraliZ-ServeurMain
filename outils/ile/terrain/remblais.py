"""Remblais des routes et des chemins (29/12, revue de la carte : « un chemin porté par un mur de roche de 5 à 7 blocs »). Le tracé tient une route à sa pente : là où le sol
plonge sous elle, il la pose sur un remblai, et quand le talus ne peut plus rejoindre le sol en 14 blocs il le coupe par un mur de soutènement. Ici, c'est le sol qui vient
sous la route : une épaule d'herbe en pente douce à la place du mur. Au plan suivant, le tracé trouve le sol à la hauteur de la route et n'a plus de mur à poser.

    python terrain/coffre.py sortir ; python terrain/remblais.py [essai=dossier] [de=dossier] [tours=2] ; python terrain/coffre.py ranger

1. Les routes sont posées sur le terrain comme au début d'« assembler.py plan » : on y lit les murs de soutènement (routes/appliquer.py, `soutenir`) et la hauteur des voies.
2. Les murs de plus de SEUIL blocs « en pleine pente » sont traités. Restent tels quels, et sont comptés à part : les culées des ponts, les murs au bord de l'eau (une route
   de rive ou de quai : l'eau ne change pas), ceux qui touchent le bâti ou le rail, et les versants de plus de RAIDE (l'épaule y serait une falaise d'herbe).
3. Sous chaque tronçon de remblai qui porte un de ces murs, le sol monte à la hauteur de la voie, garde cette hauteur sur un replat de BERME blocs, puis redescend de la
   pente du versant plus DOUX par bloc (entre PENTE_MIN et PENTE_MAX) jusqu'à retrouver le sol. Le replat est nécessaire : le profil d'une route est le sol lissé sous
   son axe, il remonte donc d'un ou deux blocs quand le sol monte ; sans replat, son talus retombe dans le vide et le mur revient (essayé). On ne fait que monter. Ne
   changent pas : l'eau et le sol sous l'eau, le bâti tenu, les autres voies ; jamais plus de RIVE par bloc sur les premiers blocs au-dessus d'une rive ; un endroit qui
   fermerait une cuvette est remis comme avant.
4. Les routes sont reposées sur le nouveau terrain et les murs recomptés (`tours` : on recommence sur ce qui reste). Puis FINITION tours de finition, seulement là où
   une épaule vient d'être faite : la voie y est remontée d'un ou deux blocs et garde un muret de 2 ou 3 blocs. Monter encore le sol à la hauteur de la voie ne finit
   jamais (essayé : elle remonte à chaque fois) ; ce qui marche : le talus que le tracé vient de dessiner devient lui-même le terrain, jusque dans la boucle d'un lacet
   (c'est ce creux-là qui faisait juger la voie « perchée »). Relancé sur son propre résultat, il ne trouve plus que les murs qui restent."""
import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage as nd

ICI = Path(__file__).resolve().parent
ILE = ICI.parent
sys.path[:0] = [str(ILE), str(ICI)]
import cotes as CT  # noqa: E402

N, D = 4096, 2048
f32 = np.float32
SEUIL = 3                                     # un mur de plus de SEUIL blocs est à reprendre
PRES_PONT, PRES_EAU, PRES_BATI = 14, 8, 6     # culée de pont, mur de rive, mur contre le bâti ou le rail : laissés
RAIDE = 0.60                                  # versant trop raide pour une épaule d'herbe
DOUX, PENTE_MIN, PENTE_MAX = 0.3, 0.5, 0.75   # pente de l'épaule : celle du versant plus DOUX ; jamais plus que la pente la plus forte des terres (accidents.py, RAIDE)
RIVE = 0.6                                    # au-dessus d'une rive
BERME = 5.0                                   # replat gardé au bord de la voie : au plan suivant, la voie remonte un peu (son profil est lissé) et son talus doit tenir dessus
FINITION, FIN, PRES_FIN = 2, 1, 30            # tours de finition, leur seuil (un mur de plus de FIN bloc), et jusqu'où le talus de la voie devient du terrain autour du mur
LONG = 14                                     # le remblai est repris jusqu'à LONG blocs de part et d'autre du mur
MARGE = 70                                    # fenêtre de travail autour d'un endroit
GENRES = ("en pleine pente", "culée de pont", "au bord de l'eau", "contre le bâti ou le rail")


def voies(T):
    """Les routes posées sur ce terrain, comme au début du plan : (sol avant les routes, sol après, occupe, murs [(x, z, hauteur, voie, rail)], noms des voies)."""
    import assembler as A
    A.R.charger()
    U = {k: np.array(v) for k, v in T.items()}; U["occupe"] = np.zeros(U["mat"].shape, np.uint8)
    A.GREFFE.terrain(U)
    avant = U["h"].astype(f32) + U["n"] / 8.0
    villes = A.GREFFE.composer(A.lire_villes())
    sys.path.insert(0, str(ILE / "villes"))
    import _anciens as ANCIENS
    villes = ANCIENS.zones(villes, A.R)
    ap = A.module(ILE / "routes/appliquer.py", "ile_appliquer")
    ap.pour_le_mod = lambda *a, **k: None                                        # rien n'est écrit : c'est le plan qui écrit les tracés du mod
    U, _ = ap.appliquer(U, {"general": json.loads((ILE / "routes/reseau.json").read_text()), "villes": [dict(v, ville=n) for n, l, _ in villes for v in l],
                            "presentes": [n for n, _, _ in villes]})
    v = ap.appliquer.v
    return avant, U["h"].astype(f32) + U["n"] / 8.0, U["occupe"], [m for m in v.murs_l if not m[4]], [getattr(r, "nom", "?") for r in v.routes]


def compter(murs, occ, E):
    """(hauteur du mur par case, genre par case : 0 en pleine pente, 1 culée, 2 rive, 3 bâti ou rail)."""
    g = np.zeros((N, N), np.int16)
    for x, z, h, _, _ in murs: g[z + D, x + D] = max(g[z + D, x + D], h)
    pont = nd.distance_transform_edt(occ != 5) <= PRES_PONT; eau = nd.distance_transform_edt(~E) <= PRES_EAU; bati = nd.distance_transform_edt(~np.isin(occ, (4, 7, 8, 9))) <= PRES_BATI
    return g, np.where(pont, 1, np.where(eau, 2, np.where(bati, 3, 0)))


def dire(g, genre, titre):
    o = ["%s : %d cases de mur de route ou de chemin, dont %d de plus de %d blocs (%d de plus de 5 ; le plus haut : %d)" % (titre, int((g > 0).sum()), int((g > SEUIL).sum()), SEUIL, int((g > 5).sum()), int(g.max()))]
    for k, nom in enumerate(GENRES):
        m = genre == k; o.append("   %-26s : %4d cases de plus de %d blocs, %3d de plus de 5, le plus haut %d" % (nom, int(((g > SEUIL) & m).sum()), SEUIL, int(((g > 5) & m).sum()), int(g[m].max())))
    return o


def marches(sol, occ, g):
    """Cases au bord des voies (hors murs, ponts et rail) où la surface fait une marche de plus de SEUIL blocs : ce qu'un mur ôté ne doit pas laisser à sa place."""
    m = np.zeros(sol.shape, f32)
    d = np.abs(np.diff(sol, axis=0)); m[:-1] = np.maximum(m[:-1], d); m[1:] = np.maximum(m[1:], d)
    d = np.abs(np.diff(sol, axis=1)); m[:, :-1] = np.maximum(m[:, :-1], d); m[:, 1:] = np.maximum(m[:, 1:], d)
    zone = nd.binary_dilation(np.isin(occ, (1, 2, 3)), iterations=4) & ~nd.binary_dilation(g > 0, iterations=2) & ~nd.binary_dilation(np.isin(occ, (4, 5)), iterations=4)
    return int(((m > SEUIL) & zone).sum())


def endroits(g, genre, seuil=SEUIL, dans=None):
    """Les endroits (murs voisins) qui ont un mur de plus de `seuil` blocs en pleine pente (dans le masque `dans`) : [(hauteur, cases, x, z, étiquette)], et les étiquettes."""
    lab, k = nd.label(nd.binary_dilation(g > 0, np.ones((7, 7)))); lab = lab * (g > 0); o = []
    fort = (g > seuil) & (genre == 0) & (True if dans is None else dans)
    for i in np.unique(lab[fort]):
        zz, xx = np.nonzero((lab == i) & fort); o.append((int(g[zz, xx].max()), len(zz), int(xx.mean()) - D, int(zz.mean()) - D, int(i)))
    return sorted(o, reverse=True), lab


def _borner(env, a, b, o, e, t, niveau, source, p, large=PENTE_MAX):
    """L'enveloppe ne dépasse ni les autres voies ni le bâti tenu (p par bloc à partir d'eux), ni les rives (RIVE par bloc sur les premiers blocs, `large` ensuite).
    Le remblai lui-même y est soumis : entre les deux branches d'un lacet trop serré, ou contre un lieu tenu, le sol ne peut pas monter et le mur reste (sinon, à sa
    place, une marche de terre à pic : vu au premier essai)."""
    autres = np.isin(o, (1, 2, 4, 5)) & ~source
    if autres.any():
        d, (iz, ix) = nd.distance_transform_edt(~autres, return_indices=True); env = np.minimum(env, b[iz, ix] + p * np.maximum(0, d - 1).astype(f32))
    if t.any():
        d, (iz, ix) = nd.distance_transform_edt(~t, return_indices=True); env = np.minimum(env, a[iz, ix] + p * np.maximum(0, d - 1).astype(f32))
    if e.any():
        d, (iz, ix) = nd.distance_transform_edt(~e, return_indices=True); d = np.maximum(0, d - 1).astype(f32)
        env = np.minimum(env, niveau[iz, ix] + RIVE * np.minimum(d, PRES_EAU + 4) + large * np.maximum(0, d - PRES_EAU - 4))
    return env


def finir(hf, sol, occ, E, lv, tenu, mur, w):
    """Finition d'un endroit déjà repris : le talus de la voie devient le terrain (dans la boucle d'un lacet aussi), et le sol continue sous lui à RIVE par bloc."""
    a, b, o, e, t, m = hf[w], sol[w], occ[w], E[w], tenu[w], mur[w]
    loin = nd.distance_transform_edt(~m); pres = loin <= PRES_FIN
    talus = (o == 3) & pres & ~t & ~e & (b > a + 0.06)
    if not talus.any():
        return None, 0.0
    source = talus | (np.isin(o, (1, 2)) & pres)
    d, (iz, ix) = nd.distance_transform_edt(~source, return_indices=True); env = np.where(talus, b, b[iz, ix] - RIVE * np.maximum(0, d - 0.5).astype(f32))
    env = _borner(env, a, b, o, e, t, lv[w], source, PENTE_MAX, 2.0)             # le talus de la voie est déjà là : seule la rive elle-même reste douce
    env = np.minimum(env, a + PENTE_MAX * np.maximum(0, PRES_FIN + 15 - loin).astype(f32))                              # et tout s'éteint en pente au bout de l'endroit
    libre = ~e & ~t & ((o == 0) | talus)
    return np.where(libre & (env > a + 0.06), env, a).astype(f32), RIVE


def epaule(hf, sol, occ, E, lv, tenu, mur, w):
    """Le sol d'un endroit, dans la fenêtre w : le remblai qui porte le mur devient du terrain, avec une épaule en pente douce. -> (nouveau sol, pente) ou (None, pente)."""
    a, b, o, e, t, m = hf[w], sol[w], occ[w], E[w], tenu[w], mur[w]
    gz, gx = np.gradient(nd.gaussian_filter(a, 2.5)); pente = np.hypot(gx, gz)
    autour = nd.binary_dilation(m, iterations=3) & ~np.isin(o, (1, 2)) & ~e
    versant = float(np.percentile(pente[autour], 70)) if autour.any() else 0.0
    if versant > RAIDE:
        return None, versant
    p = float(np.clip(versant + DOUX, PENTE_MIN, PENTE_MAX))
    remblai = np.isin(o, (1, 2, 3)) & (b > a + 0.6) & ~t & ~e
    lab, _ = nd.label(remblai, np.ones((3, 3))); source = np.isin(lab, np.unique(lab[nd.binary_dilation(m, iterations=2) & remblai])) & remblai & (nd.distance_transform_edt(~m) <= LONG)
    if not source.any():
        return None, versant
    voie = source & np.isin(o, (1, 2))
    if not voie.any():
        return None, versant
    haut = np.where(voie, b, -99.0); env = np.full(a.shape, -99.0, f32)
    for L in np.unique(np.floor(haut[voie] * 2) / 2):                            # enveloppe : un replat de BERME blocs au bord de la voie, puis p par bloc vers le bas
        env = np.maximum(env, L - p * np.maximum(0, nd.distance_transform_edt(haut < L) - BERME).astype(f32))
    env = np.where(source, np.maximum(b, env), env)
    env = _borner(env, a, b, o, e, t, lv[w], source, p)
    libre = ~e & ~t & (np.isin(o, (0, 3)) | source)
    return np.where(libre & (env > a + 0.06), env, a).astype(f32), p


def combler(T, tours=2, finition=FINITION):
    """Monte le sol sous les remblais à mur. Écrit T ; rend les lignes du compte rendu."""
    tenu = CT.fixes(); o = []; repris = np.zeros((N, N), bool)
    for tour in range(tours + finition):
        fin = tour >= tours                                                      # finition : seulement là où une épaule vient d'être faite, et dès 2 blocs de mur
        if fin and not repris.any(): break
        seuil, faire = (FIN, finir) if fin else (SEUIL, epaule)
        hf, E, mer, lv = CT.lire(T, np.s_[:, :]); f0 = CT.fonds(hf, E, lv)[0]
        avant, sol, occ, murs, noms = voies(T); g, genre = compter(murs, occ, E)
        if tour == 0: o += dire(g, genre, "avant") + ["   marches de plus de %d blocs au bord des voies, hors murs : %d" % (SEUIL, marches(sol, occ, g))]
        lieux, lab = endroits(g, genre, seuil, nd.binary_dilation(repris, iterations=3) if fin else None)
        if not lieux: break
        def poser(liste):
            neuf = hf.copy(); faits = []
            for haut, cases, x, z, i in liste:
                zz, xx = np.nonzero(lab == i); w = np.s_[max(0, zz.min() - MARGE):min(N, zz.max() + MARGE), max(0, xx.min() - MARGE):min(N, xx.max() + MARGE)]
                s, p = faire(neuf, sol, occ, E, lv, tenu, (lab == i) & (g > seuil - 1) & (genre == 0), w)
                if s is None:
                    if liste is lieux: o.append("   laissé : mur de %d blocs vers (%d, %d), versant de %.2f par bloc ou rien à remblayer" % (haut, x, z, p))
                    continue
                neuf[w] = s; faits.append((haut, cases, x, z, i, w, p))
            return neuf, faits
        neuf, faits = poser(lieux)
        for _ in range(4):                                                       # un endroit qui fermerait une cuvette est laissé : on repose les autres
            f1 = CT.fonds(neuf, E, lv)[0] & ~f0
            if not f1.any(): break
            pires = [q for q in faits if f1[q[5]].any()]
            for q in pires: o.append("   laissé : mur de %d blocs vers (%d, %d), l'épaule fermerait une cuvette" % (q[0], q[2], q[3]))
            neuf, faits = poser([q[:5] for q in faits if q not in pires])
        bouge = neuf > hf + 0.06; repris |= bouge
        e8 = np.round(neuf * 8).astype(np.int32); T["h"] = np.where(bouge, e8 // 8, T["h"]).astype(T["h"].dtype); T["n"] = np.where(bouge, e8 % 8, T["n"]).astype(T["n"].dtype)
        o.append(("finition" if fin else "tour") + " %d : %d endroits repris (%s), %d cases montées, %.1f blocs au plus" % (tour + 1, len(faits), ", ".join("(%d, %d) %d blocs, pente %.2f" % (q[2], q[3], q[0], q[6]) for q in faits[:60]),
                                                                                         int(bouge.sum()), float((neuf - hf).max()) if bouge.any() else 0))
        if not bouge.any(): break
    hf, E, mer, lv = CT.lire(T, np.s_[:, :])
    avant, sol, occ, murs, noms = voies(T); g, genre = compter(murs, occ, E); o += dire(g, genre, "après") + ["   marches de plus de %d blocs au bord des voies, hors murs : %d" % (SEUIL, marches(sol, occ, g))]
    for haut, cases, x, z, i in endroits(g, genre)[0][:40]:
        o.append("   reste : mur de %d blocs (%d cases de plus de %d) vers (%d, %d)" % (haut, cases, SEUIL, x, z))
    return o


if __name__ == "__main__":
    import collines as CO
    a = sys.argv[1:]; essai = next((Path(q.split("=", 1)[1]) for q in a if q.startswith("essai=")), None); source = next((Path(q.split("=", 1)[1]) for q in a if q.startswith("de=")), ICI)
    tours = next((int(q.split("=", 1)[1]) for q in a if q.startswith("tours=")), 2)
    z = np.load(source / "terrain.npz"); T = {k: z[k] for k in z.files}; avant = {k: T[k].copy() for k in ("h", "n", "eau")}
    hf, E, mer, lv = CT.lire(T, np.s_[:, :]); f0 = CT.fonds(hf, E, lv)[0]
    for l in combler(T, tours): print(l[:1400], flush=True)
    bouge = (T["h"] != avant["h"]) | (T["n"] != avant["n"])
    hf, E, mer, lv = CT.lire(T, np.s_[:, :]); f1 = CT.fonds(hf, E, lv)[0]
    print("  cases changées : %d ; cases d'eau changées : %d ; sol sous l'eau changé : %d ; cases de cuvette nouvelles : %d ; bâti tenu changé : %d" % (
        int(bouge.sum()), int((T["eau"] != avant["eau"]).sum()), int(((avant["eau"] > -90) & bouge).sum()), int((f1 & ~f0).sum()), int((bouge & CT.fixes()).sum())))
    for l in CO.controle(T, avant["eau"]) + CO.rail(avant, T, ecrire=not essai): print("  ", l[:260])
    if essai: essai.mkdir(parents=True, exist_ok=True); np.savez_compressed(essai / "terrain.npz", **T)
    else:
        np.savez_compressed(ICI / "terrain.npz", **T)
        from terrain import empreinte
        empreinte(T)
