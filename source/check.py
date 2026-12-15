"""Re-open the released STEP solids, run assembly interference and motion tests.
Reference assembly is the through configuration, with the doors closed and cam high.
"""
from model import *
from itertools import combinations
from cad_bundle import _read_stl
from collections import Counter
from zipfile import ZipFile, ZIP_DEFLATED
import xml.etree.ElementTree as ET
colors={'blue':'174783','ivory':'ddd1b7','aqua':'40d9d6','glow':'fcf6c1','brass':'db973d','floor':'344457','bronze':'754630','teal':'125159','steel':'8592a3'}
v=root/'validation'
data={i['id']:json.loads((v/(i['id']+'.json')).read_text()) for i in records()}
def dump(path,obj):
    path.write_text(json.dumps(obj,indent=2))
def color(h):
    return cq.Color(*(int(h[i:i+2],16)/255 for i in (0,2,4)))
def mesh(r):
    vs,ts=_read_stl(root/r['stl'])
    vv=np.array(vs)
    assert np.isfinite(vv).all() and np.allclose(np.ptp(vv,axis=0),r['print_mm'],atol=.03)
    assert abs(vv[:,2].min())<.001
    adj=[set() for _ in vs]
    edges=Counter()
    for f in ts:
        for a,b in zip(f,(f[1],f[2],f[0])):
            adj[a].add(b);adj[b].add(a);edges[a,b]+=1
    assert all(n==1 and edges[b,a]==1 for (a,b),n in edges.items())
    seen=set();stack=[0]
    while stack:
        a=stack.pop()
        if a not in seen:seen.add(a);stack.extend(adj[a]-seen)
    assert len(seen)==len(vs),(r['id'],'components')
    vol=sum(np.dot(vv[a],np.cross(vv[b],vv[c])) for a,b,c in ts)/6
    assert abs(vol/r['volume']-1)<.005
    return vs,ts
def kit(items):
    path=root/'fabrication'/'TARDIS-55A-Fit-Kit.3mf'
    main='http://schemas.microsoft.com/3dmanufacturing/core/2015/02'
    e=ET.Element('model',xmlns=main,unit='millimeter')
    res=ET.SubElement(e,'resources');b=ET.SubElement(e,'build')
    for n,(code,x,y) in enumerate([('00',63,30),('01',145,26),('02',188,26)],1):
        obj=ET.SubElement(res,'object',id=str(n),name=code+' '+data[code]['name'],type='model')
        m=ET.SubElement(obj,'mesh');vv=ET.SubElement(m,'vertices');tt=ET.SubElement(m,'triangles')
        verts,faces=items[code]
        for a1,a2,a3 in verts:ET.SubElement(vv,'vertex',x=str(a1),y=str(a2),z=str(a3))
        for f in faces:ET.SubElement(tt,'triangle',**{'v'+str(i+1):str(t) for i,t in enumerate(f)})
        ET.SubElement(b,'item',objectid=str(n),transform=f'1 0 0 0 1 0 0 0 1 {x} {y} 0')
    with ZipFile(path,'w',ZIP_DEFLATED) as arc:
        arc.writestr('[Content_Types].xml','<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
        arc.writestr('_rels/.rels','<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
        arc.writestr('3D/3dmodel.model',ET.tostring(e,encoding='utf-8',xml_declaration=True))
    with ZipFile(path) as arc:
        e=ET.fromstring(arc.read('3D/3dmodel.model'))
        assert e.get('unit')=='millimeter' and len(e[1])==3
        for o,k in zip(e[0],['00','01','02']):
            assert [(float(a.get('x')),float(a.get('y')),float(a.get('z'))) for a in o[0][0]]==list(map(tuple,items[k][0]))
            assert [tuple(int(a.get('v'+str(i))) for i in (1,2,3)) for a in o[0][1]]==list(map(tuple,items[k][1]))
def overlap(a,b):
    aa=bbox(a);bb=bbox(b)
    if any(min(aa[i+3],bb[i+3])-max(aa[i],bb[i])<1e-5 for i in range(3)):return 0.
    return sum(s.Volume() for s in a.intersect(b).Solids())
def assemble():
    tests={};loc={};built={};hardware={};mats={};bad=[]
    items={k:mesh(r) for k,r in data.items()}
    kit(items)
    print('Mesh, print orientation and kit OK',flush=True)
    tests['mesh_parts']=len(items)
    tests['max_print_mm']=np.max([r['print_mm'] for r in data.values()],axis=0).tolist()
    for k,r in data.items():
        q=cq.importers.importStep(str(root/r['step'])).val()
        assert q.isValid() and len(q.Solids())==1
        p=orient(q,-r['rx'],0,*np.array(r['print_to_local'])[:3,3])
        assert np.allclose(bbox(p),r['local_box_mm'],atol=.0001)
        loc[k]=p
        for j,t in enumerate(r['placements']):
            name=k+'_'+str(j)
            built[name]=orient(p,*t)
            mats[name]=r['color']
    # Hardware is reference only, never an additional print.
    for i,s in enumerate(S):
        hardware[f'Hinge_{i}']=cyl(1.5,197,(X+s*J)*M,(Y-32.5)*M,(D-5)*M+.25)
    hardware['Axle']=fy(3,100,CX*M,CY*M-49,(D+Z)*M)
    built.update(hardware)
    print('Testing the assembled solids',flush=True)
    def verify(k,a,l,b):
        vol=overlap(a,b)
        if vol>1e-4:
            bad.append((k,l,round(vol,6)))
            print('INTERSECTION',bad[-1],flush=True)
    for (k,a),(l,b) in combinations(built.items(),2):verify(k,a,l,b)
    tests['docked_bodies']=len(built)
    tests['docked_pair_count']=len(list(combinations(built,2)))
    rear=loc['12'].translate((X*M,Y*M,D*M))
    for k,a in built.items():verify('Rear panel',rear,k,a)
    tests['closed_back_tested']=True
    solo={k:m for k,m in built.items() if k[0]=='1' or k.startswith('Hinge')}
    for k,a in solo.items():
        q=a.rotate((X*M,Y*M,0),(X*M,Y*M,1),180)
        for l,other in built.items():
            if l not in solo:verify('reversed '+k,q,l,other)
    tests['reversed_dock_tested']=True
    solo['12_0']=rear
    mats['12_0']='blue'
    solo={k:m.translate((-X*M,-Y*M,0)) for k,m in solo.items()}
    # Test all mating shapes of the coupon, not just nominal dimensions.
    for k,q in [('01',loc['01'].rotate((0,0,0),(1,0,0),180).rotate((0,0,0),(0,0,1),180).translate((6*M,0,11*M))),('02',loc['02'].translate((-21*M,0,0)))]:
        verify(k,q,'test-block',loc['00'])
    tests['coupon_insertion_tested']=True
    for k in ['13','14','15','10','31','30','34','35','16','17']:
        cylinders=[f for f in loc[k].Faces() if f.geomType()=='CYLINDER']
        assert cylinders,k
        from OCP.BRepAdaptor import BRepAdaptor_Surface
        diameters=sorted(set(round(BRepAdaptor_Surface(f.wrapped).Cylinder().Radius()*2,4) for f in cylinders))
        wanted={'13':[3.5],'14':[3.5],'15':[3.5],'10':[3.5],'31':[6.2],'30':[6.6],'34':[33.2667,3.6],'35':[32.2667],'16':[5.6],'17':[5.6]}[k]
        assert set(wanted).issubset(diameters),(k,diameters,wanted)
        tests.setdefault('reimported_diameters_mm',{})[k]=diameters

    # Door sweep, including an asymmetric opening and the passage at 90 degrees.
    def leaf(k,sgn,ang):
        o=((X+J*sgn)*M,(Y-32.5)*M,0)
        return built[k].rotate(o,(*o[:2],1),-sgn*ang)
    for angle in range(0,91,5):
        lf=leaf('13_0',-1,angle);rt=leaf('14_0',1,angle)
        for a in (lf,rt):
            for k in ['11_0','11_1','Hinge_0','Hinge_1','15_0','10_0']:
                verify('Door '+str(angle),a,k,built[k])
        for a,b in [(lf,rt),(lf,built['14_0']),(built['13_0'],rt)]:
            verify('Door pair',a,'at '+str(angle),b)
    tests['door_test_deg']=list(range(0,91,5))
    tests['open_width_mm']=round(bbox(rt)[0]-bbox(lf)[3],5)
    tests['headroom_mm']=round(bbox(built['15_0'])[2]-bbox(built['10_0'])[5],5)
    path=box(70,123.5,139.7,X*M,Y*M,D*M+.01)
    for k,a in built.items():
        if not k.startswith(('13','14')):verify('70 x 139.7 passage',path,k,a)
    verify('passage',path,'left',lf);verify('passage',path,'right',rt)
    # Cam, rotor and crank at discrete phases, with analytic extrema.
    p=(CX*M,CY*M,(D+Z)*M)
    for deg in range(0,360,15):
        dz=E*M*(math.cos(math.radians(deg))-1)
        rot=built['35_0'].translate((0,0,dz))
        ca=built['31_0'].rotate(p,(p[0],p[1]+1,p[2]),deg)
        wh=built['32_0'].rotate(p,(p[0],p[1]+1,p[2]),deg)
        verify('cam',ca,'rotor',rot)
        assert abs(bbox(ca)[5]-bbox(rot)[2])<.0001
        for m in ['30_0','34_0']:
            for nm,s in [('cam',ca),('rotor',rot),('wheel',wh)]:
                verify(nm+str(deg),s,m,built[m])
    tests.update(cam_test_deg=list(range(0,360,15)),lift_mm=2*E*M,cam_floor_min_mm=(Z-E-R-2)*M,cam_to_guide_min_mm=(42-Z-E-R)*M,
          contact_on_foot_min_mm=(T-math.hypot(E,4.5))*M,guide_diametral_gap_mm=2*(U-T)*M)
    # Adapter option. Reference envelope excludes motor cable, lug hardware and controller.
    alt={k:a for k,a in built.items() if not k.startswith(('32','33'))}
    alt['50']=loc['50'].translate((CX*M,CY*M,D*M))
    alt['51']=orient(loc['51'],-90,0,CX*M,CY*M+43.5,(D+Z)*M)
    alt['front_stop']=orient(loc['33'],90,0,CX*M,CY*M-42.5,p[2])
    alt['motor_can']=fy(14,19,CX*M,CY*M+62.5,p[2]+8)
    alt['motor_boss']=fy(4.5,1.5,CX*M,CY*M+61,p[2])
    alt['motor_spindle']=join(fy(2.5,6,CX*M,CY*M+52.5,p[2]).intersect(box(3,8,7,CX*M,CY*M+55.5,p[2]-3.5)),fy(2.5,2.5,CX*M,CY*M+58.5,p[2]))
    for (k,a),(l,b) in combinations(alt.items(),2):
        if k not in built or l not in built:verify(k,a,l,b)
    tests['motor_option']='can, boss, flats, coupling, front retainer and bracket'
    tests['intersections_over_0.0001_mm3']=bad
    dump(v/'motion.json',tests)
    if bad:raise ValueError(bad)
    for name,arr in [('Assembly',built),('Police-box',solo),('Motor-option',{k:s for k,s in alt.items() if k not in built or k.startswith(('30','31','34','35','36','4','Axle'))})]:
        asm=cq.Assembly(name='TARDIS55A_'+name)
        for k,a in arr.items():
            asm.add(a,name=k+'-'+data[k[:2]]['name'] if k[:2] in data else k,color=color(colors[mats.get(k,'steel')]))
        path=root/'cad'/('TARDIS-55A-'+name+'.step')
        asm.export(str(path))
        reopened=cq.importers.importStep(str(path)).val()
        assert reopened.isValid() and len(reopened.Solids())==len(arr)
        tests[name+'_step_count']=len(arr);tests[name+'_mm']=bounds(reopened)
    dump(v/'motion.json',tests)
    print(tests)
if __name__=='__main__':assemble()
