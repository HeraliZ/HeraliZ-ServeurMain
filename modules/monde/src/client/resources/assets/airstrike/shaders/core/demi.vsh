#version 150

// Un rectangle de l'écran, donné tel quel (de -1 à 1). Voir fr.heraliz.airstrike.client.gpu.DemiEcran.

in vec3 Position;

void main() {
    gl_Position = vec4(Position.xy, 0.0, 1.0);
}
