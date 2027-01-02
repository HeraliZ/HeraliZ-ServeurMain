package fr.heraliz.crac.terrains;

import fr.heraliz.crac.Crac;
import java.util.UUID;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import org.jetbrains.annotations.Nullable;

/**
 * Fonderie d'un clan : quatre files de minerai. Rien ne tourne : une file retient son heure de départ, et ce qui est prêt se
 * calcule quand on l'ouvre (le four continue pendant un arrêt du serveur).
 */
final class Fonderie {
    static final int FILES = 4;

    /** Une file en route ; la recette du départ est gardée (un réglage changé ne touche pas ce qui fond déjà). */
    static final class File {
        final Fonte sorte;
        final long debut, ms;
        final int lingots, minerai;
        int pris;

        File(Fonte sorte, long debut, long ms, int lingots, int minerai) {
            this.sorte = sorte;
            this.debut = debut;
            this.ms = ms;
            this.lingots = lingots;
            this.minerai = minerai;
        }

        /** Lingots finis et pas encore pris. */
        int prets(long maintenant) {
            return Math.max(0, (int) Math.max(0, Math.min(this.lingots, (maintenant - this.debut) / this.ms)) - this.pris);
        }

        CompoundTag ecrire() {
            CompoundTag t = new CompoundTag();
            t.putString("Sorte", this.sorte.name());
            t.putLong("Debut", this.debut);
            t.putLong("Ms", this.ms);
            t.putInt("Lingots", this.lingots);
            t.putInt("Minerai", this.minerai);
            t.putInt("Pris", this.pris);
            return t;
        }

        @Nullable
        static File lire(CompoundTag t) {
            for (Fonte f : Fonte.toutes()) {
                if (f.name().equals(t.getString("Sorte"))) {
                    File x = new File(f, t.getLong("Debut"), Math.max(1, t.getLong("Ms")), Math.max(0, t.getInt("Lingots")), Math.max(1, t.getInt("Minerai")));
                    x.pris = Math.max(0, t.getInt("Pris"));
                    return x;
                }
            }
            return null;
        }
    }

    private Fonderie() {
    }

    static boolean occupee(BaseClan b) {
        for (File f : b.fonte) {
            if (f != null) {
                return true;
            }
        }
        return false;
    }

    private static boolean la(BaseClan b) {
        return b.dependances[0] == Article.FONDERIE || b.dependances[1] == Article.FONDERIE;
    }

    @Nullable
    private static Reponse interdit(ServerPlayer p, UUID clan, BaseClan b) {
        return !TerrainsAcces.coffres(p, clan) ? Reponse.non("crac.claim.coffre_droit", "Ton clan ne t'a pas donné le droit « Ouvrir les coffres ».")
            : b.isWriteProtected() ? Reponse.non("crac.terrain.abime", "La sauvegarde de ta base ne se lit pas : préviens le staff, rien n'est perdu.")
            : !la(b) ? Reponse.non("crac.terrain.rien_la", "Il n'y a rien ici.") : null;
    }

    static void ouvrir(ServerPlayer p, Terrain t, UUID clan, BaseClan b) {
        Reponse non = interdit(p, clan, b);
        if (non != null) {
            p.displayClientMessage(non.texte().copy().withStyle(net.minecraft.ChatFormatting.RED), true);
        } else {
            EcransTerrain.ouvrir(p, t, VueTerrain.Page.FONDERIE, "");
        }
    }

    static void montrer(VueTerrain v, BaseClan b) {
        long maintenant = RaidsTerrain.maintenant();
        for (File f : b.fonte) {
            v.files.add(f == null ? new VueTerrain.File(null, 0, 0, 0) : new VueTerrain.File(f.sorte, f.lingots - f.pris, f.prets(maintenant),
                (int) Math.max(0, Math.min(Integer.MAX_VALUE, f.debut + f.ms * f.lingots - maintenant))));
        }
        for (Fonte x : Fonte.toutes()) {
            PrixTerrains.Fusion r = PrixTerrains.get().fusion(x);
            v.recettes.add(new VueTerrain.Recette(r.minerai(), PrixTerrains.get().lingotsParFile, r.secondes()));
        }
    }

    /** Met dans une file libre tout ce qu'elle peut prendre de ce minerai. */
    static Reponse fondre(ServerPlayer p, UUID clan, int sorte) {
        BaseClan b = BaseClan.get(p.server, clan);
        Reponse non = interdit(p, clan, b);
        if (non != null || sorte < 0 || sorte >= Fonte.toutes().length) {
            return non != null ? non : Reponse.non("crac.terrain.rien_la", "Il n'y a rien ici.");
        }
        int libre = 0;
        while (libre < FILES && b.fonte[libre] != null) {
            libre++;
        }
        if (libre == FILES) {
            return Reponse.non("crac.terrain.fonderie.pleine", "Les quatre files sont prises.");
        }
        Fonte f = Fonte.toutes()[sorte];
        PrixTerrains.Fusion r = PrixTerrains.get().fusion(f);
        Item minerai = f.minerai();
        Inventory inv = p.getInventory();
        int n = minerai == net.minecraft.world.item.Items.AIR ? 0 : Math.min(PrixTerrains.get().lingotsParFile, inv.countItem(minerai) / r.minerai());
        if (n <= 0) {
            return Reponse.non("crac.terrain.fonderie.peu", "Il faut %s minerais pour un lingot.", r.minerai());
        }
        int reste = n * r.minerai();
        for (int i = 0; i < inv.getContainerSize() && reste > 0; i++) {
            if (inv.getItem(i).is(minerai)) {
                reste -= inv.removeItem(i, reste).getCount();
            }
        }
        p.inventoryMenu.broadcastChanges();
        b.fonte[libre] = new File(f, RaidsTerrain.maintenant(), r.secondes() * 1_000L, n, r.minerai());
        Joueurs.ecrire(p);   // le joueur d'abord : un plantage entre les deux ne copie rien
        b.ecrireMaintenant(p.server, clan);
        return Reponse.oui("crac.terrain.fonderie.lance", "%s lingot(s) au four.", n);
    }

    /** Prend tous les lingots prêts, tant que l'inventaire a de la place. */
    static Reponse prendre(ServerPlayer p, UUID clan) {
        BaseClan b = BaseClan.get(p.server, clan);
        Reponse non = interdit(p, clan, b);
        if (non != null) {
            return non;
        }
        int n = sortir(p, clan, b, false);
        return n > 0 ? Reponse.oui("crac.terrain.fonderie.pris", "%s lingot(s) pris.", n)
            : n == 0 ? Reponse.non("crac.terrain.fonderie.rien", "Aucun lingot n'est prêt.") : Reponse.non("crac.terrain.inventaire_plein", "Fais une place dans ton inventaire.");
    }

    /** Bâtiment forcé : un raideur emporte les lingots prêts et le minerai pas encore fondu. */
    static void piller(ServerPlayer p, UUID clan, BaseClan b) {
        if (!p.isAlive() || b.isWriteProtected() || fr.heraliz.noyau.api.ATerre.aTerreReanimation(p) || fr.heraliz.noyau.api.Matchs.enMatch(p)) {
            return;
        }
        int n = sortir(p, clan, b, true);
        if (n > 0) {
            p.serverLevel().playSound(null, p.blockPosition(), net.minecraft.sounds.SoundEvents.ITEM_PICKUP, net.minecraft.sounds.SoundSource.PLAYERS, 0.6F, 0.8F);
            Crac.LOGGER.info("[CRac terrains] raid : {} vide la fonderie du clan {} ({} objet(s))", p.getGameProfile().getName(), clan, n);
        } else if (n == 0) {
            UtiliserServeur.dire(p, "crac.terrain.fonderie.vide", "Les fours sont vides.");
        } else {
            UtiliserServeur.dire(p, "crac.terrain.inventaire_plein", "Fais une place dans ton inventaire.");
        }
    }

    /** Objets donnés ; -1 s'il y en avait, mais aucune place. */
    private static int sortir(ServerPlayer p, UUID clan, BaseClan b, boolean tout) {
        long maintenant = RaidsTerrain.maintenant();
        int n = 0;
        boolean plein = false;
        for (int i = 0; i < FILES; i++) {
            File f = b.fonte[i];
            if (f == null) {
                continue;
            }
            int prets = f.prets(maintenant);
            if (prets > 0) {
                if (!donner(p, f.sorte.lingot(), prets)) {
                    plein = true;
                    continue;
                }
                f.pris += prets;
                n += prets;
            }
            int crus = (f.lingots - f.pris) * f.minerai;
            if (tout && crus > 0) {
                if (donner(p, f.sorte.minerai(), crus)) {
                    f.pris = f.lingots;
                    n += crus;
                } else {
                    plein = true;
                }
            }
            if (f.pris >= f.lingots) {
                b.fonte[i] = null;
            }
        }
        if (n > 0) {
            b.ecrireMaintenant(p.server, clan);   // la base d'abord
            p.inventoryMenu.broadcastChanges();
            Joueurs.ecrire(p);
        }
        return n == 0 && plein ? -1 : n;
    }

    /** Tout ou rien : ces {@code n} objets tiennent dans l'inventaire du joueur. */
    private static boolean donner(ServerPlayer p, Item o, int n) {
        int pile = new ItemStack(o).getMaxStackSize(), place = 0;
        Inventory inv = p.getInventory();
        for (ItemStack s : inv.items) {
            place += s.isEmpty() ? pile : ItemStack.isSameItemSameTags(s, new ItemStack(o)) ? Math.max(0, pile - s.getCount()) : 0;
        }
        if (o == net.minecraft.world.item.Items.AIR || place < n) {
            return false;
        }
        for (int reste = n; reste > 0; reste -= pile) {
            inv.add(new ItemStack(o, Math.min(pile, reste)));
        }
        return true;
    }
}
