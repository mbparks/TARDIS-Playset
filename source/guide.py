"""Illustrated guide and vector reference details. Regenerate after the CAD and preview checks."""
from graphics import root,fm,mm,Canvas,HexColor
from reportlab.lib.utils import ImageReader
import json,math,csv
from pathlib import Path
P=json.loads((root/'source/parameters.json').read_text());s=P['figure_inches']/P['reference_inches']
v=json.loads((root/'validation/motion.json').read_text())
part={i['id']:i for i in (json.loads(x.read_text()) for x in sorted((root/'validation').glob('??.json')))}
blue='#122E42'; ink='#153344';soft='#425F6C';teal='#006E72'; cream='#F8F5EB';gold='#D7A354';steel='#CAD9D7'; pale='#E2EFEB';white='#FFFFFF';copper='#9B5020';grey='#EBECE5'
A,B,H=v['Assembly_mm'];case=part['10']['print_mm'][0];floor=part['10']['print_mm'][2]
door=v['open_width_mm'];head=v['headroom_mm']; travel=v['lift_mm'];axle=P['axle_height']*s;R=P['cam_radius']*s;e=P['cam_eccentricity']*s
hinge=P['hinge_spacing']*s/2;rot=part['35']['print_mm'][0];guide=rot+v['guide_diametral_gap_mm'];W=612;Hpt=792
dst=root/'drawings/TARDIS-55A-Workshop-Guide.pdf'
c=Canvas(str(dst),pagesize=(W,Hpt));c.setTitle('TARDIS 55 A   |   Workshop guide for 5.5-inch figures');c.setAuthor('Green Shoe Garage')
def txt(x,y,t,sz=10,font='S',k=ink,a=0):
    c.setFont(font,sz);c.setFillColor(HexColor(k))
    [c.drawString,c.drawCentredString,c.drawRightString][a](x,y,str(t))
def shape(xs,k,l=1,fc=None,close=False):
    c.setLineWidth(l);c.setStrokeColor(HexColor(k));p=c.beginPath();p.moveTo(*xs[0])
    for pt in xs[1:]:p.lineTo(*pt)
    if close:p.close()
    if fc:c.setFillColor(HexColor(fc))
    c.drawPath(p,fill=bool(fc),stroke=1)
def rect(x,y,w,h,fc,edge=None,l=.65):
    c.setFillColor(HexColor(fc));c.setStrokeColor(HexColor(edge or fc));c.setLineWidth(l);c.rect(x,y,w,h,fill=1,stroke=bool(edge))
def circle(x,y,r,k,fc=None,l=.75):
    c.setLineWidth(l);c.setStrokeColor(HexColor(k))
    if fc:c.setFillColor(HexColor(fc))
    c.circle(x,y,r,stroke=1,fill=bool(fc))
def ln(x,y,X,Y,k=steel,l=.8):shape([(x,y),(X,Y)],k,l)
def para(x,y,t,w,sz=10.6,lead=14.2,k=ink,font='S'):
    line=''
    for word in t.split()+[None]:
        if word and fm.stringWidth((line+' '+word).strip(),font,sz)<=w:line=(line+' '+word).strip()
        else:
            txt(x,y,line,sz,font,k);y-=lead;line=word or ''
    return y
def pic(name,x,y,w,h,fc=None):
    im=ImageReader(str(root/'previews'/(name+'.png')));a,b=im.getSize();sf=min(w/a,h/b)
    if fc:rect(x,y,w,h,fc)
    c.drawImage(im,x+(w-a*sf)/2,y+(h-b*sf)/2,a*sf,b*sf,mask='auto')
def mini(x,y,t):txt(x,y,t,8.8,'M',teal)
def header(n,section,title,deck):
    rect(0,0,W,Hpt,cream);rect(0,770,612,22,blue)
    txt(36,750,'TARDIS    /    55 A     •     '+section.upper(),9.2,'M',teal)
    txt(576,750,'GREEN SHOE GARAGE',9.2,'M',soft,2)
    txt(35,702,title,39,'H',blue);para(36,679,deck,536,11.5,15,soft)
    ln(36,646,576,646,teal,1.3)
    ln(36,43,576,43);txt(36,25,'55 A    /    14 DEC 2026    /    PLA PROTOTYPE    /    DO NOT SCALE DRAWING',8,'M',soft)
    txt(576,24,f'{n:02d}   /   10',9,'M',teal,2)
def step(x,y,w,num,title,body,sz=10.3):
    txt(x,y,num,10.5,'M',copper);txt(x+27,y,title,12.4,'B',ink)
    return para(x+27,y-18,body,w-27,sz,sz*1.31,soft)
def note(y,label,body,h=65):
    rect(36,y,540,h,pale);rect(36,y,3,h,teal);txt(49,y+h-18,label,10.8,'B',teal)
    return para(49,y+h-35,body,516,10.05,13)
def tab(x,y,cols,rows,lead=20,sz=10):
    for j,row in enumerate(rows):
        rect(x,y-lead,sum(cols),lead,blue if j==0 else (white if j%2 else grey))
        a=x+7
        for wi,t in zip(cols,row):
            fs=sz if j else sz-.55;ft='M' if j==0 else 'S'
            if fm.stringWidth(str(t),ft,fs)>wi-11:print('Wide row',t)
            txt(a,y-lead*.68,t,fs,ft,white if j==0 else ink)
            a+=wi
        y-=lead
    return y
def dim(x,y,X,Y,t):
    ang=math.atan2(Y-y,X-x)
    L=math.hypot(X-x,Y-y)
    c.saveState();c.translate(x,y);c.rotate(math.degrees(ang));ln(0,0,L,0,teal,.65)
    for a,b in [(0,1),(L,-1)]:
        ln(a,-4,a,4,teal,.65);shape([(a+b*5,1.7),(a,0),(a+b*5,-1.7)],teal,.6,teal,True)
    txt(L/2,4,t,8.5,'M',teal,1)
    c.restoreState()
def end():c.showPage()
# 1
rect(0,0,612,792,blue);rect(0,785,612,7,gold);txt(33,751,'GREEN SHOE GARAGE     /     MODEL WORKSHOP                                      REV A',10,'M',gold)
txt(30,671,'TARDIS',91,'T',white);txt(310,698,'POLICE BOX &',28,'H',white);txt(310,669,'CONSOLE ROOM',28,'H',white)
txt(33,638,'A mechanical playset for 5.5-inch Doctor Who figures',16,'S','#C6EDE6')
pic('hero',0,163,612,448)
rect(0,0,612,161,cream);txt(34,128,'Bigger on the inside',23,'B')
para(35,103,'Push both doors inward and walk a figure into the console room. Turn the handwheel to send the time rotor up and down. For a standalone police box, lift off the roof and fit the rear panel.',534,11.6,15.3,soft)
ln(35,52,577,52);txt(35,30,f'{A:.0f} × {B:.0f} × {H:.0f} mm ASSEMBLED     /     5.5 IN     /     FIRST-PRINT PROTOTYPE',9.4,'M',teal)
end()
# 2
header(2,'Before printing','Start with three small parts','Use the same printer, plate, material and process for the coupons and their mating parts. All STL coordinates are millimetres. Keep every import at 100%.')
mini(36,624,'00   /   TEST BLOCK     •     TOP VIEW     •     1:1')
q=mm;bx=36+38*s*q;by=522
rect(bx-38*s*q,by-17*s*q,76*s*q,34*s*q,white,ink)
for x,y,r in [(-21,0,guide/2),(22,-9,1.75),(31,-9,3.1),(22,7,3.3),(31,7,1.65*s)]:
    circle(bx+x*s*q,by+y*s*q,r*q,teal,pale)
for y,w,d in [(8,16,4),(-8,12,3)]:
    rect(bx+6*s*q-(w*s+.7)*q/2,by+y*s*q-(d*s+.7)*q/2,(w*s+.7)*q,(d*s+.7)*q,pale,teal)
txt(bx-21*s*q,by-3,f'Ø{guide:.2f}',10,'M',teal,1)
dim(36,438,36+76*s*q,438,'111.47')
for y,lab,body in [(587,'01   /   PAIRED TABS','Match the wide tab to the wide slot. Both tabs should seat with finger pressure.'),(503,'02   /   ROTOR RING','The ring should slide through the large opening without catching or rocking sharply.')]:
    mini(371,y,lab);para(371,y-17,body,204,10.15,13.4)
tab(36,418,[130,134,276],[('HOLES ON BLOCK','NOMINAL Ø','WHAT TO CHECK'),('Upper pair, left to right','6.60  /  4.84','6 mm axle rotates freely. Test a printed roof peg.'),('Lower pair, left to right','3.50  /  6.20','3 mm pin slides. The 6 mm axle fits for bonding.')],21,9.9)
step(36,327,258,'01','Import the test kit','Open TARDIS-55A-Fit-Kit.3mf as geometry in Bambu Studio. It holds 00–02 only. Select the actual printer profile. Check the block is 111.47 mm wide before slicing.')
step(312,327,264,'02','Choose the print setup','Start with PLA, a 0.4 mm nozzle, 0.20 mm layers, three walls, four top and bottom layers and 15% infill. Try 0.16 mm on the controls and four walls on drive parts.')
step(36,204,258,'03','Read the layer preview','Use the supplied orientation. Inspect the long door bores, plinth bearings, recesses under the sign beam and LED ports. Keep support out of enclosed holes. Test bridges or ream to fit.')
step(312,204,264,'04','Correct the fit locally','Check for first-layer flare, seam bumps and burrs. Test 31 and 33 on the axle. The block tests vertical bores only. Check horizontal holes on the real parts before bonding.')
note(56,'Shop setup remains open','I used the H2S build volume as a reference. The largest tile measures 234.67 × 170.13 mm. Check the selected plate, margins, brim and supports before starting a print.',58)
end()
# 3
header(3,'Parts list','What to put on the bench','Part numbers match the first two digits of each print file. The quantities below cover the handwheel version, including a loose back panel for display.')
rows=[('ID','PRINT','QTY','SIZE ON PLATE  /  X × Y × Z IN MM','FINISH')]
colors={'bronze':'Copper','teal':'Teal','blue':'Blue','brass':'Gold','floor':'Slate','glow':'Frosted','ivory':'Ivory','aqua':'Aqua'}
for n,r in part.items():
    if r['group'] in ('Fit','Motor'):continue
    rows.append((n,r['name'].replace('-',' '),str(r['quantity']),'  ×  '.join(f'{j:.2f}' for j in r['print_mm']),colors[r['color']]))
tab(36,633,[36,124,37,254,89],rows,15.35,9.35)
mini(36,136,'ADDITIONAL HARDWARE   /   MANUAL BUILD')
para(36,118,'Two smooth Ø3 × 197 mm hinge pins and one straight Ø6 × 100 mm axle. Deburr the ends. Use brass or stainless rod, a suitable two-part adhesive, removable tape, and optional translucent window film.',538,10.4,13.6)
para(36,76,'For motor drive, substitute 50 and 51 for 32. Move 33 to the front. See pages 8–9 for the motor, fasteners, controller and lights.',534,10,12.8,teal,'B')
end()
# 4
header(4,'Assembly   /   10–19','Build the police box','Keep the sign beam and roof removable. The beam captures the rear wall, so lifting it lets you switch between a complete box and a walk-through doorway.')
pic('shell',27,243,290,382)
mini(46,248,'EXPLODED BOX    /    NTS')
y=614
for num,title,body in [
('01','Stand the sides','With the two small hinge holes toward you, set 10 flat. Seat both 11 panels with trim outward. Fit 12 only for a closed back. Its two tabs use the rear sockets.'),
('02','Hang the doors','Set 13 on the left and 14 on the right, windows up. Use paper shims under each leaf while sliding the two Ø3 × 197 mm pins into the base. Keep the pins loose.'),
('03','Capture the pins','Lower 15 over the pins and side tabs with the sign recesses facing out. Check that the top of each pin stays below the roof. Remove the shims. Open each leaf inward.'),
('04','Crown the box','Dry-fit four 19 pegs into 15. Bond them to 16 only. Align the holes in 16 and 17. Fit the optional LED before closing with 18. Bond the lantern and finial to the roof.')]:
    y=step(326,y,250,num,title,body,10.15)-17
ln(36,226,576,226)
pic('box',36,60,123,153);pic('doors',166,60,123,153)
txt(307,193,'Change the doorway',14,'B')
para(307,172,'Lift 16, support the walls, remove 15 and lift 12 straight up. Replace 15 and 16. With both doors at 90°, push a figure through from either side. Turn the whole box around at the dock to face the street.',267,10.35,13.4,soft)
para(307,88,'Keep paint off the hinge line. Bond only the two fixed sides to the base after checking the fit.',266,10.2,13,teal,'B')
end()
# 5
header(5,'Assembly   /   20–26','Lay out the console room','Use the open edge as the front. Work on a flat table and keep the four floor tiles supported. The rectangular keys align the seams and lift straight out.')
mini(36,621,'FLOOR PLAN    /    THIRD ANGLE    /    1:5    /    MM')
u=mm/5;ox=187;oy=403
def plan(x,y,w,h,fc,k=ink):
    rect(ox+(x-w/2)*s*u,oy+(y-h/2)*s*u,w*s*u,h*s*u,fc,k)
for j in range(4):
    x=(-80 if j%2==0 else 80);y=(-58 if j<2 else 58)
    plan(x,y,160,116,white);txt(ox+x*s*u,oy+y*s*u,str(20+j),13,'M',soft,1)
plan(-94,158,84,84,'#C0D6EB');txt(ox-94*s*u,oy+158*s*u-3,'10',11,'M',blue,1)
for a,b,x,y,h in part['25']['placements']:
    plan(x/s,y/s,95.4 if not b else 5,5 if not b else 95.4,teal)
for a,b,x,y,h in part['26']['placements']:plan(x/s,y/s,12,12,gold)
for a,b,x,y,h in part['24']['placements']:plan(x/s,y/s,12 if b else 10,10 if b else 12,gold,copper)
px,py=[origin+t*s*u for origin,t in zip((ox,oy),P['console_xy'])]
shape([(px+56*s*u*math.cos(i*math.pi/3),py+56*s*u*math.sin(i*math.pi/3)) for i in range(6)],teal,.9,pale,True)
circle(px,py,19*s*u,teal);txt(px,py-3,'34',9,'M',teal,1)
dim(ox-A*u/2,290,ox+A*u/2,290,f'{A:.2f}')
dim(ox-A*u/2-10,oy-116*s*u,ox-A*u/2-10,oy+200*s*u,f'{B:.2f}')
txt(ox,272,'FRONT     /     –Y',8.5,'M',teal,1)
pic('floor',331,374,250,220);mini(337,376,'WALLS & KEYS    /    NTS')
para(337,353,'The four-way seam is X0, Y0. The table is Z0. Place the box at X –137.87, Y +231.73. The rotor axis is X +49.87, Y –14.67. The floor is 11.73 mm above the table.',238,10.2,13.4,soft)
ln(36,255,576,255)
step(36,231,263,'01','Join the four tiles','Match the curved tracks and point the vents toward you. Place eight 24 keys flush across the four seams. Use removable tape underneath or bond the seams for a permanent floor.')
step(312,231,264,'02','Set the walls','Press five 25 panels into the sockets, roundels facing in. Two span the back, two the right side and one the left. If a panel rocks, shim or bond it after checking the fit.')
step(36,121,263,'03','Fit the portal','Center the 26 trims at X –208.27 and –67.47, Y +158.40. Face the ribs forward. Check clearance, then bond them to the deck.')
step(312,121,264,'04','Dock the box','Butt 10 against tile 22. Drop the last two 24 keys into the shared pockets. Leave these loose. Lift them out before separating the box.')
end()
# 6
header(6,'Assembly   /   30–45','Make the time rotor move','The offset disc acts as a cam. Its rim pushes the flat bottom of the rotor up. Gravity returns the rotor as the low side comes around. Assemble this module off the deck first.')
pic('works',22,244,272,390);mini(42,239,'DRIVE STACK    /    NTS')
y=615
for num,title,body in [
('01','Locate the cam','Face the cable notch of 30 away from you. Pass the Ø6 × 100 mm axle through the front bearing, 31 and the rear bearing. Center 31 inside the plinth. Set the axle ends 49 mm forward and 51 mm behind the plinth center.'),
('02','Test the drive','Slide 32 onto the front with the grip outward and 33 onto the rear. Leave about 1 mm between each part and the housing. Turn the shaft to check the cam clears the floor. For motor drive, use page 8 instead.'),
('03','Secure the rotating parts','Mark the positions. Bond 31, 32 and 33 to the axle with small dabs of adhesive. Keep both bearings clean. Allow a full cure. Verify free rotation again before installing the tabletop.'),
('04','Fit the follower','Align 34 with the four locator pins and put the cable hole at the rear. Drop 35 through the guide with the closed end down. Bond 36 over its open end. Leave 34 removable for service.')]:
    y=step(290,y,286,num,title,body,10.3)-15
ln(36,225,576,225)
pic('console',36,59,178,157)
txt(230,196,'Six stations around the rim',14,'B')
para(230,175,'Start with 40 above the handwheel. Going counterclockwise when viewed from above, fit 41 through 45. The scanner sits at the front right. Keep each wide edge about 3.7 mm inside the corresponding hex edge. Glue the panels after wiring the LED.',341,10.3,13.25,soft)
para(230,93,'Rotate through two turns before securing the plinth. The rotor should rise and settle without your help. Keep the sliding surface bare.',341,10.2,13.2,teal,'B')
end()
# 7
header(7,'Inspection   /   mm','Check the critical clearances','Third-angle reference details. Dimensions come from the same geometry as the STLs. Clearances are nominal. Verify the finished parts with the actual pins, axle and figure.')
mini(36,620,'A    /    DOORWAY AT 90°     •     TOP VIEW     •     1:2')
u=mm/2;xx=152;yy=496
def bd(x,y,w,d,clr=white):
    rect(xx+(x-w/2)*u,yy+(y-d/2)*u,w*u,d*u,clr,ink)
bd(0,0,case,case,white)
for sign in [-1,1]:
    bd(sign*35*s,0,4*s,77*s,pale)
    pivot=xx+hinge*sign*u;ly=yy-32.5*s*u
    bd(sign*hinge,(-32.5+13.05)*s,5*s,31.1*s,'#C4D7EC')
    bd(sign*(hinge-3.45*s),(-32.5+26.85)*s,1.9*s,2.6*s,gold)
    circle(pivot,ly,1.75*u,ink,white)
    c.setDash(2,2);c.setLineWidth(.5);c.setStrokeColor(HexColor(teal))
    radius=28.6*s*u;c.arc(pivot-radius,ly-radius,pivot+radius,ly+radius,0 if sign==-1 else 90,90);c.setDash()
dim(xx-door*u/2,yy+18,xx+door*u/2,yy+18,f'{door:.2f} CLEAR')
dim(xx-hinge*u,390,xx+hinge*u,390,f'{2*hinge:.2f} PIVOTS')
dim(52,yy-case*u/2,52,yy+case*u/2,f'{case:.2f}')
tab(284,582,[133,159],[('BOX FEATURE','NOMINAL MM'),('Base / overall height',f'{case:.2f} square / {H:.2f}'),('Door height available',f'{head:.2f}'),('Hinges, box center','X ±42.68, Y –47.67'),('Pin / through bore','Ø3.00 / Ø3.50'),('Seat depth in base','7.33'),('Pin length / quantity','197.00 / 2')],20.6,9.65)
para(284,414,'The 139.7 mm figure height leaves 33.37 mm of headroom. Check shoulder width, swept coats, hair and accessories separately.',290,10.35,13.7,soft)
ln(36,364,576,364)
mini(36,342,'B    /    CAM AT HIGH POINT    •    FRONT SECTION    •    1:2')
ox=151;oy=108;u=mm/2
def section(x,z,w,h,fc):
    rect(ox+(x-w/2)*u,oy+z*u,w*u,h*u,fc,ink,.7)
section(0,0,56*s,2*s,grey)
for t in [-1,1]:
    section(t*26*s,2*s,4*s,40*s,grey)
    w=(56*s-guide/2)
    section(t*(guide/2+w/2),42*s,w,9*s,'#D2E3E2')
    w=(18*s-guide/2)
    section(t*(guide/2+w/2),51*s,w,11*s,'#D2E3E2')
circle(ox,oy+(axle+e)*u,R*u,copper,'#FAD497')
circle(ox,oy+axle*u,3*u,ink,white)
section(0,axle+R+e,rot,80,pale)
c.setDash(3,2);circle(ox,oy+(axle-e)*u,R*u,copper);ln(ox,oy-6,ox,oy+138*u,teal,.5);c.setDash()
dim(42,oy,42,oy+axle*u,f'{axle:.2f}')
dim(ox-rot*u/2,oy+142*u,ox+rot*u/2,oy+142*u,f'Ø{rot:.2f}')
dim(ox-56*s*u,oy-16,ox+56*s*u,oy-16,'164.27')
txt(151,64,'DASHED CIRCLE   /   LOW POINT',7.6,'M',soft,1)
tab(284,310,[147,145],[('CONSOLE FEATURE','NOMINAL MM'),('Axle / bearing / cam bore','Ø6.00 / 6.60 / 6.20'),('Axle above deck',f'{axle:.2f}'),('Cam Ø / eccentricity',f'{R*2:.2f} / {e:.2f}'),('Rotor / guide',f'Ø{rot:.2f} / {guide:.2f}'),('Rotor foot above deck',f'{axle+R-e:.2f} to {axle+R+e:.2f}'),('Vertical travel',f'{travel:.2f}'),('Min. cam to plinth floor','1.47')],20.2,9.55)
para(284,122,'The cam is centered across the rotor foot. Keep the rim smooth and the rotor vertical. The view cuts off the upper tube and omits the wheel, controls and trim for clarity.',289,10.35,13.6,soft)
end()
# 8
header(8,'Optional drive   /   50–51','Power the same mechanism','Check the manual drive with the wheel temporarily fitted. Decide on the motor before bonding either end of the axle. Keep the motor disconnected during assembly.')
mini(36,621,'BRACKET 50   /   FRONT   /   1:1  MM')
u=mm;ox=151;oy=414;zz=axle+15
rect(ox-24.5*u,oy,49*u,zz*u,white,ink)
rect(ox-24.5*u,oy,49*u,3.5*u,pale,ink)
for sign in [-1,1]:circle(ox+sign*17.5*u,oy+(axle+8)*u,1.8*u,teal,cream)
circle(ox,oy+axle*u,6.6*u,teal,cream);ln(ox-24,oy+axle*u,ox+24,oy+axle*u,teal,.5);ln(ox,oy+(axle-9)*u,ox,oy+(axle+8)*u,teal,.5)
dim(ox-17.5*u,oy+zz*u+14,ox+17.5*u,oy+zz*u+14,'35.00')
dim(ox-24.5*u,oy-16,ox+24.5*u,oy-16,'49.00')
dim(ox-24.5*u-18,oy,ox-24.5*u-18,oy+axle*u,f'{axle:.2f}')
mini(271,620,'HARDWARE CHECK')
para(271,599,'Use the 5 V 28BYJ-48 variant with 35 mm ear centers, an 8 mm shaft offset, a 10 mm projecting shaft and a Ø5 mm end with two flats 3 mm apart. Measure your motor before printing. Supply two M3 × 10 screws, washers and nuts.',303,10.65,14.4,soft)
tab(271,508,[158,147],[('MATING SURFACE','SIZE  /  MM'),('Bracket holes','2 × Ø3.60 at Z37.33'),('Boss opening','Ø13.20'),('Coupler axle / motor','Ø6.20 / Ø5.40'),('Coupler across flats','3.40')],20,9.5)
ln(36,375,576,375)
step(36,351,258,'01','Replace the handwheel','Omit 32. Put 33 on the front of the shaft, its inner face 42.50 mm forward of the plinth center. Keep 31 centered. Put 51 on the rear with its round bore toward the plinth.')
step(312,351,264,'02','Align the shafts','Set 51 from Y +43.50 to +57.50 measured from the center of the plinth. The axle ends at +51.00. Bond the round side only. The flat end slips onto the motor.')
step(36,222,258,'03','Mount the motor','Put the can behind the bracket with its shaft below the can center. The motor face sits at Y +62.50. Bolt through both ears. Leave the bracket loose until the flat shaft enters without forcing it.')
step(312,222,264,'04','Fix the bracket','Align both shafts without vertical load. The motor tip is at +52.50, giving 5 mm nominal engagement. Secure the plinth and bracket foot to the same tile. Route wiring behind the motor.')
note(56,'Bench test first','Check the motor with the coupler disengaged. Unplug power before joining the drive. Do not force the geared shaft by hand. Stop immediately if the motor stalls or the rotor sticks.',66)
end()
# 9
header(9,'Optional controls','Wire the flight sequence','An external UNO R4 Minima runs a motor and two lights. The board, pushbutton and ULN2003 module stay outside the set for access. Mount them on an insulated base.')
mini(36,621,'PIN MAP    /    UNO R4 MINIMA    •    5 V LOGIC')
tab(36,605,[98,120,322],[('HEADER','FUNCTION','CONNECT TO'),('D2','Flight button','Normally open pushbutton to GND. Internal pull-up.'),('D4, D5, D6, D7','Motor outputs','ULN2003 IN1, IN2, IN3, IN4 in order. Use the driver socket.'),('D9','Beacon PWM','1 kΩ resistor in series with a white 5 mm LED to GND.'),('D10','Time rotor PWM','Separate 1 kΩ resistor and cyan 3 mm LED to GND.'),('USB-C','Controller power','USB power for the UNO only.'),('External 5 V','Driver power','Regulated 5 V, 1 A supply to driver + and –.'),('GND','Common return','Join supply negative, driver ground and UNO ground.')],22,9.95)
note(354,'Keep the positive supplies separate','Do not tie the motor supply positive to UNO 5 V. Connect each LED anode to its resistor and its cathode to GND. Unplug both supplies before changing the wiring.',61)
step(36,324,258,'01','Route the lights','Feed the roof LED through the Ø5.6 mm bore from below. Bring thin insulated wires out through a side pane. Leave a disconnect and slack for lifting the roof. Keep both hinge paths clear.')
step(311,324,265,'02','Clear the guide','Aim the 3 mm LED through the Ø3.6 mm port at the back of 34. Keep its tip short of the sliding bore. Lead the wires through the square opening, tie them against the rear wall and use the notch in 30.')
step(36,191,258,'03','Load the sketch','Open FlightLights.ino. Select UNO R4 Minima and Arduino UNO R4 Boards 1.6.0. Verify the port before uploading. For lights alone, set kEnableMotor to false and leave off the driver.')
step(311,191,265,'04','Run a short flight','Press once to start. Both lights pulse and the motor turns about twice in 15 seconds. Press again to cancel. A 20-second timeout releases the outputs. The mechanism has no home sensor or jam detection.')
para(36,70,'For wiring details, source references and test logs, see the firmware folder. Verify the board and driver connections before applying power.',536,9.4,12,teal,'B')
end()
# 10
header(10,'Final checks','First trip through the doors','Apply graphics after the mechanical checks. These CAD views show a suggested paint scheme, translucent material and optional lighting. Printed PLA will look different.')
pic('open',36,320,540,320)
mini(36,300,'PASSAGE TEST    /    BOTH LEAVES OPEN    /    REAR PANEL REMOVED')
step(36,272,258,'01','Walk a figure through','Allow for the stance and costume. A 70 mm wide by 139.7 mm tall test volume cleared the digital passage. A figure with spread arms may need to turn sideways.')
step(310,272,266,'02','Finish the surfaces','Print the decal PDF at actual size. Check the scale bar. Trim four signs, badge, notice and screen. Use the second page twice for all 65 wells. Optional metallic bands on 35 must stay above its sliding area.')
step(36,161,258,'03','Check the motion','Run ten slow turns before installing a motor. Watch for a lifting tabletop, scraping, tilting or a stuck follower. Stop and correct any drag. Keep fingers away from moving parts.')
step(310,161,266,'04','Know the limits','The files passed digital checks. Printer profiles, physical joints, wiring and loaded movement remain untested. This adult-built prototype has loose parts, metal pins and pinch points. Keep it away from small children.')
end();c.save()
