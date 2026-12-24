"""Matières des meubles : bois plaqué et massif, tôle peinte, inox, plastique, carton, papier, tissu, mousse, verre, faïence... Chaque fonction peint
la toile T d'une face (T.s, T.t : position en points depuis le coin haut gauche ; T.P : position en 3D). Sobre et propre : usure légère, aux arêtes."""
import math

import numpy as np

from atelier_meubles import bruit3, hexa, lisse, mel

P3 = lambda a, b, c: np.stack(np.broadcast_arrays(a, b, c), -1).astype(float)


def voile(T, force=0.10, g=1, freq=0.16):
    """Grandes variations de teinte, à peine visibles."""
    T.c *= (1 - force / 2 + force * bruit3(T.P, freq, g, 3))[..., None]


def poussiere(T, force=0.25, g=5, coul="#8f8878"):
    """Poussière : posée sur le dessus, au bas des côtés sinon."""
    q = bruit3(T.P, 0.5, g, 3)
    k = force * (0.45 + 0.9 * lisse(0.35, 0.75, q)) if abs(T.n[1]) > 0.7 else force * 0.8 * lisse(0.45, 1.0, T.t / T.h_ + 0.5 * (q - 0.5))
    T.c = mel(T.c, hexa(coul), np.clip(k, 0, 0.85))


def rainure(T, d, larg=0.16, force=0.75, creux=0.10):
    """Joint : trait sombre et creux le long de la distance d = 0."""
    T.mettre(np.abs(d) - larg / 2, "#0c0d0e", force, haut=-creux, rond=0.04)


def contour(T, m=0.0, larg=0.16, force=0.6, r=0.0):
    rainure(T, T.rect(m, m, T.w - m, T.h_ - m, r), larg, force)


def tole(T, coul="#7f8589", g=1, use=0.5, nu="#8d9092", sale=0.10, brille=0.10):
    """Tôle peinte au four : grain très fin, arêtes qui s'écaillent."""
    T.fond(coul); voile(T, 0.12, g); T.grain(0.022, 6, g + 1, 2)
    if sale: T.crasse(sale, g + 2, 0.35, 0.7, (0.27, 0.24, 0.19))
    if use: T.usure(nu, 0.75, 0.16 * use, g + 3, 1.3)
    T.b += brille


def acier(T, coul="#a9adb0", g=1, sens="s", brille=0.35):
    """Inox ou chrome brossé."""
    T.fond(coul); a, b = (T.s, T.t) if sens == "s" else (T.t, T.s)
    T.c *= (0.90 + 0.20 * bruit3(P3(a * 0.12, b * 5, g * 1.3), 1, g, 2))[..., None]; voile(T, 0.10, g + 1); T.b += brille


def plastique(T, coul="#24262a", g=1, brille=0.22, use=0.0):
    T.fond(coul); voile(T, 0.08, g); T.grain(0.03, 9, g + 1, 2); T.b += brille
    if use: T.usure("#%02x%02x%02x" % tuple(int(255 * min(1, v * 1.5 + 0.05)) for v in hexa(coul)), 0.5, 0.12 * use, g + 2, 2)


def stratifie(T, clair="#b48f63", fonce="#8f6a43", g=3, sens="s", contraste=0.55):
    """Panneau plaqué imitation bois : veines longues et fines."""
    a, b = (T.s, T.t) if sens == "s" else (T.t, T.s)
    q = bruit3(P3(a * 0.030 + g * 3.7, b * 0.42, g * 1.9), 1, g, 3); w = 0.5 + 0.5 * np.sin(2 * math.pi * (q * 4.2 + b * 0.09))
    f = bruit3(P3(a * 0.16, b * 5.0, g * 0.7), 1, g + 4, 2)
    T.c = mel(hexa(clair), hexa(fonce), np.clip(contraste * (0.15 + 0.85 * w ** 1.6) + 0.35 * (f - 0.5), 0, 1)); voile(T, 0.08, g + 6); T.b += 0.10


def bois(T, clair="#9a6f45", fonce="#6a4527", g=3, sens="s", planches=0, contraste=0.7, use=0.3):
    """Bois massif : cernes, fibres, nœuds rares ; planches : largeur d'une lame (0 : d'un seul morceau)."""
    a, b = (T.s, T.t) if sens == "s" else (T.t, T.s); k = np.floor(b / planches) if planches else 0 * b
    q = bruit3(P3(a * 0.045 + k * 7.3 + g * 3.1, b * 0.55 + k * 3.3, g + k * 1.7), 1, g, 4); w = 0.5 + 0.5 * np.sin(2 * math.pi * (q * 5.0 + b * 0.12))
    f = bruit3(P3(a * 0.22, b * 6.0, g + k), 1, g + 5, 2)
    T.c = mel(hexa(clair), hexa(fonce), np.clip(contraste * w ** 1.4 + 0.45 * (f - 0.5), 0, 1)) * (0.93 + 0.14 * ((np.sin(k * 12.9 + g) * 43758.5) % 1))[..., None]
    T.h += 0.03 * f
    if planches:
        d = np.abs((b / planches + 0.5) % 1 - 0.5) * planches; ok = (b > planches * 0.4) & (b < (T.h_ if sens == "s" else T.w) - planches * 0.4); T.mettre(np.where(ok, d, 9) - 0.07, "#22150b", 0.75, haut=-0.08, rond=0.05)
    if use: T.usure("#%02x%02x%02x" % tuple(int(255 * min(1, v * 1.25 + 0.06)) for v in hexa(clair)), 0.55, 0.22 * use, g + 3, 1.2)
    T.b += 0.06


def carton(T, coul="#a98357", g=2, sale=0.12):
    """Carton ondulé brun : fibres, légères ondulations."""
    T.fond(coul); voile(T, 0.12, g, 0.25); T.c *= (0.975 + 0.05 * bruit3(P3(T.s * 0.8, T.t * 7, g), 1, g + 1, 2))[..., None]
    T.h += 0.012 * np.sin(2 * math.pi * T.s / 0.42)
    if sale: T.crasse(sale, g + 2, 0.4, 0.4, (0.30, 0.21, 0.12))


def papier(T, coul="#e6e2d6", g=2, vieux=0.10):
    T.fond(coul); T.c = mel(T.c, hexa("#b9a67d"), vieux * bruit3(T.P, 0.6, g, 3)); T.grain(0.015, 6, g + 1, 2)


def lignes(T, x0, y0, x1, y1, pas=0.62, coul="#5d6066", force=0.75, g=1, ep=0.20, vide=0.12, alinea=6):
    """Lignes de texte imprimées, de longueurs inégales (illisibles à cette taille, comme en vrai)."""
    r = np.random.default_rng(g * 31 + 7); n = int((y1 - y0) / pas)
    for i in range(n):
        if r.random() < vide: continue
        x = x0 + (0.6 if i % alinea == 0 else 0); fin = x1 if i % alinea != alinea - 1 else x0 + (x1 - x0) * r.uniform(0.3, 0.75); y = y0 + (i + 0.5) * pas
        while x < fin - 0.2:
            l = min(r.uniform(0.35, 1.5), fin - x); T.mettre(T.rect(x, y - ep / 2, x + l, y + ep / 2), coul, force); x += l + 0.22


def feuille(T, genre=0, g=1, coul="#e8e5da"):
    """Une page : 0 lettre, 1 tableau, 2 formulaire, 3 plan, 4 courbe."""
    papier(T, coul, g, 0.14); w, h = T.w, T.h_; m = w * 0.11
    if genre == 0:
        T.mettre(T.rect(m, h * 0.06, w * 0.45, h * 0.10), "#3e444c", 0.8); lignes(T, m, h * 0.17, w - m, h * 0.92, h * 0.052, g=g, ep=h * 0.018)
    elif genre == 1:
        T.mettre(T.rect(m, h * 0.06, w - m, h * 0.115), "#46586b", 0.85)
        for i in range(9): T.mettre(T.rect(m, h * (0.16 + 0.085 * i), w - m, h * (0.166 + 0.085 * i)), "#8a8d90", 0.7)
        for i in range(5): T.mettre(np.maximum(np.abs(T.s - m - (w - 2 * m) * i / 4) - 0.03 * w / 5, T.rect(0, h * 0.16, w, h * 0.85)), "#8a8d90", 0.6)
        lignes(T, m * 1.4, h * 0.17, w - m, h * 0.84, h * 0.085, g=g, ep=h * 0.018, vide=0.25)
    elif genre == 2:
        for i in range(6): T.mettre(np.abs(T.rect(m, h * (0.17 + 0.12 * i), w - m, h * (0.25 + 0.12 * i))) - 0.04, "#6b7076", 0.8)
        T.mettre(T.rect(m, h * 0.06, w * 0.62, h * 0.11), "#3a3e44", 0.85); T.mettre(np.abs(T.disque(w * 0.72, h * 0.88, w * 0.11)) - 0.10, "#8c2f2a", 0.55); lignes(T, m * 1.5, h * 0.17, w * 0.7, h * 0.86, h * 0.12, g=g, ep=h * 0.02, vide=0.3)
    elif genre == 3:
        T.fond("#c9d3d8")
        for i in range(7):
            T.mettre(np.abs(T.s - w * i / 6) - 0.02, "#8aa2b0", 0.5); T.mettre(np.abs(T.t - h * i / 6) - 0.02, "#8aa2b0", 0.5)
        for a in ((0.15, 0.2, 0.6, 0.55), (0.6, 0.2, 0.85, 0.75), (0.25, 0.55, 0.6, 0.85)): T.mettre(np.abs(T.rect(w * a[0], h * a[1], w * a[2], h * a[3])) - 0.06, "#33536b", 0.9)
    else:
        T.mettre(T.rect(m, h * 0.06, w * 0.7, h * 0.10), "#3e444c", 0.8); y = h * (0.62 - 0.25 * bruit3(P3(T.s * 0.9, g * 1.7, 0.3), 1, g, 3) * 1.4 - 0.10 * T.s / w); k = (T.s > m * 1.3) & (T.s < w - m)
        T.mettre(np.where(k, np.abs(T.t - y), 9) - 0.07, "#a03a30", 0.9); T.mettre(np.minimum(T.rect(m * 1.2, h * 0.2, m * 1.2 + 0.08, h * 0.72), T.rect(m * 1.2, h * 0.70, w - m, h * 0.72)), "#4a4e54", 0.9); lignes(T, m, h * 0.77, w - m, h * 0.93, h * 0.05, g=g, ep=h * 0.018)


def tissu(T, coul="#3c4653", g=1, trame=0.05, plis=0.10, use=0.15):
    """Tissu d'ameublement : trame fine, mousse dessous, bords un peu râpés."""
    T.fond(coul); q = bruit3(T.P, (0.22, 0.30, 0.22), g, 3); T.h += plis * 1.8 * q; T.c *= (0.88 + 0.24 * q)[..., None]; T.grain(0.06, 3.5, g + 1, 2); T.trame(trame)
    if use: T.usure("#%02x%02x%02x" % tuple(int(255 * min(1, v * 1.35 + 0.05)) for v in hexa(coul)), 0.45, 0.5 * use, g + 2, 0.9)


def ecran_eteint(T, m=0.45, coul="#0e1114"):
    """Écran noir : cadre, reflet en biais."""
    plastique(T, "#1b1d20", 3, 0.2); d = T.rect(m, m, T.w - m, T.h_ - m * 1.5, 0.06); T.mettre(d, coul, haut=-0.05, rond=0.05); q = (T.s * 0.8 + T.t) / T.h_; k = T.m(d)
    r = 0.16 * lisse(0.55, 0.60, q) * lisse(0.98, 0.93, q) + 0.08 * lisse(1.05, 1.08, q) * lisse(1.25, 1.22, q); T.c = mel(T.c, hexa("#8fa3b3"), r * k); T.c = mel(T.c, hexa("#6f7a83"), 0.10 * k * lisse(1.0, 0.0, T.t / T.h_))


def fissure(T, cx, cy, g=1, n=9, long=3.0, coul="#b9c6cf", ronds=3):
    """Éclat de verre : rayons brisés et quelques ronds."""
    r = np.random.default_rng(g); an = np.sort(r.uniform(0, 2 * math.pi, n)); L = []
    for a in an:
        x, y, q, d = cx, cy, a, long * r.uniform(0.45, 1.1); p = [(x, y)]
        for _ in range(4): q += r.uniform(-0.35, 0.35); x += math.cos(q) * d / 4; y += math.sin(q) * d / 4; p.append((x, y))
        L.append(p)
        for u, v in zip(p[:-1], p[1:]): T.mettre(T.trait(*u, *v) - 0.035, coul, 0.75)
    for i in range(1, ronds + 1):
        for p, q in zip(L, L[1:] + L[:1]):
            if r.random() < 0.7: T.mettre(T.trait(*p[min(i, 4)], *q[min(i, 4)]) - 0.03, coul, 0.5)
    T.mettre(T.disque(cx, cy, 0.22), "#dfe7ec", 0.6)


def faience(T, coul="#dfe0dc", g=1, sale=0.12, brille=0.4):
    """Émail blanc : lisse, brillant, un peu jauni."""
    T.fond(coul); voile(T, 0.05, g, 0.25); T.b += brille
    if sale: T.c = mel(T.c, hexa("#9a8a62"), sale * lisse(0.45, 0.85, bruit3(T.P, (0.4, 0.15, 0.4), g + 2, 3)) * (0.35 + 0.65 * T.t / T.h_))


def verre(T, coul="#9fb4bc", a=0.0):
    T.fond(coul); q = (T.s + T.t) / max(T.w, T.h_); T.c = mel(T.c, hexa("#e6eef1"), 0.35 * lisse(0.5, 0.55, q % 0.9) * lisse(0.75, 0.7, q % 0.9))


def uni(coul, grain=0.03):
    def f(T): T.fond(coul); T.grain(grain, 6, 1, 2)
    return f


def avec(fn, *a, **k):
    """Peintre d'une matière, suivi de retouches éventuelles : avec(tole, "#777", apres=lambda T: ...)."""
    ap = k.pop("apres", None)
    def f(T):
        fn(T, *a, **k)
        if ap: ap(T)
    return f


# ------------------------------------------------------------------------------------------------ câbles et découpes
def courbe(pts, n=10, ferme=False):
    """Ligne souple passant par les points (Catmull-Rom)."""
    P = [np.asarray(p, float) for p in pts]; P = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]; out = []
    for i in range(1, len(P) - 2):
        a, b, c, d = P[i - 1:i + 3]
        for k in range(n): t = k / n; out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - 3 * c + d - a) * t ** 3))
    return out + [P[-2]]


def cable(T, pts, ep=0.6, coul="#1d1f22", n=8, decoupe=True):
    """Câble gainé posé sur la toile ; decoupe : ouvre l'opacité là où il passe."""
    L = courbe(pts, n); d = np.full(T.s.shape, 1e9)
    for (x0, y0), (x1, y1) in zip(L[:-1], L[1:]): d = np.minimum(d, T.trait(x0, y0, x1, y1))
    c = hexa(coul); r = np.clip(1 - d / (ep / 2), 0, 1); k = T.m(d - ep / 2, 0.3); T.c = mel(T.c, np.clip(c * (0.62 + 0.62 * np.sqrt(np.clip(1 - (1 - r) ** 2, 0, 1)))[..., None] + 0.10 * (r[..., None] ** 6), 0, 1), k)
    if decoupe: T.a = np.maximum(T.a, k)
    return d


def vide(T):
    T.a[:] = 0; T.c[:] = hexa("#17181a"); return T


def dents(n, amp, g=1, long=1.0):
    """Ligne cassée : décalages réguliers pour un bord déchiré ou brisé."""
    r = np.random.default_rng(g); return [(long * i / n, amp * r.uniform(-1, 1)) for i in range(n + 1)]
