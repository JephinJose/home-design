"""Blender side of the roof textures: picture based materials for the clay tiles, the metal sheet and the white roof coat, with the pictures packed into the .blend. Used by build_blend.py and swap_parts.py.
hook(ns) teaches the helpers of model/update_blend.py the new material names and gives those parts a texture map."""
import bpy, json, os
T = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'textures'); KEYS = dict(rtile=('Clay roof tile', (.42, .12, .055), .004), ctile=('Clay ceiling tile', (.46, .15, .07), .003), gsheet=('Roof sheet, grey', (.065, .084, .107), .0025), coat=('Roof coat, white', (.86, .85, .81), .0015), gtile=('A roof tile', (.42, .12, .055), .004), gfloor=('Grey marble floor', (.30, .31, .30), .0004))
def material(k):
    name, c, depth = KEYS[k]; m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.diffuse_color = (*[x ** .75 for x in c], 1); m.roughness = .5
    if m.node_tree is None: m.use_nodes = True
    nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); I = []
    for i, (f, cs) in enumerate(((k + '_colour.jpg', 'sRGB'), (k + '_data.jpg', 'Non-Color'))):
        im = bpy.data.images.load(os.path.join(T, f)); im.name = name + (' colour' if i == 0 else ' surface'); im.colorspace_settings.name = cs; im.pack(); n = nt.nodes.new('ShaderNodeTexImage'); n.image = im; n.extension = 'EXTEND'; n.location = (-900, 300 - 350 * i); I.append(n)
    sp = nt.nodes.new('ShaderNodeSeparateColor'); sp.location = (-560, -50); bp = nt.nodes.new('ShaderNodeBump'); bp.location = (-300, -200); bp.inputs['Strength'].default_value = .5; bp.inputs['Distance'].default_value = depth * 2
    nt.links.new(I[0].outputs['Color'], b.inputs['Base Color']); nt.links.new(I[1].outputs['Color'], sp.inputs[0]); nt.links.new(sp.outputs[0], b.inputs['Roughness']); nt.links.new(sp.outputs[1], bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal']); nt.nodes.active = I[0]
    return m
def hook(ns):
    import colours; lin = lambda c: tuple((q / 255) ** 2.2 for q in c); ns['P'].update({k: (lin(c), r) for k, (c, r) in colours.MAT.items()})
    A = json.load(open(os.path.join(T, 'areas.json'))); mat, part = ns['mat'], ns['part']
    def part_(o):
        ob = part(o)
        if o['m'] in KEYS:
            x0, y0, x1, y1 = A[o['m']]; me = ob.data; uv = me.uv_layers.new(name='Roof from above')
            for l in me.loops: p = me.vertices[l.vertex_index].co; uv.data[l.index].uv = ((p.x - x0) / (x1 - x0), 1 - (-p.y - y0) / (y1 - y0))
        return ob
    ns['mat'] = lambda k: material(k) if k in KEYS else mat(k); ns['part'] = part_
