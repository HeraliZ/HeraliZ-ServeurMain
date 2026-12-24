"""Hôpital : cinq niveaux et un sous-sol. Urgences avec sas d'ambulance, accueil, consultations, radiologie, laboratoire, pharmacie ; deux étages de chambres ; blocs opératoires et
réanimation ; morgue, archives et chaufferie en bas ; héliport sur le toit. Évacué dans la panique : lits roulés dans les couloirs, étage de quarantaine."""
import sys

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from _ville import *  # noqa: E402,F401,F403

LEG = {
    "L": "lit_hopital", "R": "lit_hopital_renverse", "m": "moniteur_medical", "f": "pied_perfusion", "A": "casiers_ecole", "n": "table_chevet", "t": "toilettes", "l": "lavabo_colonne + miroir_mural@1",
    "v": "paravent_hopital", "w": "fauteuil_roulant", "W": "fauteuil_roulant_renverse", "a": "armoire_pharmacie", "S": "l:t3_brancard", "j": "bureau_travail", "c": "chaise_bureau", "K": "classeur_metal",
    "k": "papiers_au_sol", "g": "comptoir_accueil", "q": "=d:siege_gare", "p": "plante_morte", "u": "paillasse_labo", "U": "paillasse_labo_cassee", "M": "=d:microscope_labo", "E": "etagere_archives",
    "e": "etagere_archives_tombee", "1": "l:soins1_loot_medical_1", "2": "l:soins2_loot_medical_3", "3": "l:t3_trousse_soins", "4": "l:t2_trousse_secours", "5": "l:soins2_loot_medical_3",
    "6": "armoire_pharmacie", "7": "l:t3_brancard", "8": "l:t4_caisse_medicale", "9": "l:t1_classeur_metal", "0": "l:t3_sac_secours", "X": "l:t1_distributeur_snacks", "Z": "l:t1_vestiaire",
    "y": "l:t1_chariot_menage", "H": "chaise_bois", "T": "table_cuisine", "b": "bibliotheque", "z": "=d:sac_mortuaire", "r": "=d:radiateur_mural", "Y": "l:t1_lave_linge", "I": "ecran_mural@1",
    "N": "tableau_liege@1", "V": "cables_au_sol", "J": "l:t1_fauteuil", "F": "fontaine_eau", "C": "canape_use", "$": "l:t2_frigo", "Q": "l:soins2_loot_medical_3", "&": "chaise_bureau_renversee",
    "[": "l:soins3_etagere_medicale", "]": "l:soins2_etagere_medicale_penchee", "{": "l:soins3_etagere_medicale_tombee", "}": "l:soins2_cartons_medicaux_eventres", "!": "l:soins3_chariot_soins_renverse",
}


def mod(l, p="++d+++", f="#oooo#"):
    return {"l": l.split("/"), "p": p, "f": f}


CH_A = mod("LLn.+t/m...d./....+l/LLf.++/n....A", "+++d++")
CH_B = mod("t+.nLL/.d...m/l+..../++.wLL/A...kn", "++d+++")
CH_C = mod("LLn.+t/f...d./..k.+l/.R..++/.RW..A", "+++d++")
CH_1 = mod("LLn..J/m...../f...k./A.++d+/n.+t.l", "+d++++")
INFIRM = mod("jj.aa9/.c...1/....../N...../K.g.gg", "_+____", "##oo##")
LINGE = mod("EE..YY/EE..../....../EE..EE/......", "++d+++", "#hhhh#")
SDB = mod("t+t+.l/.+.+../d+d+.l/....../y.l..l", "+++d++", "#hhhh#")
CONSULT = mod("jj..KK/.c...N/...&../LL..../m...al", "+++d++")
CONSULT2 = mod("KK4.jj/....c./..k.../...vv./a...LL", "+d++++")
RADIO = mod("II..aa/....../..LL../...k../jj.V.K", "+++d++", "######")
LABO = mod("uu.UU./....../.uu.M./...k../a5..aK", "+++d++")
PHARMA = mod("[[1aaa/....../a.]].a/a...!3/....!.", "++d+++", "#hhhh#")
ATTENTE = mod("qqqqqq/....../..TT../...k../qq...X", "______")
BLOC = mod("aa.uu6/....../..77f./..m.../ll...5", "++dd++", "#hhhh#")
BLOC2 = mod("uu.2aa/....../m.77../..f.k./ll....", "++dd++", "#hhhh#")
REVEIL = mod("LmLfLm/L.L.L./....../...k../vv0..a", "+++d++")
STERIL = mod("uuuuaa/....../..EE../....../l..l.Y", "++d+++", "#hhhh#")
GARDE = mod("LL..$F/n...../LL.TT./n..HH./ZA...k", "+++d++")
MEDECIN = mod("bb.jjK/....c./....k./CC..../..p.TT", "++d+++")
ASC = mod("......./"[:6] + "/++++++/+....+/+....+/++++++", "++dd++", "######")
ASC = {"l": ["++++++", "++++++", "++++++", "++ss++", "++ss++"], "p": "++dd++", "f": "######"}
ASC0 = {"l": ["++++++", "++++++", "++++++", "++..++", "++..++"], "p": "++dd++", "f": "######"}
MORGUE = mod("AAAZAA/....../.LL.../....zz/l....k", "++dd++", "######")
ARCHIV = mod("EE.EE9/....../ee..EE/ee..../EE.EEk", "++d+++", "######")
CHAUFF = mod("....../....../....../....../......", "++d+++", "######")
RESERVE = mod("[[.]]./....../[[.{{./...{{./}....3", "+++d++", "######")
VEST = mod("AAZAAZ/....../.qq.../....../AZ..l.", "+++d++", "#hhhh#")

VOLEE = {"fn": "#oo#", "n": ["....", "....", "....", "....", "....", "...."], "c": ["....", "....", "...."]}
VOLEES = {"fn": "#oo#", "n": ["ssss", "ssss", "ssss", "ssss", "....", "...."], "c": ["....", "....", "...."]}


def plan(nord, sud, haut=True, g=None, d=None, bc="#o#"):
    e = VOLEES if haut else VOLEE
    G = dict(e, s=["++d+", "K..E", "...E", "y...", "....", "E.EE"], fs="#oo#", bc=bc)
    D = dict(e, s=["+d++", "...C", "J..C", "....", "..TT", "F..p"], fs="#oo#", bc=bc)
    G["s"] = ["++d+", "y..K", "....", "E..."[:4], "E...", "E.b."]
    D["s"] = ["+d++", "..J.", "...T", "...T", "C...", "C..F"]
    G["s"] = ["++d+", "y..K", "....", "....", "....", "b.bb"]
    D["s"] = ["+d++", "..J.", "....", "....", "TT.X", "CC.F"]
    return barre(nord, sud, dict(G, **(g or {})), dict(D, **(d or {})), 6, 3, 5)


@batiment("ville_hopital", "public", (59, 32, 38), niveau=3, zones=("tcherno",), cave=8, unique=True,
          note="hôpital : urgences et sas d'ambulance devant à l'ouest, accueil au centre, 3 étages, sous-sol, héliport ; prévoir une cour devant")
def hopital(v, alea, o):
    b = Ville(v, o.get("palette", "gris_blanc"), 3, 3)
    P, ox, oz = b.P, b.ox, b.oz
    P.update(mur="white_concrete", use="d:enduit_blanc_use", porte="birch_door", porte_int="bamboo_door", cadre="smooth_stone", angle="polished_deepslate", dalle="smooth_stone_slab", corniche="d:beton_banche_escalier", colonne="smooth_stone",
             sol="d:linoleum_gris", dedans="d:enduit_blanc", cloison="d:enduit_blanc", bas="d:beton_banche", lampe="c:neon_plafond")
    # sous-sol
    ss = plan([ARCHIV, RESERVE, MORGUE, ASC0, ARCHIV, VEST], [CHAUFF, CHAUFF, LINGE, ARCHIV, RESERVE, ARCHIV], haut=False, bc="###")
    ss = [l.replace("o", "#").replace("h", "#") for l in ss]
    S0 = b.etage("\n".join(ss), -5, 4, butin(LEG, alea), sol="smooth_stone", mur="smooth_stone", dedans="d:beton_peint_vert", cloison="d:beton_peint_vert", casse=0)
    # rez-de-chaussée : barre, puis aile des urgences devant
    rdc = plan([CONSULT, CONSULT2, RADIO, ASC, LABO, PHARMA],
               [ATTENTE, mod("....../....../....../....../......", "______", "######"), mod("....../..qq../....../p.gg.p/......", "______", "#OOOO#"), mod("....../..qq../....../p.gg.p/......", "______", "#DDDD#"),
                ATTENTE, CONSULT])
    rdc[-1] = rdc[-1][:6] + "##__##" + "+" + "##__##" + rdc[-1][19:]
    AILE = """
#+++++++++++++++++++++++++#"""
    aile = ["#..S......*.....*...S..../#",
            "#LL.+LL.+LL.+LL.....qqq.w#",
            "#m..+f..+..k+m...........o",
            "#...+...+...+n....*......o",
            "#.vv+.vv+.vv+.vv.........#",
            "#...................k....#",
            "o..*......*......*....jj.#",
            "o...................g..c.#",
            "#a.a6+++++++++.SS...gg.gg#",
            "#....+77..aa4+...........#",
            "#.0..d..f....d.....*....p#",
            "#aa3.+m..l.l.+.........F.#",
            "##hh####hh#####DDDD##oo###"]
    aile[0] = "#SS.......*.....*...SS...#"
    rdc += aile
    R0 = b.etage("\n".join(rdc), 0, 4, butin(LEG, alea), bas=1, bande=P["bas"])
    # étages
    E1 = b.etage("\n".join(plan([CH_A, CH_B, INFIRM, ASC, CH_C, CH_B], [CH_A, CH_1, CH_B, LINGE, CH_A, SDB])), 5, 4, butin(LEG, alea, 0.25), sol="d:linoleum_vert", bande=P["cadre"], casse=0.1)
    E2 = b.etage("\n".join(plan([CH_C, CH_A, SDB, ASC, INFIRM, CH_1], [CH_B, GARDE, CH_C, CH_A, MEDECIN, CH_B])), 10, 4, butin(LEG, alea), sol="d:linoleum_vert", bande=P["cadre"], casse=0.15)
    E3 = b.etage("\n".join(plan([BLOC, STERIL, BLOC2, ASC, REVEIL, REVEIL], [VEST, REVEIL, INFIRM, GARDE, MEDECIN, LABO])), 15, 4, butin(LEG, alea, 0.25), sol="d:linoleum_gris", bande=P["cadre"], cloison="d:carrelage_vert",
                 dedans="d:carrelage_vert")
    niv = [-5, 0, 5, 10, 15]
    for x in (1, 48):
        for i in range(4):
            b.escalier(x, 7, niv[i], 5, "north", 2, "stone_brick_stairs", "smooth_stone", premier=i == 0)
        b.garde({"y": 15, (x, 5): "", (x + 2, 5): "n", (x + 3, 5): "n", (x + 1, 4): "e"} if False else {"y": 15, (x + 2, 5): "n", (x + 3, 5): "n"})
    b.ascenseur(29, 4, niv, 19, cabine=5)
    # chaufferie : chaudières et tuyaux
    for x in (7, 14):
        v.meuble(ox + x, -4, oz + 13, "moteur_diesel", "north") if v.libre(ox + x, -4, oz + 13) else None
        v.meuble(ox + x + 3, -4, oz + 14, "cuve_inox", "north")
        for k in range(6, 12):
            v.pose(ox + x - 7 + k, -1, oz + 14, "d:conduit")
    # toits
    y = 20
    haut = {"g": E3["g"], "W": E3["W"], "D": E3["D"], "coque": E3["coque"], "coins": E3["coins"], "car": E3["car"], "y": 20, "h": 0}
    b.terrasse(haut, y, "smooth_stone", 1, P["dalle"], P["mur"])
    for z in range(17, 30):                                          # toit de l'aile
        for x in range(0, 26):
            if R0["car"](x, z) != " ":
                v.pose(ox + x, 5, oz + z, "smooth_stone")
    for (x, z), l in R0["coque"].items():
        if z >= 17:
            v.pose(ox + x, 5, oz + z, P["cadre"])
            v.pose(ox + x, 6, oz + z, avec(P["dalle"], type="bottom"))
    for x, z in R0["coins"]:
        if z >= 17:
            v.pose(ox + x, 5, oz + z, P["cadre"])
            v.pose(ox + x, 6, oz + z, avec(P["dalle"], type="bottom"))
    # héliport : disque de béton cerclé, grand H, projecteurs, abri d'escalier
    cx, cz = 15, 8
    for x in range(-8, 9):
        for z in range(-7, 8):
            d = (x * x + z * z) ** 0.5
            if d <= 7.4:
                v.pose(ox + cx + x, y, oz + cz + z, "d:marquage_jaune" if 6.2 < d else "d:beton_piste")
    for z in range(-3, 4):
        for x in (-2, 2):
            v.pose(ox + cx + x, y, oz + cz + z, "d:marquage_blanc")
    for x in (-1, 0, 1):
        v.pose(ox + cx + x, y, oz + cz, "d:marquage_blanc")
    # édicules : cage d'escalier est et machinerie d'ascenseur
    b.escalier(48, 7, 15, 5, "north", 2, "stone_brick_stairs", "smooth_stone", premier=False)
    v.boite(ox + 47, 20, oz + 0, ox + 52, 24, oz + 8, P["mur"])
    v.vide(ox + 48, 20, oz + 1, ox + 51, 23, oz + 5)
    v.vide(ox + 48, 21, oz + 6, ox + 51, 23, oz + 7)
    v.boite(ox + 48, 20, oz + 6, ox + 51, 20, oz + 7, "smooth_stone")
    b.escalier(48, 7, 15, 5, "north", 2, "stone_brick_stairs", "smooth_stone", premier=False)
    v.boite(ox + 46, 25, oz - 1, ox + 53, 25, oz + 9, "smooth_stone_slab[type=bottom]")
    v.porte(ox + 49, 21, oz + 8, "acacia_door", "south")
    v.boite(ox + 28, 21, oz + 2, ox + 32, 23, oz + 6, P["mur"])
    v.vide(ox + 29, 21, oz + 4, ox + 30, 22, oz + 5)
    for x, z in ((34, 3), (38, 3), (34, 12), (41, 12)):
        b.ventilation(x, z, 21)
    for x in range(36, 42):
        v.pose(ox + x, 21, oz + 8, "d:conduit")
    # façade : bandeaux continus, auvent de l'accueil et du sas, croix de secours (blanche sur vert)
    for N in (R0, E1, E2, E3):                                      # tours d'escalier : parement sombre, grande verrière verticale
        for z in (oz - 1, oz + 17):
            for x in list(range(-1, 6)) + list(range(47, 54)):
                for y in range(N["y"], N["y"] + 5):
                    if "glass" not in v.nom_de(ox + x, y, z) and v.lire(ox + x, y, z) > 1 and not (N is R0 and z > oz and x < 6):
                        v.pose(ox + x, y, z, "polished_deepslate")
    for x0 in (2, 49):
        for y in range(3, 19):
            for x in (x0, x0 + 1):
                v.pose(ox + x, y, oz - 1, "air")
                v.pose(ox + x, y, oz, "glass_pane")
    for N in (E1, E2, E3):
        b.bandeau(N, N["y"], faces=("south", "north"), type="top")
    b.corniche(E3, 20)
    v.boite(ox + 27, 4, oz + 18, ox + 32, 4, oz + 21, "smooth_stone")
    for x in (27, 32):
        b.colonne(ox + x, oz + 21, 0, 3, P["colonne"])
    v.boite(ox + 26, 0, oz + 18, ox + 33, 0, oz + 22, "smooth_stone")
    v.boite(ox + 13, 5, oz + 30, ox + 20, 5, oz + 34, "smooth_stone")
    for x in (13, 20):
        b.colonne(ox + x, oz + 33, 0, 4, P["colonne"])
    v.boite(ox + 12, 0, oz + 31, ox + 21, 0, oz + 34, "black_wool")
    for x in range(36, 43):
        for q in range(14, 21):
            v.pose(ox + x, q, oz + 17, "d:mur_prison_bas")
    for k in range(-2, 3):
        for q in (0,):
            for e in (-0, 0):
                v.pose(ox + 39 + k, 17, oz + 17, "snow_block")
                v.pose(ox + 39, 17 + k, oz + 17, "snow_block")
    b.fondations(R0, 3)
    v.entree(ox + 29, oz + 22, "south", 1)
    v.entree(ox + 16, oz + 34, "south", 1, principale=False)
    b.finir(total=48, niveau=3)
