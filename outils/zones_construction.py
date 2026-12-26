"""Zones où l'on ne construit pas (bases des clans sur la carte principale) : calcul et carte à faire valider.
LECTURE SEULE : on lit une COPIE du pack de données de la carte (zones de loot par lieu) et des zones à effets.

    python outils/zones_construction.py [options]

Règles (demande du propriétaire du 21/10, façon Rust) :
  - grandes zones (villes, aérodrome, port, prison, silo, radio, gaz, arctique…) : grand cercle, l'étendue du lieu plus
    MARGE_GRANDE blocs ;
  - petits lieux nommés (bunker, jetée, faille, pétrole, halte) : l'étendue plus MARGE_PETIT ;
  - villages (v_0, v_1…) : l'étendue plus MARGE_VILLAGE ;
  - maisons isolées (campagne, routes) : les conteneurs sont regroupés en maisons (à moins de MAISON blocs les uns des
    autres), cercle de la maison plus MARGE_MAISON ;
  - zones à effets (gaz, radiation, froid de HeraliZ Décors) : leur contour, bord compris, plus MARGE_EFFET ;
  - tout le haut de la carte (la neige), seulement avec --neige-rectangle (ancienne carte) : un rectangle du bord nord jusqu'au
    bas de la zone « froid », plus MARGE_EFFET ; sur la nouvelle île (24/12), l'Arctique est une île à part : son contour suffit ;
  - la voie du train : RAIL blocs de chaque côté des rails ; la plateforme pétrolière : RAYON_PETROLE blocs au moins.
Nouvelle île (24/12) : lancé par outils/ile/jeu.py (« produire »), qui donne en plus l'emprise exacte de chaque bâtiment (même
sans butin), les chaussées et trottoirs (ROUTE blocs de chaque côté) et les zones d'extraction (EXTRACTION blocs autour).

Options :
  --pack <dossier>     zones de loot du pack de données de la carte (…/data/heraliz_loot/zones) ; défaut : la copie v3
                       de monde/HeraliZ
  --effets <json>      data/heraliz_zones.json du monde (zones à effets) ; défaut : celui de la copie v3
  --fond <dossier>     fond de la carte du monde (carte.json et tuiles) ; défaut : celui du mod HeraliZ Utils
  --reseau <json>      voie du train (défaut : train/reseau_v2.json de HeraliZ Utils)
  --neige-rectangle oui   interdit tout le nord de la carte (ancienne carte)
  --sortie <dossier>   où écrire carte_zones_construction.png, zones_construction.json et rapport.md
                       (défaut : livraison/zones_construction)

Besoin : numpy et Pillow.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

DEPOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(DEPOT / "outils"))
import extractions_carte as ec  # noqa: E402  (fond, polices, grille)

PACK_V3 = DEPOT / "monde/HeraliZ/datapacks/heraliz_carte/data/heraliz_loot/zones"
EFFETS_V3 = DEPOT / "monde/HeraliZ/data/heraliz_zones.json"

GRANDES = {"valmont", "tcherno", "marbois", "belcourt", "port", "mirage", "clairval", "gaz", "aerodrome", "silo", "base_sentinelle",
           "prison", "arctique", "radio", "vertigny"}
MAISONS = {"campagne", "routes", "plages"}
# hameaux de la nouvelle île (outils/ile/plan.py) ; ceux de l'ancienne carte s'appelaient v_0, v_1…
VILLAGES = {"valdoree", "saint_aubert", "les_etangs", "rochebrune", "fontclaire", "montoire", "la_combe", "pont_rouge", "bois_noir", "lavandou",
            "hautecol", "rive_est", "camping"}
# marges réduites le 21/10 (« laisser plus de zone dispo pour build ») : 150 / 60 / 60 / 30 / 40 avant ; depuis la
# version 3 (21/10), formes qui suivent les bâtiments : est interdit tout point à moins de la marge du conteneur de loot le
# plus proche du lieu (plus de grands cercles : une île ou un champ sans loot au bord d'une ville reste constructible)
MARGE_GRANDE = 80
MARGE_PETIT = 40
MARGE_VILLAGE = 40
MARGE_MAISON = 25
MAISON = 16
MARGE_EFFET = 25
# plateforme pétrolière (lieu « petrole », au sud) : la plateforme dépasse de loin ses quelques conteneurs
RAYON_PETROLE = 150
# voie du train (réseau de la nouvelle carte, HeraliZ Utils) : bande interdite de part et d'autre des rails
RAIL = 20
RESEAU = DEPOT / "modules/monde/src/commun/resources/assets/heralisz_utils/train/reseau_v2.json"
# nouvelle île (24/12) : une base ne barre ni une route (chaussée et trottoirs, plus ROUTE blocs) ni une zone d'extraction
ROUTE = 4
EXTRACTION = 24

# lieux que la carte M ne montre pas : leur cercle n'est ni dessiné ni envoyé aux joueurs (24/12, décision du propriétaire). « montrer_bunkers » de
# heralisz_utils-server.toml les montre, avec ce nom
SECRETS = {"bunker_bois": "Bunker des Bois", "bunker_pic": "Bunker du Pic"}
# image de la carte M (zones_construction_carte.png) : libre, trait fin (maisons isolées, routes, rails, extractions : de près seulement), grand lieu,
# case interdite à cause d'un lieu secret seulement
LIBRE, FIN, GRAND, SECRET = 0, 85, 170, 255
# un conteneur ou un mur à moins de tant de blocs d'un lieu secret est à lui, même rangé dans un autre lieu (loot de l'aérodrome, « campagne »). Pour un grand
# lieu, plus loin encore : sa large marge dessinerait un gros rond collé au bunker, et le cercle de l'aérodrome va jusqu'au Pic
CHEZ_SECRET = 6
VOISIN_MINI = 40

COULEUR = {"grande": (230, 60, 60), "petit": (240, 140, 40), "village": (240, 200, 60), "maison": (200, 120, 230),
           "effet": (90, 200, 230), "neige": (210, 230, 255), "rail": (235, 235, 235)}


def lire_lieux(pack):
    lieux = {}
    for d in sorted(Path(pack).iterdir()):
        pts = []
        for f in sorted(d.glob("*.json")):
            pts += [(c[0], c[2]) for c in json.loads(f.read_text(encoding="utf-8")).get("conteneurs", [])]
        if pts:
            lieux[d.name] = pts
    return lieux


def cercle(pts, marge):
    cx = sum(p[0] for p in pts) / len(pts)
    cz = sum(p[1] for p in pts) / len(pts)
    r = max(math.hypot(p[0] - cx, p[1] - cz) for p in pts)
    return round(cx), round(cz), round(r + marge)


def maisons(pts):
    """Regroupe des conteneurs en maisons : chaînes de conteneurs à moins de MAISON blocs les uns des autres."""
    reste = list(pts)
    groupes = []
    while reste:
        g = [reste.pop()]
        i = 0
        while i < len(g):
            x, z = g[i]
            proches = [p for p in reste if abs(p[0] - x) <= MAISON and abs(p[1] - z) <= MAISON]
            for p in proches:
                reste.remove(p)
            g += proches
            i += 1
        groupes.append(g)
    return groupes


def reduire(pts, pas=4):
    """Conteneurs d'un lieu, un seul par case de pas blocs (assez fin pour la forme, bien plus léger)."""
    vus = {}
    for x, z in pts:
        vus.setdefault((x // pas, z // pas), [x // pas * pas + pas // 2, z // pas * pas + pas // 2])
    return sorted(vus.values())


def points_des_emprises(emprises, pas=4):
    """{lieu: [(x0, z0, x1, z1)]} -> {lieu: [(x, z)]} : un point tous les `pas` blocs dans chaque bâtiment, bords compris."""
    out = {}
    for lieu, l in (emprises or {}).items():
        out[lieu] = [(x, z) for x0, z0, x1, z1 in l for x in sorted({*range(x0, x1 + 1, pas), x1}) for z in sorted({*range(z0, z1 + 1, pas), z1})]
    return out


def calculer(lieux, effets, emprises=None, neige_rectangle=False):
    """emprises : {lieu: [(x0, z0, x1, z1)]}, tous les bâtiments posés (nouvelle île) : comptés comme des conteneurs."""
    cercles = []
    for nom, pts in points_des_emprises(emprises).items():
        lieux = dict(lieux, **{nom: list(lieux.get(nom, [])) + pts})
    for nom, pts in lieux.items():
        if nom in MAISONS:
            for k, g in enumerate(maisons(pts)):
                x, z, r = cercle(g, MARGE_MAISON)
                cercles.append({"nom": "%s_%d" % (nom, k), "genre": "maison", "x": x, "z": z, "rayon": r,
                                "marge": MARGE_MAISON, "points": reduire(g)})
        else:
            genre = "grande" if nom in GRANDES else "village" if nom.startswith("v_") or nom in VILLAGES else "petit"
            marge = {"grande": MARGE_GRANDE, "village": MARGE_VILLAGE, "petit": MARGE_PETIT}[genre]
            x, z, r = cercle(pts, marge)
            if nom in ("petrole", "plateforme"):
                # la plateforme dépasse de loin ses quelques conteneurs : un vrai cercle
                cercles.append({"nom": nom, "genre": genre, "x": x, "z": z, "rayon": max(r, RAYON_PETROLE),
                                "marge": RAYON_PETROLE, "points": [[x, z]]})
            else:
                cercles.append({"nom": nom, "genre": genre, "x": x, "z": z, "rayon": r, "marge": marge,
                                "points": reduire(pts)})
    polys = []
    nord = None
    for e in effets.get("zones", []):
        polys.append({"nom": e["nom"], "genre": e["genre"], "points": e["points"],
                      "marge": int(e.get("bord", 0)) + MARGE_EFFET})
        if e["genre"] == "froid" and neige_rectangle:
            bas = max(p[1] for p in e["points"]) + int(e.get("bord", 0)) + MARGE_EFFET
            nord = bas if nord is None else max(nord, bas)
    return cercles, polys, nord


def legende(img, lignes):
    """Légende en haut à droite (sur la neige, déjà interdite) : en bas, elle cachait la plateforme pétrolière."""
    dr = ImageDraw.Draw(img, "RGBA")
    f = ec.police(13, fine=True)
    h = 10 + 18 * len(lignes)
    w = 10 + max(dr.textbbox((0, 0), t, font=f)[2] for t, _ in lignes) + 26
    x0, y0 = img.width - w - 12, 30
    dr.rounded_rectangle([x0, y0, x0 + w, y0 + h], 8, fill=(10, 12, 16, 210), outline=(255, 255, 255, 70))
    for i, (t, c) in enumerate(lignes):
        y = y0 + 8 + 18 * i
        if c:
            dr.ellipse([x0 + 8, y + 3, x0 + 18, y + 13], fill=c + (255,), outline=(0, 0, 0, 255))
        dr.text((x0 + 26, y), t, font=f, fill=(235, 235, 235))


def lire_rails(chemin):
    """Voie du train : suite de points (x, z), un par bloc ; « x » dans genre = trou dans la voie (pas de rails)."""
    if not Path(chemin).is_file():
        return []
    d = json.loads(Path(chemin).read_text(encoding="utf-8"))
    p = d["points"]
    pts = [(p[i], p[i + 2]) for i in range(0, len(p), 3)]
    return pts[::4] + pts[-1:]


def couche_lieux(x0, z0, w, h, pas, cercles, genres=None):
    """Interdit à moins de la marge d'un conteneur de chaque lieu (disques autour de chaque conteneur réunis)."""
    img = Image.new("L", (w, h), 0)
    dr = ImageDraw.Draw(img)
    for c in cercles:
        if genres is not None and c["genre"] not in genres:
            continue
        r = c["marge"] / pas
        for x, z in c["points"]:
            X, Y = (x - x0) / pas, (z - z0) / pas
            dr.ellipse([X - r, Y - r, X + r, Y + r], fill=255)
    return np.array(img) > 0


def masque(x0, z0, w, h, pas, cercles, polys, nord, rails=(), extractions=(), routes=None):
    """Grille de cases (pas blocs) : vrai là où l'on ne construit pas. extractions : [(x, z)] ; routes : grille déjà faite (h, w)."""
    xs = x0 + pas * (np.arange(w) + 0.5)
    zs = z0 + pas * (np.arange(h) + 0.5)
    X, Z = np.meshgrid(xs, zs)
    m = couche_lieux(x0, z0, w, h, pas, cercles)
    for p in polys:
        img = Image.new("L", (w, h), 0)
        pts = [((x - x0) / pas, (z - z0) / pas) for x, z in p["points"]]
        dr = ImageDraw.Draw(img)
        dr.polygon(pts, fill=255)
        r = p["marge"] / pas
        dr.line(pts + [pts[0]], fill=255, width=max(1, int(2 * r)), joint="curve")
        for q in pts:
            dr.ellipse([q[0] - r, q[1] - r, q[0] + r, q[1] + r], fill=255)
        m |= np.array(img) > 0
    if nord is not None:
        m |= Z <= nord
    if rails:
        img = Image.new("L", (w, h), 0)
        dr = ImageDraw.Draw(img)
        pts = [((x - x0) / pas, (z - z0) / pas) for x, z in rails]
        dr.line(pts + pts[:1], fill=255, width=max(1, int(2 * RAIL / pas)), joint="curve")
        m |= np.array(img) > 0
    for x, z in extractions:
        m |= (X - x) ** 2 + (Z - z) ** 2 <= EXTRACTION ** 2
    if routes is not None:
        m |= routes
    return m


def sans_secrets(cercles):
    """Les lieux que la carte M peut montrer : sans les secrets, ni les points des autres lieux qui tombent chez eux."""
    chez = [p for c in cercles if c["nom"] in SECRETS for p in c["points"]]
    if not chez:
        return cercles
    chez, out = np.array(chez), []
    for c in cercles:
        if c["nom"] in SECRETS:
            continue
        p = np.array(c["points"])
        loin = np.abs(p[:, None] - chez[None]).max(2).min(1) > (CHEZ_SECRET if c["genre"] == "maison" else VOISIN_MINI)
        if loin.any():
            out.append(dict(c, points=p[loin].tolist()))
    return out


def voisins(secret, ouverts):
    """Grands lieux dont la marge touche ce lieu secret ou ses abords (le rond que regarde outils/bunkers_caches.py dépasse du bâti) : [{nom, marge, distance, points}],
    les points d'où part leur contour, le plus proche d'abord."""
    chez, out = np.array(secret["points"]), []
    for c in ouverts:
        if c["genre"] == "maison":
            continue
        p = np.array(c["points"])
        d = np.hypot(p[:, None, 0] - chez[None, :, 0], p[:, None, 1] - chez[None, :, 1]).min(1)
        ordre = [i for i in np.argsort(d) if d[i] <= c["marge"] + 60]
        if ordre:
            out.append({"nom": c["nom"], "marge": c["marge"], "distance": int(d[ordre[0]]), "points": p[ordre].tolist()})
    return out


def enclave(n, cases):
    """Taille du trou qu'un lieu secret laisse dans le voile rouge des grands lieux s'il y est enfermé : moins de huit fois ce que le lieu occupe, et au moins un quart
    du lieu dedans (un interstice entre deux ronds voisins ne dit rien) ; sinon 0."""
    im = Image.fromarray(np.where(n == GRAND, 255, 0).astype(np.uint8)).copy()        # copie : sinon en lecture seule, le remplissage se perd sans erreur
    cases = sorted({(int(i), int(j)) for i, j in cases})
    for c in cases:
        if im.getpixel(c) == 0:
            ImageDraw.floodfill(im, c, 128)
            t = int((np.array(im) == 128).sum())
            if t < 8 * len(cases) and sum(im.getpixel(q) == 128 for q in cases) * 4 >= len(cases):
                return t
            im = im.point(lambda v: 64 if v == 128 else v)
    return 0


def niveaux(x0, z0, pas, m, cercles, polys, nord, rails=(), extractions=(), routes=None):
    """Ce que la carte M montre du masque m, case par case. Calculé sans les lieux secrets (et non en effaçant leur contour) : une route qui passe chez eux
    reste entière, rien ne trahit l'endroit."""
    h, w = m.shape
    ouverts = sans_secrets(cercles)
    sans = masque(x0, z0, w, h, pas, ouverts, polys, nord, rails, extractions, routes)
    grand = masque(x0, z0, w, h, pas, [c for c in ouverts if c["genre"] != "maison"], polys, nord)
    n = np.zeros(m.shape, np.uint8)
    n[sans] = FIN
    n[grand] = GRAND
    n[m & ~sans] = SECRET
    if (sans & ~m).any():
        raise SystemExit("[zones_construction] la carte M interdirait plus que le serveur")
    for c in cercles:
        if c["nom"] in SECRETS:
            for v in voisins(c, ouverts):
                if v["distance"] <= v["marge"]:
                    print("[zones_construction] %s : le contour de « %s » passe sur lui, depuis un vrai voisin à %d blocs (%s) : rien ne le trahit" % (SECRETS[c["nom"]], v["nom"], v["distance"], v["points"][0]))
            trou = enclave(n, [((x - x0) // pas, (z - z0) // pas) for x, z in c["points"]])
            if trou:
                raise SystemExit("[zones_construction] %s : trou de %d cases dans le voile rouge des grands lieux, il le trahirait sur la carte M" % (SECRETS[c["nom"]], trou))
    return n


def ecrire(sortie, x0, z0, pas, m, cercles, polys, nord, rails, extractions=(), route=0, routes=None):
    """zones_construction.json et son masque (1 point = pas blocs, blanc = interdit), tels que CRac les lit ; à côté, l'image de la carte M (niveaux)."""
    Image.fromarray(niveaux(x0, z0, pas, m, cercles, polys, nord, rails, extractions, routes)).save(sortie / "zones_construction_carte.png", optimize=True)
    Image.fromarray((m * 255).astype(np.uint8)).save(sortie / "zones_construction_masque.png", optimize=True)
    cercles_json = [{k: c[k] for k in ("nom", "genre", "x", "z", "rayon", "marge")} for c in cercles]
    donnees = {"version": 2, "masque": "zones_construction_masque.png", "carte": "zones_construction_carte.png",
               "secrets": [{"nom": SECRETS[c["nom"]], "x": c["x"], "z": c["z"], "voisins": voisins(c, sans_secrets(cercles))} for c in cercles if c["nom"] in SECRETS], "x0": x0, "z0": z0, "pas": pas, "nord_z": nord, "rail": RAIL, "rails": [[round(x), round(z)] for x, z in rails], "lieux": cercles_json,
               "polygones": [{"nom": p["nom"], "genre": p["genre"], "points": p["points"], "marge": p["marge"]} for p in polys]}
    if route:
        donnees["route"] = route
    if len(extractions):
        donnees["extraction"], donnees["extractions"] = EXTRACTION, [[round(x), round(z)] for x, z in extractions]
    (sortie / "zones_construction.json").write_text(json.dumps(donnees, ensure_ascii=False, indent=1), encoding="utf-8")


def produire(sortie, pack, effets, rails, emprises, extractions, routes, bordure, pas=4):
    """Nouvelle île (outils/ile/jeu.py) : calcule et écrit le masque. routes(x0, z0, w, h, pas) -> grille des routes déjà élargies de ROUTE. Rend (masque, x0, z0, pas)."""
    sortie = Path(sortie)
    sortie.mkdir(parents=True, exist_ok=True)
    cercles, polys, nord = calculer(lire_lieux(pack), effets, emprises)
    x0, z0, x1, z1 = bordure
    w, h = (x1 - x0) // pas, (z1 - z0) // pas
    grille = routes(x0, z0, w, h, pas)
    m = masque(x0, z0, w, h, pas, cercles, polys, nord, rails, extractions, grille)
    ecrire(sortie, x0, z0, pas, m, cercles, polys, nord, rails, extractions, ROUTE, grille)
    return m, x0, z0, pas, cercles


def main(argv):
    o = {"pack": str(PACK_V3), "effets": str(EFFETS_V3), "fond": str(ec.FOND_MOD), "reseau": str(RESEAU),
         "sortie": str(DEPOT / "livraison/zones_construction"), "neige-rectangle": "non"}
    i = 0
    while i < len(argv):
        k = argv[i].lstrip("-")
        if k not in o:
            sys.exit("Option inconnue : %s" % argv[i])
        o[k] = argv[i + 1]
        i += 2
    sortie = Path(o["sortie"])
    sortie.mkdir(parents=True, exist_ok=True)
    lieux = lire_lieux(o["pack"])
    effets = json.loads(Path(o["effets"]).read_text(encoding="utf-8")) if Path(o["effets"]).is_file() else {"zones": []}
    cercles, polys, nord = calculer(lieux, effets, neige_rectangle=o["neige-rectangle"] == "oui")
    rails = lire_rails(o["reseau"])

    fond = ec.Fond(o["fond"])
    b = fond.info.get("bordure", [-1500, -1500, 1500, 1500]) if fond.ok else [-1500, -1500, 1500, 1500]
    x0, z0, x1, z1 = b
    pas = 4
    w, h = (x1 - x0) // pas, (z1 - z0) // pas
    m = masque(x0, z0, w, h, pas, cercles, polys, nord, rails)
    part = 100.0 * m.mean()
    terre = None
    if fond.ok:
        # terre = tout ce qui n'est pas de l'eau sur le fond satellite (eau : le bleu domine nettement)
        sat0 = fond.vues.get("satellite") or next(iter(fond.vues.values()))
        k0 = fond.bpp
        a = np.asarray(sat0.crop(((x0 - fond.x0) // k0, (z0 - fond.z0) // k0, (x1 - fond.x0) // k0, (z1 - fond.z0) // k0))
                       .resize((w, h), Image.NEAREST)).astype(int)
        terre = ~((a[..., 2] > a[..., 0] + 25) & (a[..., 2] > a[..., 1] + 5))
        part_terre = 100.0 * (m & terre).sum() / max(1, terre.sum())
        libre_km2 = (terre & ~m).sum() * pas * pas / 1e6

    v = ec.Vue(x0, z0, x1 - x0, z1 - z0)
    if fond.ok:
        sat = fond.vues.get("satellite") or next(iter(fond.vues.values()))
        k = fond.bpp
        img = sat.crop(((x0 - fond.x0) // k, (z0 - fond.z0) // k, (x1 - fond.x0) // k, (z1 - fond.z0) // k))
        img = img.resize((v.w, v.h), Image.LANCZOS).convert("RGBA")
    else:
        img = Image.new("RGBA", (v.w, v.h), ec.VIDE + (255,))
    # voile rouge sur tout ce qui est interdit, puis contours par genre
    voile = Image.fromarray((m * 255).astype(np.uint8)).resize((v.w, v.h), Image.NEAREST)
    rouge = Image.new("RGBA", (v.w, v.h), (200, 30, 30, 110))
    img = Image.composite(Image.alpha_composite(img, rouge), img, voile)
    dr = ImageDraw.Draw(img, "RGBA")
    if nord is not None:
        X0, Y0 = v.p(x0, z0)
        X1, Y1 = v.p(x1, nord)
        dr.rectangle([X0, Y0, X1, Y1], outline=COULEUR["neige"] + (255,), width=3)
    for p in polys:
        dr.polygon([v.p(x, z) for x, z in p["points"]], outline=COULEUR["effet"] + (255,), width=2)
    if rails:
        dr.line([v.p(x, z) for x, z in rails + rails[:1]], fill=COULEUR["rail"] + (200,), width=1)
    # contour de chaque genre de lieu (bord de sa couche), de sa couleur
    for genre in ("maison", "village", "petit", "grande"):
        c_ = couche_lieux(x0, z0, w, h, pas, cercles, {genre})
        e = c_.copy()
        e[1:, :] &= c_[:-1, :]
        e[:-1, :] &= c_[1:, :]
        e[:, 1:] &= c_[:, :-1]
        e[:, :-1] &= c_[:, 1:]
        bord = Image.fromarray(((c_ & ~e) * 255).astype(np.uint8)).resize((v.w, v.h), Image.NEAREST)
        img.paste(Image.new("RGBA", (v.w, v.h), COULEUR[genre] + (255,)), (0, 0), bord)
    ec.grille(img, v, x0, z0)
    f = ec.police(15)
    for c in cercles:
        if c["genre"] in ("grande", "petit", "village"):
            X, Y = v.p(c["x"], c["z"])
            nom = "plateforme pétrolière" if c["nom"] == "petrole" else c["nom"].replace("v_", "village ")
            ec.texte(dr, (X, Y), nom, f, (255, 255, 255), True)
    tete = ("Terre interdite : %.0f %% (constructible : %.2f km²)" % (part_terre, libre_km2)) if terre is not None \
        else "Interdit de construire : %.0f %% de la carte" % part
    legende(img, [(tete, None),
                     ("Grandes zones : %d blocs autour du loot" % MARGE_GRANDE, COULEUR["grande"]),
                     ("Petits lieux : %d blocs autour du loot" % MARGE_PETIT, COULEUR["petit"]),
                     ("Villages : %d blocs autour du loot" % MARGE_VILLAGE, COULEUR["village"]),
                     ("Maisons isolées : %d blocs autour du loot" % MARGE_MAISON, COULEUR["maison"]),
                     ("Gaz, radiation, froid : zone + bord + %d" % MARGE_EFFET, COULEUR["effet"]),
                     ("Neige : tout le nord jusqu'à z = %s" % (nord if nord is not None else "-"), COULEUR["neige"]),
                     ("Rails du train : %d blocs de chaque côté" % RAIL, COULEUR["rail"]),
                     ("Plateforme pétrolière : rayon %d" % RAYON_PETROLE, COULEUR["petit"])])
    ec.enregistrer(img, sortie / "carte_zones_construction.png")

    ecrire(sortie, x0, z0, pas, m, cercles, polys, nord, rails)
    compte = {g: sum(1 for c in cercles if c["genre"] == g) for g in COULEUR}
    r = ["# Zones où l'on ne construit pas", "",
         "Bordure : %s. Interdit : %.0f %% de la carte (mer comprise)%s." % (b, part, "" if terre is None else
         " ; **terre interdite : %.0f %%**, terre constructible : %.2f km² (%.0f %%)" % (part_terre, libre_km2, 100 - part_terre)), "",
         "| Genre | Nombre | Marge |", "|---|---|---|",
         "| Grandes zones | %d | %d blocs |" % (compte["grande"], MARGE_GRANDE),
         "| Petits lieux | %d | %d blocs |" % (compte["petit"], MARGE_PETIT),
         "| Villages | %d | %d blocs |" % (compte["village"], MARGE_VILLAGE),
         "| Maisons isolées | %d | %d blocs |" % (compte["maison"], MARGE_MAISON),
         "| Zones à effets | %d | bord + %d blocs |" % (len(polys), MARGE_EFFET),
         "| Neige (nord) | 1 | jusqu'à z = %s |" % nord,
         "| Rails du train | %d points | %d blocs de chaque côté |" % (len(rails), RAIL), ""]
    for c in sorted(cercles, key=lambda c: (c["genre"], c["nom"])):
        if c["genre"] != "maison":
            r.append("- %s (%s) : centre %d %d, étendue %d, marge %d autour de chaque conteneur"
                     % (c["nom"], c["genre"], c["x"], c["z"], c["rayon"] - c["marge"], c["marge"]))
    (sortie / "rapport.md").write_text("\n".join(r) + "\n", encoding="utf-8")
    print("[zones_construction] %d cercles, %d zones à effets, nord z <= %s ; interdit %.1f %% de la carte%s"
          % (len(cercles), len(polys), nord, part, "" if terre is None else ", %.1f %% de la terre" % part_terre))


if __name__ == "__main__":
    main(sys.argv[1:])
