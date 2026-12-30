"""Draw the model's outlines in red over the owner's three outside photos. A software check, not a render.
Run: python checks/overlay.py      Output: checks/out/overlay_*.png
"""
import json,cv2,os,sys,numpy as np
from PIL import Image,ImageOps
HERE=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.dirname(HERE);sys.path.insert(0,os.path.join(ROOT,'survey'))
from cam import *
import cam as _cam
v=np.load(os.path.join(ROOT,'survey','cams6.npy'));A,Bc,s=unpack(v)
col=dict(redwood=(90,35,25),tread=(95,70,62),ceramic=(245,245,245),pebble=(240,240,238),wall=(240,238,232),navy=(35,45,65),beige=(190,180,140),teak=(150,85,40),dark=(60,40,38),glass=(90,120,120),blue=(30,75,135),steel=(40,40,45),rail=(70,50,48),marble=(165,175,175),granite=(50,55,55),tile=(200,195,185),lamp=(255,240,170),lampoff=(230,230,220),tank=(225,222,205),pipe=(225,225,220),sheet=(70,80,90),gravel=(130,130,125),earth=(150,95,65),grass=(90,130,60),land=(110,125,80),chrome=(200,200,200),wood=(130,75,40),step=(140,130,125),paver=(180,165,145),plinth=(90,90,90),meter=(215,205,165),brick=(150,70,50),road=(60,60,65),block=(150,150,155),line=(255,255,120))
G=json.load(open(os.path.join(ROOT,'model','house_geometry.json')))+[o for o in json.load(open(os.path.join(ROOT,'model','site_geometry.json'))) if 'v' in o and o['c']=='07 Site']
def zbuf(cam,ce,W,H,sc):
    img=np.zeros((H,W,3),np.uint8);Z=np.full((H,W),1e9,np.float32);Rm=rot(cam[1:4])@R0;L=np.array([-.4,-.75,.6]);L/=np.linalg.norm(L);idm=np.full((H,W),-1,np.int32);nrm=np.zeros((H,W,3),np.float32)
    for oi,o in enumerate(G):
        P=np.array(o['v']);C=(P-cam[4:7])@Rm.T;c=np.array(col[o['m']],float)
        for f in o['f']:
            q=C[f];n=np.cross(P[f[1]]-P[f[0]],P[f[2]]-P[f[0]]);l=np.linalg.norm(n)
            if l<1e-12: continue
            n=n/l;out=[]
            for i in range(len(q)):
                a,b=q[i-1],q[i]
                if (a[2]>.2)!=(b[2]>.2): out.append(a+(b-a)*(.2-a[2])/(b[2]-a[2]))
                if b[2]>.2: out.append(b)
            if len(out)<3: continue
            q=np.array(out);uv=np.stack([(ce[0]+cam[0]*q[:,0]/q[:,2])*sc,(ce[1]+cam[0]*q[:,1]/q[:,2])*sc],1)
            x0,y0=np.floor(uv.min(0)).astype(int);x1,y1=np.ceil(uv.max(0)).astype(int)+1;x0,y0=max(x0,0),max(y0,0);x1,y1=min(x1,W),min(y1,H)
            if x1<=x0 or y1<=y0: continue
            m=np.zeros((y1-y0,x1-x0),np.uint8);cv2.fillPoly(m,[np.round((uv-[x0,y0])*16).astype(np.int32)],1,shift=4)
            nc=Rm@n;d=nc@q[0]
            if abs(d)<1e-9: continue
            X,Y=np.meshgrid((np.arange(x0,x1)+.0)/sc,(np.arange(y0,y1)+.0)/sc);iz=(nc[0]*(X-ce[0])/cam[0]+nc[1]*(Y-ce[1])/cam[0]+nc[2])/d
            with np.errstate(divide='ignore'): z=np.where(iz>1e-6,1/iz,1e9)
            t=(m>0)&(z<Z[y0:y1,x0:x1]-1e-3);Z[y0:y1,x0:x1][t]=z[t];img[y0:y1,x0:x1][t]=np.clip(c*(.55+.45*max(0,n@L)),0,255);idm[y0:y1,x0:x1][t]=oi;nrm[y0:y1,x0:x1][t]=n
    e=(np.abs(nrm-np.roll(nrm,1,0)).sum(2)>.3)|(np.abs(nrm-np.roll(nrm,1,1)).sum(2)>.3)|(idm!=np.roll(idm,1,0))|(idm!=np.roll(idm,1,1))
    return img,e,Z

def side_camera():
    # solved from the side photo at photo heights (camC.npy), then re-aimed for the printed heights
    c=np.load(os.path.join(ROOT,'survey','cam_side.npy'));base=np.array([[0,1.,0],[0,0,-1],[-1,0,0]]);return c,_cam.rot(c[1:4])@base
if __name__=='__main__':
    OUT=os.path.join(HERE,'out');os.makedirs(OUT,exist_ok=True);PH=os.path.join(ROOT,'photos','house')
    for nm,f,cm,ce,W0,cr in(('front_day','front_day.png',A,CA,2212,(700,730,1850,1420)),('front_evening','front_evening.png',Bc,CB,960,(30,390,960,1000))):
        im=ImageOps.exif_transpose(Image.open(os.path.join(PH,f))).convert('RGB');sc=1 if nm=='front_day' else 1.6;im=np.array(im.resize((int(W0*sc),int(im.height*W0/im.width*sc)),Image.LANCZOS))
        r,e,_=zbuf(cm,ce,im.shape[1],im.shape[0],sc);o=im.copy();o[e]=(255,0,0);x0,y0,x1,y1=[int(k*sc) for k in cr];cv2.imwrite(os.path.join(OUT,f'overlay_{nm}.png'),o[y0:y1,x0:x1][:,:,::-1])
    c,Rm=side_camera();keep=rot;rot=lambda r:Rm@R0.T
    im=np.array(ImageOps.exif_transpose(Image.open(os.path.join(PH,'side_right_yard.jpg'))).convert('RGB'));sc=2;im=cv2.resize(im,None,fx=sc,fy=sc,interpolation=cv2.INTER_CUBIC)
    r,e,_=zbuf(np.r_[c[0],0,0,0,c[4:7]],(c[7],c[8]),im.shape[1],im.shape[0],sc);o=im.copy();o[e]=(255,0,0);cv2.imwrite(os.path.join(OUT,'overlay_side.png'),o[440:1500,180:2140][:,:,::-1]);rot=keep
    print('written to',OUT)
