#!/usr/bin/env python3
"""
Blocs, blocs-entités, entités et objets présents dans les mondes d'un serveur (LECTURE SEULE) : sert à savoir ce qui est vraiment
utilisé avant de retirer un modèle, une texture ou un objet (24/12, « grand tri »).

    python outils/blocs_monde.py <dossier du monde> [--sortie compte.json]

Lit tous les dossiers region/ et entities/ trouvés sous le dossier donné (monde principal et dimensions). Le résultat ne contient que des
identifiants et des nombres, par monde : jamais un pseudo, un UUID, un texte de pancarte, un nom d'objet ni une position. Un monde dont le
nom n'est pas un mot simple (planque ou instance au nom d'un joueur) est compté avec ses pareils sous « <mod>/* ».
Besoin : numpy.
"""
import argparse
import collections
import gzip
import json
import os
import re
import struct
import sys
import zlib
from multiprocessing import Pool
from pathlib import Path

import numpy as np

ID = re.compile(r"^[a-z0-9_.-]+:[a-z0-9_./-]+$")
# champs d'un bloc-entité ou d'un objet qui disent une variante ; valeur gardée seulement si c'est un mot technique
# (jamais « skin », « nom », « proprietaire »… : ils peuvent porter un pseudo)
VARIANTE = re.compile(r"^(type|genre|kind|variant|variante|modele|camo|sorte|niveau|tier|categorie|gunid|ammoid|attachmentid|blockid|meleeid)$", re.I)
MOT = re.compile(r"^[a-z0-9_.:/-]{1,60}$")
UNPACK = struct.unpack_from


def nbt(b):
    """NBT d'un morceau (tableaux rendus par numpy)."""
    p = 0

    def texte():
        nonlocal p
        n = UNPACK(">H", b, p)[0]
        v = b[p + 2:p + 2 + n].decode("utf-8", "replace")
        p += 2 + n
        return v

    def val(t):
        nonlocal p
        if t == 8:
            return texte()
        if t == 10:
            o = {}
            while True:
                tt = b[p]
                p += 1
                if tt == 0:
                    return o
                k = texte()
                o[k] = val(tt)
        if t == 9:
            tt = b[p]
            n = UNPACK(">i", b, p + 1)[0]
            p += 5
            return [val(tt) for _ in range(n)] if tt else []
        if t in (1, 2, 3, 4, 5, 6):
            f, l = {1: (">b", 1), 2: (">h", 2), 3: (">i", 4), 4: (">q", 8), 5: (">f", 4), 6: (">d", 8)}[t]
            v = UNPACK(f, b, p)[0]
            p += l
            return v
        n = UNPACK(">i", b, p)[0]
        p += 4
        d, l = {7: ("u1", 1), 11: (">i4", 4), 12: (">u8", 8)}[t]
        v = np.frombuffer(b, d, n, p)
        p += n * l
        return v

    p = 1
    texte()
    return val(b[0])


def morceaux(f):
    r = f.read_bytes()
    if len(r) < 8192:
        return
    for i in range(1024):
        off = UNPACK(">I", r, 4 * i)[0] >> 8
        if not off or off * 4096 + 5 > len(r):
            continue
        l, k = UNPACK(">I", r, off * 4096)[0], r[off * 4096 + 4]
        d = r[off * 4096 + 5:off * 4096 + 4 + l]
        try:
            if k & 128:      # morceau trop gros : fichier .mcc à part
                x, z = (int(v) for v in f.stem.split(".")[1:3])
                d = f.with_name("c.%d.%d.mcc" % (x * 32 + i % 32, z * 32 + i // 32)).read_bytes()
            yield nbt(zlib.decompress(d) if k & 127 == 2 else gzip.decompress(d) if k & 127 == 1 else d)
        except Exception:
            yield None


def objets(v, c):
    """Objets rangés dans un bloc-entité ou une entité, à toute profondeur."""
    if isinstance(v, dict):
        i = v.get("id")
        if isinstance(i, str) and ID.match(i) and ("Count" in v or "count" in v):
            c[i] += 1
            t = v.get("tag")
            if isinstance(t, dict):
                for k, w in t.items():
                    if isinstance(w, str) and VARIANTE.match(k) and MOT.match(w):
                        c["%s{%s=%s}" % (i, k, w)] += 1
        for w in v.values():
            if isinstance(w, (dict, list)):
                objets(w, c)
    elif isinstance(v, list):
        for w in v:
            if isinstance(w, (dict, list)):
                objets(w, c)


def region(f):
    f = Path(f)
    blocs, etats, be, ent, obj, rates = (collections.Counter() for _ in range(6))
    for n in morceaux(f):
        if n is None:
            rates["morceaux illisibles"] += 1
            continue
        for s in n.get("sections", []) if f.parent.name == "region" else []:
            bs = s.get("block_states")
            if not bs or not len(bs.get("palette", ())):
                continue
            pal, dat = bs["palette"], bs.get("data")
            if len(pal) == 1 or dat is None:
                cc = [4096]
            else:
                b = max(4, (len(pal) - 1).bit_length())
                v = (dat.astype(np.uint64)[:, None] >> (np.arange(64 // b, dtype=np.uint64) * np.uint64(b))) & np.uint64((1 << b) - 1)
                cc = np.bincount(v.ravel()[:4096].astype(np.int64), minlength=len(pal))
            for j, p in enumerate(pal):
                if j < len(cc) and cc[j]:
                    blocs[p["Name"]] += int(cc[j])
                    if not p["Name"].startswith("minecraft:"):
                        q = ",".join("%s=%s" % kv for kv in sorted((p.get("Properties") or {}).items())
                                     if kv[0] not in ("facing", "waterlogged", "powered", "open", "half", "axis", "rotation"))
                        if q:
                            etats["%s[%s]" % (p["Name"], q)] += int(cc[j])
        for o in n.get("block_entities", []):
            i = o.get("id")
            be[i] += 1
            for k, w in o.items():
                if VARIANTE.match(k) and (isinstance(w, int) or isinstance(w, str) and MOT.match(w)):
                    be["%s{%s=%s}" % (i, k, w)] += 1
            objets({k: w for k, w in o.items() if k != "id"}, obj)
        for o in n.get("Entities", []) if f.parent.name == "entities" else []:
            ent[o.get("id")] += 1
            objets({k: w for k, w in o.items() if k != "id"}, obj)
    return f, blocs, etats, be, ent, obj, rates


def monde(racine, f):
    r = f.parent.parent.relative_to(racine).parts
    if not r or r[0] != "dimensions":
        return "/".join(r) or "carte"
    nom = "/".join(r[1:])
    return nom if re.fullmatch(r"[a-z_]+/[a-z_]{1,30}\d{0,2}", nom) else r[1] + "/*"


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("dossier", type=Path)
    a.add_argument("--sortie", type=Path)
    a = a.parse_args()
    fs = sorted((f for d in ("region", "entities") for f in a.dossier.rglob(d + "/*.mca")), key=lambda f: -f.stat().st_size)
    if not fs:
        sys.exit("aucun fichier .mca sous le dossier donné")
    noms = ("blocs", "etats", "blocs_entites", "entites", "objets", "illisibles")
    out = {}
    with Pool(os.cpu_count()) as p:
        for f, *c in p.imap_unordered(region, map(str, fs)):
            m = out.setdefault(monde(a.dossier, f), {n: collections.Counter() for n in noms} | {"fichiers": 0})
            m["fichiers"] += 1
            for n, v in zip(noms, c):
                m[n].update(v)
    for n, m in sorted(out.items()):
        print("%s : %d fichiers, %d sortes de blocs, %d blocs-entités, %d entités, %d objets rangés%s" % (
            n, m["fichiers"], len(m["blocs"]), sum(v for k, v in m["blocs_entites"].items() if "{" not in str(k)), sum(m["entites"].values()),
            sum(v for k, v in m["objets"].items() if "{" not in k), " ; %d morceaux illisibles" % sum(m["illisibles"].values()) if m["illisibles"] else ""))
    if a.sortie:
        a.sortie.write_text(json.dumps({n: {k: (dict(v.most_common()) if isinstance(v, collections.Counter) else v) for k, v in m.items()} for n, m in out.items()},
                                       ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()
