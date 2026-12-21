from pathlib import Path
import math, json, argparse
from OCP.gp import gp_Pnt,gp_Dir,gp_Ax1,gp_Ax2,gp_Trsf,gp_Vec
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox,BRepPrimAPI_MakeCylinder,BRepPrimAPI_MakePrism
from OCP.BRepAlgoAPI import BRepAlgoAPI_Cut,BRepAlgoAPI_Fuse,BRepAlgoAPI_Common
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform,BRepBuilderAPI_MakePolygon,BRepBuilderAPI_MakeFace
from OCP.STEPControl import STEPControl_Reader, STEPControl_Writer, STEPControl_AsIs
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.StlAPI import StlAPI_Writer
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_SOLID,TopAbs_EDGE
from OCP.BRepFilletAPI import BRepFilletAPI_MakeFillet
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps
from OCP.TopoDS import TopoDS,TopoDS_Compound
from OCP.BRep import BRep_Builder
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.ShapeUpgrade import ShapeUpgrade_UnifySameDomain

OUT=Path(__file__).resolve().parent
parser=argparse.ArgumentParser(description='Generate IMU-UWB R1 enclosure parts; source CAD not required for generation.')
parser.add_argument('--reference-step',type=Path,default=None,help='Optional original August 2025 assembly STEP for private mechanical validation only')
parser.add_argument('--board-data',type=Path,default=None,help='Optional R1 design_data.json; read additions for clearance tests')
args=parser.parse_args(); ORIGINAL=args.reference_step
# Mechanical coordinates: x = old x, y = -old z, z = old y.
# PCB agent convention top-down y = 30-y (approx). All dimensions mm.

def box(x0,x1,y0,y1,z0,z1):
    return BRepPrimAPI_MakeBox(gp_Pnt(x0,y0,z0),x1-x0,y1-y0,z1-z0).Shape()
def cylinder(x,y,z0,z1,r):
    return BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(x,y,z0),gp_Dir(0,0,1)),r,z1-z0).Shape()
def cut(a,*bs):
    for b in bs:
        op=BRepAlgoAPI_Cut(a,b); op.Build(); assert op.IsDone(); a=op.Shape()
    return a
def fuse(a,*bs):
    for b in bs:
        op=BRepAlgoAPI_Fuse(a,b);op.Build();assert op.IsDone();a=op.Shape()
    return a
def rounded(x0,x1,y0,y1,z0,z1,r):
    return refine(fuse(box(x0+r,x1-r,y0,y1,z0,z1),box(x0,x1,y0+r,y1-r,z0,z1),*[cylinder(x,y,z0,z1,r) for x in (x0+r,x1-r) for y in (y0+r,y1-r)]))
def refine(a):
    u=ShapeUpgrade_UnifySameDomain(a,True,True,True);u.Build();return u.Shape()
def compound(shapes):
    b=BRep_Builder();s=TopoDS_Compound();b.MakeCompound(s)
    for sh in shapes:b.Add(s,sh)
    return s
def move(sh,x=0,y=0,z=0):
    t=gp_Trsf();t.SetTranslation(gp_Vec(x,y,z));return BRepBuilderAPI_Transform(sh,t,True).Shape()
def rot(sh):
    t=gp_Trsf();t.SetRotation(gp_Ax1(gp_Pnt(0,0,0),gp_Dir(1,0,0)),math.pi/2);return BRepBuilderAPI_Transform(sh,t,True).Shape()
def bbox(sh):
    b=Bnd_Box();BRepBndLib.AddOptimal_s(sh,b,False,False);return b.Get()
def fillet_level(sh,z,r):
    try:
        op=BRepFilletAPI_MakeFillet(sh);e=TopExp_Explorer(sh,TopAbs_EDGE);n=0
        while e.More():
            edge=TopoDS.Edge_s(e.Current());b=bbox(edge)
            if abs(b[2]-z)<1e-4 and abs(b[5]-z)<1e-4:op.Add(r,edge);n+=1
            e.Next()
        if not n:return sh
        op.Build();v=op.Shape()
        return v if op.IsDone() and BRepCheck_Analyzer(v).IsValid() else sh
    except Exception:return sh

def volume(sh):
    g=GProp_GProps();BRepGProp.VolumeProperties_s(sh,g);return g.Mass()
def overlaps(a,b):
    ba,bb=bbox(a),bbox(b);return all(ba[i+3]>bb[i]+1e-5 and bb[i+3]>ba[i]+1e-5 for i in range(3))
def intersect(a,b):
    if not overlaps(a,b):return 0.0
    op=BRepAlgoAPI_Common(a,b);op.Build();return volume(op.Shape()) if op.IsDone() else -1

def load_step(path):
    r=STEPControl_Reader(); assert r.ReadFile(str(path)).value==1; r.TransferRoots(); e=TopExp_Explorer(r.OneShape(),TopAbs_SOLID); a=[]
    while e.More():a.append(TopoDS.Solid_s(e.Current()));e.Next()
    return a

def export(shape,name,stl=True):
    assert BRepCheck_Analyzer(shape).IsValid(),name
    w=STEPControl_Writer();w.Transfer(shape,STEPControl_AsIs);assert w.Write(str(OUT/(name+'.step'))).value==1
    if stl:
        BRepMesh_IncrementalMesh(shape,0.08,False,0.22,True).Perform(); sw=StlAPI_Writer();sw.ASCIIMode=False;assert sw.Write(shape,str(OUT/(name+'.stl')))

# PCB/assembly reference, immutable source. 0 PCB, 204 battery placeholder, 205-206 old case.
# Remove original tall JST header only in low-profile alternative.
source=load_step(ORIGINAL) if ORIGINAL else []
parts=[rot(x) for x in source[:204]]
body_x0,body_x1=-3.5,43.5
body_y0,body_y1=-3.5,37.0
floor_z=-9.3
seam_z=1.30
# Nylon closure fasteners near RF end only; screw boss intersects shell; board remains clear.
post_xy=[(-1.45,-1.45),(41.45,-1.45),(-1.45,34.4),(41.45,34.4)]
# Base wall 1.6, bottom floor 1.4
base=cut(fillet_level(rounded(body_x0,body_x1,body_y0,body_y1,floor_z,seam_z,2.2),floor_z,.65),rounded(-1.4,41.4,-1.1,35.4,floor_z+1.3,seam_z+0.3,1.0))
# raised divider shelf around lower battery region, full modular tray
ledges=[box(-1.8,1.1,1.5,23,-1.50,-1.15),box(38.9,41.8,1.5,23,-1.50,-1.15),box(0.0,40.0,22.2,23.3,-1.50,-1.15)]
# Four small card-edge supports contact PCB underside only; dimensions tied to actual outline.
# no support under antenna notch; nylon pad / smooth edge required on battery bay.
ledges += [box(-1.0,0.9,9,12,-1.15,0.0),box(-1.0,0.9,21,24,-1.15,0.0),box(39.1,41.0,2,5,-1.15,0.0),box(39.1,41.0,17.5,21,-1.15,0.0),box(16,21,-1.2,0.8,-1.15,0.0)]
base=fuse(base,*ledges,*[cylinder(x,y,-7.1,1.30,1.70) for x,y in post_xy])
# Base has a low divider support and cable entrance clear below JST; no sharp zinc/metal near cell.
base=cut(base,*[cylinder(x,y,-2.50,1.6,0.88) for x,y in post_xy])
# battery cavity bounded by all-polymer wall; floor remains flat; battery lies diagonally in x.
# Real candidate cell nominal 36x19.6x5.2. Position x=2..38, y=.7..20.3.
# Place stop blocks clear of cell edges, add front opening to route wires around main PCB lower edge.
base=fuse(base,box(0.75,1.10,2,7,-8.15,-5.1),box(0.75,1.1,14,18,-8.15,-5.1),box(38.95,39.5,2,18,-8.15,-5.1),box(2,38,21.3,22.1,-8.15,-5.1),box(15,27,-0.1,0.15,-8.15,-5.1))
# USB plug opening and switch passage in lower shell can intersect PCB edge only in empty perimeter.
base=cut(base,box(-4.0,0.5,1.7,7.9,1.1,4.9),box(2.9,16.8,31.0,38,0.7,8.1),box(5.0,14.0,-2.05,3.0,-6.5,1.5))
base=fuse(base,box(-1.6,-0.85,12,19,1.0,1.30),box(-1.20,-0.85,12,19,1.25,1.8),box(40.85,41.6,12,19,1.0,1.30),box(40.85,41.20,12,19,1.25,1.8))
# clip in divider covers cell; top clearance above nominal pouch retained. No pressure on LiPo.
divider=cut(rounded(0.45,39.55,0.40,22.85,-1.15,-0.55,0.7),box(5.1,13.7,-1,3.2,-1.3,0.4),box(0,1.15,8.7,12.3,-1.4,.3),box(0,1.15,20.7,24.3,-1.4,.3),box(38.85,40.2,1.7,5.3,-1.4,.3),box(38.85,40.2,17.2,21.3,-1.4,.3),box(15.7,21.3,-1.0,1.05,-1.4,.3))
# Small rail for 38/40/41 mm-class band lug (32.22 nominal x3.21 mm from Apple 40mm example).
# This is a screw-secured capture, not a cloned proprietary spring-button release.
# Lug pocket/cap printed in PA12 or tough PETG; adjustable throat verified by coupon first.
rail_y0,rail_y1=-6.8,32.8
pocket_y0,pocket_y1=-3.95,29.35  # 33.3 inside vs 32.22 nominal
rail_z0,rail_z1=-7.65,-2.35
split=-5.0
pocket_h=3.70
pocket_center_z=-5.0
mouth_h=2.10

def rail_pair(side,throat=mouth_h,coupon=False):
    x0,x1=(-9.35,-3.65) if side=='L' else (43.65,49.35)
    px0,px1=(-8.10,-4.05) if side=='L' else (44.05,48.10)
    mx0,mx1=(-10.0,-8.05) if side=='L' else (48.05,50.0)
    rx=(x0+x1)/2
    outer=rounded(x0,x1,rail_y0,rail_y1,rail_z0,rail_z1,0.6)
    # Outer side mouth, captured lug recess. terminate pocket before rail ends.
    slot=box(px0,px1,pocket_y0,pocket_y1,pocket_center_z-pocket_h/2,pocket_center_z+pocket_h/2)
    mouth=box(mx0,mx1,pocket_y0,pocket_y1,pocket_center_z-throat/2,pocket_center_z+throat/2)
    full=cut(outer,slot,mouth)
    # split by horizontal plane: lower integrated, cap separately removable
    bot=cut(full,box(x0-1,x1+1,rail_y0-1,rail_y1+1,split,rail_z1+1))
    cap=cut(full,box(x0-1,x1+1,rail_y0-1,rail_y1+1,rail_z0-1,split))
    # clearances at rail ends outside the slot, use 2 mm nylon screws from top
    screw_ys=(-5.1,30.95)
    # pocket clear around terminal lug; enlarge end length for >0.8 mm screw-wall margin
    # screws centered outside cavity with ~0.15 gap from cavity edge; end walls 1.85/2.45
    for ry in screw_ys:
        bot=cut(bot,cylinder(rx,ry,rail_z0-0.1,split+0.3,0.80 if coupon else 1.08))
        cap=cut(cap,cylinder(rx,ry,split-0.1,rail_z1+0.2,1.08))
    if not coupon:
        bot=cut(bot,box(x0-.2,x1+.2,rail_y0-.2,pocket_y0,rail_z0-.2,-6.35),box(x0-.2,x1+.2,pocket_y1,rail_y1+.2,rail_z0-.2,-6.35))
    return refine(bot),refine(cap)
rl,cl=rail_pair('L');rr,cr=rail_pair('R')
# Replaceable rail attachment: 4 external nylon screw/nut stations, 36.05 mm center spacing per side.
# Upper and lower rail can be entirely exchanged without opening enclosure. End pedestal supports rail lower piece.
def hex_nut_recess(x,y,z,h,R=2.38):
    poly=BRepBuilderAPI_MakePolygon()
    for i in range(6):
        t=math.pi*i/3;poly.Add(gp_Pnt(x+R*math.cos(t),y+R*math.sin(t),z))
    poly.Close();return BRepPrimAPI_MakePrism(BRepBuilderAPI_MakeFace(poly.Wire()).Face(),gp_Vec(0,0,h)).Shape()
for xa,xb,xc in [(-9.35,-3.15,-6.50),(43.15,49.35,46.50)]:
    # tapered corners and extended tab baseline resist band pull; little arm joins rear pedestal to body.
    base=fuse(base,rounded(xa,xb,-7.7,pocket_y0,floor_z,-6.35,.55),rounded(xa,xb,pocket_y1,34.0,floor_z,-6.35,.55))
    base=fuse(base,box(-4.15,-0.5,-5.0,-2.0,floor_z,-6.35) if xc<0 else box(40.5,44.15,-5.0,-2.0,floor_z,-6.35))
    for ry in (-5.1,30.95):
        base=cut(base,cylinder(xc,ry,floor_z-.1,-6.2,1.08),hex_nut_recess(xc,ry,floor_z-.05,1.75))
base=refine(base)
rl=refine(cut(rl,box(-4.28,-3.60,-5.10,-1.90,rail_z0-.2,-6.25)))
rr=refine(cut(rr,box(43.60,44.28,-5.10,-1.90,rail_z0-.2,-6.25)))
# Lid low profile: 7.9 mm over board bottom, local raised protective JST/plug bay for original top-entry option.
# Header-mated plug cavity clearance chosen 11.4 mm, unverified; PCB colleague may use side-entry connector.
# The cover has a one-piece smooth top and narrow walls, not two nested pressure-bearing shells.
# The roof bay is separate gentle-height step with printable support-free geometry in lid-down orientation.

def build_lid(use_legacy=True):
    top=8.25
    lid=cut(fillet_level(rounded(body_x0,body_x1,body_y0,body_y1,seam_z,top,2.2),top,.65),rounded(-1.4,41.4,-1.1,35.4,seam_z-0.2,top-1.55,1.0))
    # legacy connector bay raised with 12mm cap total (mated plug measured body uncertain)
    if use_legacy:
        boss=fillet_level(rounded(2.1,15.9,-2.4,12.2,top-0.35,14.6,2.0),14.6,1.0)
        lid=fuse(lid,boss)
        lid=cut(lid,rounded(3.7,14.3,-0.9,10.6,top-1.6,13.1,1.2))
    # posts extend upward inside cover, clearance holes from above. Same nylon hardware.
    lid=fuse(lid,*[cylinder(x,y,seam_z,top,1.70) for x,y in post_xy])
    lid=cut(lid,*[cylinder(x,y,seam_z-0.2,top+0.3,1.10) for x,y in post_xy])
    # Max plug envelope 14×7.4; notch into front top lip preserves access even with thicker overmould.
    lid=cut(lid,box(2.9,16.8,31.0,38,0.7,8.6),box(-4.0,0.5,1.7,7.9,1.1,4.9),box(-4.2,-0.9,12.8,16.2,2.8,6.1),box(5.0,14.0,-2.05,3.0,1.1,4.1))
    # Four status LEDs: the true positions read from PCB source, lightpipes optional.
    for yy in (8.72,6.05,3.89,1.60):
        lid=cut(lid,cylinder(35.56,yy,top-1.65,top+0.2,0.85))
    # Lateral lightweight snap-in retaining pads near bare PCB edges; pins deliberately narrow.
    # top edges in actual assembly at 1.586; leave 0.22mm service clearance for adhesive TPU shim.
    lid=fuse(lid,box(-1.5,0.55,9,12,1.80,3.3),box(-1.5,0.55,21,24,1.8,3.3),box(39.45,41.5,3.0,5.0,1.8,3.3),box(39.45,41.5,17.6,20,1.8,3.3))
    return refine(lid)
legacy_lid=build_lid(True); low_lid=build_lid(False)
# External Wi-Fi/BLE FPC antenna is REQUIRED for XIAO wireless. Separate replaceable TPU sleeve.
# Antenna type Seeed 2.4 GHz FPC (37.4 x17.5 mm); carrier 40.6x29.2; strap opening 27.0x3.5 mm (measure actual strap).
# Mount outside on left silicone strap away from UWB. Position x=-55..-14 represented in assembly figures; actual carrier part is at origin.
antenna_sleeve=rounded(0,40.6,0,29.2,0,1.0,1.3)
# low profile guide lips along 40mm length. FPC attaches on adhesive bed; cover with nonmetal compliant tape.
antenna_sleeve=fuse(antenna_sleeve,box(1.2,39.4,5.0,5.6,0.8,2.0),box(1.2,39.4,23.6,24.2,0.8,2.0))
for xx in (2.0,33.2):
    loop=cut(rounded(xx,xx+5.4,0,29.2,-4.7,0.15,0.7),box(xx-.2,xx+5.6,1.10,28.10,-3.50,0.05))
    antenna_sleeve=fuse(antenna_sleeve,loop)
antenna_sleeve=refine(antenna_sleeve)
# Split TPU grommet. Its small flanges grip case wall; put connector through opening before fitting grommet.
grommet=fuse(box(-3.5,-1.4,12.82,16.18,2.82,6.08),box(-3.85,-3.4,12.45,16.55,2.45,6.45),box(-1.50,-1.0,12.45,16.55,2.45,6.45))
passage=BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(-4.0,14.5,4.5),gp_Dir(1,0,0)),.8,3.4).Shape()
grommet=refine(cut(grommet,passage,box(-4.0,-.8,14.25,14.75,4.5,6.6)))
# Real nominal battery envelope, no material/capacity claim beyond product dimensions.
battery=rounded(1.5,38.5,0.5,20.8,-7.7,-1.9,0.8)
# Dummy band lug and silicone band only for scale, clearly marked in drawings (not Apple CAD).
# Lugs represent 40mm family nominal envelope, not latch profile.
def band(side):
    a,b=(-7.85,-4.25) if side=='L' else (44.25,47.85)
    lug=rounded(a,b,-3.41,28.81,-6.605,-3.395,0.8)
    stem=box(-12.0,-7.80,-0.4,25.8,-5.85,-4.15) if side=='L' else box(47.80,52.0,-0.4,25.8,-5.85,-4.15)
    return fuse(lug,stem)
bl,br=band('L'),band('R')
# Coupon: independent rails with selectable mouth openings for actual strap fit verification.
# The strip coupon preserves full lug length; 3 pairs 1.8, 2.1, 2.4mm throats.
for throat in (1.8,2.1,2.4):
    lo,hi=rail_pair('L',throat,True)
    export(move(lo,9.35,6.8,7.65),f'coupon_{throat:.1f}_base')
    # cap flat orientation bottom at z0
    export(move(hi,9.35,6.8,5.0),f'coupon_{throat:.1f}_cap')

for sh,n in ((base,'base_tray'),(divider,'battery_divider'),(legacy_lid,'cover_legacy_header'),(low_lid,'cover_side_entry_header'),(rl,'rail_base_L'),(rr,'rail_base_R'),(cl,'rail_cap_L'),(cr,'rail_cap_R'),(antenna_sleeve,'antenna_sleeve_TPU'),(grommet,'coax_grommet_TPU')):export(sh,n)
export(compound([base,divider,legacy_lid,rl,rr,cl,cr,grommet]),"case_assembly_only",False)
# STEP assembled solids include actual historical PCB, battery and conceptual band model (not for fabrication)
if parts:
    w=STEPControl_Writer();w.Transfer(compound([base,divider,legacy_lid,rl,rr,cl,cr,battery]+parts),STEPControl_AsIs)
    (OUT/'internal_reference').mkdir(exist_ok=True); w.Write(str(OUT/'internal_reference'/'assembly_legacy_reference.step'))
# Band sample intentionally not exported as real Apple CAD; nominal envelopes used in figures only.
# Validation: exact-volume intersection per original component (board excluded from nominal supports), not visual overlap.
checks={}
for name,sh in [('base_tray',base),('divider',divider),('cover_legacy_header',legacy_lid),('cover_side_entry_header',low_lid),('rail_base_L',rl),('rail_base_R',rr),('rail_cap_L',cl),('rail_cap_R',cr),('battery',battery)]:
    bb=bbox(sh); checks[name]={'bbox_mm':[round(v,3) for v in bb],'volume_mm3':round(volume(sh),3),'valid':BRepCheck_Analyzer(sh).IsValid()}
    hits=[]
    for i,p in enumerate(parts):
        if overlaps(sh,p):
            v=intersect(sh,p)
            if v>1e-4:hits.append([i,round(v,5),[round(x,3) for x in bbox(p)]])
    checks[name]['legacy_component_overlap']=hits
checks['sleeve_valid']=BRepCheck_Analyzer(antenna_sleeve).IsValid()
checks['grommet_valid']=BRepCheck_Analyzer(grommet).IsValid()
checks['grommet_vs_cover_mm3']=round(intersect(grommet,legacy_lid),6)
# 8 mm manufacturer mated height plus 2.5 mm nominal lead bend allowance from PCB top.
plug_envelope=box(6.1,11.7,2.0,7.2,7.70,12.586)
checks['legacy_mated_JST_8plus3mm_envelope_vs_lid_mm3']=round(intersect(plug_envelope,legacy_lid),6)
checks['divider_vs_base_mm3']=round(intersect(divider,base),6)
checks['new_R1_component_bounds']={}
# 0603 replacement components modeled as bounding blocks, 2.2 x 1.3 mm including local land margin and up to 0.9 mm height.
# Actual old 3D geometry remains source for unchanged parts. R1 x=legacy x, legacy y=30-top-down y.
additions=[('R15',28.4,25.9),('R16',28.4,28.0),('R17',14.0,23.0),('C8',18.8,22.5),('C9',23.1,13.2),('C10',23.1,16.0),('C11',24.5,19.4),('Q1',3.2,22.2),('Q2',6.85,21.8),('R18',4.3,25.6),('R19',4.3,28.3)]
if args.board_data:
    d=json.loads(args.board_data.read_text('utf-8'));additions=[(c['ref'],c['x'],c['y']) for c in d['components'] if not c.get('old_ref')]
for ref,x,yd in additions:
    y=30-yd;half=1.65 if ref.startswith('Q') else 1.15;h=1.1 if ref.startswith('Q') else .9;p=box(x-half,x+half,y-half,y+half,1.586,1.586+h)
    checks['new_R1_component_bounds'][ref]={'bounds_mm':[round(n,3) for n in bbox(p)],'base_overlap_mm3':round(intersect(base,p),6),'lid_overlap_mm3':round(intersect(legacy_lid,p),6)}
checks['battery_vs_base_mm3']=round(intersect(battery,base),6)
checks['battery_vs_divider_mm3']=round(intersect(battery,divider),6)
checks['base_vs_lid_mm3']=round(intersect(base,legacy_lid),6)
checks['rail_caps_vs_bases_mm3']=[round(intersect(cl,rl),6),round(intersect(cr,rr),6)]
checks['removable_rail_vs_case_mm3']=[round(intersect(rl,base),6),round(intersect(rr,base),6),round(intersect(cl,base),6),round(intersect(cr,base),6)]
checks['nominal_lug_vs_rail_mm3']=[round(intersect(bl,base)+intersect(bl,rl)+intersect(bl,cl),6),round(intersect(br,base)+intersect(br,rr)+intersect(br,cr),6)]
checks['source_board_bounds_mm']=[round(v,3) for v in bbox(parts[0])] if parts else None
checks['reference_checked']=bool(parts)
(OUT/'geometry_checks.json').write_text(json.dumps(checks,indent=2),encoding='utf-8')
print(json.dumps(checks,indent=2))