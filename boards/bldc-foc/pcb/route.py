"""Build from an untouched CoHDL export with KiCad 10 pcbnew and grid.cpp."""
from pathlib import Path
import subprocess
import tempfile
import math
import os
import pcbnew as k
from spacing import HV, verify_rules

verify_rules()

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
    z.SetLocalClearance(mm(max(.6, gap) if net in HV else gap))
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
commands=['hv '+n for n in sorted(HV)]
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
# Match the six mounting sites and the interrupted input fence.
for x,y in [(15.5,15.5),(128.5,15.5),(128,86),(62,86),(16,86),(39,86)]:
    reserve('_',x-4.5,y-4.5,x+4.5,y+4.5)
for a,c in [(53,65),(78,82)]: reserve('_',37.5,a,40.5,c)

cells = (37,68,99)
for l in [G1,G2]:
    rect(l,'GND',10.6,10.6,133.4,91.4,1,.32)
for l,edge,supply in [(P,25,'VDRV'),(H,22,'VDD')]:
    rect(l,'LINK',10.6,10.6,133.4,edge,1,.6)
    rect(l,'LINK',10.6,edge,45,76,3,.6)
    for x in cells:
        rect(l,'LINK',x+19,edge,x+27,42,2,.6)
    rect(l,supply,45.6,edge+.6,133.4,91.4,1,.32)

# F1 feeds both outer pins of D2. Return the centre cathode to both LINK
# planes via a bank in the fork between the anodes.
for l in [F,B]:
    rect(l,'VIN',11,35,30,57,5,.65)
    rect(l,'FUSED',14,10.6,31,29,5,.6)
    zone(l,'LINK',[(24,12),(26,12),(26,14.6),(26.5,15.1),
                   (26.5,20.5),(23.5,20.5),(23.5,15.1),(24,14.6)],7,.6)
    rect(l,'LINK',26,59,36,71,3,.6)
for x in (24.3,25.7):
    for y in (15.8,17.1,18.4,19.7): stitch('LINK',x,y)
for y,n in [(40,'VIN'),(41.6,'VIN'),(22,'FUSED'),(23.6,'FUSED')]:
    for i in range(10):stitch(n,15.8+i*1.38,y)
for x in (27,28.5,30,31.5):
    for y in (44,45.5):stitch('LINK',x,y)
    stitch('GND',x,58)
for n,y in [('LINK',44),('STACK_H',48),('STACK_L',52),('GND',56)]:
    rect(F,n,25.8,y-.4,33,y+3.4,6,.6)
reserve('_',11,11,31,44)
reserve('_',11,44,34,80)

# Parallel phase islands, shunt lands and stitching on a 31 mm pitch.
for i,x in enumerate(cells):
    n='PH_'+'UVW'[i]
    kel='uvw'[i]+'::KELVIN'
    for l in [F,B]:
        rect(l,n,x+1.35,10.65,x+18.1,26,4,.6)
        rect(l,kel,x+18.5,10.65,x+24.65,22,4,.36)
        rect(l,'GND',x+18,26.9,x+24.8,35,4,.3)
    reserve(n,x+1.55,10.6,x+18,21.2,0)
    reserve(kel,x+18.5,10.65,x+24.5,21.7,0)
    for j in range(4):
        for y in (16.2,17.8):stitch(kel,x+19.35+j*1.35,y)
        for y in (31.2,32.8):stitch('GND',x+19.35+j*1.35,y)
    rect(F,'LINK',x-6.2,11,x+1,20,3,.6)
    rect(F,'GND',x-6.2,21,x-3,24,3,.3)
    for j in (-5.3,-3.9):
        stitch('LINK',x+j,16.8)
        stitch('GND',x+j,23.3)

zone(F,'rails::SW12',[(48,70.65),(52.3,66.35),(52.3,60.7),(57.1,60.7),
     (57.1,67),(53,71.65),(48,71.65)],4,.6)
rect(F,'VDRV',60.7,60.5,67.6,67.6,4,.3)
rect(F,'VDD',77.7,72.35,81.55,75.65,4,.24)
rect(F,'LINK',38.75,72.05,44.15,74.55,5,.6)
for x in (39.4,40.6):
    via('LINK',x,73,.6,.3)
    cmd('pad','LINK',2,x,73,0,0,.3)

# Connect short pin pairs before long runs. THT copper is reachable on both faces.
# Pin escapes at the DSO drivers, MCU and buck feedback.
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

for i,x in enumerate(cells):
    d='U%d.'%(7+2*i)
    lead(d+'11',[(x+7.35,33.5)],True)
lead('U5.6',[(74.5,74.25),(75.25,75),(75.25,76),(78.5,76)])
for num in range(27,35):
    key='U2.'+str(num)
    lead(key,[(pins[key][2],63.35 if num%2==0 else 59.55)],num%2==0)
for num in (8,10):
    key='U2.'+str(num)
    lead(key,[(pins[key][2],68.55)],True)
for num in (14,16,42,44):
    key='U2.'+str(num)
    lead(key,[(96.95 if num<20 else 91.35,pins[key][3])],True)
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
    region={'GND':(11,11,133,91),'LINK':(12,12,44,75),
            'VDD':(47,23.5,132,90),'VDRV':(47,26.5,132,90)}[n]
    if a=='R3.1':region=(41.4,51,44,59)
    if n=='VDD' and y<40:
        region=(max(t+28 for t in cells if t<x),23.5,132,90)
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
            if a in ['U5.6','U6.4','U8.4','U10.4']:continue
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
        tree(keys,.2,1 if n=="UH" else 2)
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

for x,y,name in [(18,58,'J8 DC+'),(18,72,'J4 RTN'),(31,71.4,'J2 LINK+'),(28,84,'J3 RTN'),
                 (22,43,'F1 60A'),(25,11.3,'D2'),(93,55,'U2   MCU'),
                 (118,69,'J1 CAN FD'),(81,90.6,'SWD'),(109,73,'U3 SHAFT')]:
    label(x,y,name,1)
for i,x in enumerate(cells):
    label(x+8.5,12.2,'J%d  %s'%(i+5,'UVW'[i]),1.1)
    label(x+20,40,'+',1.3)
label(37,41.75,'+',1.3)
for x,y,name in [(68,83,'VDRV'),(82,78,'GOOD'),(108,64,'ARM'),
                 (76.2,82,'1'),(87.3,71,'1'),(107,57,'1'),(104.9,77,'1')]:
    label(x,y,name,.85)
for i,name in enumerate(['GND','3V3','SCK','MISO','MOSI','CS','IRQ']):
    label(101.38+2.54*i,85.2,name,.9,90)
label(119,71.4,'H1 L2 G3/4',.95)
label(27.5,88,'NON-ISOLATED',.88)
label(27.5,90,'PRECHARGE',.88)
label(50.5,89.5,'FORCED AIR',.85)
label(50.5,84,'FocDrive',1.6)
label(50.5,87,'REV B   /   18-70 V',1)
label(22,32,'LOCAL Cu >= 210 um',1,0,k.Cmts_User)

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
