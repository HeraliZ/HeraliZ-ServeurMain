package fr.heraliz.noyau.client.mixin;

import com.mojang.blaze3d.vertex.BufferBuilder;
import java.nio.ByteBuffer;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.gen.Accessor;
import org.spongepowered.asm.mixin.gen.Invoker;

/** Écriture directe dans un tampon de Minecraft ({@code EnvoisGroupes.place}). */
@Mixin(BufferBuilder.class)
public interface TamponAcces {
    @Accessor("buffer")
    ByteBuffer heraliz$octets();

    @Accessor("nextElementByte")
    int heraliz$suite();

    @Accessor("nextElementByte")
    void heraliz$suite(int octet);

    @Accessor("vertices")
    int heraliz$sommets();

    @Accessor("vertices")
    void heraliz$sommets(int nombre);

    @Invoker("ensureCapacity")
    void heraliz$agrandir(int octets);
}
