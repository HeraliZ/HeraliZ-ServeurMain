#!/usr/bin/env python3
"""Contrôle de l'écran de fumée et du gaz : ils doivent cacher au moins autant qu'avant, pieds compris, au même endroit.   python opacite.py <dossier de travail>

Compile Opacite.java avec les vraies classes Nuee et Recettes et les réglages lus dans NueeRendu.bouffee, puis compare à l'ancienne bouffée
(BigSmokeParticle, images smoke_0 à smoke_3). À relancer après tout changement de Nuages, de NueeRendu.bouffee, de Nuee ou de nuee.png. 0 cas exigé.
"""
import re
import subprocess
import sys
from pathlib import Path

MONDE = Path(__file__).resolve().parents[2]
CLIENT = MONDE / "src/client"


def main():
    d = Path(sys.argv[1])
    (d / "classes").mkdir(parents=True, exist_ok=True)
    s = (CLIENT / "java/fr/heraliz/airstrike/client/fx/NueeRendu.java").read_text(encoding="utf-8")
    e = re.search(r"ECRAN_0 = ([0-9.f]+), ECRAN_1 = ([0-9.f]+)", s)
    i = s.index("        NUEE.taille(i, o.size()")
    b = s[i:s.index("\n    }", i)]
    for a, c in (("NUEE.", "n."), ("o.size()", "(float) size"), ("o.rise()", "(float) rise"), ("o.alpha()", "(float) al"), ("ECRAN_0", e[1]), ("ECRAN_1", e[2]),
                 ("Math.round(o.r() * 255) << 16 | Math.round(o.g() * 255) << 8 | Math.round(o.b() * 255)", "0xD0D0D6")):
        b = b.replace(a, c)
    t = (Path(__file__).parent / "Opacite.java").read_text(encoding="utf-8").replace("        REGLAGE", b)
    (d / "Opacite.java").write_text(t, encoding="utf-8")
    fx = CLIENT / "java/fr/heraliz/airstrike/client/fx"
    subprocess.run(["javac", "-encoding", "UTF-8", "-d", str(d / "classes"), str(fx / "Nuee.java"), str(fx / "Recettes.java"), str(d / "Opacite.java")], check=True, stderr=subprocess.DEVNULL)
    im = CLIENT / "resources/assets/airstrike/textures"
    r = subprocess.run(["java", "-Xmx500m", "-Dstdout.encoding=UTF-8", "-cp", str(d / "classes"), "Opacite", str(im / "effets/nuee.png"), str(im / "particle")], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, encoding="utf-8")
    print(r.stdout)
    sys.exit(0 if r.stdout.rstrip().endswith("0 cas moins opaques qu'avant") and "\n0 cas" in r.stdout else 1)


if __name__ == "__main__":
    main()
