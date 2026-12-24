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
    """Groupe turbo-alternateur sur son massif : haute pression, deux basse pression, alternateur, excitatrice ; plancher de service autour, passerelle par-dessus. 28 blocs de long.
    Corps en tôle rivetée claire, brides grises, joint boulonné à mi-hauteur : on lit la machine de loin."""
    RIV, BRIDE, JOINT, PEINT = "d:panneau_polaire_blanc", "d:carlingue_grise", SOMBRE, "d:beton_peint_bleu"
    for x in range(x0 - 1, x0 + 29):
        for c in range(z - 3, z + 4):
            plein = (x - x0) % 7 in (0, 1) or c in (z - 3, z + 3) and (x - x0) % 7 != 4
            for q in range(1, 4):
                v.pose(x, q, c, BET if plein or q == 3 else "air")

    def corps(a, b, r, e, brides):
        cyl_x(v, a, b, y, z, r, e)
        q = int(math.ceil(r))
        for x in range(a, b + 1):
            for p in range(-q, q + 1):
                for c in range(-q, q + 1):
                    d = p * p + c * c
                    if d > (r + .35) ** 2:
                        continue
                    if x in brides:
                        v.pose(x, y + p, z + c, BRIDE)
                    elif p == 0 and (c + 1) ** 2 > (r + .35) ** 2 or p == 0 and (c - 1) ** 2 > (r + .35) ** 2:
                        v.pose(x, y, z + c, JOINT)
    cyl_x(v, x0, x0 + 27, y, z, .5, SOMBRE)
    corps(x0 + 1, x0 + 5, 2, RIV, (x0 + 1, x0 + 5))
    for a in (x0 + 7, x0 + 13):
        if ouvert and a == x0 + 13:                                   # capot déposé : rotor et aubes à nu
            for x in range(a, a + 5):
                for b in range(-3, 4):
                    for q in range(y - 3, y):
                        if (q - y) ** 2 + b * b <= 11:
                            v.pose(x, q, z + b, RIV if x in (a, a + 4) or (q - y) ** 2 + b * b > 5 else "air")
            for x in range(a + 1, a + 4):
                for q in range(-2, 3):
                    for b in range(-2, 3):
                        if 0 < q * q + b * b <= 5 and x % 2 == 0:
                            v.pose(x, y + q, z + b, "d:panneau_carlingue")
        else:
            corps(a, a + 4, 3, RIV, (a, a + 4))
    corps(x0 + 19, x0 + 24, 2.4, PEINT, (x0 + 19, x0 + 24))
    corps(x0 + 26, x0 + 27, 1, BRIDE, ())
    tuyau(v, [(x0 + 3, y + 3, z), (x0 + 3, y + 5, z), (x0 + 9, y + 5, z), (x0 + 9, y + 4, z)], GROS_GRIS)
    if not ouvert:
        tuyau(v, [(x0 + 9, y + 5, z), (x0 + 15, y + 5, z), (x0 + 15, y + 4, z)], GROS_GRIS)
    # arrivées de vapeur : deux gros tuyaux jaunes montent du sol jusqu'à la haute pression, vannes, conduites d'huile au ras du massif
    for c, s in ((z + 3, 1), (z - 3, -1)):
        tuyau(v, [(x0 + 3, 4, c), (x0 + 3, y, c)], GROS_JAUNE)
        v.pose(x0 + 2, 5, c, "u:vanne[facing=%s]" % ("south" if s > 0 else "north")) if v.libre(x0 + 2, 5, c) else None
        tuyau(v, [(x0 + 19, 4, c), (x0 + 24, 4, c)], "d:conduit")
    # plancher de service à mi-hauteur
    p = {(x, c) for x in range(x0 - 2, x0 + 30) for c in (z - 5, z - 4, z + 4, z + 5)} | {(x, c) for x in (x0 - 3, x0 - 2, x0 + 29, x0 + 30) for c in range(z - 5, z + 6)}
    for x, c in p:
        v.pose(x, 4, c, "d:tole_larmee")
    for x in range(x0 - 3, x0 + 31, 6):
        for c in (z - 5, z + 5):
            for q in (1, 2, 3):
                v.pose(x, q, c, "polished_deepslate_wall")
    # passerelle qui enjambe la machine entre la turbine et l'alternateur
    pont = {(x0 + 18, c) for c in range(z - 4, z + 5)}
    for x, c in pont:
        v.pose(x, 11, c, "d:tole_larmee")
        if v.lire(x, 10, c) < 2 and c in (z - 4, z + 4):
            for q in range(5, 11):
                v.pose(x, q, c, TREILLIS)
    vol = set()
    for c in (z - 4, z + 4):
        for i in range(7):
            v.pose(x0 + 25 - i, 5 + i, c, "d:tole_larmee_escalier[facing=west]")
            vol.add((x0 + 25 - i, c))
            d = c - (1 if c < z else -1) * -1
            v.pose(x0 + 25 - i, 6 + i, c + (1 if c > z else -1), "d:garde_corps[%s=true]" % ("north" if c > z else "south")) if v.libre(x0 + 25 - i, 6 + i, c + (1 if c > z else -1)) else None
    garde(v, pont, 11, sauf={(x0 + 19, z - 4), (x0 + 19, z + 4)})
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
            treillis(v, x, TH, z, "south", "plate", 1, "acier")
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
                    v.pose(x, 1 + q, 75 + b, "d:panneau_polaire_blanc" if x not in (34, 38) else "d:carlingue_grise") if v.libre(x, 1 + q, 75 + b) else None
    tas(v, 55, 1, 74, 3.2, 2.4, "d:beton_banche"), tas(v, 48, 1, 72, 2.2, 1.6, "d:enduit_blanc_use")
    for x, y, z, e in ((50, 5, 76, "d:tole_grise"), (51, 5, 76, "d:tole_grise"), (51, 5, 75, "d:tole_grise_dalle[type=bottom]"), (56, 5, 75, "d:tole_grise"), (57, 1, 87, "d:tole_grise_dalle[type=bottom]"),
                       (58, 1, 87, "d:tole_grise"), (60, 5, 85, "d:tole_grise_dalle[type=bottom]")):
        if v.libre(x, y, z):
            v.pose(x, y, z, e)
    treillis(v, 57, 1, 79, "north", "1x1", 7, "acier"), treillis(v, 59, 1, 88, "north", "1x2", 8, "acier")          # deux fermes tombées en travers
    # portes : grande porte des convois (ouest), porte des équipes (milieu), sortie est
    v.vide(10, 1, TZ1, 15, 6, TZ1)
    for x in range(10, 16):
        v.pose(x, 7, TZ1, SOMBRE), v.pose(x, 6, TZ1, "d:tole_grise"), v.pose(x, 0, TZ1 + 1, CLAIR)
    for x in (9, 16):
        v.boite(x, 1, TZ1, x, 6, TZ1, "cyan_concrete")
    v.pose(10, 0, TZ1 + 1, CLAIR), v.boite(10, 1, TZ1 + 1, 10, 6, TZ1 + 1, "air"), v.boite(10, 7, TZ1 + 1, 10, TH, TZ1 + 1, BET)
    v.entree(12, TZ1 + 1)
    for x, c in ((36, "right"), (37, "left")):                        # porte des équipes, sous son auvent
        v.vide(x, 1, TZ1, x, 3, TZ1)
        v.porte(x, 1, TZ1, "spruce_door", "south", c, x == 37)
    for x in range(35, 40):
        v.pose(x, 4, TZ1 + 1, "polished_deepslate_slab[type=top]"), v.pose(x, 4, TZ1 + 2, "polished_deepslate_slab[type=top]")
        v.pose(x, 0, TZ1 + 1, CLAIR), v.pose(x, 0, TZ1 + 2, CLAIR)
    v.entree(37, TZ1 + 2, principale=False)
    # butin de la salle
    for x, y, z, n, f in ((7, 1, 72, "t4_caisse_genie", "south"), (20, 1, 72, "t5_groupe_electrogene", "south"), (30, 1, 89, "t4_bobine_cable", "north"), (45, 1, 89, "t5_caisse_nrbc", "north"),
                          (62, 1, 72, "t6_fut_biologique", "south"), (70, 1, 89, "t4_futs", "north"), (73, 1, 76, "t5_kit_decontamination", "west"), (18, 1, 80, "t4_caisse_lampes", "south"),
                          (24, 5, 85, "t3_valise_scientifique", "north"), (66, 5, 75, "t5_bloc_batteries", "south"), (73, 1, 84, "t4_cantine", "west"), (6, 1, 86, "t2_servante", "east")):
        v.conteneur(x, y, z, n, f)
    for x, z in ((14, 75), (30, 75), (62, 86), (72, 80)):
        v.pose(x, 16, z, "d:lampe_suspendue[taille=grand]") if v.lire(x, 17, z) > 1 else None
    for x, z in ((17, 77), (27, 83), (51, 83), (62, 77), (71, 83)):
        if v.lire(x, TH, z) > 1 or v.lire(x, TH + 1, z) > 1 or v.lire(x, TH + 2, z) > 1:
            y = next(q for q in range(12, TH + 6) if v.lire(x, q, z) > 1)
            v.boite(x, 13, z, x, y - 1, z, "chain") if y > 13 else None
            v.pose(x, 12, z, "d:lampe_suspendue[taille=grand]")
    for x, n in ((16, "pupitre_commande_eteint"), (46, "pupitre_commande"), (30, "armoire_electrique"), (31, "armoire_electrique_ouverte")):
        v.meuble(x, 5, 75, n, "south")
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
....U|U|U..NN.AA.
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
k.k...........Zpk
..c.c.c.....c....
.SSSSSS....bb....
..c.c.C.....a....
.................
f..y.ww...EE.EE.m""".replace("ww", ".."))
    t.colle(1, 11, "x..x\n....")
    t.colle(39, 5, """
rrRr..Rr.22
...........
...........
.rrr.rrr...
.RrR.rrR...
...........
...........
3..bb.....w""")
    t.g[11][43] = "c"
    t.colle(39, 14, """
k.k.......EEEE.$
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


def couloir_dore(v, alea):
    """Panneaux d'aluminium anodisé sur les deux murs, plafond lumineux par endroits (posé en dernier : un des murs est celui du réacteur)."""
    for x in range(DX0 + 1, DX1):
        for y in range(11, 16):
            for z in (DZ0, DZ0 + 4):
                if "door" not in v.nom_de(x, y, z) and "porte" not in v.nom_de(x, y, z) and v.lire(x, y, z) > 1:
                    v.pose(x, y, z, DORE if y < 15 else BET)
        for z in range(DZ0 + 1, DZ0 + 4):
            v.pose(x, 15, z, "glowstone" if x % 6 == 3 and z == DZ0 + 2 and alea.random() < .55 else "d:plafond_dalles")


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


def relief(v, haut, y0=0):
    """Rabote un tas : jamais plus d'un bloc de marche entre deux cases voisines (on y grimpe à pied). haut : {(x, z): hauteur}."""
    h = dict(haut)
    for _ in range(40):
        ch = False
        for (x, z), k in list(h.items()):
            m = min(h.get((x + dx, z + dz), k) for dx, dz in VEC.values())
            if k > m + 1:
                h[x, z] = m + 1
                ch = True
        if not ch:
            break
    return h


def eboulis(v, haut, y0, coeur=None, alea=None):
    """Tas de béton cassé : gris de la même famille, posé par nappes ; quelques morceaux clairs, un peu de graphite noir. haut : hauteur au-dessus de y0."""
    r, g = v.alea, {}
    f1, f2 = r.random() * 6, r.random() * 6
    for x, z in sorted(haut):
        k = haut[x, z]
        if k <= 0:
            continue
        nappe = math.sin(x * .31 + f1) + math.cos(z * .37 + f2) + .7 * math.sin((x + z) * .19)
        q = r.random()
        e = "gravel" if nappe > 1.0 else "light_gray_wool" if nappe < -1.0 else "gray_wool" if nappe > .35 else BET
        if q < .06:
            e = "d:enduit_blanc_use"
        elif q < .10:
            e = "basalt"
        elif q < .16:
            e = "cobblestone"
        for y in range(y0, y0 + k):
            if v.dedans(x, y, z) and (v.lire(x, y, z) < 2 or "gravats" in v.nom_de(x, y, z)):
                v.pose(x, y, z, BET if y < y0 + k - 1 else e)
        g[x, z] = y0 + k
    for (x, z), y in g.items():
        if v.dedans(x, y, z) and v.libre(x, y, z):
            q = r.random()
            if q < .05:
                v.pose(x, y, z, "d:gravats[taille=%s]" % ("grand" if q < .015 else "moyen" if q < .03 else "petit"))
            elif q < .20 and all(g.get((x + a, z + b), 0) >= y - 1 for a, b in VEC.values()) and any(g.get((x + a, z + b), 0) == y + 1 for a, b in VEC.values()):
                v.pose(x, y, z, "d:beton_banche_dalle[type=bottom]")
    return g


def ferraille(v, x, y, z, dx, dz, l, e=None):
    """Poutrelle qui dépasse d'un tas, en pente douce, d'un seul tenant."""
    while v.dedans(x, y, z) and not v.libre(x, y, z):
        y += 1
    f = next((k for k, d in VEC.items() if d == (dx, dz)), None)
    if f:
        treillis(v, x, y - 1, z, f, "1x2", l + 2, "acier")
        return
    y -= 1
    for k in range(l):
        for q in ((x + dx * k, y + k // 2, z + dz * k), (x + dx * k, y + (k + 1) // 2, z + dz * k)):
            if v.dedans(*q) and (v.libre(*q) or k == 0):
                v.pose(*q, e or TREILLIS)


def reacteur(v, alea):
    """Bloc du réacteur : hall éventré au-dessus de y 15, dessous la cuve, la salle des pompes (est) et celle des séparateurs (ouest)."""
    br = [alea.random() for _ in range(400)]
    X0, X1, Z0, Z1 = RX0, RX1, RZ0, RZ1

    def reste(x, z):
        """Hauteur du mur resté debout (bord déchiqueté) ; None : pas un mur."""
        n = 2.4 * math.sin(x * .55 + 1) + 2.0 * math.sin(z * .47) + 3.0 * (br[(x * 7 + z * 13) % 400] - .5)
        if z == Z0:                                                   # au nord : soufflé
            d = abs(x - CX - 1)
            return int(max(PLAT - 7 + d * .15, min(33, PLAT - 9 + max(0, d - 6) * 2.3) + n)) if d < 19 else int(33 + n)
        if x in (X0, X1):
            t = (z - Z0) / (Z1 - Z0)
            haut = 27 + 14 * t if x == X1 else 23 + 19 * t
            return int(min(RH, haut + n))
        return RH if not 26 < x < 37 else int(RH - 3 - abs(n))
    # ---- murs extérieurs, dalle, fondations
    for x in range(X0, X1 + 1):
        for z in range(Z0, Z1 + 1):
            bord = x in (X0, X1) or z in (Z0, Z1)
            for y in range(-5 if bord else -1, 1):
                v.pose(x, y, z, BET if bord else CLAIR if y == 0 else "stone")
            if bord:
                h = reste(x, z)
                for y in range(1, h + 1):
                    e = BET if y <= PLAT or y in (28,) else BLANC
                    if y >= h - 1 and h < RH - 1 and y > PLAT:
                        e = "gray_wool" if y == h else "d:enduit_blanc_use"
                    v.pose(x, y, z, e)
            else:
                for y in range(1, PLAT):
                    v.pose(x, y, z, "air")
                for y in range(PLAT + 1, RH + 1):
                    v.pose(x, y, z, "")                               # à ciel ouvert
    # nervures dehors
    for k, (x, z, dx, dz) in enumerate([(X0, z, -1, 0) for z in range(Z0 + 2, Z1, 6)] + [(X1, z, 1, 0) for z in range(Z0 + 2, Z1, 6)] + [(x, Z0, 0, -1) for x in range(X0 + 2, X1, 6)]):
        h = reste(x, z)
        v.boite(x + dx, -3, z + dz, x + dx, min(h, h - 1), z + dz, BET)
    # ---- dalle du hall (y 15) trouée au-dessus de la cuve et au nord
    puits = rond(CX, CZ, 7)
    for x in range(X0 + 1, X1):
        for z in range(Z0 + 1, Z1):
            if (x, z) in puits:
                continue
            bords = math.hypot((x - CX - 1) / 1.25, z - Z0 + 2) + 2.2 * math.sin(x * .8) + 1.5 * math.cos(z * 1.1)
            if bords < 9.5:                                           # brèche nord : la dalle est partie
                continue
            v.pose(x, PLAT, z, CLAIR), v.pose(x, PLAT - 1, z, BET)
    # têtes des canaux autour du puits
    for x, z in rond(CX, CZ, 9) - rond(CX, CZ, 7):
        if v.lire(x, PLAT, z) > 1:
            v.pose(x, PLAT, z, "polished_deepslate")
    # ---- refends du sous-sol : salles des séparateurs (ouest), des pompes (est), cuve au milieu, escalier au sud
    for y in range(1, PLAT - 1):
        for z in range(Z0 + 1, Z1):
            v.pose(30, y, z, BET), v.pose(50, y, z, BET)
        for x in range(31, 50):
            v.pose(x, y, 40, BET)
    ext, inn = rond(CX, CZ, 8.6), rond(CX, CZ, 7)
    for x, z in ext:
        for y in range(1, PLAT + (1 if (x, z) not in inn else 0)):
            v.pose(x, y, z, (BET if (x, z) in couronne(ext) else "d:carlingue_grise") if (x, z) not in inn else "air")
    for x, z in couronne(ext):
        v.pose(x, PLAT, z, "cyan_concrete") if v.lire(x, PLAT, z) > 1 else None
    # fond de la cuve : graphite, coulée figée, encore tiède
    fond_h = {(x, z): max(0, int(5.2 - .55 * math.hypot(x - CX + 1, z - CZ - 2) + 1.6 * math.sin(x * 1.1) * math.cos(z * .9))) for x, z in inn}
    fond_h, chaud = relief(v, fond_h), bruit(v, v.p, v.l, 3)
    for (x, z), k in fond_h.items():
        for y in range(1, k + 1):
            v.pose(x, y, z, "gilded_blackstone" if chaud[z, x] > .45 else "basalt")
        d = math.hypot(x - CX + 1, z - CZ - 2)
        v.pose(x, k, z, "magma_block" if d < 1.6 else "gilded_blackstone" if d < 3.6 else "basalt") if k > 0 else v.pose(x, 0, z, "basalt")
    # brèche au pied de la cuve, vers le couloir du bas (sud-ouest), coulée qui sort
    for x in range(30, 41):
        for z in range(33, 40):
            if (x, z) in ext and (x, z) not in inn and 33 <= x <= 36 and z >= 35:
                v.vide(x, 1, z, x, 3, z)
                v.pose(x, 0, z, "gilded_blackstone" if chaud[z, x] > -.2 else "basalt")
    v.pose(34, 1, 38, "d:gravats[taille=grand]")
    # ---- couvercle de la cuve, basculé, ses tubes tordus
    a = math.radians(64)
    n = (0.18, math.cos(a), -math.sin(a))
    L_ = math.sqrt(sum(c * c for c in n))
    n = tuple(c / L_ for c in n)
    o_ = (CX, PLAT + 4.4, CZ + 1)
    for x in range(CX - 9, CX + 10):
        for y in range(PLAT - 6, PLAT + 14):
            for z in range(CZ - 9, CZ + 11):
                p = (x - o_[0], y - o_[1], z - o_[2])
                t = sum(i * j for i, j in zip(p, n))
                r2 = sum(i * i for i in p) - t * t
                if r2 <= 7.3 ** 2 and -1.0 <= t <= 1.0 and v.dedans(x, y, z):
                    v.pose(x, y, z, "polished_deepslate" if r2 > 6.2 ** 2 else "d:carlingue_grise" if 3.3 ** 2 < r2 < 4.2 ** 2 else "d:panneau_carlingue_use")
    for i, (dx, dy) in enumerate(((-4, 2), (-2, 4), (0, 1), (2, 3), (4, 0), (-1, -2), (3, -3), (-3, -1))):
        z = None
        for q in range(CZ - 9, CZ + 12):
            if v.dedans(CX + dx, PLAT + 5 + dy, q) and any(k in v.nom_de(CX + dx, PLAT + 5 + dy, q) for k in ("carlingue",)):
                z = q
                break
        if z:
            for k in range(1, 3 + i % 3):
                if v.libre(CX + dx, PLAT + 5 + dy, z - k):
                    v.pose(CX + dx, PLAT + 5 + dy, z - k, "d:conduit")
    # ---- éboulis au nord : du sol dehors jusqu'au hall
    H = {}
    for x in range(X0 - 3, X1 + 4):
        for z in range(1, 24):
            d = math.hypot((x - CX - 1) / 1.45, (z - Z0 - 2) if z > Z0 + 2 else (z - Z0 - 2) * 1.0)
            k = 15.6 - d * 1.08 + 1.3 * math.sin(x * .7 + z * .3) + 1.0 * math.cos(z * .9 - x * .45)
            if z > Z0 and (x <= X0 or x >= X1):
                k = 0
            H[x, z] = max(0, int(min(PLAT, k)))
    for z in range(1, 24):
        H[X0 - 4, z] = H[X1 + 4, z] = 0
    for x in range(X0 - 4, X1 + 5):
        H[x, 0] = 0
    H = relief(v, H)
    for x in range(X0 + 1, X1):                                       # sous la dalle restée : pas d'éboulis dans la salle du bas au-delà du trou
        for z in range(Z0 + 1, 24):
            if v.lire(x, PLAT, z) > 1:
                H[x, z] = min(H.get((x, z), 0), PLAT - 2)
            if (x, z) in ext:
                H[x, z] = 0
    eboulis(v, H, 1)
    # ferrailles qui sortent des gravats
    for x, z, dx, dz, l in ((31, 9, -1, 0, 7), (47, 11, 1, 0, 6), (38, 8, 0, -1, 6), (25, 8, 0, -1, 5), (52, 7, 1, 0, 5), (43, 16, 1, 0, 6)):
        ferraille(v, x, 2, z, dx, dz, l)
    # ---- reste du toit au sud, fermes, pont roulant tombé
    for z in range(38, Z1 + 1):
        for x in range(X0, X1 + 1):
            if z > 41 + 3.2 * math.sin(x * .43) + 2 * br[x % 400] + (6 if 26 < x < 37 else 0):
                v.pose(x, RH + 1, z, "d:tole_grise" if z < Z1 else SOMBRE)
                if (x - X0) % 7 == 3 and z < Z1:
                    treillis(v, x, RH, z, "south", "plate", 1, "acier")
                if x in (X0, X1) and v.lire(x, RH, z) < 2:
                    v.pose(x, RH, z, "d:enduit_blanc_use")
    for x in range(X0, X1 + 1):
        v.pose(x, RH + 2, Z1, "polished_deepslate_slab[type=bottom]")
    # chemins du pont roulant sur les murs restés debout
    for z in range(Z0 + 1, Z1):
        for x, m in ((X0 + 1, X0), (X1 - 1, X1)):
            if v.lire(m, 34, z) > 1 and v.lire(m, 33, z) > 1:
                v.pose(x, 33, z, SOMBRE)
    # la poutre : posée sur le chemin ouest au sud, l'autre bout planté dans le hall : on la monte à pied, entre ses deux treillis (1 pour 2)
    x_b, N = X0 + 1 + 2 * (33 - PLAT), 2 * (33 - PLAT)
    for z in (42, 45):
        for k in (0, 1):                                              # membrure haute et basse
            treillis(v, x_b - 1 - 2 * k * 0, PLAT + 1 + k, z, "west", "1x2", N, "jaune", True)
        for i in range(0, N, 6):
            for q in range(3):
                x, y = x_b - 1 - i, PLAT + 1 + i // 2 + q
                v.pose(x, y, z, "yellow_terracotta") if q < 2 and i % 12 == 0 and v.dedans(x, y, z) else None
    for i in range(N):
        x, y, demi = x_b - 1 - i, PLAT + 1 + i // 2, i % 2
        for z in (43, 44):
            v.pose(x, y, z, "d:tole_larmee_dalle[type=%s]" % ("top" if demi else "bottom"))
            for q in range(1, 4):
                if v.lire(x, y + q, z) > 1:
                    v.pose(x, y + q, z, "air")
    for z in range(38, 48):
        if v.lire(X0 + 1, 33, z) > 1:
            v.pose(X0 + 2, 33, z, "d:tole_larmee")
    v.conteneur(X0 + 2, 34, 46, "t5_caisse_armes_onu", "south") if v.lire(X0 + 2, 33, 46) > 1 else None
    # ---- machine de chargement couchée sur le plancher
    for z in range(20, 38):
        for dx in range(-2, 3):
            for dy in range(-2, 3):
                if dx * dx + dy * dy <= 5 and v.lire(25, PLAT, z) > 1:
                    e = SOMBRE if z in (20, 26, 32, 37) else "d:panneau_polaire_gris"
                    if v.libre(25 + dx, PLAT + 3 + dy, z):
                        v.pose(25 + dx, PLAT + 3 + dy, z, e)
    # ---- passerelles le long des murs, à y 22 : ouest et sud, échelles
    P = {(x, z) for x in (X0 + 1, X0 + 2) for z in range(26, Z1)} | {(x, z) for z in (Z1 - 1, Z1 - 2) for x in range(X0 + 1, X1)}
    P = {q for q in P if not (30 <= q[0] <= 33 and q[1] > 40)}
    for x, z in P:
        v.pose(x, 22, z, "d:tole_larmee")
        for y in (23, 24):
            if v.lire(x, y, z) > 1:
                v.pose(x, y, z, "")
    garde(v, P, 22)
    for x, z, f, dx, dz in ((X0 + 3, 40, "east", 0, 0), (44, Z1 - 3, "north", 0, 0), (28, Z1 - 3, "north", 0, 0)):
        for y in range(PLAT + 1, 23):
            v.pose(x, y, z, "d:echelle_jaune[facing=%s]" % f)
            if v.libre(x + dx - (1 if f == "east" else 0), y, z + (1 if f == "north" else 0)) and y < 22:
                pass
        if "garde_corps" in v.nom_de(x, 23, z):
            v.pose(x, 23, z, "")
        for y in range(PLAT + 1, 22):
            q = (x - 1, y, z) if f == "east" else (x, y, z + 1)
            v.pose(*q, TREILLIS)
    # ---- gravats et graphite dans le hall
    for cx, cz, r, h in ((52, 24, 4.5, 3), (34, 22, 3, 2), (55, 36, 3, 2), (30, 44, 3.2, 2.4), (47, 20, 3, 2)):
        G = {(x, z): max(0, int(h + 1 - math.hypot(x - cx, z - cz) * (h + 1) / (r + .6) + .6 * math.sin(x * 2 + z))) for x, z in rond(cx, cz, r) if v.lire(x, PLAT, z) > 1}
        eboulis(v, relief(v, G), PLAT + 1)
    for x, z in ((36, 41), (45, 40), (29, 33), (50, 33), (54, 45), (33, 36), (48, 44)):
        if v.libre(x, PLAT + 1, z) and v.lire(x, PLAT, z) > 1:
            v.pose(x, PLAT + 1, z, "polished_basalt[axis=%s]" % "xyz"[(x + z) % 3])
    # ---- salle des pompes (est)
    for k, z in enumerate((20, 29, 38)):
        for y, r, e in ((1, 2, BET), (2, 2, "d:panneau_carlingue"), (3, 2, "d:panneau_carlingue"), (4, 2, "d:panneau_carlingue"), (5, 2, SOMBRE), (6, 1, "d:carlingue_grise"), (7, 1, "d:carlingue_grise"), (8, 2, SOMBRE),
                        (9, 2, "lapis_block"), (10, 2, "lapis_block"), (11, 2, "lapis_block"), (12, 1, SOMBRE)):
            for x, c in rond(55, z, r):
                if v.libre(x, y, c):
                    v.pose(x, y, c, e)
        tuyau(v, [(52, 3, z), (51, 3, z), (51, 5, z)], GROS_GRIS)
        tuyau(v, [(51, 5, z + 1), (51, 10, z + 1)], GROS_GRIS) if False else None
    P = {(x, z) for x in (51, 52) for z in range(Z0 + 9, 49)} | {(x, 48) for x in range(51, 60)}
    for x, z in P:
        if v.libre(x, 7, z):
            v.pose(x, 7, z, "d:tole_larmee")
    P = {q for q in P if "tole_larmee" in v.nom_de(q[0], 7, q[1])}
    garde(v, P, 7)
    for i in range(7):                                                # escalier du bas vers la passerelle
        x = 53 + i if False else 59 - i
        v.pose(x, 1 + i, 47, "d:tole_larmee_escalier[facing=west]")
        for q in range(1, 1 + i):
            v.pose(x, q, 47, TREILLIS)
        v.pose(x, 7, 48, "d:tole_larmee")
        if "garde_corps" in v.nom_de(x, 8, 47):
            v.pose(x, 8, 47, "air")
    v.pose(53, 7, 47, "d:tole_larmee_escalier[facing=west]")
    # ---- salle des séparateurs (ouest) : deux ballons, forêt de tuyaux
    for x in (22, 27):
        for z in range(24, 47):
            for dx in range(-2, 3):
                for dy in range(-2, 3):
                    if dx * dx + dy * dy <= 5:
                        v.pose(x + dx, 10 + dy, z, SOMBRE if z in (24, 30, 38, 46) else "d:panneau_carlingue")
        for z in (26, 34, 43):
            v.boite(x, 1, z, x, 7, z, BET)
        for z in range(28, 46, 4):
            for y in range(1, 8):
                v.pose(x + 1, y, z, "d:gaine_calorifugee" if z % 8 else GROS_GRIS) if v.libre(x + 1, y, z) else None
    for z in range(24, 47):
        for x in (24, 25):
            pass
    # ---- escalier du bloc (milieu sud) : 0, 5, 10, 15
    for y in (5, 10):
        for x in range(31, 50):
            for z in range(41, Z1):
                v.pose(x, y, z, CLAIR)
    for y in (5, 10):
        for x in range(45, 49):
            for z in range(41, 44):
                v.pose(x, y, z, "air")
    for x in range(45, 49):
        for z in range(41, 44):
            v.pose(x, PLAT, z, ""), v.pose(x, PLAT - 1, z, "air")
    for y in (0, 5, 10):
        cage(v, 45, y, 45, 5, "north", 2, "d:beton_banche_escalier", CLAIR)
    for y in (5, 10, 15):
        for x in (47, 48):
            if v.libre(x, y + 1, 43):
                v.pose(x, y + 1, 43, "d:garde_corps[south=true]")
        for z in (41, 42, 43):
            if y < 15:
                v.pose(44, y + 1, z, "d:garde_corps[east=true]") if v.libre(44, y + 1, z) else None
            else:
                for x, f in ((44, "east"), (49, "west")):
                    if v.lire(x, y, z) > 1 and v.libre(x, y + 1, z):
                        v.pose(x, y + 1, z, avec("d:garde_corps", **{h: h == f for h in HOR}))
        if y == 15:
            for x in range(45, 49):
                if v.lire(x, y, 40) > 1 and v.libre(x, y + 1, 40):
                    v.pose(x, y + 1, 40, "d:garde_corps[south=true]")
    # portes : du bloc de commande vers l'escalier (0, 5, 10), vers les pompes, les séparateurs, la cuve
    for y in (0, 5, 10):
        v.vide(39, y + 1, Z1, 40, y + 2, Z1)
        for x, c in ((39, "left"), (40, "right")):
            v.porte(x, y + 1, Z1, "b:metal_door", "north", c, y == 5) if y != 5 or x == 39 else v.pose(x, y + 1, Z1, BET)
        if y == 5:
            v.pose(40, y + 2, Z1, BET)
    for x, f in ((30, "west"), (50, "east")):
        v.vide(x, 1, 45, x, 2, 45)
        v.porte(x, 1, 45, "b:metal_door", f)
    v.vide(50, 8, 46, 50, 9, 46) if False else None
    v.vide(38, 1, 40, 39, 3, 40)
    # sas du niveau 5 et 10 : combinaisons, bancs, butin
    for x, y, z, n, f in ((32, 11, 41, "=d:armoire_combinaisons", "south"), (33, 11, 41, "=d:armoire_combinaisons", "south"), (35, 11, 41, "=d:combinaison_nrbc", "south"), (42, 11, 41, "l:t5_caisse_nrbc", "south"),
                          (31, 11, 47, "l:t5_kit_decontamination", "east"), (35, 11, 48, "siege_gare", "north"), (32, 6, 41, "paillasse_labo", "south"), (35, 6, 41, "paillasse_labo_cassee", "south"),
                          (31, 6, 45, "l:t6_frigo_labo", "east"), (31, 6, 48, "l:t5_glaciere_vaccins", "east"), (42, 6, 48, "l:t4_caisse_medicale", "north"), (33, 1, 41, "l:t5_caisse_transmissions", "south"),
                          (36, 1, 48, "l:t4_sacs_sable", "north"), (32, 1, 48, "=d:fut_radioactif", "south"), (33, 1, 48, "=d:fut_renverse", "south")):
        objet(v, x, y, z, n, f)
    # butin des profondeurs et du hall
    for x, y, z, n, f in ((33, 1, 16 + 20, "", ""),):
        pass
    for x, y, z, n, f in ((31, 1, 37, "t6_caisson_plomb", "east"), (33, 1, 38, "t5_caisse_nrbc", "north"), (48, 1, 38, "t6_fut_biologique", "west"), (58, 1, 25, "t5_bloc_batteries", "west"),
                          (58, 1, 34, "t4_caisse_genie", "west"), (59, 8, 48, "t6_caisse_labo", "west"), (20, 1, 28, "t4_bobine_cable", "east"), (29, 1, 40, "t5_caisse_medicale_onu", "west"),
                          (20, 1, 48, "t6_capsule_echantillons", "east"), (57, 16, 47, "t5_poste_commandement", "west"), (22, 16, 47, "t6_caisse_scellee", "north"), (52, 23, 48, "t5_poste_observation", "north"),
                          (57, 23, 48, "t6_station_satellite", "north"), (36, 16, 46, "t5_robot_demineur", "north")):
        if not v.conteneur(x, y, z, n, f):
            pass
    k = fond_h.get((44, 33), 0)
    for x, z in ((44, 32), (43, 33), (42, 34)):
        k = fond_h.get((x, z), 0)
        if v.libre(x, k + 1, z):
            v.conteneur(x, k + 1, z, "t6_capsule_echantillons", "north")
            break
    for x, y, z in ((40, 13, 45), (34, 8, 44), (52, 5, 25), (54, 12, 46), (25, 6, 47), (34, 5, 38), (45, 8, 17)):
        if v.libre(x, y, z):
            v.pose(x, y, z, "d:lampe_urgence")
    # butoirs de lumière au plafond du sous-sol
    for x, z in ((25, 30), (25, 42), (56, 24), (56, 33), (40, 44)):
        if v.libre(x, PLAT - 2, z):
            v.meuble(x, PLAT - 2, z, "neon_plafonnier" if (x + z) % 3 else "neon_plafonnier_eteint", "south")
    v.entree(CX, 1, "north", principale=False)


def cheminee(v, alea, x=12, z=36):
    """Annexe de ventilation à l'ouest du réacteur et sa cheminée haubanée d'une charpente, 74 de haut."""
    for a in range(5, 19):
        for c in range(26, 47):
            bord = a in (5, 18) or c in (26, 46)
            v.pose(a, 0, c, CLAIR), v.pose(a, -1, c, "stone")
            for y in range(1, 11):
                v.pose(a, y, c, (BET if y < 4 or (a + c) % 6 == 0 and False else BLANC) if bord else "air")
            v.pose(a, 11, c, BET)
            if bord:
                v.boite(a, -4, c, a, 0, c, BET)
                v.pose(a, 12, c, "d:beton_banche_dalle[type=bottom]")
    for c in range(28, 46, 3):
        for y in (6, 7):
            v.pose(5, y, c, "glass_pane" if alea.random() > .2 else "air")
    v.porte(9, 1, 46, "spruce_door", "south"), v.entree(9, 47, principale=False)
    # la cheminée : pied, charpente rouge, fût blanc à bandes rouges
    top = charpente(v, x, z, 12, ((5, 10), (5, 10), (4, 8), (4, 8), (3, 6)), TREILLIS_ROUGE)
    s = rond(x, z, 2)
    for y in range(1, 78):
        for a, c in couronne(s):
            v.pose(a, y, c, "d:panneau_polaire_rouge" if y > 60 and (y - 60) // 5 % 2 == 0 else "d:panneau_polaire_blanc" if y > 11 else BET)
        for a, c in s - couronne(s):
            v.pose(a, y, c, "air" if y > 2 else BET)
    pl = rond(x, z, 4) - s
    for a, c in pl:
        v.pose(a, 58, c, "d:tole_larmee")
    garde(v, pl | s, 58)
    v.pose(x + 3, 59, z + 1, "lightning_rod[facing=up]"), v.pose(x - 3, 59, z - 1, "lightning_rod[facing=up]")
    # gaine qui vient du réacteur, ventilateurs dedans
    for a in range(15, 20):
        for c in (35, 36, 37):
            for y in (7, 8, 9):
                if c != 36 or y != 8:
                    v.pose(a, y, c, "d:panneau_polaire_gris")
    for c in (30, 42):
        v.boite(8, 1, c, 9, 2, c + 1, "d:panneau_carlingue"), v.boite(8, 3, c, 9, 3, c + 1, SOMBRE)
    for a, b_, c, n, f in ((16, 1, 28, "t4_caisse_genie", "south"), (6, 1, 33, "t5_bloc_batteries", "east"), (16, 1, 44, "t4_futs", "north"), (6, 1, 28, "t6_caisse_scellee", "east")):
        v.conteneur(a, b_, c, n, f)
    v.meuble(14, 1, 28, "armoire_electrique", "south"), v.meuble(13, 1, 28, "armoire_electrique_ouverte", "south")
    v.pose(8, 5, 36, "d:lampe_urgence") if v.lire(8, 6, 36) > 1 else None


@batiment("radio_centrale", "industrie", (80, 90, 94), niveau=5, zones=("radio",), cave=8, unique=True, note="centrale nucléaire : réacteur éventré, bloc de commande (couloir doré, salle de commande ronde), salle des turbines")
def radio_centrale(v, alea, o):
    p = o.get("partie")                                               # essais : 1 turbines, 2 commande, 3 réacteur, 4 cheminée
    if p in (None, 1):
        salle_turbines(v, alea)
    if p in (None, 2):
        bloc_commande(v, alea)
    if p in (None, 3):
        reacteur(v, alea)
    if p in (None, 4):
        cheminee(v, alea)
    if p in (None, 2):
        couloir_dore(v, alea)
    if p in (None, 1):
        machines(v, TX0, 5, TZ0, TX1, 20, TZ1)
        machines(v, 32, 1, 71, 40, 5, 79)
    if p in (None, 3):
        machines(v, RX0, 1, RZ0, RX1, 14, RZ1)
    if p in (None, 4):
        machines(v, 5, 1, 26, 18, 11, 46)
    if p in (None, 1):
        eclairer(v, boite=(TX0, -8, TZ0, TX1, 30, TZ1))
    if p in (None, 2):
        eclairer(v, boite=(DX0, -8, DZ0, DX1, 30, DZ1), maxi=90)
    if p in (None, 3):                                                # réacteur : lampes de secours seulement, on se repère
        eclairer(v, "d:lampe_urgence", 6, boite=(RX0, -8, RZ0, RX1, PLAT - 1, RZ1), maxi=60)
        eclairer(v, "d:lampe_urgence", 5, boite=(0, -8, 0, 79, 60, DZ0 - 1), haute=None, maxi=60)
    if p in (None, 4):
        eclairer(v, "d:lampe_urgence", 6, boite=(0, 0, 24, 18, 12, 48), haute="d:lampe_suspendue[taille=moyen]", maxi=16)
    if p is None:
        butin(v, (4, 6), 68, garder=("t6_poste_securite", "t6_boite_noire"))
        moins_t6(v, 8)
