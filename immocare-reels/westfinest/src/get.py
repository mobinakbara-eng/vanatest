import json,subprocess,os
from concurrent.futures import ThreadPoolExecutor as TP
P="/tmp/claude-0/s/744028979632/scratchpad/west/ph/"
def f(n):
    try:return json.loads(subprocess.run(["curl","-s","-m","30",f"https://api.polyhaven.com/files/{n}"],capture_output=True).stdout)
    except Exception:return {}
M="Drill_01 trowel_01 cross_pein_hammer measuring_tape_01 cement_bag metal_toolbox alarm_clock_01 all_purpose_cleaner sofa_02 sofa_03 modern_coffee_table_01 modern_arm_chair_01 potted_plant_02 pachira_aquatica_01 hanging_picture_frame_01 wooden_ladder modern_ceiling_lamp_01 ceramic_vase_01 decorative_book_set_01 adjustable_wrench handsaw_wood".split()
T="brick_wall_006 concrete_floor_02 herringbone_parquet wood_floor beige_wall_001 painted_plaster_wall plywood white_plaster_02".split()
J=[]
def q(n):
    d=f(n);o=[]
    if n in M:
        g=d.get("gltf",{}).get("1k",{}).get("gltf")
        if not g:return n,None,[]
        o=[(g["url"],f"m/{n}/{os.path.basename(g['url'])}")]+[(v["url"],f"m/{n}/{k}") for k,v in g["include"].items()]
    else:
        for k in("Diffuse","nor_gl","Rough"):
            if k in d:o.append((d[k]["2k"]["jpg"]["url"],f"tx/{n}_{k[:4]}.jpg"))
    return n,d.keys() and 1,o
for n,ok,o in TP(10).map(q,M+T):
    if not o:print("missing",n)
    J+=o
def g(j):
    p=os.path.join(P,j[1]);assert os.path.normpath(p).startswith(P);os.makedirs(os.path.dirname(p),exist_ok=True)
    subprocess.run(["curl","-s","-m","60","-o",p,j[0]]);return os.path.getsize(p)
r=list(TP(16).map(g,J));print(len(J),sum(r)/1e6,"MB",min(r))
