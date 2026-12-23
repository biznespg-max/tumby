import cv2,numpy as np,json
a=cv2.imread('final.png').astype(np.float32);v=cv2.imread('van.png').astype(np.float32);H,W=a.shape[:2];h,w=v.shape[:2]
x0=int(.33*W);y0=H-int(round(.09*H))-h
ys=slice(h-60,h-10)
b=min((np.abs(a[y0+d+h-60:y0+d+h-10,x0+e+5:x0+e+w-5]-v[ys,5:w-5]).mean(),d,e) for d in range(-3,4) for e in range(-2,3) if y0+d+h<=H);print(b)
y=y0+b[1];x=x0+b[2]
m=np.zeros((h,w),np.float32);m[8:-8,8:-8]=1;m=cv2.GaussianBlur(m,(0,0),4)[...,None]
a[y:y+h,x:x+w]=a[y:y+h,x:x+w]*(1-m)+v*m
g=a/255;q=cv2.GaussianBlur(np.clip(g-.93,0,1)*6,(0,0),16);g=1-(1-g)*(1-np.clip(q*.22,0,1));g=g+.32*(g-.5)*g*(1-g)
im=np.clip(g*255,0,255).astype(np.uint8);cv2.imwrite('Viterra vanna 150 vizualizatsiia.jpg',im,[1,95])
from PIL import Image,ImageDraw,ImageFont
S=2;I=Image.fromarray(im[...,::-1]).resize((W*S,H*S),3);D=ImageDraw.Draw(I)
P={k:np.array([p[0]*W,(1-p[1])*H]) for k,p in json.load(open('pts.json')).items()}
F=ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/ofl/opensans/OpenSans[wdth,wght].ttf',25*S);F.set_variation_by_axes([700,100])
C=(20,20,22);WH=(255,255,255)
def L(p,q,wd=2.4,c=C):
    p,q=[tuple((np.array(t,float)*S)) for t in(p,q)];D.line([p,q],fill=WH,width=int((wd+3)*S));D.line([p,q],fill=c,width=int(wd*S))
def dim(p,q,t,at=.5,off=(0,0)):
    p,q=np.array(p,float),np.array(q,float);L(p,q);d=(q-p)/np.linalg.norm(q-p);n=np.array([-d[1],d[0]])
    for e in(p,q):L(e-n*10,e+n*10,3)
    c=(p+(q-p)*at+np.array(off))*S;bx=D.textbbox((0,0),t,font=F);tw,th=bx[2]-bx[0],bx[3]-bx[1]
    D.rounded_rectangle([c[0]-tw/2-9*S,c[1]-th/2-7*S,c[0]+tw/2+9*S,c[1]+th/2+7*S],7*S,fill=WH);D.text((c[0]-tw/2-bx[0],c[1]-th/2-bx[1]),t,font=F,fill=C)
r1=.915*H;r2=.962*H
xr=P['rim'][0];xl=P['vl'][0];xv=P['vr'][0];xw=P['wl'][0];xe=P['cr'][0]
dim((xl,r1),(xv,r1),'890');dim((xw,r1),(P['wr'][0],r1),'600');dim((xr,r1),(xl,r1),'100',off=(-4,-34));dim((P['cl'][0],r2),(xe,r2),'1500')
dim(P['ml']-[0,26],P['mr']-[0,26],'1200');dim(P['mr']+[24,0],P['mrb']+[24,0],'800')
dim(P['g0']+[-20,0],P['g1']+[-20,0],'1500',.55)
gb=P['gb'];gg=P['g1'];dim(gg-[0,22],gb-[0,22],'800',.5,(14,-12))
vx=xv-34;dim((vx,P['vlt'][1]+3),(vx,P['vl'][1]),'700')
dim(P['crb']+[14,2],P['cr']+[14,-2],'500',.42,(16,0))
I.resize((W,H),1).save('Viterra vanna 150 z rozmiramy.jpg',quality=95)
