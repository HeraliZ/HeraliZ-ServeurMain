"""Check every block of a map against the blocks that exist: modded ids need a blockstate file in the repository
assets (heraliz_decors, heralisz_utils, heralizcasino) or in the cfm jar; vanilla ids are checked against the 1.20.1
table. Refuses what must never be in an arena (loot containers, base pieces) and what the owner refuses to see. Also checks the block-state properties of modded blocks against their blockstate variants.
Usage: python valider_xl.py [map id ...] (the four tournament maps by default)."""
import glob, json, os, sys, zipfile
import nbt_lecture as nl
import xl_lib as xl

from chemins_cartes import CARTES, DEPOT, DONNEES

REPO = str(DEPOT)
# every block of Minecraft 1.20.1 (table of the new island)
VANILLE_OK = {k.split(":")[1] for k in json.load(open(os.path.join(REPO, "outils", "ile", "donnees", "blocs_minecraft.json"), encoding="utf-8"))}
# never in an arena: loot containers, base pieces, command blocks and the like (24/12)
INTERDITS = ("heraliz_loot:", "crac:", "minecraft:command_block", "minecraft:spawner", "minecraft:structure_block", "minecraft:chest",
             "minecraft:tnt", "minecraft:barrier")
# refused by the owner (24/12): orange, blue or green tin roofs, trees made of leaf blocks, checkerboards
REFUSES = ("tole_toit_rouille", "tole_toit_bleue", "tole_toit_verte", "_leaves", "damier", "minecraft:magenta_wool")


def blockstates_moddes():
    ok = {}
    for ns in ("heraliz_decors", "heralisz_utils", "heralizcasino"):
        for f in glob.glob(os.path.join(REPO, "modules", "*", "src", "client", "resources", "assets", ns, "blockstates", "*.json")):
            ok[ns + ":" + os.path.basename(f)[:-5]] = json.load(open(f))
    for j in glob.glob(os.path.join(REPO, "serveur", "mods-tiers", "cfm-*.jar")):
        z = zipfile.ZipFile(j)
        for n in z.namelist():
            if n.startswith("assets/cfm/blockstates/") and n.endswith(".json"):
                ok["cfm:" + n.split("/")[-1][:-5]] = json.loads(z.read(n))
    return ok


def props_connues(bs):
    keys = {}
    for k in bs.get("variants", {}):
        for kv in k.split(","):
            if "=" in kv:
                a, b = kv.split("=")
                keys.setdefault(a, set()).add(b)
    for part in bs.get("multipart", []):
        w = part.get("when", {})
        for c in w.get("OR", [w]):
            for a, b in c.items():
                keys.setdefault(a, set()).update(str(b).split("|"))
    return keys


def sans_matiere(e):
    """Shape of a state without its material: kind of block for slabs and stairs, whole name for the rest."""
    n, _, p = e.partition("[")
    if n.endswith("neon_plafonnier"):              # a tube seen from below is the same both ways
        return n
    for fin, genre in (("_slab", "dalle"), ("_dalle", "dalle"), ("_stairs", "escalier"), ("_escalier", "escalier")):
        if n.endswith(fin):
            return genre + "[" + ",".join(sorted(p.rstrip("]").split(",")))
    return n + "[" + ",".join(sorted(p.rstrip("]").split(",")))


def main(ident):
    size, palette, blocs, racine = nl.structure(os.path.join(str(DONNEES), "structures", ident + ".nbt"))
    modd = blockstates_moddes()
    pb = 0
    noms = sorted({p.split("[")[0] for p in palette})
    for n in noms:
        ns, b = n.split(":")
        if n.startswith(INTERDITS):
            print("never in an arena:", n); pb += 1
        if any(k in n for k in REFUSES):
            print("refused by the owner:", n); pb += 1
        if ns == "minecraft":
            if b not in VANILLE_OK:
                print("vanilla id not in the checked list:", n); pb += 1
        elif n not in modd:
            print("UNKNOWN modded block:", n); pb += 1
    for e in racine["palette"]:
        n = e["Name"]
        if n in modd and e.get("Properties"):
            kp = props_connues(modd[n])
            for k, v in e["Properties"].items():
                autorise = kp.get(k, set())
                if autorise and autorise <= {"true", "false"}:
                    autorise = {"true", "false"}
                if kp and k in kp and v not in autorise:
                    print("bad value", n, k, v, "allowed", sorted(kp[k])); pb += 1
    # the two halves have exactly the same shapes, turned around (only the colours change): nobody has a better side
    if "clashwar_" in ident[:9]:
        etats = [e["Name"] + ("[" + ",".join(f"{k}={v}" for k, v in sorted(e["Properties"].items())) + "]" if e.get("Properties") else "") for e in racine["palette"]]
        formes = [("plein", "plein") if xl.plein(e) else (sans_matiere(e), sans_matiere(xl.tourner180(e))) for e in etats]
        cases = {tuple(o["pos"]): formes[o["state"]] for o in racine["blocks"]}
        faux = [p for p, f in cases.items() if cases.get((size[0] - 1 - p[0], p[1], size[2] - 1 - p[2]), ("", ""))[0] != f[1]]
        if faux:
            print("the two halves differ:", len(faux), "cells, e.g.", sorted(faux)[:4]); pb += 1
    # sand and gravel over nothing fall out of the arena as soon as it is placed: a hole to the void
    par_place = {tuple(o["pos"]): racine["palette"][o["state"]]["Name"] for o in racine["blocks"]}
    trous = sum(1 for (x, y, z), n in par_place.items() if n in ("minecraft:sand", "minecraft:gravel", "minecraft:red_sand")
                and par_place.get((x, y - 1, z), "minecraft:light") == "minecraft:light")
    if trous:
        print("sand or gravel over nothing (holes in the floor):", trous); pb += 1
    print(f"{ident}: {len(noms)} block ids, {len(palette)} states, {len(blocs)} blocks, {pb} problem(s)")
    return pb


if __name__ == "__main__":
    sys.exit(1 if sum(main(c) for c in (sys.argv[1:] or CARTES + ["lobby_clashwar"])) else 0)
