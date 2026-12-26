#version 150

// Appareils volants, épaves et munitions (tampons de la carte graphique, une matrice par pièce) : la lumière du monde à leur place
// (uniforme Lumiere : bloc, ciel de 0 à 15) est lue une fois par sommet, tout le relief se calcule au point.

#moj_import <fog.glsl>

in vec3 Position;
in vec2 UV0;
in vec4 Color;
in vec3 Normal;

uniform sampler2D Sampler2;

uniform mat4 ModelViewMat;
uniform mat4 ProjMat;
uniform vec2 Lumiere;

out vec3 vue;
out vec3 normale;
out vec2 texCoord0;
out vec4 teinte;
out float distanceVue;

void main() {
    vec4 p = ModelViewMat * vec4(Position, 1.0);
    gl_Position = ProjMat * p;
    vue = p.xyz;
    distanceVue = length(p.xyz);
    normale = mat3(ModelViewMat) * Normal;
    teinte = Color * texture(Sampler2, clamp(Lumiere / 16.0, vec2(0.5 / 16.0), vec2(15.5 / 16.0)));
    texCoord0 = UV0;
}
