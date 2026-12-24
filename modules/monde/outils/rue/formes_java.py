"""Écrit FormesRue.java : cases des palmiers et boîtes de collision des props (données calculées par les programmes de ce dossier)."""


def n(v):
    v = round(float(v), 2)
    return str(int(v)) if v == int(v) else ("%.2f" % v).rstrip("0")


def boites(l):
    return "{" + ", ".join("{" + ", ".join(n(x) for x in b) + "}" for b in l) + "}"


def lignes(entete, morceaux, large=132, marge="            "):
    out, l = [], marge + entete
    for i, m in enumerate(morceaux):
        m = m + (", " if i < len(morceaux) - 1 else "")
        if len(l) + len(m) > large:
            out.append(l.rstrip())
            l = marge
        l += m
    out.append(l)
    return "\n".join(out)


def texte(D):
    e = lambda t: "{" + ", ".join(str(x) for x in t) + "}"  # noqa: E731
    p = D["palmiers"]
    s = ['package fr.heraliz.decors.bloc;', '', 'import java.util.Map;', 'import net.minecraft.world.phys.shapes.Shapes;', 'import net.minecraft.world.phys.shapes.VoxelShape;', '',
         '/** Écrit par modules/monde/outils/rue/fabriquer.py : ne pas modifier à la main. Cases des palmiers, collisions des props de la rue et du désert. */',
         'public final class FormesRue {', '    private FormesRue() {}', '',
         '    /** Couronnes de palmier, vues vers le nord : décalage de chaque case depuis le cœur (x, y, z). */',
         '    public static final int[][][] COURONNES = {']
    for i, c in enumerate(p["couronnes"]):
        s.append(lignes("{", [e(q) for q in c]) + "}" + ("," if i < len(p["couronnes"]) - 1 else ""))
    s += ['    };', '', '    /** Troncs penchés : cases avancées vers « facing » et hauteur de chaque morceau (courbe légère, courbe forte). */', '    public static final int[][][] COURBES = {']
    for i, c in enumerate(p["courbes"]):
        s.append(lignes("{", [e(q) for q in c]) + "}" + ("," if i < len(p["courbes"]) - 1 else ""))
    s += ['    };', '', '    /** Collision de chaque morceau de tronc penché, vers le nord. */', '    static final double[][][] TRONC_PENCHE = {']
    s += ["            " + boites(b) + ("," if i < len(p["tronc_penche"]) - 1 else "") for i, b in enumerate(p["tronc_penche"])]
    s += ['    };', '', '    /** Boîtes de collision des objets, vus de face (pixels ; z = 16 devant). */', '    public static final Map<String, double[][]> BOITES = Map.ofEntries(']
    b = D.get("boites") or {"_": [[0, 0, 0, 16, 16, 16]]}
    k = sorted(b)
    s += ["            Map.entry(\"%s\", new double[][] %s)%s" % (q, boites(b[q]), "," if i < len(k) - 1 else ");") for i, q in enumerate(k)]
    s += ['', '    static VoxelShape forme(double[][] boites) {', '        VoxelShape v = Shapes.empty();',
          '        for (double[] b : boites) v = Shapes.or(v, Deco.boite(b[0], b[1], b[2], b[3], b[4], b[5]));', '        return v.optimize();', '    }', '}', '']
    return "\n".join(s)
