"""Souterrains de l'île : Bunker des Bois, Bunker du Pic, Mine de la Combe, abris et égouts : poses, chemins d'accès et points de vue pour le vrai jeu.

Bois et Pic : `quarts=3`, entrée à l'est, où arrivent les chemins C1 et C3 ; hauteurs imposées (le sol de la cour et de l'aire). Le volume apporte
sa colline ou son dôme (`v.notes["sol"] = "enterre"`). Au Pic, la baie de l'observatoire regarde au sud, vers le lac.
28/12 (« jamais de vrai pic ») : le Pic est descendu de 21 blocs (terrain/buttes.py, TERRASSES : pas plus bas, le lac du sud est à y 92 et la gorge du nord à y 72-76) ;
ce n'est plus un piton sur un plateau mais un dôme bas, pris sur trois côtés dans une colline douce (`_colline_du_pic`). Le Bois n'a pas bougé : sa colline ne monte que de 13 blocs."""

VOIES = [
    {"classe": "chemin", "points": [[-273.45, 206.55], [-272.0, 199.0], [-270.0, 191.0], [-270.5, 184.0], [-275.5, 179.5]]},
]

POSES = [
    ["bunker_bois", 0, -427, 130, 3, {"y": 100}],
    ["bunker_pic", 0, 242, -633, 3, {"y": 86}],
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
    ["pic_aire", 341, 88.62, -584.5, 90, -6],
    ["pic_ecluse", 316.5, 88.62, -584.5, 90, -4],
    ["pic_caverne", 295.5, 88.62, -584.5, 90, -6],
    ["pic_passerelle", 289, 120.62, -568.6, 153, 14],
    ["pic_labo", 276.4, 88.62, -606.6, 125, 8],
    ["pic_serveurs", 263.5, 88.62, -584.5, 90, 2],
    ["pic_archives", 263, 120.62, -593.5, 95, 5],
    ["pic_specimens", 269.5, 104.62, -570, 230, 6],
    ["pic_salle_blanche", 295.4, 88.62, -612.6, 125, 10],
    ["pic_controle", 288.6, 120.62, -616.4, 28, 8],
    ["pic_observatoire", 281.5, 128.62, -561.5, 5, 4],
    ["pic_armurerie", 306.4, 120.62, -577.4, 145, 8],
    ["pic_directeur", 276.4, 120.62, -607.4, 142, 10],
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
    ["pic_falaise", 285, 129, -474, 180, 2],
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


def _colline_du_pic(T, w, p, v, neuf, cible, dist, F, voie):
    """Le dôme ne sort ni d'une pelouse ni d'une falaise : sur trois côtés, une colline douce monte contre sa roche et n'en laisse dépasser que la calotte.
    Rien devant l'entrée, l'aire ni la bouche de secours ; moins haut au sud, sous la baie de l'observatoire ; jamais de berge raide au-dessus de la gorge ou du lac."""
    import numpy as np
    from scipy import ndimage as nd
    import blocs as B
    import matieres as MA
    D = 2048
    HAUT, SOUS_LA_BAIE, LONG, PENTE = 17.0, 12.0, 54.0, 0.40
    zz, xx = np.mgrid[w[0], w[1]]
    g = np.random.default_rng(31)
    n = nd.gaussian_filter(g.random(F.shape), 6)
    n = (n - n.min()) / (np.ptp(n) + 1e-6)
    aire = np.zeros(F.shape, bool)
    x0, z0 = p["x"] + D - xx[0, 0], p["z"] + D - zz[0, 0]
    aire[z0:z0 + p["p"], x0:x0 + p["l"]] = v.a[v.cave] == B.ID("d:beton_piste")
    e = v.notes.get("sortie_secours", {}).get("p", [79, 4, 70])                  # bouche de secours : repère d'avant rotation (quarts = 3)
    sx, sz = p["x"] + D + e[2], p["z"] + D + p["p"] - 1 - e[0]
    poids = np.clip((nd.distance_transform_edt(~aire) - 10) / 30, 0, 1) * np.clip((np.hypot(xx - sx, zz - sz) - 6) / 26, 0, 1)
    if voie.any():
        poids = poids * np.clip((nd.distance_transform_edt(~voie) - 4) / 14, 0, 1)
    poids = poids * poids * (3 - 2 * poids)
    sud = np.clip((zz - (p["z"] + D + p["p"] - 12)) / 12, 0, 1)
    haut = (HAUT - (HAUT - SOUS_LA_BAIE) * sud) * (0.86 + 0.28 * n)
    # la colline se pose sur le sol qu'elle trouve : là où il est bien plus bas que la cour (côté gorge), elle s'efface, sinon elle ferait un mur
    doux = nd.gaussian_filter(np.where(F, cible, neuf).astype(np.float32), 30)
    haut = haut * np.clip(1 - (cible - doux) / 10.0, 0, 1)
    bosse = np.maximum(neuf, np.minimum(neuf, cible) + haut * poids * np.clip(1 - dist / LONG, 0, 1) ** 1.25)
    E = T["eau"][w] > -90
    if E.any():                                                                  # au-dessus de l'eau, la colline ne monte jamais plus vite que PENTE
        de, (iz, ix) = nd.distance_transform_edt(~E, return_indices=True)
        bosse = np.minimum(bosse, T["eau"][w][iz, ix] + 2.0 + PENTE * de)
    colline = ~F & ~E & (bosse > neuf + 0.06)
    neuf = np.where(colline, bosse, neuf)
    lac = E & (T["eau"][w] > cible - 2)                                          # le lac du sud est plus haut que la cour : plus de fosse sèche entre lui et le bunker
    if lac.any():
        dl, (iz, ix) = nd.distance_transform_edt(~lac, return_indices=True)
        rive = T["eau"][w][iz, ix] + 1.0
        k = np.clip((60 - dl) / 15, 0, 1) * np.clip((nd.distance_transform_edt(~aire) - 6) / 10, 0, 1)
        fosse = ~F & ~E & (neuf < rive) & (k > 0)
        neuf = np.where(fosse, neuf + (rive - neuf) * k, neuf)
        colline |= fosse & (k > 0.5)
    m = T["mat"][w].copy()                                                       # la roche du dôme affleure au contact, en dalles ; le reste est de l'herbe
    dalle = colline & ~voie & (dist < 2.5 + 5 * n) & (n > 0.52)
    m[colline & ~voie] = MA.HERBE
    m[dalle] = MA.ROCHE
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
            neuf = _colline_du_pic(T, w, p, v, neuf, cible, dist, F, voie)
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
