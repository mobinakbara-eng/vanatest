"""Ground with a real crack: two halves that slide apart, 7 m deep walls, blocks, stones. Metres; the man sits near the origin, the camera comes from -y."""
import bpy,numpy as np,math,glob,cv2
from numpy.random import default_rng
A="/tmp/claude-0/s/744028979632/scratchpad/cg/assets"
def vn(x,y,s,seed=0,o=4,g=.5):              # value noise, any resolution
    r=default_rng(seed).random((512,512));t=0;a=1;n=0
    for k in range(o):
        X=x*s+17.3*k;Y=y*s+5.1*k;i=np.floor(X).astype(int);j=np.floor(Y).astype(int);f=X-i;h=Y-j;f=f*f*(3-2*f);h=h*h*(3-2*h);q=lambda a_,b_:r[(i+a_)%512,(j+b_)%512]
        t=t+a*((q(0,0)*(1-f)+q(1,0)*f)*(1-h)+(q(0,1)*(1-f)+q(1,1)*f)*h);n+=a;a*=g;s*=2
    return t/n*2-1
def path(y):                                # centre line of the crack
    y=np.asarray(y,float);e=1/(1+np.exp(-(y+.95)/.20));base=1.36*e+.10*np.clip(y,0,60)-.0*y
    jag=(.30+.32*np.clip((-y-3)/6,0,1))*vn(y,y*0,.42,3,3)+.17*vn(y,y*0+9,2.3,4,3,.6);near=np.exp(-((y+.2)/1.1)**2);return base+jag*(1-.75*near)
def halfw(y):                               # full opening (half width) once it has split
    y=np.asarray(y,float);return .74+.14*vn(y,y*0+3,.35,7,2)+.014*np.clip(y,0,45)+.012*np.clip(-y-3,0,40)
def edge(y,s): return .11*vn(y,y*0+s*31+50,1.9,11+s,4,.62)+.07*(np.abs(vn(y,y*0+s*7,4.3,21+s,3,.65))*2-.6)+.03*vn(y,y*0+s*3,17.,22+s,2)
def axis(a,b,dense):                        # sample positions, fine near `dense`
    out=[a];
    while out[-1]<b:
        d=min(abs(out[-1]-c) for c in dense);out.append(out[-1]+np.clip(.028*(1+d*.55)**1.0,.028,3.))
    return np.array(out)
def height(x,y): return .16*vn(x,y,.10,31,3)*np.clip((np.hypot(x,y)-3)/8,0,1)+.028*vn(x,y,.8,32,3)*np.clip(np.hypot(x,y)/1.2-.35,0,1)+.012*vn(x,y,4.,33,4,.6)
class World:
    def __init__(s,ymin=-62,ymax=150):
        s.obs=[];c=bpy.context.scene.collection
        ys=np.concatenate([-np.geomspace(160,-ymin,40)[:-1],np.arange(ymin,-9,.075),np.arange(-9,5,.032)]);z=[5.]
        while z[-1]<ymax:z.append(z[-1]+max(.04,.012*(z[-1])))
        s.y=np.concatenate([ys,z]);u=[0.]
        while u[-1]<120:u.append(u[-1]+max(.020,.050*u[-1]) if u[-1]<8 else u[-1]*1.12)
        s.u=np.array(u);D=np.concatenate([[.0,.03,.07,.13,.21,.31],np.linspace(.45,7,26)]);s.D=D;s.mat=ground_mat();wm=wall_mat()
        for sd in(-1,1):
            Y,U=np.meshgrid(s.y,s.u,indexing='ij');nw=len(D)-1;YW,DW=np.meshgrid(s.y,D[1:][::-1],indexing='ij')
            n=len(s.y);K=nw+len(s.u);yy=np.concatenate([YW,Y],1);s.K=K
            me=bpy.data.meshes.new("g");F=np.arange(n*K).reshape(n,K);q=np.stack([F[:-1,:-1],F[1:,:-1],F[1:,1:],F[:-1,1:]],-1).reshape(-1,4);q=q if sd<0 else q[:,::-1]
            q=q[:,::-1] if False else q
            me.vertices.add(n*K);me.loops.add(len(q)*4);me.polygons.add(len(q));me.loops.foreach_set("vertex_index",q.ravel());me.polygons.foreach_set("loop_start",np.arange(len(q))*4)
            mi=np.tile(np.concatenate([np.ones(nw,int),np.zeros(len(s.u)-1,int)]),n-1);me.polygons.foreach_set("material_index",mi)
            me.materials.append(s.mat);me.materials.append(wm);me.update(calc_edges=True);me.polygons.foreach_set("use_smooth",np.ones(len(q),bool))
            o=bpy.data.objects.new("ground"+"LR"[sd>0],me);c.objects.link(o);x0=path(s.y)+sd*0+edge(s.y,1)*1.0     # both lips share one torn line, so closed = no gap
            X=x0[:,None]+sd*U;s.obs.append(dict(o=o,sd=sd,x0=x0,X=X,Y=Y,H=height(X,Y),YW=YW,DW=DW,nw=nw,
                W=.30*vn(YW,DW,.9,41+sd,5,.62)+.22*np.abs(vn(YW,DW*1.6,2.4,43+sd,4,.62))+.12*vn(YW*.35,DW*4.5,2.2,44+sd,4,.6)))
            # rest coordinates for the texture (so the soil moves with its half)
            ru=np.concatenate([np.stack([YW.ravel()*0,YW.ravel()*0],1).reshape(n,nw,2),np.stack([X,Y],-1)],1);ru[:,:nw,0]=YW;ru[:,:nw,1]=DW
            uv=me.uv_layers.new(name="UVMap");li=np.empty(len(me.loops),int);me.loops.foreach_get("vertex_index",li);uv.data.foreach_set("uv",ru.reshape(-1,2)[li].astype(np.float32).ravel())
        me=bpy.data.meshes.new("floor");me.from_pydata([(-30,-160,-6.4),(30,-160,-6.4),(30,150,-6.4),(-30,150,-6.4)],[],[(0,1,2,3)]);k=bpy.data.materials.new("dark");k.use_nodes=True;q=next(x for x in k.node_tree.nodes if x.type=='BSDF_PRINCIPLED');q.inputs[0].default_value=(.003,.014,.026,1);q.inputs["Roughness"].default_value=1.;q.inputs["Specular IOR Level"].default_value=0.;me.materials.append(k);c.objects.link(bpy.data.objects.new("floor",me))
    def open(s,front,soft=5.,amount=1.):
        """front: y up to which the earth has split; behind it the gap eases open over `soft` metres"""
        a=np.clip((front-s.y)/soft,0,1);a=1-(1-a)**2.2;a*=amount;w=halfw(s.y)*a;heave=.055*np.exp(-((s.y-front+.8)/1.1)**2)
        for q in s.obs:
            U=np.abs(q["X"]-q["x0"][:,None]);sh=q["sd"]*w[:,None]*np.exp(-U/26)
            lip=np.exp(-U/.55)*(.055*a[:,None]+heave[:,None]*(1+.6*vn(q["X"],q["Y"],1.4,55,2)))
            nz_=np.exp(-U/.25)*edge(s.y,q["sd"]+5)[:,None]*.5*a[:,None]*q["sd"]*q["sd"]
            G=np.stack([q["X"]+sh+nz_,q["Y"],q["H"]+lip-(.045+.05*vn(q['Y'],q['X']*0,3.1,71,3))[:]*a[:,None]*np.exp(-(U/.13)**2)+.05*a[:,None]*np.clip(vn(q['X'],q['Y'],6.5,72,4,.6)-.05,0,1)*np.exp(-U/.35)],-1);gx=G[:,0,:]
            dp=np.minimum(q["DW"],7)*np.clip(a*3,.0,1)[:,None];wx=gx[:,0][:,None]+q["sd"]*(q["W"]*np.clip(q["DW"]/.35,0,1)*np.clip(a*2,0,1)[:,None]-0)-q["sd"]*np.minimum(w[:,None]*.93,.10*q["DW"]*a[:,None])
            Wl=np.stack([wx,q["YW"],gx[:,2][:,None]-dp],-1);P=np.concatenate([Wl,G],1).reshape(-1,3).astype(np.float32);me=q["o"].data;me.vertices.foreach_set("co",P.ravel());me.update()
def nodes(name):
    M=bpy.data.materials.new(name);M.use_nodes=True;t=M.node_tree;p=next(x for x in t.nodes if x.type=='BSDF_PRINCIPLED');return M,t,p
class N:
    def __init__(s,t):s.t=t
    def __call__(s,k,inp=None,**kw):
        x=s.t.nodes.new(k)
        for a,c in kw.items():setattr(x,a,c)
        for a,c in (inp or {}).items():
            if isinstance(c,bpy.types.NodeSocket):s.t.links.new(c,x.inputs[a])
            else:x.inputs[a].default_value=c
        return x
    def tex(s,d,k,vec,nc=False):
        f=[x for x in sorted(glob.glob(f"{A}/{d}/textures/*{k}*"))];i=bpy.data.images.load(f[0],check_existing=True)
        if nc:i.colorspace_settings.name='Non-Color'
        return s("ShaderNodeTexImage",{0:vec},image=i).outputs[0]
    def m(s,op,a,b=0.,c=0.):return s("ShaderNodeMath",{0:a,1:b,2:c},operation=op).outputs[0]
    def mix(s,f,a,b,mode='MIX'):return s("ShaderNodeMix",{0:f,6:a,7:b},data_type='RGBA',blend_type=mode).outputs[2]
    def mp(s,v,sc,rot=0.,loc=(0,0,0)):return s("ShaderNodeMapping",{0:v,1:loc,2:(0,0,rot),3:(sc,sc,sc)}).outputs[0]
def ground_mat():
    M,t,p=nodes("ground");n=N(t);uv=n("ShaderNodeUVMap",uv_map="UVMap").outputs[0]
    a="mud_cracked_dry_03";b="dry_ground_01";c="brown_mud_dry";va=n.mp(uv,.42);vb=n.mp(uv,.23,.7);vc=n.mp(uv,.36,1.9)
    mk=n("ShaderNodeMapRange",{0:n("ShaderNodeTexNoise",{0:uv,2:.33,3:5.,4:.6}).outputs[0],1:.40,2:.60}).outputs[0];mk2=n("ShaderNodeMapRange",{0:n("ShaderNodeTexNoise",{0:n.mp(uv,1,0,(9,4,0)),2:.21,3:6.,4:.65}).outputs[0],1:.52,2:.68}).outputs[0]
    col=n.mix(mk2,n.mix(mk,n.mix(1.,n.tex(a,"diff",va),(.74,.72,.72,1),'MULTIPLY'),n.mix(1.,n.tex(b,"diff",vb),(1.45,1.22,1.0,1),'MULTIPLY')),n.mix(1.,n.tex(c,"diff",vc),(1.5,1.35,1.2,1),'MULTIPLY'))
    big=n("ShaderNodeTexNoise",{0:uv,2:.06,3:6.,4:.6}).outputs[0];col=n.mix(.55,col,n("ShaderNodeValToRGB",{0:big}).outputs[0],'SOFT_LIGHT');col=n.mix(1.,n("ShaderNodeHueSaturation",{0:.5,1:.78,2:1.,4:col}).outputs[0],(.70,.645,.585,1),'MULTIPLY');t.links.new(col,p.inputs[0])
    h=n.mix(mk2,n.mix(mk,n.tex(a,"disp",va,True),n.tex(b,"disp",vb,True)),n.tex(c,"disp",vc,True));t.links.new(n("ShaderNodeBump",{0:1.,1:.075,'Height':h}).outputs[0],p.inputs["Normal"]);p.inputs["Roughness"].default_value=.95;p.inputs["Specular IOR Level"].default_value=.15;return M
def wall_mat():
    M,t,p=nodes("wall");n=N(t);uv=n("ShaderNodeUVMap",uv_map="UVMap").outputs[0];va=n.mp(uv,.55);vb=n.mp(uv,.30,.4);z=n("ShaderNodeSeparateXYZ",{0:uv}).outputs[1]
    lay=n("ShaderNodeTexNoise",{0:n("ShaderNodeMapping",{0:uv,3:(.35,3.2,1)}).outputs[0],2:1.6,3:6.,4:.65}).outputs[0]
    col=n.mix(1.,n.mix(.5,n.tex("brown_mud_dry","diff",va),n.tex("dry_riverbed_rock","diff",vb)),(1.05,.86,.68,1),'MULTIPLY');col=n.mix(.75,col,n("ShaderNodeValToRGB",{0:lay}).outputs[0],'SOFT_LIGHT')
    dk=n("ShaderNodeMapRange",{0:z,1:.0,2:5.5,3:1.,4:.12}).outputs[0];col=n.mix(1.,col,n("ShaderNodeCombineColor",{0:dk,1:dk,2:dk}).outputs[0],'MULTIPLY');t.links.new(col,p.inputs[0])
    h=n.m('ADD',n.tex("dry_riverbed_rock","disp",vb,True),n.m('ADD',n.tex("brown_mud_dry","disp",va,True),n.m('MULTIPLY',lay,1.2)));t.links.new(n("ShaderNodeBump",{0:1.,1:.07,'Height':h}).outputs[0],p.inputs["Normal"]);p.inputs["Roughness"].default_value=.97;p.inputs["Specular IOR Level"].default_value=.1;return M
