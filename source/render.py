"""Blender 4.3. Run after graphics.py and check.py. Reconstruct actual CAD meshes using their print transforms."""
import bpy, math, json, sys, os, struct
from pathlib import Path
from mathutils import Matrix, Vector
from math import pi, radians
root=Path(__file__).resolve().parents[1]
sc=bpy.context.scene
art=Path(os.getenv('ART_TEMP','/tmp/tt55art'))
P=json.loads((root/'source/parameters.json').read_text());s=P['figure_inches']/P['reference_inches']
C=Vector((*P['console_xy'],8))*s; B=Vector((P['dock_x'],158,0))*s
def tr(x,y,z):return Matrix.Translation((x,y,z))
def rz(t):return Matrix.Rotation(radians(t),4,'Z')
def rx(t):return Matrix.Rotation(radians(t),4,'X')
def col(h):return tuple(((int(h[n:n+2],16)/255+.055)/1.055)**2.4 for n in (0,2,4))+(1,)
def material(k,h,r=.4,m=0,e=0):
    mat=bpy.data.materials.new(k);mat.use_nodes=True
    p=mat.node_tree.nodes.get('Principled BSDF'); p.inputs['Base Color'].default_value=col(h)
    p.inputs['Roughness'].default_value=r;p.inputs['Metallic'].default_value=m
    p.inputs['Emission Color'].default_value=col(h);p.inputs['Emission Strength'].default_value=e
    return mat
mats={k:material(k,*v) for k,v in dict(blue=('18468a',.34,.16),ivory=('e7d9b9',.44,.12),aqua=('27d8de',.26,.18,.95),glow=('fff0c4',.3,.05,2.3),
    brass=('d4964c',.32,.56),floor=('3b505e',.42,.25),bronze=('945031',.38,.52),teal=('17505a',.29,.24),edge=('102e43',.3,.28),
    steel=('d5d5c9',.29,.68),black=('122027',.3,.23),sun=('ffb32e',.3,.23,.45),ruby=('d24026',.3,.2,.25),milk=('cfecfa',.24,.12,.54),mint=('5afde7',.29,.16,.63), ground=('192e3f',.75,0)).items()}
images={}
def pic(k):
    if k in images:return images[k]
    mat=material(k,'ffffff',.48);nt=mat.node_tree
    t=nt.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(str(art/(k+'.png')))
    p=nt.nodes.get('Principled BSDF')
    for output,input in [('Color','Base Color'),('Color','Emission Color'),('Alpha','Alpha')]:nt.links.new(t.outputs[output],p.inputs[input])
    p.inputs['Emission Strength'].default_value=.2 if k=='sign' else .09
    images[k]=mat
    return mat
def mesh(name,v,f,m):
    q=bpy.data.meshes.new(name);q.from_pydata(v,[],f);q.update()
    obj=bpy.data.objects.new(name,q);bpy.context.collection.objects.link(obj)
    q.materials.append(m);return obj
def decal(k,w,h,ma,hor=False):
    o=mesh(k,[(-w/2,0,-h/2),(w/2,0,-h/2),(w/2,0,h/2),(-w/2,0,h/2)],[(0,1,2,3)],mats[k] if k in mats else pic(k))
    uv=o.data.uv_layers.new(name='UVMap')
    for i,pt in enumerate([(0,0),(1,0),(1,1),(0,1)]):uv.data[i].uv=pt
    o.matrix_world=ma@(rx(-90) if hor else Matrix.Identity(4))
def rod(name,rad,h,mat,ma):
    bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=rad,depth=h)
    o=bpy.context.object;o.name=name;o.data.materials.append(mats[mat]);o.matrix_world=ma
    bevel(o,.22)
def bevel(o,w=.44):
    mod=o.modifiers.new('Painted edge','BEVEL');mod.width=w;mod.segments=2;mod.limit_method='ANGLE';mod.angle_limit=.52;mod.harden_normals=True
    mod=o.modifiers.new('Normals','WEIGHTED_NORMAL');mod.keep_sharp=True
def solid(r):
    buf=(root/r['stl']).read_bytes()
    pts=[];ind={};fs=[];inv=Matrix(r['print_to_local'])
    for f in struct.iter_unpack('<12fH',buf[84:]):
        face=[]
        for j in (3,6,9):
            p=f[j:j+3]
            if p not in ind: ind[p]=len(pts);pts.append(inv@Vector(p))
            face.append(ind[p])
        fs.append(face)
    z=r['id'];o=mesh(z,pts,fs,mats[r['color']])
    idx={'':0}
    for p in o.data.polygons:
        x,y,h=p.center/s; key=''
        if z in ['13','14'] and y<-35.001:key='brass'
        if z=='25' and y<-2.6 and abs(x)<41 and h>10 and h<126:key='brass' if abs(x)<41 else ''
        if z in ('20','21','22','23') and 7.1<h<7.45:
            rad=((x-34)**2+(y+10)**2)**.5;key='brass' if (60<rad<69 or 97<rad<100 or 134<rad<141) else 'edge'
        if z=='26' and y<-7.01:key='mint'
        if z=='34':
            if h>17.99:key='brass'
            elif 3.5<h<7:key='edge'
        if z=='30' and abs(x)>28:key='brass'
        if z=='35' and h>38:
            key='mint'
        if z=='36' and 2.0<h<5:key='bronze'
        if z.startswith('4') and h>2.02:
            if z=='41' and y>-39:key='black'
            elif z=='42':key='brass' if h>5 else 'black'
            elif z=='40' and h<2.81:key='black'
            elif z=='44':key='ivory' if y<-30 else 'brass'
            else:
                center=p.center
                key=['ruby','sun','milk','brass','mint','steel'][int(round((x+24)/5)+round((y+40)/7))%6]
        if key not in idx:idx[key]=len(o.data.materials);o.data.materials.append(mats[key])
        p.material_index=idx[key]
    bevel(o,.27 if z.startswith('4') or z in ('13','14','25') else .51)
    return o
def light(pos,target,power,size,h):
    d=bpy.data.lights.new('Softbox','AREA');d.energy=power;d.shape='DISK';d.size=size;d.color=col(h)[:3]
    o=bpy.data.objects.new('Softbox',d);bpy.context.collection.objects.link(o);o.location=pos
    o.rotation_euler=(Vector(target)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
def scene(mode):
    bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
    boxonly=mode in ['box','shell','doors']
    consoleonly=mode in ['works','console']
    for f in sorted((root/'validation').glob('??.json')):
        r=json.loads(f.read_text());z=r['id'];g=r['group']
        if g in ('Fit','Motor') or (boxonly and g!='Box') or (consoleonly and g!='Console') or (mode=='floor' and g!='Room'):continue
        loc=r['placements'][:]
        if mode in ('box','shell') and z=='12':loc=[[0,0,B.x,B.y,8*s]]
        for j,(a,b,x,y,h) in enumerate(loc):
            ma=tr(x,y,h)@rz(b)@rx(a)
            if mode in ('doors','open') and z in ('13','14'):
                sg=(-1 if z=='13' else 1)
                pt=B+Vector((sg*29.1,-32.5,0))*s
                ma=tr(*pt)@rz(-sg*90)@tr(*(-pt))@ma
            if mode=='shell':
                off={'10':(0,0,-40),'11':((1 if j==0 else -1)*68,0,0),'12':(0,68,0),'13':(-12,-71,0),'14':(12,-71,0),'15':(0,0,40),'16':(0,0,85),'17':(0,0,117),'18':(0,0,139),'19':(0,0,61)}
                ma=tr(*off[z])@ma
            if mode=='works':
                off={'30':(0,0,0),'31':(0,0,66),'32':(0,-60,0),'33':(0,60,0),'34':(0,0,80),'35':(0,0,153),'36':(0,0,182)}
                ma=tr(*off.get(z,(0,0,119)))@ma
            if mode=='floor':
                if z=='25':ma=tr(0,0,36)@ma
                if z=='24':ma=tr(0,0,14)@ma
            ob=solid(r);ob.matrix_world=ma
            def d(k,w,h,x,y,z,t=0,hor=False):
                decal(k,w,h,ma@rz(t)@tr(x*s,y*s,z*s),hor)
            if z=='15':
                for t in [0,90,180,270]:d('sign',108,14,0,-39.81,6.5,t)
            if z=='13':d('phone',31,30,-15.3,-34.85,74.5)
            if z=='14':d('seal',20,20,16.05,-34.85,73.75)
            if z in ('13','14'):d('milk',35,38,-15.3 if z=='13' else 15.3,-29.94,104.25)
            if z=='11':
                for x in [-15.8,15.8]:d('milk',40,38,x,-32.97,104.25)
            if z=='12':
                for x in [-15.8,15.8]:d('milk',40,38,x,29.97,104.25,0)
            if z=='25':
                for row in range(5):
                    for i,x in enumerate([-26,0,26] if not row%2 else [-13,13]):
                        d('disc'+str((i+row+j)%3),26.5,26.5,x,-.74,23+22.5*row)
            if z=='41':d('screen',26,12.7,0,-31,4.75,0,True)
            if z=='35':
                # Illustrated metallic pinstripes are paint, placed above the guide at both travel limits.
                for k in (45,47,72,74):rod('Paint ring',11.03*s,1.4,'brass',ma@tr(0,0,k*s))
                for n in range(8):rod('Flute paint',.41,33,'teal',ma@rz(n*45)@tr(0,11*s,59.5*s))
    if not consoleonly and mode!='floor':
        for sg in (-1,1):
            rod('Hinge',1.5,197,'steel',tr(*B)@tr(29.1*sg*s+(-12 if sg<0 else 12)*(mode=='shell'),-32.5*s-71*(mode=='shell'),103.15))
    if not boxonly and mode!='floor':rod('Axle',3,100,'steel',tr(*C)@tr(0,1,20*s)@rx(90))
    if mode in ('hero','open','box','console','doors'):
        bpy.ops.mesh.primitive_plane_add(size=12000,location=(0,0,-.03 if not consoleonly else C.z-.03))
        bpy.context.object.data.materials.append(mats['ground'])
    cfg={'hero':[(0,42,111),(.31,-1,.54),728,1700,1240],
        'open':[(0,50,114),(-.13,-1,.37),624,1450,980],
        'box':[B+Vector((0,0,122)),(.76,-1,.30),246,880,1100],
        'doors':[B+Vector((0,0,120)),(.18,-1,.18),238,800,1000],
        'shell':[B+Vector((0,0,160)),(.66,-1,.49),435,1150,1320],
        'works':[C+Vector((0,0,180)),(.69,-1,.48),365,1050,1360],
        'console':[C+Vector((0,0,93)),(.48,-1,.69),275,1080,980],
        'floor':[(0,0,122),(-.53,-1,.97),855,1400,1000]}
    t,vec,scale,w,h=cfg[mode];t=Vector(t)
    cam=bpy.data.cameras.new('Camera');o=bpy.data.objects.new('Camera',cam);bpy.context.collection.objects.link(o)
    o.location=t+Vector(vec)*1200;o.rotation_euler=(t-o.location).to_track_quat('-Z','Y').to_euler()
    cam.type='ORTHO';cam.ortho_scale=scale*max(1,h/w);cam.clip_end=10000;sc.camera=o
    light(t+Vector((-370,-420,580)),t,8400000,470,'fff0d4')
    light(t+Vector((520,-220,360)),t,5100000,400,'b8e1ff')
    light(t+Vector((110,440,420)),t,9400000,390,'b6e6ff')
    light(t+Vector((-90,-450,150)),t,1600000,300,'fffaf1')
    sc.render.engine='CYCLES';sc.cycles.samples=int(os.getenv('SAMPLES','32'));sc.cycles.use_denoising=False
    sc.cycles.max_bounces=4;sc.cycles.transparent_max_bounces=4
    sc.view_settings.exposure=-.48;sc.world.use_nodes=True;node=sc.world.node_tree.nodes['Background'];node.inputs[0].default_value=(.34,.45,.63,1);node.inputs[1].default_value=.49
    sc.render.resolution_x=w;sc.render.resolution_y=h;sc.render.resolution_percentage=int(os.getenv('SCALE','100'))
    sc.render.image_settings.file_format='PNG';sc.render.film_transparent=mode in ['floor','shell','works']
    sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
    sc.render.filepath=str(root/'previews'/(mode+'.png'))
    bpy.ops.render.render(write_still=True)
for mode in sys.argv[sys.argv.index('--')+1:]:scene(mode)
