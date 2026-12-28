package fr.heralisz.utils.zombies.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;
import fr.heraliz.noyau.AffichageConfig;
import fr.heralisz.utils.HeraliszUtils;
import fr.heralisz.utils.zombies.Corps;
import fr.heralisz.utils.zombies.Morceaux;
import fr.heralisz.utils.zombies.ZombieSurvie;
import fr.heralisz.utils.zombies.ZombiesSurvie.Tenue;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.client.renderer.texture.SimpleTexture;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import org.joml.Matrix3f;
import org.joml.Matrix4f;
import org.joml.Vector3f;

/**
 * Dessin des zombies du 28/12 (famille de « L'Éventré », 28 tenues, démembrement) :
 * <ul>
 * <li>une seule grande image pour toutes les tenues et toutes les blessures : tous les zombies partent à la carte graphique avec le
 * même réglage ;</li>
 * <li>les faces à dessiner sont choisies une fois, quand le corps change ou que le zombie change de distance
 * ({@link FacesZombies#visibles}) : à chaque image, on ne fait que poser 12 os et envoyer la liste ;</li>
 * <li>de loin : image deux puis quatre fois moins fine, plus de doigts ni de cratères, seulement les morceaux partis ;</li>
 * <li>gestes : marche, bras tendus, coup, mâchoire, tête qui suit le regard ; jambe cassée : il boite ; jambe partie : il rampe ;
 * sans tête : il titube.</li>
 * </ul>
 * L'ancien zombie reste là ({@link ZombiesSurvieClient.Rendu}) : réglage {@code zombies_nouveaux} du serveur, {@code /zombiesvus anciens}
 * chez un joueur, et secours si les fichiers du 28/12 ne se lisent pas.
 */
final class RenduZombies28 extends EntityRenderer<ZombieSurvie> {
    static final ResourceLocation IMAGE = new ResourceLocation(HeraliszUtils.MODID, "textures/entity/zombies_28dec/zombies.png");
    private static RenderType plein, fondu;
    /** Choix du joueur ({@code /zombiesvus}) ; le serveur peut imposer les anciens à tout le monde. */
    static volatile boolean voulus = true;
    /** Champ de vision de l'image en cours par rapport à 70° : dans une lunette, un zombie lointain garde ses détails. */
    static float zoom = 1f;
    /** Distances (blocs) : plus près, tout le détail ; entre les deux, image deux fois moins fine ; au-delà, quatre fois. */
    private static final float PRES = 12f, MOYEN = 26f;

    private final ZombiesSurvieClient.Rendu ancien;

    /** Le réglage d'envoi de la grande image (morceaux tombés : {@link Debris}) ; null avant le premier chargement. */
    static RenderType plein() {
        return plein;
    }

    RenduZombies28(EntityRendererProvider.Context ctx) {
        super(ctx);
        ancien = new ZombiesSurvieClient.Rendu(ctx);
        shadowRadius = 0.5f;
        // la grande image est lue avec les ressources, jamais au premier zombie croisé
        Minecraft.getInstance().getTextureManager().register(IMAGE, new SimpleTexture(IMAGE));
        plein = RenderType.entityCutoutNoCull(IMAGE);
        fondu = RenderType.entityTranslucent(IMAGE);
    }

    /** Ce que le dessin garde sur chaque zombie (champ {@link ZombieSurvie#dessin}). */
    static final class Dessin {
        int version = -1, loin = -1;
        int[] faces;
        FacesZombies.Faces f;
        Corps corps;
        boolean rampe, boiteD, boiteG, sansJambeD, sansJambeG, sansPiedD, sansPiedG, sansTete;
        /** Âge du zombie (ticks) quand il s'est mis à ramper. */
        float rampeDepuis = -1000f;
        /** État déjà dessiné une fois : au changement suivant, ce qui part tombe par terre ({@link Debris}). */
        boolean vu;
        long etat;
        int protections;
    }

    @Override
    public ResourceLocation getTextureLocation(ZombieSurvie z) {
        return IMAGE;
    }

    @Override
    public void render(ZombieSurvie z, float lacet, float partiel, PoseStack ps, MultiBufferSource buf, int lumiere) {
        FacesZombies.Faces f = voulus && AffichageConfig.zombiesNouveaux() ? FacesZombies.de(z.apparence()) : null;
        if (f == null) {
            ancien.render(z, lacet, partiel, ps, buf, lumiere);
            return;
        }
        if (!z.isInvisible()) {
            Dessin d = (Dessin) z.dessin;
            if (d == null) z.dessin = d = new Dessin();
            double d2 = entityRenderDispatcher.distanceToSqr(z) * zoom * zoom;
            int loin = d2 < PRES * PRES ? 0 : d2 < MOYEN * MOYEN ? 1 : 2;
            if (d.version != z.versionCorps || d.loin != loin || d.f != f) {
                // une blessure de plus sur un zombie déjà vu : ce qui part tombe par terre (jamais pour un zombie qui arrive déjà abîmé)
                if (d.vu && d.f == f && (d.etat != z.etat() || d.protections != z.protections())) Debris.changement(z, d, f, z.etat(), z.protections(), partiel);
                changer(z, d, f, loin, partiel);
            }
            dessiner(z, d, partiel, ps, buf, lumiere);
        }
        super.render(z, lacet, partiel, ps, buf, lumiere);          // le nom au-dessus de la tête, s'il en a un
    }

    private static void changer(ZombieSurvie z, Dessin d, FacesZombies.Faces f, int loin, float partiel) {
        Tenue t = z.apparence();
        long e = z.etat();
        int p = z.protections();
        d.f = f;
        d.corps = Corps.de(t);
        d.faces = FacesZombies.visibles(t, f, e, p, z.style(), loin);
        long ef = Morceaux.effectif(e);
        boolean rampe = Morceaux.jambePartie(ef, 0) || Morceaux.jambePartie(ef, 1);
        if (rampe && !d.rampe) d.rampeDepuis = d.vu ? z.tickCount + partiel : -1000f;
        d.rampe = rampe;
        d.sansJambeD = Morceaux.jambePartie(ef, 0);
        d.sansJambeG = Morceaux.jambePartie(ef, 1);
        d.sansPiedD = Morceaux.etat(ef, Morceaux.PIED) == Morceaux.PARTI;
        d.sansPiedG = Morceaux.etat(ef, Morceaux.PIED + Morceaux.GAUCHE) == Morceaux.PARTI;
        // il boite pour les blessures reçues, pas pour celles que sa tenue montre depuis toujours (comme le serveur : DemembrementServeur.effets)
        long recu = z.blessures();
        d.boiteD = Morceaux.jambeCassee(recu, 0) || Morceaux.etat(recu, Morceaux.PIED) == Morceaux.PARTI;
        d.boiteG = Morceaux.jambeCassee(recu, 1) || Morceaux.etat(recu, Morceaux.PIED + Morceaux.GAUCHE) == Morceaux.PARTI;
        d.sansTete = (p & Morceaux.SANS_TETE) != 0;
        d.etat = e;
        d.protections = p;
        d.version = z.versionCorps;
        d.loin = loin;
        d.vu = true;
    }

    // ------------------------------------------------------------------------------------------------ pose
    /** Tampons du fil d'affichage : rien n'est créé à chaque image. */
    private static final float[] A = new float[Corps.OS * 6], R = new float[Corps.OS * 6];
    static final Matrix4f[] M = new Matrix4f[Corps.OS], FIN = new Matrix4f[Corps.OS];
    static final Matrix3f[] NOR = new Matrix3f[Corps.OS];
    private static final Matrix3f T3 = new Matrix3f();
    private static final Vector3f V = new Vector3f();

    static {
        for (int i = 0; i < Corps.OS; i++) {
            M[i] = new Matrix4f();
            FIN[i] = new Matrix4f();
            NOR[i] = new Matrix3f();
        }
    }

    private static final int X = 0, Y = 1, Z = 2, TY = 4;
    private static final int BASSIN = Corps.BASSIN * 6, TORSE = Corps.TORSE * 6, TETE = Corps.TETE * 6, BRAS_D = Corps.BRAS_D * 6,
            AVANT_D = Corps.AVANT_BRAS_D * 6, BRAS_G = Corps.BRAS_G * 6, AVANT_G = Corps.AVANT_BRAS_G * 6, CUISSE_D = Corps.CUISSE_D * 6,
            TIBIA_D = Corps.TIBIA_D * 6, CUISSE_G = Corps.CUISSE_G * 6, TIBIA_G = Corps.TIBIA_G * 6, MACHOIRE = Corps.MACHOIRE * 6;

    /**
     * Pose les 12 os dans {@link #M} (repère du modèle : 16 unités par bloc, y vers le bas, pieds à 24) à partir de la pose de repos
     * de la tenue et des gestes du moment.
     */
    static void poser(ZombieSurvie z, Dessin d, float partiel) {
        Corps c = d.corps;
        System.arraycopy(c.pose, 0, A, 0, A.length);
        float age = z.tickCount + partiel;
        float amp = Math.min(1f, z.walkAnimation.speed(partiel));
        float phase = z.walkAnimation.position(partiel) * 0.6662f;
        float coup = z.getAttackAnim(partiel);
        boolean chasse = z.isAggressive();
        float tete = Mth.clamp(Mth.wrapDegrees(Mth.rotLerp(partiel, z.yHeadRotO, z.yHeadRot) - Mth.rotLerp(partiel, z.yBodyRotO, z.yBodyRot)), -80f, 80f) * Mth.DEG_TO_RAD;
        float regard = Mth.lerp(partiel, z.xRotO, z.getXRot()) * Mth.DEG_TO_RAD;
        float sin = Mth.sin(phase), cos = Mth.cos(phase);
        float frappe = coup > 0f ? Mth.sin(coup * Mth.PI) : 0f;

        // ---- debout
        float pasD = d.boiteD ? 0.3f : 1f, pasG = d.boiteG ? 0.3f : 1f;
        A[CUISSE_D + X] = A[CUISSE_D + X] * 0.4f * (1f - amp) + cos * 0.85f * amp * pasD;
        A[CUISSE_G + X] = A[CUISSE_G + X] * 0.4f * (1f - amp) - cos * 0.85f * amp * pasG;
        A[TIBIA_D + X] = A[TIBIA_D + X] * 0.5f * (1f - amp) + Math.max(0f, sin) * 0.9f * amp * pasD;
        A[TIBIA_G + X] = A[TIBIA_G + X] * 0.5f * (1f - amp) + Math.max(0f, -sin) * 0.9f * amp * pasG;
        if (d.boiteD || d.boiteG) {                                   // jambe cassée : le corps tombe du côté qui ne porte plus
            float cote = d.boiteD && !d.boiteG ? -1f : d.boiteG && !d.boiteD ? 1f : 0f;
            A[BASSIN + Z] += cote * (0.07f + 0.09f * Math.max(0f, -cote * sin)) * (0.4f + 0.6f * amp);
            A[TORSE + Z] -= 0.05f * cote;
        }
        A[TORSE + X] += 0.06f * amp + Mth.sin(age * 0.05f) * 0.02f;
        A[TORSE + Y] += sin * 0.07f * amp;
        float leve = (chasse ? 0.22f : 0f) + frappe * 0.8f;
        A[BRAS_D + X] += -cos * 0.18f * amp + Mth.sin(age * 0.06f) * 0.04f - leve;
        A[BRAS_G + X] += cos * 0.18f * amp + Mth.sin(age * 0.06f + 1.7f) * 0.04f - leve;
        A[AVANT_D + X] *= 1f - frappe * 0.7f;
        A[AVANT_G + X] *= 1f - frappe * 0.7f;
        A[TETE + X] = A[TETE + X] * 0.6f + regard;
        A[TETE + Y] = A[TETE + Y] * 0.6f + tete;
        float bouche = coup > 0f ? 0.2f + 0.45f * frappe : chasse ? 0.3f + 0.12f * Mth.sin(age * 0.35f) : 0.1f + 0.12f * Math.max(0f, Mth.sin(age * 0.07f));
        A[MACHOIRE + X] = A[MACHOIRE + X] * 0.5f + bouche;
        if (d.sansTete) {                                             // sans tête : il titube, les bras battent
            A[TORSE + Z] += Mth.sin(age * 0.45f) * 0.14f;
            A[TORSE + X] += Mth.sin(age * 0.3f) * 0.08f;
            A[BRAS_D + X] += Mth.sin(age * 0.5f) * 0.35f;
            A[BRAS_G + X] += Mth.sin(age * 0.5f + 2f) * 0.35f;
        }

        // ---- à plat ventre (une jambe partie) : il se traîne sur les bras
        float k = d.rampe ? Mth.clamp((age - d.rampeDepuis) / 8f, 0f, 1f) : 0f;
        if (k > 0f) {
            System.arraycopy(c.pose, 0, R, 0, R.length);
            Corps.poseRampe(R);                                       // la même pose que celle où le serveur cherche le morceau touché
            R[BASSIN + Z] = sin * 0.08f * amp;
            R[TORSE + Y] = sin * 0.12f * amp;
            R[TETE + X] += regard * 0.5f;
            R[TETE + Y] = tete;
            R[BRAS_D + X] += cos * 0.25f * amp - frappe * 0.3f;
            R[BRAS_G + X] += -cos * 0.25f * amp - frappe * 0.3f;
            R[AVANT_D + X] -= Math.max(0f, sin) * 0.4f * amp;
            R[AVANT_G + X] -= Math.max(0f, -sin) * 0.4f * amp;
            R[MACHOIRE + X] = A[MACHOIRE + X];
            for (int i = 0; i < A.length; i++) A[i] += (R[i] - A[i]) * k;
        }

        for (int i = 0; i < Corps.OS; i++) {
            int o = i * 6, parent = Corps.parent(i);
            Matrix4f m = parent < 0 ? M[i].identity() : M[i].set(M[parent]);
            m.translate(c.pivots[i * 3] + A[o + 3], c.pivots[i * 3 + 1] + A[o + 4], c.pivots[i * 3 + 2] + A[o + 5])
                    .rotateZ(A[o + 2]).rotateY(A[o + 1]).rotateX(A[o]);
        }
        // debout : le pied le plus bas touche le sol, quelle que soit la foulée
        float bas = -Float.MAX_VALUE;
        if (!d.sansJambeD) bas = Math.max(bas, M[Corps.TIBIA_D].transformPosition(0f, d.sansPiedD ? 5f : c.semelleD, 0f, V).y);
        if (!d.sansJambeG) bas = Math.max(bas, M[Corps.TIBIA_G].transformPosition(0f, d.sansPiedG ? 5f : c.semelleG, 0f, V).y);
        sol = bas == -Float.MAX_VALUE ? 0f : (24f - bas) * (1f - k);
    }

    /** Décalage vertical (unités du modèle) qui pose le zombie au sol, calculé par {@link #poser}. */
    static float sol;

    /** Place le modèle dans le monde comme le font les créatures de Minecraft, puis calcule {@link #FIN} et {@link #NOR}. */
    static void placer(ZombieSurvie z, float partiel, PoseStack ps) {
        ps.mulPose(Axis.YP.rotationDegrees(180f - Mth.rotLerp(partiel, z.yBodyRotO, z.yBodyRot)));
        if (z.deathTime > 0) {
            float t = Math.min(1f, Mth.sqrt((z.deathTime + partiel - 1f) / 20f * 1.6f));
            ps.mulPose(Axis.ZP.rotationDegrees(t * 90f));
        }
        ps.scale(-1f, -1f, 1f);
        ps.translate(0f, -1.501f, 0f);
        ps.scale(0.0625f, 0.0625f, 0.0625f);
        ps.translate(0f, sol, 0f);
        Matrix4f base = ps.last().pose();
        Matrix3f nb = ps.last().normal();
        for (int i = 0; i < Corps.OS; i++) {
            FIN[i].set(base).mul(M[i]);
            NOR[i].set(nb).mul(M[i].get3x3(T3));
        }
    }

    private void dessiner(ZombieSurvie z, Dessin d, float partiel, PoseStack ps, MultiBufferSource buf, int lumiere) {
        poser(z, d, partiel);
        ps.pushPose();
        placer(z, partiel, ps);
        ps.last().normal().transform(V.set(0f, -1f, 0f));
        float hx = V.x, hy = V.y, hz = V.z;
        ps.popPose();
        float visible = ZombiesSurvieClient.visible(z, partiel);
        VertexConsumer vc = buf.getBuffer(visible < 1f ? fondu : plein);
        int teinte = OverlayTexture.pack(OverlayTexture.u(0f), OverlayTexture.v(z.hurtTime > 0 && z.deathTime <= 0));     // éclair du coup reçu, mais jamais un cadavre rouge vif (goût du propriétaire : sang sombre)
        FacesZombies.Faces f = d.f;
        float[] coins = f.coins, uv = f.uv, normales = f.normales;
        int[] faces = d.faces;
        int finesse = d.loin * 4;
        for (int n = 0; n < faces.length; n++) {
            int q = faces[n], os = f.os[q], k = q * 12, u = k + finesse;
            Matrix4f m = FIN[os];
            float nx, ny, nz;
            int lum;
            if ((f.drapeaux[q] & FacesZombies.LUEUR) != 0) {
                nx = hx;
                ny = hy;
                nz = hz;
                lum = LightTexture.FULL_BRIGHT;
            } else {
                NOR[os].transform(V.set(normales[q * 3], normales[q * 3 + 1], normales[q * 3 + 2]));
                nx = V.x;
                ny = V.y;
                nz = V.z;
                lum = lumiere;
            }
            float u0 = uv[u], v0 = uv[u + 1], u1 = uv[u + 2], v1 = uv[u + 3];
            sommet(vc, m, coins[k], coins[k + 1], coins[k + 2], visible, u0, v0, teinte, lum, nx, ny, nz);
            sommet(vc, m, coins[k + 3], coins[k + 4], coins[k + 5], visible, u1, v0, teinte, lum, nx, ny, nz);
            sommet(vc, m, coins[k + 6], coins[k + 7], coins[k + 8], visible, u1, v1, teinte, lum, nx, ny, nz);
            sommet(vc, m, coins[k + 9], coins[k + 10], coins[k + 11], visible, u0, v1, teinte, lum, nx, ny, nz);
        }
    }

    static void sommet(VertexConsumer vc, Matrix4f m, float x, float y, float z, float a, float u, float v, int teinte, int lum, float nx, float ny, float nz) {
        vc.vertex(m.m00() * x + m.m10() * y + m.m20() * z + m.m30(), m.m01() * x + m.m11() * y + m.m21() * z + m.m31(),
                m.m02() * x + m.m12() * y + m.m22() * z + m.m32(), 1f, 1f, 1f, a, u, v, teinte, lum, nx, ny, nz);
    }
}
