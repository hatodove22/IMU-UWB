from pathlib import Path
from OCP.STEPControl import STEPControl_Reader,STEPControl_Writer,STEPControl_AsIs
from OCP.TopoDS import TopoDS_Compound
from OCP.BRep import BRep_Builder
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_SOLID
p=Path(__file__).parent
b=BRep_Builder();s=TopoDS_Compound();b.MakeCompound(s)
for f in ('base_tray','battery_divider','cover_legacy_header','rail_base_L','rail_base_R','rail_cap_L','rail_cap_R','coax_grommet_TPU'):
 r=STEPControl_Reader();assert r.ReadFile(str(p/(f+'.step'))).value==1;r.TransferRoots();shape=r.OneShape();b.Add(s,shape)
 e=TopExp_Explorer(shape,TopAbs_SOLID);n=0
 while e.More():n+=1;e.Next()
 print(f,n)
w=STEPControl_Writer();w.Transfer(s,STEPControl_AsIs);w.Write(str(p/'case_assembly_only.step'))