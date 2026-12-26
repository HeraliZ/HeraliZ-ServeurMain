"""Corps solide du cargo pour le jeu (Coque.java) : chaque case du navire, sa forme au seizième de bloc, l'eau qui l'entoure, les échelles, les lampes. Écrit coque.bin.
  python grille.py <carreaux.json (fabriquer.py)> <sortie/coque.bin>"""
import gzip
import json
import struct
import sys
from pathlib import Path

import numpy as np

import navire as N
import plan
from forme import Forme

OX, OY, OZ, NX, NY, NZ = -56, -8, -10, 112, 34, 20
S = 16
EAU, ECHELLE, OPAQUE = 1, 2, 4


def coque():
    """Sous-cases (au huitième) dans la coque, et sous-cases de l'intérieur habité, sous le pont."""
    M = 8
    xs, ys, zs = [o + (np.arange(n * M) + .5) / M for o, n in ((OX, NX), (OY, 14), (OZ, NZ))]
    D = np.array([[N.demi(x, y) for x in xs] for y in ys])            # (y, x)
    D[ys < N.FOND] = 0
    D[ys > N.PONT] = 0
    dedans = np.abs(zs)[None, :, None] < D[:, None, :]                 # (y, z, x)
    b45, b05 = [np.array([plan.bord_interieur(x, y) for x in xs]) for y in (-4.5, .5)]
    barre = np.array([min(7.0, N.demi(x, 1.2) - .9) for x in xs])
    az = np.abs(zs)[None, :, None]
    Y, X = ys[:, None, None], xs[None, None, :]
    haut = (Y > N.CALE) & (Y < N.PONT - .4)
    vide = haut & (((X > -20.5) & (X < 8) | (X > 10) & (X < N.AV - .4)) & (az < b45) | (X > -41.5) & (X < -21) & ((Y < .5) & (az < b45) | (Y >= .5) & (az < b05)))
    vide |= (X > -53) & (X < -43) & (Y > 1) & (Y < N.PONT - .4) & (az < barre)
    # passage entre les deux cales
    zz = zs[None, :, None]
    vide |= (X >= 8) & (X <= 10) & (zz > 3.8) & (zz < 5.2) & (Y > N.CALE) & (Y < N.CALE + 2.5)
    vide |= (X >= -21) & (X <= -20.5) & (zz > -5.15) & (zz < -3.85) & (Y > N.CALE) & (Y < N.CALE + 2.35)
    # épaisseur du pont : ouverte aux écoutilles et aux descentes (les pièces du plan referment ce qui doit l'être)
    for x0, z0, x1, z1 in (plan.EC1, plan.EC2, plan.TROU_MACHINES, plan.TROU_BARRE, plan.TROU_CALE):
        vide |= (Y >= N.PONT - .4) & (X > x0) & (X < x1) & (zz > z0) & (zz < z1)
    return dedans, vide


def boites(b):
    """Le moins de boîtes possible (glouton) pour un volume 16³ (y, z, x) ; rend x0, y0, z0, x1, y1, z1."""
    b = b.copy()
    R = []
    while b.any():
        y, z, x = np.unravel_index(int(np.argmax(b)), b.shape)
        x1 = x
        while x1 < S and b[y, z, x1]:
            x1 += 1
        z1 = z
        while z1 < S and b[y, z1, x:x1].all():
            z1 += 1
        y1 = y
        while y1 < S and b[y1, z:z1, x:x1].all():
            y1 += 1
        b[y:y1, z:z1, x:x1] = False
        R.append((x, y, z, x1, y1, z1))
    return R


def fabriquer(F):
    dedans, vide = coque()
    V = np.zeros((NY, NZ, NX), bool)
    formes = {}                                                       # (y, z, x) -> volume 16³

    def vol(j, k, i):
        c = formes.get((j, k, i))
        if c is None:
            c = formes[j, k, i] = np.zeros((S, S, S), bool)
        return c
    # coque : pleine entre la tôle et l'intérieur
    etat = np.zeros((NY, NZ, NX), np.uint8)
    contenu = np.zeros((NY, NZ, NX), np.int32)
    M = 8
    plein = dedans & ~vide
    bl = lambda a: a.reshape(14, M, NZ, M, NX, M).transpose(0, 2, 4, 1, 3, 5)
    P, De, Vi = bl(plein), bl(dedans), bl(vide)
    for j, k, i in np.argwhere(De.any((3, 4, 5))):
        if P[j, k, i].any():
            vol(j, k, i)[:] |= P[j, k, i].repeat(2, 0).repeat(2, 1).repeat(2, 2)
        if j + OY < 0:
            if not De[j, k, i].all():
                etat[j, k, i] |= EAU
                assert not Vi[j, k, i].any(), ("la cale touche la mer", i + OX, j + OY, k + OZ)
            else:
                contenu[j, k, i] = 1                                   # au sec
    # pièces solides du plan
    for x0, y0, z0, x1, y1, z1 in F.solides:
        q = [round((v - o) * S) for v, o in zip((x0, y0, z0, x1, y1, z1), (OX, OY, OZ) * 2)]
        for a in range(3):
            if q[a + 3] <= q[a]:
                q[a + 3] = q[a] + 1
            q[a], q[a + 3] = max(0, q[a]), min((NX, NY, NZ)[a] * S, q[a + 3])
        if any(q[a + 3] <= q[a] for a in range(3)):
            continue
        for j in range(q[1] // S, (q[4] - 1) // S + 1):
            for k in range(q[2] // S, (q[5] - 1) // S + 1):
                for i in range(q[0] // S, (q[3] - 1) // S + 1):
                    vol(j, k, i)[max(0, q[1] - j * S):q[4] - j * S, max(0, q[2] - k * S):q[5] - k * S, max(0, q[0] - i * S):q[3] - i * S] = True
    # sous l'eau, une pièce ne sort jamais de la coque
    for (j, k, i), c in list(formes.items()):
        if j + OY < 0 and not De[j, k, i].any():
            del formes[j, k, i]
    # échelles : la case où se tient celui qui grimpe, et celle du mur
    for x, z, y0, y1, dx, dz in plan.ECHELLES:
        for y in range(int(np.floor(y0)), int(np.ceil(y1)) + 1):
            for d in (.02, .34, .62):
                i, j, k = int(np.floor(x + dx * d)) - OX, y - OY, int(np.floor(z + dz * d)) - OZ
                etat[j, k, i] |= ECHELLE
                formes.setdefault((j, k, i), np.zeros((S, S, S), bool))
                if y < 0 and not (De[j, k, i].all() if j < 14 else False):
                    etat[j, k, i] |= EAU
    # lampes
    for l in F.lampes:
        i, j, k = [int(np.floor(v)) - o for v, o in zip(l[:3], (OX, OY, OZ))]
        if not (0 <= i < NX and 0 <= j < NY and 0 <= k < NZ):
            continue
        n = 3 if l[3] >= 12 else 2 if l[3] >= 7 else 1
        etat[j, k, i] = (etat[j, k, i] & 0xCF) | (n << 4)
        formes.setdefault((j, k, i), np.zeros((S, S, S), bool))
    palette, noms = [], {}
    for (j, k, i), c in formes.items():
        # pont ou plafond d'un bord à l'autre de la case, ou case pleine : le ciel ne passe pas
        if c.any(0).mean() > .97:
            etat[j, k, i] |= OPAQUE
        q = c.tobytes()
        if q not in noms:
            noms[q] = len(palette)
            palette.append(boites(c))
        contenu[j, k, i] = 2 + noms[q]
    # contrôle : aucune case au sec ne touche la mer (elle coulerait dedans)
    air = (contenu == 1)
    libre = np.zeros_like(air)
    for j in range(-OY):
        libre[j] = contenu[j] == 0
    fuite = 0
    for ax in range(3):
        for s in (1, -1):
            fuite += int((air & np.roll(libre, s, ax)).sum())
    assert fuite == 0, "%d cases au sec touchent la mer" % fuite
    return contenu, etat, palette


def main():
    F = Forme(json.loads(Path(sys.argv[1]).read_text(encoding="utf-8")))
    plan.construire(F)
    c, e, p = fabriquer(F)
    b = struct.pack(">I6hI", 0x485A4331, NX, NY, NZ, OX, OY, OZ, len(p))
    for q in p:
        assert len(q) < 256
        b += bytes([len(q)]) + bytes(v for r in q for v in r)
    b += c.astype(">i2").tobytes() + e.tobytes()
    Path(sys.argv[2]).parent.mkdir(parents=True, exist_ok=True)
    Path(sys.argv[2]).write_bytes(gzip.compress(b, 9, mtime=0))
    print("%d cases du navire, dont %d au sec, %d dans l'eau, %d échelles, %d lampes ; %d formes, %.1f boîtes en moyenne, %d au plus ; %d octets" % (
        (c > 0).sum(), (c == 1).sum(), (e & EAU > 0).sum(), (e & ECHELLE > 0).sum(), (e >> 4 > 0).sum(), len(p), np.mean([len(q) for q in p]), max(len(q) for q in p), Path(sys.argv[2]).stat().st_size))


if __name__ == "__main__":
    main()
