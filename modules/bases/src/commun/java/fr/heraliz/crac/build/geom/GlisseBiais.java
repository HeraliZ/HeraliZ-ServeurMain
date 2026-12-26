package fr.heraliz.crac.build.geom;

import fr.heraliz.crac.build.model.PieceKey;
import fr.heraliz.crac.build.world.Occupant;
import java.util.List;
import net.minecraft.util.Mth;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

/**
 * HeraliZ (24/12, demande du propriétaire : « un carré collé au triangle [...] lui donnait une hitbox bizarre car il était
 * penché ») : glisser le long d'un mur en biais comme le long d'un mur droit.
 * <p>Les collisions de Minecraft ne connaissent que des boîtes droites : un mur tourné de 30 ou 60 degrés y est un escalier de
 * petites dents d'un pixel ({@link ShapeRaster}). Un joueur qui poussait contre ce mur s'accrochait à chaque dent : arrêté net
 * dans un sens, ralenti dans l'autre. Ici, le déplacement est calculé contre le vrai bord droit de la pièce, tenu juste au
 * ras des dents ({@code marge}), puis rejoué par Minecraft, un axe après l'autre, celui qui s'éloigne du mur d'abord : le
 * joueur n'est donc jamais dans une dent, et toute place où il arrive est permise par les collisions d'origine (contrôles du
 * serveur et anticheat inchangés). Même calcul chez le joueur et au serveur.
 * <p>Rien n'est lu loin des bases, et rien n'est créé tant qu'aucun bord en biais n'est à portée.
 */
public final class GlisseBiais {
    /** Nombres par bord dans {@link #bords} : départ (x, z), tangente, normale vers le dehors, longueur, bas, haut, marge. */
    static final int N = 10;
    private static final double PX = 1.0 / 16.0;
    /** Rien de plus loin que ça (blocs) ne compte au bout du déplacement : plus que la marge la plus grande. */
    private static final double PORTEE = 0.1;
    private static final double[] AUCUN = new double[0];

    private GlisseBiais() {
    }

    /** Les pièces d'une case (null ou vide : aucune). */
    @FunctionalInterface
    public interface Pieces {
        @Nullable
        List<Occupant> dans(int x, int y, int z);
    }

    /** Déplacement permis par Minecraft ({@code Entity.collideBoundingBox}). */
    @FunctionalInterface
    public interface Pousseur {
        Vec3 pousser(Vec3 d, AABB boite);
    }

    /** Résultat d'un déplacement corrigé : le déplacement, et la direction du dernier bord suivi (nulle : arrêté dans un coin). */
    public record Glisse(Vec3 deplacement, double tx, double tz) {
        /** Vitesse gardée après le choc : la part le long du mur, comme contre un mur droit. */
        public Vec3 vitesse(Vec3 v) {
            double a = v.x * this.tx + v.z * this.tz;
            return new Vec3(a * this.tx, v.y, a * this.tz);
        }
    }

    /**
     * Bords en biais de solides (px du bâtiment), {@link #N} nombres chacun ; les bords droits sont déjà bien faits par
     * Minecraft. Calculé une fois par forme ({@link PieceGeometry}).
     */
    static double[] bords(List<Prism> solides) {
        double[] out = AUCUN;
        int n = 0;
        for (Prism p : solides) {
            double[][] poly = p.poly();
            double[] c = Poly.centroid(poly);
            for (int i = 0; i < poly.length; i++) {
                double[] a = poly[i];
                double[] b = poly[(i + 1) % poly.length];
                double dx = b[0] - a[0];
                double dz = b[1] - a[1];
                double l = Math.sqrt(dx * dx + dz * dz);
                if (l < 0.25) continue;
                double tx = dx / l;
                double tz = dz / l;
                if (Math.abs(tx) < 1e-4 || Math.abs(tz) < 1e-4) continue;
                double nx = tz;
                double nz = -tx;
                if ((a[0] - c[0]) * nx + (a[1] - c[1]) * nz < 0) {
                    nx = -nx;
                    nz = -nz;
                }
                if (n * N == out.length) {
                    out = java.util.Arrays.copyOf(out, Math.max(4 * N, 2 * out.length));
                }
                int k = n++ * N;
                out[k] = a[0];
                out[k + 1] = a[1];
                out[k + 2] = tx;
                out[k + 3] = tz;
                out[k + 4] = nx;
                out[k + 5] = nz;
                out[k + 6] = l;
                out[k + 7] = p.y0();
                out[k + 8] = p.y1();
                out[k + 9] = ShapeRaster.debord(p, nx, nz);
            }
        }
        return n * N == out.length ? out : java.util.Arrays.copyOf(out, n * N);
    }

    /**
     * Déplacement {@code voulu} corrigé contre les bords en biais, ou null si aucun ne le gêne ({@code obtenu}, celui de
     * Minecraft, est alors le bon).
     *
     * @param marche hauteur (blocs) que le joueur monte sans sauter là où il est : ce qui est plus bas n'est pas un mur ; 0 en l'air
     */
    @Nullable
    public static Glisse corriger(Pieces pieces, Pousseur pousseur, AABB boite, Vec3 voulu, Vec3 obtenu, double marche) {
        double dx = voulu.x;
        double dz = voulu.z;
        if (dx * dx + dz * dz < 1e-10) {
            return null;
        }
        AABB la = boite.move(0, obtenu.y, 0);
        double[] bords = proches(pieces, la, dx, dz, marche);
        if (bords == null) {
            return null;
        }
        double hx = boite.getXsize() * 0.5;
        double hz = boite.getZsize() * 0.5;
        double cx = boite.minX + hx;
        double cz = boite.minZ + hz;
        // 1. contre les vrais bords : au premier touché, on suit ce bord avec ce qui reste du pas
        double fx = 0;
        double fz = 0;
        double rx = dx;
        double rz = dz;
        double pnx = 0;
        double pnz = 0;
        double tx = 0;
        double tz = 0;
        boolean touche = false;
        for (int tour = 0; tour < 4; tour++) {
            double premier = 2;
            int bord = -1;
            for (int k = 0; k < bords.length && bords[k + 6] > 0; k += N) {
                double nx = bords[k + 4];
                double nz = bords[k + 5];
                double a = rx * nx + rz * nz;
                if (a > -1e-9) continue;
                double t = ecart(bords, k, cx + fx, cz + fz, hx, hz) / -a;
                if (t > 1 || t >= premier) continue;
                t = Math.max(t, 0);
                // le coin du joueur qui touche ce bord est-il en face de lui à ce moment ?
                double kx = cx + fx + rx * t - Math.copySign(hx, nx) - bords[k];
                double kz = cz + fz + rz * t - Math.copySign(hz, nz) - bords[k + 1];
                double u = kx * bords[k + 2] + kz * bords[k + 3];
                if (u < 0 || u > bords[k + 6]) continue;
                premier = t;
                bord = k;
            }
            if (bord < 0) {
                fx += rx;
                fz += rz;
                break;
            }
            double nx = bords[bord + 4];
            double nz = bords[bord + 5];
            fx += rx * premier;
            fz += rz * premier;
            double d = ecart(bords, bord, cx + fx, cz + fz, hx, hz);
            if (d < 0) {
                // il était dans une dent (poussé par autre chose qu'un pas) : ramené au ras
                fx -= d * nx;
                fz -= d * nz;
            }
            rx *= 1 - premier;
            rz *= 1 - premier;
            double a = rx * nx + rz * nz;
            rx -= a * nx;
            rz -= a * nz;
            if (touche && rx * pnx + rz * pnz < -1e-9) {
                tx = tz = 0;   // coin rentrant : suivre ce bord ferait entrer dans le précédent
                break;
            }
            touche = true;
            pnx = nx;
            pnz = nz;
            tx = bords[bord + 2];
            tz = bords[bord + 3];
        }
        if (!touche) {
            return null;
        }
        // 2. le même déplacement joué par Minecraft (tous les autres obstacles comptent), dans l'ordre qui va le plus loin
        double y = obtenu.y;
        if (y > 0 && pousseur.pousser(new Vec3(0, y, 0), boite).y < y) {
            return null;
        }
        Vec3 r = deuxAxes(pousseur, la, fx, fz, Math.abs(fx) >= Math.abs(fz));
        if (Math.abs(r.x - fx) > 1e-7 || Math.abs(r.z - fz) > 1e-7) {
            Vec3 autre = deuxAxes(pousseur, la, fx, fz, Math.abs(fx) < Math.abs(fz));
            if (autre.x * fx + autre.z * fz > r.x * fx + r.z * fz) {
                r = autre;
            }
        }
        double perdu = (obtenu.x - r.x) * dx + (obtenu.z - r.z) * dz;
        if (perdu > PORTEE * Math.sqrt(dx * dx + dz * dz)) {
            return null;   // Minecraft va nettement plus loin : passage trop étroit pour ce calcul
        }
        if (y > 0 && voulu.y < y) {
            y += pousseur.pousser(new Vec3(0, voulu.y - y, 0), la.move(r.x, 0, r.z)).y;   // une marche montée : reposé dessus
        }
        return new Glisse(new Vec3(r.x, y, r.z), tx, tz);
    }

    /**
     * Accroupi au bord d'un sol en biais (HeraliZ, 24/12) : Minecraft retient le joueur en retirant chaque axe tour à tour, ce
     * qui l'arrêtait le long d'un bord penché dès qu'il poussait un peu vers le vide (jusqu'à 80 % plus lent). Il suit
     * maintenant ce bord comme un bord droit, un coin de son corps toujours au-dessus du sol.
     *
     * @param porte  la boîte donnée (déjà descendue de {@code pas}) touche quelque chose : le joueur ne tomberait pas
     * @param obtenu le pas laissé par Minecraft
     * @return le pas le long du bord, ou null si celui de Minecraft est le bon
     */
    @Nullable
    public static Vec3 retenir(Pieces pieces, java.util.function.Predicate<AABB> porte, AABB boite, Vec3 voulu, Vec3 obtenu, double pas) {
        double dx = voulu.x;
        double dz = voulu.z;
        double hx = boite.getXsize() * 0.5;
        double hz = boite.getZsize() * 0.5;
        double cx = boite.minX + hx;
        double cz = boite.minZ + hz;
        // Minecraft avance parfois un peu plus vers le vide (jusqu'au bout d'une dent), puis ne bouge plus : à une dent près, le
        // bord est le meilleur chemin
        double mieux = obtenu.x * dx + obtenu.z * dz - PORTEE * Math.sqrt(dx * dx + dz * dz);
        Vec3 out = null;
        boolean essaye = false;
        int y = Mth.floor(boite.minY - 0.01);
        for (int x = Mth.floor(boite.minX); x <= Mth.floor(boite.maxX); x++) {
            for (int z = Mth.floor(boite.minZ); z <= Mth.floor(boite.maxZ); z++) {
                List<Occupant> l = pieces.dans(x, y, z);
                for (int i = 0; l != null && i < l.size(); i++) {
                    Occupant o = l.get(i);
                    PieceKey key = o.key();
                    double[] t = PieceGeometry.get(key, o.state(), o.variant()).biais();
                    for (int k = 0; k < t.length; k += N) {
                        if (Math.abs(key.origin().getY() + t[k + 8] * PX - boite.minY) > 0.02) continue;   // pas le sol où il est
                        double nx = t[k + 4];
                        double nz = t[k + 5];
                        double a = dx * nx + dz * nz;
                        double px = key.origin().getX() + t[k] * PX;
                        double pz = key.origin().getZ() + t[k + 1] * PX;
                        double d = (cx - px) * nx + (cz - pz) * nz - hx * Math.abs(nx) - hz * Math.abs(nz) + 1e-3;
                        if (Math.abs(d) > PORTEE) continue;   // loin de ce bord, ou de l'autre côté (la pièce voisine)
                        if (!essaye) {
                            // le pas entier garde un appui : Minecraft le refusait parce qu'il essaie un axe à la fois
                            if (porte.test(boite.move(dx, -pas, dz))) {
                                return voulu;
                            }
                            essaye = true;
                        }
                        if (a <= 1e-9 || d + a <= 0) continue;   // ce pas ne sort pas de ce côté
                        double m = -d - a;   // au ras du vrai bord (Minecraft laisse aller jusqu'au bout des dents, un pixel plus loin)
                        double fx = dx + m * nx;
                        double fz = dz + m * nz;
                        double u = (cx + fx - Math.copySign(hx, nx) - px) * t[k + 2] + (cz + fz - Math.copySign(hz, nz) - pz) * t[k + 3];
                        double g = fx * dx + fz * dz;
                        if (g <= mieux || u < 0 || u > t[k + 6] * PX || !porte.test(boite.move(fx, -pas, fz))) continue;
                        mieux = g;
                        out = new Vec3(fx, voulu.y, fz);
                    }
                }
            }
        }
        return out;
    }

    /**
     * Le vrai plan d'un mur en biais touché en {@code p} (sur une dent de sa collision) par la face tournée vers (fx, fz) :
     * {nx, 0, nz, x, y, z}, normale et point ramené dessus ; null si ce qui est touché n'est pas en biais.
     */
    @Nullable
    public static double[] surface(List<Occupant> pieces, Vec3 p, int fx, int fz) {
        double pres = 2 * PX;
        double[] out = null;
        for (Occupant o : pieces) {
            PieceKey key = o.key();
            double[] t = PieceGeometry.get(key, o.state(), o.variant()).biais();
            double x = p.x - key.origin().getX();
            double y = (p.y - key.origin().getY()) * 16.0;
            double z = p.z - key.origin().getZ();
            for (int k = 0; k < t.length; k += N) {
                double nx = t[k + 4];
                double nz = t[k + 5];
                if (nx * fx + nz * fz < 0.3 || y < t[k + 7] - 1 || y > t[k + 8] + 1) continue;
                double dx = x - t[k] * PX;
                double dz = z - t[k + 1] * PX;
                double u = dx * t[k + 2] + dz * t[k + 3];
                double d = dx * nx + dz * nz;
                if (Math.abs(d) >= pres || u < -PX || u > (t[k + 6] + 1) * PX) continue;
                pres = Math.abs(d);
                out = new double[]{nx, 0, nz, p.x - d * nx, p.y, p.z - d * nz};
            }
        }
        return out;
    }

    /** Distance (blocs) du joueur centré en (x, z) au ras des dents du bord {@code k} ; négative : dans une dent. */
    private static double ecart(double[] b, int k, double x, double z, double hx, double hz) {
        double nx = b[k + 4];
        double nz = b[k + 5];
        return (x - b[k]) * nx + (z - b[k + 1]) * nz - hx * Math.abs(nx) - hz * Math.abs(nz) - b[k + 9];
    }

    private static Vec3 deuxAxes(Pousseur p, AABB b, double fx, double fz, boolean xDabord) {
        double x = 0;
        double z = 0;
        if (xDabord && fx != 0) {
            x = p.pousser(new Vec3(fx, 0, 0), b).x;
        }
        if (fz != 0) {
            z = p.pousser(new Vec3(0, 0, fz), b.move(x, 0, 0)).z;
        }
        if (!xDabord && fx != 0) {
            x = p.pousser(new Vec3(fx, 0, 0), b.move(0, 0, z)).x;
        }
        return new Vec3(x, 0, z);
    }

    /** Bords en biais que ce pas peut atteindre, en blocs du monde (longueur 0 : fin de la liste) ; null : aucun. */
    @Nullable
    private static double[] proches(Pieces pieces, AABB la, double dx, double dz, double marche) {
        double pas = Math.sqrt(dx * dx + dz * dz) + PORTEE;
        double hx = la.getXsize() * 0.5;
        double hz = la.getZsize() * 0.5;
        double cx = la.minX + hx;
        double cz = la.minZ + hz;
        int x0 = Mth.floor(la.minX + Math.min(dx, 0) - PORTEE);
        int x1 = Mth.floor(la.maxX + Math.max(dx, 0) + PORTEE);
        int z0 = Mth.floor(la.minZ + Math.min(dz, 0) - PORTEE);
        int z1 = Mth.floor(la.maxZ + Math.max(dz, 0) + PORTEE);
        int y0 = Mth.floor(la.minY + 1e-4);
        int y1 = Mth.floor(la.maxY - 1e-4);
        double[] out = null;
        int n = 0;
        long[] vues = null;
        int nVues = 0;
        for (int y = y0; y <= y1; y++) {
            for (int x = x0; x <= x1; x++) {
                for (int z = z0; z <= z1; z++) {
                    List<Occupant> l = pieces.dans(x, y, z);
                    if (l == null) continue;
                    piece:
                    for (int i = 0; i < l.size(); i++) {
                        Occupant o = l.get(i);
                        PieceKey key = o.key();
                        double[] t = PieceGeometry.get(key, o.state(), o.variant()).biais();
                        if (t.length == 0) continue;
                        for (int v = 0; v < nVues; v++) {
                            if (vues[v] == o.pieceId()) continue piece;
                        }
                        if (vues == null || nVues == vues.length) {
                            vues = vues == null ? new long[8] : java.util.Arrays.copyOf(vues, nVues * 2);
                        }
                        vues[nVues++] = o.pieceId();
                        double ox = key.origin().getX();
                        double oy = key.origin().getY();
                        double oz = key.origin().getZ();
                        for (int k = 0; k < t.length; k += N) {
                            double haut = oy + t[k + 8] * PX;
                            if (haut <= la.minY + 1e-4 || oy + t[k + 7] * PX >= la.maxY - 1e-4) continue;
                            if (haut <= la.minY + marche + 1e-4) continue;   // une marche : Minecraft la monte
                            double px = ox + t[k] * PX;
                            double pz = oz + t[k + 1] * PX;
                            double nx = t[k + 4];
                            double nz = t[k + 5];
                            double d = (cx - px) * nx + (cz - pz) * nz - hx * Math.abs(nx) - hz * Math.abs(nz);
                            if (d > pas || d < -PX * 0.5) continue;   // hors de portée, ou l'autre côté de la pièce
                            if (out == null || n * N == out.length) {
                                out = out == null ? new double[8 * N] : java.util.Arrays.copyOf(out, out.length * 2);
                            }
                            int q = n++ * N;
                            System.arraycopy(t, k, out, q, N);
                            out[q] = px;
                            out[q + 1] = pz;
                            out[q + 6] = t[k + 6] * PX;
                            out[q + 9] = t[k + 9] * PX + 1e-6;
                        }
                    }
                }
            }
        }
        return out;
    }
}
