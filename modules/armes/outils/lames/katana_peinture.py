#!/usr/bin/env python3
"""Texture du Katana HeraliZ : acier poli, ligne de trempe ondulée (hamon) bien visible, gouttière, habaki doré ; garde de fer
martelé au filet d'or, soie noire tressée sur peau de raie, laque noire du fourreau."""
import math

import numpy as np

import katana_modele as K
from peinture import Toile, acier, bruit, fbm, marche, melange, rayures

SOIE = {"noir": ((40, 40, 45), (74, 75, 83)), "rouge": ((104, 22, 26), (164, 48, 48)), "bleu": ((26, 40, 78), (58, 82, 136)),
        "blanc": ((168, 164, 154), (220, 216, 206)), "violet": ((62, 30, 90), (112, 66, 150)), "vert": ((28, 66, 44), (62, 116, 80))}


def lobes(x, graine=4):
    """Festons arrondis du hamon : bosses en demi-cercle, de largeurs inégales, 0..1."""
    r = np.random.default_rng(graine)
    out = np.zeros_like(x)
    c = -0.5
    while c < x.max() + 1:
        l = r.uniform(0.34, 0.66)
        h = r.uniform(0.60, 1.0)
        t = (x - c - l) / l
        out = np.maximum(out, h * np.sqrt(np.clip(1 - t * t, 0, 1)))
        c += 1.72 * l
    return out


def peindre(k, ombres=96, soie="noir", deja=None):
    """deja : toile déjà peinte (autre couleur de soie), dont les ombres sont reprises."""
    F = k.F
    F.ranger()
    T = Toile(F)
    # le fourreau ne fait pas d'ombre sur la lame : ombres calculées à part
    if deja is None:
        T.ombres(ombres, separer=lambda cube: cube["os"] == "1p_effect")
    else:
        T.ao = deja.ao
    P, C, ao = T.P, T.C, T.ao
    q = P[:, :2]
    cote = np.where(P[:, 2] > 0, 0.0, 40.0)
    ZL = ("plat", "joue", "fil", "toit", "gorge", "gorge_haut", "gorge_bas", "gorge_bout", "ame")
    il = T.zones(*ZL)
    X = {n: np.zeros(T.n) for n in ("xs", "ds", "xf", "df")}
    a, b = k.dos.projette(q[il])
    X["xs"][il], X["ds"][il] = a, np.abs(b)
    a, b = k.fil.projette(q[il])
    X["xf"][il], X["df"][il] = a, np.abs(b)

    def reflet(t):
        return (0.060 * np.sin(t * 0.55 + 0.4) + 0.045 * np.sin(t * 1.31 + 2.2) + 0.15 * np.exp(-((t - 5.2) / 0.9) ** 2)
                + 0.12 * np.exp(-((t - 12.6) / 1.3) ** 2) - 0.08 * np.exp(-((t - 9.0) / 1.2) ** 2))
    # plat (shinogi-ji) : bruni, presque miroir, plus sombre
    for z in ("plat", "ame"):
        i = T.zones(z)
        a, w = X["xs"][i], X["ds"][i]
        c = acier((136, 142, 151), a * 0.55 + cote[i], w, 211, 0.8, 11)
        c *= (1 + 1.1 * reflet(a + w * 1.3))[:, None]
        pl = k.plat(q[i][:, 0])
        ec = np.where((q[i] - k.yokote[0]) @ k.yokote[1] > 0, 1.0, w - pl)      # sur la pointe, elle est peinte avec le dessous
        c = melange(c, (224, 228, 233), 0.80 * np.exp(-(ec / 0.032) ** 2))      # arête vive
        C[i] = c
    # joue (ji) : acier poli au grain discret, puis hamon
    i = T.zones("joue", "fil")
    a, w = X["xf"][i], X["df"][i]
    grain = fbm(np.stack([a * 1.5 + cote[i] + 1.2 * fbm(np.stack([a * 0.7, w * 2], 1), 2, 5), w * 7.5], 1), 3, 223) - 0.5
    c = np.array([158, 164, 173.0]) * (1 + 0.16 * grain)[:, None]
    c *= (1 + 0.95 * reflet(a + 1.4 - w * 1.2))[:, None]
    large = np.vectorize(K.largeur)(np.minimum(q[i][:, 0], K.S_YOKOTE))
    ech = large / 1.38
    ligne = (0.25 + 0.31 * lobes(a, 4) + 0.05 * (fbm(np.stack([a * 3.1, cote[i]], 1), 2, 227) - 0.5)) * ech
    apres = (q[i] - k.yokote[0]) @ k.yokote[1]        # distance au yokote, vers la pointe
    dans_pointe = apres > 0
    ligne = np.where(dans_pointe, 0.27 * ech, ligne)
    dur = marche(0.035, -0.035, w - ligne)
    i_joue, dur_large = i, marche(0.07, -0.07, w - ligne)
    brume = np.exp(-np.maximum(0, w - ligne) / 0.085)
    fin = bruit(np.stack([a * 16, w * 16], 1), 229) - 0.5
    ashi = bruit(np.stack([a * 7.0, w * 0.8], 1), 231)                                     # fines pattes qui descendent vers le fil
    blanc = np.array([206, 210, 214.0]) * (1 + 0.07 * fin - 0.07 * marche(0.6, 0.85, ashi) * marche(0.02, 0.22, w))[:, None]
    c = melange(c, (208, 212, 217), 0.42 * brume * (1 - dur))
    c = c * (1 - dur)[:, None] + blanc * dur[:, None]
    c = melange(c, (246, 248, 250), 0.85 * np.exp(-((w - ligne) / 0.030) ** 2))
    # yokote : trait net au départ de la pointe
    c = melange(c, (238, 241, 244), 0.75 * np.exp(-((apres - 0.003) / 0.020) ** 2))
    R0, R1 = k.arete_pointe
    u_ = (R1 - R0) / np.linalg.norm(R1 - R0)
    c = melange(c, (232, 236, 240), 0.80 * dans_pointe * np.exp(-(np.maximum(0, (q[i] - R0) @ np.array([u_[1], -u_[0]])) / 0.026) ** 2) * (w > K.FILET))
    c = melange(c, (226, 230, 234), 0.55 * marche(0.10, 0.015, w))                          # fil vif
    C[i] = c
    i = T.zones("toit")
    C[i] = acier((150, 155, 163), X["xs"][i], P[i, 2] * 2 + 3, 233, 0.8) * (1 + 0.6 * reflet(X["xs"][i]))[:, None]
    i = T.zones("gorge")
    m = (X["ds"][i] - K.GORGE[0]) / (K.GORGE[1] - K.GORGE[0])
    C[i] = acier((112, 117, 126), X["xs"][i] * 0.6 + cote[i], X["ds"][i], 235, 0.9) * (0.78 + 0.42 * m)[:, None]
    for z, col in (("gorge_haut", (84, 88, 96)), ("gorge_bas", (206, 211, 217)), ("gorge_bout", (128, 133, 141))):
        i = T.zones(z)
        C[i] = np.array(col, float) * (1 + 0.12 * (bruit(P[i] * 8, 237) - 0.5))[:, None]
    i = T.zones("plat", "joue")
    for c0 in (0.0, 40.0):
        j = i[cote[i] == c0]
        C[j] += (9 * rayures(q[j], 45, 300 + int(c0), (0.5, 2.2), 0.018, 0.25))[:, None]

    # ---------------------------------------------------------------- or, fer, soie, raie
    def or_(i, graine, clair=1.0, fines=None):
        p = P[i]
        n = bruit(p * np.array([[10, 10, 10.0]]), graine) - 0.5
        c = np.array([214, 168, 84.0]) * clair * (1 + 0.10 * n)[:, None]
        c = melange(c, (150, 108, 52), 0.38 * marche(0.50, 0.78, fbm(p * 2.1, 3, graine + 1)))
        return c
    i = T.zones("habaki")
    # coups de lime en biais, comme sur un vrai habaki
    lime = np.sin((q[i][:, 0] * 0.8 + q[i][:, 1]) * 2 * math.pi / 0.135)
    C[i] = or_(i, 251) * (1 + 0.075 * lime)[:, None] * (1.02 + 0.10 * np.sin(q[i][:, 1] * 2.4 + 0.8))[:, None]
    for z, kl in (("habaki_arete", 1.16), ("habaki_bord", 1.0), ("seppa", 0.98), ("seppa_bord", 1.10), ("saya_or", 0.98), ("saya_or_arete", 1.10),
                  ("saya_or_dessus", 1.08), ("saya_or_dessous", 0.92), ("saya_or_bout", 0.90)):
        i = T.zones(z)
        C[i] = or_(i, 257, kl)
    # menuki : feuille dorée, nervure et dents
    i = T.zones("menuki")
    p = P[i]
    sm = np.where(p[:, 2] > 0, k.s0_tresse - 3.0 * k.pas_tresse, k.s0_tresse - 6.0 * k.pas_tresse)
    u, v = (p[:, 0] - sm) / 0.47, p[:, 1] / 0.19
    c = or_(i, 259, 1.06) * (1.0 + 0.22 * v)[:, None]
    c = melange(c, (110, 76, 34), 0.75 * np.exp(-(v / 0.12) ** 2))
    c = melange(c, (110, 76, 34), 0.5 * (np.sin((u * 1.0 + np.abs(v) * 0.6) * 15) > 0.55))
    C[i] = c

    def fer(i, graine, base=(66, 65, 68)):
        p = P[i]
        t = fbm(p * 3.1, 3, graine) - 0.5
        cellule = bruit(p * 5.2, graine + 1)
        c = np.array(base, float) * (1 + 0.30 * t + 0.16 * (cellule - 0.5))[:, None]
        return melange(c, (92, 74, 60), 0.30 * marche(0.55, 0.80, fbm(p * 1.4 + 3, 3, graine + 2)))
    i = T.zones("tsuba")
    d = k.p_garde.distance(np.stack([P[i, 1], P[i, 2]], 1))
    c = fer(i, 261)
    # filet d'or incrusté le long du bord, bord poli
    filet = np.exp(-((d - 0.205) / 0.026) ** 2)
    dore = marche(0.25, 0.6, filet)
    c = melange(c, or_(i, 263, 1.05), 0.95 * dore)
    c = melange(c, (30, 29, 31), 0.6 * np.exp(-((d - 0.255) / 0.016) ** 2))
    c = melange(c, (120, 119, 122), 0.55 * marche(0.14, 0.06, d))
    ang = np.arctan2(P[i, 2], P[i, 1])
    ray = np.hypot(P[i, 1], P[i, 2])
    # bord des jours : arête claire
    for tr in k.trous:
        pass
    jour = np.minimum(np.abs(ray - 1.16), np.abs(ray - 1.60))
    sect = np.abs(((ang - math.pi + math.pi / 3) % (2 * math.pi / 3)) - math.pi / 3) < math.radians(33)
    c = melange(c, (128, 127, 131), 0.60 * sect * marche(0.055, 0.02, jour))
    # rayons gravés dans les pleins
    for aa in (0.0, 2 * math.pi / 3, 4 * math.pi / 3):
        da = np.abs(((ang - aa + math.pi) % (2 * math.pi)) - math.pi) * ray
        c = melange(c, or_(i, 265, 1.0), 0.9 * (da < 0.035) * (ray > 1.24) * (ray < 1.56))
    C[i] = c
    i = T.zones("tsuba_arete")
    C[i] = melange(fer(i, 267, (104, 103, 107)), (170, 170, 174), 0.55 * marche(0.42, 0.66, fbm(P[i] * 2.6, 3, 269)))
    i = T.zones("tsuba_bord")
    C[i] = fer(i, 271, (82, 81, 85))
    i = T.zones("tsuba_jour")
    C[i] = fer(i, 273, (74, 72, 75))
    # ferrures du manche : métal bleu nuit grenelé, filets dorés aux deux bords
    for z, base in (("fer", (56, 58, 68)), ("fer_flanc", (62, 64, 75)), ("fer_arete", (72, 74, 86)), ("fer_dessus", (70, 72, 84)), ("fer_dessous", (50, 52, 60)),
                    ("fer_bout", (58, 60, 70))):
        i = T.zones(z)
        p = P[i]
        perle = bruit(p * 13.0, 281) - 0.5
        c = np.array(base, float) * (1 + 0.34 * perle)[:, None]
        if z != "fer_bout":
            s = p[:, 0]
            bords = np.array([-0.16, -0.90, K.MANCHE[1] + 0.02, K.MANCHE[1] - 0.58, K.MANCHE[1] - 0.74])
            d = np.min(np.abs(s[:, None] - bords[None]), axis=1)
            c = melange(c, or_(i, 283, 1.08), 0.95 * (d < 0.075))
        C[i] = c
    # peau de raie : nacre et grains
    i = T.zones("raie", "raie_flanc", "raie_arete", "raie_dessus", "raie_dessous")
    p = P[i]
    tour = np.sign(p[:, 1] + 1e-9) * (np.abs(p[:, 1]) + np.maximum(0, 0.53 - np.abs(p[:, 2])))
    uu, vv = p[:, 0] / 0.105, tour / 0.105
    ligne_ = np.floor(vv)
    fu = (uu + 0.5 * (ligne_ % 2)) % 1 - 0.5
    fv = vv % 1 - 0.5
    grain = np.clip(1 - np.hypot(fu, fv) / 0.50, 0, 1)
    C[i] = np.array([214, 205, 184.0]) * (0.74 + 0.34 * grain)[:, None] * (1 + 0.10 * (bruit(p * 4, 285) - 0.5))[:, None]
    # soie tressée
    sombre, clair = [np.array(v, float) for v in SOIE[soie]]

    def ruban(i, le_long, travers, larg, graine):
        """Ruban de soie : fils en biais, bord ourlé."""
        f = np.sin((le_long * 0.9 + np.abs(travers) * 0.7) * 2 * math.pi / 0.088)
        b_ = np.abs(travers) / (larg / 2)
        t = 0.40 + 0.26 * f + 0.22 * (bruit(np.stack([le_long * 9, travers * 9], 1), graine) - 0.5) + 0.20 * np.exp(-((b_ - 0.80) / 0.12) ** 2) - 0.30 * marche(0.88, 1.0, b_)
        return melange(np.repeat(sombre[None], len(i), 0), clair, np.clip(t, 0, 1))
    p_ = k.pas_tresse
    i = T.zones("ruban")
    p = P[i]
    A = T.A[i]
    D = T.D[i]
    # le long du ruban : le grand côté de la face
    grand = D[:, 0] >= D[:, 1]
    le = np.where(grand, A[:, 0] * D[:, 0], A[:, 1] * D[:, 1])
    tr = np.where(grand, (A[:, 1] - 0.5) * D[:, 1], (A[:, 0] - 0.5) * D[:, 0])
    C[i] = ruban(i, le, tr, 0.32, 291)
    i = T.zones("ruban_chant")
    p = P[i]
    w = (k.s0_tresse - (K.MANCHE[1] + 0.05)) / (2 * K.N_TRESSE)
    tr = ((k.s0_tresse - p[:, 0]) / w % 1 - 0.5) * w
    C[i] = ruban(i, p[:, 2] * 1.0 + p[:, 1] * 0.6, tr, w, 293) * 1.02
    i = T.zones("noeud")
    A = T.A[i] - 0.5
    C[i] = melange(np.repeat(sombre[None], len(i), 0), clair, np.clip(0.62 + 0.32 * np.sin((A[:, 0] - A[:, 1]) * 2 * math.pi * 1.6) - 0.5 * marche(0.36, 0.5, np.abs(A).max(1)), 0, 1))
    i = T.zones("ruban_cote")
    C[i] = np.repeat(sombre[None] * 0.72, len(i), 0)
    # laque du fourreau : noire, reflet long, poussière d'or très fine
    for z, base in (("laque", 1.0), ("laque_arete", 1.25), ("laque_dessus", 1.35), ("laque_dessous", 0.8)):
        i = T.zones(z)
        p = P[i]
        xs, ds = k.dos.projette(p[:, :2])
        c = np.array([30, 28, 31.0]) * base * np.ones((len(i), 1))
        r = 0.55 * np.exp(-((ds + 0.18) / 0.16) ** 2) + 0.10 * np.sin(xs * 0.9 + 1)
        c = melange(c, (96, 98, 108), np.clip(r, 0, 1) * (z == "laque"))
        pou = bruit(np.stack([p[:, 0] * 19, p[:, 1] * 19, p[:, 2] * 19], 1), 301) > 0.93
        c = melange(c, (150, 116, 62), 0.55 * pou)
        C[i] = c
    i = T.zones("saya_bouton")
    C[i] = np.array([40, 38, 42.0]) * (1 + 0.2 * (bruit(P[i] * 9, 303) - 0.5))[:, None]
    # ---------------------------------------------------------------- ombres des creux
    o = np.clip(ao, 0, 1)
    ombre = 0.40 + 0.60 * marche(0.05, 0.80, o)
    ombre[T.zones("ame")] = 1.0
    C *= ombre[:, None]
    C *= 1 + (1 - ombre)[:, None] * np.array([[0.05, 0.0, -0.05]])
    # éclat (programme d'acier d'origine) : plat bruni, presque miroir ; joue polie ; acier trempé mat ; or ; laque
    for zs, v in ((("plat", "toit"), 0.95), (("joue",), 0.85), (("fil",), 0.80), (("gorge",), 0.42), (("gorge_haut", "gorge_bout"), 0.25), (("gorge_bas",), 0.65),
                  (("habaki", "habaki_bord", "seppa", "saya_or", "saya_or_dessus", "saya_or_dessous", "saya_or_bout"), 0.55), (("habaki_arete", "seppa_bord", "saya_or_arete"), 0.70),
                  (("menuki",), 0.50), (("tsuba", "tsuba_bord", "tsuba_jour"), 0.22), (("tsuba_arete",), 0.42), (("fer", "fer_flanc", "fer_dessus", "fer_dessous", "fer_bout"), 0.30),
                  (("fer_arete",), 0.45), (("laque", "laque_dessus", "laque_dessous"), 0.34), (("laque_arete",), 0.42), (("raie", "raie_flanc", "raie_arete", "raie_dessus", "raie_dessous"), 0.06)):
        T.eclat[T.zones(*zs)] = v
    T.eclat[i_joue] -= 0.50 * dur_large * (P[i_joue, 0] > 0)
    T.eclat[T.zones("tsuba")] += 0.35 * dore
    T.eclat *= 0.35 + 0.65 * marche(0.15, 0.75, np.clip(ao, 0, 1))
    T.eclat[T.zones("ame")] = 0.80
    T.C = C
    return T
