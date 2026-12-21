shader_type spatial;
render_mode cull_front, unshaded, depth_draw_opaque;

uniform float outline_thickness : hint_range(0.0, 0.05) = 0.015;
uniform vec4 outline_color : source_color = vec4(0.04, 0.04, 0.06, 1.0);

void vertex() {
    VERTEX += NORMAL * outline_thickness;
}

void fragment() {
    ALBEDO = outline_color.rgb;
}
