"""Ce qui disparaît, se troue ou change d'un coup dans un film tourné par le vrai jeu (outils/film_ile.py) : le défaut d'une demi-seconde qu'aucune photo ne montre.

    python outils/capture/changements_film.py arbres <dossier des plans .mp4> <carte_ile.zip> [--planche trous.jpg] [plans...]
        chaque arbre ou rocher modelé à cheval sur plusieurs morceaux de carte qui change de version (près, loin, horizon) pendant un plan. L'endroit à risque est calculé
        (carte, arbres.bin, règle de fr.heraliz.noyau.client.leger.Morceaux), puis MESURÉ dans la vidéo, image par image : si sa couleur fait un détour entre l'avant et
        l'après, l'arbre a perdu un morceau. 0 attendu ; sort en erreur sinon. Une minute environ pour le film entier.
    python outils/capture/changements_film.py tout <dossier des plans .mp4> [--planche changements.jpg] [plans...]
        n'importe quel objet : chaque carreau de l'image est cherché dans l'image d'avant ; montre ceux qu'on n'y retrouve pas, les plus forts d'abord. À regarder à l'œil :
        un objet proche qui en découvre un autre y sort aussi. Environ 15 secondes par plan.

Né le 24/12 : les arbres à cheval sur deux morceaux de carte perdaient un bout de tronc pendant une demi-seconde (une quinzaine bien visibles dans le film de l'île). Note
d'un trou : 12 à 114. Témoin, les mêmes arbres quand rien ne change : 22 notes sur 25 sous 10, la plus forte à 19 : regarder la planche avant de conclure.
Pas jugé : ce qu'un bloc ou un autre arbre cache à un moment du changement. « À VOIR » : plan coupé trop tôt, l'arbre a pu gagner du feuillage autant qu'en perdre.
Besoins : numpy, pillow, ffmpeg ; les plans filmés sont dans les artefacts des parties du workflow « Vrai jeu automatique »."""
import argparse
import json
import math
import re
import struct
import subprocess
import sys
import zipfile
import zlib
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

RACINE = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(RACINE / "outils"))
import film_ile as F  # noqa: E402

MONDE = RACINE / "modules/monde"
SEUILS, MARGE = (32, 72), 8                                             # ReglagesLegers (arbres_loin, arbres_horizon), Morceaux.MARGE
PENDANT, NOTE = 9, 10                                                   # images entre le seuil et le milieu du changement ; détour de couleur (sur 255) d'un trou
VISIBLE = 30                                                            # points d'écran : en dessous, l'œil n'y voit rien et la mesure ne vaut rien
VIDE = re.compile(r":((cave_|void_)?air|light|barrier|structure_void|arbre_.*)$")    # ce qui ne cache rien
L, H = F.TAILLE


# ------------------------------------------------------------------------------------------------ vidéo
def images(video, numeros):
    """{numéro: image RVB} de ces images du plan (0 : la première)."""
    ns = sorted({n for n in numeros if n >= 0})
    if not ns:
        return {}
    b = subprocess.run(["ffmpeg", "-v", "error", "-i", str(video), "-vf", "select='%s'" % "+".join("eq(n,%d)" % n for n in ns), "-vsync", "0", "-pix_fmt", "rgb24", "-f",
                        "rawvideo", "-"], check=True, stdout=subprocess.PIPE).stdout
    return {n: Image.frombytes("RGB", (L, H), b[i * L * H * 3:(i + 1) * L * H * 3]) for i, n in enumerate(ns) if len(b) >= (i + 1) * L * H * 3}


def flux(video):
    """(numéro, image RVB) de tout le plan, une à la fois."""
    f = subprocess.Popen(["ffmpeg", "-v", "error", "-i", str(video), "-pix_fmt", "rgb24", "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    n = 0
    while len(b := f.stdout.read(L * H * 3)) == L * H * 3:
        yield n, Image.frombytes("RGB", (L, H), b)
        n += 1
    f.wait()


def plans(dossier, voulus):
    clips = {f.stem: f for f in sorted(Path(dossier).rglob("*.mp4"))}    # tourné deux fois : le plus récent
    return [(p, clips[p["nom"]]) for p in F.PLANS if p["nom"] in clips and (not voulus or p["nom"] in voulus)]


def planche(cas, sortie, l=250, h=230):
    """cas : [(titre, [images])]."""
    n = max(len(i) for _, i in cas)
    o = Image.new("RGB", (2 * (n * l + 10), -(-len(cas) // 2) * (h + 18)))
    d = ImageDraw.Draw(o)
    for k, (titre, ims) in enumerate(cas):
        x, y = k % 2 * (n * l + 10), k // 2 * (h + 18)
        for i, im in enumerate(ims):
            o.paste(im.resize((l, h), Image.LANCZOS), (x + i * l, y + 18))
        d.text((x + 3, y + 3), titre, fill=(255, 255, 0))
    o.save(sortie, quality=88)
    print(sortie)


# ------------------------------------------------------------------------------------------------ arbres
def nbt(d):
    i = 0

    def mots():
        nonlocal i
        n = struct.unpack_from(">H", d, i)[0]
        i += 2 + n
        return d[i - n:i].decode("utf-8", "replace")

    def lire(t):
        nonlocal i
        if t in b"\1\2\3\4\5\6":
            f = " bhiqfd"[t]
            i += struct.calcsize(">" + f)
            return struct.unpack_from(">" + f, d, i - struct.calcsize(">" + f))[0]
        if t == 8:
            return mots()
        if t == 9:
            e, n = d[i], struct.unpack_from(">i", d, i + 1)[0]
            i += 5
            return [lire(e) for _ in range(n)]
        if t == 10:
            o = {}
            while True:
                e = d[i]
                i += 1
                if not e:
                    return o
                k = mots()
                o[k] = lire(e)
        n = struct.unpack_from(">i", d, i)[0] * {7: 1, 11: 4, 12: 8}[t]
        i += 4 + n
        return d[i - n:i]
    i = 1
    mots()
    return lire(d[0])


def pieds(archive, regions, x0, z0, x1, z1):
    """(modèle, orientation, x, y, z) du pied de chaque arbre ou rocher modelé du rectangle."""
    for cz in range(z0 >> 4, (z1 >> 4) + 1):
        for cx in range(x0 >> 4, (x1 >> 4) + 1):
            nom = regions.get((cx >> 5, cz >> 5))
            if nom is None:
                continue
            if isinstance(nom, str):
                regions[cx >> 5, cz >> 5] = nom = archive.read(nom)
            ou = (struct.unpack_from(">I", nom, ((cz & 31) * 32 + (cx & 31)) * 4)[0] >> 8) * 4096
            if not ou:
                continue
            for s in nbt(zlib.decompress(nom[ou + 5:ou + 4 + struct.unpack_from(">I", nom, ou)[0]]))["sections"]:
                pal = s.get("block_states", {}).get("palette", [])
                for k, e in enumerate(pal):
                    q = e.get("Properties", {})
                    if not e["Name"].startswith("heraliz_decors:arbre_") or q.get("case") != "0" or q.get("dizaine", "0") != "0":
                        continue
                    n = max(4, (len(pal) - 1).bit_length())
                    i, mots = np.arange(4096), np.frombuffer(s["block_states"]["data"], ">u8").astype(np.uint64)
                    a = mots[i // (64 // n)] >> (i % (64 // n) * n).astype(np.uint64) & np.uint64((1 << n) - 1)
                    for j in np.nonzero(a == k)[0]:
                        yield e["Name"][21:], q["facing"], cx * 16 + int(j & 15), s["Y"] * 16 + int(j >> 8), cz * 16 + int(j >> 4 & 15)


def modeles():
    """{modèle: [(case, [points des faces de près, de loin, d'horizon])]} : arbres.bin, en blocs depuis le coin du pied, tourné vers le nord."""
    b, i = (MONDE / "src/client/resources/assets/heraliz_decors/arbres.bin").read_bytes(), 4
    cases = {k: v["cases"] for k, v in json.loads((MONDE / "outils/rue/arbres_cases.json").read_text(encoding="utf-8")).items()}

    def court():
        nonlocal i
        i += 2
        return struct.unpack_from(">H", b, i - 2)[0]

    def mots():
        nonlocal i
        n = court()
        i += n
        return b[i - n:i].decode()
    for _ in range(court()):
        mots()
    pieces, total = {}, 0
    for _ in range(court()):
        nom, l = mots(), []
        for _ in range(court()):
            c = (court(), court(), court())
            l.append((total, c))
            total += sum(c)
        pieces[nom.split(":")[-1].replace("arbre_", "", 1)] = l
    f = np.frombuffer(b, np.uint8, total * 56, i + 4).reshape(total, 56)
    p = np.stack([np.frombuffer(f[:, 4 + 13 * k:10 + 13 * k].tobytes(), ">i2").reshape(-1, 3) for k in range(4)], 1) / 2048
    return {n: [(tuple(c), [p[d + sum(q[:v]):d + sum(q[:v + 1])] + np.array(c) for v in range(3)]) for c, (d, q) in zip(cases[n], l)] for n, l in pieces.items() if n in cases}


def tourner(p, vers):
    """Points du modèle (coin du pied en 0, 0, 0) tournés comme le bloc."""
    x, y, z = p[..., 0], p[..., 1], p[..., 2]
    return np.stack({"north": (x, y, z), "east": (1 - z, y, x), "south": (1 - x, y, 1 - z), "west": (z, y, 1 - x)}[vers], -1)


def ecran(q, p):
    """Points du monde vus par la caméra q : [colonne, ligne] dans l'image, et distance devant l'œil."""
    d, a, t = p - np.array(q[:3]), math.radians(q[F.LACET]), math.radians(q[F.TANGAGE])
    av, dr = -math.sin(a) * d[..., 0] + math.cos(a) * d[..., 2], -math.cos(a) * d[..., 0] - math.sin(a) * d[..., 2]
    ht, av = d[..., 1] * math.cos(t) + av * math.sin(t), av * math.cos(t) - d[..., 1] * math.sin(t)
    k = math.tan(math.radians(q[F.CHAMP]) / 2) * np.maximum(av, 0.1)
    return np.stack([L / 2 + H / 2 * dr / k, H / 2 * (1 - ht / k)], -1), av


def couvert(points, q, coin, taille):
    """Points d'écran couverts par ces faces, dans un cadre : tableau de vrai et faux."""
    im = Image.new("L", taille, 0)
    if len(points):
        bouts, av = ecran(q, points)
        d = ImageDraw.Draw(im)
        for f in bouts[av.min(1) > 0.5]:
            d.polygon([tuple(v - coin) for v in f], fill=1)
    return np.asarray(im) > 0


def visibles(c, instants, points, devant, ile, distance):
    """Lesquels de ces points du monde se voient à chacun de ces instants : dans l'image, sans bloc ni autre arbre devant."""
    ok = np.ones(len(points), bool)
    for n in instants:
        q = c[n]
        o, (e, av) = np.array(q[:3]), ecran(q, points)
        ok &= (av > 1) & (e > 3).all(1) & (e < np.array([L, H]) - 3).all(1)
        if not ok.any():
            return ok
        lo = e[ok].min(0).astype(int) - 1
        cache = couvert(devant, q, lo, tuple(int(v) for v in e[ok].max(0).astype(int) + 2 - lo))
        for i in np.nonzero(ok)[0]:
            x, y = (int(v) for v in e[i] - lo)
            r = points[i] - o
            d = np.linalg.norm(r)
            ok[i] = not cache[y, x] and all(VIDE.search(ile(*(math.floor(v) for v in o + r * s / d))) for s in np.arange(1, min(d, distance) - 4, 0.5))
    return ok


def risque(c, k, fin, faces, devant, ile, distance):
    """L'endroit à risque d'un arbre qui change à l'image k : ce que dessinent ses deux versions, mais ni le morceau du pied dans la plus lointaine, ni ceux des
    voisins dans la plus proche. En petits carreaux que rien ne cache pendant le changement ; None : rien à voir."""
    n = min(len(c) - 1, k + PENDANT)
    q, (pied_loin, tout_loin, voisins_pres, tout_pres) = c[n], faces
    bouts, av = ecran(q, tout_pres)
    if (av.min(1) <= 0.5).all():
        return None
    bouts = bouts[av.min(1) > 0.5]
    lo, hi = np.maximum(bouts.min((0, 1)) - 2, 0).astype(int), np.minimum(bouts.max((0, 1)) + 2, (L, H)).astype(int)
    if (hi - lo).min() < 6:
        return None
    vu = lambda p: couvert(p, q, lo, tuple(int(v) for v in hi - lo))  # noqa: E731
    trou = vu(tout_loin) & vu(tout_pres) & ~vu(pied_loin) & ~vu(voisins_pres)
    if trou.sum() < VISIBLE:
        return None
    pas, carreaux, points = max(6, int(math.sqrt(trou.sum()) / 6)), [], []
    a, t, e = math.radians(q[F.LACET]), math.radians(q[F.TANGAGE]), math.tan(math.radians(q[F.CHAMP]) / 2)
    for y in range(0, trou.shape[0], pas):
        for x in range(0, trou.shape[1], pas):
            m = trou[y:y + pas, x:x + pas]
            if m.sum() < 4:
                continue
            j, i = (int(v[len(v) // 2]) for v in np.nonzero(m))
            u, v = (lo[0] + x + i - L / 2) / (H / 2) * e, -(lo[1] + y + j - H / 2) / (H / 2) * e
            av, ht = math.cos(t) + v * math.sin(t), v * math.cos(t) - math.sin(t)
            r = np.array([-math.sin(a) * av - math.cos(a) * u, ht, math.cos(a) * av - math.sin(a) * u])
            carreaux.append((x, y, m))
            points.append(np.array(q[:3]) + r / math.hypot(r[0], r[2]) * distance)
    if carreaux:
        ok = visibles(c, sorted({*range(max(0, k - 3), fin, 3), n, fin}), np.array(points), devant, ile, distance)
        carreaux = [q for q, o in zip(carreaux, ok) if o]
    vus = int(sum(m.sum() for *_, m in carreaux))
    return dict(coin=lo, taille=hi - lo, pas=pas, carreaux=carreaux, image=n, points=vus, k=k, fin=fin, vues={}, decoupes={}) if vus >= VISIBLE else None


def arbres(dossier, carte, sortie, voulus, bavard=False):
    ile, archive, faits, cas, total, troues, voir = F.Ile(carte), zipfile.ZipFile(carte), modeles(), [], 0, 0, 0
    regions = dict(ile.regions)
    for p, video in plans(dossier, voulus):
        c = F.trajet(p)
        xs, zs, suivis = [q[0] for q in c], [q[2] for q in c], []
        autour = [a for a in pieds(archive, regions, int(min(xs)) - 100, int(min(zs)) - 100, int(max(xs)) + 100, int(max(zs)) + 100) if a[0] in faits]
        places = np.array([a[2:] for a in autour], float).reshape(-1, 3) + (0.5, 0, 0.5)
        for nom, vers, x, y, z in autour:
            pied, m = np.array([x, y, z]), faits[nom]
            morceaux = [tuple(int(v) >> 4 for v in np.floor(tourner(np.array(k) + 0.5, vers) + pied)) for k, _ in m]
            ici = [s == morceaux[0] for s in morceaux]
            if all(ici):
                continue                                                # tout dans un morceau : change d'un coup
            loin = [math.sqrt(sum(max(16 * s - o, 0, o - 16 * s - 16) ** 2 for s, o in zip(morceaux[0], q[:3]))) for q in c]
            n, libre = sum(loin[0] > s + MARGE / 2 for s in SEUILS), 0
            for k, d in enumerate(loin):
                nv = max([0] + [v + 1 for v, s in enumerate(SEUILS) if d > s + (MARGE if n < v + 1 else 0)]) if k >= libre else n
                if nv == n:
                    continue
                part = lambda v, qui: np.concatenate([np.zeros((0, 4, 3))] + [tourner(f[v], vers) + pied for (_, f), i in zip(m, ici) if i in qui])  # noqa: E731
                a, b, oeil = max(n, nv), min(n, nv), np.array(c[k][:3])
                g = math.hypot(x + 0.5 - oeil[0], z + 0.5 - oeil[2])
                # les autres arbres entre l'œil et lui, à moins de 12 blocs de la ligne de vue
                r, u = (places - oeil)[:, [0, 2]], (np.array([x + 0.5, z + 0.5]) - oeil[[0, 2]]) / g
                le_long, ecart = r @ u, np.abs(r @ np.array([-u[1], u[0]]))
                devant = [tourner(np.concatenate([f[0 if le_long[i] < SEUILS[0] else 1] for _, f in faits[autour[i][0]]]), autour[i][1]) + autour[i][2:]
                          for i in np.nonzero((le_long < g - 2) & (le_long > -4) & (ecart < 12))[0]]
                s = risque(c, k, min(len(c) - 1, k + (32 if nv < n else 66)), (part(a, (True,)), part(a, (True, False)), part(b, (False,)), part(b, (True, False))),
                           np.concatenate([np.zeros((0, 4, 3))] + devant), ile, g)
                if s:
                    s.update(nom=nom, pied=pied, seuil=SEUILS[a - 1], distance=g)
                    suivis.append(s)
                n, libre = nv, k + 16
        suivre(video, c, suivis)
        for s in suivis:
            total += 1
            note, image, sur = juger(s)
            titre = "%s im.%d %s pied %d %d %d, seuil %d, à %d blocs : %d points, note %.0f" % (p["nom"], image + 1, s["nom"], *s["pied"], s["seuil"], s["distance"],
                                                                                              s["points"], note)
            troues += note > NOTE and sur
            voir += note > NOTE and not sur
            if note > NOTE or bavard:
                print(("       " if note <= NOTE else "TROUÉ  " if sur else "À VOIR ") + titre, flush=True)
                cas.append((note, titre, [s["decoupes"][i] for i in (max(0, s["k"] - 3), image, s["fin"]) if i in s["decoupes"]]))
        print("%-22s %d arbres à risque à l'image" % (p["nom"], len(suivis)), flush=True)
    print("%d changements à risque, %d arbres troués, %d à voir (le plan s'arrête en plein changement)" % (total, troues, voir))
    if sortie and cas:
        planche([(t, i) for _, t, i in sorted(cas, key=lambda q: -q[0])[:60]], sortie)
    return 1 if troues else 0


def suivre(video, c, suivis):
    """Couleur moyenne de chaque carreau à risque, image par image, l'arbre toujours ramené à la même place."""
    for n, im in flux(video) if suivis else ():
        for s in suivis:
            if not max(0, s["k"] - 3) <= n <= s["fin"]:
                continue
            haut = np.array([[0.5, 0, 0.5], [0.5, 8, 0.5]]) + s["pied"]
            (b0, b1), (e0, e1) = ecran(c[s["image"]], haut)[0], ecran(c[n], haut)[0]
            z = np.linalg.norm(e1 - e0) / np.linalg.norm(b1 - b0)
            r = lambda v: tuple(e0 + (np.array(v, float) - b0) * z)  # noqa: E731
            v = np.asarray(im.transform(tuple(int(o) for o in s["taille"]), Image.EXTENT, r(s["coin"]) + r(s["coin"] + s["taille"]), Image.BILINEAR), np.float32)
            s["vues"][n] = np.stack([v[y:y + s["pas"], x:x + s["pas"]][m].mean(0) for x, y, m in s["carreaux"]])
            large = max(s["taille"]) * 1.25 + 30
            o = s["coin"] + s["taille"] / 2
            s["decoupes"][n] = im.crop([int(v) for v in r(o - large / 2) + r(o + large / 2)]).resize((250, 230), Image.LANCZOS)


def juger(s):
    """(note, image du pire, sûr) : la couleur fait-elle un détour entre l'avant et l'après, trois images de suite ? Nul si elle dérive avec la caméra, entier si l'arbre disparaît.
    Plan coupé avant la fin du changement : le plus gros saut d'une image à la suivante, comparé aux autres ; pas sûr, l'arbre a pu gagner du feuillage autant qu'en perdre."""
    ns, poids = sorted(s["vues"]), np.array([m.sum() for *_, m in s["carreaux"]], float)
    e = lambda a, b: float((np.abs(s["vues"][a] - s["vues"][b]).mean(1) * poids).sum() / poids.sum())  # noqa: E731
    if ns[-1] >= s["k"] + 22:
        d = [(e(n, ns[0]) + e(n, ns[-1]) - e(ns[0], ns[-1])) / 2 for n in ns]
        d = [min(d[i:i + 3]) for i in range(len(d) - 2)]
        i = int(np.argmax(d))
        return d[i], ns[i + 1], True
    d = [e(a, b) for a, b in zip(ns[1:], ns)] or [0]
    i = int(np.argmax(d))
    return d[i] - 2 * float(np.median(d)), ns[min(i + 1, len(ns) - 1)], False


# ------------------------------------------------------------------------------------------------ n'importe quoi
def tout(dossier, sortie, voulus):
    l, h, c, m, cas = 768, 432, 24, 14, []                              # image réduite, carreau, décalage cherché
    for p, video in plans(dossier, voulus):
        b = subprocess.run(["ffmpeg", "-v", "error", "-i", str(video), "-vf", "scale=%d:%d:flags=area,format=gray" % (l, h), "-f", "rawvideo", "-"], check=True,
                           stdout=subprocess.PIPE).stdout
        v = np.frombuffer(b, np.uint8).reshape(-1, h, l).astype(np.int16)
        ici, large = v[1:, ::2, ::2].copy(), np.pad(v[:-1], ((0, 0), (m, m), (m, m)), constant_values=2000)[:, ::2, ::2].copy()
        r = np.full((len(ici), h // c, l // c), 99.0, np.float32)
        for dy in range(m + 1):
            for dx in range(m + 1):
                e = np.abs(ici - large[:, dy:dy + h // 2, dx:dx + l // 2])
                np.minimum(r, np.add.reduceat(np.add.reduceat(e, range(0, h // 2, c // 2), 1, np.int32), range(0, l // 2, c // 2), 2) * (4 / c / c), out=r)
        autour = np.stack([np.median(np.concatenate([r[max(0, k - 5):k], r[k + 1:k + 6]]), axis=0) for k in range(len(r))])
        s = r - autour
        s[:, [0, -1]] = s[:, :, [0, -1]] = 0                            # bords : du neuf entre dans l'image
        gardes = []
        for q in np.argsort(-s.ravel())[:600]:
            k, j, i = (int(o) for o in np.unravel_index(q, s.shape))
            if s[k, j, i] < 5 or len(gardes) == 6:
                break
            if all(abs(k - a) > 3 or abs(j - d) > 2 or abs(i - e) > 2 for a, d, e, _ in gardes):
                gardes.append((k, j, i, float(s[k, j, i])))
        print("%-22s %s" % (p["nom"], ", ".join("%.0f à l'image %d (%d, %d)" % (x, k + 2, (i + 0.5) * c * L / l, (j + 0.5) * c * H / h) for k, j, i, x in gardes) or "rien"), flush=True)
        ims = images(video, [k + o for k, *_ in gardes for o in (0, 1, 2)])
        for k, j, i, x in gardes:
            x0, y0 = min(max(0, int((i + 0.5) * c * L / l) - 170), L - 340), min(max(0, int((j + 0.5) * c * H / h) - 156), H - 313)
            cas.append((x, "%s image %d : %.0f" % (p["nom"], k + 2, x), [ims[k + o].crop((x0, y0, x0 + 340, y0 + 313)) for o in (0, 1, 2) if k + o in ims]))
    if sortie and cas:
        planche([(t, i) for _, t, i in sorted(cas, key=lambda q: -q[0])[:60]], sortie)
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="quoi", required=True)
    for quoi in ("arbres", "tout"):
        s = sp.add_parser(quoi)
        s.add_argument("dossier")
        if quoi == "arbres":
            s.add_argument("carte")
        s.add_argument("plans", nargs="*")
        s.add_argument("--planche")
        s.add_argument("--bavard", action="store_true", help="montre aussi les endroits à risque où rien ne manque")
    a = ap.parse_args()
    return arbres(a.dossier, a.carte, a.planche, a.plans, a.bavard) if a.quoi == "arbres" else tout(a.dossier, a.planche, a.plans)


if __name__ == "__main__":
    sys.exit(main())
