"""Lecture des régions anvil de Minecraft 1.20.1 (blocs et biomes seulement), sans rien exécuter du fichier lu."""
import gzip
import struct
import zlib
from pathlib import Path

import numpy as np
from numba import njit

_FIXES = {1: 1, 2: 2, 3: 4, 4: 8, 5: 4, 6: 8}
_LUS = {1: ">b", 2: ">h", 3: ">i", 4: ">q", 5: ">f", 6: ">d"}


def _nom(b, p):
    n = (b[p] << 8) | b[p + 1]
    return b[p + 2:p + 2 + n], p + 2 + n


def lire(b, p, t):
    """Valeur NBT de type t à la position p : (valeur, position suivante)."""
    if t in _FIXES:
        return struct.unpack_from(_LUS[t], b, p)[0], p + _FIXES[t]
    if t == 8:
        s, p = _nom(b, p)
        return s.decode("utf8", "replace"), p
    if t in (7, 11, 12):
        n = struct.unpack_from(">i", b, p)[0]
        ty, k = {7: (np.uint8, 1), 11: (">i4", 4), 12: (">i8", 8)}[t]
        return np.frombuffer(b, ty, n, p + 4), p + 4 + k * n
    if t == 9:
        et, n = b[p], struct.unpack_from(">i", b, p + 1)[0]
        p, out = p + 5, []
        for _ in range(n):
            v, p = lire(b, p, et)
            out.append(v)
        return out, p
    if t == 10:
        d = {}
        while True:
            tt = b[p]
            p += 1
            if tt == 0:
                return d, p
            nom, p = _nom(b, p)
            d[nom.decode("latin1")], p = lire(b, p, tt)
    raise ValueError("type NBT inconnu : %d" % t)


def sauter(b, p, t):
    if t in _FIXES:
        return p + _FIXES[t]
    if t == 8:
        return p + 2 + ((b[p] << 8) | b[p + 1])
    if t in (7, 11, 12):
        return p + 4 + {7: 1, 11: 4, 12: 8}[t] * struct.unpack_from(">i", b, p)[0]
    if t == 9:
        et, n = b[p], struct.unpack_from(">i", b, p + 1)[0]
        p += 5
        if et in _FIXES:
            return p + n * _FIXES[et]
        for _ in range(n):
            p = sauter(b, p, et)
        return p
    if t == 10:
        while True:
            tt = b[p]
            p += 1
            if tt == 0:
                return p
            p = sauter(b, _nom(b, p)[1], tt)
    raise ValueError("type NBT inconnu : %d" % t)


def troncon(b, voulus=(b"sections",)):
    """Étiquettes voulues de la racine d'un tronçon (le reste est sauté)."""
    p, d = _nom(b, 1)[1], {}
    while True:
        t = b[p]
        p += 1
        if t == 0:
            return d
        nom, p = _nom(b, p)
        if bytes(nom) in voulus:
            d[bytes(nom).decode()], p = lire(b, p, t)
        else:
            p = sauter(b, p, t)


def troncons(fichier):
    """(x dans la région, z dans la région, NBT) des tronçons présents."""
    d = Path(fichier).read_bytes()
    for i in range(1024):
        o = ((d[4 * i] << 16) | (d[4 * i + 1] << 8) | d[4 * i + 2]) * 4096
        if o == 0:
            continue
        n, comp = struct.unpack_from(">i", d, o)[0], d[o + 4]
        brut = d[o + 5:o + 4 + n]
        ouvrir = {1: gzip.decompress, 2: zlib.decompress, 3: bytes}.get(comp)
        if ouvrir:
            yield i & 31, i >> 5, ouvrir(brut)


@njit(cache=True)
def _deplier(longs, bits, n):
    par, masque, out, i = 64 // bits, (1 << bits) - 1, np.empty(n, np.uint16), 0
    for k in range(longs.shape[0]):
        v = longs[k]
        for _ in range(par):
            if i >= n:
                return out
            out[i] = v & masque
            v = v >> bits
            i += 1
    return out


def cle_etat(e):
    """« minecraft:nom[prop=val,...] », propriétés triées."""
    pr = e.get("Properties")
    return e["Name"] + ("[" + ",".join("%s=%s" % (k, pr[k]) for k in sorted(pr)) + "]" if pr else "")


def blocs_section(s, table):
    """Section -> 4096 identifiants (y, z, x) ; table {état : identifiant} complétée au passage."""
    bs = s.get("block_states")
    if not bs:
        return None
    ids = np.array([table.setdefault(cle_etat(e), len(table)) for e in bs["palette"]], np.uint16)
    if len(ids) == 1:
        return np.full(4096, ids[0], np.uint16)
    return ids[_deplier(bs["data"].astype(np.int64).view(np.uint64), max(4, (len(ids) - 1).bit_length()), 4096)]
