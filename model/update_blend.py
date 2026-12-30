"""Puts house_geometry.json and site_geometry.json into the Blender file.

Headless:  blender --background --python model/update_blend.py -- [in.blend] [out.blend]
In Blender: open the file, then run this script from the Text editor. It replaces parts in place and does not save.
Objects not listed in the JSON files are left alone.
"""
import bpy, bmesh, json, math, os, sys
from mathutils import Vector, Matrix
D = os.path.dirname(os.path.abspath(__file__))
DEFAULT = os.path.normpath(os.path.join(D, '..', 'blender', 'Jose_Varghese_House_as_built.blend'))
rd = lambda f: json.load(open(os.path.join(D, f)))
COL = {'glass':(.45,.62,.68,1)}

def glass():
    m = bpy.data.materials.get('House glass')
    if m: return m
    m = bpy.data.materials.new('House glass')
    if m.node_tree is None: m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = COL['glass']; b.inputs['Roughness'].default_value = .05
    b.inputs['Transmission Weight'].default_value = .85; b.inputs['Alpha'].default_value = .35; m.diffuse_color = (.45,.62,.68,.35); return m

P = {'wall':((.80,.80,.78),.75),'navy':((.012,.018,.035),.6),'beige':((.50,.45,.30),.7),'teak':((.30,.115,.035),.4),'dark':((.035,.018,.016),.45),'blue':((.012,.06,.17),.45),
 'marble':((.36,.40,.41),.22),'granite':((.015,.018,.018),.15),'tile':((.55,.52,.46),.3),'paver':((.42,.37,.32),.85),'rail':((.05,.028,.024),.4),'sheet':((.09,.11,.13),.4),'tank':((.62,.60,.50),.5),'pipe':((.62,.62,.60),.5),
 'meter':((.55,.50,.33),.6),'chrome':((.6,.6,.6),.25),'lamp':((1,.78,.45),.5),'lampoff':((.75,.78,.76),.2),'gravel':((.17,.17,.165),.9),'earth':((.22,.085,.035),.95),'brick':((.25,.05,.03),.85),
 'grass':((.10,.17,.035),.95),'land':((.085,.11,.035),.95),'road':((.055,.055,.06),.9),'block':((.45,.45,.46),.8),'line':((.9,.9,.86),.6),'leaf':((.045,.12,.02),.6),'leaf2':((.075,.15,.025),.6),'bark':((.075,.05,.035),.95),
 'step':((.30,.29,.27),.85),'steel':((.03,.03,.035),.4),'wood':((.24,.11,.045),.45),'plinth':((.20,.20,.20),.85),'tread':((.10,.062,.055),.5),'ceramic':((.85,.85,.85),.12),'pebble':((.80,.80,.78),.5),'redwood':((.13,.022,.012),.35)}
def mat(k):
    if k == 'glass': return glass()
    m = bpy.data.materials.get('Real ' + k)
    if m: return m
    (c, r) = P[k]; m = bpy.data.materials.new('Real ' + k); m.diffuse_color = (*[x ** .75 for x in c], 1); m.roughness = r
    if m.node_tree is None: m.use_nodes = True
    nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = r
    if k == 'chrome': b.inputs['Metallic'].default_value = 1
    if k == 'lamp': b.inputs['Emission Color'].default_value = (*c, 1); b.inputs['Emission Strength'].default_value = 6
    tex = {'gravel':(22,.75,'V'),'earth':(1.6,.45,'N'),'grass':(9,.55,'N'),'land':(3,.5,'N'),'marble':(3.2,.35,'N'),'teak':(5,.25,'N'),'wall':(1.2,.03,'N'),'leaf':(1.5,.35,'N'),'leaf2':(1.5,.35,'N')}.get(k)
    if tex:
        s, a, kind = tex; n = nt.nodes.new('ShaderNodeTexVoronoi' if kind == 'V' else 'ShaderNodeTexNoise'); n.inputs['Scale'].default_value = s
        if kind == 'N': n.inputs['Detail'].default_value = 8
        g = nt.nodes.new('ShaderNodeNewGeometry'); q = nt.nodes.new('ShaderNodeValToRGB'); e = q.color_ramp.elements
        if kind == 'N': e[0].position, e[1].position = .3, .7
        e[0].color = (*[x * (1 - a) for x in c], 1); e[1].color = (*[min(1, x * (1 + a)) for x in c], 1)
        nt.links.new(g.outputs['Position'], n.inputs['Vector'])
        o = n.outputs.get('Color') if kind == 'V' else next(x for x in n.outputs if x.type == 'VALUE'); nt.links.new(o, q.inputs[0]); nt.links.new(q.outputs[0], b.inputs['Base Color'])
        if k in ('gravel', 'earth', 'grass'):
            bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .6; bp.inputs['Distance'].default_value = .03
            h = next(x for x in n.outputs if x.type == 'VALUE'); nt.links.new(h, bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal'])
    return m

def collection(n):
    c = bpy.data.collections.get(n)
    if not c: c = bpy.data.collections.new(n)
    if c.name not in bpy.context.scene.collection.children: bpy.context.scene.collection.children.link(c)
    return c

def part(o):
    me = bpy.data.meshes.new(o['n']); me.from_pydata([Vector(v) for v in o['v']], [], o['f'])
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.0005)
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(.5), verts=bm.verts, edges=bm.edges)
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(o['n'], me); me.materials.append(mat(o['m'])); collection(o['c']).objects.link(ob); return ob

def add(o):
    old = bpy.data.objects.get(o['n'])
    if old: bpy.data.objects.remove(old, do_unlink=True)
    c = collection(o['c'])
    if 'text' in o:
        cu = bpy.data.curves.new(o['n'], 'FONT'); cu.body = o['text']; cu.size = o['size']; cu.align_x = cu.align_y = 'CENTER'
        ob = bpy.data.objects.new(o['n'], cu); ob.location = o['at']; ob.rotation_euler = (0, 0, math.radians(o['rot'])); cu.materials.append(mat(o['m'])); c.objects.link(ob)
    else: part(o)

def photo_cameras():
    for c in rd('photo_cameras.json'):
        o = bpy.data.objects.get(c['n'])
        if o is None:
            o = bpy.data.objects.new(c['n'], bpy.data.cameras.new(c['n'])); collection('06 Cameras and light').objects.link(o)
        d = o.data; d.sensor_width = d.sensor_height = 36; d.sensor_fit = 'AUTO'; d.clip_end = 500; d.lens = c['lens']; o.matrix_world = Matrix(c['m'])

def main(save_to=None):
    parts = rd('house_geometry.json') + rd('site_geometry.json')
    for o in parts: add(o)
    photo_cameras()
    for me in list(bpy.data.meshes):
        if me.users == 0: bpy.data.meshes.remove(me)
    for o in bpy.data.objects: o.select_set(False)
    if save_to: bpy.ops.wm.save_as_mainfile(filepath=save_to)
    print(len(parts), 'parts updated,', len(bpy.data.objects), 'objects in file', save_to or '(not saved)')

if bpy.app.background:
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    src = os.path.abspath(argv[0]) if argv else DEFAULT; dst = os.path.abspath(argv[1]) if len(argv) > 1 else src
    bpy.ops.wm.open_mainfile(filepath=src); main(dst)
else: main()
