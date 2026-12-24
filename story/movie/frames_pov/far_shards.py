import random, math, numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import affine_transform, gaussian_filter
K='/tmp/claude-0/s/710099459690/scratchpad/'
im=Image.open(K+'o/pov/0402.png').convert('RGB').resize((1920,1080),Image.LANCZOS); W,H=im.size
rnd=random.Random(5); V=(980,470)                                     # they all fly to where we are flying
out=np.asarray(im).astype(np.float32)/255
items=[]
for i in range(46):
    a=rnd.uniform(0,2*math.pi); r=rnd.uniform(330,1050); x=V[0]+math.cos(a)*r*1.15; y=V[1]+math.sin(a)*r*0.72
    items.append((r,x,y,6+ (r/1050)**2.4*125*rnd.uniform(.45,1.1),rnd.random()<0.30))
items.sort()
C=np.array([[sx,sy,sz] for sx in(-1,1) for sy in(-1,1) for sz in(-1,1)],float)
F=[(0,1,3,2),(4,5,7,6),(0,1,5,4),(2,3,7,6),(0,2,6,4),(1,3,7,5)]
def rot(a,b,c):
    A=np.array([[1,0,0],[0,math.cos(a),-math.sin(a)],[0,math.sin(a),math.cos(a)]]);B=np.array([[math.cos(b),0,math.sin(b)],[0,1,0],[-math.sin(b),0,math.cos(b)]]);D=np.array([[math.cos(c),-math.sin(c),0],[math.sin(c),math.cos(c),0],[0,0,1]]);return A@B@D
for r,x,y,s,mag in items:
    if not(-80<x<W+80 and -80<y<H+80) or (560<x<1240 and 330<y<760): continue
    R=rot(*[rnd.uniform(0,6.28) for _ in range(3)]); P=C@R.T*s/1.6
    n=int(s*5+40); T=Image.new('RGBA',(n*2,n*2),(0,0,0,0)); d=ImageDraw.Draw(T)
    for f in sorted(F,key=lambda f:-P[list(f),2].mean())[3:]:
        q=P[list(f)]; nn=np.cross(q[1]-q[0],q[2]-q[1]); nn/=np.linalg.norm(nn); nn*=-np.sign(nn[2]) or 1
        l=max(0,nn@np.array([.3,.55,-.78])); base=np.array([255,40,225]) if mag else np.array([12,8,17])
        col=base*(.55+.6*l) if mag else base*(.7+.8*l)+np.array([120,18,105])*l**2*.55
        d.polygon([(n+a,n+b) for a,b in q[:,:2]],fill=tuple(int(min(255,v)) for v in col)+(255,))
    t=np.asarray(T).astype(np.float32)/255; t[...,:3]*=t[...,3:]
    L=s*(.45+.75*r/1050); ux,uy=(V[0]-x)/r,(V[1]-y)/r; m=max(3,int(L/1.5)); acc=np.zeros_like(t)
    for k in range(m):
        o=(k/(m-1)-.5)*L; acc+=np.stack([affine_transform(t[...,c],np.eye(2),offset=(-uy*o,-ux*o),order=1) for c in range(4)],-1)
    acc/=m; soft=max(0,(s-70)/26)
    if soft: acc=np.stack([gaussian_filter(acc[...,c],soft) for c in range(4)],-1)
    X,Y=int(x)-n,int(y)-n; x0,y0,x1,y1=max(0,X),max(0,Y),min(W,X+2*n),min(H,Y+2*n)
    if x1<=x0 or y1<=y0: continue
    p=acc[y0-Y:y1-Y,x0-X:x1-X]; out[y0:y1,x0:x1]=out[y0:y1,x0:x1]*(1-p[...,3:])+p[...,:3]
    if mag:                                                            # its own glow
        yy,xx=np.mgrid[0:H:4,0:W:4]; g=np.exp(-((xx-x)**2+(yy-y)**2)/(2*(s*1.7)**2))*.2; g=np.asarray(Image.fromarray(g.astype(np.float32)).resize((W,H),Image.BILINEAR)); out+=g[...,None]*np.array([1,.15,.85])
Image.fromarray((np.clip(out,0,1)*255).astype(np.uint8)).save('/home/user/two-worlds-bot/dualforge/film/pictures/pov_far.jpg',quality=94)
