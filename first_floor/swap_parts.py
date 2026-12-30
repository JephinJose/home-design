"""Puts changed parts from the geometry files into the phase Blender files, in place: shapes, materials, new parts, parts that are gone.
Hand edits elsewhere, cameras, collections and what is hidden stay. Copy the .blend files first. Stops if a part it has to replace was moved or resized by hand.
Run: Blender --background --factory-startup --python first_floor/swap_parts.py -- phase1|phase2|phase3 OLD_GEOMETRY_FOLDER ["part of a name" ...]
Everything that differs from the old geometry is replaced, plus all parts with one of the given names."""
import bpy, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); V, OLD, *WORDS = sys.argv[sys.argv.index('--') + 1:]
DST = os.path.join(ROOT, 'blender', f'Jose_Varghese_House_{V[:-1]}_{V[-1]}.blend'); FILES = [f'{V}_geometry.json'] + ([] if V == 'phase3' else [f'{V}_later.json'])
def rd(folder):
    out = {}
    for f in FILES: d = json.load(open(os.path.join(folder, f))); out.update({o['n']: o for o in (d if isinstance(d, list) else d['parts']) if 'v' in o})
    return out
new, old = rd(HERE), rd(OLD); todo = [n for n in new if n not in old or new[n] != old[n] or any(w in n for w in WORDS)]; gone = [n for n in old if n not in new]
stamp = os.path.getmtime(DST); bpy.ops.wm.open_mainfile(filepath=DST, load_ui=True); bpy.context.preferences.filepaths.save_version = 0
up = os.path.join(ROOT, 'model', 'update_blend.py'); ns = {'__file__': up, '__name__': 'update_blend'}; exec(open(up).read().split('if bpy.app.background:')[0], ns)
sys.path.insert(0, HERE); import roof_material; roof_material.hook(ns)
box = lambda P: [f(p[i] for p in P) for i in range(3) for f in (min, max)]
for n in [n for n in todo if n in old] + gone:
    b = bpy.data.objects.get(n)
    if not b or max(abs(x - y) for x, y in zip(box([b.matrix_world @ v.co for v in b.data.vertices]), box(old[n]['v']))) > .002: raise SystemExit(f'SWAP {V} stopped, changed by hand: {n}')
for n in gone: bpy.data.objects.remove(bpy.data.objects[n], do_unlink=True)
for n in todo:
    o = new[n]
    if n not in old:
        if n in bpy.data.objects: raise SystemExit(f'SWAP {V} stopped, name already used: {n}')
        ns['add'](o); continue
    b = bpy.data.objects[n]; mats = list(b.data.materials); ns['add'](dict(o, n='swap tmp', c=b.users_collection[0].name)); t = bpy.data.objects['swap tmp']; me, was = t.data, b.data; bpy.data.objects.remove(t, do_unlink=True)
    if o['m'] == old[n]['m']: me.materials.clear(); [me.materials.append(m) for m in mats]
    b.data = me; name = was.name
    if was.users == 0: bpy.data.meshes.remove(was); me.name = name
for me in list(bpy.data.meshes):
    if me.users == 0: bpy.data.meshes.remove(me)
bpy.context.view_layer.update()
for o in list(bpy.context.view_layer.objects):
    if o and o.name in todo: o.select_set(False)
if os.path.getmtime(DST) != stamp: raise SystemExit(f'SWAP {V} stopped, the file was saved by someone else meanwhile')
bpy.ops.wm.save_as_mainfile(filepath=DST); print('SWAP', V, 'saved,', len(todo), 'parts put in, of which new:', [n for n in todo if n not in old], 'removed:', gone)
