package fr.heraliz.crates.registry;

/**
 * Sons du mod (identifiants de sounds.json).
 */
public enum Snd {
    KEY_INSERT("key.insert"),
    KEY_TURN("key.turn"),
    UNLOCK("crate.unlock"),
    PADLOCK_DROP("crate.padlock_drop"),
    OPEN("crate.open"),
    CLOSE("crate.close"),
    LOCKED("crate.locked"),
    ROLL_START("roll.start"),
    ROLL_TICK("roll.tick"),
    ROLL_STOP("roll.stop"),
    REWARD_COMMON("reward.common"),
    REWARD_RARE("reward.rare"),
    REWARD_LEGENDARY("reward.legendary"),
    RECEIVE("reward.receive"),
    WHOOSH("fx.whoosh"),
    FOREST("theme.forest"),
    SPIDER("theme.spider"),
    TOXIC("theme.toxic"),
    SEWER("theme.sewer"),
    PAPER("theme.paper"),
    BOOK("theme.book"),
    FIREWORK("theme.firework"),
    FIREWORK_LAUNCH("theme.firework_launch"),
    GEM_CHARGE("theme.gem_charge"),
    GEM_SHATTER("theme.gem_shatter"),
    GEM_CHIME("theme.gem_chime"),
    GEM_REFORM("theme.gem_reform"),
    CAN_RATTLE("fx.can_rattle"),
    SPRAY("fx.spray"),
    SPLAT("fx.splat"),
    RATCHET("fx.ratchet"),
    CAPSULE_POP("fx.capsule_pop"),
    FOIL("fx.foil"),
    RIP("fx.rip"),
    SLAP("fx.slap"),
    HOLO("theme.holo"),
    CRANE("fx.crane"),
    CLANG("fx.clang"),
    BLOCK("fx.block"),
    HOLOGRAM("theme.hologram"),
    VAULT("theme.vault"),
    BEEP("fx.beep"),
    FLATLINE("fx.flatline"),
    DEFIB_CHARGE("fx.defib_charge"),
    ZAP("fx.zap"),
    PLANE("theme.plane"),
    RADIO("fx.radio"),
    PARACHUTE("fx.parachute"),
    BOLTS("fx.bolts"),
    FULTON("fx.fulton"),
    SCRATCH("fx.scratch"),
    ROLLER("fx.roller"),
    DRUMROLL("theme.drumroll"),
    CANNON("fx.cannon"),
    CHEER("theme.cheer"),
    FANFARE("theme.fanfare"),
    STAMP("fx.stamp"),
    LEVER("fx.lever"),
    COUNTER("fx.counter"),
    CURTAIN("fx.curtain"),
    HEARTBEAT("fx.heartbeat");

    public final String id;

    Snd(String id) {
        this.id = id;
    }
}
