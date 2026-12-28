package fr.heralisz.utils.zombies.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;
import fr.heralisz.utils.HeraliszUtils;
import fr.heralisz.utils.zombies.animaux.AnimalZombie;
import fr.heralisz.utils.zombies.animaux.CorpsAnimal;
import fr.heralisz.utils.zombies.animaux.Espece;
import fr.heralisz.utils.zombies.animaux.MorceauxAnimal;
import net.minecraft.client.Minecraft;
import net.minecraft.client.ParticleStatus;
import net.minecraft.client.renderer.LevelRenderer;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.client.renderer.texture.SimpleTexture;
import net.minecraft.core.BlockPos;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.world.phys.Vec3;
import org.joml.Matrix3f;
import org.joml.Matrix4f;
import org.joml.Vector3f;

/**
 * Dessin des animaux zombies (28/12 : chèvre, bouc, mouton, gazelle, cerf, chien, loup, sanglier, vache), sur le modèle des zombies
 * ({@link RenduZombies28}) :
 * <ul>
 * <li>une seule image pour les neuf espèces et leurs blessures : tous les animaux partent à la carte graphique avec le même réglage ;</li>
 * <li>les faces à dessiner sont choisies une fois, quand le corps change ou que l'animal change de distance ({@link FacesAnimaux#visibles}) :
 * à chaque image, on ne fait que poser 13 os et envoyer la liste (84 à 108 faces de près, 69 à 93 de loin) ;</li>
 * <li>de loin : image deux puis quatre fois moins fine, plus de côtes, d'oreilles, de mâchoire ni d'yeux ;</li>
 * <li>gestes : marche à quatre pattes en diagonale, tête qui suit le regard, mâchoire, queue ; patte à l'os ou partie : il boite et
 * penche ; coup : la tête plonge ; mort : il tombe sur le flanc.</li>
 * </ul>
 * {@link #poser} a son jumeau dans modules/monde/outils/zombies_28dec/apercu_animaux.py ({@code gestes}) : les deux se changent ensemble.
 */
final class RenduAnimaux extends EntityRenderer<AnimalZombie> {
    static final ResourceLocation IMAGE = new ResourceLocation(HeraliszUtils.MODID, "textures/entity/zombies_28dec/animaux.png");
    private static RenderType plein;
    /** Distances (blocs) : plus près, tout le détail ; entre les deux, image deux fois moins fine ; au-delà, quatre fois. */
    private static final float PRES = 12f, MOYEN = 26f;
    /** Au-delà (blocs), rien ne vole quand un morceau s'abîme. */
    private static final float ECLATS_LOIN = 24f;

    RenduAnimaux(EntityRendererProvider.Context ctx) {
        super(ctx);
        shadowRadius = 0.5f;
        // l'image est lue avec les ressources, jamais au premier animal croisé
        Minecraft.getInstance().getTextureManager().register(IMAGE, new SimpleTexture(IMAGE));
        plein = RenderType.entityCutoutNoCull(IMAGE);
    }

    /** Ce que le dessin garde sur chaque animal (champ {@link AnimalZombie#dessin}). */
    static final class Dessin {
        int version = -1, loin = -1, etat;
        int[] faces;
        FacesAnimaux.Faces f;
        CorpsAnimal corps;
        final boolean[] partie = new boolean[4], cassee = new boolean[4];
        /** État déjà dessiné une fois : au changement suivant, des éclats volent là où il est touché. */
        boolean vu;
    }

    @Override
    public ResourceLocation getTextureLocation(AnimalZombie z) {
        return IMAGE;
    }

    @Override
    public void render(AnimalZombie z, float lacet, float partiel, PoseStack ps, MultiBufferSource buf, int lumiere) {
        Espece espece = z.espece();
        FacesAnimaux.Faces f = FacesAnimaux.de(espece);
        if (f != null && !z.isInvisible()) {
            Dessin d = (Dessin) z.dessin;
            if (d == null) z.dessin = d = new Dessin();
            double d2 = entityRenderDispatcher.distanceToSqr(z) * RenduZombies28.zoom * RenduZombies28.zoom;
            int loin = d2 < PRES * PRES ? 0 : d2 < MOYEN * MOYEN ? 1 : 2;
            if (d.version != z.versionCorps || d.loin != loin || d.f != f) {
                if (d.vu && d.f == f && d.etat != z.etat()) eclats(z, d, z.etat(), partiel);
                changer(z, d, f, loin);
            }
            shadowRadius = d.corps.taille.width * 0.75f;
            dessiner(z, d, partiel, ps, buf, lumiere);
        }
        super.render(z, lacet, partiel, ps, buf, lumiere);          // le nom au-dessus de la tête, s'il en a un
    }

    private static void changer(AnimalZombie z, Dessin d, FacesAnimaux.Faces f, int loin) {
        int e = z.etat();
        d.f = f;
        d.corps = CorpsAnimal.de(z.espece());
        d.faces = FacesAnimaux.visibles(z.espece(), f, e, loin);
        for (int i = 0; i < 4; i++) {
            int p = MorceauxAnimal.etat(e, MorceauxAnimal.PATTE + i);
            d.partie[i] = p == MorceauxAnimal.PARTI;
            d.cassee[i] = p != MorceauxAnimal.INTACT;                  // la patte à l'os de la planche aussi : ces bêtes boitent toutes un peu
        }
        d.etat = e;
        d.version = z.versionCorps;
        d.loin = loin;
        d.vu = true;
    }

    // ------------------------------------------------------------------------------------------------ pose
    /** Tampons du fil d'affichage : rien n'est créé à chaque image. */
    private static final float[] A = new float[CorpsAnimal.OS * 6];
    private static final Matrix4f[] M = new Matrix4f[CorpsAnimal.OS], FIN = new Matrix4f[CorpsAnimal.OS];
    private static final Matrix3f[] NOR = new Matrix3f[CorpsAnimal.OS];
    private static final Matrix3f T3 = new Matrix3f();
    private static final Matrix4f L = new Matrix4f(), TMP = new Matrix4f();
    private static final Vector3f V = new Vector3f();

    static {
        for (int i = 0; i < CorpsAnimal.OS; i++) {
            M[i] = new Matrix4f();
            FIN[i] = new Matrix4f();
            NOR[i] = new Matrix3f();
        }
    }

    private static final int X = 0, Y = 1, Z = 2;
    private static final int CORPS = CorpsAnimal.CORPS * 6, COU = CorpsAnimal.COU * 6, TETE = CorpsAnimal.TETE * 6, MACHOIRE = CorpsAnimal.MACHOIRE * 6,
            QUEUE = CorpsAnimal.QUEUE * 6;
    /** Décalage vertical (unités du modèle) qui pose l'animal au sol, calculé par {@link #poser}. */
    private static float sol;

    /**
     * Pose les 13 os dans {@link #M} (repère du modèle : 16 unités par bloc, y vers le bas, sabots à 24) à partir de la pose de repos de
     * l'espèce et des gestes du moment.
     */
    private static void poser(AnimalZombie z, Dessin d, float partiel) {
        CorpsAnimal c = d.corps;
        System.arraycopy(c.pose, 0, A, 0, A.length);
        float age = z.tickCount + partiel;
        float amp = Math.min(1f, z.walkAnimation.speed(partiel));
        float phase = z.walkAnimation.position(partiel) * 0.6662f;
        float coup = z.getAttackAnim(partiel);
        boolean chasse = z.isAggressive();
        float tete = Mth.clamp(Mth.wrapDegrees(Mth.rotLerp(partiel, z.yHeadRotO, z.yHeadRot) - Mth.rotLerp(partiel, z.yBodyRotO, z.yBodyRot)), -60f, 60f) * Mth.DEG_TO_RAD;
        float regard = Mth.clamp(Mth.lerp(partiel, z.xRotO, z.getXRot()), -40f, 40f) * Mth.DEG_TO_RAD;
        float sin = Mth.sin(phase), cos = Mth.cos(phase);
        float frappe = coup > 0f ? Mth.sin(coup * Mth.PI) : 0f;
        float roulis = 0f, tangage = 0f;
        for (int i = 0; i < 4; i++) {
            float signe = i == 0 || i == 3 ? 1f : -1f;                 // les pattes vont en diagonale
            float pas = d.cassee[i] ? 0.3f : 1f;
            float cote = (i & 1) == 0 ? -1f : 1f, avant = i < 2 ? 1f : -1f;
            int h = (CorpsAnimal.HAUT_PATTE + 2 * i) * 6, b = h + 6;
            A[h + X] = A[h + X] * (1f - amp) + signe * cos * 0.7f * amp * pas;
            A[b + X] = A[b + X] * (1f - amp) + Math.max(0f, signe * sin) * 0.8f * amp * pas;
            if (d.partie[i]) A[h + X] = 0.35f * avant + signe * cos * 0.25f * amp;       // le moignon reste levé
            float w = d.partie[i] ? 0.10f : d.cassee[i] ? 0.05f : 0f;
            roulis += cote * w * (0.6f + 0.4f * amp + 0.8f * amp * Math.max(0f, -signe * cos));
            tangage += avant * w * 0.6f;
        }
        A[CORPS + Z] += roulis;
        A[CORPS + X] += tangage;
        A[CORPS + Y] += sin * 0.04f * amp;
        A[COU + X] += (chasse ? 0.18f : 0f) + Mth.sin(age * 0.05f) * 0.03f + frappe * 0.3f - tangage;
        A[COU + Y] += tete * 0.4f;
        A[TETE + X] += regard * 0.5f - (chasse ? 0.10f : 0f) - frappe * 0.15f;
        A[TETE + Y] += tete * 0.6f;
        float bouche = coup > 0f ? 0.2f + 0.45f * frappe : chasse ? 0.3f + 0.12f * Mth.sin(age * 0.35f) : 0.1f + 0.12f * Math.max(0f, Mth.sin(age * 0.07f));
        A[MACHOIRE + X] = A[MACHOIRE + X] * 0.5f + bouche;
        A[QUEUE + X] += Mth.sin(age * 0.25f) * 0.10f + 0.25f * amp;
        A[QUEUE + Z] += Mth.sin(age * 0.4f) * (chasse ? 0.2f : 0.08f);

        for (int i = 0; i < CorpsAnimal.OS; i++) {
            int o = i * 6, parent = CorpsAnimal.parent(i);
            Matrix4f m = parent < 0 ? M[i].identity() : M[i].set(M[parent]);
            m.translate(c.pivots[i * 3] + A[o + 3], c.pivots[i * 3 + 1] + A[o + 4], c.pivots[i * 3 + 2] + A[o + 5])
                    .rotateZ(A[o + 2]).rotateY(A[o + 1]).rotateX(A[o]);
        }
        // la patte la plus basse touche le sol, quelle que soit la foulée (le moignon, si elle est partie)
        float bas = -Float.MAX_VALUE;
        for (int i = 0; i < 4; i++) {
            int h = CorpsAnimal.HAUT_PATTE + 2 * i;
            bas = Math.max(bas, d.partie[i] ? M[h].transformPosition(0f, c.moignons[i], 0f, V).y : M[h + 1].transformPosition(0f, c.sabots[i], 0f, V).y);
        }
        sol = 24f - bas;
    }

    /** Place le modèle dans le monde comme le font les créatures de Minecraft, puis calcule {@link #FIN} et {@link #NOR}. */
    private static void placer(AnimalZombie z, float partiel, PoseStack ps) {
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
        for (int i = 0; i < CorpsAnimal.OS; i++) {
            FIN[i].set(base).mul(M[i]);
            NOR[i].set(nb).mul(M[i].get3x3(T3));
        }
    }

    private static void dessiner(AnimalZombie z, Dessin d, float partiel, PoseStack ps, MultiBufferSource buf, int lumiere) {
        poser(z, d, partiel);
        ps.pushPose();
        placer(z, partiel, ps);
        ps.last().normal().transform(V.set(0f, -1f, 0f));
        float hx = V.x, hy = V.y, hz = V.z;
        ps.popPose();
        VertexConsumer vc = buf.getBuffer(plein);
        int teinte = OverlayTexture.pack(OverlayTexture.u(0f), OverlayTexture.v(z.hurtTime > 0 && z.deathTime <= 0));     // éclair du coup reçu, mais jamais un cadavre rouge vif (goût du propriétaire : sang sombre)
        FacesAnimaux.Faces f = d.f;
        float[] coins = f.coins, uv = f.uv, normales = f.normales;
        int[] faces = d.faces;
        int finesse = d.loin * 4;
        for (int n = 0; n < faces.length; n++) {
            int q = faces[n], os = f.os[q], k = q * 12, u = k + finesse;
            Matrix4f m = FIN[os];
            float nx, ny, nz;
            int lum;
            if ((f.drapeaux[q] & FacesAnimaux.LUEUR) != 0) {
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
            RenduZombies28.sommet(vc, m, coins[k], coins[k + 1], coins[k + 2], 1f, u0, v0, teinte, lum, nx, ny, nz);
            RenduZombies28.sommet(vc, m, coins[k + 3], coins[k + 4], coins[k + 5], 1f, u1, v0, teinte, lum, nx, ny, nz);
            RenduZombies28.sommet(vc, m, coins[k + 6], coins[k + 7], coins[k + 8], 1f, u1, v1, teinte, lum, nx, ny, nz);
            RenduZombies28.sommet(vc, m, coins[k + 9], coins[k + 10], coins[k + 11], 1f, u0, v1, teinte, lum, nx, ny, nz);
        }
    }

    // ------------------------------------------------------------------------------------------------ blessure qui vient d'arriver
    /**
     * Le corps de cet animal vient de changer (appelé avant que le dessin n'oublie l'ancien état) : quelques éclats de chair volent du
     * morceau touché, et un son. Tout se passe chez le joueur ; les éclats sont ceux des zombies ({@link Debris} : mêmes plafonds, même
     * envoi, rien en réglage de particules minimal). Le morceau parti ne tombe pas par terre : il disparaît dans les éclats.
     */
    private static void eclats(AnimalZombie z, Dessin d, int etat, float partiel) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.isPaused() || d.loin >= 2 || mc.level == null) return;
        Vec3 cam = mc.gameRenderer.getMainCamera().getPosition();
        if (cam.distanceToSqr(z.position()) > ECLATS_LOIN * ECLATS_LOIN) return;
        boolean parti = false, pire = false;
        for (int m = 0; m < MorceauxAnimal.NOMBRE; m++) {
            int avant = MorceauxAnimal.etat(d.etat, m), apres = MorceauxAnimal.etat(etat, m);
            pire |= apres > avant;
            parti |= apres > avant && apres == MorceauxAnimal.PARTI;
        }
        if (!pire) return;
        poser(z, d, partiel);
        L.rotationY((180f - Mth.rotLerp(partiel, z.yBodyRotO, z.yBodyRot)) * Mth.DEG_TO_RAD).scale(-1f, -1f, 1f).translate(0f, -1.501f, 0f)
                .scale(0.0625f).translate(0f, sol, 0f);
        double bx = Mth.lerp(partiel, z.xo, z.getX()), by = Mth.lerp(partiel, z.yo, z.getY()), bz = Mth.lerp(partiel, z.zo, z.getZ());
        int lum = LevelRenderer.getLightColor(mc.level, BlockPos.containing(bx, by + 0.6, bz));
        ParticleStatus reglage = mc.options.particles().get();
        int nombre = reglage == ParticleStatus.MINIMAL ? 0 : (d.loin == 0 ? 6 : 3) / (reglage == ParticleStatus.DECREASED ? 2 : 1);
        CorpsAnimal c = d.corps;
        for (int m = 0; m < MorceauxAnimal.NOMBRE && nombre > 0; m++) {
            if (MorceauxAnimal.etat(etat, m) <= MorceauxAnimal.etat(d.etat, m)) continue;
            // la boîte du bout du morceau : la tête, ou le bas de la patte (la dernière de ce morceau dans le fichier)
            int boite = -1;
            for (int i = 0; i < c.boiteMorceau.length; i++) if (c.boiteMorceau[i] == m && (boite < 0 || m != MorceauxAnimal.TETE)) boite = i;
            if (boite < 0) continue;
            int k = boite * 6;
            TMP.set(L).mul(M[c.boiteOs[boite]]);
            TMP.transformPosition(V.set((c.boites[k] + c.boites[k + 3]) * 0.5f, (c.boites[k + 1] + c.boites[k + 4]) * 0.5f, (c.boites[k + 2] + c.boites[k + 5]) * 0.5f));
            for (int n = 0; n < nombre; n++) Debris.eclat(bx + V.x, by + V.y, bz + V.z, V.x, V.z, (float) by, lum);
        }
        SoundEvent son = parti ? SoundEvents.BONE_BLOCK_BREAK : SoundEvents.SLIME_BLOCK_HIT;
        mc.level.playLocalSound(bx, by + 0.6, bz, son, SoundSource.HOSTILE, parti ? 0.6f : 0.35f, 0.75f + (float) Math.random() * 0.3f, false);
    }
}
