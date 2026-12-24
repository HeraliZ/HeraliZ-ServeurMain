"""Les douze hameaux de l'île, chacun son caractère : Val-Dorée (vignerons), Saint-Aubert (fortifié par des rescapés), Les Étangs (inondé), Rochebrune (tailleurs de pierre),
Fontclaire (la fontaine), Montoire (potiers), La Combe (mineurs), Pont-Rouge (éleveurs), Bois-Noir (brûlé), Anse-Claire (pêcheurs), Hautecol (relais de col), Rive-Est (quarantaine).
La grande route traverse chaque hameau (équipe des routes) ; ici : ruelles, place, puits, maisons, jardins.
    python villes/hameaux.py [nom …]      recalcule (villes/_<hameau>.json et .npz) et dessine planches/petits/hameaux/<nom>.jpg"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _urbain as U  # noqa: E402

IDS = ("valdoree", "saint_aubert", "les_etangs", "rochebrune", "fontclaire", "montoire", "la_combe", "pont_rouge", "bois_noir", "lavandou", "hautecol", "rive_est")
MARGE = 34
VOIES, POSES = [], []
for _q in IDS:
    _a, _b = U.lire(_q)
    VOIES += _a
    POSES += _b
VUES = [
    ["valdoree", -155.2, "+1.7", 521.1, 80, 0],
    ["saint_aubert", 298.5, "+1.7", 72.5, 120, 0],
    ["saint_aubert_haut", 127, "+34", 28, 270, 26],
    ["les_etangs", -174.5, "+1.7", 237.5, 300, 0],
    ["les_etangs_haut", -96, "+34", 204, 0, 26],
    ["rochebrune", -628.5, "+1.7", 181.5, 300, 0],
    ["rochebrune_haut", -570, "+34", 237, 90, 26],
    ["fontclaire", 212.5, "+1.7", 698.5, 260, 0],
    ["montoire", 628.5, "+1.7", 720.5, 270, 0],
    ["la_combe", -969.5, "+1.7", 302.5, 230, 0],
    ["pont_rouge", -215.4, "+1.7", 1039.1, 100, 0],
    ["bois_noir", -975.5, "+1.7", -160.5, 220, 0],
    ["bois_noir_haut", -845, "+34", -192, 90, 26],
    ["lavandou", -1033.5, "+1.7", 1538.5, 30, 0],
    ["lavandou_haut", -1014, "+34", 1461, 45, 26],
    ["hautecol", 645.5, "+1.7", -349.5, 270, 0],
    ["rive_est", 986.5, "+1.7", 934.5, 140, 0],
]
ETANGS = [(-22, 178, 9, 7), (-62, 176, 8, 6), (-52, 284, 10, 7), (-14, 236, 7, 8)]                     # les_etangs : x, z, demi-axes


def etangs(T, poses):
    """Étangs débordés : cuvettes peu profondes, bords de boue, jamais sous un bâtiment ni sur une route."""
    import numpy as np
    O = 2048
    for k, (x, z, a, b) in enumerate(ETANGS):
        zz, xx = np.mgrid[z - b - 6:z + b + 7, x - a - 6:x + a + 7]
        r = np.hypot((xx - x) / a, (zz - z) / b) + .10 * np.sin(xx * .9 + k) + .10 * np.cos(zz * .8 - k)
        s = (zz + O, xx + O)
        ok = ~np.isin(T["occupe"][s], (1, 2, 4, 5, 9))
        for p in poses:
            ok &= ~((xx >= p["x"] - 1) & (xx <= p["x"] + p["l"]) & (zz >= p["z"] - 1) & (zz <= p["z"] + p["p"]))
        bord = ok & (r >= 1) & (r < 1.45)
        dedans = ok & (r < 1)
        if not dedans.any():
            continue
        y = int(np.percentile(T["h"][s][ok & (r < 1.4)], 12))                    # niveau de l'eau : au ras de la rive la plus basse
        h, n, e, m, o = T["h"][s], T["n"][s], T["eau"][s], T["mat"][s], T["occupe"][s]
        h[dedans] = np.minimum(h[dedans], np.where(r[dedans] < .6, y - 2, y - 1)); n[dedans] = 0; e[dedans] = y; m[dedans] = 9; o[dedans] = 8
        h[bord] = np.where(h[bord] > y + 1, h[bord] - 1, np.maximum(h[bord], y)); n[bord] = np.where(h[bord] == y, 2, n[bord]); m[bord] = 9; o[bord] = 8
        for c, w in (("h", h), ("n", n), ("eau", e), ("mat", m), ("occupe", o)):
            T[c][s] = w


def amenager(T, poses):
    import numpy as np
    import plan as PL
    P, L = [np.zeros((0, 4), np.int64)], []
    for q in IDS:
        if not (Path(__file__).resolve().parent / ("_%s.json" % q)).exists():
            continue
        z = PL.ZONE[q]
        r = z["r"] + MARGE + 6
        ici = [p for p in poses if abs(p["x"] + p["l"] / 2 - z["x"]) < r and abs(p["z"] + p["p"] / 2 - z["z"]) < r]
        if not ici:
            continue
        if q == "les_etangs":
            etangs(T, ici)
        a, b = U.amenager(q, T, ici)
        P.append(np.asarray(a, np.int64).reshape(-1, 4))
        L += list(b)
    return np.concatenate(P), L


# ================================================================================================ dessin
def ouvrir(ident, graine=7):
    """Ville vide, avec les routes générales déjà là (rues nommées « @… », jamais réécrites)."""
    import numpy as np
    from courbes import reechantillonner
    v = U.Ville(ident, marge=MARGE, graine=graine)
    for r in v.reseau["routes"]:
        P = np.array(r["points"], float)
        m = (P[:, 0] > v.x0 + 2) & (P[:, 0] < v.x0 + v.W - 2) & (P[:, 1] > v.z0 + 2) & (P[:, 1] < v.z0 + v.H - 2)
        d = np.flatnonzero(np.diff(np.concatenate([[0], m.astype(int), [0]])))
        for a, b in zip(d[::2], d[1::2]):
            if b - a < 8:
                continue
            n = "@" + r["nom"]
            while n in v.rues:
                n += "'"
            v.rues[n] = U.Rue(n, r["classe"], reechantillonner(P[a:b], .5))
            v.rues[n].o = {}
    v.voies = lambda: [q for q in U.Ville.voies(v) if not q["nom"].startswith("@")]
    return v


def grande(v, x, z):
    """La route générale la plus proche d'un point : (nom, x, z) prêt pour v.rue."""
    n = min((k for k in v.rues if k.startswith("@")), key=lambda k: min((v.rues[k].P[:, 0] - x) ** 2 + (v.rues[k].P[:, 1] - z) ** 2))
    return (n, x, z)


def nom(v, x, z):
    return grande(v, x, z)[0]


def finir(v, fam="chene", arbres=5, bancs=3, etals=0, voitures=0, lampes=True, garees=.12):
    import _jardins as J
    J.annexes(v, part_garage=.18, part_abri=.4, part_serre=.10, part_bucher=.35)
    v.parcelles()
    J.tout_amenager(v)
    for p in v.places:
        J.place_vivante(v, p["nom"], arbres=arbres, fam=fam, bancs=bancs, etals=etals, jardinieres=3, lampes=2 if lampes else 0, voitures=voitures)
    v.cloturer(lambda b: b.get("clot"))
    J.breches(v)
    if lampes:
        J.lampadaires(v, pas=34, allumes=.2)
    J.trottoirs(v)
    J.garees(v, part=garees, epave=.5)
    return v


VILLAGE = ["maison_colombages", "maison_village_lucarnes", "maison_brique_equerre", "ferme_maison_seule", "ferme_longere_seule", "maison_bois_galerie"]


def valdoree(v):
    """Village de vignerons au bord du lac : domaine, chai, rangs de vigne sur le coteau."""
    import _jardins as J
    v.rue("rue_vignes", "ruelle", [grande(v, -212, 577), (-210, 556), (-219, 532), (-214, 506), (-194, 490), (-168, 492), (-154, 512), (-158, 542), grande(v, -166, 573)], onde=(1.0, 60))
    v.place("place_pressoir", [(-206, 545), (-182, 543), (-178, 562), (-204, 566)], "pave_rond")
    v.tracer()
    v.poser("hameau_puits", -196, 551, 0, style="rien", verifier=False)
    v.sur("maison_de_maitre", "rue_vignes", (-181, 490), "g", retrait=4, style="maison")
    v.sur("hameau_chai", "rue_vignes", (-214, 508), "g", retrait=2, style="commerce")
    v.sur("mitoyenne_redents", nom(v, -190, 575), (-190, 575), "g", retrait=1, style="village") if False else None
    v.remplir("rue_vignes", "d", 6, -6, VILLAGE, "village", ecart=(4, 8), limite=5)
    v.remplir("rue_vignes", "g", 60, -4, VILLAGE, "village", ecart=(5, 9), limite=3)
    v.remplir(nom(v, -200, 577), "d", 20, 90, VILLAGE + ["maison_plain_pied"], "village", ecart=(5, 9), limite=2)
    finir(v, etals=2)
    for x0, z0, x1, z1, pas in ((-262, 462, -226, 512, 3), (-146, 470, -122, 552, 3)):                 # la vigne : rangs bas, piquets
        for k, x in enumerate(range(x0, x1, pas)):
            J.ligne_cloture(v, [(x, z0 + (k * 5) % 7), (x, z1 - (k * 3) % 6)], "haie_basse", trous=[(x, z0 + 14 + (k * 17) % 30, 2)] if k % 3 == 0 else ())


def saint_aubert(v):
    """Village fortifié par des rescapés : palissade, tours de garde, porte sur la route."""
    import _jardins as J
    v.rue("rue_haute", "ruelle", [grande(v, 201, 62), (197, 40), (180, 22), (154, 15), (134, 28), (130, 54), (144, 78), grande(v, 176, 98)], onde=(1.0, 60))
    v.rue("rue_est", "ruelle", [grande(v, 238, 73), (246, 52), (238, 30), (216, 18), ("rue_haute", 190, 30)])
    v.place("place_puits", [(154, 38), (180, 40), (178, 60), (156, 62)], "pave_rond")
    v.tracer()
    v.poser("hameau_puits", 164, 46, 0, style="rien", verifier=False)
    v.poser("hameau_porte", 282, 63, 1, style="rien", verifier=False, route=1)
    for x, z in ((88, -22), (268, -8), (194, 116)):
        v.poser("hameau_tour_garde", x, z, 0, style="rien", verifier=False)
    v.sur("mitoyenne_boutique", "rue_haute", (180, 24), "g", retrait=1, style="village")
    v.remplir("rue_haute", "d", 6, -6, VILLAGE, "village", ecart=(4, 7), limite=5)
    v.remplir("rue_haute", "g", 8, -8, VILLAGE + ["maison_plain_pied"], "village", ecart=(4, 7), limite=4)
    v.remplir("rue_est", "d", 6, -6, VILLAGE, "village", ecart=(4, 7), limite=2)
    v.remplir(nom(v, 230, 72), "g", 8, 70, VILLAGE, "village", ecart=(4, 7), limite=2)
    finir(v, etals=2, garees=.05)
    J.ligne_cloture(v, [(150, 114), (118, 104), (92, 80), (82, 50), (82, 12), (92, -14), (122, -32), (168, -38), (210, -32), (244, -18), (274, 0), (286, 28), (286, 64)], "palissade")
    J.ligne_cloture(v, [(286, 84), (268, 96), (232, 104), (206, 112), (184, 122)], "palissade")


def les_etangs(v):
    """Hameau inondé : étangs débordés, maisons les pieds dans l'eau, ruelle sur la levée."""
    v.rue("levee", "ruelle", [grande(v, -30, 204), (-27, 228), (-38, 250), (-60, 262), (-82, 254), grande(v, -96, 242)], onde=(.8, 50))
    v.place("place_levee", [(-62, 214), (-42, 213), (-42, 230), (-60, 233)], "pave_rond")
    v.tracer()
    v.poser("hameau_puits", -55, 220, 0, style="rien", verifier=False)
    MA = ["pecheur_pierre", "maison_bois_galerie", "maison_bucheron", "ferme_longere_seule", "maison_village_lucarnes"]
    v.remplir("levee", "d", 6, -6, MA, "village", ecart=(5, 9), limite=3, degats=.5)
    v.remplir("levee", "g", 6, -6, MA, "village", ecart=(6, 10), limite=3, degats=.5)
    v.remplir(nom(v, -45, 203), "g", 8, 80, MA, "village", ecart=(6, 10), limite=2, degats=.5)
    finir(v, fam="saule", arbres=4, garees=.1)


def rochebrune(v):
    """Village de tailleurs de pierre : maisons mitoyennes sur la grande rue, chantier de taille, chapelle."""
    v.rue("rue_carriers", "ruelle", [grande(v, -640, 214), (-616, 220), (-598, 238), (-597, 264), (-608, 284), grande(v, -622, 294)], onde=(.8, 50))
    v.rue("rue_haute", "ruelle", [grande(v, -643, 236), (-666, 234), (-688, 248), (-692, 272), (-676, 290), (-650, 292), grande(v, -628, 286)])
    v.place("place_taille", [(-632, 234), (-612, 236), (-610, 262), (-626, 264)], "pave_rond")
    v.tracer()
    v.poser("hameau_fontaine", -627, 243, 0, style="rien", verifier=False)
    v.poser("petit_chapelle", -664, 246, 3, style="rien", verifier=False)
    g = nom(v, -640, 200)
    v.remplir(g, "d", 40, 96, ["mitoyenne_redents", "mitoyenne_brique", "mitoyenne_boutique", "mitoyenne_porche"], "mitoyen", ecart=0, retrait=1, limite=3)
    v.remplir(g, "g", 40, 92, ["mitoyenne_brique", "mitoyenne_porche", "mitoyenne_oriel"], "mitoyen", ecart=0, retrait=1, limite=2)
    v.remplir("rue_carriers", "g", 6, -6, VILLAGE, "village", ecart=(4, 8), limite=3)
    v.remplir("rue_haute", "d", 8, -8, VILLAGE, "village", ecart=(4, 8), limite=4)
    finir(v, etals=1, voitures=1)


def fontclaire(v):
    """Hameau de la fontaine : place ronde au carrefour, lavoir au bord de la rivière."""
    v.rue("rue_fontaine", "ruelle", [grande(v, 214, 728), (238, 720), (262, 726), (276, 744), (270, 766), grande(v, 254, 780)], onde=(.8, 50))
    v.place("place_fontaine", [(240, 734), (262, 738), (264, 756), (246, 764), (236, 752)], "pave_rond")
    v.tracer()
    v.poser("hameau_fontaine", 246, 742, 0, style="rien", verifier=False)
    v.poser("petit_lavoir", 262, 790, 3, style="rien", verifier=False) if False else None
    v.remplir("rue_fontaine", "g", 6, -6, VILLAGE, "village", ecart=(4, 8), limite=4)
    v.remplir(nom(v, 210, 700), "d", 40, 130, VILLAGE + ["maison_plain_pied"], "village", ecart=(5, 9), limite=3)
    v.remplir(nom(v, 190, 795), "g", 10, 70, VILLAGE, "village", ecart=(5, 9), limite=2)
    v.remplir(nom(v, 210, 700), "g", 20, 60, ["mitoyenne_boutique", "maison_colombages"], "village", ecart=(4, 7), limite=1)
    finir(v, etals=2)


def montoire(v):
    """Village de potiers : deux ateliers et leurs fours bouteilles, briques et argile."""
    v.rue("rue_fours", "ruelle", [grande(v, 690, 757), (697, 734), (716, 718), (742, 720), (755, 740), (750, 764), grande(v, 726, 786)], onde=(.8, 50))
    v.rue("rue_basse", "ruelle", [grande(v, 658, 748), (653, 772), (664, 798), (690, 811), (716, 808), grande(v, 742, 803)])
    v.place("place_potiers", [(704, 738), (726, 736), (732, 752), (714, 764), (702, 756)], "pave_rond")
    v.tracer()
    v.poser("hameau_puits", 713, 746, 0, style="rien", verifier=False)
    v.sur("hameau_potier", "rue_fours", (742, 720), "g", retrait=2, style="commerce")
    v.sur("hameau_potier", "rue_basse", (664, 798), "d", retrait=2, style="commerce")
    MA = ["maison_brique_equerre", "mitoyenne_brique", "maison_colombages", "ferme_maison_seule", "ferme_longere_seule", "maison_village_lucarnes"]
    v.remplir("rue_fours", "g", 6, -6, MA, "village", ecart=(4, 8), limite=3)
    v.remplir("rue_basse", "d", 6, -6, MA, "village", ecart=(4, 8), limite=3)
    v.remplir("rue_basse", "g", 8, -8, MA, "village", ecart=(4, 8), limite=2)
    v.remplir(nom(v, 700, 760), "g", 60, 180, MA, "village", ecart=(5, 9), limite=2)
    finir(v, etals=2)


def la_combe(v):
    """Cité de mineurs au bout de la route : deux rangées de corons, cantine, chevalet au loin."""
    v.rue("rue_corons", "ruelle", [grande(v, -978, 328), (-982, 346), (-1000, 356), (-1022, 350), (-1034, 332)], onde=(.6, 40))
    v.tracer()
    v.sur("hameau_coron", "rue_corons", (-1008, 355), "g", retrait=2, style="village", etendue=(6, 12, 3))
    v.sur("hameau_coron", nom(v, -966, 290), (-966, 300), "g", retrait=2, style="village", etendue=(6, 12, 3))
    v.sur("hameau_coron", nom(v, -966, 290), (-967, 296), "d", retrait=2, style="village", etendue=(6, 12, 3))
    MI = ["maison_plain_pied", "maison_bucheron", "ferme_maison_seule", "mitoyenne_boutique"]
    v.remplir("rue_corons", "d", 4, -2, MI, "village", ecart=(5, 9), limite=2, dmax=7)
    v.remplir("rue_corons", "g", 44, -2, MI, "village", ecart=(5, 9), limite=1, dmax=7)
    v.remplir(nom(v, -966, 290), "g", 6, 60, MI, "village", ecart=(5, 9), limite=1, dmax=6)
    v.remplir(nom(v, -966, 290), "d", 4, 60, MI, "village", ecart=(5, 9), limite=1, dmax=6)
    finir(v, garees=.2)


def pont_rouge(v):
    """Hameau d'éleveurs : grande ferme en cour, étables, silo, prés clôturés."""
    import _jardins as J
    v.rue("rue_pres", "chemin", [grande(v, -191, 1002), (-194, 1024), (-212, 1042), (-236, 1036), (-244, 1012), (-232, 988), grande(v, -204, 962)], onde=(1.0, 60))
    v.tracer()
    v.poser("hameau_puits", -222, 1008, 0, style="rien", verifier=False)
    v.sur("ferme_cour", "rue_pres", (-206, 1040), "g", retrait=2, style="ferme") if False else None
    FE = ["ferme_maison_seule", "ferme_longere_seule", "ferme_grange", "ferme_etable", "ferme_hangar"]
    v.sur("ferme_grange", "rue_pres", (-212, 1042), "g", retrait=2, style="ferme")
    v.sur("ferme_silo", "rue_pres", (-236, 1036), "g", retrait=2, style="annexe")
    v.sur("ferme_silo", "rue_pres", (-240, 1000), "g", retrait=2, style="annexe") if False else None
    v.remplir("rue_pres", "d", 4, -4, FE, "ferme", ecart=(8, 12), limite=5)
    v.remplir("rue_pres", "g", 4, -4, FE + ["ferme_poulailler"], "ferme", ecart=(8, 12), limite=4, loin=400)
    v.remplir(nom(v, -200, 950), "g", 6, 80, ["ferme_longere_seule", "ferme_maison_seule", "maison_village_lucarnes"], "village", ecart=(6, 10), limite=2)
    finir(v, garees=.1)


def bois_noir(v):
    """Hameau brûlé : cinq maisons calcinées, deux encore debout, le puits au milieu."""
    v.rue("rue_cendres", "ruelle", [grande(v, -864, -256), (-858, -232), (-868, -210), (-892, -199), (-916, -205), grande(v, -934, -222)], onde=(.8, 50))
    v.place("place_cendres", [(-898, -226), (-878, -228), (-876, -212), (-894, -208)], "pave_rond")
    v.tracer()
    v.poser("hameau_puits", -890, -222, 0, style="rien", verifier=False)
    B_ = ["hameau_maison_brulee", "hameau_brulee_charpente", "hameau_brulee_cheminee", "hameau_brulee_grange"]
    for m in B_:                                                             # quatre ruines, toutes différentes
        v.remplir("rue_cendres", "g", 4, -4, [m], "village", ecart=(5, 9), limite=1, loin=1, dmax=7.5)
    v.remplir("rue_cendres", "d", 4, -4, [B_[2], B_[3]], "village", ecart=(5, 9), limite=1, loin=1, dmax=7.5)
    v.remplir(nom(v, -880, -262), "d", 4, 60, ["maison_bucheron", "chalet_rondins"], "village", ecart=(8, 14), limite=1, dmax=7)
    v.remplir(nom(v, -880, -262), "g", 120, 220, ["maison_bucheron", "chalet_rondins"] + B_, "village", ecart=(8, 14), limite=2, dmax=7)
    finir(v, arbres=2, bancs=1, lampes=False, garees=.12)


def lavandou(v):
    """Hameau de pêcheurs au-dessus de la rivière : maisons à remise de barque, séchoirs à filets."""
    import _jardins as J
    v.rue("rue_filets", "ruelle", [grande(v, -1080, 1481), (-1098, 1470), (-1118, 1478), (-1122, 1498), grande(v, -1112, 1514)], onde=(.6, 40))
    v.place("place_filets", [(-1112, 1484), (-1096, 1482), (-1094, 1498), (-1108, 1502)], "pave_rond")
    v.tracer()
    v.poser("hameau_puits", -1106, 1488, 0, style="rien", verifier=False)
    PE = ["pecheur_pierre", "pecheur_haute", "maison_village_lucarnes", "maison_bois_galerie"]
    v.remplir("rue_filets", "d", 2, -2, PE, "village", ecart=(4, 8), limite=4, dmax=7)
    v.remplir("rue_filets", "g", 2, -2, PE, "village", ecart=(4, 8), limite=1, dmax=6)
    v.remplir(nom(v, -1080, 1520), "d", 20, 130, PE, "village", ecart=(5, 9), limite=3)
    v.remplir(nom(v, -1080, 1520), "g", 20, 130, PE, "village", ecart=(5, 9), limite=2)
    v.remplir(nom(v, -1060, 1492), "g", 10, 60, PE, "village", ecart=(5, 9), limite=2)
    finir(v, etals=1)
    for x, z in ((-1101, 1486), (-1099, 1496), (-1128, 1488)):
        J.objet(v, "m", x, z, "casier_peche", "south")


def hautecol(v):
    """Relais de col : chalets, auberge, maison de bûcheron, neige pas loin."""
    v.rue("rue_col", "ruelle", [grande(v, 637, -446), (660, -444), (673, -426), (668, -404), grande(v, 654, -390)], onde=(.6, 40))
    v.place("place_relais", [(645, -432), (662, -430), (662, -412), (648, -408)], "pave_rond")
    v.tracer()
    v.poser("hameau_puits", 651, -424, 0, style="rien", verifier=False)
    CH = ["chalet_montagne", "chalet_rondins", "chalet_pointu", "maison_bucheron"]
    v.sur("chalet_montagne", nom(v, 636, -440), (636, -432), "d", retrait=3, style="chalet") if False else None
    v.remplir("rue_col", "g", 2, -2, CH, "chalet", ecart=(4, 8), limite=3, dmax=7)
    v.remplir(nom(v, 636, -440), "d", 10, 150, CH, "chalet", ecart=(5, 9), limite=2, dmax=9)
    v.sur("petit_refuge", nom(v, 636, -440), (668, -376), "d", retrait=3, style="chalet")
    v.remplir(nom(v, 636, -440), "g", 6, 90, ["chalet_montagne", "chalet_rondins"], "chalet", ecart=(5, 9), limite=2, dmax=9)
    finir(v, fam="sapin", arbres=3)


def rive_est(v):
    """Hameau en quarantaine : poste sanitaire sur la place, portes condamnées, barrages."""
    v.rue("rue_ouest", "ruelle", [grande(v, 899, 984), (874, 988), (857, 1006), (862, 1030), grande(v, 894, 1038)], onde=(.6, 40))
    v.place("place_tri", [(868, 996), (890, 994), (890, 1018), (870, 1020)], "gravier" if False else "pave_rond")
    v.tracer()
    v.poser("hameau_quarantaine", 871, 1000, 0, style="rien", verifier=False)
    MA = VILLAGE + ["maison_plain_pied"]
    v.remplir("rue_ouest", "g", 6, -6, MA, "village", ecart=(5, 9), limite=4, degats=.35)
    v.remplir(nom(v, 897, 1000), "g", 6, 100, MA, "village", ecart=(5, 9), limite=3, degats=.35) if False else v.remplir(nom(v, 897, 1000), "d", 6, 100, MA, "village", ecart=(5, 9), limite=2, degats=.35)
    v.remplir(nom(v, 897, 1000), "g", 6, 100, MA, "village", ecart=(5, 9), limite=2, degats=.35)
    finir(v, arbres=3, garees=.2)


def dessiner(ident):
    import time
    t = time.time()
    v = ouvrir(ident)
    globals()[ident](v)
    v.sauver()
    d = U.ILE / "planches/petits/hameaux"
    d.mkdir(parents=True, exist_ok=True)
    v.image(str(d / (ident + ".jpg")), 4)
    print("%-13s %2d bâtiments (%d avec annexes), %.0f s" % (ident, sum(b.get("parent") is None for b in v.b), len(v.b), time.time() - t), [b["nom"] for b in v.b if b.get("parent") is None], v.avis[:6], flush=True)
    return v


if __name__ == "__main__":
    for q in sys.argv[1:] or IDS:
        try:
            dessiner(q)
        except Exception:
            import traceback
            print("EN PANNE :", q); traceback.print_exc()
