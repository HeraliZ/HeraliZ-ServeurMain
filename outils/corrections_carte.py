#!/usr/bin/env python3
"""Contrôle les corrections de la carte (24/12) : serveur/config/heraliz_carte/corrections/<id>.json, posées en jeu par
« /carte corrections poser <id|tout> » (fr.heraliz.carte.serveur.CorrectionsCarte) et annulables.

    python outils/corrections_carte.py                                  contrôle de forme (verifier.py le lance pour « monde »)
    python outils/corrections_carte.py --carte <monde>/region           compare aussi chaque « état attendu » à une copie de la carte
    python outils/corrections_carte.py --ranger <dossier> [<id>...]     recopie ici des corrections préparées ailleurs, compressées (.json.gz)

Format : {"id", "titre", "pourquoi", "monde", "contenus", "etats": [...], "changements": [[x, y, z, attendu, voulu], ...]} ; attendu et voulu :
un état en toutes lettres, ou sa place dans "etats". Un état s'écrit comme dans le monde, toutes ses propriétés par ordre alphabétique :
minecraft:oak_stairs[facing=north,half=bottom,shape=straight,waterlogged=false].
Refusé : un bloc en double (dans un fichier ou entre deux fichiers), un changement qui ne change rien, plus de 400 000 blocs, un bloc qui sert
au jeu ; un bloc à contenu (coffre, conteneur de loot) seulement si le fichier dit "contenus": true (bâtiment supprimé ou refait).
"""
import gzip
import json
import re
import struct
import sys
import zlib
from functools import lru_cache
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
DOSSIER = Path(__file__).resolve().parent.parent / "serveur" / "config" / "heraliz_carte" / "corrections"
ETAT = re.compile(r"^[a-z0-9_.-]+:[a-z0-9_./-]+(\[[a-z0-9_]+=[a-z0-9_]+(,[a-z0-9_]+=[a-z0-9_]+)*\])?$")
MAX = 400_000
# blocs qui servent au jeu : jamais posés ni retirés par une correction
INTERDITS = re.compile(r"^(heralisz_bunker|crac|heraliz_quetes|heraliz_extraction|heraliz_recolte|heralizcrates|"
                       r"heralisz_clans|heraliz_clashwar|heralisz_armory|heraliz_armory):|"
                       r"^minecraft:(spawner|command_block|chain_command_block|repeating_command_block|structure_block|jigsaw|beacon|bedrock)(\[|$)")
# blocs à contenu : seulement avec "contenus": true (sur la carte, le mobilier du casino ne sert que de décor : lampes, néons, tabourets)
CONTENU = re.compile(r"^(heraliz_loot|heralizcasino):|^minecraft:(chest|trapped_chest|barrel|.*shulker_box|furnace|blast_furnace|smoker|hopper|dispenser|dropper|"
                     r"brewing_stand|ender_chest)(\[|$)")


def lire(f):
    """Le fichier (.json ou .json.gz), états remis en toutes lettres."""
    b = f.read_bytes()
    o = json.loads(gzip.decompress(b) if f.suffix == ".gz" else b)
    e = o.get("etats") or []
    o["changements"] = [[*c[:3], *(e[v] if isinstance(v, int) else v for v in c[3:])] for c in o["changements"]]
    return o


def nom(f):
    return f.name.split(".")[0]


def controler(f):
    """Liste des défauts d'un fichier (vide : bon)."""
    d = []
    try:
        o = lire(f)
        l = o["changements"]
        if o["id"] != nom(f) or not re.fullmatch(r"[a-z0-9_]{1,48}", nom(f)):
            d.append("id différent du nom du fichier, ou nom refusé (a-z, 0-9, _)")
        if not o.get("titre") or not re.fullmatch(r"[a-z0-9_]+:[a-z0-9_]+", o["monde"]):
            d.append("titre ou monde absent")
    except (ValueError, KeyError, TypeError, IndexError, OSError) as e:
        return ["illisible : %r" % e]
    if not l or len(l) > MAX:
        d.append("%d blocs" % len(l))
    vus = set()
    for c in l:
        if len(c) != 5 or not all(isinstance(v, int) for v in c[:3]) or not -64 <= c[1] <= 319:
            d.append("ligne refusée : %s" % c)
        elif tuple(c[:3]) in vus:
            d.append("bloc en double : %s" % c[:3])
        elif c[3] == c[4]:
            d.append("ne change rien : %s" % c)
        elif not ETAT.match(c[3]) or not ETAT.match(c[4]):
            d.append("état mal écrit : %s" % c)
        elif INTERDITS.match(c[3]) or INTERDITS.match(c[4]):
            d.append("bloc qui sert au jeu : %s" % c)
        elif not o.get("contenus") and (CONTENU.match(c[3]) or CONTENU.match(c[4])):
            d.append("bloc à contenu sans \"contenus\": true : %s" % c)
        else:
            for e in c[3:]:
                p = re.findall(r"([a-z0-9_]+)=", e)
                if p != sorted(p):
                    d.append("propriétés pas dans l'ordre : %s" % e)
        vus.add(tuple(c[:3]))
        if len(d) > 12:
            break
    return d


class Carte:
    """Lecture d'une copie de la carte (fichiers region/r.X.Z.mca), rien n'est écrit."""

    def __init__(self, dossier):
        self.d = Path(dossier)
        self.region = lru_cache(32)(self._region)
        self.section = lru_cache(20000)(self._section)
        self.troncon = lru_cache(2048)(self._troncon)

    def _region(self, rx, rz):
        f = self.d / ("r.%d.%d.mca" % (rx, rz))
        return f.read_bytes() if f.exists() and f.stat().st_size > 8192 else None

    def _troncon(self, cx, cz):
        r = self.region(cx >> 5, cz >> 5)
        if not r:
            return None
        o = struct.unpack_from(">I", r, 4 * ((cx & 31) + (cz & 31) * 32))[0] >> 8
        if not o:
            return None
        n, c = struct.unpack_from(">IB", r, o * 4096)
        b = r[o * 4096 + 5:o * 4096 + 4 + n]
        return {s["Y"]: s["block_states"] for s in nbt(zlib.decompress(b) if c == 2 else gzip.decompress(b) if c == 1 else b)["sections"]
                if "block_states" in s}

    def _section(self, cx, cy, cz):
        t = self.troncon(cx, cz)
        s = t.get(cy) if t else None
        if s is None:
            return None
        pal = [p["Name"] + ("[%s]" % ",".join("%s=%s" % kv for kv in sorted(p["Properties"].items())) if p.get("Properties") else "")
               for p in s["palette"]]
        return pal, s.get("data")

    def etat(self, x, y, z):
        s = self.section(x >> 4, y >> 4, z >> 4)
        if s is None:
            return None
        pal, dat = s
        if len(pal) == 1 or dat is None:
            return pal[0]
        b = max(4, (len(pal) - 1).bit_length())
        q, m = divmod(((y & 15) * 16 + (z & 15)) * 16 + (x & 15), 64 // b)
        return pal[(dat[q] >> (b * m)) & ((1 << b) - 1)]


def nbt(b):
    p = 0

    def rd(f, n):
        nonlocal p
        v = struct.unpack_from(">" + f, b, p)[0]
        p += n
        return v

    def octets(n):
        nonlocal p
        v = b[p:p + n]
        p += n
        return v

    def val(t):
        nonlocal p
        if t in (1, 2, 3, 4, 5, 6):
            return rd("bhiqfd"[t - 1], (1, 2, 4, 8, 4, 8)[t - 1])
        if t == 7:
            return octets(rd("i", 4))
        if t == 8:
            return octets(rd("H", 2)).decode("utf-8", "replace")
        if t == 9:
            tt, n = rd("b", 1), rd("i", 4)
            return [val(tt) for _ in range(n)]
        if t == 10:
            o = {}
            while True:
                tt = rd("b", 1)
                if not tt:
                    return o
                k = octets(rd("H", 2)).decode("utf-8", "replace")
                o[k] = val(tt)
        n, f, k = rd("i", 4), "i" if t == 11 else "q", 4 if t == 11 else 8
        v = struct.unpack_from(">%d%s" % (n, f), b, p)
        p += k * n
        return v
    t = rd("b", 1)
    octets(rd("H", 2))
    return val(t)


def ranger(source, ids):
    DOSSIER.mkdir(parents=True, exist_ok=True)
    for f in sorted(Path(source).glob("*.json*")):
        if ids and nom(f) not in ids:
            continue
        o, index = lire(f), {}
        l = [[*c[:3], *(index.setdefault(e, len(index)) for e in c[3:])] for c in o["changements"]]
        tete = {k: o[k] for k in ("id", "titre", "pourquoi", "monde", "contenus") if k in o}
        t = json.dumps(tete, ensure_ascii=False, indent=1)[:-2] + ',\n "etats": ' + json.dumps(list(index), ensure_ascii=False) + \
            ',\n "changements": [' + ",".join(json.dumps(c, separators=(",", ":")) for c in l) + "]\n}\n"
        (DOSSIER / (nom(f) + ".json")).unlink(missing_ok=True)
        # sans date ni nom dans l'en-tête : même fichier à chaque fois
        (DOSSIER / (nom(f) + ".json.gz")).write_bytes(gzip.compress(t.encode("utf-8"), 9, mtime=0))
        print("[corrections] rangée : %s (%d blocs)" % (nom(f), len(l)))


def main():
    a = sys.argv[1:]
    if a and a[0] == "--ranger":
        ranger(a[1], a[2:])
        a = []
    carte = Carte(a[1]) if a and a[0] == "--carte" else None
    fichiers = sorted(DOSSIER.glob("*.json*")) if DOSSIER.exists() else []
    mauvais = blocs = 0
    deja = {}
    for f in fichiers:
        d = controler(f)
        if carte and not d:
            l = lire(f)["changements"]
            faux = [c for c in l if (carte.etat(*c[:3]) or "minecraft:air") != c[3]]
            if faux:
                d = ["%d blocs sur %d pas dans l'état attendu, dont %s : %s" % (len(faux), len(l), faux[0][:4], carte.etat(*faux[0][:3]))]
        if not d:
            o = lire(f)
            blocs += len(o["changements"])
            for c in o["changements"]:
                autre = deja.setdefault((o["monde"], *c[:3]), nom(f))
                if autre != nom(f):
                    d.append("bloc %s déjà dans %s" % (c[:3], autre))
                    break
        mauvais += bool(d)
        for x in d:
            print("[corrections] ERREUR %s : %s" % (nom(f), x))
    print("[corrections] %d correction(s), %d blocs, %d refusée(s)" % (len(fichiers), blocs, mauvais))
    return 1 if mauvais else 0


if __name__ == "__main__":
    sys.exit(main())
