package fr.heraliz.quetes.client;

import com.mojang.blaze3d.vertex.PoseStack;
import fr.heraliz.quetes.HeralizQuetes;
import fr.heraliz.quetes.entite.Pnj;
import net.minecraft.client.Minecraft;
import net.minecraft.client.model.PlayerModel;
import net.minecraft.client.model.geom.ModelLayers;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.HumanoidMobRenderer;
import net.minecraft.client.renderer.entity.LivingEntityRenderer;
import net.minecraft.client.renderer.entity.RenderLayerParent;
import net.minecraft.client.renderer.entity.layers.RenderLayer;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.resources.ResourceLocation;
import net.minecraftforge.fml.ModList;

import java.util.HashMap;
import java.util.Map;

/**
 * Rendu d'un PNJ : un corps de joueur (bras larges ou fins), son apparence CaraCrea (skin peint par le créateur de
 * personnage du serveur, bras larges comme les joueurs) sinon son skin ({@code textures/pnj/<skin>.png} de ce jar, sinon
 * Steve / Alex), et son nom au-dessus de la tête quand on est près (plus aucune phrase au-dessus
 * de la tête depuis la 1.6.8 : elle cachait le repère du PNJ).
 * <p>28/12 : avec le nouveau personnage de CaraCrea, le corps est dessiné en volumes par {@link CaraCreaPnj#dessiner} (Varga, Mila et
 * le Guide ont le leur, avec leur tenue et leurs objets ; les autres PNJ celui de leur apparence) et le modèle de Minecraft n'est
 * plus montré : il ne sert plus que d'os. Les gestes viennent de {@link Gestes}.
 */
public final class PnjRendu extends HumanoidMobRenderer<Pnj, PlayerModel<Pnj>> {
    private static final ResourceLocation STEVE = new ResourceLocation("textures/entity/player/wide/steve.png");
    private static final ResourceLocation ALEX = new ResourceLocation("textures/entity/player/slim/alex.png");
    private static final Map<String, ResourceLocation> SKINS = new HashMap<>();
    private static Boolean caraCrea;

    private final PlayerModel<Pnj> large, fin;

    /** Le modèle de joueur, avec les gestes du PNJ posés après l'animation de Minecraft. */
    private static final class Modele extends PlayerModel<Pnj> {
        Modele(ModelPart racine, boolean fin) {
            super(racine, fin);
        }

        @Override
        public void setupAnim(Pnj e, float pas, float amplitude, float age, float lacetTete, float tangage) {
            super.setupAnim(e, pas, amplitude, age, lacetTete, tangage);
            Gestes.poser(this, e, age);
        }
    }

    /** Le corps en volumes du nouveau personnage, sur les os du modèle. */
    private static final class Corps extends RenderLayer<Pnj, PlayerModel<Pnj>> {
        Corps(RenderLayerParent<Pnj, PlayerModel<Pnj>> parent) {
            super(parent);
        }

        @Override
        public void render(PoseStack ps, MultiBufferSource buf, int lumiere, Pnj e, float pas, float amplitude, float pt, float age, float lacetTete, float tangage) {
            if (!caraCreaLa() || e.isInvisible()) return;
            Gestes.Etat etat = Gestes.etat(e, age);
            CaraCreaPnj.dessiner(e.pnjId(), e.apparence(), ps, buf, getParentModel(), lumiere, LivingEntityRenderer.getOverlayCoords(e, 0),
                    etat == null ? 0 : etat.objets, etat == null ? 0 : etat.mains);
        }
    }

    public PnjRendu(EntityRendererProvider.Context ctx) {
        super(ctx, new Modele(ctx.bakeLayer(ModelLayers.PLAYER), false), 0.5F);
        large = getModel();
        fin = new Modele(ctx.bakeLayer(ModelLayers.PLAYER_SLIM), true);
        addLayer(new Corps(this));
    }

    @Override
    public void render(Pnj e, float lacet, float pt, PoseStack ps, MultiBufferSource buf, int lumiere) {
        model = e.brasFins() && !caraCrea(e) ? fin : large;
        // le corps en volumes est prêt : le modèle de Minecraft ne garde que ses os (la couche Corps les lit)
        model.setAllVisible(!(caraCreaLa() && CaraCreaPnj.pret(e.pnjId(), e.apparence())));
        super.render(e, lacet, pt, ps, buf, lumiere);
    }

    @Override
    public ResourceLocation getTextureLocation(Pnj e) {
        if (caraCrea(e)) {
            ResourceLocation peinte = CaraCreaPnj.texture(e.apparence());
            if (peinte != null) return peinte;
        }
        String s = e.skin();
        if (s == null || s.isEmpty()) return e.brasFins() ? ALEX : STEVE;
        return SKINS.computeIfAbsent(s + (e.brasFins() ? "|f" : "|l"), k -> {
            ResourceLocation rl = ResourceLocation.tryParse(HeralizQuetes.MODID + ":textures/pnj/" + s + ".png");
            if (rl == null || Minecraft.getInstance().getResourceManager().getResource(rl).isEmpty()) return e.brasFins() ? ALEX : STEVE;
            return rl;
        });
    }

    /** Le PNJ porte une apparence CaraCrea et le mod est là. */
    private static boolean caraCrea(Pnj e) {
        return !e.apparence().isEmpty() && caraCreaLa();
    }

    private static boolean caraCreaLa() {
        if (caraCrea == null) caraCrea = ModList.get().isLoaded("caracrea");
        return caraCrea;
    }

    static void vider() {
        if (Boolean.TRUE.equals(caraCrea)) CaraCreaPnj.toutLiberer();
        Gestes.vider();
    }

    @Override
    protected boolean shouldShowName(Pnj e) {
        return false;   // 20/10 : plus de nom de Minecraft au-dessus ; seul le repère (client/Reperes) et son nom
    }
}
