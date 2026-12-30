import os,sys;HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
from plotfit import *
B_a=[((0,0),(413,787)),((3.66,1.97),(504,826)),((4.86,1.97),(537,828)),((4.86,.5),(537,800)),((10.8,.5),(695,806)),((10.8,4.73),(693,877)),((12.53,4.73),(737,880)),((12.53,8.79),(733,949)),((7.47,8.79),(599,944)),((7.47,9.66),(598,960)),((3.66,9.66),(496,957)),((3.66,11.25),(495,983)),((0,11.25),(400,979))]
AW=np.array([b[0] for b in B_a],float);AI=np.array([b[1] for b in B_a],float)
QI=np.array([(74,1056),(700,375),(1258,512),(1073,969),(1947,943),(1952,997)],float)
Wb=np.array([(3.66,14.8),(7.47,14.49)])
G0=np.array([(-12.48,16.48),(10.29,-24.84),(32.35,-18.55),(25.6,9.1),(60.0,5.9),(60.2,9.2)])
def poly(Q): return [Q[0],Wb[0],Wb[1],Q[5],Q[4],Q[3],Q[2],Q[1]]
h1=cv2.findHomography(np.vstack([AW,G0]).astype(np.float32),np.vstack([AI,QI]).astype(np.float32))[0].ravel()[:8]
def res(Q,L):
    d=dims(Q[:4],L);d['s34strip']=(D(Q[3],Q[4]),34.64);d['strip']=(D(Q[4],Q[5]),3.3);d['b53']=(D(Wb[1],Q[5]),53.01);d['s52']=(yon(Wb[1],Q[5],12.53)-8.79,5.2);return d
def fit(L,ar=0,wa=.02):
    def R(z):
        ha=z[:8]*h1;hb=z[8:16]*h0;Q=z[16:].reshape(6,2)
        return np.r_[(H(ha,np.vstack([AW,Q]))-np.vstack([AI,QI])).ravel()*wa,(H(hb,np.vstack([BW,Q[:4]]))-np.vstack([BI,PI])).ravel()*wa,[25*(a-b) for a,b in res(Q,L).values()],ar*(area(poly(Q))-1215)]
    s=least_squares(R,np.r_[np.ones(16),G0.ravel()],x_scale='jac',max_nfev=4000);return s.x[:8]*h1,s.x[8:16]*h0,s.x[16:].reshape(6,2),s
if __name__=='__main__':
    for L in(47.16,47.18):
        ha,hb,Q,s=fit(L);print(L,'cost',round(s.cost,3),'AREA (not fitted)',round(area(poly(Q)),2),np.round(Q,2).tolist());print({k:(round(float(a),2),b) for k,(a,b) in res(Q,L).items()})
        print('photo a residual px',np.round(np.linalg.norm(H(ha,np.vstack([AW,Q]))-np.vstack([AI,QI]),axis=1),1))
