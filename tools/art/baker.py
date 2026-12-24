"""Orthographic / UV channel baking through Cycles using emission-only materials."""
import bpy, numpy as np, os, tempfile
CH = {}
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = 'CYCLES'; c = sc.cycles; c.device = 'CPU'; c.samples = 16; c.use_denoising = False; c.max_bounces = 0; c.use_adaptive_sampling = False; c.pixel_filter_type = 'BLACKMAN_HARRIS'; c.filter_width = 1.2
    sc.render.film_transparent = False; sc.view_settings.view_transform = 'Raw'; sc.display_settings.display_device = 'sRGB'; sc.render.image_settings.file_format = 'OPEN_EXR'; sc.render.image_settings.color_depth = '32'; sc.render.threads_mode = 'AUTO'; CH.clear()
    w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0, 0, 0, 1)
    make_group(); return sc
def make_group():
    """Channel switch: 0 albedo, 1 view normal, 2 AO/rough/mask, 3 extra."""
    g = bpy.data.node_groups.new('CHAN', 'ShaderNodeTree'); it = g.interface
    for n, t in (('Albedo', 'NodeSocketColor'), ('Rough', 'NodeSocketFloat'), ('Mask', 'NodeSocketFloat'), ('Normal', 'NodeSocketVector'), ('Extra', 'NodeSocketColor')): it.new_socket(n, in_out='INPUT', socket_type=t)
    it.new_socket('Out', in_out='OUTPUT', socket_type='NodeSocketShader'); N = g.nodes; K = g.links; gi = N.new('NodeGroupInput'); go = N.new('NodeGroupOutput')
    sel = N.new('ShaderNodeValue'); sel.name = 'SEL'; ao = N.new('ShaderNodeAmbientOcclusion'); ao.samples = 24; ao.name = 'AO'; ao.inputs['Distance'].default_value = 0.35
    cmb = N.new('ShaderNodeCombineColor'); K.new(ao.outputs['AO'], cmb.inputs[0]); K.new(gi.outputs['Rough'], cmb.inputs[1]); K.new(gi.outputs['Mask'], cmb.inputs[2])
    vm = N.new('ShaderNodeVectorMath'); vm.operation = 'MULTIPLY_ADD'; vm.name = 'NRM'; vm.inputs[1].default_value = (0.5, 0.5, 0.5); vm.inputs[2].default_value = (0.5, 0.5, 0.5); K.new(gi.outputs['Normal'], vm.inputs[0])
    prev = gi.outputs['Albedo']
    for i, src in ((1, vm.outputs[0]), (2, cmb.outputs[0]), (3, gi.outputs['Extra'])):
        m = N.new('ShaderNodeMix'); m.data_type = 'RGBA'; c = N.new('ShaderNodeMath'); c.operation = 'COMPARE'; c.inputs[1].default_value = i; c.inputs[2].default_value = 0.1; K.new(sel.outputs[0], c.inputs[0]); K.new(c.outputs[0], m.inputs[0]); K.new(prev, m.inputs[6]); K.new(src, m.inputs[7]); prev = m.outputs[2]
    em = N.new('ShaderNodeEmission'); K.new(prev, em.inputs[0]); K.new(em.outputs[0], go.inputs[0]); CH['g'] = g; return g
def channel(i): CH['g'].nodes['SEL'].outputs[0].default_value = i
def ao_dist(d, inside=False): CH['g'].nodes['AO'].inputs['Distance'].default_value = d
def material(name='M', build=None):
    """Material reading the Mesh face attributes; `build(nodes, links, albedo, rough) -> (albedo, rough, normal)` may refine it."""
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; K = m.node_tree.links; N.clear(); out = N.new('ShaderNodeOutputMaterial'); g = N.new('ShaderNodeGroup'); g.node_tree = CH['g']; K.new(g.outputs[0], out.inputs[0])
    a = N.new('ShaderNodeAttribute'); a.attribute_name = 'Col'; p = N.new('ShaderNodeAttribute'); p.attribute_name = 'Prm'; s = N.new('ShaderNodeSeparateColor'); K.new(p.outputs['Color'], s.inputs[0]); geo = N.new('ShaderNodeNewGeometry')
    alb, rgh, nrm = a.outputs['Color'], s.outputs[0], geo.outputs['Normal']
    if build: alb, rgh, nrm = build(N, K, alb, rgh, nrm, s)
    K.new(alb, g.inputs['Albedo']); K.new(rgh, g.inputs['Rough']); K.new(p.outputs['Alpha'], g.inputs['Mask']); K.new(nrm, g.inputs['Normal']); K.new(p.outputs['Color'], g.inputs['Extra']); return m
def ortho(w, h, res, y=-20):
    """Camera looking along +Y at the XZ rectangle [0,w]x[0,h]."""
    sc = bpy.context.scene; cam = bpy.data.cameras.new('C'); cam.type = 'ORTHO'; ob = bpy.data.objects.new('C', cam); sc.collection.objects.link(ob); ob.location = (w / 2, y, h / 2); ob.rotation_euler = (np.pi / 2, 0, 0); cam.ortho_scale = max(w, h); cam.clip_end = 100; sc.camera = ob
    r = sc.render; r.resolution_x, r.resolution_y = res if isinstance(res, tuple) else (res, res); r.resolution_percentage = 100
    # non-square tiles are stretched to the square texture through pixel aspect
    asp = (w / r.resolution_x) / (h / r.resolution_y); r.pixel_aspect_x = max(asp, 1e-3) if asp >= 1 else 1; r.pixel_aspect_y = 1 if asp >= 1 else 1 / asp
    cam.sensor_fit = 'HORIZONTAL'; cam.ortho_scale = w; return ob
def shoot(samples=16):
    sc = bpy.context.scene; sc.cycles.samples = samples; f = os.path.join(tempfile.gettempdir(), 'bk_%d.exr' % os.getpid()); sc.render.filepath = f; bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(f); a = np.empty(len(im.pixels), 'f'); im.pixels.foreach_get(a); a = a.reshape(im.size[1], im.size[0], 4)[::-1].copy(); bpy.data.images.remove(im); os.remove(f); return a[..., :3]
