package fr.heraliz.evenements.client.cargo;

import fr.heraliz.evenements.cargo.CargoMod;
import fr.heraliz.evenements.cargo.Coque;
import fr.heraliz.evenements.cargo.Trajet;
import net.minecraft.client.resources.sounds.AbstractTickableSoundInstance;
import net.minecraft.client.resources.sounds.SoundInstance;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;

/** Les machines du cargo : une boucle qui le suit, plus forte et plus aiguë quand il avance, au ralenti à l'ancre. */
final class CargoSons extends AbstractTickableSoundInstance {
    private boolean fin;

    CargoSons() {
        super(CargoMod.MACHINES.get(), SoundSource.AMBIENT, SoundInstance.createUnseededRandom());
        looping = true;
        delay = 0;
        volume = .01f;
        placer();
    }

    void fin() {
        fin = true;
    }

    private void placer() {
        Trajet.Place p = CargoClient.place();
        double c = Math.cos(Math.toRadians(p.cap)), s = Math.sin(Math.toRadians(p.cap));
        x = p.x - c * 36;                                             // les machines sont à l'arrière, sous le château
        z = p.z - s * 36;
        y = Coque.NIVEAU + 1;
        float v = (float) Math.min(1, p.vitesse / .3);
        volume = Mth.lerp(.05f, volume, fin ? 0 : .45f + .55f * v);
        pitch = .82f + .22f * v;
    }

    @Override
    public boolean canStartSilent() {
        return true;
    }

    @Override
    public void tick() {
        placer();
        if (fin && volume < .02f) stop();
    }
}
