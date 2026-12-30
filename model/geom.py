import json,math
from shapely.geometry import Polygon,box,MultiPolygon
from shapely.ops import unary_union
from shapely import constrained_delaunay_triangles as cdt
# plan coords: x right, y down (as on the drawing). Blender: X=x, Y=-y, Z up from ground
O=[]
def add(name,coll,mat,V,F): O.append(dict(n=name,c=coll,m=mat,v=[[round(a,4),round(-b,4),round(c,4)] for a,b,c in V],f=F))
def polys(g): return [p for p in (g.geoms if hasattr(g,'geoms') else [g]) if p.geom_type=='Polygon' and p.area>1e-6]
class M:
    def __init__(s): s.V=[];s.F=[];s.k={}
    def v(s,p):
        q=tuple(round(a,4) for a in p)
        if q not in s.k: s.k[q]=len(s.V);s.V.append(q)
        return s.k[q]
    def f(s,*p):
        i=[s.v(a) for a in p]
        if len(set(i))>2: s.F.append(i)
    def cap(s,g,z,up):   # z: number or function(x,y); y gets mirrored so orientation flips
        fz=z if callable(z) else (lambda x,y:z)
        for P in polys(g):
            for t in cdt(P).geoms:
                c=list(t.exterior.coords)[:3]
                a=(c[1][0]-c[0][0])*(c[2][1]-c[0][1])-(c[1][1]-c[0][1])*(c[2][0]-c[0][0])
                if (a<0)!=up: c=c[::-1]
                s.f(*[(x,y,fz(x,y)) for x,y in c])
    def side(s,g,z0,z1):
        f0=z0 if callable(z0) else (lambda x,y:z0);f1=z1 if callable(z1) else (lambda x,y:z1)
        for P in polys(g):
            P=P.simplify(0)
            for r in [P.exterior]+list(P.interiors):
                c=list(r.coords);ccw=r.is_ccw;ext=r is P.exterior
                if ccw==(r.equals(P.exterior)): c=c[::-1]
                for a,b in zip(c,c[1:]): s.f((a[0],a[1],f0(*a)),(b[0],b[1],f0(*b)),(b[0],b[1],f1(*b)),(a[0],a[1],f1(*a)))
    def solid(s,g,z0,z1): s.cap(g,z0,False);s.cap(g,z1,True);s.side(g,z0,z1);return s
    def bands(s,L): # [(z0,z1,poly)] contiguous, hidden faces removed
        for i,(a,b,g) in enumerate(L):
            s.side(g,a,b);lo=L[i-1][2] if i else Polygon();hi=L[i+1][2] if i+1<len(L) else Polygon()
            s.cap(g.difference(lo),a,False);s.cap(g.difference(hi),b,True)
        return s
    def out(s,n,c,m): add(n,c,m,s.V,s.F)
def bx(x0,y0,x1,y1): return box(min(x0,x1),min(y0,y1),max(x0,x1),max(y0,y1))
def B(n,c,m,x0,y0,z0,x1,y1,z1): M().solid(bx(x0,y0,x1,y1),min(z0,z1),max(z0,z1)).out(n,c,m)
def U(*a): return unary_union(a)
def rod(m,p,q,r,n=10):
    import numpy as np
    p,q=np.array(p,float),np.array(q,float);d=(q-p)/np.linalg.norm(q-p);a=np.cross(d,[0,0,1]) if abs(d[2])<.9 else np.cross(d,[1,0,0]);a/=np.linalg.norm(a);b=np.cross(d,a)
    R=[[tuple(e+r*(math.cos(t)*a+math.sin(t)*b)) for t in [2*math.pi*i/n for i in range(n)]] for e in(p,q)]
    for i in range(n): j=(i+1)%n;m.f(R[0][j],R[0][i],R[1][i],R[1][j])
    m.f(*R[0]);m.f(*R[1][::-1])
