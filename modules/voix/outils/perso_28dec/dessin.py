"""Traduit les dessins des maquettes (du SVG) en une suite d'ordres très simples que le jeu sait peindre tout seul (Dessin2.java).

Le jeu ne lit pas de SVG : ici, toutes les formes deviennent des tracés faits de quatre ordres (aller, ligne, courbe, fermer), en coordonnées
absolues ; rectangles, ellipses, cercles et arcs sont convertis. Les couleurs restent des numéros (§n§, symboles.py) ou des couleurs fixes.

Format binaire d'un dessin (grand-boutiste) : voir ecrire_noeud ; son jumeau qui le relit : Dessin2.lire.
"""
import math
import re
import struct
import xml.etree.ElementTree as ET

NB = re.compile(r"[-+]?(?:\d*\.\d+|\d+\.?)(?:[eE][-+]?\d+)?")
JETON = re.compile(r"[MmLlHhVvCcQqAaZz]|[-+]?(?:\d*\.\d+|\d+\.?)(?:[eE][-+]?\d+)?")
ID = (1, 0, 0, 1, 0, 0)


def mul(a, b):
    """a puis b à l'intérieur de a (a x b), matrices (a, b, c, d, e, f) du SVG."""
    return (a[0] * b[0] + a[2] * b[1], a[1] * b[0] + a[3] * b[1], a[0] * b[2] + a[2] * b[3], a[1] * b[2] + a[3] * b[3],
            a[0] * b[4] + a[2] * b[5] + a[4], a[1] * b[4] + a[3] * b[5] + a[5])


def transfo(s):
    m = ID
    for nom, arg in re.findall(r"(\w+)\(([^)]*)\)", s or ""):
        v = [float(x) for x in NB.findall(arg)]
        if nom == "translate":
            t = (1, 0, 0, 1, v[0], v[1] if len(v) > 1 else 0)
        elif nom == "scale":
            t = (v[0], 0, 0, v[1] if len(v) > 1 else v[0], 0, 0)
        elif nom == "rotate":
            c, s_ = math.cos(math.radians(v[0])), math.sin(math.radians(v[0]))
            t = (c, s_, -s_, c, 0, 0)
            if len(v) > 2:
                t = mul(mul((1, 0, 0, 1, v[1], v[2]), t), (1, 0, 0, 1, -v[1], -v[2]))
        else:
            raise ValueError("transformation inconnue : " + nom)
        m = mul(m, t)
    return m


def arc(x0, y0, rx, ry, phi, grand, sens, x, y):
    """Un arc d'ellipse du SVG -> des courbes de Bézier (liste de 6 nombres)."""
    if rx == 0 or ry == 0 or (x0 == x and y0 == y):
        return [(x0, y0, x, y, x, y)]
    rx, ry, phi = abs(rx), abs(ry), math.radians(phi)
    c, s = math.cos(phi), math.sin(phi)
    dx, dy = (x0 - x) / 2, (y0 - y) / 2
    x1, y1 = c * dx + s * dy, -s * dx + c * dy
    l = x1 * x1 / (rx * rx) + y1 * y1 / (ry * ry)
    if l > 1:
        rx, ry = rx * math.sqrt(l), ry * math.sqrt(l)
    q = max(0, (rx * rx * ry * ry - rx * rx * y1 * y1 - ry * ry * x1 * x1) / (rx * rx * y1 * y1 + ry * ry * x1 * x1))
    k = math.sqrt(q) * (-1 if grand == sens else 1)
    cx1, cy1 = k * rx * y1 / ry, -k * ry * x1 / rx
    cx, cy = c * cx1 - s * cy1 + (x0 + x) / 2, s * cx1 + c * cy1 + (y0 + y) / 2
    a0 = math.atan2((y1 - cy1) / ry, (x1 - cx1) / rx)
    a1 = math.atan2((-y1 - cy1) / ry, (-x1 - cx1) / rx)
    da = a1 - a0
    if sens and da < 0:
        da += 2 * math.pi
    if not sens and da > 0:
        da -= 2 * math.pi
    n = max(1, int(math.ceil(abs(da) / (math.pi / 2) - 1e-9)))
    out, pas = [], da / n
    t = 4 / 3 * math.tan(pas / 4)
    for i in range(n):
        b0, b1 = a0 + i * pas, a0 + (i + 1) * pas
        p = lambda a, da_: (cx + rx * math.cos(a) * c - ry * math.sin(a) * s + da_ * (-rx * math.sin(a) * c - ry * math.cos(a) * s),
                            cy + rx * math.cos(a) * s + ry * math.sin(a) * c + da_ * (-rx * math.sin(a) * s + ry * math.cos(a) * c))
        out.append((*p(b0, t), *p(b1, -t), *p(b1, 0)))
    return out


def trace(d):
    """Le tracé d'un chemin SVG -> (ordres, nombres) ; ordres : 0 aller (2), 1 ligne (2), 2 courbe (6), 3 fermer (0)."""
    j = JETON.findall(d)
    cmd, nb, i = [], [], 0
    x = y = x0 = y0 = 0.0
    c = None

    def lire(n):
        nonlocal i
        v = [float(t) for t in j[i:i + n]]
        if len(v) < n:
            raise ValueError("tracé coupé : " + d[:80])
        i += n
        return v
    while i < len(j):
        if j[i].isalpha():
            c = j[i]
            i += 1
            if c in "Zz":
                cmd.append(3)
                x, y = x0, y0
                continue
        rel = c.islower()
        C = c.upper()
        if C == "M":
            a, b = lire(2)
            x, y = (x + a, y + b) if rel else (a, b)
            x0, y0 = x, y
            cmd.append(0)
            nb += [x, y]
            c = "l" if rel else "L"
        elif C == "L":
            a, b = lire(2)
            x, y = (x + a, y + b) if rel else (a, b)
            cmd.append(1)
            nb += [x, y]
        elif C == "H":
            a, = lire(1)
            x = x + a if rel else a
            cmd.append(1)
            nb += [x, y]
        elif C == "V":
            a, = lire(1)
            y = y + a if rel else a
            cmd.append(1)
            nb += [x, y]
        elif C == "C":
            v = lire(6)
            if rel:
                v = [v[k] + (x if k % 2 == 0 else y) for k in range(6)]
            cmd.append(2)
            nb += v
            x, y = v[4], v[5]
        elif C == "Q":
            v = lire(4)
            if rel:
                v = [v[k] + (x if k % 2 == 0 else y) for k in range(4)]
            cmd.append(2)
            nb += [x + 2 / 3 * (v[0] - x), y + 2 / 3 * (v[1] - y), v[2] + 2 / 3 * (v[0] - v[2]), v[3] + 2 / 3 * (v[1] - v[3]), v[2], v[3]]
            x, y = v[2], v[3]
        elif C == "A":
            v = lire(7)
            ex, ey = (x + v[5], y + v[6]) if rel else (v[5], v[6])
            for b in arc(x, y, v[0], v[1], v[2], int(v[3]), int(v[4]), ex, ey):
                cmd.append(2)
                nb += b
            x, y = ex, ey
        else:
            raise ValueError("ordre de tracé inconnu : " + c)
    return cmd, nb


def ellipse(cx, cy, rx, ry):
    k = .5522847498
    return ([0, 2, 2, 2, 2, 3], [cx + rx, cy, cx + rx, cy + k * ry, cx + k * rx, cy + ry, cx, cy + ry, cx - k * rx, cy + ry, cx - rx, cy + k * ry, cx - rx, cy,
                                 cx - rx, cy - k * ry, cx - k * rx, cy - ry, cx, cy - ry, cx + k * rx, cy - ry, cx + rx, cy - k * ry, cx + rx, cy])


def rect(x, y, w, h, r):
    r = min(r, w / 2, h / 2)
    if r <= 0:
        return [0, 1, 1, 1, 3], [x, y, x + w, y, x + w, y + h, x, y + h]
    return trace(f"M{x + r},{y} H{x + w - r} A{r},{r} 0 0 1 {x + w},{y + r} V{y + h - r} A{r},{r} 0 0 1 {x + w - r},{y + h} H{x + r} A{r},{r} 0 0 1 {x},{y + h - r} V{y + r} A{r},{r} 0 0 1 {x + r},{y} Z")


def f(e, nom, defaut=0.):
    v = e.get(nom)
    return defaut if v is None else float(v)


class Lecteur:
    """Un fragment de SVG -> un arbre : ("g", options, enfants) ou ("p", options)."""

    def __init__(self, svg):
        self.racine = ET.fromstring("<r>" + svg + "</r>")
        self.defs = {e.get("id"): e for e in self.racine.iter() if e.get("id")}

    def arbre(self):
        return ("g", {}, self.enfants(self.racine))

    def enfants(self, e):
        out = []
        for c in e:
            n = self.noeud(c)
            if n is not None:
                out.append(n)
        return out

    def ref(self, s):
        return self.defs[s[s.index("#") + 1:s.index(")")]]

    def peinture(self, s, opacite):
        """None, ("c", couleur) ou un dégradé."""
        if s is None or s == "none":
            return None
        if s.startswith("url("):
            g = self.ref(s)
            arrets = [(f(a, "offset"), a.get("stop-color"), f(a, "stop-opacity", 1.) * opacite) for a in g]
            if g.tag == "linearGradient":
                return ("l", g.get("gradientUnits") == "userSpaceOnUse", (f(g, "x1"), f(g, "y1"), f(g, "x2", 1.), f(g, "y2")), arrets)
            return ("r", g.get("gradientUnits") == "userSpaceOnUse", (f(g, "cx", .5), f(g, "cy", .5), f(g, "r", .5)), arrets)
        return ("c", s, opacite)

    def noeud(self, e):
        t = e.tag
        if t in ("linearGradient", "radialGradient", "clipPath", "mask", "filter"):
            return None
        if t in ("g", "svg"):
            o = {}
            m = transfo(e.get("transform"))
            if t == "svg":
                vb = [float(v) for v in e.get("viewBox").split()]
                x, y, w, h = f(e, "x"), f(e, "y"), f(e, "width"), f(e, "height")
                m = mul((w / vb[2], 0, 0, h / vb[3], x, y), (1, 0, 0, 1, -vb[0], -vb[1]))
                o["cadre"] = (vb[0], vb[1], vb[2], vb[3])
            if m != ID:
                o["m"] = m
            if e.get("opacity"):
                o["opacite"] = float(e.get("opacity"))
            if e.get("clip-path"):
                c = self.ref(e.get("clip-path"))
                o["coupe"] = trace(c[0].get("d"))
            if e.get("mask"):
                o["masque"] = self.enfants(self.ref(e.get("mask")))
            if e.get("filter"):
                o["flou"] = float(self.ref(e.get("filter"))[0].get("stdDeviation"))
            return ("g", o, self.enfants(e))
        if t == "path":
            tr = trace(e.get("d"))
        elif t == "rect":
            tr = rect(f(e, "x"), f(e, "y"), f(e, "width"), f(e, "height"), f(e, "rx"))
        elif t == "ellipse":
            tr = ellipse(f(e, "cx"), f(e, "cy"), f(e, "rx"), f(e, "ry"))
        elif t == "circle":
            tr = ellipse(f(e, "cx"), f(e, "cy"), f(e, "r"), f(e, "r"))
        else:
            raise ValueError("élément inconnu : " + t)
        o = dict(trace=tr, fond=self.peinture(e.get("fill", "#000000"), f(e, "fill-opacity", 1.)))
        if e.get("stroke") and e.get("stroke") != "none":
            o["trait"] = self.peinture(e.get("stroke"), f(e, "stroke-opacity", 1.))
            o["epais"] = f(e, "stroke-width", 1.)
            o["rond"] = e.get("stroke-linecap") == "round"
            if e.get("stroke-dasharray"):
                o["tirets"] = [float(v) for v in NB.findall(e.get("stroke-dasharray"))]
        m = transfo(e.get("transform"))
        if m != ID:
            o["m"] = m
        return ("p", o)


# ------------------------------------------------------------------------------------------------ écriture binaire
def couleur(s):
    if s.startswith("§"):
        return struct.pack(">BH", 2, int(s[1:-1]))
    s = s.lstrip("#")
    if len(s) == 3:
        s = "".join(c * 2 for c in s)
    return struct.pack(">BBBB", 1, int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))


def peinture(p):
    if p is None:
        return b"\x00"
    if p[0] == "c":
        return couleur(p[1]) + struct.pack(">f", p[2])
    genre, unites, geo, arrets = p
    out = struct.pack(">BB", 3 if genre == "l" else 4, 1 if unites else 0) + struct.pack(">%df" % len(geo), *geo) + struct.pack(">B", len(arrets))
    for pos, c, o in arrets:
        out += struct.pack(">f", pos) + couleur(c) + struct.pack(">f", o)
    return out


def ecrire_trace(tr):
    cmd, nb = tr
    return struct.pack(">H", len(cmd)) + bytes(cmd) + struct.pack(">H", len(nb)) + struct.pack(">%df" % len(nb), *nb)


def ecrire_noeud(n):
    """Tracé : 1, drapeaux (1 transformation, 2 trait, 4 bouts ronds, 8 tirets), [6 nombres], tracé, fond, [trait, épaisseur, [tirets]].
    Groupe : 2, drapeaux (1 transformation, 2 opacité, 4 découpe, 8 masque, 16 flou, 32 cadre), [...], nombre d'enfants, enfants."""
    if n[0] == "p":
        o = n[1]
        d = (1 if "m" in o else 0) | (2 if "trait" in o else 0) | (4 if o.get("rond") else 0) | (8 if "tirets" in o else 0)
        out = struct.pack(">BB", 1, d)
        if "m" in o:
            out += struct.pack(">6f", *o["m"])
        out += ecrire_trace(o["trace"]) + peinture(o["fond"])
        if "trait" in o:
            out += peinture(o["trait"]) + struct.pack(">f", o["epais"])
            if "tirets" in o:
                out += struct.pack(">B", len(o["tirets"])) + struct.pack(">%df" % len(o["tirets"]), *o["tirets"])
        return out
    o, enfants = n[1], n[2]
    d = (1 if "m" in o else 0) | (2 if "opacite" in o else 0) | (4 if "coupe" in o else 0) | (8 if "masque" in o else 0) | (16 if "flou" in o else 0) | (32 if "cadre" in o else 0)
    out = struct.pack(">BB", 2, d)
    if "m" in o:
        out += struct.pack(">6f", *o["m"])
    if "opacite" in o:
        out += struct.pack(">f", o["opacite"])
    if "coupe" in o:
        out += ecrire_trace(o["coupe"])
    if "masque" in o:
        out += struct.pack(">I", len(o["masque"])) + b"".join(ecrire_noeud(c) for c in o["masque"])
    if "flou" in o:
        out += struct.pack(">f", o["flou"])
    if "cadre" in o:
        out += struct.pack(">4f", *o["cadre"])
    return out + struct.pack(">I", len(enfants)) + b"".join(ecrire_noeud(c) for c in enfants)


def nombre_traces(n):
    return 1 if n[0] == "p" else sum(nombre_traces(c) for c in n[2]) + sum(nombre_traces(c) for c in n[1].get("masque", ()))


def traduire(svg):
    """Le SVG d'un morceau -> (octets, nombre de tracés)."""
    a = Lecteur(svg).arbre()
    return ecrire_noeud(a), nombre_traces(a)
