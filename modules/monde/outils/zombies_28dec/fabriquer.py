"""Écrit dans le mod la famille de zombies du 28/12 : 28 tenues, leurs blessures, une seule grande image.

    python modules/monde/outils/zombies_28dec/fabriquer.py            tout refaire (2 à 4 minutes)
    python modules/monde/outils/zombies_28dec/fabriquer.py --garde    reprendre les corps déjà cuits (dossier de travail), refaire découpe et fichiers

Fichiers écrits (jamais retouchés à la main) :
    src/client/resources/assets/heralisz_utils/textures/entity/zombies_28dec/zombies.png   toutes les faces, trois finesses (près, moyen, loin)
    src/client/resources/assets/heralisz_utils/zombies_28dec/faces.bin                     les faces de chaque tenue et leurs conditions (decoupe.py)
    src/commun/resources/data/heralisz_utils/zombies_28dec/corps.json                      os, poses, boîtes des 31 morceaux, protections (lu des deux côtés)
Contrôle sans le jeu : apercu.py relit ces trois fichiers et dessine les zombies avec.
"""
import gzip, json, pickle, struct, sys, time
from multiprocessing import Pool
from zones import *
import blessures
from decoupe import *

MOD = RACINE / "modules/monde/src"
IMAGE = MOD / "client/resources/assets/heralisz_utils/textures/entity/zombies_28dec/zombies.png"
FACES = MOD / "client/resources/assets/heralisz_utils/zombies_28dec/faces.bin"
CORPS = MOD / "commun/resources/data/heralisz_utils/zombies_28dec/corps.json"
LARGEUR, HAUTEUR = 4096, 1536
# nom en jeu (fr.heralisz.utils.zombies.ZombiesSurvie.Tenue) de chaque zombie des planches, dans l'ordre des planches
EN_JEU = {"casque_mil": "CASQUE"}
LIEUX = {"CÔTE ET RIVIÈRES": "cote", "DÉSERT": "desert", "ZONE RADIOACTIVE": "radioactif", "POLICE": "police", "ZONE MILITAIRE": "militaire", "PRISON": "prison", "GARDIENS": "gardiens",
         "FORÊT": "foret", "VILLE": "ville", "HÔPITAL": "hopital", "ATELIERS ET CHANTIERS": "chantier"}
TENUES = [(EN_JEU.get(f.__name__, f.__name__.upper()), f, nom, zone, prot) for zone, _, L in ZONES for nom, f, _, prot in L]


def cuit(i):
    """Un zombie des planches, posé au sol, ombres cuites (membres au repos)."""
    nom, f, *_ = TENUES[i]
    t = time.time()
    B, P = f()
    P = au_sol(B, P)
    cuire(B)
    return nom, B, P, round(time.time() - t, 1)


def niveaux(img):
    """La même image en trois finesses (8, 4 et 2 points par unité). Chaque point est plein ou vide, jamais entre les deux."""
    img = np.asarray(img, np.float32)[..., :4]
    a0 = (img[..., 3] > .5).astype(np.float32)
    out = [np.dstack([np.clip(img[..., :3], 0, 1) * a0[..., None], a0])]
    for k in (2, 4):
        h, w = a0.shape
        H, W = -(-h // k), -(-w // k)
        c = np.pad(out[0], ((0, H * k - h), (0, W * k - w), (0, 0)), mode="edge").reshape(H, k, W, k, 4)
        a = c[..., 3].mean((1, 3))
        rgb = c[..., :3].sum((1, 3)) / np.maximum(c[..., 3].sum((1, 3)), 1e-6)[..., None]     # couleurs déjà multipliées par l'opacité
        plein = (a >= .5).astype(np.float32)
        out.append(np.dstack([rgb * plein[..., None], plein]))
    return out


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
            raise SystemExit("la grande image est trop petite")
        a[y:y + h, x:x + w] = i
        hz[x:x + w] = y + h
        plein += h * w
        place.setdefault(cle, [None] * 3)[n] = (x, y, w, h)
    o = (np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)
    o[..., :3] = o[..., :3] // 4 * 4 + 2                              # 64 teintes par couleur : invisible, et le fichier pèse un tiers de moins
    o[o[..., 3] == 0] = 0
    return Image.fromarray(o, "RGBA"), place, plein / (LARGEUR * HAUTEUR), int(hz.max())


def uv(q, r):
    """Part de la grande image d'une face, à une finesse : (u0, v0, u1, v1), rentrée d'un cheveu pour ne jamais mordre sur la voisine."""
    x, y, w, h = r
    u0, v0, u1, v1 = q.rect
    e = .02
    su, sv = (e if u1 > u0 else -e), (e if v1 > v0 else -e)
    return ((x + u0 * w + su) / LARGEUR, (y + v0 * h + sv) / HAUTEUR, (x + u1 * w - su) / LARGEUR, (y + v1 * h - sv) / HAUTEUR)


if __name__ == "__main__":
    t0 = time.time()
    cache = TRAVAIL / "corps_cuits.pkl"
    if "--garde" in sys.argv and cache.exists():
        cuits = pickle.load(open(cache, "rb"))
    else:
        with Pool(4) as p:
            cuits = {}
            for nom, B, P, s in p.imap(cuit, range(len(TENUES))):
                cuits[nom] = (B, P)
                print(f"  {nom:12s} {faces(B):4d} faces  {s} s", flush=True)
        pickle.dump(cuits, open(cache, "wb"))
    C = blessures.communs()
    images, D = {}, {}
    for nom, f, titre, zone, prot in TENUES:
        B, P = cuits[nom]
        d = D[nom] = Decoupe(B, P, C, "casque" in prot, "gilet" in prot)
        d.Q.sort(key=lambda q: q.os)
        for q in d.Q:
            images[id(q.img)] = q.img
    # éclats de chair qui volent à l'impact (Debris, chez le joueur) : des bouts de trois images pleines, déjà dans la grande image
    eclats = [C["vif"][1], C["moignon"][0][1][2], C["cervelle"][1]]
    assert all(id(im) in images for im in eclats)
    grande, place, part, haut = ranger(images)
    IMAGE.parent.mkdir(parents=True, exist_ok=True); FACES.parent.mkdir(parents=True, exist_ok=True); CORPS.parent.mkdir(parents=True, exist_ok=True)
    grande.save(IMAGE, optimize=True)
    # ---- faces.bin : entiers et réels « gros bout d'abord » (DataInputStream de Java), le tout compressé
    o = bytearray()
    o += struct.pack(">4siii", b"HZZ2", LARGEUR, HAUTEUR, len(TENUES))
    corps = {"os": ANIMES, "parents": PARENTS, "morceaux": NOMS, "image": [LARGEUR, HAUTEUR],
             "eclats": [[x, y, x + w, y + h] for x, y, w, h in (place[id(im)][0] for im in eclats)], "tenues": {}}
    for nom, f, titre, zone, prot in TENUES:
        d = D[nom]
        b = nom.encode()
        o += struct.pack(">H", len(b)) + b + struct.pack(">qi", d.etat0, len(d.Q))
        for q in d.Q:
            coins = np.concatenate([q.O, q.O + q.A, q.O + q.A + q.B, q.O + q.B])
            n = q.N / max(np.linalg.norm(q.N), 1e-9)
            o += struct.pack(">BBB", q.os, q.dr, q.styles) + struct.pack(">15f", *coins, *n)
            for r in place[id(q.img)]:
                o += struct.pack(">4f", *uv(q, r))
            o += struct.pack(">4Q3i", q.zero, q.un, q.sauf, q.abime, q.zeroP, q.unP, q.abimeP)
        sem = []
        for c in "DG":
            p = [x for x in cuits[nom][0] if x.os == "pied" + c]
            sem.append(round(5. + max((x.b[1] + x.b[4] for x in p), default=0.), 3))
        corps["tenues"][nom] = {"lieu": LIEUX[zone], "casque": "casque" in prot, "gilet": "gilet" in prot, "coiffe": bool(d.coiffe), "etat0": str(d.etat0),
                                "pose": [[round(float(v), 4) for v in p] for p in d.pose], "pivots": [[round(float(v), 4) for v in p] for p in d.pivots],
                                "semelles": sem, "boites": [[int(b[0]), int(b[1])] + [float(v) for v in b[2:]] for b in d.boites]}
    FACES.write_bytes(gzip.compress(bytes(o), 9, mtime=0))
    CORPS.write_text(json.dumps(corps, ensure_ascii=False, separators=(",", ":")).replace('},"', '},\n"').replace('"tenues":{', '"tenues":{\n') + "\n", encoding="utf-8")
    au_repos = {nom: sum(q.visible(d.etat0, 0) for q in d.Q) for nom, d in D.items()}
    de_loin_ = {nom: sum(q.visible(de_loin(d.etat0, 2), 0, 0, 2) for q in d.Q) for nom, d in D.items()}
    print(f"{len(TENUES)} tenues, {sum(len(d.Q) for d in D.values())} faces écrites ; dessinées au repos : {min(au_repos.values())} à {max(au_repos.values())} de près, "
          f"{min(de_loin_.values())} à {max(de_loin_.values())} de loin")
    print(f"grande image {LARGEUR} x {HAUTEUR} remplie à {part:.0%} (hauteur utile {haut}), {IMAGE.stat().st_size // 1024} Ko ; faces.bin {FACES.stat().st_size // 1024} Ko ; "
          f"corps.json {CORPS.stat().st_size // 1024} Ko ; {round(time.time() - t0)} s")
