"""Les quatre voitures de la rame : a (évacuation), b (celle de la cinématique), c (infirmerie de fortune), fourgon (poste et fret)."""
import json
import os
import numpy as np
from atelier import *
import matieres as M, caisse as C, eclairage as E, interieur as I, affaires as A

ICI = os.path.dirname(os.path.abspath(__file__))
COTES = json.load(open(os.path.join(ICI, '../../src/commun/resources/assets/heralisz_utils/train/voitures.json')))
GARES = [g['nom'] for g in json.load(open(os.path.join(ICI, '../../src/commun/resources/assets/heralisz_utils/train/reseau_v4.json')))['gares']]
MORTS, APP_MORTES = (-4.0,), ((3, 1), (-5, -1))
# état des vitres : (côté, baie) -> 1 étoilée, 2 balles, 3 brisée
VITRES = {'voiture_a': {(1, 1): 1, (-1, 4): 2, (1, 5): 2}, 'voiture_b': {(-1, 1): 1, (1, 6): 2, (-1, 5): 3, (1, 0): 1}, 'voiture_c': {(1, 2): 1, (-1, 5): 3, (-1, 0): 2}, 'fourgon': {(1, 0): 2, (-1, 3): 1}}
CONDAMNEES = {'voiture_a': [(-1, 2)], 'voiture_b': [], 'voiture_c': [(-1, 5), (1, 6)], 'fourgon': [(1, 4), (-1, 6), (-1, 1)]}


def nuances(at):
    C.nuances(at); I.nuances(at)
    n = at.nuance
    n('planche', M.bois('Planks005', 0.9, (1.12, 0.96, 0.80)), 256, 32, 128, bande='bords')
    n('flamme', M.uni(M.col(255, 190, 90), 0.05), 16, 16)
    n('poche', M.uni(M.col(206, 200, 182), 0.15), 48, 48)
    n('toile', M.uni(M.col(150, 132, 98), 0.25, 'Fabric066', 0.4, 0.5), 96, 96)


def vitres(m, at, nom):
    m.groupe('verre', VERRE)
    for c in (1, -1):
        for i, f in enumerate(C.FEN):
            e = VITRES[nom].get((c, i), 0); g = (i * 2 + (c > 0)) % 3 if e == 0 else 3 + e
            iv = at.ilot(1.4, 1.3, M.verre, 'sans', cle='verre_%d' % g, graine=g, etat=e, dens=96)
            q = [(f - .7, C.FY0), (f + .7, C.FY0), (f + .7, C.FY1), (f - .7, C.FY1)]
            m.quad([(x, y, 2.12 * c) for x, y in q], il=iv, st=[(x - f + .7, C.FY1 - y) for x, y in q])


def enseignes(m, at):
    """Plaques émaillées, plan de la ligne."""
    def pl(cle, L, H, mat, x, y, z, sens, axe='x'):
        il = at.ilot(L, H, mat, 'dedans', cle=cle, dens=176 if L < 0.7 else 144)
        if axe == 'x':                                                           # sur une paroi en travers, face vers sens·x
            q = [(x, y, z + L / 2 * sens), (x, y, z - L / 2 * sens), (x, y + H, z - L / 2 * sens), (x, y + H, z + L / 2 * sens)]
        else: q = [(x - L / 2 * sens, y, z), (x + L / 2 * sens, y, z), (x + L / 2 * sens, y + H, z), (x - L / 2 * sens, y + H, z)]
        m.quad(q, il=il, st=[(0, H), (L, H), (L, 0), (0, 0)], ombre=False)
    creme, rouge, vert = M.col(232, 226, 206), M.col(150, 26, 26), M.col(28, 92, 58)
    for s in (1, -1):
        pl('plan_ligne', 1.02, 0.66, M.affiche_plan(GARES), s * (7.33 + 0.006), 2.42, 1.38, s)
        for z, v, sl, ge in ((1.42, 'VALMONT', 'SON LAC, SES SOURCES, SON AIR PUR', 'lac'), (-1.42, 'PORT-MARGOT', 'LA MER AU BOUT DE LA LIGNE', 'mer')):
            pl('affiche_' + ge, 0.58, 0.84, M.affiche(v, sl, ge), s * (7.27 - 0.007), 2.16, z, -s)
        pl('defense_fumer', 0.52, 0.13, M.plaque(creme, rouge, [('DÉFENSE DE FUMER', 0.5, 0.5, 0.44)], rouge), s * (7.27 - 0.006), 3.22, 1.42, -s)
        pl('sortie', 0.62, 0.15, M.plaque(vert, creme, [('SORTIE DE SECOURS', 0.5, 0.5, 0.42)], creme), s * (7.27 - 0.006), 3.99, 0.0, -s)
        pl('pencher', 0.62, 0.10, M.plaque(creme, M.col(40, 36, 34), [('NE PAS SE PENCHER AU DEHORS', 0.5, 0.5, 0.42)], None, 0.15), s * 0.0 + (2 if s > 0 else -4), 3.44, s * 2.062, -s, 'z')


def sieges(m, at, creves=()):
    for c in (1, -1):
        for x in range(-7, 8, 2): I.banquette(m, at, x, c, x > -7, x < 7)
        for f in C.FEN: I.tablette(m, f, c)


def coquille(at, nom):
    """Tout ce que les quatre voitures ont en commun."""
    m = Modele(at, nom)
    m.groupe('caisse')
    C.flancs(m, at); C.toiture(m, at); C.bouts(m, at); C.dessous(m, at)
    vitres(m, at, nom)
    m.groupe('interieur', INTERIEUR)
    I.murs(m, at, cle='paroi', morts=APP_MORTES); I.plafond(m, at, -7.27, 7.27, 'plafond', MORTS)
    I.cloison(m, at, 7.27, -1, 'cloison'); I.cloison(m, at, -7.27, 1, 'cloison')
    for s in (1, -1): I.vestibule(m, at, s)
    I.poele(m); enseignes(m, at)
    I.lampes(m, MORTS, APP_MORTES)
    C.soufflets(m, at)
    for n in range(4): C.porte_laterale(m, at, n)
    for n, x in ((100, 11.07), (101, -11.07), (104, 7.3), (105, -7.3)): C.porte_double(m, at, n, x, dedans=n >= 104)
    C.feux_arriere(m)
    m.groupe('interieur', INTERIEUR)
    return m


def affaires(m, at, nom):
    m.affaires = True
    P = C.PLANCHER; r = np.random.default_rng(3)
    for c, i in CONDAMNEES[nom]: A.planches(m, C.FEN[i], c, 3 if i % 2 else 4, i)
    if nom != 'fourgon':
        # bagages des filets
        jeux = {'voiture_a': [(-6.2, 1, 'brun', 0), (-5.4, 1, 'bordeaux', 4), (-1.4, 1, 'vert', -3), (3.3, 1, 'sable', 5), (4.2, 1, 'noir', 0), (-4.5, -1, 'noir', 0), (0.4, -1, 'brun', 6), (1.2, -1, 'sable', -4), (5.7, -1, 'vert', 0)],
                'voiture_b': [(-5.2, 1, 'sable', 0), (0.1, 1, 'brun', 4), (4.6, 1, 'vert', -4), (-3.0, -1, 'bordeaux', 0), (-2.2, -1, 'noir', 5), (3.9, -1, 'brun', 0)],
                'voiture_c': [(-4.8, 1, 'noir', 0), (2.6, 1, 'brun', 4), (-1.2, -1, 'vert', 0)]}[nom]
        for x, c, k, a in jeux: A.valise(m, at, x, 3.56, 1.80 * c, k, a + (180 if c > 0 else 0))
    if nom == 'voiture_a':
        A.valise(m, at, -3.35, P + 0.02, 0.90, 'brun', 24); A.valise(m, at, -3.30, P + 0.225, 0.92, 'vert', 12, (0.54, 0.17, 0.36))
        A.valise_ouverte(m, at, 1.55, P + 0.01, -0.80, 'sable', 200)
        A.valise(m, at, 4.55, P + 0.465, 1.62, 'bordeaux', 86); A.papiers(m, at, 0.6, -0.1, 14, 0.9, graine=1); A.papiers(m, at, -4.8, 0.2, 8, 0.6, graine=2); A.papiers(m, at, 5.2, 0.0, 9, 0.7, graine=5)
        A.couverture(m, at, -1, -1, -1, M.col(112, 40, 38), cle='couv_rouge'); A.valise(m, at, 6.5, P + 0.02, -0.86, 'noir', 80, debout=True)
    elif nom == 'voiture_b':
        A.papiers(m, at, -2.4, 0.1, 9, 0.7, graine=3); A.papiers(m, at, 4.4, -0.2, 8, 0.6, graine=4); A.valise_ouverte(m, at, -0.62, P + 0.01, 0.84, 'brun', 160)
        for cle, L, H, x, z, lac, g, fo in (('sang_b1', 0.95, 0.62, 5.6, -0.50, 20, 12, None), ('sang_b2', 1.9, 0.34, 6.4, 0.05, -8, 13, 'trainee')):
            il = at.ilot(L, H, M.sang, 'dedans', cle=cle, dens=112, graine=g, forme=fo); A.pose(m, x, P + 0.012, z, lac); m.quad([(-L / 2, 0, H / 2), (L / 2, 0, H / 2), (L / 2, 0, -H / 2), (-L / 2, 0, -H / 2)], il=il, st=[(0, H), (L, H), (L, 0), (0, 0)], ombre=False); m.oter()
        il = at.ilot(0.42, 0.55, M.mains, 'dedans', cle='mains_b', dens=144, graine=6); m.quad([(7.262, 2.05, 1.02), (7.262, 2.05, 1.44), (7.262, 2.60, 1.44), (7.262, 2.60, 1.02)][::1], il=il, st=[(0, .55), (.42, .55), (.42, 0), (0, 0)], ombre=False)
        A.couverture(m, at, 5, 1, -1, M.col(74, 88, 104), cle='couv_bleue'); A.valise(m, at, -5.55, P + 0.465, -1.62, 'bordeaux', 92)
        A.valise(m, at, 3.4, P + 0.02, -0.88, 'brun', 8, debout=True); A.lanterne(m, -4.0, 1.91, 1.78)
    elif nom == 'voiture_c':
        for x, c, s, sg in ((-3, 1, 1, True), (-1, 1, -1, True), (3, -1, 1, False), (5, -1, -1, True), (1, 1, 1, False)): A.couverture(m, at, x, c, s, sang=sg, cle='drap_sang' if sg else 'drap')
        il = {k: at.ilot(0.5, 0.3, M.boite_soin, cle='soin', instance=True, dens=80) for k in 'dfc'}
        for x, z, a in ((-0.7, 0.92, 10), (2.5, -0.90, -14), (2.45, -0.88, 6)):
            A.pose(m, x, P + (0.30 if a == 6 else 0), z, a); A.paves(m, 0.52, 0.30, 0.36, il); m.oter()
        for x, c in ((-2.0, 1), (4.0, -1)):                                      # poches de perfusion pendues au filet
            m.tube([(x, 3.54, 1.6 * c), (x, 3.38, 1.6 * c)], 0.005, 'noir_i', 3); m.boite(x - 0.07, 3.14, min(1.585 * c, 1.615 * c), x + 0.07, 3.38, max(1.585 * c, 1.615 * c), 'poche')
            m.tube([(x, 3.14, 1.6 * c), (x + 0.05, 2.6, 1.62 * c), (x - 0.1, 2.0, 1.66 * c)], 0.005, 'poche', 3)
        A.papiers(m, at, 0.8, 0.1, 6, 0.6, graine=7)
        for f, c in ((0, 1), (2, -1)): m.tour((f + 0.12, 1.905, 1.75 * c), (0, 1, 0), [(0, 0), (0.05, 0), (0.05, 0.07), (0.02, 0.07), (0, 0.065)], 'poche', 8)
    m.affaires = False


def fourgon(m, at):
    """Caisses exactement aux places des collisions (voitures.json) ; grilles aux fenêtres ; sacs postaux."""
    m.affaires = True; P = C.PLANCHER; r = np.random.default_rng(11); mots = ['FRAGILE', 'POSTE', 'HAUT', 'ARMÉE', 'FRAGILE']
    for k, (x0, z0, x1, z1) in enumerate(COTES['voitures']['fourgon']['obstacles']):
        if abs((z0 + z1) / 2) < 0.6:                                             # pile arrimée du plancher au plafond
            y = P
            for i, h in enumerate((0.95, 0.85, 0.80)):
                A.caisse_b(m, at, x0 + 0.03 * i, z0 + 0.02 * i, x1 - 0.04 * i, z1 - 0.03 * i, y, y + h, mots[(k + i) % 5]); y += h
            for x in (x0 + 0.04, x1 - 0.10):
                for z in (z0 - 0.02, z1 - 0.04): m.boite(x, P, z, x + 0.06, 4.80, z + 0.06, 'planche', sans='yY')
        else:
            h = [0.78, 0.70, 0.92, 0.62][k % 4]; car = k % 3 == 1
            A.caisse_b(m, at, x0, z0, x1, z1, P, P + h, mots[k % 5], car)
            if k % 5 != 4:
                d = 0.05 + 0.10 * r.random(); a, b = (x0 + d, x1 - 0.02) if r.random() < 0.5 else (x0 + 0.02, x1 - d)
                A.caisse_b(m, at, a, z0 + (0.02 if z0 < 0 else d), b, z1 - (d if z0 < 0 else 0.02), P + h, min(2.6, P + h + 0.62), mots[(k + 2) % 5], not car)
    for x, z, s in ((-0.1, 1.72, 1.0), (4.75, -1.62, 1.1), (7.0, 1.6, 0.9), (4.0, -1.70, 0.9)):      # sacs postaux
        m.tour((x, P, z), (0.05, 1, 0.04), [(0.0, 0), (0.24 * s, 0.02), (0.29 * s, 0.16 * s), (0.27 * s, 0.36 * s), (0.17 * s, 0.52 * s), (0.07 * s, 0.58 * s), (0.10 * s, 0.66 * s), (0, 0.64 * s)], 'toile', 9)
    for c in (1, -1):
        for f in C.FEN:
            for q in np.arange(-0.6, 0.61, 0.2): m.boite(f + q - 0.008, 2.09, min(2.03 * c, 2.046 * c), f + q + 0.008, 3.35, max(2.03 * c, 2.046 * c), 'noir_i', sans='yY' + ('Z' if c > 0 else 'z'))
            for y in (2.35, 2.72, 3.10): m.boite(f - 0.72, y - 0.012, min(2.02 * c, 2.032 * c), f + 0.72, y + 0.012, max(2.02 * c, 2.032 * c), 'noir_i', sans='xX' + ('Z' if c > 0 else 'z'))
    A.papiers(m, at, 0.9, 0.0, 12, 0.9, graine=9); A.papiers(m, at, -4.6, 0.1, 7, 0.6, graine=8)
    m.affaires = False


def eclairer(m, lampes, **k):
    tout, vide = Scene(m.ombres()), Scene(m.ombres(False))
    for ecl, sc in ((m.ecl, tout), (m.ecl_vide, vide)):
        ecl.update(dehors=E.dehors(sc), dedans=E.dedans(sc, lampes, **k), objet=E.dehors(sc, portee=0.4, sol=-99, mini=0.55))


def construire(quoi=('voiture_a', 'voiture_b', 'voiture_c', 'fourgon')):
    at = Atelier('voiture', 2048, 1536, 64, finesse=0.93)
    nuances(at)
    ms = {}
    for nom in quoi:
        m = coquille(at, nom); ms[nom] = m
        I.plancher(m, at, -7.27, 7.27, 'sol' if nom != 'fourgon' else 'sol_n', tapis=nom != 'fourgon', dens=112 if nom != 'fourgon' else 64)
        if nom != 'fourgon':
            sieges(m, at); I.filets(m, -6.98, 6.98)
            for c in (1, -1):
                for i, f in enumerate(C.FEN):
                    if (c, i) in CONDAMNEES[nom]: continue
                    cotes = {'voiture_a': [(1, -1), (1, -1), (1,), (1, -1)], 'voiture_b': [(1, -1), (1, -1), (1, -1), (1, -1)], 'voiture_c': [(1, -1), (-1,), (1, -1)]}[nom]
                    I.rideaux(m, at, f, c, cotes[(i + (c > 0)) % len(cotes)])
            affaires(m, at, nom)
        else:
            m.affaires = True
            for c, i in CONDAMNEES[nom]: A.planches(m, C.FEN[i], c, 3, i)
            m.affaires = False
            fourgon(m, at)
        L = I.lampes_de(MORTS, APP_MORTES)
        if nom == 'voiture_b': L.append((-4.0, 2.05, 1.78, 0.05, 2.6, 0.75, 0.42, 0.14))
        eclairer(m, L, expo=1.25)
    return at, ms
