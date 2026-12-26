package fr.heraliz.crac.build.model;

/** Every building block the Building Plan can place. */
public enum PieceKind {
    FOUNDATION("foundation", "Foundation", Family.SURFACE, Shape.SQUARE, 1),
    TRI_FOUNDATION("triangle_foundation", "Triangle Foundation", Family.SURFACE, Shape.TRIANGLE, 1),
    FLOOR("floor", "Floor", Family.SURFACE, Shape.SQUARE, 1),
    TRI_FLOOR("triangle_floor", "Triangle Floor", Family.SURFACE, Shape.TRIANGLE, 1),
    ROOF("roof", "Roof", Family.SURFACE, Shape.SQUARE, 1),
    TRI_ROOF("triangle_roof", "Triangle Roof", Family.SURFACE, Shape.TRIANGLE, 1),
    WALL("wall", "Wall", Family.WALL, Shape.EDGE, 4),
    HALF_WALL("half_wall", "Half Wall", Family.WALL, Shape.EDGE, 4),
    DOORWAY("doorway", "Doorway", Family.WALL, Shape.EDGE, 4),
    DOUBLE_DOORWAY("double_doorway", "Double Doorway", Family.WALL, Shape.EDGE, 4),
    WINDOW("window", "Window", Family.WALL, Shape.EDGE, 4),
    STAIRS_L("l_stairs", "L-Shaped Stairs", Family.VOLUME, Shape.SQUARE, 8),
    RAMP("ramp", "Ramp", Family.VOLUME, Shape.SQUARE, 8),
    /**
     * HeraliZ (26/10) : rampe sur un triangle, du coin bas jusqu'au côté opposé (sortie vers le plancher suivant).
     * {@code rot} = coin bas (0..2) + 3 pour une demi-montée. Toujours en dernier : les ordinaux sont gardés dans les
     * blocs et les paquets.
     */
    TRI_RAMP("triangle_ramp", "Triangle Ramp", Family.VOLUME, Shape.TRIANGLE, 6),
    /**
     * HeraliZ (23/12, demande du propriétaire : « au plus proche de Rust ») : escalier en U. Une volée le long d'un côté,
     * un palier au fond, la seconde volée revient de l'autre côté : on sort au-dessus de l'entrée. {@code rot} comme
     * l'escalier en L : quarts de tour (bits 0-1) et miroir (bit 2 : on monte d'abord par l'autre côté).
     */
    STAIRS_U("u_stairs", "U-Shaped Stairs", Family.VOLUME, Shape.SQUARE, 8),
    /** Cadre de mur (HeraliZ, 23/12, comme dans Rust) : presque tout le mur ouvert, sans porte. */
    WALL_FRAME("wall_frame", "Wall Frame", Family.WALL, Shape.EDGE, 4),
    /** Porte de garage (HeraliZ, 23/12) : le même cadre fermé par un rideau de métal qui monte ; rien ne bat devant ni derrière. */
    GARAGE("garage_door", "Garage Door", Family.WALL, Shape.EDGE, 4),
    /** Muret (HeraliZ, 23/12) : un tiers de mur, on tire par-dessus accroupi ; rien ne repose dessus. */
    LOW_WALL("low_wall", "Low Wall", Family.WALL, Shape.EDGE, 4),
    /** Escalier en colimaçon (HeraliZ, 23/12) : huit marches autour d'un poteau, on sort au-dessus de l'entrée. */
    STAIRS_SPIRAL("spiral_stairs", "Spiral Stairs", Family.VOLUME, Shape.SQUARE, 8),
    /**
     * Trappe à échelle (HeraliZ, 23/12) : un plancher percé au milieu, un battant qui s'ouvre comme une porte et une échelle
     * qui descend d'un étage. {@code rot} : quarts de tour (côté de l'échelle).
     */
    HATCH("floor_hatch", "Ladder Hatch", Family.SURFACE, Shape.SQUARE, 4);

    public enum Family { SURFACE, WALL, VOLUME }

    /**
     * Lattice shape of a piece. Footprints list their vertices turning by +steps (towards the interior):
     * {@code turn} is the direction change from one edge to the next, {@code sectors} the number of 30° sectors the
     * footprint covers at each vertex and {@code orients} the number of canonical orientations.
     */
    public enum Shape {
        SQUARE(4, 3, 3, 3),
        TRIANGLE(3, 4, 2, 4),
        EDGE(2, 6, 0, 6);

        public final int vertices;
        public final int turn;
        public final int sectors;
        public final int orients;

        Shape(int vertices, int turn, int sectors, int orients) {
            this.vertices = vertices;
            this.turn = turn;
            this.sectors = sectors;
            this.orients = orients;
        }

        public boolean isFootprint() {
            return this != EDGE;
        }
    }

    /** Highest |h| a key may carry (half-wall units of 24 px). */
    public static final int H_MAX = 2048;
    /**
     * Fondations en marches, comme dans Rust (HeraliZ, 06/11, demande du propriétaire) : une fondation peut être posée
     * jusqu'à {@code MARCHE_FONDATION} unités (2 = un mur, 3 blocs) au-dessus ou au-dessous d'une fondation voisine du même
     * bâtiment, par crans d'un demi-mur (1,5 bloc) ; hauteur choisie en visant le sol (Sockets). Un bâtiment reste à
     * {@code H_FONDATIONS} unités de son origine (le vide sous la dalle reste borné par foundationMaxHeight).
     */
    public static final int MARCHE_FONDATION = 2;
    public static final int H_FONDATIONS = 16;

    private static final PieceKind[] VALUES = values();

    public final String id;
    public final String displayName;
    public final Family family;
    public final Shape shape;
    /** Number of distinct rotations the R key cycles through ({@code PieceKey.rot} values). */
    public final int rotations;

    PieceKind(String id, String displayName, Family family, Shape shape, int rotations) {
        this.id = id;
        this.displayName = displayName;
        this.family = family;
        this.shape = shape;
        this.rotations = rotations;
    }

    public static PieceKind byOrdinal(int ordinal) {
        return ordinal >= 0 && ordinal < VALUES.length ? VALUES[ordinal] : null;
    }

    public static PieceKind byId(String id) {
        for (PieceKind k : VALUES) {
            if (k.id.equals(id)) {
                return k;
            }
        }
        return null;
    }

    public boolean isFoundation() {
        return this == FOUNDATION || this == TRI_FOUNDATION;
    }

    /** Walkable surfaces that walls, stairs and ramps can stand on. Roofs are not. */
    public boolean isWalkableSurface() {
        return this == FOUNDATION || this == TRI_FOUNDATION || this == FLOOR || this == TRI_FLOOR || this == HATCH;
    }

    public boolean isSurface() {
        return this.family == Family.SURFACE;
    }

    public boolean isVolume() {
        return this.family == Family.VOLUME;
    }

    public boolean isWall() {
        return this.family == Family.WALL;
    }

    /** ROOF or TRI_ROOF: every roof rule (cantilever, variants, shapes) applies to both. */
    public boolean isRoof() {
        return this == ROOF || this == TRI_ROOF;
    }

    /**
     * Toit classique et toit triangle retirés de la construction (choix du propriétaire, 26/10) : plus dans la roue du
     * plan ni posables par les joueurs. Ceux déjà posés restent (leurs règles et leur rendu sont gardés), comme leur
     * place dans l'énumération (ordinaux des blocs et des paquets).
     * Rampe triangle retirée de même (choix du propriétaire, 28/10) : celles déjà posées restent (rendu, collision,
     * amélioration, réparation, casse), plus aucune nouvelle. La rampe carrée ne change pas.
     */
    public boolean isRetired() {
        return this.isRoof() || this == TRI_RAMP;
    }

    /** RAMP or TRI_RAMP: open slopes that lean on walls and join their neighbours. */
    public boolean isRamp() {
        return this == RAMP || this == TRI_RAMP;
    }

    /** Un battant ou un rideau s'ouvre et se ferme (état {@code Piece.STATE_OPEN}) : portes, porte de garage, trappe. */
    public boolean hasDoor() {
        return this == DOORWAY || this == DOUBLE_DOORWAY || this == GARAGE || this == HATCH;
    }

    /** Grande ouverture : cadre de mur ou porte de garage. */
    public boolean isFrame() {
        return this == WALL_FRAME || this == GARAGE;
    }

    /** Mur que l'on traverse (porte, cadre, garage) : aucun objet ne prend la case de son montant (HeraliZ, 23/12). */
    public boolean isPassage() {
        return this.isWall() && (this.hasDoor() || this.isFrame());
    }

    /**
     * Pièce dont le sens se voit, que le marteau tourne une fois posée (HeraliZ, 23/12, comme dans Rust) : portes, escaliers,
     * rampe, trappe à échelle. Les autres sont pareilles dans tous les sens.
     */
    public boolean seTourne() {
        return this == DOORWAY || this == DOUBLE_DOORWAY || this == HATCH || this.isVolume() && !this.isRetired();
    }

    public boolean isTriangle() {
        return this.shape == Shape.TRIANGLE;
    }

    /**
     * Height of the piece's top above its base in 24 px units: 2 for full walls and volumes, 1 for the half wall,
     * 0 for surfaces (their top is their base). A half ramp is lower, see {@code PieceKey.topUnits()}.
     */
    public int topUnits() {
        return switch (this.family) {
            case WALL -> this == HALF_WALL || this == LOW_WALL ? 1 : 2;
            case VOLUME -> 2;
            case SURFACE -> 0;
        };
    }

    /**
     * Lowest height h (24 px units) this piece may sit at: foundations down to {@code -H_FONDATIONS} (marches, 06/11),
     * floors and roofs one unit above the lowest foundation.
     */
    public int minH() {
        return switch (this) {
            case FLOOR, TRI_FLOOR, ROOF, TRI_ROOF, HATCH -> 1 - H_FONDATIONS;
            default -> -H_FONDATIONS;
        };
    }

    /** Highest height h; foundations within {@code H_FONDATIONS} units of the building origin. */
    public int maxH() {
        return this.isFoundation() ? H_FONDATIONS : H_MAX;
    }
}
