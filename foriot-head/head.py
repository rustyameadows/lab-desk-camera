"""FORIOT bottom-loading fit prototype, mm. Run with CadQuery 2.6.1."""
from pathlib import Path
import sys
import cadquery as cq

DEST = Path(__file__).resolve().parent
# In GitHub the parent contains cad/span.py. The standalone ZIP bundles it alongside.
if (DEST.parent / 'cad' / 'span.py').exists():
    sys.path.insert(0, str(DEST.parent / 'cad'))
import span

# x starts at the rear USB edge of the PCB and increases towards the antenna.
# z is zero on the outside of the roof and decreases towards the desk.
PCB_L, PCB_W, PCB_T = 62.6, 28.0, 1.2
OVERALL_L, PIN_DEPTH = 68.0, 8.2
CAM_W, CAM_TOTAL, BARREL_D, BARREL_H = 8.5, 4.5, 7.0, 2.5
CAM_BODY = CAM_TOTAL - BARREL_H
LENS_X = 50.0                    # photo estimate with the flex resting naturally
SHELL_W, WALL, ROOF = 44.8, 2.0, 3.0
REAR_X, NOSE_X = -2.4, OVERALL_L + 3.8
LENGTH, MID_X = NOSE_X - REAR_X, (NOSE_X + REAR_X)/2
BOARD_BACK = -ROOF - PIN_DEPTH - 0.8
BOARD_FACE = BOARD_BACK - PCB_T
CAM_BACK = BOARD_FACE - 3.9      # nominal shield and relaxed flex clearance
SEAM = CAM_BACK - CAM_BODY       # square camera's front shoulder seats here
BOTTOM = SEAM - BARREL_H - 0.3   # keep the rim lightly recessed
HOOD = SEAM - BOTTOM
SCREWS = [(x,y) for x in (13.0,52.5) for y in (-17.6,17.6)]
YOKE_X = 10.6
B, R, C = span.box, span.rr, span.cyl

def block(x0,x1,y0,y1,z0,z1):
    return B(x1-x0,y1-y0,z1-z0,(x0+x1)/2,(y0+y1)/2,z0)

def outside(z,h):
    return R(LENGTH,SHELL_W,h,5.0,MID_X,0,z)

# Four kit M3 x 12 countersunk screws run down through the fork plate and
# the housing roof into the solid posts printed on the lens cover.
DECK_T, POST_R, PILOT_R = 2.8, 3.2, 1.325
POST_TOP = -ROOF-.2
PILOT_DEPTH = 8.5
SCREW_LENGTH = 12.0

def screw_envelope(x,y):
    origin=cq.Vector(x,y,DECK_T-.14)
    axis=cq.Vector(0,0,-1)
    head=cq.Solid.makeCone(3.36,1.5,1.86,origin,axis)
    shaft=cq.Solid.makeCylinder(1.5,SCREW_LENGTH-1.83,
                                cq.Vector(x,y,origin.z-1.83),axis)
    drive=span.poly(6,1.155,1.2,x,y,origin.z-1.18)
    return head.fuse(shaft).cut(drive).clean()

def shell():
    body = outside(SEAM,-SEAM)
    cavity = R(LENGTH-2*WALL,SHELL_W-2*WALL,-ROOF-SEAM+.1,
               3.0,MID_X,0,SEAM-.1)
    body = body.cut(cavity)
    body = body.cut(block(REAR_X-1,.30,-12.7,12.7,SEAM-.1,BOARD_FACE+5.1))
    for x,y in SCREWS:
        body=body.cut(C(POST_R+.4,-ROOF-SEAM+.05,x,y,SEAM-.05))
        body=body.cut(C(1.75,ROOF+.2,x,y,-ROOF-.1))
    for sign in (-1,1):
        # Fixed seats carry the PCB at four bare corners. Generous guide walls
        # behind them leave room for the soldered header pins on both edges.
        def rail(x0,x1,inner,outer,z0):
            lo,hi=sorted((sign*inner,sign*outer))
            return block(x0,x1,lo,hi,z0,-ROOF+.12)
        for x0,x1,inner in [(3.4,6.6,11.8),(61.1,62.7,10.2)]:
            body=body.fuse(rail(x0,x1,inner,20.6,BOARD_BACK))
            body=body.fuse(rail(x0-.4,x1+.4,14.35,20.6,BOARD_FACE-.45))
        body=body.fuse(rail(PCB_L+.35,PCB_L+2.05,12.05,17.5,BOARD_FACE-.15))
        body=body.fuse(rail(-1.2,-.30,12.05,17.5,BOARD_FACE-.15))
    return body.clean()

def faceplate():
    plate=outside(BOTTOM,HOOD)
    plate=plate.cut(block(REAR_X-1,.30,-12.7,12.7,SEAM-.9,SEAM+.1))
    # Three walls locate the camera. The open rear side is as wide as the
    # square body so the ribbon can pass out horizontally without a sharp fold.
    side=(CAM_W+.4)/2
    wall=1.15
    lip=CAM_BODY-.25
    for y in (-side-wall/2,side+wall/2):
        plate=plate.fuse(B(2*side+wall,wall,lip+.1,LENS_X+wall/2,y,SEAM-.1))
    plate=plate.fuse(block(LENS_X+side,LENS_X+side+wall,-side-wall,side+wall,
                           SEAM-.1,SEAM+lip))
    bore=BARREL_D/2+.90
    plate=plate.cut(C(bore,HOOD+.2,LENS_X,0,BOTTOM-.1))
    flare=cq.Solid.makeCone(bore+1.0,bore,1.05,cq.Vector(LENS_X,0,BOTTOM-.01))
    plate=plate.cut(flare)
    for x,y in SCREWS:
        post=C(POST_R,POST_TOP-SEAM+.1,x,y,SEAM-.1)
        bore=C(PILOT_R,PILOT_DEPTH+.1,x,y,POST_TOP-PILOT_DEPTH)
        lead=cq.Solid.makeCone(PILOT_R,1.65,.325,cq.Vector(x,y,POST_TOP-.325))
        plate=plate.fuse(post.cut(bore).cut(lead))
    # Rigid pads capture the PCB against the matching roof seats, with .25 mm
    # axial play. No flexing tabs, foam or small loose spacers are needed.
    for sign in (-1,1):
        for x0,x1,inner in [(3.4,6.6,11.8),(61.1,64.2,10.2)]:
            y0,y1=sorted((sign*inner,sign*13.9))
            plate=plate.fuse(block(x0,x1,y0,y1,SEAM-.1,BOARD_FACE-.25))
    return plate.clean()

def yoke():
    fork=span.Model(4,103,20,0).wrist_yoke(mount_holes=False).translate((YOKE_X,0,21))
    # A broad foot and four ordinary clearance holes share the cover screws.
    deck=R(58,44.2,DECK_T,5.5,30,0,0)
    fork=fork.fuse(deck)
    bevel=(cq.Workplane('XZ').polyline([(1.4,3.75),(5.0,7.35),(1.4,7.35)])
           .close().extrude(6.1,both=True).val())
    fork=fork.cut(bevel)
    for x,y in SCREWS:
        fork=fork.cut(C(1.75,DECK_T+.3,x,y,-.1))
        seat=cq.Solid.makeCone(3.5,1.74,1.76,cq.Vector(x,y,DECK_T+.0),cq.Vector(0,0,-1))
        fork=fork.cut(seat)
    return fork.clean()

def board_reference():
    # Simplified inspection bodies. Header and antenna widths, port positions,
    # shield height and lens location are photo estimates, not production data.
    board=R(PCB_L,PCB_W,PCB_T,.8,PCB_L/2,0,BOARD_FACE)
    antenna=B(OVERALL_L-PCB_L,18.4,.9,(OVERALL_L+PCB_L)/2,0,BOARD_FACE-1.0)
    shield=B(16.0,18.4,3.0,PCB_L-8,0,BOARD_FACE-3.0)
    shapes={'PCB':board,'Antenna':antenna,'Shield':shield}
    for s in (-1,1):
        shapes['Header envelope '+str(s)]=block(9,60.85,s*12.55-1.25,s*12.55+1.25,
                                                  BOARD_BACK+.015,BOARD_BACK+PIN_DEPTH)
        socket=B(8.0,8.9,3.3,3.4,s*5.8,BOARD_FACE-3.3)
        recess=B(4.2,7.8,2.3,1.15,s*5.8,BOARD_FACE-2.8)
        shapes['USB shell '+str(s)]=socket.cut(recess)
    square=B(CAM_W,CAM_W,CAM_BODY,LENS_X,0,SEAM)
    shapes['Camera body']=square
    shapes['Barrel']=C(BARREL_D/2,BARREL_H,LENS_X,0,SEAM-BARREL_H)
    return shapes

if __name__=='__main__':
    tub,cover,fork=shell(),faceplate(),yoke()
    parts={'01-housing':tub,'02-lens-cover':cover,'03-R4-wrist-fork':fork}
    for name,part in parts.items():
        assert len(part.Solids())==1 and part.isValid(),name
        flat=span.rotate(part,span.X,180) if name=='01-housing' else part
        bb=flat.BoundingBox()
        flat=flat.translate((-bb.xmin,-bb.ymin,-bb.zmin))
        cq.exporters.export(flat,str(DEST/(name+'.stl')),tolerance=.035,angularTolerance=.12)
    reference=board_reference()
    hardware={f'M3 x 12 screw {n}':screw_envelope(x,y) for n,(x,y) in enumerate(SCREWS,1)}
    # Machine screws form their own threads in these PLA pilots. Interference
    # with the pilot wall is expected and is checked separately from clearance.
    for name,item in hardware.items():
        for pname,part in {'housing':tub,'fork':fork,**reference}.items():
            assert item.intersect(part).Volume()<.001,(name,pname)
        tip=item.BoundingBox().zmin
        engagement=POST_TOP-tip
        assert 6 <= engagement < PILOT_DEPTH-1.5
        assert item.intersect(cover).Volume()>0
    for name,item in reference.items():
        for pname,p in parts.items():
            overlap=item.intersect(p).Volume()
            assert overlap<.001,(name,pname,overlap)
    for a,b in ((tub,cover),(tub,fork),(cover,fork)):
        assert a.intersect(b).Volume()<.001
    model=cq.Assembly(name='FORIOT fit head')
    for (name,shape),color in zip(parts.items(),((.86,.44,.22),(.95,.68,.38),(.34,.31,.28))):
        model.add(shape,name=name,color=cq.Color(*color))
    for name,shape in reference.items():
        rgb=(.08,.37,.27) if name in ('PCB','Antenna') else ((.65,.66,.66) if name.startswith(('USB','Shield')) else (.17,.18,.18))
        model.add(shape,name=name,color=cq.Color(*rgb))
    for name,shape in hardware.items():
        model.add(shape,name=name,color=cq.Color(.20,.21,.21))
    model.save(str(DEST/'Head-fit-assembly.step'))
    print('Checked solids, nominal board clearances and part interfaces.')
