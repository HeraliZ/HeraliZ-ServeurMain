#!/usr/bin/env python3
"""
Atelier des objets de base (HeraliZ, 23/12) : chaque objet est construit deux fois, dans le même repère que les modèles de
bloc de Minecraft (x est, y haut, z sud, 16 = 1 bloc, face avant au nord) :
  - la version du jeu : des pavés droits (coffres_modeles.Modele) ;
  - la version détaillée, dans Blender : planches séparées, arêtes adoucies, rivets, soudures, vraies matières (photos CC0
    d'ambientCG), saleté dans les creux.
Ce fichier photographie la version détaillée, face par face (caméra droite bien en face, lumière venant d'en haut à gauche de
la face), pour en faire les textures des pavés du jeu. Rien n'est dessiné à la main : on modifie objets.py.

Demande Blender en module Python (bpy). FILS : nombre de fils de calcul (2 par défaut).
"""
import math
import os
import random
import time
from pathlib import Path

import bpy  # avant bmesh et mathutils, qu'il apporte
import bmesh
from mathutils import Euler, Matrix, Quaternion, Vector

from base import TRAVAIL

MATIERES = TRAVAIL / "matieres"       # photos CC0 d'ambientCG (matieres.py les télécharge)
PX = 16                     # points rendus par pixel de modèle (4 fois la densité finale)

# repère de chaque face, vue de l'extérieur : droite, haut, vers l'extérieur (texture non retournée dans le jeu)
REPERES = {
    "north": ((-1, 0, 0), (0, 1, 0), (0, 0, -1)),
    "south": ((1, 0, 0), (0, 1, 0), (0, 0, 1)),
    "west": ((0, 0, 1), (0, 1, 0), (-1, 0, 0)),
    "east": ((0, 0, -1), (0, 1, 0), (1, 0, 0)),
    "up": ((1, 0, 0), (0, 0, -1), (0, 1, 0)),
    "down": ((1, 0, 0), (0, 0, 1), (0, -1, 0)),
}


# =============================================================================================== scène
class Scene:
    """Scène d'un objet : les pièces détaillées, rangées par pièce du jeu, et la prise de vue."""

    def __init__(self, echantillons=24, soleil=3.0, ciel=0.9, sens=(-0.5, 0.62, 0.55)):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        s = self.s = bpy.context.scene
        s.render.engine = "CYCLES"
        s.cycles.device = "CPU"
        s.cycles.samples = echantillons
        s.cycles.use_denoising = False       # la réduction par 4 fait déjà la moyenne de 16 points
        s.cycles.max_bounces = 5
        s.cycles.diffuse_bounces = 3
        s.cycles.glossy_bounces = 3
        s.cycles.use_adaptive_sampling = False
        s.render.threads_mode = "FIXED"
        s.render.threads = int(os.environ.get("FILS", "2"))
        s.render.use_persistent_data = True
        s.view_settings.view_transform = "Standard"
        s.view_settings.look = "None"
        s.render.film_transparent = True
        s.render.image_settings.file_format = "PNG"
        s.render.image_settings.color_mode = "RGBA"
        c = bpy.data.cameras.new("camera")
        c.type = "ORTHO"
        self.cam = bpy.data.objects.new("camera", c)
        s.collection.objects.link(self.cam)
        s.camera = self.cam
        d = bpy.data.lights.new("soleil", "SUN")
        d.energy = soleil
        d.angle = 0.45
        d.color = (1, 0.965, 0.91)
        self.soleil = bpy.data.objects.new("soleil", d)
        s.collection.objects.link(self.soleil)
        self.sens = sens
        self._ciel(ciel)
        self.pieces = {}                      # nom -> objets Blender
        self.os = {}                          # nom -> os du modèle
        self.courante = None
        self.materiaux = {}
        self.temps = 0.0
        self._sol()

    def _sol(self):
        """Sol jamais vu : il cache le ciel d'en bas, le pied de l'objet est plus sombre."""
        me = bpy.data.meshes.new("sol")
        me.from_pydata([(-200, 0, -200), (232, 0, -200), (232, 0, 232), (-200, 0, 232)], [], [(3, 2, 1, 0)])
        m = bpy.data.materials.new("sol")
        m.use_nodes = True
        m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.10, 0.085, 0.065, 1)
        m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 1
        me.materials.append(m)
        self.sol = bpy.data.objects.new("sol", me)
        self.sol.visible_camera = False
        self.s.collection.objects.link(self.sol)

    def _ciel(self, force):
        """Ciel en dégradé dans le sens de la face : clair et froid en haut, sombre et chaud en bas (reflets des arêtes)."""
        w = bpy.data.worlds.new("ciel")
        self.s.world = w
        w.use_nodes = True
        n, L = w.node_tree.nodes, w.node_tree.links
        co = n.new("ShaderNodeTexCoord")
        self.haut = n.new("ShaderNodeVectorMath")
        self.haut.operation = "DOT_PRODUCT"
        L.new(co.outputs["Generated"], self.haut.inputs[0])
        pl = n.new("ShaderNodeMapRange")
        pl.inputs[1].default_value = -0.7
        pl.inputs[2].default_value = 0.8
        L.new(self.haut.outputs["Value"], pl.inputs[0])
        r = n.new("ShaderNodeValToRGB")
        r.color_ramp.elements[0].color = (0.20, 0.17, 0.14, 1)
        r.color_ramp.elements[1].color = (0.95, 1.0, 1.08, 1)
        e = r.color_ramp.elements.new(0.52)
        e.color = (0.60, 0.61, 0.62, 1)
        L.new(pl.outputs[0], r.inputs[0])
        f = self.fond = n["Background"]
        L.new(r.outputs[0], f.inputs[0])
        f.inputs[1].default_value = self.ciel = force

    # ------------------------------------------------------------------------------------------- pièces
    def piece(self, nom, os_="corps"):
        """Les objets créés ensuite appartiennent à cette pièce du jeu."""
        self.courante = nom
        self.pieces.setdefault(nom, [])
        self.os[nom] = os_
        random.seed(nom)

    def ajouter(self, o, mat=None):
        if o.name not in self.s.collection.objects:
            self.s.collection.objects.link(o)
        if mat is not None:
            o.data.materials.append(mat)
        self.pieces[self.courante].append(o)
        return o

    # ------------------------------------------------------------------------------------------- prise de vue
    def photo(self, nom, a, b, face, chemin, sans=(), avec=(), devant=0.6, sens=None, sans_pieces=(), sol=True, rot=None,
              pivot=None, ciel=1.0):
        """Photographie la face « face » du pavé a..b (pièce nom). sans : os retirés de la scène ; sans_pieces : pièces
        retirées (leur ombre gênerait) ; avec : autres pièces visibles sur la photo ; devant : épaisseur gardée devant la
        face (le reste est coupé) ; sol : sol présent ; rot, pivot : pavé tourné (degrés par axe), la caméra tourne avec ;
        ciel : force du ciel (dedans d'un coffre ouvert : plus fort, sinon le fond serait noir)."""
        d, h, n = (Vector(v) for v in REPERES[face])
        a, b = Vector(a), Vector(b)
        c = (a + b) / 2
        t = b - a
        l_, h_, p_ = (sum(abs(v[k]) * t[k] for k in range(3)) for v in (d, h, n))
        centre = c + n * (p_ / 2)
        if rot:
            R = Euler([math.radians(v_) for v_ in rot]).to_matrix()
            centre = R @ (centre - Vector(pivot)) + Vector(pivot)
            d, h, n = R @ d, R @ h, R @ n
        D = 60.0
        cam = self.cam
        cam.matrix_world = Matrix.Translation(centre + n * D) @ Matrix((d, h, n)).transposed().to_4x4()
        cam.data.ortho_scale = max(l_, h_)
        cam.data.clip_start = D - devant
        cam.data.clip_end = D + 80
        r = self.s.render
        r.resolution_x, r.resolution_y = max(4, round(l_ * PX)), max(4, round(h_ * PX))
        r.resolution_percentage = 100
        v = sens or self.sens
        vers = d * v[0] + h * v[1] + n * v[2]
        self.soleil.rotation_euler = (-vers).to_track_quat("-Z", "Y").to_euler()
        self.haut.inputs[1].default_value = tuple(h * 0.92 + n * 0.39)
        self.fond.inputs[1].default_value = self.ciel * ciel
        if self.sol.hide_render == sol:
            self.sol.hide_render = not sol
        for q, objs in self.pieces.items():
            cache = self.os[q] in sans or q in sans_pieces
            vu = q == nom or q in avec
            for o in objs:
                if o.hide_render != cache:
                    o.hide_render = cache
                if o.visible_camera != vu:
                    o.visible_camera = vu
        r.filepath = str(chemin)
        t0 = time.time()
        bpy.ops.render.render(write_still=True)
        self.temps += time.time() - t0

    # ------------------------------------------------------------------------------------------- formes
    def boite(self, a, b, mat, biseau=0.25, seg=2, fil="x", tourne=(0, 0, 0), dec=0.0, bosse=None):
        """Pavé aux arêtes adoucies. fil : axe du fil de la matière (u de la photo). bosse : [(taille, force)...] reliefs
        irréguliers. tourne : petite rotation autour du centre (radians)."""
        a, b = Vector(a), Vector(b)
        c, t = (a + b) / 2, (b - a) / 2
        me = bpy.data.meshes.new("boite")
        v = [(-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1), (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)]
        v = [(p[0] * t.x, p[1] * t.y, p[2] * t.z) for p in v]
        f = [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
        me.from_pydata(v, [], f)
        projeter(me, fil, dec)
        o = bpy.data.objects.new("boite", me)
        o.location = c
        o.rotation_euler = tourne
        self.ajouter(o, mat)
        if biseau:
            bi = o.modifiers.new("biseau", "BEVEL")
            bi.width = min(biseau, 0.49 * 2 * min(t))
            bi.segments = seg
            bi.limit_method = "ANGLE"
        if bosse:
            self.bosses(o, bosse)
        return o

    def bosses(self, o, echs, niveaux=4, lisse=True):
        s = o.modifiers.new("fin", "SUBSURF")
        s.subdivision_type = "SIMPLE"
        s.levels = s.render_levels = niveaux
        for taille, force in echs:
            t = bpy.data.textures.new("nuage", "CLOUDS")
            t.noise_scale = taille
            t.noise_depth = 2
            d = o.modifiers.new("bosse", "DISPLACE")
            d.texture = t
            d.texture_coords = "GLOBAL"
            d.strength = force
            d.mid_level = 0.5
        if lisse:
            for q in o.data.polygons:
                q.use_smooth = True
        return o

    def cylindre(self, p, q, r, mat, cotes=24, biseau=0.0, r2=None):
        """Cylindre (ou cône tronqué : r2) de p à q."""
        p, q = Vector(p), Vector(q)
        ax = q - p
        me = bpy.data.meshes.new("cylindre")
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=cotes, radius1=r, radius2=r if r2 is None else r2,
                              depth=ax.length)
        bm.to_mesh(me)
        bm.free()
        projeter(me, "x")
        o = bpy.data.objects.new("cylindre", me)
        o.location = (p + q) / 2
        o.rotation_euler = ax.to_track_quat("Z", "Y").to_euler()
        self.ajouter(o, mat)
        for f in me.polygons:
            f.use_smooth = len(f.vertices) == 4
        if biseau:
            bi = o.modifiers.new("biseau", "BEVEL")
            bi.width = biseau
            bi.segments = 2
            bi.limit_method = "ANGLE"
            bi.angle_limit = math.radians(50)
        return o

    def tete(self, p, face, r, mat, haut=None, forme="rond"):
        """Tête de rivet (« rond »), de boulon à six pans (« six »), de vis (« fente », « croix ») posée en p sur une
        face."""
        n = Vector(REPERES[face][2])
        p = Vector(p)
        haut = r * 0.6 if haut is None else haut
        if forme == "rond":
            me = bpy.data.meshes.new("rivet")
            bm = bmesh.new()
            bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=10, radius=r)
            bm.to_mesh(me)
            bm.free()
            projeter(me, "x")
            for f in me.polygons:
                f.use_smooth = True
            o = bpy.data.objects.new("rivet", me)
            o.location = p
            o.rotation_euler = n.to_track_quat("Z", "Y").to_euler()
            o.scale = (1, 1, haut / r)
            return self.ajouter(o, mat)
        cotes = 6 if forme == "six" else 20
        o = self.cylindre(p - n * 0.1, p + n * haut, r, mat, cotes, r * 0.16)
        o.rotation_mode = "QUATERNION"
        o.rotation_quaternion = n.to_track_quat("Z", "Y") @ Quaternion((0, 0, 1), random.uniform(0, 1.0) if forme == "six" else 0.0)
        return o

    def tube(self, points, r, mat, cotes=12, ferme=False, res=3):
        """Barre ronde ou câble qui passe par ces points (arrondi aux angles par une courbe)."""
        cu = bpy.data.curves.new("tube", "CURVE")
        cu.dimensions = "3D"
        cu.bevel_depth = r
        cu.bevel_resolution = max(1, cotes // 4)
        cu.resolution_u = res
        cu.use_fill_caps = True
        sp = cu.splines.new("POLY")
        sp.points.add(len(points) - 1)
        for k, p in enumerate(points):
            sp.points[k].co = (*p, 1)
        sp.use_cyclic_u = ferme
        sp.use_smooth = True
        o = bpy.data.objects.new("tube", cu)
        return self.ajouter(o, mat)

    def cordon(self, p, q, r, mat, pas=None):
        """Cordon de soudure : petites gouttes qui se recouvrent, un peu irrégulières."""
        p, q = Vector(p), Vector(q)
        L_ = (q - p).length
        pas = pas or r * 0.9
        k = max(2, int(L_ / pas))
        for i in range(k + 1):
            c = p + (q - p) * (i / k)
            me = bpy.data.meshes.new("goutte")
            bm = bmesh.new()
            bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=6, radius=r * random.uniform(0.85, 1.12))
            bm.to_mesh(me)
            bm.free()
            projeter(me, "x")
            for f in me.polygons:
                f.use_smooth = True
            o = bpy.data.objects.new("goutte", me)
            o.location = c + Vector((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-1, 1))) * r * 0.1
            self.ajouter(o, mat)

    def profil(self, contour, plan, prof, ep, mat, trous=(), biseau=0.06, fil="x"):
        """Tôle découpée : contour et trous (points u, v du modèle), d'épaisseur ep à partir de la profondeur prof. plan : « z » (u = x,
        v = y), « y » (u = x, v = z), « x » (u = z, v = y)."""
        cu = bpy.data.curves.new("profil", "CURVE")
        cu.dimensions = "2D"
        cu.fill_mode = "BOTH"
        cu.extrude = max(0.0, ep / 2 - biseau)
        cu.bevel_depth = biseau
        cu.bevel_resolution = 1
        cu.offset = -biseau
        for pts in (contour, *trous):
            sp = cu.splines.new("POLY")
            sp.points.add(len(pts) - 1)
            for k, (u, v) in enumerate(pts):
                sp.points[k].co = (u, v, 0, 1)
            sp.use_cyclic_u = True
        t = bpy.data.objects.new("profil", cu)
        self.s.collection.objects.link(t)
        dg = bpy.context.evaluated_depsgraph_get()
        me = bpy.data.meshes.new_from_object(t.evaluated_get(dg))
        bpy.data.objects.remove(t)
        M = {"z": Matrix(((1, 0, 0), (0, 1, 0), (0, 0, 1))), "y": Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0))),
             "x": Matrix(((0, 0, -1), (0, 1, 0), (1, 0, 0)))}[plan]
        me.transform(M.to_4x4())
        me.update()
        for couche in list(me.uv_layers):
            me.uv_layers.remove(couche)
        projeter(me, fil)
        me.materials.clear()
        o = bpy.data.objects.new("profil", me)
        o.location = {"z": (0, 0, prof + ep / 2), "y": (0, prof + ep / 2, 0), "x": (prof + ep / 2, 0, 0)}[plan]
        return self.ajouter(o, mat)

    def forme(self, points, faces, mat, fil="x", biseau=0.0, lisse=False):
        """Forme libre : points et faces."""
        me = bpy.data.meshes.new("forme")
        me.from_pydata([tuple(p) for p in points], [], faces)
        me.validate()
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(me)
        bm.free()
        projeter(me, fil)
        o = bpy.data.objects.new("forme", me)
        self.ajouter(o, mat)
        if biseau:
            bi = o.modifiers.new("biseau", "BEVEL")
            bi.width = biseau
            bi.segments = 2
            bi.limit_method = "ANGLE"
        for f in me.polygons:
            f.use_smooth = lisse
        return o


def arc(cx, cy, r, a0, a1, n=12):
    """Points d'un arc de cercle (degrés)."""
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]


def projeter(me, fil="x", dec=0.0):
    """Coordonnées de matière en px, projetées selon la face ; u suit l'axe « fil » quand la face le contient."""
    uv = me.uv_layers.new(name="u") if not me.uv_layers else me.uv_layers[0]
    k = "xyz".index(fil)
    for p in me.polygons:
        n = p.normal
        ax = max(range(3), key=lambda i: abs(n[i]))
        autres = [i for i in range(3) if i != ax]
        if k in autres:
            u, v = k, [i for i in autres if i != k][0]
        else:
            u, v = autres
        for li in p.loop_indices:
            q = me.vertices[me.loops[li].vertex_index].co
            uv.data[li].uv = (q[u] + dec, q[v] + dec * 0.37)


# =============================================================================================== matières
def fichier(matiere, suffixe):
    if not (MATIERES / matiere).is_dir():
        raise SystemExit(f"matière absente : {matiere} (lancer matieres.py)")
    f = sorted((MATIERES / matiere).glob(f"*_{suffixe}.jpg"))
    return f[0] if f else None


class Graphe:
    """Petite aide pour écrire une matière de Blender en quelques lignes."""

    def __init__(self, nom):
        m = self.m = bpy.data.materials.new(nom)
        m.use_nodes = True
        self.n, self.l = m.node_tree.nodes, m.node_tree.links
        self.p = self.n["Principled BSDF"]
        self._hasard = None
        self._uv = {}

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

    # calculs
    def m2(self, op, a, b=0.0, c=None, borne=False):
        e = {0: a, 1: b}
        if c is not None:
            e[2] = c
        return self("Math", e, operation=op, use_clamp=borne)

    def plus(self, a, b, borne=False):
        return self.m2("ADD", a, b, borne=borne)

    def fois(self, a, b, borne=False):
        return self.m2("MULTIPLY", a, b, borne=borne)

    def maxi(self, a, b):
        return self.m2("MAXIMUM", a, b)

    def inv(self, a):
        return self.m2("SUBTRACT", 1.0, a, borne=True)

    def plage(self, v, a0, a1, b0=0.0, b1=1.0, doux=True):
        return self("MapRange", {0: v, 1: a0, 2: a1, 3: b0, 4: b1}, clamp=True,
                    interpolation_type="SMOOTHSTEP" if doux else "LINEAR")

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

    def separer(self, c):
        return self("SeparateColor", {0: c}, sortie=None).outputs

    def teinte(self, c, sat=1.0, val=1.0, hue=0.5):
        return self("HueSaturation", {"Hue": hue, "Saturation": sat, "Value": val, "Color": c})

    # coordonnées et hasard
    def hasard(self):
        """Nombre au hasard, un par objet."""
        if self._hasard is None:
            self._hasard = self("ObjectInfo", sortie=None).outputs["Random"]
        return self._hasard

    def uv(self, echelle=1.0, melange=True, etire=(1, 1), tourne=0.0):
        """Coordonnées de matière (échelle : px de modèle par répétition), décalées au hasard pour chaque objet."""
        cle = (echelle, melange, etire, tourne)
        if cle not in self._uv:
            co = self("TexCoord", sortie=None).outputs["UV"]
            v = self("Mapping", {0: co, "Scale": (etire[0] / echelle, etire[1] / echelle, 1), "Rotation": (0, 0, tourne)})
            if melange:
                h = self.hasard()
                d = self("CombineXYZ", {0: self.fois(h, 7.31), 1: self.fois(h, 3.77)})
                v = self("VectorMath", {0: v, 1: d}, operation="ADD")
            self._uv[cle] = v
        return self._uv[cle]

    def image(self, matiere, suffixe, uv):
        f = fichier(matiere, suffixe)
        if f is None:
            return None
        t = self.n.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(str(f), check_existing=True)
        if suffixe != "Color":
            t.image.colorspace_settings.name = "Non-Color"
        self.lier(uv, t.inputs[0])
        return t.outputs[0]

    def position(self):
        return self("NewGeometry", sortie=None).outputs["Position"]

    def bruit(self, taille, detail=4.0, rug=0.55, etire=None, graine=0.0):
        """Bruit de taille « taille » (px) dans l'espace du modèle ; etire : (x, y, z) agrandit les taches dans un sens."""
        v = self.position()
        e = etire or (1, 1, 1)
        v = self("Mapping", {0: v, "Scale": tuple(1.0 / (taille * k) for k in e), "Location": (graine * 3.1, graine * 1.7, graine)})
        return self("TexNoise", {"Vector": v, "Scale": 1.0, "Detail": detail, "Roughness": rug})

    def hauteur(self):
        return self("SeparateXYZ", {0: self.position()}, sortie=None).outputs[1]

    # effets
    def aretes(self, rayon=0.3, debut=0.01, fin=0.14, irregulier=0.75, taille=1.1):
        """Arêtes vives (0..1), mangées irrégulièrement."""
        bv = self("Bevel", {"Radius": rayon}, samples=6)
        g = self("NewGeometry", sortie=None).outputs["True Normal"]
        d = self("VectorMath", {0: bv, 1: g}, operation="DOT_PRODUCT", sortie=None).outputs["Value"]
        a = self.m2("SUBTRACT", 1.0, d)
        if irregulier:
            b = self.plage(self.bruit(taille, 4, 0.6), 0.35, 0.65, 1 - irregulier, 1.0)
            a = self.fois(a, b)
        return self.plage(a, debut, fin)

    def creux(self, distance=1.2, bas=0.35, haut=0.95):
        """Creux (0..1) : coins, dessous des rebords, pied des rivets."""
        ao = self("AmbientOcclusion", {"Distance": distance}, sortie=None, samples=8).outputs["AO"]
        return self.plage(ao, bas, haut, 1.0, 0.0, doux=False)

    def normale(self, matiere, uv, force=1.0):
        f = self.image(matiere, "NormalGL", uv)
        return None if f is None else self("NormalMap", {"Strength": force, "Color": f})

    def relief(self, hauteur, force=0.5, distance=0.1, normale=None):
        e = {"Strength": force, "Distance": distance, "Height": hauteur}
        if normale is not None:
            e["Normal"] = normale
        return self("Bump", e)

    def finir(self, couleur, rug=0.6, metal=0.0, normale=None, brillant=None):
        self.lier(couleur, self.p.inputs["Base Color"])
        self.lier(rug, self.p.inputs["Roughness"])
        self.lier(metal, self.p.inputs["Metallic"])
        if normale is not None:
            self.lier(normale, self.p.inputs["Normal"])
        if brillant is not None:
            self.lier(brillant, self.p.inputs["Specular IOR Level"])
        return self.m


def srgb(*c):
    """Couleur 0..255 (sRVB) -> valeurs linéaires de Blender."""
    def f(v):
        v = v / 255.0
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    return tuple(f(v) for v in c)


def salir(g, coul, crasse=0.8, distance=1.3, teinte=(0.030, 0.024, 0.018), sol=None, sol_c=(0.10, 0.075, 0.05), sol_f=0.5,
          coulures=0.0, sens="y"):
    """Saleté : creux noircis, terre au pied (sol : hauteur où elle s'arrête), coulures verticales."""
    if coulures:
        c = g.plage(g.bruit(1.1, 4, 0.6, etire=(1, 11, 1), graine=4), 0.48, 0.72)
        coul = g.melange(coul, g.melange(coul, teinte, 0.75), g.fois(c, coulures))
    if sol is not None:
        t = g.plage(g.hauteur(), sol[0], sol[1], 1.0, 0.0)
        t = g.fois(t, g.plage(g.bruit(2.2, 5, 0.65, graine=2), 0.30, 0.62))
        coul = g.melange(coul, sol_c, g.fois(t, sol_f))
    if crasse:
        coul = g.melange(coul, teinte, g.fois(g.creux(distance), crasse))
    return coul


def bois_peint(nom, peinture, ecaille=0.5, usure=1.0, val_bois=0.85, echelle=20.0, sol=None, crasse=0.9, nu_c=(1.0, 0.76, 0.50),
               variation=0.14, coulures=0.4, brillant=0.25):
    """Planche peinte, peinture écaillée (PaintedWood009 A peint, B écaillé, C bois nu : même planche photographiée)."""
    g = Graphe(nom)
    uv = g.uv(echelle)
    a, b, c = (g.image("PaintedWood009" + k, "Color", uv) for k in "ABC")
    bois = g.melange(g.teinte(c, 1.0, val_bois), nu_c, 1.0, "MULTIPLY")
    veines = g.plage(g.gris(a), 0.06, 0.25, 0.45, 1.42, doux=False)        # le fil du bois se lit sous la peinture
    taches = g.plage(g.bruit(6.0, 3, 0.55, etire=(2.2, 1, 1), graine=6), 0.3, 0.7, 0.82, 1.18, doux=False)
    p = g.teinte(g.melange(peinture, (1, 1, 1), 0.0), 1.0,
                 g.fois(g.fois(veines, taches), g.plage(g.hasard(), 0, 1, 1 - variation, 1 + variation, doux=False)))
    s = g.separer(b)
    reste = g.plage(g.m2("SUBTRACT", s[1], s[0]), 0.0, 0.10)                # 1 : peinture encore là sur la photo écaillée
    zone = g.plage(g.bruit(4.5, 4, 0.6, etire=(1.8, 1, 1)), 0.62 - 0.22 * ecaille, 0.72 - 0.22 * ecaille)
    nu = g.fois(g.inv(reste), zone)
    ar = g.fois(g.aretes(0.42, 0.004, 0.10, 0.0), g.plage(g.bruit(1.5, 5, 0.7, etire=(1.5, 1, 1), graine=8), 0.46, 0.60))
    nu = g.maxi(nu, g.fois(ar, usure))
    bord_ = g.fois(g.aretes(0.38, 0.01, 0.16, 0.0), 0.30)                   # peinture lustrée sur les arêtes restées peintes
    p = g.melange(p, g.teinte(p, 0.75, 2.1), bord_)
    coul = g.melange(p, bois, nu)
    coul = salir(g, coul, crasse, 1.2, sol=sol, coulures=coulures)
    n = g.normale("PaintedWood009A", uv, 1.3)
    n = g.relief(g.inv(nu), 0.6, 0.10, n)
    return g.finir(coul, g.plage(nu, 0, 1, 0.55, 0.9, doux=False), 0.0, n, brillant)


def bois_brut(nom, val=0.62, sat=0.9, teinte=(1.0, 0.80, 0.58), echelle=22.0, crasse=0.85, usure=0.4, variation=0.16, sol=None,
              photo="PaintedWood009C", coulures=0.25, distance=1.5):
    g = Graphe(nom)
    uv = g.uv(echelle)
    c = g.melange(g.teinte(g.image(photo, "Color", uv), sat, val), teinte, 1.0, "MULTIPLY")
    c = g.teinte(c, 1.0, g.plage(g.hasard(), 0, 1, 1 - variation, 1 + variation, doux=False))
    if usure:
        c = g.melange(c, g.teinte(c, 0.8, 1.7), g.fois(g.aretes(0.32), usure))
    c = salir(g, c, crasse, distance, sol=sol, coulures=coulures)
    return g.finir(c, 0.85, 0.0, g.normale(photo, uv, 1.5), 0.2)


def acier(nom, val=0.8, sat=0.25, teinte=(1.0, 0.98, 0.95), photo="Metal021", echelle=26.0, usure=0.75, usure_c=(0.62, 0.61, 0.58),
          rouille=0.35, metal=0.45, rug=0.46, crasse=0.8, distance=1.0, bosses=0.0, sol=None, coulures=0.15, relief=0.8, grain=1.0,
          moyenne=(0.135, 0.155, 0.180)):
    """Acier brut : photo désaturée, arêtes polies, points de rouille. grain : part du dessin de la photo (0 : acier uni)."""
    g = Graphe(nom)
    uv = g.uv(echelle)
    c = g.image(photo, "Color", uv)
    if grain < 1:
        c = g.melange(moyenne, c, grain)
    c = g.melange(g.teinte(c, sat, val), teinte, 1.0, "MULTIPLY")
    if rouille:
        r = g.image("Rust009", "Color", g.uv(14.0))
        r = g.teinte(r, 0.85, 0.62)
        z = g.plage(g.bruit(3.2, 6, 0.68, graine=7), 0.66 - 0.2 * rouille, 0.74 - 0.12 * rouille)
        z = g.maxi(z, g.fois(g.creux(0.9, 0.45, 0.9), 0.55 * rouille))
        c = g.melange(c, r, g.fois(z, min(1.0, 0.45 + rouille)))
    c = salir(g, c, crasse, distance, sol=sol, coulures=coulures)
    c = g.melange(c, usure_c, g.fois(g.aretes(0.28, 0.01, 0.12, 0.6), usure))
    n = g.normale(photo, uv, relief)
    if bosses:
        n = g.relief(g.bruit(4.5, 2, 0.4), bosses, 0.6, n)
    return g.finir(c, rug, metal, n)


def tole_peinte(nom, peinture, ecaille=0.4, usure=1.0, rouille=0.35, sol=None, bosses=0.25, photo="PaintedMetal004", echelle=30.0,
                crasse=0.75, distance=1.2, coulures=0.3, rug=0.42, metal_c=(0.36, 0.36, 0.35), variation=0.05, rayures=0.8,
                rouille_bas=None, brillant=0.3):
    """Tôle peinte : rayures et éclats jusqu'à l'acier (photo PaintedMetal004 comme pochoir), arêtes écaillées, rouille autour des
    éclats. rouille_bas : (bas, haut) entre lesquels la rouille du pied monte, irrégulièrement."""
    g = Graphe(nom)
    uv = g.uv(echelle)
    s = g.separer(g.image(photo, "Color", uv))
    eclat = g.plage(g.m2("SUBTRACT", s[0], s[1]), 0.30, 0.62, 1.0, 0.0)       # 1 : acier nu sur la photo
    zone = g.plage(g.bruit(5.5, 3, 0.6), 0.62 - 0.25 * ecaille, 0.80 - 0.25 * ecaille)
    nu = g.fois(g.fois(eclat, zone), rayures)
    ar = g.fois(g.aretes(0.45, 0.004, 0.09, 0.0), g.plage(g.bruit(1.5, 5, 0.7, graine=8), 0.47, 0.54))
    nu = g.maxi(nu, g.fois(ar, usure))
    ton = g.plage(g.bruit(7.0, 4, 0.55, graine=3), 0.25, 0.75, 0.84, 1.16, doux=False)
    p = g.teinte(g.melange(peinture, (1, 1, 1), 0.0), 1.0,
                 g.fois(ton, g.plage(g.hasard(), 0, 1, 1 - variation, 1 + variation, doux=False)))
    p = g.melange(p, g.teinte(p, 0.8, 1.9), g.fois(g.aretes(0.38, 0.01, 0.16, 0.0), 0.35))      # peinture lustrée sur les arêtes
    acier_ = g.melange(g.teinte(g.image("Metal021", "Color", uv), 0.2, 0.9), metal_c, 0.5)
    coul = g.melange(p, acier_, nu)
    mat_ = g.plage(nu, 0, 1, rug, 0.45, doux=False)
    if rouille:
        r = g.teinte(g.image("Rust009", "Color", g.uv(13.0)), 1.05, g.plage(g.bruit(1.4, 4, 0.6, graine=12), 0.3, 0.7, 0.42, 0.86, doux=False))
        z = g.plage(g.bruit(2.6, 6, 0.7, graine=9), 0.70 - 0.2 * rouille, 0.76 - 0.14 * rouille)
        z = g.fois(z, g.plage(nu, 0.0, 0.35, 0.40, 1.0))
        if rouille_bas:
            b0, b1 = rouille_bas
            n1 = g.plage(g.bruit(5.0, 3, 0.55, etire=(1, 3, 1), graine=21), 0.36, 0.68)
            haut_ = g.plus(b0, g.fois(n1, b1 - b0))                              # hauteur où la rouille s'arrête, à cet endroit
            e = g.plus(g.fois(g.m2("SUBTRACT", haut_, g.hauteur()), 0.42), g.fois(g.m2("SUBTRACT", g.bruit(1.8, 7, 0.74, graine=11), 0.5), 4.2))
            z = g.maxi(z, g.plage(e, 0.0, 0.55))
        coul = g.melange(coul, r, g.fois(z, 0.94))
        mat_ = g.plus(mat_, g.fois(z, 0.45))
    coul = salir(g, coul, crasse, distance, sol=sol, coulures=coulures)
    n = g.normale("Metal021", uv, 0.35)
    n = g.relief(g.inv(nu), 0.45, 0.08, n)
    if bosses:
        n = g.relief(g.bruit(6.0, 2, 0.35, graine=5), bosses, 0.8, n)
    return g.finir(coul, mat_, g.fois(nu, 0.4), n, brillant)


def laiton(nom, val=1.0, teinte=(0.86, 0.95, 0.40), usure=0.8, metal=0.7, rug=0.36, crasse=0.85, sat=0.95, photo="Metal008"):
    g = Graphe(nom)
    uv = g.uv(11.0)
    c = g.melange(g.teinte(g.image(photo, "Color", uv), sat, val), teinte, 1.0, "MULTIPLY")
    c = g.melange(c, (0.10, 0.075, 0.035), g.fois(g.plage(g.bruit(1.6, 5, 0.65), 0.48, 0.66), 0.5))
    c = salir(g, c, crasse, 0.8, (0.035, 0.024, 0.012))
    c = g.melange(c, (0.98, 0.84, 0.50), g.fois(g.aretes(0.25, 0.01, 0.12, 0.5), usure))
    return g.finir(c, rug, metal, g.normale(photo, uv, 0.6))


def uni(nom, couleur, rug=0.5, metal=0.0, crasse=0.6, distance=0.9, usure=0.0, usure_c=(0.5, 0.5, 0.5), grain=0.0, grain_t=0.5, lueur=0.0,
        variation=0.0, brillant=None):
    """Matière simple : une couleur, un grain, ses arêtes et ses creux."""
    g = Graphe(nom)
    c = g.melange(couleur, (1, 1, 1), 0.0)
    if variation:
        c = g.teinte(c, 1.0, g.plage(g.hasard(), 0, 1, 1 - variation, 1 + variation, doux=False))
    if grain:
        c = g.teinte(c, 1.0, g.plage(g.bruit(grain_t, 4, 0.6), 0.3, 0.7, 1 - grain, 1 + grain, doux=False))
    if crasse:
        c = salir(g, c, crasse, distance)
    if usure:
        c = g.melange(c, usure_c, g.fois(g.aretes(0.28, 0.01, 0.12, 0.5), usure))
    if lueur:
        g.lier(couleur, g.p.inputs["Emission Color"])
        g.p.inputs["Emission Strength"].default_value = lueur
    return g.finir(c, rug, metal, None, brillant)


def cristal(nom, force=7.0, glace="Ice003", echelle=9.0, y0=4.0, y1=14.0, coeur=8.0, ton=1.0):
    """Cristal d'énergie cyan : fissures (photo de glace), arêtes claires, lueur plus forte au coeur. La couleur photographiée est
    celle que le jeu montrera telle quelle (pleine lumière) ; pour le décor autour, il éclaire « force » fois plus."""
    g = Graphe(nom)
    uv = g.uv(echelle)
    v = g.gris(g.image(glace, "Color", uv))
    v2 = g.gris(g.image("Ice004", "Color", g.uv(echelle * 1.9)))
    v = g.plus(g.fois(g.plage(v, 0.03, 0.50, doux=False), 0.72), g.fois(g.plage(v2, 0.10, 0.9, doux=False), 0.26))
    h = g.hauteur()
    lueur = g.plage(g("Math", {0: g.m2("SUBTRACT", h, coeur)}, operation="ABSOLUTE"), 0.0, (y1 - y0) * 0.62, 1.0, 0.0)
    v = g.plus(v, g.fois(lueur, 0.24))
    ar = g.aretes(0.30, 0.004, 0.10, 0.35, 0.8)
    v = g.plus(v, g.fois(ar, 0.50))
    # facettes : chaque face a sa clarté, comme une pierre taillée
    n = g("NewGeometry", sortie=None).outputs["True Normal"]
    f = g("VectorMath", {0: n, 1: (-0.45, 0.62, -0.64)}, operation="DOT_PRODUCT", sortie=None).outputs["Value"]
    v = g.fois(v, g.plage(f, -1.0, 1.0, 0.70 * ton, 1.12 * ton, doux=False))
    r = g.n.new("ShaderNodeValToRGB")
    e = r.color_ramp.elements
    e[0].position, e[0].color = 0.0, (0.000, 0.045, 0.110, 1)
    e[1].position, e[1].color = 1.0, (0.86, 1.0, 1.0, 1)
    for pos, c in ((0.22, (0.002, 0.17, 0.32)), (0.45, (0.012, 0.44, 0.68)), (0.68, (0.12, 0.76, 0.96))):
        q = e.new(pos)
        q.color = (*c, 1)
    g.l.new(v, r.inputs[0])
    vue = g("LightPath", sortie=None).outputs["Is Camera Ray"]
    em = g("Emission", {0: r.outputs[0], 1: g.plage(vue, 0, 1, force, 1.0, doux=False)})
    g.l.new(em, g.n["Material Output"].inputs[0])
    return g.m


def ampoule(nom, cx, cy, r, coeur=(1.0, 0.86, 0.45), milieu=(1.0, 0.42, 0.04), bord=(0.42, 0.10, 0.008), force=5.0):
    """Voyant rond vu de face : point chaud au milieu, bord sombre."""
    g = Graphe(nom)
    p = g("SeparateXYZ", {0: g.position()}, sortie=None).outputs
    dx, dy = g.m2("SUBTRACT", p[0], cx + 0.12 * r), g.m2("SUBTRACT", p[1], cy + 0.18 * r)
    d = g.fois(g.m2("SQRT", g.plus(g.fois(dx, dx), g.fois(dy, dy))), 1.0 / r)
    c = g.melange(g.melange(coeur, milieu, g.plage(d, 0.05, 0.60)), bord, g.plage(d, 0.62, 1.08))
    vue = g("LightPath", sortie=None).outputs["Is Camera Ray"]
    g.l.new(g("Emission", {0: c, 1: g.plage(vue, 0, 1, force, 1.0, doux=False)}), g.n["Material Output"].inputs[0])
    return g.m


def lumiere(nom, couleur, force=6.0, centre=1.0):
    """Tube ou fente lumineuse : plus clair au milieu ; éclaire le décor autour."""
    g = Graphe(nom)
    ar = g.aretes(0.35, 0.0, 0.25, 0.0)
    c = g.melange(tuple(min(1.0, v * 0.35 + 0.65 * centre) if v > 0.5 else v * 1.6 for v in couleur), couleur, g.plage(ar, 0, 1, 0.15, 1.0))
    vue = g("LightPath", sortie=None).outputs["Is Camera Ray"]
    em = g("Emission", {0: c, 1: g.plage(vue, 0, 1, force, 1.0, doux=False)})
    g.l.new(em, g.n["Material Output"].inputs[0])
    return g.m


def ondulee(A, a, b, face, mat, pas=1.6, amp=0.22, fil="y"):
    """Tôle ondulée sur la face « face » du pavé a..b (ondes verticales ou, sur « up », d'avant en arrière)."""
    d, h, n = (Vector(v) for v in REPERES[face])
    a, b = Vector(a), Vector(b)
    c, t = (a + b) / 2, b - a
    l_, h_, p_ = (sum(abs(v[k]) * t[k] for k in range(3)) for v in (d, h, n))
    base = c + n * (p_ / 2 - amp)
    k = int(l_ / pas * 12)
    pts, fs = [], []
    for i in range(k + 1):
        u = -l_ / 2 + l_ * i / k
        z = amp * math.cos(2 * math.pi * u / pas)
        for v in (-h_ / 2, h_ / 2):
            pts.append(base + d * u + h * v + n * z)
        if i:
            fs.append((2 * i - 2, 2 * i, 2 * i + 1, 2 * i - 1))
    o = A.forme(pts, fs, mat, fil, lisse=True)
    ep = o.modifiers.new("ep", "SOLIDIFY")
    ep.thickness = 0.12
    return o


def tole_brute(nom, photo="Metal041B", val=0.85, sat=0.8, echelle=26.0, crasse=0.7, distance=1.4, sol=None, usure=0.3, teinte=(1, 1, 1), coulures=0.2, metal=0.3,
               rug=0.55, relief=0.6, variation=0.08):
    """Tôle nue rouillée (photo telle quelle)."""
    g = Graphe(nom)
    uv = g.uv(echelle)
    c = g.melange(g.teinte(g.image(photo, "Color", uv), sat, val), teinte, 1.0, "MULTIPLY")
    c = g.teinte(c, 1.0, g.plage(g.hasard(), 0, 1, 1 - variation, 1 + variation, doux=False))
    c = salir(g, c, crasse, distance, sol=sol, coulures=coulures)
    if usure:
        c = g.melange(c, (0.55, 0.54, 0.51), g.fois(g.aretes(0.28, 0.01, 0.12, 0.6), usure))
    return g.finir(c, rug, metal, g.normale(photo, uv, relief), 0.3)


def danger(nom, pas=2.6, jaune=(0.72, 0.40, 0.015), noir=(0.030, 0.027, 0.022), ecaille=0.5):
    """Bande jaune et noire, peinte au pochoir sur la tôle, éclats jusqu'à l'acier."""
    g = Graphe(nom)
    p = g("SeparateXYZ", {0: g.position()}, sortie=None).outputs
    u = g.m2("FRACT", g.fois(g.plus(g.plus(p[0], p[2]), g.plus(p[1], 100.0)), 1.0 / pas))
    raie = g.plage(g("Math", {0: g.m2("SUBTRACT", u, 0.5)}, operation="ABSOLUTE"), 0.235, 0.265)
    c = g.melange(jaune, noir, raie)
    c = g.teinte(c, 1.0, g.plage(g.bruit(3.0, 4, 0.6, graine=2), 0.3, 0.7, 0.80, 1.12, doux=False))
    s = g.separer(g.image("PaintedMetal004", "Color", g.uv(18.0)))
    eclat = g.plage(g.m2("SUBTRACT", s[0], s[1]), 0.30, 0.62, 1.0, 0.0)
    nu = g.fois(eclat, g.plage(g.bruit(3.0, 3, 0.6, graine=5), 0.62 - 0.25 * ecaille, 0.80 - 0.25 * ecaille))
    nu = g.maxi(nu, g.fois(g.aretes(0.30, 0.01, 0.13, 0.7, 1.2), 0.9))
    c = g.melange(c, (0.20, 0.17, 0.14), nu)
    c = salir(g, c, 0.7, 0.9, coulures=0.35)
    return g.finir(c, 0.6, g.fois(nu, 0.4), g.relief(g.inv(nu), 0.35, 0.07), 0.08)


def ecran(nom, image, x0, x1, y0, y1, force=1.6):
    """Écran allumé : image posée sur le rectangle x0..x1, y0..y1 (face nord : l'est est à gauche)."""
    g = Graphe(nom)
    p = g("SeparateXYZ", {0: g.position()}, sortie=None).outputs
    uv = g("CombineXYZ", {0: g.plage(p[0], x1, x0, 0, 1, doux=False), 1: g.plage(p[1], y0, y1, 0, 1, doux=False)})
    t = g.n.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(str(image), check_existing=True)
    t.extension = "EXTEND"
    g.l.new(uv, t.inputs[0])
    vue = g("LightPath", sortie=None).outputs["Is Camera Ray"]
    g.l.new(g("Emission", {0: t.outputs[0], 1: g.plage(vue, 0, 1, force, 1.0, doux=False)}), g.n["Material Output"].inputs[0])
    return g.m


def panneau_perce(nom, couleur=(0.17, 0.095, 0.045), pas=1.5, x0=0.0, y0=0.0, r=0.19):
    """Panneau dur percé de trous réguliers (accroche-outils)."""
    g = Graphe(nom)
    p = g("SeparateXYZ", {0: g.position()}, sortie=None).outputs
    fx = g.m2("SUBTRACT", g.m2("FRACT", g.fois(g.m2("SUBTRACT", p[0], x0 - 50 * pas), 1 / pas)), 0.5)
    fy = g.m2("SUBTRACT", g.m2("FRACT", g.fois(g.m2("SUBTRACT", p[1], y0 - 50 * pas), 1 / pas)), 0.5)
    d = g.fois(g.m2("SQRT", g.plus(g.fois(fx, fx), g.fois(fy, fy))), pas)
    trou = g.plage(d, r, r + 0.06, 1.0, 0.0)
    c = g.teinte(g.melange(couleur, (1, 1, 1), 0.0), 1.0, g.plage(g.bruit(2.5, 5, 0.65), 0.3, 0.7, 0.75, 1.2, doux=False))
    c = salir(g, c, 0.85, 1.8, coulures=0.3)
    c = g.melange(c, (0.006, 0.004, 0.003), trou)
    return g.finir(c, 0.8, 0.0, g.relief(g.inv(trou), 0.4, 0.1), 0.2)


def polymere(nom, couleur=(0.030, 0.032, 0.037), arete=(0.125, 0.128, 0.140), usure=0.75, crasse=0.7, distance=1.0, rug=0.55, rayures=0.5, poussiere=0.25,
             variation=0.05):
    """Polymère de caisse militaire : noir satiné, grain fin, arêtes blanchies, rayures claires, un peu de poussière dessus."""
    g = Graphe(nom)
    ton = g.plage(g.bruit(6.0, 3, 0.5), 0.3, 0.7, 0.86, 1.16, doux=False)
    c = g.teinte(g.melange(couleur, (1, 1, 1), 0.0), 1.0, g.fois(ton, g.plage(g.hasard(), 0, 1, 1 - variation, 1 + variation, doux=False)))
    if rayures:
        r = g.image("Scratches003", "Opacity", g.uv(26.0))
        if r is not None:
            c = g.melange(c, arete, g.fois(g.plage(g.gris(r), 0.35, 0.75), rayures))
    if poussiere:
        n = g("SeparateXYZ", {0: g("NewGeometry", sortie=None).outputs["Normal"]}, sortie=None).outputs[1]
        d = g.fois(g.plage(n, 0.6, 1.0), g.plage(g.bruit(3.0, 5, 0.65, graine=4), 0.35, 0.7))
        c = g.melange(c, (0.16, 0.14, 0.115), g.fois(d, poussiere))
    c = salir(g, c, crasse, distance, (0.004, 0.004, 0.005))
    c = g.melange(c, arete, g.fois(g.aretes(0.34, 0.006, 0.12, 0.45, 1.6), usure))
    n = g.normale("Plastic012A", g.uv(7.0), 0.5)
    return g.finir(c, rug, 0.0, n, 0.35)


def anodise(nom, couleur=(0.26, 0.050, 0.72), arete=(0.78, 0.58, 1.0), metal=0.55, rug=0.34, usure=0.9, crasse=0.7, distance=0.8):
    """Aluminium anodisé : couleur profonde, brossé très fin, arêtes vives."""
    g = Graphe(nom)
    b = g.plage(g.bruit(0.5, 3, 0.6, etire=(7, 1, 1)), 0.3, 0.7, 0.86, 1.14, doux=False)
    c = g.teinte(g.melange(couleur, (1, 1, 1), 0.0), 1.0, b)
    c = salir(g, c, crasse, distance, (0.012, 0.004, 0.030))
    c = g.melange(c, arete, g.fois(g.aretes(0.30, 0.006, 0.12, 0.25), usure))
    return g.finir(c, rug, metal, None, 0.5)


def mousse(nom, couleur=(0.050, 0.047, 0.056), crasse=0.9, distance=1.6):
    """Mousse de calage : grain fin, creux noirs."""
    g = Graphe(nom)
    c = g.teinte(g.melange(couleur, (1, 1, 1), 0.0), 1.0, g.plage(g.bruit(0.55, 5, 0.7), 0.3, 0.7, 0.70, 1.30, doux=False))
    c = salir(g, c, crasse, distance, (0.004, 0.004, 0.005))
    c = g.melange(c, g.teinte(c, 0.8, 2.0), g.fois(g.aretes(0.30, 0.01, 0.14, 0.2), 0.5))
    return g.finir(c, 1.0, 0.0, g.relief(g.bruit(0.4, 4, 0.7), 0.35, 0.1), 0.1)


def velours(nom, couleur=(0.115, 0.010, 0.016), distance=2.0, crasse=0.85):
    """Velours : couleur profonde, plis de lumière doux."""
    g = Graphe(nom)
    c = g.teinte(g.melange(couleur, (1, 1, 1), 0.0), 1.0, g.fois(g.plage(g.bruit(3.0, 4, 0.55), 0.3, 0.7, 0.72, 1.30, doux=False),
                                                                g.plage(g.bruit(0.35, 2, 0.5), 0.3, 0.7, 0.88, 1.12, doux=False)))
    c = salir(g, c, crasse, distance, (0.010, 0.002, 0.003))
    m = g.finir(c, 0.9, 0.0, None, 0.1)
    g.p.inputs["Sheen Weight"].default_value = 0.4
    g.p.inputs["Sheen Roughness"].default_value = 0.45
    g.p.inputs["Sheen Tint"].default_value = (0.9, 0.35, 0.35, 1)
    return m


def cadran(nom, cx, cy, r):
    """Cadran de coffre : fond noir, graduations de laiton (une longue sur cinq), liseré."""
    g = Graphe(nom)
    p = g("SeparateXYZ", {0: g.position()}, sortie=None).outputs
    dx, dy = g.m2("SUBTRACT", p[0], cx), g.m2("SUBTRACT", p[1], cy)
    d = g.fois(g.m2("SQRT", g.plus(g.fois(dx, dx), g.fois(dy, dy))), 1.0 / r)
    a = g.fois(g.m2("ARCTAN2", dy, dx), 1.0 / (2 * math.pi))
    def dents(n, larg):
        f = g.m2("FRACT", g.plus(g.fois(a, float(n)), 100.5))
        return g.plage(g("Math", {0: g.m2("SUBTRACT", f, 0.5)}, operation="ABSOLUTE"), larg, larg + 0.05, 1.0, 0.0)
    def anneau(r0, r1):
        return g.fois(g.plage(d, r0, r0 + 0.02), g.plage(d, r1, r1 + 0.02, 1.0, 0.0))
    t = g.fois(dents(12, 0.13), anneau(0.70, 0.92))
    c = g.melange((0.008, 0.008, 0.009), (0.86, 0.66, 0.26), t)
    c = salir(g, c, 0.5, 0.6)
    return g.finir(c, 0.35, g.fois(t, 0.4), None, 0.3)
