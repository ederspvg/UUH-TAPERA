shader_type spatial;
render_mode cull_back, depth_draw_opaque;

uniform sampler2D albedo_tex : source_color, filter_linear_mipmap;
uniform vec4 tint_color : source_color = vec4(1.0);
uniform vec4 shadow_tint : source_color = vec4(0.015, 0.015, 0.025, 1.0);
uniform vec4 rim_color : source_color = vec4(0.08, 0.90, 0.78, 1.0);
uniform float rim_power : hint_range(1.0, 8.0) = 3.8;
uniform float rim_strength : hint_range(0.0, 1.5) = 0.42;
uniform float shade_threshold : hint_range(-0.5, 0.5) = 0.06;

void fragment() {
    vec4 tex = texture(albedo_tex, UV);
    ALBEDO = tex.rgb * tint_color.rgb;
}

void light() {
    float ndl = dot(NORMAL, LIGHT);
    float band1 = smoothstep(shade_threshold - 0.03, shade_threshold + 0.03, ndl * ATTENUATION);
    float band2 = smoothstep(0.55, 0.62, ndl * ATTENUATION) * 0.22;
    vec3 lit = mix(shadow_tint.rgb, ALBEDO * (0.88 + band2), band1);
    float fresnel = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), rim_power);
    DIFFUSE_LIGHT += lit * LIGHT_COLOR + rim_color.rgb * fresnel * rim_strength * ATTENUATION;
}
