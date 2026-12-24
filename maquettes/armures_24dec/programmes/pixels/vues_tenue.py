import sys, importlib
from PIL import Image
from rendu import image, pol
from mannequin import tete, corps
from vues_casque import normales_jeu
TOUT = ("head", "face", "chest", "vest", "hands", "legs", "knees", "feet")


def neuf(o, sauf=()):
    Q = o.quads()
    return [([(q, n, u) for (q, n, u, v, k), it in zip(Q, o.items) if it not in sauf], Image.fromarray(o.image))]


if __name__ == "__main__":
    nom, i = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 0
    o = importlib.import_module(nom).tenue(8)
    N, c = neuf(o), {}
    for it in o.items:
        c[it] = c.get(it, 0) + 1
    print("faces", len(o.f), c, "image", o.image.shape)
    A = [normales_jeu(nom, p) for p in TOUT]
    L, H = 430, 760
    ang = (0, 35, 90, 180, 215)
    I = Image.new("RGB", (L * 5, H * 2))
    for r, C in enumerate((A, N)):
        for j, a in enumerate(ang):
            I.paste(image([tete(i), corps(i)] + C, L, H, (0, 17.2, 0), 38, yaw=a, pitch=7, fond=(46, 49, 55)), (j * L, r * H))
    I.save(f"TRAVAIL/vues/{nom}.png")
    Image.fromarray(o.image).save(f"TRAVAIL/vues/{nom}_image.png")
