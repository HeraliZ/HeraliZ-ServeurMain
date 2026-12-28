"""Écrit dans le mod les neuf animaux sauvages zombies (chèvre, bouc, mouton, gazelle, cerf, chien, loup, sanglier, vache) : une seule image.

    python modules/monde/outils/zombies_28dec/fabriquer_animaux.py            tout refaire (une minute)
    python modules/monde/outils/zombies_28dec/fabriquer_animaux.py --garde    reprendre les animaux déjà cuits (dossier de travail)

Fichiers écrits (jamais retouchés à la main) :
    src/client/resources/assets/heralisz_utils/textures/entity/zombies_28dec/animaux.png   toutes les faces, trois finesses (près, moyen, loin)
    src/client/resources/assets/heralisz_utils/zombies_28dec/animaux.bin                   les faces de chaque animal, l'os qui les tient, l'état où elles se dessinent
    src/commun/resources/data/heralisz_utils/zombies_28dec/animaux.json                    os, pose de repos, boîtes des morceaux, taille (lu des deux côtés)
Contrôle sans le jeu : apercu_animaux.py relit ces trois fichiers et dessine les animaux avec.

Une face se dessine si son morceau (tête, une des quatre pattes) est dans un des états de son masque : intact, à l'os, parti. Les morceaux
et leurs états sont ceux de animaux.py, jumeaux de fr.heralisz.utils.zombies.animaux.MorceauxAnimal.
"""
import gzip, json, pickle, struct, sys, time
from animaux import *
from moteur2 import _quads
from fabriquer import niveaux

MOD = RACINE / "modules/monde/src"
IMAGE = MOD / "client/resources/assets/heralisz_utils/textures/entity/zombies_28dec/animaux.png"
FACES = MOD / "client/resources/assets/heralisz_utils/zombies_28dec/animaux.bin"
FICHE = MOD / "commun/resources/data/heralisz_utils/zombies_28dec/animaux.json"
LARGEUR, HAUTEUR = 2048, 1024
LUEUR, PRES = 1, 2                                                  # drapeaux d'une face (comme les zombies)
TOUJOURS = 255                                                      # morceau d'une face qui ne dépend d'aucun état
# nom en jeu (fr.heralisz.utils.zombies.animaux.Espece), dans l'ordre de l'énumération : ne change jamais
ESPECES = [("CHEVRE", chevre), ("BOUC", bouc), ("MOUTON", mouton), ("GAZELLE", gazelle), ("CERF", cerf), ("CHIEN", chien), ("LOUP", loup), ("SANGLIER", sanglier), ("VACHE", vache)]


def cuit(i):
    nom, f = ESPECES[i]
    t = time.time()
    B, P, e0 = fabriquer(f)
    return nom, B, P, e0, dict(OS), round(time.time() - t, 1)


def ranger(images):
    """Range toutes les images (trois finesses chacune) dans la grande image : {id: [(x, y, w, h) x 3]}."""
    R = []
    for cle, img in images.items():
        for n, i in enumerate(niveaux(img)):
            R.append((cle, n, i))
    R.sort(key=lambda r: (-r[2].shape[0], -r[2].shape[1]))
    a, hz, plein, place = np.zeros((HAUTEUR, LARGEUR, 4), np.float32), np.zeros(LARGEUR, int), 0, {}
    for cle, n, i in R:
        h, w = i.shape[:2]
        ys = np.lib.stride_tricks.sliding_window_view(hz, w).max(1)
        x = int(np.argmin(ys)); y = int(ys[x])
        if y + h > HAUTEUR:
            raise SystemExit("la grande image des animaux est trop petite")
        a[y:y + h, x:x + w] = i
        hz[x:x + w] = y + h
        plein += h * w
        place.setdefault(cle, [None] * 3)[n] = (x, y, w, h)
    o = (np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)
    o[..., :3] = o[..., :3] // 4 * 4 + 2                              # 64 teintes par couleur : invisible, et le fichier pèse un tiers de moins
    o[o[..., 3] == 0] = 0
    return Image.fromarray(o, "RGBA"), place, plein / (LARGEUR * HAUTEUR), int(hz.max())


def uv(r):
    """Part de la grande image d'une face, à une finesse : (u0, v0, u1, v1), rentrée d'un cheveu pour ne jamais mordre sur la voisine."""
    x, y, w, h = r
    e = .02
    return ((x + e) / LARGEUR, (y + e) / HAUTEUR, (x + w - e) / LARGEUR, (y + h - e) / HAUTEUR)


def faces_de(B):
    """Les faces d'un animal dans le repère de leur os : (os, drapeaux, morceau, masque, coins, normale, image). La rotation propre d'une boîte
    (corne, oreille, queue) est déjà dedans. Une face dont l'image est vide n'est pas écrite."""
    Q = []
    for b in B:
        L = rot(*b.r)
        m, masque = getattr(b, "cond", None) or (TOUJOURS, 0)
        for f, O, Aa, Bb, N in _quads(b):
            if not b.faces & f:
                continue
            im = b.img[f]
            if not (im[..., 3] > .5).any():
                continue
            O = L @ (np.array(O, float) - b.piv) + b.piv
            Aa, Bb, N = L @ np.array(Aa, float), L @ np.array(Bb, float), L @ np.array(N, float)
            Q.append((ANIMES.index(b.os), (LUEUR if b.lueur else 0) | (0 if b.loin else PRES), m, masque, np.concatenate([O, O + Aa, O + Aa + Bb, O + Bb]), N, im))
    Q.sort(key=lambda q: q[0])
    return Q


def dessinee(q, e, loin=False):
    return not (loin and q[1] & PRES) and (q[2] == TOUJOURS or bool(q[3] >> etat_de(e, q[2]) & 1))


def boites_de(B):
    """Boîtes où une balle touche (sans la rotation propre : aucune de celles-là n'en a) : [os, morceau, x0, y0, z0, x1, y1, z1]."""
    out = []
    for b in B:
        if b.nom in ("tete", "museau"):
            m = TETE
        elif b.nom in ("corps", "cou"):
            m = CORPS
        elif b.nom in ("patte", "bas de patte"):
            m = 1 + PATTES.index(b.os[2:])
        else:
            continue
        x, y, z, w, h, d = b.b
        out.append([ANIMES.index(b.os), m] + [round(float(v), 3) for v in (x, y, z, x + w, y + h, z + d)])
    return out


if __name__ == "__main__":
    t0 = time.time()
    cache = TRAVAIL / "animaux_cuits.pkl"
    if "--garde" in sys.argv and cache.exists():
        cuits = pickle.load(open(cache, "rb"))
    else:
        cuits = {}
        for i in range(len(ESPECES)):
            nom, B, P, e0, os_, s = cuit(i)
            cuits[nom] = (B, P, e0, os_)
            print(f"  {nom:9s} {s} s", flush=True)
        pickle.dump(cuits, open(cache, "wb"))
    images, F = {}, {}
    for nom, _ in ESPECES:
        F[nom] = faces_de(cuits[nom][0])
        for q in F[nom]:
            images[id(q[6])] = q[6]
    grande, place, part, haut = ranger(images)
    for f in (IMAGE, FACES, FICHE):
        f.parent.mkdir(parents=True, exist_ok=True)
    grande.save(IMAGE, optimize=True)
    # ---- animaux.bin : entiers et réels « gros bout d'abord » (DataInputStream de Java), le tout compressé
    o = bytearray()
    o += struct.pack(">4siii", b"HZA1", LARGEUR, HAUTEUR, len(ESPECES))
    corps = {"os": ANIMES, "image": [LARGEUR, HAUTEUR], "especes": {}}
    lignes = []
    for nom, _ in ESPECES:
        B, P, e0, os_ = cuits[nom]
        Q = F[nom]
        b = nom.encode()
        o += struct.pack(">H", len(b)) + b + struct.pack(">ii", e0, len(Q))
        for (os_i, dr, m, masque, coins, N, im) in Q:
            n = N / max(np.linalg.norm(N), 1e-9)
            o += struct.pack(">BBBB", os_i, dr, m, masque) + struct.pack(">15f", *coins, *n)
            for r in place[id(im)]:
                o += struct.pack(">4f", *uv(r))
        OS.clear(); OS.update(os_)
        parents = [ANIMES.index(os_[n][0]) if os_[n][0] else -1 for n in ANIMES]
        corps.setdefault("parents", parents)
        assert corps["parents"] == parents
        pose = [[round(float(v), 4) for v in (tuple(P.get(n, (0, 0, 0))) + (0, 0, 0))[:6]] for n in ANIMES]
        # taille : le haut de la tête sans cornes ni bois, la longueur du corps ; yeux : le milieu de la tête
        S = surfaces([x for x in B if visible(x, e0)], P)
        ys = lambda noms: [v for s in S if s[6].nom in noms for v in (s[0][1], (s[0] + s[1])[1], (s[0] + s[2])[1], (s[0] + s[1] + s[2])[1])]
        haut_ = (SOL - min(ys(("tete", "corps", "cou")))) / 16
        yt = ys(("tete",))
        yeux = (SOL - (min(yt) + max(yt)) / 2) / 16
        long_ = next(x.b[5] for x in B if x.nom == "corps") / 16
        larg = float(np.clip(long_ * .75, .6, .9))
        tout = (SOL - min(v for s in S for v in (s[0][1], (s[0] + s[1])[1], (s[0] + s[2])[1], (s[0] + s[1] + s[2])[1]))) / 16
        # bas de chaque patte dans le repère de son os du bas (sabot posé), et bout du moignon dans celui du haut
        sabots = [round(float(next(x.b[1] + x.b[4] for x in B if x.nom == "bas de patte" and x.os == "ab" + p)), 3) for p in PATTES]
        moignons = [round(float(max(x.b[1] + x.b[4] for x in B if x.os == "ah" + p and getattr(x, "cond", (0, 0))[1] == M_PARTI)), 3) for p in PATTES]
        pres, loin_ = sum(dessinee(q, e0) for q in Q), sum(dessinee(q, e0, True) for q in Q)
        pire = max(sum(dessinee(q, e) for q in Q) for e in ([sum(k << (2 * m) for m in range(5)) for k in (INTACT, OS_NU, PARTI)] + [e0, e0 | OS_NU]))
        corps["especes"][nom] = {"etat0": e0, "taille": [round(larg, 2), round(float(haut_), 2)], "yeux": round(float(yeux), 2), "faces": [pres, loin_],
                                 "sabots": sabots, "moignons": moignons, "pose": pose, "pivots": [[round(float(v), 4) for v in os_[n][1]] for n in ANIMES], "boites": boites_de(B)}
        lignes.append(f"  {nom:9s} {pres:3d} faces de près, {loin_:3d} de loin (au pire {pire}) ; {len(Q)} écrites ; boîte {larg:.2f} x {haut_:.2f}, hauteur totale {tout:.2f}")
    FACES.write_bytes(gzip.compress(bytes(o), 9, mtime=0))
    FICHE.write_text(json.dumps(corps, ensure_ascii=False, separators=(",", ":")).replace('},"', '},\n"').replace('"especes":{', '"especes":{\n') + "\n", encoding="utf-8")
    print("\n".join(lignes))
    print(f"grande image {LARGEUR} x {HAUTEUR} remplie à {part:.0%} (hauteur utile {haut}), {IMAGE.stat().st_size // 1024} Ko ; animaux.bin {FACES.stat().st_size // 1024} Ko ; "
          f"animaux.json {FICHE.stat().st_size // 1024} Ko ; {round(time.time() - t0)} s")
