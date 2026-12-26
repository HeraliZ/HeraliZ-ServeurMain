#version 150

#moj_import <heralisz_utils:cine.glsl>

uniform sampler2D Sampler0;
uniform vec4 ColorModulator;

in vec3 place;
in vec4 couleur;
in vec2 image;
in vec3 sens;

out vec4 fragColor;

void main() {
    vec4 t = texture(Sampler0, image) * couleur * ColorModulator;
    if (t.a < 0.5) {
        discard;
    }
    vec3 n = normalize(sens);
    vec3 v = -normalize(place);
    vec3 l = cine_lampes(place, n, 8.0) + cine_ambiance(n, v);
    fragColor = vec4(cine_fin(pow(t.rgb, vec3(2.2)) * l, place, 1.0), 1.0);
}
