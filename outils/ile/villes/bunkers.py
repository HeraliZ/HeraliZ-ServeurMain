"""Souterrains de l'île : Bunker des Bois, Bunker du Pic, Mine de la Combe, abris et égouts : poses, chemins d'accès et points de vue pour le vrai jeu.

Bois et Pic : `quarts=3`, entrée à l'est, où arrivent les chemins C1 et C3 ; hauteurs imposées (le sol de la cour et de l'aire est au niveau du plateau). Le volume apporte
sa colline ou son piton (`v.notes["sol"] = "enterre"`). Au Pic, la baie de l'observatoire regarde au sud, au-dessus de la falaise."""

VOIES = [
    {"classe": "chemin", "points": [[-273.45, 206.55], [-272.0, 199.0], [-270.0, 191.0], [-270.5, 184.0], [-275.5, 179.5]]},
]

POSES = [
    ["bunker_bois", 0, -427, 130, 3, {"y": 100}],
    ["bunker_pic", 0, 242, -633, 3, {"y": 131}],
]

VUES = [
    ["bois_entree", -274.5, 102.62, 180.5, 90, -2],
    ["bois_ecluse", -310.5, 98.62, 180.5, 90, -2],
    ["bois_hall", -327.6, 98.62, 180.5, 90, 5],
    ["bois_armurerie", -330.8, 98.62, 149.4, 75, 8],
    ["bois_armurerie_allee", -346.4, 98.62, 156.6, 260, 8],
    ["bois_labo", -374.6, 98.62, 179.6, 125, 8],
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
    ["pic_passerelle", 293, 141.62, -570, 145, 14],
    ["pic_labo", 276.6, 133.62, -615, 80, 8],
    ["pic_serveurs", 263.5, 133.62, -584.5, 90, 2],
    ["pic_archives", 263, 141.62, -593.5, 95, 5],
    ["pic_specimens", 269.5, 125.62, -570, 230, 6],
    ["pic_salle_blanche", 296.4, 133.62, -624.4, 50, 10],
    ["pic_controle", 291.6, 141.62, -623.4, 30, 6],
    ["pic_observatoire", 281.5, 149.62, -561.5, 5, 4],
    ["pic_falaise", 285, 150, -474, 180, 2],
    ["bois_colline", -250, "+34", 250, 140, 24],
]


# ------------------------------------------------------------------------------------------------ raccord des buttes au terrain
FORETS = {"bunker_bois": (0.78, 5, 46)}                                          # densité, essence (matieres.ESSENCES), largeur de la ceinture boisée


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


def amenager(T, poses):
    """Le terrain remonte en pente douce jusqu'au pied de chaque butte (jamais de mur de terre), s'abaisse devant les entrées, et la forêt se resserre autour du Bunker des Bois."""
    import numpy as np
    from scipy import ndimage as nd
    D, N = 2048, 4096
    for p in poses:
        if p["sol"] != "enterre":
            continue
        v = _volume(p)
        pied = (v.a[max(0, v.cave - 9):v.cave + 1] != 0).any(0)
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
            if voie.any():                                                       # le chemin remonte en rampe jusqu'à la cour, sur un remblai qui se fond dans la pente
                rampe = np.maximum(s, cible - np.maximum(0, q - 5) * 0.21)
                dr, (iz, ix) = nd.distance_transform_edt(~voie, return_indices=True)
                neuf = np.where(voie, np.maximum(neuf, rampe), np.where(libre & ~F & (dr < 22), np.maximum(neuf, rampe[iz, ix] - np.maximum(0, dr - 1.5) * 0.5), neuf))
                fait = voie
        m = (libre | fait) & ~F & (np.abs(neuf - s) > 0.06)
        e8 = np.round(neuf * 8).astype(np.int32)
        T["h"][w] = np.where(m, e8 // 8 - 1, T["h"][w])
        T["n"][w] = np.where(m, e8 % 8, T["n"][w])
        if p["nom"] == "bunker_pic":                                             # rien ne pousse devant la baie de l'observatoire (au sud, une fois posé)
            occ[(xx >= p["x"] + D + 15) & (xx < p["x"] + D + 62) & (zz >= p["z"] + D + p["p"] - 6) & (occ == 0)] = 8
            loin = (xx >= p["x"] + D + 15) & (xx < p["x"] + D + 62) & (zz >= p["z"] + D + p["p"] - 6)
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
