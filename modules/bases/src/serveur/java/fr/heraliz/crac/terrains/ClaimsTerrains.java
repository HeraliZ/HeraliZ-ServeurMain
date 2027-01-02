package fr.heraliz.crac.terrains;

import fr.heraliz.crac.claim.Claim;
import fr.heraliz.crac.claim.ClaimData;
import fr.heraliz.crac.network.C2SRequestNearbyClaimsTraitement;
import java.util.ArrayList;
import java.util.List;
import java.util.UUID;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

/**
 * La zone d'un terrain pris, écrite dans les zones de CRac ({@link Claim#deTerrain}) : tout ce qui lit les bases des clans
 * ({@code CoeurApi}, {@code /home}, zombies, carte, protections, autres mods) la voit comme une base.
 */
final class ClaimsTerrains {
    private ClaimsTerrains() {
    }

    @Nullable
    static Claim claim(ServerLevel level, Terrain t) {
        Claim c = ClaimData.get(level).getByAnchor(t.centre());
        return c != null && t.id().equals(c.terrain()) ? c : null;
    }

    /** Le groupe du clan tient ce terrain ; son terrain d'avant n'est plus à lui (une ancienne base façon Rust reste écrite). */
    static void poser(ServerLevel level, Terrain t, UUID groupe) {
        ClaimData d = ClaimData.get(level);
        Claim la = claim(level, t);
        if (la != null && la.groupId().equals(groupe)) {
            return;
        }
        List<Claim> avant = new ArrayList<>();
        for (Claim c : d.all()) {
            if (c.estTerrain() && c.groupId().equals(groupe) || c.anchor().equals(t.centre())) {
                avant.add(c);
            }
        }
        avant.forEach(c -> d.removeByAnchor(c.anchor()));
        d.add(Claim.deTerrain(groupe, t.id(), t.centre()));
        C2SRequestNearbyClaimsTraitement.pushAll(level);
    }

    static void retirer(ServerLevel level, Terrain t) {
        if (claim(level, t) != null) {
            ClaimData.get(level).removeByAnchor(t.centre());
            C2SRequestNearbyClaimsTraitement.pushAll(level);
        }
    }

    /** Là où l'on revient à la base (/home, réapparition) : le point de la maison, regard vers l'entrée. */
    static void home(ServerLevel level, Terrain t, BlockPos local) {
        Claim c = claim(level, t);
        if (c == null) {
            return;
        }
        Vec3 pieds = Vec3.atBottomCenterOf(t.monde(local));
        if (!pieds.equals(c.home())) {
            c.setHome(pieds, t.sens().toYRot(), "");
            ClaimData.get(level).markDirty();
        }
    }
}
