"""Matériel de DayZ (24/12, 4e direction) : modèle très détaillé (housse plissée, sangles, écailles de peinture) fabriqué en nombres, photographié par Blender sur le modèle léger du jeu.
Repère du jeu : x vers la gauche du porteur, y vers le bas, avant = -z. Aucune image de DayZ : formes et matières à nous, photos de tissu CC0."""
import math, os, sys, time
from pathlib import Path
ICI = Path(__file__).resolve().parent; sys.path.insert(0, str(ICI))
import numpy as np
from coupe import *
import matieres as mt
from matieres import M, hx, lisse, mix
import monter as mo
from casques import Coque, lisse_tab
PHOTOS = Path("TRAVAIL/modeles/atelier/matieres"); F = np.float32
lin = lambda c: np.where(np.asarray(c) <= .04045, np.asarray(c) / 12.92, ((np.clip(np.asarray(c), 0, 1) + .055) / 1.055) ** 2.4)

# ---------------------------------------------------------------- surfaces lisses
def pchip(Y, x):
    """Courbe douce sans dépassement par les points (0..n-1, Y) ; Y (n, ...), x (m,) ou (m, ...)."""
    Y = np.asarray(Y, float); n = len(Y); d = np.diff(Y, axis=0); m = np.zeros_like(Y); m[0], m[-1] = d[0], d[-1]; s = d[:-1] * d[1:] > 0; m[1:-1] = np.where(s, 2 * d[:-1] * d[1:] / np.where(s, d[:-1] + d[1:], 1), 0)
    x = np.asarray(x, float); i = np.clip(np.floor(x).astype(int), 0, n - 2); u = x - i
    if Y.ndim > 1 and x.ndim == 1: u = u.reshape(-1, *[1] * (Y.ndim - 1)); return (2 * u ** 3 - 3 * u ** 2 + 1) * Y[i] + (u ** 3 - 2 * u ** 2 + u) * m[i] + (-2 * u ** 3 + 3 * u ** 2) * Y[i + 1] + (u ** 3 - u ** 2) * m[i + 1]
    if Y.ndim > 1: k = np.arange(Y.shape[1])[None]; g = lambda A, j: A[j, np.broadcast_to(k, j.shape)]
    else: g = lambda A, j: A[j]
    return (2 * u ** 3 - 3 * u ** 2 + 1) * g(Y, i) + (u ** 3 - 2 * u ** 2 + u) * g(m, i) + (-2 * u ** 3 + 3 * u ** 2) * g(Y, i + 1) + (u ** 3 - u ** 2) * g(m, i + 1)
class Galbe:
    """Même coque que Coque (casques.py), mais lisse : rangs[0] = sommet (point), v = numéro de rang (0..n-1)."""
    def __init__(s, rangs): s.R = rangs
    def points(s, T, V):
        """T (nt,) degrés ; V (nv,) ou (nv, nt)."""
        Y = np.array([[lisse_tab(r[0], t) if isinstance(r[0], (list, tuple)) else r[0] for t in T] for r in s.R]); A = np.array([r[1:] for r in s.R], float); V2 = np.broadcast_to(V[:, None], (len(V), len(T))) if V.ndim == 1 else V
        y = pchip(Y, V2); a, bf, bb, pw = [pchip(A[:, k], V2) for k in range(4)]; u = np.clip(V2, 0, 1); y = np.where(V2 < 1, Y[0] + (Y[1] - Y[0]) * u ** 2, y); a, bf, bb = [np.where(V2 < 1, A[0, k] + (A[1, k] - A[0, k]) * u, q) for k, q in enumerate((a, bf, bb))]
        r = np.radians(T)[None]; si, co = np.sin(r), np.cos(r); b = np.where(co > 0, bf, bb); k = (np.abs(si / a) ** pw + np.abs(co / b) ** pw) ** (-1 / pw); return np.stack([k * si, y, -k * co], -1)
    def v_de_y(s, T, Yv):
        """Rang (décimal) où la coque est à la hauteur Yv (nv, nt)."""
        g = np.linspace(.5, len(s.R) - 1, 240); P = s.points(T, g)[..., 1]; return np.stack([np.interp(Yv[:, j], P[:, j], g) for j in range(len(T))], 1)
def normales_grille(P, tour=True):
    du = (np.roll(P, -1, 1) - np.roll(P, 1, 1)) if tour else np.gradient(P, axis=1); dv = np.gradient(P, axis=0); n = np.cross(dv, du); l = np.linalg.norm(n, axis=2, keepdims=True); n = n / np.maximum(l, 1e-9); c = P - np.array((0, P[..., 1].mean(), 0)); s = np.sign((n * c).sum(2).mean()) or 1; return n * s
def mailles(nv, nt, tour=True):
    j, i = np.mgrid[0:nv - 1, 0:nt if tour else nt - 1]; a = j * nt + i; b = j * nt + (i + 1) % nt; return np.stack([a, b, b + nt, a + nt], -1).reshape(-1, 4)

# ---------------------------------------------------------------- modèle détaillé
OFF = dict(head=0.0, body=40.0, right_arm=80.0, right_leg=120.0, left_arm=160.0, left_leg=200.0)
RANG = dict(chest=0, vest=1, hands=2, legs=3, knees=3, feet=4, head=0, face=0)
def ecart(part, piece): return np.array((OFF[part], 0.0, 60.0 * RANG.get(piece, 0)))
class Liste(list):
    """Range avec chaque maille la partie du corps en cours."""
    def __init__(s, h): super().__init__(); s.h = h
    def append(s, d): d["part"], d["piece"] = s.h.part, s.h.piece; super().append(d)
class Haut:
    def __init__(s): s.part, s.piece = "head", "head"; s.l = Liste(s)
    def grille(s, P, col, rug=.85, uv=None, photo="Fabric066", pas=14.0, trame=1.0, tour=True, garder=None, metal=0.0, ton=.35, debut=False, dehors=None, teinte=None):
        """P (nv, nt, 3), col (nv, nt, 3) sRGB ou couleur unie."""
        nv, nt = P.shape[:2]; f = mailles(nv, nt, tour); k = f[:nt * (1 if debut else nv)]; q = P.reshape(-1, 3); no = np.cross(q[k[:, 1]] - q[k[:, 0]], q[k[:, 3]] - q[k[:, 0]]); ce = q[k].mean(1) - P.mean(1)[k[:, 0] // nt]
        if (no * (ce if dehors is None else np.array(dehors, float))).sum() < 0: f = f[:, ::-1]                      # la face doit regarder dehors, sinon la photo est noire
        col = np.broadcast_to(hx(col) if isinstance(col, str) else np.asarray(col, F), (nv, nt, 3)).reshape(-1, 3)
        if garder is not None: f = f[garder.reshape(-1)[f].all(1)]
        if uv is None: uv = np.stack(np.meshgrid(np.arange(nt) * .05, np.arange(nv) * .05), -1)
        s.l.append(dict(v=P.reshape(-1, 3), f=f, c=col, rug=np.broadcast_to(np.asarray(rug, F), (nv, nt)).reshape(-1), uv=np.asarray(uv, F).reshape(-1, 2) / pas, photo=photo, trame=trame, metal=metal, ton=ton, lisse=True, coupe=nt if tour else 0, teinte=teinte))
    def solide(s, V, Fq, col, rug=.6, photo="Plastic006", pas=8.0, trame=.3, metal=0.0, biseau=.05, seg=2, ton=.2): s.l.append(dict(v=np.asarray(V, float), f=Fq, c=np.broadcast_to(hx(col) if isinstance(col, str) else np.asarray(col, F), (len(V), 3)), rug=np.full(len(V), rug, F), uv=None, photo=photo, pas=pas, trame=trame, metal=metal, ton=ton, lisse=False, biseau=biseau, seg=seg, coupe=0))
    def boite(s, c, h, col, R=None, **k):
        R = np.eye(3) if R is None else np.array(R); q = np.array([(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)], float) * h; s.solide(np.array(c, float) + q @ R.T, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], col, **k)
    def cylindre(s, c, r, h, col, R=None, n=24, r2=None, **k):
        """Axe = colonne 1 de R (y local), rayon r (r2 au bout +h)."""
        R = np.eye(3) if R is None else np.array(R); t = np.arange(n) * 2 * np.pi / n; r2 = r if r2 is None else r2; a = np.stack([np.cos(t) * r, np.full(n, -h), np.sin(t) * r], 1); b = np.stack([np.cos(t) * r2, np.full(n, h), np.sin(t) * r2], 1); s.solide(np.array(c, float) + np.concatenate([a, b]) @ R.T, [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], col, **k)
    def poly(s, c, R, pts, e, col, **k):
        """Plaque découpée : contour 2D (x, y) dans le plan de R, épaisseur e vers le dehors (-z)."""
        R = np.array(R); n = len(pts); q = np.array([(x, y, 0) for x, y in pts] + [(x, y, -e) for x, y in pts], float); s.solide(np.array(c, float) + q @ R.T, [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], col, **k)
    def vis(s, c, R, r=.17, col="#8d9196"):
        R = np.array(R); s.cylindre(np.array(c, float), r, .05, "#26272a", R=R @ rot(90), biseau=.02, trame=0); s.cylindre(np.array(c, float) - R[:, 2] * .05, r * .72, .05, col, R=R @ rot(90), r2=r * .5, metal=.6, rug=.4, biseau=.02, trame=0)
    def ruban(s, pts, normes, larg, ep, col, photo="Fabric061", pas=5.0, n=11, rug=.9, trame=1.2, fil=None, ton=.45, clair=.12):
        """Sangle tissée le long de pts (déjà lissés) ; normes : dehors de la surface ; bords arrondis, fil cousu éventuel."""
        P_, N_ = np.array(pts, float), norm(np.array(normes, float)); d = norm(np.gradient(P_, axis=0)); b = norm(np.cross(N_, d)); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P_, axis=0), axis=1))]; t = np.linspace(-1, 1, n); u = np.r_[t, t[::-1]]; h = np.r_[ep * (1 - np.abs(t) ** 6 * .8), np.zeros(n)]; G = P_[:, None] + b[:, None] * (u * larg / 2)[None, :, None] + N_[:, None] * h[None, :, None]
        c = np.broadcast_to(hx(col) if isinstance(col, str) else col, (len(P_), 2 * n, 3)).copy(); w = bruit(G.reshape(-1, 3), 1.7, 3, .6, 0, 21).reshape(len(P_), 2 * n); c = c * (1 + .10 * np.sin(l / .055)[:, None, None] * 0 + .35 * w[..., None]); c = c + clair * (np.abs(u) > .86)[None, :, None] * (.5 + 1.2 * np.clip(w, 0, 1))[..., None]
        if fil is not None:
            q = np.zeros((len(P_), 2 * n)); q += (np.abs(np.abs(u)[None] - .66) < .09) * ((np.mod(l / .16, 1) < .62)[:, None]); c = mix(c.reshape(-1, 3), hx(fil), (q * .7).ravel()).reshape(c.shape)
        s.grille(G.transpose(0, 1, 2), np.clip(c, 0, 1), rug, np.stack(np.broadcast_arrays(u[None] * larg / 2, l[:, None]), -1), photo, pas, trame, tour=True, ton=ton)
def lisser(pts, n=60):
    """Points -> courbe douce (Catmull-Rom) à n points réguliers."""
    P_ = np.array(pts, float); Q = np.vstack([2 * P_[0] - P_[1], P_, 2 * P_[-1] - P_[-2]]); out = []
    for i in range(len(P_) - 1):
        a, b, c, d = Q[i:i + 4]; t = np.linspace(0, 1, 40, endpoint=False)[:, None]; out.append(.5 * ((2 * b) + (-a + c) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (-a + 3 * b - 3 * c + d) * t ** 3))
    q = np.vstack(out + [P_[-1:]]); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; x = np.linspace(0, l[-1], n); return np.stack([np.interp(x, l, q[:, k]) for k in range(3)], 1)

# ---------------------------------------------------------------- cuisson dans Blender
def B_(v): v = np.asarray(v, float); return np.stack([-v[..., 0], -v[..., 1], v[..., 2]], -1)
def cuire(t, H, sortie, ech=16, sur=2, extrusion=.66, portee=1.95, gain=1.22, gamma=1.0, clair=True):
    """Range la texture, photographie le modèle détaillé dessus, écrit les fichiers du jeu."""
    import bpy; from mathutils import Vector; t0 = time.time(); W, Ht = t.cote; fs = [f for p in t.pieces.values() for f in p.f]; ou_ = {id(f): n for n, p in t.pieces.items() for f in p.f}
    for p in t.pieces.values(): mo.normales(p.f)
    pts = lambda D: [tuple(max(2, int(round(v * D * f.dens))) for v in f.taille()) for f in fs]; a, b = 3.0, 40.0
    for _ in range(9):
        m = (a + b) / 2
        if mo.ranger(pts(m), W, Ht) is None: b = m
        else: a = m
    ta = pts(a); ou = mo.ranger(ta, W, Ht)
    for f, (w, h), (x, y) in zip(fs, ta, ou): f.uv = np.array([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], float)
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = "CYCLES"; s.cycles.device = "CPU"; s.cycles.samples = ech; s.cycles.use_denoising = False; s.cycles.max_bounces = 3; s.cycles.diffuse_bounces = 2; s.cycles.use_adaptive_sampling = False; s.render.threads_mode = "FIXED"; s.render.threads = int(os.environ.get("FILS", "1"))
    w = bpy.data.worlds.new("ciel"); s.world = w; w.use_nodes = True; n, L_ = w.node_tree.nodes, w.node_tree.links; co = n.new("ShaderNodeTexCoord"); sx = n.new("ShaderNodeSeparateXYZ"); L_.new(co.outputs["Generated"], sx.inputs[0]); mr = n.new("ShaderNodeMapRange"); mr.inputs[1].default_value, mr.inputs[2].default_value = -.7, .8; L_.new(sx.outputs[1], mr.inputs[0]); r = n.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].color = (.17, .15, .13, 1); r.color_ramp.elements[1].color = (.95, 1.0, 1.08, 1); e = r.color_ramp.elements.new(.52); e.color = (.55, .56, .57, 1); L_.new(mr.outputs[0], r.inputs[0]); L_.new(r.outputs[0], n["Background"].inputs[0]); n["Background"].inputs[1].default_value = .95
    for d, en, an in (((0.0, .74, -.60), 2.5, .30), ((0.0, .62, .74), 1.7, .5)): l = bpy.data.lights.new("soleil", "SUN"); l.energy, l.angle, l.color = en, an, (1, .965, .91); o = bpy.data.objects.new("soleil", l); o.rotation_euler = (-Vector(d)).to_track_quat("-Z", "Y").to_euler(); s.collection.objects.link(o)
    mats = {}
    def matiere(k):
        c = (k["photo"], k["trame"], k["metal"], k["ton"])
        if c in mats: return mats[c]
        m = bpy.data.materials.new(str(c)); m.use_nodes = True; n, L_ = m.node_tree.nodes, m.node_tree.links; bs = n["Principled BSDF"]; a = n.new("ShaderNodeVertexColor"); a.layer_name = "Col"; at = n.new("ShaderNodeAttribute"); at.attribute_name = "rug"; L_.new(at.outputs["Fac"], bs.inputs["Roughness"]); bs.inputs["Metallic"].default_value = k["metal"]; out = a.outputs["Color"]; d = PHOTOS / k["photo"]; f = {x.stem.rsplit("_", 1)[-1]: x for x in d.glob("*.jpg")}; ha = f.get("Displacement") or f.get("Roughness")
        if k["trame"] and ha:
            uv = n.new("ShaderNodeUVMap"); uv.uv_map = "photo"; im = n.new("ShaderNodeTexImage"); im.image = bpy.data.images.load(str(ha), check_existing=True); im.image.colorspace_settings.name = "Non-Color"; L_.new(uv.outputs[0], im.inputs[0]); bu = n.new("ShaderNodeBump"); bu.inputs["Strength"].default_value = min(1, .5 * k["trame"]); bu.inputs["Distance"].default_value = .06 * k["trame"]; L_.new(im.outputs[0], bu.inputs["Height"]); L_.new(bu.outputs[0], bs.inputs["Normal"])
            mu = n.new("ShaderNodeMix"); mu.data_type = "RGBA"; mu.blend_type = "MULTIPLY"; mu.inputs[0].default_value = 1; mp = n.new("ShaderNodeMapRange"); mp.inputs[1].default_value, mp.inputs[2].default_value = .2, .75; mp.inputs[3].default_value, mp.inputs[4].default_value = 1 - k["ton"], 1 + k["ton"] * .75; L_.new(im.outputs[0], mp.inputs[0]); L_.new(out, mu.inputs[6]); L_.new(mp.outputs[0], mu.inputs[7]); out = mu.outputs[2]
        if k["photo"] == "VERRE":                                  # rug = saleté et reflets (0 : on voit derrière)
            tr = n.new("ShaderNodeBsdfTransparent"); tr.inputs[0].default_value = (*k["teinte"], 1); mx = n.new("ShaderNodeMixShader"); L_.new(at.outputs["Fac"], mx.inputs[0]); L_.new(tr.outputs[0], mx.inputs[1]); L_.new(bs.outputs[0], mx.inputs[2]); L_.new(mx.outputs[0], n["Material Output"].inputs[0]); L_.new(a.outputs["Color"], bs.inputs["Base Color"]); [L_.remove(l) for l in list(bs.inputs["Roughness"].links)]; bs.inputs["Roughness"].default_value = .35; mats[c] = m; return m
        L_.new(out, bs.inputs["Base Color"]); bs.inputs["Specular IOR Level"].default_value = .35; mats[c] = m; return m
    hauts = []
    for i, k in enumerate(H.l):
        me = bpy.data.meshes.new(f"h{i}"); me.from_pydata([tuple(q) for q in B_(k["v"] + ecart(k["part"], k["piece"]))], [], [tuple(int(z) for z in q) for q in k["f"]]); o = bpy.data.objects.new(f"h{i}", me); s.collection.objects.link(o)
        if not k["lisse"] and k.get("biseau"):
            bpy.context.view_layer.objects.active = o; b_ = o.modifiers.new("b", "BEVEL"); b_.width, b_.segments, b_.limit_method = k["biseau"], k["seg"], "ANGLE"; bpy.ops.object.modifier_apply(modifier="b")
        me.validate()
        if not k["lisse"]:
            import bmesh; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
        ca = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT"); nv = len(me.vertices); c = np.ones((nv, 4), F); c[:, :3] = lin(k["c"]) if len(k["c"]) == nv else lin(k["c"][0]); ca.data.foreach_set("color", c.ravel()); ra = me.attributes.new("rug", "FLOAT", "POINT"); ra.data.foreach_set("value", (k["rug"] if len(k["rug"]) == nv else np.full(nv, k["rug"][0], F)).astype(F))
        ul = me.uv_layers.new(name="photo"); vi = np.empty(len(me.loops), np.int64); me.loops.foreach_get("vertex_index", vi); co_ = np.empty(nv * 3, F); me.vertices.foreach_get("co", co_); co_ = co_.reshape(-1, 3)
        if k["uv"] is not None: q = k["uv"][vi]
        else: no = np.empty(len(me.polygons) * 3, F); me.polygons.foreach_get("normal", no); no = np.abs(no.reshape(-1, 3)); lt = np.empty(len(me.polygons), np.int64); me.polygons.foreach_get("loop_total", lt); ax = np.repeat(no.argmax(1), lt); z = co_[vi]; q = np.where((ax == 0)[:, None], z[:, [2, 1]], np.where((ax == 1)[:, None], z[:, [0, 2]], z[:, [0, 1]])) / k.get("pas", 8.0)
        ul.data.foreach_set("uv", q.astype(F).ravel()); me.polygons.foreach_set("use_smooth", np.full(len(me.polygons), bool(k["lisse"]))); me.materials.append(matiere(k)); hauts.append(o)
    for o in bpy.data.objects: o.select_set(False)
    for o in hauts: o.select_set(True)
    bpy.context.view_layer.objects.active = hauts[0]
    if len(hauts) > 1: bpy.ops.object.join()
    haut = bpy.context.view_layer.objects.active
    V, Fq, UV, NN = [], [], [], []
    for f in fs:                                                   # mêmes deux triangles que le jeu
        for tr in ((0, 1, 2), (2, 3, 0)):
            q = f.p[list(tr)]
            if np.linalg.norm(np.cross(q[1] - q[0], q[2] - q[0])) < 1e-7: continue
            k = len(V); V += [tuple(z) for z in B_(q + ecart(f.part, ou_[id(f)]))]; Fq.append((k, k + 1, k + 2)); UV += [(f.uv[j][0] / W, 1 - f.uv[j][1] / Ht) for j in tr]; NN += [tuple(z) for z in B_(f.vn[list(tr)])]
    me = bpy.data.meshes.new("bas"); me.from_pydata(V, [], Fq); ul = me.uv_layers.new(name="uv"); ul.data.foreach_set("uv", np.array(UV, F).ravel()); me.polygons.foreach_set("use_smooth", np.ones(len(Fq), bool)); me.normals_split_custom_set([tuple(z) for z in NN]); bas = bpy.data.objects.new("bas", me); s.collection.objects.link(bas); im = bpy.data.images.new("cuit", W * sur, Ht * sur, alpha=True, float_buffer=True); mt_ = bpy.data.materials.new("cible"); mt_.use_nodes = True; nd = mt_.node_tree.nodes.new("ShaderNodeTexImage"); nd.image = im; mt_.node_tree.nodes.active = nd; me.materials.append(mt_)
    # sens des facettes : la normale géométrique doit aller dehors comme celle du modèle
    for o in bpy.data.objects: o.select_set(False)
    haut.select_set(True); bas.select_set(True); bpy.context.view_layer.objects.active = bas; b = s.render.bake; b.use_selected_to_active, b.cage_extrusion, b.max_ray_distance, b.margin, b.use_clear = True, extrusion, portee, 3 * sur, True
    print(f"[{t.nom}] {len(haut.data.polygons)} facettes détaillées, {len(fs)} facettes du jeu, densité {a:.1f}, scène {time.time() - t0:.0f} s", flush=True); bpy.ops.object.bake(type="COMBINED")
    z = np.array(im.pixels[:], F).reshape(Ht * sur, W * sur, 4)[::-1].reshape(Ht, sur, W, sur, 4); a_ = (z[..., 3:] > .5).astype(F); z = np.concatenate([(z[..., :3] * a_).sum((1, 3)) / np.maximum(a_.sum((1, 3)), 1), a_.mean((1, 3))], -1); rgb = np.clip(z[..., :3] * gain, 0, None); rgb = np.where(rgb <= .0031308, 12.92 * rgb, 1.055 * np.clip(rgb, 1e-6, None) ** (1 / 2.4) - .055) ** gamma; vide = z[..., 3] < .02; al = np.ones((Ht, W), F)
    if vide.any() and (~vide).any(): rgb[vide] = rgb[~vide].mean(0)
    for f in fs:
        if "dessous" in f.nom:                                    # dessous du bord : jamais de point noir ou de grain (rayon parti dans le chèche)
            (x, y), (x2, y2) = f.uv[0].astype(int), f.uv[2].astype(int); q = rgb[y:y2, x:x2]; l = q.max(2); m = l > .10; r = (np.median(q[m], 0) if m.sum() > 12 else np.array((.16, .15, .13), F)) * .62; k = np.linspace(1, .55, y2 - y)[:, None, None]; rgb[y:y2, x:x2] = np.where((l > .10)[..., None], q * .55 + r * .45, r) * k
        if f.peint: (x, y), (x2, y2) = f.uv[0].astype(int), f.uv[2].astype(int); rgb[y:y2, x:x2], al[y:y2, x:x2] = f.peint(rgb[y:y2, x:x2], al[y:y2, x:x2], x2 - x, y2 - y)
        if "trou" in f.sans: (x, y), (x2, y2) = f.uv[0].astype(int), f.uv[2].astype(int); al[y:y2, x:x2] = (z[y:y2, x:x2, 3] > .5) & (rgb[y:y2, x:x2].max(2) > .075)      # bord intérieur de l'ourlet, noir : ouvert aussi
    k = np.pad(rgb, ((1, 1), (1, 1), (0, 0)), mode="edge"); fl = (k[:-2, 1:-1] + k[2:, 1:-1] + k[1:-1, :-2] + k[1:-1, 2:]) / 4; rgb = np.clip(rgb + (rgb - fl) * .45, 0, 1)
    from PIL import Image; d = sortie / "textures/models/armor"; d.mkdir(parents=True, exist_ok=True); Image.fromarray((np.dstack([rgb, al]) * 255 + .5).astype(np.uint8), "RGBA").save(d / f"{getattr(t, 'image', t.nom)}.png", optimize=True); mo.ecrire(t, sortie); print(f"[{t.nom}] {mo.compte(t)} cuit en {time.time() - t0:.0f} s", flush=True)
