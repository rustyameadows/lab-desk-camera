"""Span 5640 | millimetres | CadQuery 2.6.1. Run with --help for export options."""
from pathlib import Path
import argparse
import json
import math
import cadquery as cq

V = cq.Vector
W = cq.Workplane
ORIGIN = (0, 0, 0)
X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
ROOT = Path(__file__).resolve().parents[1]
PCB_REAR, PCB_FRONT, PCB_WIDTH, PCB_Z, PCB_T = -10.6, 74.4, 32, -31.85, 1.6
LENS_X = 54
MOUNT = [(x, y) for x in (-5, 69) for y in (-12.5, 12.5)]
CASE_SCREWS = [(x,y) for x in (-1,69) for y in (-20,20)]
BEAM = (181,176)
SHOULDER = (8,0,49)
BASE_X = -22
BASE_SCREWS = [(BASE_X+x,y) for x in (-59,59) for y in (-35,35)]
colors = dict(base='#DC6033',deck='#F27645',lower='#ED713B',boom='#EE723D',head='#F47D49',
              knob='#62372C',accent='#F9A14E',liner='#393737',rubber='#343533',steel='#A9ABA6',
              brass='#AF8751',glass='#203F52',pcb='#285D4D',chip='#262C2E',contact='#B89D66')

def move(s, xyz): return s.translate(xyz)
def rotate(s,axis,deg): return s.rotate(ORIGIN,axis,deg)
def box(l,w,h,x,y,z):
    return W('XY').box(l,w,h,centered=(True,True,False)).translate((x,y,z)).val()
def rr(l,w,h,r,x=0,y=0,z=0,edge=0):
    p=W('XY').box(l,w,h,centered=(True,True,False)).edges('|Z').fillet(r)
    if edge: p=p.edges('#Z').fillet(edge)
    return p.translate((x,y,z)).val()
def cyl(r,h,x=0,y=0,z=0): return cq.Solid.makeCylinder(r,h,V(x,y,z))
def poly(n,r,h,x=0,y=0,z=0):
    return W('XY').polygon(n,2*r).extrude(h).translate((x,y,z)).val()
def ring(ro,ri,h,x=0,y=0,z=0):
    return cyl(ro,h,x,y,z).cut(cyl(ri,h+2,x,y,z-1))
def cut(s,*tools):
    for tool in tools: s=s.cut(tool)
    return s.clean()
def union(s,*others):
    for other in others: s=s.fuse(other)
    return s.clean()
def blend(s,rad):
    return W(obj=s).edges('#Z').fillet(rad).val()
def linkprofile(length,r0,r1,h):
    k=(r0-r1)/length
    v=math.sqrt(1-k*k)
    return (W('XY').moveTo(r0*k,r0*v).lineTo(length+r1*k,r1*v)
            .threePointArc((length+r1,0),(length+r1*k,-r1*v))
            .lineTo(r0*k,-r0*v).threePointArc((-r0,0),(r0*k,r0*v))
            .close().extrude(h).val())
def plate_y(s): return rotate(s,X,-90)
def at_joint(s,origin,theta,side=0):
    along=rotate(plate_y(s),Y,-theta)
    return move(along,(origin[0],side,origin[2]))
def kin(origin,theta,along,side=0,down=0):
    t=math.radians(theta)
    return (origin[0]+along*math.cos(t)+down*math.sin(t),side,
            origin[2]+along*math.sin(t)-down*math.cos(t))
def caphead(r,h,hex_af):
    s=cyl(r,h)
    return cut(s,poly(6,hex_af/math.sqrt(3),h*.55,0,0,h*.55))
def drill(s,points,r,start,h):
    return cut(s,*(cyl(r,h,x,y,start) for x,y in points))
def cable_solid(points,r):
    pts=[V(*p) for p in points]
    segments=[]
    start=pts[0]
    for a,b,c in zip(pts,pts[1:],pts[2:]):
        incoming=(b-a).normalized()
        outgoing=(c-b).normalized()
        angle=incoming.getAngle(outgoing)
        if angle<0.002: continue
        t=min(18*math.tan(angle/2),(b-a).Length*.47,(c-b).Length*.47)
        begin,end=b-incoming*t,b+outgoing*t
        radius=t/math.tan(angle/2)
        axis=incoming.cross(outgoing).normalized()
        center=begin+axis.cross(incoming)*radius
        middle=center+((begin-center)+(end-center)).normalized()*radius
        segments.extend([cq.Edge.makeLine(start,begin),cq.Edge.makeThreePointArc(begin,middle,end)])
        start=end
    segments.append(cq.Edge.makeLine(start,pts[-1]))
    wire=cq.Wire.assembleEdges(segments)
    profile=cq.Wire.makeCircle(r,pts[0],(pts[1]-pts[0]).normalized())
    return cq.Solid.sweep(profile,[],wire,True,False)

class Model:
    def __init__(self,rev,lower_angle,boom_angle,head_angle):
        self.rev=rev
        self.wrist_offset=11 if rev>=3 else 0
        self.head_lift = 3.0 if rev == 4 else 0.0
        self.port_y = 8.0 if rev == 4 else 6.0
        self.parts={}
        self.items=[]
        self.a,self.b,self.c=lower_angle,boom_angle,head_angle
        self.p=SHOULDER
        self.q=kin(self.p,self.a,BEAM[0])
        self.r=kin(self.q,self.b,BEAM[1])
    def part(self,key,shape):
        self.parts[key]=shape
        return shape
    def add(self,key,s,mat,group):
        self.items.append((key,s,mat,group))
    def headpose(self,s):
        return move(rotate(move(s,(self.wrist_offset,0,self.head_lift)),Y,-self.c),self.r)
    def build_base(self):
        rev=self.rev
        l,w={1:(120,84),2:(150,108),3:(156,108),4:(156,108)}[rev]
        edge=4 if rev==1 else 20
        base=rr(l,w,18,edge,BASE_X,0,2,1.5)
        if rev>=2:
            # A square-corner stock plate seats inside the extra corner clearance.
            base=cut(base,rr(104.4,79.2,16,1,BASE_X,0,5))
            base=drill(base,BASE_SCREWS,1.3,9,13)
        self.add('ballast-pan',self.part('01-ballast-pan',base),'base','base')
        deck=rr(l-1.4,w-1.4,4,edge-.8,BASE_X,0,20,.7)
        if rev>=2:
            deck=drill(deck,BASE_SCREWS,1.7,19,7)
            deck=drill(deck,BASE_SCREWS,3.05,22.4,3)
        if rev==3:
            deck=cut(deck,rr(7.2,15,2,1.5,-66,30.1,22.53),rr(77,5.4,1.5,2.6,-62,27.5,23.1),cyl(.98,5,-66,34.3,19.1))
        if rev>=3:
            lettering=W('XY').text("SPAN",6.0,.55,font="DejaVu Sans",kind="bold",halign="left",valign="center",combine=False).val()
            deck=cut(deck,move(lettering,(-70,-25,23.62)))
        # A central shoulder tongue grows directly from the deck.
        tongue=at_joint(linkprofile(24,17,14.2,10.8), (8,0,25),90,-5.4)
        tongue=cut(tongue,box(200,100,50,8,0,-26.05),at_joint(cyl(2.7,14),self.p,0,-7))
        deck=union(deck,tongue)
        self.add('shoulder-deck',self.part('02-shoulder-deck',deck),'deck','base')
        if rev>=2:
            for i in range(2):
                self.add(f'steel-plate-{i}',box(101.6,76.2,6.35,BASE_X,0,5+.15+6.35*i),'steel','ballast')
            for i,(x,y) in enumerate(BASE_SCREWS):
                self.add(f'deck-screw-{i}',move(caphead(2.75,1.45,2),(x,y,22.4)),'steel','base')
        for i,(dx,dy) in enumerate([(-1,-1),(-1,1),(1,-1),(1,1)]):
            self.add(f'foot-{i}',cyl(6,2,BASE_X+dx*(l/2-17),dy*(w/2-15),0),'rubber','base')
    def build_beam(self,idx,service,near=False):
        length=BEAM[idx]
        thick=6.4 if near else (8 if idx==0 else 10.8)
        r0,r1=(14.2,13.0) if idx==0 else (12.6,11.4)
        s=blend(linkprofile(length,r0,r1,thick),.9)
        s=drill(s,[(0,0),(length,0)],2.7,-1,thick+2)
        if near and self.rev>=2:
            slot=move(linkprofile(length-47,6.7,4.25,thick+2),(23,0,-1))
            s=cut(s,slot)
        if idx==1 and self.rev in (2, 3):
            relief=move(linkprofile(length-49,6.1,3.2,2.2),(25,0,-1))
            s=cut(s,relief)
        if service and self.rev>=2:
            # A shallow, open cradle leaves the cable visible and locally seated.
            depth=.9 if self.rev==3 else 4.5
            ramp=(W('XZ').moveTo(16,thick+.2).lineTo(30,thick-depth)
                  .lineTo(length-30,thick-depth).lineTo(length-16,thick+.2)
                  .lineTo(length-16,thick+2).lineTo(16,thick+2).close().extrude(2.7,both=True).val())
            s=cut(s,ramp)
            for x in (43,length-43):
                s=cut(s,cyl(.98,6.8,x,6.8,thick-6.5))
                if self.rev>=3:
                    s=cut(s,rr(7.2,15,2,1.5,x,2.6,thick-1.47))
        return s
    def build_arms(self):
        if self.rev == 4:
            cheek = self.part("03-window-cheek-x2", self.build_beam(0, service=False, near=True))
            for name, side in (("window-cheek-left", -12.8), ("window-cheek-right", 6.4)):
                self.add(name, at_joint(cheek, self.p, self.a, side), "lower", "lower")
            boom = self.part("05-boom", self.build_beam(1, service=False))
            self.add("05-boom", at_joint(boom, self.q, self.b, -5.4), "boom", "upper")
            return
        keeper=rr(6.4,9.7,1.65,2.3,0,4.35,0,.18)
        # Flexible TPU omega clip, three-millimetre mouth for a four-millimetre jacket.
        loop=rotate(ring(3.65,2.18,6.4),Y,90)
        loop=move(loop,(-3.2,0,2.9))
        keeper=union(keeper,loop)
        bore=move(rotate(cyl(2.18,9),Y,90),(-4.5,0,2.9))
        keeper=cut(keeper,bore,box(10,3.1,8,0,0,2.9),box(12,20,8,0,0,-8),cyl(1.24,4,0,6.8,-1))
        if self.rev==2:
            keeper=cut(rr(6.4,15.5,1.65,2,0,1.7),cyl(1.24,4,0,6.8,-1))
        if self.rev>=2:
            self.part('08-snap-clip-x5',rotate(keeper,Y,90))
        if self.rev>=3:
            self.add('deck-clip',move(keeper,(-66,27.5,22.53)),'knob','base')
            self.add('deck-clip-screw',move(caphead(2.15,1.4,1.5),(-66,34.3,24.18)),'steel','base')
        for name,idx,side,svc,near,mat in [
            ('03-lower-window-link',0,-12.8,False,True,'lower'),
            ('04-lower-cable-link',0,6.4,True,False,'lower'),
            ('05-boom',1,-5.4,True,False,'boom')]:
            s=self.part(name,self.build_beam(idx,svc,near))
            origin,angle=(self.p,self.a) if idx==0 else (self.q,self.b)
            self.add(name,at_joint(s,origin,angle,side),mat,'lower' if idx==0 else 'upper')
            if svc and self.rev>=2:
                surface=(14.4 if idx==0 else 5.4)-(1.47 if self.rev>=3 else 0)
                for n,x in enumerate((43,BEAM[idx]-43)):
                    self.add(f'keeper-{idx}-{n}',at_joint(move(keeper,(x,0,0)),origin,angle,surface),'knob','lower' if idx==0 else 'upper')
                    screw=move(caphead(2.15,1.4,1.5),(x,6.8,1.65))
                    self.add(f'keeper-screw-{idx}-{n}',at_joint(screw,origin,angle,surface),'steel','lower' if idx==0 else 'upper')
    def wrist_yoke(self, mount_holes=True):
        foot=rr(30,30,6,6,7,0,-21,.5)
        if mount_holes:
            for x in (1, 15):
                foot = cut(foot, cyl(1.3, 5.3, x, 0, -21.1))
        for y in (-12.8,6.4):
            dx=-3-self.wrist_offset
            ear=at_joint(linkprofile(math.hypot(dx,15.7-self.head_lift),12,10.5,6.4),(3,0,-15.7),math.degrees(math.atan2(15.7-self.head_lift,dx)),y)
            ear=cut(ear,box(150,100,50,0,0,-70.95),at_joint(cyl(2.7,9),(-self.wrist_offset,0,-self.head_lift),0,y-1))
            foot=union(foot,ear)
        return foot

    def shell_dimensions(self):
        # Width, external lens face, and the inside surface of the lens-side wall.
        return (48, -39, -36.8) if self.rev == 4 else (50, -44, -41.6)

    def dummy_head(self):
        width, face, _ = self.shell_dimensions()
        shell = rr(94, width, -21-face, 12, 34, 0, face, 1.4)
        shell = cut(shell, ring(7.0, 6.0, 1.5, LENS_X, 0, face-1))
        # Shallow port witness on the solid mock-up, on the face opposite the lens.
        shell = cut(shell, rr(12.8, 7.5, 1.5, 2.3, 35, self.port_y, -22.0))
        return union(shell, self.wrist_yoke(mount_holes=False))

    def build_head(self):
        # Rounded outline matches the datum board independently of any dev kit.
        width, face, inside = self.shell_dimensions()
        case = rr(94, width, -24-face, 12, 34, 0, face, 1.5)
        case = cut(case, rr(89.6, width-4.4, 25, 9.8, 34, 0, inside))
        case = cut(case, cyl(7.0 if self.rev == 4 else 9.2, 7, LENS_X, 0, face-2))
        post_start = inside - .05
        insertion_pads = [(28,7.5), (42,7.5)] if self.rev == 4 else [(35,.2),(35,11.8)]
        for x, y in insertion_pads:
            case = union(case, cyl(2, PCB_Z-post_start, x, y, post_start))
        for x,y in MOUNT:
            case = union(case, ring(2.65,.82,PCB_Z-post_start,x,y,post_start))
        for x,y in CASE_SCREWS:
            case = union(case, ring(3.12,1.02,-24-post_start,x,y,post_start))
        self.add('camera-tub',self.headpose(self.part('06-camera-tub',case)),'head','head')
        lid=rr(93.4,width-.6,3,11.7,34,0,-24,.5)
        lid=cut(lid,rr(12.8,7.5,7,2.3,35,self.port_y,-25))
        lid=drill(lid,CASE_SCREWS,1.38,-25,6)
        lid=drill(lid,CASE_SCREWS,2.4,-22.2,2.5)
        yoke_mount=[(1,0),(15,0)]
        lid=drill(lid,yoke_mount,1.7,-25,6)
        if self.rev>=3:
            for j in range(5):
                lid=cut(lid,rr(2.15,12.6-j*.9,6,1.04,50+j*4.25,0,-25))
        self.add('vent-lid',self.headpose(self.part('07-head-lid',lid)),'head','head')
        foot = self.wrist_yoke()
        self.add('wrist-yoke',self.headpose(self.part('09-wrist-yoke',foot)),'boom','head')
        for i,(x,y) in enumerate(CASE_SCREWS):
            self.add(f'lid-screw-{i}',self.headpose(move(caphead(2.25,1.1,1.5),(x,y,-22.2))),'steel','lid')
        for i,(x,y) in enumerate(yoke_mount):
            self.add(f'yoke-screw-{i}',self.headpose(move(rotate(caphead(2.8,1.6,2),X,180),(x,y,-24))),'steel','lid')
        pcb=rr(85,32,PCB_T,3,(PCB_REAR+PCB_FRONT)/2,0,PCB_Z)
        pcb=drill(pcb,MOUNT,1.2,PCB_Z-1,PCB_T+2)
        self.add('custom-pcb',self.headpose(pcb),'pcb','board')
        for i,(x,y) in enumerate(MOUNT):
            self.add(f'board-screw-{i}',self.headpose(move(caphead(1.85,1.3,1.3),(x,y,PCB_Z+PCB_T))),'steel','board')
        # GCT USB4115 vertical Type-C envelope. The mouth sits flush with the lid.
        top=PCB_Z+PCB_T
        sock=rr(8.94,3.8,9.25,1.45,35,self.port_y,top,.14)
        sock=cut(sock,rr(8.26,2.98,7.1,1.36,35,self.port_y,top+2.3))
        self.add('usb-c-shield',self.headpose(sock),'steel','board')
        self.add('usb-c-tongue',self.headpose(rr(6.4,.72,4,.3,35,self.port_y,top+3.5)),'chip','board')
        self.add('bridge-envelope',self.headpose(rr(10,10,1.5,.3,23,-5,top)),'chip','board')
        if self.rev == 4:
            # Mechanical allocations for the candidate 8.5 mm square AF module.
            # The purchased flex and adhesive are still to be fitted on hardware.
            body_top = PCB_Z - .8
            lens_tip = body_top - 5.5
            self.add('optic-mount-pad', self.headpose(rr(8.5,8.5,.8,.45,LENS_X,0,body_top)), 'liner','board')
            self.add('autofocus-body', self.headpose(rr(8.5,8.5,4,.45,LENS_X,0,body_top-4)), 'chip','board')
            self.add('focus-barrel', self.headpose(ring(3.9,2.95,1.5,LENS_X,0,lens_tip)), 'chip','board')
            self.add('lens-glass', self.headpose(cyl(2.95,.5,LENS_X,0,lens_tip+.06)), 'glass','board')
            tail_length = 36.25 - 8.5
            tail_end = LENS_X - 4.25
            tail = box(tail_length,8.5,.18,tail_end-tail_length/2,0,body_top-.18)
            self.add('flex-tail-envelope', self.headpose(tail), 'contact','board')
        else:
            self.add('optic-carrier-envelope',self.headpose(rr(11.5,11.5,PCB_Z+38.5,.7,LENS_X,0,-38.5)),'chip','board')
            self.add('objective-barrel',self.headpose(ring(5.8,4,4.8,LENS_X,0,-43.3)),'chip','board')
            self.add('objective-glass',self.headpose(cyl(4,.9,LENS_X,0,-43.05)),'glass','board')
    def build_hardware(self):
        knob=W(obj=cyl(13.5,6.8)).edges('%Circle').fillet(.75).val()
        if self.rev>=3:
            for k in range(24):
                t=2*math.pi*k/24
                knob=cut(knob,cyl(.85,8,13.72*math.cos(t),13.72*math.sin(t),-1))
        knob=cut(knob,cyl(2.7,9,0,0,-1),poly(6,8.3/math.sqrt(3),4.3,0,0,-.1))
        # A shallow witness mark gives the handwheel a visible angular datum.
        knob=cut(knob,rr(4.2,1.25,1.2,.6,8.7,0,6.25))
        self.part('10-handwheel-x3',knob)
        for i,o in enumerate((self.p,self.q,self.r)):
            right=14.4 if i<2 and self.rev<4 else 12.8
            for side in (-6.4,5.4):
                self.add(f'friction-{i}-{side}',at_joint(ring(10.1,2.65,1),o,0,side),'accent','joints')
            for side in (-13.8,right):
                self.add(f'washer-{i}-{side}',at_joint(ring(6.0,2.65,1),o,0,side),'steel','joints')
            k=rotate(knob,X,180)
            self.add(f'handwheel-{i}',at_joint(k,o,0,-13.8),'knob','joints')
            nut=rotate(cut(poly(6,8/math.sqrt(3),4),cyl(2.1,6,0,0,-1)),X,180)
            self.add(f'm5-nut-{i}',at_joint(nut,o,0,-13.8),'steel','joints')
            self.add(f'm5-head-{i}',at_joint(caphead(4.25,4.8,4),o,0,right+1),'steel','joints')
            length=35
            self.add(f'm5-shaft-{i}',at_joint(cyl(2.45,length),o,0,right+1-length),'steel','joints')
    def build_cable(self):
        # Flexible service loops run outside the metal clamp stacks.
        def headpoint(x,y,z):
            return kin(self.r,self.c,x+self.wrist_offset,y,-z)
        def track(o,a,L,surface,x):
            return kin(o,a,x,surface,0)
        A=lambda x,y:track(self.q,self.b,BEAM[1],y,x)
        B=lambda x,y:track(self.p,self.a,BEAM[0],y,x)
        L,U=BEAM
        high=self.rev>=3
        upper=6.83 if high else 3.2
        lower=15.83 if high else 12.2
        # Port axis is +Z of the head. Unbroken exposed service loops cross to the
        # outside of the wrist and elbow before crossing any pivot hardware.
        pts=[headpoint(35,6,3),headpoint(35,6,24),headpoint(31,8,38),
             headpoint(17,12,47),headpoint(0,16,49),headpoint(-19,18,42),
             headpoint(-31,18,28),A(U-34,17),A(U-37,upper),A(U-50,upper),
             A(48,upper),A(33,upper),A(25,upper+4),A(19,21),A(10,32),
             A(-1,36),B(L-12,33),B(L-22,24),B(L-32,lower+.3),
             B(L-43,lower),B(43,lower),B(31,lower),B(21,lower+2),
             B(7,24),(-2,26,42),(-12,27.5,32),(-26,27.5,26.25),
             (-46,27.5,25.43),(-66,27.5,25.43),(-86,27.5,25.43),(-103,27.5,25.6),
             (-115,34.5,19),(-125,36,8),(-135,38,2.4),(-154,42,2.35)]
        self.add('usb-cable',cable_solid(pts,2),'rubber','cable')
        self.add('usb-overmould',self.headpose(rr(12,6.5,17,2.5,35,6,-20.7,.7)),'rubber','cable')
        self.add('strain-relief',self.headpose(rr(7,5.2,7.4,2,35,6,-3.7,.5)),'rubber','cable')
        # Insertion shell is shown on the plug, terminating inside the receptacle.
        metal=rr(8.12,2.85,6.0,1.3,35,6,-26.7)
        metal=cut(metal,rr(7.4,2.0,6.4,.9,35,6,-26.9))
        self.add('plug-shell',self.headpose(metal),'steel','cable')
    def build(self):
        self.build_base(); self.build_arms(); self.build_head(); self.build_hardware()
        if self.rev in (2, 3): self.build_cable()
        return self
    def export(self,scene,production):
        scene.mkdir(parents=True,exist_ok=True)
        assembly=cq.Assembly(name=f'Span5640-R{self.rev}')
        manifest=[]
        for name,shape,mat,group in self.items:
            assert shape.isValid() and shape.Volume()>0, name
            assembly.add(shape,name=name,color=cq.Color(*[int(colors[mat][i:i+2],16)/255 for i in (1,3,5)]))
            cq.exporters.export(shape,str(scene/(name+'.stl')),tolerance=.08,angularTolerance=.14)
            manifest.append(dict(name=name,material=mat,group=group))
        (scene/'manifest.json').write_text(json.dumps(dict(parts=manifest,pivots=[self.p,self.q,self.r],angles=[self.a,self.b,self.c]),indent=2))
        if not production: return
        assembly.save(str(ROOT/'cad'/'Span-5640.step'))
        sizes={}
        for key,shape in self.parts.items():
            assert len(shape.Solids())==1 and shape.isValid(),key
            b=shape.BoundingBox()
            s=move(shape,(-b.xmin,-b.ymin,-b.zmin))
            cq.exporters.export(s,str(ROOT/'print'/(key+'.stl')),tolerance=.055,angularTolerance=.12)
            sizes[key]=[round(v,2) for v in (b.xlen,b.ylen,b.zlen)]
        (scene/'print-sizes.json').write_text(json.dumps(sizes,indent=2))

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--revision',type=int,choices=[1,2,3,4],default=4)
    cli.add_argument('--angles',type=float,nargs=3,default=[103,20,0],metavar=('LOWER','BOOM','HEAD'))
    cli.add_argument('--scene',type=Path,default=Path('scene'))
    cli.add_argument('--production',action='store_true',help='Also write STEP assembly and bed-oriented STLs into project folders')
    args=cli.parse_args()
    Model(args.revision,*args.angles).build().export(args.scene,args.production)
