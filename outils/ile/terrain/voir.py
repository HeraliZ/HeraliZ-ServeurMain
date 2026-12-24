"""Vues de l'île comme le jeu la dessine : vraies branches, feuilles ajourées, herbe nuancée, ciel et brume (hors du jeu).

    voir.py sortie.jpg "x,+1.7,z,lacet,tangage;..." [r=112] [vue=7] [L=960] [plan=1 : terrain et bâtiments de l'assembleur | plan=0 : terrain seul]"""
import os
import sys

S_ = "atelier"
os.environ.setdefault("HZ_CARTE", S_ + "/carte/monde/carte_nouvelle/region")
os.environ.setdefault("HZ_MINECRAFT", S_ + "/p2_fluidite_combat/mc/client.jar")
os.environ.setdefault("HZ_CACHE", S_ + "/paysage/tmp")
os.environ.setdefault("NUMBA_CACHE_DIR", S_ + "/ile/terrain/cache/nb")
sys.path[:0] = [S_ + "/ile", S_ + "/ile/terrain"]
import numpy as np
from PIL import Image

import apercu as AP
import blocs as B
sys.path.append("maquettes/visuel_24dec/outils/paysage")
import ambiance24 as A24
import apercu24
import touffes24 as Tf
import verdure24
import vues24

_V = {}


def _moteur():
    """moteur24 (herbe nuancée) avec les couleurs de sommets des props d'extérieur (trois tableaux de plus, voir ../rendu_obj.py)."""
    import importlib, moteur24
    t = open(moteur24.__file__).read(); v = t
    t = t.replace("q_lay, q_em,\n", "q_lay, q_em, q_c0, q_ca, q_cb,\n", 1)
    for i in range(3):
        k = "cc%d = c%d * teintes[ti, %d] * res[%d] * sh" % (i, i, i, i); assert k in t; t = t.replace(k, k + " * (q_c0[q, %d] + ms * q_ca[q, %d] + mt * q_cb[q, %d])" % (i, i, i))
    f = S_ + "/ile/terrain/cache/moteur24_couleurs.py"
    if not os.path.exists(f) or open(f).read() != t: open(f, "w").write(t)
    sys.path.append(S_ + "/ile/terrain/cache"); m = importlib.import_module("moteur24_couleurs"); simple = moteur24.rendre
    moteur24.rendre = lambda *a: simple(*a) if len(a) == 64 else m.rendre(*a)


_moteur()
import regle_branches as RB
_cat, _gen, _teinte = RB.categorie, RB.genre, None
def _propre(k): k = k.split("#")[0]; n = k.split("[")[0]; return k if n.count(":") == 1 else None                 # cases de débord des grands modèles
RB.categorie = lambda k: _cat(_propre(k)) if _propre(k) else RB.AIR
RB.genre = lambda k: _gen(_propre(k)) if _propre(k) and "#" not in k else 0


class SceneIle(AP.Scene):
    """Blocs [y, z, x] (identifiants de blocs.py) -> scène complète."""

    def __init__(self, A, org, biome):
        u, inv = np.unique(A, return_inverse=True)
        noms = [B.NOMS[i] or "minecraft:air" for i in u]; b = inv.reshape(A.shape).astype(np.uint16)
        if noms[0] != "minecraft:air": noms.insert(0, "minecraft:air"); b += 1
        super().__init__(b, noms, org, biome)
        apercu24.poser(self)
        for k in self.noms:                                          # rameaux : dessins du jeu, pas des boîtes provisoires
            if "apercu_branche" in k: AP._reel[k.split("[")[0]] = True
        self._cuire()
        try: self.t = Tf.SceneTouffes(self)
        except ValueError: self.t = None                              # aucune feuille ici


def photo(sc, cam, lacet, tangage, L=960, H=None, vue=7, heure=6000, champ=70.0, sur=1.5):
    if not _V: _V["v"], _V["n"] = verdure24.tables(), vues24.nuages_defaut()
    H = H or L * 9 // 16
    e = A24.Etat(neuf=True, tick=heure, froid=float("snowy" in sc.biome or "frozen" in sc.biome))
    kw = dict(L=int(L * sur), H=int(H * sur), vue=vue, champ=champ, tex_nuages=_V["n"], verdure=_V["v"])
    a = sc.t.image(cam, lacet, tangage, e, **kw) if sc.t is not None else A24.image(sc, cam, lacet, tangage, e, **kw)
    return Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8)).resize((L, H), Image.LANCZOS)


def ile(P, cx, cz, r=112, vegetation=True):
    """Scène d'un endroit de l'île (P : plan de l'assembleur)."""
    import assembler as AS
    x0, z0 = cx - r, cz - r
    A, _ = AS.zone(P, x0, z0, 2 * r, 2 * r, vegetation); B.raccorder(A, x0, z0)
    h = P["T"]["h"][max(0, z0 + 2048):z0 + 2048 + 2 * r, max(0, x0 + 2048):x0 + 2048 + 2 * r]
    bas, haut = max(-64, int(h.min()) - 6), min(319, int(h.max()) + 70); A = A[bas + 64:haut + 65]
    bio = AS.tables_matieres()[1].BIOMES[int(P["T"]["bio"][min(4095, max(0, cz + 2048)), min(4095, max(0, cx + 2048))])]
    return SceneIle(A, (x0, bas, z0), bio)


def plan_terrain():
    """Terrain seul (sans routes ni bâtiments)."""
    z = np.load(S_ + "/ile/terrain/terrain.npz"); T = {k: z[k] for k in z.files}; T["occupe"] = np.zeros_like(T["mat"], np.uint8)
    return {"T": T, "poses": [], "extra": []}


def main(a):
    o = dict(q.split("=", 1) for q in a[2:]); r, vue, L = int(o.get("r", 112)), int(o.get("vue", 7)), int(o.get("L", 960))
    import assembler as AS
    P = AS.charger_plan() if o.get("plan", "0") == "1" else plan_terrain()
    s = AS.surface(P["T"]); ims, sc, ou = [], None, None
    for q in a[1].split(";"):
        x, h, z, la, ta = q.split(","); x, z = float(x), float(z)
        if ou is None or max(abs(x - ou[0]), abs(z - ou[1])) > 24:
            an = np.radians(float(la)); ou = (x, z); sc = ile(P, int(x - np.sin(an) * r * 0.7), int(z + np.cos(an) * r * 0.7), r, o.get("veg", "1") == "1")
        y = float(s[int(z) + 2048, int(x) + 2048]) + float(h[1:]) if h[0] == "+" else float(h)
        ims.append(photo(sc, (x, y, z), float(la), float(ta), L, vue=vue, heure=int(o.get("heure", 6000))))
    c = 1 if len(ims) == 1 else 2; w, h_ = ims[0].size; im = Image.new("RGB", (w * c, h_ * ((len(ims) + c - 1) // c)))
    for i, q in enumerate(ims): im.paste(q, ((i % c) * w, (i // c) * h_))
    im.save(a[0], quality=88); print(a[0], im.size)


if __name__ == "__main__":
    main(sys.argv[1:])
