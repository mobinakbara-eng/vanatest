"""Own forward kinematics + skinning for the man (numpy), so pose, IK and hair all share one source."""
import bpy,numpy as np,math
from mathutils import Matrix,Vector,Quaternion
class Man:
    def __init__(s):
        s.P={o["part"]:o for o in bpy.data.objects if o.get("part")};s.rig=s.P["rig"];s.b=s.P["body"]
        s.bones=list(s.rig.data.bones);s.idx={x.name:i for i,x in enumerate(s.bones)};s.par=[s.idx[x.parent.name] if x.parent else -1 for x in s.bones]
        s.rest=[x.matrix_local.copy() for x in s.bones];s.rinv=[m.inverted() for m in s.rest];s.head=[x.head_local.copy() for x in s.bones];s.tail=[x.tail_local.copy() for x in s.bones]
        me=s.b.data;n=len(me.vertices);K=me.shape_keys.key_blocks
        def g(k):a=np.empty(n*3);k.data.foreach_get("co",a);return a.reshape(-1,3)
        s.B=g(K[0]);s.keys={k.name:g(k)-s.B for k in K[1:]};W=np.zeros((n,len(s.bones)));gi={x.index:s.idx.get(x.name,-1) for x in s.b.vertex_groups}
        for v in me.vertices:
            for q in v.groups:
                i=gi.get(q.group,-1)
                if i>=0:W[v.index,i]=q.weight
        s.W=W/np.maximum(W.sum(1,keepdims=True),1e-9);s.reset()
    def reset(s): s.rot=[Quaternion() for _ in s.bones];s.loc=Vector((0,0,0));s.val={};s.M=None
    # rotation of a bone about an axis given in rest space (x: sideways, y: back, z: up); follows its parents
    def turn(s,n,ax,deg):
        i=s.idx[n];s.rot[i]=Quaternion(Vector(ax),math.radians(deg))@s.rot[i]
    def fk(s,upto=None):
        M=[None]*len(s.bones)
        for i in range(len(s.bones)):
            h=s.head[i];L=Matrix.Translation(h)@s.rot[i].to_matrix().to_4x4()@Matrix.Translation(-h)
            M[i]=(Matrix.Translation(s.loc) if s.par[i]<0 else M[s.par[i]])@L
        s.M=M;return M                     # M maps rest -> posed (armature space)
    def pos(s,n,tail=False):i=s.idx[n];return s.M[i]@(s.tail[i] if tail else s.head[i])
    def aim(s,n,frm,to,cur_to):           # rotate bone n so the point cur_to (posed) goes in direction of `to`
        i=s.idx[n];q=(cur_to-frm).rotation_difference(to-frm);pr=s.M[s.par[i]].to_quaternion();s.rot[i]=(pr.inverted()@q@pr)@s.rot[i];s.fk()
    def ik(s,up,lo,end,target,pole):
        s.fk();S=s.pos(up);E=s.pos(lo);H=s.pos(end);a=(E-S).length;b=(H-E).length;d=target-S;L=min(d.length,(a+b)*.9995);d.normalize();x=(a*a-b*b+L*L)/(2*L);y=math.sqrt(max(a*a-x*x,0));pv=(pole-S);pv=(pv-d*pv.dot(d)).normalized()
        s.aim(up,S,S+d*x+pv*y,E);E=s.pos(lo);s.aim(lo,E,S+d*L,s.pos(end))
    def orient(s,n,R):                    # absolute orientation: posed = R (3x3 rest->posed)
        i=s.idx[n];pr=s.M[s.par[i]].to_quaternion();s.rot[i]=pr.inverted()@R.to_quaternion();s.fk()
    def curl(s,side,f,degs):
        A=lambda n:s.head[s.idx[n+side]]
        nrm=(A("finger2-1.")-A("wrist.")).cross(A("finger5-1.")-A("wrist.")).normalized()*(1 if side=="L" else -1)
        for j,d in enumerate(degs):
            n=f"finger{f}-{j+1}.{side}";i=s.idx[n];dr=(s.tail[i]-s.head[i]).normalized();s.turn(n,dr.cross(nrm).normalized(),d)
    def apply(s):
        s.fk()
        for i,x in enumerate(s.bones):
            pb=s.rig.pose.bones[x.name];pb.rotation_mode='QUATERNION';r=s.rest[i].to_quaternion();pb.rotation_quaternion=r.inverted()@s.rot[i]@r
            if s.par[i]<0:pb.location=r.inverted()@s.loc
        K=s.b.data.shape_keys.key_blocks
        for k in K[1:]:k.value=s.val.get(k.name,0.)
    def verts(s):
        V=s.B.copy()
        for k,v in s.val.items():
            if v:V+=s.keys[k]*v
        T=np.array([np.array(m) for m in s.M]);T=np.einsum('vb,bij->vij',s.W,T);return np.einsum('vij,vj->vi',T[:,:3,:3],V)+T[:,:3,3]
class Hair:
    """strands stored in the frame of their root triangle; re-posed every frame, with wind"""
    def __init__(s,man,seed=3):
        s.man=man;s.rng=np.random.default_rng(seed);me=man.b.data;me.calc_loop_triangles();t=np.empty(len(me.loop_triangles)*3,int);me.loop_triangles.foreach_get("vertices",t);s.T=t.reshape(-1,3);s.sets=[]
        s.TOP=float(np.load("/tmp/claude-0/s/744028979632/scratchpad/cg/top.npy"))
        v=s.B0=man.B;s.fn=np.cross(v[s.T[:,1]]-v[s.T[:,0]],v[s.T[:,2]]-v[s.T[:,0]]);s.area=np.linalg.norm(s.fn,axis=1)/2;vn=np.zeros_like(v)
        for j in range(3):np.add.at(vn,s.T[:,j],s.fn)
        s.vn=vn/np.maximum(np.linalg.norm(vn,axis=1,keepdims=True),1e-12)
    def w(s,g):
        i=s.man.b.vertex_groups[g].index;w=np.zeros(len(s.B0))
        for v in s.man.b.data.vertices:
            for q in v.groups:
                if q.group==i:w[v.index]=q.weight
        return w
    def frame(s,V,T):
        a,b,c=V[T[:,0]],V[T[:,1]],V[T[:,2]];x=b-a;x/=np.linalg.norm(x,axis=1,keepdims=True)+1e-12;z=np.cross(b-a,c-a);z/=np.linalg.norm(z,axis=1,keepdims=True)+1e-12;return np.stack([x,np.cross(z,x),z],2)
    def add(s,name,group,N,L,K,rad,mat,grow,wind=0.,clump=()):
        w=s.w(group);p=s.area*w[s.T].mean(1);t=s.rng.choice(len(s.T),N,p=p/p.sum());r=s.rng.random((N,2));f=r.sum(1)>1;r[f]=1-r[f];bc=np.stack([1-r.sum(1),r[:,0],r[:,1]],1);T=s.T[t]
        root=np.einsum('nk,nkj->nj',bc,s.B0[T]);n=np.einsum('nk,nkj->nj',bc,s.vn[T]);n/=np.linalg.norm(n,axis=1,keepdims=True);ln=L*(1-.6*s.rng.random(N)**1.5)
        pts=grow(root,n,ln,K,s.rng)
        for cl,am in clump:                              # coarse and fine clumps, tips run together
            from scipy.spatial import cKDTree
            gi=s.rng.choice(N,cl,replace=False);k=cKDTree(root[gi]).query(root)[1];tt=np.linspace(0,1,K)[None,:,None];a=(am*s.rng.uniform(.2,1.,(N,1,1)))*tt**1.1;off=(pts-root[:,None]);go=off[gi][k];tgt=root[gi][k][:,None]+go*(ln/ln[gi][k])[:,None,None];pts=pts*(1-a)+tgt*a
        R=s.frame(s.B0,T);loc=np.einsum('nji,nkj->nki',R,pts-root[:,None])
        d=bpy.data.hair_curves.new(name);d.add_curves([K]*N);o=bpy.data.objects.new(name,d);bpy.context.scene.collection.objects.link(o);d.materials.append(bpy.data.materials[mat]);u=np.linspace(0,1,K)
        a=d.attributes.get("radius") or d.attributes.new("radius",'FLOAT','POINT');a.data.foreach_set("value",(rad*(s.rng.uniform(.7,1.2,N)[:,None])*(1-.75*u**2)[None]).ravel().astype(np.float32));s.sets.append((o,T,bc,loc,ln,u,wind,s.rng.random((N,4))))
    def update(s,time,V,mw):
        for o,T,bc,loc,ln,u,wind,ph in s.sets:
            R=s.frame(V,T);root=np.einsum('nk,nkj->nj',bc,V[T]);P=root[:,None]+np.einsum('nij,nkj->nki',R,loc)
            if wind:
                g=.55+.45*np.sin(time*2.1+root[:,0]*9+ph[:,0]*1.2)*np.sin(time*.83+1)+.22*np.sin(time*11+ph[:,1]*6.3);P+=(ln*wind*g)[:,None,None]*(u**1.6)[None,:,None]*np.array([.8,.45,.22])
                P+=(ln*.10*np.sin(time*14+ph[:,2]*6.3))[:,None,None]*(u**2)[None,:,None]*np.array([.2,.1,1])
            o.matrix_world=mw;d=o.data;d.attributes["position"].data.foreach_set("vector",P.astype(np.float32).ravel());d.update_tag()
def nz(v):return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def grow_scalp(TOP):
    C=np.array([0,-.045,TOP-.100])                        # skull centre
    def f(r,n,ln,K,g):
        N=len(r);P=[r-n*.001];cl=g.integers(0,max(1,N//34),N);cv=g.normal(0,1,(cl.max()+1,3))[cl];lift=g.random((N,1))**2
        side=np.abs(r[:,0:1])/.075;comb=np.concatenate([np.sign(r[:,0:1])*.12,np.full((N,1),.55),-.35-.55*side],1);w0=np.linalg.norm((r-C),axis=1,keepdims=True);d=nz(n*.8+comb*.25+.15*g.normal(0,1,(N,3)))
        for k in range(1,K):
            t=k/(K-1);en=nz(P[-1]-C);ct=comb-en*(comb*en).sum(1,keepdims=True);ct=nz(ct+np.array([0,0,-.25]))+en*(.10+.10*g.random((N,1)));d=nz(d*(1-.42*t)+ct*(.50+.30*t)+cv*(.14+.34*t)+g.normal(0,.09,(N,3))+np.array([0,0,-.10*t]));q=P[-1]+d*(ln/(K-1))[:,None]
            e=q-C;l=np.linalg.norm(e,axis=1,keepdims=True);mn=w0+.001+(.0015+.0085*lift)*t;q=np.where(l<mn,C+e*mn/l,q);P.append(q)
        return np.stack(P,1)
    return f
def grow_dir(a,b,spread):
    def f(r,n,ln,K,g):
        N=len(r);sx=np.sign(r[:,0:1]);dr=np.concatenate([sx*b[0],np.full((N,1),b[1]),np.full((N,1),b[2])],1);d0=nz(n*a+dr+g.normal(0,spread,(N,3)));P=[r-n*.0004]
        for k in range(1,K):d0=nz(d0+dr*.25/K);P.append(P[-1]+d0*(ln/(K-1))[:,None])
        return np.stack(P,1)
    return f
def make(man):
    h=Hair(man);h.add("hair","h_side",22000,.060,10,.00013,"hairwhite",grow_scalp(h.TOP),.16,((1100,.88),(260,.80),(70,.55)));h.add("fly","h_side",700,.075,12,.00006,"hairwhite",grow_scalp(h.TOP),.38);h.add("brow","h_brow",900,.015,5,.00008,"browhair",grow_dir(.55,(.75,-.1,.10),.35),.05);h.add("beard","h_beard",10000,.0026,3,.00005,"stubble",grow_dir(.7,(.1,-.1,-.8),.35));return h
