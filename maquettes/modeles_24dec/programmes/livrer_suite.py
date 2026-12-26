"""Livraison des explosifs, des petites boîtes de loot et de la suite (voir livrer.py)."""
import importlib
import json

import livrer as lv
from livrer import *  # noqa: F401,F403
import ecrire_geo
import poser


# =============================================================================================== explosifs (GeckoLib)
def geo_actuel(nom, cacher=()):
    d = DEPOT / "modules/bases/src/client/resources/assets/crac"
    return L.geo(d / f"geo/{nom}.geo.json", f"crac:entity/{nom}", f"crac:entity/{nom}_glowmask", cacher=cacher)


def geo_neuf(nom, cacher=()):
    d = ASSETS / "crac"
    lire = lambda f: np.asarray(Image.open(d / "textures/entity" / f).convert("RGBA"), np.uint8).copy()
    base, gl = lire(f"{nom}.png"), lire(f"{nom}_glowmask.png")
    base[gl[..., 3] > 0] = 0                                       # GeckoLib perce la texture de base sous le masque
    gl[..., 3] = np.where(gl[..., 3] > 0, 255, 0)
    m = L.geo(d / f"geo/{nom}.geo.json", base, None, cacher=cacher)
    n = len(m)
    for i in range(n):
        m.face(m.v[i] + mo._normale(m.v[i]) * 0.01, m.uv[i], gl, 1.0, drap=4, groupe=m.groupe[i])
    return m


def chiffres_caches(t, o):
    return [f"{n}_{k}" for n in ("tens", "ones") for k in range(11) if (n, k) not in (("tens", t), ("ones", o))]


def mur(m):
    o = Maille()
    o.ajouter(m, rot("x", -90))
    return o


def mur_pierre():
    q = Maille()
    im = L.R.image("crac:block/building/stone/wall")
    for x in range(-96, 96, 48):
        for y in range(-96, 96, 48):
            q.face([(x + 48, y + 48, 0.05), (x + 48, y, 0.05), (x, y, 0.05), (x, y + 48, 0.05)], [(0, 0), (0, 1), (1, 1), (1, 0)], im, 0.8)
    return q


def en_main(m, boite, demi):
    """Première personne : objet et deux bras, comme TenueExplosifs (nombres de tenue_explosifs.py)."""
    te = importlib.import_module("tenue_explosifs")
    M = te.fp_objet()
    if demi:
        M = M @ te.ry(math.pi)
    M = M @ te.tr(0, 0.01, 0)
    o = Maille()
    o.ajouter(m, M[:3, :3], M[:3, 3] * 16)
    o2 = Maille()
    peau = np.dstack([np.full((2, 2), c, np.uint8) for c in (222, 190, 168, 255)])
    for d in (True, False):
        f = 1 if d else -1
        A = te.fp_matrice_main(d, boite) @ te.partie(-5 * f, 2, 0, 0, -te.BRAS_Y * f, te.BOB_Z * f)
        (x0, y0, z0), (x1, y1, z1) = te.bras_boite(d)
        for fc, co in mo.COINS.items():
            p = np.array([[(x0, x1)[c[0]], (y0, y1)[c[1]], (z0, z1)[c[2]], 1.0] for c in co]) @ A.T
            o2.face(p[:, :3] * 16, [(0, 0), (0, 1), (1, 1), (1, 0)], peau, 1.0)
    o2.eclairer()
    return [o, o2]


def livrer_explosif(nom):
    ob = catalogue.faire(nom)
    mm = monter.Monte(ob)
    g = ecrire_geo.geo(mm, f"geometry.crac.{nom}")
    d = ASSETS / "crac"
    (d / "geo").mkdir(parents=True, exist_ok=True)
    (d / "geo" / f"{nom}.geo.json").write_text(ecrire_geo.texte(g), encoding="utf-8", newline="\n")
    ecrire_image(mm.image, "crac", f"textures/entity/{nom}.png")
    f = d / f"textures/entity/{nom}_glowmask.png"
    ecrire_geo.masque(mm).save(f, optimize=True)
    # mêmes os qu'aujourd'hui, mêmes pivots pour ceux qui bougent
    vieux = json.loads((DEPOT / f"modules/bases/src/client/resources/assets/crac/geo/{nom}.geo.json").read_text())
    a = {b["name"]: b for b in vieux["minecraft:geometry"][0]["bones"]}
    b = {q["name"]: q for q in g["minecraft:geometry"][0]["bones"]}
    if set(a) != set(b) or any(a[n].get("parent") != b[n].get("parent") for n in a):
        raise SystemExit(f"{nom} : os différents {set(a) ^ set(b)}")
    for n in ("fuse_root", "fuse", "ember"):
        if n in a and (a[n].get("pivot") != b[n].get("pivot") or a[n].get("rotation") != b[n].get("rotation")):
            raise SystemExit(f"{nom} : pivot de {n} changé {a[n]} {b[n]}")
    nf = lambda q: sum(len(c["uv"]) for o in q["minecraft:geometry"][0]["bones"] for c in o.get("cubes", []))
    print(f"[livrer] crac:{nom} : {nf(vieux)} faces avant, {nf(g)} après, densité {mm.D}, texture {mm.image.size}")
    T = (790, 520)
    W = mur_pierre()
    fond = decor(-48, 48, -48, 48, sol="crac:block/building/wood/floor")
    if nom == "c4":
        c = chiffres_caches(0, 7)
        c8 = chiffres_caches(0, 8) + ["led"]
        av, ap, av8, ap8 = geo_actuel(nom, c), geo_neuf(nom, c), geo_actuel(nom, c8), geo_neuf(nom, c8)
        boite = (-5.68, -0.14, -4.16, 5.68, 4.36, 4.2)
        titre, demi = "C4", True
    else:
        av = av8 = geo_actuel(nom)
        ap = ap8 = geo_neuf(nom)
        boite = (-5.15, -0.15, -4.55, 5.15, 4.55, 1.6)
        titre, demi = "Charge explosive", False
    V = [("collée à un mur", vue([W, mur(av)], (6.5, 4.5, -20), (0, 0.8, -2), T, 40, 3), vue([W, mur(ap)], (6.5, 4.5, -20), (0, 0.8, -2), T, 40, 3)),
         ("tenue en main", vue(en_main(av8, boite, False), (0, 0, 0), (0, -4.6, -16), T, 46, 3, fond=(118, 140, 106)), vue(en_main(ap8, boite, demi), (0, 0, 0), (0, -4.6, -16), T, 46, 3, fond=(118, 140, 106))),
         ("posée au sol", vue([fond, av], (9, 15, 19) if nom != "c4" else (9, 15, -19), (0, 1.6, 0.6), T, 34, 3), vue([fond, ap], (9, 15, 19) if nom != "c4" else (9, 15, -19), (0, 1.6, 0.6), T, 34, 3))]
    planche_ab(f"{nom}.jpg", titre, f"{nf(vieux)} faces avant, {nf(g)} après", V, T)


# =============================================================================================== petites boîtes de loot
FAMILLES = {"boites_nourriture": ("Nourriture", "nourriture"), "boites_soins": ("Soins", "soins"), "mallette_soins": ("Soins", "soins_mallette"), "boites_munitions": ("Munitions", "munitions")}


def livrer_boites(nom):
    ob = catalogue.faire(nom)
    mm = monter.Monte(ob)
    tex = "heraliz_loot:block/boites/" + FAMILLES[nom][1]
    ecrire_image(mm.image, "heraliz_loot", f"textures/block/boites/{FAMILLES[nom][1]}.png")
    print(f"[livrer] texture {tex} : {mm.image.size}, densité {mm.D}, remplie {mm.remplissage:.0%}")
    for m, liste in ob.modeles.items():
        f = actuel("heraliz_loot", f"models/block/ark/{m}.json")
        vieux = json.loads(f.read_text(encoding="utf-8-sig"))
        els = poser.poser(mm, liste)
        n, faces = monter.controler(els, m)
        if n:
            raise SystemExit(f"{m} : {n} faces confondues")
        if faces > 40:
            raise SystemExit(f"{m} : {faces} faces")
        d = {"credit": CREDIT, "render_type": "minecraft:cutout_mipped", "textures": {"0": tex, "particle": tex}, "elements": els}
        for k in ("display", "gui_light"):
            if k in vieux:
                d[k] = vieux[k]
        monter.ecrire_json(ASSETS / f"heraliz_loot/models/block/ark/{m}.json", d)
        P = Lecteur([ASSETS])
        a, b = L.modele(f"heraliz_loot:block/ark/{m}").boite(), P.modele(f"heraliz_loot:block/ark/{m}").boite()
        print(f"[livrer] {m} : {sum(len(e['faces']) for e in vieux['elements'])} faces avant, {faces} après ; boîte {a[0].round(1)} {a[1].round(1)} -> {b[0].round(1)} {b[1].round(1)}")


BLOCS = {"loot_food_1": "nourriture3_loot_nourriture_1", "loot_food_2": "nourriture3_loot_nourriture_2", "loot_food_3": "nourriture4_loot_nourriture_3", "loot_food_4": "nourriture2_loot_nourriture_4",
         "loot_food_10": "nourriture1_loot_nourriture_10", "loot_medical_1": "soins1_loot_medical_1", "loot_medical_3": "soins2_loot_medical_3", "loot_medical_2": "soins3_loot_medical_2",
         "loot_ammo_1": "munitions1_loot_munitions_1", "loot_ammo_2": "munitions1_loot_munitions_2", "loot_ammo_3": "munitions2_loot_munitions_3", "loot_ammo_5": "munitions2_loot_munitions_5",
         "loot_ammo_4": "munitions3_loot_munitions_4", "loot_ammo_6": "munitions4_loot_munitions_6", "loot_ammo_7": "munitions5_loot_munitions_7", "loot_ammo_8": "munitions6_loot_munitions_8"}
RANGS = {"nourriture": ("Boîtes de nourriture", [["loot_food_1", "loot_food_2", "loot_food_3"], ["loot_food_4", "loot_food_10"]]),
         "soins": ("Boîtes de soins", [["loot_medical_1", "loot_medical_3"], ["loot_medical_2"]]),
         "munitions": ("Boîtes de munitions", [["loot_ammo_1", "loot_ammo_2", "loot_ammo_5"], ["loot_ammo_3", "loot_ammo_4"], ["loot_ammo_6", "loot_ammo_7"]])}


def scene_boites(Lx, noms, ecart=19):
    """Boîtes en ligne, posées côte à côte, centrées sur x = 0."""
    o = Maille()
    n = len(noms)
    for i, m in enumerate(noms):
        q = Lx.modele("heraliz_loot:block/ark/" + m)
        a, b = q.boite()
        o.ajouter(q, None, (-(a[0] + b[0]) / 2 + (i - (n - 1) / 2) * ecart, 0, -(a[2] + b[2]) / 2))
    return o


def de_loin(mailles, blocs, x=0.0, h=1.62, T=(790, 520), k=3):
    """Vue d'un joueur à « blocs » de distance, pixels d'un écran 1920 x 1080 (champ 70), agrandis k fois sans lissage."""
    t = (T[0] // k + 1, T[1] // k + 1)
    champ = 2 * math.degrees(math.atan(t[1] / 1080 * math.tan(math.radians(35))))
    im = vue(mailles, (x, h * 16, blocs * 16), (x, 3, 0), t, champ, 1)
    return im.resize((t[0] * k, t[1] * k), Image.NEAREST).crop((0, 0, *T))


def planche_boites(fam):
    titre, rangs = RANGS[fam]
    P = Lecteur([ASSETS])
    fond = decor(-160, 160, -160, 272, sol="minecraft:block/smooth_stone")
    T = (790, 520)
    V = []
    for noms in rangs:
        n = len(noms)
        ec = 17 if n > 1 else 0
        if noms == ["loot_ammo_6", "loot_ammo_7"] or noms == ["loot_ammo_3", "loot_ammo_4"]:
            ec = 21
        d = {1: 30, 2: 32, 3: 38}[n] + (8 if fam == "soins" and n == 1 else 0)
        q = [vue([fond, scene_boites(Lx, noms, ec)], (0, d * 0.72, d), (0, 2.6 if noms != ["loot_medical_2"] else 7, 0), T, 40, 3) for Lx in (L, P)]
        V.append(("de près", *q))
    tous = [m for r in rangs for m in r]
    vus = tous if len(tous) <= 5 else ["loot_ammo_1", "loot_ammo_5", "loot_ammo_3", "loot_ammo_4", "loot_ammo_6"]
    q = [de_loin([fond, scene_boites(Lx, vus, 15 if len(vus) == 5 else 20)], 15) for Lx in (L, P)]
    V.append(("à 15 blocs, pixels de l'écran agrandis 3 fois", *q))
    nf = lambda Lx: sum(len(Lx.modele("heraliz_loot:block/ark/" + m)) for m in tous)
    return planche_ab(f"boites_{fam}.jpg", titre, f"{nf(L)} faces avant, {nf(P)} après pour les {len(tous)} lots", V, T)


def livrer(nom):
    if nom.startswith("planche_"):
        planche_boites(nom[8:])
    elif nom in ("c4", "explosive_charge"):
        livrer_explosif(nom)
    elif nom in FAMILLES:
        livrer_boites(nom)
    else:
        raise SystemExit(f"objet inconnu : {nom}")
