#!/usr/bin/env python3
"""
Images trouées des blocs (feuillages, grillages, bords de lettres, taches…) : chaque point est plein ou vide, jamais entre les deux.

Le jeu des joueurs dessine le terrain avec Embeddium 0.3.31, qui coupe les couches « cutout » ET « cutout_mipped » à 0,1 d'opacité (Minecraft seul : 0,5 pour
la seconde), sans mélange. Un point « à moitié vide » (bord adouci, ombre légère, reste de détourage) y est donc dessiné plein, avec sa couleur cachée, souvent
sombre : liserés, taches, mailles bouchées. Trouvé le 24/12 sur les arbres (carrés noirs derrière les feuilles).

Ce programme lit les modèles de nos mods, retient les images dessinées par une couche trouée et y cherche les points d'opacité comprise entre 0,1 et 0,5 dont un
modèle se sert. Il décide par groupe de points qui se touchent :
- le bord d'une partie pleine (lettre, feuille, barreau) est vidé ;
- un trait fin ou une plage que rien de plein ne borde (toile, câble, éclaboussure) devient plein : c'est déjà ce que montre le jeu ;
- dans une image que la couche « translucent » dessine aussi (caisses à vitre), les vraies vitres et leur tour ne sont jamais touchés, et rien n'est rempli.
Un point vidé reçoit la couleur des points pleins voisins : elle ne se voit pas, et aucun liseré ne peut en naître.

    python outils/images_trouees.py               liste ces images (rien n'est écrit)
    python outils/images_trouees.py --verifier    code de sortie 1 s'il en reste (verifier.py)
    python outils/images_trouees.py --corriger    corrige nos images à leur place

Il faut numpy et Pillow. Les jars des autres auteurs ne sont jamais touchés ; leurs images copiées dans notre pack imposé (outils/mipmaps.py) le sont.
"""
import argparse
import json
import re
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
JAMAIS = ("_gabarit", "banc", "capture", "events")                # jamais livrés aux joueurs (events : mis de côté ; à remettre avec lui)
BAS, MOITIE = 26, 128                                             # 0,1 et 0,5 d'opacité, sur 255
ASSEZ = 24                                                        # moins de points que cela dans une image : invisible, laissé
# couche choisie par le code et non par le modèle : (espace, début du modèle) -> couche
PAR_LE_CODE = [("crac", r"block/(metal_crate|claim|coeur|echelle|coffre)", "cutout"), ("heralisz_bunker", r"block/", "cutout_mipped")]
# images dessinées par le code, sans fichier de modèle -> couches
SANS_MODELE = [(r"heraliz_decors:block/(arbres|palmier)", {"cutout_mipped"}), (r"heraliz_loot:block/loot_hd\w*", {"cutout_mipped", "translucent"})]
# laissées comme elles sont, et pourquoi
LAISSEES = [(r"heralisz_bunker:block/doors/.*", "portes de HBM : ces points sont le tour de chaque morceau de porte dans l'image ; les vider ouvrirait des fentes")]
# blocs de Minecraft que notre pack habille et que Minecraft dessine en couche trouée
MINECRAFT = re.compile(r"minecraft:block/(iron_bars|.*_leaves|.*_sapling|cobweb|chain|ladder|rail|.*_rail|cauldron_.*|hopper_.*|lantern|soul_lantern|vine|.*_door_.*|.*_trapdoor|"
                       r"grass|fern|tall_grass_.*|large_fern_.*|dead_bush|seagrass|tall_seagrass_.*|kelp.*|sugar_cane|lily_pad|.*_tulip|poppy|dandelion|cornflower|allium|azure_bluet|"
                       r"oxeye_daisy|lily_of_the_valley|bamboo_.*|scaffolding_.*|campfire_.*|torch|redstone_torch.*|lever|tripwire_hook|brewing_stand.*|spawner|glow_lichen|hanging_roots)$")


def loc(s, ns="minecraft"):
    return s if ":" in s else ns + ":" + s


class Ressources:
    """Tous les modèles et toutes les images de nos modules."""

    def __init__(self, racine=RACINE):
        self.modeles, self.images, self.bruts, self._lus, self._txt = {}, {}, {}, {}, {}
        for m in sorted((racine / "modules").iterdir()):
            if m.name in JAMAIS:
                continue
            for a in sorted(m.glob("src/*/resources/**/assets")):
                for ns in (d for d in a.iterdir() if d.is_dir()):
                    for f in ns.glob("models/**/*.json"):
                        self.modeles.setdefault("%s:%s" % (ns.name, f.relative_to(ns / "models").with_suffix("").as_posix()), f)
                    for f in ns.glob("textures/**/*.png"):
                        self.images.setdefault("%s:%s" % (ns.name, f.relative_to(ns / "textures").with_suffix("").as_posix()), []).append(f)
                    self.bruts.setdefault(ns.name, []).append(ns)

    def lire(self, k):
        if k not in self._lus:
            o = None
            if k in self.modeles:
                try:
                    o = json.loads(self.modeles[k].read_text(encoding="utf8"))
                except ValueError:
                    pass
            self._lus[k] = o
        return self._lus[k]

    def texte(self, k, pres=None):
        """Fichier brut « espace:chemin » des ressources, ou voisin d'un autre."""
        ns, _, p = k.partition(":")
        for f in ([pres.parent / k] if pres else []) + [d / p for d in self.bruts.get(ns, [])]:
            if f.exists():
                if f not in self._txt:
                    self._txt[f] = f.read_text(encoding="utf8", errors="replace")
                return f, self._txt[f]
        return None, ""

    def chaine(self, k):
        """Le modèle et ses parents, du plus proche au plus lointain."""
        l, vus = [], set()
        while k and k not in vus:
            vus.add(k)
            o = self.lire(k)
            if o is None:
                break
            l.append(o)
            k = loc(o["parent"]) if isinstance(o.get("parent"), str) else None
        return l

    def obj(self, o):
        """[(image citée, [polygones dans l'image, de 0 à 1])] d'un modèle OBJ."""
        f, t = self.texte(loc(o["model"]))
        if not t:
            return []
        m = o.get("mtl_override") or next((x[1] for x in re.finditer(r"^mtllib\s+(\S+)", t, re.M)), None)
        mats, nom = {}, None
        for l in self.texte(loc(m) if ":" in m or o.get("mtl_override") else m, f)[1].splitlines() if m else ():
            q = l.split()
            if q[:1] == ["newmtl"]:
                nom = q[1]
            elif q[:1] == ["map_Kd"] and len(q) > 1:
                mats[nom] = q[-1]
        vt, out, nom = [], {}, None
        for l in t.splitlines():
            q = l.split()
            if q[:1] == ["vt"]:
                vt.append((float(q[1]), 1 - float(q[2]) if o.get("flip_v") else float(q[2])))
            elif q[:1] == ["usemtl"]:
                nom = q[1]
            elif q[:1] == ["f"] and nom in mats:
                i = [x.split("/") for x in q[1:]]
                if all(len(x) > 1 and x[1] for x in i):
                    out.setdefault(mats[nom], []).append([vt[int(x[1]) - 1 if int(x[1]) > 0 else int(x[1])] for x in i])
        return list(out.items())

    def usages(self, k):
        """[(couche, image, polygones ou None)] d'un modèle : lui-même, et chaque morceau d'un modèle composé."""
        def faces(e, nom, f):
            if "uv" in f:
                u = [x / 16 for x in f["uv"]]
            else:
                a, b = e.get("from", [0, 0, 0]), e.get("to", [16, 16, 16])
                i, j = (0, 2) if nom in ("up", "down") else (0, 1) if nom in ("north", "south") else (2, 1)
                u = [a[i] / 16, a[j] / 16, b[i] / 16, b[j] / 16] if j == 2 else [a[i] / 16, 1 - b[j] / 16, b[i] / 16, 1 - a[j] / 16]
            return [(u[0], u[1]), (u[2], u[1]), (u[2], u[3]), (u[0], u[3])]

        def morceau(l, herite):
            tex = {}
            for o in reversed(l):
                tex.update({a: b for a, b in (o.get("textures") or {}).items() if isinstance(b, str)})

            def image(r):
                for _ in range(8):
                    if not r.startswith("#"):
                        return loc(r)
                    r = tex.get(r[1:])
                    if r is None:
                        return None
            couche = next((q["render_type"] for q in l if isinstance(q.get("render_type"), str)), herite)
            enfants, trouve = False, False
            for q in l:                                              # forge:composite et compagnie : chaque enfant a sa couche
                for e in (q.get("children") or {}).values():
                    if isinstance(e, dict):
                        enfants = True
                        yield from morceau([e] + (self.chaine(loc(e["parent"])) if isinstance(e.get("parent"), str) else []), couche)
            for q in l:
                if q.get("loader") in ("forge:obj", "obj") and "model" in q:
                    for r, p in self.obj(q):
                        yield couche, image(r), p
                    trouve = True
                    break
                if q.get("elements"):
                    g = {}
                    for e in q["elements"]:
                        for n, f in (e.get("faces") or {}).items():
                            g.setdefault(f.get("texture", ""), []).append(faces(e, n, f))
                    for r, p in g.items():
                        yield couche, image(r), p
                    trouve = True
                    break
            if not trouve and not enfants:                            # modèle d'origine de Minecraft, ou lecteur à part : toute l'image
                for a, b in tex.items():
                    if a != "particle":
                        yield couche, image(b), None
        l = self.chaine(k)
        return [u for u in morceau(l, None) if u[1]] if l else []


def couches(R):
    """{image: [couches qui la dessinent, polygones des couches trouées (None : partout)]} pour les modèles de blocs."""
    o = {}
    for k in R.modeles:
        ns, _, p = k.partition(":")
        if not p.startswith("block/"):
            continue
        code = next((c for n, r, c in PAR_LE_CODE if n == ns and re.match(r, p)), None)
        for c, i, poly in R.usages(k):
            c = (c or code or "solid").rpartition(":")[2]
            q = o.setdefault(i, [set(), []])
            q[0].add(c)
            if c.startswith("cutout"):
                q[1] = None if poly is None or q[1] is None else q[1] + poly
    for i in R.images:
        for r, c in SANS_MODELE:
            if re.fullmatch(r, i):
                o[i] = [o.get(i, [set()])[0] | c, None]
        if MINECRAFT.match(i) and i not in o:
            o[i] = [{"cutout_mipped"}, None]
    return o


def masque(poly, H, L):
    """Points de l'image dont une face se sert."""
    import numpy as np
    from PIL import Image, ImageDraw
    if poly is None or any(min(min(q) for q in p) < -0.02 or max(max(q) for q in p) > 1.02 for p in poly):
        return np.ones((H, L), bool)
    im = Image.new("1", (L, H))
    d = ImageDraw.Draw(im)
    for p in poly:
        d.polygon([(min(max(x * L, 0), L - 0.01) - 0.5, min(max(y * H, 0), H - 0.01) - 0.5) for x, y in p], fill=1, outline=1)
    return np.array(im, bool)


def _voisins(v, f, vide):
    import numpy as np
    b = np.pad(v, 1, constant_values=vide)
    return f([b[1 + y:b.shape[0] - 1 + y, 1 + x:b.shape[1] - 1 + x] for y in (-1, 0, 1) for x in (-1, 0, 1) if x or y])


def _groupes(v):
    """Numéro du groupe (points qui se touchent, coins compris) de chaque point de v, dans l'ordre de numpy.nonzero."""
    import numpy as np
    H, L = v.shape
    num = np.full((H + 1, L + 2), -1, np.int64)                       # une marge : les voisins du bord existent
    y, x = np.nonzero(v)
    num[y + 1, x + 1] = np.arange(len(y))
    pere = list(range(len(y)))

    def tete(i):
        while pere[i] != i:
            pere[i] = pere[pere[i]]
            i = pere[i]
        return i
    for dy, dx in ((0, -1), (-1, -1), (-1, 0), (-1, 1)):
        w = num[y + 1 + dy, x + 1 + dx]
        for i in np.nonzero(w >= 0)[0].tolist():
            p, q = tete(i), tete(int(w[i]))
            if p != q:
                pere[max(p, q)] = min(p, q)
    return np.array([tete(i) for i in range(len(y))], np.int64)


def _coeurs(v):
    """Points de v dont le groupe a un vrai intérieur (12 points au moins entourés de tous côtés) : une plage, pas un simple bord."""
    import numpy as np
    o = np.zeros_like(v)
    if v.any():
        inv = np.unique(_groupes(v), return_inverse=True)[1]
        o[v] = (np.bincount(inv, weights=_voisins(v, np.logical_and.reduce, False)[v]) >= 12)[inv]
    return o


def decider(a, vitres=False):
    """(points à vider, points à remplir) d'une image RVBA ; vitres : la couche translucide s'en sert aussi."""
    import numpy as np
    al = a[..., 3].astype(int)
    demi, plein = (al >= BAS) & (al < MOITIE), al >= MOITIE
    if vitres:
        zone = _coeurs((al >= BAS) & (al < 250))
        for _ in range(3):
            zone |= _voisins(zone, np.logical_or.reduce, False)
        demi &= ~zone
    vider, remplir = np.zeros_like(demi), np.zeros_like(demi)
    if demi.any():
        inv = np.unique(_groupes(demi), return_inverse=True)[1]
        bord = np.bincount(inv, weights=_voisins(plein, np.logical_or.reduce, False)[demi]) >= 0.5 * np.bincount(inv)
        vider[demi] = bord[inv]
        remplir[demi] = ~bord[inv] & (not vitres)
    return vider, remplir


def nettoyer(a, vider, remplir):
    """L'image aux points décidés ; un point vidé prend la couleur des points pleins voisins."""
    import numpy as np
    o = a.copy()
    o[..., 3][remplir] = 255
    o[..., 3][vider] = 0
    n = (o[..., 3] >= MOITIE).astype(float)
    c = o[..., :3] * n[..., None]
    for _ in range(3):
        w = _voisins(n, np.add.reduce, 0)
        ici = vider & (n == 0) & (w > 0)
        for k in range(3):
            c[..., k][ici] = (_voisins(c[..., k], np.add.reduce, 0) / np.maximum(w, 1e-9))[ici]
        n[ici] = 1
    ici = vider & (n > 0)
    o[ici, :3] = np.clip(c[ici] + 0.5, 0, 255).astype(np.uint8)
    return o


def fautives(R=None):
    """[(points visibles, image, fichier, couches, vider, remplir)] des images trouées qui gardent des points à moitié vides."""
    import numpy as np
    from PIL import Image
    R, l = R or Ressources(), []
    for i, (c, poly) in sorted(couches(R).items()):
        if not any(q.startswith("cutout") for q in c) or any(re.fullmatch(r, i) for r, _ in LAISSEES):
            continue
        for f in R.images.get(i, []):
            a = np.array(Image.open(f).convert("RGBA"))
            if not ((a[..., 3] >= BAS) & (a[..., 3] < MOITIE)).any():
                continue
            v, p = decider(a, any(q.startswith("translucent") for q in c))
            n = int(((v | p) & masque(poly, *a.shape[:2])).sum())
            if n >= ASSEZ:
                l.append((n, i, f, sorted(c), v, p))
    return sorted(l, key=lambda q: -q[0])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--verifier", action="store_true")
    ap.add_argument("--corriger", action="store_true")
    ap.add_argument("--tout", action="store_true", help="cite chaque image")
    o = ap.parse_args()
    l = fautives()
    if o.corriger and l:
        import numpy as np
        from PIL import Image
        for n, i, f, c, v, p in l:
            Image.fromarray(nettoyer(np.array(Image.open(f).convert("RGBA")), v, p), "RGBA").save(f, optimize=True)
            print("[trouees] %s : %d point(s) vidé(s), %d rempli(s)" % (i, v.sum(), p.sum()))
        l = fautives()
    for n, i, f, c, v, p in l if o.tout else l[:12]:
        print("[trouees] %s : %d points à moitié vides, que le jeu dessine pleins" % (f.relative_to(RACINE).as_posix(), n))
    if len(l) > 12 and not o.tout:
        print("[trouees] … et %d autre(s) (--tout)" % (len(l) - 12))
    print("[trouees] %d image(s) trouée(s) à corriger%s" % (len(l), " : python outils/images_trouees.py --corriger" if l else ""))
    return 1 if l and o.verifier else 0


if __name__ == "__main__":
    sys.exit(main())
