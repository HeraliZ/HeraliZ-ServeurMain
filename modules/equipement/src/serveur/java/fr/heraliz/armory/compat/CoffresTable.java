package fr.heraliz.armory.compat;

import com.mojang.logging.LogUtils;
import java.lang.reflect.Method;
import java.util.ArrayList;
import java.util.List;
import java.util.UUID;
import javax.annotation.Nullable;
import net.minecraft.core.BlockPos;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import org.slf4j.Logger;

/**
 * Table d'armurier de TaCZ et coffres proches (audit du 23/12) : TaCZ Addon ({@code enableContainerReader}, rayon 3) montre
 * et consomme les composants de tous les coffres à 3 blocs de la table, sans regarder à qui ils sont. Dans une base, une
 * recrue sans le droit de clan « Ouvrir les coffres » (elle ne l'a pas par défaut) fabriquait donc avec les coffres que CRac
 * lui refuse ({@code ClaimProtectionHandler.onOpenContainer}), et un pillard avec ceux qui sont derrière un mur.
 * <p>Ici, la table ne se sert plus que des coffres que le joueur a le droit d'ouvrir : hors d'une base, tous, comme avant ;
 * dans une base, seulement avec {@code ClanAccess.allows(..., CHESTS)}. Les autres fabriquent avec leur inventaire (un
 * pillard prend d'abord les composants dans le coffre). Libres, comme pour l'ouverture d'un coffre : créatif, tutoriel.</p>
 * <p>CRac et TaCZ Addon lus par réflexion, cherchés une seule fois ; absents ou changés : la table marche comme avant, avec
 * un avertissement dans le journal. Fil du serveur (paquets de TaCZ Addon), quelques coffres par appel. Appelé par
 * {@code fr.heraliz.armory.serveur.mixin.TaczAddonTableMixin}.</p>
 */
public final class CoffresTable {
    private static final Logger LOG = LogUtils.getLogger();
    private static final ResourceLocation TUTORIEL = new ResourceLocation("crac", "tuto");
    private static boolean cherche;
    private static boolean pret;
    // TaCZ Addon : coffre -> sa clé -> sa place
    @Nullable
    private static Class<?> cleBloc;
    private static Method cleDuCoffre;
    private static Method placeDeLaCle;
    // CRac : base à cette place -> son groupe -> droit du joueur
    private static Method baseA;
    private static Method groupeDeLaBase;
    private static Method groupes;
    private static Method groupeParId;
    private static Method autorise;
    private static Object ouvrirCoffres;

    private CoffresTable() {
    }

    /** Les coffres trouvés autour de la table dont ce joueur peut se servir (la même liste si aucun n'est refusé). */
    public static List<?> permis(ServerPlayer joueur, List<?> coffres) {
        if (coffres == null || coffres.isEmpty() || joueur.getAbilities().instabuild
                || TUTORIEL.equals(joueur.level().dimension().location()) || !pret()) {
            return coffres;
        }
        try {
            List<Object> gardes = new ArrayList<>(coffres.size());
            for (Object coffre : coffres) {
                if (ouvrable(joueur, coffre)) gardes.add(coffre);
            }
            return gardes.size() == coffres.size() ? coffres : gardes;
        } catch (ReflectiveOperationException | RuntimeException | LinkageError ex) {
            pret = false;   // une seule fois dans le journal, puis comme avant
            LOG.warn("[armurerie] droits des coffres illisibles : la Table d'armurier se sert de tous les coffres proches", ex);
            return coffres;
        }
    }

    private static boolean ouvrable(ServerPlayer joueur, Object coffre) throws ReflectiveOperationException {
        Object cle = cleDuCoffre.invoke(coffre);
        if (cleBloc == null || !cleBloc.isInstance(cle)) return true;   // pas un bloc posé
        Object base = baseA.invoke(null, joueur.serverLevel(), placeDeLaCle.invoke(cle));
        if (base == null) return true;   // hors d'une base
        Object groupe = groupeParId.invoke(groupes.invoke(null, joueur.server), groupeDeLaBase.invoke(base));
        return groupe == null || Boolean.TRUE.equals(autorise.invoke(null, groupe, joueur.getUUID(), ouvrirCoffres));
    }

    private static boolean pret() {
        if (!cherche) {
            cherche = true;
            try {
                cleBloc = Class.forName("com.mafuyu404.taczaddon.init.crafting.CraftingSourceKey$BlockEntity");
                placeDeLaCle = cleBloc.getMethod("pos");
                cleDuCoffre = Class.forName("com.mafuyu404.taczaddon.init.crafting.CraftingItemSource").getMethod("key");
                baseA = Class.forName("fr.heraliz.crac.claim.ClaimManager").getMethod("getAt", ServerLevel.class, BlockPos.class);
                groupeDeLaBase = Class.forName("fr.heraliz.crac.claim.Claim").getMethod("groupId");
                groupes = Class.forName("fr.heraliz.crac.group.GroupData").getMethod("get", MinecraftServer.class);
                groupeParId = Class.forName("fr.heraliz.crac.group.GroupData").getMethod("getById", UUID.class);
                Class<?> groupe = Class.forName("fr.heraliz.crac.group.Group");
                Class<?> action = Class.forName("fr.heraliz.crac.heraliz.ClanAccess$Action");
                autorise = Class.forName("fr.heraliz.crac.heraliz.ClanAccess").getMethod("allows", groupe, UUID.class, action);
                ouvrirCoffres = action.getField("CHESTS").get(null);
                pret = true;
            } catch (ReflectiveOperationException | RuntimeException | LinkageError ex) {
                LOG.warn("[armurerie] CRac ou TaCZ Addon introuvable : la Table d'armurier se sert de tous les coffres proches ({})", ex.toString());
            }
        }
        return pret;
    }
}
