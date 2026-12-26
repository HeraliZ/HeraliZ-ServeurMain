"""Images des portes et trappes de Minecraft posées sur la carte (paquet heraliz_terrain) : 128 points par bloc, mêmes points vides que les images d'avant
(on voit et on tire au travers aux mêmes endroits). Peintes avec les outils de portes.py ; poignée à droite, comme les modèles de Minecraft."""
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from portes import *  # noqa: E402,F401,F403
from portes import Face, bruit3, hexa, lisse, mel, zone, creux, bosse  # noqa: E402

ICI = Path(__file__).resolve().parent
PAQUET = ICI.parents[1] / "src/client/resources/resourcepacks/heraliz_terrain/assets/minecraft/textures/block"
ANCIEN = ICI.parents[3] / "modules/interface/src/main/resources/resourcepacks/textures/assets/minecraft/textures/block"
VIDES = ICI / "portes_minecraft_vides.npz"                                    # points vides d'origine, gardés à part : les images sont remplacées par les nôtres


def vides():
    """Points vides de chaque image d'avant, à 64 points par bloc."""
    if VIDES.exists(): return dict(np.load(VIDES))
    o = {}
    for n in NOMS:
        f = PAQUET / f"{n}.png" if (PAQUET / f"{n}.png").exists() else ANCIEN / f"{n}.png"; a = np.asarray(Image.open(f).convert("RGBA"))[..., 3]; a = a[:a.shape[1]]; k = 64 // a.shape[1]; o[n] = np.repeat(np.repeat(a < 128, k, 0), k, 1)
    np.savez_compressed(VIDES, **o); return o


def main_droite(p):
    """Même porte, poignée à droite."""
    def f(T): T.s = T.w - T.s; p(T)
    f.__name__ = p.__name__; return f


def poignee_peinte(T, x=2.6, y=16.9, l=3.2, coul="#a3a7a9", plaque_="#8f9396", ep=0.36):
    """Levier peint, avec sa plaque et son ombre."""
    rosace(T, x, y, 1.4, 4.2, plaque_); d = lambda T: T.rect(x - 0.4, y - ep, x + l, y + ep, 0.25); ombre_sous(T, d, 0.55, 0.7, 0.3, 0.7); T.mettre(d(T), coul, 1, haut=0.30, rond=0.35, brillant=0.4); T.mettre(T.rect(x - 0.2, y - ep + 0.08, x + l - 0.2, y - ep + 0.26), "#e6e8e8", 0.45)


def charniere(T, ys, coul="#8f9396", h=2.4):
    for y in ys: d = lambda T: T.rect(15.0, y - h / 2, 16.0, y + h / 2, 0.1); ombre_sous(T, d, 0.35, 0.4, -0.3, 0.3); T.mettre(d(T), coul, 1, haut=0.18, rond=0.3); T.mettre(np.maximum(np.abs(T.t - y) - 0.07, T.rect(15.0, y - h / 2, 16, y + h / 2)), "#1b1d1f", 0.6)


def blanche(T):
    """Porte intérieure : bois peint blanc cassé, deux grands panneaux, poignée en acier (maisons, hôpital, hôtel)."""
    peinture_bois(T, "#c9c4b6", 301, 0.035); T.mettre(np.minimum(np.abs(T.s - 2.6), np.abs(T.s - 13.4)) - 0.045, "#6d6658", 0.35)
    for q in ((2.6, 2.6, 13.4, 14.2), (2.6, 19.4, 13.4, 29.2)): creux(T, *q, 0.34, 0.6); bosse(T, q[0] + 1.0, q[1] + 1.0, q[2] - 1.0, q[3] - 1.0, 0.30, 0.7)
    T.usure("#9d8f74", 0.5, 0.16, 302, 1.3); crasse_porte(T, 0.30, 303, "#5d5138"); poignee_peinte(T); charniere(T, (4.6, 27.4), "#a3a7a9")


def chene_noir(T):
    """Porte d'entrée : chêne sombre, quatre carreaux en haut, deux panneaux en bas."""
    cadre_bois(T, "#85583a", "#573621", 311, [(2.4, 19.6, 7.4, 29.4), (8.6, 19.6, 13.6, 29.4)], 2.4, 0.35, 0.16); creux(T, 2.7, 2.7, 13.3, 14.3, 0.22, 0.4, False); crasse_porte(T, 0.32, 312, "#21160d"); poignee_peinte(T, 2.4, 16.9, 3.0, "#5a5954", "#474641"); charniere(T, (4.8, 27.2), "#4c4b47", 3.2)


def vitree(T):
    """Porte vitrée de commerce ou de gare : cadre d'aluminium."""
    acier(T, "#8f9596", 321, "t", 0.30); T.crasse(0.15, 322, 0.5, 0.6); T.mettre(np.abs(T.rect(0.9, 0.9, 15.1, 31.1)) - 0.06, "#23282a", 0.5, haut=-0.08); d = lambda T: T.rect(0.7, 14.0, 3.7, 18.2, 0.25); T.mettre(d(T), "#a9adae", 1, haut=0.16, rond=0.2, brillant=0.4); T.mettre(np.abs(d(T)) - 0.07, "#1c2022", 0.6); T.mettre(T.rect(1.2, 14.8, 2.0, 17.4, 0.3), "#2a2e30", 1, haut=-0.1); T.mettre(T.disque(2.9, 16.1, 0.42), "#d5d7d5", 1, haut=0.1, rond=0.3); T.mettre(T.rect(2.82, 15.8, 2.98, 16.4), "#15181a", 1)
    charniere(T, (3.4, 28.6), "#7d8283", 1.6)


def technique(T):
    """Porte de service en acier : deux grilles d'aération, poignée tirante et barillet."""
    peinture(T, "#767d7f", 331, 0.12, 0.16); T.mettre(np.abs(T.rect(1.6, 1.5, 14.4, 30.5)) - 0.08, "#25292b", 0.6, haut=-0.1); crasse_porte(T, 0.30, 332, "#33302a"); rouille(T, 0.6, 333, 0.8, 0.69)
    for y0, y1 in ((3.0, 10.4), (18.8, 28.0)):
        d = T.rect(4.2, y0, 11.8, y1, 0.1); zone(T, d, avec(acier, "#8c9293", 334)); T.mettre(np.abs(d) - 0.07, "#1b1e20", 0.7)
        n = int(round((y1 - y0 - 0.8) / 0.92))
        for i in range(n): y = y0 + 0.4 + (y1 - y0 - 0.8) * i / n; T.mettre(T.rect(4.7, y + 0.34, 11.3, y + 0.74, 0.05), "#101214", 1, haut=-0.14, rond=0.08); T.mettre(T.rect(4.7, y + 0.16, 11.3, y + 0.32), "#c9cccb", 0.45)
    p = lambda T: T.rect(2.0, 11.4, 2.9, 17.4, 0.35); ombre_sous(T, p, 0.5, 0.7); T.mettre(p(T), "#aab0b1", 1, haut=0.30, rond=0.4, brillant=0.4); T.mettre(T.disque(4.7, 13.4, 0.85), "#5b6062", 1, haut=0.12, rond=0.2); T.mettre(T.disque(4.7, 13.4, 0.5), "#b7bab8", 1, haut=0.1, rond=0.2); T.mettre(T.rect(4.6, 13.1, 4.8, 13.7), "#101214", 1); charniere(T, (4.6, 27.4), "#696f71", 3.0)


def blindee(T):
    """Porte d'acier peinte en ivoire, usée : ateliers, terminal, bâtiments techniques."""
    peinture(T, "#a49f8a", 341, 0.22, 0.20); T.mettre(np.abs(T.rect(1.3, 1.3, 14.7, 30.7)) - 0.08, "#3a372c", 0.5, haut=-0.1); T.mettre(np.abs(T.t - 15.4) - 0.10, "#3a372c", 0.55, haut=-0.14, rond=0.1); clous(T, (0.7, 15.3), [1.2 + 4.2 * i for i in range(8)], 0.24, "#8b8672", 0.35)
    rouille(T, 0.7, 342, 1.0, 0.665); crasse_porte(T, 0.34, 343, "#3b3222"); d = lambda T: T.rect(5.0, 3.4, 11.0, 5.0, 0.15); ombre_sous(T, d, 0.3); T.mettre(d(T), "#3a3d3c", 1, haut=0.08, rond=0.1); lignes(T, 5.4, 3.7, 10.6, 4.8, 0.55, "#c9c4ad", 0.8, 344, 0.22, 0); poignee_peinte(T, 2.6, 17.4, 3.0, "#8d9090", "#6d7070"); charniere(T, (4.6, 27.4), "#7f7b69", 3.0)


def acajou(T):
    """Porte de maison bourgeoise : acajou presque noir, quatre panneaux moulurés, bouton de laiton."""
    cadre_bois(T, "#6d4030", "#43231b", 351, [(2.3, 2.4, 7.3, 18.0), (8.7, 2.4, 13.7, 18.0), (2.3, 21.6, 7.3, 29.6), (8.7, 21.6, 13.7, 29.6)], 2.3, 0.2, 0.22); crasse_porte(T, 0.26, 352, "#170d0a"); d = lambda T: T.disque(1.3, 19.6, 0.62); ombre_sous(T, d, 0.6, 0.6); zone(T, d(T), LAITON); T.h += 0.5 * np.sqrt(np.clip(1 - (np.hypot(T.s - 1.3, T.t - 19.6) / 0.62) ** 2, 0, 1)); charniere(T, (4.6, 27.4), "#8c7340", 2.6)


def fer_bleu(T):
    """Porte de fer gris-bleu à gonds de laiton."""
    peinture(T, "#5a6470", 361, 0.25, 0.16); creux(T, 1.6, 1.6, 14.4, 30.4, 0.14, 0.35); T.mettre(np.abs(T.t - 16) - 0.08, "#1b1f24", 0.5, haut=-0.1); clous(T, (0.8, 15.2), [1.4 + 4.17 * i for i in range(8)], 0.25, "#6f7a86", 0.35); rouille(T, 0.7, 362, 0.9, 0.665); crasse_porte(T, 0.3, 363, "#2b2822"); poignee_peinte(T, 2.6, 16.9, 3.0, "#a88a4a", "#8c7340"); charniere(T, (4.8, 27.2), "#8c7340", 3.0)


def bleue(T):
    """Porte de cabanon : bois peint bleu passé."""
    peinture_bois(T, "#6f8794", 371, 0.06); creux(T, 2.6, 2.6, 13.4, 18.4, 0.34); bosse(T, 3.6, 3.6, 12.4, 17.4, 0.3, 0.7); creux(T, 2.6, 21.4, 13.4, 29.4, 0.34); bosse(T, 3.6, 22.4, 12.4, 28.4, 0.3, 0.7); ecaille(T, avec(bois, "#a08058", "#6c5134", 372, "t", 0, 0.7, 0.2), 1, 373, 0.665, 0.8); crasse_porte(T, 0.3, 374); poignee_peinte(T, 2.2, 16.6, 2.6, "#4a4945", "#3b3a37"); charniere(T, (6.4, 25.6), "#3f3e3a", 4.0)


def volet(clair, fonce, g, lames_=5, fer="#3d3b38"):
    """Volet de bois : planches debout, deux barres clouées, ferrures ; sert aux fenêtres des maisons (le haut de l'image est le bord libre)."""
    def f(T):
        l = 16.0 / lames_; bois(T, clair, fonce, g, "t", l, 0.7, 0.45); k = np.abs((T.s / l + 0.5) % 1 - 0.5) * l; T.mettre(np.where((T.s > l / 2) & (T.s < 16 - l / 2), k, 9) - 0.09, "#130b06", 0.75, haut=-0.22, rond=0.16); T.crasse(0.22, g + 1, 0.5, 0.5, (0.16, 0.11, 0.07))
        for y in (3.4, 12.6):
            d = lambda T: T.rect(0.0, y - 0.95, 16.0, y + 0.95); ombre_sous(T, d, 0.5, 0.6, 0, 0.5); zone(T, d(T), avec(bois, clair, fonce, g + 3, "s", 0, 0.65, 0.4)); T.h += 0.24 * lisse(0, 0.2, -d(T)); T.mettre(np.abs(np.abs(T.t - y) - 0.95) - 0.05, "#130b06", 0.55)
            clous(T, [l * (i + 0.5) for i in range(lames_)], [y], 0.24, fer, 0.4)
    return f


def panneau_bois(T):
    """Volet plein à quatre panneaux, coins ferrés."""
    cadre_bois16(T, "#7a5232", "#4f321c", 391); T.crasse(0.2, 392, 0.6, 0.5, (0.12, 0.08, 0.05))
    for x in (0, 16):
        for y in (0, 16):
            d = np.maximum(np.abs(T.s - x) + np.abs(T.t - y) - 3.4, 0 * T.s - 9); zone(T, d, avec(fonte, "#3f3e3b", 393, 0.2)); T.h += 0.12 * lisse(0, 0.2, -d); clous(T, [abs(x - 0.9)], [abs(y - 0.9)], 0.24, "#6d6a63", 0.4)
    d = lambda T: T.disque(8, 8, 1.1); ombre_sous(T, d); T.mettre(np.abs(d(T)) - 0.30, "#4a4843", 1, haut=0.25, rond=0.25)


def cadre_bois16(T, clair, fonce, g):
    bois(T, clair, fonce, g, "t", 0, 0.62, 0.35)
    for a, b in ((0, 2.2), (7.1, 8.9), (13.8, 16)): zone(T, np.maximum(a - T.t, T.t - b), avec(bois, clair, fonce, g + 1, "s", 0, 0.62, 0.35))
    for x0, x1 in ((2.2, 7.1), (8.9, 13.8)):
        for y0, y1 in ((2.2, 7.1), (8.9, 13.8)): zone(T, T.rect(x0, y0, x1, y1), avec(bois, clair, fonce, g + 4 + int(x0 + y0), "t", 0, 0.7, 0)); creux(T, x0, y0, x1, y1, 0.34); bosse(T, x0 + 0.8, y0 + 0.8, x1 - 0.8, y1 - 0.8, 0.3, 0.7)


def trappe_fer(T):
    """Trappe d'acier : tôle larmée dans un cadre, poignée encastrée."""
    zone(T, T.rect(-1, -1, 17, 17), avec(larmee, "#6b7072", 401)); d = -T.rect(1.3, 1.3, 14.7, 14.7); zone(T, d, avec(fonte, "#54595b", 403, 0.35)); T.h += 0.16 * lisse(0, 0.3, -d); T.mettre(np.abs(d) - 0.07, "#121416", 0.6); clous(T, (0.65, 8, 15.35), (0.65, 15.35), 0.26, "#7f8588", 0.4); clous(T, (0.65, 15.35), (8,), 0.26, "#7f8588", 0.4)
    e = T.rect(5.6, 11.2, 10.4, 13.0, 0.5); T.mettre(e, "#17191b", 1, haut=-0.2, rond=0.2); T.mettre(T.rect(6.2, 11.8, 9.8, 12.4, 0.3), "#8b9092", 1, haut=0.25, rond=0.3); q = bruit3(T.P, 0.55, 404, 4); k = lisse(0.63, 0.68, q + 0.08 * np.exp(-np.minimum(np.minimum(T.s, 16 - T.s), np.minimum(T.t, 16 - T.t)) / 0.8)); T.c = mel(T.c, hexa("#7a4a2c") * (0.75 + 0.5 * bruit3(T.P, 2.6, 405, 3))[..., None], 0.7 * k)


PORTES_MC = {"bamboo_door": blanche, "dark_oak_door": chene_noir, "birch_door": vitree, "acacia_door": technique, "spruce_door": blindee, "cherry_door": acajou, "iron_door": fer_bleu, "oak_door": bleue}
TRAPPES = {"spruce_trapdoor": volet("#94704a", "#65472a", 381), "dark_oak_trapdoor": panneau_bois, "iron_trapdoor": trappe_fer}
NOMS = [f"{n}_{h}" for n in PORTES_MC for h in ("top", "bottom")] + list(TRAPPES)


def cuire(p, haut=None):
    """Une image de 128 x 128 : moitié de porte, ou trappe entière."""
    f = Face((0, 16, 3), (1, 0, 0), (0, -1, 0), 16, 16, p, rond=0.12, D=8); f.pw = f.ph = 128; T = Toile(f, 8.0)
    if haut is None: p(T)
    else: T.dec = 0.0 if haut else 16.0; T.P = T.P + np.array([0, 16.0 if haut else 0.0, 0]); T.t = T.t + T.dec; T.h_ = 32.0; p(T)
    return T.finir()


def main():
    V = vides(); n = 0
    for nom, p in [(f"{k}_{h}", (main_droite(q), h == "top")) for k, q in PORTES_MC.items() for h in ("top", "bottom")] + [(k, (q, None)) for k, q in TRAPPES.items()]:
        r = cuire(*p); a = np.clip(r[..., :3] * 255 + 0.5, 0, 255).astype(np.uint8); v = V[nom]
        if v.any():                                                          # bord sombre autour des vitres, et couleur du bord dans le vide (pas de liseré de loin)
            b = np.zeros(v.shape, bool); n_ = lambda m, op: op([np.roll(m, (i, j), (0, 1)) for i in range(-2, 3) for j in range(-2, 3)], 0)
            for q in ((0, 1), (1, 0), (0, -1), (-1, 0)): b |= np.roll(v, q, (0, 1))
            cadre = n_(n_(~v, np.all), np.any) & ~v
            if not nom.startswith("birch"):                                # croisillons : tout ce qui tient au cadre est du bois
                while True:
                    k = cadre.copy()
                    for q in ((0, 1), (1, 0), (0, -1), (-1, 0)): k |= np.roll(k, q, (0, 1)) & ~v
                    if (k == cadre).all(): break
                    cadre = k
            reflet = ~v & ~cadre; v, cadre, reflet = (np.repeat(np.repeat(q, 2, 0), 2, 1) for q in (v, cadre, reflet)); b = np.zeros(v.shape, bool)
            for q in ((0, 1), (1, 0), (0, -1), (-1, 0)): b |= np.roll(v, q, (0, 1))
            for q in ((0, 1), (1, 0), (0, -1), (-1, 0)): b |= np.roll(b, q, (0, 1)) & ~v                          # petits morceaux au milieu du vide : reflets et poussière sur la vitre
            a[b & cadre] = (a[b & cadre] * 0.45).astype(np.uint8); a[reflet] = (196, 208, 209); a[v] = (150, 160, 160)
        v = v if v.shape == a.shape[:2] else np.repeat(np.repeat(v, 2, 0), 2, 1); Image.fromarray(np.dstack([a, np.where(v, 0, 255).astype(np.uint8)]), "RGBA").save(PAQUET / f"{nom}.png", optimize=True); n += 1
    print("[portes] Minecraft :", n, "images de 128 x 128 dans heraliz_terrain")


if __name__ == "__main__":
    main()
