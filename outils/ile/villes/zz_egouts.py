"""Égouts de Bellerive : sous le boulevard, la rue du port et la promenade. Fichier lu en dernier (zz_) : le réseau passe sous la ville sans déranger ses contrôles, et ses cheminées
percent la rue une fois celle-ci finie. `sol` = "souterrain" : rien n'est aplani."""

VOIES = []

POSES = [
    ["egouts_bellerive", 0, -471, 1547, 0, {"y": 65, "chevauche": 1}],
]

VUES = [
    ["egouts_galerie", -451, 53.62, 1556.5, 270, 4],
    ["egouts_bassin", -420.6, 53.62, 1548.5, 315, 8],
    ["egouts_campement", -344.4, 53.62, 1660.5, 52, 8],
    ["egouts_refuge", -312.5, 53.62, 1607.5, 150, 8],
    ["egouts_pompes", -361.4, 53.62, 1615.5, 52, 8],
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
