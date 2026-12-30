import numpy as np
from scipy.optimize import least_squares
bw=[((0,0),(647,977)),((3.66,1.97),(783,1040)),((4.86,1.97),(835,1040)),((4.86,.5),(836,993)),((10.8,.5),(1079,997)),((10.8,4.73),(1078,1110)),((12.53,4.73),(1145,1112)),((12.53,8.79),(1144,1219)),((7.47,8.79),(938,1216)),((7.47,9.66),(937,1240)),((3.66,9.66),(783,1236)),((3.66,11.25),(783,1276)),((0,11.25),(638,1274))]
BW=np.array([b[0] for b in bw],float);BI=np.array([b[1] for b in bw],float)
PI=np.array([(157,1387),(1073,323),(1943,521),(1661,1241)],float)
def H(h,p): h=np.append(h,1).reshape(3,3);q=np.c_[p,np.ones(len(p))]@h.T;return q[:,:2]/q[:,2:]
D=lambda a,b:np.hypot(*(np.array(a)-b))
S=[(0,15.18),(3.66,14.80),(7.47,14.49),(12.53,13.99)]
def xon(a,b,v): t=(v-a[1])/(b[1]-a[1]);return a[0]+t*(b[0]-a[0])
def yon(a,b,u): t=(u-a[0])/(b[0]-a[0]);return a[1]+t*(b[1]-a[1])
def area(P): x,y=np.array(P).T;return .5*abs(np.dot(x,np.roll(y,-1))-np.dot(y,np.roll(x,-1)))
def dims(P,L):  # P0..P3 , L=side readings
    P0,P1,P2,P3=P;A=np.array([3.66,14.80])
    return dict(left=(D(P0,P1),L),top=(D(P1,P2),22.93),right=(D(P2,P3),28.46),bl=(D(P0,A),16.23),s34=(-xon(P0,P1,0),3.4),s96=(-xon(P0,P1,11.25),9.6),s617=(-yon(P0,P1,0),6.17),s393=(yon(P0,A,0)-11.25,3.93),s142=(xon(P2,P3,4.73)-12.53,14.2),s1315=(xon(P2,P3,8.79)-12.53,13.15),s2519=(.5-yon(P1,P2,10.8),25.19))
P_=np.array([(-12.48,16.48),(10.29,-24.84),(32.3,-18.2),(25.55,9.4)])
import cv2
h0=cv2.findHomography(np.vstack([BW,P_]).astype(np.float32),np.vstack([BI,PI]).astype(np.float32))[0].ravel()[:8]
def run(L,wi=.05,skip=()):
    def R(z):
        h=z[:8]*h0;P=z[8:].reshape(4,2)
        return np.r_[(H(h,BW)-BI).ravel()*wi,(H(h,P)-PI).ravel()*wi]if 0 else np.r_[(H(h,np.vstack([BW,P]))-np.vstack([BI,PI])).ravel()*wi,[25*(a-b) for k,(a,b) in dims(P,L).items() if k not in skip]]
    s=least_squares(R,np.r_[np.ones(8),P_.ravel()],x_scale='jac',max_nfev=4000);return s.x[:8]*h0,s.x[8:].reshape(4,2),s
if __name__=='__main__':
    for L in(47.16,47.18,47.26):
        for sk in((),('s142',),('top',)):
            h,P,s=run(L,skip=sk);d=dims(P,L)
            print(L,sk,np.round(P,2).tolist(),'cost',round(s.cost,2),{k:(round(a,2),b) for k,(a,b) in d.items()});print('   photo residual px',np.round(np.abs(H(h,np.vstack([BW,P]))-np.vstack([BI,PI])).max(1),1))
