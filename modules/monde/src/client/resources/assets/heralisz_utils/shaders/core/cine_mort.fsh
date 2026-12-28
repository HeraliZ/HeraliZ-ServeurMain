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
    // le sang des vêtements et des visages (rouge franc, presque sans vert) : sombre et sec, comme celui des vitres ; peau, cheveux roux intacts
    float sang = (1.0 - smoothstep(0.32, 0.44, t.g / (t.r + 0.01))) * smoothstep(0.12, 0.30, t.r);
    t.rgb = mix(t.rgb, t.rgb * 0.42 + vec3(0.030, 0.018, 0.016), sang);
    vec3 n = normalize(sens);
    vec3 v = -normalize(place);
    vec3 l = cine_lampes(place, n, 8.0) + cine_ambiance(n, v);
    fragColor = vec4(cine_fin(pow(t.rgb, vec3(2.2)) * l, place, 1.0), 1.0);
}
