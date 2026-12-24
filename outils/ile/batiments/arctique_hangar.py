"""Base arctique : hangar en arche à demi enfoui sous la neige, avec son bimoteur à skis en réparation ; un pan de voûte s'est effondré au fond."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _arctique import *  # noqa: F401,F403,E402
from registre import batiment  # noqa: E402

CAR, CARG = "d:panneau_carlingue", "d:carlingue_grise"


def avion(v, cx, y, z0, moteur_droit=True):
    """Bimoteur à aile haute, sur skis, nez au sud. cx : axe ; y : sol ; z0 : bout de la queue. Longueur 24, envergure 31. On entre par la porte cargo (côté est)."""
    e, g = CARG + "_escalier", CARG + "_dalle"
    b = y + 3                                                            # ventre
    for i in range(5, 21):                                               # fuselage
        z = z0 + i
        v.boite(cx - 1, b, z, cx + 1, b, z, CARG)
        v.pose(cx - 2, b, z, st(e, "e", "top")); v.pose(cx + 2, b, z, st(e, "o", "top"))
        for s, f in ((-2, "west"), (2, "east")):
            v.boite(cx + s, b + 1, z, cx + s, b + 3, z, CAR)
            if i % 3 == 1 and 7 < i < 18:
                v.pose(cx + s, b + 2, z, "d:hublot_carlingue[facing=%s]" % f)
        v.vide(cx - 1, b + 1, z, cx + 1, b + 3, z)
        v.boite(cx - 1, b + 4, z, cx + 1, b + 4, z, CAR)
        v.pose(cx - 2, b + 4, z, st(e, "e")); v.pose(cx + 2, b + 4, z, st(e, "o"))
    v.boite(cx - 1, b + 1, z0 + 5, cx + 1, b + 3, z0 + 5, CAR)           # cloison arrière
    for i, bas in ((4, 1), (3, 1), (2, 2), (1, 3), (0, 3)):              # queue qui remonte et s'affine
        z = z0 + i
        r = 1 if i > 1 else 0
        v.boite(cx - r, b + bas, z, cx + r, b + 4, z, CAR)
        v.pose(cx, b + bas - 1, z, st(e, "n", "top")) if i in (4, 2, 1) else None
    for i in range(0, 5):                                                # dérive orange
        v.boite(cx, b + 5, z0 + i, cx, b + 9 - max(0, i - 1), z0 + i, PO)
    for i in range(0, 3):
        for s in (-1, 1):
            for k in range(1, 7 - (1 if i == 2 else 0)):
                v.pose(cx + s * k, b + 4, z0 + i, (g + "[type=top]") if k < 5 else PO)
    # nez et poste de pilotage
    z = z0 + 21
    v.boite(cx - 2, b, z, cx + 2, b + 1, z, CAR); v.boite(cx - 1, b + 2, z, cx + 1, b + 2, z, CAR)
    v.boite(cx - 1, b + 3, z, cx + 1, b + 3, z, "gray_stained_glass_pane"); v.pose(cx - 2, b + 2, z, "gray_stained_glass_pane"); v.pose(cx + 2, b + 2, z, "gray_stained_glass_pane")
    v.boite(cx - 1, b + 4, z, cx + 1, b + 4, z, st(e, "n"))
    v.boite(cx - 1, b, z + 1, cx + 1, b + 1, z + 1, PO); v.boite(cx - 1, b + 2, z + 1, cx + 1, b + 2, z + 1, st(e, "n"))
    v.pose(cx, b, z + 2, PO); v.pose(cx, b + 1, z + 2, st(e, "n"))
    for s in (-2, 2):
        v.pose(cx + s, b + 2, z - 1, "gray_stained_glass_pane"); v.pose(cx + s, b + 3, z - 1, "gray_stained_glass_pane")
    # ailes hautes
    for k in range(-15, 16):
        a = abs(k)
        for i in range(12, 17 if a < 9 else 16):
            if a > 1 or True:
                v.pose(cx + k, b + 5, z0 + i, PO if a > 12 else (CARG if 12 < i < 15 else (st(e, "s") if i == 12 else st(e, "n") if i in (15, 16) and (i == 16 or a >= 9) else CARG)))
    # moteurs : nacelle sous l'aile, hélice au sud
    for s in (-1, 1):
        x = cx + s * 6
        ouvert = s == 1 and not moteur_droit
        if not ouvert:
            v.boite(x - 1, b + 3, z0 + 13, x + 1, b + 4, z0 + 18, CARG)
            v.boite(x - 1, b + 3, z0 + 12, x + 1, b + 4, z0 + 12, st(e, "s", "top"))
            v.boite(x - 1, b + 3, z0 + 18, x + 1, b + 4, z0 + 18, PO)
            v.meuble(x - 1, b + 2, z0 + 19, "helice_avion", "south")
        else:
            v.boite(x - 1, b + 4, z0 + 13, x + 1, b + 4, z0 + 17, CARG)
            v.boite(x - 1, b + 3, z0 + 13, x + 1, b + 3, z0 + 13, CARG)
            for zz in (15, 16):
                v.pose(x, b + 3, z0 + zz, "d:cables_pendants")
    # train : jambes et skis
    for s in (-1, 1):
        x = cx + s * 4
        v.boite(x, y + 2, z0 + 14, x, y + 3, z0 + 14, "d:panneau_polaire_gris_mur"); v.pose(cx + s * 3, b, z0 + 14, "d:panneau_polaire_gris_mur")
        v.boite(x, y + 1, z0 + 11, x, y + 1, z0 + 17, "d:tole_larmee_dalle[type=bottom]"); v.pose(x, y + 1, z0 + 18, st("d:tole_larmee_escalier", "s"))
    v.boite(cx, y + 2, z0 + 19, cx, y + 2, z0 + 19, "d:panneau_polaire_gris_mur")
    v.boite(cx, y + 1, z0 + 17, cx, y + 1, z0 + 21, "d:tole_larmee_dalle[type=bottom]")
    # porte cargo à l'est, avec un marchepied de caisses
    v.vide(cx + 2, b + 1, z0 + 8, cx + 2, b + 3, z0 + 9)
    v.pose(cx + 2, b, z0 + 8, CARG); v.pose(cx + 2, b, z0 + 9, CARG)
    for i, h in ((3, 3), (4, 2), (5, 1)):
        for zz in (8, 9):
            v.pose(cx + i, y + h, z0 + zz, st("d:tole_larmee_escalier", "o"))
            for q in range(1, h):
                v.pose(cx + i, y + q, z0 + zz, TL)
    return b


@batiment("arctique_hangar", "arctique", (69, 26, 70), niveau=5, zones=("arctique",), cave=4, unique=True, variantes=2,
          note="hangar en arche enfoui sous la neige : bimoteur à skis, atelier, bureau en conteneurs, magasin de survie, voûte crevée au fond")
@eclaire("c:lampe_grillagee", 5, hauteur=8, maxi=30)
def arctique_hangar(v, alea, o):
    v.notes["sol"] = "enterre"
    c, Z0, Z1, D, H0 = 34, 15, 58, 18, 15
    v.boite(c - D, -3, Z0, c + D, 0, Z1, BP)
    v.boite(c - D + 1, 0, Z0 + 1, c + D - 1, 0, Z1, "d:beton_piste")
    H = voute(v, c, D, Z0, Z1, 0, H0, PG, expo=2.25)
    for z in range(Z0, Z1 + 1):                                          # adoucit le haut de la voûte, là où elle dépasse de la neige
        for d, h in H.items():
            if 4 < h > H.get(d + (1 if d >= 0 else -1), 0) and abs(d) < 15:
                v.pose(c + d, h, z, st("d:panneau_polaire_gris_escalier", "e" if d < 0 else "o"))
    gris = ID(PG)
    for z in range(Z0 + 1, Z1):                                          # peau du hangar : cintres gris tous les six blocs, tôle givrée sur les flancs, tôle rivetée au-dessus
        if (z - Z0 - 1) % 6 == 0:
            continue
        for d, h in H.items():
            for k in range(1, h + 1):
                if v.lire(c + d, k, z) == gris:
                    v.pose(c + d, k, z, TG if abs(d) > 14 else "d:carlingue_grise")
    for z in range(Z0 + 1, Z1, 6):                                       # cintres intérieurs
        for d, h in H.items():
            if abs(d) < D:
                v.pose(c + d, h - 1, z, CARG) if v.lire(c + d, h - 1, z) == 1 else None
            else:
                v.boite(c + d - (1 if d > 0 else -1), 1, z, c + d - (1 if d > 0 else -1), h - 1, z, CARG)
    # ------------------------------------------------------------------ pignons : fond plein, façade avec sa grande porte coulissante
    for d, h in H.items():
        v.boite(c + d, 1, Z0, c + d, h - 1, Z0, PB) if h > 1 else None
        v.boite(c + d, 1, Z1, c + d, h - 1, Z1, PB) if h > 1 else None
    larg, ht = 15, 10
    for d in range(-larg, larg + 1):
        for y in range(1, ht + 1):
            if y < H[d]:
                v.pose(c + d, y, Z1, "air")
    v.boite(c - larg, ht + 1, Z1, c + larg, ht + 1, Z1, PR)
    for y in range(1, ht + 2):
        v.pose(c - larg - 1, y, Z1, PG); v.pose(c + larg + 1, y, Z1, PG)
    v.boite(c - larg - 2, ht + 1, Z1 + 1, c + larg + 2, ht + 1, Z1 + 1, PG)            # rail
    for a, b2, z in ((-15, -11, Z1 + 1), (-13, -8, Z1), (8, 13, Z1), (11, 15, Z1 + 1)):   # vantaux ouverts vers les côtés
        for d in range(a, b2 + 1):
            v.boite(c + d, 1, z, c + d, ht, z, PG if (d - a) in (0, b2 - a) else TB)
    for d in (-6, -3, 0, 3, 6):
        v.boite(c + d, ht + 2, Z1, c + d + 1, ht + 3, Z1, "glass_pane") if H[d] > ht + 4 else None
    v.boite(c - 7, 0, Z1, c + 7, 0, Z1 + 1, TL)
    v.entree(c, Z1 + 3, "south")
    # bandes jaunes au sol
    for z in range(Z0 + 5, Z1):
        v.pose(c - 12, 0, z, "d:marquage_jaune"); v.pose(c + 13, 0, z, "d:marquage_jaune")
    for z in range(Z0 + 8, Z1, 1):
        if z % 5 < 3:
            v.pose(c, 0, z, "d:marquage_jaune")
    for d in (-12, 12):                                                  # grosses lampes au bout de leur chaîne, de part et d'autre de l'avion
        for z in range(Z0 + 5, Z1 - 2, 9):
            y = next((k for k in range(6, H0 + 2) if v.lire(c + d, k, z) > 1), 0)
            if y > 8:
                v.boite(c + d, 8, z, c + d, y - 1, z, "chain[axis=y]"); v.pose(c + d, 7, z, "d:lampe_suspendue[taille=grand]")
    # ------------------------------------------------------------------ l'avion, moteur droit déposé
    b = avion(v, c, 0, Z1 - 29, moteur_droit=False)
    meubler(v, c, 0, Z1 - 29, """
        -1 20 s d:siege_avion 4 ; 1 20 s d:siege_avion 4 ; -1 18 s d:siege_avion 4 ; 1 16 o d:siege_avion 4 ; -1 6 e t6_boite_noire 4 ; 1 6 n t5_sac_parachute 4 ; -1 12 e t6_valise_drone 4 ; -1 15 e t5_caisse_optiques 4 ; 1 13 o t4_sac_marin 4""")
    # échafaudage et moteur sur chariot
    for x in range(c + 8, c + 11):
        for z in (Z1 - 15, Z1 - 11):
            v.boite(x, 1, z, x, 3, z, "d:panneau_polaire_gris_mur") if x != c + 9 else None
        for z in range(Z1 - 15, Z1 - 10):
            v.pose(x, 4, z, "d:tole_larmee_dalle[type=top]")
    for z in range(Z1 - 15, Z1 - 10):
        garde(v, c + 10, 5, z, "e")
    for yy in range(1, 5):
        v.pose(c + 9, yy, Z1 - 16, "d:echelle_jaune[facing=north]")
    v.pose(c + 9, 4, Z1 - 15, "d:tole_larmee_dalle[type=top]")
    # ------------------------------------------------------------------ bureau en conteneurs, à l'ouest, sur deux niveaux
    a, z = c - 17, Z0 + 14
    for n, col in ((0, "orange"), (1, "gris")):
        y = n * 4
        v.piece(a, y, z, a + 4, y + 4, z + 9, mur="d:conteneur_paroi_%s[facing=east]" % col, sol="spruce_planks", plafond="d:conteneur_paroi_%s[facing=east]" % col)
        v.boite(a + 4, y + 2, z + 5, a + 4, y + 2, z + 7, "glass_pane")
        v.vide(a + 4, y + 1, z + 2, a + 4, y + 2, z + 2)
        v.porte(a + 4, y + 1, z + 2, "b:metal_door", "east")
    v.boite(a + 5, 4, z, a + 6, 4, z + 9, TL)
    for zz in range(z, z + 10):
        garde(v, a + 6, 5, zz, "e")
    garde(v, a + 5, 5, z, "n"); garde(v, a + 6, 5, z, "ne")
    v.volee(a + 5, 1, z + 13, "north", 4, "d:tole_larmee_escalier", 2)
    for n in range(3):
        garde(v, a + 6, 2 + n, z + 13 - n, "e")
    meubler(v, a, 1, z, """
        1 5 e t5_bureau_militaire ; 2 5 o chaise_bureau ; 1 8 e t5_casier_militaire_ouvert ; 3 8 n t4_poste_radio ; 3 1 s t5_classeur_ouvert ; 1 3 e tableau_liege 1 ; 2 3 s papiers_au_sol
        1 1 s d:lit_superpose 4 ; 3 1 s d:lit_superpose 4 ; 1 8 e t4_cantine_officier 4 ; 3 8 n t4_sac_a_dos 4 ; 1 6 e bureau_metal 4 ; 2 5 o chaise_bois_renversee 4""".replace("1 1 s d:lit_superpose 4 ; 3 1 s d:lit_superpose 4", "1 2 s d:lit_superpose 4 ; 3 5 s t4_paquetage 4"))
    v.meuble(a + 2, 3, z + 4, "neon_plafonnier", "south"); v.pose(a + 2, 7, z + 4, "c:ampoule_fil")
    # ------------------------------------------------------------------ magasin de survie et parachutes au fond à l'est, atelier le long du mur
    meubler(v, c, 1, Z0, """
        8 1 s t5_etagere_polaire ; 10 1 s t5_etagere_militaire_penchee ; 12 1 s t5_palette_largage ; 14 2 o t5_sac_parachute ; 14 4 o t5_caisse_tentes_onu ; 14 6 o t4_paquetage_tente ; 6 1 s t4_caisse_fusils ; 3 1 s t4_portant_brelages ; 14 8 o t5_cantine_onu
        0 1 s t5_etagere_polaire ; -2 3 n t4_caisses_militaires_renversees ; -4 1 s d:caisse_materiel_polaire ; -5 1 s d:caisse_materiel_polaire ; 15 14 o t4_etabli_outils ; 15 17 o t2_servante ; 15 19 o t4_table_armurier ; 15 22 o t5_caisse_pieces_blinde ; 15 26 o t4_futs ; 15 29 o t4_jerricans ; 15 32 o t5_groupe_electrogene
        8 26 e moteur_diesel ; 8 30 s touret_cable ; 13 36 o t3_extincteur_chariot ; -15 30 e d:fut_gele ; -15 31 e d:fut_gele ; -15 33 e d:fut_gele ; -14 36 e t5_projecteur_campagne ; 7 35 o t5_projecteur_campagne ; -13 32 s d:traineau ; -10 28 e d:motoneige ; -15 34 e t3_jerricans_essence
        12 12 s helice_avion ; 9 10 s d:chariot_elevateur ; -8 14 n t5_coffre_vehicule""".replace("9 10 s d:chariot_elevateur", "9 10 s chariot_elevateur"))
    # ------------------------------------------------------------------ voûte crevée au fond à l'ouest : tôles tordues, cône de neige
    br = bruit(v, (v.h, v.p, v.l), 2.5)
    for y in range(4, H0 + 2):
        for zz in range(Z0, Z0 + 14):
            for x in range(c - D, c + 2):
                if v.lire(x, y, zz) > 1 and math.sqrt((x - c + 10) ** 2 + (zz - Z0 - 6) ** 2 + ((y - 13) * 0.6) ** 2) + br[y, zz, x] * 0.8 < 4.6:
                    v.pose(x, y, zz, "air")
    for zz in range(Z0 + 1, Z0 + 14):
        for x in range(c - D + 1, c + 2):
            h = 5.2 - 0.95 * math.hypot(x - c + 10, zz - Z0 - 6) + br[1, zz, x] * 0.4
            y = 1
            while h > 0.1 and v.lire(x, y, zz) == 1:
                v.pose(x, y, zz, NEIGE if h >= 1 else COUCHE % max(1, int(h * 8)))
                h -= 1
                y += 1
    for x, y, zz in ((c - 8, 1, Z0 + 10), (c - 12, 1, Z0 + 11)):
        v.pose(x, y, zz, PG) if v.lire(x, y, zz) in (0, 1) else None
    # ------------------------------------------------------------------ sortie : tunnel de tôle sous la neige, côté est
    zt = Z0 + 24
    v.boite(c + D - 1, 0, zt, c + D + 14, 0, zt + 2, TL)
    v.boite(c + D, 1, zt - 1, c + D + 13, 4, zt + 3, TG)
    v.vide(c + D - 1, 1, zt, c + D + 14, 3, zt + 2)
    v.pose(c + D, 1, zt, PG); v.pose(c + D, 1, zt + 2, PG); v.boite(c + D, 2, zt, c + D, 3, zt, PG); v.boite(c + D, 2, zt + 2, c + D, 3, zt + 2, PG); v.pose(c + D, 3, zt + 1, PG)
    v.porte(c + D, 1, zt + 1, "d:porte_arctique", "east")
    v.entree(c + D + 14, zt + 1, "east", principale=False)
    v.pose(c + D + 7, 3, zt + 1, "d:lampe_urgence")
    # lampes
    for d, zz in ((-9, Z0 + 20), (9, Z0 + 20), (0, Z0 + 8), (-9, Z0 + 36), (9, Z0 + 36)):
        y = H[d] - 1
        while v.lire(c + d, y, zz) > 1:
            y -= 1
        v.pose(c + d, y, zz, "chain[axis=y]"); v.pose(c + d, y - 1, zz, "d:lampe_suspendue[taille=grand]")
    # ------------------------------------------------------------------ la neige : plus haute au nord, elle monte sur les flancs
    n1, n2 = bruit(v, (v.p, v.l), 9.0), bruit(v, (v.p, v.l), 4.0)
    ls = lambda a, b2, x: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (x - a) / (b2 - a))))  # noqa: E731

    def hs(x, zz):
        dx, dn, ds = max(0, abs(x - c) - D), max(0, Z0 - zz), max(0, zz - Z1)
        base = 10.5 - 7.0 * ls(Z0, Z1 + 4, zz)
        r = math.hypot(dx, dn) / (11.0 + 3.2 * max(-1.3, min(1.0, n1[zz, x])))
        h = (base + n1[zz, x] * 1.3) * (1 - ls(0.05, 1.0, r)) + n2[zz, x] * 0.35 * (1 - min(1, r))
        if zz > Z1 - 1:
            h *= 1 - ls(0, 9, ds)
            if abs(x - c) < D + 2:
                h *= ls(D - 3, D + 2, abs(x - c)) * (1 if ds < 6 else 0.5)
        bord = min(x, zz, v.l - 1 - x, v.p - 1 - zz)
        return h * ls(0, 3, bord)
    for zz in range(Z0 - 1, Z1 + 1):                                     # au-dessus de l'arche : la neige tient sur les flancs bas
        for d, h in H.items():
            x = c + d
            t = hs(x, zz)
            y = max([k for k in range(v.h) if v.lire(x, k, zz) > 1] or [0])
            if Z0 <= zz <= Z1 and y >= h - 1:
                q = t - h
                if q > 0:
                    for k in range(h + 1, int(t) + 1):
                        v.pose(x, k, zz, NEIGE)
                    f = int((t - int(t)) * 8)
                    if f:
                        v.pose(x, int(t) + 1, zz, COUCHE % f)
                elif n2[zz, x] > 0.1 and plein(v.lire(x, y, zz)):
                    v.pose(x, y + 1, zz, COUCHE % int(1 + min(3, n2[zz, x] * 1.5)))
    butte(v, hs)
    hors_circulation(v, c - 17, 4, Z0 + 1, c + 17, 14, Z1 - 1)
