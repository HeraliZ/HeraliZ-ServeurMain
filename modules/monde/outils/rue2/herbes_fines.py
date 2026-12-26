#!/usr/bin/env python3
"""Herbes, hautes herbes, fougères et buissons secs de près : 128 points par bloc au lieu de 16 ou 32, mêmes couleurs, même couverture et mêmes modèles qu'avant (aucune
face de plus). Brins courbes à nervure, pied à l'ombre, pointes au jour ; les brins des hautes herbes se suivent d'une moitié à l'autre. Notre dessin, rangé dans
notre paquet heraliz_terrain, qui passe devant les paquets d'autres auteurs (pas touchés). Chaque point est plein ou vide.

    python modules/monde/outils/rue2/herbes_fines.py"""
import math
from pathlib import Path

import numpy as np
from PIL import Image

SORTIE = Path(__file__).resolve().parents[2] / "src/client/resources/resourcepacks/heraliz_terrain/assets/minecraft/textures/block"
N, K, F = 32, 16, 4                                                       # unités par bloc, dessin en grand par unité, réduction (128 points en sortie)
HERBE = np.array((150, 187, 97.0))                                        # teinte du jeu en plaine : on divise par elle
FRAICHE, DOREE = ((56, 80, 37), (92, 126, 53), (131, 160, 82)), ((86, 82, 44), (140, 126, 68), (184, 165, 106))
GRAINES, PROFONDE = ((58, 80, 40), (99, 126, 55), (138, 152, 82)), ((44, 70, 36), (73, 110, 49), (108, 144, 70))


class Dessin:
    def __init__(self, blocs=1): self.h = blocs * N; self.img = np.zeros((self.h * K, N * K, 3)); self.a = np.zeros((self.h * K, N * K)); self.y, self.x = np.mgrid[0:self.h * K, 0:N * K] / K + 0.5 / K; self.y = self.h - self.y      # y vers le haut

    def pose(self, m, c): self.img[m] = c[m] if isinstance(c, np.ndarray) and c.ndim == 3 else c; self.a[m] = 1.0

    def brin(self, bx, l, pente, courbe, w0, tons, ton=1.0, jaune=0.0, pli=None):
        """Brin courbe : axe x(t), t du pied (0) à la pointe (1) ; nervure sombre, un côté au jour, l'autre à l'ombre. pli : pointe retombée."""
        t = np.clip(self.y / l, 0, 1.0001); cx = bx + l * (pente * t + courbe * t * t * 0.5)
        if pli: cx = cx + pli * l * np.clip(t - 0.72, 0, 1) ** 2 * 3
        inc = np.sqrt(1 + (pente + courbe * t) ** 2); w = (w0 * np.minimum(1, 0.55 + t * 2.2) * np.maximum(1 - t, 0) ** 0.55 * 0.5 + 0.10) * inc; u = (self.x - cx) / w; m = (np.abs(u) < 1) & (self.y <= l)
        if not m.any(): return cx
        p, q, r = (np.array(c, float) for c in tons); s = t[..., None]; c = np.where(s < 0.5, p + (q - p) * s * 2, q + (r - q) * (s * 2 - 1)) * ton
        c = c * np.where(u < -0.12, 1.13, np.where(u > 0.12, 0.88, 0.70))[..., None] * (1 - 0.10 * (np.abs(u) > 0.82))[..., None] * (1 + jaune * np.array((0.50, 0.12, -0.45))); self.pose(m, c); return cx

    def epi(self, bx, l, pente, courbe, coul, n=11, d=1.0):
        """Épi léger au bout d'une tige."""
        for q in range(n):
            t = 1 - q * 0.030; gx, gy = bx + l * (pente * t + courbe * t * t * 0.5) + (0.42 if q % 2 else -0.42) * min(1, q / 3) * d, l * t; an = (0.5 if q % 2 else -0.5) - pente; X, Y = self.x - gx, self.y - gy; a, b = X * math.cos(an) - Y * math.sin(an), X * math.sin(an) + Y * math.cos(an); m = (a / 0.30) ** 2 + (b / 0.62) ** 2 < 1; c = np.array(coul, float) * (1.12 - 0.03 * q) * np.where(a < 0, 1.08, 0.86)[..., None]; self.pose(m, c)

    def sortir(self, teinte, seuil=0.46):
        h = self.h * K // F; w = N * K // F; r = lambda v: v.reshape(h, F, w, F, -1).sum((1, 3)); al = r(self.a)[..., 0] / F / F; c = r(self.img * self.a[..., None]) / np.maximum(r(self.a), 1e-6); v = al >= seuil
        if teinte: c = c / HERBE * 255
        c = np.where(v[..., None], c, c[v].mean(0)); return np.dstack([np.clip(c + 0.5, 0, 255).astype(np.uint8), np.where(v, 255, 0).astype(np.uint8)])


def dedans(bx, l, pente, courbe):
    """Redresse un brin qui sortirait de l'image : pas de pointe coupée net."""
    x = bx + l * (pente + courbe * 0.5); m = max(1.0, (x - bx) / (31.2 - bx)) if x > bx else max(1.0, (bx - x) / (bx - 0.8)); return pente / m, courbe / m


def semer(d, g, nb, tons, haut, base=(6.0, 26.0), large=(0.75, 1.35), ouverture=0.62, epis=0.0, secs=0.0):
    r = np.random.default_rng(g)
    for k in range(nb):
        rang = k / max(nb - 1, 1); bx = r.uniform(*base); pente = ((bx - 16) / 10 * 0.62 + r.normal(0, 0.30)) * ouverture; l = r.uniform(*haut) * (1 - 0.18 * abs(pente)); l *= 1 - 0.25 * (rang > 0.75); courbe = r.normal(0, 0.22) + 0.55 * pente; pente, courbe = dedans(bx, l, pente, courbe); ton = 0.72 + 0.34 * rang + r.normal(0, 0.05); c = DOREE if r.random() < secs else tons
        if r.random() < epis: d.brin(bx, l, pente, courbe, 0.42, c, ton, 0.1); d.epi(bx, l, pente, courbe, np.array(c[2]) * 1.12, 12)
        else: d.brin(bx, l, pente, courbe, r.uniform(*large), c, ton, max(0.0, r.normal(0, 0.16)), r.choice([None, None, 0.5, -0.5]) if abs(pente) < 0.3 else None)


def touffe(tons, g, epis=0.0, secs=0.0, nb=74): d = Dessin(); semer(d, g, nb, tons, (13, 31), epis=epis, secs=secs); return d


def haute(genre, g=41):
    """Haute herbe, deux blocs d'un seul dessin : les mêmes tiges pour toutes les sortes (le bas est commun), seul le haut change."""
    d = Dessin(2); r = np.random.default_rng(g); L = []
    for k in range(54):
        rang = k / 53; bx = r.uniform(3.5, 28.5); pente = ((bx - 16) / 13 * 0.13 + r.normal(0, 0.09)); l = r.uniform(38, 62) if k % 5 < 3 else r.uniform(18, 31); L.append((bx, l, *dedans(bx, l, pente, r.normal(0, 0.10) + 0.5 * pente), r.uniform(0.9, 1.5), 0.70 + 0.34 * rang + r.normal(0, 0.05), max(0, r.normal(0, 0.15)), k % 9 == 4))
    tons = {"fraiche": FRAICHE, "graines": (*GRAINES[:2], (150, 158, 92)), "profonde": PROFONDE, "doree": DOREE}[genre]
    for bx, l, p, c, w, ton, ja, e in L:
        ep = e and l > 34 and genre in ("graines", "doree")
        if ep: d.brin(bx, l, p, c, w * 0.55, tons, ton, ja); d.epi(bx, l, p, c, (206, 186, 122) if genre == "doree" else (176, 178, 110), 16, 1.2)
        else: d.brin(bx, l, p, c, w, tons, ton, ja, 0.35 if ja > 0.1 else None)
    if genre != "fraiche": b = haute("fraiche", g); k = np.clip((d.y - 31) / 15, 0, 1)[..., None]; k = k * k * (3 - 2 * k); d.img = np.where((b.a > 0)[..., None], b.img * (1 - k) + d.img * k, d.img)      # la moitié du bas est commune : la couleur change au-dessus de la coupure
    return d


def fleurs(g=5):
    """Fleurs des champs sur leur tige, jamais teintées : marguerites, bleuet, coquelicot, bouton d'or."""
    d = Dessin(); y = d.y
    for (fx, fy), (genre, r) in zip([(7.0, 22.5), (22.5, 26.0), (14.6, 19.0), (26.5, 16.5), (11.5, 13.0)], (("marg", 2.5), ("marg", 2.8), ("bleuet", 2.1), ("pavot", 2.4), ("or", 1.7))):
        bx = 16 + (fx - 16) * 0.4; t = np.clip(y / fy, 0, 1); cx = bx + (fx - bx) * t ** 1.4; u = (d.x - cx) / 0.36; m = (np.abs(u) < 1) & (y < fy); d.pose(m, np.array((92, 124, 56.0)) * np.where(u < 0, 1.12, 0.85)[..., None])
        for h, s in ((0.30, 1), (0.52, -1)): X, Y = (d.x - np.interp(h * fy, [0, fy], [bx, fx])) * s, y - h * fy; q = np.hypot((X - 1.5) / 1.6, (Y - 0.9 - X * 0.5) / 0.42) < 1; d.pose(q, np.array((104, 138, 62.0)) * np.where(Y > 0.9 + X * 0.5, 1.1, 0.85)[..., None])
        X, Y = d.x - fx, (y - fy) * 1.18; a, e = np.arctan2(Y, X), np.hypot(X, Y)
        if genre == "marg": n = 13; p = np.abs(((a / math.tau * n) % 1) - 0.5); m = (e < r * (1 - 0.10 * (p > 0.3))) & (p < 0.41) & (e > 0.3); d.pose(m, np.array((247, 245, 236.0)) * (0.80 + 0.22 * np.clip(e / r, 0, 1) - 0.10 * (p > 0.25))[..., None]); m = e < 0.85; d.pose(m, np.array((233, 178, 48.0)) * (0.80 + 0.30 * (Y > -0.1))[..., None])
        elif genre == "bleuet": n = 8; p = np.abs(((a / math.tau * n) % 1) - 0.5); m = e < r * (0.62 + 0.38 * np.cos(p * math.pi) ** 2 * (1 - 0.25 * (p < 0.08))); d.pose(m, np.array((74, 98, 205.0)) * (0.62 + 0.55 * np.clip(e / r, 0, 1))[..., None]); d.pose(e < 0.7, np.array((92, 58, 150.0)))
        elif genre == "pavot": p = np.cos(2 * a + 0.5); m = e < r * (0.90 + 0.10 * p); d.pose(m, np.array((217, 52, 36.0)) * (0.66 + 0.45 * np.clip(e / r, 0, 1) + 0.10 * p)[..., None]); m = (e < 0.75) | ((e < 1.1) & (np.abs(((a / math.tau * 12) % 1) - 0.5) < 0.14)); d.pose(m, np.array((38, 28, 30.0)))
        else: p = np.abs(((a / math.tau * 5) % 1) - 0.5); m = e < r * (1.0 - 0.28 * (p > 0.42)); d.pose(m, np.array((244, 200, 44.0)) * (0.78 + 0.28 * np.clip(e / r, 0, 1) - 0.12 * (p > 0.4))[..., None]); d.pose(e < 0.5, np.array((206, 142, 30.0)))
    return d


def fronde(d, bx, l, an, courbe, larg, tons, ton):
    """Fronde de fougère : tige courbe, folioles par paires de plus en plus courtes, dentées."""
    pts = [(bx, 0.0)]; a = an
    n_ = int(l * 1.9)
    for i in range(n_): pts.append((pts[-1][0] + math.sin(a) * l / n_, pts[-1][1] + math.cos(a) * l / n_)); a += courbe / n_
    p, q, r = (np.array(c, float) for c in tons)
    for i in range(n_ // 8, n_):
        t = i / n_; x0, y0 = pts[i]; dx, dy = pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]; n = math.hypot(dx, dy); dx, dy = dx / n, dy / n; L = larg * math.sin(math.pi * min(1, 0.16 + t * 0.92)) ** 0.8 * (1.05 - 0.5 * t)
        if i % 2: continue
        for s in (-1, 1):
            vx, vy = dy * s * 0.86 + dx * 0.5, -dx * s * 0.86 + dy * 0.5; X, Y = d.x - x0, d.y - y0; u, v = X * vx + Y * vy, X * -vy + Y * vx; w = 0.62 * np.clip(1 - u / max(L, 0.1), 0, 1) ** 0.6 * (0.86 + 0.14 * np.sign(np.sin(u * 7))); m = (u > 0) & (u < L) & (np.abs(v) < w); c = (p + (q - p) * min(1, t * 1.6) + (r - q) * max(0, t - 0.55) * 1.6) * ton; d.pose(m, c * np.where(np.abs(v) < 0.10, 0.74, np.where(v * s > 0, 1.12, 0.90))[..., None])
    for i in range(n_): x0, y0 = pts[i]; e = 0.26 * (1 - i / n_ * 0.75); d.pose((np.hypot(d.x - x0, d.y - y0) < e + 0.08), (p * 0.9 + np.array((40, 30, 5))) * ton)


F_T = ((40, 60, 26), (66, 96, 40), (100, 134, 62))


def fougere(g=7, haut=24, n=11, larg=4.4, blocs=1, base=16.0, ecart=0.95):
    d = Dessin(blocs); r = np.random.default_rng(g)
    for k in range(n): s = -1 if k % 2 else 1; q = k / (n - 1); an = s * ecart * (1 - 0.89 * q) * r.uniform(0.85, 1.1); fronde(d, base + s * r.uniform(0, 1.6), haut * r.uniform(0.82, 1.0) * (0.86 if abs(an) > 0.7 else 1), an, s * r.uniform(0.35, 0.8) * min(1, ecart / 0.8), larg * r.uniform(0.85, 1.1), F_T, 0.72 + 0.36 * q)
    return d


def buisson(g=9):
    """Buisson sec : branches tordues qui se divisent, brindilles, quelques feuilles mortes."""
    d = Dessin(); r = np.random.default_rng(g)
    def branche(x, y, a, l, w, n):
        p = [(x, y)]
        for i in range(10): a += r.normal(0, 0.11); x, y = x + math.sin(a) * l / 10, y + math.cos(a) * l / 10; p.append((x, y))
        for i in range(10):
            (x0, y0), (x1, y1) = p[i], p[i + 1]; e = w * (1 - 0.045 * i); vx, vy = x1 - x0, y1 - y0; t = np.clip(((d.x - x0) * vx + (d.y - y0) * vy) / (vx * vx + vy * vy), 0, 1); q = np.hypot(d.x - x0 - t * vx, d.y - y0 - t * vy); m = q < e; s = ((d.x - x0) * vy - (d.y - y0) * vx); d.pose(m, np.array((112, 82, 48.0)) * (np.where(s < 0, 1.22, 0.78) * (0.9 + 0.2 * math.sin(i * 2.3 + w * 9)))[..., None])
        if n:
            for i, s in ((4, -1), (6, 1), (8, -1), (10, 1), (10, -1)): branche(*p[i], a + s * r.uniform(0.35, 0.85), l * r.uniform(0.48, 0.72), max(0.17, w * 0.62), n - 1)
        elif r.random() < 0.35: X, Y = d.x - x, d.y - y; b = a + 0.6; u, v = X * math.sin(b) + Y * math.cos(b), X * math.cos(b) - Y * math.sin(b); d.pose((np.hypot((u - 0.8) / 0.95, v / 0.42) < 1), np.array((150, 112, 58.0)) * np.where(v < 0, 1.12, 0.84)[..., None])
    for a in (-0.55, 0.05, 0.52): branche(16 + a * 2, 0, a, 14.5, 0.62, 2)
    return d


def main():
    b = N * K // F; H = {g: haute(g).sortir(True) for g in ("fraiche", "graines", "profonde", "doree")}
    def coupe(im): return im[:b], im[b:]
    I = {"grass": touffe(FRAICHE, 3).sortir(True), "grass2": touffe(DOREE, 8, 0.30).sortir(False), "grass3": touffe(GRAINES, 12, 0.20).sortir(True), "grass4": touffe(PROFONDE, 21).sortir(True),
         "tall_grass_bottom": coupe(H["fraiche"])[1], "tall_grass_top": coupe(H["fraiche"])[0], "tall_grass_top2": coupe(H["graines"])[0], "tall_grass_top3": coupe(H["profonde"])[0], "tall_grass_top4": coupe(H["doree"])[0], "tall_grass_top3_overlay": fleurs().sortir(False, 0.40)}
    g = fougere(17, 57, 15, 5.6, 2, 16.0, 0.42).sortir(True, 0.42); I.update({"fern": fougere(7).sortir(True, 0.42), "large_fern_top": coupe(g)[0], "large_fern_bottom": coupe(g)[1], "dead_bush": buisson().sortir(False, 0.40)})
    for n, im in I.items(): Image.fromarray(im, "RGBA").save(SORTIE / f"{n}.png", optimize=True); v = im[..., 3] > 0; print("[herbes]", n, im.shape[1], "points, couverture %.2f, teinte moyenne" % v.mean(), im[v][:, :3].mean(0).round().astype(int).tolist())


if __name__ == "__main__":
    main()
