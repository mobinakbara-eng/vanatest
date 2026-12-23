import bpy,addon_utils,glob,os,sys,math,random
CG="/tmp/claude-0/s/744028979632/scratchpad/cg";MH=CG+"/mh";SY=MH+"/makehuman_system_assets_cc0"
bpy.ops.wm.read_factory_settings(use_empty=True)
addon_utils.enable("bl_ext.user_default.mpfb",default_set=True)
from bl_ext.user_default.mpfb.services.humanservice import HumanService as HS
from bl_ext.user_default.mpfb.services.targetservice import TargetService as TS
def f(p): r=sorted(glob.glob(p)); assert r,p; return r[0]
m=dict(gender=1.0,age=1.0,muscle=.36,weight=.40,proportions=.42,height=.44,cupsize=.5,firmness=.4,race=dict(asian=0.,caucasian=1.,african=0.))
b=HS.create_human(macro_detail_dict=m)
T="/root/.config/blender/5.3/extensions/user_default/mpfb/data/targets"
def tgt(rel,w):
    p=T+"/"+rel+".target.gz"; assert os.path.exists(p),p; TS.load_target(b,p,weight=w)
def both(d,n,w): tgt(f"{d}/l-{n}",w);tgt(f"{d}/r-{n}",w)
tgt("head/head-age-incr",.30);tgt("head/head-fat-decr",.15);tgt("head/head-scale-vert-decr",.35)
both("cheek","cheek-volume-decr",.40);both("cheek","cheek-bones-incr",.30);both("cheek","cheek-inner-decr",.15)
both("eyes","eye-bag-incr",.40);both("eyes","eye-eyefold-down",.35);both("eyes","eye-corner2-down",.25)
both("ears","ear-scale-incr",.30);both("ears","ear-lobe-incr",.5)
for n in os.listdir(T+"/nose"): pass
for rel,w in (("nose/nose-scale-horiz-incr",.35),("nose/nose-hump-incr",.25),("mouth/mouth-lowerlip-volume-decr",.5),("mouth/mouth-upperlip-volume-decr",.6),("mouth/mouth-angles-down",.2),("neck/neck-scale-horiz-decr",.5),("forehead/forehead-temple-decr",.35),("chin/chin-height-incr",.2)):
    try: tgt(rel,w)
    except AssertionError as e: print("MISSING",e)
rig=HS.add_builtin_rig(b,"default")
P={"eyes":(SY+"/eyes/high-poly/*.mhclo","Eyes"),"teeth":(SY+"/teeth/teeth_shape02/*.mhclo","Teeth"),"tongue":(SY+"/tongue/*/*.mhclo","Tongue"),
"sweater":(MH+"/shirts01_cc0/clothes/toigo_fisherman_sweater/*.mhclo","Clothes"),"jacket":(SY+"/clothes/male_casualsuit01/*.mhclo","Clothes"),"pants":(MH+"/pants01_cc0/clothes/toigo_wool_pants/*.mhclo","Clothes"),"lash":(SY+"/eyelashes/eyelashes02/*.mhclo","Eyelashes"),"shoes":(SY+"/clothes/shoes01/*.mhclo","Clothes")}
for k,(p,t) in P.items():
    o=HS.add_mhclo_asset(f(p),b,asset_type=t,subdiv_levels=1);o["part"]=k
b["part"]="body";rig["part"]="rig"
# bake macro/detail keys into the basis, then load the ARKit face units as live keys
bpy.context.view_layer.objects.active=b
import numpy as np
kb=b.data.shape_keys.key_blocks;n=len(b.data.vertices);B=np.empty(n*3);kb[0].data.foreach_get("co",B);R=B.copy()
for k in kb[1:]:
    c=np.empty(n*3);k.data.foreach_get("co",c);R+=(c-B)*k.value
b.shape_key_clear();b.data.vertices.foreach_set("co",R)
for p in sorted(glob.glob(MH+"/fu/targets/faceunits/*.target")):
    TS.load_target(b,p,weight=0.0,name=os.path.basename(p)[:-7])
print([k.name for k in b.data.shape_keys.key_blocks]);print([(o.name,o.get("part"),[m.name for m in o.modifiers]) for o in bpy.data.objects])
bpy.ops.wm.save_as_mainfile(filepath=CG+"/man1.blend")
