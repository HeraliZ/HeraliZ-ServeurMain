"""Station polaire des années 50, abandonnée et ensevelie : ne dépassent que la tourelle d'entrée, deux cheminées, un mât et un creux où le toit a cédé."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _arctique import *  # noqa: F401,F403,E402
from registre import batiment  # noqa: E402

BOIS, SOMBRE = "spruce_planks", "dark_oak_planks"


@batiment("arctique_station_ensevelie", "arctique", (55, 16, 47), niveau=5, zones=("arctique",), cave=12, unique=True, variantes=1,
          note="vieille station en bois sous la neige : tourelle, couloir étayé, dortoir, cuisine, radio, réserve, chenil ; toit crevé par où l'on descend")
@eclaire("c:ampoule_fil", 6)
def arctique_station_ensevelie(v, alea, o):
    v.notes["sol"] = "enterre"
    F = -8                                                               # plancher ; plafond à F + 4
    # ------------------------------------------------------------------ plan (i = x, j = z - 6) : un couloir est-ouest, des pièces des deux côtés
    plan = [
        "",
        "  ##########################################       ",
        "  #........+........+..........+...........#       ",
        "  #........+........+..........+...........#       ",
        "  #........+........+..........+...........#       ",
        "  #........+........+..........+...........#       ",
        "  #........+........+..........+...........#       ",
        "  #+++D++++++++D+++++++D+++++++++++D+++++++#       ",
        "  #.......................................D.....## ",
        "  #........................................_.....#  ",
        "  #++++D+++++++++++D++++===+++++++D++++++++#.....#  ",
        "  #..........+..........+.....+............#######  ",
        "  #..........+..........+.....+............#        ",
        "  #..........+..........+.....+............#        ",
        "  #..........+..........+.....+............#        ",
        "  #..........+..........+.....+............#        ",
        "  ######################+.....+#############        ",
        "                        #######                     "]
    z0 = 6
    etage(v, 0, F, z0, plan, h=3, mur=BOIS, cloison=BOIS, sol=SOMBRE, plafond=BOIS, porte="spruce_door",
          sols=[(3, 2, 10, 6, "stone_bricks")], portes={(41, 8): ("d:porte_chalet_isolee", "e")})
    # enveloppe de neige tassée et de glace autour de tout
    A = v.a
    plein_ = A > 0
    from scipy import ndimage as nd
    S = nd.binary_dilation(plein_, iterations=2) & ~plein_
    Y = np.arange(-v.cave, v.h)[:, None, None]
    n3 = bruit(v, A.shape, 3.0)
    A[S & (Y <= 0)] = np.where(n3 > 0.9, ID("packed_ice"), ID(TASSEE)).astype(np.uint16)[S & (Y <= 0)]
    # poutres et poteaux du couloir, dont deux cassées
    for i in range(5, 42, 6):
        for z in (z0 + 8, z0 + 9):
            v.pose(i, F + 3, z, "stripped_spruce_log[axis=z]")
        if i in (5, 11, 29):
            v.pose(i, F + 1, z0 + 8, "spruce_fence"); v.pose(i, F + 2, z0 + 8, "spruce_fence")
    # ------------------------------------------------------------------ tourelle d'entrée à l'est : cage d'escalier en bois, deux volées autour d'un vide
    tx, tz = 43, z0 + 8                                                  # intérieur x 42..46, z 14..16 (rangs 8 à 10)
    v.piece(41, F, z0 + 7, 47, 5, z0 + 13, mur=BOIS, sol=SOMBRE, plafond=None)
    v.vide(42, F + 1, z0 + 8, 46, 4, z0 + 12)
    v.vide(41, F + 1, z0 + 8, 41, F + 2, z0 + 8); v.porte(41, F + 1, z0 + 8, "d:porte_chalet_isolee", "west", ouverte=True)
    # escalier : 9 marches en deux volées ; palier au milieu
    for n in range(4):
        v.pose(42 + n, F + 1 + n, z0 + 12, st("spruce_stairs", "e")); v.boite(42 + n, F + 1, z0 + 12, 42 + n, F + n, z0 + 12, BOIS) if n else None
        v.pose(42 + n, F + 1 + n, z0 + 11, st("spruce_stairs", "e")); v.boite(42 + n, F + 1, z0 + 11, 42 + n, F + n, z0 + 11, BOIS) if n else None
    v.boite(46, F + 4, z0 + 10, 46, F + 4, z0 + 12, BOIS); v.boite(46, F + 1, z0 + 10, 46, F + 3, z0 + 10, "stripped_spruce_log[axis=y]")
    for n in range(4):
        for z in (z0 + 8, z0 + 9):
            v.pose(45 - n, F + 5 + n, z, st("spruce_stairs", "o"))
    v.boite(46, F + 4, z0 + 8, 46, F + 4, z0 + 9, BOIS)
    v.boite(42, 0, z0 + 10, 45, 0, z0 + 12, BOIS); v.boite(41, 0, z0 + 8, 41, 0, z0 + 12, BOIS)
    v.vide(42, 1, z0 + 8, 46, 4, z0 + 12)
    for x in (43, 44, 45):
        v.pose(x, 1, z0 + 10, "spruce_fence")
    # la partie visible : murs rouges délavés, soubassement sombre, toit à deux pentes, porte au sud
    v.murs(41, 1, z0 + 7, 47, 4, z0 + 13, "d:bardage_rouge"); v.murs(41, 0, z0 + 7, 47, 0, z0 + 13, SOMBRE)
    for x, z in ((41, z0 + 7), (47, z0 + 7), (41, z0 + 13), (47, z0 + 13)):
        v.boite(x, 0, z, x, 4, z, "stripped_spruce_log[axis=y]")
    v.toit_pentes(41, z0 + 7, 47, z0 + 13, 5, "d:bardeau_escalier", axe="z", pignon="d:bardage_rouge", debord=1)
    v.boite(42, 5, z0 + 8, 46, 5, z0 + 12, BOIS) if False else None
    v.vide(43, 1, z0 + 13, 43, 2, z0 + 13); v.porte(43, 1, z0 + 13, "d:porte_chalet_isolee", "south")
    v.entree(43, z0 + 14, "south")
    v.boite(47, 2, z0 + 9, 47, 3, z0 + 10, "glass_pane"); v.pose(41, 2, z0 + 11, "glass_pane"); v.pose(41, 3, z0 + 11, "glass_pane")
    # ------------------------------------------------------------------ toit crevé au-dessus de la grande salle : un cône de neige par où l'on descend
    hx, hz = 27, z0 + 13
    n2 = bruit(v, (v.p, v.l), 3.0)
    for x in range(hx - 9, hx + 10):
        for z in range(hz - 8, hz + 9):
            d = math.hypot((x - hx), (z - hz)) + n2[z, x] * 0.35
            for y in range(F + 4, 3):
                if d < 2.6 + (y - F - 4) * 0.42 and v.dedans(x, y, z):
                    v.pose(x, y, z, "air")
    for x in range(hx - 9, hx + 10):                                     # le cône : deux marches de large vers le nord, on remonte par là
        for z in range(z0 + 11, z0 + 17):
            if v.lire(x, F + 1, z) == 1 and 25 <= x <= 29:
                h = min(7.0, 8.2 - 1.15 * math.hypot((x - 27) * 0.9, (z - (z0 + 16))))
                y = F + 1
                while h > 0.12 and v.lire(x, y, z) == 1:
                    v.pose(x, y, z, NEIGE if h >= 1 else "snow[layers=%d]" % max(1, int(h * 8)))
                    h -= 1; y += 1
    v.pose(24, F + 4, z0 + 11, "stripped_spruce_log[axis=x]"); v.pose(27, F + 3, z0 + 12, "stripped_spruce_log[axis=z]") if v.lire(27, F + 3, z0 + 12) == 1 else None
    # ------------------------------------------------------------------ meubles
    meubler(v, 0, F + 1, z0, """
        3 2 s t2_cuisiniere_bois ; 4 2 s cuisine_evier ; 5 2 s cuisine_meuble_casse ; 6 2 s d:poele_a_bois_arctique ; 9 2 s nourriture4_etagere_conserves ; 5 5 s d:table_rustique ; 6 5 s d:table_rustique ; 5 6 n d:chaise_paillee ; 7 5 e chaise_bois_renversee ; 10 6 n nourriture3_loot_nourriture_1 ; 3 6 n t2_tonneau
        13 3 s d:lit_camp_militaire ; 15 3 s d:lit_camp_militaire ; 18 3 s d:lit_camp_militaire ; 12 6 e t4_cantine ; 18 6 n t4_sac_marin ; 17 2 s t2_malle ; 14 6 n t4_paquetage
        21 2 s bureau_travail ; 21 3 n d:chaise_paillee ; 24 2 s d:radio_militaire ; 25 2 s t4_poste_radio ; 29 2 s t5_caisse_transmissions ; 30 4 o bibliotheque ; 29 5 n bibliotheque_renversee ; 27 6 n papiers_au_sol ; 23 2 s d:carte_murale_tactique 1 ; 30 2 s t5_coffre_vehicule ; 25 5 s d:tableau_compteur_jours 1
        33 2 s t5_etagere_polaire ; 35 2 s etagere_polaire ; 37 2 s etagere_polaire_penchee ; 40 2 s t4_caisse_explosifs ; 41 5 o t5_caisse_fusees ; 33 6 n t4_futs ; 38 6 n d:traineau ; 40 6 n t6_caisse_scellee ; 32 5 e d:skis_croises
        3 12 e niche_chien ; 3 14 e niche_chien ; 7 15 n niche_chien ; 10 15 n t3_sacs_appats ; 11 12 o t3_glaciere_gibier ; 8 12 s d:traineau
        14 11 s t3_etagere_vetements ; 21 11 s t4_portant_brelages ; 15 15 n t4_caisse_rangers ; 23 13 o t5_sac_parachute ; 21 15 s t5_etagere_militaire_tombee ; 19 15 n d:skis_croises ; 14 14 e cartons_eventres ; 20 13 s papiers_au_sol
        32 11 s moteur_diesel ; 36 11 s armoire_electrique_ouverte ; 38 11 s t4_etabli_outils ; 40 12 o t4_caisse_genie ; 40 15 n t5_groupe_electrogene ; 33 15 n t4_jerricans ; 37 15 n touret_cable""".replace("23 2 s d:carte_murale_tactique 1 ; ", "").replace("25 5 s d:tableau_compteur_jours 1", "26 2 s d:carte_murale_tactique 1"))
    v.pose(4, F + 3, z0 + 8, "d:lanterne_fer[facing=south,pose=plafond]"); v.pose(29, F + 3, z0 + 9, "d:lanterne_fer[facing=south,pose=plafond]"); v.pose(44, F + 3, z0 + 9, "d:lanterne_fer[facing=south,pose=plafond]") if v.lire(44, F + 4, z0 + 9) > 1 else None
    for x, z in ((7, z0 + 4), (15, z0 + 4), (25, z0 + 4), (36, z0 + 4), (6, z0 + 14), (17, z0 + 14), (35, z0 + 14)):
        if (x * 7 + z) % 3 != 0:
            v.pose(x, F + 3, z, "d:lanterne_fer[facing=south,pose=plafond]")
    # neige entrée par les planches disjointes
    for x, z in ((3, z0 + 9), (4, z0 + 9), (39, z0 + 13), (39, z0 + 14), (17, z0 + 6), (20, z0 + 9)):
        if v.lire(x, F + 1, z) == 1:
            v.pose(x, F + 1, z, "snow[layers=%d]" % int(alea.integers(2, 5)))
    # ------------------------------------------------------------------ dehors : cheminées, mât et drapeau raide, sommet d'une lucarne, congères
    for x, z in ((6, z0 + 2), (24, z0 + 2)):
        for y in range(F + 4, 4):
            v.pose(x, y, z, "d:gaine_calorifugee")
    v.boite(33, 1, z0 + 6, 33, 9, z0 + 6, "stripped_spruce_log[axis=y]"); v.pose(33, 9, z0 + 7, "stripped_spruce_log[axis=z]"); v.pose(33, 9, z0 + 5, "stripped_spruce_log[axis=z]"); v.pose(33, 10, z0 + 6, "lightning_rod[facing=up]")
    for y in range(-3, 1):
        v.pose(33, y, z0 + 6, "stripped_spruce_log[axis=y]") if v.lire(33, y, z0 + 6) != 1 else None
    n1 = bruit(v, (v.p, v.l), 6.0)

    def hs(x, z):
        d = math.hypot(max(0, abs(x - 44) - 4), max(0, abs(z - (z0 + 10)) - 4))
        h = max(0, 2.6 - d * 0.42 + n1[z, x] * 0.5) if z < z0 + 13 or abs(x - 43) > 3 else 0
        e = 1.1 * max(0, 1 - ((x - 22) / 20.0) ** 2 - ((z - (z0 + 8)) / 12.0) ** 2) + n1[z, x] * 0.25
        h = max(h, e)
        if math.hypot(x - hx, z - hz) < 5.2:
            return 0
        bord = min(x, z, v.l - 1 - x, v.p - 1 - z)
        return h * min(1, bord / 3.0)
    butte(v, hs)
    neige(v, 38, z0 + 4, 50, z0 + 16, 3, 0.7, 4)
    hors_circulation(v, 41, 1, z0 + 7, 47, 9, z0 + 13)
