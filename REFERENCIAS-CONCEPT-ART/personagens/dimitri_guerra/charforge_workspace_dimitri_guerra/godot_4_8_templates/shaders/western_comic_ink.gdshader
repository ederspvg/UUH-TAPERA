shader_type spatial;
render_mode blend_mix, depth_draw_opaque, cull_back;

uniform sampler2D albedo_tex : source_color, filter_linear_mipmap;
uniform vec4 base_tint : source_color = vec4(1.0);
uniform vec4 shadow_tint : source_color = vec4(0.145, 0.169, 0.282, 1.0);
uniform float halftone_scale : hint_range(10.0, 90.0) = 42.0;
uniform float bands : hint_range(2.0, 5.0, 1.0) = 3.0;

void fragment() {
    ALBEDO = texture(albedo_tex, UV).rgb * base_tint.rgb;
}

void light() {
    float ndotl = (dot(NORMAL, LIGHT) * 0.5 + 0.5) * ATTENUATION;
    float band = floor(ndotl * bands) / max(1.0, bands - 1.0);
    vec2 grid = fract(SCREEN_UV * vec2(halftone_scale * 1.5, halftone_scale)) - 0.5;
    float dot_r = mix(0.42, 0.05, clamp(ndotl * 1.3, 0.0, 1.0));
    float halftone = step(length(grid), dot_r) * (1.0 - smoothstep(0.35, 0.65, ndotl));
    vec3 col = mix(ALBEDO * shadow_tint.rgb * 1.35, ALBEDO * LIGHT_COLOR, band);
    DIFFUSE_LIGHT += mix(col, vec3(0.04, 0.04, 0.07), halftone * 0.55);
}