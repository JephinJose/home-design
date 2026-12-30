import os
import numpy as np
from scipy.optimize import least_squares
pa=lambda x,y:(730+x*.38667,770+y*.38667);pb=lambda x,y:(1200+x*.42,770+y*.42)
pc=lambda x,y:(50+x*.34,410+y*.34);pd=lambda x,y:(380+x*.38,410+y*.38)
CA=(1106,829.5);CB=(480,640)
# unknown scalars: name -> start
S0=dict(pu=2.95,pt=3.2,zpb=.25,zpl=.5,zfl=.6,zs=3.6,ys=11.63,zst=2.8,zwt=2.7,zws=1.2,dl=5.2,dr=6.45,zdt=2.7,a1=3.0,a2=3.45,b1=4.1,b2=4.55,znt=2.7,zns=.95,
 xpl=1.7,xpr=7.6,yp=14.1,xap=9.,yg=11.8,zap=5.8,xer=12.1,zer=3.9,xel=5.9,zel=3.9,xvl=8.6,xvr=9.,zvb=4.4,xll=2.1,yll=11.4,zlt=4.9,zlf=4.2,xdl=1.3,ydl=8.0,zdp=4.6,zdf=4.1,xbl=-.3,ybl=4.1,zbt=4.4,zbb=3.8,
 xsl=6.2,xsr=11.8,ysf=8.2,ysb=4.5,zst2=6.2)
N=list(S0);R=[]
def o(c,p,x,y,z,w=1): R.append((c,p,x,y,z,w))
for f in(0,):
    o('A',pa(541,1455),2.41,13.75,0);o('B',pc(943,1338),2.41,13.75,0);o('A',pa(610,1447),2.64,13.75,0);o('B',pc(1012,1332),2.64,13.75,0)
    o('A',pa(556,553),2.41,13.75,'pu');o('B',pc(948,392),2.41,13.75,'pu');o('A',pa(624,558),2.64,13.75,'pu')
    o('A',pb(516,1308),6.67,13.75,0);o('B',pd(953,1132),6.67,13.75,0);o('A',pb(576,1305),6.90,13.75,0);o('B',pd(1026,1135),6.90,13.75,0)
    o('A',pb(481,516),6.67,13.75,'pu');o('B',pd(960,418),6.67,13.75,'pu');o('A',pb(540,516),6.90,13.75,'pu');o('B',pd(1003,424),6.90,13.75,'pu')
    o('A',pa(541,1352),2.41,13.75,'zpb');o('B',pc(943,1228),2.41,13.75,'zpb');o('A',pb(576,1224),6.90,13.75,'zpb');o('B',pd(1024,1056),6.90,13.75,'zpb')
    o('A',pb(1318,1125),11.33,11.10,'zpl');o('B',pd(1337,960),11.33,11.10,'zpl');o('A',pb(1336,1228),11.35,11.12,0);o('B',pd(1352,1046),11.35,11.12,0);o('A',pb(1265,478),11.33,11.10,'zs');o('B',pd(1313,448),11.33,11.10,'zs')
    o('A',pb(692,1250),8.08,'ys',0);o('A',pb(1068,1240),9.92,'ys',0);o('B',pd(1203,1058),9.92,'ys',0);o('A',pb(1045,1240),9.75,'ys',0);o('B',pd(1183,1058),9.75,'ys',0);o('A',pb(1000,660),9.75,'ys','zst');o('B',pd(1168,582),9.75,'ys','zst');o('A',pb(683,660),8.25,'ys','zst')
    o('A',pb(957,672),9.75,11.1,'zwt');o('A',pb(978,970),9.75,11.1,'zws');o('B',pd(1103,592),9.75,11.1,'zwt');o('B',pd(1112,832),9.75,11.1,'zws')
    o('A',pb(52,658),'dl',11.1,'zdt');o('A',pb(62,1133),'dl',11.1,'zfl');o('B',pd(425,557),'dl',11.1,'zdt');o('B',pd(430,972),'dl',11.1,'zfl');o('A',pb(315,658),'dr',11.1,'zdt');o('A',pb(331,1131),'dr',11.1,'zfl');o('B',pd(635,565),'dr',11.1,'zdt');o('B',pd(640,965),'dr',11.1,'zfl')
    o('A',pa(705,715),'a1',11.1,'znt');o('A',pa(699,1172),'a1',11.1,'zns');o('A',pa(835,715),'a2',11.1,'znt');o('A',pa(835,1170),'a2',11.1,'zns');o('B',pc(1052,605),'a2',11.1,'znt');o('B',pc(1050,1035),'a2',11.1,'zns')
    o('A',pa(993,715),'b1',11.1,'znt');o('A',pa(995,1168),'b1',11.1,'zns');o('A',pa(1125,715),'b2',11.1,'znt');o('A',pa(1128,1168),'b2',11.1,'zns');o('B',pc(1198,612),'b1',11.1,'znt');o('B',pc(1196,1030),'b1',11.1,'zns');o('B',pc(1312,617),'b2',11.1,'znt');o('B',pc(1312,1030),'b2',11.1,'zns')
    o('A',pa(392,552),'xpl','yp','pu');o('A',pa(394,482),'xpl','yp','pt');o('B',pc(782,368),'xpl','yp','pu');o('B',pc(782,290),'xpl','yp','pt');o('A',pb(700,517),'xpr','yp','pu');o('A',pb(698,452),'xpr','yp','pt');o('B',pd(1138,425),'xpr','yp','pu');o('B',pd(1135,367),'xpr','yp','pt')
    o('A',pb(808,35),'xap','yg','zap');o('B',pd(1055,45),'xap','yg','zap');o('A',pb(1440,408),'xer','yg','zer');o('B',pd(1476,385),'xer','yg','zer');o('A',pb(183,393),'xel','yg','zel');o('B',pd(575,318),'xel','yg','zel')
    o('A',pb(720,270),'xvl',11.1,'zvb');o('A',pb(813,270),'xvr',11.1,'zvb');o('B',pd(948,245),'xvl',11.1,'zvb');o('B',pd(1014,252),'xvr',11.1,'zvb')
    o('A',pa(487,248),'xll','yll','zlt');o('B',pc(727,108),'xll','yll','zlt');o('A',pa(520,367),2.41,'yll','zlf',.5);o('B',pc(727,300),'xll','yll',3.9,.5)
    o('A',pa(302,382),'xdl','ydl','zdp');o('B',pc(408,268),'xdl','ydl','zdp');o('A',pa(300,525),'xdl','ydl','zbb');o('B',pc(408,425),'xdl','ydl','zbb')
    o('A',pa(38,480),'xbl','ybl','zbt');o('A',pa(35,612),'xbl','ybl','zbb');o('B',pc(52,390),'xbl','ybl','zbt');o('B',pc(52,518),'xbl','ybl','zbb')
    o('A',pa(47,1200),0,3.8,'zpl');o('B',pc(68,1057),0,3.8,'zpl');o('B',pc(753,1113),2.41,11.1,'zpl',.5);o('A',pa(322,1215),1.58,7.74,'zpl',.5)
    o('A',pb(148,55),'xsl','ysf','zst2');o('A',pb(1052,82),'xsr','ysf','zst2');o('A',pb(28,185),'xsl','ysb','zst2');o('B',pd(385,58),'xsl','ysf','zst2');o('B',pd(180,195),'xsl','ysb','zst2')
def rot(r):
    t=np.linalg.norm(r);
    if t<1e-9:return np.eye(3)
    k=r/t;K=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]);return np.eye(3)+np.sin(t)*K+(1-np.cos(t))*K@K
R0=np.array([[1,0,0],[0,0,-1.],[0,1,0]]) # cam x right, y down, z forward; world X, Y(up north = -plan y), Z
R0=np.array([[1,0,0],[0,0,-1.],[0,1.,0]])
def proj(cam,X,c):
    f=cam[0];Q=rot(cam[1:4])@R0@(X-cam[4:7]);return np.array([c[0]+f*Q[0]/Q[2],c[1]+f*Q[1]/Q[2]])
def unpack(v): return v[:7],v[7:14],dict(zip(N,v[14:]))
def res(v,full=False):
    A,Bc,s=unpack(v);out=[]
    g=lambda t:s[t] if isinstance(t,str) else t
    for c,p,x,y,z,w in R:
        X=np.array([g(x),-g(y),g(z)]);q=proj(A if c=='A' else Bc,X,CA if c=='A' else CB);sc=1. if c=='A' else 1.8
        out+=list((q-np.array(p))*w*sc)
    if not full: out+=[(s[n]-S0[n])*.3 for n in N]
    return np.array(out)
if __name__=='__main__':
    best=None
    for fa in(1500,1900):
        for fb in(900,1150):
            v=np.array([fa,0,0,0,5,-26,1.6,fb,0,.2,0,0,-24,1.6]+[S0[n] for n in N],float)
            r=least_squares(res,v,loss='soft_l1',f_scale=3,x_scale=np.array([100,.1,.1,.1,1,1,1]*2+[.3]*len(N)),max_nfev=3000)
            if best is None or r.cost<best.cost:best=r
            print(fa,fb,round(r.cost,1))
    A,Bc,s=unpack(best.x);print('A',np.round(A,3));print('B',np.round(Bc,3))
    J=best.jac;cov=np.linalg.pinv(J.T@J)*4
    print({n:(round(s[n],2),round(float(cov[14+i,14+i]**.5),2)) for i,n in enumerate(N)})
    e=res(best.x,True).reshape(-1,2)
    for r_,q in zip(R,e):
        if np.hypot(*q)>6: print('off',r_[0],r_[2:5],np.round(q,1))
    print('rms',np.sqrt((e**2).mean()));np.save(os.path.join(os.path.dirname(os.path.abspath(__file__)),'cams.npy'),best.x)
