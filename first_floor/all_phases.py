"""Makes House_All_Phases.html: one page, works without internet, with buttons for the house today and after phases 1, 2 and 3, and for the balcony roof ideas.
Drawn live from the geometry files, no Blender renders. Run after first_floor_model.py, phases.py, rooms.py 0 to 3, and roof_textures.py."""
import base64, json, os, sys
sys.argv = sys.argv[:1]; import numpy as np
import rooms, phases, first_floor_model as F, balcony_gable as BG
from elevations import COL
from colours import MAT
H = rooms.HERE; b64 = lambda a: base64.b64encode(a.tobytes()).decode(); rd = lambda f: json.load(open(os.path.join(H, f)))
C = dict(COL, grass=(132, 150, 92), land=(150, 160, 112), road=(112, 112, 116), paver=(176, 166, 152), block=(186, 186, 188), plinth=(140, 140, 140), warm=(196, 160, 118), wall=(238, 236, 230), ceramic=(244, 244, 243), gfloor=(150, 152, 148), **{k: v[0] for k, v in MAT.items()})
site = [o for o in json.load(open(os.path.join(rooms.ROOT, 'model', 'site_geometry.json'))) if 'v' in o and o['m'] != 'line']
import cost_phases as K; m = ['%.0f' % q for q in K.MID]      # middle of each price range, lakh
VER = (('Today', 'The house as it is now', 'One floor with an open terrace. Nothing new is built.', None),
       ('Phase 1', 'Phase 1', 'New: bedroom 1 with bathroom, the balcony and the whole front roof. The water tank goes up on a steel stand. About ' + m[0] + ' lakh.', 1),
       ('Phase 2', 'Phase 2', 'New: the finished stair tower, a deck for the tank and its stand, and a fixed ladder. About ' + m[1] + ' lakh more.', 2),
       ('Phase 3', 'Phase 3, finished', 'New: lounge, hallway, storage, bedroom 2 with bathroom and the drying area. About ' + m[2] + ' lakh more.', 3))
import cost; TOT = BG.tot(BG.costs(cost.TILE, cost.CEIL)); R = lambda a, b: '%.0f,000 to %.0f,000 rupees' % (round(a / 1000), round(b / 1000)); r, f = TOT['roof'], TOT['frame']
FR = (('A roof', 'A real small roof joined into the front roof. Part of the design. The phase prices count about ' + R(*r) + ' for it.'), ('A frame', 'Only to compare: a light A frame in front of a straight roof. About ' + R(r[0] - f[0], r[1] - f[1]) + ' cheaper.'), ('Plain', 'Only to compare: the front roof runs straight over the balcony. About ' + R(*r) + ' cheaper.'))      # the first one is the default
frame = BG.made(BG.frame); new_ = {o['n'] for o in BG.NEW}
front = lambda o: BG.pick(o, [i for c in BG.comps(o) for i in c if BG.mid([o['v'][j] for j in c])[1] > 7.6])      # without the drains of the flat roof, which come in phase 3
pool, seen, pos, n = [], {}, [], 0
def idx(o):      # every different part is stored once, however many versions use it
    global n
    k = json.dumps([o['m'], o['v'], o['f']])
    if k not in seen:
        v = np.array(o['v'], np.float32); t = np.array([v[[f[0], f[i], f[i + 1]]] for f in o['f'] for i in range(1, len(f) - 1)], np.float32); t = t[np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1) > 1e-9]
        seen[k] = len(pool); pool.append([n, len(t) * 3, int(o['m'] == 'glass'), *map(int, C[o['m']]), {'rtile': 254, 'gsheet': 253, 'coat': 252, 'ctile': 251, 'gtile': 250, 'gfloor': 249}.get(o['m'], 255)]); pos.append(t); n += len(t) * 3
    return seen[k]
ver = []
import fittings as FT; box_ = lambda o: [round(q, 3) for q in (min(v[0] for v in o['v']), min(-v[1] for v in o['v']), max(v[0] for v in o['v']), max(-v[1] for v in o['v']))]
for key, name, text, ph in VER:
    P = rooms.parts(f'phase{ph}_geometry.json' if ph else None) + site; up = [] if not ph else [phases.BED1, phases.BED2][:1 if ph < 3 else 2]
    PL = [o for o in P if o['n'].split(', part')[0] not in new_] + [front(o) if ph < 3 and o['n'] == 'Roof gutters' else o for o in BG.PLAIN] if ph else P
    ver.append(dict(key=key, name=name, text=text, rooms=rd(f'phase{ph or 0}_views.json'), beds=[dict(level='First floor', b=[round(q, 3) for q in b]) for b in up] + [dict(level='Ground floor' if o in FT.GROUND else 'First floor', b=box_(o)) for o in P if o['n'].startswith(FT.SHOW)], plain=not ph, show=[[idx(o) for o in p] for p in ((P, PL + frame, PL) if ph else (P, P, P))]))
A_ = rd('textures/areas.json'); data = dict(pos=b64(np.concatenate(pos)), pool=pool, ver=ver, front=FR, tex=[dict(a=A_[k], s='data:image/jpeg;base64,' + base64.b64encode(open(os.path.join(H, 'textures', k + '_colour.jpg'), 'rb').read()).decode()) for k in ('rtile', 'gsheet', 'coat', 'ctile', 'gtile', 'gfloor')])
h = open(os.path.join(H, 'viewer.html')).read()
def sub(a, b):
    global h
    assert h.count(a) == 1, (a[:70], h.count(a)); h = h.replace(a, b)
def cut(a, z, b):
    global h
    i = h.index(a); j = h.index(z, i); h = h[:i] + b + h[j:]
sub('<h1>Jose Varghese House<br>with the proposed first floor</h1>', '<h1>Jose Varghese House</h1>\n<div class="pick"><div class="seg four" id="ver" role="group" aria-label="Building phase"></div><p class="help" id="vtext" aria-live="polite"></p></div>\n<div class="pick" id="balc"><b>Balcony roof</b><div class="seg even" id="fr" role="group" aria-label="Balcony roof"></div><p class="help" id="ftext" aria-live="polite"></p></div>')
sub('.help{', '.seg.even{grid-template-columns:1fr 1fr 1fr}.seg.four{grid-template-columns:repeat(4,1fr)}.pick[hidden]{display:none}.pick{display:grid;gap:6px}.pick b{font-weight:600;font-size:14px}\n.help{')
sub('h1{display:none}', 'h1{display:none}.pick .help{display:none}')
cut('const pos=dec(D.pos,Float32Array)', 'for(let i=0;i<pos.length;i+=9)', """const PP=dec(D.pos,Float32Array);let pos,col,nor,N,S;const now={v:0,b:0};
D.rooms=D.ver[0].rooms;D.beds=D.ver[0].beds;
function build(){const L=D.ver[now.v].show[now.b].map(i=>D.pool[i]).sort((a,b)=>a[2]-b[2]);N=S=0;for(const p of L){N+=p[1];if(!p[2])S+=p[1]}pos=new Float32Array(N*3);nor=new Float32Array(N*3);col=new Uint8Array(N*4);let o=0;
for(const p of L){pos.set(PP.subarray(p[0]*3,(p[0]+p[1])*3),o*3);for(let i=o;i<o+p[1];i++){col[i*4]=p[3];col[i*4+1]=p[4];col[i*4+2]=p[5];col[i*4+3]=p[6]}o+=p[1]}
""")
i = h.index('for(let i=0;i<pos.length;i+=9)'); j = h.index('\n', i); h = h[:j] + '}\nbuild();' + h[j:]
cut('[[pos,3,gl.FLOAT,false]', 'const none=', """const BU=[0,1,2].map(()=>gl.createBuffer());
function load(){gl.bindVertexArray(vao);[[pos,3,gl.FLOAT,false],[nor,3,gl.FLOAT,false],[col,4,gl.UNSIGNED_BYTE,true]].forEach(([d,s,t,z],i)=>{gl.bindBuffer(gl.ARRAY_BUFFER,BU[i]);gl.bufferData(gl.ARRAY_BUFFER,d,gl.STATIC_DRAW);gl.enableVertexAttribArray(i);gl.vertexAttribPointer(i,s,t,z,0,0)})}
load();
""")
sub('const none=gl.createVertexArray(),S=D.solid;', 'const none=gl.createVertexArray();')
sub('{const f=gl.createFramebuffer();gl.bindFramebuffer(gl.FRAMEBUFFER,f);gl.framebufferTexture2D(', 'const SF=gl.createFramebuffer();function shade(){gl.bindFramebuffer(gl.FRAMEBUFFER,SF);gl.depthMask(true);gl.disable(gl.BLEND);gl.framebufferTexture2D(')
i = h.index('function shade()'); j = h.index('gl.drawArrays(gl.TRIANGLES,0,S)}', i) + len('gl.drawArrays(gl.TRIANGLES,0,S)}'); h = h[:j] + '\nshade();' + h[j:]
sub('// plan and lists\n', """// phase and balcony buttons. The view stays where it is; a room that this phase does not have falls back to the terrace or the first room of the floor
function pick(v,b){const r=D.rooms[s.room],same=v===now.v;now.v=v;now.b=b;const q=D.ver[v];D.rooms=q.rooms;D.beds=q.beds;build();load();shade();if(!same){const i=D.rooms.findIndex(x=>x.name===r.name&&x.level===r.level),k=D.rooms.some(x=>x.level===s.level)?s.level:'First floor';
if(i>=0)s.room=i;else{const t=D.rooms.findIndex(x=>x.level===k&&/Terrace|Hallway/.test(x.name)),f=t<0?D.rooms.findIndex(x=>x.level===k):t;s.level=k;if(s.mode==='room'){go(f);bar();return}s.room=f}}ui();bar();dirty=true}
function bar(){const mk=(id,L,on,f)=>$(id).replaceChildren(...L.map((t,i)=>{const b=document.createElement('button');b.textContent=t;b.setAttribute('aria-pressed',i===on);b.onclick=()=>f(i);return b}));mk('ver',D.ver.map(q=>q.key),now.v,i=>pick(i,now.b));mk('fr',D.front.map(q=>q[0]),now.b,i=>pick(now.v,i));$('balc').hidden=D.ver[now.v].plain;$('vtext').textContent=D.ver[now.v].name+'. '+D.ver[now.v].text;$('ftext').textContent=D.front[now.b][1]}
// plan and lists
""")
sub('window.V={s,go,draw,D};go(s.room);requestAnimationFrame(tick);', "window.V={s,go,draw,D,pick,now};go(s.room);bar();$('out').onclick();requestAnimationFrame(tick);")
assert h.count('/*DATA*/null') == 1; out = os.path.join(H, 'House_All_Phases.html'); open(out, 'w').write(h.replace('/*DATA*/null', json.dumps(data, separators=(',', ':')))); print(out, n // 3, 'faces stored,', len(pool), 'parts,', round(os.path.getsize(out) / 1e6, 1), 'MB'); [print(q['key'], [sum(pool[i][1] for i in L) // 3 for L in q['show']], len(q['rooms']), 'rooms', len(q['beds']), 'beds') for q in ver]
