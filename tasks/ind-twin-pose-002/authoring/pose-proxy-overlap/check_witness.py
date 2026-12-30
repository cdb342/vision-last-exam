"""Independent, no VTK, direct float64 triangle-soup distance and winding check at the single GT witness.
Usage: python3 check_witness.py /path/to/tasks/ind-twin-pose-002
"""
from pathlib import Path
import json,sys
import numpy as np
root=Path(sys.argv[1])
header,body=(root/'environment/assets/part.ply').read_text().split('end_header',1)
n=int(header.split('element vertex ')[1].split()[0]);rows=body.strip().splitlines()
P=np.loadtxt(rows[:n])[:,:3];F=np.loadtxt(rows[n:],dtype=int)[:,1:]
def dot(a,b): return np.einsum('ij,ij->i',a,b)
def dist(Q,q):
    a,b,c=(Q[F]-q).transpose(1,0,2)
    ab=b-a;ac=c-a;n=np.cross(ab,ac); nn=dot(n,n)
    # Origin projection onto triangle plane. Barycentric by region tests; separate three finite edges.
    projection=(dot(a,n)/nn)[:,None]*n
    signs=[dot(np.cross(j-i,projection-i),n) for i,j in ((a,b),(b,c),(c,a))]
    plane=np.where(np.min(signs,axis=0)>=0,np.linalg.norm(projection,axis=1),np.inf)
    edges=[]
    for o,e in ((a,b-a),(b,c-b),(c,a-c)):
        h=np.clip(-dot(o,e)/dot(e,e),0,1);edges.append(np.linalg.norm(o+h[:,None]*e,axis=1))
    ds=np.minimum.reduce([plane]+edges)
    return float(ds.min())
def winding(Q,q):
    a,b,c=(Q[F]-q).transpose(1,0,2)
    aa,bb,cc=[np.linalg.norm(x,axis=1) for x in (a,b,c)]
    return float(np.arctan2(dot(a,np.cross(b,c)),aa*bb*cc+dot(a,b)*cc+dot(b,c)*aa+dot(c,a)*bb).sum()/(2*np.pi))
fixed=np.array([94.,-34.,866.])
e=[]
for T in json.loads((root/'tests/gt.json').read_text())['poses']:
    Q=P@np.array(T['R']).reshape(3,3).T+T['t']
    e.append({'distance_to_nearest_triangle_mm':dist(Q,fixed),'oriented_solid_angle_winding':winding(Q,fixed)})
from collections import Counter
_, vi=np.unique(P,axis=0,return_inverse=True)
top=vi[F]; directed=Counter((int(a),int(b)) for tri in top for a,b in zip(tri,np.roll(tri,-1)))
edges={tuple(sorted(edge)) for edge in directed}
assert all(a!=b and directed[a,b]==directed[b,a]==1 for a,b in edges)
assert all(abs(i['oriented_solid_angle_winding']-1)<1e-9 and i['distance_to_nearest_triangle_mm']>0 for i in e),e
print(json.dumps({'annotation_camera_point_mm':fixed.tolist(),'mesh_triangles':len(F),'paired_oppositely_oriented_edges':len(edges),'distances_and_windings':e,'meaning':'The rendered source-annotation meshes intersect. This does not establish physical interpenetration in the captured scene.'},indent=2))
