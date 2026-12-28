package fr.heraliz.loot;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.function.BiConsumer;
import java.util.function.Supplier;
import javax.annotation.Nullable;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.pathfinder.PathComputationType;

/**
 * Meuble de la nouvelle île que l'on peut fouiller (24/12) : un conteneur comme les autres (même ouverture, même rotation, mêmes tables par niveau,
 * niveau dans le nom), au modèle du meuble de décor {@code heraliz_decors:<meuble>}, sans rien recopier ({@code client/ModelesMeubles}). Liste, cases,
 * collisions, matière : {@code assets/heraliz_loot/meubles_fouillables.json}, écrit par {@code modules/loot/outils/meubles_fouillables.py}.
 */
public final class MeubleFouillable extends ConteneurBlock {
    static final String CLE = "block." + HeralizLoot.MODID + ".meuble.";

    /** Meuble de décor dont il a le modèle, et niveau de son butin (« t3 », « soins2 »…). */
    public final String meuble, niveau;
    /** Papiers, dossiers, boîtes en carton : bruit de papier en l'ouvrant. */
    public final boolean carton;

    private MeubleFouillable(Properties p, Encombrement e, String nom, String meuble, String niveau, boolean carton) {
        super(p, e, nom);
        this.meuble = meuble;
        this.niveau = niveau;
        this.carton = carton;
    }

    /** Meubles qui existent aussi ouverts dans les décors : une fois fouillés, ils en prennent le modèle ({@code client/ModelesMeubles}). */
    private static final Map<String, String> OUVERTS = Map.of("casier_militaire", "casier_militaire_ouvert", "casiers_ecole", "casiers_ecole_ouverts",
            "refrigerateur", "refrigerateur_ouvert", "classeur_metal", "classeur_ouvert");

    /** Meuble de décor dont il a le modèle une fois fouillé, ou null. */
    @Nullable
    public String ouvert() {
        return OUVERTS.get(meuble);
    }

    @Override
    public boolean ouvrable() {
        return OUVERTS.containsKey(meuble);
    }

    /** Un meuble du fichier : ses propriétés et son encombrement, partagés par tous ses niveaux. */
    private record Fiche(String matiere, int lumiere, Encombrement encombrement) {
    }

    /** Tous les conteneurs du fichier, dans l'ordre des niveaux : nom, puis fabrique du bloc. Un meuble illisible est sauté, jamais le reste. */
    static int lire(JsonObject o, BiConsumer<String, Supplier<MeubleFouillable>> enregistrer) {
        Map<String, Fiche> fiches = new HashMap<>();
        int n = 0;
        if (!o.has("meubles") || !o.has("conteneurs")) return 0;
        for (Map.Entry<String, JsonElement> e : o.getAsJsonObject("meubles").entrySet()) {
            try {
                JsonObject m = e.getValue().getAsJsonObject();
                List<float[]> boites = new ArrayList<>();
                for (JsonElement b : m.getAsJsonArray("boites")) boites.add(nombres(b.getAsJsonArray(), 1));
                // toutes les cases du meuble sont prises, même celles où rien ne gêne (dessus d'une étagère penchée)
                fiches.put(e.getKey(), new Fiche(m.get("matiere").getAsString(), m.has("lumiere") ? m.get("lumiere").getAsInt() : 0,
                        Encombrement.withSpots(new float[][]{nombres(m.getAsJsonArray("place"), 16)}, boites.toArray(new float[0][]))));
            } catch (RuntimeException ex) {
                HeralizLoot.LOG.error("Meuble à fouiller {} illisible", e.getKey(), ex);
            }
        }
        for (Map.Entry<String, JsonElement> e : o.getAsJsonObject("conteneurs").entrySet()) {
            JsonArray a = e.getValue().getAsJsonArray();
            String nom = e.getKey(), meuble = a.get(0).getAsString(), niveau = a.get(1).getAsString();
            Fiche f = fiches.get(meuble);
            if (f == null) continue;
            enregistrer.accept(nom, () -> {
                Properties p = HeralizLoot.proprietes(f.matiere());
                if (f.lumiere() > 0) p.lightLevel(s -> f.lumiere());
                return new MeubleFouillable(p, f.encombrement(), nom, meuble, niveau, f.matiere().equals("carton"));
            });
            n++;
        }
        return n;
    }

    private static float[] nombres(JsonArray a, float k) {
        float[] v = new float[a.size()];
        for (int i = 0; i < v.length; i++) v[i] = a.get(i).getAsFloat() * k;
        return v;
    }

    /** Nom du meuble, le même à tous les niveaux. */
    @Override
    public String getDescriptionId() {
        return CLE + meuble;
    }

    /** Niveau du butin, sous le nom (onglet créatif). */
    @Override
    public void appendHoverText(ItemStack s, @Nullable BlockGetter l, List<Component> texte, TooltipFlag f) {
        int n = palier(nom);
        String famille = niveau.substring(0, niveau.length() - 1);
        texte.add((famille.equals("t") ? Component.literal("T" + n) : Component.translatable("heraliz_loot.meuble." + famille, n)).withStyle(ChatFormatting.GRAY));
    }

    /** Les zombies en font le tour, comme du meuble de décor. */
    @Override
    @SuppressWarnings("deprecation")
    public boolean isPathfindable(BlockState s, BlockGetter l, BlockPos pos, PathComputationType t) {
        return false;
    }
}
