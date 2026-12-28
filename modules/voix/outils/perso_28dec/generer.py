"""Fabrique le personnage du jeu (version 2, maquettes du 28/12) : ses volumes et sa peinture, pour tous les choix du créateur de personnage.

    python modules/voix/outils/perso_28dec/generer.py

Écrit modules/voix/src/client/resources/assets/caracrea/perso/perso_v2.bin : les volumes de chaque pièce (tête, coupes, hauts, bras, mains J4, bas,
chaussures) et leurs dessins, traduits en ordres simples (dessin.py). Les couleurs y sont symboliques (symboles.py) : le jeu peint chaque joueur une
fois, avec ses vraies couleurs, quand son personnage change (com.caracrea.perso2). Rien n'est retouché à la main : pour changer un dessin, changer
les programmes de ce dossier (repris de maquettes/perso_28dec et maquettes/mains_28dec) et relancer.
Les identifiants sont ceux de com.caracrea.character.Catalog : ne pas les renommer (les personnages déjà sauvés les relisent).
"""
import hashlib
import json
import struct
import sys
import zlib
from pathlib import Path

sys.dont_write_bytecode = True
ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))

from visage_jeu import *        # noqa: E402
import dessin                    # noqa: E402

SORTIE = ICI.parents[1] / "src/client/resources/assets/caracrea/perso/perso_v2.bin"
OS = ["head", "body", "right_arm", "left_arm", "right_leg", "left_leg"]
# familles de volumes, cachées selon l'équipement (Maillage2.java) : 0 corps, 1 cheveux, 2 relief de la tête (nez, oreilles, barbe fournie),
# 3 accessoires du haut (col, capuche, revers), 4 accessoires du bas (poches), 5 bout des chaussures
CORPS, CHEVEUX, RELIEF, ACC_HAUT, ACC_BAS, BOUT = range(6)
MAIN_JEU = "BLOC"                             # 28/12 : la J4 (doigts en volume) est « beaucoup trop réaliste » pour le propriétaire -> le bloc de Minecraft, trois traits
K_MAIN, Y_MAIN = (.92, 6.33) if MAIN_JEU == "J4" else (1.0, 6.9)   # J4 un peu réduite, poignet remonté ; le bloc finit où finit le bras de Minecraft (y = 10)
A = dict(peau=PEAU_, iris=IRIS, cheveux=CHEV, c_sourcils=SOURCILS_)
C1, C2, C3, C3B, C4 = V("c1"), V("c2"), V("c3"), V("c3b"), V("c4")

dessins, cles_dessins, regions, cles_regions = [], {}, [], {}
pieces, fragments = {}, {}
compte = dict(traces=0)


def dessin_de(svg):
    octets, n = dessin.traduire(svg)
    cle = hashlib.sha1(octets).digest()
    if cle not in cles_dessins:
        cles_dessins[cle] = len(dessins)
        dessins.append(octets)
        compte["traces"] += n
    return cles_dessins[cle]


def region_de(r):
    if id(r) not in cles_regions:
        d = dessin_de(r.svg)
        cle = (d, round(r.w, 4), round(r.h, 4), r.pw, r.ph)
        if cle not in cles_regions:
            cles_regions[cle] = len(regions)
            regions.append(dict(d=d, w=round(r.w, 4), h=round(r.h, 4), pw=int(r.pw), ph=int(r.ph)))
        cles_regions[id(r)] = cles_regions[cle]
        r._garde = r                                              # l'objet reste en vie : son id() ne peut pas resservir
        _gardes.append(r)
    return cles_regions[id(r)]


_gardes = []
SPECIALES = {}                                                    # régions composées par le jeu (tête) : id(Region) -> numéro négatif


def quads(v, famille):
    """Les faces d'un volume : [os, famille, région, 12 positions, 3 normale, 8 uv]."""
    Rl = rot(*v.r)
    coins = (np.array(list(v.c.values()), float) - v.piv) @ Rl.T + v.piv
    centre = coins.mean(0)
    out = []
    for q, (reg, u0, u1) in v.quads():
        a = (np.array(q, float) - v.piv) @ Rl.T + v.piv
        n = np.cross(a[2] - a[0], a[1] - a[0]) + np.cross(a[2] - a[1], a[3] - a[1])
        ln = np.linalg.norm(n)
        if ln < 1e-9:
            continue
        n = n / ln
        if n @ (a.mean(0) - centre) < 0:
            n = -n
        r = SPECIALES.get(id(reg))
        if r is None:
            r = region_de(reg)
        # ordre des coins pour le jeu : haut gauche, bas gauche, bas droit, haut droit
        p = [a[0], a[2], a[3], a[1]]
        uv = [u0, 0, u0, 1, u1, 1, u1, 0]
        out.append([OS.index(v.os), famille, r] + [round(float(x), 4) for c in p for x in c] + [round(float(x), 4) for x in n] + [round(float(x), 5) for x in uv])
    return out


def piece(nom, vols, famille=CORPS, **infos):
    """famille : un numéro, ou une fonction (volume) -> numéro."""
    q = []
    for v in vols:
        q += quads(v, famille(v) if callable(famille) else famille)
    pieces[nom] = dict(quads=q, **infos)
    return len(q)


def fragment(nom, svg, w, h):
    fragments[nom] = dict(d=dessin_de(svg), w=w, h=h)


# ------------------------------------------------------------------------------------------------ tête
def tete_jeu():
    # la boîte de la tête : ses quatre images sont composées par le jeu (-1 devant, -2 tour, -3 dessus, -4 dessous)
    V_ = tete(dict(A, nez="moyen"), {})
    boite = V_[0]
    for f, n in ((AVANT, -1), (DROITE, -2), (DESSUS, -3), (DESSOUS, -4)):
        SPECIALES[id(boite.t[f][0])] = n
    piece("tete", [boite])
    for cle, nom in (("small", "petit"), ("medium", "moyen"), ("wide", "large"), ("pointed", "pointu")):
        piece("nez/" + cle, [tete(dict(A, nez=nom), {})[1]], RELIEF)
    piece("oreilles", V_[2:], RELIEF)
    fragment("visage/fond", fond(), 128, 128)
    for forme in FORMES_OEIL:
        for iris in range(5):
            for s, c in ((-1, "d"), (1, "g")):                    # d : l'œil droit du personnage (à gauche de l'image)
                fragment(f"visage/oeil/{forme}/{iris}/{c}", un_oeil(forme, iris, s), 128, 128)
                fragment(f"visage/oeil_mi/{forme}/{iris}/{c}", un_oeil(forme, iris, s, 1), 128, 128)
        for s, c in ((-1, "d"), (1, "g")):
            fragment(f"visage/oeil_ferme/{forme}/{c}", un_oeil(forme, 2, s, 0), 128, 128)
    for style in FORMES_SOURCIL:
        for s, c in ((-1, "d"), (1, "g")):
            fragment(f"visage/sourcil/{style}/{c}", un_sourcil(style, s), 128, 128)
    for style in BOUCHES:
        fragment("visage/bouche/" + style, bouche(style), 128, 128)
    for n in range(1, 8):
        fragment(f"visage/parle/{n}", parle(n), 128, 128)
    for style in BARBES:
        fragment("visage/barbe/" + style, barbe(style), 128, 128)
        if barbe_cote(style):
            fragment("tete/barbe/" + style, barbe_cote(style), 32, 8)
    for nom in ("freckles", "scar_left", "scar_right", "scar_brow", "mole", "dirt", "blood"):
        fragment("visage/marque/" + nom, marque(nom), 128, 128)
    fragment("tete/tour", tour_tete(), 32, 8)
    fragment("tete/dessus", R(0, 0, 8, 8, T["c"]), 8, 8)
    fragment("tete/dessous", R(0, 0, 1, 1, T["o2"]), 1, 1)
    for nom in ("dusty", "dirty", "bloody"):
        fragment("usure/" + nom, usure(nom), 16, 12)
    import vecu                                                   # le vécu du survivant : posé par le jeu sur la peau, les cheveux et les vêtements
    for nom, svg, w, h in vecu.fragments():
        fragment(nom, svg, w, h)
    t = tch(CHEV)
    piece("barbe/full_beard", barbe_pleine(t, 1.0), RELIEF)


# ------------------------------------------------------------------------------------------------ coupes
def c_brosse(t, a):
    """Brosse : cheveux très courts, drus sur le dessus."""
    def L_(x):
        f, u = zone(x)
        return (2.2, .7, 2.2, 2.9)[f]
    return [coque(t, L_, 3.3, W=8.4, seed=101, w=.7), calotte(t, .75, bas=8.4, haut=(-3.6, 3.6, -3.6, 3.5), seed=102, w=.8)], crane(t, a, bas=5.2)


def c_raie(t, a):
    """Raie sur le côté, cheveux couchés."""
    def L_(x):
        f, u = zone(x)
        return (3.2, 2.0 - 1.2 * u, 3.0, 3.6)[f]
    V_ = [coque(t, L_, 4.2, seed=111, w=.9, dx=lambda x: .5 if zone(x)[0] == 1 else .1), calotte(t, 1.05, haut=(-3.4, 3.4, -3.3, 3.3), raie=2.4, seed=112)]
    r = reg_meche(t)
    for p in (((-1.6, -9.0, -3.0), (.4, -8.6, -4.95), (2.6, -7.3, -4.8)), ((.6, -9.1, -3.0), (2.6, -8.5, -4.9), (4.1, -6.4, -4.6))):
        V_ += ruban("head", p, ((1.15, .33), (1.05, .30), (.14, .05)), r, (0, -.5, -1), dos=False)
    return V_, crane(t, a, bas=5.0)


def c_plaque(t, a):
    """Plaqué en arrière."""
    c, k = tiree(t, a, 121, .8)
    return [c, calotte(t, .9, bas=8.5, haut=(-3.4, 3.4, -3.3, 3.5), seed=122)], k


def c_undercut(t, a):
    """Côtés rasés, longue mèche sur le dessus, couchée sur le côté."""
    V_ = [calotte(t, 1.25, y=-8.35, bas=8.3, haut=(-3.4, 3.5, -3.4, 3.3), raie=1.9, seed=132)]
    r = reg_meche(t, 1.4, 5)
    for p in (((-2.4, -9.3, -3.2), (-.2, -8.9, -5.0), (2.4, -7.0, -4.85)), ((-.4, -9.4, -3.2), (2.0, -8.8, -5.0), (4.2, -6.2, -4.7)), ((1.6, -9.3, -1.4), (4.1, -8.6, -2.0), (4.75, -6.0, -2.2))):
        V_ += ruban("head", p, ((1.25, .36), (1.15, .33), (.16, .06)), r, (0, -.5, -1), dos=False)
    return V_, crane(t, a, bas=5.4, devant=.9, degrade=1)


def c_boucle_court(t, a):
    """Bouclé court : une calotte de boucles, côtés couverts."""
    h = Region(34.4, 3.4, 18, boucles(34.4, 3.4, t, 13, .58))
    d = Region(8, 8, 16, boucles(8, 8, t, 14, .58))
    V_ = [Vol("head", ((-4.25, 4.25, -4.25, 4.25), -9.0), ((-4.4, 4.4, -4.4, 4.4), -5.7), h, dims=(8.6, 8.6), faces=COTES, nom="boucles"),
          Vol("head", ((-3.5, 3.5, -3.5, 3.5), -9.9), ((-4.25, 4.25, -4.25, 4.25), -9.0), h, dims=(8.6, 8.6), dessus=d, faces=COTES | DESSUS, nom="boucles")]
    V_[0].c.update(bdg=(-4.4, -6.9, -4.4), bgg=(4.4, -6.9, -4.4))            # plus court sur le front
    return V_, crane(t, a, bas=5.6)


# identifiants de Catalog.HAIR_STYLES -> coupe ; « bald » n'a rien, les coupes retirées (pixie, long_straight, long_wavy, lob) ne sont jamais portées
COUPES_JEU = dict(buzz=c_rase, crew=c_brosse, short_messy=c_decoiffe, side_part=c_raie, quiff=c_banane, slicked_back=c_plaque, undercut=c_undercut, fade=c_degrade,
                  curly_short=c_boucle_court, afro=c_boucle, dreads=c_locks, shoulder_length=c_milong, bob=c_carre, ponytail=c_queue, bun=c_chignon, braid=c_tresses)
SANS_OREILLES = ("bob", "shoulder_length", "dreads", "afro", "curly_short")


def coupes_jeu():
    t = tch(CHEV)
    for cle, f in COUPES_JEU.items():
        V_, k = f(t, A)
        infos = dict(oreilles=cle not in SANS_OREILLES)
        coq = next((v for v in V_ if v.nom == "coque"), None)
        if coq is not None:                                        # pour la peau « à plat » (liste des joueurs, bras à la première personne) : la coque sur la couche du chapeau
            infos["coque"] = [region_de(coq.t[AVANT][0]), round(coq.t[AVANT][0].h, 3)]
        cal = next((v for v in V_ if v.nom == "calotte"), None)
        if cal is not None:
            infos["calotte"] = region_de(cal.t[DESSUS][0])
        piece("coupe/" + cle, V_, CHEVEUX, **infos)
        for part, (w, h) in (("tour", (32, 8)), ("devant", (8, 8)), ("dessus", (8, 8))):
            if k.get(part):
                fragment(f"crane/{cle}/{part}", k[part], w, h)


# ------------------------------------------------------------------------------------------------ hauts, bras, mains
HAUTS_JEU = dict(tshirt="tshirt", vneck="colv", tank_top="debardeur", long_sleeve="long", hoodie="sweat", flannel="carreaux", jacket="veste", striped="raye", henley="henley", sweater="pull",
                 polo="polo", dress_shirt="chemise", camo="camo")


def bras_jeu(p, cote):
    """Le bras de la maquette sans sa main : manche resserrée et avant-bras arrêtés au poignet de la main J4."""
    os_, xc = ("right_arm", -1) if cote == "d" else ("left_arm", 1)
    V_ = [v for v in bras(p, cote) if v.nom not in MAIN_AUJ]
    bas = ("bdg", "bgg", "bda", "bga")
    for v in V_ if POIGNET[MAIN_JEU] else ():
        if v.nom == "manche" and v.c["bdg"][1] > Y_MAIN:
            for n in bas:
                v.c[n] = (xc + (-1 if n[1] == "d" else 1) * MANCHE["J4"] * K_MAIN, Y_MAIN + .12, (-1 if n[2] == "g" else 1) * MANCHE["J4"] * K_MAIN)
        if v.nom == "bras":
            ex, ez = POIGNET["J4"]
            for n in bas:
                v.c[n] = (xc + (-1 if n[1] == "d" else 1) * ex * K_MAIN, Y_MAIN + .05, (-1 if n[2] == "g" else 1) * ez * K_MAIN)
    return V_


def hauts_jeu():
    for cle, nom in HAUTS_JEU.items():
        p = dict(haut=nom, c1=C1, c2=C2, peau=PEAU_)
        V_ = torse(p)
        tr = next(v for v in V_ if v.nom == "torse")
        piece("torse/" + cle, V_, lambda v: CORPS if v.nom == "torse" else ACC_HAUT, tour=region_de(tr.t[AVANT][0]))
        infos = {}
        B = []
        for cote in "dg":
            W_ = bras_jeu(p, cote)
            B += W_
            for v in W_:
                if v.nom in ("manche", "bras") and cote == "d":
                    r = v.t[AVANT][0]
                    infos[v.nom] = [region_de(r), round(r.h, 3)]
        piece("bras/" + cle, B, lambda v: ACC_HAUT if v.nom == "revers" else CORPS, **infos)
    t = tons_main(PEAU_)
    ex, ez = POIGNET[MAIN_JEU] or (0, 0)
    for pose in ("repos", "prise", "index"):
        H = []
        for os_, xc in (("right_arm", -1), ("left_arm", 1)):
            H += poser(VARIANTES[MAIN_JEU](t, pose), os_, K_MAIN, Y_MAIN)
            if POIGNET[MAIN_JEU]:
                H.append(Vol(os_, ((xc - ex * K_MAIN, xc + ex * K_MAIN, -ez * K_MAIN, ez * K_MAIN), Y_MAIN), ((xc - ex * K_MAIN, xc + ex * K_MAIN, -ez * K_MAIN, ez * K_MAIN), Y_MAIN + .05), None,
                         dessous=Region(1, 1, 4, R(0, 0, 1, 1, t["o2"])), faces=DESSOUS, nom="raccord"))
        piece("main/" + pose, H)
    # la main « en bloc » (J1), peinte : le bout du bras de Minecraft à la première personne
    m = j1(t, "ouverte")[0]
    for f, nom in ((DROITE, "dos"), (GAUCHE, "paume"), (AVANT, "avant"), (ARRIERE, "arriere"), (DESSOUS, "bout")):
        r = m.t[f][0] if isinstance(m.t[f], tuple) else m.t[f]
        fragment("main_plate/" + nom, r.svg, r.w, r.h)


# ------------------------------------------------------------------------------------------------ bas et chaussures
BAS_JEU = dict(jeans="jean", cargo="cargo", shorts="short", joggers="jogging", leggings="moulant", ripped_jeans="dechire", camo="camo", trousers="pantalon", track="survet")
CHAUSS_JEU = dict(sneakers="baskets", boots="bottines", combat_boots="rangers", hiking_boots="rando", dress_shoes="ville", sandals="sandales", rain_boots="pluie", barefoot="pieds")


def chaussure_jeu(os_, sg, ch, c, y0):
    """Les chaussures que la maquette n'avait pas : bottes de pluie, sandales, pieds nus."""
    H = 12 - y0
    t = T
    if ch == "pluie":
        o = matiere(None, 16, H, c, c) + R(8, 0, 4, H, som(c, .4), .2) + R(0, 0, 16, .6, cla(c, .22)) + L("M0,.6 H16", som(c, .5), .10) + flou_(R(4.6, .8, .7, H - 2.2, cla(c, .55), .5), .12)
        o += pli(((.4, H * .62), (2, H * .70), (3.8, H * .60)), .2, c) + pli(((8.4, H * .62), (10, H * .70), (11.8, H * .60)), .2, c) + R(0, H - .7, 16, .7, som(c, .45)) + R(0, H - .7, 16, .1, cla(c, .2))
        b = 2.14
        V_ = [Vol(os_, ((-2.1, 2.1, -2.1, 2.1), y0), ((-b, b, -b, b), 12), Region(16, H, 18, o), dims=(4, 4), dessus=Region(1, 1, 4, R(0, 0, 1, 1, som(c, .6))), faces=COTES | DESSUS, nom="chaussure")]
        d = matiere(None, 4, 2, cla(c, .06), c)
        av = Region(4, 1.6, 18, d + EL(1.6, .30, 1.0, .10, "#ffffff", .30) + R(0, .9, 4, .7, som(c, .45)) + R(0, .9, 4, .1, cla(c, .2)))
        q = Vol(os_, ((-1.95, 1.95, -2.85, -1.9), 12 - 1.6), ((-2.05, 2.05, -3.1, -1.9), 12), None, avant=av, dessus=Region(4, 1.4, 14, d + L("M.3,1.3 C.8,.4 3.2,.4 3.7,1.3", som(c, .5), .12)), faces=AVANT | DROITE | GAUCHE | DESSUS,
                nom="bout")
        q.t[DROITE] = q.t[GAUCHE] = (av, .3, .7)
        return V_ + [q]
    # pied nu (et sandale : le même pied, des lanières, une semelle)
    sandale = ch == "sandales"
    o = R(0, 0, 16, H, t["c"]) + R(8, 0, 4, H, t["o1"], .6) + R(0, 0, 16, .45, t["o2"], .5) + P(f"M4.6,.3 C5.2,{H * .6} 6.8,{H * .6} 7.4,.3 C7,{H * .9} 5,{H * .9} 4.6,.3 Z", t["o1"], .7)
    if sandale:
        o += R(0, H * .28, 16, .34, c) + L(f"M0,{H * .28} H16", som(c, .5), .06) + R(0, H - .34, 16, .34, som(c, .35)) + R(0, H - .34, 16, .07, cla(c, .2))
    hb = 1.0
    V_ = [Vol(os_, ((-1.62, 1.62, -1.62, 1.62), y0), ((-1.86, 1.86, -1.9, 1.9), 12), Region(16, H, 18, o), dims=(4, 4), faces=COTES, nom="chaussure")]
    orteils = "".join(L(f"M{x},{.15} V{hb * .62}", t["o3"], .07, .9) for x in (.95, 1.75, 2.45, 3.1)) + "".join(P(f"M{x - .2},{hb * .36} H{x + .2} V{hb * .6} H{x - .2} Z", t["l"], .7) for x in (.5, 1.35, 2.1, 2.78, 3.4))
    av = Region(4, hb, 20, R(0, 0, 4, hb, t["c"]) + R(0, hb * .7, 4, hb * .3, t["o1"], .6) + orteils + (R(0, hb - .30, 4, .30, som(c, .35)) + R(0, hb - .30, 4, .07, cla(c, .2)) if sandale else ""))
    dd = Region(4, 1.2, 16, R(0, 0, 4, 1.2, t["c"]) + "".join(L(f"M{x},0 V.5", t["o2"], .06, .8) for x in (.95, 1.75, 2.45, 3.1)) + (R(0, .62, 4, .36, c) + L("M0,.62 H4 M0,.98 H4", som(c, .5), .05) if sandale else ""))
    q = Vol(os_, ((-1.8, 1.8, -2.85, -1.8), 12 - hb), ((-1.88, 1.88, -3.0, -1.8), 12), None, avant=av, dessus=dd, faces=AVANT | DROITE | GAUCHE | DESSUS, nom="bout")
    q.t[DROITE] = q.t[GAUCHE] = (av, .3, .7)
    return V_ + [q]


_chaussure0 = chaussure


def chaussure(os_, sg, ch, c, y0):            # remplace celle de corps2 (jambes() l'appelle)
    return chaussure_jeu(os_, sg, ch, c, y0) if ch in ("pluie", "sandales", "pieds") else _chaussure0(os_, sg, ch, c, y0)


import corps2  # noqa: E402

corps2.chaussure = chaussure


def bas_jeu():
    hauteurs = sorted(set(HAUT_CH.values()))
    for cle, nom in BAS_JEU.items():
        for h in hauteurs:
            ch = next(k for k, v in HAUT_CH.items() if v == h)
            V_ = [v for v in jambes(dict(bas=nom, c3=C3, c3b=C3B, peau=PEAU_, chauss=ch, c4=C4)) if v.nom not in ("chaussure", "bout")]
            j = next(v for v in V_ if v.nom == "jambe")
            infos = dict(jambe=[region_de(j.t[AVANT][0]), round(j.t[AVANT][0].h, 3)])
            pe = next((v for v in V_ if v.nom == "peau"), None)
            if pe is not None:
                infos["peau"] = [region_de(pe.t[AVANT][0]), round(pe.t[AVANT][0].h, 3)]
            piece(f"bas/{cle}/{int(round(h * 10))}", V_, lambda v: ACC_BAS if v.nom == "poche" else CORPS, **infos)
    for cle, nom in CHAUSS_JEU.items():
        V_ = [v for v in jambes(dict(bas="jean", c3=C3, c3b=C3B, peau=PEAU_, chauss=nom, c4=C4)) if v.nom in ("chaussure", "bout")]
        tg = next(v for v in V_ if v.nom == "chaussure")
        piece("chauss/" + cle, V_, lambda v: BOUT if v.nom == "bout" else CORPS, tige=[region_de(tg.t[AVANT][0]), round(tg.t[AVANT][0].h, 3)], hauteur=int(round(HAUT_CH[nom] * 10)))


# ------------------------------------------------------------------------------------------------ fichier
# ------------------------------------------------------------------------------------------------ PNJ
GENRES_PNJ = dict(peau=("tête", "nez", "oreille", "bras"), poil=("coque", "mèche", "calotte", "barbe"), bas=("jambe", "poche"), chaussure=("chaussure", "bout"),
                  tissu=("torse", "manche", "gilet", "capote", "col", "foulard", "béret", "chapeau", "bretelle", "épaulette", "sac", "couverture", "sacoche", "bandoulière", "bourse", "sangle"))


def pnj_jeu():
    """Varga, Mila et le Guide (pnj2.py, planche pnj_v2) : une pièce chacun, avec ses couleurs à lui. Les mains de la maquette laissent la place
    à la main J4 du joueur (pièces main/...), les objets tenus sont des familles à part que le jeu montre selon le geste (ACC_HAUT, ACC_BAS)."""
    import pnj2
    piece_or = pnj2.piece(0)()[0]
    sou = Vol("right_arm", ((-1.75, -.25, -2.75, -2.6), 9.2), ((-1.75, -.25, -2.75, -2.6), 10.7), None, avant=piece_or.t[AVANT][0], faces=AVANT, nom="pièce")
    for nom, fabrique, objets in (("varga", pnj2.varga, (pnj2.talkie(), pnj2.carte())), ("mila", pnj2.mila, ([sou], pnj2.bijou())),
                                  ("guide", pnj2.guide, (pnj2.boussole(), []))):
        V_ = [v for v in fabrique() if v.nom not in MAIN_AUJ]
        for v in V_ if POIGNET[MAIN_JEU] else ():               # poignets resserrés sur la main J4, comme pour le joueur (bras_jeu)
            if v.os not in ("right_arm", "left_arm") or v.nom not in ("manche", "bras"):
                continue
            xc = -1 if v.os == "right_arm" else 1
            bas = ("bdg", "bgg", "bda", "bga")
            if v.nom == "manche" and v.c["bdg"][1] > Y_MAIN:
                for n in bas:
                    v.c[n] = (xc + (-1 if n[1] == "d" else 1) * MANCHE["J4"] * K_MAIN, Y_MAIN + .12, (-1 if n[2] == "g" else 1) * MANCHE["J4"] * K_MAIN)
            if v.nom == "bras":
                ex, ez = POIGNET["J4"]
                for n in bas:
                    v.c[n] = (xc + (-1 if n[1] == "d" else 1) * ex * K_MAIN, Y_MAIN + .05, (-1 if n[2] == "g" else 1) * ez * K_MAIN)
        if nom == "guide":
            V_ += pnj2.bt()                                     # le bâton ne quitte pas sa main droite
        familles = {id(v): CHEVEUX if v.nom in GENRES_PNJ["poil"][:3] else CORPS for v in V_}
        for k, objet in enumerate(objets):
            for v in objet:
                familles[id(v)] = (ACC_HAUT, ACC_BAS)[k]
            V_ += objet
        # la matière de chaque image, pour le vécu que le jeu pose dessus (1 peau, 2 tissu, 3 bas, 4 chaussure, 5 poil, 6 visage)
        genres = {}
        for v in V_:
            g = next((i for i, cle in enumerate(("peau", "tissu", "bas", "chaussure", "poil"), 1) if v.nom in GENRES_PNJ[cle]), 0)
            for q in quads(v, 0):
                if g:
                    genres.setdefault(str(q[2]), g)
            if v.nom == "tête":
                genres[str(region_de(v.t[AVANT][0]))] = 6
        t = tons(PEAU["claire"])
        piece("pnj/" + nom, V_, lambda v: familles[id(v)], genres=genres, peau=[int(t["c"][i:i + 2], 16) for i in (1, 3, 5)])


def ecrire():
    tete_jeu()
    coupes_jeu()
    hauts_jeu()
    bas_jeu()
    pnj_jeu()
    couleurs = [[[[v, *[float(x) for x in a]] for v, a in co], [float(x) for x in k]] for co, k in Sym.table]
    tete_json = json.dumps(dict(version=1, couleurs=couleurs, regions=regions, pieces=pieces, fragments=fragments, dessins=len(dessins)), separators=(",", ":"), ensure_ascii=True).encode()
    tete_z = zlib.compress(tete_json, 9)
    out = bytearray(b"HZP2") + struct.pack(">II", len(tete_z), len(tete_json)) + tete_z
    for d in dessins:
        z = zlib.compress(d, 9)
        out += struct.pack(">II", len(z), len(d)) + z
    SORTIE.parent.mkdir(parents=True, exist_ok=True)
    SORTIE.write_bytes(bytes(out))
    faces = {k: len(v["quads"]) for k, v in pieces.items()}
    print(f"{SORTIE.name} : {len(out) / 1e6:.2f} Mo, {len(pieces)} pièces, {len(regions)} régions, {len(dessins)} dessins ({compte['traces']} tracés), {len(Sym.table)} couleurs, "
          f"{len(fragments)} morceaux de visage")
    return faces


if __name__ == "__main__":
    f = ecrire()
    (ICI / "faces.json").write_text(json.dumps(f, indent=1, ensure_ascii=False), encoding="utf-8")
