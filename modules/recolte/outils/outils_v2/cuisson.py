#!/usr/bin/env python3
"""Photographie le modèle détaillé d'un outil (fin.py) sur les facettes du jeu (trois_outils.py), dans Blender : vraies matières
(photos CC0 d'ambientCG), relief, creux, masques d'usure. La lumière est posée ensuite, d'un coup pour les trois outils (lumiere.py).
Rien n'est dessiné à la main. Mode d'emploi : refaire.py.

    FILS=2 <python avec Blender> cuisson.py hache [--brouillon] [--echelle 3] [--echantillons 10]

écrit <dossier de travail>/cuit/<outil>.npz : couleur nue, normales, creux et masques, 2 ou 3 fois plus fins que la texture."""
import argparse
import math
import os
import sys
import time
from pathlib import Path

import bpy  # avant mathutils
import numpy as np

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
sys.dont_write_bytecode = True
import fin  # noqa: E402
import formes as F  # noqa: E402
import trois_outils as T  # noqa: E402

from matieres import TRAVAIL  # noqa: E402

CUIT = TRAVAIL / "cuit"


# =============================================================================================== aide aux matières (repris de l'atelier des bases)

def srgb(*c):
    def f(v):
        v = v / 255.0
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    return tuple(f(v) for v in c)


def hexa(h):
    h = h.lstrip("#")
    return srgb(*(int(h[i:i + 2], 16) for i in (0, 2, 4)))


REGISTRE = []          # (graphe, masques rouge, vert, bleu) de chaque matière, pour la photo des masques


class Graphe:
    def __init__(self, nom):
        m = self.m = bpy.data.materials.new(nom)
        m.use_nodes = True
        self.n, self.l = m.node_tree.nodes, m.node_tree.links
        self.p = self.n["Principled BSDF"]

    def __call__(self, type_, entrees=None, sortie=0, **attrs):
        n = self.n.new("ShaderNode" + type_)
        for k, v in attrs.items():
            setattr(n, k, v)
        for k, v in (entrees or {}).items():
            self.lier(v, n.inputs[k])
        return n.outputs[sortie] if sortie is not None else n

    def lier(self, v, entree):
        if isinstance(v, bpy.types.NodeSocket):
            self.l.new(v, entree)
        elif isinstance(v, (tuple, list)) and len(v) == 3 and entree.type == "RGBA":
            entree.default_value = (*v, 1)
        else:
            entree.default_value = v

    def m2(self, op, a, b=0.0, c=None, borne=False):
        e = {0: a, 1: b}
        if c is not None:
            e[2] = c
        return self("Math", e, operation=op, use_clamp=borne)

    def plus(self, a, b, borne=False):
        return self.m2("ADD", a, b, borne=borne)

    def moins(self, a, b, borne=False):
        return self.m2("SUBTRACT", a, b, borne=borne)

    def fois(self, a, b, borne=False):
        return self.m2("MULTIPLY", a, b, borne=borne)

    def maxi(self, a, b):
        return self.m2("MAXIMUM", a, b)

    def inv(self, a):
        return self.m2("SUBTRACT", 1.0, a, borne=True)

    def plage(self, v, a0, a1, b0=0.0, b1=1.0, doux=True):
        return self("MapRange", {0: v, 1: a0, 2: a1, 3: b0, 4: b1}, clamp=True, interpolation_type="SMOOTHSTEP" if doux else "LINEAR")

    def melange(self, a, b, f, mode="MIX"):
        n = self.n.new("ShaderNodeMix")
        n.data_type = "RGBA"
        n.blend_type = mode
        n.clamp_factor = True
        self.lier(f, n.inputs[0])
        self.lier(a, n.inputs[6])
        self.lier(b, n.inputs[7])
        return n.outputs[2]

    def gris(self, c):
        return self("RGBToBW", {0: c})

    def teinte(self, c, sat=1.0, val=1.0, hue=0.5):
        return self("HueSaturation", {"Hue": hue, "Saturation": sat, "Value": val, "Color": c})

    def rampe(self, v, *arrets):
        r = self.n.new("ShaderNodeValToRGB")
        e = r.color_ramp.elements
        e[0].position, e[0].color = arrets[0][0], (*arrets[0][1], 1)
        e[1].position, e[1].color = arrets[-1][0], (*arrets[-1][1], 1)
        for p, c in arrets[1:-1]:
            q = e.new(p)
            q.color = (*c, 1)
        self.lier(v, r.inputs[0])
        return r.outputs[0]

    def attribut(self, nom):
        return self("Attribute", {}, sortie=None, attribute_name=nom, attribute_type="GEOMETRY").outputs["Fac"]

    def uv(self, taille, dec=(0, 0)):
        """Coordonnées de matière ; taille : mm par répétition (u, v)."""
        co = self("TexCoord", sortie=None).outputs["UV"]
        return self("Mapping", {0: co, "Scale": (1.0 / taille[0], 1.0 / taille[1], 1), "Location": (*dec, 0)})

    def image(self, matiere, suffixe, uv):
        f = next(iter(sorted((TRAVAIL / "matieres" / matiere).glob(f"*_{suffixe}.jpg"))), None)
        if f is None:
            raise SystemExit(f"matière absente : {matiere} {suffixe} (lancer matieres.py)")
        t = self.n.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(str(f), check_existing=True)
        if suffixe != "Color":
            t.image.colorspace_settings.name = "Non-Color"
        self.lier(uv, t.inputs[0])
        return t.outputs[0]

    def position(self):
        return self("NewGeometry", sortie=None).outputs["Position"]

    def bruit(self, taille, detail=4.0, rug=0.55, etire=None, graine=0.0, uv=None):
        v = self.position() if uv is None else uv
        e = etire or (1, 1, 1)
        v = self("Mapping", {0: v, "Scale": tuple(1.0 / (taille * k) for k in e), "Location": (graine * 3.1, graine * 1.7, graine)})
        return self("TexNoise", {"Vector": v, "Scale": 1.0, "Detail": detail, "Roughness": rug})

    def matiere_uv(self):
        return self("TexCoord", sortie=None).outputs["UV"]

    def aretes(self, rayon=1.2, debut=0.01, fin_=0.14, irregulier=0.6, taille=4.0):
        bv = self("Bevel", {"Radius": rayon}, samples=3)
        g = self("NewGeometry", sortie=None).outputs["Normal"]
        d = self("VectorMath", {0: bv, 1: g}, operation="DOT_PRODUCT", sortie=None).outputs["Value"]
        a = self.m2("SUBTRACT", 1.0, d)
        if irregulier:
            a = self.fois(a, self.plage(self.bruit(taille, 4, 0.6), 0.35, 0.65, 1 - irregulier, 1.0))
        return self.plage(a, debut, fin_)

    def creux(self, distance=5.0, bas=0.35, haut=0.95):
        ao = self("AmbientOcclusion", {"Distance": distance}, sortie=None, samples=3).outputs["AO"]
        return self.plage(ao, bas, haut, 1.0, 0.0, doux=False)

    def relief(self, hauteur, force=0.5, distance=0.4, normale=None):
        e = {"Strength": force, "Distance": distance, "Height": hauteur}
        if normale is not None:
            e["Normal"] = normale
        return self("Bump", e)

    def finir(self, couleur, rug=0.6, metal=0.0, normale=None, brillant=None, vernis=None, masque=(0.0, 0.0, 0.0)):
        """masque : (meulé, arête ou bord éclairci, genre : 1 acier, 0.5 laiton, 0.25 composite, 0 le reste)."""
        REGISTRE.append((self, *masque))
        self.lier(couleur, self.p.inputs["Base Color"])
        self.lier(rug, self.p.inputs["Roughness"])
        self.lier(metal, self.p.inputs["Metallic"])
        if normale is not None:
            self.lier(normale, self.p.inputs["Normal"])
        if brillant is not None:
            self.lier(brillant, self.p.inputs["Specular IOR Level"])
        if vernis is not None:
            self.p.inputs["Coat Weight"].default_value = vernis
            self.p.inputs["Coat Roughness"].default_value = 0.35
        return self.m


# =============================================================================================== matières des outils

def acier_forge(nom, sombre="#3C4249", clair="#646C76", arete="#C8D0D8", rouille=0.5, martele=1.0, use=1.0, meule=("#98A2AD", "#EEF2F6"), metal=0.40, tete=None,
                graine=0.0):
    """Acier forgé sombre (calamine), coups de marteau, points de rouille ; là où le masque « affute » vaut 1 : acier meulé clair, stries
    de meule en travers du fil."""
    g = Graphe(nom)
    ph = g.gris(g.image("Metal021", "Color", g.uv((95.0, 95.0), (graine, graine * 0.7))))
    v = g.plus(g.fois(g.plage(ph, 0.10, 0.42, doux=False), 0.55), g.fois(g.bruit(22.0, 6, 0.62, graine=3 + graine), 0.5))
    c = g.rampe(v, (0.25, hexa(sombre)), (0.78, hexa(clair)))
    # coups de marteau : cuvettes douces
    vo = g("TexVoronoi", {"Vector": g("Mapping", {0: g.position(), "Scale": (1 / 11.0, 1 / 11.0, 1 / 14.0), "Location": (graine, 1.3, 0.4)}), "Scale": 1.0, "Smoothness": 0.55}, feature="SMOOTH_F1")
    cuv = g.plage(vo, 0.05, 0.75, 0.0, 1.0)
    # piqûres
    pq = g.plage(g.bruit(2.6, 3, 0.6, graine=9), 0.64, 0.72)
    c = g.melange(c, hexa("#17191C"), g.fois(pq, 0.55))
    if rouille:
        r = g.melange(g.teinte(g.image("Rust009", "Color", g.uv((60.0, 60.0), (0.3, 0.1))), 0.95, 0.85), hexa("#8E4E22"), 0.45)
        z = g.fois(g.plage(g.bruit(26.0, 6, 0.70, graine=7 + graine), 0.60 - 0.05 * rouille, 0.74 - 0.05 * rouille), 0.80)
        z = g.maxi(z, g.fois(g.plage(g.creux(9.0, 0.20, 0.90), 0.25, 0.90), g.fois(g.plage(g.bruit(7.0, 5, 0.65, graine=4), 0.36, 0.60), 1.1 * rouille)))
        c = g.melange(c, r, g.fois(z, 0.70))
    c = g.melange(c, hexa("#121314"), g.fois(g.creux(7.0, 0.25, 0.9), 0.70))
    # arêtes usées : posées par lumiere.py, à partir de ce masque
    ar = g.fois(g.attribut("arete"), g.plage(g.bruit(9.0, 5, 0.62, graine=21), 0.30, 0.64, 0.25, 1.0))
    # meulage
    aff = g.attribut("affute")
    fil = g.attribut("fil")
    usu = g.bruit(3.2, 5, 0.66, etire=(5.0, 1, 1), graine=11, uv=g.matiere_uv())
    bord = g.plage(g.plus(aff, g.fois(g.moins(usu, 0.5), 0.75)), 0.20, 0.80)
    stries = g.bruit(1.7, 4, 0.7, etire=(16, 1, 1), graine=2, uv=g.matiere_uv())
    larges = g.bruit(9.0, 3, 0.5, etire=(3.0, 1, 1), graine=5, uv=g.matiere_uv())
    p = g.rampe(g.plus(g.fois(g.plage(stries, 0.30, 0.70, doux=False), 0.55), g.fois(g.plage(larges, 0.32, 0.68, doux=False), 0.45)), (0.10, hexa(meule[0])), (0.90, hexa(meule[1])))
    p = g.melange(p, hexa("#77808B"), g.fois(g.plage(fil, 0.0, 0.55, 1.0, 0.0), 0.62))           # plus sombre près de la forge
    p = g.melange(p, hexa("#FAFCFE"), g.fois(g.plage(fil, 0.74, 0.90), 0.90))                      # fil : meulé une dernière fois
    eb = g.fois(g.plage(fil, 0.72, 0.98), g.plage(g.bruit(3.4, 3, 0.6, graine=17), 0.60, 0.66))       # petits éclats du fil
    p = g.melange(p, hexa("#7E868E"), g.fois(eb, 0.7))
    c = g.melange(c, p, bord)
    ruga = g.plage(bord, 0, 1, 0.46, 0.33, doux=False)
    h = g.plus(g.fois(cuv, 0.75 * martele), g.fois(pq, -0.5))
    h = g.plus(g.fois(h, g.inv(bord)), g.fois(stries, g.fois(bord, 0.25)))
    n = g.relief(h, 0.80, 1.1)
    return g.finir(c, ruga, g.plage(bord, 0, 1, metal, 0.72, doux=False), n, 0.5, masque=(bord, ar, 1.0))


def bois(nom, sombre="#80502A", milieu="#C68C50", clair="#F0C488", photo="Wood049", crasse=0.42, sale=(40.0, 330.0), haut=None, graine=0.0, vernis=0.35):
    """Bois de manche : fil d'une vraie planche, teinté ; plus foncé là où les mains passent, poli par l'usage."""
    g = Graphe(nom)
    ph = g.gris(g.image(photo, "Color", g.uv((230.0, 130.0), (0.12 + graine, 0.3))))
    lg = g.bruit(7.0, 5, 0.62, etire=(26, 1, 1), graine=1 + graine, uv=g.matiere_uv())
    v = g.plus(g.fois(g.plage(ph, 0.10, 0.34, doux=False), 0.62), g.fois(g.plage(lg, 0.30, 0.70, doux=False), 0.42))
    c = g.rampe(v, (0.14, hexa(sombre)), (0.52, hexa(milieu)), (0.92, hexa(clair)))
    veine = g.plage(g.bruit(4.2, 3, 0.5, etire=(40, 1, 1), graine=6 + graine, uv=g.matiere_uv()), 0.60, 0.69)
    c = g.melange(c, hexa(sombre), g.fois(veine, 0.62))
    y = g("SeparateXYZ", {0: g.position()}, sortie=None).outputs[1]
    main = g.fois(g.plage(y, sale[0], sale[1], 1.0, 0.0), g.plage(g.bruit(26.0, 5, 0.6, etire=(1, 2.5, 1), graine=2), 0.28, 0.66))
    c = g.melange(c, hexa("#2B1A0D"), g.fois(main, crasse))
    if haut:
        t = g.fois(g.plage(y, haut[0], haut[1]), g.plage(g.bruit(12.0, 5, 0.65, etire=(1, 3, 1), graine=8), 0.25, 0.62))
        c = g.melange(c, hexa("#3A2412"), g.fois(t, 0.38))
    c = g.melange(c, hexa("#1C110A"), g.fois(g.creux(8.0, 0.25, 0.9), 0.75))
    c = g.melange(c, g.teinte(c, 0.85, 1.6), g.fois(g.aretes(1.6, 0.01, 0.12, 0.5, 8.0), 0.55))
    n = g.relief(g.plus(ph, g.fois(veine, -0.35)), 0.35, 0.5)
    return g.finir(c, 0.42, 0.0, n, 0.5, vernis)


def bout_bois(nom, sombre="#8A5B30", clair="#CDA06A", pas=2.6):
    """Bois de bout : cernes serrés."""
    g = Graphe(nom)
    p = g("SeparateXYZ", {0: g.matiere_uv()}, sortie=None).outputs
    d = g.plus(g.fois(p[1], 1.0), g.fois(g.m2("SINE", g.fois(p[0], 0.13)), 2.2))
    d = g.plus(d, g.fois(g.bruit(9.0, 3, 0.5), 5.0))
    r = g.plage(g.m2("SINE", g.fois(d, 2 * math.pi / pas)), -0.7, 0.9)
    c = g.melange(hexa(clair), hexa(sombre), r)
    c = g.melange(c, hexa("#4A2E18"), g.fois(g.plage(g.bruit(6.0, 5, 0.65), 0.45, 0.70), 0.45))
    c = g.melange(c, hexa("#1C110A"), g.fois(g.creux(4.0), 0.8))
    return g.finir(c, 0.7, 0.0, g.relief(r, 0.25, 0.3), 0.3)


def ruban_noir(nom):
    """Ruban de toile noire : chaque tour un peu différent, bord recouvrant éclairci, poussière dans les creux."""
    g = Graphe(nom)
    t = g.attribut("tour")
    h = g("TexWhiteNoise", {"W": t}, noise_dimensions="1D")
    c = g.teinte(g.melange(hexa("#2E2E30"), (1, 1, 1), 0.0), 1.0, g.plage(h, 0, 1, 0.80, 1.35, doux=False))
    c = g.teinte(c, 1.0, g.plage(g.bruit(5.0, 5, 0.65), 0.3, 0.7, 0.78, 1.28, doux=False))
    c = g.melange(c, hexa("#98999B"), g.fois(g.attribut("bord"), g.plage(g.bruit(4.0, 4, 0.6, graine=3), 0.30, 0.62, 0.35, 0.95)))
    c = g.melange(c, hexa("#08090A"), g.fois(g.attribut("dessous"), 0.85))
    us = g.plage(g.bruit(13.0, 5, 0.65, graine=5), 0.55, 0.72)
    c = g.melange(c, hexa("#5C574F"), g.fois(us, 0.35))
    tr = g("TexWave", {"Vector": g.matiere_uv(), "Scale": 0.42, "Distortion": 0.4}, wave_type="BANDS", bands_direction="DIAGONAL")
    return g.finir(c, 0.50, 0.0, g.relief(g.plus(g.fois(tr, 0.25), g.bruit(2.2, 3, 0.6)), 0.35, 0.35), 0.45)


def tissu_kaki(nom):
    """Bande de tissu kaki : trame, plis, bords effilochés, terre."""
    g = Graphe(nom)
    t = g.attribut("tour")
    h = g("TexWhiteNoise", {"W": t}, noise_dimensions="1D")
    ph = g.gris(g.image("Fabric030", "Color", g.uv((46.0, 46.0))))
    c = g.rampe(g.plus(g.fois(g.plage(ph, 0.15, 0.75, doux=False), 0.45), g.fois(g.plage(g.bruit(9.0, 5, 0.62), 0.3, 0.7, doux=False), 0.55)),
                (0.12, hexa("#4A5230")), (0.55, hexa("#73804A")), (0.95, hexa("#A0AA6C")))
    c = g.teinte(c, 1.0, g.plage(h, 0, 1, 0.82, 1.18, doux=False))
    c = g.melange(c, hexa("#A9AD7C"), g.fois(g.attribut("bord"), g.plage(g.bruit(2.6, 4, 0.7, graine=3), 0.38, 0.60, 0.10, 0.85)))
    c = g.melange(c, hexa("#1C1E11"), g.fois(g.attribut("dessous"), 0.80))
    c = g.melange(c, hexa("#54402A"), g.fois(g.plage(g.bruit(17.0, 5, 0.65, graine=5), 0.52, 0.72), 0.42))
    pl = g.bruit(6.0, 3, 0.55, etire=(1, 4, 1), graine=8, uv=g.matiere_uv())
    return g.finir(c, 0.85, 0.0, g.relief(g.plus(g.fois(ph, 0.5), pl), 0.6, 0.7), 0.2)


def composite(nom, graine=0.0):
    """Composite noir satiné : longues fibres à peine visibles, arêtes un peu éclaircies, fines rayures d'usage."""
    g = Graphe(nom)
    v = g.plus(g.fois(g.bruit(3.0, 4, 0.6, etire=(30, 1, 1), graine=3 + graine, uv=g.matiere_uv()), 0.6), g.fois(g.bruit(34.0, 4, 0.6, etire=(1, 2.5, 1), graine=graine), 0.4))
    c = g.rampe(v, (0.30, hexa("#1B1D21")), (0.52, hexa("#2A2D33")), (0.74, hexa("#3D424A")))
    ra = g.plage(g.bruit(2.4, 3, 0.6, etire=(22, 1, 1), graine=4, uv=g.matiere_uv()), 0.68, 0.73)
    c = g.melange(c, hexa("#7A818B"), g.fois(ra, 0.40))
    c = g.melange(c, hexa("#050506"), g.fois(g.creux(7.0, 0.25, 0.9), 0.8))
    return g.finir(c, 0.36, 0.0, None, 0.55, 0.6, masque=(0.0, 0.0, 0.25))


def laiton(nom):
    """Laiton patiné : poli là où on le touche, brun dans les creux."""
    g = Graphe(nom)
    v = g.plus(g.fois(g.bruit(16.0, 4, 0.55), 0.55), g.fois(g.bruit(2.2, 3, 0.55, etire=(1, 14, 1), graine=3), 0.45))
    c = g.rampe(v, (0.30, hexa("#B07C2C")), (0.52, hexa("#DDAE4E")), (0.74, hexa("#F3D388")))
    c = g.melange(c, hexa("#6A4A1A"), g.fois(g.plage(g.bruit(11.0, 5, 0.62, graine=6), 0.60, 0.74), 0.40))
    c = g.melange(c, hexa("#2A1B08"), g.fois(g.creux(4.0, 0.30, 0.9), 0.80))
    c = g.melange(c, hexa("#FFEDB8"), g.fois(g.aretes(1.0, 0.01, 0.12, 0.25, 6.0), 0.75))
    return g.finir(c, 0.30, 0.62, None, 0.5, masque=(0.0, 0.0, 0.5))


def paracorde(nom):
    """Paracorde noire ; un brin sur trois tissé d'or."""
    g = Graphe(nom)
    t = g.attribut("tour")
    s = g.attribut("travers")
    p = g("SeparateXYZ", {0: g.matiere_uv()}, sortie=None).outputs
    f = g.m2("FRACT", g.fois(g.plus(t, 300.0), 1 / 3.0))
    brin = g.plage(g("Math", {0: g.moins(f, 0.3333)}, operation="ABSOLUTE"), 0.10, 0.20, 1.0, 0.0)
    mail = g.plage(g.m2("SINE", g.plus(g.fois(p[1], 2 * math.pi / 6.0), g.fois(s, 5.5))), -0.05, 0.25)
    noir = g.melange(hexa("#15161A"), hexa("#33353B"), g.fois(g.plage(g.m2("SINE", g.plus(g.fois(p[1], 2 * math.pi / 3.6), g.fois(s, 5.5))), -0.2, 0.6), 0.8))
    c = g.melange(noir, hexa("#D9A83E"), g.fois(brin, mail))
    c = g.teinte(c, 1.0, g.plage(g.bruit(11.0, 4, 0.6), 0.3, 0.7, 0.80, 1.18, doux=False))
    c = g.melange(c, hexa("#030304"), g.fois(g.creux(2.2, 0.35, 0.95), 0.75))
    return g.finir(c, 0.62, 0.0, None, 0.35)


def uni(nom, c, rug=0.4, metal=0.0, arete=None):
    g = Graphe(nom)
    q = g.melange(hexa(c), (1, 1, 1), 0.0)
    q = g.teinte(q, 1.0, g.plage(g.bruit(3.0, 4, 0.6), 0.3, 0.7, 0.75, 1.25, doux=False))
    q = g.melange(q, (0.004, 0.004, 0.004), g.fois(g.creux(2.5, 0.3, 0.9), 0.8))
    if arete:
        q = g.melange(q, hexa(arete), g.fois(g.aretes(0.6, 0.01, 0.12, 0.3, 3.0), 0.8))
    return g.finir(q, rug, metal)


# =============================================================================================== outils détaillés

def detail_hache():
    m = T.HACHE_MANCHE
    b0, b1, ep = T.HACHE_RUBAN
    yh = T.H_YH
    out = fin.tube(m, 0.0, 0.715, "hickory", dr=lambda y, a: 0.00025 * fin.bruit1(a * 3 + 2 * np.sin(y * 40), 3), bouts=(0.0045, 0.0030))
    out += fin.ruban(m, b0, b1, ep, 0.0215, "ruban", 0.0013, 2, 0.05)
    out += fin.lame(T.HACHE_LAME, "acier", 5.0)
    # coin de bois clair dans la fente, coin d'acier en travers, rivet de l'œil
    cx = float(m.cx(0.715))
    out.append(fin.boite((cx - 0.0125, 0.7100, -0.0019), (cx + 0.0125, 0.7154, 0.0019), "coin_bois"))
    out.append(fin.boite((cx - 0.0016, 0.7100, -0.0078), (cx + 0.0016, 0.7158, 0.0078), "coin_acier"))
    for s in (1, -1):
        out.append(fin.dome((0.0005, yh + 0.001, s * 0.0199), (0, 0, s), 0.0052, 0.0022, "rivet"))
    return out, {"hickory": lambda: bois("hickory", haut=(560.0, 640.0)), "bout:hickory": lambda: bout_bois("bout"), "ruban": lambda: ruban_noir("ruban"),
                 "acier": lambda: acier_forge("acier"), "coin_bois": lambda: bois("coin_bois", "#8A6030", "#C79556", "#E6BE82", crasse=0.0, vernis=0.0),
                 "coin_acier": lambda: uni("coin_acier", "#8A9199", 0.35, 0.5, "#D5DBE0"), "rivet": lambda: uni("rivet", "#7C838B", 0.35, 0.5, "#C9D0D6")}


def detail_pioche():
    m = T.PIOCHE_MANCHE
    b0, b1, ep = T.PIOCHE_TISSU
    out = fin.tube(m, 0.0, 0.877, "frene", dr=lambda y, a: 0.00025 * fin.bruit1(a * 3 + 2 * np.sin(y * 34), 5), bouts=(0.0045, 0.0030))
    out += fin.ruban(m, b0, b1, ep, 0.0265, "tissu", 0.0016, 7, 0.16, sens=-1.0)
    out += fin.douille(T.PIOCHE_DOUILLE, 0.780, 0.869, "acier")
    out += fin.bras(T.PIOCHE_POINTE, 0.02, "acier", (0.60, 0.92))
    out += fin.bras(T.PIOCHE_PLAT, 0.02, "acier", (0.62, 0.92))
    out.append(fin.boite((-0.0155, 0.8720, -0.0019), (0.0155, 0.8776, 0.0019), "coin_acier"))
    for s in (1, -1):
        out.append(fin.dome((0.0, 0.8445, s * 0.0236), (0, 0, s), 0.0050, 0.0021, "rivet"))
    return out, {"frene": lambda: bois("frene", "#85552A", "#CF9654", "#F2CB8E", graine=0.37, haut=(690.0, 770.0)), "bout:frene": lambda: bout_bois("bout", "#A87843", "#E2B981"),
                 "tissu": lambda: tissu_kaki("tissu"), "acier": lambda: acier_forge("acier", graine=0.6, rouille=0.62),
                 "coin_acier": lambda: uni("coin_acier", "#8A9199", 0.35, 0.5, "#D5DBE0"), "rivet": lambda: uni("rivet", "#7C838B", 0.35, 0.5, "#C9D0D6")}


def detail_hache_pioche():
    m = T.LEG_MANCHE
    b0, b1, ep = T.LEG_CORDE
    yh = T.L_YH
    out = fin.tube(m, 0.0, 0.79, "composite", bouts=(0.0045, 0.0030))
    out += fin.ruban(m, b0, b1, ep, 0.0068, "paracorde", 0.0024, 4, 0.0, arrondi=True)
    for (y0, y1, e) in T.LEG_BAGUES:
        l = y1 - y0
        f = (lambda y, a, y0=y0, l=l, e=e: 0.0004 + (e - 0.0004) * np.clip(np.sin(np.pi * np.clip((y - y0) / l, 0, 1)) * (2.6 if l > 0.02 else 1.4), 0, 1) ** 0.6
             - (0.0009 * np.exp(-(((y - y0) / l - 0.5) / 0.05) ** 2) if l > 0.02 else 0))
        out += fin.tube(m, y0, y1, "laiton", f, pas=0.0005)
    out += fin.lame(T.LEG_LAME, "acier_noir", 4.0)
    out += fin.bras(T.LEG_PIC, 0.0, "acier_noir", (0.62, 0.92), lg=0.22)
    # filets dorés incrustés autour de l'œil
    L = T.LEG_LAME
    for dy in (0.0262, -0.0262):
        for s in (1, -1):
            out.append(fin.boite((-0.0322, yh + dy - 0.0021, s * 0.0216 - 0.0009), (0.0285, yh + dy + 0.0021, s * 0.0216 + 0.0004), "laiton", 0.0004))
        out.append(fin.boite((-0.0374, yh + dy - 0.0021, -0.0150), (-0.0364, yh + dy + 0.0021, 0.0150), "laiton", 0.0003))
    for s in (1, -1):
        out.append(fin.dome((-0.002, yh, s * 0.0216), (0, 0, s), 0.0068, 0.0022, "laiton"))
    out.append(fin.boite((-0.0130, 0.7860, -0.0017), (0.0130, 0.7906, 0.0017), "laiton"))
    return out, {"composite": lambda: composite("composite"), "bout:composite": lambda: composite("bout", 2.0), "paracorde": lambda: paracorde("paracorde"), "laiton": lambda: laiton("laiton"),
                 "acier_noir": lambda: acier_forge("acier_noir", "#1D2026", "#3D434C", "#A6B0BA", rouille=0.0, martele=0.55, use=1.0, metal=0.35, graine=1.4)}


DETAILS = {"hache": detail_hache, "pioche": detail_pioche, "hache_pioche": detail_hache_pioche}


# =============================================================================================== scène et photo

def scene(echantillons):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    c = s.cycles
    c.device = "CPU"
    c.samples = echantillons
    c.use_adaptive_sampling = False
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces = 4, 3, 2
    c.use_denoising = False
    c.sample_clamp_indirect = 3.0
    s.render.threads_mode = "FIXED"
    s.render.threads = int(os.environ.get("FILS", "2"))
    s.view_settings.view_transform = "Standard"
    return s


def ciel(s, force=1.0):
    """Studio : clair et froid en haut, doux à l'horizon, chaud et sombre en bas ; deux grandes boîtes de lumière sur les côtés, en haut."""
    w = bpy.data.worlds.new("ciel")
    s.world = w
    w.use_nodes = True
    g = Graphe.__new__(Graphe)
    g.n, g.l = w.node_tree.nodes, w.node_tree.links
    co = g("TexCoord", sortie=None).outputs["Generated"]
    p = g("SeparateXYZ", {0: co}, sortie=None).outputs
    h = g.rampe(g.plage(p[1], -1.0, 1.0, doux=False), (0.0, (0.26, 0.225, 0.19)), (0.36, (0.52, 0.49, 0.47)), (0.52, (0.86, 0.86, 0.88)), (0.74, (1.22, 1.25, 1.30)), (1.0, (1.55, 1.60, 1.66)))
    c = h
    for d in ((0.42, 0.72, 0.62), (0.42, 0.72, -0.62)):
        k = g("VectorMath", {0: co, 1: tuple(F.norme(np.array(d)).tolist())}, operation="DOT_PRODUCT", sortie=None).outputs["Value"]
        c = g.melange(c, (2.9, 2.8, 2.65), g.fois(g.plage(k, 0.88, 0.97), 0.85))
    f = g.n["Background"]
    g.l.new(c, f.inputs[0])
    f.inputs[1].default_value = force


def objet(nom, m, mat):
    me = bpy.data.meshes.new(nom)
    # les quadrilatères écrasés (triangles) sont écrits à trois points
    fs = [tuple(dict.fromkeys(q)) for q in m.f.tolist()]
    me.from_pydata(m.v.tolist(), [], [q for q in fs if len(q) > 2])
    uv = me.uv_layers.new(name="u")
    li = np.zeros(len(me.loops), np.int64)
    me.loops.foreach_get("vertex_index", li)
    uv.data.foreach_set("uv", m.uv[li].astype(np.float32).reshape(-1))
    for k, v in m.masques.items():
        a = me.attributes.new(k, "FLOAT", "POINT")
        a.data.foreach_set("value", np.asarray(v, np.float32))
    me.materials.append(mat)
    me.update()
    o = bpy.data.objects.new(nom, me)
    bpy.context.scene.collection.objects.link(o)
    # normales dehors, peau lisse
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0005)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    for q in me.polygons:
        q.use_smooth = True
    return o


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("outil")
    ap.add_argument("--brouillon", action="store_true")
    ap.add_argument("--echelle", type=int, default=3)
    ap.add_argument("--echantillons", type=int, default=12)
    ap.add_argument("--scene", help="enregistre aussi la scène de Blender ici")
    a = ap.parse_args()
    if a.brouillon:
        a.echelle, a.echantillons = 2, 6
    t0 = time.time()
    s = scene(a.echantillons)
    ciel(s)
    o = T.OUTILS[a.outil]()
    pieces, mats = DETAILS[a.outil]()
    pret = {}
    hauts = []
    for i, p in enumerate(pieces):
        if p.matiere not in pret:
            pret[p.matiere] = mats[p.matiere]()
        hauts.append(objet("%s_%d" % (p.matiere, i), p, pret[p.matiere]))
    print("modèle détaillé :", sum(len(p.f) for p in pieces), "faces,", round(time.time() - t0, 1), "s", flush=True)
    # facettes du jeu (celles qui ont leur place dans la texture)
    fs = [f for f in o.faces if not f.jumelle]
    me = bpy.data.meshes.new("jeu")
    v, q, uv = [], [], []
    for f in fs:
        i = len(v)
        pts = list(range(4))
        if np.linalg.norm(f.photo[2] - f.photo[3]) < 1e-7:
            pts = [0, 1, 2]
        elif np.linalg.norm(f.photo[0] - f.photo[1]) < 1e-7:
            pts = [1, 2, 3]
        elif np.linalg.norm(f.photo[1] - f.photo[2]) < 1e-7:
            pts = [0, 1, 3]
        elif np.linalg.norm(f.photo[0] - f.photo[3]) < 1e-7:
            pts = [0, 1, 2]
        for k in pts:
            v.append(f.photo[k] * fin.MM)
            uv.append((f.uv[k][0] / o.L, 1 - f.uv[k][1] / o.H))
        q.append(tuple(range(i, i + len(pts))))
    me.from_pydata(v, [], q)
    me.update()
    couche = me.uv_layers.new(name="atlas")
    couche.data.foreach_set("uv", np.array(uv, np.float32).reshape(-1))
    # normales du jeu : les rayons partent bien droit
    nor = []
    for f, qq in zip(fs, q):
        ids = {tuple(np.round(p * fin.MM, 4)): n for p, n in zip(f.photo, f.n)}
        nor += [ids[tuple(np.round(np.array(v[k]), 4))] for k in qq]
    for pp in me.polygons:
        pp.use_smooth = True
    me.normals_split_custom_set([tuple(n) for n in nor])
    jeu = bpy.data.objects.new("jeu", me)
    s.collection.objects.link(jeu)
    m = bpy.data.materials.new("cible")
    m.use_nodes = True
    im = bpy.data.images.new("cible", o.L * a.echelle, o.H * a.echelle, alpha=True, float_buffer=True)
    im.colorspace_settings.name = "Non-Color"
    t = m.node_tree.nodes.new("ShaderNodeTexImage")
    t.image = im
    m.node_tree.nodes.active = t
    me.materials.append(m)
    jeu.hide_render = False
    # la peau du jeu ne fait pas d'ombre sur le modèle détaillé
    for k in ("visible_camera", "visible_diffuse", "visible_glossy", "visible_shadow", "visible_transmission"):
        setattr(jeu, k, False)
    if a.scene:
        bpy.ops.wm.save_as_mainfile(filepath=a.scene)
    b = s.render.bake
    b.use_selected_to_active, b.use_clear, b.margin = True, True, 0
    b.cage_extrusion, b.max_ray_distance = 4.5, 11.0
    b.use_cage = False
    b.view_from = "ABOVE_SURFACE"
    bpy.ops.object.select_all(action="DESELECT")
    for h in hauts:
        h.select_set(True)
    jeu.select_set(True)
    bpy.context.view_layer.objects.active = jeu
    CUIT.mkdir(parents=True, exist_ok=True)

    def photo(genre, **k):
        t1 = time.time()
        bpy.ops.object.bake(type=genre, **k)
        px = np.zeros(o.L * a.echelle * o.H * a.echelle * 4, np.float32)
        im.pixels.foreach_get(px)
        print(genre, round(time.time() - t1, 1), "s", flush=True)
        return px.reshape(o.H * a.echelle, o.L * a.echelle, 4)[::-1].copy()

    # couleur nue, relief (normales de la scène), creux, masques : la lumière est posée ensuite par poser.py, d'un coup pour les trois outils
    for n_ in list(bpy.data.materials):
        if n_.use_nodes and "Principled BSDF" in n_.node_tree.nodes:
            p_ = n_.node_tree.nodes["Principled BSDF"].inputs
            for l_ in list(p_["Metallic"].links):
                n_.node_tree.links.remove(l_)
            p_["Metallic"].default_value = 0.0          # sinon la couleur des métaux manque à la photo
            p_["Coat Weight"].default_value = 0.0
    s.cycles.samples = a.echantillons
    coul = photo("DIFFUSE", pass_filter={"COLOR"})
    b.normal_space = "OBJECT"
    b.normal_r, b.normal_g, b.normal_b = "POS_X", "POS_Y", "POS_Z"
    nor = photo("NORMAL")
    s.world.light_settings.distance = 22.0
    s.cycles.samples = a.echantillons * 2
    ao = photo("AO")
    s.cycles.samples = a.echantillons
    for g_, r_, v_, b_ in REGISTRE:
        cc = g_.n.new("ShaderNodeCombineColor")
        for k_, q_ in enumerate((r_, v_, b_)):
            g_.lier(q_, cc.inputs[k_])
        em = g_.n.new("ShaderNodeEmission")
        g_.l.new(cc.outputs[0], em.inputs[0])
        g_.l.new(em.outputs[0], g_.n["Material Output"].inputs[0])
    masq = photo("EMIT")
    f16 = np.float16
    np.savez_compressed(CUIT / (a.outil + ".npz"), coul=coul.astype(f16), nor=nor[..., :3].astype(f16), ao=ao[..., 0].astype(f16), masq=masq[..., :3].astype(f16), echelle=a.echelle)
    print(a.outil, "photographié en", round(time.time() - t0), "s", flush=True)


if __name__ == "__main__":
    main()
