#version 150

// Épave du train au refuge : lumière du monde à sa place, et trois feux qui l'éclairent (places dans le repère du regard), calculés par sommet :
// ses faces font moins d'un bloc et demi.

#moj_import <light.glsl>
#moj_import <fog.glsl>

in vec3 Position;
in vec2 UV0;
in vec4 Color;
in vec3 Normal;

uniform sampler2D Sampler2;

uniform mat4 ModelViewMat;
uniform mat4 ProjMat;
uniform vec3 Light0_Direction;
uniform vec3 Light1_Direction;
uniform vec2 Lumiere;
uniform vec2 LumiereDedans;
uniform vec4 Feu0;                       // place (repère du regard), force
uniform vec4 Feu1;
uniform vec4 Feu2;

out float vertexDistance;
out vec4 vertexColor;
out vec2 texCoord0;
out vec3 lueur;

vec3 feu(vec4 l, vec3 p, vec3 n) {
    vec3 d = l.xyz - p;
    float r2 = dot(d, d);
    return vec3(1.0, 0.44, 0.13) * (l.w * clamp(dot(n, d) * inversesqrt(r2 + 0.01) * 0.78 + 0.22, 0.0, 1.0) / (1.0 + r2 * 0.075));
}

void main() {
    vec4 vue = ModelViewMat * vec4(Position, 1.0);
    gl_Position = ProjMat * vue;
    vertexDistance = length(vue.xyz);
    vec3 n = normalize(mat3(ModelViewMat) * Normal);
    vec2 l = Color.a > 0.75 ? Lumiere : Color.a > 0.25 ? LumiereDedans : vec2(15.0);           // tôle, intérieur, lampe (RameMaille)
    vec4 lm = texture(Sampler2, clamp(l / 16.0, vec2(0.5 / 16.0), vec2(15.5 / 16.0)));         // comme les entités vanilla
    vertexColor = minecraft_mix_light(Light0_Direction, Light1_Direction, n, vec4(Color.rgb, 1.0)) * lm;
    texCoord0 = UV0;
    n = dot(n, vue.xyz) > 0.0 ? -n : n;
    lueur = Color.rgb * (feu(Feu0, vue.xyz, n) + feu(Feu1, vue.xyz, n) + feu(Feu2, vue.xyz, n));
}
