#version 150

// Les morts de la cinématique : un maillage dans la mémoire de la carte graphique, plié par ses os (deux par sommet).

in vec3 Position;
in vec4 Color;
in vec2 UV0;
in ivec2 UV1;                            // les deux os
in ivec2 UV2;                            // part du premier (0 à 255)
in vec3 Normal;

uniform mat4 ModelViewMat;
uniform mat4 ProjMat;
uniform mat4 Os[19];                     // place de chaque os, comptée depuis la caméra (axes du monde)

out vec3 place;
out vec4 couleur;
out vec2 image;
out mat3 tour;
out vec3 lisse;

void main() {
    float k = float(UV2.x) / 255.0;
    mat4 m = Os[UV1.x] * k + Os[UV1.y] * (1.0 - k);
    vec4 p = m * vec4(Position, 1.0);
    place = p.xyz;
    couleur = Color;
    image = UV0;
    tour = mat3(m);
    lisse = tour * Normal;
    gl_Position = ProjMat * ModelViewMat * p;
}
