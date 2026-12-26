#version 150

// Le cargo, tout ce qui est plein (tampons du GPU, une seule matrice pour tout le navire). Place, cap et brume sont calculés ici, une fois par sommet.

in vec3 Position;
in vec4 Color;
in vec2 UV0;
in ivec2 UV2;

uniform mat4 ModelViewMat;
uniform mat4 ProjMat;
uniform vec4 Place;      // milieu du navire depuis l'oeil (x, y, z), réduction au loin
uniform vec2 Cap;        // cosinus, sinus
uniform vec2 Eclairage;  // un demi-point de l'image d'éclairage
uniform vec3 Brume;      // début, 1 / épaisseur, force

out vec4 teinte;         // couleur, brume
out vec2 uv;
out vec2 uvLumiere;

void main() {
    vec3 p = vec3(Position.x * Cap.x - Position.z * Cap.y, Position.y, Position.x * Cap.y + Position.z * Cap.x) + Place.xyz;
    gl_Position = ProjMat * ModelViewMat * vec4(p * Place.w, 1.0);
    teinte = vec4(Color.rgb * 1.35, clamp((length(p) - Brume.x) * Brume.y, 0.0, 1.0) * Brume.z);
    uv = UV0;
    uvLumiere = vec2(UV2) * Eclairage;
}
