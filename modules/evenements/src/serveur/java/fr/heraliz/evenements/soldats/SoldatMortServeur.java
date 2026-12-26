package fr.heraliz.evenements.soldats;

import fr.heraliz.evenements.HeralizEvenements;
import fr.heraliz.evenements.serveur.Outils;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.util.RandomSource;
import net.minecraft.world.SimpleContainer;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import org.joml.Vector3f;

import javax.annotation.Nullable;
import java.lang.reflect.Method;
import java.util.List;

/**
 * Corps d'un soldat, côté serveur : son butin (tiré une fois, à la mort : munitions, soins, nourriture, composants, très
 * rarement une pièce d'armure usée ; jamais une arme) et son heure de disparition. L'escouade compte son temps : ce corps ne
 * fait rien à chaque tick. Les hérals vont au premier joueur qui le fouille.
 */
public class SoldatMortServeur extends SoldatMort {
    private final SimpleContainer contenu = new SimpleContainer(27) {
        @Override
        public boolean stillValid(Player p) {
            return !isRemoved() && p.level() == level() && p.distanceToSqr(SoldatMortServeur.this) <= 30;
        }

        @Override
        public boolean canPlaceItem(int i, ItemStack s) {
            return false;
        }

        @Override
        public void setChanged() {
            super.setChanged();
            if (rempli) entityData.set(VIDE, isEmpty());
        }
    };
    private boolean rempli, paye;
    private int herals;
    long expire;
    /** Son escouade : tant qu'un des siens est debout tout près, le fouiller sans s'être battu est une attaque. */
    @Nullable
    EscouadeServeur gardiens;

    public SoldatMortServeur(EntityType<? extends SoldatMort> t, Level level) {
        super(t, level);
    }

    void preparer(byte tenue, @Nullable SupportMobile s, Vector3f local, @Nullable ReglagesSoldats.Butin b, RandomSource r) {
        entityData.set(TENUE, tenue);
        if (s != null) {
            entityData.set(SUPPORT, s.id());
            entityData.set(LOCAL, local);
        }
        expire = level().getGameTime() + ReglagesSoldats.corpsMinutes * 1200L;
        if (b != null) {
            int n = 0;
            for (ReglagesSoldats.Ligne l : b.lignes()) {
                if (r.nextDouble() >= l.chance()) continue;
                for (ItemStack q : tirer(l, l.min() + r.nextInt(l.max() - l.min() + 1), r)) {
                    if (l.usure() > 0 && q.isDamageableItem()) q.setDamageValue((int) (q.getMaxDamage() * Math.min(0.98, l.usure() + r.nextDouble() * 0.15)));
                    int place = r.nextInt(27);
                    while (!contenu.getItem(place).isEmpty()) place = (place + 1) % 27;
                    if (n++ < 27) contenu.setItem(place, q);
                }
            }
            herals = b.heralsMax() <= 0 ? 0 : b.heralsMin() + r.nextInt(Math.max(1, b.heralsMax() - b.heralsMin() + 1));
        }
        rempli = true;
        entityData.set(VIDE, contenu.isEmpty() && herals <= 0);
    }

    boolean glisser(ItemStack s) {
        for (int i = 0; i < 27; i++) {
            if (!contenu.getItem(i).isEmpty()) continue;
            contenu.setItem(i, s);
            entityData.set(VIDE, false);
            expire = Math.max(expire, level().getGameTime() + 6000);
            return true;
        }
        return false;
    }

    @Override
    void fouiller(ServerPlayer p) {
        if (p.isSpectator() || !p.isAlive() || fr.heraliz.noyau.api.ATerre.aTerre(p) || p.distanceToSqr(this) > 30) return;
        if (gardiens != null && !gardiens.toucher(p, true)) return;
        if (!paye && herals > 0) {
            paye = true;
            verser(p, herals);
        }
        if (contenu.isEmpty()) {
            entityData.set(VIDE, true);
            p.displayClientMessage(Outils.t("heraliz_evenements.soldat.vide", "Rien sur lui.").withStyle(net.minecraft.ChatFormatting.GRAY), true);
            return;
        }
        ouvrir(p, contenu);
    }

    // ------------------------------------------------------------------ HeraliZ Loot et la bourse, par réflexion
    @Nullable
    private static Method tirer, fouiller, gagner;
    private static boolean cherche;

    private static void chercher() {
        if (cherche) return;
        cherche = true;
        try {
            Class<?> c = Class.forName("fr.heraliz.loot.ButinEvenement");
            tirer = c.getMethod("tirer", String.class, String[].class, int.class, RandomSource.class);
            fouiller = c.getMethod("fouiller", ServerPlayer.class, net.minecraft.world.Container.class, net.minecraft.network.chat.Component.class);
        } catch (ReflectiveOperationException | LinkageError e) {
            HeralizEvenements.LOG.warn("[evenements] soldats : HeraliZ Loot sans ButinEvenement, corps vides ({})", e.toString());
        }
        try {
            gagner = Class.forName("fr.heraliz.quetes.serveur.Bourses").getMethod("gagner", ServerPlayer.class, long.class, String.class);
        } catch (ReflectiveOperationException | LinkageError e) {
            HeralizEvenements.LOG.warn("[evenements] soldats : bourse de herals absente ({})", e.toString());
        }
    }

    @SuppressWarnings("unchecked")
    private static List<ItemStack> tirer(ReglagesSoldats.Ligne l, int n, RandomSource r) {
        chercher();
        if (tirer == null || n <= 0) return List.of();
        try {
            return (List<ItemStack>) tirer.invoke(null, l.table(), l.sortes(), n, r);
        } catch (ReflectiveOperationException | RuntimeException e) {
            HeralizEvenements.LOG.warn("[evenements] soldats : tirage {} impossible ({})", l.table(), e.toString());
            return List.of();
        }
    }

    private static void ouvrir(ServerPlayer p, SimpleContainer c) {
        chercher();
        if (fouiller == null) return;
        try {
            fouiller.invoke(null, p, c, Outils.t("heraliz_evenements.soldat.corps", "Corps d'un soldat"));
        } catch (ReflectiveOperationException | RuntimeException e) {
            HeralizEvenements.LOG.warn("[evenements] soldats : fouille impossible ({})", e.toString());
        }
    }

    private static void verser(ServerPlayer p, int n) {
        chercher();
        if (gagner == null) return;
        try {
            gagner.invoke(null, p, (long) n, "soldat");
        } catch (ReflectiveOperationException | RuntimeException e) {
            HeralizEvenements.LOG.warn("[evenements] soldats : {} herals pas verses ({})", n, e.toString());
        }
    }
}
