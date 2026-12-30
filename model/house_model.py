import os,sys;HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
# House as built: plan positions from the completed drawing, heights/finishes measured from the owner's photos
import geom
from geom import *
O=geom.O
t=.23;X1,X2,X3,X4,X5=1.58,2.41,6.90,11.33,13.42;Y1,Yt,Y2,Y3,YE=3.80,5.21,7.74,11.10,13.75
PL,FL,HD,SB,RF,PT,CB=.48,.55,2.60,3.72,3.82,4.50,4.00
FOOT=Polygon([(0,0),(X5,0),(X5,Yt),(X4,Yt),(X4,Y3),(X2,Y3),(X2,Y2),(X1,Y2),(X1,Y1),(0,Y1)])
A,Bz,C,D,E_='01 Site and base','02 Walls','03 Doors and windows','04 Stair','05 Roof and terrace';F_='09 Fittings'
# ---- base
base=U(FOOT,bx(X2,Y3,X3,12.72))
M().solid(base.buffer(.02,join_style=2),0,PL).out('Plinth',A,'navy')
M().solid(base,PL,FL-.02).out('Floor slab',A,'navy');M().solid(base.buffer(-.01),FL-.02,FL).out('Floor finish',A,'marble')
# sitout steps: marble risers with black granite nosing
inn=(X2+t,6.67)
B('Sitout floor edge',A,'marble',inn[0],12.72,.0,inn[1],12.76,FL-.03);B('Sitout nosing',A,'granite',inn[0],12.49,FL-.03,inn[1],12.80,FL+.005)
PX=4.52   # planter strip on the left, steps on the right (porch photo)
M().solid(U(bx(inn[0],13.24,inn[1],13.70),bx(PX,12.76,inn[1],13.24)),0,.17).out('Lower step',A,'marble');M().solid(U(bx(inn[0],13.22,inn[1],13.74),bx(PX,12.76,inn[1],13.22)),.17,.20).out('Lower step nosing',A,'granite')
B('Middle step',A,'marble',PX+.03,12.76,.2,inn[1],13.22,.35);B('Middle step nosing',A,'granite',PX,12.76,.35,inn[1],13.26,.38)
import random as _r
_r.seed(4);pb=M()
def pebble(m,x,y,z,a,b,c,th):
    n=6;co,si=math.cos(th),math.sin(th);P=lambda u,v,w:(x+a*u*co-b*v*si,y+a*u*si+b*v*co,z+c*w)
    rg=[[P(math.cos(k*math.pi/3)*r,math.sin(k*math.pi/3)*r,h) for k in range(n)] for r,h in((.72,-.7),(1,0),(.72,.7))];T=P(0,0,1);D_=P(0,0,-1)
    for k in range(n):
        q=(k+1)%n;m.f(D_,rg[0][k],rg[0][q]);m.f(T,rg[2][q],rg[2][k])
        for r in(0,1): m.f(rg[r][k],rg[r+1][k],rg[r+1][q],rg[r][q])
B('Planter bed',A,'step',inn[0],12.76,0,PX,13.24,.05);yy=12.80
while yy<13.21:
    xx=inn[0]+.04
    while xx<PX-.03: pebble(pb,xx+_r.uniform(-.01,.01),yy+_r.uniform(-.01,.01),.075+_r.uniform(0,.02),_r.uniform(.028,.04),_r.uniform(.022,.03),.022,_r.uniform(0,3.1));xx+=.068
    yy+=.056
pb.out('Planter pebbles',A,'pebble')
B('Sitout skirting',A,'marble',inn[0],Y3,FL,5.47,Y3+.015,FL+.1)
B('Kitchen step 1',A,'step',X5,0,0,13.67,1.25,.37);B('Kitchen step 2',A,'step',13.67,0,0,13.93,1.25,.19)
# ---- walls
W=U(bx(0,0,X4,t),bx(6.67,0,X3,Y1),bx(0,0,t,Y1),bx(0,1.54,1.23,1.77),bx(2.03,1.54,2.26,Y1),bx(0,3.57,5.67,Y1),
 bx(X1,Y1-t,X1+t,Y2),bx(X1,Y2-t,4.70,Y2),bx(X2,Y2-t,X2+t,Y3),bx(X2,Y3-t,5.47,Y3),bx(6.67,Y2-t,X3,Y3),bx(6.67,4.98,X4,Yt),bx(7.87,3.57,8.10,Yt),bx(8.92,3.57,9.56,Y1),bx(9.33,3.57,9.56,Yt),
 bx(X4-t,1.23,X4,Y3),bx(7.90,Y2-t,10.30,Y2),bx(6.67,Y3-t,X4,Y3))
lint=U(bx(1.23,1.54,2.03,1.77),bx(2.03,t,2.26,1.54),bx(5.67,3.57,6.67,Y1),bx(X3,3.57,7.87,Y1),bx(8.10,3.57,8.92,Y1),bx(X4-t,t,X4,1.23),bx(4.70,Y2-t,6.67,Y2),bx(X3,Y2-t,7.90,Y2),bx(10.30,Y2-t,X4-t,Y2),bx(5.47,Y3-t,6.67,Y3))
win=[(bx(7.71,0,9.71,t),1.2),(bx(X1,4.65,X1+t,6.65),1.2),(bx(X2,8.70,X2+t,10.20),1.2),(bx(3.12,Y3-t,3.66,Y3),.82),(bx(4.31,Y3-t,4.85,Y3),.82),(bx(8.25,Y3-t,9.75,Y3),1.2),
 (bx(4.67,0,6.67,t),1.2),(bx(X4-t,8.57,X4,10.07),1.2),(bx(0,1.80,t,2.50),2.18),(bx(X4-t,6.06,X4,6.76),2.18)]
zs=[FL-.02,.82,1.2,2.18,HD,SB];L=[]
for a,b in zip(zs,zs[1:]):
    cut=[r for r,z in win if a>=z-1e-6];L.append((a,b,U(W,lint) if a>=HD else (W.difference(U(*cut)) if cut else W)))
M().bands(L).out('Walls ground floor',Bz,'wall')
# bays: boxes that float above the ground, with a slab on top
def bay(n,ax,a0,a1,p,out):
    bz,sl_=1.06,1.2
    def bb(nm,m,u0,u1,q0,q1,z0,z1):
        (B(nm,Bz,m,u0,p-q1,z0,u1,p-q0,z1) if ax=='x' else B(nm,Bz,m,p+q0,u0,z0,p+q1,u1,z1))
    bb(n+' base','wall',a0,a1,0,out,bz,sl_);bb(n+' cheek 1','wall',a0,a0+.15,0,out,sl_,HD);bb(n+' cheek 2','wall',a1-.15,a1,0,out,sl_,HD)
    bb(n+' slab','wall',a0-.10,a1+.10,0,out+.14,HD,HD+.12);bb(n+' seat','teak',a0+.15,a1-.15,-t,out-.08,sl_,sl_+.03)
bay('Rear bay','x',4.52,6.82,0,.75);bay('Side bay','y',8.42,10.22,X4,.75)
# work area: walls stop at a level top, sheet roof above on a steel frame, dark slats in the gap
wa=U(bx(X4,0,X5,t),bx(X5-t,0,X5,Yt),bx(X4,Yt-t,X5,Yt)).difference(bx(X5-t,t,X5,1.05));gr=bx(X5-t,1.05,X5,4.22)
M().bands([(FL-.02,1.90,wa),(1.90,2.6,wa.difference(gr))]).out('Walls work area',Bz,'wall')
xe=14.17;_o=lambda q:2.6+(q-2.7)*1.12/1.2;ms=.30/1.47*1.12/1.2;rt=lambda x,y=0:_o(2.95+.30/1.47*(13.05-x))+.045
M().solid(bx(X4,-.6,xe,6.50),lambda x,y:rt(x)-.045,rt).out('Work area sheet roof',E_,'sheet')
fr=M()
for y in(-.4,1.6,3.6,5.45,6.40):
    fr.solid(bx(X4,y-.03,xe-.05,y+.03),lambda x,y:rt(x)-.115,lambda x,y:rt(x)-.045)
    fr.solid(bx(X5-.13,y-.03 if y>0 else .05,X5-.07,y+.03 if y>0 else .11),2.6,rt(X5-.1)-.11) if y<Yt else None
fr.out('Work area roof frame',E_,'steel')
sl=M()
for i in range(9):
    z=2.66+i*.1;xm=min(X5-.02,xe-(z+.17-rt(xe))/ms)
    if xm>X4+.1: sl.solid(bx(X4,Yt-.14,xm,Yt-.10),z,z+.05);sl.solid(bx(X4,.10,xm,.14),z,z+.05)
sl.out('Work area gap slats',E_,'steel')
# ---- sitout posts, slats, porch roof (wraps round the left side)
for i,x in enumerate((X2,6.67)):
    n='left' if i==0 else 'right';fx=x+t if i==0 else x
    B(f'Porch post {n}',Bz,'wall',x,13.19,.31,x+t,YE,2.96);B(f'Porch post {n} base',Bz,'navy',x-.01,13.18,0,x+t+.01,YE+.01,.31);B(f'Porch pilaster {n}',Bz,'wall',x,12.49,FL,x+t,12.72,2.96)
    q=(fx,fx+.008) if i==0 else (fx-.008,fx)
    B(f'Porch post {n} inner face',Bz,'wall',q[0],13.20,.31,q[1],YE-.005,2.96);B(f'Porch pilaster {n} inner face',Bz,'wall',q[0],12.495,FL,q[1],12.715,2.96)
    s=M()
    for k in range(23): s.solid(bx(x+.03,12.72,x+t-.03,13.19),.67+k*.1,.69+k*.1)
    s.out(f'Porch slats {n}',Bz,'steel')
    B(f'Porch side base {n}',A,'navy',x,12.72,0,x+t,13.19,.45);B(f'Porch side sill {n}',A,'granite',x-.03,12.72,.45,x+t,13.19,.50)
for i,x in enumerate((X2+t,6.67)):
    a,b=(x,x+.012) if i==0 else (x-.012,x);B('Porch side cladding '+('left','right')[i],A,'marble',a,12.72,.05,b,13.19,.45)
M().solid(U(bx(1.85,Y3,7.51,13.87),bx(1.85,Y2+.001,X2,Y3)),2.96,3.21).out('Porch roof',E_,'wall')
lm=M()
for x in(2.9,4.1,5.3,6.45):
    for y in(11.55,13.05): lm.solid(Polygon([(x+.05*math.cos(a),y+.05*math.sin(a)) for a in [k*math.pi/6 for k in range(12)]]),2.945,2.962)
for y in(8.6,9.6,10.6,12.6): lm.solid(Polygon([(2.13+.05*math.cos(a),y+.05*math.sin(a)) for a in [k*math.pi/6 for k in range(12)]]),2.945,2.962)
lm.solid(bx(4.52,Y3,4.65,Y3+.05),2.74,2.88);lm.out('Porch lights',F_,'lamp')
# window surround
M().solid(U(bx(8.08,Y3,8.25,11.58),bx(9.75,Y3,9.92,11.58)),0,2.57).out('Window surround sides',Bz,'wall');B('Window surround top',Bz,'wall',8.08,Y3,2.57,9.92,11.58,2.65)
for n,r in (('dining',bx(.93,4.40,X1,6.92)),('kitchen',bx(7.5,-.6,9.92,0)),('toilet',bx(-.6,1.6,0,2.7)),('stair toilet',bx(X4,5.87,11.93,7.13))): M().solid(r,2.48,2.60).out('Sunshade '+n,Bz,'wall')
# ---- windows
def window(n,ax,p,a,b,z0,z1,panes=3,tr=.38,mat='dark',C=C):
    d=.05;f=.07;fr=M();gl=M()
    def R(m,u0,u1,w0,w1,q0,q1): m.solid(bx(u0,p+q0,u1,p+q1) if ax=='x' else bx(p+q0,u0,p+q1,u1),w0,w1)
    R(fr,a,b,z0,z0+f,-d,d);R(fr,a,b,z1-f,z1,-d,d);w=(b-a-f)/panes
    for i in range(panes+1): R(fr,a+i*w,a+i*w+f,z0+f,z1-f,-d,d)
    for i in range(panes):
        u0,u1=a+i*w+f,a+(i+1)*w;s=.045
        R(fr,u0,u0+s,z0+f,z1-f,-.03,.03);R(fr,u1-s,u1,z0+f,z1-f,-.03,.03);R(fr,u0+s,u1-s,z0+f,z0+f+s,-.03,.03);R(fr,u0+s,u1-s,z1-f-s,z1-f,-.03,.03)
        if tr: zm=z0+(z1-z0)*tr;R(fr,u0+s,u1-s,zm-.03,zm+.03,-.03,.03)
        R(gl,u0+s,u1-s,z0+f+s,z1-f-s,-.005,.005)
    fr.out('Window '+n+' frame',C,mat);gl.out('Window '+n+' glass',C,'glass')
window('kitchen','x',.115,7.71,9.71,1.2,HD,4);window('dining','y',X1+.115,4.65,6.65,1.2,HD,4);window('living side','y',X2+.115,8.70,10.20,1.2,HD,3)
window('bedroom front','x',Y3-.10,8.25,9.75,1.2,HD,3,.38,'teak');window('rear bay','x',-.69,4.67,6.67,1.2,HD,4,.6);window('side bay','y',X4+.69,8.57,10.07,1.2,HD,3,.6)
window('toilet','y',.115,1.80,2.50,2.18,HD,1,0);window('stair toilet','y',X4-.115,6.06,6.76,2.18,HD,1,0)
for k,a in((1,3.12),(2,4.31)):   # tall narrow teak windows in the sitout
    b=a+.54;p=Y3-.09;f=M();g=M();r=lambda m,u0,u1,w0,w1,q=.05:m.solid(bx(u0,p-q,u1,p+q),w0,w1)
    H=HD-.82;zz=[.82,.82+.085*H,.82+.24*H,.82+.30*H,.82+.68*H,.82+.79*H,.82+.925*H,HD]
    r(f,a,a+.135,.82,HD);r(f,b-.135,b,.82,HD)
    for i in(0,2,4,6): r(f,a+.135,b-.135,zz[i],zz[i+1])
    for i in(1,3,5): r(g,a+.135,b-.135,zz[i],zz[i+1],.005)
    f.out(f'Window sitout {k} frame',C,'teak');g.out(f'Window sitout {k} glass',C,'glass')
g=M();zt=rt(X5-.1)-.12;z=1.93
while z+.035<zt: g.solid(bx(X5-.13,1.05,X5-.09,4.22),z,z+.035);z+=.07
for y in(1.05,2.09,3.14,4.18): g.solid(bx(X5-.16,y,X5-.13,y+.04),1.90,zt)
g.out('Work area louvres',C,'steel')
g=M();z=FL+.04
while z+.035<zt: g.solid(bx(X5-.13,t+.04,X5-.09,1.01),z,z+.035);z+=.07
for y in(t,1.01): g.solid(bx(X5-.14,y,X5-.08,y+.04),FL,zt)
g.out('Back gate',C,'steel')
def door(n,ax,p,a,b,z0=FL,z1=HD,mat='wood',C=C):
    f=M();l=M()
    def R(m,u0,u1,w0,w1,q0,q1): m.solid(bx(u0,p+q0,u1,p+q1) if ax=='x' else bx(p+q0,u0,p+q1,u1),w0,w1)
    R(f,a,a+.06,z0,z1,-.06,.06);R(f,b-.06,b,z0,z1,-.06,.06);R(f,a+.06,b-.06,z1-.06,z1,-.06,.06);R(l,a+.06,b-.06,z0+.01,z1-.06,-.02,.02);R(l,a+.18,b-.18,z0+.25,z0+.95,-.03,.03);R(l,a+.18,b-.18,z0+1.15,z1-.25,-.03,.03)
    f.out('Door '+n+' frame',C,'dark');l.out('Door '+n+' leaf',C,mat)
door('D2 dressing','x',1.655,1.23,2.03);door('D1 bedroom 1','x',3.685,5.67,6.67);door('D1 kitchen','x',3.685,X3,7.87);door('D1 store','x',3.685,8.10,8.92);door('D1 work area','y',X4-.115,t,1.23)
door('D1 bedroom 2','x',Y2-.115,X3,7.90);door('D2 toilet','x',Y2-.115,10.30,X4-t)
# main door: double leaf teak, three small glass squares on the left leaf, grooved boards on the right leaf
p=Y3-.08;f=M()
for u0,u1,w0,w1 in((5.47,5.57,FL,HD),(6.57,6.67,FL,HD),(5.57,6.57,HD-.1,HD)): f.solid(bx(u0,p-.08,u1,p+.08),w0,w1)
f.out('Main door frame',C,'teak');l=M();l.solid(bx(5.57,p-.025,6.035,p+.025),FL+.01,HD-.1);l.solid(bx(6.04,p-.025,6.57,p+.025),FL+.01,HD-.1)
sq=M()
for z in(.68,1.29,1.90): l.solid(bx(5.62,p+.025,5.87,p+.045),z,z+.5);sq.solid(bx(5.71,p+.045,5.78,p+.052),z+.2,z+.31)
for i in range(14): l.solid(bx(6.17,p+.025,6.50,p+.04),.68+i*.123,.68+i*.123+.115)
l.out('Main door leaves',C,'teak');sq.out('Main door glass squares',C,'lampoff')
h=M()
for x in(5.96,6.10): rod(h,(x,p+.075,1.45),(x,p+.075,1.85),.013);[rod(h,(x,p+.025,z),(x,p+.075,z),.008,8) for z in(1.5,1.8)]
h.out('Main door handles',C,'chrome')
# ---- stair
_k=(FL,SB,RF);FL,SB,RF=.60,3.90,4.00;LT=2.70;R_=(LT-FL)/12;RU=(RF-LT)/7;_n0=len(O)
def flight(n,x0,dx,k,z0,r,y0,y1,soff):
    m=M();P=[(x0,z0)]
    for i in range(1,k): P+=[(x0+dx*(i-1),z0+r*i),(x0+dx*i,z0+r*i)]
    P+=[(x0+dx*(k-1),z0+r*k)];P=P+soff;G=Polygon(P);assert G.is_valid
    for T in cdt(G).geoms:
        c=list(T.exterior.coords)[:3];a=(c[1][0]-c[0][0])*(c[2][1]-c[0][1])-(c[1][1]-c[0][1])*(c[2][0]-c[0][0])
        if a<0:c=c[::-1]
        m.f(*[(x,y1,z) for x,z in c]);m.f(*[(x,y0,z) for x,z in c[::-1]])
    c=P+[P[0]]
    if G.exterior.is_ccw: c=c[::-1]
    for a,b in zip(c,c[1:]): m.f((a[0],y1,a[1]),(b[0],y1,b[1]),(b[0],y0,b[1]),(a[0],y0,a[1]))
    m.out(n,D,'wall')
flight('Stair lower flight',7.12,.26,12,FL,R_,Yt,6.33,[(10.16,LT-.1),(7.27,FL)]);flight('Stair upper flight',9.98,-.26,7,LT,RU,6.73,Y2-t,[(8.09,SB),(9.98,LT-.14)])
B('Stair landing',D,'tile',9.98,Yt,LT-.1,X4-t,Y2-t,LT-.02);B('Stair landing finish',D,'tread',9.96,Yt,LT-.02,X4-t,Y2-t,LT);B('Toilet partition',Bz,'wall',10.03,Yt,FL,10.13,Y2-t,LT-.1)
tr=M()
for i in range(11): tr.solid(bx(7.12+.26*i-.02,Yt,7.12+.26*(i+1),6.33),FL+R_*(i+1),FL+R_*(i+1)+.02)
for i in range(6): tr.solid(bx(9.98-.26*(i+1),6.73,9.98-.26*i+.02,Y2-t),LT+RU*(i+1),LT+RU*(i+1)+.02)
tr.out('Stair treads',D,'tread')
r=M();tx=lambda i:7.12+.26*(i+.5);tz=lambda i:FL+R_*(i+1)
for i in range(11): r.solid(bx(tx(i)-.02,6.335,tx(i)+.02,6.375),tz(i)-.12,RF+1.0 if tx(i)>7.37 else SB-.002)
for i,h_ in((0,1.9),(1,1.0),(4,1.5)): r.solid(bx(tx(i)+.02,6.335,tx(i+1)-.02,6.375),tz(i)+h_,tz(i)+h_+.04)
for i in range(6): r.solid(bx(9.85-.26*i-.02,6.685,9.85-.26*i+.02,6.725),LT+RU*(i+1)-.12,RF+1.0)
r.solid(bx(8.40,6.685,9.87,6.725),RF+.96,RF+1.0);r.solid(bx(7.39,6.335,9.87,6.375),RF+.96,RF+1.0);r.out('Stair tube screen',D,'steel')
B('Basin counter',D,'wall',9.47,6.42,FL,10.03,Y2-t,1.43);B('Basin counter top',D,'granite',9.43,6.42,1.43,10.03,Y2-t,1.46);B('Basin upstand',D,'marble',10.015,6.42,1.46,10.03,Y2-t,1.61)
dr_=M();w_=(Y2-t-6.42-.16)/3
for i in range(3): dr_.solid(bx(9.455,6.50+i*w_+.004,9.47,6.50+(i+1)*w_-.004),FL+.12,1.35)
dr_.out('Basin cabinet doors',D,'redwood')
def rr(x0,y0,x1,y1,r): return bx(x0+r,y0+r,x1-r,y1-r).buffer(r,8)
b_=rr(9.52,6.72,9.90,7.24,.09);M().solid(b_.difference(b_.buffer(-.02)),1.46,1.60).out('Wash basin',D,'ceramic');M().solid(b_.buffer(-.02),1.46,1.50).out('Wash basin floor',D,'ceramic')
tp=M();tp.solid(bx(9.93,6.965,9.96,6.995),1.46,1.73);tp.solid(bx(9.80,6.965,9.93,6.995),1.70,1.73);tp.out('Basin tap',D,'chrome');B('Mirror',D,'chrome',10.018,6.50,1.65,10.03,7.42,2.29)
NEWZ={o['n'] for o in O[_n0:]};FL,SB,RF=_k
# ---- terrace slab, solid parapets on the sides and back, low curb with railing on the front edges
GB=10.22  # back edge of the slanted roof: a shallow piece at the front, flat terrace behind
over=U(bx(-.18,-.35,11.68,4.0),bx(1.40,-.35,11.68,7.94),bx(2.23,-.35,11.68,11.30)).difference(bx(X4,GB,20,20)).difference(bx(X4,5.10,20,7.50)).difference(bx(6.67,Y3-t,20,20))
sx=7.12;tower=bx(sx,4.98,X4,Y2);hole=U(bx(sx+t,Yt,X4-t,6.385),bx(8.42,6.30,X4-t,Y2-t))
M().solid(over.difference(hole),SB,RF).out('Terrace slab',E_,'wall')
ring=over.difference(over.buffer(-.12,join_style=2)).difference(tower).difference(bx(6.55,GB,20,20));low=U(bx(1.52,7.7,2.23,8.1),bx(2.35,11.0,6.7,11.5))
hi=ring.difference(low);lo=ring.intersection(low)
M().solid(hi,RF,PT).out('Parapet',E_,'wall');M().solid(lo,RF,CB).out('Front curb',E_,'wall')
rl=M()
for x0,x1,y in((1.52,2.23,7.88),(2.35,7.1,11.24)):
    rl.solid(bx(x0,y-.025,x1,y+.025),4.43,4.47);n=round((x1-x0)/.12)
    for i in range(1,n): x=x0+(x1-x0)*i/n;rl.solid(bx(x-.01,y-.01,x+.01,y+.01),CB,4.43)
rl.out('Terrace railing',E_,'rail')
# ---- stair room, water tank
dy0,dy1=6.55,7.45;S=U(bx(sx,4.98,X4,Yt),bx(sx,Y2-t,X4,Y2),bx(sx,4.98,sx+t,dy0),bx(sx,dy1,sx+t,Y2),bx(X4-t,4.98,X4,Y2));dg=bx(sx,dy0,sx+t,dy1);slots=[(5.615+.276*i,5.75+.276*i) for i in range(6)];sw=U(*[bx(X4-t,a,X4,b) for a,b in slots])
M().bands([(RF,3.95,S),(3.95,5.8,S.difference(sw)),(5.8,5.88,S.difference(sw))]).out('Stair room walls',E_,'wall')
g=M()
for a,b in slots: g.solid(bx(X4-.13,a,X4-.115,b),3.95,5.88)
g.out('Stair tower slot glass',E_,'glass')
B('Stair room roof',E_,'wall',6.67,4.48,5.88,11.83,8.24,6.03)
door('terrace','y',sx+.115,dy0,dy1,RF,5.88,'dark',C=E_)
k=M();ty,tz_=7.43,6.56;NK=36
def sec(x,f):   # rounded top, fuller lower half, flat base on the roof
    P=[]
    for q in range(NK):
        a_=2*math.pi*q/NK;c_,s_=math.cos(a_),math.sin(a_);P.append((x,ty+.52*f*(abs(c_)**.8)*(1 if c_>=0 else -1),max(6.035,tz_+(.47*f*s_ if s_>=0 else -.58*abs(s_)**.62*(.9+.1*f)))))
    return P
xs=[(9.76,.86),(9.80,.95),(9.87,.985)]
for r_ in range(6):
    x0=9.92+r_*.205;xs+=[(x0,.985),(x0+.02,1.0),(x0+.15,1.0),(x0+.17,.985)]
xs+=[(11.13,.95),(11.17,.86)];SS=[sec(*q) for q in xs]
for A_,B_ in zip(SS,SS[1:]):
    for q in range(NK): k.f(A_[q],B_[q],B_[(q+1)%NK],A_[(q+1)%NK])
for S_,inv in((SS[0],False),(SS[-1],True)):
    c_=(S_[0][0],ty,tz_)
    for q in range(NK): k.f(*((c_,S_[q],S_[(q+1)%NK]) if not inv else (c_,S_[(q+1)%NK],S_[q])))
rod(k,(10.25,ty,6.98),(10.25,ty,7.06),.21,24);rod(k,(9.90,ty,6.90),(9.90,ty,7.02),.05,12);rod(k,(11.06,ty,6.92),(11.06,ty,7.02),.05,12)
k.out('Water tank',F_,'tank')
# ---- gable roof over the front bedroom: white slab with blue covering
ax=8.94;g_=.566;top=lambda x,y=0:5.39-g_*abs(x-ax);m1=lambda x,y=0:top(x)-.15;bot=lambda x,y=0:top(x)-.27
left=U(bx(5.97,11.32,ax,11.76),bx(6.36,GB,ax,11.33));right=bx(ax,GB,11.87,11.76)
wt=lambda x,y=0:top(x)-.08  # white roof surface, below the raised blue front edge
for n,q in(('left',left),('right',right)): M().solid(q,bot,m1).out('Gable slab '+n,E_,'wall');M().solid(q.intersection(bx(0,0,20,11.66)),m1,wt).out('Gable covering '+n,E_,'wall');M().solid(q.intersection(bx(0,11.66,20,12)),m1,top).out('Gable blue edge '+n,E_,'blue');M().solid(q.intersection(bx(0,0,20,GB+.08)),wt,lambda x,y=0:top(x)-.03).out('Gable back lip '+n,E_,'wall')
gw=M()
for a,b,y0,y1 in((6.67,ax,Y3-t,Y3),(ax,X4,Y3-t,Y3)): gw.solid(bx(a,y0,b,y1),SB,bot)
gw.out('Gable wall',E_,'wall')
v=M()
for u0,u1,z0,z1 in((8.72,8.78,4.43,5.0),(9.11,9.17,4.43,5.0),(8.78,9.11,4.43,4.49),(8.78,9.11,4.74,4.80)): v.solid(bx(u0,Y3,u1,Y3+.05),z0,min(z1,bot(u0)+.02,bot(u1)+.02))
for i in range(5): v.solid(bx(8.78,Y3,9.11,Y3+.03),4.505+i*.047,4.535+i*.047)
v.out('Gable ventilator',E_,'blue');B('Gable light',F_,'lamp',8.85,Y3,3.85,9.06,Y3+.07,4.06)
for n,a in(('living front',(4.46,Y3,3.60,5.06,Y3+.02,3.71,'y')),):
    x0,y0,z0,x1,y1,z1,_=a;B('Vent '+n,Bz,'wall',x0,y0,z0,x1,y1,z1);B('Vent '+n+' slot',Bz,'steel',x0+.07,y0,z0+.025,x1-.07,y1+.004,z1-.025)
B('Vent rear',Bz,'steel',2.5,-.015,3.45,3.2,0,3.58)
# ---- pipes, spouts, meter box (from the side and back photos)
w=M()
for x in(4.3,7.2,9.9): rod(w,(x,-.35,3.92),(x,-.80,3.90),.035,12)              # rear terrace spouts
rod(w,(2.23,10.9,3.88),(1.88,10.9,3.86),.03,12);rod(w,(7.51,13.70,3.08),(7.66,13.70,3.07),.03,12)   # front spouts
rod(w,(11.68,8.98,3.82),(11.93,8.98,3.81),.025,12);rod(w,(11.80,7.70,5.97),(12.12,7.70,5.96),.025,12)
rod(w,(1.05,-.10,.35),(1.05,-.10,2.15),.055,16);rod(w,(1.05,-.10,2.15),(1.05,-.10,2.25),.062,16);rod(w,(1.05,-.10,.38),(1.05,-.32,.16),.055,16)
px,py=11.37,7.42                                                              # tall pipe from the ground to above the tank
rod(w,(px,py,.10),(px,py,7.06),.028,14);rod(w,(px,py-.17,7.07),(px,py+.17,7.07),.024,12);rod(w,(11.08,ty,6.96),(px,py,6.96),.022,12);rod(w,(px,py,6.88),(11.95,py,6.88),.022,12)
rod(w,(px,py+.055,.10),(px,py+.055,4.40),.016,10)
for y_ in(6.95,6.86): rod(w,(11.385,y_,.55),(11.385,y_,1.76),.03,12);rod(w,(11.385,y_,.55),(11.43,y_,.42),.03,12);rod(w,(11.43,y_,.42),(11.43,y_,.08),.034,12)   # bathroom waste pipes
for y_,z0 in((3.29,.40),(2.13,.20)): rod(w,(X5+.045,y_,z0),(X5+.045,y_,1.29),.035,12)   # work area pipes
w.out('Pipes and spouts',F_,'pipe')
ch=M();cx_,cy_=12.0,Yt+.115;rod(ch,(cx_,cy_,1.22),(cx_,cy_,4.13),.095,24);rod(ch,(cx_,cy_,4.09),(cx_,cy_,4.15),.115,24)   # kitchen chimney
el=[(cy_+.17*(1-math.cos(a_)),4.13+.17*math.sin(a_)) for a_ in [k_*math.pi/12 for k_ in range(6)]]
for (y0_,z0_),(y1_,z1_) in zip(el,el[1:]): rod(ch,(cx_,y0_,z0_),(cx_,y1_,z1_),.095,24)
rod(ch,(cx_,el[-1][0]-.01,el[-1][1]),(cx_,cy_+.24,4.33),.10,24);ch.out('Chimney pipe',F_,'pipe')
rod(mo:=M(),(cx_,cy_+.235,4.329),(cx_,cy_+.245,4.331),.082,24);mo.out('Chimney mouth',F_,'steel')
B('Chimney box',F_,'pipe',cx_-.14,Yt,.92,cx_+.14,Yt+.22,1.25);B('Meter box',F_,'meter',.15,-.22,1.15,.62,0,1.95);M().solid(bx(.08,-.34,.69,0),lambda x,y:2.02+y*-.0+(y+.34)*.25,lambda x,y:2.04+(y+.34)*.25).out('Meter box shade',F_,'sheet')
EXTRA={'Porch lights','Gable light','Meter box','Meter box shade','Vent rear','Vent living front','Vent living front slot'}
O[:]=[o for o in O if o['n'] not in EXTRA]
import numpy as np
ZK=([0,.20,.38,.48,.55,1.2,2.6,3.72,3.82,4.5,5.88,6.03,8],[0,.20,.40,.45,.60,1.2,2.7,3.9,4.0,4.7,6.1,6.2,8.17])   # measured from photos -> printed on the drawings
for o in O:
    if o['n'] not in NEWZ: o['v']=[[a,b,round(float(np.interp(c,*ZK)),4) if c>0 else c] for a,b,c in o['v']]
json.dump(O,open(os.path.join(HERE,'house_geometry.json'),'w'),separators=(',',':'));print(len(O),'house parts')
