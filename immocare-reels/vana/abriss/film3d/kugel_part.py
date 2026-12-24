#@@@
# ================= pieces of the old shell: when do they come loose
SHZ=np.load(BD+"tex/shell.npz");CE=SHZ["CE"];RR=SHZ["RR"];NC=len(CE);rs=np.random.default_rng(31);TC,RI=ZT.loose(CE[:,0],CE[:,2],rs,NC);CID=np.load(BD+"tex/CID.npy");TC=np.maximum(TC,.0)
def tcross(x,z):return itau(float(TC[CID[min(615,max(0,int(z*1000))),min(499,max(0,int((x+.25)*1000)))]]))+.10        # film time at which the new wall appears there
TROOF=itau(float(TC[CID[600]].min()));T1=T2=T3=99.
# ================= new facade, waits behind the shell
tx=BD+"tex/";HN=np.load(tx+"HN.npy");OP=np.load(tx+"OP.npy");hh,ww=HN.shape;S=ww/500.;st=float(E("GRID",".5"));nx,ny=int(500/st)+1,int(615/st)+1
gx=np.linspace(-.25,.25,nx);gz=np.linspace(.615,0,ny)
def down(a,k=.42):a=cv2.GaussianBlur(a.astype(np.float32),(0,0),max(.3,st*S*k));mx,my=np.meshgrid(((gx+.25)*1000*S-.5).astype(np.float32),((.615-gz)*1000*S-.5).astype(np.float32));return cv2.remap(a,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
hn=down(HN);op=down(OP.astype(np.float32),.1)>.5;hn=np.where(op,-68.,hn);del HN,OP
CO=np.stack([np.broadcast_to(gx[None],(ny,nx)),-hn*.001,np.broadcast_to(gz[:,None],(ny,nx))],2).astype(np.float32);i=np.arange(ny*nx).reshape(ny,nx);q=np.stack([i[1:,:-1],i[1:,1:],i[:-1,1:],i[:-1,:-1]],2).reshape(-1,4)
_tc=cv2.GaussianBlur(cv2.resize(TC[CID].astype(np.float32),None,fx=4,fy=4,interpolation=cv2.INTER_NEAREST),(0,0),3.6);mx,my=np.meshgrid(((gx+.25)*4000-.5).astype(np.float32),(gz*4000-.5+2).astype(np.float32));tcv=cv2.remap(_tc,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).ravel()
TAU=[]
def taun(w):x=w.n("ShaderNodeValue");TAU.append(x);return x.outputs[0]
M,t,p,w=mat("facade");pos=w.pos();sx=w.n("ShaderNodeSeparateXYZ",{0:pos});px,pz=sx.outputs[0],sx.outputs[2];uv=w.n("ShaderNodeCombineXYZ",{0:w.m('MULTIPLY',w.m('ADD',px,.25),2.),1:w.m('DIVIDE',pz,.615)}).outputs[0]
mk=w.n("ShaderNodeSeparateColor",{0:w.img(tx+"M.png",uv)});opn=mk.outputs[1];cn_=w.img(tx+"NEW.png",uv,False);grain=w.n("ShaderNodeTexNoise",{0:pos,2:2600.,3:3.,4:.6}).outputs[0]
cn_=w.n('ShaderNodeHueSaturation',{0:.5,1:.92,2:1.02,4:cn_}).outputs[0];cn_=w.mix(1.,cn_,w.mix(w.rng(w.n('ShaderNodeTexNoise',{0:w.scl(pos,(1.,1.,.45)),2:22.,3:7.,4:.62}).outputs[0],.32,.70),(.86,.85,.84,1),(1.04,1.03,1.02,1)),'MULTIPLY');cn_=w.mix(opn,cn_,(.80,.78,.72,1));cn_=w.mix(1.,cn_,w.mix(grain,(.93,.93,.93,1),(1.05,1.05,1.05,1)),'MULTIPLY')
t.links.new(cn_,p.inputs[0]);p.inputs["Roughness"].default_value=.62;p.inputs["Specular IOR Level"].default_value=.35;t.links.new(w.n("ShaderNodeBump",{0:.55,1:1.,'Height':w.m('ADD',w.m('MULTIPLY',w.img(tx+"HN.png",uv),.028),w.m('MULTIPLY',grain,.00006))}).outputs[0],p.inputs["Normal"])
ta=taun(w);rv=w.m('GREATER_THAN',ta,w.at("tc",2));dr_=w.n("ShaderNodeVectorMath",{0:pos,1:(IMP[0],0,IMP[1])},operation='DISTANCE').outputs[1]
glow=w.m('MULTIPLY',w.rng(w.m('SUBTRACT',ta,w.m('DIVIDE',dr_,5.)),0.,.05),w.m('ADD',.35,w.m('DIVIDE',.02,w.m('ADD',dr_,.02))));hid=w.n("ShaderNodeEmission",{0:(1.,.42,.12,1),1:w.m('MULTIPLY',glow,float(E("GLOW",".42")))}).outputs[0];hid=w.n("ShaderNodeMixShader",{0:w.m('GREATER_THAN',pz,.5768),1:hid,2:w.n("ShaderNodeBsdfTransparent").outputs[0]}).outputs[0]
out_=next(x for x in t.nodes if x.type=='OUTPUT_MATERIAL');t.links.new(w.n("ShaderNodeMixShader",{0:rv,1:hid,2:p.outputs[0]}).outputs[0],out_.inputs[0]);M.cycles.emission_sampling='NONE';FAC=bulk("facade",CO.reshape(-1,3),q,M,True,dict(tc=tcv));del CO,hn
# ================= the shell itself
Mo_,t,p,w=mat("old");rp=w.at("rp",1);sd_=w.at("sd",2);sx=w.n("ShaderNodeSeparateXYZ",{0:rp});px,py,pz=sx.outputs;uv=w.n("ShaderNodeCombineXYZ",{0:w.m('MULTIPLY',w.m('ADD',px,.25),2.),1:w.m('DIVIDE',pz,.615)}).outputs[0];gr=w.n("ShaderNodeTexNoise",{0:rp,2:2600.,3:3.,4:.6}).outputs[0]
co_=w.mix(1.,w.img(tx+"OLD.png",uv,False),w.mix(gr,(.78,.78,.78,1),(1.2,1.2,1.2,1)),'MULTIPLY');uvb=w.n("ShaderNodeCombineXYZ",{0:w.m('MULTIPLY',w.m('ADD',px,py),12.8),1:w.m('MULTIPLY',w.m('ADD',pz,w.m('MULTIPLY',py,.7)),12.8)}).outputs[0]
bk_=w.mix(1.,w.img(D+"ph/brick_wall_006_Diff.jpg",uvb,False,'REPEAT'),(.72,.66,.62,1),'MULTIPLY');pl_=w.mix(gr,(.30,.285,.26,1),(.56,.54,.50,1));n5=w.n("ShaderNodeTexNoise",{0:rp,2:120.,3:5.}).outputs[0];lay=w.rng(w.m('ADD',py,w.m('MULTIPLY',n5,.0016)),-.0024,-.0019);bk_=w.mix(lay,pl_,bk_)                 # plaster in front, brick behind
t.links.new(w.mix(sd_,co_,bk_),p.inputs[0]);p.inputs["Roughness"].default_value=.88;p.inputs["Specular IOR Level"].default_value=.25;ro_=w.n("ShaderNodeSeparateColor",{0:w.img(tx+"M.png",uv)}).outputs[0];t.links.new(w.mix(sd_,ro_,(.9,.9,.9,1)),p.inputs["Roughness"])
hO=w.m('MULTIPLY',w.img(tx+"HO.png",uv),.028);hB=w.m('MULTIPLY',w.img(D+"ph/brick_wall_006_Disp.png",uvb,True,'REPEAT'),.0010);hx=w.m('ADD',w.m('MULTIPLY',hO,w.m('SUBTRACT',1.,sd_)),w.m('MULTIPLY',hB,sd_));hx=w.m('ADD',hx,w.m('MULTIPLY',gr,.0002));t.links.new(w.n("ShaderNodeBump",{0:.6,1:1.,'Height':hx}).outputs[0],p.inputs["Normal"])
SHO=[];_V,_T,_s,_o,_t=SHZ["V"],SHZ["T"],SHZ["sd"],SHZ["OF"],SHZ["TO"];OFFY=-.0015
if "shell" not in E("X",""):
    for c in range(NC):
        V=_V[_o[c]:_o[c+1]];o=bulk("sh",V-CE[c],_T[_t[c]:_t[c+1]],Mo_,False,dict(rp=V,sd=_s[_o[c]:_o[c+1]]));o.location=(CE[c][0],CE[c][1]+OFFY,CE[c][2]);SHO.append(o)
# ================= flight of the pieces: speeds are drawn until neither the lens nor the view of the window is hit
CT=np.arange(TI,8.0,.06);CP=np.array([ZT.cam(a)[0] for a in CT]);CU=np.array([tau(a) for a in CT]);vw=(CT>4.7)&(CT<6.25);WC=np.array([-.0417,-.002,.347])
DRAG=3.;GRV=1.7
def fly(c0,v0,tc,u):u=np.clip(np.asarray(u)-tc,0,None)[...,None];e=(1-np.exp(-DRAG*u))/DRAG;return c0+v0*e+np.array([0,0,-GRV])*(u-e)/DRAG
def safe(P,r):
    if (np.linalg.norm(P-CP,axis=1)<.022+r*1.2).any():return False
    a=CP[vw];d=WC-a;L=np.linalg.norm(d,axis=1,keepdims=True);d/=L;q=P[vw]-a;s_=np.clip((q*d).sum(1,keepdims=True),0,L);return not (np.linalg.norm(q-d*s_,axis=1)<r*1.1+.0075*s_[:,0]/.14+.002).any()
def draw(c0,tc,r,sp,rnd,spread=.75,up=.25):
    c0=np.asarray(c0,float)
    for k in range(60):
        d=np.array([c0[0]-IMP[0],0,c0[2]-IMP[1]]);d=d/(np.linalg.norm(d)+.006)*rnd.uniform(.2,1.)*spread;v0=sp*rnd.uniform(.45,1.1)*np.array([d[0]+rnd.normal(0,.22),-rnd.uniform(.35,1.05),d[2]+up*rnd.uniform(-.3,1.)+rnd.normal(0,.2)])
        if safe(fly(c0,v0,tc,CU),r):return v0
        if k>25:sp*=.93
    return v0*.3+np.array([.5,-.1,.3])*np.sign(c0[0]-IMP[0]+.001)
MV=[]                                                                                              # object, rest place, v0, t loose, spin axis*rate, radius, burst?
for c in range(NC):
    if not SHO:break
    b=TC[c]<ZT.TAUS;c0=np.array([CE[c][0],CE[c][1]+OFFY,CE[c][2]]);r=RR[c];r0=RI[c]
    if b:v0=draw(c0,TC[c],r,1.75*(1-.55*r0/.082)*min(1.2,(.0045/r)**.35),rs);wv=rs.normal(size=3)*min(13,.045/r)
    else:v0=np.array([rs.normal(0,.07)+.10*(c0[0]-IMP[0])/max(.05,r0),-rs.uniform(.10,.55)*min(1.4,(.012/r)**.5),rs.uniform(-.25,.12)]);wv=np.array([rs.uniform(-3.2,.6),rs.normal(0,1.1),rs.normal(0,1.2)])*min(2,.014/r)
    MV.append([SHO[c],c0,v0,float(TC[c]),wv,r,b,float(r0),rs.normal(size=3)*np.array([.0004,0,.0004])+np.array([0,-rs.uniform(.0002,.0016),0]),rs.normal(size=3)*.014])
# loose material: bricks, crumbs, splinters, glass
def lump(n,ab,rough,sd,sub=3):                                                                     # rounded box with chipped edges
    import bmesh
    r=np.random.default_rng(sd);bm=bmesh.new();bmesh.ops.create_cube(bm,size=1.);bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=2**sub-1,use_grid_fill=True);V=np.array([v.co for v in bm.verts]);F=[[v.index for v in f.verts] for f in bm.faces];bm.free();q=np.abs(V)*2;e=np.sort(q,1)[:,1];V=V*np.array(ab);kk=r.normal(size=(9,3))*2/np.mean(ab);ph=r.uniform(0,6,9);f=sum(np.sin(V@kk[j]+ph[j]) for j in range(9))/9;f2=sum(np.sin(V@kk[j]*3.1+ph[j]*2) for j in range(9))/9
    N=V/np.linalg.norm(V,axis=1,keepdims=True);V=V+N*(f*rough+f2*rough*.5)[:,None]*(.35+e[:,None]**3);V-=N*(np.clip(e-.86,0,1)*np.clip(f*2+.6,0,1)*np.mean(ab)*1.1)[:,None];return V,F
Mb_,t,p,w=mat("brk");ob=w.n("ShaderNodeTexCoord").outputs[3];rn=w.n("ShaderNodeObjectInfo").outputs[5];n1=w.n("ShaderNodeTexNoise",{0:ob,2:900.,3:5.,4:.65}).outputs[0];n2=w.n("ShaderNodeTexNoise",{0:ob,2:260.,3:4.}).outputs[0];c=w.mix(n1,(.16,.055,.032,1),(.42,.17,.10,1));c=w.mix(w.rng(n2,.50,.60),c,(.50,.47,.42,1));c=w.mix(1.,c,w.mix(rn,(.65,.62,.62,1),(1.15,1.1,1.05,1)),'MULTIPLY');t.links.new(c,p.inputs[0]);p.inputs["Roughness"].default_value=.9;t.links.new(w.n("ShaderNodeBump",{0:.8,1:.0004,'Height':n1}).outputs[0],p.inputs["Normal"])
Mc_,t,p,w=mat("crumb");ob=w.n("ShaderNodeTexCoord").outputs[3];rn=w.n("ShaderNodeObjectInfo").outputs[5];n1=w.n("ShaderNodeTexNoise",{0:ob,2:1500.,3:5.,4:.65}).outputs[0];c=w.mix(rn,(.30,.27,.23,1),(.62,.60,.56,1));c=w.mix(w.m('GREATER_THAN',w.m('FRACT',w.m('MULTIPLY',rn,7.31)),.72),c,(.30,.12,.07,1));t.links.new(w.mix(1.,c,w.mix(n1,(.6,.6,.6,1),(1.25,1.25,1.25,1)),'MULTIPLY'),p.inputs[0]);p.inputs["Roughness"].default_value=.92;t.links.new(w.n("ShaderNodeBump",{0:.8,1:.0003,'Height':n1}).outputs[0],p.inputs["Normal"])
Mw_,t,p,w=mat("plank");ob=w.n("ShaderNodeTexCoord").outputs[3];t.links.new(w.mix(w.n("ShaderNodeTexNoise",{0:w.scl(ob,(1.,1.,.08)),2:1800.,3:5.,4:.7}).outputs[0],(.07,.055,.042,1),(.40,.34,.27,1)),p.inputs[0]);p.inputs["Roughness"].default_value=.85
Mgl=bpy.data.materials.new("shard");Mgl.use_nodes=True;t=Mgl.node_tree;t.nodes.clear();w=G(t);fr=w.m('ADD',.10,w.m('MULTIPLY',w.n("ShaderNodeFresnel",{0:1.6}).outputs[0],1.4));t.links.new(w.n("ShaderNodeMixShader",{0:fr,1:w.n("ShaderNodeBsdfTransparent",{0:(.72,.82,.80,1)}).outputs[0],2:w.n("ShaderNodeBsdfGlossy",{0:(1,1,1,1),1:.03}).outputs[0]}).outputs[0],w.n("ShaderNodeOutputMaterial").inputs[0])
if "loose" not in E("X",""):
    def meshes(nm,L,M):
        R_=[]
        for V,F in L:o=bulk(nm,V,np.array(F),M,False);R_.append(o.data);bpy.data.objects.remove(o)
        return R_
    BRK=meshes("brick",[lump(0,(.0060*f_,.0029,.0018),.00016,40+i) for i,f_ in enumerate((1,1,.62,1,.45,.8))],Mb_);CRU=meshes("crumb",[lump(0,(.0016,.0011,.0013),.00030,60+i,2) for i in range(8)],Mc_)
    PLK=[];GLS=[]
    for i in range(7):
        W_,L_=rs.uniform(.0014,.0026),rs.uniform(.008,.022);n=9;top=[(-W_/2+W_*j/(n-1),0,L_/2+rs.uniform(-.0012,.0022)) for j in range(n)];bo=[(-W_/2+W_*j/(n-1),0,-L_/2-rs.uniform(-.0012,.0022)) for j in range(n)];V=[(x,-.0003,z) for x,_,z in bo+top]+[(x,.0003,z) for x,_,z in bo+top];F=[(j,j+1,n+j+1,n+j) for j in range(n-1)]+[(2*n+n+j,2*n+n+j+1,2*n+j+1,2*n+j) for j in range(n-1)]+[(n+j,n+j+1,3*n+j+1,3*n+j) for j in range(n-1)]+[(2*n+j,2*n+j+1,j+1,j) for j in range(n-1)]+[(0,n,3*n,2*n),(n-1,3*n-1,4*n-1,2*n-1)];PLK.append((np.array(V),F))
    PLK=meshes("plank",PLK,Mw_)
    for i in range(9):
        k=int(rs.integers(3,6));a=np.sort(rs.uniform(0,6.28,k));r_=rs.uniform(.0012,.0052);V=np.array([(r_*math.cos(b)*rs.uniform(.5,1),0,r_*math.sin(b)*rs.uniform(.5,1.3)) for b in a]);me=bpy.data.meshes.new("gls");me.from_pydata([(x,-.00008,z) for x,_,z in V]+[(x,.00008,z) for x,_,z in V],[],[tuple(range(k)),tuple(range(2*k-1,k-1,-1))]+[(j,(j+1)%k,k+(j+1)%k,k+j) for j in range(k)]);me.materials.append(Mgl);GLS.append(me)
    NCR=int(E("NCR","900"))
    for L_,n,sp,rad,spn in((BRK,64,1.45,.0035,7.),(CRU,NCR,2.0,.0010,16.),(PLK,30,1.7,.017,8.),(GLS,150,2.0,.004,12.)):
        for i in range(n):
            if L_ is GLS and i%3==0:c0=np.array([-.0417+rs.uniform(-.013,.013),-.006,rs.uniform(.320,.370)]);tc=.012+.01*rs.random();s_=.95                    # from the lamp-lit window
            elif L_ in(GLS,PLK):c0=np.array([.0417+rs.uniform(-.015,.015),-.007,rs.uniform(.318,.372)]);tc=.004*rs.random();s_=1.
            else:a=rs.uniform(0,6.28);q=.070*math.sqrt(rs.random());c0=np.array([IMP[0]+q*math.cos(a),-.007,IMP[1]+q*math.sin(a)]);tc=q/6;s_=1.
            sz=1. if L_ in(BRK,) else float(np.clip(rs.lognormal(0,.45),.4,2.6)) if L_ is CRU else rs.uniform(.6,1.2);v0=draw(c0,tc,rad*sz,sp*s_*(rs.uniform(.25,1.15)),rs,.8,.35);o=bpy.data.objects.new("deb",L_[i%len(L_)]);col.objects.link(o);o.scale=(sz,)*3;o["e0"]=[float(a) for a in rs.uniform(-3,3,3)];MV.append([o,c0,v0,tc,rs.normal(size=3)*spn*.45,rad*sz,True,0.,None,None])
def flykeys(t0,f,mb):
    q0=tau(t0)
    for m in MV:
        o,c0,v0,tc,wv,r,b,r0,jt,jr=m;o.animation_data_clear();loose_=q0>tc-.03;u=q0-tc
        if jt is None:
            o.hide_render=u<0 or u>1.6
            if o.hide_render:continue
        else:
            hid_=u>(1.5 if b else 1.05);o.hide_render=hid_
            if hid_:continue
            if q0<=-.05:
                if tuple(o.location)!=tuple(c0):o.location=c0;o.rotation_euler=(0,0,0)
                continue
        for k in((-.5,.5) if mb else (0,)):
            q=tau(t0+k/FPS);P=c0.copy();R_=np.zeros(3) if jt is None else np.zeros(3)
            if jt is not None:a=sm((q-r0/5.)/.025);P=P+jt*a*(1.+1.2*math.exp(-r0/.12));R_=jr*a*min(1.3,.012/r)
            if q>tc:P=fly(P,v0,tc,q);R_=R_+wv*(1-math.exp(-1.2*(q-tc)))/1.2
            if P[2]<.004:P[2]=.004
            o.location=P;e0=o.get("e0");o.rotation_euler=tuple(R_) if e0 is None else (R_[0]+e0[0],R_[1]+e0[1],R_[2]+e0[2])
            if mb:o.keyframe_insert("location",frame=f+k);o.keyframe_insert("rotation_euler",frame=f+k)
        if mb and o.animation_data and o.animation_data.action:lin(o)
def lin(o):
    a=o.animation_data.action
    try:fc=a.fcurves
    except AttributeError:fc=[c for l in a.layers for s_ in l.strips for cb in s_.channelbags for c in cb.fcurves]
    for c in fc:
        for k_ in c.keyframe_points:k_.interpolation='LINEAR'
# ================= the window where someone still lives
HEROSRC='''
HLT=[];LEAF=[]
def herowin(cx,z0,z1):
    global HLT
    w_=.030;x0,x1=cx-.0164,cx+.0164;z1=z1+.001;zt=z0+(z1-z0)*.70;e=.0014
    for a in[(x0,x0+e,z0,z1),(x1-e,x1,z0,z1),(x0,x1,z0-.0004,z0+e),(x0,x1,z1-e,z1+.0006)]:fw.box(a[0],a[1],Y0-.0004,Y0+.003,a[2],a[3])
    fw.box(x0,x1,Y0-.0012,Y0+.003,zt-.0010,zt+.0010);fw.box(cx-.0006,cx+.0006,Y0,Y0+.002,zt,z1);gl.box(x0+e,x1-e,Y0+.0016,Y0+.0017,zt,z1)
    for sd in(-1,1):
        h=bpy.data.objects.new("hinge",None);col.objects.link(h);h.location=(cx+sd*(.0164-e),Y0+.0028,0);L_=.0164-e;b=B();g2=B();s_=-sd;X_=lambda u:s_*u
        for a in[(0,.0016,z0+e,zt-.001),(L_-.0011,L_,z0+e,zt-.001),(.0016,L_-.0011,z0+e,z0+e+.0018),(.0016,L_-.0011,zt-.0026,zt-.001)]:u,v_=sorted((X_(a[0]),X_(a[1])));b.box(u,v_,-.0024,-.0002,a[2],a[3])
        u,v_=sorted((X_(.0012),X_(L_-.001)));g2.box(u,v_,-.0014,-.0013,z0+e,zt-.001);b.box(*sorted((X_(L_-.0009),X_(L_-.0003))),-.0032,-.0024,z0+.019,z0+.0225)
        for o in(b.obj("leaf",White),g2.obj("leafg",Mg)):o.parent=h
        LEAF.append((h,sd))
    interior(cx,w_,z0,z1,TL,-1,.056,.012,1.15)
    l=bpy.data.lights.new("lamp",'POINT');l.color=(1.,.62,.30);l.shadow_soft_size=.004;l.energy=0;o=bpy.data.objects.new("lamp",l);col.objects.link(o);o.location=(cx+.007,Y0+.012,z1-.006);HLT.append((l,.0065));l=bpy.data.lights.new("lamp2",'POINT');l.color=(1.,.66,.36);l.shadow_soft_size=.006;l.energy=0;o=bpy.data.objects.new("lamp2",l);col.objects.link(o);o.location=(cx-.009,Y0+.004,z0+.004);HLT.append((l,.0016))
'''
#@@@
# ================= ball, chain, wires over the street, barriers
Bm=bpy.data.materials.new("ball");Bm.use_nodes=True;t=Bm.node_tree;p=next(x for x in t.nodes if x.type=='BSDF_PRINCIPLED');w=G(t);ob=w.n("ShaderNodeTexCoord").outputs[3]
def bimg(f,k,nc):
    im=bpy.data.images.load(f,check_existing=True)
    if nc:im.colorspace_settings.name='Non-Color'
    x=w.n("ShaderNodeTexImage",{0:w.scl(ob,k)},image=im);x.projection='BOX';x.projection_blend=.25;return x.outputs[0]
T_1=BD+"ph/tx/";a=bimg(T_1+"rusty_metal_03_Diff.jpg",13.,False);b=bimg(T_1+"rusty_metal_02_Diff.jpg",11.,False);nn=w.n("ShaderNodeTexNoise",{0:ob,2:38.,3:7.,4:.62}).outputs[0];zz=w.n("ShaderNodeSeparateXYZ",{0:ob}).outputs[2]
scr=w.n("ShaderNodeTexNoise",{0:w.scl(ob,(40.,40.,700.)),2:1.,3:4.,4:.7}).outputs[0];scm=w.m('MULTIPLY',w.rng(scr,.60,.66),w.rng(nn,.42,.58));c=w.mix(w.rng(nn,.40,.62),w.mix(1.,a,(.62,.58,.56,1),'MULTIPLY'),w.mix(1.,b,(.42,.42,.44,1),'MULTIPLY'))
ab=w.m('ABSOLUTE',w.m('ADD',zz,.002));yel=w.m('MULTIPLY',w.m('LESS_THAN',ab,.0062),w.rng(w.n("ShaderNodeTexNoise",{0:ob,2:120.,3:7.,4:.7}).outputs[0],.60,.53));c=w.mix(yel,c,w.mix(nn,(.46,.24,.012,1),(.78,.46,.03,1)));c=w.mix(scm,c,(.62,.61,.60,1))
t.links.new(c,p.inputs[0]);t.links.new(w.m('MAXIMUM',scm,w.m('MULTIPLY',w.rng(nn,.40,.62),.55)),p.inputs["Metallic"]);t.links.new(w.rng(w.m('ADD',scm,w.m('MULTIPLY',nn,.35)),.1,1.1,.62,.28),p.inputs["Roughness"])
t.links.new(w.n("ShaderNodeBump",{0:.8,1:.0016,'Height':w.m('ADD',bimg(T_1+"rusty_metal_03_Disp.jpg",13.,True),w.m('MULTIPLY',nn,.8))}).outputs[0],p.inputs["Normal"])
BR=bpy.data.objects.new("ballroot",None);col.objects.link(BR);n1,n2=96,160;V=[];r=np.random.default_rng(3);dn=[(lambda d:d/np.linalg.norm(d))(r.normal(size=3)) for _ in range(26)];dr=r.uniform(.12,.34,26);dd=r.uniform(.0004,.0014,26)
U=[]
for i in range(n1+1):
    a=math.pi*i/n1
    for j in range(n2):b_=2*math.pi*j/n2;U.append((math.sin(a)*math.cos(b_),math.sin(a)*math.sin(b_),math.cos(a)))
U=np.array(U);rr_=np.full(len(U),RB);up_=U[:,2]
for d,a,h in zip(dn,dr,dd):q=np.arccos(np.clip(U@d,-1,1));rr_-=h*np.exp(-(q/a)**4)
rr_+=.0011*np.exp(-((up_+.33)/.018)**2)+.0009*np.exp(-((up_-.21)/.018)**2);VB=U*rr_[:,None];VB[:,2]+=.010*np.clip((up_-.80)/.2,0,1)**1.5                         # weld seams, neck
o=bulk("ball",VB,[(i*n2+j,(i+1)*n2+j,(i+1)*n2+(j+1)%n2,i*n2+(j+1)%n2) for i in range(n1) for j in range(n2)],Bm);o.parent=BR
def tor(R1,r1,ex,M,nm,n=28,m=12):
    V=[];F=[]
    for i in range(n):
        a=2*math.pi*i/n;cx_,cz_=R1*math.cos(a),R1*math.sin(a)+(ex if math.sin(a)>=0 else -ex)
        for j in range(m):b_=2*math.pi*j/m;V.append((cx_+r1*math.cos(b_)*math.cos(a),r1*math.sin(b_),cz_+r1*math.cos(b_)*math.sin(a)))
    F=[(i*m+j,((i+1)%n)*m+j,((i+1)%n)*m+(j+1)%m,i*m+(j+1)%m) for i in range(n) for j in range(m)];return bulk(nm,V,F,M)
Chm=plain("chain",(.115,.095,.080),.42,.85,0,.45,900.);k0=tor(.0080,.0024,.0010,Bm,"shackle");k0.parent=BR;k0.location=(0,0,RB+.0135);lk=tor(.0026,.00115,.0021,Chm,"link");lkm=lk.data;bpy.data.objects.remove(lk);LK=[]
for i in range(150):o=bpy.data.objects.new("link",lkm);col.objects.link(o);o.parent=BR;o.location=(0,0,RB+.0135+.0080+.0033+i*.0071);o.rotation_euler=(.10*math.sin(i*2.1),.08*math.sin(i*1.3),math.pi/2*(i%2)+.12*math.sin(i*1.7));LK.append(o)
WIR=[];Mwi=plain("wire",(.02,.02,.022),.5);Mdo_=plain("domel",(.07,.08,.085),.4,.6)
for y,z,s_ in((-1.74,.800,.030),(-1.50,.665,-.034),(-1.27,.560,.036),(-1.05,.475,-.030),(-.84,.400,.034),(-.64,.345,-.024)):
    n=40;V=[];F=[]
    for i in range(n):
        x=-1.2+2.4*i/(n-1);zz_=z-.040*(1-(x/1.2)**2)+.020
        for j in range(6):a=2*math.pi*j/6;V.append((x,y+.0007*math.cos(a),zz_+.0007*math.sin(a)))
    F=[(i*6+j,(i+1)*6+j,(i+1)*6+(j+1)%6,i*6+(j+1)%6) for i in range(n-1) for j in range(6)];WIR.append(bulk("wire",V,F,Mwi))
    m_=24;V=[];pr=[(.0012,.012),(.0022,.010),(.0030,.0075),(.0092,.0035),(.0118,.0),(.0112,-.0004),(.0030,.004)]
    for r_,h in pr:
        for j in range(m_):a=2*math.pi*j/m_;V.append((s_*2.6+r_*math.cos(a),y+r_*math.sin(a),z-.014+h))
    WIR.append(bulk("dome",V,[(i*m_+j,i*m_+(j+1)%m_,(i+1)*m_+(j+1)%m_,(i+1)*m_+j) for i in range(len(pr)-1) for j in range(m_)],Mdo_))
Mln_=bpy.data.materials.new("lane");Mln_.use_nodes=True;t=Mln_.node_tree;p=next(x for x in t.nodes if x.type=='BSDF_PRINCIPLED');w=G(t);n_=w.n("ShaderNodeTexNoise",{0:w.pos(),2:260.,3:7.,4:.7}).outputs[0];p.inputs[0].default_value=(.50,.50,.47,1);p.inputs["Roughness"].default_value=.7;t.links.new(w.rng(n_,.44,.56,.0,.85),p.inputs["Alpha"])
LN=B()
for i in range(22):y=-.42-i*.095;LN.add([(-.0045,y,.0012),(.0045,y,.0012),(.0045,y-.052,.0012),(-.0045,y-.052,.0012)],[(3,2,1,0)])
for sx_ in(-1,1):
    for i in range(44):y=-.42-i*.0475;LN.add([(sx_*.115-.003,y,.0012),(sx_*.115+.003,y,.0012),(sx_*.115+.003,y-.044,.0012),(sx_*.115-.003,y-.044,.0012)],[(3,2,1,0)])
LANE=LN.obj("lane",Mln_)
BAR=[]
def gl2f(n,L):
    with bpy.data.libraries.load(BD+f"ph/m/{n}.blend") as(a,c):c.objects=[x for x in a.objects]
    for loc,rz in L:e=dup(list(c.objects),loc,1/40,rz);BAR.append(e)
if not E("NOPROP"):gl2f("concrete_road_barrier",[((x,-.20+.006*math.sin(x*31),0),.05*math.sin(x*17)) for x in np.arange(-.26,.27,.0585)])
WND=[];Mlf_=plain("scrap",(.40,.37,.31),.8,0,.0002);Mlf2=plain("leafd",(.16,.10,.045),.8,0,.0002);r=np.random.default_rng(12)
for i in range(int(E("NWND","190"))):
    a,b=r.uniform(.0014,.0034),r.uniform(.0010,.0024);k=r.uniform(-.0008,.0008,4);o=bulk("scrap",[(-a,-b,k[0]),(0,-b*1.1,k[1]*.4),(a,-b*.7,k[1]),(-a,b*.8,k[2]),(0,b,0),(a,b,k[3])],[(0,1,4,3),(1,2,5,4)],Mlf2 if i%3 else Mlf_);y=-r.uniform(.12,2.1);cy_=.10+.9*abs(y)*.25;x=r.uniform(-1,1)*(.05+.22*abs(y+.1));WND.append((o,np.array([x,y,.335+.17*y*y+r.uniform(-.17,.15)]),r.uniform(.03,.14),r.uniform(0,6,4)))
def windkeys(t0,f,mb):
    for o,p,v,h in WND:
        o.hide_render=t0>TI+.02
        if o.hide_render:continue
        for k in((-.5,.5) if mb else (0,)):
            t=t0+k/FPS;q=t-1.4;o.location=p+np.array([v*q+.012*math.sin(t*2+h[0]),-.05*q,.014*math.sin(t*1.7+h[1])-.02*q]);o.rotation_euler=(h[0]+t*(2+h[1]),h[1]+t*(h[2]-1),h[3]+t*2)
            if mb:o.keyframe_insert("location",frame=f+k);o.keyframe_insert("rotation_euler",frame=f+k)
        if mb and o.animation_data and o.animation_data.action:lin(o)
# old window of the lit room: weathered frame that is blown out
OW=[]
def oldwin():
    cx=ax[2];z0,z1=.3172,.3722;Mo2=plain("oldfr",(.23,.205,.175),.85,0,0,.45,700.)
    P_=[(-.0155,-.0137,z0,z1),(.0137,.0155,z0,z1),(-.0137,.0137,z0,z0+.0018),(-.0137,.0137,z1-.0018,z1),(-.0009,.0009,z0+.0018,z1-.0018),(-.0137,-.0009,z0+.036,z0+.0382),(.0009,.0137,z0+.036,z0+.0382)]
    for x0,x1,a,b in P_:
        q=B();mx,mz=(x0+x1)/2,(a+b)/2;q.box(x0-mx,x1-mx,-.0009,.0009,a-mz,b-mz);o=q.obj("ofr",Mo2);c0=np.array([cx+mx,-.0035,mz]);r=.012;v0=draw(c0,.010,r*.6,.95,rs,.7,.2);MV.append([o,c0,v0,.010,rs.normal(size=3)*3.4,r,True,float(np.hypot(c0[0]-IMP[0],c0[2]-IMP[1])),np.zeros(3),np.zeros(3)]);o.location=c0
    Mdg=bpy.data.materials.new("dirty");Mdg.use_nodes=True;t=Mdg.node_tree;t.nodes.clear();w=G(t);n=w.n("ShaderNodeTexNoise",{0:w.pos(),2:90.,3:6.,4:.65}).outputs[0];df=w.n("ShaderNodeBsdfDiffuse",{0:(.30,.29,.26,1)}).outputs[0];tr=w.n("ShaderNodeBsdfTransparent",{0:(.86,.84,.78,1)}).outputs[0];gs=w.n("ShaderNodeBsdfGlossy",{0:(1,1,1,1),1:.06}).outputs[0];a=w.n("ShaderNodeMixShader",{0:w.rng(n,.40,.80,.10,.62),1:tr,2:df}).outputs[0];t.links.new(w.n("ShaderNodeMixShader",{0:.08,1:a,2:gs}).outputs[0],w.n("ShaderNodeOutputMaterial").inputs[0])
    q=B();q.add([(cx-.0137,-.0036,z0+.0018),(cx-.0009,-.0036,z0+.0018),(cx-.0009,-.0036,z0+.036),(cx-.0137,-.0036,z0+.036)],[(0,1,2,3)]);q.add([(cx+.0009,-.0036,z0+.0018),(cx+.0137,-.0036,z0+.0018),(cx+.0137,-.0036,z0+.022),(cx+.0082,-.0036,z0+.027),(cx+.0060,-.0036,z0+.0185),(cx+.0009,-.0036,z0+.024)],[(0,1,2,5),(2,3,4,5)] if False else [(0,1,4,5)]);q.add([(cx+.0060,-.0036,z0+.0185),(cx+.0137,-.0036,z0+.0018),(cx+.0137,-.0036,z0+.022),(cx+.0082,-.0036,z0+.027)],[(0,1,2,3)]);q.add([(cx-.0137,-.0036,z0+.0382),(cx+.0137,-.0036,z0+.0382),(cx+.0137,-.0036,z1-.0018),(cx-.0137,-.0036,z1-.0018)],[(0,1,2,3)]);OW.append(q.obj("dirtyglass",Mdg))
oldwin()
with bpy.data.libraries.load(BD+"ph/pe/H2.blend") as(a,c):c.objects=["H2"]
GM=c.objects[0];col.objects.link(GM);GP={k:np.load(BD+f"ph/pe/H2_{k}.npy") for k in("gz","op","ob","bl","wa","wb")};GM.scale=(1.15/40,)*3
GP["bl"]=GP["bl"]*.80+GP["op"]*.20;GP["b0"]=GP["ob"]*.6+GP["gz"]*.4
def gran(t):                                                                                      # steps to the window, looks at the ball, opens, blows the dust away, waves
    K=[(0,"gz"),(8.10,"gz"),(8.50,"op"),(8.70,"op"),(9.05,"b0"),(9.22,"bl"),(9.70,"bl"),(10.0,"op"),(10.25,"wa")];i=max(j for j,k in enumerate(K) if k[0]<=t)
    if i<len(K)-1:q=sm((t-K[i][0])/(K[i+1][0]-K[i][0]));P=GP[K[i][1]]*(1-q)+GP[K[i+1][1]]*q
    else:q=.5-.5*math.cos((t-K[-1][0])*6.5);P=GP["wa"]*(1-q)+GP["wb"]*q
    GM.data.vertices.foreach_set("co",P.ravel());GM.data.update();GM.hide_render=t<TL+.16
    st_=sm((t-TL-.15)/.75);y=.0245*(1-st_)+.0165*st_-.0042*sm((t-8.45)/.45);GM.location=(ax[2]+.011*(1-st_)-.001+.0004*math.sin(t*1.9),y,FL[2]+.0045-.0040*sm((t-7.2)/.6));GM.rotation_euler=(0,0,.75*(1-st_)+.10+.05*math.sin(t*1.3))
    q=sm((t-8.10)/.42)
    for h,sd in LEAF:h.rotation_euler=(0,0,-sd*math.radians(98)*q*(1. if sd>0 else .96))
def room():                                                                                        # her room: cupboard, books, vase, pictures, armchair, a plant on the sill
    cx=ax[2];za=FL[2]+.0062;yb=Y0+.0555;K=1/40;R=[]
    def put_(n,loc,k=1.,rz=0.,D_="/tmp/claude-0/s/744028979632/scratchpad/kom/"):
        with bpy.data.libraries.load(D_+f"ph/m/{n}.blend") as(a,c):c.objects=list(a.objects)
        R.append(dup([o for o in c.objects if o],loc,K*k,rz))
    put_("painted_wooden_cabinet",(cx+.0115,yb-.0075,za));put_("ceramic_vase_01",(cx+.0060,yb-.0075,za+.0295));put_("book_encyclopedia_set_01",(cx+.0120,yb-.0070,za+.0295),.8)
    put_("fancy_picture_frame_02",(cx-.0135,yb,za+.0375),.95);put_("hanging_picture_frame_01",(cx+.0125,yb,za+.0455),.62);put_("modern_arm_chair_01",(cx-.0155,yb-.017,za),1.,.5)
    put_("potted_plant_04",(cx+.0112,-.0050,.3172),PLK_)
    return R
PLK_=float(E("PLK","1.35"))
HR=room() if not E("NOPROP") else []
#@@@
# ================= camera
def savez(fn):                                                                                     # depth for the dust, half size, 16 bit
    if E("EXRZ","1")!="1":return
    import OpenEXR
    ims=s.render.image_settings;kk=(ims.file_format,ims.color_depth,ims.compression);tm=fn+".exr"
    try:ims.media_type='MULTI_LAYER_IMAGE'
    except AttributeError:pass
    ims.file_format='OPEN_EXR_MULTILAYER';ims.color_depth='32';bpy.data.images['Render Result'].save_render(tm,scene=s)
    try:ims.media_type='IMAGE'
    except AttributeError:pass
    ims.file_format=kk[0];ims.color_depth=kk[1];ims.compression=kk[2]
    with OpenEXR.File(tm,separate_channels=True) as x:
        ch=x.parts[0].channels if len(x.parts)==1 else {k:v for q in x.parts for k,v in q.channels.items()};k=[c for c in ch if "Depth" in c or c.endswith(".Z") and "Combined" not in c];z=ch[k[0]].pixels
    os.remove(tm);z=np.clip(np.array(z,np.float32),0,60);z=z[:z.shape[0]//2*2,:z.shape[1]//2*2];z=np.median(np.stack([z[0::2,0::2],z[1::2,0::2],z[0::2,1::2],z[1::2,1::2]]),0);np.save(fn,z.astype(np.float16))
nz_=ZT.nz_;cam=lambda t:(lambda r:(Vector(r[0]),Vector(r[1]),r[2],r[3]))(ZT.cam(t))
cd=bpy.data.cameras.new("cam");C=bpy.data.objects.new("cam",cd);col.objects.link(C);s.camera=C;cd.clip_start=.008;cd.lens=45;cd.sensor_width=36;C.rotation_mode='QUATERNION';cd.dof.use_dof=True;QL=[None]
BLT=bpy.data.lights.new('balllamp','SPOT');BLT.color=(1.,.72,.42);BLT.spot_size=.62;BLT.spot_blend=.8;BLT.shadow_soft_size=.012;BLT.energy=0;_o=bpy.data.objects.new('balllamp',BLT);col.objects.link(_o);_o.location=(.02,-.47,.30);_o.rotation_euler=(Vector((.168,-.262,.03))-Vector((.02,-.47,.30))).to_track_quat('-Z','Y').to_euler()
def key(f):
    t0=f/FPS;mb=s.render.use_motion_blur;P=[];[o.animation_data_clear() for o in[C,BR]+[b[0] for b in BAL]+[a[0] for a in AWN]+[a[0] for a in WND]];cd.animation_data_clear()
    for k in(-.5,0,.5):
        t=t0+k/FPS;p,tg,l,ro=cam(t);q=(tg-p).to_track_quat('-Z','Y')@Quaternion((0,0,1),math.radians(ro));q=q if not P or q.dot(P[0])>0 else -q;P.append(q);fr=f+k;C.location=p;C.rotation_quaternion=q;C.keyframe_insert("location",frame=fr);C.keyframe_insert("rotation_quaternion",frame=fr)
        b,a=ball(t);BR.location=b;BR.rotation_euler=(-a,.03*math.sin(t*1.7),.5*math.sin(t*.55)+.4)
        if t0>9.2:BR.location=(.168,-.262,.0290);BR.rotation_euler=(.52,.34,.85)                   # the ball has given up, it lies in the street
        BR.keyframe_insert("location",frame=fr);BR.keyframe_insert("rotation_euler",frame=fr)
        for e,tb_,_p in BAL:v=bscale(t,tb_);e.scale=(.6+.4*min(1,v),v,.75+.25*min(1,v));e.keyframe_insert("scale",frame=fr)
        for o,ta in AWN:v=bscale(t,ta);o.scale=(1,v,.3+.7*v);o.keyframe_insert("scale",frame=fr)
    cd.lens=cam(t0)[2]
    for e,tb_,pp_ in BAL:
        h=t0<tb_
        for o in e.children:o.hide_render=h
        for i,o in enumerate(pp_):q=sm((t0-tb_-.30-.18*i)/.55);o.hide_render=q<=0;y0=o.get("y0",o.location.y);o["y0"]=y0;o.location.y=y0+(1-q)*.017;b0=o.get("b0",o.rotation_euler.z);o["b0"]=b0;o.rotation_euler.z=b0+.10*math.sin(t0*2.3+i*2+e.location.z*30)
    for o,ta in AWN:o.hide_render=t0<ta
    for e,ta in LATE:
        e.scale=(1/40,)*3
        for o in e.children:o.hide_render=t0<8.6
    far=t0>9.2
    for o in LK:o.hide_render=far
    for o in WIR:o.hide_render=t0>3.2
    for e in BAR:
        for o in e.children:o.hide_render=t0>8.4
    for o in OW:o.hide_render=t0>=TI
    flykeys(t0,f,mb);windkeys(t0,f,mb);gran(t0);skey(t0-DT,f);light(t0)
    BLT.energy=float(E('BLE','4.'))*ZT.night(t0)
    for l,e in HLT:q=t0-TL;l.energy=e*(0 if q<0 else .5 if q<.05 else .1 if q<.12 else 1.)
    s.view_settings.exposure=float(E('EXP','0'))+float(E('EX0','.62'))*(1-gold(t0))+float(E('NX','.45'))*ZT.night(t0);[setattr(x.outputs[0],"default_value",t0) for x in TT];[setattr(x.outputs[0],"default_value",tau(t0)) for x in TAU]
    p,tg,l,_=cam(t0);near=sm((t0-3.5)/.5)*(1-sm((t0-6.4)/.8));cd.dof.use_dof=t0>3.45 and "dof" not in E("X","");cd.dof.focus_distance=(p-tg).length-.004;cd.dof.aperture_fstop=16+16*(1-near)
