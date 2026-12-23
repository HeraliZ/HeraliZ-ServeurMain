package fr.heraliz.crac.mixin;

import fr.heraliz.crac.build.geom.GlisseBiais;
import fr.heraliz.crac.build.world.GlisseMonde;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.ModifyVariable;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * HeraliZ (24/12, demande du propriétaire : « un carré collé au triangle [...] lui donnait une hitbox bizarre car il était
 * penché ») : un joueur glisse le long d'un mur en biais comme le long d'un mur droit, au lieu de s'accrocher aux petites
 * dents de sa collision ({@link GlisseBiais}). Même calcul dans le jeu du joueur, qui décide de ses pas, et au serveur, qui les
 * rejoue. Les joueurs seulement.
 */
@Mixin(Entity.class)
public abstract class EntityGlisseMixin {
    /** Vitesse à garder après le pas en cours, quand il a suivi un bord en biais ; null sinon. */
    @Unique
    @Nullable
    private Vec3 crac$vitesse;

    @Shadow
    public abstract Level level();

    @Shadow
    public abstract Vec3 getDeltaMovement();

    @Shadow
    public abstract void setDeltaMovement(Vec3 v);

    @ModifyVariable(method = "collide", at = @At("HEAD"), argsOnly = true)
    private Vec3 crac$tenirEchelle(Vec3 voulu) {
        return (Object) this instanceof Player p ? GlisseMonde.tenir(p, voulu) : voulu;
    }

    @Inject(method = "collide", at = @At("RETURN"), cancellable = true)
    private void crac$bordsEnBiais(Vec3 voulu, CallbackInfoReturnable<Vec3> cir) {
        if (!((Object) this instanceof Player p)) {
            return;
        }
        this.crac$vitesse = null;
        GlisseBiais.Glisse g = GlisseMonde.corriger(p, voulu, cir.getReturnValue());
        if (g != null) {
            cir.setReturnValue(g.deplacement());
            if (this.level().isClientSide()) {
                this.crac$vitesse = g.vitesse(this.getDeltaMovement());
            }
        }
    }

    /** Minecraft arrête la vitesse sur chaque axe touché, donc sur les deux contre un mur en biais : on rend celle du mur. */
    @Inject(method = "move", at = @At(value = "INVOKE", target = "Lnet/minecraft/world/entity/Entity;setDeltaMovement(DDD)V", shift = At.Shift.AFTER))
    private void crac$vitesseLeLongDuMur(CallbackInfo ci) {
        Vec3 v = this.crac$vitesse;
        if (v != null) {
            this.crac$vitesse = null;
            this.setDeltaMovement(v);
        }
    }
}
