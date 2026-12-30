"""Makes one phase Blender file from a copy of the as-built one. The as-built file is only read, never saved.
Run: /Applications/Blender.app/Contents/MacOS/Blender --background --python first_floor/build_blend.py -- 1|2|3
"""
import bpy, json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
SRC = os.path.join(ROOT, 'blender', 'Jose_Varghese_House_as_built.blend'); PH = int(sys.argv[-1])      # 1, 2 or 3: the house at the end of that phase, later phases in hidden collections
DST = os.path.join(ROOT, 'blender', f'Jose_Varghese_House_phase_{PH}.blend')
bpy.ops.wm.open_mainfile(filepath=SRC, load_ui=False)
up = os.path.join(ROOT, 'model', 'update_blend.py'); ns = {'__file__': up, '__name__': 'update_blend'}
exec(open(up).read().split('if bpy.app.background:')[0], ns)      # only its helpers: its own main() would save over the as-built file
ns['P'].update(laterite=((.36, .115, .05), .9), clay=((.40, .085, .035), .85), warm=((.55, .36, .19), .8), cement=((.33, .335, .33), .45))
sys.path.insert(0, HERE); import roof_material; roof_material.hook(ns)
if os.path.exists(DST): raise SystemExit('FF stopped: ' + DST + ' exists and may hold hand edits. Rename or remove it first.')
d = json.load(open(os.path.join(HERE, f'phase{PH}_geometry.json')))
for n in d['remove']: bpy.data.objects.remove(bpy.data.objects[n], do_unlink=True)
for o in d['parts']: ns['add'](o)
if PH < 3:
    g = bpy.data.objects.get('Stair tower slot glass'); g and [c.objects.unlink(g) for c in list(g.users_collection)]; g and ns['collection']('12 Stays until phase 2').objects.link(g)
    for o in json.load(open(os.path.join(HERE, f'phase{PH}_later.json'))): ns['add'](o)
    for c in bpy.context.view_layer.layer_collection.children:
        if c.name[:8] in ('20 Later', '21 Later'): c.hide_viewport = True; c.collection.hide_render = True
# a camera in every room. Each one turns a full circle on the timeline: 5 seconds a room, and a marker with the room's name
views = json.load(open(os.path.join(HERE, f'phase{PH}_views.json'))); sc = bpy.context.scene; N = 120; co = ns['collection']('19 Room cameras')
try: bpy.context.preferences.edit.keyframe_new_interpolation_type = 'LINEAR'
except Exception: pass
sc.timeline_markers.clear(); sc.frame_start = 1; f = 1
out = bpy.data.objects['Cam front']; m = sc.timeline_markers.new('Outside', frame=1); m.camera = out; f = 49
for i, v in enumerate(views):
    n = 'Room %02d %s %s' % (i + 1, v['level'].split()[0].lower(), v['name'].lower()); cd = bpy.data.cameras.new(n); cd.lens = 18; cd.sensor_width = 36; cd.clip_start = .05; cd.clip_end = 300; cd.display_size = .25; cd.show_passepartout = True; cd.passepartout_alpha = 1
    o = bpy.data.objects.new(n, cd); co.objects.link(o); o.location = (v['x'], -v['y'], v['eye']); a = math.radians(v['look'] - 90); o.rotation_mode = 'XYZ'
    for fr, z in ((f, a), (f + N, a - 2 * math.pi)): o.rotation_euler = (math.radians(66 if 'toilet' in n or ' bath' in n else 84), 0, z); o.keyframe_insert('rotation_euler', frame=fr)
    for ly in o.animation_data.action.layers:
        for st in ly.strips:
            for bag in st.channelbags:
                for cu in bag.fcurves:
                    for k in cu.keyframe_points: k.interpolation = 'LINEAR'
    m = sc.timeline_markers.new((v['level'].split()[0] + ': ') + v['name'], frame=f); m.camera = o; f += N
sc.frame_end = f - 1; sc.camera = out; sc.frame_set(1)
for me in list(bpy.data.meshes):
    if me.users == 0: bpy.data.meshes.remove(me)
for o in bpy.data.objects: o.select_set(False)
bpy.ops.wm.save_as_mainfile(filepath=DST); print('FF saved', DST, len(d['parts']), 'parts,', len(bpy.data.objects), 'objects')
