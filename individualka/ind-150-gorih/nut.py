exec(open('tex.py').read().split('# floor')[0])
rng=np.random.default_rng(11)
H,W=2160,2700
y,x=np.mgrid[0:H,0:W].astype(np.float32);yy=y/3000;xx=x/3000
w=noise(H,W,700,3000,2)*.010+noise(H,W,110,1300,2)*.0014
cy=.30+.03*np.sin(xx*2+.5)
r=np.sqrt((yy-cy+w)**2+(.015+.10*(xx-.42)**2)**2)
p=r/.0085+.5*noise(H,W,200,1600,2);sw=p-np.floor(p)
ring=cv2.GaussianBlur((sw**2*(1-np.clip((sw-.85)/.15,0,1))).astype(np.float32),(0,0),3)
v=.52+.13*noise(H,W,75,3600,3)+.10*noise(H,W,16,2200,3)+.085*noise(H,W,3,300,2)-.22*(ring-.3)*(.6+.4*noise(H,W,200,1400,1))
v-=.34*np.clip(noise(H,W,2.4,80,1)-1.2,0,1)
v=np.clip(v,0,1)
st=[0,.25,.5,.75,1];C=np.array([[40,45,55],[47,55,71],[55,67,87],[64,80,104],[76,96,124]],float)
im=np.stack([np.interp(v,st,C[:,i]) for i in range(3)],-1)
cv2.imwrite('t_nut.png',np.clip(im,0,255).astype(np.uint8))
