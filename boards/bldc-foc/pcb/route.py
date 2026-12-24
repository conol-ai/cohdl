"""Build from an untouched CoHDL export with KiCad 10 pcbnew and grid.cpp."""
from pathlib import Path
import subprocess
import tempfile
import math
import os
import pcbnew as k

here = Path(__file__).resolve().parent
os.chdir(here)
b = k.LoadBoard(str(here.parent / 'out/bldc-foc.kicad_pcb'))
b.SetCopperLayerCount(6)
F,B = k.F_Cu,k.B_Cu
G1,P,H,G2 = k.In1_Cu,k.In2_Cu,k.In3_Cu,k.In4_Cu
mm = k.FromMM
def point(x,y):
    return k.VECTOR2I(round(x*1e6),round(y*1e6))

def zone(layer,net,points,priority=1,gap=.35):
    z=k.ZONE(b)
    z.SetLayer(layer)
    z.SetNet(b.FindNet(net))
    z.SetLocalClearance(mm(gap))
    z.SetMinThickness(mm(.25))
    z.SetPadConnection(k.ZONE_CONNECTION_FULL)
    z.SetIslandRemovalMode(k.ISLAND_REMOVAL_MODE_ALWAYS)
    z.SetAssignedPriority(priority)
    z.SetZoneName(net+' plane')
    poly=k.VECTOR_VECTOR2I()
    for a in points: poly.push_back(point(*a))
    z.AddPolygon(poly)
    b.Add(z)

def rect(layer,net,x,y,u,v,*args):
    zone(layer,net,[(x,y),(u,y),(u,v),(x,v)],*args)

def track(layer,net,w,a,c):
    t=k.PCB_TRACK(b)
    t.SetNet(b.FindNet(net))
    t.SetStart(point(*a))
    t.SetEnd(point(*c))
    t.SetWidth(mm(w))
    t.SetLayer(layer)
    b.Add(t)

def via(net,x,y,d=.6,h=.3):
    t=k.PCB_VIA(b)
    t.SetNet(b.FindNet(net))
    t.SetPosition(point(x,y))
    t.SetWidth(mm(d))
    t.SetDrill(mm(h))
    t.SetLayerPair(F,B)
    b.Add(t)

def cmd(*a):
    commands.append(' '.join(map(str,a)))
commands=[]
def reserve(net,x,y,u,v,l=2):
    cmd('copper',net,l,(x+u)/2,(y+v)/2,u-x,v-y,0)

def stitch(net,x,y):
    via(net,x,y,.9,.45)
    cmd('pad',net,2,x,y,0,0,.45)

def padkey(p):
    return p.GetParentFootprint().GetReference()+'.'+p.GetNumber()

pins={}
groups={}
for f in b.GetFootprints():
    f.Reference().SetLayer(k.B_Fab if f.IsFlipped() else k.F_Fab)
    f.Reference().SetVisible(True)
    f.Reference().SetTextSize(point(.8,.8))
    f.Reference().SetTextThickness(mm(.12))
    f.Value().SetVisible(False)
    for z in f.Zones():
        z.SetZoneName('Mount and bus exclusion')
        z.SetLayerSet(k.LSET.AllCuMask())
    for p in f.Pads():
        x,y=k.ToMM(p.GetPosition())
        box=p.GetBoundingBox()
        w,h=k.ToMM(box.GetSize())
        side=2 if p.GetDrillSize().x else int(f.IsFlipped())
        net=p.GetNetname()
        cmd('pad',net or '_',side,x,y,w,h,0)
        if net:
            key=padkey(p)
            pins[key]=(net,side,x,y)
            groups.setdefault(net,[]).append(key)
for x,y in [(18,18),(62,18),(214,16),(212,152),(18,152),(60,152)]:
    reserve('_',x-4.5,y-4.5,x+4.5,y+4.5)
for a,c in [(90,147),(54,74)]: reserve('_',58.5,a,61.5,c)

# Solid returns, paired LINK conductors, and separate supply regions.
for l in [G1,G2]:
    rect(l,'GND',10.6,10.6,219.4,159.4,1,.32)
for l,edge,supply in [(P,25,'VDRV'),(H,20,'VDD')]:
    rect(l,'LINK',10.6,10.6,211,edge,1,.42)
    rect(l,'LINK',10.6,edge,68,86,3,.42)
    for x in [72,120,168]:
        rect(l,'LINK',x-3.5,edge,x+3.5,35,2,.42)
    rect(l,supply,69,edge+.6,219,159,1,.32)
# Duplicate the entry and fuse paths. Via banks share current between faces.
for l in [F,B]:
    rect(l,'VIN',18,81,36,108,5,.65)
    zone(l,"FUSED",[(10.7,52),(25.5,52),(25.5,62),(36,67),(36,77),(18,77),(10.7,66)],5,.55)
    rect(l,'LINK',20,21,36,48.55,4,.45)
    rect(l,'LINK',38,44,56,51,4,.45)
for y,n in [(87,'VIN'),(89,'VIN'),(71,'FUSED'),(69,'FUSED')]:
    for i in range(10):stitch(n,20.25+i*1.5,y)
for x in (25,27,29,31,33):
    for y in (44,46):stitch('LINK',x,y)
    for y in (59.2,61):stitch('GND',x,y)
for n,y in [('STACK_H',49),('STACK_L',53),('GND',57)]:
    rect(F,n,26,y-.4,34.3,y+(5 if n=='GND' else 3.4),6,.21)
reserve('_',11,54,37,108)
# Short, parallel paths from the D2 cathode to the internal link planes.
for layer in [F,B]:
    zone(layer,'LINK',[(12.4,57.96),(14.6,57.96),(16,56.56),(21.6,56.56),
                       (21.6,61.44),(16,61.44),(14.6,60.04),(12.4,60.04)],7,.5)
for x in (16.25,17.75,19.25,20.75):
    for y in (58.3,59.7):stitch('LINK',x,y)
# Phase islands span both MOSFETs, with a separate lower source land.
for i,x in enumerate((78,126,174)):
    n='PH_'+'UVW'[i]
    kel='uvw'[i]+'::KELVIN'
    for l in [F,B]:
        rect(l,n,x+1.35,10.65,x+21.25,23.2,4,.36)
        rect(l,kel,x+21.7,10.65,x+28.3,22,4,.36)
        rect(l,'GND',x+21,26.9,x+28,35,4,.3)
    reserve(n,x+1.5,10.6,x+21.1,21.2,0)
    reserve(kel,x+21.7,10.65,x+28.3,21.7,0)
    for j in range(4):
        for y in (16.2,17.8):stitch(kel,x+22.5+j*1.55,y)
        for y in (31.2,32.8):stitch('GND',x+22.5+j*1.55,y)
    # Local GND return and 100 V bypass near the upper device.
    rect(F,'LINK',x-6.4,11,x+1,20,3,.4)
    rect(F,'GND',x-6.4,21,x-3,24.8,3,.3)
    for j in (-5.6,-4.2):
        stitch('LINK',x+j,16.8)
        stitch('GND',x+j,24)
    for j in (-2,0,2):
        stitch('LINK',x-6+j,29)
    rect(F,'LINK',x-10,27,x-2,34,3,.4)

# A short, broad buck switch path and a copper landing at the 12 V output.
zone(F,'rails::SW12',[(71,79.65),(75.3,75.35),(75.3,69.7),(80.1,69.7),
     (80.1,76),(76,80.65),(71,80.65)],4,.25)
rect(F,'VDRV',83.7,69.5,90.6,76.6,4,.3)
rect(F,'VDD',100.7,81.35,104.55,84.65,4,.24)
rect(F,'LINK',61.75,81.05,67.15,83.55,5,.25)
for x in (62.4,63.6):stitch('LINK',x,82.2)

# Connect short pin pairs before long runs. THT copper is reachable on both faces.
# Pin escapes at the QFN drivers, MCU and buck feedback.
def lead(key, pts, drill=False,w=.2):
    n,l,x,y=pins[key]
    for u,v in pts:
        track(F if l==0 else B,n,w,(x,y),(u,v))
        steps=math.ceil(math.hypot(u-x,v-y)*15)
        for j in range(steps+1):
            cmd('copper',n,l,x+(u-x)*j/steps,y+(v-y)*j/steps,0,0,w/2)
        x,y=u,v
    if drill:
        via(n,x,y)
        cmd('pad',n,2,x,y,0,0,.3)
        l=1-l
    pins[key]=n,l,x,y

for i,x in enumerate((78,126,174)):
    d='U%d.'%(7+2*i)
    lead(d+'4',[(x+6.6,32)],True)
    lead(d+'9',[(x+9.2,31)])
    lead(d+'8',[(x+12.6,31.5)],True)
    lead(d+'7',[(x+11.4,32),(x+11.9,32.5),(x+13,32.5)])
    lead(d+'6',[(x+11.1,32.5),(x+11.8,33.2)])
lead('U5.6',[(97.5,83.25),(98.25,84),(98.25,85),(101.5,85)])
for num in range(27,35):
    key='U2.'+str(num)
    lead(key,[(pins[key][2],78.35 if num%2==0 else 74.55)],num%2==0)
for num in (8,10):
    key='U2.'+str(num)
    lead(key,[(pins[key][2],83.55)],True)
for num in (14,16,42,44):
    key='U2.'+str(num)
    lead(key,[(131.95 if num<20 else 126.35,pins[key][3])],True)
jobs=[]
def pair(a,c,w=.2,rank=2,layer=0):
    n,l,x,y=pins[a]
    m,t,u,v=pins[c]
    assert n==m,(a,c,n,m)
    if c.startswith("U2."):l,x,y,t,u,v=t,u,v,l,x,y
    jobs.append((rank,math.hypot(u-x,v-y),('route',n,layer if l==2 else l,x,y,layer if t==2 else t,u,v,w,0,0)))

def plane(a,w=.25,rank=2):
    n,l,x,y=pins[a]
    assert l!=2
    region={'GND':(11,11,219,159),'LINK':(12,12,67,85),'VDD':(70,21.3,218,158),'VDRV':(70,26.2,218,158)}[n]
    if a=='R3.1':region=(62,36,67,54)
    # Strips of LINK below the north rail enter the bulk capacitor holes.
    if n in ('VDRV','VDD') and y<36:
        region=(max(t+4.4 for t in [72,120,168] if t<x),region[1],218,158)
    x0,y0,x1,y1=region
    jobs.append((rank,0,('plane',n,l,x,y,0,x0,y0,w,x1,y1)))

def tree(keys,width,order=2):
    keys=sorted(keys)
    done=[keys.pop(0)]
    while keys:
        _,a,c=min((math.dist(pins[a][2:],pins[c][2:]),a,c) for a in done for c in keys)
        pair(a,c,width,order)
        done.append(c)
        keys.remove(c)

for n,keys in groups.items():
    if n in ('VIN','FUSED','STACK_H','STACK_L'):continue
    if n in ('GND','VDD','VDRV','LINK'):
        for a in keys:
            r=a.split('.')[0]
            if pins[a][1]==2:continue
            if r in ['D4','D3','R33','R35','C35','C40','C45','R20','R26','R32']:continue
            if n=='LINK' and r!='R3' and r!='C14':continue
            if a in ['U7.9','U9.9','U11.9','U5.6','U6.4','U8.4','U10.4']:continue
            plane(a,.38 if r in ['U4','U5','L1','L2','C13','C14','C15','C16','C17','C18'] else .24,1)
    elif n.startswith('PH_'):
        i='UVW'.index(n[-1])
        tree([a for a in keys if a[0] not in "QJ"],.24,0)
        pair("R%d.2"%(15+6*i),"Q%d.3"%(2+2*i),.3,0)
    elif n.endswith('KELVIN'):
        tree([a for a in keys if a[0]!='Q'],.2,0)
    elif n.endswith('::GL'):
        a=next(a for a in keys if a.startswith('Q'))
        t=sorted([c for c in keys if c!=a])
        pair(a,t[1],.4,0,1)
        pair(*t,.28,0)
    elif n.endswith(('::GH','::LO','::HO','::BOOST')):
        tree(keys,.28,0)
    elif n in ('XIN','XOUT'):
        tree(keys,.2,0)
    elif n.startswith('rails::'):
        tree(keys,.4 if n.endswith(('SW3','SW12')) else .2,0)
    elif n.startswith('comm::'):
        tree(keys,.25,0)
    else:
        tree(keys,.2,2)
for i in range(3):
    pair('U%d.4'%(6+2*i),'R%d.2'%(20+6*i),.2,0)
for a,c in [('U5.2','U5.3'),('U5.3','C17.1'),('U5.6','C18.1'),('U4.2','U4.3')]:
    pair(a,c,.25,0)
for _,__,job in sorted(jobs):cmd(*job)
with tempfile.TemporaryDirectory() as tmp:
    engine=Path(tmp)/'router'
    subprocess.run(['g++','-std=c++17','-O3','grid.cpp','-o',engine],check=True)
    data=subprocess.check_output([engine],input='\n'.join(commands),text=True)
for line in data.splitlines():
    mode,n,*nums=line.split()
    if mode=='via':
        x,y=map(int,nums)
        via(n,x/10+.05,y/10+.05)
    else:
        layer,x,y,u,v,w=map(float,nums)
        track(B if layer else F,n,w,(x/10+.05,y/10+.05),(u/10+.05,v/10+.05))
def label(x,y,text,size=1.2,angle=0,layer=k.F_SilkS):
    t=k.PCB_TEXT(b)
    t.SetLayer(layer)
    t.SetText(text)
    t.SetPosition(point(x,y))
    t.SetTextSize(point(size*.88,size))
    t.SetTextThickness(mm(size*.15))
    t.SetTextAngle(k.EDA_ANGLE(angle,k.DEGREES_T))
    t.SetHorizJustify(k.GR_TEXT_H_ALIGN_CENTER)
    t.SetVertJustify(k.GR_TEXT_V_ALIGN_CENTER)
    b.Add(t)

for x,y,name in [(27,39,'J2  LINK +'),(46,39,'J3  RTN'),(27,110,'J8  DC +'),
                 (46,110,'J4  RTN'),(27,93,'F1  60A'),(47,68,'PRECHARGE'),
                 (47,71,'EXTERNAL'),(37,15,'BRAKE   /   EXT'),(17,44,'D2'),
                 (77,95,'12V'),(102,95,'3V3'),(109,116,'J9   SWD'),(129,68,'U2   MCU'),
                 (204,82,'J1   CAN FD'),(204,101,'H 1    L 2    G 3/4'),
                 (168,132,'U3   SHAFT'),(37,119,'18 - 70 V DC'),(37,124,'NON-ISOLATED')]:
    label(x,y,name)
for i,x in enumerate((78,126,174)):
    label(x+10,12.4,'J%d  %s'%(i+5,'UVW'[i]),1.25)
    label(x+11,41,'DRIVE  '+ 'UVW'[i])
    label(x+31,38,'SENSE  '+ 'UVW'[i])
    label(x-9,32,'+',1.6)
label(43.5,49.25,'+',1.6)
for x,y,name in [(89,92.4,'VDRV'),(102,89.3,'GOOD'),(145,81,'ARM'),
                 (104,105,'1'),(122.3,86,'1'),(192,90.5,'1'),(163.9,139,'1')]:
    label(x,y,name,1)
for i,name in enumerate(['GND','3V3','SCK','MISO','MOSI','CS','IRQ']):
    label(160.38+2.54*i,156.4,name,.9,90)
label(141,153,'TP4 - TP10   /   SPI')
label(100,140,'FocDrive',4)
label(100,146,'BLDC    /    REV A    /    PROTOTYPE',1.15)
label(100,151,'EXTERNAL COOLING REQUIRED',1.15)
label(27,79,'LOCAL Cu >= 210 um',1,0,k.Cmts_User)

print('Copper objects',len(list(b.GetTracks())))
dest=here/'bldc-foc.kicad_pcb'
with tempfile.TemporaryDirectory() as tmp:
    # Do not overwrite the project rule set with pcbnew defaults.
    tmpboard=Path(tmp)/dest.name
    k.SaveBoard(str(tmpboard),b)
    dest.write_bytes(tmpboard.read_bytes())

# Nominal stack in mm. Selective heavy copper at F1 is a separate fab note.
stack=['(stackup','(layer "F.SilkS" (type "Top Silk Screen"))',
       '(layer "F.Mask" (type "Top Solder Mask") (thickness 0.01))']
for index,name in enumerate(['F','In1','In2','In3','In4','B']):
    if index:
        gap=[.16,.25,.34,.25,.16][index-1]
        kind='prepreg' if index%2 else 'core'
        stack.append(f'(layer "dielectric {index}" (type "{kind}") (thickness {gap}) (material "FR4"))')
    stack.append(f'(layer "{name}.Cu" (type "copper") (thickness 0.07))')
stack.extend(['(layer "B.Mask" (type "Bottom Solder Mask") (thickness 0.01))',
              '(layer "B.SilkS" (type "Bottom Silk Screen"))',')'])
s=dest.read_text()
assert s.count('(setup\n')==1 and '(stackup' not in s
dest.write_text(s.replace('(setup\n','(setup\n'+'\n'.join(stack)+'\n'))
