"""Contrôle 7 : le terrain vu par les blocs. Sur la surface réelle (premier bloc plein en descendant, hors arbres, hors emprise des bâtiments de poses.json) :
colonnes isolées, trous isolés, crevasses étroites, vides sous le sol, eau qui tient toute seule, creux sous le niveau de la mer sans eau.

  python3 -I c7_terrain.py      -> sorties/c7_terrain.json
"""
import json
import os
import sys
from collections import Counter

import numpy as np
from scipy import ndimage as nd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import classes as K  # noqa: E402
import commun as C  # noqa: E402
import lecteur as L  # noqa: E402

MER = 62                                     # y de la surface de la mer (dernière case d'eau)


def eau_air():
    """Cases d'eau immobile (source) qui touchent de l'air sur un côté ou en dessous : x, y, z. Calculé une fois sur les régions (cache/eau_air.npz).
    L'herbe marine, les algues et l'eau qui coule ne comptent pas comme de l'air."""
    f = L.CACHE / "eau_air.npz"
    if f.exists():
        d = np.load(f)
        return d["x"], d["y"], d["z"], d["cote"], d["cx"], d["cy"], d["cz"]
    M = L.Monde(garde=1)
    eau = np.array([n.startswith("minecraft:water[level=0") for n in L.NOMS])
    air = np.array([n.split("[")[0] in ("minecraft:air", "minecraft:cave_air", "minecraft:void_air") for n in L.NOMS])
    xs, ys, zs, cs = [], [], [], []
    couche = np.array([n.startswith(("heraliz_decors:couche_", "minecraft:snow[")) or n.split("[")[0] in ("minecraft:sand", "minecraft:gravel", "minecraft:red_sand") or "_carpet" in n for n in L.NOMS])
    cx, cy, cz = [], [], []
    for rx, rz in L.regions():
        W = M.region(rx, rz)
        a = air[W]
        k = couche[W]                                            # couches de sol, sable, gravier, tapis : jamais au-dessus du vide
        k[1:] &= a[:-1]
        k[0] = False
        y, z, x = np.nonzero(k)
        cx.append((x + rx * 512).astype(np.int32)); cy.append((y - 64).astype(np.int16)); cz.append((z + rz * 512).astype(np.int32))
        del k
        e = eau[W]
        if not e.any():
            continue
        dessous = np.zeros(e.shape, bool)
        dessous[1:] = e[1:] & a[:-1]
        cote = np.zeros(e.shape, bool)
        cote[:, 1:, :] |= e[:, 1:, :] & a[:, :-1, :]
        cote[:, :-1, :] |= e[:, :-1, :] & a[:, 1:, :]
        cote[:, :, 1:] |= e[:, :, 1:] & a[:, :, :-1]
        cote[:, :, :-1] |= e[:, :, :-1] & a[:, :, 1:]
        y, z, x = np.nonzero(dessous | cote)
        xs.append((x + rx * 512).astype(np.int32)); ys.append((y - 64).astype(np.int16)); zs.append((z + rz * 512).astype(np.int32)); cs.append(cote[y, z, x])
        del e, a, dessous, cote
    x, y, z, c = (np.concatenate(v) if v else np.zeros(0, int) for v in (xs, ys, zs, cs))
    cx, cy, cz = (np.concatenate(v) if v else np.zeros(0, int) for v in (cx, cy, cz))
    np.savez_compressed(f, x=x, y=y, z=z, cote=c, cx=cx, cy=cy, cz=cz)
    return x, y, z, c, cx, cy, cz


def main():
    Ct = C.Carte(garde=2)
    S = C.Sol(("haut", "bloc", "eau", "creux", "fond", "flot", "floty"))
    # couche de béton : la dalle d'un ouvrage (toit de casemate, quai), jamais le terrain
    terr = (K.NAT | K.RTE | np.array([b.startswith("heraliz_decors:couche_") for b in K.BASES])) & np.array([b != "heraliz_decors:couche_beton" for b in K.BASES])
    Hh = S.haut.astype(np.float32)
    T = terr[S.bloc] & (S.haut > -900)
    mouille = (S.eau > S.haut) & (S.eau > -900)
    H = np.where(mouille, S.eau + 1.0, Hh + K.TOP[S.bloc]).astype(np.float32)
    # emprise des bâtiments (+3)
    E = np.zeros(H.shape, bool)
    for p in Ct.bat:
        E[max(0, p["z"] - 3 - S.z0):p["z"] + p["taille"][2] + 3 - S.z0, max(0, p["x"] - 3 - S.x0):p["x"] + p["taille"][0] + 3 - S.x0] = True
    bon = T | mouille
    # les colonnes qui ne sont pas du terrain (murs, objets, clôtures hors emprise) prennent la hauteur du terrain le plus proche
    ind = nd.distance_transform_edt(~bon, return_distances=False, return_indices=True)
    Hf = H[ind[0], ind[1]]
    del ind
    terre = T & ~mouille & ~E
    ile = np.zeros(H.shape, bool)
    ile[2048 - 2100 - S.z0 if False else max(0, -2048 - S.z0):2048 - S.z0, max(0, -2048 - S.x0):2048 - S.x0] = True
    out = {}
    defauts = []

    def lieux(x, z):
        return Ct.lieu(int(x), int(z))

    pres_eau = nd.binary_dilation(mouille, iterations=4)

    def amas(masque, valeur, nom, n=20, mini=1, tri="max"):
        lab, k = nd.label(masque, structure=np.ones((3, 3)))
        if not k:
            out[nom] = dict(nombre=0, pires=[])
            return []
        idx = np.arange(1, k + 1)
        mx = nd.maximum(valeur, lab, idx)
        aire = nd.sum(masque, lab, idx)
        pos = nd.maximum_position(valeur, lab, idx)
        sl = nd.find_objects(lab)
        rows = []
        for q in range(k):
            if aire[q] < mini:
                continue
            z, x = pos[q]
            s = sl[q]
            rows.append(dict(x=int(x + S.x0), y=int(Hh[z, x]) + 1, z=int(z + S.z0), valeur=float(mx[q]), cases=int(aire[q]), eau=bool(pres_eau[z, x]), long=int(max(s[0].stop - s[0].start, s[1].stop - s[1].start)),
                             large=int(min(s[0].stop - s[0].start, s[1].stop - s[1].start))))
        rows.sort(key=lambda r: -(r["valeur"] if tri == "max" else r["cases"]))
        out[nom] = dict(nombre=len(rows), pres_de_l_eau=sum(r["eau"] for r in rows), pires=rows[:n], par_lieu=dict(Counter(lieux(r["x"], r["z"]) for r in rows).most_common()))
        return rows
    # 1. colonnes isolées : ce qu'une ouverture 3 x 3 enlève
    P = Hf - nd.grey_opening(Hf, size=(3, 3))
    r = amas((P > 3) & terre, P, "colonnes_isolees")
    for q in r[:30]:
        defauts.append(dict(controle=7, type="colonne isolée", gravite="grave" if q["valeur"] >= 6 else "moyen", lieu=lieux(q["x"], q["z"]), x=q["x"], y=q["y"], z=q["z"],
                            detail="dépasse ses voisines de %.0f blocs (%d colonne(s))" % (q["valeur"], q["cases"])))
    # 2. trous isolés et crevasses : ce qu'une fermeture comble
    C3 = nd.grey_closing(Hf, size=(3, 3)) - Hf
    r = amas((C3 > 3) & terre, C3, "trous_isoles")
    for q in r[:30]:
        defauts.append(dict(controle=7, type="trou isolé", gravite="grave" if q["valeur"] >= 6 else "moyen", lieu=lieux(q["x"], q["z"]), x=q["x"], y=q["y"], z=q["z"],
                            detail="trou de %.0f blocs de profondeur, large de 1 à 2 (%d colonne(s))" % (q["valeur"], q["cases"])))
    C5 = nd.grey_closing(Hf, size=(5, 5)) - Hf
    r = amas((C5 > 4) & terre & ~(C3 > 3), C5, "crevasses", mini=3)
    for q in r[:30]:
        defauts.append(dict(controle=7, type="crevasse étroite", gravite="grave" if q["valeur"] >= 7 else "moyen", lieu=lieux(q["x"], q["z"]), x=q["x"], y=q["y"], z=q["z"],
                            detail="profonde de %.0f blocs, large de 3 à 4 au plus, longue de %d (%d colonnes)" % (q["valeur"], q["long"], q["cases"])))
    # 2 bis. falaises : marche de 6 blocs ou plus entre deux colonnes voisines (le propriétaire ne veut ni falaise ni pic)
    D = np.zeros(H.shape, np.float32)
    dz = np.abs(Hf[1:] - Hf[:-1]); dx = np.abs(Hf[:, 1:] - Hf[:, :-1])
    D[1:] = np.maximum(D[1:], dz); D[:-1] = np.maximum(D[:-1], dz)
    D[:, 1:] = np.maximum(D[:, 1:], dx); D[:, :-1] = np.maximum(D[:, :-1], dx)
    haut_cote = np.zeros(H.shape, bool)                          # on compte la colonne du haut de la marche
    haut_cote[1:] |= (Hf[1:] - Hf[:-1]) >= 6; haut_cote[:-1] |= (Hf[:-1] - Hf[1:]) >= 6
    haut_cote[:, 1:] |= (Hf[:, 1:] - Hf[:, :-1]) >= 6; haut_cote[:, :-1] |= (Hf[:, :-1] - Hf[:, 1:]) >= 6
    del dz, dx
    fal = haut_cote & T & ~E & ile
    au_bord = nd.binary_dilation(mouille, iterations=2)
    # terrain/buttes.py permet une petite falaise de 10 blocs au bord de la mer (COTE) et une berge de 5 (RIVE) : au-delà de 10, ou 6 et plus loin de l'eau, c'est un défaut
    out["falaises_colonnes"] = dict(total=int(fal.sum()), au_bord_de_l_eau=int((fal & au_bord).sum()), dans_les_terres=int((fal & ~au_bord).sum()),
                                    de_6_a_10=int((fal & (D <= 10)).sum()), de_11_a_15=int((fal & (D > 10) & (D <= 15)).sum()), de_16_a_20=int((fal & (D > 15) & (D <= 20)).sum()), plus_de_20=int((fal & (D > 20)).sum()),
                                    plus_de_10_au_bord_de_l_eau=int((fal & au_bord & (D > 10)).sum()), plus_de_10_dans_les_terres=int((fal & ~au_bord & (D > 10)).sum()))
    r = amas(fal & (D > 10), D, "falaises_de_plus_de_10", mini=3, tri="cases")
    for q in r[:30]:
        defauts.append(dict(controle=7, type="falaise de plus de 10 blocs", gravite="grave", lieu=lieux(q["x"], q["z"]), x=q["x"], y=q["y"], z=q["z"],
                            detail="mur de %.0f blocs d'un coup, sur %d colonnes (%d x %d)" % (q["valeur"], q["cases"], q["long"], q["large"])))
    r = amas(fal & ~au_bord & (D <= 10), D, "murs_de_terre_loin_de_l_eau", mini=4, tri="cases")
    for q in r[:12]:
        defauts.append(dict(controle=7, type="mur de terre de 6 à 10 blocs loin de l'eau", gravite="moyen", lieu=lieux(q["x"], q["z"]), x=q["x"], y=q["y"], z=q["z"],
                            detail="marche de %.0f blocs d'un coup, sur %d colonnes (%d x %d)" % (q["valeur"], q["cases"], q["long"], q["large"])))
    # 3. vide sous la carte
    sans_fond = (~S.fond) & ile
    rien = (S.haut < -900) & ile
    out["sans_fond"] = dict(colonnes=int(sans_fond.sum()), sans_aucun_bloc=int(rien.sum()))
    r = amas(sans_fond, np.ones(H.shape, np.float32), "trous_sur_le_vide", tri="cases")
    for q in r[:20]:
        defauts.append(dict(controle=7, type="trou sur le vide", gravite="grave", lieu=lieux(q["x"], q["z"]), x=q["x"], y=q["y"], z=q["z"], detail="%d colonne(s) sans fond à y = -64" % q["cases"]))
    # 4. vides sous le sol, hors bâtiments
    cr = S.creux.astype(np.float32)
    amas((cr >= 2) & terre, cr, "vides_sous_le_sol", mini=2, tri="cases")       # ponts, tunnels, souterrains : pour information, pas des défauts
    # 5. eau qui tient toute seule : cases d'eau immobile au contact de l'air sur un côté ou en dessous
    ex, ey, ez, ec, kx, ky, kz = eau_air()
    # 5 bis. couches de sol, sable ou gravier posées sur du vide (hors bâtiments)
    Kc = np.zeros(H.shape, np.float32)
    Ky = np.full(H.shape, -999, np.int16)
    ok = (kx >= S.x0) & (kx < S.x1) & (kz >= S.z0) & (kz < S.z1)
    np.add.at(Kc, (kz[ok] - S.z0, kx[ok] - S.x0), 1)
    np.maximum.at(Ky, (kz[ok] - S.z0, kx[ok] - S.x0), ky[ok])
    out["couches_sur_le_vide_cases"] = dict(total=int(ok.sum()), hors_batiments=int(((Kc > 0) & ~E).sum()), dans_les_lieux=int(((Kc > 0) & E).sum()))
    for nom, masque in (("couches_sur_le_vide", (Kc > 0) & ~E), ("couches_sur_le_vide_dans_un_lieu", (Kc > 0) & E)):
        r = amas(masque, Kc, nom, mini=1, tri="cases")
        for q in r:
            q["y"] = int(Ky[q["z"] - S.z0, q["x"] - S.x0])
        for q in r[:30 if nom == "couches_sur_le_vide" else 12]:
            b = Ct.M.bloc(q["x"], q["y"], q["z"]).split("[")[0].split(":")[1]
            defauts.append(dict(controle=7, type="sol posé sur du vide", gravite="grave" if q["cases"] >= 6 else "moyen", lieu=lieux(q["x"], q["z"]), x=q["x"], y=q["y"], z=q["z"],
                                detail="%d colonne(s) de %s sans rien dessous (%d x %d)" % (q["cases"], b, q["long"], q["large"])))
    Fl = np.zeros(H.shape, np.float32)
    Fy = np.full(H.shape, 999, np.int16)
    ok = (ex >= S.x0) & (ex < S.x1) & (ez >= S.z0) & (ez < S.z1)
    np.add.at(Fl, (ez[ok] - S.z0, ex[ok] - S.x0), 1)
    np.minimum.at(Fy, (ez[ok] - S.z0, ex[ok] - S.x0), ey[ok])
    out["eau_cases"] = dict(total=int(ok.sum()), sur_un_cote=int(ec[ok].sum()), par_dessous=int((~ec[ok]).sum()))
    for nom, masque in (("eau_a_l_air", (Fl > 0) & ~E), ("eau_a_l_air_dans_un_lieu", (Fl > 0) & E)):
        r = amas(masque, Fl, nom, mini=1, tri="cases")
        for q in r:
            q["y"] = int(Fy[q["z"] - S.z0, q["x"] - S.x0])
        if nom == "eau_a_l_air":
            for q in r[:30]:
                defauts.append(dict(controle=7, type="eau qui tient toute seule", gravite="grave" if q["cases"] >= 6 else "moyen", lieu=lieux(q["x"], q["z"]), x=q["x"], y=q["y"], z=q["z"],
                                    detail="%d colonne(s) d'eau au contact de l'air sur le côté ou dessous (jusqu'à %.0f cases l'une)" % (q["cases"], q["valeur"])))
    # 6. creux sous le niveau de la mer, sans eau
    sec = terre & (H <= MER) & ile
    r = amas(sec, (MER + 1 - H).astype(np.float32), "creux_sans_eau", mini=1, tri="cases")
    for q in r[:30]:
        defauts.append(dict(controle=7, type="creux sans eau sous le niveau de la mer", gravite="moyen" if q["cases"] >= 4 else "leger", lieu=lieux(q["x"], q["z"]), x=q["x"], y=q["y"], z=q["z"],
                            detail="%d colonne(s) à sec jusqu'à %.0f bloc(s) sous la mer" % (q["cases"], q["valeur"])))
    out["defauts"] = defauts
    out["surface"] = dict(terre=int(terre.sum()), sous_batiments=int((E & ile).sum()), eau=int((mouille & ile).sum()))
    json.dump(out, open(C.SORTIE / "c7_terrain.json", "w"), ensure_ascii=False, indent=0)
    for k, v in out.items():
        if isinstance(v, dict) and "pires" in v:
            print("== %s : %d dont %d près de l'eau ; par lieu %s" % (k, v["nombre"], v.get("pres_de_l_eau", 0), dict(list(v.get("par_lieu", {}).items())[:10])))
            for q in v["pires"][:20]:
                print("     %6d %4d %6d  valeur %.0f, %d colonnes, %d x %d%s" % (q["x"], q["y"], q["z"], q["valeur"], q["cases"], q["long"], q["large"], ", près de l'eau" if q["eau"] else ""))
        elif k != "defauts":
            print("==", k, v)


if __name__ == "__main__":
    main()
