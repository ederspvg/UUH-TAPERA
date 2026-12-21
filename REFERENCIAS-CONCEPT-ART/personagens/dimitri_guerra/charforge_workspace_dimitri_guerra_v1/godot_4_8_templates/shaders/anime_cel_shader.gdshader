shader_type spatial;
render_mode blend_mix, depth_draw_opaque, cull_back;

uniform sampler2D albedo_tex : source_color, filter_linear_mipmap;
uniform vec4 base_tint : source_color = vec4(1.0);
uniform vec4 shadow_tint : source_color = vec4(0.486, 0.345, 0.478, 1.0);
uniform vec4 rim_color : source_color = vec4(1.0, 0.945, 0.839, 1.0);
uniform float rim_intensity : hint_range(0.0, 1.5) = 0.45;
uniform float specular_strength : hint_range(0.0, 1.0) = 0.55;

void fragment() {
    ALBEDO = texture(albedo_tex, UV).rgb * base_tint.rgb;
}

void light() {
    float ndotl = dot(NORMAL, LIGHT);
    float cel = smoothstep(0.05, 0.11, ndotl) * ATTENUATION;
    float warm_edge = smoothstep(-0.04, 0.08, ndotl) * (1.0 - smoothstep(0.08, 0.22, ndotl));
    vec3 col = mix(ALBEDO * shadow_tint.rgb, ALBEDO * LIGHT_COLOR, cel);
    col += vec3(0.24, 0.08, 0.06) * warm_edge * 0.35;

    vec3 H = normalize(LIGHT + VIEW);
    float spec = smoothstep(0.55, 0.62, pow(max(0.0, dot(NORMAL, H)), 28.0));
    DIFFUSE_LIGHT += col;
    SPECULAR_LIGHT += LIGHT_COLOR * spec * specular_strength * 0.45;
}