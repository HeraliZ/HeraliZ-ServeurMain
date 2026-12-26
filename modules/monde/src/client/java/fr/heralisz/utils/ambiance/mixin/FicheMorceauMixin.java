package fr.heralisz.utils.ambiance.mixin;

import fr.heralisz.utils.ambiance.MasqueMorceau;
import me.jellysquid.mods.sodium.client.render.chunk.data.BuiltSectionInfo;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;

/** La fiche d'un morceau de carte construit porte aussi ses cubes pleins ({@link fr.heralisz.utils.ambiance.Caches}). */
@Mixin(value = BuiltSectionInfo.class, remap = false)
public abstract class FicheMorceauMixin implements MasqueMorceau {
    @Unique
    private long[] heraliz$masque;

    @Override
    public long[] heraliz$masque() {
        return this.heraliz$masque;
    }

    @Override
    public void heraliz$masque(long[] m) {
        this.heraliz$masque = m;
    }
}
