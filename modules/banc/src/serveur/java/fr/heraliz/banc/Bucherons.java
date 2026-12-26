package fr.heraliz.banc;

import fr.heraliz.decors.bloc.Arbre;
import fr.heraliz.recolte.reseau.ReseauRecolte;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.registries.ForgeRegistries;

import javax.annotation.Nullable;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;

/**
 * Bots bûcherons (24/12, demande du propriétaire : « zéro lag ») : {@code /bots foret <nombre>} plante une forêt d'arbres modelés autour de
 * l'endroit d'où on tape la commande, puis {@code /bots bucherons attendre|couper|non} : chaque bot se place contre un arbre, une hache en
 * main, et le coupe à la cadence d'un joueur, par le même chemin que le paquet du jeu ({@link ReseauRecolte.Coup}) ; arbre tombé, il passe au
 * suivant. « attendre » : tous en place, sans frapper (mesure de départ). Ne sert qu'au banc : aucun arbre n'est planté ailleurs.
 */
final class Bucherons {
    private Bucherons() {
    }

    static final List<String> MODES = List.of("attendre", "couper", "non");
    /** Écart entre deux arbres de la forêt, place laissée libre au milieu (le joueur qui mesure), rayon où l'on coupe (blocs). */
    private static final int ECART = 7, CLAIRIERE = 5, RAYON = 45;
    /** Ticks entre deux coups d'un joueur qui garde le clic enfoncé. */
    private static final int CADENCE = 25;

    private record Plante(BlockPos pied, Arbre arbre, Direction sens) {
    }

    /** Le travail d'un bot : son arbre, le bloc de tronc qu'il frappe, ticks avant son prochain coup. */
    private static final class Travail {
        Plante arbre;
        BlockPos bloc;
        int attente;
    }

    private static final List<Plante> FORET = new ArrayList<>();
    private static final Map<UUID, Travail> TRAVAUX = new HashMap<>();
    private static final RandomSource R = RandomSource.create();
    private static Vec3 centre = Vec3.ZERO;
    private static boolean actif, couper;

    static boolean actif() {
        return actif;
    }

    static void regler(String mode) {
        actif = !mode.equals("non");
        couper = mode.equals("couper");
        if (!actif) TRAVAUX.clear();
        for (Travail t : TRAVAUX.values()) t.attente = R.nextInt(2 * CADENCE);
    }

    /** Une forêt carrée de {@code nombre} arbres au plus, toutes les formes qui se coupent, mêmes places à chaque fois ; rend le nombre planté. */
    static int planter(ServerLevel l, Vec3 ici, int nombre) {
        FORET.clear();
        TRAVAUX.clear();
        centre = ici;
        List<Arbre> formes = Arbre.tous().stream().filter(a -> a.souche() != null).toList();
        RandomSource r = RandomSource.create(24L);
        int cx = Mth.floor(ici.x), cz = Mth.floor(ici.z);
        for (int anneau = 1; anneau < 40 && FORET.size() < nombre; anneau++) {
            for (int i = -anneau; i <= anneau; i++) {
                for (int j = -anneau; j <= anneau; j++) {
                    if (Math.max(Math.abs(i), Math.abs(j)) != anneau || FORET.size() >= nombre) continue;
                    int x = cx + i * ECART + r.nextInt(3) - 1, z = cz + j * ECART + r.nextInt(3) - 1;
                    Arbre a = formes.get(r.nextInt(formes.size()));
                    Direction sens = Direction.from2DDataValue(r.nextInt(4));
                    if (Mth.square(x - cx) + Mth.square(z - cz) < CLAIRIERE * CLAIRIERE || l.getChunkSource().getChunkNow(x >> 4, z >> 4) == null) continue;
                    BlockPos p = new BlockPos(x, l.getHeight(Heightmap.Types.MOTION_BLOCKING, x, z), z);
                    if (a.poser(l, p, sens, 2 | 16)) FORET.add(new Plante(p, a, sens));
                }
            }
        }
        return FORET.size();
    }

    static void tick(ServerPlayer bot) {
        ServerLevel l = bot.serverLevel();
        Travail t = TRAVAUX.computeIfAbsent(bot.getUUID(), u -> new Travail());
        if (t.arbre == null || !debout(l, t.arbre)) {
            t.arbre = choisir(l);
            if (t.arbre == null) return;
            installer(bot, l, t);
        }
        if (bot.getHealth() < bot.getMaxHealth()) bot.setHealth(bot.getMaxHealth());   // seulement s'il en faut : chaque appel envoie un paquet
        if (bot.getFoodData().getFoodLevel() < 20) bot.getFoodData().setFoodLevel(20);
        if (!couper || --t.attente > 0) return;
        t.attente = CADENCE;
        bot.getMainHandItem().setDamageValue(0);   // un essai ne s'arrête pas faute de hache
        bot.swing(InteractionHand.MAIN_HAND, true);
        ReseauRecolte.COUP_SERVEUR.accept(new ReseauRecolte.Recu(bot, t.bloc));
    }

    private static boolean debout(ServerLevel l, Plante p) {
        return l.getBlockState(p.pied()) == p.arbre().etat(p.sens(), 0);
    }

    /** Un arbre debout que personne ne coupe, au hasard autour du milieu de la forêt. */
    @Nullable
    private static Plante choisir(ServerLevel l) {
        List<Plante> libres = new ArrayList<>();
        for (Plante p : FORET) {
            if (centre.distanceToSqr(p.pied().getX(), centre.y, p.pied().getZ()) < RAYON * RAYON && debout(l, p)
                    && TRAVAUX.values().stream().noneMatch(t -> t.arbre == p)) libres.add(p);
        }
        return libres.isEmpty() ? null : libres.get(R.nextInt(libres.size()));
    }

    /** Contre son arbre, tourné vers lui, une hache en main. */
    private static void installer(ServerPlayer bot, ServerLevel l, Travail t) {
        Plante p = t.arbre;
        t.bloc = p.pied();
        for (int k = 0; k < p.arbre().forme().troncs(); k++) {
            BlockPos q = p.arbre().place(p.pied(), p.sens(), k);
            BlockState s = p.arbre().etat(p.sens(), k);
            if (q.getY() == p.pied().getY() + 1 && !s.getCollisionShape(l, q).isEmpty()) {
                t.bloc = q;
                break;
            }
        }
        t.attente = 10 + R.nextInt(CADENCE);
        float angle = R.nextFloat() * Mth.TWO_PI;
        double x = t.bloc.getX() + 0.5 + Mth.cos(angle) * 1.7, z = t.bloc.getZ() + 0.5 + Mth.sin(angle) * 1.7;
        double y = l.getHeight(Heightmap.Types.MOTION_BLOCKING, Mth.floor(x), Mth.floor(z));
        if (Math.abs(y - p.pied().getY()) > 1.5) y = p.pied().getY();   // au pied d'un autre tronc
        float lacet = (float) (Mth.atan2(t.bloc.getZ() + 0.5 - z, t.bloc.getX() + 0.5 - x) * Mth.RAD_TO_DEG) - 90.0F;
        bot.teleportTo(l, x, y, z, lacet, 10.0F);
        bot.setYHeadRot(lacet);
        bot.setDeltaMovement(Vec3.ZERO);
        Inventory inv = bot.getInventory();
        if (!inv.getItem(0).is(hache().getItem())) inv.setItem(0, hache());
        inv.selected = 0;
    }

    private static ItemStack hache() {
        return new ItemStack(ForgeRegistries.ITEMS.getValue(new ResourceLocation("heraliz_recolte", "hache")));
    }
}
