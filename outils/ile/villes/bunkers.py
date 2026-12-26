"""Souterrains de l'île : Bunker des Bois, Bunker du Pic, Mine de la Combe, abris et égouts : poses, chemins d'accès et points de vue pour le vrai jeu.

Bois et Pic : `quarts=3`, entrée à l'est, où arrivent les chemins C1 et C3 ; hauteurs imposées (le sol de la cour et de l'aire est au niveau du plateau). Le volume apporte
sa colline ou son piton (`v.notes["sol"] = "enterre"`). Au Pic, la baie de l'observatoire regarde au sud, au-dessus de la falaise."""

VOIES = [
    {"classe": "chemin", "points": [[-273.45, 206.55], [-272.0, 199.0], [-270.0, 191.0], [-270.5, 184.0], [-275.5, 179.5]]},
]

POSES = [
    ["bunker_bois", 0, -427, 130, 3, {"y": 100}],
    ["bunker_pic", 0, 242, -633, 3, {"y": 131}],
    ["mine_combe", 0, -1099, 96, 2, {"y": 95}],
    ["abri_collectif", 0, -224, 597, 2, {"y": 77}],
    ["abri_collectif", 0, 44, 654, 1, {"y": 73}],
    ["abri_collectif", 0, 649, 636, 2, {"y": 80}],
    ["abri_jardin", 2, -2, 242, 3, {"y": 75}],
    ["abri_jardin", 1, -1384, 49, 0, {"y": 63}],
    ["abri_jardin", 1, -153, 612, 3, {"y": 82}],
    ["abri_jardin", 1, 392, 481, 0, {"y": 66}],
    ["abri_jardin", 1, -887, 720, 1, {"y": 83}],
    ["abri_jardin", 1, -561, 1093, 1, {"y": 71}],
    ["cave_contrebandiers", 0, -1599, -26, 1, {"y": 72}],
    ["cave_contrebandiers", 0, -1056, 1432, 0, {"y": 90}],
    ["cave_contrebandiers", 0, -951, 357, 2, {"y": 83}],
    ["cave_contrebandiers", 0, -1359, -370, 1, {"y": 88}],
]

VUES = [
    ["bois_entree", -274.5, 102.62, 180.5, 90, -2],
    ["bois_ecluse", -310.5, 98.62, 180.5, 90, -2],
    ["bois_hall", -327.6, 98.62, 180.5, 90, 5],
    ["bois_armurerie", -330.8, 98.62, 149.4, 75, 8],
    ["bois_armurerie_allee", -346.4, 98.62, 156.6, 260, 8],
    ["bois_labo", -374.6, 98.62, 179.6, 125, 8],
    ["bois_infirmerie", -354.6, 98.62, 211.5, 125, 8],
    ["bois_serveurs", -371.6, 92.62, 154.5, 272, 5],
    ["bois_serveurs_travee", -349.7, 92.62, 148.6, 60, 6],
    ["bois_archives", -340.5, 92.62, 205.5, 90, 4],
    ["bois_archives_domino", -356.6, 92.62, 205.5, 86, 10],
    ["bois_commandement_galerie", -350.4, 92.62, 180.5, 90, 14],
    ["bois_commandement", -353.5, 86.62, 171.5, 40, -2],
    ["bois_bureau", -323.6, 92.62, 189.6, 60, 14],
    ["bois_refectoire", -323.7, 86.62, 211.4, 140, 8],
    ["pic_aire", 341, 133.62, -584.5, 90, -6],
    ["pic_ecluse", 316.5, 133.62, -584.5, 90, -4],
    ["pic_caverne", 295.5, 133.62, -584.5, 90, -6],
    ["pic_passerelle", 289, 141.62, -568.6, 153, 14],
    ["pic_labo", 276.4, 133.62, -606.6, 125, 8],
    ["pic_serveurs", 263.5, 133.62, -584.5, 90, 2],
    ["pic_archives", 263, 141.62, -593.5, 95, 5],
    ["pic_specimens", 269.5, 125.62, -570, 230, 6],
    ["pic_salle_blanche", 295.4, 133.62, -612.6, 125, 10],
    ["pic_controle", 288.6, 141.62, -616.4, 28, 8],
    ["pic_observatoire", 281.5, 149.62, -561.5, 5, 4],
    ["pic_armurerie", 306.4, 141.62, -577.4, 145, 8],
    ["pic_directeur", 276.4, 141.62, -607.4, 142, 10],
    ["abri_collectif_kiosque", -206, 79.62, 591, 340, 2],
    ["abri_collectif_salle", -194.4, 72.62, 624.6, 135, 11],
    ["abri_collectif_reserve", -187.4, 72.62, 626.6, 150, 10],
    ["abri_jardin_dehors", 22.5, 78.2, 245.5, 73, 8],
    ["abri_jardin_dedans", 10.6, 72.62, 250.6, 127, 10],
    ["contrebandiers_grange", -1598, 75.2, -14, 275, 4],
    ["contrebandiers_cave", -1587.4, 68.62, -21.6, 37, 10],
    ["contrebandiers_reserve", -1587.4, 68.62, -3.4, 142, 10],
    ["mine_portail", -1051, 97.62, 101, 0, -8],
    ["mine_survol", -1083, 117, 104, 322, 9],
    ["mine_descenderie", -1019, 97.62, 126, 0, 0],
    ["mine_recette", -1050.5, 97.62, 153.5, 0, 0],
    ["mine_pendus", -1079, 97.62, 131, 40, -8],
    ["mine_archives", -1074.5, 102.62, 138, 320, 10],
    ["mine_lampisterie", -1070.6, 97.62, 139.5, 262, 11],
    ["mine_fond_recette", -1042.3, 86.62, 169.5, 127, 11],
    ["mine_pause", -1007.6, 86.62, 172.6, 210, 11],
    ["mine_galerie", -1037.5, 86.62, 161.5, 272, 4],
    ["mine_fontis", -1083.5, 99.2, 193.8, 180, 40],
    ["mine_piliers", -1052.6, 75.62, 134.5, 92, 5],
    ["mine_pompes", -1069.5, 75.62, 164.5, 142, 11],
    ["mine_cristaux", -1014.4, 75.62, 143.6, 165, 9],
    ["mine_triage", -1033.5, 103.62, 141.5, 160, 4],
    ["mine_machine", -1044.5, 97.62, 183.5, 55, -6],
    ["pic_falaise", 285, 150, -474, 180, 2],
    ["bois_colline", -250, "+34", 250, 140, 24],
]


# ------------------------------------------------------------------------------------------------ raccord des buttes au terrain
FORETS = {"bunker_bois": (0.78, 5, 46), "bunker_pic": (0.62, 4, 44)}                                          # densité, essence (matieres.ESSENCES), largeur de la ceinture boisée


def _volume(p):
    """Volume déjà construit par l'assembleur, sinon construit ici."""
    import sys
    for n in ("__main__", "assembler"):
        m = sys.modules.get(n)
        if m is not None and hasattr(m, "volume") and hasattr(m, "_VOL"):
            return m.volume(p["nom"], p["graine"], p["quarts"], p["opts"])
    import registre as R
    v = R.construire(p["nom"], p["graine"], **{a: b for a, b in p["opts"].items() if a != "y"})
    return v.tourne(p["quarts"]) if p["quarts"] % 4 else v


def _rampe_du_carreau(T, w, p, v, neuf, s, cible, voie):
    """Entre le bout de la départementale (peinte à sa hauteur : on n'y touche pas) et le portail de la mine : une rampe de gravier de la largeur de la route, dans un petit déblai."""
    import numpy as np
    import matieres as MA
    D = 2048
    zz, xx = np.mgrid[w[0], w[1]]
    e = v.notes["entrees"][0]["p"]
    gx, gz = p["x"] + D + e[0], p["z"] + D                                       # portail au nord (quarts = 2) : bord du carreau
    pres = voie & (np.abs(xx - gx) < 16) & (zz < gz) & (zz > gz - 40)
    if not pres.any():
        return neuf, np.zeros(voie.shape, bool)
    zr = int(zz[pres].max())
    bout = pres & (zz >= zr - 1)
    cx, demi, bas = float(xx[bout].mean()), float(np.ptp(xx[bout])) / 2 + 0.5, float(np.median(s[bout]))
    k = np.clip((zz - zr) / max(1.0, gz - zr), 0, 1)
    axe = bas + (cible - bas) * k                                                # monte de la route au carreau
    dx = np.abs(xx - (cx + (gx - cx) * k)) - demi
    t = np.clip(dx / np.clip(np.abs(neuf - axe) * 2.2, 2, 9), 0, 1)
    t = t * t * (3 - 2 * t)
    ici = (zz > zr) & (zz < gz) & (dx < 9) & ~voie
    route = ici & (dx <= 0)
    T["mat"][w] = np.where(route, MA.GRAVIER, T["mat"][w])
    T["occupe"][w] = np.where(route, 2, T["occupe"][w])
    return np.where(ici, axe * (1 - t) + neuf * t, neuf), ici


def _pied_du_pic(T, w, p, v, neuf, cible, dist, F, voie):
    """Le piton ne sort plus d'une pelouse : éboulis et ressauts de roche sur trois côtés, et au sud la falaise commence à son pied, en gradins."""
    import numpy as np
    from scipy import ndimage as nd
    import blocs as B
    import matieres as MA
    D = 2048
    zz, xx = np.mgrid[w[0], w[1]]
    g = np.random.default_rng(31)

    def bruit(t):
        b = nd.gaussian_filter(g.random(F.shape), t)
        return (b - b.min()) / (np.ptp(b) + 1e-6)
    n1, n2, n3 = bruit(7), bruit(3.2), bruit(11)
    aire = np.zeros(F.shape, bool)
    q = v.a[v.cave] == B.ID("d:beton_piste")
    x0, z0 = p["x"] + D - xx[0, 0], p["z"] + D - zz[0, 0]
    aire[z0:z0 + p["p"], x0:x0 + p["l"]] = q
    e = v.notes.get("sortie_secours", {}).get("p", [79, 4, 70])                  # bouche de secours : repère d'avant rotation (quarts = 3)
    sx, sz = p["x"] + D + e[2], p["z"] + D + p["p"] - 1 - e[0]
    poids = np.clip((nd.distance_transform_edt(~aire) - 4) / 9, 0, 1) * np.clip((np.hypot(xx - sx, zz - sz) - 4) / 6, 0, 1)
    if voie.any():
        poids = poids * np.clip((nd.distance_transform_edt(~voie) - 3) / 6, 0, 1)
    # éboulis : talus de 3 à 8 de haut au pied des parois, des langues de 8 à 22 de long
    n4 = bruit(4.5)
    haut, large = 0.5 + 9.5 * n1 ** 1.5, 3 + 24 * np.clip(n3 * 1.5 - 0.35, 0, 1) + 7 * n4
    talus = haut * np.clip(1 - dist / large, 0, 1) ** 1.35 * poids
    gradin = np.where(n2 > 0.56, np.ceil(talus / 2.0) * 2.0, talus)              # ressauts : bancs de roche de deux blocs
    neuf = np.where(~F, neuf + gradin, neuf)                                      # posé SUR la pente : aucune marche là où l'éboulis s'arrête
    # au sud, la pente part du pied même du piton
    bas = p["z"] + D + p["p"]
    sud = np.clip((zz - (bas - 9)) / 9, 0, 1) * np.clip((xx - (p["x"] + D - 26)) / 16, 0, 1) * np.clip((p["x"] + D + p["l"] + 10 - xx) / 16, 0, 1) * np.clip((nd.distance_transform_edt(~aire) - 5) / 8, 0, 1)
    chute = sud * (1.0 + 0.62 * np.maximum(0, dist - 1)) * (0.55 + 0.9 * n1)
    chute = np.where(n2 > 0.45, np.floor(chute / 3.0) * 3.0, chute)
    neuf = np.where(~F & (dist < 34) & (sud > 0), np.minimum(neuf, cible - chute + gradin * (1 - sud)), neuf)
    # matières, par nappes : pierrier au pied, roche nue sur les bancs et au sud, herbe ailleurs
    m = T["mat"][w].copy()
    libre = ~F & ~voie & ~aire & (T["eau"][w] < -90)
    roc = libre & ((gradin > 0.5) & (n2 > 0.56) | (sud > 0.35) & (dist < 34) & (n3 > 0.30))
    pierrier = libre & (gradin > 0.5) & ~roc & (n4 > 0.5) & (dist < 1 + large * 0.7)
    m[pierrier] = MA.GALETS
    m[roc] = np.where(n3 > 0.62, MA.ROCHE_BRUNE, MA.FALAISE)[roc] if hasattr(MA, "ROCHE_BRUNE") else MA.FALAISE
    T["mat"][w] = m
    return neuf


def amenager(T, poses):
    """Le terrain remonte en pente douce jusqu'au pied de chaque butte (jamais de mur de terre), s'abaisse devant les entrées, et la forêt se resserre autour du Bunker des Bois."""
    import numpy as np
    from scipy import ndimage as nd
    D, N = 2048, 4096
    for p in poses:
        if p["nom"] == "abri_collectif":                                         # seul le kiosque dépasse : la pelouse au-dessus de l'abri garde ses arbres
            v = _volume(p)
            pose = (v.a[v.cave + 1:] > 1).any(0)
            w = np.s_[p["z"] + D:p["z"] + D + p["p"], p["x"] + D:p["x"] + D + p["l"]]
            occ = T["occupe"][w]
            occ[(occ == 9) & (nd.distance_transform_edt(~pose) > 4)] = 0
            T["occupe"][w] = occ
        if p["sol"] != "enterre" and p["nom"] != "mine_combe":
            continue
        v = _volume(p)
        pied = (v.a[max(0, v.cave - 9):v.cave + 1] != 0).any(0) if p["sol"] else np.ones((p["p"], p["l"]), bool)      # la mine : tout le carreau est au même niveau
        if not pied.any():
            continue
        R = 74
        x0, z0 = p["x"] + D - R, p["z"] + D - R
        L, P = p["l"] + 2 * R, p["p"] + 2 * R
        a, b, c, d = max(0, z0), min(N, z0 + P), max(0, x0), min(N, x0 + L)
        F = np.zeros((P, L), bool)
        F[R:R + p["p"], R:R + p["l"]] = pied
        F = F[a - z0:b - z0, c - x0:d - x0]
        w = np.s_[a:b, c:d]
        s = T["h"][w].astype(np.float32) + 1 + T["n"][w] / 8.0
        occ = T["occupe"][w]
        dist = nd.distance_transform_edt(~F)
        cible = p["y"] + 1.0
        libre = np.isin(occ, (0, 3, 8, 9)) & (T["eau"][w] < -90)
        voie = np.isin(occ, (1, 2)) & (T["eau"][w] < -90)
        zz, xx = np.mgrid[a:b, c:d]
        fait = np.zeros(F.shape, bool)
        # remonter : talus de 1,9 bloc de long par bloc de haut
        t = np.clip((dist - 1.0) / np.clip((cible - s) * 1.9, 3, 34), 0, 1)
        t = t * t * (3 - 2 * t)
        neuf = np.where(s < cible, cible * (1 - t) + s * t, s)
        # s'abaisser devant chaque entrée
        for e in v.notes.get("entrees", []):
            q = np.hypot(xx - (p["x"] + D + e["p"][0]), zz - (p["z"] + D + e["p"][2]))
            r = np.clip((s - cible) * 2.2, 4, 30)
            k = np.clip((q - 7) / r, 0, 1)
            k = k * k * (3 - 2 * k)
            neuf = np.where((s > cible) & ~F, np.minimum(neuf, cible * (1 - k) + s * k), neuf)
            if voie.any() and p["nom"] != "mine_combe":                          # le chemin remonte en rampe jusqu'à la cour, sur un remblai qui se fond dans la pente
                rampe = np.maximum(s, cible - np.maximum(0, q - 5) * 0.21)
                dr, (iz, ix) = nd.distance_transform_edt(~voie, return_indices=True)
                leve = (rampe - s)[iz, ix]                                       # de combien monte le bout de chemin le plus proche : ses abords montent d'autant, en se fondant dans la pente
                k = np.clip(1 - np.maximum(0, dr - 1.5) / (8 + 3 * leve), 0, 1)
                neuf = np.where(voie, np.maximum(neuf, rampe), np.where(libre & ~F, np.maximum(neuf, s + leve * k * k * (3 - 2 * k)), neuf))
                fait = voie
        if p["nom"] == "bunker_pic":
            neuf = _pied_du_pic(T, w, p, v, neuf, cible, dist, F, voie)
            libre = libre | (np.isin(occ, (0, 3, 8, 9)) & ~F)
        if p["nom"] == "mine_combe":
            neuf, rampe = _rampe_du_carreau(T, w, p, v, neuf, s, cible, voie)
            libre = libre | rampe
        m = (libre | fait) & ~F & (np.abs(neuf - s) > 0.06)
        e8 = np.round(neuf * 8).astype(np.int32)
        T["h"][w] = np.where(m, e8 // 8 - 1, T["h"][w])
        T["n"][w] = np.where(m, e8 % 8, T["n"][w])
        if p["nom"] == "bunker_pic":                                             # rien ne pousse devant la baie de l'observatoire (au sud, une fois posé)
            loin = (xx >= p["x"] + D + 22) & (xx < p["x"] + D + 56) & (zz >= p["z"] + D + p["p"] - 6) & (zz < p["z"] + D + p["p"] + 40)
            occ[loin & (occ == 0)] = 8
        else:
            loin = np.zeros(F.shape, bool)
        # hors de la butte, la forêt reprend ses droits
        boite = (xx >= p["x"] + D) & (xx < p["x"] + D + p["l"]) & (zz >= p["z"] + D) & (zz < p["z"] + D + p["p"])
        occ[(occ == 9) & boite & (dist > 5)] = 0
        occ[(occ == 8) & (dist > 5) & ~loin] = 0
        T["occupe"][w] = occ
        if p["nom"] in FORETS and "foret" in T:
            dens, ess, larg = FORETS[p["nom"]]
            g = np.random.default_rng(5)
            bruit = nd.gaussian_filter(g.random(dist.shape), 7)
            bruit = (bruit - bruit.min()) / (np.ptp(bruit) + 1e-6)
            f = 255 * dens * np.clip(1.25 - dist / larg, 0, 1) * (0.45 + 0.75 * bruit)
            for e in v.notes.get("entrees", []):                                 # clairière devant l'entrée
                f *= np.clip((np.hypot(xx - (p["x"] + D + e["p"][0]), zz - (p["z"] + D + e["p"][2])) - 9) / 22, 0, 1)
            f = np.where(F, 0, f)
            k = f > T["foret"][w]
            T["foret"][w] = np.where(k, f, T["foret"][w]).astype(np.uint8)
            if "essence" in T:
                T["essence"][w] = np.where(k & (f > 30), ess, T["essence"][w])
    return np.zeros((0, 4), np.int64), []
