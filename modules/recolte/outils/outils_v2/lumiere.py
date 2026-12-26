#!/usr/bin/env python3
"""Pose la lumière sur les photos d'un outil (cuisson.py : couleur nue, relief, creux, masques) : lumière douce venue du haut, reflets du
métal, creux assombris, arêtes claires. Une seule recette pour les trois outils ; aucune lumière dure (l'outil bouge, le jeu l'éclaire)."""
import numpy as np


def vers_srgb(x):
    x = np.clip(x, 0, None)
    return np.where(x <= 0.0031308, x * 12.92, 1.055 * np.power(np.maximum(x, 1e-9), 1 / 2.4) - 0.055)


def vers_lin(x):
    x = np.clip(x, 0, 1)
    return np.where(x <= 0.04045, x / 12.92, ((x + 0.055) / 1.055) ** 2.4)


def lisse(a, b, x):
    u = np.clip((x - a) / (b - a), 0, 1)
    return u * u * (3 - 2 * u)


def hexa(h):
    h = h.lstrip("#")
    return vers_lin(np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]))


def studio(n, rug):
    """Lumière reçue d'une direction n (haut : +y ; les deux côtés pareils) ; rug : 0 reflet net, 1 lumière diffuse. Rend une teinte."""
    y = n[..., 1]
    z = np.abs(n[..., 2])
    x = n[..., 0]
    ciel = np.array([1.00, 1.03, 1.08])
    sol = np.array([0.40, 0.36, 0.32])
    t = lisse(-0.95 - 0.15 * rug, 0.85 + 0.15 * rug, y)[..., None]
    c = sol * (1 - t) + ciel * t
    # deux grandes boîtes de lumière, en haut de chaque côté, légèrement devant (vers le tranchant)
    d = x * 0.38 + y * 0.66 + z * 0.65
    larg = 0.10 + 0.55 * rug
    c = c + np.array([1.0, 0.97, 0.92]) * (np.exp(-np.maximum(0, 1 - d) / (larg * 0.55)) * (0.95 - 0.55 * rug))[..., None]
    # liseré froid venu d'en bas derrière
    e = -x * 0.80 - y * 0.35 + z * 0.48
    c = c + np.array([0.80, 0.92, 1.10]) * (np.exp(-np.maximum(0, 1 - e) / (larg * 0.5)) * (0.26 - 0.16 * rug))[..., None]
    return c


def flou(a, r):
    """Flou en cloche approché (trois passages de moyenne) ; r : rayon en points."""
    for _ in range(3):
        for ax in (0, 1):
            k = 2 * r + 1
            p = np.concatenate([np.repeat(a.take([0], ax), r + 1, ax), a, np.repeat(a.take([-1], ax), r, ax)], ax)
            s = np.cumsum(p, ax, dtype=np.float64)
            n = a.shape[ax]
            a = ((s.take(range(k, k + n), ax) - s.take(range(0, n), ax)) / k).astype(np.float32)
    return a


def forcer(n, plein, r, k):
    """Accentue le petit relief : écart entre la normale et sa moyenne autour, multiplié par k."""
    w = plein[..., None].astype(np.float32)
    m = flou(n * w, r) / np.maximum(flou(w, r), 1e-3)
    q = m + (n - m) * k
    return q / np.maximum(np.linalg.norm(q, axis=-1, keepdims=True), 1e-6)


def eclairer(coul, nor, ao, masq, plan=None, clarte=1.0, acier=1.0, reflets=1.0, creux=1.0, degrade=0.0):
    """Tout en linéaire, à la finesse des photos. plan : hauteur relative (-1 en bas à 1 en haut) pour le dégradé des grandes faces."""
    n = nor / np.maximum(np.linalg.norm(nor, axis=-1, keepdims=True), 1e-6)
    meule, arete, genre = np.clip(masq[..., 0], 0, 1), np.clip(masq[..., 1], 0, 1), masq[..., 2]
    metal = lisse(0.40, 0.50, genre)
    plein = np.linalg.norm(nor, axis=-1) > 0.5
    n = np.where((metal > 0.5)[..., None], forcer(n, plein, 7, 2.6), forcer(n, plein, 5, 1.7))
    comp = (np.abs(genre - 0.25) < 0.1).astype(np.float32)
    # laiton : la patine en grandes plages, sans fil (ce n'est pas du bois)
    lt = ((np.abs(genre - 0.5) < 0.1) & plein)[..., None].astype(np.float32)
    coul = coul * (1 - 0.7 * lt) + 0.7 * lt * flou(coul * lt, 4) / np.maximum(flou(lt, 4), 1e-3)
    # arêtes usées : acier mis à nu, liseré fin et irrégulier
    us = (lisse(0.18, 0.75, flou(arete[..., None], 1)[..., 0]) * 0.46 * (genre > 0.75) * (1 - 0.7 * meule))[..., None]
    coul = coul * (1 - us) + hexa("#B4BDC6") * us
    ombre = np.clip(ao, 0, 1)[..., None] ** (1.15 * creux)
    dif = studio(n, 1.0)
    c = coul * dif * (0.30 + 0.70 * ombre) * 1.02
    # reflets : larges sur la forge, plus serrés sur l'acier meulé et le laiton
    ru = np.where(metal > 0.5, 0.42 - 0.22 * meule, 0.55)[..., None]
    ref = np.zeros_like(c)
    for r in (0.12, 0.30, 0.50):
        k = np.clip(1 - np.abs(ru - r) / 0.19, 0, 1)
        ref += k * studio(n, r)
    f = (metal * (0.52 + 0.30 * meule) + comp * 0.10)[..., None] * reflets
    teinte = coul * 0.75 + 0.25 * coul.mean(-1, keepdims=True)
    c = c * (1 - 0.45 * f) + ref * f * (teinte * 0.95 + 0.018 * (metal * (1 - meule))[..., None]) * (0.35 + 0.65 * ombre)
    c = c + 0.020 * ref * comp[..., None] * ombre
    if degrade and plan is not None:
        c = c * (1 + degrade * plan)[..., None]
    return c * clarte
