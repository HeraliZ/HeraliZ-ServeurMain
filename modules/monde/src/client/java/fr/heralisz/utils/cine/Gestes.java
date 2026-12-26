package fr.heralisz.utils.cine;

import net.minecraft.util.Mth;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.api.distmarker.OnlyIn;

/**
 * Les gestes des morts de la cinématique ({@link Goule}) : zombies en blocs, bras et jambes droits comme en jeu. Course, escalade,
 * attente voûtée, festin à genoux, assis, couché, collé à une vitre. Angles en radians, mêmes sens que les personnages de Minecraft ;
 * i : numéro du mort (chacun a sa façon).
 */
@OnlyIn(Dist.CLIENT)
final class Gestes {
    /** Hauteur des hanches au repos, demi-épaisseur d'une jambe (blocs). */
    static final double HANCHES = 12 * MortModele.U, CUISSE = 2 * MortModele.U;

    private Gestes() {}

    private static float s(float a) {
        return Mth.sin(a);
    }

    /** Part propre à chacun, de -1 à 1. */
    private static float soi(int i, int k) {
        return Mth.sin(i * 12.9898f + k * 78.233f);
    }

    /** Pose le mort sur le sol : la plus basse de ses semelles. */
    static void auSol(Goule g, double sol) {
        g.y += sol - Math.min(g.point("pied_g").y, g.point("pied_d").y);
    }

    /** Course : grandes enjambées, buste en avant, les bras tendus du zombie, l'un plus haut que l'autre, qui battent à chaque foulée. */
    static void course(Goule g, float ph, int i, float rage) {
        float a = 1.05f + 0.15f * soi(i, 1), haut = 0.22f * soi(i, 2);
        g.a("jambe_g", -a * s(ph), 0, -0.03f);
        g.a("jambe_d", a * s(ph), 0, 0.03f);
        g.a("bras_g", -1.45f + haut + 0.32f * s(ph) + 0.10f * s(ph * 1.9f + i) * rage, 0.10f, -0.08f);
        g.a("bras_d", -1.45f - haut - 0.32f * s(ph) + 0.10f * s(ph * 2.3f + i) * rage, -0.10f, 0.08f);
        g.a("torse", 0.30f + 0.05f * s(ph * 2 + 0.4f), -0.14f * s(ph), 0.06f * s(ph + 0.7f) + 0.05f * soi(i, 3));
        g.a("tete", -0.26f + 0.08f * s(ph * 2 + 1f) * rage, 0.08f * s(ph) + 0.18f * soi(i, 5), 0.10f * s(ph * 1.3f + i) * rage + 0.08f * soi(i, 4));
        g.machoire = 0.55f + 0.45f * Math.abs(s(ph * 0.8f + i));
    }

    /** Ils se bousculent et grimpent : les bras passent l'un après l'autre au-dessus de la tête, les jambes cherchent une prise. */
    static void grimpe(Goule g, float ph, int i) {
        float p = ph + i;
        g.a("jambe_g", -0.45f - 0.50f * s(p), 0, -0.06f);
        g.a("jambe_d", -0.45f + 0.50f * s(p), 0, 0.06f);
        g.a("bras_g", -2.35f + 0.45f * s(p + 1.2f), 0, -0.10f);
        g.a("bras_d", -2.35f - 0.45f * s(p + 1.2f), 0, 0.10f);
        g.a("torse", 0.10f, 0.12f * s(p), 0.08f * s(ph * 0.7f + i));
        g.a("tete", -0.30f + 0.10f * s(ph * 1.7f + i), 0.20f * s(ph * 0.6f + i), 0.10f * s(p));
        g.machoire = 0.60f + 0.40f * s(ph * 0.9f + i);
    }

    /** Immobile : les bras à demi levés, il se balance, la tête tressaute. */
    static void voute(Goule g, float ph, int i) {
        float q = s(ph + i), t = Math.max(0, s(ph * 3.1f + i * 2) - 0.86f) * 5f;
        g.a("jambe_g", -0.12f, 0, -0.03f);
        g.a("jambe_d", 0.12f, 0, 0.03f);
        g.a("torse", 0.16f + 0.03f * q, 0.08f * soi(i, 3), 0.03f * q);
        g.a("bras_g", -0.75f + 0.08f * q + 0.3f * soi(i, 1), 0, -0.05f);
        g.a("bras_d", -0.55f - 0.08f * q - 0.3f * soi(i, 2), 0, 0.05f);
        g.a("tete", 0.05f + 0.10f * t, 0.12f * s(ph * 0.6f + i) + 0.18f * t, 0.20f * soi(i, 5) + 0.10f * t);
        g.machoire = 0.35f + 0.20f * Math.abs(q);
    }

    /** À genoux sur un corps : il plonge, arrache, relève la tête, mâche. sol : le plancher. */
    static void festin(Goule g, float ph, double sol) {
        float m = s(ph * 0.55f), a = s(ph * 0.27f), tire = Math.max(0, m);
        g.a("jambe_g", 1.50f, 0.12f, 0);
        g.a("jambe_d", 1.50f, -0.12f, 0);
        g.a("torse", 0.72f - 0.42f * tire, 0.06f * a, 0.05f * a);
        g.a("bras_g", -1.10f - 0.40f * tire, 0.18f, 0);
        g.a("bras_d", -1.10f - 0.15f * tire, -0.18f, 0);
        g.a("tete", 0.45f - 0.55f * tire, 0.12f * a, 0.10f * s(ph * 0.9f) * tire);
        g.machoire = 0.25f + 0.40f * Math.abs(s(ph * 1.15f)) + 0.25f * (1 - tire);
        g.y = sol + CUISSE + 0.02 - HANCHES;
    }

    /** Assis, comme les joueurs : jambes droites devant lui, mains sur les cuisses. */
    static void assis(Goule g) {
        g.raz();
        g.a("jambe_g", -1.50f, -0.12f, 0);
        g.a("jambe_d", -1.50f, 0.12f, 0);
        g.a("torse", -0.05f, 0, 0);
        g.a("bras_g", -0.62f, 0, -0.04f);
        g.a("bras_d", -0.62f, 0, 0.04f);
        g.a("tete", 0.12f, 0, 0.06f);
    }

    /** Mort étendu : sur le dos les bras en croix, sur le ventre, ou sur le flanc. */
    static void couche(Goule g, int i) {
        g.raz();
        g.tangage = i == 1 ? 90f : -90f;
        g.roulis = i == 2 ? 80f : 0f;
        g.a("tete", 0, i == 0 ? 1.40f : -1.40f, 0);               // la joue au sol : de biais, la tête en bloc tenait sur une arête
        g.a("bras_g", i == 2 ? -1.2f : 0f, 0, i == 0 ? -1.35f : -0.5f);
        g.a("bras_d", i == 2 ? -0.7f : 0f, 0, i == 0 ? 0.9f : 1.5f);
        g.a("jambe_g", i == 2 ? -0.9f : 0f, 0, -0.14f);
        g.a("jambe_d", i == 2 ? -0.4f : 0f, 0, i == 0 ? 0.30f : 0.10f);
        g.machoire = i == 0 ? 0.7f : 0.3f;
    }

    /** Accroché au flanc du train, le visage contre le verre, les bras levés ; f : rage (0..). */
    static void vitre(Goule g, float t, float rage) {
        float f = s(t * 0.9f) * rage, h = s(t * 0.37f) * rage;
        g.a("jambe_g", -0.35f + 0.20f * f, 0, -0.05f);
        g.a("jambe_d", -0.35f - 0.20f * f, 0, 0.05f);
        g.a("torse", 0.06f, 0.05f * h, 0.04f * f);
        g.a("tete", 0.04f + 0.04f * f, 0.08f * h, 0.06f + 0.06f * f);
    }

    /** Le visage du mort amené contre un point. */
    static void visageA(Goule g, Vec3 cible) {
        g.amener(g.visage(), cible);
    }
}
