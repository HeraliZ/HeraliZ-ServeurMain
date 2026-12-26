package fr.heraliz.capture.client;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.mojang.brigadier.StringReader;
import com.mojang.brigadier.exceptions.CommandSyntaxException;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.commands.arguments.item.ItemInput;
import net.minecraft.commands.arguments.item.ItemParser;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Pose;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.phys.shapes.VoxelShape;
import net.minecraftforge.common.util.LazyOptional;
import net.minecraftforge.items.IItemHandlerModifiable;
import net.minecraftforge.registries.ForgeRegistries;

import java.lang.reflect.Method;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;

/**
 * Personnages choisis pour les photos (CaraCrea, trouvé par réflexion), chez le client seulement : le serveur n'en sait rien.
 * <ul>
 *     <li>{@code {"perso": "hair_style=crew hair_color=black shirt_style=hoodie"}} : l'apparence du joueur (les traits non
 *     écrits gardent ceux d'un personnage fixe) ;</li>
 *     <li>{@code {"persos": ["hair_style=crew ...", "..."], "distance": 5, "ecart": 1.3, "lacet": 0, "objets": {"mainhand":
 *     "minecraft:iron_axe", "head": "heraliz_armory:rempart_head"}, "curios": {"belt": "heraliz_armory:rempart_vest"}}} : une
 *     rangée de personnages immobiles devant le joueur
 *     ({@code lacet} 0 : de face, 180 : de dos) ; remplace la rangée d'avant ; liste vide : plus personne ;
 *     {@code "tenues": ["citadin", "ranger"]} : une tenue de l'Armurerie par personnage, toutes les pièces qu'elle a ;
 *     {@code "chacun": [{"tenue": "ours", "objets": {...}, "curios": {...}}]} : ce que chacun porte en plus, à tour de rôle ;
 *     {@code "au_sol": true} : chacun posé sur le sol qu'il a sous les pieds, et non à la hauteur du joueur ;
 *     {@code "pose": "crouching"} accroupis, {@code "swimming"} couchés (laisser une seconde avant la photo).</li>
 * </ul>
 * Traits et valeurs : ceux de {@code Trait} et {@code Catalog} (noms en anglais, ou numéro). Cases d'objets : {@code mainhand},
 * {@code offhand}, {@code head}, {@code chest}, {@code legs}, {@code feet} ; cases de Curios : {@code mask} (visage),
 * {@code belt} (gilet), {@code hands} (gants), {@code knees} (genouillères), {@code body} (combinaison), {@code bracelet},
 * {@code back} (sac).
 */
final class Persos {
    private static final List<Entity> RANGEE = new ArrayList<>();

    private Persos() {
    }

    static void joueur(Minecraft mc, String choix) throws ReflectiveOperationException {
        Object a = apparence(choix);
        Class.forName("com.caracrea.client.ClientAppearances").getMethod("put", UUID.class, a.getClass()).invoke(null, mc.player.getUUID(), a);
    }

    static void rangee(Minecraft mc, JsonObject o) throws ReflectiveOperationException {
        for (Entity e : RANGEE) {
            mc.level.removeEntity(e.getId(), Entity.RemovalReason.DISCARDED);
            e.getClass().getMethod("dispose").invoke(e);
        }
        RANGEE.clear();
        int n = o.getAsJsonArray("persos").size();
        float distance = o.has("distance") ? o.get("distance").getAsFloat() : 5, ecart = o.has("ecart") ? o.get("ecart").getAsFloat() : 1.3f;
        float lacet = o.has("lacet") ? o.get("lacet").getAsFloat() : 0;
        float vue = mc.player.getYRot() * Mth.DEG_TO_RAD;
        Vec3 devant = new Vec3(-Mth.sin(vue), 0, Mth.cos(vue)), droite = new Vec3(-Mth.cos(vue), 0, -Mth.sin(vue));
        int i = 0;
        for (JsonElement el : o.getAsJsonArray("persos")) {
            Object a = apparence(el.getAsString());
            AbstractClientPlayer p = (AbstractClientPlayer) Class.forName("com.caracrea.client.gui.PreviewPlayer").getConstructor(ClientLevel.class, a.getClass())
                    .newInstance(mc.level, a);
            Vec3 ou = mc.player.position().add(devant.scale(distance)).add(droite.scale((i - (n - 1) / 2f) * ecart));
            float cap = mc.player.getYRot() + 180 + lacet;
            p.moveTo(ou.x, o.has("au_sol") && o.get("au_sol").getAsBoolean() ? sol(mc, ou) : ou.y, ou.z, cap, 0);
            if (o.has("pose")) p.setForcedPose(Pose.valueOf(o.get("pose").getAsString().toUpperCase(java.util.Locale.ROOT)));
            p.yBodyRot = p.yBodyRotO = p.yHeadRot = p.yHeadRotO = p.yRotO = cap;
            if (o.has("objets")) {
                for (var piece : o.getAsJsonObject("objets").entrySet()) {
                    p.setItemSlot(EquipmentSlot.byName(piece.getKey()), objet(mc, piece.getValue().getAsString()));
                }
            }
            // une seule pose des cases de Curios : tenue, puis ce qui est propre à chacun, puis ce qui est commun à tous
            JsonObject cases = o.has("tenues") ? tenue(mc, p, o.getAsJsonArray("tenues").get(i % o.getAsJsonArray("tenues").size()).getAsString()) : new JsonObject();
            if (o.has("chacun")) {
                JsonObject c = o.getAsJsonArray("chacun").get(i % o.getAsJsonArray("chacun").size()).getAsJsonObject();
                if (c.has("tenue")) tenue(mc, p, c.get("tenue").getAsString()).entrySet().forEach(e -> cases.add(e.getKey(), e.getValue()));
                if (c.has("objets")) {
                    for (var piece : c.getAsJsonObject("objets").entrySet()) {
                        p.setItemSlot(EquipmentSlot.byName(piece.getKey()), objet(mc, piece.getValue().getAsString()));
                    }
                }
                if (c.has("curios")) c.getAsJsonObject("curios").entrySet().forEach(e -> cases.add(e.getKey(), e.getValue()));
            }
            if (o.has("curios")) o.getAsJsonObject("curios").entrySet().forEach(e -> cases.add(e.getKey(), e.getValue()));
            if (cases.size() > 0) curios(mc, p, cases);
            p.setId(-7000 - i++);
            mc.level.addPlayer(p.getId(), p);
            RANGEE.add(p);
        }
    }

    /** Dessus du premier bloc plein sous (ou juste au-dessus de) cette place : l'herbe et les feuilles qu'on traverse ne comptent pas. */
    private static double sol(Minecraft mc, Vec3 ou) {
        BlockPos.MutableBlockPos b = BlockPos.containing(ou.x, ou.y + 3, ou.z).mutable();
        for (int k = 0; k < 40; k++, b.move(0, -1, 0)) {
            VoxelShape forme = mc.level.getBlockState(b).getCollisionShape(mc.level, b);
            if (!forme.isEmpty() && mc.level.getBlockState(b.above()).getCollisionShape(mc.level, b.above()).isEmpty()) return b.getY() + forme.max(Direction.Axis.Y);
        }
        return ou.y;
    }

    /** Armure d'une tenue complète de l'Armurerie ({@code heraliz_armory:<nom>_<pièce>}) mise ; rend ses pièces de Curios. Ce qui n'existe pas est laissé. */
    private static JsonObject tenue(Minecraft mc, AbstractClientPlayer p, String nom) throws ReflectiveOperationException {
        for (String piece : new String[]{"head", "chest", "legs", "feet"}) {
            ResourceLocation id = new ResourceLocation("heraliz_armory", nom + "_" + piece);
            if (ForgeRegistries.ITEMS.containsKey(id)) p.setItemSlot(EquipmentSlot.byName(piece), objet(mc, id.toString()));
        }
        JsonObject cases = new JsonObject();
        for (String[] c : new String[][]{{"face", "mask"}, {"vest", "belt"}, {"hands", "hands"}, {"knees", "knees"}}) {
            ResourceLocation id = new ResourceLocation("heraliz_armory", nom + "_" + c[0]);
            if (ForgeRegistries.ITEMS.containsKey(id)) cases.addProperty(c[1], id.toString());
        }
        return cases;
    }

    /** Pièces des cases de Curios (gilet, gants, masque…) : le serveur ne les envoie pas pour ces personnages, on les pose ici. */
    private static void curios(Minecraft mc, AbstractClientPlayer p, JsonObject pieces) throws ReflectiveOperationException {
        Object acces = Class.forName("top.theillusivec4.curios.api.CuriosApi").getMethod("getCuriosInventory", LivingEntity.class).invoke(null, p);
        Object inventaire = ((LazyOptional<?>) acces).resolve().orElseThrow(() -> new IllegalStateException("pas d'inventaire Curios"));
        Class<?> api = Class.forName("top.theillusivec4.curios.api.type.capability.ICuriosItemHandler");
        var creer = Class.forName("top.theillusivec4.curios.common.inventory.CurioStacksHandler").getConstructor(api, String.class);
        Map<String, Object> cases = new LinkedHashMap<>();
        for (var piece : pieces.entrySet()) {
            Object c = creer.newInstance(inventaire, piece.getKey());
            Object piles = Class.forName("top.theillusivec4.curios.api.type.inventory.ICurioStacksHandler").getMethod("getStacks").invoke(c);
            ((IItemHandlerModifiable) piles).setStackInSlot(0, objet(mc, piece.getValue().getAsString()));
            cases.put(piece.getKey(), c);
        }
        api.getMethod("setCurios", Map.class).invoke(inventaire, cases);
    }

    private static net.minecraft.world.item.ItemStack objet(Minecraft mc, String texte) {
        try {
            var r = ItemParser.parseForItem(mc.level.registryAccess().lookupOrThrow(Registries.ITEM), new StringReader(texte));
            return new ItemInput(r.item(), r.nbt()).createItemStack(1, false);
        } catch (CommandSyntaxException e) {
            throw new IllegalArgumentException(texte + " : " + e.getMessage());
        }
    }

    /** « trait=valeur trait=valeur » : valeur par son nom du catalogue, ou par son numéro. */
    private static Object apparence(String choix) throws ReflectiveOperationException {
        Class<?> trait = Class.forName("com.caracrea.character.Trait"), catalogue = Class.forName("com.caracrea.character.Catalog");
        Object a = Class.forName("com.caracrea.character.AppearanceRandomizer").getMethod("forSeed", long.class).invoke(null, 1L);
        Method avec = a.getClass().getMethod("with", trait, int.class), count = catalogue.getMethod("count", trait), id = catalogue.getMethod("id", trait, int.class);
        for (String c : ("marks=0 wear=clean " + choix).trim().split("\\s+")) {
            String[] cv = c.split("=");
            Object t = trait.getMethod("valueOf", String.class).invoke(null, cv[0].toUpperCase(java.util.Locale.ROOT));
            int v = -1;
            if (cv[1].matches("\\d+")) v = Integer.parseInt(cv[1]);
            else for (int i = 0; i < (int) count.invoke(null, t); i++) if (id.invoke(null, t, i).equals(cv[1])) v = i;
            if (v < 0) throw new IllegalArgumentException("choix inconnu : " + c);
            a = avec.invoke(a, t, v);
        }
        return a;
    }
}
