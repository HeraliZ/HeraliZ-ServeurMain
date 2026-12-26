"""Matières tirées de vraies photos (CC0, ambientCG : couleur, relief, creux) et usure logique, pour les engins et les objets regardés de près.
La photo donne le grain, les rayures et le relief ; la teinte vient de nous. Relief cuit avec la lumière du haut, comme le reste de l'atelier.
Dossier des photos : variable MATIERES (un sous-dossier par matière : <nom>/*_Color.jpg, *_NormalGL.jpg, *_AmbientOcclusion.jpg, *_Displacement.jpg)."""
import os
from pathlib import Path

from outils_rue2 import *

MATIERES = Path(os.environ.get("MATIERES", "matieres")); _PH = {}
_L = np.array([-0.45, 0.62, 0.64]); _L /= np.linalg.norm(_L)


def charger_photo(nom):
    if nom not in _PH:
        from PIL import Image
        o = {}
        for k, m in (("c", "Color"), ("n", "NormalGL"), ("o", "AmbientOcclusion"), ("d", "Displacement")):
            f = next(iter(sorted((MATIERES / nom).glob(f"*{m}.jpg"))), None)
            if f is None and m == "Color": raise SystemExit(f"matière {nom} absente : donner le dossier MATIERES")
            if f is not None: o[k] = np.asarray(Image.open(f).convert("RGB" if k in "cn" else "L"), np.float32) / 255
        _PH[nom] = [o]
    return _PH[nom]


def _mip(nom, k):
    L = charger_photo(nom)
    while len(L) <= k: L.append({q: (a[: a.shape[0] // 2 * 2, : a.shape[1] // 2 * 2].reshape(a.shape[0] // 2, 2, a.shape[1] // 2, 2, -1).mean((1, 3)).squeeze()) for q, a in L[-1].items()})
    return L[k]


def _lire(a, u, v):
    """Lecture lissée, image répétée ; u, v : 0 à 1."""
    h, w = a.shape[:2]; x, y = u * w - 0.5, v * h - 0.5; i, j = np.floor(x).astype(int), np.floor(y).astype(int); fx, fy = (x - i), (y - j)
    if a.ndim == 3: fx, fy = fx[..., None], fy[..., None]
    i0, i1, j0, j1 = i % w, (i + 1) % w, j % h, (j + 1) % h; return (a[j0, i0] * (1 - fx) + a[j0, i1] * fx) * (1 - fy) + (a[j1, i0] * (1 - fx) + a[j1, i1] * fx) * fy


def echantillon(T, nom, taille=24.0, sens="s", dec=(0.0, 0.0)):
    """Couleur, relief et creux de la photo sur la toile ; taille : points couverts par l'image entière ; sens « t » : image couchée."""
    f = T.f; u, v = T.P @ f.eu, T.P @ f.ev; u, v = (u, v) if sens == "s" else (v, u); u, v = u / taille + dec[0], v / taille + dec[1]
    pas = charger_photo(nom)[0]["c"].shape[1] / taille / T.sx; m = _mip(nom, max(0, int(np.floor(np.log2(max(pas, 1)) + 0.35)))); c = _lire(m["c"], u, v); o = _lire(m["o"], u, v) if "o" in m else np.ones(u.shape); d = _lire(m["d"], u, v) if "d" in m else np.full(u.shape, 0.5)
    if "n" in m: n = _lire(m["n"], u, v) * 2 - 1; n = n if sens == "s" else np.stack([-n[..., 1], -n[..., 0], n[..., 2]], -1)
    else: n = np.stack([0 * u, 0 * u, 1 + 0 * u], -1)
    return c, n, o, d


def matiere(T, nom, teinte=None, taille=24.0, contraste=1.0, vrai=0.25, relief=0.9, creux=0.6, sens="s", dec=(0.0, 0.0), clair=1.0, plancher=0.05):
    """Peint la matière : teinte (None : couleur de la photo) ; vrai : part des écarts de couleur de la photo ; relief et creux cuits."""
    c, n, o, d = echantillon(T, nom, taille, sens, dec); moy = charger_photo(nom)[0]["c"].mean((0, 1)); g = c.mean(-1) / moy.mean(); det = g[..., None] * (1 - vrai) + (c / moy) * vrai
    base = moy if teinte is None else hexa(teinte); T.c = np.clip(base * clair * np.clip(det, plancher, 3) ** contraste, 0, 1.2); lum = 1 + relief * (n @ _L - _L[2]); T.c *= (np.clip(lum, 0.35, 1.8) * (1 - creux * (1 - o)))[..., None]; return d


# ------------------------------------------------------------------------------------------------ usure logique
def bords(T, sauf=""):
    """Distance au bord le plus proche de la face."""
    e = np.full(T.s.shape, 99.0)
    for k, d in (("h", T.t), ("b", T.h_ - T.t), ("g", T.s), ("d", T.w - T.s)):
        if k not in sauf: e = np.minimum(e, d)
    return e


def _taches(T, taille=20.0, dec=(0.0, 0.0)):
    """Champ doux tiré des vrais éclats d'une tôle peinte (0 : peinture saine, 1 : cœur d'un éclat)."""
    k = ("eclats", 0)
    if k not in _PH:
        c = charger_photo("PaintedMetal014")[0]["c"]; m = ((c[..., 0] - c[..., 2]) > 0.10).astype(np.float32); q = m.copy()
        for r in (6, 14, 30): q = np.maximum(q, 0) * 0.55 + 0.45 * _flou_tore(m, r)
        _PH[k] = q
    f = T.f; return _lire(_PH[k], (T.P @ f.eu) / taille + dec[0], (T.P @ f.ev) / taille + dec[1])


def _flou_tore(a, r):
    for ax in (0, 1):
        c = np.cumsum(np.concatenate([a.take(range(-r - 1, 0), ax), a, a.take(range(0, r), ax)], ax), ax); n = a.shape[ax]; a = (c.take(range(2 * r + 1, 2 * r + 1 + n), ax) - c.take(range(0, n), ax)) / (2 * r + 1)
    return a


def ecailler(T, force=0.5, large=0.55, dec=(0.0, 0.0), nu="Metal022", coul="#6b3f26", d=None, taille=18.0, sauf=""):
    """Peinture partie le long des arêtes (ou autour de la forme d : distance, 0 au bord) : liseré clair d'apprêt, métal ou rouille dessous, petite marche."""
    e = bords(T, sauf) if d is None else np.abs(d); q = _taches(T, taille, dec); s = 1.02 - force * np.exp(-np.maximum(e - 0.05, 0) / large); k = (q - s) * 9; bruit = 0.35 * (bruit3(T.P, 5.0, 3101, 2) - 0.5); k = k + bruit * 3 * (e < large * 2)
    m, l = lisse(0.0, 0.35, k), lisse(-0.45, -0.05, k); av = T.c.copy(); T.c = mel(T.c, np.clip(av * 1.18 + 0.05, 0, 1), 0.65 * (l - m)); c0 = T.c.copy(); matiere(T, nu, coul, 16.0, 1.1, 0.5, 0.9, 0.5); T.c = mel(c0, T.c, m); T.h -= 0.07 * m; return m


def coulures(T, pts, coul="#7a4a28", force=0.55, larg=0.30, long=4.0, g=1):
    """Traînées qui descendent sous un boulon, une charnière, un bouchon."""
    a = np.random.default_rng(g)
    for x, y in pts:
        l = long * a.uniform(0.6, 1.3); w = larg * a.uniform(0.7, 1.3); k = np.exp(-((T.s - x - 0.10 * np.sin(T.t * 1.3 + x)) / w) ** 2) * lisse(y - 0.05, y + 0.25, T.t) * lisse(y + l, y + l * 0.2, T.t) * (0.55 + 0.7 * bruit3(P3(T.s * 3, T.t * 0.4, x), 1, g + 3, 2)); T.c = mel(T.c, hexa(coul), np.clip(force * k, 0, 0.85))


def boue(T, haut=4.0, force=0.7, coul="#6b5638", g=1):
    """Éclaboussures de boue sèche, denses en bas, en gouttes plus haut ; y vient du bas de la face."""
    y = T.h_ - T.t; q = 0.6 * bruit3(T.P, 0.6, 3111 + g, 4) + 0.4 * bruit3(T.P, 3.2, 3112 + g, 3); k = lisse(0.0, 0.10, q - 0.30 - 0.42 * np.clip(y / haut, 0, 2)); c = T.c.copy(); matiere(T, "Concrete044D", coul, 14.0, 1.4, 0.3, 1.0, 0.6); T.c = mel(c, T.c, force * k); T.h += 0.05 * k; T.b *= 1 - 0.8 * k * force


def poussiere_haut(T, force=0.35, coul="#a39878", g=1):
    q = bruit3(T.P, 0.35, 3121 + g, 4); T.c = mel(T.c, hexa(coul), force * lisse(0.30, 0.75, q)); T.b *= 1 - 0.6 * force


def rayures(T, n=8, g=1, force=0.35, long=5.0, clair="#d8d4c8"):
    a = np.random.default_rng(g)
    for _ in range(n): x, y, t, l = a.uniform(0, T.w), a.uniform(0, T.h_), a.normal(0, 0.5), long * a.uniform(0.3, 1.0); T.mettre(T.trait(x, y, x + l * math.cos(t), y + l * math.sin(t)) - 0.035, clair if a.random() < 0.6 else "#1a1a1a", force * a.uniform(0.4, 1.0))


def laque_photo(T, teinte, g=1, ecaille=0.45, bas=0.0, voile_=0.10, large=0.5, sauf="", brille=0.22, nu="Metal022", poussiere_=0.0, vieux=1.0):
    """Tôle laquée : grain d'une vraie tôle, haut plus clair, bas plus sale, arêtes écaillées, rares rayures."""
    matiere(T, "CorrugatedSteel005", teinte, 34.0, 1.35 * vieux, 0.10, 0.0, 0.0, dec=(g * 0.37, g * 0.21), plancher=0.86); T.c *= (0.93 + 0.14 * bruit3(T.P, 0.11, g, 3))[..., None]
    q = bruit3(T.P, 0.16, g + 1, 3); T.h += 0.9 * q + 0.012 * bruit3(T.P, 7.0, g + 2, 2)                                                    # tôle un peu gondolée, peau d'orange
    if abs(T.n[1]) < 0.6: T.c *= (1.08 - 0.20 * T.t / T.h_)[..., None]
    elif poussiere_: poussiere_haut(T, poussiere_, g=g)
    T.b += brille
    if ecaille: ecailler(T, ecaille, large, (g * 0.13, g * 0.41), nu, sauf=sauf)
    if bas: boue(T, bas, 0.75, g=g)


def boulon(T, x, y, r=0.32, coul="#9a9ea0", six=True):
    """Tête de boulon à six pans, rondelle, ombre portée."""
    T.c *= (1 - 0.45 * lisse(r * 2.2, r * 1.0, np.hypot(T.s - x - r * 0.35, T.t - y - r * 0.55)))[..., None]; T.mettre(T.disque(x, y, r * 1.35), "#6d7072", 0.95, haut=0.05, rond=0.05)
    if six: a = np.arctan2(T.t - y, T.s - x); d = np.hypot(T.s - x, T.t - y) * np.cos(((a + math.pi / 6) % (math.pi / 3)) - math.pi / 6) - r * 0.88
    else: d = T.disque(x, y, r)
    T.mettre(d, coul, 1, haut=r * 0.55, rond=r * 0.3, brillant=0.35)


def pochoir(T, txt, x, y, h, coul="#e6e2d2", force=0.92, g=1, use=0.35, dec=0.0):
    """Texte au pochoir : ponts dans les lettres, bords mangés."""
    if not (-h < y - dec < T.h_ + h): return
    av = T.c.copy(); T.texte(txt, x, y - dec, h, coul, force=force); q = bruit3(T.P, 2.2, 3131 + g, 3); k = lisse(0.62 - use * 0.3, 0.70 - use * 0.3, q); T.c = mel(T.c, av, 0.85 * k)


def etiquette(T, x0, y0, x1, y1, fond="#e4dfcf", titre=None, coul="#a5281f", g=1, nb=0.45):
    """Autocollant de consignes : bandeau de couleur, titre, lignes de texte, coin décollé."""
    d = T.rect(x0, y0, x1, y1, 0.12); T.c *= (1 - 0.25 * lisse(0.25, -0.05, d + 0.1) * (d > 0))[..., None]; T.mettre(d, fond, 1, haut=0.02, rond=0.05); h = (y1 - y0)
    if titre: T.mettre(np.maximum(d + 0.02, T.t - y0 - h * 0.34), coul, 1); T.texte(titre, (x0 + x1) / 2, y0 + h * 0.18, h * 0.17, "#f0ece0", force=1)
    lignes(T, x0 + 0.25, y0 + h * (0.42 if titre else 0.12), x1 - 0.25, y1 - 0.15, nb, "#33373c", 0.85, g, nb * 0.38, 0.08); T.c = mel(T.c, hexa("#8a7a55"), 0.35 * lisse(0.45, 0.8, bruit3(T.P, 0.9, 3141 + g, 3)) * (d < 0))


def zebra(T, d, pas=2.2, a="#d3a21d", b="#1b1b1a", force=0.96):
    """Bande de sécurité jaune et noire dans la forme d."""
    k = (((T.s + T.t) / pas) % 1) < 0.5; T.mettre(d, a, force); T.mettre(np.where(k, d, 9), b, force)


def gomme(T, coul="#232427", g=1, poudre=0.35):
    """Caoutchouc : grain fin, creux poussiéreux, bords polis."""
    T.fond(coul); T.c *= (0.80 + 0.40 * bruit3(T.P, 1.1, g, 4))[..., None]; T.grain(0.16, 7, g + 1, 2); T.c = mel(T.c, hexa("#7a6b50"), poudre * lisse(0.45, 0.85, bruit3(T.P, 0.5, g + 2, 4))); T.b += 0.10


def inox_photo(T, teinte="#a9aeb1", g=1, sens="s"):
    acier(T, teinte, g, sens, 0.40); c = T.c.copy(); matiere(T, "MetalPlates013", teinte, 26.0, 0.8, 0.0, 0.5, 0.3, dec=(g * 0.3, g * 0.7)); T.c = mel(c, T.c, 0.45); T.usure("#d8dadb", 0.5, 0.10, g + 3, 2.5)


def tuyau(o, pts, r, p, N=6, D=6, cle=None):
    """Tuyau souple : segments qui se recouvrent un peu, pas de jour aux coudes."""
    P = [np.asarray(q, float) for q in pts]
    for i, (a, b) in enumerate(zip(P[:-1], P[1:])): u = (b - a) / np.linalg.norm(b - a); tube(o, a - u * r * (0.45 if i else 0), b + u * r * (0.45 if i < len(P) - 2 else 0), r, p, N, D, cle=cle)


def vinyle(T, coul="#3a2f28", g=1, cotes=None):
    """Simili-cuir : grain, plis, coutures ; cotes : pas des boudins."""
    T.fond(coul); q = bruit3(T.P, 0.45, g, 4); T.h += 0.30 * q; T.c *= (0.80 + 0.36 * q)[..., None]; T.grain(0.10, 5.5, g + 1, 3); T.b += 0.20; T.usure("#a08a6c", 0.45, 0.22, g + 2, 1.2)
    if cotes: k = np.abs((T.s / cotes) % 1 - 0.5); T.h += 0.5 * np.sqrt(np.clip(1 - (k * 2) ** 2, 0, 1)); T.mettre((0.5 - k) * cotes - 0.05, "#120e0b", 0.7)


# ------------------------------------------------------------------------------------------------ vraies vitres (matière transparente à part)
def vitre_vraie(o, coins, cle=None, double=False):
    """Vitre transparente : image commune « vitre » (teinte légère, reflet en biais, poussière dans les coins), dessinée après le reste."""
    f = o.plan(coins, lambda T: T.fond("#9fb8bd"), cle or "vitre", 0.01, double=double, ao=0.0); f.verre = True; return ajouree(f)


def image_vitre(n=192):
    """Image commune des vitres : (n, n, 4)."""
    y, x = (np.mgrid[0:n, 0:n] + 0.5) / n; P = np.stack([x * 8, y * 8, 0 * x], -1); q = bruit3(P, 0.9, 3151, 4); f = bruit3(P, 6.0, 3152, 3); e = np.minimum(np.minimum(x, 1 - x), np.minimum(y, 1 - y)); c = np.ones((n, n, 3)) * hexa("#8fa9ad"); a = 0.13 + 0.04 * q
    t = x * 0.62 + y * 0.78
    for m, l, k in ((0.52, 0.060, 0.34), (0.64, 0.016, 0.26), (0.98, 0.030, 0.16)): r = lisse(l + 0.012, l - 0.012, np.abs(t - m)); c = mel(c, hexa("#e8f1f2"), r); a = np.maximum(a, k * r)
    p = np.clip(lisse(0.16, 0.0, e) * 0.55 + lisse(0.75, 1.0, y) * 0.35, 0, 1) * (0.35 + 0.9 * q) + 0.10 * lisse(0.55, 0.8, f) * lisse(0.6, 0.1, e * 3); c = mel(c, hexa("#a2937a"), np.clip(p * 1.3, 0, 1)); a = np.maximum(a, np.clip(0.62 * p, 0, 0.6)); a = np.maximum(a, 0.13)
    return (np.clip(np.dstack([c, a]), 0, 1) * 255 + 0.5).astype(np.uint8)


# ------------------------------------------------------------------------------------------------ les matières de l'atelier, avec le grain de vraies photos (mêmes appels qu'avant)
_bois0, _peinture0, _tole0, _fonte0, _acier0 = bois, peinture, tole, fonte, acier


def grain_photo(T, nom, taille=20.0, force=0.6, relief=0.7, creux=0.35, sens="s", dec=(0.0, 0.0), bas=0.7, haut=1.4):
    """Ajoute à une matière déjà peinte le grain fin d'une vraie photo : pores, brossage, micro-rayures ; les grandes taches de la photo sont retirées."""
    c, n, o, _ = echantillon(T, nom, taille, sens, dec); y = c.mean(-1); y = y / np.maximum(0.03, flou(y, max(2, 0.7 * T.sx))); T.c *= (np.clip(y, bas, haut) ** force * np.clip(1 + relief * (n @ _L - _L[2]), 0.5, 1.5) * (1 - creux * (1 - o)))[..., None]; return y


def bois(T, clair="#9a6f45", fonce="#6a4527", g=3, sens="s", planches=0, contraste=0.7, use=0.3):
    """Bois massif : cernes de l'atelier, pores et fentes d'une vraie planche."""
    _bois0(T, clair, fonce, g, sens, planches, contraste, use); grain_photo(T, "Wood049" if hexa(clair).mean() > 0.44 else "Wood060", 13.0, 0.75, 0.9, 0.45, sens, (g * 0.317, g * 0.171)); T.b += 0.05


def peinture(T, coul, g=1, rouille=0.35, sale=0.12):
    _peinture0(T, coul, g, rouille * 0.6, sale); grain_photo(T, "CorrugatedSteel005", 26.0, 0.5, 0.0, 0.0, "s", (g * 0.37, g * 0.21), 0.85, 1.15); q = bruit3(T.P, 7.0, g + 2, 2); T.h += 0.010 * q; T.b += 0.10
    if rouille: ecailler(T, 0.26 + 0.40 * rouille, 0.18 + 0.35 * rouille, (g * 0.13, g * 0.41))


def tole(T, coul="#7f8589", g=1, use=0.5, nu="#8d9092", sale=0.10, brille=0.10): _tole0(T, coul, g, use, nu, sale, brille + 0.08); grain_photo(T, "CorrugatedSteel005", 26.0, 0.5, 0.0, 0.0, "s", (g * 0.37, g * 0.21), 0.85, 1.15)


def fonte(T, coul="#4b4f51", g=1, rouille=0.25):
    """Fonte ou acier brut : grain d'une vraie plaque."""
    _fonte0(T, coul, g, rouille); grain_photo(T, "MetalPlates013", 18.0, 0.55, 0.8, 0.3, "s", (g * 0.23, g * 0.61), 0.8, 1.3); T.usure("#a9acad", 0.45, 0.10, g + 9, 2.0); T.b += 0.10


def acier(T, coul="#a9adb0", g=1, sens="s", brille=0.35): _acier0(T, coul, g, sens, brille + 0.05); grain_photo(T, "MetalPlates013", 22.0, 0.45, 0.6, 0.2, "s", (g * 0.3, g * 0.7), 0.85, 1.2)
