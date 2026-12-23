"""Frozen white plain with a real crevasse: glacial-blue walls, snow lips, slabs and blocks."""
from world import *
import world as W0
I="/tmp/claude-0/s/744028979632/scratchpad/ice"
def itex(n,a,k,vec,nc=True):
    i=bpy.data.images.load(f"{I}/{a}/{a}_2K-JPG_{k}.jpg",check_existing=True)
    if nc:i.colorspace_settings.name='Non-Color'
    return n("ShaderNodeTexImage",{0:vec},image=i).outputs[0]
def vfade(n,geo):return geo
def ground_mat():
    """snow crust over ice: wind-packed snow, blown-off windows of dark blue ice with white fractures inside"""
    M,t,p=nodes("ground");n=N(t);uv=n("ShaderNodeUVMap",uv_map="UVMap").outputs[0]
    ns=lambda v,sc,d=5.,r=.6,o=0:n("ShaderNodeTexNoise",{0:v,2:sc,3:d,4:r}).outputs[0];mr=lambda x,a,b,c=0.,d=1.:n("ShaderNodeMapRange",{0:x,1:a,2:b,3:c,4:d}).outputs[0]
    drift=n("ShaderNodeMapping",{0:uv,2:(0,0,.42),3:(.55,1.9,1)}).outputs[0]                      # wind direction stretches everything
    wind=ns(uv,.30,6.,.62);ice=mr(n.m('ADD',wind,n.m('MULTIPLY',n.m('SUBTRACT',ns(drift,1.6,6.,.65),.5),.38)),.565,.635)      # 0 snow .. 1 bare ice
    # ice colour with parallax-like inner fractures (same map sampled at two depths)
    va=n.mp(uv,.26);geo=n("ShaderNodeNewGeometry");view=n("ShaderNodeVectorMath",{0:geo.outputs[4],3:-.05},operation='SCALE').outputs[0];vb=n("ShaderNodeVectorMath",{0:va,1:view}).outputs[0]
    g=lambda c:n("ShaderNodeRGBToBW",{0:c}).outputs[0]
    f1=g(itex(n,"Ice004","Color",va));f2=g(itex(n,"Ice001","Color",vb));frac=n.m('MAXIMUM',mr(f1,.30,.85),n.m('MULTIPLY',mr(f2,.3,.9),.7))
    icec=n.mix(frac,(.035,.115,.165,1),(.58,.73,.80,1));haze=mr(ns(uv,2.2,5.),.35,.75);icec=n.mix(n.m('MULTIPLY',haze,.45),icec,(.40,.58,.68,1))
    sn=n.mix(.6,(.80,.82,.85,1),itex(n,"Snow010A","Color",n.mp(uv,.4),False));sn=n.mix(1.,sn,(.95,.96,.985,1),'MULTIPLY');big=mr(ns(uv,.09,5.),.3,.7);sn=n.mix(big,n.mix(1.,sn,(.86,.90,.96,1),'MULTIPLY'),sn)
    col=n.mix(ice,sn,icec);t.links.new(col,p.inputs[0])
    # relief: sastrugi + crust + grain, only faint on ice
    sas=ns(n("ShaderNodeMapping",{0:uv,2:(0,0,.42),3:(.5,2.6,1)}).outputs[0],1.1,7.,.6);h=n.m('ADD',n.m('MULTIPLY',itex(n,"Snow009A","Displacement",n.mp(uv,.45)),.8),n.m('ADD',n.m('MULTIPLY',itex(n,"Snow010A","Displacement",n.mp(uv,.17,.5)),1.),n.m('MULTIPLY',sas,1.7)))
    gr=ns(uv,260.,3.,.7);h=n.m('ADD',h,n.m('MULTIPLY',gr,.16));ih=n.m('ADD',n.m('MULTIPLY',itex(n,"Ice004","Displacement",va),.25),n.m('MULTIPLY',ns(uv,7.,4.),.15))
    hh=n.m('ADD',n.m('MULTIPLY',h,n.m('SUBTRACT',1.,ice)),n.m('MULTIPLY',ih,ice));hh=n.m('SUBTRACT',hh,n.m('MULTIPLY',ice,-.9))
    t.links.new(n("ShaderNodeBump",{0:1.,1:.060,'Height':hh}).outputs[0],p.inputs["Normal"])
    ro=n.m('ADD',n.m('MULTIPLY',n.m('SUBTRACT',1.,ice),.80),n.m('MULTIPLY',ice,n.m('ADD',.12,n.m('MULTIPLY',frac,.25))));t.links.new(ro,p.inputs["Roughness"]);p.inputs["IOR"].default_value=1.309
    p.inputs["Subsurface Radius"].default_value=(.45,.75,1.);p.inputs["Subsurface Scale"].default_value=.03;t.links.new(n.m('MULTIPLY',n.m('SUBTRACT',1.,ice),.0),p.inputs["Subsurface Weight"]);return M
def wall_mat():
    """crevasse wall: snow band on top, layered firn, then clear blue ice that glows where daylight gets in"""
    M,t,p=nodes("wall");n=N(t);uv=n("ShaderNodeUVMap",uv_map="UVMap").outputs[0];z=n("ShaderNodeSeparateXYZ",{0:uv}).outputs[1]
    ns=lambda v,sc,d=5.,r=.6:n("ShaderNodeTexNoise",{0:v,2:sc,3:d,4:r}).outputs[0];mr=lambda x,a,b,c=0.,d=1.:n("ShaderNodeMapRange",{0:x,1:a,2:b,3:c,4:d}).outputs[0]
    wp=n('ShaderNodeVectorMath',{0:uv,1:n('ShaderNodeVectorMath',{0:n('ShaderNodeTexNoise',{0:uv,2:.7,3:4.,4:.6}).outputs[1],3:.9},operation='SCALE').outputs[0]}).outputs[0]
    lay=ns(n("ShaderNodeMapping",{0:wp,3:(.45,2.7,1)}).outputs[0],1.5,8.,.68);ver=ns(n("ShaderNodeMapping",{0:uv,3:(3.2,.35,1)}).outputs[0],1.6,6.,.6);zz=n.m('ADD',z,n.m('MULTIPLY',n.m('SUBTRACT',ns(uv,1.3,5.),.5),.7))
    ramp=n("ShaderNodeValToRGB",{0:mr(zz,0.,6.2)});e=ramp.color_ramp.elements;e[0].position=0.;e[0].color=(.84,.88,.92,1);e[1].position=1.;e[1].color=(.002,.010,.020,1)
    for q,c in((.045,(.72,.84,.91,1)),(.10,(.27,.56,.73,1)),(.22,(.055,.27,.46,1)),(.42,(.012,.09,.20,1))):x=e.new(q);x.color=c
    c=ramp.outputs[0];c=n.mix(n.m('MULTIPLY',mr(lay,.56,.70),.40),c,(.70,.84,.92,1));c=n.mix(n.m('MULTIPLY',mr(lay,.30,.42,1.,0.),.55),c,(.03,.12,.20,1))
    vor=n("ShaderNodeTexVoronoi",{0:n("ShaderNodeMapping",{0:uv,3:(1.4,.8,1)}).outputs[0],2:1.7},feature='DISTANCE_TO_EDGE').outputs[0];cr=mr(vor,.0,.035,1.,0.);c=n.mix(n.m('MULTIPLY',n.m('MULTIPLY',cr,ns(uv,.9,4.)),.35),c,(.78,.90,.95,1))
    dk=mr(z,1.,6.,1.,.10);c=n.mix(1.,c,n("ShaderNodeCombineColor",{0:dk,1:dk,2:dk}).outputs[0],'MULTIPLY');t.links.new(c,p.inputs[0])
    snow=mr(zz,.10,.34,1.,0.);glow=n.m('MULTIPLY',mr(z,.15,3.4,1.,0.),mr(z,.0,.35));t.links.new(n.mix(1.,c,(.35,.85,1.,1),'MULTIPLY'),p.inputs["Emission Color"]);t.links.new(n.m('MULTIPLY',glow,.08),p.inputs["Emission Strength"])   # daylight carried inside the ice
    h=n.m('ADD',n.m('MULTIPLY',itex(n,"Snow009A","Displacement",n.mp(uv,.5)),.8),n.m('ADD',n.m('MULTIPLY',lay,.9),n.m('ADD',n.m('MULTIPLY',ver,1.2),n.m('MULTIPLY',cr,-.12))));t.links.new(n("ShaderNodeBump",{0:1.,1:.075,'Height':h}).outputs[0],p.inputs["Normal"])
    t.links.new(n.m('ADD',.16,n.m('MULTIPLY',snow,.62)),p.inputs["Roughness"]);p.inputs["IOR"].default_value=1.309;p.inputs["Coat Weight"].default_value=.25;p.inputs["Coat Roughness"].default_value=.12;return M
def block_mat():
    """broken pieces: snow on the faces that look up, blue ice where they broke"""
    M,t,p=nodes("block");n=N(t);ob=n("ShaderNodeTexCoord").outputs[3];geo=n("ShaderNodeNewGeometry");nz=n("ShaderNodeSeparateXYZ",{0:geo.outputs[1]}).outputs[2];rd=n("ShaderNodeObjectInfo").outputs[5]
    ns=n("ShaderNodeTexNoise",{0:ob,2:9.,3:6.,4:.65}).outputs[0];up=n("ShaderNodeMapRange",{0:n.m('ADD',nz,n.m('SUBTRACT',ns,.5)),1:.15,2:.5}).outputs[0];up=n.m('MAXIMUM',up,n("ShaderNodeMapRange",{0:rd,1:.35,2:.40}).outputs[0])
    c=n.mix(up,n.mix(ns,(.20,.48,.66,1),(.66,.82,.90,1)),(.80,.83,.87,1));t.links.new(c,p.inputs[0]);t.links.new(n.m('ADD',.2,n.m('MULTIPLY',up,.6)),p.inputs["Roughness"]);p.inputs["IOR"].default_value=1.309
    t.links.new(n("ShaderNodeBump",{0:.8,1:.02,'Height':n("ShaderNodeTexNoise",{0:ob,2:26.,3:6.,4:.7}).outputs[0]}).outputs[0],p.inputs["Normal"]);return M
def blocks(k=14,seed=5):
    """fractured pieces of ice: convex hulls cut by random planes, slightly bevelled"""
    import bmesh;g=default_rng(seed);M=block_mat();o_=[]
    for i in range(k):
        bm=bmesh.new();sc=np.array([1,g.uniform(.5,.95),g.uniform(.25,.7)])*.5
        for q in g.uniform(-1,1,(26,3)):q=q/max(np.abs(q).max(),.75);bm.verts.new(q*sc)
        r=bmesh.ops.convex_hull(bm,input=bm.verts);bmesh.ops.delete(bm,geom=[x for x in r["geom_interior"] if isinstance(x,bmesh.types.BMVert)],context='VERTS')
        bmesh.ops.dissolve_limit(bm,angle_limit=.30,verts=bm.verts,edges=bm.edges);bmesh.ops.bevel(bm,geom=bm.edges[:],offset=.022,segments=2,affect='EDGES',profile=.6)
        me=bpy.data.meshes.new(f"blk{i}");bm.to_mesh(me);bm.free();me.materials.append(M);me.polygons.foreach_set("use_smooth",np.ones(len(me.polygons),bool));o=bpy.data.objects.new(f"blk{i}",me);o_.append(o)
    return o_
W0.ground_mat=ground_mat;W0.wall_mat=wall_mat
def _h(x,y):                                    # wind-carved snow: long low drifts, sharp on one side
    a=.42;X=x*np.cos(a)+y*np.sin(a);Y=-x*np.sin(a)+y*np.cos(a);r=np.hypot(x,y);s=vn(X*.32,Y*1.15,.62,31,5,.55);s=np.sign(s)*np.abs(s)**.8;far=np.clip((r-2)/7,0,1)
    return .17*vn(x,y,.09,31,3)*np.clip((r-3)/8,0,1)+.075*s*(.30+.70*far)*np.clip(r/1.3-.35,0,1)+.016*vn(X*.5,Y*2,2.6,33,4,.6)*np.clip(r/.8-.4,.2,1)
W0.height=_h
