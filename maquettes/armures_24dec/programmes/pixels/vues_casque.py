import sys
import numpy as np
from PIL import Image, ImageDraw
from rendu import image, piece_jeu, pol, oriente
from mannequin import tete, corps
import importlib


def finir(Q):
    return [(q, oriente(q) if n is None else n, u) for q, n, u in Q]


def normales_jeu(tenue, piece, parties=None):
    import jeu
    P, img = jeu.piece_n(jeu.EQ / f"armor/{tenue}/{piece}.json", jeu.EQ)
    return [(q, n.mean(0) / max(np.linalg.norm(n.mean(0)), 1e-9), u) for k, l in P.items() if not parties or k in parties for q, u, n in l], Image.open(img).convert("RGBA")


def tetes(casque, i=0, tenue="ours", corps_=True):
    c = [tete(i)]
    if corps_:
        c.append(corps(i))
        for p in ("chest", "vest", "hands"):
            c.append(normales_jeu(tenue, p))
    c.append(normales_jeu(tenue, "face"))
    c.append(casque)
    return c


if __name__ == "__main__":
    D = int(sys.argv[1]) if len(sys.argv) > 1 else 8
    import ours_casque
    p = ours_casque.casque(D)
    Q = p.quads()
    print("faces", len(Q), "image", p.image.shape)
    neuf = ([(q, n, u) for q, n, u, v, k in Q], Image.fromarray(p.image))
    auj = normales_jeu("ours", "head")
    print("faces aujourd'hui", len(auj[0]))
    import json
    vue = lambda c, a, L, H, h, y=28.3, p=8: image(tetes(c), L, H, (0, y, 0), h, yaw=a, pitch=p, fond=(46, 49, 55))
    L, H, g, mg, ht = 520, 520, 10, 34, 150
    ang = ((0, "Face"), (38, "Trois quarts"), (90, "Profil"), (180, "Dos"))
    W = 2 * mg + 4 * L + 3 * g
    o = Image.new("RGB", (W, ht + 2 * (H + 62) + 46), (22, 24, 28))
    d = ImageDraw.Draw(o)
    d.text((mg, 26), "Casque de l'Ours : premier essai", font=pol(40), fill=(240, 242, 246))
    d.text((mg, 80), "Lumière et pixels du jeu, joueur du jeu ; le reste de la tenue est celui d'aujourd'hui. Rien n'est posé dans le jeu.", font=pol(22), fill=(163, 169, 181))
    y = ht - 18
    for nom, c, det in (("Aujourd'hui", auj, f"{len(auj[0])} faces"), ("Proposé", neuf, f"{len(neuf[0])} faces")):
        d.text((mg, y + 8), nom, font=pol(28), fill=(232, 195, 106) if nom == "Proposé" else (214, 218, 224))
        d.text((mg + d.textlength(nom, font=pol(28)) + 16, y + 15), det, font=pol(20), fill=(140, 146, 158))
        y += 52
        for j, (a, t) in enumerate(ang):
            x = mg + j * (L + g)
            o.paste(vue(c, a, L, H, 14.6), (x, y))
            if nom != "Proposé":
                d.text((x + 14, y + 10), t, font=pol(22), fill=(230, 233, 238))
        y += H + 10
    o.save("TRAVAIL/vues/planche_casque_ours.jpg", quality=92)
    print(o.size)
