"""Classement de chaque bloc de la palette du monde pour les contrôles de logique.

  import classes as K ; K.charger(L.NOMS)  ->  tableaux par indice de palette :
    K.CAT      catégorie (VIDE, PLEIN, BAS, OBJET, PORTE, ECHELLE, EAU, CLOTURE, ARBRE)
    K.PASSE    un joueur peut occuper la case (air, plantes, objets plats, portes qu'on ouvre, échelles, eau, arbres modelés)
    K.DECOR    objet de décor, meuble ou conteneur (même plat ou accroché)
    K.FACE     0 nord, 1 est, 2 sud, 3 ouest, -1 sans orientation ; K.CASE : numéro de case d'un objet de plusieurs cases
    K.VITRE, K.FEUILLE, K.NATUREL (sol naturel), K.ROUTE (chaussée)
"""
import json
import os
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ICI = Path(__file__).resolve().parent
DEPOT = Path(os.environ.get("HZ_DEPOT", Path(__file__).resolve().parents[3]))
sys.path.insert(1, str(DEPOT / "outils" / "ile"))
import blocs as B  # noqa: E402

VIDE, PLEIN, BAS, OBJET, PORTE, ECHELLE, EAU, CLOTURE, ARBRE = range(9)
NOMS_CAT = ["vide", "plein", "bas", "objet", "porte", "echelle", "eau", "cloture", "arbre"]
FACES = {"north": 0, "east": 1, "south": 2, "west": 3}
DIR = [(0, -1), (1, 0), (0, 1), (-1, 0)]            # (dx, dz) de nord, est, sud, ouest

MC_VIDE = re.compile(r"^minecraft:(air|cave_air|void_air|light|barrier|structure_void|.*_carpet|snow|lily_pad|.*pressure_plate|.*_button|.*torch|rail|powered_rail|redstone_wire|lever|"
                     r"cobweb|.*_banner|.*_sign|chain|end_rod|tripwire.*|string|fire|glow_lichen|hanging_roots|big_dripleaf.*|sugar_cane|kelp.*|seagrass|tall_seagrass|.*sapling|"
                     r"candle|.*_candle)$")
MC_OBJET = re.compile(r"^minecraft:(.*_bed|campfire|soul_campfire|barrel|smoker|furnace|blast_furnace|anvil|bell|cauldron|composter|lectern|stonecutter|grindstone|smithing_table|"
                      r"potted_.*|flower_pot|lantern|soul_lantern|beehive|tnt|piston|chest|crafting_table|bookshelf|jukebox|loom|brewing_stand|lightning_rod|cactus|sponge|wet_sponge|"
                      r"hay_block|pumpkin|carved_pumpkin|melon)$")
MC_CLOTURE = re.compile(r"^minecraft:(.*_fence|.*_wall|.*glass_pane|iron_bars)$")
PORTES = re.compile(r"^minecraft:.*(_door|_trapdoor|_fence_gate)$|^heraliz_decors:(porte_(?!au_sol|serviettes).*|cellule_door|barriere_levante_levee)$|^heralisz_bunker:.*door.*$")
ECHELLES = re.compile(r"^minecraft:(ladder|vine|scaffolding)$|^heraliz_decors:(echelle_.*|echelle)$")
CLOTURES = re.compile(r"^heraliz_decors:(grillage|grillage_haut|balustrade_.*|barricade|glissiere.*|barriere_.*|barrage_routier|fenetre_.*|hublot.*)$|"
                      r"^heralisz_utils:(barbeles)$")
CONSTRUCTION = re.compile(r"^heraliz_decors:(.*_(dalle|escalier|mur|frise)|poutre_.*|treillis_.*|bout_poutre|gros_tuyau_.*|conduit|gaine_calorifugee|cheminee_brique|"
                          r"arc_.*|pilier_.*|verriere|conteneur_(paroi|porte)_.*|passerelle_poteau|pylone_.*|mat_stade|poteau_.*|stalactite|rocher|roche_.*|filon_.*|sable_dune|gravats|"
                          r"tas_.*|sacs_sable.*|neige_tassee|glacons|cristaux_mine|cristal_bleu|chemin_cables)$|^heralisz_utils:(tuyau|echaf_croix|sable_desert|vanne)$|"
                          r"^heralizcasino:(beton_.*|enduit_.*|briques_.*|parpaing|lambris|blindage|sacs_sable)$")
ARCADES = re.compile(r"^heraliz_decors:(arcade|grande_arcade)_")       # corrigé le 29/12 : comptées comme des murs, elles fermaient à tort la médina de Mirage
SANS_CORPS = re.compile(r"^heralisz_utils:(voie_pleine|filet_camouflage|corde|manche_a_air|drapeau_.*|panneau_radiation|tableau_gare|poulie|seau_corde)$|"
                        r"^heralizcasino:(ampoule_fil|neon_plafond|lampe_grillagee|lustre|applique_laiton|affiche)$|"
                        r"^heraliz_decors:(cable_pente|cables_pendants|mousse_pendante|corde_linge|lampe_suspendue|lampe_urgence|lampe_mineur|lanterne_orientale_murale|lustre_oriental|"
                        r"neon_decroche|toile_.*|auvent_.*|voile_parachute_.*|filet_peche|tag_mur|panneau_(direction|stop|danger|virage|limite|ville|gare|affichage|givre)|"
                        r"extincteur_mural|telephone_mural|masques_oxygene|casier_mineur_suspendu|point_lumiere|lierre.*|herbe.*|fleur.*)$")
NATUREL = re.compile(r"^minecraft:(stone|deepslate|dirt|coarse_dirt|grass_block|sand|sandstone|gravel|moss_block|snow_block|clay|andesite|granite|diorite|tuff|calcite|packed_ice|blue_ice|ice|"
                     r"rooted_dirt|podzol|mud|bedrock|red_sand|terracotta|farmland|dirt_path|end_stone|smooth_basalt|basalt|gold_ore|emerald_ore|cobblestone|mossy_cobblestone)$|"
                     r"^heraliz_decors:(couche_(herbe|sable|neige|litiere|gravier|touffe|terre|roche|mousse)|mousse_sol|litiere|sable_tasse|sable_dune|roche_.*|rocher|neige_tassee|pierre_sable)$")
BORDS = re.compile(r"^heraliz_decors:(garde_corps.*|store_venitien)$|^cfm:model_240$")   # cfm 240 : panneau fin sur une face
ROUTE = re.compile(r":couche_(asphalte|asphalte_use|pave|paves_medina|beton|sable_tasse|dallage_sable)$|:(beton_piste|bitume_fissure|marquage_blanc|marquage_jaune)$")


def charger(noms, mesures=None):
    global CAT, PASSE, DECOR, FACE, CASE, VITRE, FEUILLE, NAT, RTE, HAUT, BASES, MOD, PARTIE, MURAL, PLAT, PLAFOND, TOP, BORD
    f = Path(os.environ.get("HZ_REVUE", ICI)) / "cache" / "modeles.json"                 # mesures du moment (modeles.py) ; sinon celles gardées dans le dépôt
    mod = json.loads((mesures or (f if f.exists() else ICI / "modeles.json")).read_text())      # `mesures` : un fichier imposé (les règles de pose lisent toujours celui du dépôt)
    n = len(noms)
    CAT = np.zeros(n, np.uint8)
    DECOR = np.zeros(n, bool)
    FACE = np.full(n, -1, np.int8)
    CASE = np.zeros(n, np.int16)
    VITRE = np.zeros(n, bool)
    FEUILLE = np.zeros(n, bool)
    NAT = np.zeros(n, bool)
    RTE = np.zeros(n, bool)
    MURAL = np.zeros(n, bool)
    PLAT = np.zeros(n, bool)
    PLAFOND = np.zeros(n, bool)
    PARTIE = np.zeros(n, bool)
    BORD = np.zeros(n, np.uint8)                     # garde-corps : bits des côtés fermés (1 nord, 2 est, 4 sud, 8 ouest)
    TOP = np.ones(n, np.float32)                     # hauteur du dessus dans la case (pour se tenir dessus)
    BASES = [x.split("[")[0] for x in noms]
    MOD = mod
    for i, nom in enumerate(noms):
        b = BASES[i]
        pr = dict(e.split("=") for e in nom[len(b) + 1:-1].split(",")) if "[" in nom else {}
        if "facing" in pr:
            FACE[i] = FACES.get(pr["facing"], -1)
        if pr.get("case", "").isdigit():
            CASE[i] = int(pr["case"]) + 10 * int(pr.get("dizaine", 0))
        ns, c = b.split(":")
        NAT[i] = bool(NATUREL.search(b))
        RTE[i] = bool(ROUTE.search(b))
        d = B.DEFS.get(b)
        m = mod.get(b, {})
        if b in ("minecraft:water", "minecraft:bubble_column"):
            CAT[i], TOP[i] = EAU, 0
        elif PORTES.search(b):
            CAT[i], TOP[i] = PORTE, 0
        elif ECHELLES.search(b):
            CAT[i], TOP[i] = ECHELLE, 0
        elif ns == "minecraft":
            if MC_VIDE.search(b) or (d is not None and not d["dur"]):
                CAT[i], TOP[i] = VIDE, 0
            elif MC_OBJET.search(b):
                CAT[i], DECOR[i] = OBJET, True
            elif MC_CLOTURE.search(b):
                CAT[i] = CLOTURE
                VITRE[i] = "glass" in c
            elif c.endswith("_slab"):
                CAT[i], TOP[i] = (BAS, 0.5) if pr.get("type") == "bottom" else (PLEIN, 1)
            elif c.endswith("_stairs"):
                CAT[i] = BAS if pr.get("half") != "top" else PLEIN
            else:
                CAT[i] = PLEIN
                VITRE[i] = "glass" in c
                FEUILLE[i] = c.endswith("_leaves") or c in ("azalea", "flowering_azalea")
        elif b.startswith("heraliz_decors:arbre_"):
            CAT[i], TOP[i] = ARBRE, 0
        elif b.startswith("heraliz_decors:couche_") or b == "heraliz_decors:jonchee":
            nv = int(pr.get("niveau", pr.get("layers", 1)))
            CAT[i], TOP[i] = (PLEIN, 1) if nv >= 8 else (BAS, nv / 8)
            if b == "heraliz_decors:jonchee":
                CAT[i], TOP[i], DECOR[i], PLAT[i] = VIDE, 0, True, True
        elif b == "heralisz_bunker:universal_machine_part":   # case invisible d'une grande porte de bunker (porte à carte) : elle s'ouvre, on la traverse
            CAT[i], TOP[i] = VIDE, 0
        elif b == "cfm:model_241":                   # caillebotis en haut de la case : un plancher (mesuré dans le jar de cfm)
            CAT[i], TOP[i] = PLEIN, 1
        elif b == "cfm:model_239":                   # escalier en caillebotis (deux marches)
            CAT[i], TOP[i] = BAS, 1
        elif BORDS.search(b):                        # garde-corps : une lisse fine au bord de la case, on se tient dans la case
            CAT[i], TOP[i], DECOR[i], MURAL[i] = VIDE, 0, True, True
            BORD[i] = sum(1 << k for k, f in enumerate(("north", "east", "south", "west")) if pr.get(f) == "true")
        elif CLOTURES.search(b):
            CAT[i] = CLOTURE
            VITRE[i] = "fenetre" in c or "hublot" in c
        elif b in ("heraliz_decors:passerelle_tablier", "heraliz_decors:grille_egout", "heraliz_decors:plaque_egout"):   # on marche dessus, dans la case
            CAT[i], TOP[i], DECOR[i] = BAS, 0.1, True
        elif ARCADES.search(b):                      # arcade orientale : deux montants minces au bord de la case (ArcadeFormes du mod), on passe dessous
            CAT[i], TOP[i], DECOR[i], MURAL[i] = VIDE, 0, True, True
        elif SANS_CORPS.search(b):
            CAT[i], TOP[i], DECOR[i], MURAL[i] = VIDE, 0, True, True
        elif (d is not None and d["plein"]) or CONSTRUCTION.search(b):
            if c.endswith("_dalle"):
                CAT[i], TOP[i] = (BAS, 0.5) if pr.get("type") == "bottom" else (PLEIN, 1)
            elif c.endswith("_escalier"):
                CAT[i] = BAS if pr.get("half") != "top" else PLEIN
            elif c.endswith("_mur"):
                CAT[i] = CLOTURE
            else:
                CAT[i] = PLEIN
            VITRE[i] = c in ("verriere", "hublot", "glace_claire")
        elif b in ("heraliz_loot:partie", "heraliz_quetes:recycleur_carte_partie", "heralisz_bunker:universal_machine_part", "heralizcasino:machine_part"):
            CAT[i], DECOR[i], PARTIE[i] = OBJET, True, True
        else:                                        # objet de décor, meuble, conteneur : sa forme vient de son modèle
            DECOR[i] = True
            CAT[i] = OBJET
            if "min" in m:
                lo, hi, t = m["min"], m["max"], m["taille"]
                if hi[1] <= 0.2:
                    CAT[i], TOP[i], PLAT[i] = VIDE, 0, True
                elif lo[1] >= 0.7 and m["cases"] == 1:
                    CAT[i], TOP[i], PLAFOND[i] = VIDE, 0, True
                elif min(t[0], t[2]) <= 0.2 and m["cases"] <= 4:
                    CAT[i], TOP[i], MURAL[i] = VIDE, 0, True
                else:
                    TOP[i] = 1.0 if hi[1] > 0.5 else 0.5
    PASSE = np.isin(CAT, (VIDE, PORTE, ECHELLE, EAU, ARBRE))
    return CAT


def cellule(c, face):
    """Décalage d'une case (x, y, z) écrite pour « facing=south », tournée vers face (0 nord, 1 est, 2 sud, 3 ouest)."""
    x, y, z = c
    return {0: (-x, y, -z), 1: (z, y, -x), 3: (-z, y, x)}.get(int(face), (x, y, z))


def dos(face):
    """(dx, dz) de la case derrière un objet orienté (le dos est à l'opposé de « facing »)."""
    dx, dz = DIR[int(face)]
    return -dx, -dz
