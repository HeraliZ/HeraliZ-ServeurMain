"""Pile des ressources, comme dans le jeu : Minecraft < mods < packs textures < herbe < heraliz_terrain [< textures proposées].

Les images de Minecraft et des autres auteurs ne servent qu'à dessiner les vues : aucune n'est copiée dans ce dossier.
Minecraft : son jar (celui du lanceur, outils/chemins.py) ou un dossier qui contient assets/minecraft/..."""
import io
import json
import sys
import zipfile
from pathlib import Path

import numpy as np
from PIL import Image

DEPOT = Path(__file__).resolve().parents[4]
sys.path.append(str(DEPOT / "outils"))
import chemins  # noqa: E402

JAMAIS = ("_gabarit", "banc", "capture", "events")                  # modules jamais livrés aux joueurs (construire.py)
MINECRAFT = chemins.LANCEUR / "versions" / "1.20.1" / "1.20.1.jar"


class Archive:
    def __init__(self, f):
        self.nom, self.z = Path(f).name, zipfile.ZipFile(f)
        self.noms = {n[7:] for n in self.z.namelist() if n.startswith("assets/")}

    def a(self, rel):
        return rel in self.noms

    def lire(self, rel):
        return self.z.read("assets/" + rel)


class Dossier:
    def __init__(self, assets, nom):
        self.r, self.nom = Path(assets), nom

    def a(self, rel):
        return (self.r / rel).is_file()

    def lire(self, rel):
        return (self.r / rel).read_bytes()


class Pile:
    """Couches du bas vers le haut ; essais : dossiers « assets » posés tout en haut (textures proposées)."""

    def __init__(self, minecraft=None, essais=()):
        m = Path(minecraft or MINECRAFT)
        if not m.exists():
            sys.exit("Minecraft 1.20.1 introuvable : %s (option --minecraft : son jar, ou un dossier avec assets/)" % m)
        c = [Dossier(m / "assets", "Minecraft") if m.is_dir() else Archive(m)]
        for d in (chemins.MODS_TIERS, chemins.MODS_TIERS_CLIENT):
            c += [Archive(j) for j in sorted(d.glob("*.jar"))]
        for mod in sorted(chemins.MODS.iterdir()):
            if mod.is_dir() and mod.name not in JAMAIS:
                for s in ("client", "commun", "main"):
                    if (mod / "src" / s / "resources/assets").is_dir():
                        c.append(Dossier(mod / "src" / s / "resources/assets", "module " + mod.name))
        rp = chemins.MODS / "interface/src/main/resources/resourcepacks"
        c += [Dossier(rp / "textures/assets", "pack textures"), Dossier(rp / "herbe/assets", "pack herbe"),
              Dossier(chemins.MODS / "monde/src/client/resources/resourcepacks/heraliz_terrain/assets", "pack heraliz_terrain")]
        self.couches = c + [Dossier(e, "proposé") for e in essais]
        self._qui, self._json, self._tex = {}, {}, {}

    def qui(self, rel):
        """Couche la plus haute qui a ce fichier (None : aucune)."""
        if rel not in self._qui:
            self._qui[rel] = next((c for c in reversed(self.couches) if c.a(rel)), None)
        return self._qui[rel]

    def lire(self, rel):
        c = self.qui(rel)
        return c.lire(rel) if c else None

    def json(self, rel):
        if rel not in self._json:
            b = self.lire(rel)
            try:
                self._json[rel] = json.JSONDecoder(strict=False).raw_decode(b.decode("utf-8-sig").lstrip())[0] if b else None
            except ValueError as e:
                print("[rendu] illisible :", rel, e)
                self._json[rel] = None
        return self._json[rel]

    @staticmethod
    def loc(s):
        return s.split(":", 1) if ":" in s else ("minecraft", s)

    def modele(self, loc):
        return self.json("%s/models/%s.json" % tuple(self.loc(loc)))

    def texture(self, loc):
        """(1re image RGBA, nom de la couche, nombre d'images de l'animation) ou None."""
        if loc in self._tex:
            return self._tex[loc]
        rel = "%s/textures/%s.png" % tuple(self.loc(loc))
        c, r = self.qui(rel), None
        if c:
            a = np.asarray(Image.open(io.BytesIO(c.lire(rel))).convert("RGBA"), np.uint8)
            meta, nb = None, 1
            for cc in reversed(self.couches[self.couches.index(c):]):   # .mcmeta : du haut jusqu'à la couche de l'image
                if cc.a(rel + ".mcmeta"):
                    try:
                        meta = json.loads(cc.lire(rel + ".mcmeta").decode("utf-8-sig"))
                    except ValueError:
                        pass
                    break
            an = meta.get("animation") if isinstance(meta, dict) else None
            if isinstance(an, dict):
                k = min(a.shape[:2])
                w, h = an.get("width"), an.get("height")
                w, h = w or (a.shape[1] if h else k), h or (a.shape[0] if w else k)
                a, nb = a[:h, :w], a.shape[0] // h
            r = (a, c.nom, nb)
        self._tex[loc] = r
        return r


# ------------------------------------------------------------------------------------------------ états -> variantes
def proprietes(cle):
    if "[" not in cle:
        return cle, {}
    n, r = cle[:-1].split("[", 1)
    return n, dict(kv.split("=", 1) for kv in r.split(",") if kv)


def _correspond(cond, pr):
    for k, v in cond.items():
        if k == "OR":
            ok = any(_correspond(c, pr) for c in v)
        elif k == "AND":
            ok = all(_correspond(c, pr) for c in v)
        else:
            ok = pr.get(k) in (str(v).lower() if isinstance(v, bool) else str(v)).split("|")
        if not ok:
            return False
    return True


def variantes(pile, cle):
    """Parties d'un état de bloc : [[(poids, {model, x, y, uvlock}), ...], ...]."""
    n, pr = proprietes(cle)
    bs = pile.json("%s/blockstates/%s.json" % tuple(pile.loc(n)))
    if bs is None:
        return []
    liste = lambda v: [(x.get("weight", 1), x) for x in (v if isinstance(v, list) else [v])]  # noqa: E731
    if "variants" in bs:
        for c, v in bs["variants"].items():
            if all(pr.get(k, x) == x for k, x in (kv.split("=", 1) for kv in c.split(",") if "=" in kv)):
                return [liste(v)]
        return []
    return [liste(p["apply"]) for p in bs.get("multipart", []) if "when" not in p or _correspond(p["when"], pr)]
