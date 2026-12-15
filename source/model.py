"""TARDIS playset A. All local features in 3.75-inch reference units, scaled to 5.5-inch figures before export. +Y points to the rear.
Local shapes are drawn upright as assembled. Print transforms are independent.
Change clearances here or in parameters.json. Recheck all interfaces after edits.
"""
import math, json, os, sys, shutil, csv, tempfile
from pathlib import Path
import cadquery as cq
import numpy as np
from cad_bundle import export_bundle
root=Path(__file__).resolve().parents[1]
P=json.loads((root/'source/parameters.json').read_text())
rev=P['revision']
H=P['door_post_height']; D=P['deck_thickness']; A=P['box_width']; XL=P['deck_width']/2; YL=P['deck_depth']/2
X=P['dock_x']; Y=YL+A/2; CX,CY=P['console_xy']; M=P['figure_inches']/P['reference_inches']; G=P['tongue_gap_mm_per_side']/M
Z=P['axle_height']; E=P['cam_eccentricity']; R=P['cam_radius']
B=P['bearing_diameter_mm']/M; F=P['cam_bore_mm']/M; T=P['rotor_diameter']/2; U=T+P['guide_clearance_diameter_mm']/(2*M)
J=P['hinge_spacing']/2; K=P['hinge_diameter_mm']/(2*M)
def box(w,d,h,x=0,y=0,z=0):
    return cq.Solid.makeBox(w,d,h,(x-w/2,y-d/2,z))
def cyl(r,h,x=0,y=0,z=0,v=(0,0,1)):
    return cq.Solid.makeCylinder(r,h,(x,y,z),v)
def fy(r,l,x,y,z):
    return cyl(r,l,x,y,z,(0,1,0))
def join(a,*b):
    return a.fuse(*b).clean() if b else a
def sub(a,*b):
    return a.cut(*b).clean() if b else a
def turn(a,t):
    return a.rotate((0,0,0),(0,0,1),t) if t else a
def poly(ps,h,z=0):
    return cq.Workplane('XY',origin=(0,0,z)).polyline(ps).close().extrude(h).val()
def hexagon(r,h,z=0):
    return cq.Workplane('XY',origin=(0,0,z)).polygon(6,r*2).extrude(h).val()
def tri(x,y,dx,dy):
    return [(x,y),(x+dx,y),(x,y+dy)]
def octag(w,h,c,z=0,dep=None):
    a=w/2; b=(dep or w)/2
    return poly([(-a+c,-b),(a-c,-b),(a,-b+c),(a,b-c),(a-c,b),(-a+c,b),(-a,b-c),(-a,-b+c)],h,z)
def ring(r,t,h,z=0,x=0,y=0):
    return sub(cyl(r,h,x,y,z),cyl(r-t,h+2,x,y,z-1))
def pose(rx=0,rz=0,x=0,y=0,z=0):
    a,b=math.radians(rx),math.radians(rz)
    s,c=math.sin,math.cos
    return np.array([[c(b),-s(b)*c(a),s(b)*s(a),x],[s(b),c(b)*c(a),-c(b)*s(a),y],[0,s(a),c(a),z],[0,0,0,1.]])
def orient(q,rx,rz,x,y,z):
    if rx:q=q.rotate((0,0,0),(1,0,0),rx)
    return turn(q,rz).translate((x,y,z))
def bbox(q):
    a=q.BoundingBox()
    return [a.xmin,a.ymin,a.zmin,a.xmax,a.ymax,a.zmax]
def bounds(q):
    a=bbox(q);return [round(a[i+3]-a[i],4) for i in range(3)]
def put(x=0,y=0,z=0,rz=0,rx=0):
    return (rx,rz,x,y,z)
def booth(z=0,dx=0,dy=0,t=0):
    return put(X+dx,Y+dy,z,t)
def desk(z=0,dx=0,dy=0,t=0):
    return put(CX+dx,CY+dy,D+z,t)
def socket(x,y,z,rt=0,w=12,d=3,h=4.6):
    return turn(box(w+G*2,d+G*2,h,z=z),rt).translate((x,y,0))
S=(-1,1)
# Deck keys slide down from above. A short key joins box to stage at either end.
KEYS=[(0,y,90) for y in (-88,-30,36,86)]+[(x,0,0) for x in (-120,-60,60,120)]
WALLS=[(8,110,0),(104,110,0),(-154,56,90),(154,56,-90),(154,-40,-90)]
def keycut(x,y,a,z):
    return turn(box(10+2*G,12+2*G,4.3,z=z-4.15),a).translate((x,y,0))
def tile(i,j):
    a=box(XL,YL,D,i*XL/2,j*YL/2)
    tools=[keycut(x,y,t,D) for x,y,t in KEYS]+[keycut(X+u*20,YL,0,D) for u in S]
    for x,y,t in WALLS:
        for s in S:
            tools.append(socket(x+s*30*round(math.cos(math.radians(t)))-.5*round(math.sin(math.radians(t))),y+s*30*round(math.sin(math.radians(t)))+.5*round(math.cos(math.radians(t))),D-5.5,t,16,4,6))
    # Shallow radial inlay lines and engraved outer vents
    a=sub(a,*tools)
    a=sub(a,*[ring(r,w,1.3,D-.6,CX,CY) for r,w in [(62,1.4),(68,1.4),(93,1),(99,2),(135,1.4),(140,1.4),(179,1.4),(184,1.4)]])
    a=sub(a,*[turn(box(132,1,1,x=133,z=D-.6),t).translate((CX,CY,0)) for t in range(0,360,30)])
    if j<0:
        a=sub(a,*[box(3,9,1,x=i*m,y=-105,z=D-.8) for m in range(12,145,7)])
    return a
def base():
    p=octag(A,D,2)
    return sub(p,*[socket(34.5*s,t*22,D-4.4,90) for s in S for t in S],
        *[socket(17*s,31.5,D-4.4) for s in S],*[cyl(K,6, s*J,-32.5,D-5) for s in S],
        *[keycut(20*s,t*A/2,0,D) for s in S for t in S])
def lintel():
    a=sub(box(82,82,13),box(58,58,15,z=-1))
    a=sub(a,*[turn(box(74,2.5,9.8,0,-41,1.6),t) for t in (0,90,180,270)])
    return sub(a,*[socket(34.5*s,t*22,-.2,90) for s in S for t in S],
        *[socket(17*s,31.5,-.2) for s in S],*[cyl(K,15,s*J,-32.5,-1) for s in S],
        *[cyl(1.65,5,36*s,t*36,9) for s in S for t in S])
def roof():
    # Stacked roof, shallow hip and a central bore for the optional beacon.
    a=join(box(79,79,3),box(73,73,3,z=3),box(66,66,2,z=6),
           cq.Workplane('XY',origin=(0,0,8)).rect(64,64).workplane(offset=5).rect(19,19).loft(ruled=True).val(),cyl(8,2,z=13))
    return sub(a,cyl(P["lantern_bore_mm"]/2/M,18,z=-1),*[cyl(1.65,2.5,s*36,t*36,-.2) for s in S for t in S])
def beacon():
    a=join(cyl(5.7,12),*[cyl(6.3,1,z=i) for i in (0,3.6,7.2,11)])
    return sub(a,cyl(P["lantern_bore_mm"]/2/M,10,z=-1))
def cap():
    return join(cyl(7.2,1.8),cq.Solid.makeCone(6.8,2,2.5,(0,0,1.8)))
def panels(a,x,w,y,win=True):
    # All the faces are modeled toward -Y. Six panes, three sunken fields.
    pitch=H/4
    for row in range(3):
        z=4+row*pitch
        a=sub(a,box(w,2.8,pitch-6,x,y+.55,z))
    for c in range(3):
        pane=(w-2.6)/3
        for r in range(2):
            a=sub(a,box(pane,8,(pitch-7.3)/2,x+(c-1)*(pane+1.3),y+2,4+3*pitch+r*((pitch-7.3)/2+1.3)))
    return a
def side():
    # print on the interior face, molding and corner posts up
    a=join(box(77,4,H,0,-35,0),*[box(7,3,H,s*35,-38.5) for s in S],
           box(2.6,1.6,H,0,-37.8),*[box(12,3,4,s*22,-34.5,z) for s in S for z in (-4,H)])
    for s in S:a=panels(a,s*15.8,25,-37)
    return a
def back():
    a=join(box(65,5,H,0,32.5),box(2.3,1,H,0,35.5),
           *[box(12,3,4,s*17,31.5,z) for s in S for z in (-4,H)])
    for s in S:a=turn(panels(turn(a,180),s*15.8,25,-35),180)
    return a
def door(s):
    a=box(31.1,5,H-.8,s*16.05,-32.5,.4)
    a=panels(a,s*15.3,22.4,-35)
    a=join(a,box(1.9,1.6,11,s*2.25,-35.8,H*.51),*[box(2.6,1.9,2,s*2.25,-35.95,H*.51+k) for k in (0,9)])
    if s<0:
        a=join(a,box(21.6,1.8,21,s*15.3,-33.9,3+2*H/4+2))
    else:
        a=join(a,fy(1.85,2.0,3.1,-36.9,H*.51-3.4),fy(7,1.8,16.05,-34.8,H*.625))
    return sub(a,cyl(K,H+2,J*s,-32.5,-1))
def wall():
    a=box(95.4,5,136)
    a=join(a,*[box(16,4,5,s*30,.5,-5) for s in S],*[box(4,2.8,136,s*44,-3.9) for s in S],
        box(84,2.6,5,0,-3.8,0),box(84,2.6,5,0,-3.8,131),box(84,2.6,2,0,-3.8,8),box(84,2.6,2,0,-3.8,126))
    ps=[(x,23+22.5*j) for j in range(5) for x in ([-26,0,26] if j%2==0 else [-13,13])]
    a=sub(a,*[fy(9.2,3.6,x,-4.3,z) for x,z in ps])
    return join(a,*[sub(fy(11.6,1.6,x,-4.1,z),fy(9.2,3,x,-4.4,z)) for x,z in ps])
def jamb():
    a=join(box(12,10,142),box(8,2,135,0,-6,4),box(4,2,116,0,-8,13),box(12,12,8,0,-1),box(12,12,6,0,-1,136))
    return a
def baseframe():
    # Open cup with horizontal bearings and top locating bosses.
    a=sub(octag(56,42,5),octag(48,44,4,z=2))
    a=join(a,*[box(3,12,36,s*29,0,3) for s in S],*[box(2.5,4,38,s*29,t*18,2) for s in S for t in S],
        *[cyl(1.55,3,s*26,t*17,42) for s in S for t in S])
    return sub(a,fy(B/2,65,0,-32,Z),box(7,8,9,16,26,34))
def cam():
    return sub(cyl(R,9),cyl(F/2,11,0,E,-1))
def crank():
    a=join(cyl(15,4.5),cyl(7,2,z=4.5),cyl(2.7,8,0,10.8,4.5))
    return sub(a,cyl(F/2,9,z=-1),*[cyl(2.1,6,10.5*math.sin(k*math.pi/3),10.5*math.cos(k*math.pi/3),-1) for k in range(1,6)])
def stop():
    return ring(5,5-F/2,4)
def console():
    a=join(hexagon(56,3.5),hexagon(54,3.5,z=3.5),hexagon(56,2,z=7),cyl(18,9,z=9),cyl(19,2,z=18))
    a=sub(a,cyl(U,24,z=-1),*[cyl(1.85,4.5,s*26,t*17,-1) for s in S for t in S],
        fy(P["console_LED_bore_mm"]/2/M,11,0,11,14),box(4.6,4.6,12,0,20.4,-1))
    return a
def controls(i):
    # Six separate trapezoids. Buttons, faders, typewriter, scanner and knobs.
    a=poly([(-24.5,-46),(24.5,-46),(11.5,-22),(-11.5,-22)],2)
    items=[]
    def btn(x,y,r=1.45,h=2):items.append(cyl(r,h,x,-y,2))
    def key(x,y,w,d,h=1.6):items.append(box(w,d,h,x,-y,2))
    if i==0:
        for x in (-12,-7,-2,3,8):
            key(x,36,2.8,14,.8);key(x,32+(x+12)//5%3*4,3.8,3,3)
        for j in range(3):btn(15,35+3.6*j)
        for x in (-8,-4,0,4,8):btn(x,25,1.1,1.4)
    if i==1:
        items.append(sub(box(21,12,4,0,-31,2),box(18,9,2,0,-31,4.7)))
        for x in range(-16,17,4):key(x,41,3,3,2.6)
    if i==2:
        for s in S:btn(s*9,35,6,3.5);btn(s*9,35,3.9,6)
        for x in (-8,-4,0,4,8):btn(x,25.7,1.3)
        for x in range(-15,16,5):key(x,43,3.8,1.5)
    if i==3:
        for s in S:
            for x in (5,10,15):key(x*s,38,3,10,1)
            btn(8*s,28,2.6,5)
        key(0,32,4.5,16,3.1);key(0,29,8,3,6)
    if i==4:
        for y in (33,37.5,42):
            for x in range(-13,14,4):key(x,y,3,3,2)
        key(0,26.5,20,4,4)
    if i==5:
        for x in (-13,0,13):btn(x,38,4,3);btn(x,38,2.7,5)
        for j in range(5):
            for k in range(2):btn(-9+j*4.5,26+4*k,1.35,2.5)
    return join(a,*items)
def rotor():
    return sub(cyl(T,78),cyl(T-1.6,78,z=3.6))
def crown():
    return join(cyl(12.8,2),cyl(10,3,z=2),cyl(12,1.6,z=5),cyl(7,2,z=6.6),cyl(4.5,2,z=8.6))
def coupon():
    # Reproduces the three small bores, paired mortises, rotor guide and a roof locator.
    a=box(76,34,8)
    return sub(a,cyl(U,10,-21,0,-1),socket(6,8,2.5,0,16,4,6),socket(6,-8,3.6),
        *[cyl(r,10,x,y,-1) for r,x,y in ((K,22,-9),(F/2,31,-9),(B/2,22,7),(1.65,31,7))])
def sample():
    return join(box(22,24,3),box(16,4,5,0,8,3),box(12,3,4,0,-8,3))
def columnTest():
    return ring(T,1.6,10)
# Vertical lantern post or adhesive gold finish can be added after painting.
def motorBracket():
    z=Z*M
    a=join(box(49,28,3.5,0,73),box(49,3.5,z+15,0,60.75))
    a=sub(a,fy(6.6,8,0,57,z),*[fy(1.8,8,s*17.5,57,z+8) for s in S])
    return a.scale(1/M)
def drive():
    opening=cyl(2.7,7,z=7.9).intersect(box(3.4,7,7,z=7.9))
    return sub(cyl(7,14),cyl(3.1,9,z=-1),opening).scale(1/M)
def records():
    L=[]
    def add(n,name,col,fn,places,rx=0,group='Room',count=None):
        L.append(dict(id=n,name=name,color=col,fn=fn,placements=places,rx=rx,group=group,quantity=len(places) if count==None else count))
    add('00','Test-block','ivory',coupon,[],group='Fit',count=1)
    add('01','Test-tabs','bronze',sample,[],group='Fit',count=1)
    add('02','Test-rotor','aqua',columnTest,[],group='Fit',count=1)
    for n,name,col,f,pl,r in [
        ('10','Threshold','blue',base,[booth()],0),
        ('11','Side','blue',side,[booth(D,t=t) for t in (90,-90)],-90),
        ('12','Rear-panel','blue',back,[],90),
        ('13','Phone-door','blue',lambda:door(-1),[booth(D)],-90),
        ('14','Lock-door','blue',lambda:door(1),[booth(D)],-90),
        ('15','Sign-beam','blue',lintel,[booth(D+H)],0),
        ('16','Roof','blue',roof,[booth(D+H+13)],0),
        ('17','Lantern','glow',beacon,[booth(D+H+28)],0),
        ('18','Finial','blue',cap,[booth(D+H+40)],0),
        ('19','Roof-peg','blue',lambda:cyl(1.4,5.6),[booth(D+H+9.5,36*s,36*t) for s in S for t in S],0)]:
        add(n,name,col,f,pl,r,'Box',1 if n=='12' else None)
    for idx,(i,j) in enumerate([(-1,-1),(1,-1),(-1,1),(1,1)]):
        add(str(20+idx),('Front' if j<0 else 'Rear')+('-left' if i<0 else '-right'),'floor',lambda i=i,j=j:tile(i,j),[put()])
    add('24','Bridge-key','brass',lambda:box(10,12,4),[put(x,y,D-4.15,rt) for x,y,rt in KEYS+[(X+20*s,YL,0) for s in S]])
    add('25','Roundel-wall','ivory',wall,[put(x,y,D,a) for x,y,a in WALLS],-90)
    add('26','Portal-trim','bronze',jamb,[put(-142,108,D),put(-46,108,D)],-90)
    for n,name,col,f,pl,r in [
        ('30','Plinth','bronze',baseframe,[desk()],0),
        ('31','Eccentric','brass',cam,[put(CX,CY-4.5,D+Z+E,rx=-90)],0),
        ('32','Handwheel','brass',crank,[put(CX,CY-29,D+Z,rx=90)],0),
        ('33','Retainer','bronze',stop,[put(CX,CY+28.7,D+Z,rx=-90)],0),
        ('34','Console','bronze',console,[desk(42)],0),
        ('35','Time-rotor','aqua',rotor,[desk(Z+E+R)],0),
        ('36','Crown','brass',crown,[desk(Z+E+R+78)],0)]:
        add(n,name,col,f,pl,r,'Console')
    for i,label in enumerate(['Faders','Scanner','Dials','Lever','Keyboard','Trimmers']):
        add(str(40+i),label,'teal',lambda i=i:controls(i),[desk(51,t=60*i)],0,'Console')
    add('50','Motor-bracket','bronze',motorBracket,[],0,'Motor',1)
    add('51','Motor-coupler','brass',drive,[],0,'Motor',1)
    return L
def part(rec):
    name=rec['id']+'-'+rec['name']
    shape=rec['fn']().clean().scale(M)
    q=orient(shape,rec['rx'],0,0,0,0)
    loc=bbox(q)
    x,y,z=(-(loc[0]+loc[3])/2,-(loc[1]+loc[4])/2,-loc[2])
    q=q.translate((x,y,z))
    inv=np.linalg.inv(pose(rec['rx'],0,x,y,z))
    info={k:v for k,v in rec.items() if k!='fn'}
    info['placements']=[list(v[:2])+[round(k*M,9) for k in v[2:]] for v in rec['placements']]
    info.update(print_mm=bounds(q),local_box_mm=[round(m,5) for m in bbox(shape)],print_to_local=inv.round(9).tolist(),volume=round(q.Volume(),4))
    with tempfile.TemporaryDirectory() as out:
        rep=export_bundle(q,out,name,rev,mesh_formats=('stl',),linear_tolerance_mm=.018,angular_tolerance_rad=.12)
        if rep['geometry_status']!='PASS':raise ValueError((name,rep['errors']))
        for f in rep['files']:
            if f['path'].endswith('.svg'):continue
            src=Path(out)/f['path']
            dest=('fabrication/STL' if src.suffix=='.stl' else 'cad/parts')+'/'+src.name
            shutil.copyfile(src,root/dest)
            info[src.suffix[1:]]=dest
        info['checks']=rep['checks']
        info['software']=rep['software']
        (root/'validation'/(rec['id']+'.json')).write_text(json.dumps(info,indent=2))
    print(name,info['print_mm'],flush=True)
def run(ids):
    for p in ['fabrication/STL','cad/parts','validation']:(root/p).mkdir(parents=True,exist_ok=True)
    for r in records():
        if not ids or r['id'] in ids:
            try:part(r)
            except Exception as e:print('FAIL',r['id'],str(e),flush=True);raise
if __name__=='__main__':run(sys.argv[1:])
