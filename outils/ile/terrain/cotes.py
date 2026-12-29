"""Côtes adoucies (29/12) : les deux falaises de bord de mer restées après terrain/collines.py, buttes.py et cuvettes.py, là où du bâti tenait l'ancien relief au ras de l'eau
(« c'est pas une colline, c'est une falaise » ; « des sortes de sphères qui montent un peu, un peu plat, et qui redescendent »).

    python terrain/coffre.py sortir ; python terrain/cotes.py [essai=dossier] ; python terrain/coffre.py ranger
    python terrain/cotes.py partout [essai=dossier]  la règle générale (29/12, revue de la carte) : toute la côte de l'île, hors du bâti, sans liste de zones
    python terrain/cotes.py tenir                    avant « partout », après un « assembler.py plan » : les lieux à hauteur écrite entrent dans le bâti tenu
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
Après la passe : python terrain/coffre.py ranger, les hauteurs écrites des lieux, puis le plan complet (assembler.py plan) et ses contrôles.

« partout » (29/12, revue de la carte : 45 endroits de la côte tombaient encore de plus de 10 blocs dans la mer) : la même règle sans liste de zones.
- La mer est l'eau au niveau 62 d'un seul tenant de OCEAN cases au moins. De son bord, le sol ne monte plus que de PENTE (0,30 à 0,42 selon l'endroit, pour ne pas faire
  un talus de remblai) : on sort de l'eau à pied partout. L'arête qui resterait en haut de l'ancienne falaise est arrondie (ARRONDI).
- Ne bougent pas : le bâti tenu (collines_tenus.npz), la voie ferrée et RAIL blocs autour, les deux bouts de chaque pont à hauteur écrite (OUVRAGE), les « fixes » des
  zones. Au pied de ce qui ne bouge pas, le terrain d'avant reste en appui (pente PENTE) : jamais un bâtiment au bord d'un trou. Les routes et les chemins n'ont pas de
  hauteur écrite : leur tracé ne change pas et ils se reposent sur le sol au plan suivant.
- Une rivière ou un lac qui arrive à la côte garde ses berges : le sol ne passe jamais sous l'eau qu'il borde, ni sous une levée de quelques blocs autour d'elle.
- On ne fait que baisser ; aucune case d'eau ne change ; aucune cuvette fermée et sèche n'est créée (fonds). Un trou d'eau au niveau de la mer, au fond d'un puits de
  roche, devient une mare dans un vallon doux (« vallons d'eau » : comptés, voulus).
- La roche des falaises fondues redevient de l'herbe, de la neige ou du sable selon le biome ; au bord de la mer, une plage de sable ou de galets (PLAGE).
- SAUF : rectangles laissés de côté (aucun aujourd'hui). Peut être relancé : la deuxième fois, rien ne bouge.
- Presqu'île de la prison (plateau perché 11 à 17 blocs au-dessus de la mer) : même règle, rien de plus. La prison, son enceinte, sa route et le bout du pont sont du
  bâti tenu : ils gardent leur hauteur et le terrain d'avant reste en appui à leur pied ; la rive libre, elle, descend en pente douce jusqu'à l'eau.
Les aiguilles de roche plantées en mer au pied des anciennes falaises sont devenues des îlots bas et ronds (terrain/paysage.py, ilot)."""
import heapq
import json
import sys
from pathlib import Path

import numpy as np
from numba import njit
from scipy import ndimage as nd

ICI = Path(__file__).resolve().parent
ILE = ICI.parent
sys.path[:0] = [str(ILE), str(ICI)]
import bruit as BR  # noqa: E402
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


# ---------------------------------------------------------------------------------------------------- partout sur l'île (29/12, revue de la carte)
OCEAN = 40                                     # cases d'eau au niveau de la mer d'un seul tenant (en comptant les diagonales) : la mer, une lagune, un bras de mer ; en dessous, une flaque, qui garde sa berge
RAIL, OUVRAGE = 26.0, 16.0                     # tenu autour de la voie ferrée (ses hauteurs sont écrites dans routes/reseau.json) et des deux bouts d'un pont à hauteur écrite
SOUPLE = 0.12                                  # la pente permise varie de PENTE - SOUPLE à PENTE par grandes nappes : les courbes de niveau ne suivent pas le rivage au cordeau
ARRONDI = 3.0                                  # les arêtes du sol adouci sont arrondies sur quelques blocs (jamais une crête en toit)
PLAGE = (3.0, 8.0)                             # largeur de la plage au pied d'une ancienne falaise
SAUF = ()                                      # x0, z0, x1, z1 de rectangles laissés de côté. Vide depuis que la presqu'île de la prison y est passée (29/12, choix pris pour le
                                               # propriétaire, comme au Silo : le plateau bâti garde sa hauteur, enceinte, route et pont compris ; seule la rive descend à l'eau)


@njit(cache=True)
def _detendre(F, fixe, pente):
    """detendre(), mais par balayages aller et retour, toute l'île en quelques secondes, et avec seize voisins (les huit, plus les sauts du cavalier) : les courbes de niveau
    sont rondes, sans facettes à 45 degrés. pente : une carte."""
    H, W = F.shape; V = ((0, 1, 1.0), (1, 0, 1.0), (1, 1, 1.4142135), (1, -1, 1.4142135), (1, 2, 2.236068), (2, 1, 2.236068), (1, -2, 2.236068), (2, -1, 2.236068))
    for _ in range(200):
        pire = 0.0
        for sens in range(2):
            for a in range(H):
                i = a if sens == 0 else H - 1 - a
                for b in range(W):
                    j = b if sens == 0 else W - 1 - b
                    if fixe[i, j]: continue
                    p = pente[i, j]; v = F[i, j]; m = v
                    for di, dj, c in V:
                        for s in (-1, 1):
                            k, l = i + s * di, j + s * dj
                            if k < 0 or k >= H or l < 0 or l >= W: continue
                            w = F[k, l] + p * c
                            if w < m: m = w
                    if m < v:
                        if v - m > pire: pire = v - m
                        F[i, j] = m
        if pire < 0.005: break
    return F


def appui(source, valeur, pente=PENTE):
    """Le plus haut des cônes posés sur les cases `source` : max de valeur(y) - pente x distance. Le sol ne descend pas sous cet appui (pied d'un bâtiment, levée d'une rivière)."""
    F = np.where(source, -valeur, 1e4).astype(f32)
    return -_detendre(F, source.copy(), np.full(F.shape, pente, f32))


@njit(cache=True)
def _inonder(s):
    """cuvettes.inonder pour toute l'île : niveau jusqu'où l'eau monterait en chaque point si elle ne pouvait sortir que par le bord."""
    h, w = s.shape; W = np.zeros((h, w), np.float32); vu = np.zeros((h, w), np.bool_); tas = [(np.float32(0), 0, 0)]; tas.pop()
    for z in range(h):
        for x in range(w):
            if z == 0 or z == h - 1 or x == 0 or x == w - 1: W[z, x] = s[z, x]; vu[z, x] = True; tas.append((s[z, x], z, x))
    heapq.heapify(tas)
    while len(tas) > 0:
        v, z, x = heapq.heappop(tas)
        for a, c in ((z + 1, x), (z - 1, x), (z, x + 1), (z, x - 1)):
            if 0 <= a < h and 0 <= c < w and not vu[a, c]:
                vu[a, c] = True; u = s[a, c] if s[a, c] > v else v; W[a, c] = u; heapq.heappush(tas, (u, a, c))
    return W


def fonds(hf, E, lv, profond=3.0):
    """Cases au fond d'une cuvette fermée et sèche de plus de `profond` blocs, sur toute l'île (même règle que cuvettes()) ; à part, celles du vallon d'un plan d'eau (une
    mare ou un bras de mer coupé de la mer au fond de son creux : l'eau y est déjà, ce n'est pas un trou)."""
    surf = np.where(E, np.maximum(lv, hf), hf).astype(f32); prof = (_inonder(surf) - surf) * ~E
    lab, k = nd.label(prof > 0.3); vide = np.zeros(hf.shape, bool)
    if not k: return vide, vide
    i = range(1, k + 1); gros = np.zeros(k + 1, bool); gros[1:] = nd.maximum(prof, lab, i) >= profond
    mouille = np.zeros(k + 1, bool); mouille[1:] = nd.maximum(nd.binary_dilation(E, np.ones((3, 3))), lab, i) > 0
    return (gros & ~mouille)[lab], (gros & mouille)[lab]


def ocean(T):
    """La mer, ses lagunes et ses bras : l'eau au niveau de la mer d'un seul tenant sur OCEAN cases au moins."""
    lab, _ = nd.label((T["eau"] > -90) & (T["eau"] <= MER), np.ones((3, 3))); t = np.bincount(lab.ravel()); t[0] = 0
    return (t >= OCEAN)[lab]


def fixes():
    """Ce qui est bâti et ne bouge pas, hors de l'eau : le bâti tenu des villes, des hameaux et des lieux (collines_tenus.npz), la voie ferrée et les bouts des ponts à hauteur
    écrite (routes/reseau.json), les aires à hauteur écrite des zones (« fixes »). Les routes n'ont pas de hauteur écrite : comme les petites scènes posées à la hauteur du
    sol et leurs sentiers, elles suivent le terrain (leur tracé ne change pas)."""
    q = np.load(ICI / "collines_tenus.npz"); f = np.unpackbits(q["tenu"]).reshape(N, N).astype(bool) | (q["descendu"] != 0)
    d = json.loads((ILE / "routes/reseau.json").read_text(encoding="utf8")); zz, xx = np.ogrid[-2048:2048, -2048:2048]
    p = np.array(d["rail"]["points"], float)[:, [0, 2]]; p = np.concatenate([p, (p + np.roll(p, 1, 0)) / 2]); m = np.ones((N, N), bool)
    m[np.clip(np.floor(p[:, 1]).astype(int) + 2048, 0, N - 1), np.clip(np.floor(p[:, 0]).astype(int) + 2048, 0, N - 1)] = False; f |= nd.distance_transform_edt(m) <= RAIL
    for r in d["routes"]:
        for u in r.get("ouvrages", ()):
            for t in (u["a"], u["b"]):
                x, z = (t, u["c"]) if u["axe"] == "x" else (u["c"], t); f |= np.hypot(xx - x, zz - z) <= OUVRAGE
    for Z in ZONES:
        for g in Z.get("fixes", ()):
            if g[0] == "boite": f |= (xx >= g[1]) & (xx <= g[3]) & (zz >= g[2]) & (zz <= g[4])
            else: f |= (np.maximum(np.abs(xx - g[1]), np.abs(zz - g[2])) <= g[3]) & (np.abs(xx - g[1]) + np.abs(zz - g[2]) <= g[4])
    return f


def tenir():
    """Ajoute au bâti tenu (collines_tenus.npz) les lieux « qui suivent le sol » dont la hauteur est pourtant écrite (grotte marine, poste enterré, barrage routier, égouts,
    épave d'avion... : opts « y » du plan) : sans ça, la côte fondrait autour d'eux et ils resteraient en l'air ou à nu. Lu sur cache/plan.pkl d'un « assembler.py plan »."""
    import pickle
    q = np.load(ICI / "collines_tenus.npz"); tenu = np.unpackbits(q["tenu"]).reshape(N, N).astype(bool); desc = q["descendu"]; k = int(tenu.sum()); noms = []
    for p in pickle.load(open(ILE / "cache/plan.pkl", "rb"))["poses"]:
        if "y" not in p.get("opts", {}) or p.get("ville") not in CO.SUIVENT or not p.get("l"): continue
        m = max(p["l"], p["p"]); s = np.s_[max(0, p["z"] + 2048 - 6):p["z"] + 2048 + m + 6, max(0, p["x"] + 2048 - 6):p["x"] + 2048 + m + 6]
        tenu[s] |= desc[s] == 0; noms.append(p["nom"])
    np.savez_compressed(ICI / "collines_tenus.npz", tenu=np.packbits(tenu), descendu=desc)
    print("lieux à hauteur écrite tenus : %d (%s) ; cases tenues : %d -> %d" % (len(noms), ", ".join(sorted(set(noms))), k, int(tenu.sum())))


def partout(T, sauf=SAUF):
    """La règle des deux zones, partout où rien n'est bâti : on sort de la mer à pied (berge de moins d'un bloc), puis le sol ne monte jamais de plus de PENTE par bloc en
    s'éloignant du rivage. Tout ce qui dépasse descend : falaises, bourrelets de roche au bord d'un bras de mer, îlots à pic. Rien d'autre ne bouge."""
    h0, n0, e0 = T["h"], T["n"], T["eau"]; hf, E, mer, lv = lire(T, np.s_[:, :]); oc = ocean(T); bati = fixes() & ~E
    zz, xx = np.ogrid[-2048:2048, -2048:2048]; hors = np.zeros((N, N), bool)
    for x0, z0, x1, z1 in sauf: hors |= (xx >= x0) & (xx < x1) & (zz >= z0) & (zz < z1)
    cote = np.full((N, N), 0.75, f32)
    for Z in ZONES:                                                                                       # la bouche de la galerie du Silo reste couverte
        for ax, az, r0, r1, c in Z.get("abris", ()): cote = np.maximum(cote, Z["cote"] + (c - Z["cote"]) * (1 - lisse(r0, r1, np.hypot(xx - ax, zz - az)))).astype(f32)
    pente = (PENTE - SOUPLE * np.clip(0.5 + 1.6 * CO.grossir(BR.champ(N // 4, 4.0, 70.0, 2912, 3)), 0, 1)).astype(f32)
    G = _detendre(np.where(oc, MER + cote, 1e4).astype(f32), E | bati | hors, pente)                       # l'eau douce, le bâti et la prison font obstacle : la pente les contourne
    S = np.minimum(hf, G); touche = hf - S > 0.13
    # arêtes arrondies, là où le sol a été adouci seulement
    w = nd.gaussian_filter(nd.binary_dilation(touche, iterations=4).astype(f32), 3.0); R = nd.gaussian_filter(np.where(E, np.maximum(lv, hf) + cote, S), ARRONDI)
    S = S - w * np.maximum(S - R, 0)
    # appuis : au pied de ce qui est bâti, le sol d'avant reste ; une rivière ou un lac garde sa berge, qui descend ensuite en pente douce
    S = np.maximum(S, appui(bati | (hors & ~E), hf))
    douce = E & ~oc; dr, (iz, ix) = nd.distance_transform_edt(~douce, return_indices=True); pres = (dr <= 5) & ~E
    S = np.maximum(S, appui(pres, np.where(pres, lv[iz, ix] + 0.125 * np.minimum(dr, 4), 0).astype(f32))); del dr, iz, ix
    fixe = E | bati | hors | (hf < MER)
    S = np.where(fixe, hf, np.minimum(S, hf)); change = ~fixe & (hf - S > 0.13)
    y = np.floor(S).astype(np.int16); n = np.floor((S - y) * 8 + 0.5).astype(np.int16); y[n == 8] += 1; n[n == 8] = 0
    yb = np.where(change, y, h0); nn = np.where(change, n, n0).astype(np.uint8)
    croix = np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]])                                                   # une berge n'est jamais plus basse que son eau
    haute = nd.maximum_filter(np.where(E, e0, -99), footprint=croix); k = ~E & (haute > yb); yb[k] = haute[k]; nn[k] = 0
    Sn = yb.astype(f32) + nn.astype(f32) / 8; baisse = hf - Sn
    # ------------------------------------------------------------ la roche des falaises fondues : plage au ras de l'eau, puis herbe, neige ou sable selon le pays
    m = T["mat"].copy(); bio = T["bio"]; raide = nd.uniform_filter(np.hypot(*np.gradient(np.where(E, np.maximum(lv, Sn), Sn))), 3)       # pente du sol, l'eau comptée à son niveau
    nue = np.isin(m, (MA.ROCHE, MA.ROCHE_BRUNE, MA.FALAISE, MA.GRAVIER, MA.CORNICHE_HERBE, MA.CORNICHE_HERBE_BRUNE, MA.CORNICHE_NEIGE, MA.CORNICHE_NEIGE_BRUNE, MA.CORNICHE_SABLE))
    fondu = nue & ~E & (baisse > 1.0) & (raide < 0.8)
    fondu |= nue & ~E & (raide < 0.8) & nd.binary_dilation(fondu, iterations=4)                           # et le liseré de roche resté à leur pied
    froid = np.isin(bio, (10, 11)) | np.isin(m, (MA.CORNICHE_NEIGE, MA.CORNICHE_NEIGE_BRUNE)); sec = np.isin(bio, (8, 9)) | (m == MA.CORNICHE_SABLE)
    g = CO.grossir(BR.champ(N // 4, 4.0, 46.0, 2913, 3)); dm = nd.distance_transform_edt(~oc).astype(f32)
    plage = fondu & ~froid & (dm < PLAGE[0] + (PLAGE[1] - PLAGE[0]) * np.clip(0.5 + 2 * g, 0, 1)) & (Sn < MER + 2.5)
    dalle = fondu & ~plage & ~froid & (CO.grossir(BR.champ(N // 4, 4.0, 24.0, 2914, 3)) > 0.33) & np.isin(m, (MA.ROCHE, MA.ROCHE_BRUNE, MA.FALAISE))    # quelques dalles de roche à fleur de sol
    m[fondu] = np.where(froid, MA.NEIGE, np.where(sec, MA.SABLE, np.where(bio == 14, MA.HERBE_MORTE, np.where(bio == 15, MA.HERBE_SECHE, MA.HERBE))))[fondu]
    m[plage] = np.where(g > 0.22, MA.GALETS, MA.SABLE)[plage]; m[dalle] = T["mat"][dalle]
    q = np.load(ICI / "collines_tenus.npz"); tenu = np.unpackbits(q["tenu"]).reshape(N, N).astype(bool) | (q["descendu"] != 0); loin = nd.binary_dilation(tenu, iterations=6)
    c0, m0 = chiffres(hf, E, mer, lv, loin); c1, m1 = chiffres(Sn, E, mer, lv, loin); f0, v0 = fonds(hf, E, lv); f1, v1 = fonds(Sn, E, lv)
    bilan = dict(avant=c0, apres=c1, cases_baissees=int(change.sum()), baisse_max=round(float(baisse.max()), 1), hausse_max=round(float(-baisse.min()), 2), bati_tenu_baisse=int((tenu & (baisse >= 1)).sum()),
                 roche_fondue=int(fondu.sum()), plage=int(plage.sum()), dalles=int(dalle.sum()), cuvettes_avant=int(f0.sum()), cuvettes_apres=int(f1.sum()), cuvettes_nouvelles=int((f1 & ~f0).sum()), vallons_d_eau_avant=int(v0.sum()), vallons_d_eau_apres=int(v1.sum()))
    T.update(h=yb, n=nn, mat=m)
    return bilan, baisse, tenu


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
    if a[:1] == ["tenir"]: tenir(); raise SystemExit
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
    dans = np.zeros((N, N), bool)
    if "partout" in a:                                                                                    # la règle générale, hors des zones bâties
        bilan, baisse, tenu = partout(T); print(bilan); dans[:] = True
    else:
        bilan, baisse, tenu = adoucir(T)
        for b in bilan: print(b)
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
