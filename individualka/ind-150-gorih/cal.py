import numpy as np,cv2
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro
# world X right, Y up, Z to viewer (m)
def proj(p,P):
    f,k=p[0]*1000,p[1]; R=Ro.from_rotvec(p[2:5]).as_matrix(); C=p[5:8]
    q=(P-C)@R.T; x=q[:,0]/-q[:,2]; y=-q[:,1]/-q[:,2]; r=x*x+y*y; s=1+k*r
    return np.c_[756+f*x*s,1008+f*y*s]
# p[8:]=a,h0,top,W,rim
px=[];wp=[]
def ad(u,v,fn): px.append((u,v));wp.append(fn)
xs=[lambda p:0,lambda p:p[8],lambda p:p[8]+.6,lambda p:p[11]]
for f,uv in zip(xs,[(495,720),(668,714),(928,709),(1186,705)]): ad(*uv,lambda p,f=f:(f(p),p[9]+1.2,0))
for f,uv in zip(xs,[(554,1178),(690.7,1176.7),(908,1168.7),(1120,1163.3)]):
    if uv[0]!=554: ad(*uv,lambda p,f=f:(f(p),p[9],0))
for f,uv in zip(xs[1:],[(694.7,1263),(904.7,1260),(1111,1255)]): ad(*uv,lambda p,f=f:(f(p),0,0))
for f,uv in zip(xs,[(420,38),(635,28),(956,28),(1273,25)]): ad(*uv,lambda p,f=f:(f(p),p[10],0))
ad(541,1087,lambda p:(0,p[12],0))
L=[]  # line constraints: pixel lies on projected line A->B
def ln(uv,A,B): L.append((uv,A,B))
for uv in [(1350,695),(1511,686)]: ln(uv,lambda p:(p[11],p[9]+1.2,0),lambda p:(p[11],p[9]+1.2,.8))
for uv in [(353,1450),(165,1812)]: ln(uv,lambda p:(0,p[12],0),lambda p:(0,p[12],1.2))
def res(p):
    P=np.array([f(p) for f in wp]);r=(proj(p,P)-np.array(px)).ravel()
    e=[]
    for uv,A,B in L:
        a,b=proj(p,np.array([A(p),B(p)],float)); d=(b-a)/np.linalg.norm(b-a); w=np.array(uv)-a; e.append(d[0]*w[1]-d[1]*w[0])
    return np.r_[r,e,p[1]*50,(p[11]-1.6)*100]
best=None
for tilt in(-.1,-.3):
  for cz in(1.6,2.3):
    p0=np.r_[1.1,0,tilt*-1,0,0,.8,1.6,cz,.4,.23,2.5,1.6,.58]
    for sg in(1,-1):
        p0[2]=sg*abs(tilt); s=least_squares(res,p0,loss='soft_l1')
        if best is None or s.cost<best.cost: best=s
p=best.x; print(best.cost); print(np.round(p,4)); print(np.round(res(p),1))
np.save('cal.npy',p)
# rectify floor and back wall
im=cv2.imread('bath.png')
def rect(name,O,U,V,w,h,s=500):
    gy,gx=np.mgrid[0:int(h*s),0:int(w*s)]/s
    P=np.array(O)+gx[...,None]*np.array(U)+gy[...,None]*np.array(V)
    q=proj(p,P.reshape(-1,3)).reshape(gx.shape+(2,)).astype(np.float32)
    cv2.imwrite(name,cv2.remap(im,q[...,0],q[...,1],cv2.INTER_LINEAR))
W=p[11]
rect('fl.png',(0,0,0),(1,0,0),(0,0,1),W,1.3)
rect('bw.png',(-.8,p[10],0),(1,0,0),(0,-1,0),W+.8,p[10])
rect('rw.png',(W,2.2,0),(0,0,1),(0,-1,0),1.0,2.2)
