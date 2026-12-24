"""Rendu logiciel proche de Minecraft 1.20.1 avec Embeddium 0.3.31 : un rayon par point de l'écran, blocs de la vraie carte,
modèles et textures de la pile de packs, teintes de biome, carte de lumière de CielHeraliz, ombre propre de chaque face,
lumière douce ou plate, mipmaps (GL_NEAREST_MIPMAP_LINEAR), eau transparente, brouillard."""
import math

import numpy as np
from numba import njit, prange

INF = 1e30
# faces : 0 bas, 1 haut, 2 nord, 3 sud, 4 ouest, 5 est
DX = np.array([0, 0, 0, 0, -1, 1], np.int64)
DY = np.array([-1, 1, 0, 0, 0, 0], np.int64)
DZ = np.array([0, 0, -1, 1, 0, 0], np.int64)


# ------------------------------------------------------------------------------------------------ lumière
@njit(cache=True)
def lumiere_ciel(b, opac):
    H, NZ, NX = b.shape
    s = np.zeros((H, NZ, NX), np.uint8)
    cap = 60_000_000
    f = np.empty(cap, np.int64)
    n = 0
    for z in range(NZ):
        for x in range(NX):
            v = 15
            for y in range(H - 1, -1, -1):
                o = opac[b[y, z, x]]
                if o >= 15:
                    break
                if v == 15 and o == 0:
                    s[y, z, x] = 15
                else:
                    v = v - max(1, o)
                    if v <= 0:
                        break
                    s[y, z, x] = v
    for y in range(H):
        for z in range(NZ):
            for x in range(NX):
                v = s[y, z, x]
                if v < 2:
                    continue
                ok = False
                for k in range(6):
                    yy, zz, xx = y + DY[k], z + DZ[k], x + DX[k]
                    if xx < 0 or zz < 0 or yy < 0 or xx >= NX or zz >= NZ or yy >= H:
                        continue
                    if s[yy, zz, xx] + 1 < v and opac[b[yy, zz, xx]] < 15:
                        ok = True
                        break
                if ok and n < cap:
                    f[n] = (y * NZ + z) * NX + x
                    n += 1
    return propager(b, opac, s, f, n)


@njit(cache=True)
def propager(b, opac, s, f, n):
    H, NZ, NX = b.shape
    cap = f.shape[0]
    i = 0
    while i < n:
        c = f[i]
        i += 1
        x = c % NX
        z = (c // NX) % NZ
        y = c // (NX * NZ)
        v = s[y, z, x]
        for k in range(6):
            yy, zz, xx = y + DY[k], z + DZ[k], x + DX[k]
            if xx < 0 or zz < 0 or yy < 0 or xx >= NX or zz >= NZ or yy >= H:
                continue
            o = opac[b[yy, zz, xx]]
            if o >= 15:
                continue
            w = int(v) - max(1, int(o))
            if w > s[yy, zz, xx]:
                s[yy, zz, xx] = w
                if w > 1 and n < cap:
                    f[n] = (yy * NZ + zz) * NX + xx
                    n += 1
    return s


@njit(cache=True)
def lumiere_blocs(b, opac, emi):
    H, NZ, NX = b.shape
    s = np.zeros((H, NZ, NX), np.uint8)
    f = np.empty(20_000_000, np.int64)
    n = 0
    for y in range(H):
        for z in range(NZ):
            for x in range(NX):
                e = emi[b[y, z, x]]
                if e > 0:
                    s[y, z, x] = e
                    f[n] = (y * NZ + z) * NX + x
                    n += 1
    return propager(b, opac, s, f, n)


# ------------------------------------------------------------------------------------------------ hasard de Minecraft
@njit(cache=True)
def graine(x, y, z):
    a = np.int64(np.int32(np.int64(x) * np.int64(3129871)))
    i = a ^ (np.int64(z) * np.int64(116129781)) ^ np.int64(y)
    i = i * i * np.int64(42317861) + i * np.int64(11)
    return i >> 16


@njit(cache=True)
def suivant32(etat):
    etat = (etat * np.int64(25214903917) + np.int64(11)) & np.int64((1 << 48) - 1)
    return etat, np.int64(np.int32(etat >> 16))


@njit(cache=True)
def tirage(x, y, z, total):
    e = (graine(x, y, z) ^ np.int64(25214903917)) & np.int64((1 << 48) - 1)
    e, h = suivant32(e)
    e, l = suivant32(e)
    # (int) nextLong() : les 32 bits du bas
    v = np.int64(np.int32((h << np.int64(32)) + l))
    if v < 0:
        v = -v
    return v % total


# ------------------------------------------------------------------------------------------------ textures
@njit(cache=True)
def lire_tex(td, toff, tw, th, tnl, tid, u, v, lam, out):
    """GL_NEAREST_MIPMAP_LINEAR ; lam <= 0 : plus proche au niveau 0."""
    n = tnl[tid] - 1
    if lam <= 0.0 or n == 0:
        l0 = 0
        l1 = 0
        f = 0.0
    else:
        d = min(lam, float(n))
        l0 = int(d)
        l1 = min(l0 + 1, n)
        f = d - l0
    w = tw[tid] >> l0
    h = th[tid] >> l0
    px = int(u * w)
    py = int(v * h)
    px = 0 if px < 0 else (w - 1 if px >= w else px)
    py = 0 if py < 0 else (h - 1 if py >= h else py)
    k = toff[tid, l0] + py * w + px
    for c in range(4):
        out[c] = td[k, c]
    if f > 0.0:
        w = tw[tid] >> l1
        h = th[tid] >> l1
        px = int(u * w)
        py = int(v * h)
        px = 0 if px < 0 else (w - 1 if px >= w else px)
        py = 0 if py < 0 else (h - 1 if py >= h else py)
        k = toff[tid, l1] + py * w + px
        for c in range(4):
            out[c] = out[c] * (1 - f) + td[k, c] * f


@njit(cache=True)
def carte(lm, bl, sl, out):
    """Carte de lumière 16 x 16 lue en bilinéaire comme le programme graphique : uv / 256 * 16 - 0,5 (bl, sl en 0..240)."""
    x = min(max(bl / 16.0, 0.5), 15.5) - 0.5
    y = min(max(sl / 16.0, 0.5), 15.5) - 0.5
    x0 = int(x)
    y0 = int(y)
    x1 = min(x0 + 1, 15)
    y1 = min(y0 + 1, 15)
    fx = x - x0
    fy = y - y0
    for c in range(3):
        out[c] = ((lm[y0, x0, c] * (1 - fx) + lm[y0, x1, c] * fx) * (1 - fy)
                  + (lm[y1, x0, c] * (1 - fx) + lm[y1, x1, c] * fx) * fy)


@njit(cache=True)
def id_en(vox, x, y, z):
    H, NZ, NX = vox.shape
    if x < 0 or y < 0 or z < 0 or x >= NX or z >= NZ or y >= H:
        return 0
    return vox[y, z, x]


@njit(cache=True)
def lum_en(l, x, y, z, defaut):
    H, NZ, NX = l.shape
    if x < 0 or y < 0 or z < 0 or x >= NX or z >= NZ or y >= H:
        return defaut
    return l[y, z, x]


@njit(cache=True)
def minnz(a, b):
    if a == 0:
        return b
    if b == 0:
        return a
    return min(a, b)


@njit(cache=True)
def quatre(a, b, c, d):
    if a == 0 or b == 0 or c == 0 or d == 0:
        m = minnz(minnz(a, b), minnz(c, d))
        a = max(a, m)
        b = max(b, m)
        c = max(c, m)
        d = max(d, m)
    return (a + b + c + d) / 4.0


# axes dans le plan de chaque face : (a, b)
AX = np.array([[1, 0, 0], [1, 0, 0], [1, 0, 0], [1, 0, 0], [0, 0, 1], [0, 0, 1]], np.int64)
BX = np.array([[0, 0, 1], [0, 0, 1], [0, 1, 0], [0, 1, 0], [0, 1, 0], [0, 1, 0]], np.int64)


@njit(cache=True)
def eclairage(vox, sky, blo, s_ao, s_op, s_full, lm, x, y, z, face, decal, fa, fb, doux, res, tmp):
    """res[0..2] = lumière x occlusion au point (fa, fb) de la face ; doux : lumière douce, sinon plate."""
    if decal:
        ax, ay, az = x + DX[face], y + DY[face], z + DZ[face]
    else:
        ax, ay, az = x, y, z
    if not doux:
        sl = 16 * int(lum_en(sky, ax, ay, az, 15))
        bl = 16 * int(lum_en(blo, ax, ay, az, 0))
        carte(lm, float(bl), float(sl), res)
        return
    ic = id_en(vox, ax, ay, az)
    if decal and s_full[ic]:
        cs, cb = 16 * int(lum_en(sky, x, y, z, 15)), 16 * int(lum_en(blo, x, y, z, 0))
    else:
        cs, cb = 16 * int(lum_en(sky, ax, ay, az, 15)), 16 * int(lum_en(blo, ax, ay, az, 0))
    cao = s_ao[ic]
    # quatre coins : (-a,-b) (+a,-b) (+a,+b) (-a,+b)
    c = np.zeros((4, 3))
    br = np.zeros(4)
    for k in range(4):
        sa = 1 if k == 1 or k == 2 else -1
        sb = 1 if k >= 2 else -1
        x1, y1, z1 = ax + sa * AX[face, 0], ay + sa * AX[face, 1], az + sa * AX[face, 2]
        x2, y2, z2 = ax + sb * BX[face, 0], ay + sb * BX[face, 1], az + sb * BX[face, 2]
        i1 = id_en(vox, x1, y1, z1)
        i2 = id_en(vox, x2, y2, z2)
        s1, b1 = 16 * int(lum_en(sky, x1, y1, z1, 15)), 16 * int(lum_en(blo, x1, y1, z1, 0))
        s2, b2 = 16 * int(lum_en(sky, x2, y2, z2, 15)), 16 * int(lum_en(blo, x2, y2, z2, 0))
        if s_op[i1] and s_op[i2]:
            i3, s3, b3 = i1, s1, b1
        else:
            x3, y3, z3 = x1 + x2 - ax, y1 + y2 - ay, z1 + z2 - az
            i3 = id_en(vox, x3, y3, z3)
            s3, b3 = 16 * int(lum_en(sky, x3, y3, z3, 15)), 16 * int(lum_en(blo, x3, y3, z3, 0))
        ao = (s_ao[i1] + s_ao[i2] + s_ao[i3] + cao) * 0.25
        # Embeddium : lumière nulle -> plus petite non nulle
        sl = quatre(s1, s2, s3, cs)
        bl = (b1 + b2 + b3 + cb) / 4.0
        carte(lm, bl, sl, tmp)
        br[k] = ao
        for q in range(3):
            c[k, q] = tmp[q] * ao
    # triangle : la diagonale relie la paire la plus claire
    if br[0] + br[2] > br[1] + br[3]:
        if fa >= fb:              # triangle 0,1,2
            w0, w1, w2, w3 = 1 - fa, fa - fb, fb, 0.0
        else:                     # triangle 0,2,3
            w0, w1, w2, w3 = 1 - fb, 0.0, fa, fb - fa
    else:
        if fa + fb <= 1:          # triangle 0,1,3
            w0, w1, w2, w3 = 1 - fa - fb, fa, 0.0, fb
        else:                     # triangle 1,2,3
            w0, w1, w2, w3 = 0.0, 1 - fb, fa + fb - 1, 1 - fa
    for q in range(3):
        res[q] = c[0, q] * w0 + c[1, q] * w1 + c[2, q] * w2 + c[3, q] * w3


@njit(cache=True)
def lisse(a, b, x):
    t = (x - a) / (b - a)
    t = 0.0 if t < 0 else (1.0 if t > 1 else t)
    return t * t * (3 - 2 * t)


# ------------------------------------------------------------------------------------------------ rendu
@njit(cache=True, parallel=True)
def rendre(W, H, cam, avant, droite, haut, tanx, tany, vox, org, sky, blo, lm,
           s_nv, s_v0, s_wt, s_full, s_op, s_ao, s_eau, s_off, s_lum, s_verre,
           v_w, v_q0, v_qn,
           q_p0, q_r1, q_r2, q_n, q_uv0, q_du, q_dv, q_tex, q_teinte, q_cull, q_face, q_shade, q_ao, q_align, q_tri, q_lay, q_em,
           td, toff, tw, th, tnl, teintes, tex_eau, eau_alpha, eau_coul, haut_eau,
           doux, fog_deb, fog_fin, fog, portee, img, prof, masque, qtex, qbloc):
    NY, NZ, NX = vox.shape
    for j in prange(H):
        tex = np.zeros(4)
        res = np.zeros(3)
        tmp = np.zeros(3)
        coul = np.zeros(3)
        for i in range(W):
            sx = (2 * (i + 0.5) / W - 1) * tanx
            sy = (1 - 2 * (j + 0.5) / H) * tany
            ddx = 2.0 / W * tanx
            ddy = -2.0 / H * tany
            d0 = avant[0] + sx * droite[0] + sy * haut[0]
            d1 = avant[1] + sx * droite[1] + sy * haut[1]
            d2 = avant[2] + sx * droite[2] + sy * haut[2]
            norme = math.sqrt(d0 * d0 + d1 * d1 + d2 * d2)
            ox, oy, oz = cam[0] - org[0], cam[1] - org[1], cam[2] - org[2]
            x, y, z = int(math.floor(ox)), int(math.floor(oy)), int(math.floor(oz))
            stx = 1 if d0 > 0 else -1
            sty = 1 if d1 > 0 else -1
            stz = 1 if d2 > 0 else -1
            tdx = abs(1 / d0) if d0 != 0 else INF
            tdy = abs(1 / d1) if d1 != 0 else INF
            tdz = abs(1 / d2) if d2 != 0 else INF
            tmx = ((x + (1 if stx > 0 else 0)) - ox) / d0 if d0 != 0 else INF
            tmy = ((y + (1 if sty > 0 else 0)) - oy) / d1 if d1 != 0 else INF
            tmz = ((z + (1 if stz > 0 else 0)) - oz) / d2 if d2 != 0 else INF
            T = 1.0
            r0 = r1 = r2 = 0.0
            fini = False
            te = 0.0
            dans_eau = False
            ii = id_en(vox, x, y, z)
            if s_eau[ii]:
                dans_eau = True
            pas = 0
            while pas < 1200:
                pas += 1
                ts = min(tmx, tmy, tmz)
                ident = id_en(vox, x, y, z) if 0 <= y < NY else 0
                if ident != 0:
                    # ---- eau : surface du dessus vue d'en haut
                    if s_eau[ident]:
                        if not dans_eau:
                            au = id_en(vox, x, y + 1, z)
                            plein = s_eau[au]
                            yh = y + (1.0 if plein else haut_eau)
                            touche = False
                            entre = True                      # vrai : le rayon est dans l'eau en sortant de ce bloc
                            if d1 < 0 and not plein:
                                tw_ = (yh - oy) / d1
                                if tw_ >= te - 1e-6 and tw_ <= ts + 1e-6:
                                    touche = True
                                    face = 1
                                elif tw_ > ts:
                                    entre = False             # passe au-dessus de la surface (dernier neuvième du bloc)
                            elif not plein:
                                entre = False
                            if touche and T > 0.01:
                                px, pz = ox + tw_ * d0, oz + tw_ * d2
                                u, v = px - x, pz - z
                                # dérivées
                                dax, day, daz = d0 + ddx * droite[0], d1 + ddx * droite[1], d2 + ddx * droite[2]
                                dbx, dby, dbz = d0 + ddy * haut[0], d1 + ddy * haut[1], d2 + ddy * haut[2]
                                ta = (yh - oy) / day if day < 0 else 1e6
                                tb = (yh - oy) / dby if dby < 0 else 1e6
                                S = float(tw[tex_eau])
                                ra = math.sqrt((ox + ta * dax - px) ** 2 + (oz + ta * daz - pz) ** 2) * S
                                rb = math.sqrt((ox + tb * dbx - px) ** 2 + (oz + tb * dbz - pz) ** 2) * S
                                lam = math.log2(max(ra, rb, 1e-9))
                                lire_tex(td, toff, tw, th, tnl, tex_eau, u, v, lam, tex)
                                eclairage(vox, sky, blo, s_ao, s_op, s_full, lm, x, y, z, 1, True, u, v, doux, res, tmp)
                                a = tex[3] * eau_alpha
                                dist = tw_ * norme
                                f = lisse(fog_deb, fog_fin, dist)
                                for q in range(3):
                                    coul[q] = tex[q] * eau_coul[q] * res[q]
                                    coul[q] = coul[q] * (1 - f) + fog[q] * f
                                r0 += T * a * coul[0]
                                r1 += T * a * coul[1]
                                r2 += T * a * coul[2]
                                T *= (1 - a)
                                if masque[j, i] == 0:
                                    masque[j, i] = 2
                                    prof[j, i] = dist
                                    qtex[j, i] = tex_eau
                                    qbloc[j, i] = ident
                            dans_eau = entre
                    else:
                        dans_eau = False
                        nv = s_nv[ident]
                        if nv > 0:
                            v = s_v0[ident]
                            wx, wy, wz = x + int(org[0]), y + int(org[1]), z + int(org[2])
                            if nv > 1:
                                r = tirage(wx, wy, wz, s_wt[ident])
                                for k in range(nv):
                                    r -= v_w[v + k]
                                    if r < 0:
                                        v = v + k
                                        break
                            bx, by, bz = float(x), float(y), float(z)
                            if s_off[ident]:
                                g = graine(wx, 0, wz)
                                bx += max(-0.25, min(0.25, ((g & 15) / 15.0 - 0.5) * 0.5))
                                bz += max(-0.25, min(0.25, (((g >> 8) & 15) / 15.0 - 0.5) * 0.5))
                                if s_off[ident] == 2:
                                    by += (((g >> 4) & 15) / 15.0 - 1.0) * 0.2
                            # faces du modèle : la plus proche qui passe la découpe ; à égalité, la dernière
                            meil = INF
                            mq = -1
                            mu = mv = ms = mt = 0.0
                            ma = 1.0
                            c0 = c1 = c2 = 0.0
                            for q in range(v_q0[v], v_q0[v] + v_qn[v]):
                                den = q_n[q, 0] * d0 + q_n[q, 1] * d1 + q_n[q, 2] * d2
                                if den >= -1e-9:
                                    continue
                                qx, qy, qz = bx + q_p0[q, 0] - ox, by + q_p0[q, 1] - oy, bz + q_p0[q, 2] - oz
                                t = (q_n[q, 0] * qx + q_n[q, 1] * qy + q_n[q, 2] * qz) / den
                                if t < 1e-3 or t > meil + 1e-5:
                                    continue
                                ex, ey, ez = t * d0 - qx, t * d1 - qy, t * d2 - qz
                                s = ex * q_r1[q, 0] + ey * q_r1[q, 1] + ez * q_r1[q, 2]
                                w = ex * q_r2[q, 0] + ey * q_r2[q, 1] + ez * q_r2[q, 2]
                                if s < -1e-5 or w < -1e-5:
                                    continue
                                if q_tri[q]:
                                    if s + w > 1.00001:
                                        continue
                                elif s > 1.00001 or w > 1.00001:
                                    continue
                                cf = q_cull[q]
                                if cf >= 0:
                                    nb = id_en(vox, x + DX[cf], y + DY[cf], z + DZ[cf])
                                    if s_full[nb] or (s_verre[ident] and s_verre[nb] == s_verre[ident]):
                                        continue
                                u = q_uv0[q, 0] + s * q_du[q, 0] + w * q_dv[q, 0]
                                vv = q_uv0[q, 1] + s * q_du[q, 1] + w * q_dv[q, 1]
                                # niveau de mipmap
                                tid = q_tex[q]
                                lam = -1.0
                                rho = 0.0
                                for e in range(2):
                                    if e == 0:
                                        ax_, ay_, az_ = d0 + ddx * droite[0], d1 + ddx * droite[1], d2 + ddx * droite[2]
                                    else:
                                        ax_, ay_, az_ = d0 + ddy * haut[0], d1 + ddy * haut[1], d2 + ddy * haut[2]
                                    de = q_n[q, 0] * ax_ + q_n[q, 1] * ay_ + q_n[q, 2] * az_
                                    if de > -1e-9:
                                        de = -1e-9
                                    tt = (q_n[q, 0] * qx + q_n[q, 1] * qy + q_n[q, 2] * qz) / de
                                    fx, fy, fz = tt * ax_ - qx, tt * ay_ - qy, tt * az_ - qz
                                    s2 = fx * q_r1[q, 0] + fy * q_r1[q, 1] + fz * q_r1[q, 2]
                                    w2 = fx * q_r2[q, 0] + fy * q_r2[q, 1] + fz * q_r2[q, 2]
                                    du = ((s2 - s) * q_du[q, 0] + (w2 - w) * q_dv[q, 0]) * tw[tid]
                                    dv = ((s2 - s) * q_du[q, 1] + (w2 - w) * q_dv[q, 1]) * th[tid]
                                    rho = max(rho, math.sqrt(du * du + dv * dv))
                                lam = math.log2(max(rho, 1e-9))
                                lay = q_lay[q]
                                if lay == 1:
                                    lam -= 4.0            # cutout : biais de -4 (Embeddium)
                                lire_tex(td, toff, tw, th, tnl, tid, u, vv, lam, tex)
                                if lay == 1 and tex[3] < 0.1:
                                    continue
                                if lay == 2 and tex[3] < 0.1:            # Embeddium 0.3.31 : 0,1 aussi pour cutout_mipped (Minecraft seul : 0,5)
                                    continue
                                if lay == 3 and tex[3] < 0.004:
                                    continue
                                meil = t
                                mq = q
                                ms, mt = s, w
                                c0, c1, c2 = tex[0], tex[1], tex[2]
                                ma = tex[3] if lay == 3 else 1.0
                            if mq >= 0:
                                q = mq
                                t = meil
                                px, py, pz = ox + t * d0 - x, oy + t * d1 - y, oz + t * d2 - z
                                face = q_face[q]
                                if face <= 1:
                                    fa, fb = px, pz
                                elif face <= 3:
                                    fa, fb = px, py
                                else:
                                    fa, fb = pz, py
                                fa = min(max(fa, 0.0), 1.0)
                                fb = min(max(fb, 0.0), 1.0)
                                lisse_ici = doux and q_ao[q] and s_lum[ident] == 0
                                if q_em[q] > 0:
                                    carte(lm, 240.0 * q_em[q] / 15.0, 240.0, res)
                                elif q_cull[q] >= 0 or q_align[q] == 1 or (q_align[q] == 0 and s_full[ident]):
                                    eclairage(vox, sky, blo, s_ao, s_op, s_full, lm, x, y, z, face, True, fa, fb, lisse_ici, res, tmp)
                                else:
                                    eclairage(vox, sky, blo, s_ao, s_op, s_full, lm, x, y, z, face, False, fa, fb, lisse_ici and q_align[q] >= 0, res, tmp)
                                sh = q_shade[q]
                                ti = q_teinte[q]
                                dist = t * norme
                                f = lisse(fog_deb, fog_fin, dist)
                                cc0 = c0 * teintes[ti, 0] * res[0] * sh
                                cc1 = c1 * teintes[ti, 1] * res[1] * sh
                                cc2 = c2 * teintes[ti, 2] * res[2] * sh
                                cc0 = cc0 * (1 - f) + fog[0] * f
                                cc1 = cc1 * (1 - f) + fog[1] * f
                                cc2 = cc2 * (1 - f) + fog[2] * f
                                r0 += T * ma * cc0
                                r1 += T * ma * cc1
                                r2 += T * ma * cc2
                                T *= (1 - ma)
                                if masque[j, i] == 0:
                                    masque[j, i] = 1
                                    prof[j, i] = dist
                                    qtex[j, i] = q_tex[q]
                                    qbloc[j, i] = ident
                                if ma >= 0.999 or T < 0.01:
                                    fini = True
                                    break
                else:
                    dans_eau = False
                # pas suivant
                te = ts
                if te * norme > portee:
                    break
                if tmx <= tmy and tmx <= tmz:
                    x += stx
                    tmx += tdx
                    if x < 0 or x >= NX:
                        break
                elif tmy <= tmz:
                    y += sty
                    tmy += tdy
                    if (y < 0 and sty < 0) or (y >= NY and sty > 0):
                        break
                else:
                    z += stz
                    tmz += tdz
                    if z < 0 or z >= NZ:
                        break
            img[j, i, 0] = r0
            img[j, i, 1] = r1
            img[j, i, 2] = r2
            img[j, i, 3] = 0.0 if fini else T
