#version 150

// Les zombies de la cinématique : un maillage en blocs dans la mémoire de la carte graphique, chaque pièce portée par son os.

in vec3 Position;
in vec4 Color;
in vec2 UV0;
in ivec2 UV1;                            // l'os
in vec3 Normal;

uniform mat4 ModelViewMat;
uniform mat4 ProjMat;
uniform mat4 Os[8];                      // place de chaque os, comptée depuis la caméra (axes du monde)

out vec3 place;
out vec4 couleur;
out vec2 image;
out vec3 sens;

void main() {
    vec4 p = Os[UV1.x] * vec4(Position, 1.0);
    place = p.xyz;
    couleur = Color;
    image = UV0;
    sens = mat3(Os[UV1.x]) * Normal;
    gl_Position = ProjMat * ModelViewMat * p;
}
