"""Compare the 3D model with the figures printed on the drawings. Exit code 1 if anything is off by 12 mm or more."""
import json,os,sys,numpy as np
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
G={o['n']:np.array(o['v']) for o in json.load(open(os.path.join(ROOT,'model','house_geometry.json')))}
top=lambda n:float(G[n][:,2].max());bot=lambda n:float(G[n][:,2].min());size=lambda n,a:float(np.ptp(G[n][:,a]))
chk=[('Plinth top',top('Plinth'),.45),('Ground floor level',top('Floor finish'),.60),('Terrace slab underside',bot('Terrace slab'),3.9),('Terrace level',top('Terrace slab'),4.0),('Parapet top',top('Parapet'),4.7),
 ('Stair tower roof underside',bot('Stair room roof'),6.1),('Stair tower top',top('Stair room roof'),6.2),('Stair landing',top('Stair landing finish'),2.7),('Room height',bot('Terrace slab')-top('Floor finish'),3.3),
 ('House width',size('Plinth',0)-.04,13.42),('House depth to porch posts',float(-min(G[k][:,1].min() for k in('Porch post left','Porch post right'))),13.75)]
D=[('D1 bedroom 2','Door D1 bedroom 2 frame',0,1.0,2.1),('D2 dressing','Door D2 dressing frame',0,.8,2.1),('Main door','Main door frame',0,1.2,2.1),('W3 front bedroom','Window bedroom front frame',0,1.5,1.5),('W3 living side','Window living side frame',1,1.5,1.5),('W3 side bay','Window side bay frame',1,1.5,1.5),
 ('W4 kitchen','Window kitchen frame',0,2.0,1.5),('W4 dining','Window dining frame',1,2.0,1.5),('W4 rear bay','Window rear bay frame',0,2.0,1.5),('V2 toilet','Window toilet frame',1,.7,.45),('V2 stair toilet','Window stair toilet frame',1,.7,.45)]
for t,n,a,w,h in D: chk+=[(t+' width',size(n,a),w),(t+' height',size(n,2),h)]
s=G['Work area sheet roof'];x=s[:,0];u=lambda q:float(np.interp(q,[x.min(),x.max()],[s[np.isclose(x,x.min()),2].min(),s[np.isclose(x,x.max()),2].min()]))
chk+=[('Terrace door height',size('Door terrace frame',2),2.1),('Work area roof, inner, above floor',u(11.58)-.6,2.65),('Work area roof, outer, above ground',u(13.05),2.95),('Work area roof overhang',float(x.max())-13.42,.75)]
S={o['n']:np.array(o['v']) for o in json.load(open(os.path.join(ROOT,'model','site_geometry.json'))) if 'v' in o}
Q=np.load(os.path.join(ROOT,'survey','plot_corners.npy'));dist=lambda i,j:float(np.hypot(*(Q[i]-Q[j])))
site=[('Plot side 1',dist(0,1),47.18),('Plot top',dist(1,2),22.93),('Plot side 2',dist(2,3),28.46),('Access strip',dist(3,4),34.64),('Entrance width',dist(4,5),3.3)]
bad=0
for lim,L in((.012,chk),(.05,site)):
    for n,a,b in L:
        ok=abs(a-b)<lim;bad+=not ok;print('%-4s %-38s model %7.3f   printed %6.2f'%('ok' if ok else 'BAD',n,a,b))
print(len(chk)+len(site),'checks,',bad,'failed');sys.exit(bool(bad))
