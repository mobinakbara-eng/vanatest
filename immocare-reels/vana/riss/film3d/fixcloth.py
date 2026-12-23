"""fixcloth.py [write] : compares the simulated suit with the skinned suit; where the cloth has come off the body, falls back to the skinned one"""
import sys,os;CG="/tmp/claude-0/s/744028979632/scratchpad/cg";sys.path.insert(0,CG+"/src");import bpy
from perf import *
bpy.ops.wm.open_mainfile(filepath=CG+"/man2.blend");m=Man();nm=m.P["jacket"].name
with bpy.data.libraries.load(CG+"/cloth/suit.blend") as (a,c):c.objects=[nm]
j=[o for o in c.objects if o.type=='MESH'][0];n=len(j.data.vertices);R=np.empty(n*3);j.data.vertices.foreach_get("co",R);R=R.reshape(-1,3)
W=np.zeros((n,len(m.bones)));g={x.index:m.idx.get(x.name) for x in j.vertex_groups}
for v in j.data.vertices:
    for e in v.groups:
        k=g.get(e.group)
        if k is not None:W[v.index,k]+=e.weight
W/=np.maximum(W.sum(1,keepdims=True),1e-9);E=np.empty(len(j.data.edges)*2,int);j.data.edges.foreach_get("vertices",E);E=E.reshape(-1,2);deg=np.bincount(E.ravel(),minlength=n)[:,None].astype(float)
C=np.load(CG+"/cloth/verts.npy",mmap_mode='r');F=len(C);pants=R[:,2]<.955;wr="write" in sys.argv;OUT=np.zeros(C.shape,np.float32) if wr else None
lo=np.where(pants,.022,.075);hi=np.where(pants,.055,.14)
def sm(x,k):
    for _ in range(k):s=np.zeros_like(x);np.add.at(s,E[:,0],x[E[:,1]]);np.add.at(s,E[:,1],x[E[:,0]]);x=.5*x+.5*s/deg
    return x
for f in range(0,F,1 if wr else 24):
    act(m,f/24);T=np.array([np.array(x) for x in m.fk()]);T=np.einsum('vb,bij->vij',W,T);S=np.einsum('vij,vj->vi',T[:,:3,:3],R)+T[:,:3,3];D=np.asarray(C[f])-S;d=np.linalg.norm(D,axis=1)
    if f%24==0:print(f,"pants med %.3f p99 %.3f max %.3f bad %d | shirt med %.3f p99 %.3f max %.3f bad %d"%(np.median(d[pants]),np.percentile(d[pants],99),d[pants].max(),(d>hi)[pants].sum(),np.median(d[~pants]),np.percentile(d[~pants],99),d[~pants].max(),(d>hi)[~pants].sum()),flush=True)
    if wr:
        u=np.clip((hi-d)/(hi-lo),0,1);u=np.minimum(u,sm(u[:,None],6)[:,0]);OUT[f]=S+D*(u*u*(3-2*u))[:,None]
if wr:np.save(CG+"/cloth/fixed.npy",OUT)
