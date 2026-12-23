#!/usr/bin/env python3
"""
Impacts de balle sur les blocs (24/12) : textures/particle/impact_<matière>_<n>.png, 32 x 32, fond transparent, une image par
matière et par variante. Dessinées 12 fois plus grand puis réduites. On modifie ce script, jamais les images.

    python modules/armes/outils/impacts.py              écrit les images dans les ressources du mod
    python modules/armes/outils/impacts.py --vers D     les écrit dans le dossier D
"""
import argparse
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

RACINE = Path(__file__).resolve().parents[1]
SORTIE = RACINE / "src/client/resources/assets/heraliz_tactique/textures/particle"
T, S = 32, 12
N = T * S
MATIERES = ("pierre", "bois", "metal", "verre", "terre")


def champ(graine, echelle):
    """Bruit doux entre -1 et 1, de grain `echelle` (points finaux)."""
    r = np.random.default_rng(graine)
    k = max(2, round(T / echelle) + 2)
    im = Image.fromarray((r.random((k, k)) * 255).astype("uint8")).resize((N, N), Image.BICUBIC)
    return np.asarray(im, float) / 127.5 - 1


def lisse(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def polaire(etire=1.0, angle=0.0):
    y, x = np.mgrid[0:N, 0:N]
    x, y = (x + .5) / S - T / 2, (y + .5) / S - T / 2
    c, s = np.cos(angle), np.sin(angle)
    x, y = x * c + y * s, -x * s + y * c
    return np.hypot(x / etire, y), np.arctan2(y, x), x, y


def rayons(a, d, graine, nombre, force):
    """Longueur du bord selon l'angle : `nombre` éclats inégaux."""
    r = np.random.default_rng(graine)
    out = np.zeros_like(a)
    for _ in range(nombre):
        c, l, h = r.uniform(-np.pi, np.pi), r.uniform(.12, .34), r.uniform(.35, 1) * force
        e = np.abs(np.angle(np.exp(1j * (a - c))))
        out = np.maximum(out, h * np.clip(1 - e / l, 0, 1) ** 1.3)
    return out


def poser(fond, couleur, alpha):
    """Compose une couche (couleur 0-255, alpha 0-1) par-dessus, alpha non prémultiplié."""
    rgb, a = fond
    couleur = np.asarray(couleur, float)
    if couleur.ndim == 1:
        couleur = np.broadcast_to(couleur, rgb.shape)
    na = alpha + a * (1 - alpha)
    m = np.where(na > 1e-6, (alpha / np.maximum(na, 1e-6)), 0)[..., None]
    return rgb * (1 - m) + couleur * m, na


def fissures(graine, nombre, d0, d1, large):
    """Traits brisés qui partent du centre ; alpha 0-1."""
    r = np.random.default_rng(graine)
    y, x = np.mgrid[0:N, 0:N]
    x, y = (x + .5) / S - T / 2, (y + .5) / S - T / 2
    out = np.zeros((N, N))
    base = r.uniform(0, 2 * np.pi)
    for i in range(nombre):
        an = base + 2 * np.pi * i / nombre + r.uniform(-.35, .35)
        px, py, l = np.cos(an) * d0, np.sin(an) * d0, r.uniform(.55, 1) * d1
        n = 5
        for k in range(n):
            an += r.uniform(-.38, .38)
            qx, qy = px + np.cos(an) * l / n, py + np.sin(an) * l / n
            t = np.clip(((x - px) * (qx - px) + (y - py) * (qy - py)) / max(1e-6, (qx - px) ** 2 + (qy - py) ** 2), 0, 1)
            e = np.hypot(x - px - t * (qx - px), y - py - t * (qy - py))
            w = large * (1 - .75 * (k + t) / n)
            out = np.maximum(out, 1 - lisse(w * .55, w * 1.25 + .1, e))
            px, py = qx, qy
    return out


def impact(matiere, n):
    g = 1000 * MATIERES.index(matiere) + 37 * n + 5
    fond = np.zeros((N, N, 3)), np.zeros((N, N))
    gros, fin = champ(g, 9), champ(g + 1, 2.2)
    d, a, x, y = polaire()
    jour = (-x - y) / np.maximum(d, .6) * .7      # vers le haut à gauche : la lumière des textures de Minecraft
    if matiere == "pierre":
        trou = 2.5 + .5 * gros
        eclat = 4.4 + 1.1 * gros + rayons(a, d, g + 2, 7, 3.6) + .35 * fin
        fond = poser(fond, (30, 29, 27), .42 * (1 - lisse(eclat, eclat + 2.6, d)))                       # ombre et poussière autour
        ton = 150 + 34 * jour[..., None] + 22 * fin[..., None] + np.array([4, 1, -4])
        fond = poser(fond, np.clip(ton, 0, 235), .78 * (1 - lisse(eclat - .7, eclat + .25, d)))           # pierre éclatée, plus claire
        fond = poser(fond, (22, 21, 20), .55 * fissures(g + 3, 4, 3.4, 8.5, .42))
        fond = poser(fond, (44, 42, 39), .9 * (1 - lisse(trou + .5, trou + 1.5, d)))
        fond = poser(fond, (9, 9, 9), 1 - lisse(trou - .5, trou + .4, d))
    elif matiere == "bois":
        e, b, u, v = polaire(1.75)
        trou = 2.3 + .35 * gros
        eclat = 3.6 + .7 * gros + rayons(b, e, g + 2, 6, 2.6) + .5 * champ(g + 6, 1.4)
        fond = poser(fond, (36, 22, 11), .40 * (1 - lisse(eclat, eclat + 2.0, e)))
        fil = np.sin(v * 5.2 + 1.6 * gros) * .5 + .5
        ton = np.array([206, 160, 102]) * (.72 + .3 * fil[..., None]) + 18 * jour[..., None]
        fond = poser(fond, np.clip(ton, 0, 240), .80 * (1 - lisse(eclat - .6, eclat + .2, e)))            # bois clair arraché, dans le fil
        fond = poser(fond, (52, 31, 16), .92 * (1 - lisse(trou + .4, trou + 1.3, d)))
        fond = poser(fond, (12, 8, 5), 1 - lisse(trou - .5, trou + .4, d))
    elif matiere == "metal":
        trou = 2.35 + .18 * gros
        ecaille = 5.1 + .9 * gros + rayons(a, d, g + 2, 6, 1.6)
        fond = poser(fond, (20, 20, 22), .34 * (1 - lisse(ecaille, ecaille + 2.4, d)))
        ton = 158 + 46 * jour[..., None] + 10 * fin[..., None] + np.array([-3, 0, 5])
        fond = poser(fond, np.clip(ton, 0, 245), .72 * (1 - lisse(ecaille - .5, ecaille + .2, d)))        # peinture écaillée, tôle nue
        bourrelet = np.exp(-((d - trou - 1.0) / .62) ** 2)
        fond = poser(fond, np.clip(168 + 82 * jour[..., None] * np.ones(3), 40, 250), .95 * bourrelet)     # tôle repoussée
        fond = poser(fond, (7, 7, 8), 1 - lisse(trou - .45, trou + .25, d))
    elif matiere == "verre":
        for k, (nb, long, l) in enumerate(((9, 14.5, .55), (6, 9, .45))):
            fond = poser(fond, (232, 240, 244), .82 * fissures(g + 4 + k, nb, 1.6, long, l))
        anneau = np.exp(-((d - 5.2 - 1.3 * gros) / .34) ** 2) * (np.sin(a * 3 + g) > -.35)
        fond = poser(fond, (226, 236, 242), .55 * anneau)
        fond = poser(fond, (238, 244, 247), .62 * (1 - lisse(1.9 + .6 * fin, 3.6 + .6 * fin, d)))
        fond = poser(fond, (14, 16, 18), .92 * (1 - lisse(1.3, 2.0, d)))
    else:
        trou = 3.0 + .7 * gros
        bord = 5.4 + 1.3 * gros + .8 * fin + rayons(a, d, g + 2, 5, 1.4)
        fond = poser(fond, (30, 23, 15), .46 * (1 - lisse(bord - 2.2, bord + 1.4, d)))
        fond = poser(fond, (18, 14, 9), .80 * (1 - lisse(trou - 1.4, trou + 1.2, d)))
    rgb, al = fond
    al = np.clip(al, 0, 1)
    # réduit en couleur prémultipliée, sinon le bord prend du noir
    pm = np.dstack([rgb * al[..., None], al * 255]).reshape(T, S, T, S, 4).mean((1, 3))
    q = pm[..., 3:] / 255
    out = np.where(q > .004, pm[..., :3] / np.maximum(q, .004), 0)
    return Image.fromarray(np.dstack([np.clip(out, 0, 255), pm[..., 3]]).round().astype("uint8"), "RGBA")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--vers")
    d = Path(p.parse_args().vers or SORTIE)
    d.mkdir(parents=True, exist_ok=True)
    for m in MATIERES:
        for n in range(3):
            impact(m, n).save(d / f"impact_{m}_{n}.png", optimize=True)
    print(len(MATIERES) * 3, "images dans", d)
