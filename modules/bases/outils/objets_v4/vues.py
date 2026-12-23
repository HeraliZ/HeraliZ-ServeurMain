#!/usr/bin/env python3
"""
Vues « comme en jeu » : perspective (champ 70°), points de texture nets (pas de lissage), ombrage par face de Minecraft (dessus 1,
nord / sud 0,8, est / ouest 0,6, dessous 0,5, selon le sens de la face AVANT rotation, comme le jeu le fait pour les pièces qui
bougent), pièces lumineuses à pleine clarté. Sol et mur : les nouvelles matières des bases (maquettes/bases_v4).
"""
import math

import numpy as np
from PIL import Image, ImageDraw

from base import DEPOT, cm

MURS = DEPOT / "maquettes/bases_v4/assets/crac/textures/block/building"
OMBRE = {"up": 1.0, "down": 0.5, "north": 0.8, "south": 0.8, "west": 0.6, "east": 0.6}


def quads(elements, tex, transfos=()):
    """Comme coffres_modeles.quads_elements, avec l'ombrage du sens d'origine de la face."""
    out = []
    for el in elements:
        for (c, uv, t, ombre), f in zip(cm.quads_elements([el], tex, transfos), el["faces"]):
            out.append((c, uv, t, OMBRE[f] if ombre else -1.0))          # -1 : pleine lumière, même la nuit
    return out


def quads_objet(cf, t=0.0, decal=(0, 0, 0)):
    out = []
    for os_, els in cf.groupes.items():
        tr, o = [], cf.m.os.get(os_)
        while o is not None and o.nom in cf.m.mouvements:
            tr.append(cf.m.mouvements[o.nom](t))
            o = cf.m.os.get(o.parent) if o.parent else None
        tr.append(("decal", decal))
        out += quads(els, cf.tex, tr)
    return out


_murs = {}


def matiere(palier, face):
    k = (palier, face)
    if k not in _murs:
        _murs[k] = np.asarray(Image.open(MURS / palier / f"{face}.png").convert("RGBA"), float) / 255
    return _murs[k]


def decor(x0, x1, z0, z1, mur_z=None, palier="wood", sol="wood", haut=48, mur_x=None):
    """Sol (y = 0) et murs, par carreaux de 16 px (textures de 48 px)."""
    out = []
    ts, tm = matiere(sol, "floor"), matiere(palier, "wall")

    def carreau(coins, u, v, tex, lum):
        k = tex.shape[0] / 48
        uv = np.array([(u, v), (u, v + 16), (u + 16, v + 16), (u + 16, v)], float) * k
        out.append((np.array(coins, float), uv, tex, lum))
    for x in range(x0, x1, 16):
        for z in range(z0, z1, 16):
            carreau([(x, 0, z), (x, 0, z + 16), (x + 16, 0, z + 16), (x + 16, 0, z)], x % 48, z % 48, ts, 1.0)
        if mur_z is not None:
            for y in range(0, haut, 16):
                carreau([(x + 16, y + 16, mur_z), (x + 16, y, mur_z), (x, y, mur_z), (x, y + 16, mur_z)], (-x - 16) % 48, (32 - y) % 48, tm, 0.8)
    if mur_x is not None:
        for z in range(z0, z1, 16):
            for y in range(0, haut, 16):
                carreau([(mur_x, y + 16, z), (mur_x, y, z), (mur_x, y, z + 16), (mur_x, y + 16, z + 16)], z % 48, (32 - y) % 48, tm, 0.6)
    return out


def photo(qs, oeil, cible, taille=(960, 540), champ=70.0, sur=2, fond=((150, 176, 205), (186, 203, 220)), lumiere=1.0):
    """Vue en perspective. oeil, cible : px du modèle. sur : sur-échantillonnage (réduit à la fin)."""
    W, H = taille[0] * sur, taille[1] * sur
    oeil, cible = np.array(oeil, float), np.array(cible, float)
    av = cible - oeil
    av /= np.linalg.norm(av)
    dr = np.cross(av, [0, 1, 0])
    dr /= np.linalg.norm(dr)
    ht = np.cross(dr, av)
    foc = (H / 2) / math.tan(math.radians(champ) / 2)
    t = np.linspace(0, 1, H)[:, None, None]
    img = np.broadcast_to(np.array(fond[0]) / 255 * (1 - t) + np.array(fond[1]) / 255 * t, (H, W, 3)).copy()
    zb = np.zeros((H, W))                                   # 1 / profondeur (grand = proche)
    for coins, uv, tex, lum in qs:
        n = np.cross(coins[1] - coins[0], coins[3] - coins[0])
        if np.dot(n, oeil - coins[0]) <= 0:
            continue
        p = coins - oeil
        X, Y, Z = p @ dr, p @ ht, p @ av
        if (Z < 1.0).any():
            if (Z < 1.0).all():
                continue
            Z = np.maximum(Z, 1.0)
        sx, sy, iz = W / 2 + foc * X / Z, H / 2 - foc * Y / Z, 1 / Z
        h_, w_ = tex.shape[:2]
        for idx in ((0, 1, 2), (0, 2, 3)):
            i = list(idx)
            ax, bx, cx = sx[i]
            ay, by, cy = sy[i]
            x0, x1 = int(max(0, math.floor(min(ax, bx, cx)))), int(min(W - 1, math.ceil(max(ax, bx, cx))))
            y0, y1 = int(max(0, math.floor(min(ay, by, cy)))), int(min(H - 1, math.ceil(max(ay, by, cy))))
            den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
            if x1 < x0 or y1 < y0 or abs(den) < 1e-9:
                continue
            gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
            l1 = ((by - cy) * (gx - cx) + (cx - bx) * (gy - cy)) / den
            l2 = ((cy - ay) * (gx - cx) + (ax - cx) * (gy - cy)) / den
            l3 = 1 - l1 - l2
            ok = (l1 >= -1e-6) & (l2 >= -1e-6) & (l3 >= -1e-6)
            if not ok.any():
                continue
            zi = l1 * iz[i[0]] + l2 * iz[i[1]] + l3 * iz[i[2]]
            with np.errstate(divide="ignore", invalid="ignore"):
                u = (l1 * iz[i[0]] * uv[i[0], 0] + l2 * iz[i[1]] * uv[i[1], 0] + l3 * iz[i[2]] * uv[i[2], 0]) / zi
                v = (l1 * iz[i[0]] * uv[i[0], 1] + l2 * iz[i[1]] * uv[i[1], 1] + l3 * iz[i[2]] * uv[i[2], 1]) / zi
            tu = np.clip(np.nan_to_num(u), 0, w_ - 1e-3).astype(int)
            tv = np.clip(np.nan_to_num(v), 0, h_ - 1e-3).astype(int)
            c = tex[tv, tu]
            s = (slice(y0, y1 + 1), slice(x0, x1 + 1))
            ok &= (c[..., 3] > 0.5) & (zi > zb[s] + 1e-7)
            zb[s] = np.where(ok, zi, zb[s])
            img[s] = np.where(ok[..., None], c[..., :3] * (1.0 if lum < 0 else lum * lumiere), img[s])
    im = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8))
    return im.resize(taille, Image.LANCZOS) if sur > 1 else im


# =============================================================================================== objets actuels (dans le mod)
class Actuel:
    """L'objet tel qu'il est dans le mod : pièces fixes, pièces mobiles, texture."""

    def __init__(self, ob):
        import json
        B = cm.ASSETS / "models/block"
        lire = lambda n: json.loads((B / f"{n}.json").read_text(encoding="utf-8"))
        self.m = ob.m
        nom, fo = ob.nom, ob.m.forme
        self.groupes = {}
        if nom == "caisse_metal":
            f = lire("metal_crate_closed")
            cle, corps, tex = "couvercle", lire("metal_crate_open")["elements"], f["textures"]["1"]
            fixes = [e for e in corps if "rotation" not in e]
            self.groupes = {"corps": fixes, cle: [e for e in f["elements"] if e not in fixes]}
        elif nom in ("claim_block", "coeur_clan"):
            f = lire(nom)
            self.groupes, tex = {"corps": f["elements"]}, f["textures"]["0"]
        else:
            f = lire(f"{nom}_ouvert")
            tex = f["textures"]["0"]
            corps = list(f["elements"])
            if fo == "large":
                corps += cm.decaler_elements(lire(f"{nom}_annexe_ouvert")["elements"], 16.0, 0.0, 0.0)
            self.groupes["corps"] = corps
            for o in ob.m.os:
                if o != "corps":
                    self.groupes[o] = lire(f"{nom}_mobile_{o}")["elements"]
        self.tex = np.asarray(Image.open(cm.ASSETS / "textures" / (tex.split(":")[1] + ".png")).convert("RGBA"), float) / 255


# =============================================================================================== planche avant / après
def cadres(ob):
    """Points de vue selon la taille de l'objet : (nom, œil, cible, champ, ouverture)."""
    if ob.nom == "coeur_clan":
        return [("trois quarts", (-14, 24, -22), (8, 5.5, 8), 38, 0), ("de près", (-4, 17, -15), (8, 6.5, 8), 44, 0),
                ("de face", (8, 9, -26), (8, 6, 8), 34, 0), ("de loin", (-44, 28, -74), (8, 8, 8), 30, 0)]
    if ob.nom == "caisse_metal":
        return [("fermée", (-14, 23, -24), (8, 3.5, 8), 38, 0), ("de face", (8, 11, -24), (8, 4.5, 8), 36, 0),
                ("ouverte", (-8, 28, -26), (8, 5, 8), 42, 1), ("de loin", (-44, 28, -74), (8, 6, 8), 30, 0)]
    if ob.m.forme == "large" and ob.m.blocs.startswith("2"):
        return [("fermé, trois quarts", (-14, 27, -36), (15.5, 4.5, 8), 42, 0), ("fermé, de face", (16, 13, -36), (16, 6, 8), 40, 0),
                ("ouvert", (0, 38, -34), (16, 8, 9), 48, 1), ("de loin", (-44, 28, -84), (16, 8, 8), 34, 0)]
    return [("fermé, trois quarts", (-20, 29, -36), (8, 14.5, 8), 48, 0), ("fermé, de face", (8, 24, -40), (8, 16, 8), 42, 0),
            ("ouvert", (0, 28, -38), (6, 15, 6), 52, 1), ("de loin", (-44, 28, -84), (8, 14, 8), 34, 0)]


def planche(ob, monte, sortie, vues=None, taille=(520, 400), actuel=True, sur=2):
    """Avant (en haut) et après (en bas), mêmes vues."""
    vs = cadres(ob)
    if vues:
        vs = [vs[k] for k in vues]
    rangs = ([("AVANT", Actuel(ob))] if actuel else []) + [("APRÈS", monte)]
    W, H = taille
    im = Image.new("RGB", (len(vs) * W, len(rangs) * (H + 28)), (20, 22, 25))
    d = ImageDraw.Draw(im)
    fond_ = decor(-96, 128, -96, 16, mur_z=15.75, palier="stone", sol="wood", haut=64)
    for j, (nom, cf) in enumerate(rangs):
        for i, (vn, oeil, cible, champ, ouv) in enumerate(vs):
            r = photo(fond_ + quads_objet(cf, ouv), oeil, cible, taille, champ, sur)
            im.paste(r, (i * W, j * (H + 28) + 28))
            d.text((i * W + 10, j * (H + 28) + 4), f"{nom} · {vn}", font=cm.police(18, True), fill=(236, 150, 120) if nom == "AVANT" else (130, 220, 140))
    im.save(sortie)
    return im


if __name__ == "__main__":
    import sys
    import monter
    import objets
    nom, sortie = sys.argv[1:3]
    vs = [int(v) for v in sys.argv[3].split(",")] if len(sys.argv) > 3 else None
    ob = objets.faire(nom)
    mo = monter.ObjetMonte(ob)
    cm.controler([mo], arreter=False)
    print(nom, mo.nb_elements(), mo.atlas.size)
    print(planche(ob, mo, sortie, vs).size)
