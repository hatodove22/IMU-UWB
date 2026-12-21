from pathlib import Path
import os, math, json, numpy as np
from PIL import Image, ImageDraw, ImageFont
from OCP.STEPControl import STEPControl_Reader
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_FACE,TopAbs_SOLID,TopAbs_REVERSED
from OCP.TopoDS import TopoDS
from OCP.BRep import BRep_Tool
from OCP.TopLoc import TopLoc_Location
from OCP.gp import gp_Ax1,gp_Pnt,gp_Dir,gp_Trsf
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
OUT=Path(__file__).resolve().parent

def load(path,rotate=False):
    r=STEPControl_Reader();assert r.ReadFile(str(path)).value==1;r.TransferRoots();s=r.OneShape()
    if rotate:
        t=gp_Trsf();t.SetRotation(gp_Ax1(gp_Pnt(),gp_Dir(1,0,0)),math.pi/2);s=BRepBuilderAPI_Transform(s,t,True).Shape()
    e=TopExp_Explorer(s,TopAbs_SOLID);ss=[]
    while e.More():ss.append(TopoDS.Solid_s(e.Current()));e.Next()
    return ss

def mesh(sh,quality=.12):
    BRepMesh_IncrementalMesh(sh,quality,False,.25,True).Perform()
    e=TopExp_Explorer(sh,TopAbs_FACE); out=[]
    while e.More():
        face=TopoDS.Face_s(e.Current());loc=TopLoc_Location();tri=BRep_Tool.Triangulation_s(face,loc)
        if tri is not None:
            t=loc.Transformation();v=[]
            for i in range(1,tri.NbNodes()+1):
                p=tri.Node(i).Transformed(t);v.append([p.X(),p.Y(),p.Z()])
            v=np.array(v);idx=[]
            for i in range(1,tri.NbTriangles()+1):
                a,b,c=tri.Triangle(i).Get();idx.append((a-1,b-1,c-1) if face.Orientation()!=TopAbs_REVERSED else (a-1,c-1,b-1))
            if idx:out.append(v[np.array(idx)])
        e.Next()
    return np.concatenate(out,axis=0) if out else np.empty((0,3,3))

def block(x0,x1,y0,y1,z0,z1):return BRepPrimAPI_MakeBox(gp_Pnt(x0,y0,z0),x1-x0,y1-y0,z1-z0).Shape()

import argparse
parser=argparse.ArgumentParser();parser.add_argument('--board-data',type=Path,default=None);parser.add_argument('--reference-step',type=Path);args=parser.parse_args()
def getmesh(n):return np.concatenate([mesh(x) for x in load(OUT/(n+'.step'))],axis=0)
base=getmesh('base_tray_v13_rails');divider=getmesh('battery_divider');cover=getmesh('cover_side_entry_FPC_top');coverhigh=getmesh('cover_vertical_JST_FPC_top')
guard=getmesh('coax_side_guard_TPU');railL=getmesh('reference_rail_L_positioned');railR=getmesh('reference_rail_R_positioned')
bat=mesh(block(1.5,38.5,.5,20.8,-7.7,-1.9))
fpc=mesh(block(.65,18.35,-1.5,36.1,9.75,9.95))
# FPC outline at maximum supplier tolerance. Feed location inferred from drawing, direct measurement pending.
# Nominal cable path: external R5 turn, left cheek 3D R5 half-turn, inner planar R5 turn with descent near U.FL.
P=[]
def line(a,b,n=18):
    P.extend(np.linspace(a,b,n,endpoint=False))
def append_arc(points):P.extend(points)
line([8.0,21.5,10.60],[8.0,14.2,10.60])
ts=np.linspace(0,np.pi/2,40,endpoint=False)
append_arc([[3+5*np.cos(t),14.2-5*np.sin(t),10.60] for t in ts])
line([3,9.2,10.60],[-3.5,9.2,10.60])
ts=np.linspace(0,np.pi,65,endpoint=False)
shift=np.sqrt(100-4.3**2)
append_arc([[-3.5-5*np.sin(t),9.2+shift/2*(1-np.cos(t)),10.60-4.3/2*(1-np.cos(t))] for t in ts])
yend=9.2+shift;zend=10.60-4.3
line([-3.5,yend,zend],[.08,yend,zend])
ts=np.linspace(0,np.pi/2,40,endpoint=False)
append_arc([[.08+5*np.sin(t),yend-5*(1-np.cos(t)),zend] for t in ts])
line([5.08,yend-5,zend],[5.08,11.51,4.6],12);P.append([5.08,11.51,4.6]);P=np.array(P)
# This is a geometric routing illustration; remaining cable length is left as service slack, not a final bend qualification.
# 65+/-2 mm cable; minimum external curvature radius is 5 mm; actual connector tail bend to check.
length=float(np.linalg.norm(np.diff(P,axis=0),axis=1).sum());(OUT/'coax_route.json').write_text(json.dumps({'length_mm':length,'slack_nominal_mm':65-length,'external_radius_mm':5.0,'route_points_mm':P.tolist()},indent=2))
def tube(p,r=.565,n=16):
    rings=[];p=np.asarray(p)
    for i,c in enumerate(p):
        tangent=p[min(i+1,len(p)-1)]-p[max(i-1,0)];tangent/=np.linalg.norm(tangent);normal=np.cross(tangent,[0.,0.,1.]);normal/=np.linalg.norm(normal);b=np.cross(tangent,normal)
        rings.append([c+r*(normal*math.cos(a)+b*math.sin(a)) for a in np.linspace(0,2*np.pi,n,endpoint=False)])
    tri=[]
    for i in range(len(rings)-1):
        for j in range(n):
            k=(j+1)%n;tri.extend([(rings[i][j],rings[i+1][j],rings[i][k]),(rings[i][k],rings[i+1][j],rings[i+1][k])])
    return np.asarray(tri)
coax=tube(P)
feed=mesh(block(7.15,8.85,20.5,22.5,9.95,10.9))
COL_BASE=(52,66,78);COL_COVER=(224,229,233);COL_DIV=(212,164,78);COL_BAT=(105,168,193);COL_GUARD=(75,89,99);COL_FPC=(46,55,57);COL_CABLE=(215,140,66)
oldmesh=[]
if args.reference_step:
    old=load(args.reference_step,True)
    for i,s in enumerate(old[:204]):
        if 56<=i<=71:continue # original vertical JST, replaced by R2 envelope
        b=Bnd_Box();BRepBndLib.AddOptimal_s(s,b,False,False);a=b.Get()
        if any(a[j+3]-a[j]<.006 for j in range(3)):continue
        m=mesh(s)
        if i==0:c=(31,124,109)
        elif i==13:c=(146,155,161)
        elif i in (142,150,154):c=(173,181,190)
        elif i in (12,156):c=(54,55,64)
        elif i in range(7,11) or i in range(119,131):c=(211,196,117)
        else:c=(104,107,107)
        oldmesh.append((m,c))
# R2 actual connector dimensions from vendor data, provisional location until final layout.
data=json.loads(args.board_data.read_text('utf-8')) if args.board_data else {'components':[]};cn=next((c for c in data['components'] if c['ref']=='CN1'),None)
cx=cn['x'] if cn else 9.779;cy=30-(cn['y'] if cn and 'S2B' in cn.get('value','') else 25.0)
jst=mesh(block(cx-3.95,cx+3.95,cy-4.4,cy+4.2,1.586,7.086))
plug=mesh(block(cx-2.8,cx+2.8,cy-9.9,cy-4.3,1.586,6.5))
oldmesh.append((jst,(238,235,218)));oldmesh.append((plug,(231,224,205)))
for c in data['components']:
    if c.get('old_ref') or c['ref']=='CN1':continue
    x,y=c['x'],30-c['y'];isq=c['ref'].startswith('Q');w,h=(2.9,1.6) if isq else (1.6,.8);z=1.586+(1.1 if isq else .9)
    if c['rot']%180==90:w,h=h,w
    oldmesh.append((mesh(block(x-w/2,x+w/2,y-h/2,y+h/2,1.586,z)),(77,78,78) if isq else (173,154,119)))
def shifted(m,z=0,x=0,y=0):return m+np.array((x,y,z))
def render(items,filename,view=(1.2,1.4,1),size=(1700,1120),scale=None,center=None,margin=70):
    import vtk
    from vtk.util.numpy_support import numpy_to_vtk,numpy_to_vtkIdTypeArray
    r=vtk.vtkRenderer();r.SetBackground(0.975,0.980,0.987)
    render_window=vtk.vtkRenderWindow();render_window.SetOffScreenRendering(1);render_window.SetSize(*size);render_window.SetMultiSamples(8);render_window.AddRenderer(r)
    allv=np.concatenate([x[0] for x in items]);b=allv.reshape(-1,3);center=(b.min(0)+b.max(0))/2
    direction=np.array(view,dtype=float);direction/=np.linalg.norm(direction)
    right=np.cross(np.array([0.,0.,1.]),direction)
    if np.linalg.norm(right)<.001:right=np.array([1.,0.,0.])
    else:right/=np.linalg.norm(right)
    up=np.cross(direction,right);up/=np.linalg.norm(up)
    # Stable fit to projected geometry in the view's up/right frame.
    bb=b-center;h=np.ptp(bb@up);w=np.ptp(bb@right)
    camera=r.GetActiveCamera();camera.ParallelProjectionOn();camera.SetPosition(*(center+direction*250));camera.SetFocalPoint(*center);camera.SetViewUp(*up)
    camera.SetParallelScale(max(h/2,w/2*size[1]/size[0])*1.12);camera.SetClippingRange(1,1000)
    for m,color in items:
        if len(m)==0:continue
        verts=m.reshape(-1,3).astype(np.float32); cells=np.c_[np.full(len(m),3,np.int64),np.arange(len(verts),dtype=np.int64).reshape(-1,3)].ravel()
        points=vtk.vtkPoints();points.SetData(numpy_to_vtk(verts,deep=True)); polys=vtk.vtkCellArray();polys.SetCells(len(m),numpy_to_vtkIdTypeArray(cells,deep=True));p=vtk.vtkPolyData();p.SetPoints(points);p.SetPolys(polys)
        clean=vtk.vtkCleanPolyData();clean.SetInputData(p);clean.SetTolerance(0.00001)
        normals=vtk.vtkPolyDataNormals();normals.SetInputConnection(clean.GetOutputPort());normals.SetFeatureAngle(33);normals.SplittingOn();normals.ConsistencyOn();normals.AutoOrientNormalsOn();normals.ComputePointNormalsOn()
        mapper=vtk.vtkPolyDataMapper();mapper.SetInputConnection(normals.GetOutputPort());act=vtk.vtkActor();act.SetMapper(mapper);prop=act.GetProperty();prop.SetColor(*(np.array(color)/255));prop.SetAmbient(.25);prop.SetDiffuse(.76);prop.SetSpecular(.15);prop.SetSpecularPower(24);r.AddActor(act)
    r.RemoveAllLights()
    for pos,intensity in [(np.array([-150.,-180.,300.]),.83),(np.array([180.,120.,150.]),.42),(np.array([0.,0.,-100.]),.13)]:
        light=vtk.vtkLight();light.SetLightTypeToSceneLight();light.SetPosition(*pos);light.SetFocalPoint(*center);light.SetIntensity(intensity);r.AddLight(light)
    render_window.Render();capture=vtk.vtkWindowToImageFilter();capture.SetInput(render_window);capture.ReadFrontBufferOff();capture.Update();writer=vtk.vtkPNGWriter();writer.SetInputConnection(capture.GetOutputPort());writer.SetFileName(str(OUT/filename));writer.Write();render_window.Finalize()
    im=Image.open(OUT/filename); im.resize((size[0]//2,size[1]//2),Image.Resampling.LANCZOS).save(OUT/filename,optimize=True)
    print(filename,'rendered with VTK depth buffer')

shell=[(base,COL_BASE),(cover,COL_COVER),(guard,COL_GUARD)]
render(shell,'case_only.png',view=(-1.35,1.5,1.35),size=(1900,1350))
render(shell+[(fpc,COL_FPC),(feed,COL_FPC),(coax,COL_CABLE)],'FPC_case_hero.png',view=(-1.25,1.4,1.7),size=(2200,1500))
render([(base,COL_BASE),(cover,COL_COVER),(fpc,COL_FPC),(feed,COL_FPC),(coax,COL_CABLE)],'cable_guard_removed.png',view=(-1.5,.8,1.3),size=(1900,1350))
render(shell+[(fpc,COL_FPC),(coax,COL_CABLE)],'FPC_top.png',view=(0,0,1),size=(1800,1350))
if args.reference_step: render([(base,COL_BASE),(divider,COL_DIV),(bat,COL_BAT)]+oldmesh,'PCBA_open.png',view=(0,0,1),size=(1800,1400))
if args.reference_step: render([(base,COL_BASE),(shifted(bat,7),COL_BAT),(shifted(divider,14),COL_DIV)]+[(shifted(m,23),c) for m,c in oldmesh]+[(shifted(cover,40),COL_COVER),(shifted(fpc,40),COL_FPC),(shifted(guard,40,x=-7),COL_GUARD)],'assembly_exploded.png',view=(-1.3,1.4,.95),size=(1850,2200))
render([(railL,COL_BASE)],'V13_rail_reference.png',view=(-1,-1.4,.6),size=(1600,1100))
render([(base,COL_BASE)],'rail_integration.png',view=(-1.4,-1.6,.55),size=(1800,1300))
if args.reference_step: render([(base,COL_BASE),(cover,COL_COVER),(guard,COL_GUARD),(fpc,COL_FPC),(coax,COL_CABLE)]+oldmesh,'assembled_reference.png',view=(-1.35,1.5,1.35),size=(1800,1300))