"""Côtes adoucies (29/12) : les deux falaises de bord de mer restées après terrain/collines.py, buttes.py et cuvettes.py, là où du bâti tenait l'ancien relief au ras de l'eau
(« c'est pas une colline, c'est une falaise » ; « des sortes de sphères qui montent un peu, un peu plat, et qui redescendent »).

    python terrain/coffre.py sortir ; python terrain/cotes.py [essai=dossier] ; python terrain/coffre.py ranger
    python terrain/cotes.py mesurer [dossier]        les chiffres seulement (marches de bord de mer par zone et sur toute l'île), sans rien écrire
    python terrain/cotes.py hauteurs                 la hauteur du sol sous chaque éolienne (à recopier dans villes/ferme_vent.py après la passe)
    python terrain/cotes.py vues avant|apres ; python terrain/cotes.py planche     images de l'aperçu (après un « assembler.py plan ») : maquettes/relief_28dec/cotes_avant_apres.jpg
    python terrain/cotes.py photos                   écrit le script de captures du vrai jeu : outils/capture/scripts/ci_cotes.json

Dans chaque zone (ZONES), et nulle part ailleurs :
- « sommet » : la butte descend avec tout ce qu'elle porte (éoliennes : le plateau passe de y 95 à y 80 ; il garde un cinquième de ses creux et de ses bosses). Les hauteurs
  écrites du lieu sont baissées d'autant (villes/ferme_vent.py, plan.py). Une seule fois : relancée, la passe ne redescend pas une butte déjà descendue.
- « replats » : un lieu à hauteur écrite qui descend avec le reste (poste d'observation enterré au sud-ouest des éoliennes : y 89 -> 80, villes/petits_lieux.py).
- plus aucune pente au-dessus de PENTE : on sort de l'eau à pied (« cote » : la berge, moins d'un bloc, comme les trois quarts des rivages de l'île), puis le sol monte en
  pente douce jusqu'au replat. Une rivière qui tombe dans la mer garde sa berge (l'eau ne bouge pas), qui descend ensuite en pente douce.
- Au Silo, le plateau, le puits et ses salles ne bougent pas (le fond du puits et la bouche de sa galerie de vidange sont au niveau de la mer) : seule la côte descend.
  « fixes » : l'aire de béton du puits garde son sol, et le terrain d'avant reste à son pied ; « abris » : la bouche de la galerie garde une butte de 8 blocs, sinon sa
  voûte de béton sortirait de terre.
- Dans la frange de FONDU blocs au bord de la zone, la côte voisine se raccorde sans mur : le sol peut y dépasser la pente, de plus en plus en allant vers le bord. Les
  chiffres sont donnés pour le cœur de la zone, puis pour cette frange.
On ne fait que baisser ; l'eau ne bouge pas ; une berge n'est jamais plus basse que son eau ; aucune cuvette fermée n'est créée (compté ici ; terrain/cuvettes.py ne regarde
que ses propres zones). La roche des falaises fondues redevient de l'herbe. Peut être relancé : la deuxième fois, rien ne bouge de plus d'un quart de bloc. La voie ferrée
est recalée comme dans collines.py (elle ne passe dans aucune des deux zones). Le bâti « tenu » qui a descendu est noté dans collines_tenus.npz, comme dans buttes.py.
Après la passe : python terrain/coffre.py ranger, les hauteurs écrites des lieux, puis le plan complet (assembler.py plan) et ses contrôles."""
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage as nd

ICI = Path(__file__).resolve().parent
ILE = ICI.parent
sys.path[:0] = [str(ILE), str(ICI)]
import collines as CO  # noqa: E402
import matieres as MA  # noqa: E402

MER, N = 62, 4096
PENTE, RIVE = 0.42, 5.0                        # pente la plus forte (celle de buttes.py) ; berge permise au bord d'une rivière
FONDU, JEU = 56, 24.0                          # au bord de la zone, le sol peut dépasser la pente de plus en plus : JEU blocs de plus au ras du bord, sur FONDU blocs (le « cœur » de la zone est en deçà)
GARDE = 0.2                                    # part des creux et des bosses que garde une butte descendue
ZONES = (
    dict(nom="ferme_vent", titre="Éoliennes du nord", boite=(400, -1175, 960, -760), cote=0.75,
         sommet=(690, -990, 120, 76.25, 0.15, 88),                   # x, z, rayon du cœur, plafond dans le cœur (y), montée du plafond par bloc au-delà, hauteur au-dessus de laquelle la butte n'a pas encore descendu
         replats=((559, -863, 593, -833, 80.0),)),                    # x0, z0, x1, z1, y : le poste d'observation enterré descend avec le plateau (hauteur écrite dans villes/petits_lieux.py)
    dict(nom="silo", titre="Silo", boite=(-1670, -1110, -1090, -700), cote=0.75,
         abris=((-1404, -1049, 14, 40, 8.0),),                       # x, z, rayon plein, rayon fondu, berge : la bouche de la galerie de vidange reste couverte
         fixes=(("octogone", -1400, -972, 19, 28), ("boite", -1400, -984, -1360, -960))),     # l'aire de béton du puits, ses rails et son couvercle : hauteur écrite (villes/silo.py, Y)
)
f32 = np.float32


def lisse(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def detendre(F, fixe, pente=PENTE):
    """Plus aucune pente au-dessus de `pente` (un nombre, ou une carte : la pente permise pour entrer dans chaque case) : F(x) = min F(y) + pente x distance, à partir des cases
    fixes et des points bas. On ne fait que baisser."""
    s1 = np.broadcast_to(np.asarray(pente, f32), F.shape); s2 = s1 * f32(1.4142)
    for _ in range(2000):
        G = F.copy()
        for dz, dx, s in ((0, 1, s1), (0, -1, s1), (1, 0, s1), (-1, 0, s1), (1, 1, s2), (1, -1, s2), (-1, 1, s2), (-1, -1, s2)):
            R = np.roll(F, (dz, dx), (0, 1)) + s
            if dz == 1: R[0] = 1e4
            if dz == -1: R[-1] = 1e4
            if dx == 1: R[:, 0] = 1e4
            if dx == -1: R[:, -1] = 1e4
            np.minimum(G, R, out=G)
        G = np.where(fixe, F, G)
        if float(np.abs(G - F).max()) < 0.005: break
        F = G
    return F


def lire(T, s):
    h, n, e = T["h"][s], T["n"][s], T["eau"][s]
    hf = h.astype(f32) + n.astype(f32) / 8; E = e > -90
    mer = (E & (e <= MER)) | (~E & (hf < MER))
    return hf, E, mer, np.where(E, e, -99).astype(f32)


def cuvettes(hf, E, lv):
    """Nombre de cases au fond d'une cuvette fermée de plus de 3 blocs (comme terrain/cuvettes.py)."""
    import cuvettes as CU
    surf = np.where(E, np.maximum(lv, hf), hf); W = CU.inonder(surf); prof = (W - surf) * ~E
    lab, k = nd.label(prof > 0.3)
    if not k: return 0
    gros = np.zeros(k + 1, bool); gros[1:] = nd.maximum(prof, lab, range(1, k + 1)) >= CU.PROFOND
    return int(gros[lab].sum())


def chiffres(hf, E, mer, lv, bati=None, ou=None):
    """Plus grande marche au bord de la mer (sol à 3 cases ou moins de l'eau) ; pente la plus forte entre deux cases de terre voisines, à plus de 3 cases de la mer et hors des
    abords d'une rivière (elle tombe parfois dans la mer par une marche d'eau, qui ne bouge pas). `ou` : les cases comptées (toutes par défaut)."""
    terre = ~E & ~mer
    if ou is not None: terre = terre & ou
    dm = nd.distance_transform_edt(~mer); riv = nd.distance_transform_edt(~(E & ~mer)) < 8; cote_ = terre & (dm > 3) & ~riv
    pm = nd.maximum_filter(np.where(mer, f32(MER), f32(-99)), 7)
    if bati is not None: terre = terre & ~bati
    m1 = np.where(terre & (pm > 0), hf - MER, 0)
    g = np.zeros(hf.shape, f32)
    for ax in (0, 1):
        d = np.abs(np.diff(hf, axis=ax)); ok = np.minimum(cote_.take(range(1, hf.shape[ax]), ax), cote_.take(range(0, hf.shape[ax] - 1), ax))
        d = d * ok; pad = [(0, 0), (0, 0)]; pad[ax] = (0, 1); g = np.maximum(g, np.pad(d, pad))
    return dict(marche_mer=round(float(m1.max()), 1), bord_de_mer_au_dessus_de_10=int((m1 > 10).sum()), pente_max=round(float(g.max()), 2), pentes_au_dessus_de_0_55=int((g > PENTE + 0.13).sum())), m1


def adoucir(T):
    h0, n0, e0 = T["h"], T["n"], T["eau"]
    q = np.load(ICI / "collines_tenus.npz"); tenu = np.unpackbits(q["tenu"]).reshape(N, N).astype(bool) | (q["descendu"] != 0)
    yb, nn, m = h0.copy(), n0.copy(), T["mat"].copy(); bilan = []; baisse = np.zeros((N, N), f32)
    for Z in ZONES:
        x0, z0, x1, z1 = Z["boite"]; s = np.s_[z0 + 2048:z1 + 2048, x0 + 2048:x1 + 2048]
        hf, E, mer, lv = lire(T, s); zz, xx = np.mgrid[z0:z1, x0:x1]
        cuv0 = cuvettes(hf, E, lv)
        garde = np.zeros(hf.shape, bool)
        for g in Z.get("fixes", ()):
            if g[0] == "boite": garde |= (xx >= g[1]) & (xx <= g[3]) & (zz >= g[2]) & (zz <= g[4])
            else: garde |= (np.maximum(np.abs(xx - g[1]), np.abs(zz - g[2])) <= g[3]) & (np.abs(xx - g[1]) + np.abs(zz - g[2]) <= g[4])
        wg = lisse(0, 30, nd.distance_transform_edt(~garde)) if garde.any() else np.ones(hf.shape, f32)      # autour de ce qui est fixe, la butte ne descend pas : fondu sur 30 blocs
        bord = np.minimum(np.minimum(xx - x0, x1 - 1 - xx), np.minimum(zz - z0, z1 - 1 - zz)); wb = lisse(0, 40, bord)      # rien ne bouge au bord de la zone
        # ------------------------------------------------------------ la butte descend : tout ce qui dépasse le plafond n'en garde qu'une part
        B = hf.copy()
        if "sommet" in Z:
            cx, cz, r, y, p, haut = Z["sommet"]; d = np.hypot(xx - cx, zz - cz); cap = y + p * np.maximum(d - r, 0)
            if float(hf[d < r].max()) > haut:                                                     # une seule fois : relancée, la passe ne redescend pas la butte
                B = np.where(hf > cap, cap + GARDE * (hf - cap), hf); B = hf - (hf - B) * wg * wb
        for a, c, b, d, y in Z.get("replats", ()):                                                # un replat à hauteur écrite, et jamais plus de PENTE autour
            B = np.minimum(B, y + PENTE * nd.distance_transform_edt(~((xx >= a) & (xx <= b) & (zz >= c) & (zz <= d))).astype(f32))
        # ------------------------------------------------------------ près de la mer : une petite berge, puis jamais plus de PENTE
        cote = np.full(hf.shape, Z["cote"], f32)
        for ax, az, r0, r1, c in Z.get("abris", ()): cote = np.maximum(cote, Z["cote"] + (c - Z["cote"]) * (1 - lisse(r0, r1, np.hypot(xx - ax, zz - az))))
        fixe = E | mer | garde
        F = np.where(E & ~mer, lv + RIVE, np.maximum(B, MER + cote)).astype(f32); F = np.where(garde, hf, F)      # une plage ou un rocher au ras de l'eau compte comme la mer : la pente part de la berge
        jeu = JEU * np.clip(1 - bord / FONDU, 0, 1) + np.where(bord < 1, 1e3, 0)
        S = np.minimum(B, np.minimum(detendre(F, fixe), B) + jeu)                                # un plafond, pas un mélange : la côte d'à côté se raccorde sans mur, et relancée, la passe retrouve le même sol
        de, (iz, ix) = nd.distance_transform_edt(~E, return_indices=True); voisine = lv[iz, ix]
        S = np.where((de < 6) & (voisine > -90), np.maximum(S, voisine + 0.125 * np.minimum(de, 4)), S)        # jamais sous l'eau voisine
        if (E & ~mer).any():                                                                                  # une rivière qui tombe dans la mer garde sa berge, qui descend ensuite en pente douce
            dr, (iz, ix) = nd.distance_transform_edt(~(E & ~mer), return_indices=True)
            S = np.maximum(S, lv[iz, ix] + 0.125 * np.minimum(dr, 4) - PENTE * np.maximum(dr - 5, 0))
        if garde.any():                                                                                       # au pied de ce qui est fixe, le sol d'avant reste : pas de marche au bord d'une dalle
            dg, (iz, ix) = nd.distance_transform_edt(~garde, return_indices=True); S = np.maximum(S, hf[iz, ix] - PENTE * dg)
        S = np.where(fixe, hf, np.minimum(S, hf))
        change = ~fixe & (hf - S > 0.13)                                                                      # plus d'un huitième de bloc : l'arrondi ne relance rien
        y = np.floor(S).astype(np.int16); n = np.floor((S - y) * 8 + 0.5).astype(np.int16); y[n == 8] += 1; n[n == 8] = 0
        yb[s] = np.where(change, y, h0[s]); nn[s] = np.where(change, n, n0[s]).astype(np.uint8)
        croix = np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]])
        haute = nd.maximum_filter(np.where(E, e0[s], -99), footprint=croix); k = ~E & (haute > yb[s]); yb[s][k] = haute[k]; nn[s][k] = 0
        Sn = yb[s].astype(f32) + nn[s].astype(f32) / 8; baisse[s] = hf - Sn
        # ------------------------------------------------------------ la roche des falaises fondues redevient de l'herbe, avec quelques dalles
        pente = nd.uniform_filter(np.hypot(*np.gradient(Sn)), 3)
        nue = np.isin(m[s], (MA.ROCHE, MA.ROCHE_BRUNE, MA.FALAISE, MA.GRAVIER, MA.CORNICHE_HERBE, MA.CORNICHE_HERBE_BRUNE))
        fondu = nue & ~E & ~mer & (hf - Sn > 1.0) & (pente < 0.8)
        al = np.random.default_rng(29); g = nd.zoom(al.normal(size=(hf.shape[0] // 24 + 3, hf.shape[1] // 24 + 3)), 24, order=3)[:hf.shape[0], :hf.shape[1]]
        mz = m[s]; mz[fondu] = MA.HERBE; mz[fondu & (g > 1.1) & np.isin(T["mat"][s], (MA.ROCHE, MA.ROCHE_BRUNE, MA.FALAISE))] = MA.ROCHE
        coeur = bord >= FONDU
        bilan.append(dict(zone=Z["nom"], avant=chiffres(hf, E, mer, lv, ou=coeur)[0], apres=chiffres(Sn, E, mer, lv, ou=coeur)[0],
                          frange_avant=chiffres(hf, E, mer, lv, ou=~coeur)[0], frange_apres=chiffres(Sn, E, mer, lv, ou=~coeur)[0], cases_baissees=int(change.sum()), baisse_max=round(float((hf - Sn).max()), 1), hausse_max=round(float((Sn - hf).max()), 2),
                          bati_tenu_baisse=int((tenu[s] & (hf - Sn >= 1)).sum()), roche_fondue=int(fondu.sum()), cuvettes_avant=cuv0, cuvettes_apres=cuvettes(Sn, E, lv)))
    T.update(h=yb, n=nn, mat=m)
    return bilan, baisse, tenu


def ile(T, combien=5):
    """Sur toute l'île : les pires marches de bord de mer, hors bâti (ports, quais)."""
    hf, E, mer, lv = lire(T, np.s_[:, :])
    q = np.load(ICI / "collines_tenus.npz"); tenu = np.unpackbits(q["tenu"]).reshape(N, N).astype(bool) | (q["descendu"] != 0)
    c, m1 = chiffres(hf, E, mer, lv, nd.binary_dilation(tenu, iterations=6))
    lab, k = nd.label(nd.binary_dilation(m1 > 10, iterations=12)); o = []
    for i, sl in enumerate(nd.find_objects(lab)):
        w = (lab[sl] == i + 1) & (m1[sl] > 10); a = np.argwhere(w & (m1[sl] == m1[sl][w].max()))[0]
        o.append((float(m1[sl][w].max()), int(a[1] + sl[1].start - 2048), int(a[0] + sl[0].start - 2048), int(w.sum())))
    o.sort(reverse=True)
    return ["toute l'île, hors bâti : plus grande marche de bord de mer %.1f blocs ; %d cases au-dessus de 10 blocs, en %d endroits" % (c["marche_mer"], c["bord_de_mer_au_dessus_de_10"], len(o))] + \
           ["   %.1f blocs vers (%d, %d), %d cases" % q for q in o[:combien]]


# ---------------------------------------------------------------------------------------------------- images de l'aperçu
VUES = (("Éoliennes, depuis la mer (ouest)", (490, -1150, 800, -880), (505.0, 70.0, -1015.0), 262, -6),
        ("Éoliennes, depuis le plateau", (500, -1150, 800, -880), (668.0, "+16", -985.0), 118, 16),
        ("Silo, depuis la mer (nord)", (-1540, -1110, -1260, -900), (-1392.0, 70.0, -1098.0), 4, -6),
        ("Silo, depuis le plateau", (-1540, -1110, -1260, -900), (-1400.0, "+14", -985.0), 182, 15))
IMAGES = ILE / "cache" / "cotes"
PLANCHE = ILE.parent.parent / "maquettes" / "relief_28dec" / "cotes_avant_apres.jpg"


def vues(quand):
    sys.path.insert(0, str(ILE / "villes"))
    import assembler as AS
    import _essai as ES
    AS.R.charger(); P = AS.charger_plan(); sol = AS.surface(P["T"]); IMAGES.mkdir(parents=True, exist_ok=True)
    for i, (_, (x0, z0, x1, z1), (x, y, z), la, ta) in enumerate(VUES):
        sc = ES.scene(P, x0, z0, x1, z1, haut=150)
        if isinstance(y, str): y = float(sol[int(z) + 2048, int(x) + 2048]) + float(y)
        ES.photo(sc, (x, y, z), la, ta, 960, 540, 70, 1.5, 24).save(IMAGES / ("%s_%d.jpg" % (quand, i)), quality=92); print(quand, i, flush=True)


def planche():
    from PIL import Image, ImageDraw
    import apercu as AP
    L, H, M = 960, 540, 10
    im = Image.new("RGB", (2 * L + M, 60 + len(VUES) * (H + 34)), (24, 24, 26)); d = ImageDraw.Draw(im)
    f1, f2 = AP.police(26), AP.police(18, False)
    d.text((12, 14), "Côtes adoucies : à gauche avant, à droite après (terrain/cotes.py)", fill=(245, 245, 245), font=f1)
    for i, v in enumerate(VUES):
        y = 60 + i * (H + 34)
        for k, quand in enumerate(("avant", "apres")):
            f = IMAGES / ("%s_%d.jpg" % (quand, i))
            if f.exists(): im.paste(Image.open(f).resize((L, H)), (k * (L + M), y))
        d.text((8, y + H + 6), v[0], fill=(235, 235, 235), font=f2)
    PLANCHE.parent.mkdir(parents=True, exist_ok=True); im.save(PLANCHE, quality=90); print(PLANCHE, im.size)


JEU_VUES = (("eoliennes_depuis_la_mer", 0, None), ("eoliennes_depuis_le_plateau", 1, None), ("silo_depuis_la_mer", 2, None), ("silo_depuis_le_plateau", 3, (-1395.0, "+14", -1003.0)))   # au Silo, à côté du puits
SCRIPT = ILE.parent / "capture" / "scripts" / "ci_cotes.json"


def photos():
    """Écrit le script de captures du vrai jeu : les quatre vues de la planche, en deux temps (hauteur fixe, attente, puis posé sur le sol ou sur l'eau)."""
    import json
    z = np.load(ICI / "terrain.npz"); h, eau = z["h"], z["eau"]
    e = [{"attendre": 60}, {"fermer": True}, {"attendre": 20}, {"console": "gamemode spectator @j"}, {"cacher_hud": True}, {"console": "cycle pause"}, {"console": "cycle heure 12:00"}, {"console": "weather clear 100000"}]
    for nom, i, ou in JEU_VUES:
        _, _, (x, y, zz), la, ta = VUES[i]
        if ou: x, y, zz = ou
        sol = max(int(h[int(np.floor(zz)) + 2048, int(np.floor(x)) + 2048]), int(eau[int(np.floor(zz)) + 2048, int(np.floor(x)) + 2048])) + 1       # le dessus du sol ou de l'eau
        dy = float(y) if isinstance(y, str) else y - sol
        e += [{"console": "execute in minecraft:overworld run tp @j %.1f %.2f %.1f %d %d" % (x, sol + dy, zz, la, ta)}, {"attendre": 150},
              {"console": "execute in minecraft:overworld positioned %.1f 0 %.1f positioned over motion_blocking_no_leaves run tp @j ~ ~%.2f ~ %d %d" % (x, zz, dy, la, ta)}, {"attendre": 20},
              {"regard": [la, ta]}, {"attendre": 14}, {"capture": nom}]
    e += [{"console": "diag etat"}, {"attendre": 40}, {"fin": True}]
    SCRIPT.write_text(json.dumps({"_lisez_moi": ["Côtes adoucies (29/12) : les deux anciennes falaises de bord de mer, sous les éoliennes du nord et sous le Silo, vues depuis la mer et depuis le plateau,",
                                                 "sur la carte de la Release « carte-ile ». Écrit par un programme : python outils/ile/terrain/cotes.py photos"],
                                  "options": {"vue": 8, "largeur": 1600, "carte": "carte-ile"}, "depart": 120, "etapes": e}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(SCRIPT, len(JEU_VUES), "captures")


def hauteurs():
    sys.path.insert(0, str(ILE / "villes"))
    import ferme_vent as FV
    z = np.load(ICI / "terrain.npz"); h, n = z["h"], z["n"]
    for x, zz, y, *_ in FV.MATS:
        r = (h[zz - 10 + 2048:zz + 11 + 2048, x - 25 + 2048:x + 26 + 2048] + n[zz - 10 + 2048:zz + 11 + 2048, x - 25 + 2048:x + 26 + 2048] / 8.0)
        print("mât (%d, %d) : écrit %d ; sol au pied %d, sous l'éolienne de %.1f à %.1f, médiane %.1f" % (x, zz, y, h[zz + 2048, x + 2048], r.min(), r.max(), np.median(r)))


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["vues"]: vues(a[1]); raise SystemExit
    if a[:1] == ["planche"]: planche(); raise SystemExit
    if a[:1] == ["hauteurs"]: hauteurs(); raise SystemExit
    if a[:1] == ["photos"]: photos(); raise SystemExit
    if a[:1] == ["mesurer"]:
        z = np.load((Path(a[1]) if len(a) > 1 else ICI) / "terrain.npz"); T = {k: z[k] for k in ("h", "n", "eau")}
        for Z in ZONES:
            x0, z0, x1, z1 = Z["boite"]; hf, E, mer, lv = lire(T, np.s_[z0 + 2048:z1 + 2048, x0 + 2048:x1 + 2048]); zz, xx = np.mgrid[z0:z1, x0:x1]
            coeur = np.minimum(np.minimum(xx - x0, x1 - 1 - xx), np.minimum(zz - z0, z1 - 1 - zz)) >= FONDU
            print(Z["nom"], "cœur", chiffres(hf, E, mer, lv, ou=coeur)[0], "frange", chiffres(hf, E, mer, lv, ou=~coeur)[0], "cuvettes", cuvettes(hf, E, lv))
        for l in ile(T): print(l)
        raise SystemExit
    essai = next((Path(q.split("=", 1)[1]) for q in a if q.startswith("essai=")), None)
    z = np.load(ICI / "terrain.npz"); T = {k: z[k] for k in z.files}; avant = {k: T[k].copy() for k in ("h", "n", "eau")}
    bilan, baisse, tenu = adoucir(T)
    for b in bilan: print(b)
    dans = np.zeros((N, N), bool)
    for Z in ZONES: dans[Z["boite"][1] + 2048:Z["boite"][3] + 2048, Z["boite"][0] + 2048:Z["boite"][2] + 2048] = True
    bouge = (T["h"] != avant["h"]) | (T["n"] != avant["n"])
    print("  cases d'eau changées : %d ; sol sous l'eau changé : %d ; cases changées hors des zones : %d" % (int((T["eau"] != avant["eau"]).sum()), int(((avant["eau"] > -90) & bouge).sum()), int((bouge & ~dans).sum())))
    for l in CO.controle(T, avant["eau"]) + CO.rail(avant, T, ecrire=not essai) + ile(T): print("  ", l)
    if essai: essai.mkdir(parents=True, exist_ok=True); np.savez_compressed(essai / "terrain.npz", **T)
    else:
        q = np.load(ICI / "collines_tenus.npz"); d = np.clip(np.floor(baisse + 0.5), 0, 100).astype(np.int16) * tenu       # le bâti tenu qui a descendu : noté, comme dans buttes.py
        np.savez_compressed(ICI / "collines_tenus.npz", tenu=np.packbits(np.unpackbits(q["tenu"]).reshape(N, N).astype(bool) & (d == 0)), descendu=np.clip(q["descendu"].astype(np.int16) - d, -127, 127).astype(np.int8))
        np.savez_compressed(ICI / "terrain.npz", **T)
        from terrain import empreinte
        empreinte(T)
