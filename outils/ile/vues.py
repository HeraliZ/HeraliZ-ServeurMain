"""Images de l'île assemblée (hors du jeu, mêmes textures et lumière) : vues d'un joueur ou en biais."""
import sys
import time

import numpy as np
from PIL import Image

import apercu as AP
import assembler as AS
import blocs as B


def scene(P, cx, cz, r=96, vegetation=True):
    x0, z0 = cx - r, cz - r
    A, _ = AS.zone(P, x0, z0, 2 * r, 2 * r, vegetation)
    B.raccorder(A, x0, z0)
    u, inv = np.unique(A, return_inverse=True)
    noms = [B.NOMS[i] or "minecraft:air" for i in u]
    b = inv.reshape(A.shape).astype(np.uint16)
    if noms[0] != "minecraft:air":
        noms.insert(0, "minecraft:air")
        b += 1
    bio = AS.tables_matieres()[1].BIOMES[int(P["T"]["bio"][min(4095, max(0, cz + 2048)), min(4095, max(0, cx + 2048))])]
    Sc = AP.Sc
    return Sc.Scene(AP.pile(), None, cx, cz, carre=(b, noms, (x0, -64, z0), bio), mip=2)


def image(sc, x, y, z, lacet, tangage, L=960, H=540, champ=70, sur=1.5, heure=None, vue=8):
    a = AP.Sc.image(sc, (x, y, z), lacet, tangage, int(L * sur), int(H * sur), champ, heure, vue)
    return AP.Sc.en_image(a).resize((L, H), Image.LANCZOS)


def main(a):
    P = AS.charger_plan()
    x, z, r, f = int(a[0]), int(a[1]), int(a[2]), a[3]
    t = time.time()
    sc = scene(P, x, z, r)
    s = AS.surface(P["T"])
    sol = lambda u, v: float(s[int(np.clip(v + 2048, 0, 4095)), int(np.clip(u + 2048, 0, 4095))])  # noqa: E731
    t1 = time.time()
    vs = []
    if "--oeil" in a:
        for q in a[a.index("--oeil") + 1].split(";"):
            u, h, v, la, ta = q.split(",")
            vs.append((float(u), sol(float(u), float(v)) + float(h[1:]) if h.startswith("+") else float(h), float(v), float(la), float(ta)))
    else:
        for k, la in enumerate((135, 315)):
            d = r * 0.75
            dx, dz = np.sin(np.radians(la)) * d, -np.cos(np.radians(la)) * d
            vs.append((x + dx, sol(x, z) + r * 0.62, z + dz, la, 38))
    im = [image(sc, *v) for v in vs]
    c = 1 if len(im) == 1 else 2
    o = Image.new("RGB", (960 * c, 540 * ((len(im) + c - 1) // c)))
    for i, q in enumerate(im):
        o.paste(q, ((i % c) * 960, (i // c) * 540))
    o.save(f, quality=90)
    print("scène %.1f s, images %.1f s -> %s" % (t1 - t, time.time() - t1, f))
