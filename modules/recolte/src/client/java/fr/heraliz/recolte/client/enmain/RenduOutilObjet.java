package fr.heraliz.recolte.client.enmain;

import com.mojang.blaze3d.vertex.PoseStack;
import fr.heraliz.recolte.client.modeles.Maillage;
import fr.heraliz.recolte.client.modeles.ModeleCuit;
import fr.heraliz.recolte.client.modeles.ModelesRecolte;
import fr.heraliz.recolte.objets.OutilRecolte;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.BlockEntityWithoutLevelRenderer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.world.item.ItemDisplayContext;
import net.minecraft.world.item.ItemStack;
import org.joml.Matrix3f;
import org.joml.Matrix4f;

/**
 * Le modèle de l'outil ({@code modeles/hache.json}, {@code pioche.json}, {@code hache_pioche.json} : groupes {@code manche} et
 * {@code tete}) dessiné en un envoi là où Minecraft dessine l'objet tenu : modèle d'objet {@code forge:separate_transforms} dont
 * la base est {@code builtin/entity} (l'inventaire, le sol et les cadres gardent l'icône {@code textures/item/<id>.png}). À la
 * première personne avec l'outil en main principale, c'est {@link PremierePersonne} qui dessine.
 * <p>Vu des autres : l'outil est fixé dans la main (elle glisse le long du manche, {@link VueDesAutres#prise}), tourné comme le veut le
 * geste ({@link VueDesAutres#tenue}) ; ce que Minecraft pose entre la main et l'objet (ItemInHandLayer) est d'abord défait, comme
 * pour les jumelles d'Airstrike ({@code DesignatorHold}). Main gauche : en miroir. Rien n'est alloué par image.</p>
 */
final class RenduOutilObjet extends BlockEntityWithoutLevelRenderer {
    /** Repère de l'objet vers celui du modèle de l'outil (mètres), et sa rotation seule (normales). */
    private record Attache(Matrix4f m, Matrix3f n) {
        static Attache de(Matrix4f m) {
            return new Attache(m, new Matrix3f().set(m));
        }
    }

    private static final float K = TenueOutil.PX / 16.0F;
    /** ItemInHandLayer.renderArmWithItem et le -0,5 d'ItemRenderer défaits : retour au repère de la main (px du modèle / 16). */
    private static final Matrix4f MAIN_DROITE = main(false), MAIN_GAUCHE = main(true);
    /** Outil tenu par quelqu'un d'autre qu'un joueur (aucune pose de corps) : dans le prolongement du poing. */
    private static final Matrix3f FIXE = fixe(1.0F), FIXE_PIC = fixe(-1.0F);
    /** Outil seul dans la main gauche à la première personne (rare) : debout, le milieu du manche dans la main. */
    private static final Attache PREMIERE_DROITE = premiere(false), PREMIERE_GAUCHE = premiere(true);
    /** Ailleurs (sur la tête, présentoirs d'autres mods) : debout, centré. */
    private static final Attache AUTRE = Attache.de(new Matrix4f().translation(0.5F, 0.14F, 0.5F));

    private final Matrix4f m = new Matrix4f(), a4 = new Matrix4f();
    private final Matrix3f n = new Matrix3f(), a3 = new Matrix3f();

    RenduOutilObjet() {
        super(Minecraft.getInstance().getBlockEntityRenderDispatcher(), Minecraft.getInstance().getEntityModels());
    }

    @Override
    public void renderByItem(ItemStack pile, ItemDisplayContext contexte, PoseStack pose, MultiBufferSource tampons, int lumiere,
                             int voile) {
        if (!(pile.getItem() instanceof OutilRecolte outil)) {
            return;
        }
        ModeleCuit modele = ModelesRecolte.outil(outil.id());
        if (modele == null || !modele.prete()) {
            return;
        }
        m.set(pose.last().pose());
        n.set(pose.last().normal());
        switch (contexte) {
            case THIRD_PERSON_RIGHT_HAND -> main(outil, false);
            case THIRD_PERSON_LEFT_HAND -> main(outil, true);
            case FIRST_PERSON_RIGHT_HAND -> poser(PREMIERE_DROITE);
            case FIRST_PERSON_LEFT_HAND -> poser(PREMIERE_GAUCHE);
            default -> poser(AUTRE);
        }
        Maillage.dessiner(modele.tout, m, n, tampons.getBuffer(modele.decoupe()), 1.0F, lumiere, voile);
    }

    private void poser(Attache a) {
        m.mul(a.m());
        n.mul(a.n());
    }

    /** L'outil dans la main d'un corps : prise au milieu du poing, orientation du geste ; main gauche en miroir. */
    private void main(OutilRecolte outil, boolean gauche) {
        Matrix3f r = VueDesAutres.tenue();
        float prise = VueDesAutres.prise();
        if (r == null) {
            prise = TenueOutil.PRISE_FIXE;
            r = outil.casseLesGisements() && !outil.legendaire() ? FIXE_PIC : FIXE;
        }
        a3.set(r);
        float[] p = TenueOutil.PRISE_MAIN;
        float px = p[0];
        if (gauche) {
            // miroir (x opposé), l'outil retourné sur son épaisseur pour rester un vrai outil : R' = Sx · R · Sz
            px = -px;
            a3.m00 = -a3.m00;
            a3.m10 = -a3.m10;
            a3.m21 = -a3.m21;
            a3.m22 = -a3.m22;
        }
        Matrix4f avant = gauche ? MAIN_GAUCHE : MAIN_DROITE;
        m.mul(avant).translate(px / 16.0F, p[1] / 16.0F, p[2] / 16.0F).mul(a4.identity().set3x3(a3)).scale(K).translate(0.0F, -prise, 0.0F);
        n.mul(gauche ? N_GAUCHE : N_DROITE).mul(a3);
    }

    private static final Matrix3f N_DROITE = new Matrix3f().set(MAIN_DROITE), N_GAUCHE = new Matrix3f().set(MAIN_GAUCHE);

    private static Matrix4f main(boolean gauche) {
        return new Matrix4f().translation(0.5F, 0.5F, 0.5F)
                .translate((gauche ? 1.0F : -1.0F) / 16.0F, -0.125F, 0.625F)
                .rotateY((float) -Math.PI)
                .rotateX((float) (Math.PI / 2.0));
    }

    private static Matrix3f fixe(float s) {
        float[] u = TenueOutil.MANCHE, f = TenueOutil.TRANCHANT;
        return Repere.outil(u[0], u[1], u[2], f[0] * s, f[1] * s, f[2] * s);
    }

    private static Attache premiere(boolean gauche) {
        Matrix4f outil = new Matrix4f().rotateX((float) Math.toRadians(-20.0)).translate(0.0F, -0.30F, 0.0F);
        if (gauche) {
            outil = new Matrix4f().scaling(-1.0F, 1.0F, 1.0F).mul(outil).scale(1.0F, 1.0F, -1.0F);
        }
        return Attache.de(new Matrix4f().translation(0.5F, 0.5F, 0.5F).mul(outil));
    }
}
