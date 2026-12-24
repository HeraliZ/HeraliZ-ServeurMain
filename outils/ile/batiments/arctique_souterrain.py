"""Base arctique : laboratoire souterrain creusé dans la glace (portail et descente, sas, tranchée aux cabanes, grande salle du mammouth, chambre du puits de forage)
et sa salle à carte rouge. Le puits arrive de la halle de forage d'arctique_labo (même hauteur imposée, voir _arctique.COEUR)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _arctique import *  # noqa: F401,F403,E402
from _salles import porte_a_carte, salle  # noqa: E402
from registre import batiment  # noqa: E402

F = -19                                                                  # plancher : on marche à -18


def creuser(L, P, H, cave):
    return np.zeros((H + cave, P, L), bool)


def boule(C, cave, cx, cy, cz, rx, ry, rz, ybas):
    """Demi-ellipsoïde (voûte) posé sur ybas."""
    Y, Z, X = np.ogrid[:C.shape[0], :C.shape[1], :C.shape[2]]
    y = Y - cave
    C |= (((X - cx) / rx) ** 2 + ((Z - cz) / rz) ** 2 + ((y - cy) / ry) ** 2 <= 1) & (y >= ybas)


def galerie(C, cave, pts, r, h, ybas, bosse=None):
    """Galerie voûtée le long d'une ligne brisée."""
    Y, Z, X = np.ogrid[:C.shape[0], :C.shape[1], :C.shape[2]]
    y = Y - cave
    D = np.full(C.shape[1:], 1e9)
    zz, xx = np.mgrid[:C.shape[1], :C.shape[2]]
    for (xa, za), (xb, zb) in zip(pts, pts[1:]):
        dx, dz = xb - xa, zb - za
        t = np.clip(((xx - xa) * dx + (zz - za) * dz) / max(1e-6, dx * dx + dz * dz), 0, 1)
        D = np.minimum(D, np.hypot(xx - xa - t * dx, zz - za - t * dz))
    if bosse is not None:
        D = D + bosse
    C |= (y >= ybas) & (((D[None] / r) ** 2 + (np.maximum(0, y - ybas - h * 0.45) / (h * 0.6)) ** 2) <= 1)
    return D


GLACE = "d:glace_claire" if "heraliz_decors:glace_claire" in B.DEFS else "light_blue_stained_glass"        # glace bleue lisse et translucide


def defenses(v, cx, y, cz):
    """Deux défenses lisses, faites de pièces en pente : elles descendent des joues puis remontent en pointe."""
    from diagonales import poutre
    for k in (-2, 2):
        z = cz + k
        poutre(v, cx - 9, y + 3, z, "east", "1x1", 3, "beton", bouts=(False, True))
        poutre(v, cx - 10, y + 3, z, "west", "1x2", 2, "beton", bouts=(False, False))
        poutre(v, cx - 12, y + 4, z, "west", "1x1", 2, "beton", bouts=(False, True))


def mammouth(cx, y, cz):
    """Mammouth entier, tête à l'ouest, 15 de long et 9 de haut : {(x, y, z): bloc}. (cx, cz) : milieu du corps ; y : première case au-dessus du sol."""
    POIL, SOMBRE = "jungle_wood[axis=y]", "dark_oak_wood[axis=y]"
    o = {}

    def boule_(a, b, c, ra, rb, rc, e, expo=2.2):
        for i in range(int(a - ra) - 1, int(a + ra) + 2):
            for j in range(max(0, int(b - rb) - 1), int(b + rb) + 2):
                for k in range(int(c - rc) - 1, int(c + rc) + 2):
                    if abs((i - a) / ra) ** expo + abs((j - b) / rb) ** expo + abs((k - c) / rc) ** expo <= 1:
                        o[i, j, k] = e
    boule_(0.6, 4.6, 0, 4.4, 2.7, 2.5, POIL); boule_(-2.2, 5.6, 0, 2.6, 2.6, 2.4, POIL)                            # corps, bosse des épaules, dos qui descend
    boule_(-2.2, 3.4, 0, 2.4, 1.7, 2.6, SOMBRE); boule_(1.6, 2.9, 0, 2.6, 1.2, 2.4, SOMBRE)                          # longs poils du poitrail et du ventre
    for a in (-2.6, 3.0):                                                # quatre pattes
        for k in (-1.6, 1.6):
            boule_(a, 1.4, k, 1.25, 2.2, 1.1, SOMBRE, 4)
    boule_(-5.6, 6.2, 0, 1.9, 2.2, 1.7, POIL); boule_(-5.5, 8.0, 0, 1.2, 1.0, 1.1, SOMBRE)                            # tête haute, toupet
    for k in (-2, 2):                                                    # oreilles
        for i, j in ((-5, 6), (-5, 5), (-4, 6)):
            o[i, j, k] = SOMBRE
    for i, j in ((-7, 6), (-7, 5), (-8, 5), (-8, 4), (-8, 3), (-8, 2), (-9, 1), (-9, 2), (-10, 1), (-11, 1), (-11, 2)):    # trompe recourbée
        o[i, j, 0] = POIL
    for k in (-1, 1):                                                    # yeux
        o[-7, 6, k] = "coal_block"
    for j in (5, 4, 3):
        o[5, j, 0] = SOMBRE                                              # queue
    return {(cx + i, y + j, cz + k): e for (i, j, k), e in o.items()}


@batiment("arctique_labo_souterrain", "arctique", (88, 14, 70), niveau=6, zones=("arctique",), cave=26, unique=True, variantes=1,
          note="labo creusé dans la glace : descente, sas, cabanes, salle du mammouth, chambre du puits ; salle à carte rouge")
@eclaire("d:lampe_mineur[facing=south,pose=plafond]", 5, hauteur=8, maxi=60)
def arctique_labo_souterrain(v, alea, o):
    v.notes["sol"] = "enterre"
    L, P, cave = v.l, v.p, v.cave
    b2 = bruit(v, (P, L), 4.0)
    C = creuser(L, P, v.h, cave)
    # ------------------------------------------------------------------ creux : chambre du puits, salle du mammouth, galeries, tranchée
    boule(C, cave, 11, F + 2, 21, 8.5, 6.5, 8, F + 1)
    boule(C, cave, 43, F + 2, 40, 16, 12, 12, F + 1)
    galerie(C, cave, [(15, 22), (23, 25), (29, 32), (34, 37)], 2.9, 4.5, F + 1, b2 * 0.35)
    galerie(C, cave, [(54, 38), (58, 33), (62, 30)], 2.9, 4.5, F + 1, b2 * 0.35)
    galerie(C, cave, [(66, 25), (64, 20), (58, 14), (54, 13)], 2.9, 4.5, F + 1, b2 * 0.3)
    galerie(C, cave, [(28, 12), (20, 12), (14, 16)], 2.4, 4, F + 1, b2 * 0.45)           # boucle : tranchée -> chambre du puits
    galerie(C, cave, [(28, 13), (57, 13)], 8.6, 8.5, F + 1, b2 * 0.3)
    # coque de glace autour des creux
    from scipy import ndimage as nd
    S = nd.binary_dilation(C, iterations=2) & ~C
    Y = np.arange(-cave, v.h)[:, None, None]
    S &= Y >= F - 1
    n3 = bruit(v, C.shape, 3.2)
    gl = np.where(n3 > 1.15, ID("blue_ice"), np.where(n3 < -1.25, ID("d:glace_sale"), ID("packed_ice"))).astype(np.uint16)
    v.a[S] = gl[S]
    v.a[C] = 1
    sol = np.zeros_like(C); sol[F + cave] = nd.binary_dilation(C[F + 1 + cave], iterations=1)
    n2 = bruit(v, (P, L), 3.0)
    v.a[F + cave][sol[F + cave]] = np.where(n2 > 0.2, ID(TASSEE), ID("packed_ice"))[sol[F + cave]]
    # neige au pied des parois, en couches
    pied = C[F + 1 + cave] & ~nd.binary_erosion(C[F + 1 + cave], iterations=1)
    for z, x in np.argwhere(pied):
        if n2[z, x] > -0.2:
            v.pose(int(x), F + 1, int(z), COUCHE % int(min(6, 2 + n2[z, x] * 2)))
    # allée de tôle au milieu des galeries
    zz, xx = np.mgrid[:P, :L]
    def allee(pts, r=1.3):
        D = np.full((P, L), 1e9)
        for (xa, za), (xb, zb) in zip(pts, pts[1:]):
            dx, dz = xb - xa, zb - za
            t = np.clip(((xx - xa) * dx + (zz - za) * dz) / max(1e-6, dx * dx + dz * dz), 0, 1)
            D = np.minimum(D, np.hypot(xx - xa - t * dx, zz - za - t * dz))
        for z, x in np.argwhere((D < r) & C[F + 1 + cave]):
            v.pose(int(x), F, int(z), TL); v.pose(int(x), F + 1, int(z), "air")
    allee([(12, 21), (15, 22), (23, 25), (29, 32), (34, 37), (40, 44), (48, 43), (54, 38), (58, 33), (62, 30)])
    allee([(66, 25), (64, 20), (58, 14), (54, 17), (32, 17), (27, 13), (20, 12), (14, 16), (12, 21)], 1.1)
    # cintres d'acier tous les 6 blocs dans la tranchée
    for x in range(29, 58, 7):
        for z in range(3, 24):
            for y in range(F + 1, F + 12):
                if C[y + cave, z, x] and (not C[y + 1 + cave, z, x] or not C[y + cave, z - 1, x] or not C[y + cave, z + 1, x]):
                    v.pose(x, y, z, PG)
    # ------------------------------------------------------------------ chambre du puits : le puits arrive du plafond, échelle contre un pilier de tôle
    wx, wz = 10, 20
    for x in range(wx - 1, wx + 2):
        for z in range(wz - 1, wz + 2):
            for y in range(F + 9, 1):
                v.a[y + cave, z, x] = 0                                  # le volume du labo, au-dessus, apporte le puits
            for y in range(F + 1, F + 9):
                v.pose(x, y, z, "air")
            v.pose(x, F, z, "blue_ice")
    for y in range(F + 1, F + 9):
        v.pose(wx, y, wz + 2, PG); v.pose(wx, y, wz + 1, "d:echelle_givree[facing=north]")
    v.pose(wx, F, wz + 1, TL)
    for x, z, k in ((wx - 2, wz - 1, "e"), (wx - 2, wz, "e"), (wx + 2, wz - 1, "o"), (wx + 2, wz, "o"), (wx - 1, wz - 2, "s"), (wx, wz - 2, "s"), (wx + 1, wz - 2, "s")):
        garde(v, x, F + 1, z, k)
    v.boite(wx, F + 3, wz, wx, F + 8, wz, "chain[axis=y]"); v.pose(wx, F + 2, wz, "d:carottier_glace[facing=south]")
    # ------------------------------------------------------------------ sas et poste de garde (module de panneaux) : 60..72 x 25..35
    v.piece(60, F, 25, 72, F + 5, 35, mur=PB, sol="d:linoleum_gris", plafond="d:plafond_dalles")
    v.boite(60, F + 5, 25, 72, F + 5, 35, "d:plafond_dalles")
    v.murs(60, F + 1, 25, 72, F + 1, 35, PG)
    v.boite(66, F + 1, 26, 66, F + 4, 34, PB)
    v.boite(66, F + 2, 28, 66, F + 3, 29, "glass_pane"); v.boite(66, F + 2, 31, 66, F + 3, 32, "glass_pane")
    v.vide(66, F + 1, 30, 66, F + 2, 30); v.porte(66, F + 1, 30, "d:porte_arctique", "east")
    v.vide(60, F + 1, 30, 60, F + 2, 31); v.porte(60, F + 1, 30, "d:porte_arctique", "west", "right"); v.porte(60, F + 1, 31, "d:porte_arctique", "west", "left")
    v.vide(65, F + 1, 25, 65, F + 2, 25); v.porte(65, F + 1, 25, "d:porte_arctique", "north")
    v.boite(64, F + 1, 24, 66, F + 3, 24, "air")
    # ------------------------------------------------------------------ antichambre et salle à carte rouge
    v.piece(73, F, 23, 86, F + 7, 35, mur=BP, sol="d:sol_technique", plafond=BP)
    v.vide(72, F + 1, 30, 73, F + 2, 31); v.porte(72, F + 1, 30, "b:metal_door", "east", "left"); v.porte(72, F + 1, 31, "b:metal_door", "east", "right")
    v.piece(73, F, 11, 86, F + 7, 23, mur=PB, sol="d:sol_technique", plafond="d:plafond_dalles")
    v.murs(73, F + 1, 11, 86, F + 1, 23, PG); v.murs(73, F + 5, 11, 86, F + 5, 23, PR)
    v.boite(73, F, 23, 86, F + 7, 23, BP)
    for x in (74, 85):                                                   # antichambre : piliers, poutre
        for zz in (28, 33):
            v.boite(x, F + 1, zz, x, F + 6, zz, PG)
    v.boite(74, F + 6, 28, 85, F + 6, 28, PG); v.boite(74, F + 6, 33, 85, F + 6, 33, PG)
    for x in range(74, 86):
        v.pose(x, F, 25, "cyan_concrete"); v.pose(x, F, 26, "cyan_concrete")
    porte_a_carte(v, 80, F, 23, "vault_door", "south")
    # ------------------------------------------------------------------ descente : 19 marches en deux volées, tube de tôle cintré, portail de béton
    x0, x1 = 67, 69
    zp = 36 + 19 + 3                                                     # premier bloc au niveau du sol (y = 0)
    v.vide(x0, F + 1, 35, x1, F + 3, 35)
    v.boite(x0 - 4, -3, zp - 2, x1 + 4, 0, zp + 5, BP)
    v.boite(x0 - 4, 1, zp - 2, x1 + 4, 5, zp + 4, BP); v.vide(x0 - 1, 1, zp, x1 + 1, 4, zp + 4)
    v.boite(x0 - 5, 6, zp - 3, x1 + 5, 6, zp + 5, PG); arete(v, rect(x0 - 5, zp - 3, x1 + 5, zp + 5), 6, "d:panneau_polaire_gris_escalier", "bottom")
    z = 36
    y = F + 1
    for n in range(19):
        if n == 9:
            for k in range(3):
                v.boite(x0 - 1, y - 2, z, x1 + 1, y + 4, z, TB); v.vide(x0, y, z, x1, y + 3, z); v.boite(x0, y - 1, z, x1, y - 1, z, TL)
                z += 1
        v.boite(x0 - 1, y - 1, z, x1 + 1, y + 5, z, PG if n % 4 == 0 else TB)
        v.vide(x0, y + 1, z, x1, y + 4, z)
        for x in range(x0, x1 + 1):
            v.pose(x, y, z, st("d:tole_larmee_escalier", "s"))
        if n % 5 == 2:
            v.pose(x0 + 1, y + 4, z, "d:lampe_urgence")
        z += 1
        y += 1
    v.boite(x0 - 4, 5, zp - 2, x1 + 4, 5, zp - 1, BP)
    v.boite(x0 - 1, 0, zp, x1 + 1, 0, zp + 5, TL)
    v.boite(x0 - 2, 1, zp + 4, x0 - 2, 5, zp + 4, PR); v.boite(x1 + 2, 1, zp + 4, x1 + 2, 5, zp + 4, PR); v.boite(x0 - 2, 5, zp + 4, x1 + 2, 5, zp + 4, PR)
    v.boite(x0 - 1, 1, zp + 3, x0 - 1, 4, zp + 3, TG); v.boite(x1 + 1, 1, zp + 3, x1 + 1, 4, zp + 3, TG)      # vantaux ouverts
    v.entree(x0 + 1, zp + 6, "south")
    v.pose(x0 + 1, 4, zp + 1, "d:lampe_urgence")
    v.pose(x0 - 3, 3, zp + 5, "d:panneau_danger[facing=south]"); v.pose(x1 + 3, 3, zp + 5, "d:extincteur_mural[facing=south]")
    meubler(v, x0, 1, zp, "-1 1 e d:caisse_materiel_polaire ; 3 1 o t4_caisse_radio")
    v.notes["portail"] = [x0 + 1, 0, zp + 5]
    # butte de neige sur le portail
    n1 = bruit(v, (P, L), 5.0)

    def hs(x, zz):
        dx, dz = max(0, abs(x - x0 - 1) - 6), max(0, (zp - 2) - zz)
        devant = max(0, zz - zp - 4)
        r = math.hypot(dx, dz * 0.8) / 11.0
        h = (5.2 + n1[zz, x] * 0.7) * max(0, 1 - r) ** 1.3
        if zz > zp + 3:
            h *= max(0, 1 - devant / 5.0) if abs(x - x0 - 1) > 5 else 0
        if abs(x - x0 - 1) <= 5 and zz > zp + 5:
            return 0
        return h
    for zz in range(max(0, zp - 13), zp + 6):
        for x in range(x0 - 5, x1 + 6):
            if v.lire(x, 6, zz) == 0 and zz < zp - 2:
                h = hs(x, zz)
                for yy in range(1, 14):
                    if yy <= h and v.lire(x, yy, zz) == 0:
                        v.pose(x, yy, zz, NEIGE)
    butte(v, hs)
    neige(v, x0 - 6, zp - 4, x1 + 6, zp + 6, 5, 0.8, 4)
    # ------------------------------------------------------------------ deux cabanes de panneaux dans la tranchée
    for a, coul in ((31, PO), (45, PR)):
        v.piece(a, F, 8, a + 10, F + 5, 14, mur=PB, sol="d:linoleum_gris", plafond="d:plafond_dalles")
        arete(v, rect(a, 8, a + 10, 14), F + 5, "d:panneau_polaire_gris_escalier", "bottom")
        v.murs(a, F + 4, 8, a + 10, F + 4, 14, coul)
        v.boite(a + 2, F + 2, 14, a + 3, F + 3, 14, "glass_pane"); v.boite(a + 7, F + 2, 14, a + 8, F + 3, 14, "glass_pane")
        v.porte(a + 5, F + 1, 14, "d:porte_arctique", "south")
    meubler(v, 31, F + 1, 8, """
        1 1 s t6_etagere_labo ; 3 1 s paillasse_labo ; 5 1 s d:microscope_labo ; 6 1 s t6_frigo_labo ; 7 1 s t6_paillasse_labo ; 9 1 s t6_dewar_azote ; 1 4 e t6_rack_carottes ; 9 3 o paillasse_labo_cassee ; 8 5 n t6_caisse_labo ; 3 3 e tabouret_bar ; 6 4 e papiers_au_sol ; 9 5 o lavabo_colonne""".replace("1 4 e t6_rack_carottes", "1 5 e t6_rack_carottes"))
    meubler(v, 45, F + 1, 8, """
        1 1 s baie_serveurs ; 2 1 s baie_serveurs ; 3 1 s t6_baie_serveurs_ouverte ; 4 1 s baie_serveurs_eteinte ; 6 1 s pupitre_commande ; 8 1 s t6_poste_securite ; 7 2 n chaise_bureau ; 9 4 o t6_classeur_ouvert ; 1 5 n baie_serveurs_tombee ; 3 4 s cables_au_sol ; 8 5 n t5_bureau_metal ; 2 3 s papiers_au_sol""".replace("1 5 n baie_serveurs_tombee", "1 4 n t6_baie_serveurs_tombee"))
    for x in (36, 50):
        v.meuble(x, F + 4, 11, "neon_plafonnier", "south")
    # entre les cabanes et le long de la tranchée : fûts, caisses, chenillette d'intérieur
    meubler(v, 0, F + 1, 0, """
        43 9 s d:fut_gele ; 43 10 s d:fut_gele ; 43 12 s t4_futs ; 29 18 n t5_etagere_polaire ; 33 19 n d:caisse_materiel_polaire ; 38 19 n t5_caisse_nrbc ; 46 19 n touret_cable ; 50 19 n t5_groupe_electrogene ; 53 19 n d:traineau""")
    # ------------------------------------------------------------------ salle du mammouth : la tête et les épaules sont dégagées, le reste est encore pris dans un grand bloc de glace taillé, éclairé par-dessous
    M = mammouth(43, F + 1, 34)
    X0, X1, Z0, Z1, YH = 42, 53, 30, 38, F + 11
    for x in range(X0, X1 + 1):
        for z in range(Z0, Z1 + 1):
            for y in range(F + 1, YH + 1):
                bord = (x == X0) + (z in (Z0, Z1)) + (y == YH)           # arêtes abattues
                if v.lire(x, y, z) == 1 or y == F + 1:
                    v.pose(x, y, z, "air" if bord >= 2 else GLACE)
    for x in range(X0 - 1, X1 + 3):                                      # derrière, le bloc sort de la paroi
        for z in list(range(20, Z0)) + (list(range(Z0, Z1 + 1)) if x > X1 else []):
            for y in range(F + 1, F + 15):
                if v.lire(x, y, z) == 1 or v.nom_de(x, y, z).startswith(COUCHE_NOM):
                    v.pose(x, y, z, "packed_ice")
    for (x, y, z), e in M.items():
        v.pose(x, y, z, e)
    defenses(v, 43, F + 1, 34)
    for x in range(X0, X1 + 1):                                          # socle : tôle, rampe de lumière sous la glace
        for z in range(Z0, Z1 + 1):
            if (x, F + 1, z) not in M:
                v.pose(x, F, z, "sea_lantern" if z in (Z0 + 2, Z1 - 1) and (x - X0) % 3 else TL)
    for x, z, f in ((33, 31, "east"), (32, 37, "east"), (37, 29, "south"), (38, 40, "north")):                       # projecteurs braqués sur la tête
        if v.lire(x, F + 1, z) == 1 or v.nom_de(x, F + 1, z).startswith(COUCHE_NOM):
            v.pose(x, F + 1, z, "d:projecteur[facing=%s,pose=sol]" % f)
    # la fouille : deux mâts de treillis portent les sangles du bloc et les projecteurs ; on tourne librement autour, rien ne cache la bête
    for x in (X0 + 2, X1 - 2):
        h = next((k for k in range(YH + 1, F + 16) if v.lire(x, k, Z1 + 1) > 1), F + 14)
        v.boite(x, F + 1, Z1 + 2, x, min(h, F + 12), Z1 + 2, "d:treillis_acier")
        for z in range(Z0 + 1, Z1 + 2):
            if v.lire(x, YH + 1, z) == 1:
                v.pose(x, YH + 1, z, "chain[axis=z]")
        for y in range(F + 2, YH + 1):
            if v.lire(x, y, Z1 + 1) == 1:
                v.pose(x, y, Z1 + 1, "chain[axis=y]")
    meubler(v, 0, F + 1, 0, """
        31 42 e t5_projecteur_campagne ; 52 45 n t5_projecteur_campagne ; 36 46 n t6_etagere_labo ; 40 48 n t6_capsule_echantillons ; 42 48 n paillasse_labo ; 45 48 n t6_caisse_labo ; 47 47 n t5_etagere_polaire_penchee ; 33 46 e d:caisse_materiel_polaire ; 50 46 n d:traineau ; 38 44 s papiers_au_sol ; 53 44 n t5_caisse_optiques ; 31 38 e t6_mallette_ouverte""")
    meubler(v, 0, F + 1, 0, "38 38 s t6_caisse_labo ; 39 40 s t3_valise_scientifique ; 40 39 s d:caisse_materiel_polaire ; 36 39 s papiers_au_sol")
    for x, z in ((36, 38), (46, 45), (42, 30)):
        yy = max([k for k in range(F + 2, F + 14) if v.lire(x, k, z) == 1] or [0])
        if yy:
            v.pose(x, yy, z, "chain[axis=y]"); v.pose(x, yy - 1, z, "d:lampe_suspendue[taille=grand]")
    for x, z in ((30, 44), (56, 42), (6, 17), (15, 27), (52, 48)):       # cristaux de glace
        if v.lire(x, F + 1, z) == 1 or v.nom_de(x, F + 1, z).startswith("minecraft:snow"):
            v.pose(x, F + 1, z, "d:cristal_bleu[pose=sol,taille=%s]" % ("grand", "moyen")[int(alea.integers(0, 2))])
    # ------------------------------------------------------------------ meubles : puits, sas, antichambre, salle rouge
    meubler(v, 0, F + 1, 0, """
        6 23 e t6_rack_carottes ; 5 20 e pompe_industrielle ; 13 26 n t5_caisse_pieces_blinde ; 14 17 o t5_caisse_fusees ; 9 15 s d:caisse_materiel_polaire ; 8 26 n t4_caisse_genie ; 16 21 o d:treuil_cable
        61 26 s d:armoire_combinaisons ; 62 26 s d:combinaison_nrbc ; 63 26 s d:combinaison_nrbc ; 61 34 n douche_murale ; 62 34 n douche_murale ; 64 34 n t5_kit_decontamination ; 61 28 e t5_casier_militaire_ouvert ; 64 32 o soins5_chariot_soins_renverse ; 62 32 s papiers_au_sol
        67 26 s t5_bureau_militaire ; 68 27 n chaise_bureau ; 71 26 s casier_militaire ; 70 26 s casier_militaire ; 71 28 o t5_armoire_fusils_ouverte ; 71 34 n t4_caisses_munitions ; 70 33 o tableau_liege 1
        76 34 n t5_etagere_militaire ; 80 33 n t5_caisses_militaires_renversees ; 85 30 o pupitre_commande_eteint ; 85 27 o t6_terminal_biometrique ; 83 34 n t5_caisse_nrbc ; 74 26 e armoire_electrique_ouverte ; 77 30 s cables_au_sol
        78 29 s sacs_sable ; 79 29 s sacs_sable ; 80 29 s sacs_sable ; 81 29 o sacs_sable_angle ; 82 31 n chaise_bureau_renversee ; 74 30 e casier_militaire_tombe
        74 12 s t6_coffre_fort_grand ; 76 12 s t6_cage_munitions ; 78 12 s t6_vitrine_arme ; 81 12 s t6_caisse_missiles ; 84 12 s t6_armoire_forte ; 85 14 o t6_etagere_labo ; 85 18 o t6_dewar_azote ; 74 14 e t6_caisse_prototype ; 74 17 e t6_ratelier_mural
        77 16 e d:cuve_specimen ; 77 18 e d:cuve_specimen ; 82 16 o d:cuve_specimen ; 85 20 o etagere_labo_penchee ; 80 17 s t6_conteneur_securise ; 74 20 e baie_serveurs ; 74 21 e baie_serveurs_eteinte ; 78 20 s papiers_au_sol""")
    v.pose(82, F + 1, 18, "d:cuve_specimen[facing=west,cassee=true]")
    v.pose(81, F + 1, 18, "d:flaque_toxique") if v.lire(81, F + 1, 18) == 1 else None
    salle(v, "Laboratoire de glace", (74, F + 1, 12, 85, F + 6, 22))
    for x, zz in ((77, 15), (77, 20), (77, 30)):
        v.meuble(x, F + 6, zz, "neon_plafonnier", "south"); v.meuble(x + 4, F + 6, zz, "neon_plafonnier", "south")
    for x, zz in ((63, 30), (69, 30)):
        v.meuble(x, F + 4, zz, "neon_plafonnier", "south")
    for x, zz in ((23, 25), (30, 33), (58, 32), (63, 19), (20, 12), (36, 17), (50, 17), (12, 24)):
        yy = max([k for k in range(F + 2, F + 11) if v.lire(x, k, zz) == 1] or [0])
        if yy:
            v.pose(x, yy, zz, "d:lampe_urgence")
    hors_circulation(v, 28, -14, 3, 60, -5, 24); hors_circulation(v, 28, -16, 26, 60, -4, 54); hors_circulation(v, 2, -16, 12, 26, -5, 32)
