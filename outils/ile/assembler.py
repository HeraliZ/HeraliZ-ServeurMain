"""Assemble l'île : terrain -> voies -> plateformes et bâtiments -> végétation -> blocs (image ou régions du jeu).

  python assembler.py verifier [fils]            construit une fois chaque bâtiment posé et dit ceux qui échouent (avant tout envoi, 1 à 2 minutes)
  python assembler.py plan                       prépare tout (terrain retouché, poses) dans cache/plan.pkl et sorties/poses.json, dit les défauts
  python assembler.py vue x z rayon sortie.jpg   vue en biais d'un endroit (--oeil "x,y,z,lacet,tangage" pour une vue de joueur, y relatif au sol si commence par +)
  python assembler.py regions [rx,rz ...]        écrit sorties/monde/region/*.mca (toutes, ou celles données)
"""
import importlib.util
import json
import os
import pickle
import shutil
import sys
import time
from pathlib import Path

import numpy as np
from numba import njit

ICI = Path(__file__).resolve().parent
sys.path[:0] = [str(ICI), str(ICI / "terrain"), str(ICI / "routes")]
import blocs as B  # noqa: E402
import monde as M  # noqa: E402
import niveaux  # noqa: E402
import butin_pieces  # noqa: E402
import enceinte  # noqa: E402
import epaves  # noqa: E402
import regles  # noqa: E402
import recycleurs  # noqa: E402
import plan as PLAN  # noqa: E402
import registre as R  # noqa: E402
from volume import CONT, OPP, cellule  # noqa: E402
from anciennes import greffer as GREFFE  # noqa: E402     villes reprises de l'ancienne carte (28/12)

DEMI = 2048
CACHE = ICI / "cache"
COMMUN = ICI / "cache"                                               # terrain décompressé : une seule copie pour tous les essais
SORTIES = ICI / "sorties"
ENTITES = json.loads((ICI / "donnees/entites_de_bloc.json").read_text())
VANILLE_BE = {"chest": "chest", "trapped_chest": "trapped_chest", "barrel": "barrel", "furnace": "furnace", "smoker": "smoker", "blast_furnace": "blast_furnace", "campfire": "campfire",
              "soul_campfire": "campfire", "lectern": "lectern", "bell": "bell", "brewing_stand": "brewing_stand", "hopper": "hopper", "dispenser": "dispenser", "dropper": "dropper",
              "beehive": "beehive", "bee_nest": "beehive", "jukebox": "jukebox", "daylight_detector": "daylight_detector", "comparator": "comparator", "enchanting_table": "enchanting_table",
              "ender_chest": "ender_chest", "decorated_pot": "decorated_pot", "chiseled_bookshelf": "chiseled_bookshelf"}


def module(f, nom=None):
    f = Path(f)
    if not f.exists():
        return None
    s = importlib.util.spec_from_file_location(nom or ("ile_" + f.stem), f)
    m = importlib.util.module_from_spec(s)
    sys.modules[s.name] = m
    s.loader.exec_module(m)
    return m


# ------------------------------------------------------------------------------------------------ hauteurs
def surface(T):
    """Hauteur du dessus du sol (y du haut de la dernière couche), en blocs."""
    return T["h"].astype(np.float32) + 1 + T["n"].astype(np.float32) / 8


def poser_surface(T, s, z, x):
    """Écrit une hauteur de dessus de sol en blocs pleins et huitièmes."""
    e = np.round(s * 8).astype(np.int32)
    T["h"][z, x] = e // 8 - 1
    T["n"][z, x] = e % 8


# ------------------------------------------------------------------------------------------------ préparation
LEGER = False                                                         # essais d'une ville (villes/_essai.py) : plan.pkl sans le terrain entier


def version_terrain():
    return int((ICI / "terrain/terrain.npz").stat().st_mtime * 1000)


def lire_terrain():
    """Terrain décompressé une seule fois (cache/terrain_<date>) et partagé entre les programmes : chacun ne garde en mémoire que les cases qu'il change."""
    src = ICI / "terrain/terrain.npz"
    d = COMMUN / ("terrain_%d" % version_terrain())
    if not d.exists():
        tmp = COMMUN / ("tmp_%d" % os.getpid())
        shutil.rmtree(tmp, ignore_errors=True)
        tmp.mkdir(parents=True)
        z = np.load(src)
        for k in z.files:
            np.save(tmp / (k + ".npy"), z[k])
        for v in COMMUN.glob("terrain_*"):
            shutil.rmtree(v, ignore_errors=True)                      # anciennes versions (un programme qui les lit encore garde ses données)
        try:
            tmp.rename(d)
        except OSError:
            shutil.rmtree(tmp, ignore_errors=True)                     # un autre programme l'a fait en même temps
    T = {f.stem: np.asarray(np.load(f, mmap_mode="c")) for f in d.glob("*.npy")}
    T["occupe"] = np.zeros(T["mat"].shape, np.uint8)
    return T


def definitions():
    """Blocs déclarés par les aides des équipes (arbres modelés, palmiers) : connus de blocs.py avant toute traduction."""
    for n in ("_palmiers", "_arbres3d"):
        try:
            importlib.import_module(n)
        except ImportError as e:
            print("[blocs] %s : %s" % (n, e))


def lire_villes():
    """[(fichier, VOIES, POSES)] de tous les villes/*.py ; un fichier cassé est signalé et sauté."""
    out = []
    for f in sorted((ICI / "villes").glob("*.py")):
        if f.name.startswith("_"):
            continue
        try:
            m = module(f, "ville_" + f.stem)
            out.append((f.stem, list(getattr(m, "VOIES", [])), list(getattr(m, "POSES", []))))
        except Exception as e:  # noqa: BLE001
            print("[villes] %s ne se charge pas : %s: %s" % (f.name, type(e).__name__, e))
    recycleurs.choisir(out)                                       # huit recycleurs de terrain, posés dans leur bâtiment
    return out


def depareilles():
    """Lieux dont les deux fichiers de calcul ne viennent pas du même passage : villes/_x.json (maisons, rues, objets) et villes/_x.npz (sols, clôtures, parcelles). Règle : villes/_urbain.py, depareille()."""
    u = sys.modules.get("_urbain")
    if u is None:
        return []
    return [e for e in (u.depareille(f.stem[1:]) for f in sorted((ICI / "villes").glob("_*.json"))) if e]


def zone_de(x, z):
    for q in PLAN.ZONES + PLAN.LIEUX + PLAN.HAMEAUX:
        if (x - q["x"]) ** 2 + (z - q["z"]) ** 2 < (q["r"] * 1.15) ** 2:
            return q["id"]
    return ""


_VOL = {}


def volume(nom, graine, quarts, opts=None):
    """Volume construit et tourné, gardé en mémoire."""
    k = (nom, graine, quarts % 4, json.dumps({a: b for a, b in (opts or {}).items() if a != "y"}, sort_keys=True))
    if k not in _VOL:
        v = R.construire(nom, graine, **{a: b for a, b in (opts or {}).items() if a not in ("y", "recycleur")})
        if (opts or {}).get("recycleur"):
            recycleurs.poser(v)
        if not nom.startswith("ancien_"):                                # bâtiments fabriqués : rien contre une porte, meubles dos au mur (29/12, regles.py)
            regles.degager(v)
            regles.adosser(v)
        regles.finir(v)                                                  # tout bâtiment : lits contre un mur, meubles emmurés, conteneurs entiers (29/12 au soir)
        butin_pieces.completer(v, k[:2] + k[3:])                         # une pièce meublée sans rien à fouiller : un de ses meubles s'ouvre
        enceinte.volume(v, R.TOUS[nom]["genre"])                         # grillage d'enceinte : trois blocs au moins (29/12)
        regles.soutenir(v.a, v.cave + 1)                                 # jamais de gravier ni de sable au-dessus du vide : une dalle dessous (29/12)
        _VOL[k] = v.tourne(quarts) if quarts % 4 else v
        if len(_VOL) > 60:
            _VOL.pop(next(iter(_VOL)))
    return _VOL[k]


def plateforme(T, P):
    """Aplanit sous un bâtiment et raccorde en pente douce autour ; note la place prise."""
    s = surface(T)
    H, W = s.shape
    for p in P:
        x0, z0, l, d = p["x"] + DEMI, p["z"] + DEMI, p["l"], p["p"]
        sol = p["sol"]
        a, b, c, e = max(0, z0 - 9), min(H, z0 + d + 9), max(0, x0 - 9), min(W, x0 + l + 9)
        if b <= a or e <= c:
            continue
        zz, xx = np.mgrid[a:b, c:e]
        dist = np.hypot(np.maximum(np.maximum(z0 - zz, zz - (z0 + d - 1)), 0), np.maximum(np.maximum(x0 - xx, xx - (x0 + l - 1)), 0))
        occ = T["occupe"][a:b, c:e]
        if sol == "":
            cible = p["y"] + 1.0
            loc = s[a:b, c:e]
            r = np.clip(np.abs(loc - cible) * 1.6 + 2, 3, 8)
            t = np.clip((dist - 1) / r, 0, 1)
            t = t * t * (3 - 2 * t)
            neuf = np.where(dist <= 1, cible, cible + (loc - cible) * t)
            m = ((occ == 0) | (occ == 3) | ((dist == 0) & (occ != 1) & (occ != 2))) & (dist <= 9)
            sec = T["eau"][a:b, c:e] < 0
            m &= sec | (dist <= 1)
            z, x = zz[m], xx[m]
            poser_surface(T, neuf[m], z, x)
            s[z, x] = neuf[m]
            T["eau"][z, x] = np.where(T["eau"][z, x] > T["h"][z, x], T["eau"][z, x], -99)
        if sol in ("", "enterre", "pilotis", "eau"):
            occ[(dist <= 1.5) & ((occ == 0) | (occ == 3))] = 9
            occ[(dist <= 3.5) & (occ == 0)] = 8                      # pas d'arbre contre un mur
    return T


def preparer():
    t0 = time.time()
    R.charger()
    T = lire_terrain()
    GREFFE.terrain(T)                                                 # sous les villes reprises de l'ancienne carte : leur sol d'origine, raccordé autour
    villes = GREFFE.composer(lire_villes())                           # villes reprises : leurs raccords et le bâtiment de leur salle à carte ; hameaux remplacés : plus rien de neuf
    sys.path.insert(0, str(ICI / "villes"))
    import _anciens as ANCIENS                                        # lieux écrits à la main : un ancien bâtiment du même genre dans l'emprise de chaque bâtiment fabriqué (29/12)
    villes = ANCIENS.zones(villes, R)
    if not LEGER:                                                     # maisons d'un plan avec les jardins d'un autre (24/12) : on s'arrête avant tout calcul
        pb = depareilles()
        if pb:
            time.sleep(3)                                             # une ville était peut-être en train d'être réécrite
            pb = depareilles()
        if pb:
            print("LIEUX DÉPAREILLÉS (%d) :\n  - " % len(pb) + "\n  - ".join(pb))
            if not os.environ.get("HZ_INCOMPLET"):
                raise SystemExit("île incohérente : relancer le calcul de ces lieux, ou HZ_INCOMPLET=1 pour un essai")
    voies = [dict(v, ville=n) for n, l, _ in villes for v in l]
    extra = []
    ap = module(ICI / "routes/appliquer.py", "ile_appliquer")
    if ap:
        res = json.loads((ICI / "routes/reseau.json").read_text()) if (ICI / "routes/reseau.json").exists() else {}
        T, extra = ap.appliquer(T, {"general": res, "villes": voies, "presentes": [n for n, _, _ in villes]})
        import eau_sure                                                  # terrain/eau_sure.py : sous un départ de pont, la rive rabotée se remplit de l'eau d'à côté
        eau_sure.combler(T, etape="après les routes")
    GREFFE.terrain(T, apres=True)
    s = surface(T)
    poses, avis, murs = [], [], {}
    for ville, _, l in villes:
        for q in l:
            nom, graine, x, z, quarts = q[:5]
            opts = q[5] if len(q) > 5 else {}
            b = R.TOUS.get(nom)
            if b is None:
                avis.append("%s : bâtiment inconnu %s" % (ville, nom))
                continue
            L, _, D = b["taille"]
            if quarts % 2:
                L, D = D, L
            x, z = int(x), int(z)
            if ville != "gares" and GREFFE.pris(x, z, L, D):
                avis.append("%s : %s (%d, %d) laisse la place à l'ancienne ville de %s" % (ville, nom, x, z, GREFFE.pris(x, z, L, D)))
                continue
            if not (0 <= x + DEMI and x + DEMI + L <= 4096 and 0 <= z + DEMI and z + DEMI + D <= 4096):
                avis.append("%s : %s hors de l'île (%d, %d)" % (ville, nom, x, z))
                continue
            try:
                v = volume(nom, graine, quarts, opts)
            except Exception as e:  # noqa: BLE001
                avis.append("%s : %s ne se construit pas : %s: %s" % (ville, nom, type(e).__name__, e))
                continue
            y = opts.get("y")
            if y is None:
                y = hauteur_auto(T, s, v, x, z, L, D)
            if nom.startswith("ancien_"):                           # son emprise compte le débord du toit : seuls ses murs peuvent gêner une voie
                murs[len(poses)] = (v.a[v.cave:v.cave + 3] > 1).any(0)
            poses.append(dict(nom=nom, graine=graine, x=x, y=int(y), z=z, quarts=quarts % 4, opts=opts, l=L, p=D, cave=v.cave, h=v.h, ville=ville, sol=v.notes.get("sol", ""), genre=b["genre"]))
    # chevauchements
    occ = np.zeros((4096, 4096), np.int32)
    sur_voie = set()
    for i, p in enumerate(poses):
        r = occ[p["z"] + DEMI:p["z"] + DEMI + p["p"], p["x"] + DEMI:p["x"] + DEMI + p["l"]]
        for j in np.unique(r[r > 0]):
            q = poses[j - 1]
            n = int((r == j).sum())
            if n > 6 and "chevauche" not in p["opts"]:
                avis.append("%s : %s (%d, %d) chevauche %s (%d, %d) sur %d blocs" % (p["ville"], p["nom"], p["x"], p["z"], q["nom"], q["x"], q["z"], n))
        r[...] = i + 1
        rv = T["occupe"][p["z"] + DEMI:p["z"] + DEMI + p["p"], p["x"] + DEMI:p["x"] + DEMI + p["l"]]
        n = int((np.isin(rv, (1, 2, 4)) & murs.get(i, True)).sum())  # chaussée, trottoir, voie ferrée (3 : talus, libre)
        if n > 4 and not p["sol"] and "route" not in p["opts"]:
            if GREFFE.VILLES and p["ville"] in GREFFE.PETITS:        # une petite scène ne reste jamais en travers d'une rue ou d'un raccord d'une ville reprise
                sur_voie.add(i)
                avis.append("%s : %s (%d, %d) laisse la place à une rue d'une ancienne ville (%d blocs)" % (p["ville"], p["nom"], p["x"], p["z"], n))
            else:
                avis.append("%s : %s (%d, %d) mord sur une voie (%d blocs)" % (p["ville"], p["nom"], p["x"], p["z"], n))
    poses = [p for i, p in enumerate(poses) if i not in sur_voie]
    plateforme(T, poses)
    # aménagements d'une ville (jardins, clôtures, places, mobilier de rue), posés sur le sol final : villes/<nom>.py : amenager(T, poses) -> (points [n, 4], loot)
    pj = []
    for ville, _, _ in villes:
        m = sys.modules.get("ville_" + ville)
        if m is not None and hasattr(m, "amenager") and not GREFFE.reprise(ville):
            try:
                pts, loot = m.amenager(T, [p for p in poses if p["ville"] == ville])
                extra = np.concatenate([np.asarray(extra, np.int64).reshape(-1, 4), np.asarray(pts, np.int64).reshape(-1, 4)])
                pj.append({"nom": "amenagement_" + ville, "x": 0, "y": 0, "z": 0, "quarts": 0, "zone": ville, "ville": ville, "genre": "petit", "taille": [0, 0, 0, 0],
                           "loot": [[int(a), int(b), int(c), n] for a, b, c, n in loot], "notes": {}})
            except Exception as e:  # noqa: BLE001
                avis.append("%s : amenager : %s: %s" % (ville, type(e).__name__, e))
    if ap:                                                               # sûreté : plus aucune colonne d'air sous le niveau de l'eau, quel que soit le programme qui a creusé
        eau_sure.combler(T, etape="tout posé", poses=poses, volume=volume)
    if len(extra):                                                       # le mobilier à fouiller passe après le lierre et les volets : jamais recouvert
        extra = np.asarray(extra, np.int64).reshape(-1, 4)
        q = loot_()[extra[:, 3]]
        extra = np.concatenate([extra[~q], extra[q]])
    if not LEGER:                                                     # grands murs droits qui se voient d'une route ou d'un lieu : falaises naturelles, une fois tout posé (terrain/murs.py)
        import murs
        extra = np.concatenate([murs.habiller(T, poses, extra, volume), np.asarray(extra, np.int64).reshape(-1, 4)])
    SORTIES.mkdir(exist_ok=True)
    cour = None
    if not LEGER:                                                     # arbres coupés net au bord d'un volume : couronnes complétées en tout dernier (terrain/couronnes.py)
        import couronnes
        cour = couronnes.Releve(T, extra, module(ICI / "terrain/vegetation.py", "ile_vegetation"))
    GREFFE.recentrer()                                                # le plan suit les villes reprises : lieu de chaque pose, niveaux du butin, puis jeu.py
    petites = []                                                      # petites épaves d'une case écrites par les bâtiments (29/12 : epaves.py)
    for i_, p in enumerate(poses):
        v = volume(p["nom"], p["graine"], p["quarts"], p["opts"])
        petites += [(a + p["x"], b + p["y"], c + p["z"]) for a, b, c in epaves.chercher(v.a, v.cave)]
        if cour:
            cour.voir(i_, p, v)
        pj.append({"nom": p["nom"], "x": p["x"], "y": p["y"], "z": p["z"], "quarts": p["quarts"], "zone": zone_de(p["x"] + p["l"] // 2, p["z"] + p["p"] // 2), "ville": p["ville"], "genre": p["genre"],
                   "taille": [p["l"], p["h"], p["p"], p["cave"]], "loot": [[x + p["x"], y + p["y"], z + p["z"], n] for x, y, z, n in v.loot], "notes": v.notes})
    for e in pj:                                                      # le bâtiment de la salle à carte d'une ville reprise, reposé à son bord, est de cette ville
        if GREFFE.SALLES.get(e["ville"]) == e["nom"] and GREFFE.reprise(e["ville"]):
            e["zone"] = GREFFE._lieu(e["ville"])
    greffes = GREFFE.blocs()
    pj += GREFFE.butin()
    montee = [] if LEGER else niveaux.monter(pj, T)                      # quelques meubles passent de T2 à T3 et de T3 à T4 (surprises des petits lieux comprises)
    (SORTIES / "poses.json").write_text(json.dumps(pj, ensure_ascii=False))
    cour = cour.finir(poses, zone, extra) if cour else np.zeros((0, 4), np.int64)
    d = {"poses": poses, "extra": extra, "couronnes": cour, "greffes": greffes, "montee": montee}
    if len(extra):
        petites += [tuple(int(k) for k in q[:3]) for q in extra[epaves.tables()[0][extra[:, 3]]]]
    hameaux = {h["id"] for h in PLAN.HAMEAUX}
    fourrieres = [p for p in poses if "fourriere" in p["nom"] or "parking" in p["nom"]]
    rateliers = [p for p in poses if p["nom"] in ("casse_ratelier", "casse_presse")]

    def lieu_epave(x, z):                                             # où l'on est, pour le choix du véhicule (epaves.py)
        q = zone_de(x, z)
        if q == "casse":                                              # sur un râtelier ou dans la presse : jamais une voiture à fouiller (on n'y monte pas)
            return "ratelier" if any(p["x"] <= x < p["x"] + p["l"] and p["z"] <= z < p["z"] + p["p"] for p in rateliers) else "casse"
        if any(p["x"] <= x < p["x"] + p["l"] and p["z"] <= z < p["z"] + p["p"] for p in fourrieres):
            return "parking"
        return "campagne" if not q or q in hameaux else "ville"
    d["epaves"], bilan = epaves.remplacer(dict(d, T=T), zone, petites, lieu_epave)   # plus aucune épave d'une case : un véhicule pleine taille s'il a sa place, sinon rien
    print("épaves : %d petites, %d remplacées par un véhicule pleine taille (%s ; %d tournées, %d descendues), %d retirées faute de place%s" % (
        bilan["petites"], bilan["remplacees"], ", ".join("%s %d" % q for q in sorted(bilan["familles"].items(), key=lambda q: -q[1])), bilan["tournees"], bilan["descendues"],
        len(bilan["retirees"]), "".join(" (%d, %d, %d)" % q for q in bilan["retirees"][:40])), flush=True)
    if bilan["fouilles"]:                                             # voitures à fouiller des casses et fourrières : du butin de rue, compté par jeu.py
        par = {}
        for x, y, z, n in bilan["fouilles"]:
            par.setdefault(zone_de(x, z) or "campagne", []).append([int(x), int(y), int(z), n])
        for q, l in sorted(par.items()):
            pj.append({"nom": "amenagement_epaves_" + q, "x": 0, "y": 0, "z": 0, "quarts": 0, "zone": q, "ville": q, "genre": "petit", "taille": [0, 0, 0, 0], "loot": l, "notes": {}})
        (SORTIES / "poses.json").write_text(json.dumps(pj, ensure_ascii=False))
        print("épaves : %d voitures à fouiller ajoutées (%s)" % (len(bilan["fouilles"]), ", ".join("%s %d" % (q, len(l)) for q, l in sorted(par.items()))), flush=True)
    marches = regles.seuils(dict(d, T=T), zone)              # marche d'accès là où la rue passe plus haut que le seuil d'un ancien bâtiment
    if len(marches):
        d["epaves"] = np.concatenate([d["epaves"], marches])          # même calque « posé en tout dernier » que les épaves
        print("seuils : %d retouches devant les portes des anciens bâtiments" % len(marches), flush=True)
    d["noms"] = list(B.NOMS)
    if LEGER:                                                         # essai d'une ville : seulement les cases changées du terrain (3 Mo au lieu de 170)
        base = lire_terrain()
        d["cases"] = {k: (lambda q: (q.astype(np.uint32), np.ravel(T[k])[q]))(np.flatnonzero(T[k] != base[k])) for k in base}
        d["terrain"] = version_terrain()
    else:
        d["T"] = T
    tmp = CACHE / ("plan_%d.tmp" % os.getpid())
    with open(tmp, "wb") as f:
        pickle.dump(d, f, 4)
    tmp.replace(CACHE / "plan.pkl")
    (SORTIES / "avis.txt").write_text("\n".join(avis))
    print("%d voies, %d bâtiments, %d conteneurs, %d avis (sorties/avis.txt), %.0f s" % (len(voies), len(poses), sum(len(p["loot"]) for p in pj), len(avis), time.time() - t0))
    graves = [a for a in avis if " ne se construit pas " in a or " : bâtiment inconnu " in a or " : amenager : " in a]
    if graves:                                                       # un lieu entier manquerait sur l'île, sans rien dire (24/12 : deux bunkers et la mine)
        print("LIEUX MANQUANTS (%d) :\n  - " % len(graves) + "\n  - ".join(graves))
        if os.environ.get("CI") and not os.environ.get("HZ_INCOMPLET"):
            raise SystemExit("île incomplète : corriger, ou HZ_INCOMPLET=1 pour un essai")
    for a in avis[:15]:
        print("  -", a)


def hauteur_auto(T, s, v, x, z, L, D):
    """Hauteur du plancher : celle de la voie devant l'entrée si elle est à moins de 9 blocs, sinon la médiane du terrain sous le bâtiment."""
    from volume import VEC
    for e in sorted(v.notes.get("entrees", []), key=lambda e: not e.get("principale", True)):
        px, _, pz = e["p"]
        dx, dz = VEC[e.get("face", "south")]
        for k in range(1, 10):
            a, b = z + pz + dz * k + DEMI, x + px + dx * k + DEMI
            if 0 <= a < 4096 and 0 <= b < 4096 and T["occupe"][a, b] in (1, 2):
                return int(np.floor(s[a, b] + 0.3)) - 1
        if e.get("principale", True):
            if v.notes.get("ancien"):                                   # ancien bâtiment loin de la voie : de plain-pied avec le sol devant sa porte
                c = [s[z + pz + dz * k + DEMI, x + px + dx * k + DEMI] for k in (2, 3, 4) if 0 <= z + pz + dz * k + DEMI < 4096 and 0 <= x + px + dx * k + DEMI < 4096]
                if c:                                                   # jamais plus bas que ce sol : on ne descend pas une marche pour entrer
                    return int(np.ceil(max(c) - 0.15)) - 1
            break
    r = s[max(0, z + DEMI):z + DEMI + D, max(0, x + DEMI):x + DEMI + L]
    return int(np.floor(np.median(r) + 0.3)) - 1


# ------------------------------------------------------------------------------------------------ blocs
@njit(cache=True)
def _hachage(x, z, g):
    v = np.uint32(x * 374761393 + z * 668265263 + g * 2246822519)
    v = np.uint32((v ^ (v >> np.uint32(13))) * np.uint32(1274126177))
    return ((v ^ (v >> np.uint32(16))) & np.uint32(0xFFFF)) / 65536.0


COUCHES_PLEINES = True       # vérifiées sur le serveur d'essai le 24/12 (faces, lumière, plantes, bases) : plus de côté sombre sur les pentes douces


@njit(cache=True)
def _colonnes(A, h, n, eau, mat, x0, z0, surf, part, nsurf, sous, ep, couche, pierre, ardoise, roc, eau_id):
    H, D, L = A.shape
    for j in range(D):
        for i in range(L):
            m, a = mat[j, i], h[j, i] + 64
            if a < 1:
                a = 1
            u = _hachage(i + x0, j + z0, 7)
            k, c = 0, 0.0
            while k < nsurf[m] - 1:
                c += part[m, k]
                if u < c:
                    break
                k += 1
            A[0, j, i] = roc
            e = ep[m]
            for y in range(1, min(a, H - 1) + 1):
                p = a - y
                if p == 0:
                    A[y, j, i] = sous[m, 0] if (n[j, i] > 0 or eau[j, i] > h[j, i]) and nsurf[m] > 0 and sous[m, 0] > 0 and couche[m, 1] > 0 else surf[m, k]
                elif p <= e:
                    A[y, j, i] = sous[m, 0] if p <= (e + 1) // 2 or sous[m, 1] == 0 else sous[m, 1]
                elif y < 64:
                    A[y, j, i] = ardoise
                else:
                    A[y, j, i] = pierre
            if eau[j, i] > h[j, i]:
                for y in range(a + 1, min(eau[j, i] + 64, H - 1) + 1):
                    A[y, j, i] = eau_id
            elif n[j, i] > 0 and a + 1 < H:
                A[a + 1, j, i] = couche[m, n[j, i]]
            # pente douce : un bloc plein dont un côté est à l'air devient la couche pleine de la même matière (ses côtés n'ont pas d'ombre, plus de damier) ;
            # paroi de 3 blocs et plus : la roche reste, ombrée ; voies (codes 40 et plus) : rien ne change
            if COUCHES_PLEINES and m < 40 and couche[m, 8] > 0:
                bas = h[j, i]
                for q in range(4):
                    jj, ii = j + (q == 0) - (q == 1), i + (q == 2) - (q == 3)
                    if 0 <= jj < D and 0 <= ii < L:
                        bas = min(bas, h[jj, ii] if eau[j, i] > h[j, i] else max(h[jj, ii], eau[jj, ii]))        # au fond de l'eau aussi (elle est transparente)
                if h[j, i] - bas < 3 or ep[m] < 6:                               # sol meuble (herbe, sable, neige…) : lissé même sur une marche plus haute
                    for y in range(max(1, bas + 65), min(a, H - 1) + 1):
                        A[y, j, i] = couche[m, 8]


_MAT = None


def tables_matieres():
    global _MAT
    if _MAT is None:
        mm = module(ICI / "terrain/matieres.py", "ile_matieres")
        mr = module(ICI / "routes/matieres_routes.py", "ile_matieres_routes")
        if mr:                                                      # voies : codes 40 et plus
            mm.MATIERES.update(mr.MATIERES)
        K = max(mm.MATIERES) + 1
        surf, part, ns = np.zeros((K, 6), np.uint16), np.zeros((K, 6)), np.zeros(K, np.int64)
        sous, ep, couche = np.zeros((K, 2), np.uint16), np.zeros(K, np.int64), np.zeros((K, 9), np.uint16)
        for k, (_, su, so, e, co) in mm.MATIERES.items():
            for i, (b, q) in enumerate(su):
                surf[k, i], part[k, i] = B.ID(b), q
            ns[k], ep[k] = len(su), e
            for i, b in enumerate(so[:2]):
                sous[k, i] = B.ID(b)
            if co:
                for i in range(1, 9):
                    couche[k, i] = B.ID(co + ("[layers=%d]" if co.endswith(":snow") else "[niveau=%d]") % i)
        _MAT = (surf, part, ns, sous, ep, couche), mm
    return _MAT


_VEG = False
_LOOT = np.zeros(0, bool)


def loot_():
    """Par identifiant de bloc : est-ce un conteneur à fouiller ?"""
    global _LOOT
    if len(_LOOT) != len(B.NOMS):
        _LOOT = np.array([bool(n) and n.startswith("heraliz_loot:") for n in B.NOMS], bool)
    return _LOOT


def zone(P, x0, z0, L, D, vegetation=True, anciens=None):
    """Blocs [384, D, L] du rectangle (x0, z0), et entités de bloc {(x, y, z): données}."""
    global _VEG
    T = P["T"]
    A = np.zeros((384, D, L), np.uint16)
    # terrain, avec la mer autour de l'île
    a, b, c, d = z0 + DEMI, z0 + DEMI + D, x0 + DEMI, x0 + DEMI + L
    def coupe(t, vide):
        r = np.full((D, L), vide, t.dtype)
        u, v, w, q = max(0, a), min(4096, b), max(0, c), min(4096, d)
        if u < v and w < q:
            r[u - a:v - a, w - c:q - c] = t[u:v, w:q]
        return r
    (surf, part, ns, sous, ep, couche), mm = tables_matieres()
    h, n, eau, mat = coupe(T["h"], 26), coupe(T["n"], 0), coupe(T["eau"], PLAN.MER), coupe(T["mat"], mm.SABLE)
    _colonnes(A, h.astype(np.int64), n.astype(np.int64), eau.astype(np.int64), mat.astype(np.int64), x0, z0, surf, part, ns, sous, ep, couche, B.ID("stone"), B.ID("deepslate"),
              B.ID("bedrock"), B.ID("water"))
    be = {}

    def points(pts):
        pts = np.asarray(pts)
        if len(pts) == 0:
            return
        m = (pts[:, 0] >= x0) & (pts[:, 0] < x0 + L) & (pts[:, 2] >= z0) & (pts[:, 2] < z0 + D) & (pts[:, 1] >= -64) & (pts[:, 1] < 320)
        q = pts[m]
        A[q[:, 1] + 64, q[:, 2] - z0, q[:, 0] - x0] = q[:, 3]
    if vegetation:                                                   # arbres et herbes d'abord : voies, jardins et bâtiments gardent la priorité
        if _VEG is False:
            _VEG = module(ICI / "terrain/vegetation.py", "ile_vegetation")
        if _VEG and hasattr(_VEG, "planter"):
            points(_VEG.planter(T, x0, z0, L, D))
    if len(P.get("extra", ())):
        points(P["extra"])
    for p in P["poses"]:
        if p["x"] >= x0 + L or p["x"] + p["l"] <= x0 or p["z"] >= z0 + D or p["z"] + p["p"] <= z0:
            continue
        v = volume(p["nom"], p["graine"], p["quarts"], p["opts"])
        u0, u1, w0, w1 = max(x0, p["x"]), min(x0 + L, p["x"] + v.l), max(z0, p["z"]), min(z0 + D, p["z"] + v.p)
        y0, y1 = max(-63, p["y"] - v.cave), min(319, p["y"] + v.h - 1)
        s = v.a[y0 - p["y"] + v.cave:y1 - p["y"] + v.cave + 1, w0 - p["z"]:w1 - p["z"], u0 - p["x"]:u1 - p["x"]]
        r = A[y0 + 64:y1 + 65, w0 - z0:w1 - z0, u0 - x0:u1 - x0]
        q = loot_()                                                  # un conteneur déjà posé n'est jamais recouvert par du lierre ou un décor posé ensuite
        r[...] = np.where((s != 0) & ~(q[r] & ~q[s]), s, r)
        for (x, y, z), d in v.donnees.items():
            X, Y, Z = x + p["x"], y + p["y"], z + p["z"]
            if x0 <= X < x0 + L and z0 <= Z < z0 + D:
                d = dict(d)
                if "ControllerRel" in d:
                    q = d.pop("ControllerRel")
                    d["ControllerPos"] = {"X": X + q[0], "Y": Y + q[1], "Z": Z + q[2]}
                be[(X, Y, Z)] = {k: (M.Octet(w) if k in ("state", "locked") else w) for k, w in d.items()}
    for g in P.get("greffes", {}).values():                           # villes de l'ancienne carte, bloc pour bloc, par-dessus tout
        points(g)
    if anciens is not None and P.get("greffes"):                     # pour la dernière passe (asseoir.py) : ces cases-là viennent de l'ancienne carte
        m = np.zeros(A.shape, bool)
        for g in P["greffes"].values():
            q = g[(g[:, 0] >= x0) & (g[:, 0] < x0 + L) & (g[:, 2] >= z0) & (g[:, 2] < z0 + D) & (g[:, 1] >= -64) & (g[:, 1] < 320)]
            m[q[:, 1] + 64, q[:, 2] - z0, q[:, 0] - x0] = True
        if m.any():
            anciens.append(m)
    points(P.get("couronnes", ()))                                   # en dernier : cases de couronne qui manquaient (24/12)
    points(P.get("epaves", ()))                                      # épaves pleine taille à la place des épaves d'une case (29/12)
    niveaux.poser(A, x0, z0, P.get("montee", ()))
    return A, be


def entites(A, be, x0, z0):
    """Ajoute les entités de bloc indispensables (lits, lampes du casino, animés…)."""
    for i in np.unique(A):
        i = int(i)
        if i < 2:
            continue
        n = B.base(i)
        t = None
        if n in ENTITES:
            t = ENTITES[n]["id"]
        elif n.startswith("heralizcasino:") and not n.endswith("machine_part") and "lit" in B.DEFS[n]["p"]:
            t = "heralizcasino:decor"
        elif n.startswith("minecraft:"):
            c = n[10:]
            t = "minecraft:bed" if c.endswith("_bed") else "minecraft:hanging_sign" if "hanging_sign" in c else "minecraft:sign" if c.endswith("_sign") else \
                "minecraft:banner" if c.endswith("_banner") else "minecraft:skull" if c.endswith(("_skull", "_head")) else "minecraft:" + VANILLE_BE[c] if c in VANILLE_BE else None
        if t:
            for y, z, x in np.argwhere(A == i):
                be.setdefault((int(x) + x0, int(y) - 64, int(z) + z0), {"id": t, **({"Mode": 0} if t == "heralizcasino:decor" else {})})
    return be


_ABSENTS = None


def absents():
    """Par identifiant : un bloc de nos mods que les mods du dépôt n'ont pas (objet déclaré, pas encore livré). Il n'est jamais écrit dans le monde : le jeu
    ne saurait pas le lire. Hors du dépôt (atelier) : aucun."""
    global _ABSENTS
    if _ABSENTS is None or len(_ABSENTS) != len(B.NOMS):
        connus = {}
        for d in (ICI.parents[1] / "modules").glob("*/src/*/resources/assets/*/blockstates"):
            connus.setdefault(d.parent.name, set()).update(f.stem for f in d.glob("*.json"))
        _ABSENTS = np.zeros(len(B.NOMS), bool)
        for i, n in enumerate(B.NOMS):
            espace, _, bloc = n.partition("[")[0].partition(":")
            _ABSENTS[i] = espace in connus and bloc not in connus[espace]
    return _ABSENTS


PENDUS = ("heraliz_decors:mousse_pendante", "minecraft:hanging_roots", "minecraft:spore_blossom", "minecraft:cave_vines", "minecraft:cave_vines_plant",
          "minecraft:weeping_vines", "minecraft:weeping_vines_plant")
_FACES = (("north", 0, -1), ("east", 1, 0), ("south", 0, 1), ("west", -1, 0))


def finitions(A):
    """Dernière passe sur une région (24/12), une fois tout posé : A : [y, z, x], modifié sur place. Un bâtiment posé après un autre peut enlever le mur d'une
    liane ou la branche d'une mousse, et une lampe invisible tomber dans l'eau.
    - liane sans rien sur aucune de ses faces, mousse ou racine sans rien au-dessus : retirée, avec ce qui pendait dessous ;
    - lumière invisible dans l'eau : remplie d'eau, sinon elle fait une bulle d'air bien visible. Renvoie (retirées, remplies)."""
    nb = len(B.NOMS)
    vus = np.zeros(nb, bool)
    for y in range(0, A.shape[0], 16):                               # par tranches : dix fois plus vite que np.unique sur cent millions de blocs
        vus |= np.bincount(A[y:y + 16].ravel(), minlength=nb) > 0
    ids = [int(i) for i in np.flatnonzero(vus) if i > 1]
    dur, eau, liane, pendu = (np.zeros(nb, bool) for _ in range(4))
    faces = np.zeros((nb, 5), bool)                                  # nord, est, sud, ouest, dessus
    lumiere = {}
    for i in ids:
        n, pr = B.decouper(B.NOMS[i])
        dur[i] = B.DEFS[n].get("dur", True)
        eau[i] = n in ("minecraft:water", "minecraft:kelp", "minecraft:kelp_plant", "minecraft:seagrass", "minecraft:tall_seagrass") or pr.get("waterlogged") == "true"
        if n == "minecraft:vine":
            liane[i], faces[i] = True, [pr.get(k) == "true" for k in ("north", "east", "south", "west", "up")]
        elif n in PENDUS:
            pendu[i] = True
        elif n == "minecraft:light" and pr.get("waterlogged") == "false":
            lumiere[i] = B.ID(B.ecrire(n, dict(pr, waterlogged="true")))
    dur[liane | pendu] = False
    H, D, L = A.shape
    otes = plein = 0
    if liane.any() or pendu.any():
        lieux = np.argwhere((liane | pendu)[A])
        lieux = lieux[np.argsort(-lieux[:, 0], kind="stable")]       # de haut en bas : ce qui pendait à une liane retirée part avec elle
        for y, z, x in lieux:
            if not (0 < z < D - 1 and 0 < x < L - 1 and y < H - 1):
                continue                                             # le bord appartient à la région voisine, qui le regarde en entier
            i, dessus = int(A[y, z, x]), int(A[y + 1, z, x])
            if pendu[i]:
                tient = dur[dessus] or pendu[dessus]
            else:
                f = faces[i]
                tient = f[4] and dur[dessus] or any(f[k] and (dur[A[y, z + dz, x + dx]] or liane[dessus] and faces[dessus][k]) for k, (_, dx, dz) in enumerate(_FACES))
            if not tient:
                A[y, z, x] = 1
                otes += 1
    for i, mouillee in lumiere.items():
        for y, z, x in np.argwhere(A == i):
            if not (0 < z < D - 1 and 0 < x < L - 1 and y < H - 1):
                continue
            if eau[A[y + 1, z, x]] or sum(bool(eau[A[y, z + dz, x + dx]]) for _, dx, dz in _FACES) >= 2:
                A[y, z, x] = mouillee
                plein += 1
    return otes, plein


def ecrire(P, rx, rz):
    anc = []
    A, be = zone(P, rx * 512 - 1, rz * 512 - 1, 514, 514, anciens=anc)
    B.raccorder(A, rx * 512 - 1, rz * 512 - 1)
    regles.soutenir(A, 1)                                            # gravier ou sable au-dessus du vide (terrain, aménagements) : une dalle dessous
    ng = enceinte.rehausser(A)                                       # enceinte au bord d'un talus posé après elle : trois blocs depuis le côté haut
    if ng:
        print("r.%d.%d : %d colonne(s) d'enceinte montée(s) à trois blocs" % (rx, rz, ng), flush=True)
    nv = regles.au_sol(A)                                            # un véhicule de décor qui ne repose sur rien descend jusqu'au sol (29/12 au soir)
    if nv:
        print("r.%d.%d : %d véhicule(s) de décor descendu(s) jusqu'au sol" % (rx, rz, nv), flush=True)
    nl, npan = regles.dehors(A)                                      # lampadaire coupé, panneau au milieu de la chaussée : retirés
    if nl or npan:
        print("r.%d.%d : %d objet(s) de rue coupé(s) ou sans appui (lampadaire, transat, panneau, banc, tag sans vue) et %d panneau(x) dans la chaussée retirés" % (rx, rz, nl, npan), flush=True)
    n = epaves.garde(A)
    if n:
        print("ÉPAVES D'UNE CASE r.%d.%d : %d retirées à l'écriture (le plan aurait dû les remplacer)" % (rx, rz, n), flush=True)
    q = finitions(A)
    if any(q):
        print("FINITIONS r.%d.%d : %d lianes ou mousses sans support retirées, %d lumières dans l'eau remplies" % (rx, rz, *q), flush=True)
    q = absents()
    if q.any():
        m = q[A]
        for b in sorted({B.base(int(i)) for i in np.unique(A[m])}):
            print("PAS ENCORE DANS LES MODS, laissé vide : %s (r.%d.%d)" % (b, rx, rz), flush=True)
        A[m] = 1
    A = A[:, 1:-1, 1:-1]
    be = {k: v for k, v in be.items() if rx * 512 <= k[0] < rx * 512 + 512 and rz * 512 <= k[2] < rz * 512 + 512}
    entites(A, be, rx * 512, rz * 512)
    mm = tables_matieres()[1]
    q = np.full((128, 128), "minecraft:deep_ocean", dtype=object)
    zz, xx = np.meshgrid(np.arange(128) * 4 + 2 + rz * 512 + DEMI, np.arange(128) * 4 + 2 + rx * 512 + DEMI, indexing="ij")
    m = (zz >= 0) & (zz < 4096) & (xx >= 0) & (xx < 4096)
    noms = np.array(mm.BIOMES, dtype=object)
    q[m] = noms[P["T"]["bio"][zz[m], xx[m]]]
    return M.region(SORTIES / "monde/region", rx, rz, A, q, be, anciens=anc[0][:, 1:-1, 1:-1] if anc else None)


def _un(a):
    global _PLAN
    rx, rz = a
    t = time.time()
    o = ecrire(_PLAN, rx, rz)
    return rx, rz, o, time.time() - t


_PLAN = None


def charger_plan():
    global _PLAN
    R.charger()
    _PLAN = pickle.load(open(CACHE / "plan.pkl", "rb"))
    if "cases" in _PLAN:
        if _PLAN.pop("terrain") != version_terrain():
            raise SystemExit("le terrain a changé depuis cet essai : relancez « plan »")
        T = lire_terrain()
        for k, (q, v) in _PLAN.pop("cases").items():
            T[k].reshape(-1)[q] = v
        _PLAN["T"] = T
    definitions()
    noms = _PLAN.pop("noms", None)                                    # numéros de blocs du programme qui a fait le plan -> les nôtres
    if noms:
        num = np.array([B.ID(n) for n in noms], np.int64)
        for g in _PLAN.get("greffes", {}).values():
            g[:, 3] = num[g[:, 3]]
    if noms and len(_PLAN["extra"]):
        e = np.asarray(_PLAN["extra"], np.int64).reshape(-1, 4)
        e[:, 3] = num[e[:, 3]]
        _PLAN["extra"] = e
        if len(_PLAN.get("couronnes", ())):
            _PLAN["couronnes"][:, 3] = num[_PLAN["couronnes"][:, 3]]
    if noms and len(_PLAN.get("epaves", ())):
        _PLAN["epaves"][:, 3] = num[_PLAN["epaves"][:, 3]]
    return _PLAN


def _construire(q):
    try:
        volume(*q)
        return None
    except Exception as e:  # noqa: BLE001
        return "%s %s : %s: %s" % (q[0], q[3] or "", type(e).__name__, e)


def verifier(fils=3):
    """Construit une fois chaque bâtiment posé par chaque ville (sans terrain ni routes) et dit ceux qui échouent. Avant tout envoi."""
    import multiprocessing as mp
    R.charger()
    vus, l, rates = set(), [], []
    for ville, _, poses in lire_villes():
        for q in poses:
            if q[0] not in R.TOUS:
                rates.append("%s : bâtiment inconnu %s" % (ville, q[0]))
                continue
            o = q[5] if len(q) > 5 else {}
            k = (q[0], json.dumps({a: b for a, b in o.items() if a not in ("y", "route", "chevauche")}, sort_keys=True, default=str))
            if k not in vus:
                vus.add(k)
                l.append((q[0], q[1], q[4], o))
    with mp.get_context("fork").Pool(fils) as pool:
        rates += [x for x in pool.imap_unordered(_construire, l, 8) if x]
    print("%d constructions, %d en échec%s" % (len(l), len(rates), "".join("\n  - " + x for x in rates[:40])))
    return not rates


def main():
    a = sys.argv[1:]
    if not a or a[0] == "plan":
        preparer()
    elif a[0] == "regions":
        l = [tuple(map(int, q.split(","))) for q in a[1:]] or [(x, z) for z in range(-5, 5) for x in range(-5, 5)]
        charger_plan()
        import multiprocessing as mp
        t = time.time()
        with mp.get_context("fork").Pool(int(os.environ.get("FILS", "2")), maxtasksperchild=6) as pool:
            tot = 0
            for rx, rz, o, d in pool.imap_unordered(_un, l):
                tot += o
                print("r.%d.%d : %d Ko en %.1f s" % (rx, rz, o // 1024, d), flush=True)
        print("%d régions, %d Mo, %.0f s" % (len(l), tot >> 20, time.time() - t))
    elif a[0] == "verifier":
        sys.exit(0 if verifier(int(a[1]) if len(a) > 1 else 3) else 1)
    elif a[0] == "vue":
        import vues
        vues.main(a[1:])


if __name__ == "__main__":
    main()
