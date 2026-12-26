#version 150

#moj_import <heralisz_utils:cine.glsl>

uniform sampler2D Sampler0;              // couleur, ombres comprises
uniform sampler2D Sampler1;              // normales de la sculpture (repère du corps au repos) ; alpha : brillance
uniform vec4 ColorModulator;
uniform float Mouille;

in vec3 place;
in vec4 couleur;
in vec2 image;
in mat3 tour;
in vec3 lisse;

out vec4 fragColor;

void main() {
    vec4 t = texture(Sampler0, image) * couleur * ColorModulator;
    vec4 q = texture(Sampler1, image);
    vec3 n = normalize(tour * (q.xyz * 2.0 - 1.0) + lisse * 0.05);
    vec3 v = -normalize(place);
    vec3 reflet;
    float b = q.a * Mouille;
    vec3 l = cine_lampes(place, n, v, b, 8.0, reflet) + cine_ambiance(n, v);
    fragColor = vec4(cine_fin(pow(t.rgb, vec3(2.2)) * l + reflet, place, 1.0), t.a);
}
