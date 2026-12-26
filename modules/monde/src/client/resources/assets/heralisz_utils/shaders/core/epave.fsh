#version 150

#moj_import <fog.glsl>

uniform sampler2D Sampler0;

uniform vec4 ColorModulator;
uniform float FogStart;
uniform float FogEnd;
uniform vec4 FogColor;

in float vertexDistance;
in vec4 vertexColor;
in vec2 texCoord0;
in vec3 lueur;

out vec4 fragColor;

void main() {
    vec4 t = texture(Sampler0, texCoord0) * ColorModulator;
    vec4 color = t * vertexColor;
    if (color.a < 0.05) {
        discard;
    }
    color.rgb += t.rgb * lueur;
    fragColor = linear_fog(color, vertexDistance, FogStart, FogEnd, FogColor);
}
