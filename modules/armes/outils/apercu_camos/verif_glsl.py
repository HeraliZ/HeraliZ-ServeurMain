#!/usr/bin/env python3
"""Compile et lie chaque programme camo du mod (camo_<id>.fsh avec ses sommets : camo.vsh ou, pour les couteaux par paliers,
camo_<id>.vsh ; c'est son .json qui le dit) avec un vrai compilateur OpenGL de bureau (#version 150, profil cœur), comme le jeu :
une erreur ici serait un écran noir ou un plantage chez les joueurs.

    python3 verif_glsl.py                        (PC avec écran, ou machine sans écran avec Mesa EGL ; pip install moderngl)

Les fichiers inclus par Minecraft (#moj_import <fog.glsl>, <light.glsl>) sont remplacés par des fonctions de même
signature, suffisantes pour compiler (le contrôle porte sur notre code, pas sur celui de Minecraft).
"""
import json
import re
import sys
from pathlib import Path

import moderngl
from PIL import Image

# dessins des skins hors des assets du jeu (étape 2 des skins protégés, 21/11)
CORE = Path(__file__).resolve().parents[2] / "dessins" / "heralisz_camo" / "shaders" / "core"
# planche de dessins lue par les programmes qui déclarent Sampler7
PLANCHE = Path(__file__).resolve().parents[2] / "src" / "client" / "resources" / "assets" / "heralisz_camo" / "textures" / "decor" / "dessins.png"

IMPORTS = {
    "fog.glsl": """
vec4 linear_fog(vec4 c, float d, float s, float e, vec4 f) { return d <= s ? c : vec4(mix(c.rgb, f.rgb, f.a * smoothstep(s, e, d)), c.a); }
float fog_distance(mat4 m, vec3 p, int shape) { return length((m * vec4(p, 1.0)).xyz); }
""",
    "light.glsl": """
vec4 minecraft_mix_light(vec3 l0, vec3 l1, vec3 n, vec4 c) { return vec4(c.rgb * min(1.0, (max(0.0, dot(normalize(l0), n)) + max(0.0, dot(normalize(l1), n))) * 0.6 + 0.4), c.a); }
""",
}


def pretraiter(src):
    return re.sub(r"#moj_import <([a-z_]+\.glsl)>", lambda m: IMPORTS[m.group(1)], src)


def sommets_de(nom):
    """Fichier des sommets d'un programme, d'après son .json (comme Minecraft)."""
    return CORE / (json.loads((CORE / (nom + ".json")).read_text(encoding="utf-8"))["vertex"].split(":")[1] + ".vsh")


def planche():
    """Programmes qui lisent la planche de dessins ; l'image doit alors exister, au bon format (sinon leurs skins restent sans effet)."""
    lisent = [f.stem for f in CORE.glob("camo_*.json") if '"Sampler7"' in f.read_text(encoding="utf-8")]
    if not lisent:
        return 0
    if not PLANCHE.exists():
        print("ECHEC : %d programmes lisent la planche de dessins, absente (%s)" % (len(lisent), PLANCHE.name))
        return 1
    im = Image.open(PLANCHE)
    if im.size != (1024, 1024) or im.mode != "RGBA":
        print("ECHEC : planche de dessins %s %s, attendu (1024, 1024) RGBA" % (im.size, im.mode))
        return 1
    vides = [c for c, x in zip("RVBA", im.split()) if x.getextrema()[1] <= 128]
    print("planche de dessins : lue par %d programmes%s" % (len(lisent), ", canaux vides : " + " ".join(vides) if vides else ""))
    return 0


def main():
    try:
        ctx = moderngl.create_standalone_context(require=330)
    except Exception:
        ctx = moderngl.create_standalone_context(backend="egl", require=330)
    print("OpenGL :", ctx.info["GL_RENDERER"], ctx.info["GL_VERSION"])
    echecs = 0
    total = 0
    for f in sorted(CORE.glob("camo_*.fsh"), key=lambda f: int(re.sub(r"\D", "", f.stem))):
        total += 1
        try:
            ctx.program(vertex_shader=pretraiter(sommets_de(f.stem).read_text(encoding="utf-8")),
                        fragment_shader=pretraiter(f.read_text(encoding="utf-8"))).release()
        except Exception as e:
            echecs += 1
            print("ECHEC", f.name, str(e)[:3000])
    print("%d / %d programmes compilés et liés" % (total - echecs, total))
    echecs += planche()
    sys.exit(1 if echecs else 0)


if __name__ == "__main__":
    main()
