uniform sampler2DArray ta : source_color, filter_linear_mipmap, repeat_disable;
uniform sampler2DArray tb : filter_linear_mipmap, repeat_disable;
instance uniform vec4 i_skin : source_color = vec4(0.62, 0.42, 0.31, 1.0);
instance uniform vec4 i_hair : source_color = vec4(0.09, 0.06, 0.04, 1.0);
instance uniform vec4 i_top : source_color = vec4(0.5, 0.5, 0.5, 1.0);
instance uniform vec4 i_bot : source_color = vec4(0.5, 0.5, 0.5, 1.0);
instance uniform vec4 i_ext : source_color = vec4(0.5, 0.5, 0.5, 1.0);
instance uniform vec4 i_fx = vec4(0.0);       // wet, blood, burnt, flash
varying flat vec3 tint; varying flat float layer; varying flat float kind; varying flat float slot; varying vec3 wp; varying float ao; varying vec3 vc; varying vec3 rest;
#define PERSON_VERTEX float _a = floor(UV2.x + 0.5); layer = floor(_a / 8.0); slot = _a - layer * 8.0; kind = floor(UV2.y + 0.5); ao = COLOR.a; vc = COLOR.rgb * COLOR.rgb; wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; rest = VERTEX; tint = slot < 0.5 ? vec3(1.0) : (slot < 1.5 ? i_skin.rgb : (slot < 2.5 ? i_hair.rgb : (slot < 3.5 ? i_top.rgb : (slot < 4.5 ? i_bot.rgb : i_ext.rgb))));
