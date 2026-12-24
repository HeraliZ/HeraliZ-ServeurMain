#version 150
// Acier d'origine (Kukri, Katana) : même éclairage que l'« entity cutout » de Minecraft ; l'œil et la normale servent au reflet.
#moj_import <light.glsl>
#moj_import <fog.glsl>
in vec3 Position;
in vec4 Color;
in vec2 UV0;
in ivec2 UV1;
in ivec2 UV2;
in vec3 Normal;
uniform sampler2D Sampler1;
uniform sampler2D Sampler2;
uniform mat4 ModelViewMat;
uniform mat4 ProjMat;
uniform mat3 IViewRotMat;
uniform int FogShape;
uniform vec3 Light0_Direction;
uniform vec3 Light1_Direction;
out float distanceBrume;
out vec4 ombrage;
flat out vec3 lumiere;
flat out vec4 voile;
out vec2 texCoord0;
out vec3 oeil;
flat out vec3 normale;
void main() {
    vec4 p = ModelViewMat * vec4(Position, 1.0);
    gl_Position = ProjMat * p;
    distanceBrume = fog_distance(ModelViewMat, IViewRotMat * Position, FogShape);
    ombrage = minecraft_mix_light(Light0_Direction, Light1_Direction, Normal, Color);
    lumiere = texelFetch(Sampler2, UV2 / 16, 0).rgb;
    voile = texelFetch(Sampler1, UV1, 0);
    texCoord0 = UV0;
    oeil = IViewRotMat * p.xyz;
    normale = IViewRotMat * normalize(mat3(ModelViewMat) * Normal);
}
