import bpy,sys,math,numpy as np
from mathutils import Vector
OUT,RW,SPP=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
B=lambda x,y,z:Vector((x,-z,y))   # room coords: X right, Y up, Z to viewer
def lin(c): return tuple((v/255/12.92 if v<=10 else ((v/255+.055)/1.055)**2.4) for v in c)
def mat(n,rgb,rough=.5,metal=0,coat=0,img=None,bump=None,bs=.1,bd=.002):
    m=bpy.data.materials.new(n);m.use_nodes=True;nt=m.node_tree;b=nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*lin(rgb),1);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal
    b.inputs['Coat Weight'].default_value=coat;b.inputs['Coat Roughness'].default_value=.04
    if img:
        t=nt.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load('/home/claude/w/'+img);nt.links.new(t.outputs[0],b.inputs['Base Color'])
    if bump:
        t=nt.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load('/home/claude/w/'+bump);t.image.colorspace_settings.name='Non-Color'
        q=nt.nodes.new('ShaderNodeBump');q.inputs['Strength'].default_value=bs;q.inputs['Distance'].default_value=bd
        nt.links.new(t.outputs[0],q.inputs['Height']);nt.links.new(q.outputs[0],b.inputs['Normal'])
    return m
def emit(n,col,s):
    m=bpy.data.materials.new(n);m.use_nodes=True;nt=m.node_tree;nt.nodes.clear()
    e=nt.nodes.new('ShaderNodeEmission');e.inputs[0].default_value=(*col,1);e.inputs[1].default_value=s
    o=nt.nodes.new('ShaderNodeOutputMaterial');nt.links.new(e.outputs[0],o.inputs[0]);return m
def quad(p,m,uv=None):
    me=bpy.data.meshes.new('q');me.from_pydata([B(*a) for a in p],[],[(0,1,2,3)]);o=bpy.data.objects.new('q',me);sc.collection.objects.link(o);me.materials.append(m)
    if uv:
        l=me.uv_layers.new()
        for i,k in enumerate(uv): l.data[i].uv=k
    return o
def box(x0,x1,y0,y1,z0,z1,m,bv=0,seg=3,uv=None):
    P=[(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1),(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0)]
    F=[(0,1,2,3),(5,4,7,6),(4,0,3,7),(1,5,6,2),(3,2,6,7),(4,5,1,0)]
    me=bpy.data.meshes.new('b');me.from_pydata([B(*a) for a in P],[],F);o=bpy.data.objects.new('b',me);sc.collection.objects.link(o);me.materials.append(m)
    if uv:
        l=me.uv_layers.new()
        for f in me.polygons:
            for li in f.loop_indices:
                a=P[me.loops[li].vertex_index];l.data[li].uv=uv(a,f.index)
    if bv:
        b=o.modifiers.new('b','BEVEL');b.width=bv;b.segments=seg
        for f in me.polygons:f.use_smooth=True
        wn=o.modifiers.new('w','WEIGHTED_NORMAL')
    return o
def tube(pts,r,m,res=16):
    c=bpy.data.curves.new('c','CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=res;c.use_fill_caps=True
    s=c.splines.new('POLY');s.points.add(len(pts)-1)
    for i,p in enumerate(pts):s.points[i].co=(*B(*p),1)
    s.use_smooth=True
    o=bpy.data.objects.new('c',c);sc.collection.objects.link(o);c.materials.append(m);return o
def cyl(a,b,r,m,bv=.0008):
    a,b=B(*a),B(*b);bpy.ops.mesh.primitive_cylinder_add(vertices=96,radius=r,depth=(b-a).length,location=(a+b)/2)
    o=bpy.context.object;o.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler();o.data.materials.append(m)
    for f in o.data.polygons:f.use_smooth=len(f.vertices)<=4
    q=o.modifiers.new('b','BEVEL');q.width=bv;q.segments=3;q.limit_method='ANGLE';return o
def arc(c,r,a0,a1,n,f): return [f(c[0]+r*math.cos(a0+(a1-a0)*i/n),c[1]+r*math.sin(a0+(a1-a0)*i/n)) for i in range(n+1)]
def rrect(x0,x1,z0,z1,r,n=14):
    p=[]
    for cx,cz,a in((x1-r,z1-r,0),(x0+r,z1-r,90),(x0+r,z0+r,180),(x1-r,z0+r,270)):
        for i in range(n+1):
            t=math.radians(a+90*i/n);p.append((cx+r*math.cos(t),cz+r*math.sin(t)))
    return p
def loft(rings,m,cap=True,flip=False):
    n=len(rings[0]);V=[B(*p) for r in rings for p in r];F=[]
    for k in range(len(rings)-1):
        for i in range(n):F.append((k*n+i,k*n+(i+1)%n,(k+1)*n+(i+1)%n,(k+1)*n+i))
    if cap:F.append(tuple(range((len(rings)-1)*n,len(rings)*n)))
    me=bpy.data.meshes.new('l');me.from_pydata(V,[],F);o=bpy.data.objects.new('l',me);sc.collection.objects.link(o);me.materials.append(m)
    for f in me.polygons:f.use_smooth=len(f.vertices)==4
    return o
def slab_hole(x0,x1,z0,z1,y,hole,m):   # flat top with a rounded hole
    import bmesh
    bm=bmesh.new();o=[(x0,z0),(x1,z0),(x1,z1),(x0,z1)]
    a=[bm.verts.new(B(p[0],y,p[1])) for p in o];b=[bm.verts.new(B(p[0],y,p[1])) for p in hole]
    e=[bm.edges.new((a[i],a[(i+1)%4])) for i in range(4)]+[bm.edges.new((b[i],b[(i+1)%len(b)])) for i in range(len(b))]
    bmesh.ops.triangle_fill(bm,use_beauty=True,edges=e,normal=(0,0,1))
    me=bpy.data.meshes.new('s');bm.to_mesh(me);ob=bpy.data.objects.new('s',me);sc.collection.objects.link(ob);me.materials.append(m);return ob
W,H,ZB,XL=1.60,2.686,2.45,-.74
FL=mat('floor',(0,0,0),.33,img='t_floor.png')
RED=mat('red',(0,0,0),.07,coat=.6,img='t_red.png',bump='t_redh.png',bs=.55,bd=.004)
WT=mat('wt',(214,214,211),.42);GR=mat('gr',(150,150,148),.8);CEIL=mat('ceil',(240,239,236),.9)
ACR=mat('acr',(226,226,224),.08,coat=.5);STONE=mat('stone',(222,222,220),.13,coat=.4)
GOLD=mat('gold',(224,186,122),.2,1);GOLDB=mat('goldb',(218,174,102),.32,1)
OAK=mat('oak',(0,0,0),.42,img='t_nut.png');DARK=mat('dark',(20,20,21),.5);WHITE=mat('white',(238,239,240),.22,coat=.3)
CHR=mat('chr',(205,207,210),.12,1);DGL=mat('dgl',(12,13,15),.04,coat=1);GREY=mat('grey',(150,152,155),.35)
# floor, ceiling, walls
T=.2255*8;ox,oz=.250,.398
quad([(XL,0,ZB),(W,0,ZB),(W,0,0),(XL,0,0)],FL,[((x-ox)/T,-(z-oz)/T) for x,z in((XL,ZB),(W,ZB),(W,0),(XL,0))])
quad([(XL,H,0),(W,H,0),(W,H,ZB),(XL,H,ZB)],CEIL)
RW_,RH=.0792*24,.299*8;ry=.592
ruv=lambda a,y:((a)/RW_,(y-ry)/RH)
quad([(XL,.3,0),(0,.3,0),(0,H,0),(XL,H,0)],RED,[ruv(x,y) for x,y in((XL,.3),(0,.3),(0,H),(XL,H))])
quad([(XL,.0,ZB),(XL,.0,0),(XL,H,0),(XL,H,ZB)],RED,[ruv(-z-.74+.02,y) for z,y in((ZB,0),(0,0),(0,H),(ZB,H))])
def tiles(us,vs,fn,g=.0011):   # large white tiles with a thin joint
    for i in range(len(us)-1):
        for j in range(len(vs)-1): fn(us[i]+g,us[i+1]-g,vs[j]+g,vs[j+1]-g)
vs=[0,.294,1.494,2.690]
box(0,W+.02,0,H,-.03,-.0025,GR)
tiles([0,.395,.995,W],vs,lambda a,b,c,d:box(a,b,c,d,-.012,0,WT,.0006,2))
box(W+.0025,W+.03,0,H,0,ZB,GR)
tiles([0,.615,1.215,1.815,ZB],vs,lambda a,b,c,d:box(W,W+.012,c,d,a,b,WT,.0006,2))
box(XL,W,0,H,ZB+.0025,ZB+.03,GR)
tiles([XL,-.2,.18],vs,lambda a,b,c,d:box(a,b,c,d,ZB,ZB+.012,WT,.0006,2));tiles([1.08,W],vs,lambda a,b,c,d:box(a,b,c,d,ZB,ZB+.012,WT,.0006,2));tiles([.18,1.08],[2.12,2.69],lambda a,b,c,d:box(a,b,c,d,ZB,ZB+.012,WT,.0006,2))
DOOR=mat('door',(214,210,202),.45);box(.18,1.08,0,2.12,ZB-.01,ZB+.01,DOOR,.002);box(.25,1.01,.01,2.05,ZB-.022,ZB,DOOR,.002)
# bath
RB=.569;bx0,bx1,bz1=XL,-.002,1.70
P0=rrect(bx0+.055,bx1-.070,.075,bz1-.07,.10)
def ins(d,y,dr=0): return [(x,y,z) for x,z in rrect(bx0+.055+d*.8,bx1-.070-d*.8,.075+d,bz1-.07-d*2.2,.10+dr)]
slab_hole(bx0,bx1,0,bz1,RB,P0,ACR)
prof=[(0,0),(.004,.0012),(.009,.005),(.013,.013),(.022,.06),(.035,.14),(.05,.24),(.065,.32),(.085,.37),(.115,.40),(.15,.412)]
loft([ins(d,RB-h,min(.05,d*.5)) for d,h in prof],ACR)
box(bx1-.0692,bx1+.004,RB-.036,RB+.0006,0,bz1,ACR,.004)
quad([(-.006,0,bz1),(-.006,0,0),(-.006,RB-.034,0),(-.006,RB-.034,bz1)],RED,[ruv(-z+.03,y+.07) for z,y in((bz1,0),(0,0),(0,RB-.034),(bz1,RB-.034))])
quad([(XL,0,bz1),(-.006,0,bz1),(-.006,RB-.03,bz1),(XL,RB-.03,bz1)],RED,[ruv(x,y) for x,y in((XL,0),(0,0),(0,RB),(XL,RB))])
cyl((-.375,.157,.42),(-.375,.163,.42),.035,GOLD);cyl((-.375,.47,.09),(-.375,.468,.112),.034,GOLD)
# bath mixer on the existing outlets (blue/red, 150 mm)
my=1.07
for x in(-.45,-.30): cyl((x,my,0),(x,my,.012),.032,GOLD);cyl((x,my,0),(x,my,.055),.013,GOLD)
cyl((-.50,my,.062),(-.25,my,.062),.021,GOLD);tube([(-.375,my,.062),(-.375,my-.012,.10),(-.375,my-.02,.19),(-.375,my-.045,.20)],.011,GOLD)
for x in(-.525,-.25): cyl((x,my,.062),(x+.025,my,.062),.024,GOLD)
# glass screen 800x1500
gx=-.036;gy0,gy1=RB+.004,RB+1.504
gl=bpy.data.materials.new('glass');gl.use_nodes=True;nt=gl.node_tree;nt.nodes.clear()
o=nt.nodes.new('ShaderNodeOutputMaterial');t=nt.nodes.new('ShaderNodeBsdfTransparent');t.inputs[0].default_value=(.955,.975,.968,1);g=nt.nodes.new('ShaderNodeBsdfGlossy');g.inputs['Roughness'].default_value=0
fr=nt.nodes.new('ShaderNodeFresnel');fr.inputs[0].default_value=1.45;mx=nt.nodes.new('ShaderNodeMixShader')
nt.links.new(fr.outputs[0],mx.inputs[0]);nt.links.new(t.outputs[0],mx.inputs[1]);nt.links.new(g.outputs[0],mx.inputs[2]);nt.links.new(mx.outputs[0],o.inputs[0])
quad([(gx,gy0,.8),(gx,gy0,.01),(gx,gy1,.01),(gx,gy1,.8)],gl)
EDGE=mat('edge',(150,196,182),.12);e=.004
box(gx-e,gx+e,gy0,gy1,.7985,.80,EDGE);box(gx-e,gx+e,gy1-.0015,gy1,.0,.80,EDGE);
box(gx-.010,gx-.005,gy0-.002,gy1,0,.026,GOLD,.0008);box(gx+.005,gx+.010,gy0-.002,gy1,0,.026,GOLD,.0008);box(gx-.010,gx+.010,gy0-.002,gy1,0,.004,GOLD)
box(gx-.007,gx+.007,gy0-.004,gy0+.010,.026,.80,GOLD,.0008)
by=gy1-.035;zz=.36;cyl((gx-.006,by,zz),(gx-zz+.006,by,.006),.0095,GOLD)
cyl((gx-zz,by,0),(gx-zz,by,.012),.024,GOLD);cyl((gx-.018,by,zz),(gx+.018,by,zz),.019,GOLD)
# vanity 890x700x490, bottom at 180
CT=.90;x0,x1=.10,1.60;vx0,vx1=.10,.99;vy0,vy1=.18,.88;vd=.49
def ou(a,f):
    x,y,z=a
    if f in(0,1):return((x-vx0)/.9,(y-vy0)/.72)
    if f in(2,3):return((z*1.0+.2)/.9,(y-vy0)/.72)
    return((x-vx0)/.9,(z+.1)/.72)
box(vx0,vx0+.018,vy0,vy1,0,vd-.020,OAK,.0005,uv=ou);box(vx1-.018,vx1,vy0,vy1,0,vd-.020,OAK,.0005,uv=ou)
box(vx0+.018,vx1-.018,vy0,vy0+.018,0,vd-.022,WHITE);box(vx0+.018,vx1-.018,vy0,vy1-.16,0,vd-.03,DARK)
for a,b in((vy0,vy0+.3485),(vy0+.3515,vy1-.003)):
    box(vx0,vx1,a,b,vd-.018,vd,OAK,.0012,uv=ou)
    cy=(a+b)/2;cx=(vx0+vx1)/2
    for s in(-.112,.112):cyl((cx+s,cy,vd),(cx+s,cy,vd+.03),.005,GOLD)
    cyl((cx-.14,cy,vd+.031),(cx+.14,cy,vd+.031),.0065,GOLD)
# countertop 1500x500x20 + Boat bowl 500x345
bx=.545;bz0,bz1_=.115,.460
hole=lambda d,r:rrect(bx-.25+d,bx+.25-d,bz0+d,bz1_-d,r)
slab_hole(x0,x1,0,.5,CT,hole(0,.03),STONE)
box(x0,x1,CT-.02,CT-.0002,.4985,.5,STONE);box(x0,x0+.0015,CT-.02,CT-.0002,0,.5,STONE)
slab_hole(x0,x1,0,.5,CT-.02,hole(0,.03),STONE)
def bw(d,h):
    # sloping floor, like the reference bowl: deeper to the drain
    return [(x,CT-h,z) for x,z in hole(d,.03+min(.03,d))]
loft([bw(d,h) for d,h in((0,0),(.0015,.0006),(.003,.003),(.006,.02),(.012,.06),(.02,.092),(.032,.108),(.05,.116),(.08,.120))],STONE)
cyl((bx,CT-.121,.27),(bx,CT-.1165,.27),.031,GOLD)
# basin mixer, deck mounted
fz=.055;cyl((bx,CT,fz),(bx,CT+.006,fz),.027,GOLD);cyl((bx,CT,fz),(bx,CT+.165,fz),.0215,GOLD)
tube([(bx,CT+.125,fz),(bx,CT+.128,fz+.10),(bx,CT+.128,fz+.145)]+[(bx,CT+.128-.012+.012*math.cos(a),fz+.145+.012*math.sin(a)) for a in np.linspace(.2,1.57,8)]+[(bx,CT+.10,fz+.157)],.0105,GOLD)
cyl((bx,CT+.168,fz),(bx,CT+.190,fz),.0215,GOLD);cyl((bx,CT+.180,fz),(bx,CT+.186,fz+.075),.0045,GOLD)
# washing machine 595x845x~500
wx0,wx1=1.0,1.595;wz=.485;wy=.848
box(wx0,wx1,.012,wy,.0,wz,WHITE,.006,4)
box(wx0+.003,wx1-.003,wy-.105,wy-.103,wz-.001,wz+.0012,GREY)
box(wx0+.02,wx0+.17,wy-.088,wy-.022,wz-.001,wz+.003,WHITE,.002)
box(wx0+.36,wx1-.03,wy-.085,wy-.025,wz-.001,wz+.002,DGL,.002)
kx=wx0+.27;cyl((kx,wy-.055,wz),(kx,wy-.055,wz+.022),.028,CHR,.002);cyl((kx,wy-.055,wz),(kx,wy-.055,wz+.003),.034,GREY)
for i in range(4):cyl((wx0+.40+i*.035,wy-.07,wz),(wx0+.40+i*.035,wy-.07,wz+.003),.004,CHR,.0002)
dx,dy=(wx0+wx1)/2,.435
def ringp(r,z):return [(dx+r*math.cos(t),dy+r*math.sin(t),z) for t in np.linspace(0,2*math.pi,97)[:-1]]
loft([ringp(r,z) for r,z in((.222,wz),(.221,wz+.014),(.212,wz+.022),(.185,wz+.024),(.170,wz+.016),(.162,wz+.006))],CHR,cap=False)
loft([ringp(r,z) for r,z in((.163,wz+.006),(.14,wz+.012),(.10,wz+.021),(.05,wz+.026),(.015,wz+.027))],DGL)
box(dx-.225,dx-.20,dy-.05,dy+.05,wz+.012,wz+.030,WHITE,.004)
box(wx0+.003,wx1-.003,.088,.0895,wz-.001,wz+.001,GREY);box(wx0+.03,wx0+.13,.035,.078,wz,wz+.0015,GREY,.001)
for x in(wx0+.05,wx1-.05):cyl((x,0,wz-.05),(x,.02,wz-.05),.02,DARK)
# mirror 1200x800 with double LED frame
mx0,mx1,my0,my1=.25,1.45,1.10,1.90;mz=.035
MIR=mat('mir',(238,240,240),0,1);box(mx0+.04,mx1-.04,my0+.04,my1-.04,0,mz-.005,GREY)
loft([[(x,y,z) for x,y in rrect(mx0,mx1,my0,my1,.012)] for z in(mz-.005,mz)],MIR)
L1=emit('led1',(1,.93,.84),7.0);L2=emit('led2',(1,.93,.84),5)
def frame(i,w,m):
    a=rrect(mx0+i,mx1-i,my0+i,my1-i,.012);b=rrect(mx0+i+w,mx1-i-w,my0+i+w,my1-i-w,.006);loft([[(x,y,mz+.0006) for x,y in a],[(x,y,mz+.0006) for x,y in b]],m,cap=False)
frame(.048,.036,L1);frame(.094,.011,L2)
for s in(-.022,.022):cyl(((mx0+mx1)/2+s,my0+.155,mz),((mx0+mx1)/2+s,my0+.155,mz+.0008),.011,emit('btn',(.75,.88,1),1.0),.0001)
# socket cover on the existing box
sx,sy=1.406,.995;box(sx-.041,sx+.041,sy-.041,sy+.041,0,.009,WHITE,.003);cyl((sx,sy,.004),(sx,sy,.0095),.021,GREY)
for s in(-.0095,.0095):cyl((sx+s,sy,.009),(sx+s,sy,.0098),.003,DARK,.0001)
# styling: towel + soap bottle
box(1.12,1.30,CT,CT+.035,.14,.37,mat('tw',(232,227,216),.95),.014,5);box(1.125,1.295,CT+.035,CT+.068,.145,.365,mat('tw2',(116,30,32),.95),.014,5)
cyl((.90,CT,.13),(.90,CT+.13,.13),.031,mat('amb',(74,28,20),.12,coat=1),.006);cyl((.90,CT+.13,.13),(.90,CT+.165,.13),.009,GOLD);cyl((.90,CT+.162,.125),(.90,CT+.160,.175),.0055,GOLD)
# light
def area(p,e,s,tgt=None,col=(1,.95,.88),sy=None):
    l=bpy.data.lights.new('a','AREA');l.energy=e;l.size=s;l.color=col
    if sy:l.shape='RECTANGLE';l.size_y=sy
    ob=bpy.data.objects.new('a',l);ob.location=B(*p);sc.collection.objects.link(ob)
    if tgt:ob.rotation_euler=(B(*tgt)-ob.location).to_track_quat('-Z','Y').to_euler()
    ob.visible_camera=False;ob.visible_glossy=False;return ob
area((.5,H-.03,1.3),13,1.5,sy=1.4);area((.3,1.9,2.35),8,1.2,(.6,.7,0));
SP=emit('sp',(1,.95,.87),22)
for x in(-.37,.45,1.2):
    for z in(.55,1.55):
        cyl((x,H-.004,z),(x,H-.001,z),.038,SP,.0002);cyl((x,H-.003,z),(x,H,z),.047,WHITE,.0005)
        l=bpy.data.lights.new('s','SPOT');l.energy=34;l.spot_size=math.radians(95);l.spot_blend=.7;l.shadow_soft_size=.035;l.color=(1,.94,.86);ob=bpy.data.objects.new('s',l);ob.location=B(x,H-.02,z);ob.visible_glossy=False;sc.collection.objects.link(ob)
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[1].default_value=0
# camera: position solved from the client's photo; verticals kept straight with lens shift
cam=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cam);sc.collection.objects.link(co);sc.camera=co
C=(.5265,1.62,2.06);co.location=B(*C)
yaw=0.0;co.rotation_euler=(math.pi/2,0,yaw);AS=1.12;F=.60;cam.sensor_fit='HORIZONTAL';cam.sensor_width=36;cam.lens=36*F;cam.clip_start=.01
SX,SY=-.045,-.20;cam.shift_x=SX;cam.shift_y=SY
R=sc.render;R.engine='CYCLES';R.resolution_x=RW;R.resolution_y=int(RW*AS)//2*2;R.threads_mode='AUTO'
cy=sc.cycles;cy.samples=SPP;cy.use_denoising=True;cy.denoiser='OPENIMAGEDENOISE';cy.max_bounces=9;cy.diffuse_bounces=5;cy.transparent_max_bounces=12;cy.caustics_reflective=False;cy.caustics_refractive=False;cy.sample_clamp_indirect=4;cy.blur_glossy=.5
cy.use_adaptive_sampling=True;cy.adaptive_threshold=.012
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=float(sys.argv[4]) if len(sys.argv)>4 else 0

if len(sys.argv)>5:
    R.use_border=True;R.use_crop_to_border=True;R.border_min_x,R.border_max_x,R.border_min_y,R.border_max_y=map(float,sys.argv[5].split(','))
R.image_settings.file_format='PNG';R.filepath=OUT;bpy.ops.render.render(write_still=True)

from bpy_extras.object_utils import world_to_camera_view as wc
import json
pts=dict(ml=(mx0,my1,mz),mr=(mx1,my1,mz),mrb=(mx1,my0,mz),cl=(x0,CT,.5),cr=(x1,CT,.5),crb=(x1,CT,0),vl=(vx0,vy0,vd),vr=(vx1,vy0,vd),vlt=(vx0,vy1,vd),fl=(vx0,0,vd),wl=(wx0,0,wz),wr=(wx1,0,wz),g0=(gx,gy0,.8),g1=(gx,gy1,.8),gb=(gx,gy1,0),rim=(0,RB,.5),clt=(x0,CT,0),wt=(wx1,wy,wz))
sc.view_layers[0].update();json.dump({k:list(wc(sc,co,B(*v)))[:2] for k,v in pts.items()},open('/home/claude/w/pts2.json','w'))
