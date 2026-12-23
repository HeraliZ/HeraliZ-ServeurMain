package fr.heralisz.camo.client;

import com.mojang.blaze3d.vertex.VertexConsumer;

/**
 * Relevé de sommets maison (cartes des camos, cadrage des icônes, effets 3D des skins) : pas un tampon de dessin. Eux seuls
 * reçoivent les faces vides des modèles TaCZ (BedrockCubePerFaceRenduMixin). Un vrai tampon ne se reconnaît pas à sa classe :
 * avec Embeddium, le jeu donne un SodiumBufferBuilder, pas un BufferBuilder.
 */
public interface ReleveSommets extends VertexConsumer {
}
