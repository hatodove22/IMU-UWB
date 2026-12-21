import json,struct,collections
from pathlib import Path
import numpy as np
D=Path(__file__).parent
checks={}
for f in D.glob('*.stl'):
 b=f.read_bytes();n=struct.unpack_from('<I',b,80)[0]
 data=np.frombuffer(b,dtype=np.dtype([('n','<f4',(3,)),('p','<f4',(3,3)),('a','<u2')]),count=n,offset=84)['p']
 p=np.around(data*1e4).astype('int64')
 counts=collections.Counter()
 for tri in p:
  for i in range(3):counts[tuple(sorted([tuple(tri[i]),tuple(tri[(i+1)%3])]))]+=1
 bad=sum(v!=2 for v in counts.values())
 deg=int(np.sum(np.linalg.norm(np.cross(data[:,1]-data[:,0],data[:,2]-data[:,0]),axis=1)<1e-10))
 checks[f.name]={'triangles':n,'unmatched_edges_1e4mm':bad,'degenerate_triangles':deg}
print(checks)
(D/'stl_mesh_checks.json').write_text(json.dumps(checks,indent=2))