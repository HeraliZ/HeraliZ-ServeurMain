#version 150

// Le cargo : images trouées, inscriptions, vitres, et le navire vu de si loin que sa partie sous l'eau doit être coupée. Peu de surface : dessiné après le reste.

in vec3 Position;
in vec4 Color;
in vec2 UV0;
in ivec2 UV2;
in vec3 Normal;

uniform mat4 ModelViewMat;
uniform mat4 ProjMat;
uniform vec4 Place;      // milieu du navire depuis l'oeil (x, y, z), réduction au loin
uniform vec2 Cap;        // cosinus, sinus
uniform vec2 Eclairage;  // un demi-point de l'image d'éclairage
uniform vec3 Brume;      // début, 1 / épaisseur, force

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
    teinte = vec4(Color.rgb * 1.35, clamp((length(depuisOeil) - Brume.x) * Brume.y, 0.0, 1.0) * Brume.z);
    uv = UV0;
    uvLumiere = vec2(UV2) * Eclairage;
    normale = tourner(Normal);
    hauteur = Position.y;
}
