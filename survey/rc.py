import os,sys;HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
from camC import *
v=np.load(os.path.join(HERE,'camC.npy'));c=v[:9];Rm=rot(c[1:4])@base
def ray(p): d=Rm.T@np.array([(p[0]-c[7])/c[0],(p[1]-c[8])/c[0],1.]);return c[4:7],d
def onx(p,x): o,d=ray(p);t=(x-o[0])/d[0];q=o+t*d;return round(-q[1],2),round(q[2],2)
def ony(p,y): o,d=ray(p);t=(-y-o[1])/d[1];q=o+t*d;return round(q[0],2),round(q[2],2)
def onz(p,z): o,d=ray(p);t=(z-o[2])/d[2];q=o+t*d;return round(q[0],2),round(-q[1],2)
