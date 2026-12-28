"""Écriture des régions Minecraft 1.20.1 (Anvil) depuis des tableaux d'identifiants (blocs.py). Lumière et hauteurs : calculées par le serveur au chargement."""
import struct
import time
import zlib
from pathlib import Path

import numpy as np
from numba import njit

import blocs as B

YMIN, HAUT = -64, 384


# ------------------------------------------------------------------------------------------------ NBT
def _s(t):
    b = t.encode("utf-8")
    return struct.pack(">H", len(b)) + b


def nbt(v):
    """(type, octets) d'une valeur Python : bool -> byte, int -> int, float -> double, str, list, dict, np.ndarray int64 -> long[]."""
    if isinstance(v, Octet):
        return 1, struct.pack(">b", v)
    if isinstance(v, Long):
        return 4, struct.pack(">q", v)
    if isinstance(v, bool):
        return 1, struct.pack(">b", int(v))
    if isinstance(v, (int, np.integer)):
        return 3, struct.pack(">i", int(v))
    if isinstance(v, float):
        return 6, struct.pack(">d", v)
    if isinstance(v, str):
        return 8, _s(v)
    if isinstance(v, np.ndarray):
        return 12, struct.pack(">i", len(v)) + v.astype(">i8").tobytes()
    if isinstance(v, dict):
        return 10, b"".join(bytes([t]) + _s(k) + b for k, (t, b) in ((k, nbt(x)) for k, x in v.items())) + b"\0"
    if isinstance(v, (list, tuple)):
        l = [nbt(x) for x in v]
        return 9, bytes([l[0][0] if l else 0]) + struct.pack(">i", len(l)) + b"".join(b for _, b in l)
    raise TypeError(type(v))


class Octet(int):
    pass


class Long(int):
    pass


@njit(cache=True)
def _paquets(ix, bits):
    par = 64 // bits
    n = (4096 + par - 1) // par
    o = np.zeros(n, np.uint64)
    for i in range(4096):
        o[i // par] |= np.uint64(ix[i]) << np.uint64((i % par) * bits)
    return o


_ETAT_NBT, _BIO = {}, {}


def _palette(i):
    """Octets NBT (contenu d'un compound) d'un état."""
    b = _ETAT_NBT.get(i)
    if b is None:
        n, pr = B.decouper(B.NOMS[i] or "minecraft:air")
        d = {"Name": n}
        if pr:
            d["Properties"] = pr
        b = _ETAT_NBT[i] = nbt(d)[1]
    return b


def _section(a, y, bio):
    """a : 4096 identifiants (y, z, x)."""
    m, M = a.min(), a.max()
    if m == M:
        etats = b"\x09" + _s("palette") + b"\x0a" + struct.pack(">i", 1) + _palette(int(m) if m > 1 else 1) + b"\0"
    else:
        u, inv = np.unique(a, return_inverse=True)
        bits = max(4, int(len(u) - 1).bit_length())
        d = _paquets(inv.astype(np.uint16), bits)
        etats = b"\x09" + _s("palette") + b"\x0a" + struct.pack(">i", len(u)) + b"".join(_palette(int(i) if i > 1 else 1) for i in u) + \
            b"\x0c" + _s("data") + struct.pack(">i", len(d)) + d.astype(">u8").tobytes() + b"\0"
    b = _BIO.get(bio)
    if b is None:
        b = _BIO[bio] = b"\x0a" + _s("biomes") + nbt({"palette": [bio]})[1]
    return b"\x01" + _s("Y") + struct.pack(">b", y) + b"\x0a" + _s("block_states") + etats + b + b"\0"


def _biomes(q, y):
    """q : 16 noms (4 x 4 quarts, z puis x) ; section à biomes mélangés."""
    u = sorted(set(q))
    if len(u) == 1:
        return nbt({"palette": [u[0]]})[1]
    bits = max(1, (len(u) - 1).bit_length())
    ix = [u.index(q[(i % 16)]) for i in range(64)]
    par = 64 // bits
    d = np.zeros((64 + par - 1) // par, np.uint64)
    for i, v in enumerate(ix):
        d[i // par] |= np.uint64(v) << np.uint64((i % par) * bits)
    return nbt({"palette": u})[1][:-1] + b"\x0c" + _s("data") + struct.pack(">i", len(d)) + d.astype(">u8").tobytes() + b"\0"


def troncon(A, cx, cz, bio16, be):
    """Octets NBT d'un tronçon : A [384, 16, 16] identifiants ; bio16 : 16 noms de biomes (4 x 4) ; be : liste de dicts."""
    p = [b"\x0a\0\0", b"\x03" + _s("DataVersion") + struct.pack(">i", 3465), b"\x03" + _s("xPos") + struct.pack(">i", cx), b"\x03" + _s("zPos") + struct.pack(">i", cz),
         b"\x03" + _s("yPos") + struct.pack(">i", -4), b"\x08" + _s("Status") + _s("minecraft:full"), b"\x04" + _s("LastUpdate") + struct.pack(">q", 0),
         b"\x04" + _s("InhabitedTime") + struct.pack(">q", 0), b"\x01" + _s("isLightOn") + b"\0", b"\x09" + _s("sections") + b"\x0a" + struct.pack(">i", HAUT // 16)]
    q = _biomes(bio16, 0)
    un = set(bio16)
    seul = bio16[0] if len(un) == 1 else None
    for s in range(HAUT // 16):
        a = A[s * 16:s * 16 + 16].ravel()
        t = _section(a, s - 4, seul or "\0")
        if seul is None:
            t = t[:-1 - len(_BIO["\0"])] + b"\x0a" + _s("biomes") + q + b"\0"
        p.append(t)
    t, b = nbt(be)
    p.append(b"\x09" + _s("block_entities") + b)
    for k in ("block_ticks", "fluid_ticks", "PostProcessing"):
        p.append(b"\x09" + _s(k) + b"\0" + struct.pack(">i", 0))
    p.append(b"\x0a" + _s("structures") + nbt({"References": {}, "starts": {}})[1])
    p.append(b"\0")
    return b"".join(p)


def asseoir_region(dossier, rx, rz, A, anciens=None):
    """Dernière passe (asseoir.py) : rien ne flotte, ce qui pend touche son plafond. Un souci : la région est écrite telle quelle, et c'est dit."""
    import json
    import blocs as B
    try:
        import asseoir
        a = np.array(A, dtype=np.int32)
        n = asseoir.asseoir(a, B.NOMS, B.ID, anciens)
        f = Path(dossier).parent / "asseoir" / ("r.%d.%d.json" % (rx, rz))
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(json.dumps(n, ensure_ascii=False), encoding="utf-8")
        return a
    except Exception as e:  # noqa: BLE001
        print("DERNIÈRE PASSE IMPOSSIBLE r.%d.%d : %s: %s" % (rx, rz, type(e).__name__, str(e)[:200]), flush=True)
        return A


def region(dossier, rx, rz, A, bio, be, niveau=6, anciens=None):
    """A [384, 512, 512] ; bio [128, 128] noms de biomes par quart (z, x) ; be : {(x, y, z) monde: dict sans x y z} ; anciens [384, 512, 512] bool : cases des
    villes reprises de l'ancienne carte (voir asseoir.py)."""
    A = asseoir_region(dossier, rx, rz, A, anciens)
    par = {}
    for (x, y, z), d in be.items():
        par.setdefault((x >> 4, z >> 4), []).append({**d, "x": x, "y": y, "z": z, "keepPacked": Octet(0)})
    tete, corps, n = bytearray(8192), [], 2
    t0 = int(time.time())
    for j in range(32):
        for i in range(32):
            b = troncon(A[:, j * 16:j * 16 + 16, i * 16:i * 16 + 16], rx * 32 + i, rz * 32 + j, [str(q) for q in bio[j * 4:j * 4 + 4, i * 4:i * 4 + 4].ravel()],
                        par.get((rx * 32 + i, rz * 32 + j), []))
            z = zlib.compress(b, niveau)
            z = struct.pack(">iB", len(z) + 1, 2) + z
            k = (len(z) + 4095) // 4096
            corps.append(z + b"\0" * (k * 4096 - len(z)))
            o = 4 * (j * 32 + i)
            tete[o:o + 4] = struct.pack(">I", n << 8 | k)
            tete[4096 + o:4100 + o] = struct.pack(">I", t0)
            n += k
    f = Path(dossier) / ("r.%d.%d.mca" % (rx, rz))
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_bytes(bytes(tete) + b"".join(corps))
    return n * 4096
