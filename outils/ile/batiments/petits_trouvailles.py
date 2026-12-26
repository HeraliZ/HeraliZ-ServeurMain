"""Trouvailles : de toutes petites scènes (un sac derrière un tronc flotté, une voiture au fossé, une cache sous les feuilles) semées sur les plages, le long des sentiers et des routes.
Option scene = numéro ; sinon la graine choisit. Un ou deux conteneurs ; à peu près une fois sur deux, un t3 à t5. Rien de haut, peu de blocs, le terrain garde sa pente."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from registre import batiment  # noqa: E402
from _petits import *  # noqa: E402,F401,F403
from _grands import poser_grand  # noqa: E402,F401

SOLS |= {"minecraft:sand", "heraliz_decors:sable_tasse", "minecraft:snow_block"}
FLOTTE = "oak_wood"                                                            # bois blanchi par la mer


def _sang(v, x, z, forme="gouttes", f="south"):
    if v.lire(x, 1, z) in (0, 1):
        v.pose(x, 1, z, "d:tache_sang[forme=%s,facing=%s,pose=sol]" % (forme, f))


def _c(v, x, z, nom, f="south", y=1):
    return v.conteneur(x, y, z, nom, f)


def _sable(v, x, z, r=2.2, h=5, e="d:couche_sable"):
    """Sable (ou neige) poussé contre un objet, en couches fines."""
    for a in range(v.l):
        for b in range(v.p):
            d = math.hypot(a - x, b - z)
            if 0 < d < r and v.lire(a, 1, b) == 0:
                n = int(round(h * (1 - d / r) + v.alea.random()))
                if n > 0:
                    v.pose(a, 1, b, "%s[%s=%d]" % (e, "niveau" if e.startswith("d:") else "layers", min(7, n)))


def _planches(v, pts, e="spruce_slab"):
    for x, z in pts:
        if v.lire(x, 1, z) == 0:
            v.pose(x, 1, z, sl(e))


def _tronc(v, x, z, l, e=FLOTTE, axe="x"):
    v.boite(x, 1, z, x + (l - 1 if axe == "x" else 0), 1, z + (l - 1 if axe == "z" else 0), avec(e, axis=axe))


def _scene(v, o, liste):
    k = o.get("scene")
    k = int(v.alea.integers(len(liste))) if k is None else int(k) % len(liste)
    v.notes["scene"] = k
    liste[k]()
    fort = [q for q in v.loot if q[3][:2] in ("t3", "t4", "t5")]
    if fort:
        v.notes["surprise"] = [{"p": list(q[:3]), "nom": q[3]} for q in fort[:1]]


@batiment("trouvaille_plage", "petit", (9, 5, 8), niveau=1, zones=("plage",), note="petite scène de laisse de mer : sac, caisse échouée, feu de camp, radeau, cantine derrière un rocher")
def trouvaille_plage(v, alea, o):
    g = lambda x, z, t="moyen": v.pose(x, 1, z, "d:rocher[taille=%s]" % t) if v.lire(x, 1, z) == 0 else None  # noqa: E731

    def sac_marin():
        _tronc(v, 2, 5, 5); v.pose(7, 1, 4, ECORCE["oak"]); v.pose(1, 1, 6, sl("birch_slab")); _c(v, 4, 4, "t4_sac_marin", "north"); _sable(v, 4, 6, 2.6, 4); g(6, 2, "petit")

    def douane():
        _c(v, 4, 4, "t3_caisse_douane"); _planches(v, ((6, 5), (7, 3), (2, 6), (1, 3))); _sable(v, 4, 4, 2.7, 6); _tronc(v, 6, 1, 2)

    def bouee():
        _c(v, 5, 4, "t3_bouee_sauvetage"); _c(v, 2, 3, "t1_tas_vetements"); v.meuble(3, 1, 5, "filet_peche", "south"); _planches(v, ((7, 5), (6, 2)), "birch_slab"); g(1, 6)

    def noye():
        _sang(v, 3, 5, "trainee", "east"); _sang(v, 4, 5, "trainee", "east"); _sang(v, 2, 5, "eclaboussures"); _c(v, 5, 4, "t4_paquetage"); _c(v, 6, 6, "t1_sac_a_main"); g(7, 3, "grand"); _tronc(v, 1, 2, 3)

    def cantine():
        g(4, 5, "grand"); g(5, 5, "grand"); g(3, 4); g(6, 4, "petit"); g(7, 6, "petit"); _c(v, 5, 3, "t4_cantine", "north"); _sable(v, 5, 3, 1.9, 4)

    def pecheur():
        _c(v, 3, 4, "t2_caisse_peche"); _c(v, 5, 4, "t1_casier_peche"); v.meuble(6, 1, 4, "casier_peche", "south"); v.meuble(4, 1, 6, "filet_peche", "south"); v.boite(1, 1, 3, 1, 3, 3, ECORCE["oak"]); v.pose(7, 1, 6, "d:chaise_paillee[facing=west]")

    def feu_plage():
        feu(v, 4, 4, sol="gravel"); _tronc(v, 2, 6, 3); _tronc(v, 6, 3, 2, axe="z"); _c(v, 2, 3, "t2_glaciere", "east"); _c(v, 7, 6, "t1_caisses_biere", "west"); v.pose(5, 1, 7, "blue_carpet") if v.dedans(5, 1, 7) else None

    def radeau():
        for x in range(2, 7):
            for z in (3, 4, 5):
                v.pose(x, 1, z, "oak_log[axis=z]")
        v.boite(3, 2, 3, 3, 2, 5, sl("spruce_slab")); v.boite(6, 2, 3, 6, 2, 5, sl("spruce_slab")); _c(v, 5, 4, "t5_caisse_fusees", "south", 2); _c(v, 2, 6, "t1_jerricans"); _sable(v, 2, 2, 2.2, 4)

    def bagages():
        _c(v, 3, 4, "t1_valise_ouverte"); _c(v, 5, 3, "t2_valises_anciennes"); _c(v, 6, 5, "t1_tas_vetements"); v.pose(4, 1, 6, "white_carpet"); v.pose(2, 1, 6, "blue_carpet"); _tronc(v, 1, 1, 4)

    def munitions():
        _c(v, 4, 4, "t4_caisse_munitions_bois", "east"); v.pose(3, 1, 4, "orange_wool"); v.pose(2, 1, 6, "orange_wool"); _planches(v, ((6, 4), (6, 5), (7, 2))); _sable(v, 3, 3, 2.8, 6)

    _scene(v, o, [sac_marin, pecheur, douane, feu_plage, cantine, bagages, munitions, bouee, radeau, noye])
    v.entree(4, 7) if v.lire(4, 1, 7) in (0, 1) else v.entree(6, 7)


@batiment("trouvaille_sentier", "petit", (9, 7, 9), niveau=1, zones=("foret", "sentier"), cave=2, note="petite scène de sentier : sac au pied d'une souche, cache enterrée, table de pique-nique, piège, abri de branches")
def trouvaille_sentier(v, alea, o):
    e = ["spruce_log", "oak_log"][int(alea.integers(2))]

    def souche_sac():
        souche(v, 4, 4, e); _c(v, 5, 4, "t2_sac_randonnee"); _c(v, 3, 5, "t1_sacs_courses"); buches(v, 6, 1, 2, 2, 1, "south", e); plante(v, 2, 3, "fern"); plante(v, 7, 6, "fern")

    def tronc():
        if dessine("tronc_couche"):
            v.meuble(1, 1, 4, "tronc_couche", "south"); _c(v, 4, 2, "t3_housse_fusil", "north")
        else:
            tronc_couche(v, 1, 4, "x", 7, e); _c(v, 4, 3, "t3_housse_fusil", "north"); v.pose(6, 2, 4, "moss_carpet"); v.pose(3, 2, 4, "moss_carpet")
        plante(v, 7, 3, "fern"); plante(v, 2, 5, "fern"); plante(v, 6, 5, "fern")

    def sang_rocher():
        v.pose(5, 1, 2, "d:rocher[taille=grand]"); v.pose(6, 1, 3, "d:rocher[taille=moyen]"); _c(v, 4, 2, "t4_sac_a_dos"); _sang(v, 4, 4, "trainee", "north"); _sang(v, 4, 5, "trainee", "north"); _sang(v, 4, 6, "gouttes"); _sang(v, 4, 3, "grande_flaque"); plante(v, 2, 2, "fern")

    def cache():
        for x, z in ((4, 4), (5, 4), (4, 5)):
            v.pose(x, 0, z, "air"); v.pose(x, 1, z, "air"); v.pose(x, -1, z, "coarse_dirt")
        _c(v, 4, 4, "t4_caisse_munitions_bois", "south", 0); v.pose(5, 1, 3, "d:couche_terre[niveau=6]"); v.pose(6, 1, 4, "d:couche_terre[niveau=4]"); v.pose(6, 1, 3, "d:couche_terre[niveau=3]"); v.pose(3, 1, 4, tr("spruce_trapdoor", "west", True))
        v.pose(6, 1, 5, "d:jonchee"); plante(v, 2, 6, "fern")

    def velo():
        v.meuble(3, 1, 4, "velo_abandonne", "south"); _c(v, 5, 5, "t2_sacoche"); _c(v, 6, 3, "t1_boites_pizza"); plante(v, 2, 6, "fern")

    def banc():
        v.pose(4, 1, 3, "d:banc_parc[facing=south]"); v.pose(3, 1, 3, "d:banc_parc_casse[facing=south]"); _c(v, 6, 3, "t1_corbeille_rue"); v.boite(1, 1, 4, 1, 2, 4, "stripped_spruce_log"); v.pose(1, 3, 4, sl("spruce_slab"))
        _c(v, 4, 5, "t1_cartable"); tache(v, 4, 4, 2.6, 1.8, "gravel", flou=.4)

    def table():
        if dessine("table_pique_nique"):
            v.meuble(3, 1, 5, "table_pique_nique", "south")
        else:
            v.boite(3, 1, 4, 5, 1, 4, sl("spruce_slab", "top")); v.boite(3, 1, 2, 5, 1, 2, sl("spruce_slab")); v.boite(3, 1, 6, 5, 1, 6, sl("spruce_slab"))
        _c(v, 7, 4, "t2_glaciere", "west"); _c(v, 1, 5, "t1_grand_cabas", "east")

    def pieges():
        _c(v, 3, 3, "t3_caisse_pieges"); v.boite(5, 1, 3, 5, 2, 3, ECORCE["spruce"]); v.boite(7, 1, 4, 7, 2, 4, ECORCE["spruce"]); v.pose(6, 1, 5, "u:barbeles") if "heralisz_utils:barbeles" in B.DEFS else v.pose(6, 1, 5, "cobweb"); _sang(v, 5, 5, "petite_flaque"); _sang(v, 4, 6, "gouttes"); tronc_couche(v, 1, 6, "x", 2, e)

    def abri():
        v.boite(2, 3, 2, 6, 3, 2, avec(e, axis="x")); v.boite(2, 1, 2, 2, 2, 2, ECORCE["oak"]); v.boite(6, 1, 2, 6, 2, 2, ECORCE["oak"])
        for x in range(2, 7):
            v.pose(x, 3, 3, st("d:chaume_escalier", "north")) if alea.random() < .9 else None; v.pose(x, 2, 4, st("d:chaume_escalier", "north")) if alea.random() < .85 and x != 4 else None
            plante(v, x, 5, "fern") if x in (2, 6) else None
        _c(v, 5, 3, "t4_paquetage_tente", "north"); v.pose(3, 1, 3, "brown_carpet"); _c(v, 7, 6, "t1_jerricans", "west")

    def cueilleur():
        _c(v, 4, 4, "t2_panier"); plante(v, 3, 3, "brown_mushroom"); plante(v, 5, 5, "red_mushroom"); plante(v, 2, 5, "brown_mushroom"); souche(v, 6, 3, e); _c(v, 6, 5, "t1_tas_vetements"); plante(v, 7, 6, "fern")

    def foudroye():
        arbre_mort(v, 5, 3, 6, part=.5); _c(v, 4, 5, "t3_coffre_chasse"); tronc_couche(v, 2, 6, "x", 4, e); v.pose(6, 1, 5, "d:jonchee"); plante(v, 2, 2, "fern")

    def tente():
        for x, z in ((3, 3), (4, 3), (5, 3), (3, 4), (5, 4), (4, 5)):
            v.pose(x, 1, z, "green_carpet" if (x + z) % 3 else "gray_carpet")
        _c(v, 4, 4, "t2_materiel_camping"); feu(v, 6, 6); _c(v, 2, 6, "t1_sacs_poubelle")

    _scene(v, o, [souche_sac, tronc, table, cache, velo, sang_rocher, cueilleur, pieges, banc, abri, tente, foudroye])
    v.entree(4, 8)


@batiment("trouvaille_route", "petit", (11, 6, 9), niveau=1, zones=("route",), note="petite scène de bas-côté : voiture au fossé, moto couchée, valises, brancard, tracteur en panne")
def trouvaille_route(v, alea, o):
    def fosse():
        _c(v, 5, 4, ["vehicules_voiture_civile_5_bleue", "vehicules_voiture_civile_1_rouge", "vehicules_voiture_civile_1_verte"][int(alea.integers(3))], "east"); modele(v, 9, 4, "chene", 8, part=.5); _c(v, 3, 7, "t2_caisse_outils"); _c(v, 7, 7, "t1_jerricans"); v.pose(1, 1, 6, "d:pneu")

    def moto():
        _c(v, 4, 4, "vehicules_moto", "east"); _c(v, 7, 4, "t3_topcase_moto"); _sang(v, 5, 6, "trainee", "east"); _sang(v, 6, 6, "trainee", "east"); _sang(v, 7, 6, "petite_flaque"); v.pose(2, 1, 6, "d:gravats[taille=petit]")

    def valises():
        _c(v, 3, 4, "t2_valise"); _c(v, 4, 4, "t1_valise_ouverte"); _c(v, 6, 5, "t1_tas_vetements"); v.pose(5, 1, 3, "d:chaise_bois_renversee[facing=east]"); v.pose(7, 1, 3, "d:jonchee")

    def caddie():
        _c(v, 4, 4, "t1_caddie_renverse"); _c(v, 6, 4, "t1_sacs_courses"); _c(v, 3, 6, "t2_cartons"); v.meuble(6, 1, 6, "papiers_au_sol", "south")

    def controle():
        v.pose(3, 1, 3, "d:barrage_routier[facing=south]"); v.pose(5, 1, 3, "d:barrage_routier[facing=south]"); _c(v, 7, 4, "t3_sac_police"); _sang(v, 5, 5, "eclaboussures"); _sang(v, 6, 5, "trainee", "east"); _c(v, 2, 6, "t1_corbeille_rue")

    def tracteur():
        _c(v, 5, 4, ["vehicules_tracteur_1_rouge", "vehicules_tracteur_2_vert", "vehicules_tracteur_3_gris"][int(alea.integers(3))], "east"); _c(v, 2, 7, "t2_caisse_outils"); _c(v, 7, 7, "t2_sacs_engrais")

    def brancard():
        _c(v, 3, 4, "t3_brancard"); _c(v, 6, 4, "t3_sac_secours"); _sang(v, 3, 6, "grande_flaque"); _sang(v, 4, 6, "trainee", "east"); v.pose(8, 1, 3, "d:sac_mortuaire[facing=south]"); v.pose(7, 1, 6, "white_carpet")

    def pillards():
        _c(v, 5, 4, "vehicules_pick_up", "west"); _c(v, 8, 7, "t4_jerricans"); _c(v, 2, 7, "t3_sac_saisie"); v.pose(4, 1, 7, "d:pneu")

    def caravane():
        if not dessine("caravane_abandonnee"):
            return valises()
        _c(v, 5, 4, "t1_caravane_abandonnee", "east"); _c(v, 3, 7, "t1_sacs_poubelle"); _c(v, 7, 7, "t2_glaciere"); v.pose(5, 1, 7, "d:chaise_metal[facing=north]"); v.pose(9, 1, 7, "d:chaise_bois_renversee[facing=west]")

    def affiche():                                                       # un marcheur a dormi derrière le panneau, à l'abri du vent
        if not dessine("panneau_publicitaire"):
            return caddie()
        v.meuble(2, 1, 4, "panneau_publicitaire", "south"); v.pose(3, 1, 3, "brown_carpet"); v.pose(4, 1, 3, "brown_carpet"); _c(v, 6, 3, "t2_sac_randonnee", "north"); feu(v, 4, 1); _c(v, 9, 6, "t1_corbeille_rue")

    def tir():                                                           # stand de tir improvisé
        if not dessine("cible_tir"):
            return valises()
        for x in (2, 5, 8):
            v.meuble(x, 1, 1, "cible_tir", "south")
        v.boite(3, 1, 6, 6, 1, 6, sl("spruce_slab", "top")); _c(v, 8, 6, "t3_housse_fusil"); _c(v, 1, 6, "t2_caisse_outils"); v.pose(4, 1, 7, "d:jonchee"); v.pose(6, 1, 7, "d:chaise_bois_renversee[facing=east]")

    _scene(v, o, [fosse, valises, moto, tracteur, controle, caddie, brancard, pillards, caravane, affiche, tir])
    v.entree(5, 8)


@batiment("trouvaille_neige", "petit", (9, 6, 8), niveau=2, zones=("neige",), note="petite scène de neige : motoneige en panne, traîneau, caisse de fusées, fût et radio")
def trouvaille_neige(v, alea, o):
    n = "snow"

    def moto():
        v.pose(4, 1, 4, "d:motoneige[facing=east]"); _c(v, 6, 5, "t4_sac_a_dos"); _sable(v, 3, 3, 2.4, 5, n); _c(v, 2, 6, "t4_jerricans")

    def traineau():
        v.pose(4, 1, 4, "d:traineau[facing=east]"); _c(v, 6, 4, "t2_malle"); v.pose(2, 1, 5, "d:skis_croises[facing=south]"); _sable(v, 5, 2, 2.2, 4, n)

    def fusees():
        _c(v, 4, 4, "t5_caisse_fusees"); _sable(v, 4, 4, 2.6, 3, n); v.pose(7, 1, 3, "d:fut_gele[facing=south]")

    def radio():
        v.meuble(6, 1, 3, "balise_polaire", "south"); _c(v, 4, 4, "t4_caisse_radio"); v.pose(3, 1, 3, "d:caisse_materiel_polaire[facing=south]"); _c(v, 2, 5, "t2_bac_rangement"); _sable(v, 3, 2, 2.0, 5, n)

    _scene(v, o, [moto, traineau, fusees, radio])
    v.entree(4, 7)


@batiment("trouvaille_desert", "petit", (9, 6, 8), niveau=2, zones=("desert",), note="petite scène du désert : jarres et panier, ossements et sac de chasse, caisse ensablée, bidons")
def trouvaille_desert(v, alea, o):
    def jarres():
        v.pose(3, 1, 4, "d:jarre"); v.pose(4, 1, 3, "d:petite_jarre"); _c(v, 5, 4, "t2_panier"); v.pose(6, 1, 3, "d:jarre"); v.pose(7, 1, 6, "dead_bush")

    def os_():
        v.pose(3, 1, 3, "bone_block[axis=x]"); v.pose(4, 1, 3, "bone_block[axis=x]"); v.pose(6, 1, 4, "bone_block[axis=z]"); v.pose(2, 1, 5, "bone_block[axis=y]"); _c(v, 5, 5, "t3_sac_chasse"); _sable(v, 3, 2, 2.3, 5); v.pose(7, 1, 6, "dead_bush")

    def caisse():
        _c(v, 4, 4, "t4_caisse_munitions_bois"); v.pose(3, 1, 4, "orange_wool"); _sable(v, 4, 3, 2.8, 6); _planches(v, ((6, 6), (2, 6)))

    def bidons():
        v.pose(3, 1, 4, "d:pneu"); _c(v, 4, 4, "t3_jerricans_essence"); _c(v, 6, 5, "t1_pneus"); _sable(v, 5, 3, 2.0, 4); v.pose(2, 1, 6, "dead_bush")

    _scene(v, o, [jarres, os_, caisse, bidons])
    v.entree(4, 7)
