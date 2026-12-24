#!/usr/bin/env python3
"""Texture du Kukri HeraliZ : acier satiné brossé dans le sens de la lame, trempe visible le long du tranchant, gorge
noircie, palissandre et laiton du manche, usure fine des arêtes."""
import numpy as np

import kukri_modele as K
from peinture import Photo, Toile, acier, bruit, fbm, marche, melange, rayures


def peindre(k, ombres=96):
    F = k.F
    F.ranger()
    T = Toile(F)
    T.ombres(ombres)
    P, C, ao = T.P, T.C, T.ao
    q = P[:, :2]
    # ---------------------------------------------------------------- lame
    ZL = ("joue", "plat", "talon", "ame", "biseau", "fil", "chanfrein", "dos", "gorge", "gorge_haut", "gorge_bas", "gorge_bout", "talon_bout",
          "talon_dessous", "cho", "cran", "cran_flanc")
    il = T.zones(*ZL)
    xs, ds = k.dos.projette(q[il])
    xf, df = k.fil.projette(q[il])
    xe, de = k.epaule.projette(q[il])
    X = {n: np.zeros(T.n) for n in ("xs", "ds", "xf", "df", "de")}
    for n, v in (("xs", xs), ("ds", np.abs(ds)), ("xf", xf), ("df", np.abs(df)), ("de", np.abs(de))):
        X[n][il] = v
    cote = np.where(P[:, 2] > 0, 0.0, 40.0)      # les deux joues ne sont pas pareilles

    def reflet(t):
        """Reflet large du ciel sur le métal, en biais sur la lame."""
        return (0.085 * np.sin(t * 0.95 + 0.4) + 0.05 * np.sin(t * 2.1 + 2.2)
                + 0.13 * np.exp(-((t - 4.3) / 0.55) ** 2) + 0.10 * np.exp(-((t - 8.6) / 0.8) ** 2) - 0.07 * np.exp(-((t - 6.2) / 0.7) ** 2))
    for z in ("joue", "plat", "talon", "ame"):
        i = T.zones(z)
        a, w = X["xs"][i], X["ds"][i]
        c = acier((138, 143, 150), a + cote[i], w, 11, 1.15)
        c *= (1 + reflet(a * 0.8 + w * 1.15))[:, None]
        # épaule : filet clair usé
        u = np.exp(-(X["de"][i] / 0.045) ** 2) * (0.35 + 0.65 * marche(0.35, 0.6, fbm(np.stack([X["xf"][i] * 2.2, cote[i]], 1), 3, 5)))
        c = melange(c, (214, 218, 223), 0.80 * u * (X["de"][i] < 0.3))
        # patine : quelques nuages plus sombres et plus chauds vers le talon
        p = marche(0.52, 0.78, fbm(np.stack([a * 0.8 + cote[i], w * 1.3], 1), 4, 23)) * 0.30
        c = melange(c, c.mean(1, keepdims=True) * np.array([[0.84, 0.82, 0.80]]), p)
        C[i] = c
    i = T.zones("biseau")
    a, w = X["xf"][i], X["df"][i]
    c = acier((160, 165, 172), a + cote[i], w, 31, 1.05)
    c *= (1 + 0.9 * reflet(a * 0.8 + 1.6 - w * 0.7))[:, None]
    large = np.maximum(0.5, k.largeur_biseau(a))
    v = (w / large).clip(0, 1.2)                              # 0 au tranchant, 1 à l'épaule
    c *= (1.03 - 0.17 * marche(0.55, 1.05, v))[:, None]        # le creux du biseau s'assombrit sous l'épaule
    # trempe : ligne ondulée, acier dur plus clair et mat au bord
    ligne = 0.50 + 0.085 * np.sin(a * 2.0 + 0.6) + 0.06 * np.sin(a * 4.3 + 1.1) + 0.05 * np.sin(a * 9.1) + 0.16 * (fbm(np.stack([a * 1.6, cote[i]], 1), 3, 41) - 0.5)
    ligne = np.minimum(ligne, large * 0.62)
    dur = marche(0.05, -0.05, w - ligne)
    grain = bruit(np.stack([a * 17, w * 17], 1), 47) - 0.5
    w_biseau = w
    c = melange(c, np.array([190, 194, 199.0]) * np.ones((len(i), 1)) * (1 + 0.07 * grain)[:, None], 0.72 * dur)
    c = melange(c, (236, 239, 242), 0.70 * np.exp(-((w - ligne) / 0.032) ** 2))
    c = melange(c, c * 0.88, 0.8 * np.exp(-((w - ligne - 0.11) / 0.07) ** 2))
    C[i] = c
    i = T.zones("fil")
    a, w = X["xf"][i], X["df"][i]
    af = bruit(np.stack([(a * 0.9 + w * 1.3) * 13, w * 2], 1), 53) - 0.5
    c = np.array([222, 226, 230.0]) * (1 + 0.10 * af)[:, None]
    c *= (0.94 + 0.08 * marche(0.20, 0.02, w))[:, None]
    C[i] = c
    i = T.zones("dos")
    C[i] = acier((128, 132, 139), X["xs"][i], P[i, 2] + 3, 61, 1.2) * (1 + 0.5 * reflet(X["xs"][i]))[:, None]
    i = T.zones("chanfrein")
    us = fbm(np.stack([X["xs"][i] * 1.3, cote[i]], 1), 3, 67)
    C[i] = acier((192, 197, 203), X["xs"][i], X["ds"][i], 63, 0.7) * (0.95 + 0.12 * us)[:, None]
    i = T.zones("gorge")
    m = (X["ds"][i] - K.GORGE[0]) / (K.GORGE[1] - K.GORGE[0])
    c = acier((104, 108, 115), X["xs"][i] + cote[i], X["ds"][i], 71, 1.3)
    c = melange(c, (112, 101, 90), 0.30 * marche(0.45, 0.75, fbm(np.stack([X["xs"][i] * 1.3 + cote[i], X["ds"][i] * 3], 1), 4, 73)))
    C[i] = c * (0.82 + 0.36 * m)[:, None]
    for z, col in (("gorge_haut", (74, 78, 84)), ("gorge_bas", (206, 210, 215)), ("gorge_bout", (118, 122, 129)), ("talon_bout", (150, 155, 161)),
                   ("talon_dessous", (164, 169, 175)), ("cho", (112, 114, 118))):
        i = T.zones(z)
        C[i] = np.array(col, float) * (1 + 0.16 * (bruit(np.stack([P[i, 0] * 9, P[i, 1] * 9, P[i, 2] * 9], 1), 79) - 0.5))[:, None]
    i = T.zones("cran")
    C[i] = np.array([196, 200, 206.0]) * (1 + 0.12 * (bruit(P[i] * 12, 83) - 0.5))[:, None]
    i = T.zones("cran_flanc")
    C[i] = np.array([112, 116, 123.0]) * np.ones((len(i), 1))
    # rayures fines sur les plats
    i = T.zones("joue", "plat", "biseau", "talon")
    for c0, sg in ((0.0, 1), (40.0, -1)):
        j = i[cote[i] == c0]
        r = rayures(q[j], 70, 100 + int(c0))
        C[j] += (15 * r)[:, None]
    # ---------------------------------------------------------------- manche
    bois = Photo("Wood060", 4.6, F.px)
    i = T.zones("bois", "bois_flanc", "bois_arete", "bois_dessus", "bois_dessous")
    s, h, e = P[i, 0], P[i, 1], P[i, 2]
    num = np.digitize(s, [-3.90, -2.10])                       # plaquette 0, 1, 2
    tour = np.sign(h + 1e-6) * (np.abs(h) + 0.8 * np.maximum(0, 0.66 - np.abs(e))) * np.where(e >= 0, 1, -1)
    c = bois(s * 0.92 + num * 1.7 + np.where(e > 0, 0, 2.3), tour * 0.9 + num * 1.31 + np.where(e > 0, 0, 1.9))
    g = c.mean(1, keepdims=True)
    c = g + (c - g) * 0.92
    c = (c - 62) * 1.35 + 58
    c = c * np.array([[0.90, 0.80, 0.74]])
    c *= (1 + 0.16 * (fbm(np.stack([s * 1.1, tour * 1.6 + num * 5], 1), 3, 91) - 0.5))[:, None]
    # poli de la main : arêtes un peu plus claires, dessous plus sombre
    zf = np.zeros(T.n)
    zf[T.zones("bois_arete")] = 0.10
    zf[T.zones("bois_flanc")] = 0.05
    c *= (1 + zf[i])[:, None]
    # chants des plaquettes noircis
    bord = np.min(np.abs(s[:, None] - np.array([[v for ab in K.PLAQUETTES for v in ab]])), axis=1)
    c *= (0.62 + 0.38 * marche(0.0, 0.16, bord))[:, None]
    C[i] = c

    def laiton(i, graine, clair=1.0):
        p = P[i]
        n = bruit(np.stack([p[:, 0] * 3, p[:, 1] * 14, p[:, 2] * 14], 1), graine) - 0.5
        c = np.array([205, 160, 84.0]) * clair * (1 + 0.14 * n)[:, None]
        pat = marche(0.48, 0.75, fbm(p * 1.9, 4, graine + 1))
        return melange(c, (134, 100, 54), 0.42 * pat)
    for z, kl in (("laiton", 1.0), ("laiton_flanc", 1.03), ("laiton_arete", 1.08), ("laiton_dessus", 1.05), ("laiton_dessous", 0.95), ("laiton_bout", 0.90), ("rivet_bord", 0.86)):
        i = T.zones(z)
        C[i] = laiton(i, 101, kl)
    # rivets : tête bombée polie, et goujon mosaïque au milieu
    for z, r in (("rivet", 0.23), ("rivet_mosaique", 0.30)):
        i = T.zones(z)
        c = laiton(i, 111)
        ce = np.array([[s_, (k.H(s_) + k.Bb(s_)) / 2] for s_ in K.RIVETS])
        d = q[i][:, None] - ce[None]
        j = np.argmin((d ** 2).sum(2), 1)
        v = d[np.arange(len(i)), j] / r
        rr = np.hypot(v[:, 0], v[:, 1])
        ecl = v[:, 1] * 0.8 - v[:, 0] * 0.35
        if z == "rivet":
            c *= (1.02 + 0.30 * ecl * rr)[:, None]
            c = melange(c, (252, 226, 164), 0.75 * np.exp(-(((v[:, 0] + 0.25) ** 2 + (v[:, 1] - 0.42) ** 2) / 0.07)))
        else:
            fondm = np.array([34, 26, 22.0]) * (1 + 0.3 * (bruit(q[i] * 22, 113) - 0.5))[:, None]
            c *= (1.0 + 0.24 * ecl)[:, None]
            dans = rr < 0.80
            ang = np.arctan2(v[:, 1], v[:, 0])
            pts = np.zeros(len(i), bool)
            for kk in range(6):
                aa = kk * np.pi / 3 + np.pi / 6
                pts |= np.hypot(v[:, 0] - 0.52 * np.cos(aa), v[:, 1] - 0.52 * np.sin(aa)) < 0.165
            centre_ = rr < 0.24
            c2 = np.where((pts | centre_)[:, None], c * np.where(centre_, 1.12, 0.98)[:, None], fondm)
            c = np.where(dans[:, None], c2, c)
        c *= (1 - 0.45 * marche(0.90, 1.0, rr))[:, None]
        C[i] = c
    # acier noirci de la mitre et du pommeau, arêtes polies par l'usage
    for z in ("garde", "pommeau"):
        i = T.zones(z)
        p = P[i]
        c = np.array([70, 72, 77.0]) * (1 + 0.20 * (bruit(np.stack([p[:, 0] * 14, p[:, 1] * 1.6, p[:, 2]], 1), 121) - 0.5) + 0.26 * (fbm(p * 1.7, 4, 123) - 0.5))[:, None]
        c = melange(c, (96, 82, 70), 0.28 * marche(0.55, 0.8, fbm(p * 1.1 + 5, 3, 125)))
        # filet gravé qui suit le contour, et bord poli qui fond dans l'arête
        if z == "pommeau":
            d = k.p_pommeau.distance(p)
        else:
            d = np.where(p[:, 0] > 0.165, k.p_collet.distance(p), np.where(np.abs(p[:, 2]) > 0.65, k.p_garde.distance(p), k.p_collet.distance(p)))
        if z == "pommeau":
            c = melange(c, (26, 26, 28), 0.85 * np.exp(-((d - 0.255) / 0.018) ** 2))
            c = melange(c, (150, 153, 158), 0.55 * np.exp(-((d - 0.289) / 0.014) ** 2))
        c = melange(c, (132, 136, 142), 0.75 * marche(0.045, 0.0, d - (0.13 if z == "pommeau" else 0.105)))
        C[i] = c
        i = T.zones(z + "_bord")
        C[i] = np.array([80, 82, 87.0]) * (1 + 0.22 * (bruit(P[i] * np.array([[9, 9, 2.0]]), 127) - 0.5))[:, None]
        i = T.zones(z + "_arete")
        us = fbm(P[i] * np.array([[2.4, 2.4, 0.4]]), 4, 131)
        C[i] = melange(np.array([96, 99, 105.0]) * np.ones((len(i), 1)), (190, 194, 199), 0.85 * marche(0.36, 0.62, us))
    # anneau et soie : même acier que la lame
    for z, col in (("anneau", (138, 143, 150)), ("anneau_bord", (164, 169, 175)), ("anneau_dedans", (182, 186, 192)), ("soie", (160, 165, 171)), ("soie_flanc", (104, 104, 106))):
        i = T.zones(z)
        p = P[i]
        ang = np.arctan2(p[:, 1] - K.ANNEAU[1], p[:, 0] - K.ANNEAU[0])
        ray = np.hypot(p[:, 1] - K.ANNEAU[1], p[:, 0] - K.ANNEAU[0])
        a, w = (p[:, 0], p[:, 2]) if z.startswith("soie") else (ang * 0.8, ray + p[:, 2])
        c = acier(col, a, w, 141, 1.1)
        if z == "anneau":
            c *= (1 + 0.12 * np.sin(2 * ang + 0.9) + 0.05 * np.sin(5 * ang))[:, None]
            c = melange(c, (224, 228, 232), 0.55 * np.exp(-((ray - K.R_INT) / 0.05) ** 2))
        C[i] = c
    # ---------------------------------------------------------------- ombres des creux, partout
    o = np.clip(ao, 0, 1)
    ombre = 0.42 + 0.58 * marche(0.05, 0.80, o)
    # au cœur de la lame (âme, parois de gorge qui la traversent) : acier clair, rien de sombre ne passe par un joint
    i = T.zones("gorge_haut", "gorge_bas")
    coeur = i[np.abs(P[i, 2]) < k.ep(P[i, 0]) - K.PROF - 0.03]
    C[coeur] = (138, 143, 150)
    ombre[np.r_[T.zones("ame"), coeur]] = 1.0
    C *= ombre[:, None]
    # léger ton chaud dans les creux
    C *= 1 + (1 - ombre)[:, None] * np.array([[0.05, 0.0, -0.05]])
    # éclat : ce que le programme d'acier d'origine fait briller (ciel qui se mire) ; bois et creux restent mats
    for zs, v in ((("joue", "plat", "talon"), 0.80), (("biseau",), 0.95), (("fil", "chanfrein"), 0.70), (("dos", "gorge_bas", "cran"), 0.55), (("gorge",), 0.32),
                  (("gorge_haut", "gorge_bout", "talon_bout", "talon_dessous", "cho", "cran_flanc"), 0.25), (("anneau", "anneau_bord", "anneau_dedans", "soie"), 0.70),
                  (("garde", "pommeau", "garde_bord", "pommeau_bord"), 0.30), (("garde_arete", "pommeau_arete"), 0.60),
                  (("laiton", "laiton_flanc", "laiton_arete", "laiton_dessus", "laiton_dessous", "laiton_bout", "rivet", "rivet_mosaique", "rivet_bord"), 0.55)):
        i = T.zones(*zs)
        T.eclat[i] = v
    # l'acier trempé, le long du tranchant, est plus mat que le reste du biseau ; les creux ne se mirent pas
    i = T.zones("biseau")
    T.eclat[i] -= 0.40 * marche(0.10, -0.10, w_biseau - ligne)
    T.eclat *= 0.35 + 0.65 * marche(0.15, 0.75, np.clip(ao, 0, 1))
    T.eclat[np.r_[T.zones("ame"), coeur]] = 0.80
    T.C = C
    return T
