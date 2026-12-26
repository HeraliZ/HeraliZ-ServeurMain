"""Relief par l'eau : écoulement vers la mer (inondation par priorité), creusement des rivières (loi de puissance, schéma implicite de Braun et
Willett 2013), glissement des pentes, gouttes de pluie pour le détail, éboulis."""
import math
import numpy as np
from numba import njit, prange

DI = np.array([-1, -1, -1, 0, 0, 1, 1, 1], np.int64)
DJ = np.array([-1, 0, 1, -1, 1, -1, 0, 1], np.int64)
DD = np.array([1.41421356, 1, 1.41421356, 1, 1, 1.41421356, 1, 1.41421356], np.float32)


@njit(cache=True)
def ecoulement(h, mer, graine):
    """Ordre de la mer vers les sources, receveur de chaque case, hauteur remplie (les creux sont noyés). mer : cases à niveau fixe."""
    N, M = h.shape
    n = N * M
    np.random.seed(graine)
    plein = h.ravel().copy()
    recv = np.arange(n).astype(np.int32)
    ordre = np.empty(n, np.int32)
    vu = np.zeros(n, np.uint8)
    # tas binaire (clé, indice)
    cle = np.empty(n + 1, np.float32); idx = np.empty(n + 1, np.int32); t = 0
    m = mer.ravel()
    for i in range(N):
        for j in range(M):
            k = i * M + j
            if m[k]:
                # seules les cases de mer qui touchent la terre comptent
                bord = False
                for q in range(8):
                    a, b = i + DI[q], j + DJ[q]
                    if 0 <= a < N and 0 <= b < M and not m[a * M + b]: bord = True; break
                vu[k] = 1
                if bord:
                    t += 1; c = t; v = plein[k]
                    while c > 1 and cle[c >> 1] > v:
                        cle[c] = cle[c >> 1]; idx[c] = idx[c >> 1]; c >>= 1
                    cle[c] = v; idx[c] = k
    no = 0
    while t > 0:
        k = idx[1]; v = cle[t]; e = idx[t]; t -= 1
        c = 1
        while True:
            f = c * 2
            if f > t: break
            if f < t and cle[f + 1] < cle[f]: f += 1
            if cle[f] < v: cle[c] = cle[f]; idx[c] = idx[f]; c = f
            else: break
        if t > 0: cle[c] = v; idx[c] = e
        ordre[no] = k; no += 1
        i, j = k // M, k % M
        for q in range(8):
            a, b = i + DI[q], j + DJ[q]
            if a < 0 or b < 0 or a >= N or b >= M: continue
            w = a * M + b
            if vu[w]: continue
            vu[w] = 1
            if plein[w] <= plein[k]: plein[w] = plein[k] + np.float32(2e-3) * np.float32(np.random.random() ** 2 + 0.02)
            recv[w] = k
            t += 1; c = t; v2 = plein[w]
            while c > 1 and cle[c >> 1] > v2:
                cle[c] = cle[c >> 1]; idx[c] = idx[c >> 1]; c >>= 1
            cle[c] = v2; idx[c] = w
    return ordre[:no], recv, plein.reshape(N, M)


@njit(cache=True, parallel=True)
def plus_raide(plein, recv, mer, jx, jz):
    """Receveur le plus raide (pente par distance) sur la surface remplie ; garde celui de l'inondation à défaut."""
    N, M = plein.shape
    r = recv.copy()
    d = np.ones(N * M, np.float32)
    for i in prange(N):
        for j in range(M):
            k = i * M + j
            if mer[i, j]: continue
            best = np.float32(0.0); v = plein[i, j]
            for q in range(8):
                a, b = i + DI[q], j + DJ[q]
                if a < 0 or b < 0 or a >= N or b >= M: continue
                ex = DJ[q] + jx[a, b] - jx[i, j]; ez = DI[q] + jz[a, b] - jz[i, j]
                l = max(np.float32(0.35), np.sqrt(ex * ex + ez * ez))
                s = (v - plein[a, b]) / l
                if s > best: best = s; r[k] = a * M + b; d[k] = l
            if best == 0.0:
                a, b = recv[k] // M, recv[k] % M
                d[k] = np.float32(1.41421356) if (a != i and b != j) else np.float32(1.0)
    return r, d


@njit(cache=True)
def drainage(ordre, recv, pluie):
    A = pluie.ravel().copy()
    for q in range(len(ordre) - 1, -1, -1):
        k = ordre[q]; r = recv[k]
        if r != k: A[r] += A[k]
    return A


@njit(cache=True)
def creuser(h, ordre, recv, dist, A, U, K, mer, dt, dx, m, seuil):
    """Un pas : soulèvement + creusement implicite, de la mer vers l'amont."""
    f = h.ravel(); u = U.ravel(); kk = K.ravel(); s = mer.ravel()
    for q in range(len(ordre)):
        k = ordre[q]
        if s[k]: continue
        r = recv[k]
        if r == k: continue
        q2 = A[k] - seuil
        c = kk[k] * max(q2, np.float32(0.06) * A[k]) ** m * dt / (dist[k] * dx)
        b = f[k] + u[k] * dt
        hr = f[r]
        if b > hr: f[k] = (b + c * hr) / (1 + c)
        else: f[k] = b


@njit(cache=True, parallel=True)
def diffuser(h, D, mer, n):
    """Lissage des versants (reptation du sol)."""
    N, M = h.shape
    a = h.copy(); b = h.copy()
    for _ in range(n):
        for i in prange(1, N - 1):
            for j in range(1, M - 1):
                if mer[i, j]: b[i, j] = a[i, j]; continue
                l = (a[i - 1, j] + a[i + 1, j] + a[i, j - 1] + a[i, j + 1]) * np.float32(0.2) + (a[i - 1, j - 1] + a[i - 1, j + 1] + a[i + 1, j - 1] + a[i + 1, j + 1]) * np.float32(0.05) - a[i, j]
                b[i, j] = a[i, j] + D[i, j] * l
        a, b = b, a
    return a


@njit(cache=True, parallel=True)
def eboulis(h, pente, dx, n, force=0.25):
    """Pentes plus raides que « pente » : la matière descend vers le voisin (éboulis). h modifié."""
    N, M = h.shape
    for _ in range(n):
        d = np.zeros_like(h)
        for i in prange(1, N - 1):
            for j in range(1, M - 1):
                s = np.float32(0.0)
                for q in range(8):
                    a, b = i + DI[q], j + DJ[q]
                    lim = pente[i, j] * DD[q] * dx
                    e = h[i, j] - h[a, b]
                    if e > lim: s -= (e - lim)
                    elif -e > lim: s += (-e - lim)
                d[i, j] = s * force * np.float32(0.25)
        for i in prange(1, N - 1):
            for j in range(1, M - 1): h[i, j] += d[i, j]
    return h


@njit(cache=True)
def gouttes(h, dur, nb, graine, vie=48, rayon=2, inertie=0.08, capacite=3.2, depot=0.28, erode=0.28, evap=0.02, mini=0.01, mer=0.0):
    """Gouttes de pluie (Beyer 2015) : ravines fines, cônes de dépôt. dur : 0 (roche) à 1 (terre meuble)."""
    N, M = h.shape
    np.random.seed(graine)
    # pinceau
    P = []
    s = 0.0
    for a in range(-rayon, rayon + 1):
        for b in range(-rayon, rayon + 1):
            w = max(0.0, rayon + 0.5 - math.sqrt(a * a + b * b))
            if w > 0: P.append((a, b, w)); s += w
    for _ in range(nb):
        x = np.random.random() * (M - 8) + 4; y = np.random.random() * (N - 8) + 4
        if h[int(y), int(x)] <= mer: continue
        dx = dy = 0.0; v = 1.0; eau = 1.0; sed = 0.0
        for _k in range(vie):
            j, i = int(x), int(y)
            u, w = x - j, y - i
            a, b, c, d = h[i, j], h[i, j + 1], h[i + 1, j], h[i + 1, j + 1]
            gx = (b - a) * (1 - w) + (d - c) * w; gy = (c - a) * (1 - u) + (d - b) * u
            ho = a * (1 - u) * (1 - w) + b * u * (1 - w) + c * (1 - u) * w + d * u * w
            dx = dx * inertie - gx * (1 - inertie); dy = dy * inertie - gy * (1 - inertie)
            l = math.sqrt(dx * dx + dy * dy)
            if l < 1e-6: break
            dx /= l; dy /= l
            x += dx; y += dy
            if x < 4 or y < 4 or x >= M - 5 or y >= N - 5: break
            j2, i2 = int(x), int(y); u2, w2 = x - j2, y - i2
            hn = h[i2, j2] * (1 - u2) * (1 - w2) + h[i2, j2 + 1] * u2 * (1 - w2) + h[i2 + 1, j2] * (1 - u2) * w2 + h[i2 + 1, j2 + 1] * u2 * w2
            dh = hn - ho
            cap = max(-dh, mini) * v * eau * capacite
            if sed > cap or dh > 0:
                q = min(dh, sed) if dh > 0 else (sed - cap) * depot
                sed -= q
                h[i, j] += q * (1 - u) * (1 - w); h[i, j + 1] += q * u * (1 - w); h[i + 1, j] += q * (1 - u) * w; h[i + 1, j + 1] += q * u * w
            else:
                q = min((cap - sed) * erode * dur[i, j], -dh)
                for pa, pb, pw in P: h[i + pa, j + pb] -= q * pw / s
                sed += q
            v = math.sqrt(max(0.0, v * v - dh * 2.0)); v = min(v, 6.0)
            eau *= 1 - evap
            if hn <= mer: break
    return h
