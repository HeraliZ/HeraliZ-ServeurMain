#version 150

// Décor et train de la cinématique : Place met le modèle à sa place comptée depuis la caméra (axes du monde), ModelViewMat tourne le regard.

in vec3 Position;
in vec2 UV0;
in vec4 Color;
in vec3 Normal;

uniform mat4 ModelViewMat;
uniform mat4 ProjMat;
uniform mat4 Place;

out vec3 place;
out vec4 couleur;
out vec2 image;

void main() {
    vec4 p = Place * vec4(Position, 1.0);
    place = p.xyz;
    couleur = Color;
    image = UV0;
    gl_Position = ProjMat * ModelViewMat * p;
}
