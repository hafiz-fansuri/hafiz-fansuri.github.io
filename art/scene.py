# Draws every illustrated scene. Run: python art/scene.py media  (needs numpy, pillow and matplotlib)
import numpy as np, sys
from PIL import Image, ImageDraw, ImageFilter
out=sys.argv[1]; rng=np.random.default_rng(7)
C=lambda h:np.array([int(h[i:i+2],16) for i in(0,2,4)],float)
NAVY,DEEP,BLUE,CREAM,AMBER=map(C,('0a1c38','050f20','24507c','f1dfb8','ffb04a'))
def noise(h,w,cy,cx):  # smooth noise with cells of cy by cx pixels, 0..1
    a=rng.random((int(h/cy)+3,int(w/cx)+3)); a=Image.fromarray((a*255).astype('uint8')).resize((w,h),Image.BICUBIC)
    a=np.asarray(a,float)/255; return (a-a.min())/(a.max()-a.min())
def fbm(h,w,c): return (noise(h,w,c,c)+.5*noise(h,w,c/2,c/2)+.25*noise(h,w,c/4,c/4)+.15*rng.random((h,w)))/1.9
def mix(a,b,t): return a+(b-a)*t[...,None]
save=lambda a,n,q=82:Image.fromarray(a.clip(0,255).astype('uint8')).save(f'{out}/{n}',quality=q)
W,SH,SEA=2400,1200,1000
mx,my,mr=int(W*.86),SH-int(W*.19),int(W*.034)
# sky
yy,xx=np.mgrid[0:SH,0:W]
t=yy/SH; sky=mix(np.broadcast_to(DEEP,(SH,W,3)),np.broadcast_to(NAVY*1.12,(SH,W,3)),t**1.3)
d=np.hypot(xx-mx,yy-my); sky=mix(sky,np.broadcast_to(BLUE,(SH,W,3)),.34*np.exp(-(d/430)**1.3))
sky*=(.93+.14*fbm(SH,W,9))[...,None]
star=(rng.random((SH,W))>.99986)&(d>mr*2)&(yy<SH*.93)
sky[star]=CREAM*.8
g=fbm(SH,W,26); disc=d+2.5*(g-.5)<mr
tone=.88-.5*np.clip((fbm(SH,W,44)-.5)*5,0,1)-.4*np.clip((np.hypot(xx-mx-mr*.45,yy-my+mr*.2)/mr-.85)*1.6,0,1)
speck=rng.random((SH,W))<tone+.12
sky[disc]=np.where(speck[disc][:,None],CREAM,CREAM*.72+BLUE*.12)
# low coast on both sides, lit by the moon on the slopes that face it
for x0,x1,hh,seed in((0,640,84,3),(1500,2400,34,9)):
    r=np.random.default_rng(seed); n=x1-x0; x=np.arange(n)
    ridge=np.interp(x,np.linspace(0,n,9),r.random(9)*.5+.5)*.7+np.interp(x,np.linspace(0,n,60),r.random(60))*.2+np.interp(x,np.linspace(0,n,260),r.random(260))*.1
    env=np.clip((n-x)/n,0,1)**.8 if x0==0 else np.clip(x/n,0,1)**.8
    top=SH-hh*ridge*env
    sub=np.arange(SH)[:,None]>=top[None]
    reg=sky[:,x0:x1]; tex=fbm(SH,n,11); depth=(np.arange(SH)[:,None]-top[None])/hh
    reg[sub]=(DEEP*1.15)[None]
    lit=sub&(tex>.70+.5*depth)&(rng.random((SH,n))>.25)
    reg[lit]=(CREAM*.55+BLUE*.35) if hh>60 else BLUE*.8
    if hh>60:
        for _ in range(0 if x0 else 14):
            px=int(r.integers(10,n-12)); lo=int(top[px])+10
            if lo<SH-8:
                py=int(r.integers(lo,SH-4)); w=int(r.integers(3,6)); reg[py:py+w,px:px+w]=AMBER
save(sky,'sky.webp')
# sea: long thin strokes near the horizon, broader towards the viewer
yy,xx=np.mgrid[0:SEA,0:W]; p=yy/SEA
sea=mix(np.broadcast_to(NAVY*1.15,(SEA,W,3)),np.broadcast_to(DEEP,(SEA,W,3)),p**.7)
st=np.zeros((SEA,W)); gl=np.zeros((SEA,W))
for cy,cx,lo,hi in((2.2,60,0,.10),(3.2,95,.06,.28),(5,150,.2,.55),(7.5,220,.45,1.01)):
    b=np.clip(1-np.abs(p-(lo+hi)/2)/((hi-lo)*.62),0,1)
    n=.72*noise(SEA,W,cy,cx)+.28*noise(SEA,W,cy*.8,cx/7); st=np.maximum(st,n*(b>0)*(.75+.25*b))
    n=.62*noise(SEA,W,cy,cx*.34)+.38*noise(SEA,W,cy*.8,cx/8); gl=np.maximum(gl,n*(b>0)*(.75+.25*b))
rough=.05*(rng.random((SEA,W))-.5)
sea[st+rough>.745]=BLUE*.62+NAVY*.2
sea[st+rough>.87]=BLUE*.95
dx=np.abs(xx-mx)/(46+300*p); path=np.exp(-dx**1.7)*(1-.45*p)
sea[gl+rough>1.06-.56*path]=CREAM*.96
sea[0:3]=mix(sea[0:3],np.broadcast_to(CREAM,(3,W,3)),np.where(np.abs(xx[0:3]-mx)<700,.45,.15))
save(sea,'sea.webp')
# vessel, drawn at twice the final size
S=2; w,h=1200*S,430*S
im=Image.new('L',(w,h),0); lab=ImageDraw.Draw(im)
P=lambda pts:[(a*S,b*S) for a,b in pts]
shapes=[]
def poly(pts,tone,grad=0): shapes.append((P(pts),tone,grad))
def box(a,b,c,e,tone,grad=0): poly([(a,b),(c,b),(c,e),(a,e)],tone,grad)
def line(a,b,c,e,t=3,tone=.8): 
    n=np.hypot(c-a,e-b); ux,uy=-(e-b)/n*t/2,(c-a)/n*t/2; poly([(a+ux,b+uy),(c+ux,e+uy),(c-ux,e-uy),(a-ux,b-uy)],tone)
# mast with the weather sensor, aerials, radar
line(872,70,872,8,5,.95); line(846,30,898,30,3); line(856,46,888,46,3); box(866,0,878,10,1); line(930,66,930,30,3); line(800,66,800,38,2)
# deck cargo, crane, stern rail
for a,e,tn in((150,262,.30),(238,262,.5),(326,262,.24),(150,226,.45),(238,226,.28),(470,262,.42)): box(a,e,a+82,e+36,tn,.25)
line(610,300,610,212,9,.6); line(610,216,520,176,6,.75); line(520,176,520,214,2,.6)
for a in range(56,700,36): line(a,300,a,282,2,.55)
line(52,283,696,283,2,.6)
# funnel and superstructure
box(706,128,742,252,.35,.3); box(706,128,742,142,.9)
box(742,178,1040,256,.50,.45); box(756,120,1010,180,.62,.4); poly([(772,66),(1000,66),(1022,122),(764,122)],.72,.3)
box(742,174,1046,180,1); box(752,117,1016,122,1); box(766,62,1006,67,1)
# hull
poly([(40,298),(700,298),(740,252),(1060,250),(1172,212),(1150,250),(1098,330),(1076,384),(74,384),(46,350)],.34,.5)
poly([(40,296),(700,296),(738,250),(1060,247),(1176,207),(1174,214),(1060,254),(741,257),(703,303),(40,303)],1)
tone=np.zeros((h,w)); alpha=np.zeros((h,w),bool); X=np.arange(w)[None]/S
for pts,tn,gr in shapes:
    m=Image.new('1',(w,h)); ImageDraw.Draw(m).polygon(pts,fill=1); m=np.asarray(m)
    xs=[a/S for a,_ in pts]; x0,x1=min(xs),max(xs)
    v=np.broadcast_to(tn+gr*((X-x0)/(x1-x0+1e-6)-.6),(h,w)); tone[m]=v[m]; alpha|=m
ed=alpha&~np.asarray(Image.fromarray(alpha).convert('L').filter(ImageFilter.MinFilter(2*S+1)),bool)
Y=np.arange(h)[:,None]/S
hatch=(np.abs(((Y+2.2*noise(h,w,60,160))%5.2)/5.2-.5)*2)*.86+.14*noise(h,w,4,30)
ship=np.where((tone>hatch)[...,None],CREAM,DEEP*1.1); mid=(tone+.22>hatch)&(tone<=hatch); ship[mid]=BLUE*.9
ship[ed&(X>700)]=CREAM
def lamp(a,b,c,e,col=AMBER): ship[int(b*S):int(e*S),int(a*S):int(c*S)]=col
for a in range(786,996,30): lamp(a-2,76,a+24,102,DEEP); lamp(a,78,a+22,100)
for a in (780,820,900,940,980): lamp(a,142,a+14,156)
for a in (770,810,850,930,970,1010): lamp(a,208,a+12,220)
lamp(604,206,616,214); lamp(868,2,876,8)
# dark boot line where the hull meets the water
ship[(Y>368)[:,0]]=DEEP*.8
a=Image.fromarray((alpha*255).astype('uint8')); s=Image.fromarray(ship.clip(0,255).astype('uint8')); s.putalpha(a)
s=s.crop((0,0,w,384*S)).resize((1200,384),Image.LANCZOS); s.save(f'{out}/vessel.webp',quality=90)
# the vessel's window light rippling on the water
H2,W2=600,96; yy,xx=np.mgrid[0:H2,0:W2]; q=yy/H2
n=.7*noise(H2,W2,9,60)+.3*noise(H2,W2,7,14); band=(np.abs((yy%15)/15-.5)*2)
on=(n*.5+band*.5+.34*np.exp(-(np.abs(xx-W2/2)/(13+24*q))**2.2)>.80)&(np.abs(xx-W2/2)<14+28*q)
px=np.zeros((H2,W2,4),'uint8'); px[on,:3]=AMBER; px[on,3]=255
Image.fromarray(px).resize((48,300),Image.LANCZOS).save(f'{out}/glow.webp',quality=90)

# ---- other project scenes ----
from matplotlib.path import Path as MP
def sprite(shapes,w,h,name,cols=None,S=2,post=None):
    """Draw (points,tone,gradient) polygons in the same inked style as the vessel."""
    w*=S;h*=S; tone=np.zeros((h,w)); al=np.zeros((h,w),bool); X=np.arange(w)[None]/S; Y=np.arange(h)[:,None]/S; edge=np.zeros((h,w),bool)
    for pts,tn,gr in shapes:
        m=Image.new('1',(w,h)); ImageDraw.Draw(m).polygon([(a*S,b*S) for a,b in pts],fill=1); m=np.asarray(m)
        xs=[a for a,_ in pts]; x0,x1=min(xs),max(xs)
        tone[m]=np.broadcast_to(tn+gr*((X-x0)/(x1-x0+1e-6)-.6),(h,w))[m]; al|=m
        e=m&~np.asarray(Image.fromarray(m).convert('L').filter(ImageFilter.MinFilter(2*S+1)),bool); edge[m]=False; edge|=e
    hat=(np.abs(((Y+2*noise(h,w,60,160))%5.2)/5.2-.5)*2)*.86+.14*noise(h,w,4,30)
    a=np.where((tone>hat)[...,None],CREAM,DEEP*1.1); a[(tone+.22>hat)&(tone<=hat)]=BLUE*.9; a[edge]=CREAM*.9
    rgba=np.dstack([a,al*255.])
    if post: post(rgba,X,Y,S)
    Image.fromarray(rgba.clip(0,255).astype('uint8')).resize((w//2,h//2),Image.LANCZOS).save(f'{out}/{name}.webp',quality=90)
R=lambda a,b,c,e:[(a,b),(c,b),(c,e),(a,e)]
# camera gantry with a stippled cone of light
gw,gh=420,380
def cone(p,X,Y,S):
    h,w=p.shape[:2]; y=np.broadcast_to(Y,(h,w)); x=np.broadcast_to(X,(h,w)); q=(y-118)/(gh-118)
    inside=(q>0)&(np.abs(x-210)<22+92*q)&(p[...,3]==0)
    d=inside&(rng.random((h,w))<.50-.30*q); p[d,:3]=CREAM; p[d,3]=150
    lens=(np.abs(x-210)<12)&(np.abs(y-112)<5); p[lens]=[*AMBER,255]
sprite([(R(40,30,62,gh),.45,.3),(R(358,30,380,gh),.7,.3),(R(20,14,400,44),.6,.5),(R(160,44,260,62),.3,.2),(R(172,58,248,104),.5,.5),(R(190,102,230,118),.85,0)],gw,gh,'gantry',post=cone)
# pusher housing, ram and bin
sprite([(R(70,0,110,220),.3,.3),(R(36,120,144,220),.5,.5),(R(58,142,122,200),.12,0)],180,220,'pusher')
sprite([(R(4,4,96,60),.75,.4)],100,64,'ram')
sprite([([(6,6),(254,6),(234,134),(26,134)],.34,.5),(R(0,0,260,14),.95,0)],260,136,'bin')
slab=[([(8,4),(172,4),(178,12),(178,50),(172,56),(8,56),(2,50),(2,12)],.62,.5)]
sprite(slab,180,60,'part')
def crack(p,X,Y,S):
    h,w=p.shape[:2]; im=Image.new('L',(w,h)); d=ImageDraw.Draw(im); z=lambda q:[(a*S,b*S) for a,b in q]
    d.line(z([(52,12),(70,26),(64,34),(92,40),(104,30),(128,46)]),fill=255,width=6*S,joint='curve'); d.line(z([(92,40),(88,50)]),fill=255,width=4*S); d.ellipse([136*S,14*S,150*S,28*S],fill=255)
    p[...,3]=np.asarray(im); p[...,:3]=C('ff6a1f')
sprite(slab,180,60,'crack',post=crack)
# conveyor tile: side rail, rollers and one leg
roll=[([(60*i+30+17*np.cos(t),36+17*np.sin(t)) for t in np.linspace(0,6.28,40)],.55,.5) for i in range(8)]
sprite([(R(-5,0,485,9),.95,0),(R(-5,9,485,60),.10,0)]+roll+[(R(-5,60,485,70),.6,0),(R(222,70,258,240),.28,.3)],480,240,'belt')
# dotted night map, cropped to hold Malaysia and Brazil
L0,L1,T0,B0=-88,132,72,-50
land=[[(-77,8),(-72,12),(-62,10),(-52,5),(-50,0),(-44,-2),(-35,-6),(-35,-9),(-39,-14),(-41,-22),(-48,-26),(-53,-33),(-58,-35),(-57,-38),(-62,-39),(-65,-43),(-66,-48),(-69,-53),(-74,-53),(-75,-46),(-73,-38),(-71,-30),(-70,-18),(-76,-14),(-81,-6),(-80,-2),(-79,2)],
[(-98,16),(-92,14),(-86,11),(-80,7),(-77,8),(-83,14),(-84,16),(-88,16),(-87,21),(-91,21),(-95,18)],
[(-98,26),(-97,28),(-90,30),(-84,30),(-81,25),(-80,27),(-81,31),(-76,35),(-74,40),(-70,42),(-66,45),(-60,46),(-65,49),(-56,52),(-60,56),(-65,60),(-78,62),(-78,56),(-82,53),(-92,57),(-95,62),(-98,68)],
[(-44,60),(-40,65),(-22,70),(-20,80),(-60,80),(-55,70),(-52,65)],[(-84,22),(-77,20),(-69,19),(-75,21)],[(-24,64),(-14,65),(-16,67),(-23,66)],
[(-6,35),(10,37),(11,34),(20,31),(32,31),(35,27),(37,21),(43,12),(51,12),(48,5),(41,-2),(40,-11),(35,-20),(33,-26),(27,-34),(18,-34),(14,-24),(12,-15),(13,-6),(9,0),(9,4),(4,6),(-7,4),(-13,8),(-17,14),(-16,21),(-10,29)],
[(49,-12),(50,-16),(47,-25),(44,-24),(44,-17)],
[(-9,37),(-9,43),(-1,44),(-4,48),(2,51),(8,54),(9,57),(11,54),(20,55),(22,59),(29,60),(22,60),(24,65),(18,62),(17,57),(12,56),(6,58),(5,62),(15,69),(28,71),(42,67),(60,69),(70,73),(105,77),(133,73),(133,44),(129,42),(129,35),(126,35),(125,39),(121,40),(118,38),(122,37),(119,35),(122,31),(120,26),(114,22),(108,21),(106,18),(109,13),(107,10),(105,9),(103,11),(101,13),(100,9),(103,6),(104.5,1),(100.5,2.5),(98,9),(98,16),(94,16),(91,22),(87,21),(80,15),(80,11),(77,8),(73,17),(72,21),(67,25),(57,26),(50,30),(48,30),(51,25),(56,24),(59,22),(55,17),(44,13),(39,21),(35,28),(34,31),(36,36),(27,37),(26,40),(41,41),(37,45),(30,46),(28,42),(23,40),(23,37),(20,40),(13,45),(18,40),(16,38),(10,44),(3,43),(0,39),(-5,36)],
[(-5,50),(1,51),(0,53),(-3,58),(-6,57),(-3,54)],[(-10,52),(-6,52),(-6,55),(-9,55)],[(95,6),(104,-2),(106,-6),(102,-5)],[(109,1),(113,3),(117,7),(119,5),(117,-1),(115,-4),(110,-3)],[(105,-6),(114,-7),(114,-9),(106,-8)],[(119,1),(125,1),(121,-2),(122,-5),(119,-5)],[(120,18),(122,18),(124,12),(126,7),(122,8)],[(80,9),(82,7),(80,6)],[(113,-22),(122,-17),(130,-12),(137,-12),(137,-33),(130,-32),(123,-34),(115,-35)]]
K=12; w,h=(L1-L0)*K,(T0-B0)*K; im=Image.new('RGBA',(w,h)); d=ImageDraw.Draw(im); st=1.9; row=0
for lat in np.arange(T0-1,B0,-st*.87):
    row+=1
    for lon in np.arange(L0+(row%2)*st/2,L1,st):
        if any(MP(p).contains_point((lon,lat),radius=.3) or MP(p).contains_point((lon,lat),radius=-.3) for p in land):
            g=np.hypot((lon-101)/90,(lat-3)/60); v=np.clip(1-.55*g,.28,1); c=mix(NAVY*1.3,BLUE*1.25,np.array(v)); rr=K*st*(.26+.10*rng.random()); x,y=(lon-L0)*K,(T0-lat)*K
            d.ellipse([x-rr,y-rr,x+rr,y+rr],fill=tuple(int(q) for q in c.clip(0,255))+(255,))
im.resize((1760,976),Image.LANCZOS).save(f'{out}/map.webp',quality=60,alpha_quality=45,method=6)
# archive: 4 shelves of 47 pages, 188 in all
AW,AH=2350,690; arch=np.zeros((AH,AW,4)); rowh=AH//4; n=0; cited={(0,39),(1,12),(1,43),(2,35),(3,41)}; r=np.random.default_rng(4); lit=[]
hat=(np.abs(((np.arange(AW)[None]+3*noise(AH,AW,160,60))%7)/7-.5)*2)*.8+.2*noise(AH,AW,40,5)
for i in range(4):
    base=(i+1)*rowh-12; arch[base:base+5]=[*(BLUE*1.0),255]; arch[base+5:base+9]=[*DEEP,255]
    for j in range(47):
        n+=1; hh=int(rowh*(.60+.22*r.random())); x0=j*50+3; x1=x0+int(r.integers(36,45))
        if (i,j) in cited: hh=int(rowh*.74); x1=x0+44; lit.append((x0/AW*100,(AH-base)/AH*100,(x1-x0)/AW*100,hh/AH*100))
        s=(slice(base-hh,base),slice(x0,x1)); t=r.random()*.22+.12+.16*(j/47)
        a=np.where((t>hat[s])[...,None],BLUE*.95,NAVY*.95); a[:3]=BLUE*1.1; a[:,:2]=BLUE*.75; a[14:17,8:-8]=BLUE*1.2
        arch[s]=np.dstack([a,np.full(a.shape[:2],255.)])
assert n==188
Image.fromarray(arch.clip(0,255).astype('uint8')).save(f'{out}/archive.webp',quality=84)
print('\n'.join('left:%.3f%%;bottom:%.3f%%;width:%.3f%%;height:%.3f%%'%l for l in lit))
# arcade cabinet, seen from the front; the screen is left dark for the live ASCII companion
circ=lambda x,y,r:[(x+r*np.cos(t),y+r*np.sin(t)) for t in np.linspace(0,6.28,40)]
def glass(p,X,Y,S):
    h,w=p.shape[:2]; x=np.broadcast_to(X,(h,w)); y=np.broadcast_to(Y,(h,w))
    s=(x>52)&(x<248)&(y>112)&(y<262); p[s]=[*(DEEP*.9),255]
    e=s&((x<54)|(x>246)|(y<114)|(y>260)); p[e,:3]=BLUE
    m=(x>34)&(x<266)&(y>22)&(y<74); p[m]=[*AMBER,255]
    c=(np.abs(x-132)<3)&(np.abs(y-466)<15)|(np.abs(x-168)<3)&(np.abs(y-466)<15); p[c]=[*AMBER,255]
sprite([(R(18,10,282,556),.22,.35),(R(22,12,278,84),.8,.2),(R(34,94,266,280),.42,.35),
 ([(20,290),(280,290),(298,346),(2,346)],.62,.4),(R(2,346,298,362),.95,0),
 (R(92,284,98,318),.95,0),(circ(95,284,10),.95,0),(circ(178,322,9),.95,0),(circ(206,314,9),.95,0),(circ(234,322,9),.95,0),
 (R(104,420,196,512),.6,.3),(R(18,540,282,556),.9,0)],300,560,'cabinet',post=glass)
