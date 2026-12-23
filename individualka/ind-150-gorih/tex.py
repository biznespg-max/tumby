import numpy as np,cv2
rng=np.random.default_rng(4)
def noise(h,w,sy,sx,o=4):
    r=np.zeros((h,w),np.float32);a=1;t=0
    for i in range(o):
        n=rng.standard_normal((max(2,int(h/sy))+3,max(2,int(w/sx))+3)).astype(np.float32)
        r+=a*cv2.resize(n,(w,h),interpolation=cv2.INTER_CUBIC);t+=a*a;a*=.5;sy=max(1,sy/2);sx=max(1,sx/2)
    return r/np.sqrt(t)
# floor: 8x8 tiles of .2255
s=300;n=8;S=s*n
y,x=np.mgrid[0:S,0:S].astype(np.float32)/s   # tile units
g=.25
u=(x/.25);v=(y/.25)
def d2(ou,ov):  # nearest centre of the lattice {odd/even}
    a=(u-ou)-2*np.round((u-ou)/2);b=(v-ov)-2*np.round((v-ov)/2);return np.sqrt(a*a+b*b)
c=sum(np.clip((1-d2(*o))*s*.25+.5,0,1) for o in [(1,0),(0,1)])
# circles of radius 1 around the diamond centres; overlap = petal
pet=np.clip(c-1,0,1)
tile=rng.standard_normal((n,n)).repeat(s,0).repeat(s,1)
wh=np.stack([np.full_like(x,q) for q in(205,211,216)],-1)*(1+.012*tile+.012*noise(S,S,60,60))[...,None]
bk=np.stack([np.full_like(x,q) for q in(38,36,35)],-1)*(1+.10*noise(S,S,90,90))[...,None]
im=wh*(1-pet[...,None])+bk*pet[...,None]
fx=np.abs(x-np.round(x))*225;fy=np.abs(y-np.round(y))*225
gr=np.clip(1.3-np.minimum(fx,fy),0,1)[...,None]
im=im*(1-gr)+np.array([128,136,142])*gr
cv2.imwrite('t_floor.png',np.clip(im,0,255).astype(np.uint8))
# red tiles: 79.2x299 mm, 24 cols x 8 rows
pw,ph=160,600;nc,nr=24,8;W,H=pw*nc,ph*nr
y,x=np.mgrid[0:H,0:W].astype(np.float32)
i,j=(y//ph).astype(int),(x//pw).astype(int)
t=rng.standard_normal((nr,nc))[i,j];t2=rng.standard_normal((nr,nc))[i,j]
cl=noise(H,W,260,90,4)
b=1+.07*t+.055*cl
im=np.stack([24*b*(1+.06*t2),17*b,88*b],-1)
ex=np.minimum(x%pw,pw-x%pw)/2;ey=np.minimum(y%ph,ph-y%ph)/2;e=np.minimum(ex,ey)
gr=np.clip(1.6-e,0,1)[...,None]
im=im*(1-gr)+np.array([120,118,150])*gr
cv2.imwrite('t_red.png',np.clip(im,0,255).astype(np.uint8))
hh=.5+.10*noise(H,W,150,75,3)+.05*(((x%pw)/pw-.5)*t2+((y%ph)/ph-.5)*t)*2
hh=hh-.35*np.exp(-np.maximum(e-1,0)/2.0)
cv2.imwrite('t_redh.png',(np.clip(hh,0,1)*65535).astype(np.uint16))
# white 600x1200 wall tile, texture just subtle
# oak, horizontal grain 900x720mm @ 3px/mm
H,W=2160,2700
y,x=np.mgrid[0:H,0:W].astype(np.float32);
yy=y/3/1000;xx=x/3/1000
out=np.zeros((H,W),np.float32)
warp=noise(H,W,900,3000,2)*.010+noise(H,W,120,1500,3)*.0016
# cathedral: distance to a pith line slightly tilted
cy=.23+.05*np.sin(xx*2.2+.6)
r=np.sqrt((yy-cy+warp)**2+(.03+.16*(xx-.38)**2)**2)
r2=np.sqrt((yy-.60-.04*np.sin(xx*3+2)+warp*1.2)**2+(.03+.20*(xx-.62)**2)**2)
r=np.minimum(r,r2+.004)
ph_=r/.0075+.35*noise(H,W,300,1500,2)
sw=ph_-np.floor(ph_)
ring=sw**2.6*(1-np.clip((sw-.9)/.1,0,1))
ring=cv2.GaussianBlur(ring.astype(np.float32),(0,0),2.2,sigmaY=1.0)
fib=noise(H,W,2.5,330,2);fib2=noise(H,W,9,700,3)
por=np.clip(noise(H,W,2,60,1)-1.55,0,1)
v=.24*ring*(.7+.5*noise(H,W,60,500,2))+.075*fib+.07*fib2+.22*por+.06*noise(H,W,700,1800,2)
v=np.clip(v+.22,0,1)[...,None]
lt=np.array([136,173,200]);dk=np.array([66,100,132])
im=lt*(1-v)+dk*v
cv2.imwrite('t_oak.png',np.clip(im,0,255).astype(np.uint8))
cv2.imwrite('t_prev.jpg',np.hstack([cv2.resize(cv2.imread(f),(700,700)) for f in('t_floor.png','t_red.png','t_oak.png')]))
