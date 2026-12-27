shader_type spatial;
render_mode blend_mix, depth_draw_opaque, cull_back;

uniform sampler2D albedo_tex : source_color, filter_linear_mipmap;
uniform vec4 base_tint : source_color = vec4(1.0);
uniform float roughness_val : hint_range(0.0, 1.0) = 0.58;
uniform float rim_intensity : hint_range(0.0, 1.5) = 0.42;
uniform vec4 rim_color : source_color = vec4(0.576, 0.773, 0.992, 1.0);

void fragment() {
    ALBEDO = texture(albedo_tex, UV).rgb * base_tint.rgb;
    ROUGHNESS = roughness_val;
    float rim = pow(1.0 - max(0.0, dot(NORMAL, VIEW)), 3.0);
    EMISSION = rim_color.rgb * rim * rim_intensity * 0.32;
}