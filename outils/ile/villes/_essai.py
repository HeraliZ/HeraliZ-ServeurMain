"""Essai d'une ville seule, sans toucher au plan commun.

  python villes/_essai.py <ville> plan                                    prépare la ville (cache/urb/<ville>/plan.pkl)
  python villes/_essai.py <ville> vue x z rayon sortie.jpg [--oeil "x,+1.7,z,lacet,tangage;…"]
  python villes/_essai.py <ville> haut x z rayon sortie.jpg [hauteur]     vue plongeante
"""
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
ILE = ICI.parent
sys.path[:0] = [str(ILE), str(ICI)]
import assembler as AS  # noqa: E402


def regler(ville):
    d = ILE / "cache" / "urb" / ville
    d.mkdir(parents=True, exist_ok=True)
    AS.CACHE = AS.SORTIES = d
    AS.LEGER = True
    lv = AS.lire_villes

    def une():
        import types  # noqa: F401
        import os
        import plan as PL
        m = AS.module(ICI / (ville + ".py"), "ville_" + ville)
        out, z = [], PL.ZONE.get(ville)
        for n in filter(None, os.environ.get("HZ_AVEC", "").split(",")):      # HZ_AVEC=gares,port_quais : avec les bâtiments de ces équipes autour de la ville, pour l'image
            g = AS.module(ICI / (n + ".py"), "ville_" + n)
            out.append((n, [], [p for p in g.POSES if z and abs(p[2] - z["x"]) < z["r"] + 260 and abs(p[3] - z["z"]) < z["r"] + 260]))
        return out + [(ville, list(m.VOIES), list(m.POSES))]
    AS.lire_villes = une
    vrai = AS.module

    def module(f, nom=None):                                        # voies : seulement la fenêtre de la ville
        m = vrai(f, nom)
        if Path(f).name == "appliquer.py" and m is not None:
            import plan as PL
            z = PL.ZONE[ville]
            r = z["r"] + 90
            entier = m.appliquer

            class A:
                appliquer = staticmethod(lambda T, res: entier(T, res, (z["x"] - r, z["z"] - r, z["x"] + r, z["z"] + r)))
            return A
        return m
    AS.module = module
    return lv


def autres_equipes(ville, poses):
    """L'essai ne contient que la ville : on compare aussi ses bâtiments à ceux des autres équipes (gares, quais, petits lieux…) du dernier plan commun, sorties/poses.json."""
    import json
    f = ILE / "sorties" / "poses.json"
    if not f.exists():
        return
    ici = [p for p in poses if p["ville"] == ville]
    n = 0
    for q in json.loads(f.read_text()):
        l, h, p, _ = q["taille"]
        if not l or q["ville"] == ville:
            continue
        for b in ici:
            c = max(0, min(b["x"] + b["l"], q["x"] + l) - max(b["x"], q["x"])) * max(0, min(b["z"] + b["p"], q["z"] + p) - max(b["z"], q["z"]))
            if c > 6 and "chevauche" not in b["opts"] and q["y"] + h > b["y"]:          # un ouvrage entièrement sous la ville (égouts) ne gêne pas
                print("  - %s : %s (%d, %d) chevauche %s (%d, %d) de « %s » sur %d blocs" % (ville, b["nom"], b["x"], b["z"], q["nom"], q["x"], q["z"], q["ville"], c))
                n += 1
    print("%d chevauchement(s) avec les autres équipes" % n)


def main():
    ville, quoi, a = sys.argv[1], sys.argv[2], sys.argv[3:]
    regler(ville)
    import pickle
    import numpy as np
    import blocs as B
    if quoi == "plan":
        AS.preparer()
        f = AS.CACHE / "plan.pkl"
        d = pickle.load(open(f, "rb"))
        if "noms" not in d:                                          # identifiants gardés par leur nom
            d["noms"] = list(B.NOMS)
            pickle.dump(d, open(f, "wb"), 4)
        autres_equipes(ville, d["poses"])
        return
    charge = AS.charger_plan

    def charger_plan():
        P = charge()
        noms = P.pop("noms", None)
        if noms and len(P["extra"]):
            e = np.asarray(P["extra"], np.int64).reshape(-1, 4)
            e[:, 3] = np.array([B.ID(n) for n in noms], np.int64)[e[:, 3]]
            P["extra"] = e
        return P
    AS.charger_plan = charger_plan
    voir(quoi, a)


def scene(P, x0, z0, x1, z1, vegetation=True, bas=44, haut=150):
    """Scène complète (grands modèles compris) d'un rectangle ; seulement la tranche utile en hauteur."""
    import numpy as np
    import apercu as AP
    import blocs as B
    if "--nu" in sys.argv:
        vegetation = False
    try:
        A, _ = AS.zone(P, x0, z0, x1 - x0, z1 - z0, vegetation)
    except Exception as e:  # noqa: BLE001
        print("végétation en panne :", type(e).__name__, str(e)[:160].replace(chr(10), " "))
        A, _ = AS.zone(P, x0, z0, x1 - x0, z1 - z0, False)
    A = A[bas + 64:haut + 64]
    B.raccorder(A, x0, z0)
    u, inv = np.unique(A, return_inverse=True)
    noms = [B.NOMS[i] or "minecraft:air" for i in u]
    b = inv.reshape(A.shape).astype(np.uint16)
    if noms[0] != "minecraft:air":
        noms.insert(0, "minecraft:air")
        b += 1
    bio = AS.tables_matieres()[1].BIOMES[int(P["T"]["bio"][min(4095, max(0, (z0 + z1) // 2 + 2048)), min(4095, max(0, (x0 + x1) // 2 + 2048))])]
    return AP.Scene(b, noms, (x0, bas, z0), bio, 2)


_COUL = {}


def couleur_dessus(e, bio):
    """Couleur moyenne (0..1) du dessus d'un état de bloc, et part opaque."""
    import apercu as AP
    import numpy as np
    k = (e, bio)
    if k in _COUL:
        return _COUL[k]
    n = e.split("[")[0].split(":")[1]
    t = AP.Sc.Scene.teintes(type("X", (), {"biome": bio, "pile": AP.pile()})())
    c, a = np.zeros(3), 0.0
    try:
        if n == "water":
            r = (np.array((.24, .44, .62)), 1.0)
        elif e.startswith("heraliz_loot:"):
            r = (np.array((.42, .36, .30)), .8)
        else:
            for l in AP._variantes(AP.pile(), e):
                for p, v in l[:1]:
                    for q in AP._cuire(AP.pile(), v["model"], v.get("x", 0), v.get("y", 0), brut=True):
                        h = q.n[1] if hasattr(q, "n") else 1
                        w = q.aire * (1.0 if h > .5 else .12)
                        x = AP.pile().texture(q.tex)
                        if x is None or w <= 0:
                            continue
                        x = np.asarray(x[0], float) / 255
                        al = x[..., 3].mean() if x.shape[-1] == 4 else 1.0
                        co = (x[..., :3] * x[..., 3:4]).sum((0, 1)) / max(1e-6, x[..., 3].sum()) if x.shape[-1] == 4 else x.mean((0, 1))
                        ti = q.teinte
                        if ti >= 1000:
                            co = co * np.array(AP.COUL[ti - 1000])
                        else:
                            ti = AP._t0(n, ti)
                            co = co * t[ti]
                        c += co * w * al
                        a += w * al
            r = (c / a, min(1.0, a)) if a > 0 else (np.zeros(3), 0.0)
    except Exception:  # noqa: BLE001
        r = (np.array((.5, .5, .5)), .5)
    _COUL[k] = r
    return r


def carte_vite(P, x0, z0, x1, z1, f, k=3, legende=None):
    """Vue de dessus rapide : couleur du dessus de chaque colonne, ombres portées du soleil."""
    import numpy as np
    from PIL import Image
    import blocs as B
    veg = "--nu" not in sys.argv
    try:
        A, _ = AS.zone(P, x0, z0, x1 - x0, z1 - z0, veg)
    except Exception as e:  # noqa: BLE001
        print("végétation en panne", e)
        A, _ = AS.zone(P, x0, z0, x1 - x0, z1 - z0, False)
    A = A[100:300]
    H, D, L = A.shape
    bio = AS.tables_matieres()[1].BIOMES[int(P["T"]["bio"][(z0 + z1) // 2 + 2048, (x0 + x1) // 2 + 2048])]
    u = np.unique(A)
    N = int(u.max()) + 1
    C, O = np.zeros((N, 3), np.float32), np.zeros(N, np.float32)
    for i in u:
        if i > 1:
            C[i], O[i] = couleur_dessus(B.NOMS[i], bio)
    im = np.zeros((D, L, 3), np.float32)
    reste = np.ones((D, L), np.float32)
    haut = np.zeros((D, L), np.int32)
    vu = np.zeros((D, L), bool)
    for y in range(H - 1, -1, -1):
        s = A[y]
        o = O[s] * reste
        m = o > 0.003
        if m.any():
            im[m] += C[s[m]] * o[m][:, None]
            n = m & ~vu & (O[s] > .35)
            haut[n] = y
            vu |= n
            reste -= o
        if reste.max() < .02:
            break
    # ombres : soleil au sud-ouest, 45°
    om = np.ones((D, L), np.float32)
    h = haut.astype(np.float32)
    for q in range(1, 40):
        a, b = int(round(q * .62)), int(round(q * .78))
        d = np.zeros_like(h)
        d[:D - a or None, b:] = h[a:, :L - b or None] if a else h[:, :L - b]
        om = np.where(d > h + q * 1.05, np.minimum(om, .62), om)
    gz, gx = np.gradient(np.clip(h, 0, None))
    lum = np.clip(1 + .05 * (np.clip(gx, -3, 3) - np.clip(gz, -3, 3)), .75, 1.2) * (.86 + .0028 * (h - np.median(h)))
    im = im * (om * lum)[..., None] * 1.12
    I = Image.fromarray(np.clip(im * 255, 0, 255).astype(np.uint8)).resize((L * k, D * k), Image.NEAREST)  # noqa: E741
    I.save(f, quality=92)
    return I


def photo(sc, oeil, lacet, tangage, L=960, H=540, champ=70, sur=1.5, vue=16):
    import apercu as AP
    from PIL import Image
    a = AP.Sc.image(sc, tuple(map(float, oeil)), lacet, tangage, int(L * sur), int(H * sur), champ, AP.Sc.Heure(5200), vue)
    return AP.Sc.en_image(a).resize((L, H), Image.LANCZOS)


def voir(quoi, a):
    import time
    from PIL import Image
    P = AS.charger_plan()
    s = AS.surface(P["T"])
    sol = lambda u, v: float(s[int(v) + 2048, int(u) + 2048])  # noqa: E731
    t = time.time()
    if quoi == "vue":                                                # vue x z rayon sortie --oeil …
        x, z, r, f = int(a[0]), int(a[1]), int(a[2]), a[3]
        sc = scene(P, x - r, z - r, x + r, z + r)
        t1 = time.time()
        im = []
        for q in a[a.index("--oeil") + 1].split(";"):
            u, h, v, la, ta = q.split(",")
            y = sol(float(u), float(v)) + float(h[1:]) if h.startswith("+") else float(h)
            im.append(photo(sc, (float(u), y, float(v)), float(la), float(ta)))
            c = 1 if len(im) == 1 else 2                                # la planche s'enrichit au fur et à mesure : une vue déjà faite n'est jamais perdue
            o = Image.new("RGB", (960 * c, 540 * ((len(im) + c - 1) // c)))
            for i, q in enumerate(im):
                o.paste(q, ((i % c) * 960, (i // c) * 540))
            o.save(f, quality=90)
    elif quoi == "dessus":                                           # dessus x0 z0 x1 z1 sortie [échelle]
        t1 = time.time()
        f = a[4]
        carte_vite(P, *map(int, a[:4]), f, int(a[5]) if len(a) > 5 and a[5].isdigit() else 3)
    elif quoi == "carte":                                            # carte x0 z0 x1 z1 sortie : presque à la verticale, ombres comprises
        import math
        x0, z0, x1, z1 = map(int, a[:4])
        f = a[4]
        sc = scene(P, x0, z0, x1, z1, haut=130)
        t1 = time.time()
        ch = 24.0
        k = 1500 / (x1 - x0)
        L, H = 1500, int((z1 - z0) * k)
        d = (z1 - z0) / 2 / math.tan(math.radians(ch / 2))
        y = sol((x0 + x1) // 2, (z0 + z1) // 2)
        photo(sc, ((x0 + x1) / 2, y + d, (z0 + z1) / 2 + .01), 180, 89.9, L, H, ch, 1.4, vue=int(d / 16 * 3) + 20).save(f, quality=90)
    elif quoi == "oblique":                                          # oblique x z rayon sortie [lacet] [tangage]
        import math
        x, z, r, f = int(a[0]), int(a[1]), int(a[2]), a[3]
        la = float(a[4]) if len(a) > 4 else 180
        ta = float(a[5]) if len(a) > 5 else 42
        sc = scene(P, x - r, z - r, x + r, z + r, haut=130)
        t1 = time.time()
        d = r * 1.75
        q, w = math.radians(la), math.radians(ta)
        o = (x + math.sin(q) * math.cos(w) * d, sol(x, z) + math.sin(w) * d, z - math.cos(q) * math.cos(w) * d)
        photo(sc, o, la, ta, 1500, 1000, 58, 1.4, vue=60).save(f, quality=90)
    print("scène %.0f s, images %.0f s -> %s" % (t1 - t, time.time() - t1, f))


if __name__ == "__main__":
    main()
