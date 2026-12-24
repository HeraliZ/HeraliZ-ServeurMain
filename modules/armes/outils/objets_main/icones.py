#!/usr/bin/env python3
"""Icônes d'inventaire des soins, des grenades et du bouclier (128 x 128), prises sur le modèle : un peu éclaircies et adoucies, le jeu les réduit
sans lissage. Vues : nom -> lacet, tangage, roulis, os laissés de côté (ce que tient l'autre main), clarté."""
from vue import *

VUES = {"bandage": (215, 24, 0, ("bandage", "bone"), 1.06), "attelle": (222, 42, 0, (), 1.12), "attelle_bandage": (208, 20, 0, ("bandage", "bone"), 1.12),
        "ai2": (212, 48, 0, ("injector", "injector2", "injector_cap2"), 1.06), "carfak": (208, 20, 0, ("bandage", "bone"), 1.12), "cms": (62, 16, 0, ("props", "props2"), 1.12),
        "surv12": (206, 16, 0, ("gun_and_righthand", "props"), 1.22), "ibuprofen": (-14, 14, -20, ("gun_and_righthand",), 1.08),
        "amoxycillin": (52, 46, 0, ("pills_with_righthand", "pills_loose_hand"), 1.04), "vaseline": (-100, 22, 0, (), 1.10), "goldenstar": (0, 40, 0, (), 1.10),
        "blood_pack": (62, 10, -14, (), 1.12), "condensed_milk": (0, 20, 0, (), 1.08), "m67": (190, 12, 0, (), 1.14), "rgn": (-84, 12, 0, (), 1.12),
        "flash_grenade": (-86, 12, -18, (), 1.18), "smoke_grenade": (-86, 14, -14, (), 1.12), "molotov": (-88, 8, -20, (), 1.16),
        "flash_shield": (205, 10, 0, (), 1.22)}


def icone(v, n, geo, tex, T=128):
    y, p, r, sauf, cl = VUES[n]
    v.taille(1024, 1024, 1)
    im = objet(v, M.Modele(geo), tex, y, p, sauf=sauf, marge=1.05)
    if r: im = im.rotate(r, resample=Image.BICUBIC, expand=True)
    im = im.crop(im.getbbox()); k = (T * 0.955) / max(im.size)
    q = im.resize((max(1, round(im.size[0] * k)), max(1, round(im.size[1] * k))), Image.LANCZOS)
    f = Image.new("RGBA", (T, T), (0, 0, 0, 0)); f.paste(q, ((T - q.size[0]) // 2, (T - q.size[1]) // 2))
    a = np.asarray(f, float) / 255; al = a[..., 3:4]; c = a[..., :3] * al

    def lis(x):
        for ax in (0, 1):
            z = np.concatenate([x.take([0], ax), x, x.take([-1], ax)], ax); m = x.shape[ax]
            x = 0.18 * z.take(range(0, m), ax) + 0.64 * z.take(range(1, m + 1), ax) + 0.18 * z.take(range(2, m + 2), ax)
        return x
    c2, a2 = lis(c), lis(al); c = np.where(a2 > 1e-3, c2 / np.maximum(a2, 1e-3), 0)
    c = np.clip(c * cl, 0, 1); c = np.clip(0.5 + (c - 0.5) * 1.06, 0, 1)
    al = np.where(a2 > 0.35, np.clip((a2 - 0.35) / 0.35 * 0.5 + 0.5, 0, 1), 0)
    return Image.fromarray((np.concatenate([c, al], 2) * 255 + 0.5).astype(np.uint8), "RGBA")
