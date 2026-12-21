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
parser=argparse.ArgumentParser(description='Generate improved IMU-UWB enclosure parts; source CAD not required for generation.')
parser.add_argument('--reference-step',type=Path,default=None,help='Optional original August 2025 assembly STEP for private mechanical validation only')
parser.add_argument('--board-data',type=Path,default=None,help='Optional board placement data; read additions for clearance tests')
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
# Local forward pocket for side-entry JST: plug is attached to PCB before board is lowered.
base=fuse(base,rounded(4.1,15.7,-7.0,-2.6,floor_z,seam_z,1.0))
base=cut(base,rounded(5.3,14.5,-5.6,0.3,floor_z+1.3,seam_z+.2,.6))
# Integrate the original, user-owned V13 rail shapes from GoosebumpsEdge Aurora.
# Old XY/Z frame converted using exactly the Aurora method; the channel profile is not scaled.
# Target centre y=15; inner rail x=-3.1 (L) and 43.1 (R), ~0.4 overlap with case exterior.
railref=[]
for k in (-1,1):
    p=OUT/'reference'/f'rail_{k}.step'
    ss=load_step(p)
    raw=compound(ss)
    rail=move(rot(raw),17.9 if k==-1 else 22.1,15.0,-8.2)
    railref.append(rail)
railL,railR=railref
base_without_rails=base
base=refine(fuse(base,railL,railR))
# Channel preservation: compare added case material in the exact rail bounding-envelope void.
# Insertion opening checked separately outside the body; no material added to outer half of rail.
railvoid=[]
for rail in railref:
    b=bbox(rail);void=cut(box(b[0],b[3],b[1],b[4],b[2],b[5]),rail);railvoid.append(void)


# Lid low profile: 7.9 mm over board bottom, local raised protective JST/plug bay for original top-entry option.
# Header-mated plug cavity clearance chosen 11.4 mm, unverified; PCB colleague may use side-entry connector.
# The cover has a one-piece smooth top and narrow walls, not two nested pressure-bearing shells.
# The roof bay is separate gentle-height step with printable support-free geometry in lid-down orientation.

def build_lid(use_legacy=True):
    top=14.6 if use_legacy else 9.75
    lid=cut(fillet_level(rounded(body_x0,body_x1,body_y0,body_y1,seam_z,top,2.2),top,.65),rounded(-1.4,41.4,-1.1,35.4,seam_z-0.2,top-1.55,1.0))
    # Local plug pocket complementary to base. Retain a roof and open inside for assembled plug.
    lid=fuse(lid,rounded(4.1,15.7,-7.0,-2.6,seam_z,top,1.0))
    lid=cut(lid,rounded(5.3,14.5,-5.6,.3,seam_z-.1,top-1.55,.6))
    # posts extend upward inside cover, clearance holes from above. Same nylon hardware.
    lid=fuse(lid,*[cylinder(x,y,seam_z,top,1.70) for x,y in post_xy])
    lid=cut(lid,*[cylinder(x,y,seam_z-0.2,top+0.3,1.10) for x,y in post_xy])
    # Max plug envelope 14×7.4; notch into front top lip preserves access even with thicker overmould.
    lid=cut(lid,box(2.9,16.8,31.0,38,0.7,7.65),box(-4.0,0.5,1.7,7.9,1.1,4.9),box(-4.2,-.8,15.1,20.0,top-6.4,top-2.7),box(5.0,14.0,-2.05,3.0,1.1,4.1))
    # Four status LEDs: the true positions read from PCB source, lightpipes optional.
    for yy in (8.72,6.05,3.89,1.60):
        lid=cut(lid,cylinder(35.56,yy,top-1.65,top+0.2,0.85))
    # Lateral lightweight snap-in retaining pads near bare PCB edges; pins deliberately narrow.
    # top edges in actual assembly at 1.586; leave 0.22mm service clearance for adhesive TPU shim.
    lid=fuse(lid,box(-1.5,0.55,9,12,1.80,3.3),box(-1.5,0.55,21,24,1.8,3.3),box(39.45,41.5,3.0,5.0,1.8,3.3),box(39.45,41.5,17.6,20,1.8,3.3))
    # Surface cable exit: shallow landing plane, no recessed radiator that would trap water.
    # Four slender raised protective corners outside FPC projection are deliberately omitted:
    # adhesive is removable and a replaceable RF-transparent tape overcoat is recommended.
    return refine(lid)
legacy_lid=build_lid(True); low_lid=build_lid(False)
# 37.4x17.5 mm Seeed A-02 radiator on top CASE surface, oriented vertically toward front.
# Actual drawing: feed near centre of radiator and lead extends toward the nearer -Y end.
# 65+/-2 mm coax, nominal 1.13 mm, solder joint height <=1.8 mm.
# FPC max footprint 37.6 x17.7; position x0.65..18.35  y=-1.1..36.5.
# 0.2 nominal envelope thickness is illustrative (feed joint separately modeled).
fpc=box(.65,18.35,-1.5,36.1,9.75,9.95)
fpc_legacy=move(fpc,z=4.85)
battery=rounded(1.5,38.5,.5,20.8,-7.7,-1.9,.8)
# Cable protection, on the left outside wall. The nominal R=5 mm half-turn drops 4.3 mm
# and shifts +9.03 mm in Y, fitting above the original band rail (rail z<=0.4).
# Internal pocket is open toward the lid side, allowing cover to be installed after cable routing.
guard_outer=rounded(-10.2,-3.35,6.9,20.1,3.7,12.05,1.0)
guard_inner=rounded(-9.25,-2.7,7.8,19.5,4.5,11.35,.7)
grommet=refine(cut(guard_outer,guard_inner,box(-4.6,-3.0,7.8,10.5,9.6,12.0),box(-4.1,-3.0,15.1,20.0,3.4,7.2)))
# Adhesive wings on flat non-radiator lid margin; removable, no conductive tape.
grommet=refine(fuse(grommet,box(-4.0,-1.45,7.0,8.5,9.75,10.25),box(-4.0,-1.45,18.6,20.0,9.75,10.25)))
grommet_legacy=move(grommet,z=4.85)
for sh,n in ((base,'base_tray_v13_rails'),(divider,'battery_divider'),(low_lid,'cover_side_entry_FPC_top'),(legacy_lid,'cover_vertical_JST_FPC_top'),(grommet,'coax_side_guard_TPU'),(grommet_legacy,'coax_side_guard_vertical_TPU'),(railL,'reference_rail_L_positioned'),(railR,'reference_rail_R_positioned')):export(sh,n)
export(compound([base,divider,low_lid,grommet]),'case_assembly_only',False)
# Optional old vendor-model assembly remains private; side-entry candidate uses mated envelope below.
if parts:
    w=STEPControl_Writer();w.Transfer(compound([base,divider,legacy_lid,battery,fpc_legacy]+parts),STEPControl_AsIs)
    (OUT/'internal_reference').mkdir(exist_ok=True);w.Write(str(OUT/'internal_reference'/'assembly_reference.step'))
# Geometry tests:
def nsolids(shape):
    e=TopExp_Explorer(shape,TopAbs_SOLID); n=0
    while e.More():n+=1;e.Next()
    return n
checks={}
for name,sh in [('base',base),('divider',divider),('lid_side_entry',low_lid),('lid_vertical_JST',legacy_lid),('battery',battery),('grommet',grommet)]:
    hits=[]
    for i,p in enumerate(parts):
        if overlaps(sh,p):
            v=intersect(sh,p)
            if v>1e-4:hits.append([i,round(v,5)])
    checks[name]={'bbox_mm':[round(v,3) for v in bbox(sh)],'volume_mm3':round(volume(sh),3),'valid':BRepCheck_Analyzer(sh).IsValid(),'solid_count':nsolids(sh),'legacy_component_overlap':hits}
# Compare the exact V13 rail shape against the final fused body (missing material / added material in reference bounds)
checks['rail_void_filled_mm3']=[round(intersect(base_without_rails,v),6) for v in railvoid]
checks['rail_primary_channel_void_filled_mm3']=[]
checks['rail_primary_channel_bounds_mm']=[]
checks['rail_end_approach_obstruction_mm3']=[]
for v in railvoid:
    e=TopExp_Explorer(v,TopAbs_SOLID);vs=[]
    while e.More():vs.append(e.Current());e.Next()
    channel=max(vs,key=volume)
    checks['rail_primary_channel_void_filled_mm3'].append(round(intersect(base_without_rails,channel),6))
    checks['rail_primary_channel_bounds_mm'].append([round(n,3) for n in bbox(channel)])
    b=bbox(channel);ends=[box(b[0],b[3],b[1]-15,b[1],b[2],b[5]),box(b[0],b[3],b[4],b[4]+15,b[2],b[5])]
    checks['rail_end_approach_obstruction_mm3'].append([round(intersect(base,part)+intersect(low_lid,part)+intersect(grommet,part),6) for part in ends])
checks['rail_material_lost_mm3']=[round(volume(rail)-intersect(base,rail),6) for rail in railref]
checks['rail_outer_half_void_filled_mm3']=[]
for rail,v in zip(railref,railvoid):
    b=bbox(rail);mid=(b[0]+b[3])/2
    outer=box(b[0],mid,b[1],b[4],b[2],b[5]) if b[0]<0 else box(mid,b[3],b[1],b[4],b[2],b[5])
    checks['rail_outer_half_void_filled_mm3'].append(round(intersect(base_without_rails,cut(outer,rail)),6))
checks['base_vs_lid_mm3']=[round(intersect(base,l),6) for l in (low_lid,legacy_lid)]
checks['battery_vs_base_mm3']=round(intersect(battery,base),6)
checks['battery_vs_divider_mm3']=round(intersect(battery,divider),6)
checks['fpc_vs_lid_mm3']=[round(intersect(fpc,low_lid),6),round(intersect(fpc_legacy,legacy_lid),6)]
checks['grommet_vs_lid_mm3']=round(intersect(grommet,low_lid),6)
checks['grommet_vs_base_mm3']=round(intersect(grommet,base),6)
# USB plug design envelope (not actual supplied cable): width 13.0, 6.9-mm height, top z7.6.
usb=box(3.3,16.3,32.0,43.0,.7,7.6)
# Side-entry JST body and assumed mated plug envelope, use actual vendor body dimensions.
jst_body=box(5.829,13.729,.6,8.2,1.586,7.086)
jst_plug=box(7.0,12.6,-4.9,.7,1.586,7.086)
checks['vertical_JST_mated_envelope_vs_high_lid_mm3']=round(intersect(box(6.1,11.7,2.0,7.2,7.70,12.586),legacy_lid),6)
checks['side_JST_body_vs_case_mm3']=round(intersect(jst_body,base)+intersect(jst_body,low_lid),6)
checks['side_JST_plug_vs_case_mm3']=round(intersect(jst_plug,base)+intersect(jst_plug,low_lid),6)
checks['usb_nominal_plug_vs_lid_mm3']=[round(intersect(usb,l),6) for l in (low_lid,legacy_lid)]
checks['fpc_bounds']=list(bbox(fpc))
checks['battery_fpc_vertical_mm']=round(9.75-(-1.9),3)
checks['uwb_fpc_lateral_mm']=round(24.869-18.35,3)
checks['uwb_fpc_vertical_mm']=round(9.75-4.386,3)
checks['uwb_fpc_3d_closest_box_gap_mm']=round(math.hypot(checks['uwb_fpc_lateral_mm'],checks['uwb_fpc_vertical_mm']),3)
checks['R2_component_bounds']={}
if args.board_data:
    d=json.loads(args.board_data.read_text('utf-8'))
    for c in d['components']:
        if c.get('old_ref'):continue
        ref=c['ref'];x=c['x'];y=30-c['y'];half=1.65 if ref.startswith('Q') else 1.15;h=1.1 if ref.startswith('Q') else .9
        p=box(x-half,x+half,y-half,y+half,1.586,1.586+h)
        checks['R2_component_bounds'][ref]={'bounds_mm':list(bbox(p)),'base_overlap_mm3':round(intersect(base,p),6),'compact_lid_overlap_mm3':round(intersect(low_lid,p),6),'vertical_lid_overlap_mm3':round(intersect(legacy_lid,p),6)}
(OUT/'geometry_checks.json').write_text(json.dumps(checks,indent=2),encoding='utf-8')
print(json.dumps(checks,indent=2))