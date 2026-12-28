"""Aperçu rapide : python essai.py <n° ou noms> ; images dans TRAVAIL."""
import os, sys, time
from zombies2 import *
W_ = Path(os.environ.get("TRAVAIL", "/tmp/zombies_28dec"))


def vue(B, P, W, H, yaw, cadre=37, centre=(0, 7.8, 0), lum=JOUR, pitch=6, fnd=True):
    r = rendre(surfaces(B, P), W, H, yaw, pitch, cadre, centre, lum)
    if not fnd:
        return r
    f = fond(W, H, **(dict(haut=(17, 20, 30), bas=(9, 10, 15)) if lum is NUIT else {}))
    f.alpha_composite(r)
    return f


if __name__ == "__main__":
    for nom, f in TOUS:
        if sys.argv[1:] and nom.split()[-1] not in sys.argv[1:]:
            continue
        t = time.time()
        try:
            B, P = f()
        except Exception:
            import traceback; print(nom); traceback.print_exc(limit=-2); continue
        P = au_sol(B, P)
        cuire(B, pose=None)
        im = Image.new("RGBA", (1720, 860))
        im.paste(vue(B, P, 560, 860, -32), (0, 0)); im.paste(vue(B, P, 560, 860, 0), (560, 0))
        im.paste(vue(B, P, 600, 430, -24, 14, (0, -4, -2)), (1120, 0)); im.paste(vue(B, P, 600, 430, 155), (1120, 430))
        im.convert("RGB").save(W_ / f"{nom.split()[-1]}.png"); print(nom, faces(B), "faces", round(time.time() - t, 1), "s")
