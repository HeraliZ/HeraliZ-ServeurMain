package fr.heralisz.utils.coffres;

import fr.heralisz.utils.HeraliszUtils;
import java.lang.reflect.Method;
import java.util.HashMap;
import java.util.Map;
import java.util.UUID;
import net.minecraft.core.BlockPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.Tag;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.Container;
import net.minecraft.world.SimpleContainer;
import net.minecraft.world.SimpleMenuProvider;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.AbstractContainerMenu;
import net.minecraft.world.inventory.ChestMenu;
import net.minecraft.world.inventory.Slot;
import net.minecraft.world.inventory.MenuType;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.saveddata.SavedData;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.entity.player.PlayerInteractEvent;
import net.minecraftforge.eventbus.api.EventPriority;
import net.minecraftforge.registries.ForgeRegistries;

/**
 * Coffres personnels (18/10, demande du propriétaire) : un clic droit sur un coffre-fort du mod de meubles ouvre le coffre
 * du joueur, le même quel que soit le bloc (comme le coffre de l'Ender) :
 * <ul>
 *    <li>« Safe Planque 1 » ({@code cfm:safe_planque_1}) : la planque, 2 lignes (18 cases) au moins pour tout le monde
 *    (25/11, demande du propriétaire ; avant : 1 ligne), plus selon le grade ;</li>
 *    <li>« Safe Sentinel 1 » ({@code cfm:safe_sentinel_1}) : le coffre VIP, seulement pour les grades de la boutique
 *    (HeraliZ Grades, par réflexion ; sans Grades : fermé) ; depuis le 22/10 en cases : Rescapé 3, Traqueur 6, Roi de la
 *    Zone 9 (permission « coffre_vip_cases », réglable dans l'éditeur des grades). Un joueur qui
 *    perd son grade garde ses objets, mais ne peut plus l'ouvrir tant qu'il n'a pas repris un grade.</li>
 * </ul>
 * Aucun sac à dos plein dedans (ni posé à la main, ni par Maj + clic) ; un sac vide est accepté (25/10). Objets toujours déplacés, jamais copiés. Gardés avec le
 * monde ({@code data/heraliz_coffres_perso.dat} du monde principal) : ils repartent de zéro avec une nouvelle carte, comme
 * les inventaires. Le staff (op) les voit et les modifie avec /inspecter (Inspecter).
 */
public final class CoffresPersonnels {
    public static final ResourceLocation BLOC_PLANQUE = new ResourceLocation("cfm", "safe_planque_1");
    public static final ResourceLocation BLOC_VIP = new ResourceLocation("cfm", "safe_sentinel_1");
    /** Cases d'une ligne. */
    public static final int CASES = 9;
    /** Lignes de la planque au moins (25/11 : 2, avant 1), même avec un grade réglé plus bas. */
    private static final int PLANQUE_MIN = 2;
    /** Cases gardées par coffre : 6 lignes au plus (taille montrée selon le grade, HeraliZ Grades 2.0.0). */
    public static final int CASES_MAX = 54;
    private static final String FICHIER = "heraliz_coffres_perso";

    public enum Sorte {
        PLANQUE("planque"), VIP("vip");

        final String cle;

        Sorte(String cle) {
            this.cle = cle;
        }
    }

    private CoffresPersonnels() {
    }

    /**
     * Écriture du fichier des coffres sur un fil à part (25/10, audit des performances) : le fichier contient les coffres
     * de TOUS les joueurs ; l'écrire en entier, compressé, sur le fil serveur à chaque fermeture d'une planque gelait le
     * serveur d'autant plus qu'il y a de joueurs inscrits. Les données sont copiées sur le fil serveur, seule l'écriture
     * part ailleurs, dans l'ordre (un seul fil) ; à l'arrêt du serveur, on attend qu'elle soit finie. 19/11 (audit des
     * lenteurs, C2) : la voie « coffres » de l'écrivain en fond commun du noyau ({@code fr.heraliz.noyau.api.EcrituresFond}) ;
     * avant, un fil à ces coffres. Seul le relevé le plus récent du fichier est écrit.
     */
    private static final fr.heraliz.noyau.api.EcrituresFond.Voie ECRITURE = fr.heraliz.noyau.api.EcrituresFond.voie("coffres");
    private static volatile boolean arret;

    public static void init() {
        MinecraftForge.EVENT_BUS.addListener(EventPriority.HIGHEST, false, PlayerInteractEvent.RightClickBlock.class, CoffresPersonnels::clic);
        MinecraftForge.EVENT_BUS.addListener((net.minecraftforge.event.server.ServerStartingEvent e) -> arret = false);
        MinecraftForge.EVENT_BUS.addListener((net.minecraftforge.event.server.ServerStoppingEvent e) -> arret = true);
    }

    /** Écrit dans un fichier à côté puis le met à la place : un plantage pendant l'écriture ne laisse jamais un fichier abîmé. */
    private static void ecrire(CompoundTag racine, java.io.File fichier) {
        try {
            java.nio.file.Path cible = fichier.toPath(), tmp = cible.resolveSibling(fichier.getName() + ".tmp");
            net.minecraft.nbt.NbtIo.writeCompressed(racine, tmp.toFile());
            try {
                java.nio.file.Files.move(tmp, cible, java.nio.file.StandardCopyOption.REPLACE_EXISTING, java.nio.file.StandardCopyOption.ATOMIC_MOVE);
            } catch (java.nio.file.AtomicMoveNotSupportedException ex) {
                java.nio.file.Files.move(tmp, cible, java.nio.file.StandardCopyOption.REPLACE_EXISTING);
            }
        } catch (Exception ex) {
            HeraliszUtils.LOG.error("[coffres] écriture de {} impossible", fichier, ex);
        }
    }

    private static void clic(PlayerInteractEvent.RightClickBlock e) {
        if (e.getLevel().isClientSide() || !(e.getEntity() instanceof ServerPlayer p) || !(e.getLevel() instanceof ServerLevel l)) {
            return;
        }
        Block bloc = l.getBlockState(e.getPos()).getBlock();
        ResourceLocation id = ForgeRegistries.BLOCKS.getKey(bloc);
        Sorte sorte = BLOC_PLANQUE.equals(id) ? Sorte.PLANQUE : BLOC_VIP.equals(id) ? Sorte.VIP : null;
        if (sorte == null) {
            return;
        }
        e.setCanceled(true);
        e.setCancellationResult(InteractionResult.SUCCESS);
        if (e.getHand() != InteractionHand.MAIN_HAND || p.isSpectator()) {
            return;
        }
        // 25/10 (audit) : ni en combat, ni à terre, ni en match (un objet prêté par un match ne doit jamais y entrer)
        if (!p.isCreative() && (fr.heraliz.noyau.api.CombatTag.estTague(p) || fr.heraliz.noyau.api.ATerre.aTerre(p)
                || fr.heraliz.noyau.api.Matchs.enMatch(p))) {
            p.displayClientMessage(Component.translatableWithFallback("heralisz_utils.coffre.refus_combat",
                    "Pas maintenant : ni en combat, ni à terre, ni en match."), true);
            return;
        }
        int cases = cases(p.getUUID(), sorte);
        if (cases <= 0) {
            p.displayClientMessage(Component.translatableWithFallback("heralisz_utils.coffre.vip_refus2",
                    "Coffre réservé à certains grades."), true);
            return;
        }
        Coffre c = coffre(p.server, p.getUUID(), sorte);
        BlockPos pos = e.getPos().immutable();
        p.openMenu(new SimpleMenuProvider((cid, inv, joueur) -> new MenuCoffre(cid, inv, c, l, pos, bloc, cases), titre(sorte)));
    }

    public static Component titre(Sorte sorte) {
        return sorte == Sorte.PLANQUE
                ? Component.translatableWithFallback("heralisz_utils.coffre.planque", "Planque")
                : Component.translatableWithFallback("heralisz_utils.coffre.vip", "Coffre VIP");
    }

    /** Le coffre de ce joueur (créé vide au besoin). Fil serveur. */
    public static Coffre coffre(MinecraftServer srv, UUID joueur, Sorte sorte) {
        return donnees(srv).coffre(joueur, sorte);
    }

    /** Un sac à dos (HeraliZ Backpack). */
    public static boolean estSac(ItemStack s) {
        ResourceLocation id = ForgeRegistries.ITEMS.getKey(s.getItem());
        return id != null && "backpacked".equals(id.getNamespace());
    }

    /**
     * Un sac à dos qui contient quelque chose (son contenu est écrit dans l'objet, liste « Items », à chaque changement) :
     * refusé dans un coffre personnel. 25/10 (demande du propriétaire) : un sac VIDE y est accepté (avant : aucun sac).
     */
    public static boolean estSacPlein(ItemStack s) {
        if (!estSac(s)) return false;
        net.minecraft.nbt.CompoundTag tag = s.getTag();
        if (tag == null || !tag.contains("Items", net.minecraft.nbt.Tag.TAG_LIST)) return false;
        net.minecraft.nbt.ListTag l = tag.getList("Items", net.minecraft.nbt.Tag.TAG_COMPOUND);
        for (int i = 0; i < l.size(); i++) {
            if (!ItemStack.of(l.getCompound(i)).isEmpty()) return true;
        }
        return false;
    }

    /**
     * Les {@code n} premières cases du menu acceptent seulement ce que le conteneur accepte ({@code canPlaceItem}) : la
     * case de Minecraft accepte tout, même par Maj + clic.
     */
    public static void casesSelonConteneur(AbstractContainerMenu menu, Container c, int n) {
        for (int i = 0; i < n && i < menu.slots.size(); i++) {
            Slot ancienne = menu.slots.get(i);
            Slot nouvelle = new Slot(c, ancienne.getContainerSlot(), ancienne.x, ancienne.y) {
                @Override
                public boolean mayPlace(ItemStack stack) {
                    return this.container.canPlaceItem(this.getContainerSlot(), stack);
                }
            };
            nouvelle.index = ancienne.index;
            menu.slots.set(i, nouvelle);
        }
    }

    /** Étiquette des cases verrouillées (jamais sur un vrai objet : elles ne s'empilent avec rien). */
    private static final String TAG_VERROU = "heraliz_case_verrouillee";

    /**
     * Cases {@code de} à {@code a - 1} du menu verrouillées (coffre VIP en cases, 22/10) : une vitre grise qu'on ne prend pas
     * et où l'on ne pose rien, posée dans un petit conteneur à part : les objets du coffre à ces places restent gardés,
     * cachés, pas perdus.
     */
    static void verrouillerCases(AbstractContainerMenu menu, int de, int a) {
        if (a <= de) {
            return;
        }
        SimpleContainer vitres = new SimpleContainer(a - de);
        for (int i = de; i < a && i < menu.slots.size(); i++) {
            Slot ancienne = menu.slots.get(i);
            ItemStack vitre = new ItemStack(Items.GRAY_STAINED_GLASS_PANE);
            vitre.setHoverName(Component.translatableWithFallback("heralisz_utils.coffre.case_verrouillee", "Case verrouillée"));
            vitre.getOrCreateTag().putBoolean(TAG_VERROU, true);
            vitres.setItem(i - de, vitre);
            Slot nouvelle = new Slot(vitres, i - de, ancienne.x, ancienne.y) {
                @Override
                public boolean mayPlace(ItemStack stack) {
                    return false;
                }

                @Override
                public boolean mayPickup(Player joueur) {
                    return false;
                }
            };
            nouvelle.index = ancienne.index;
            menu.slots.set(i, nouvelle);
        }
    }

    private static Donnees donnees(MinecraftServer srv) {
        return srv.overworld().getDataStorage().computeIfAbsent(Donnees::charger, Donnees::new, FICHIER);
    }

    // ------------------------------------------------------------------ grade (HeraliZ Grades, par réflexion)
    private static Method perm;
    private static boolean permCherche;

    /**
     * Cases utilisables de ce coffre (0 = fermé, 54 au plus). Coffre VIP : permission « coffre_vip_cases » des grades
     * (HeraliZ Grades, 22/10 : Rescapé 3, Traqueur 6, Roi de la Zone 9) ; avec un Grades qui ne la connaît pas (-1), les
     * lignes d'avant ({@link #lignes}). Planque : ses lignes. Un joueur qui perd des cases garde ses objets (cachés).
     */
    private static int cases(UUID joueur, Sorte sorte) {
        if (sorte == Sorte.VIP) {
            int v = permGrade(joueur, "coffre_vip_cases");
            if (v >= 0) {
                return Math.min(CASES_MAX, v);
            }
        }
        return CASES * lignes(joueur, sorte);
    }

    /** Permission de grade lue dans HeraliZ Grades (par réflexion) ; -1 si inconnue ou sans le mod. */
    private static int permGrade(UUID joueur, String cle) {
        if (!permCherche) {
            permCherche = true;
            try {
                perm = Class.forName("fr.heraliz.grades.serveur.GradesApi").getMethod("perm", UUID.class, String.class);
            } catch (Throwable t) {
                perm = null;
            }
        }
        if (perm == null) {
            return -1;
        }
        try {
            return (int) perm.invoke(null, joueur, cle);
        } catch (Throwable t) {
            return -1;
        }
    }

    /**
     * Lignes montrées de ce coffre (1 à 6 ; 0 = fermé) : permissions « planque_lignes » et « coffre_vip_lignes » des grades
     * (HeraliZ Grades 2.0.0, réglées dans l'éditeur des grades). Avec une version plus ancienne : planque 1 ligne, coffre VIP
     * 1 ligne pour les grades de la boutique. Un joueur qui perd des lignes garde ses objets (cachés, pas perdus).
     */
    private static int lignes(UUID joueur, Sorte sorte) {
        int v = permGrade(joueur, sorte == Sorte.PLANQUE ? "planque_lignes" : "coffre_vip_lignes");
        if (v >= 0) {
            return Math.min(6, sorte == Sorte.PLANQUE ? Math.max(PLANQUE_MIN, v) : v);
        }
        return sorte == Sorte.PLANQUE ? PLANQUE_MIN : rangBoutique(joueur) > 0 ? 1 : 0;
    }

    private static Method rang;
    private static boolean rangCherche;

    private static int rangBoutique(UUID joueur) {
        if (!rangCherche) {
            rangCherche = true;
            try {
                rang = Class.forName("fr.heraliz.grades.serveur.GradesApi").getMethod("rangBoutique", UUID.class);
            } catch (Throwable t) {
                HeraliszUtils.LOG.warn("[coffres] HeraliZ Grades absent : le coffre VIP reste fermé ({})", t.toString());
            }
        }
        if (rang == null) {
            return 0;
        }
        try {
            return (int) rang.invoke(null, joueur);
        } catch (Throwable t) {
            return 0;
        }
    }

    // ------------------------------------------------------------------ contenu

    /** Un coffre personnel : 54 cases gardées (6 lignes), sans sac à dos ; chaque changement est enregistré avec le monde. */
    public static final class Coffre extends SimpleContainer {
        private final Donnees donnees;
        /**
         * Copie NBT du contenu, gardée tant que le coffre ne change pas (02/11, audit n° 25) : à chaque fermeture d'une
         * planque, seul le coffre qui a changé est recopié (avant : les coffres de TOUS les joueurs inscrits, objet par
         * objet, sur le fil du serveur). Jamais modifiée une fois faite (le fil d'écriture la lit) : un changement en fait
         * une neuve.
         */
        private ListTag copie;
        /** Compte les changements : le menu sait s'il s'est passé quelque chose depuis son ouverture (23/12). */
        private int version;

        Coffre(Donnees donnees) {
            super(CASES_MAX);
            this.donnees = donnees;
        }

        @Override
        public boolean canPlaceItem(int slot, ItemStack stack) {
            // sac plein, objet prêté par un match (« HeraliszMatch ») : refusés (25/10)
            return !estSacPlein(stack) && !(stack.hasTag() && stack.getTag().contains("HeraliszMatch"));
        }

        @Override
        public void setChanged() {
            super.setChanged();
            this.copie = null;
            this.version++;
            this.donnees.setDirty();
        }

        /** Le contenu en NBT : la copie gardée, refaite seulement après un changement. Fil serveur. */
        ListTag copie() {
            ListTag c = this.copie;
            if (c == null) {
                c = ecrire();
                this.copie = c;
            }
            return c;
        }

        ListTag ecrire() {
            ListTag l = new ListTag();
            for (int i = 0; i < getContainerSize(); i++) {
                ItemStack s = getItem(i);
                if (!s.isEmpty()) {
                    CompoundTag t = s.save(new CompoundTag());
                    t.putByte("Slot", (byte) i);
                    l.add(t);
                }
            }
            return l;
        }

        void lire(ListTag l) {
            for (int i = 0; i < l.size(); i++) {
                CompoundTag t = l.getCompound(i);
                int slot = t.getByte("Slot") & 255;
                if (slot < getContainerSize()) {
                    super.setItem(slot, ItemStack.of(t));
                }
            }
        }
    }

    static final class Donnees extends SavedData {
        private final Map<UUID, Coffre[]> coffres = new HashMap<>();

        /** Comme Minecraft, mais l'écriture compressée part sur le fil des coffres (sauvegarde du monde comprise). */
        @Override
        public void save(java.io.File fichier) {
            if (!this.isDirty()) return;
            CompoundTag racine = new CompoundTag();
            racine.put("data", this.save(new CompoundTag()));
            net.minecraft.nbt.NbtUtils.addCurrentDataVersion(racine);
            this.setDirty(false);
            ECRITURE.ecrire(fichier.toPath(), () -> ecrire(racine, fichier));
            if (arret) {
                ECRITURE.attendre();   // arrêt du serveur : sur le disque avant de continuer
            }
        }

        Coffre coffre(UUID joueur, Sorte sorte) {
            Coffre[] t = this.coffres.computeIfAbsent(joueur, u -> new Coffre[Sorte.values().length]);
            if (t[sorte.ordinal()] == null) {
                t[sorte.ordinal()] = new Coffre(this);
            }
            return t[sorte.ordinal()];
        }

        static Donnees charger(CompoundTag tag) {
            Donnees d = new Donnees();
            CompoundTag joueurs = tag.getCompound("Joueurs");
            for (String cle : joueurs.getAllKeys()) {
                UUID u;
                try {
                    u = UUID.fromString(cle);
                } catch (IllegalArgumentException ex) {
                    continue;
                }
                CompoundTag j = joueurs.getCompound(cle);
                for (Sorte s : Sorte.values()) {
                    if (j.contains(s.cle, Tag.TAG_LIST)) {
                        d.coffre(u, s).lire(j.getList(s.cle, Tag.TAG_COMPOUND));
                    }
                }
            }
            return d;
        }

        @Override
        public CompoundTag save(CompoundTag tag) {
            CompoundTag joueurs = new CompoundTag();
            this.coffres.forEach((u, t) -> {
                CompoundTag j = new CompoundTag();
                for (Sorte s : Sorte.values()) {
                    Coffre c = t[s.ordinal()];
                    ListTag l = c == null ? null : c.copie();      // copie gardée : rien n'est recopié s'il n'a pas changé
                    if (l != null && !l.isEmpty()) {
                        j.put(s.cle, l);
                    }
                }
                if (!j.isEmpty()) {
                    joueurs.put(u.toString(), j);
                }
            });
            tag.put("Joueurs", joueurs);
            return tag;
        }
    }

    /**
     * Coffre ouvert par un joueur : fermé s'il s'éloigne (8 blocs) ou si le coffre-fort disparaît. Autant de lignes qu'il
     * faut pour ses cases ; les cases en trop de la dernière ligne sont verrouillées.
     */
    private static final class MenuCoffre extends ChestMenu {
        private final ServerLevel level;
        private final BlockPos pos;
        private final Block bloc;
        private final Coffre coffre;
        /** {@code coffre.version} à l'ouverture. */
        private final int versionOuverte;

        private static final MenuType<?>[] TYPES = {MenuType.GENERIC_9x1, MenuType.GENERIC_9x2, MenuType.GENERIC_9x3, MenuType.GENERIC_9x4,
                MenuType.GENERIC_9x5, MenuType.GENERIC_9x6};

        MenuCoffre(int id, Inventory inv, Coffre c, ServerLevel level, BlockPos pos, Block bloc, int cases) {
            super(TYPES[lignesPour(cases) - 1], id, inv, c, lignesPour(cases));
            int n = Math.max(1, Math.min(CASES_MAX, cases));
            casesSelonConteneur(this, c, n);
            verrouillerCases(this, n, CASES * lignesPour(cases));
            this.level = level;
            this.pos = pos;
            this.bloc = bloc;
            this.coffre = c;
            this.versionOuverte = c.version;
        }

        /** Lignes du menu pour ce nombre de cases (1 à 6). */
        private static int lignesPour(int cases) {
            return Math.max(1, Math.min(6, (cases + CASES - 1) / CASES));
        }

        @Override
        public boolean stillValid(Player p) {
            return p.isAlive() && p.level() == this.level && this.level.getBlockState(this.pos).is(this.bloc)
                    && p.distanceToSqr(Vec3.atCenterOf(this.pos)) <= 64.0D;
        }

        private static java.lang.reflect.Method sauverJoueur;

        /**
         * Fermé : le joueur et les coffres sont enregistrés ensemble, tout de suite (25/10, audit : sinon les coffres
         * n'étaient écrits qu'à la sauvegarde du monde, toutes les 5 min, et un plantage entre-temps copiait ou perdait
         * l'objet pris ou déposé). Seulement ce joueur et ce fichier : rien de lourd.
         */
        @Override
        public void removed(Player p) {
            super.removed(p);
            if (!(p instanceof ServerPlayer sp)) return;
            // 23/12 : refermé sans que rien n'y ait changé : rien à enregistrer (avant : le joueur, sur le fil du serveur, et le
            // fichier des coffres de tous les joueurs, à chaque fermeture)
            if (this.coffre.version == this.versionOuverte) return;
            try {
                // déconnecté coffre ouvert (25/10, audit) : le joueur est enregistré par Minecraft ; le coffre doit l'être
                // aussi, sinon un plantage avant la sauvegarde du monde copiait (ou perdait) ce qu'il venait de déplacer
                if (!sp.hasDisconnected()) {
                    if (sauverJoueur == null) {
                        sauverJoueur = net.minecraftforge.fml.util.ObfuscationReflectionHelper.findMethod(
                                net.minecraft.server.players.PlayerList.class, "m_6765_", ServerPlayer.class);
                    }
                    sauverJoueur.invoke(sp.server.getPlayerList(), sp);
                }
                Donnees d = donnees(sp.server);
                d.setDirty();
                d.save(sp.server.getWorldPath(net.minecraft.world.level.storage.LevelResource.ROOT).resolve("data")
                        .resolve(FICHIER + ".dat").toFile());
            } catch (Exception ex) {
                // l'enregistrement normal du monde le fera
            }
        }
    }
}
