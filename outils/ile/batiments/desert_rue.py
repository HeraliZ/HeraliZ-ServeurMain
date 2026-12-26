"""Ce qui fait vivre les rues de Mirage : passage habité au-dessus de la Grande Rue, toiles tendues, marchandises, marchand de tapis, palmiers en bac, épaves."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import _desert as D  # noqa: E402
from _desert import JARRE, LAMPE, SABLE, batiment  # noqa: E402

Z = ("mirage",)
PS, DAL = "d:pierre_sable", "d:pierre_sable_dalle[type=bottom]"


# ======================================================================================================================= le passage habité (sabat)
@batiment("desert_sabat", "desert", (23, 18, 10), niveau=3, zones=Z, cave=4, variantes=1, unique=True,
          note="passage habité au-dessus de la rue : trois arches, deux chambres et un salon à moucharabiehs, toit qui relie les terrasses des deux côtés")
def desert_sabat(v, alea, o):
    """Pose : tourné d'un quart, en travers d'une rue de 19 entre deux maisons étroites ; x = 0 et x = 22 sont les garde-corps de leurs terrasses (toit à y = 13)."""
    m = SABLE
    v.notes["sol"] = "pilotis"
    esc = "d:pierre_sable_escalier[facing=%s,half=top]"
    for a, b in ((6, 7), (15, 16)):                                   # deux piles
        v.boite(a, -4, 1, b, 3, 8, PS)
        v.boite(a, 4, 1, b, 7, 8, m.mur)
    for a, b in ((2, 5), (8, 14), (17, 20)):
        v.vide(a, 1, 1, b, 7, 8)
    for z in range(1, 9):                                             # voûtes : deux petites arches, une grande
        for a, b in ((2, 5), (17, 20)):
            v.pose(a, 6, z, esc % "west"); v.pose(b, 6, z, esc % "east")
            v.boite(a, 7, z, b, 7, z, m.mur)
        v.pose(8, 5, z, esc % "west"); v.pose(14, 5, z, esc % "east")
        v.pose(8, 6, z, m.mur); v.pose(14, 6, z, m.mur)
        v.pose(9, 6, z, esc % "west"); v.pose(13, 6, z, esc % "east")
        v.boite(8, 7, z, 9, 7, z, m.mur); v.boite(13, 7, z, 14, 7, z, m.mur)
        v.pose(10, 7, z, esc % "west"); v.pose(12, 7, z, esc % "east")
    for z in (1, 8):                                                  # claveaux de pierre sur les deux faces
        v.boite(8, 7, z, 9, 7, z, PS); v.boite(13, 7, z, 14, 7, z, PS); v.pose(8, 6, z, PS); v.pose(14, 6, z, PS)
    # étage : trois pièces en enfilade
    v.boite(2, 8, 1, 20, 8, 8, "d:bois_palmier")
    v.boite(2, 8, 1, 20, 8, 1, "d:pierre_sable_frise"); v.boite(2, 8, 8, 20, 8, 8, "d:pierre_sable_frise")
    v.piece(2, 8, 1, 20, 13, 8, mur=m.mur)
    v.boite(3, 8, 2, 19, 8, 7, "d:bois_palmier"); v.vide(3, 9, 2, 19, 12, 7)
    v.boite(2, 8, 1, 20, 8, 1, "d:pierre_sable_frise"); v.boite(2, 8, 8, 20, 8, 8, "d:pierre_sable_frise")
    for x, z in ((8, 4), (14, 5)):
        v.boite(x, 9, 2, x, 12, 7, "d:enduit_blanc")
        v.vide(x, 9, z, x, 10, z)
        D.arcade(v, x, 9, z, "z", "blanc")
    v.boite(1, 13, 1, 21, 13, 8, m.mur)
    for x in (4, 6, 16, 18):
        D.fenetre(v, x, 10, 8, "south", "moucharabieh", 2); D.fenetre(v, x, 10, 1, "north", "moucharabieh", 2)
    D.oriel(v, 9, 13, 8, 8, 3, face="south"); D.oriel(v, 9, 13, 1, 8, 3, face="north")
    for x in (3, 5, 17, 19):
        D.bout(v, x, 7, 9, "south"); D.bout(v, x, 7, 0, "north")
    # meubles
    v.meuble(3, 9, 3, "lit_double", "south"); v.meuble(5, 9, 2, "table_chevet", "south"); v.conteneur(6, 9, 2, "t2_armoire_chambre", "south"); D.tapis(v, 4, 5, 6, 6, 9, "kilim"); v.conteneur(3, 9, 7, "t2_malle", "north")
    v.meuble(9, 9, 2, "banquette_orientale_angle", "south"); v.meuble(10, 9, 2, "banquette_orientale", "south"); v.meuble(12, 9, 2, "banquette_orientale", "south"); D.tapis(v, 10, 4, 12, 5, 9, "berbere"); v.meuble(11, 9, 3, "table_plateau", "south")
    v.meuble(13, 9, 7, "plante_morte", "north"); v.conteneur(9, 9, 7, "t3_bibliotheque", "north")
    v.conteneur(19, 9, 7, "t4_cantine", "west"); v.conteneur(16, 9, 7, "t3_etagere_scelles", "north"); v.meuble(17, 9, 7, "cartons_eventres", "north"); v.pose(18, 9, 5, "d:jonchee[taille=moyen]")
    for x in (5, 11, 17):
        v.pose(x, 12, 5 if x != 17 else 6, LAMPE[1] if isinstance(LAMPE, tuple) and LAMPE[0] == "h" else "d:lanterne_orientale[pose=plafond]")
    # escalier vers le toit, garde-corps, terrasse
    v.volee(15, 9, 2, "east", 5, "d:bois_palmier_escalier", sous="d:bois_palmier")
    for x in range(14, 20):
        v.pose(x, 14, 3, m.muret)
    v.pose(14, 14, 2, m.muret)
    D.parapet(v, 1, 1, 21, 8, 14, m, "chaperon", "ns")
    for x in (0, 22):                                                 # les garde-corps des deux terrasses voisines s'ouvrent
        v.vide(x, 14, 4, x, 16, 5)
    v.vide(1, 14, 3, 1, 16, 6); v.vide(21, 14, 3, 21, 16, 6)
    D.pergola(v, 8, 4, 12, 7, 14, 3, toile_=True)
    v.meuble(10, 14, 6, "table_plateau", "south"); v.pose(9, 14, 6, "d:coussin_rouge"); v.pose(12, 14, 6, "d:coussin_bleu")
    v.meuble(4, 14, 6, "corde_linge", "south"); v.pose(3, 14, 2, "d:jarre[taille=grand]"); v.pose(4, 14, 2, "d:jarre[taille=moyen]"); v.conteneur(6, 14, 2, "t2_tonneau", "south")
    v.pose(19, 14, 7, "d:antenne_parabolique[facing=south]")
    # rue : lanternes sur les piles, bancs de pierre
    for x in (6, 16):
        v.pose(x, 4, 9, "d:lanterne_orientale_murale[facing=south]"); v.pose(x, 4, 0, "d:lanterne_orientale_murale[facing=north]")
    for z in (3, 4, 5, 6):
        v.pose(5, 1, z, DAL); v.pose(17, 1, z, DAL)
    v.pose(7, 1, 9, "d:jarre[taille=grand]"); v.pose(15, 1, 0, "d:jarre[taille=grand]")
    D.user(v, 2, 1, 0, 20, 13, 9, m, .06)
    v.entree(11, 9, "south"); v.entree(11, 0, "north", principale=False)
    v.entree(0, 4, "west", y=14, principale=False); v.entree(22, 4, "east", y=14, principale=False)


# ======================================================================================================================= toile tendue en travers d'une rue
@batiment("desert_toile_rue", "petit", (19, 11, 5), niveau=1, zones=Z, variantes=3, note="voile clair tendu entre deux façades, à huit blocs de haut ; entier ou déchiré")
def desert_toile_rue(v, alea, o):
    v.notes["sol"] = "pilotis"
    l = int(o.get("long", 19))
    dechire = int(o.get("dechire", alea.integers(3))) == 0
    for x in range(l):
        for z in range(1, 4):
            if dechire and x > l * .62 and (z == 1 or x > l - 4 or alea.random() < .25) and x < l - 1:
                continue
            v.pose(x, 8, z, "d:toile_tendue[facing=south]")
    v.entree(l // 2, 4)


# ======================================================================================================================= marchandises contre une façade (dos au nord)
def _paille(v, alea):
    v.pose(0, 1, 0, "hay_block"); v.pose(1, 1, 0, "hay_block[axis=x]"); v.pose(0, 2, 0, "hay_block[axis=z]"); v.pose(2, 1, 0, "hay_block")
    v.conteneur(3, 1, 1, "t2_brouette", "south"); v.pose(5, 1, 0, "d:jarre[taille=grand]"); v.pose(1, 1, 1, "d:jonchee[taille=petit]")


def _tapis(v, alea):
    for x in range(0, 4):                                             # murette où sèchent les tapis
        v.pose(x, 1, 0, "d:brique_crue"); v.pose(x, 2, 0, "d:tapis_kilim" if x < 2 else "d:tapis_berbere")
    v.pose(1, 1, 1, "d:tapis_berbere"); v.pose(2, 1, 1, "d:tapis_berbere"); v.pose(1, 1, 2, "d:tapis_berbere"); v.pose(2, 1, 2, "d:tapis_berbere")
    v.meuble(4, 1, 0, "rouleaux_tapis", "south"); v.meuble(5, 1, 0, "rouleaux_tapis", "south"); v.conteneur(5, 1, 1, "t2_malle", "south")


def _renverse(v, alea):
    v.meuble(1, 1, 1, "table_renversee", "south"); v.conteneur(0, 1, 0, "nourriture1_sacs_epices", "south"); v.conteneur(4, 1, 0, "t1_cagettes_marche", "south"); v.pose(3, 1, 1, "d:jonchee[taille=grand]")
    v.pose(4, 1, 2, "d:jarre[taille=petit]"); v.meuble(5, 1, 1, "cartons_eventres", "south"); v.pose(2, 1, 2, "d:gravats[taille=petit]")


def _poteries(v, alea):
    v.conteneur(0, 1, 0, "t1_etagere_poteries", "south"); v.meuble(1, 1, 0, "etagere_poteries", "south")
    for x, z, t in ((2, 0, "grand"), (3, 0, "moyen"), (4, 0, "grand"), (3, 1, "petit"), (5, 1, "moyen"), (1, 1, "petit")):
        v.pose(x, 1, z, "d:jarre[taille=%s]" % t)
    v.pose(4, 1, 2, "d:gravats[taille=petit]")


def _caisses(v, alea):
    v.pose(0, 1, 0, "barrel[facing=up]"); v.pose(1, 1, 0, "barrel[facing=south]"); v.pose(0, 2, 0, "barrel[facing=east]"); v.conteneur(2, 1, 0, "t1_etal_bois", "south"); v.conteneur(4, 1, 0, "t2_caisses_pommes", "south")
    v.meuble(5, 1, 1, "sacs_epices", "south"); v.meuble(1, 1, 1, "sacs_epices", "south")


GENRES = [_paille, _tapis, _renverse, _poteries, _caisses]


@batiment("desert_marchandises", "petit", (6, 5, 4), niveau=1, zones=Z, variantes=5, note="marchandises contre une façade : paille et brouette, tapis qui sèchent, étal renversé, poteries, caisses (option genre 0 à 4)")
def desert_marchandises(v, alea, o):
    v.vide(0, 1, 0, 5, 3, 3)
    GENRES[int(o.get("genre", alea.integers(5))) % 5](v, alea)
    if o.get("auvent"):
        D.auvent(v, 0, 5, 0, 3, "south", o["auvent"])
    v.entree(3, 3)


# ======================================================================================================================= charrette, ombrière de marché
@batiment("desert_charrette", "petit", (7, 5, 4), niveau=1, zones=Z, variantes=3, note="charrette à bras : paille, jarres ou tapis (option genre 0 à 2), brancards au sol, brouette à côté")
def desert_charrette(v, alea, o):
    v.vide(0, 1, 0, 6, 4, 3)
    for x in range(1, 5):                                             # plateau de lattes, à un mètre du sol
        for z in (1, 2):
            v.pose(x, 1, z, "spruce_slab[type=top]")
    for x in (2, 3):                                                  # roues pleines contre le plateau
        v.pose(x, 1, 0, "dark_oak_trapdoor[facing=north,half=bottom,open=true]"); v.pose(x, 1, 3, "dark_oak_trapdoor[facing=south,half=bottom,open=true]")
    for z in (1, 2):
        D.bout(v, 5, 1, z, "east")
    g = int(o.get("genre", alea.integers(3))) % 3
    if g == 0:
        for x, y, z in ((1, 2, 1), (1, 2, 2), (2, 2, 1), (2, 2, 2), (3, 2, 2), (1, 3, 1), (2, 3, 2)):
            v.pose(x, y, z, "hay_block[axis=%s]" % ("x" if (x + z) % 2 else "z"))
        v.pose(5, 1, 3, "d:jonchee[taille=petit]")
    elif g == 1:
        for x, z, t in ((1, 1, "grand"), (2, 2, "moyen"), (3, 1, "grand"), (4, 2, "petit"), (1, 2, "moyen")):
            v.pose(x, 2, z, "d:jarre[taille=%s]" % t)
        v.pose(5, 1, 0, "d:jarre[taille=grand]"); v.pose(6, 1, 3, "d:gravats[taille=petit]")
    else:
        for x in (1, 2):
            v.meuble(x, 2, 1, "rouleaux_tapis", "south")
        D.tapis(v, 3, 1, 4, 2, 2, "kilim"); v.meuble(1, 2, 2, "sacs_epices", "south"); v.pose(6, 1, 0, "d:jarre[taille=moyen]")
    v.conteneur(0, 1, 3, ("t2_seau", "t1_cagettes_marche", "t2_malle")[g], "south")
    v.entree(6, 2, "east")


@batiment("desert_ombriere", "petit", (8, 6, 7), niveau=1, zones=Z, variantes=4, note="ombrière de marché : quatre perches fines, grand voile, étals dessous (option genre 0 à 3)")
def desert_ombriere(v, alea, o):
    v.vide(0, 1, 0, 7, 5, 6)
    for x in (1, 6):
        for z in (1, 5):
            v.boite(x, 1, z, x, 3, z, "dark_oak_fence")
    for x in range(0, 8):
        for z in range(0, 7):
            if x in (0, 7) and z in (0, 6) or x in (1, 6) and z in (1, 5):
                continue
            v.pose(x, 3, z, "d:toile_tendue[facing=south]")
    g = int(o.get("genre", alea.integers(4))) % 4
    v.meuble(2, 1, 2, "etal_bois", "south"); v.meuble(4, 1, 2, ("sacs_epices", "etagere_poteries", "rouleaux_tapis", "sacs_epices")[g], "south"); v.conteneur(5, 1, 2, ("nourriture1_sacs_epices", "t1_etagere_poteries", "t2_malle", "t2_caisses_pommes")[g], "south")
    v.meuble(5, 1, 5, "etal_bois", "north"); v.pose(2, 1, 5, "d:jarre[taille=grand]"); v.pose(3, 1, 5, "d:jarre[taille=moyen]"); v.pose(1, 1, 3, "barrel[facing=up]")
    v.meuble(6, 1, 3, "tabouret_bar" if g == 3 else "chaise_bois_renversee", "west")
    v.pose(3, 2, 3, "d:lanterne_orientale[pose=plafond]")
    v.entree(3, 6)


# ======================================================================================================================= marchand de tapis, palmier en bac, voitures abandonnées
@batiment("desert_marchand_tapis", "petit", (11, 4, 9), niveau=2, zones=Z, variantes=2, note="marchand de tapis à même la place : tapis étalés, rouleaux, thé, coffre")
def desert_marchand_tapis(v, alea, o):
    v.vide(0, 1, 0, 10, 3, 8)
    for x0, z0, x1, z1, g in ((1, 1, 2, 3, "kilim"), (4, 1, 6, 2, "berbere"), (8, 1, 9, 3, "berbere"), (1, 5, 3, 6, "berbere"), (5, 4, 6, 6, "kilim"), (8, 5, 9, 7, "kilim")):
        D.tapis(v, x0, z0, x1, z1, 1, g)
    for x in (3, 5, 6):
        v.meuble(x, 1, 0, "rouleaux_tapis", "south")
    v.meuble(7, 1, 4, "parasol", "south"); v.conteneur(7, 1, 0, "t2_malle", "south"); v.conteneur(0, 1, 4, "t1_tas_vetements", "east"); v.meuble(4, 1, 7, "table_plateau", "south"); v.pose(3, 1, 7, "d:coussin_rouge"); v.pose(5, 1, 7, "d:coussin_bleu")
    v.pose(10, 1, 4, "d:jarre[taille=grand]"); v.pose(0, 1, 0, "d:jarre[taille=moyen]")
    v.entree(5, 8)


@batiment("desert_palmier_bac", "petit", (5, 18, 5), niveau=1, zones=Z, cave=2, variantes=4, note="palmier dans son bac de pierre, banc sur le tour")
def desert_palmier_bac(v, alea, o):
    v.boite(0, 0, 0, 4, 0, 4, "d:dallage_sable")
    v.boite(1, -1, 1, 3, 1, 3, PS); v.boite(2, -1, 2, 2, 1, 2, "grass_block")
    for k in range(5):
        for x, z in ((k, 0), (k, 4), (0, k), (4, k)):
            v.pose(x, 1, z, DAL)
    for x, z in ((1, 1), (3, 1), (1, 3), (3, 3)):
        v.pose(x, 2, z, "fern")
        v.pose(x, 1, z, "grass_block")
    D.palmier(v, 2, 2, 2, int(alea.integers(9, 13)), alea, None)
    v.entree(2, 4)


@batiment("desert_epave_rue", "petit", (11, 5, 11), niveau=2, zones=Z, variantes=4, note="voiture abandonnée en travers de la rue, portes ouvertes, bagages au sol")
def desert_epave_rue(v, alea, o):
    n = ["vehicules_voiture_civile_5_bleue", "vehicules_camionnette_jaune", "vehicules_voiture_civile_1_verte", "vehicules_pick_up"][int(o.get("genre", alea.integers(4)))]
    v.vide(0, 1, 0, 10, 4, 10)
    v.conteneur(5, 1, 5, n, "south")
    for x, z, q, nom in ((9, 3, "c", "t2_valise"), (1, 7, "c", "t1_cartons_ecrases"), (9, 8, "m", "cartons_eventres"), (1, 3, "m", "papiers_au_sol")):
        if v.libre(x, 1, z):
            (v.conteneur if q == "c" else v.meuble)(x, 1, z, nom, "south")
    v.pose(8, 1, 1, "d:jonchee[taille=grand]") if v.libre(8, 1, 1) else None
    v.entree(5, 10); v.entree(0, 5, "west", principale=False)
