import os,sys;HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
import numpy as np
from scipy.optimize import least_squares
from cam import rot,unpack
a=lambda X,Y:(100+X/3,220+Y/3);b=lambda X,Y:(540+X/3,400+Y/3);d=lambda X,Y:(100+X/4,440+Y/4)
v0=np.load(os.path.join(HERE,'cams.npy'));print({k:round(float(x),2) for k,x in unpack(v0)[2].items()})
U=dict(yb=9.5,yp1=7.9,zpt=4.5,zpb=3.75,yt0=7.74,yt1=5.0,ztf=5.9,ztb=5.8,yrf=8.2,zsl=5.0,ysl=9.5,xsl=11.6,ys0=7.1,ys5=5.4,zst=5.8,zsb=3.7,zw0=2.05,zw1=2.6,zg=1.9,yg=4.3,y1=1.23,ztk=1.1,xt0=16.,yt0k=14.,yt1k=11.5,yrs0=6.2,xrs=11.4,zrs=3.5,zre=2.7,xre=15.,yre=5.6,zap=5.39,zel=3.73,xel=11.87,yf=11.76,w0=6.1,w1=6.8)
N=list(U)
P=[ # px, x,y,z, weight(x,y)
 (a(818,935),12.02,10.07,2.6),(a(1105,942),12.02,8.57,2.6),(a(818,1205),12.02,10.07,.95),(a(1100,1210),12.02,8.57,.95),
 (a(760,905),12.22,10.32,2.72),(a(1152,915),12.22,8.32,2.72),
 (b(535,850),13.42,5.21,.48),(b(518,935),13.42,5.21,0),(b(372,815),11.33,5.21,.48),(b(1498,430),13.42,0,None),(b(1445,430),13.42,.23,None),(b(1294,565),13.42,'y1','zg'),(b(713,550),13.42,'yg','zg'),
 (a(1427,960),11.33,'w1','zw1'),(a(1553,963),11.33,'w0','zw1'),(a(1427,1058),11.33,'w1','zw0'),(a(1553,1062),11.33,'w0','zw0'),
 (a(80,1305),6.92,13.76,.31),(a(62,848),7.51,13.87,3.21),(a(62,893),7.51,13.87,2.96),(a(612,800),11.33,11.10,None),
 (a(455,437),8.94,'yf','zap'),(a(512,690),'xel','yf','zel'),(a(718,470),8.94,'yb','zap'),(a(790,700),'xel','yb','zel'),
 (a(1318,580),11.68,'yp1','zpt'),(a(1310,737),11.68,'yp1','zpb'),(a(755,560),11.68,'yb','zpt'),(a(1262,560),11.33,7.74,None),(a(1756,600),11.33,4.98,None),
 (a(1370,325),11.33,'ys0','zst'),(a(1650,338),11.33,'ys5','zst'),(a(1362,692),11.33,'ys0','zsb'),(a(1640,703),11.33,'ys5','zsb'),
 (a(1195,258),11.83,'yrf','ztf'),(a(1195,290),11.83,'yrf',5.88),(a(990,430),11.83,'ysl','zsl')]
I0=np.array([603,693.])
base=np.array([[0,-1.,0],[0,0,-1],[-1,0,0]])  # looking toward -X; right = +Y blender (rear)
base=np.array([[0,1.,0],[0,0,-1],[-1,0,0]])
def proj(c,X): Q=rot(c[1:4])@base@(X-c[4:7]);return np.array([c[7]+c[0]*Q[0]/Q[2],c[8]+c[0]*Q[1]/Q[2]])
def res(v,full=False):
    c=v[:9];s=dict(zip(N,v[9:]));g=lambda t:s[t] if isinstance(t,str) else t;o=[]
    for p,x,y,z in P:
        q=proj(c,np.array([g(x),-g(y),g(z) if z is not None else 3.]));e=q-np.array(p)
        if z is None:e[1]=0
        o+=list(e)
    if not full:o+=[(s[n]-U[n])*.25 for n in N]+[(c[7]-603)*.08,(c[8]-693)*.04,(1.55-c[6])*1.]
    return np.array(o)
def solve():
    best=None
    for f in(900,1300,1800):
        for D in(25,32,40):
            v=np.r_[[f,0,0,0,11.33+D,-13,1.6,603,693],[U[n] for n in N]]
            try:r=least_squares(res,v,loss='soft_l1',f_scale=3,x_scale=np.r_[[100,.1,.1,.1,3,3,1,20,20],[.3]*len(N)],max_nfev=3000)
            except Exception as e: continue
            if best is None or r.cost<best.cost:best=r
    return best
if __name__=='__main__':
    r=solve();v=r.x;np.save(os.path.join(HERE,'camC.npy'),v);print('cam',np.round(v[:9],3),'cost',r.cost)
    J=r.jac;cov=np.linalg.pinv(J.T@J)*4;print({n:(round(v[9+i],2),round(cov[9+i,9+i]**.5,2)) for i,n in enumerate(N)})
    e=res(v,True).reshape(-1,2)
    for q,p in zip(e,P): print(p[1:],np.round(q,1)) if np.hypot(*q)>3 else None
    print('rms',np.sqrt((e**2).mean()))
