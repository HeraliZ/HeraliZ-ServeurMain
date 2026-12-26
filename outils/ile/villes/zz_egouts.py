"""Égouts de Bellerive : sous le boulevard, la rue du port et la promenade. Fichier lu en dernier (zz_) : le réseau passe sous la ville sans déranger ses contrôles, et ses cheminées
percent la rue une fois celle-ci finie. `sol` = "souterrain" : rien n'est aplani."""

VOIES = []

POSES = [
    ["egouts_bellerive", 0, -471, 1547, 0, {"y": 65, "chevauche": 1}],
]

VUES = [
    ["egouts_galerie", -451, 54.62, 1556.5, 270, 4],
    ["egouts_bassin", -408.2, 54.62, 1548.4, 52, 10],
    ["egouts_pilier", -360.2, 54.62, 1564.4, 52, 10],
    ["egouts_campement", -280.2, 54.62, 1580.4, 52, 10],
    ["egouts_refuge", -312.6, 54.62, 1601.3, 334, 14],
    ["egouts_pompes", -361.2, 54.62, 1615.4, 52, 10],
]


def amenager(T, poses):
    return regards(T, poses), []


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


def regards(T, poses):
    """Prolonge les cheminées des égouts jusqu'à la rue : échelle, conduit de brique, plaque poussée à côté du trou."""
    import numpy as np
    import blocs as B
    from volume import DROITE, OPP, VEC
    D, pts = 2048, []
    for p in poses:
        if not p["nom"].startswith("egouts"):
            continue
        for e in _volume(p).notes.get("regards", []):
            x, y0, z, f = p["x"] + e["p"][0], p["y"] + e["p"][1], p["z"] + e["p"][2], e["face"]
            haut = int(T["h"][z + D, x + D])
            dx, dz = VEC[OPP[f]]
            for y in range(y0, haut + 1):
                for a in (-1, 0, 1):
                    for b in (-1, 0, 1):
                        if (a, b) != (0, 0) and y < haut - 1:
                            pts.append((x + a, y, z + b, B.ID("stone_bricks")))
                pts.append((x + dx, y, z + dz, B.ID("stone_bricks" if y < haut else "smooth_stone")))
                pts.append((x, y, z, B.ID("d:echelle_jaune[facing=%s]" % f)))
            for k in (1, 2):
                pts.append((x, haut + k, z, 1))
            a, b = VEC[DROITE[f]]
            h2 = int(T["h"][z + b + D, x + a + D])
            pts.append((x + a, h2 + 1, z + b, B.ID("d:plaque_egout[facing=%s]" % f)))
            T["n"][z + D, x + D] = 0
            T["n"][z + b + D, x + a + D] = 0
    return np.array(pts, np.int64).reshape(-1, 4)
