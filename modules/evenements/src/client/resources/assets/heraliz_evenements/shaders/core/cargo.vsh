#version 150

// Le cargo (tampons du GPU, une seule matrice pour tout le navire). Place et cap en uniformes ; la lumière vient d'une image à part (UV2, en demi-points).

in vec3 Position;
in vec4 Color;
in vec2 UV0;
in ivec2 UV2;
in vec3 Normal;

uniform mat4 ModelViewMat;
uniform mat4 ProjMat;
uniform vec4 Place;      // milieu du navire depuis l'oeil (x, y, z), réduction au loin
uniform vec2 Cap;        // cosinus, sinus
uniform vec2 Eclairage;  // taille de l'image d'éclairage

out vec3 depuisOeil;
out vec4 teinte;
out vec2 uv;
out vec2 uvLumiere;
out vec3 normale;
out float hauteur;

vec3 tourner(vec3 p) {
    return vec3(p.x * Cap.x - p.z * Cap.y, p.y, p.x * Cap.y + p.z * Cap.x);
}

void main() {
    depuisOeil = tourner(Position) + Place.xyz;
    gl_Position = ProjMat * ModelViewMat * vec4(depuisOeil * Place.w, 1.0);
    teinte = Color;
    uv = UV0;
    uvLumiere = vec2(UV2) * 0.5 / Eclairage;
    normale = tourner(Normal);
    hauteur = Position.y;
}
