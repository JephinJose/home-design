import os,sys;HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
from plotfit2 import *
ha,hb,Q,s=fit(47.18,ar=.35);print('area',area(poly(Q)),{k:round(float(a-b),3) for k,(a,b) in res(Q,47.18).items()});print(np.round(Q,3).tolist())
np.save(os.path.join(HERE,'plot_corners.npy'),Q);np.save(os.path.join(HERE,'site_photo_a.npy'),ha);np.save(os.path.join(HERE,'site_photo_b.npy'),hb)
inv=lambda h,p:H(np.linalg.inv(np.append(h,1).reshape(3,3)).ravel()[:8]/np.linalg.inv(np.append(h,1).reshape(3,3))[2,2],np.array(p,float))
if __name__=='__main__':
    P0,P1,P2,P3,P4,P5=Q
    B=dict(soak=[(858,778),(898,779),(898,805),(858,804)],sept=[(856,818),(897,819),(897,900),(856,899)],filt=[(1181,806),(1255,807),(1253,852),(1181,850)],rain=[(1273,808),(1392,809),(1391,854),(1273,853)],perc=[(1413,810),(1481,811),(1481,858),(1412,857)],circ=[(870,638),(1010,648),(1115,695),(1180,755),(1217,850),(1205,915),(1150,985),(700,1012),(850,1062),(960,1052),(1070,1022),(590,905),(625,960),(615,720),(690,680),(790,648),(580,760)],perm=[(255,1348),(1092,383),(1862,560),(1580,1293)],top25=[(1092,330)],v8=[(835,775),(842,560)])
    for k,v in B.items(): print(k,np.round(inv(hb,v),2).tolist())
    A=dict(soak=[(555,660),(582,662),(581,679),(555,678)],sept=[(553,687),(579,688),(578,741),(552,740)],filt=[(768,682),(814,685),(812,715),(766,712)],rain=[(826,685),(903,688),(902,718),(825,715)],perc=[(917,689),(962,691),(960,721),(916,719)],near=[(1348,684),(1568,691),(1568,812),(1346,804)],roadL=[(1929,832),(1960,1080)],roadR=[(2036,832),(2065,1078)],roadR2=[(2017,832),(2048,1078)],line42=[(1956,1050),(2064,1049)],post=[(1612,1013)],perm=[(140,1030),(712,413),(1206,537),(1017,1003)],band=[(74,1070),(2010,1003),(1000,1035)],tk=[(1960,813)],pu=[(2025,1097)],sp=[(1425,1072)],circ=[(585,572),(660,585),(735,625),(775,665),(788,720),(780,760),(735,805)])
    for k,v in A.items(): print('A',k,np.round(inv(ha,v),2).tolist())
    c=inv(hb,B['circ'][:11]);f=lambda q:np.hypot(c[:,0]-q[0],c[:,1]-q[1])-q[2]
    r=least_squares(f,[6,-5,8],loss='soft_l1',f_scale=.2);print('circle',r.x.round(2),f(r.x).round(2))
    print('perm offs',[round(float(np.linalg.norm(0)),1)])
