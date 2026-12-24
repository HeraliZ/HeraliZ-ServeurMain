"""Zone irradiée : la centrale nucléaire d'un seul tenant (salle des turbines au sud, bloc de commande au milieu, réacteur éventré au nord)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _industrie import *  # noqa: F401,F403,E402
from _degats import tas  # noqa: E402
from industrie_gaz_unites import charpente  # noqa: E402

BET, BLANC, SOMBRE, CLAIR, VERRE = "d:beton_banche", "d:enduit_blanc", "polished_deepslate", "d:beton_piste", "d:verriere"
# repères : T salle des turbines, D bloc de commande, R réacteur (murs compris)
TX0, TX1, TZ0, TZ1, TH = 4, 75, 70, 91, 17
DX0, DX1, DZ0, DZ1 = 12, 67, 50, 70
RX0, RX1, RZ0, RZ1, RH = 19, 60, 14, 50, 42
CX, CZ = 40, 30                                                       # axe de la cuve
PLAT = 15                                                             # plancher du hall du réacteur


def cyl_x(v, x0, x1, y, z, r, e, bout=None):
    """Cylindre plein couché d'ouest en est."""
    q = int(math.ceil(r))
    s = [(a, b) for a in range(-q, q + 1) for b in range(-q, q + 1) if a * a + b * b <= (r + .35) ** 2]
    for x in range(x0, x1 + 1):
        for a, b in s:
            v.pose(x, y + a, z + b, bout if bout and x in (x0, x1) else e)


def groupe_turbo(v, x0, z, y=7, ouvert=False):
    """Groupe turbo-alternateur sur son massif : haute pression, deux basse pression, alternateur, excitatrice ; plancher de service autour. 28 blocs de long."""
    for x in range(x0 - 1, x0 + 29):
        for c in range(z - 3, z + 4):
            plein = (x - x0) % 7 in (0, 1) or c in (z - 3, z + 3) and (x - x0) % 7 != 4
            for q in range(1, 4):
                v.pose(x, q, c, BET if plein or q == 3 else "air")
    cyl_x(v, x0, x0 + 27, y, z, .5, SOMBRE)
    cyl_x(v, x0 + 1, x0 + 5, y, z, 2, "d:panneau_polaire_gris", SOMBRE)
    for a in (x0 + 7, x0 + 13):
        if ouvert and a == x0 + 13:                                   # capot déposé : rotor et aubes à nu
            for x in range(a, a + 5):
                for b in range(-3, 4):
                    for q in range(y - 3, y):
                        if (q - y) ** 2 + b * b <= 11:
                            v.pose(x, q, z + b, "d:panneau_polaire_gris" if x in (a, a + 4) or (q - y) ** 2 + b * b > 5 else "air")
            for x in range(a + 1, a + 4):
                for q in range(-2, 3):
                    for b in range(-2, 3):
                        if 0 < q * q + b * b <= 5 and x % 2 == 0:
                            v.pose(x, y + q, z + b, "d:panneau_carlingue")
        else:
            cyl_x(v, a, a + 4, y, z, 3, "d:panneau_polaire_gris", SOMBRE)
    cyl_x(v, x0 + 19, x0 + 24, y, z, 2.4, "lapis_block", SOMBRE)
    cyl_x(v, x0 + 26, x0 + 27, y, z, 1, "d:carlingue_grise")
    tuyau(v, [(x0 + 3, y + 3, z), (x0 + 3, y + 5, z), (x0 + 9, y + 5, z), (x0 + 9, y + 4, z)], GROS_GRIS)
    if not ouvert:
        tuyau(v, [(x0 + 9, y + 5, z), (x0 + 15, y + 5, z), (x0 + 15, y + 4, z)], GROS_GRIS)
    # plancher de service à mi-hauteur
    p = {(x, c) for x in range(x0 - 2, x0 + 30) for c in (z - 5, z - 4, z + 4, z + 5)} | {(x, c) for x in (x0 - 3, x0 - 2, x0 + 29, x0 + 30) for c in range(z - 5, z + 6)}
    for x, c in p:
        v.pose(x, 4, c, "d:tole_larmee")
    for x in range(x0 - 3, x0 + 31, 6):
        for c in (z - 5, z + 5):
            for q in (1, 2, 3):
                v.pose(x, q, c, "polished_deepslate_wall")
    mach = {(x, c) for x in range(x0 - 1, x0 + 29) for c in range(z - 3, z + 4)}
    return p, mach


def salle_turbines(v, alea):
    for x in range(TX0, TX1 + 1):
        for z in range(TZ0, TZ1 + 1):
            bord = x in (TX0, TX1) or z in (TZ0, TZ1)
            v.pose(x, 0, z, CLAIR), v.pose(x, -1, z, "stone")
            for y in range(1, TH + 1):
                if not bord:
                    v.pose(x, y, z, "air")
                elif z == TZ0:
                    v.pose(x, y, z, BET)
                else:
                    t = (x - TX0) if z == TZ1 else (z - TZ0)
                    n = t % 6
                    v.pose(x, y, z, BET if y <= 3 else BLANC if n in (0, 1, 5) or y in (4, 13) or y > 14 else VERRE if alea.random() > .10 else "")
            if bord:
                for y in range(-4, 1):
                    v.pose(x, y, z, BET)
    # nervures de façade et corniche
    for x in range(TX0, TX1 + 1, 6):
        v.boite(x, -2, TZ1 + 1, x, TH, TZ1 + 1, BET)
    for z in range(TZ0 + 6, TZ1 + 1, 6):
        for x in (TX0 - 1, TX1 + 1):
            v.boite(x, -2, z, x, TH, z, BET)
    for x in range(TX0 - 1, TX1 + 2):
        for z in range(TZ0, TZ1 + 2):
            if x in (TX0 - 1, TX1 + 1) or z == TZ1 + 1:
                v.pose(x, TH + 1, z, SOMBRE)
    # toit de tôle à faible pente sur fermes ; pan crevé côté réacteur
    trou = lambda x, z: ((x - 52) / 9.5) ** 2 + ((z - 76) / 7.0) ** 2 + .25 * math.sin(x * 1.7) + .2 * math.cos(z * 2.1) < 1  # noqa: E731
    for z in range(TZ0, TZ1 + 1):
        d = min(z - TZ0, TZ1 - z)
        yy, t = TH + 1 + d // 4, d % 4
        for x in range(TX0, TX1 + 1):
            bout = x in (TX0, TX1)
            for q in range(TH + 1, yy):
                v.pose(x, q, z, BLANC if bout else "air")
            if trou(x, z):
                v.pose(x, yy, z, "air" if not bout else BLANC)
                continue
            v.pose(x, yy, z, "d:tole_grise" if t >= 2 else "d:tole_grise_dalle[type=bottom]")
    for x in range(TX0 + 6, TX1, 6):
        for z in range(TZ0 + 1, TZ1):
            if trou(x, z) or trou(x, z + 1) and trou(x, z - 1):
                continue
            v.pose(x, TH, z, TREILLIS)
    # pont roulant
    for x in range(TX0 + 1, TX1):
        v.pose(x, 13, TZ0 + 1, "polished_deepslate_slab[type=top]"), v.pose(x, 13, TZ1 - 1, "polished_deepslate_slab[type=top]")
    for z in range(TZ0 + 1, TZ1):
        for x in (38, 39):
            v.pose(x, 14, z, "yellow_terracotta")
    v.pose(38, 13, 80, SOMBRE), v.pose(38, 12, 80, "chain"), v.pose(38, 11, 80, "chain"), v.pose(38, 10, 80, "d:crochet_grue")
    # deux groupes ; le second est ouvert, sous le toit crevé
    P1, M1 = groupe_turbo(v, 9, 80)
    P2, M2 = groupe_turbo(v, 43, 80, ouvert=True)
    esc = []
    for x0, f, z in ((9, 1, 0), (43, 1, 0)):
        for a, c in ((x0 + 5, 86), (x0 + 22, 74)):
            s = 1 if c == 86 else -1
            for i in range(4):
                for dx in (0, 1):
                    v.pose(a + dx, 4 - i, c + s * i, "d:tole_larmee_escalier[facing=%s]" % ("north" if s > 0 else "south"))
                    for q in range(1, 4 - i):
                        v.pose(a + dx, q, c + s * i, BET)
                esc += [(a, c + s * i), (a + 1, c + s * i)]
    garde(v, P1 | M1, 4, sauf=set(esc)), garde(v, P2 | M2, 4, sauf=set(esc))
    # demi-capot posé au sol, morceaux du toit sur le groupe et autour
    for x in range(34, 39):
        for b in range(-3, 4):
            for q in range(0, 4):
                if 5 < q * q + b * b <= 11 or q * q + b * b <= 11 and x in (34, 38):
                    v.pose(x, 1 + q, 75 + b, "d:panneau_polaire_gris" if x not in (34, 38) else SOMBRE) if v.libre(x, 1 + q, 75 + b) else None
    tas(v, 55, 1, 74, 3.2, 2.4, "d:beton_banche"), tas(v, 48, 1, 72, 2.2, 1.6, "d:enduit_blanc_use")
    for x, y, z, e in ((50, 5, 76, "d:tole_grise"), (51, 5, 76, "d:tole_grise"), (51, 5, 75, "d:tole_grise_dalle[type=bottom]"), (56, 5, 75, "d:tole_grise"), (57, 1, 87, "d:tole_grise_dalle[type=bottom]"),
                       (58, 1, 87, "d:tole_grise"), (60, 5, 85, "d:tole_grise_dalle[type=bottom]")):
        if v.libre(x, y, z):
            v.pose(x, y, z, e)
    for k in range(7):                                                # une ferme tombée en travers
        q = (57 + k // 2, 1 + (6 - k), 73 + k - 1)
        if v.dedans(*q) and v.libre(*q):
            v.pose(*q, TREILLIS)
    # portes : grande porte des convois (ouest), porte des équipes (milieu), sortie est
    v.vide(10, 1, TZ1, 15, 6, TZ1)
    for x in range(10, 16):
        v.pose(x, 7, TZ1, SOMBRE), v.pose(x, 6, TZ1, "d:tole_grise"), v.pose(x, 0, TZ1 + 1, CLAIR)
    for x in (9, 16):
        v.boite(x, 1, TZ1, x, 6, TZ1, "cyan_concrete")
    v.pose(10, 0, TZ1 + 1, CLAIR), v.boite(10, 1, TZ1 + 1, 10, 6, TZ1 + 1, "air"), v.boite(10, 7, TZ1 + 1, 10, TH, TZ1 + 1, BET)
    v.entree(12, TZ1 + 1)
    for a in (39, 40):
        v.vide(a, 1, TZ1, a, 3, TZ1)
    v.porte_double(39, 1, TZ1, "spruce_door", "south") if False else (v.porte(39, 1, TZ1, "spruce_door", "south", "right"), v.porte(40, 1, TZ1, "spruce_door", "south", "left", True))
    v.entree(40, TZ1 + 2, principale=False) if v.dedans(40, 1, TZ1 + 2) else v.entree(41, TZ1 + 1, principale=False)
    v.boite(40, 0, TZ1 + 1, 40, 5, TZ1 + 1, "air") if (40 - TX0) % 6 == 0 else None
    # butin de la salle
    for x, y, z, n, f in ((7, 1, 72, "t4_caisse_genie", "south"), (20, 1, 72, "t5_groupe_electrogene", "south"), (30, 1, 89, "t4_bobine_cable", "north"), (45, 1, 89, "t5_caisse_nrbc", "north"),
                          (62, 1, 72, "t6_fut_biologique", "south"), (70, 1, 89, "t4_futs", "north"), (73, 1, 76, "t5_kit_decontamination", "west"), (18, 1, 80, "t4_caisse_lampes", "south"),
                          (24, 5, 85, "t3_valise_scientifique", "north"), (66, 5, 75, "t5_bloc_batteries", "south"), (73, 1, 84, "t4_cantine", "west"), (6, 1, 86, "t2_servante", "east")):
        v.conteneur(x, y, z, n, f)
    for x, z in ((14, 75), (30, 75), (62, 86), (72, 80)):
        v.pose(x, 16, z, "d:lampe_suspendue[taille=grand]") if v.lire(x, 17, z) > 1 else None
    for x, z in ((26, 88), (27, 88), (64, 73)):
        v.pose(x, 1, z, "d:fut_radioactif[facing=south]")
    v.pose(29, 1, 73, "u:panneau_radiation[facing=south]")


LEG_D = dict(LEGENDE, **{
    "r": "baie_serveurs", "R": "baie_serveurs_eteinte|baie_serveurs_ouverte|baie_serveurs_eteinte", "q": "armoire_electrique", "Q": "armoire_electrique_ouverte", "g": "groupe_electrogene_polaire",
    "1": "l:t6_baie_serveurs", "2": "l:t6_poste_securite", "3": "l:t5_caisse_transmissions", "4": "l:t4_caisse_radio", "5": "l:t5_kit_decontamination", "6": "l:t5_caisse_nrbc", "7": "l:t5_bloc_batteries",
    "8": "l:t4_caisse_medicale", "9": "l:t5_caisse_medicale_onu", "0": "l:t6_caisson_plomb", "A": "armoire_combinaisons", "N": "combinaison_nrbc", "S": "table_tactique", "Z": "l:t4_cantine_officier",
    "X": "l:t4_rations", "V": "l:t4_paquetage", "u": "cuisine_meuble_bas", "F": "refrigerateur_ouvert", "I": "cuisine_evier", "J": "lit_hopital", "W": "bureau_renverse", "w": "l:t5_glaciere_vaccins",
    "y": "l:t5_sac_radio", "m": "l:t6_valise_diplomatique", "$": "l:t6_armoire_cles", "K": "etagere_archives_vide", "x": "cartons_archives|cartons_eventres", "?": "lit_camp_militaire",
})


def plan_commande():
    """Murs communs aux trois niveaux du bloc (56 x 21) : couloir au nord, deux cages d'escalier, deux ailes, le milieu."""
    t = Toile(56, 21).cadre()
    t.mur(5, 4, 50, 4).mur(5, 4, 5, 13).mur(50, 4, 50, 13).mur(1, 10, 5, 10).mur(50, 10, 54, 10)
    t.mur(18, 4, 18, 20 - 1).mur(38, 4, 38, 19).mur(5, 13, 18, 13).mur(38, 13, 50, 13)
    return t


def bloc_commande(v, alea):
    peint = "d:beton_peint_vert/d:beton_banche"
    b = Bat(v, "blinde", DX0, DZ0, mur=BET, dedans=peint, cloison=peint, sol="d:linoleum_gris", carrele="d:carrelage_blanc", bas=BET, porte_int="d:porte_atelier", porte="spruce_door", porte_ser="b:metal_door")
    # ---- rez-de-chaussée : vestiaires, passage sanitaire, hall de contrôle, infirmerie, réfectoire
    t = plan_commande()
    t.met("D", (0, 1), (0, 2), (55, 2)).met("d", (27, 0), (28, 0), (10, 4), (44, 4), (11, 13), (18, 16), (38, 8), (38, 16), (38, 17), (27, 20), (28, 20)).met("_", (26, 4), (27, 4), (28, 4), (29, 4))
    t.met("f", (13, 1)).met("p", (40, 1)).met("n", (20, 1), (21, 1), (34, 1), (35, 1))
    t.colle(6, 5, """
vvvv.vVvvvvv
............
vv.nnnn.vvVv
............
...nnnn.....
v..........v
V..........v
vv.Vv.vvvvvv""")
    t.colle(1, 14, """
U|U|U|U.....NN.AA
.................
.................
.................
&|&|&|&..nnn.....
t|t|t|t.lLl.66.05""")
    t.colle(1, 11, "x..x\nx...")
    t.colle(19, 5, """
...................
.nn...........nn.p.
...................
....%.........%....
RRR................
.c.........44......
RR.................
...................
...................
....%.........%....
...................
...................
...................
.Z...............X.
.f.n.n.......n.n.y.""")
    t.colle(39, 5, """
8J.J..J.J.9
.J.J..J.J..
...........
...........
...........
k.bb..J.J.w
k..c..J.J..
x..........""")
    t.colle(39, 14, """
.TT.TT.TT..uuIuF
.jj.jj.jj.......
................
................
.jj.jj.jj.jj....
.TT.TT.TT.TT..XF""")
    t.colle(51, 11, "VxVX\n....\n....")
    n0 = b.etage(t.texte(), 0, 4, LEG_D, sols=[(1, 14, 17, 19, "d:carrelage_vert", "d:carrelage_blanc"), (39, 5, 49, 12, "d:linoleum_vert", "d:carrelage_blanc/d:enduit_blanc")])
    # ---- premier : tableaux électriques, batteries, salle des câbles, ventilation, archives techniques
    t = plan_commande()
    t.met("s", *[(x, z) for x in (1, 2, 3, 4, 51, 52, 53, 54) for z in (7, 8, 9)])
    t.met("d", (27, 0), (10, 4), (28, 4), (44, 4), (11, 13), (18, 16), (38, 8), (38, 16))
    t.colle(6, 5, """
qqqq.qqQqqqq
............
............
.qqqqqqqqqq.
.qqqqqQqqqq.
............
7..........4
qQqq...qqqq7""")
    t.colle(1, 14, """
g.g.g.g.....7.7.x
.................
.................
.................
.................
q.qq.Qq.gg.3..4..""")
    t.colle(1, 11, "X..x\nx...")
    t.colle(19, 5, """
...................
.!!!!!!!...!!!!!!!.
...................
3..................
.!!!!!!!...!!!!!!!.
...................
.........z.........
.!!!!!!!...!!!!!!!.
...................
..................7
.!!!!!!!...!!!!!!!.
......z............
...................
.!!!!!.y...!!!!!!!.
...................""")
    t.colle(39, 5, """
..Vgg.gg...
...........
...........
...........
...........
.gg.gg.gg..
...........
q..........""")
    t.colle(39, 14, """
EEEE.EEEE.EEEE.m
................
................
................
................
KKEE.YY.KK.xx.EE""")
    t.g[18][44], t.g[18][45] = "Y", "Y"
    t.colle(51, 11, "x..x\n....\n....")
    n1 = b.etage(t.texte(), 5, 4, dict(LEG_D, **{"!": "=d:mur_serveurs + =d:mur_serveurs@1 + =d:mur_serveurs@2"}), sol="d:beton_piste")
    # ---- deuxième : couloir doré, salle de commande, relais, calculateurs, salle de crise, bureau du chef
    t = plan_commande()
    t.met("s", *[(x, z) for x in (1, 2, 3, 4, 51, 52, 53, 54) for z in (7, 8, 9)])
    t.met("d", (27, 0), (28, 0), (10, 4), (44, 4), (11, 13), (18, 16), (38, 16), (47, 13))
    t.colle(6, 5, """
rrRr.RrrRr1r
............
............
.rrRrrRrrrr.
.RrrrRrrRrr.
............
...........u
rRrr.....4.w""".replace("u", "z").replace("w", "3"))
    t.colle(1, 14, """
kKk...........Zpk
..c.c.c.....c....
.SSSSSS....bb....
..c.c.C.....a....
.................
f..y.ww...EE.EE.m""".replace("ww", ".."))
    t.colle(1, 11, "x..x\n....")
    t.colle(39, 5, """
rrRr..Rrr.2
...........
...........
.rrr.rrr...
.RrR.rrR...
...........
...........
3..bb.....w""")
    t.g[11][43] = "c"
    t.colle(39, 14, """
k.K.......EEEE.$
.......c........
..bb..bb.....0..
...c............
................
.bb.c.WW..x.6666""".replace("6666", "66.."))
    t.colle(51, 11, "x..X\n....\n....")
    n2 = b.etage(t.texte(), 10, 5, LEG_D, plafond=BET, sols=[(1, 1, 54, 3, "d:linoleum_gris"), (1, 11, 17, 19, "d:moquette_grise"), (6, 5, 17, 12, "d:sol_technique"), (39, 5, 49, 12, "d:sol_technique")])
    for y in (0, 5):
        cage(v, DX0 + 1, y, DZ0 + 5, 5, "south", 2) if False else None
        cage(v, DX0 + 4, y, DZ0 + 5, 5, "south", 2, "d:beton_banche_escalier", "d:beton_piste")
        cage(v, DX0 + 54, y, DZ0 + 5, 5, "south", 2, "d:beton_banche_escalier", "d:beton_piste")
    for n in (n1, n2):
        b.tremie(n, sauf={(3, 7), (4, 7), (53, 7), (54, 7)})
    # ---- couloir doré : panneaux d'aluminium anodisé, plafond lumineux un sur deux
    for x in range(DX0 + 1, DX1):
        for y in range(11, 16):
            for z in (DZ0, DZ0 + 4):
                if "door" not in v.nom_de(x, y, z) and "porte" not in v.nom_de(x, y, z) and v.lire(x, y, z) > 1:
                    v.pose(x, y, z, DORE if y < 15 else BET)
        for z in range(DZ0 + 1, DZ0 + 4):
            v.pose(x, 15, z, "glowstone" if x % 6 == 3 and z == DZ0 + 2 and alea.random() < .55 else "d:plafond_dalles")
    # ---- salle de commande ronde
    commande(v, alea, CX, DZ0 + 12)
    # lampes, câbles sous les plafonds
    b.lampes([(8, 2), (20, 2), (32, 2), (46, 2), (11, 8), (8, 16), (28, 9), (28, 15), (44, 9), (46, 16)], 4)
    b.lampes([(8, 2), (28, 2), (46, 2), (11, 7), (6, 16), (44, 9), (46, 16)], 9, eteintes=.6)
    for x, z in ((28, 7), (22, 13), (34, 16)):
        v.pose(DX0 + x, 9, DZ0 + z, "d:lampe_urgence")
    b.lampes([(11, 7), (4, 16), (13, 16), (44, 7), (46, 16)], 15, eteintes=.5)
    for x in range(20, 37):
        for z in (7, 13, 17):
            if v.libre(DX0 + x, 9, DZ0 + z):
                v.meuble(DX0 + x, 9, DZ0 + z, "chemin_cables", "east")
    # toit du bloc
    for x in range(DX0, DX1 + 1):
        for z in range(DZ0 + 1, DZ1):
            v.pose(x, 17, z, "gravel" if x not in (DX0, DX1) else BET)
            if x in (DX0, DX1):
                v.pose(x, 18, z, "d:beton_banche_dalle[type=bottom]")
    v.boite(DX0, 16, DZ0, DX0, 17, DZ1, BET), v.boite(DX1, 16, DZ0, DX1, 17, DZ1, BET)
    for x0, z0 in ((20, 60), (54, 58), (60, 63)):
        for a, c, p in ((0, 0, "no"), (1, 0, "ne"), (0, 1, "so"), (1, 1, "se")):
            v.pose(x0 + a, 18, z0 + c, "d:grand_groupe_ventilation[partie=%s]" % p)
    for x in range(DX0, DX1 + 1):
        for z in range(DZ0, DZ1 + 1):
            if x in (DX0, DX1) or z in (DZ0, DZ1):
                v.boite(x, -4, z, x, 0, z, BET)
            elif v.lire(x, -1, z) == 0:
                v.pose(x, -1, z, "stone")
    # fenêtres hautes des pignons, sang et fûts
    for x in (DX0, DX1):
        for y in (3, 8, 13):
            for z in (DZ0 + 15, DZ0 + 16, DZ0 + 17):
                v.pose(x, y, z, "glass_pane" if alea.random() > .3 else "air")
    v.pose(DX0 + 30, 1, DZ0 + 2, "d:sac_mortuaire[facing=east]"), v.pose(DX0 + 32, 1, DZ0 + 2, "d:masque_gaz_au_sol[facing=south]")
    v.pose(DX0 + 8, 11, DZ0 + 2, "d:jonchee[taille=grand]"), v.pose(DX0 + 40, 11, DZ0 + 2, "d:jonchee[taille=moyen]")
    v.meuble(DX0 + 34, 11, DZ0 + 3, "gaine_tombee", "east")
    return b


def commande(v, alea, cx, cz, y=10, r=7, h=5):
    """Salle de commande ronde : on entre par le nord, tableau mural en demi-cercle au sud, pupitres en U devant lui."""
    dans, mur = rond(cx, cz, r), None
    tout = rond(cx, cz, r + 1)
    mur = tout - dans
    for x, z in rect(cx - r - 2, cz - r - 0, cx + r + 2, cz + r):    # angles pleins autour du rond
        if (x, z) not in dans:
            for q in range(y + 1, y + h + 1):
                v.pose(x, q, z, BET)
            v.pose(x, y, z, BET)
    for x, z in dans:
        v.pose(x, y, z, "d:linoleum_vert")
        for q in range(y + 1, y + h):
            v.pose(x, q, z, "air")
        d = math.hypot(x - cx, z - cz)
        v.pose(x, y + h, z, "glowstone" if (x - cx) % 3 == 0 and (z - cz) % 3 == 0 and d < r - 1 and alea.random() < .6 else "d:plafond_dalles")
    for x, z in tout - dans:
        sud = z > cz - 2
        for q, e in ((1, "d:panneau_polaire_gris"), (2, CADRANS), (3, CADRANS), (4, SYNOPTIQUE)):
            v.pose(x, y + q, z, e if sud else ("d:beton_peint_vert" if q == 1 else "d:enduit_gris"))
    # tableau : quelques voyants allumés, un panneau arraché
    vo = sorted(p for p in tout - dans if p[1] > cz + 1 and any((p[0] + a, p[1] + b) in dans for a, b in VEC.values()))
    for i, (x, z) in enumerate(vo):
        if i % 4 == 1:
            v.pose(x, y + 3, z, "redstone_lamp[lit=%s]" % ("true" if i % 8 == 1 else "false"))
        if i % 5 == 3:
            v.pose(x, y + 2, z, SYNOPTIQUE)
    # pupitres en U : trois devant, deux de chaque côté ; l'opérateur est au nord, tourné vers le tableau
    for i, x in enumerate((cx - 3, cx - 1, cx + 1)):
        v.meuble(x + 1, y + 1, cz + 3, "pupitre_commande" if i == 1 else "pupitre_commande_eteint", "north")
    v.meuble(cx - 5, y + 1, cz + 2, "pupitre_commande_eteint", "east"), v.meuble(cx - 5, y + 1, cz, "pupitre_commande", "east") if v.libre(cx - 5, y + 1, cz) else None
    v.meuble(cx + 5, y + 1, cz, "pupitre_commande_eteint", "west"), v.meuble(cx + 5, y + 1, cz - 2, "pupitre_commande", "west")
    for x, z, f in ((cx - 2, cz + 2, "south"), (cx + 1, cz + 2, "south"), (cx - 4, cz + 1, "west"), (cx + 4, cz, "east")):
        v.meuble(x, y + 1, z, "chaise_bureau" if x != cx + 1 else "chaise_bureau_renversee", f)
    v.meuble(cx + 1, y + 1, cz - 2, "bureau_travail", "south") if False else v.meuble(cx, y + 1, cz - 2, "bureau_metal", "north")
    v.conteneur(cx - 5, y + 1, cz - 3, "t6_valise_diplomatique", "east"), v.conteneur(cx + 4, y + 1, cz - 4, "t5_sac_radio", "west"), v.conteneur(cx + 6, y + 1, cz + 2, "t6_terminal_biometrique", "west")
    v.pose(cx - 1, y + 1, cz, "d:papiers_au_sol[facing=south]"), v.pose(cx + 2, y + 1, cz + 1, "d:papiers_au_sol[facing=east]")
    # entrée nord (porte double) et deux portes de service à l'ouest et à l'est
    for x in (cx, cx + 1):
        for q in (1, 2, 3):
            v.pose(x, y + q, cz - r - 1, "air")
    v.porte(cx, y + 1, cz - r - 1, "d:porte_atelier", "north", "left", True), v.porte(cx + 1, y + 1, cz - r - 1, "d:porte_atelier", "north", "right")
    v.pose(cx, y + 3, cz - r - 1, "glass_pane"), v.pose(cx + 1, y + 3, cz - r - 1, "glass_pane")
    for s, f in ((-1, "west"), (1, "east")):
        for k in range(r + 1, r + 4):
            x = cx + s * k
            v.vide(x, y + 1, cz - 1, x, y + 2, cz - 1)
            v.pose(x, y, cz - 1, "d:linoleum_vert")
        v.porte(cx + s * (r + 1), y + 1, cz - 1, "d:porte_atelier", f)


@batiment("radio_centrale", "industrie", (80, 90, 94), niveau=6, zones=("radio",), cave=8, unique=True, note="centrale nucléaire : réacteur éventré, bloc de commande (couloir doré, salle de commande ronde), salle des turbines")
def radio_centrale(v, alea, o):
    salle_turbines(v, alea)
    bloc_commande(v, alea)
    machines(v, TX0, 5, TZ0, TX1, 13, TZ1)
    machines(v, 32, 1, 71, 40, 5, 79)
