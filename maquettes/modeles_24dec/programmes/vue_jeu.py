"""Même personnage, éclairé comme dans Minecraft (deux lumières fixes, ambiance 0,4, aucune ombre portée) : ce que donnera le jeu en plein jour.   python vue_jeu.py [largeur]"""
import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np

import fiche
import jeu
from fiche import zyx

FINAL = Path("TRAVAIL/modeles/armures/final")
fiche.source = lambda v, t, p, _s=fiche.source: (FINAL / f"armor/{t}/{p}.json", FINAL) if v == "nouvelle" else _s(v, t, p)
L0, L1 = np.array([0.2, 1.0, -0.7]), np.array([-0.2, 1.0, 0.7])
L0, L1 = L0 / np.linalg.norm(L0), L1 / np.linalg.norm(L1)


def lumiere(n):
    return np.minimum(1, 0.4 + 0.6 * (np.maximum(0, n @ L0) + np.maximum(0, n @ L1)))


def eclaire(o, yaw):
    """Remplace la matière par image x lumière du jeu (par face)."""
    me = o.data
    R = np.array([[math.cos(yaw), 0, math.sin(yaw)], [0, 1, 0], [-math.sin(yaw), 0, math.cos(yaw)]])
    c = np.array([v.co for v in me.vertices]).mean(0)
    at = me.color_attributes.new("lum", "FLOAT_COLOR", "CORNER")
    for p in me.polygons:
        n = np.array(p.normal)
        if n @ (np.array(p.center) - c) < 0:
            n = -n
        k = float(lumiere(R @ n)) ** 2.2
        for i in p.loop_indices:
            at.data[i].color = (k, k, k, 1)
    m = me.materials[0]
    N, L = m.node_tree.nodes, m.node_tree.links
    b = N["Principled BSDF"]
    vc = N.new("ShaderNodeVertexColor")
    vc.layer_name = "lum"
    mx = N.new("ShaderNodeMix")
    mx.data_type, mx.blend_type = "RGBA", "MULTIPLY"
    mx.inputs[0].default_value = 1
    if b.inputs["Base Color"].links:
        L.new(b.inputs["Base Color"].links[0].from_socket, mx.inputs[6])
    else:
        mx.inputs[6].default_value = b.inputs["Base Color"].default_value
    L.new(vc.outputs[0], mx.inputs[7])
    e = N.new("ShaderNodeEmission")
    L.new(mx.outputs[2], e.inputs[0])
    s = N["Material Output"]
    if b.inputs["Alpha"].links:
        t, x = N.new("ShaderNodeBsdfTransparent"), N.new("ShaderNodeMixShader")
        L.new(b.inputs["Alpha"].links[0].from_socket, x.inputs[0])
        L.new(t.outputs[0], x.inputs[1])
        L.new(e.outputs[0], x.inputs[2])
        L.new(x.outputs[0], s.inputs[0])
    else:
        L.new(e.outputs[0], s.inputs[0])


W = int(sys.argv[1]) if len(sys.argv) > 1 else 420
for v, pieces in (("actuelle", fiche.PIECES), ("nouvelle", fiche.PIECES + ("face",))):
    for vue, a in (("face", -34), ("dos", 146)):
        fiche.scene(8, W, int(W * 1.42))
        l = fiche.personnage(fiche.TIR)
        for p in pieces:
            l += fiche.mailles(v, "vipere", p, fiche.TIR)[0]
        l.append(fiche.arme_en_main(fiche.TIR))
        for o in l:
            eclaire(o, math.radians(a))
        fiche.tourner(l, a)
        fiche.camera(l, W, int(W * 1.42), haut=6, cadre=((0, 16.6, 0), 41.5))
        bpy.context.scene.render.filepath = str(fiche.VUES / f"jeu_{v}_{vue}.png")
        bpy.ops.render.render(write_still=True)
        print("[jeu]", v, vue, flush=True)
