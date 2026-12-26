package fr.heralisz.utils.cine;

import net.minecraft.util.Mth;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.api.distmarker.OnlyIn;

/**
 * Les gestes des morts de la cinématique ({@link Goule}) : course désarticulée, escalade, attente voûtée, festin accroupi, assis,
 * couché, collé à une vitre. Angles en radians, mêmes sens que les personnages de Minecraft ; i : numéro du mort (chacun a sa façon).
 */
@OnlyIn(Dist.CLIENT)
final class Gestes {
    private Gestes() {}

    private static float s(float a) {
        return Mth.sin(a);
    }

    /** Part propre à chacun, de -1 à 1. */
    private static float soi(int i, int k) {
        return Mth.sin(i * 12.9898f + k * 78.233f);
    }

    /** Pose le mort sur le sol : la plus basse de ses chevilles à 8 cm. */
    static void auSol(Goule g, double sol) {
        double bas = Math.min(g.point("pied_g").y, g.point("pied_d").y);
        g.y += sol + 0.085 - bas;
    }

    /** Course d'infecté : grandes foulées inégales, buste jeté en avant, un bras tendu qui happe, l'autre qui bat, la tête qui claque. */
    static void course(Goule g, float ph, int i, float rage) {
        float a = 0.95f + 0.18f * soi(i, 1), boite = 0.22f * Math.max(0, soi(i, 2));
        for (int c = 0; c < 2; c++) {
            String o = c == 0 ? "g" : "d";
            float p = ph + (c == 0 ? 0 : Mth.PI), cote = c == 0 ? 1f : -1f, amp = a * (c == 0 ? 1f : 1f - boite);
            float cuisse = -0.30f - amp * s(p), monte = Math.max(0, Mth.cos(p));
            g.a("cuisse_" + o, cuisse, 0.10f * cote, 0.04f * cote);
            g.a("tibia_" + o, 0.22f + 1.35f * monte * monte + 0.25f * Math.max(0, -s(p)), 0, 0);
            g.a("pied_" + o, 0.10f + 0.45f * Math.max(0, s(p + 0.6f)) - 0.25f * monte, 0, 0);
            boolean tendu = (i & 1) == c;                                         // un bras cherche la proie, l'autre bat la mesure
            float v = 0.16f * s(ph * 1.9f + i) * rage;
            if (tendu) {
                g.a("bras_" + o, -1.45f + 0.28f * s(p) + v, -0.12f * cote, -0.10f * cote);
                g.a("avantbras_" + o, -0.42f - 0.25f * Math.max(0, s(ph * 1.3f)), 0, 0);
                g.a("main_" + o, 0.35f * s(ph * 2.3f + i), 0, 0);
                g.a("doigts_" + o, 0.30f + 0.30f * s(ph * 2.7f + i), 0, 0);
            } else {
                g.a("bras_" + o, -0.35f + 0.85f * s(p), 0, -0.22f * cote);
                g.a("avantbras_" + o, -0.85f - 0.35f * s(p + 0.5f), 0, 0);
                g.a("main_" + o, 0.25f, 0, 0.2f * cote);
                g.a("doigts_" + o, 0.55f, 0, 0);
            }
        }
        g.a("hanches", 0.10f, 0.16f * s(ph), 0.05f * s(ph));
        g.a("torse", 0.42f + 0.07f * s(ph * 2 + 0.4f), -0.26f * s(ph), 0.08f * s(ph + 0.7f) + 0.06f * soi(i, 3));
        g.a("cou", 0.10f, 0, 0.12f * soi(i, 4));
        g.a("tete", -0.42f + 0.12f * s(ph * 2 + 1f) * rage, 0.10f * s(ph) + 0.18f * soi(i, 5), 0.16f * s(ph * 1.3f + i) * rage);
        g.machoire = 0.45f + 0.45f * Math.abs(s(ph * 0.8f + i));
    }

    /** Ils se bousculent et grimpent : bras qui passent l'un après l'autre, genoux qui cherchent une prise. */
    static void grimpe(Goule g, float ph, int i) {
        for (int c = 0; c < 2; c++) {
            String o = c == 0 ? "g" : "d";
            float p = ph + (c == 0 ? 0 : Mth.PI) + i, cote = c == 0 ? 1f : -1f;
            g.a("cuisse_" + o, -0.75f - 0.55f * s(p), 0.15f * cote, 0);
            g.a("tibia_" + o, 1.05f + 0.45f * s(p + 0.8f), 0, 0);
            g.a("bras_" + o, -2.35f + 0.50f * s(p + 1.2f), 0, -0.16f * cote);
            g.a("avantbras_" + o, -0.55f + 0.40f * s(p + 2.0f), 0, 0);
            g.a("main_" + o, 0.45f, 0, 0);
            g.a("doigts_" + o, 0.6f + 0.3f * s(p * 2), 0, 0);
        }
        g.a("torse", 0.18f, 0.14f * s(ph + i), 0.10f * s(ph * 0.7f + i));
        g.a("cou", -0.10f, 0, 0);
        g.a("tete", -0.35f + 0.10f * s(ph * 1.7f + i), 0.20f * s(ph * 0.6f + i), 0.10f * s(ph + i));
        g.machoire = 0.55f + 0.40f * s(ph * 0.9f + i);
    }

    /** Immobile, voûté : un poids sur une hanche, les bras qui pendent, la tête qui tressaute. */
    static void voute(Goule g, float ph, int i) {
        float q = s(ph + i), t = Math.max(0, s(ph * 3.1f + i * 2) - 0.86f) * 5f;
        g.a("hanches", 0.05f, 0.10f * soi(i, 1), 0.06f * soi(i, 2));
        g.a("cuisse_g", -0.18f, 0.06f, 0);
        g.a("tibia_g", 0.28f, 0, 0);
        g.a("cuisse_d", 0.05f, -0.06f, 0);
        g.a("tibia_d", 0.12f, 0, 0);
        g.a("torse", 0.38f + 0.04f * q, 0.10f * soi(i, 3), 0.10f * soi(i, 4) + 0.03f * q);
        g.a("bras_g", -0.42f + 0.07f * q, 0, -0.10f);
        g.a("bras_d", -0.30f - 0.06f * q, 0, 0.12f);
        g.a("avantbras_g", -0.45f, 0, 0);
        g.a("avantbras_d", -0.30f, 0, 0);
        g.a("doigts_g", 0.4f, 0, 0);
        g.a("doigts_d", 0.35f, 0, 0);
        g.a("cou", 0.16f, 0, 0);
        g.a("tete", -0.28f + 0.10f * t, 0.12f * s(ph * 0.6f + i) + 0.18f * t, 0.22f * soi(i, 5) + 0.10f * t);
        g.machoire = 0.30f + 0.14f * Math.abs(q);
    }

    /** Accroupi sur un corps : il arrache, relève la tête, mâche. */
    static void festin(Goule g, float ph) {
        float m = s(ph * 0.55f), a = s(ph * 0.27f), tire = Math.max(0, m);
        for (int c = 0; c < 2; c++) {
            String o = c == 0 ? "g" : "d";
            float cote = c == 0 ? 1f : -1f;
            g.a("cuisse_" + o, -1.95f, 0.42f * cote, 0);
            g.a("tibia_" + o, 2.35f, 0, 0);
            g.a("pied_" + o, -0.45f, 0, 0);
            g.a("bras_" + o, -0.85f - 0.35f * tire * (c == 0 ? 1 : 0.4f), -0.22f * cote, 0);
            g.a("avantbras_" + o, -0.80f - 0.55f * tire * (c == 0 ? 1 : 0.5f), 0, 0);
            g.a("main_" + o, 0.25f, 0, 0);
            g.a("doigts_" + o, 0.75f, 0, 0);
        }
        g.a("hanches", 0.18f, 0, 0);
        g.a("torse", 0.82f - 0.22f * tire, 0.06f * a, 0.06f * a);
        g.a("cou", 0.34f - 0.30f * tire, 0, 0);
        g.a("tete", 0.42f - 0.55f * tire, 0.12f * a, 0.10f * s(ph * 0.9f) * tire);
        g.machoire = 0.20f + 0.35f * Math.abs(s(ph * 1.15f)) + 0.25f * (1 - tire);
    }

    /** Assis, le dos calé, les mains posées sur les cuisses. */
    static void assis(Goule g) {
        g.raz();
        for (int c = 0; c < 2; c++) {
            String o = c == 0 ? "g" : "d";
            float cote = c == 0 ? 1f : -1f;
            g.a("cuisse_" + o, -1.50f, 0.10f * cote, 0);
            g.a("tibia_" + o, 1.42f, 0, 0);
            g.a("bras_" + o, -0.42f, 0, -0.07f * cote);
            g.a("avantbras_" + o, -0.95f, -0.18f * cote, 0);
            g.a("main_" + o, 0.25f, 0, 0);
            g.a("doigts_" + o, 0.35f, 0, 0);
        }
        g.a("torse", -0.06f, 0, 0);
        g.a("cou", 0.18f, 0, 0);
        g.a("tete", 0.10f, 0, 0.08f);
    }

    /** Mort étendu : sur le dos les bras en croix, sur le ventre, ou recroquevillé sur le flanc. */
    static void couche(Goule g, int i) {
        g.raz();
        g.tangage = i == 1 ? 90f : -90f;
        g.roulis = i == 2 ? 72f : 0f;
        g.a("cou", 0.05f, 0, 0);
        g.a("tete", -0.05f, i == 0 ? 0.95f : -0.6f, i == 0 ? 0.25f : 0);
        g.a("bras_g", -0.25f, 0, i == 0 ? -1.25f : -0.45f);
        g.a("bras_d", -0.15f, 0, i == 0 ? 0.75f : 1.10f);
        g.a("avantbras_g", -0.55f, 0, 0);
        g.a("avantbras_d", i == 2 ? -1.3f : -0.35f, 0, 0);
        g.a("cuisse_g", i == 2 ? -1.25f : -0.12f, 0.10f, 0);
        g.a("cuisse_d", i == 2 ? -0.95f : 0.10f, -0.20f, 0);
        g.a("tibia_g", i == 2 ? 1.5f : 0.35f, 0, 0);
        g.a("tibia_d", i == 2 ? 1.2f : 0.15f, 0, 0);
        g.a("torse", i == 2 ? 0.45f : 0f, 0.10f, 0.05f);
        g.machoire = i == 0 ? 0.55f : 0.25f;
    }

    /** Accroché au flanc du train, la joue écrasée sur le verre ; f : rage (0..). */
    static void vitre(Goule g, float t, float rage) {
        float f = s(t * 0.9f) * rage, h = s(t * 0.37f) * rage;
        for (int c = 0; c < 2; c++) {
            String o = c == 0 ? "g" : "d";
            g.a("main_" + o, -0.85f, 0, 0);
            g.a("doigts_" + o, -0.12f, 0, 0);
            g.a("cuisse_" + o, -0.55f + 0.15f * (c == 0 ? f : -f), 0, 0);
            g.a("tibia_" + o, 0.95f, 0, 0);
        }
        g.a("torse", 0.10f, 0.05f * h, 0.05f * f);
        g.a("cou", 0.04f, 0.06f * h, 0);
        g.a("tete", -0.06f + 0.05f * f, 0.16f + 0.10f * h, 0.10f + 0.07f * f);
    }

    /** Le visage du mort amené contre un point (le bout du nez touche). */
    static void visageA(Goule g, Vec3 cible) {
        g.amener(g.visage(), cible);
    }
}
