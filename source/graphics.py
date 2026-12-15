"""Full-size decal artwork. Set ART_FONTS to a directory containing the indicated free typefaces."""
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from pathlib import Path
import os, math, fitz
root=Path(__file__).resolve().parents[1]
fontdir=Path(os.getenv('ART_FONTS','/usr/share/fonts/truetype/artifacts'))
for key,file in {'S':'dm-sans/DMSans_400Regular','B':'dm-sans/DMSans_700Bold','H':'barlow-condensed/BarlowCondensed_700Bold','M':'dm-mono/DMMono_400Regular','T':'bebas-neue/BebasNeue_400Regular'}.items():
    fm.registerFont(TTFont(key,str(fontdir/(file+'.ttf'))))
ink='#102838'; paper='#fff7dd'; gold='#b57835'; teal='#10636c'; gr='#486374'
def fill(h):c.setFillColor(HexColor(h))
def stroke(h,l=.22):c.setStrokeColor(HexColor(h));c.setLineWidth(l)
def txt(x,y,t,s=3,font='S',col=ink,align='left',w=None):
    c.saveState();c.translate(x,y);c.setFont(font,s);fill(col)
    if w:c.scale(w/fm.stringWidth(t,font,s),1)
    {'left':c.drawString,'center':c.drawCentredString,'right':c.drawRightString}[align](0,0,t);c.restoreState()
def sign():
    fill('#081626');c.rect(0,0,108,14,fill=1,stroke=0)
    stroke('#d6c692',.22);c.rect(.6,.6,106.8,12.8,stroke=1,fill=0)
    txt(3,2.55,'POLICE',12.55,'H','#ffffff',w=42)
    txt(57.5,7.5,'PUBLIC',6,'H','#ffffff','center',19)
    txt(57.5,2.55,'CALL',6,'H','#ffffff','center',15.5)
    txt(70,2.55,'BOX',12.55,'H','#ffffff',w=35)
def phone():
    fill(paper);c.rect(0,0,31,30,fill=1,stroke=0)
    stroke(ink,.4);c.rect(.4,.4,30.2,29.2)
    for t,y,s,w in [('POLICE TELEPHONE',25.4,3.8,26),('FREE',20.8,5,10),('FOR USE OF',17.8,3,14),('PUBLIC',14.1,4,12),('ADVICE & ASSISTANCE',10.8,3.2,25),('OBTAINABLE IMMEDIATELY',8.3,2.6,24),('OFFICER & CARS RESPOND TO ALL CALLS',6,2.2,27),('PULL TO OPEN',1.8,3.7,19)]:
        txt(15.5,y,t,s,'H',ink,'center',w)
    c.setLineWidth(.22);c.line(2,5.1,29,5.1)
def seal(r=10):
    fill(teal);c.circle(r,r,r,fill=1,stroke=0)
    for rad in [9.3,8.5,6.9,3.5]:
        stroke(paper,.25);c.circle(r,r,rad)
    for n in range(8):
        a=n*math.pi/4
        c.line(r+3.5*math.cos(a),r+3.5*math.sin(a),r+8.5*math.cos(a),r+8.5*math.sin(a))
        fill(paper);c.circle(r+5*math.cos(a),r+5*math.sin(a),.5,fill=1,stroke=0)
    txt(10,8.6,'✳' if False else '+',5,'B',paper,'center')
def screen():
    fill('#09262d');c.rect(0,0,26,12.7,fill=1,stroke=0);stroke('#5fdada',.22)
    c.circle(6.6,6.35,5);c.circle(6.6,6.35,3.5);c.circle(6.6,6.35,1)
    c.line(6.6,6.35,9.7,10.2);c.line(6.6,.6,6.6,12.1);c.line(.9,6.35,12.3,6.35)
    for j,t in enumerate(['51° 30′ N','00° 07′ W','23 NOV 63']):txt(13.4,9-j*3,t,2.1,'M','#aff6c8')
def disc(n=0):
    c.saveState();c.translate(13.25,13.25);c.rotate(60*(n%6))
    fill('#ffedbb');c.circle(0,0,13.25,fill=1,stroke=0)
    for r,t in [(13,.25),(11.9,.65),(10.9,.16),(8,.25)]:
        stroke(gold,t);c.circle(0,0,r)
    stroke(gold,.35)
    if n%3==0:
        for x,y,r in [(-2,2,5.8),(3,-3,4.3),(1,4,1.4),(-3,0,2.6),(4,-1,1.4),(-5,-5,1.3)]:c.circle(x,y,r)
    elif n%3==1:
        for j in range(3):
            c.rotate(120);c.circle(0,3.65,4.8);c.circle(0,5,1.35)
    else:
        for r in [2.1,3,6]:c.circle(0,0,r)
        for j in range(8):
            c.rotate(45);c.line(0,3,0,8)
    for j in range(20):
        c.rotate(18);fill(gold);c.circle(0,9.6,.6 if j%5==0 else .21,fill=1,stroke=0)
    c.restoreState()
def page(h,sub,n):
    c.scale(mm,mm);txt(13,262,h,8,'H');txt(13,253.5,sub,3.2,'S',gr);stroke(teal,.6);c.line(13,248,202,248)
    txt(202,263,'TARDIS    /    55 A    •    '+n,3.15,'M',teal,'right')
    txt(13,10,'PRINT AT 100%   /   LETTER   /   UNITS IN MM',2.7,'M',gr)
    stroke(ink,.28);c.line(152,12,202,12);c.line(152,10.5,152,13.5);c.line(202,10.5,202,13.5);txt(177,7.7,'50 mm',2.65,'M',ink,'center')
def item(x,y,fn,*a):
    c.saveState();c.translate(x,y);fn(*a);c.restoreState()
if __name__=='__main__':
    output=root/'drawings/TARDIS-55A-Decals.pdf'
    c=Canvas(str(output),pagesize=(612,792));c.setTitle('TARDIS 55 A   /   Full-size graphics')
    page('Police box & scanner','Check the 50 mm line before cutting. Use thin matte self-adhesive stock for these graphics.','01')
    txt(13,238,'15   /   FOUR SIGN FACES  +  ONE SPARE',3,'M',teal)
    for j in range(5):item(13,216-18*j,sign)
    txt(134,238,'13   /   TELEPHONE',3,'M',teal)
    for x in [134,170]:item(x,201,phone)
    txt(134,192,'14   /   DOOR BADGE',3,'M',teal)
    for x in [134,159]:item(x,168,seal)
    txt(134,159,'41   /   SCANNER',3,'M',teal)
    for x in [134,166]:item(x,143,screen)
    txt(13,129,'WINDOW BACKERS   /   OPTIONAL CUTTING TEMPLATES',3,'M',teal)
    txt(13,121,'Trace on frosted film. Trim to clear hinges and fix only to the back of each window frame.',3.45)
    for j in range(2):
        for x,w,t in [(13,35,'DOOR'),(56,40,'SIDE'),(104,40,'SIDE'),(152,40,'REAR')]:
            y=70-j*46;stroke(gr,.2);c.rect(x,y,w,38);txt(x+w/2,y+18,t,3.6,'B',gr,'center')
    c.showPage()
    page('Roundel inlays','Print this page twice for 65 recesses. Cut at the outer rim and rotate the motifs as you place them.','02')
    for j in range(6):
        for i in range(6):item(15+31.5*i,207-32*j,disc,i+j)
    txt(13,33,'25   /   FIVE WALLS    •    THIRTEEN INLAYS PER WALL    •    Ø26.5',3,'M',teal)
    txt(13,23,'For a plain ivory interior, leave the wells painted and use the inlays only on the middle row.',3.45)
    c.showPage();c.save()
    out=Path(os.getenv('ART_TEMP','/tmp/tt55art'));out.mkdir(exist_ok=True)
    for name,w,h,fn in [('sign',108,14,sign),('phone',31,30,phone),('seal',20,20,seal),('screen',26,12.7,screen)]+[('disc'+str(i),26.5,26.5,lambda i=i:disc(i)) for i in range(3)]:
        c=Canvas(str(out/(name+'.pdf')),pagesize=(w*mm,h*mm));c.scale(mm,mm);fn();c.showPage();c.save()
        doc=fitz.open(out/(name+'.pdf'))
        doc[0].get_pixmap(matrix=fitz.Matrix(5,5),alpha=True).save(out/(name+'.png'))
