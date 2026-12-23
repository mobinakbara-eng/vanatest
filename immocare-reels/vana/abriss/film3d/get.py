import json,subprocess,os
from concurrent.futures import ThreadPoolExecutor as TP
P="/tmp/claude-0/s/744028979632/scratchpad/ball/ph/"
f=lambda n:json.loads(subprocess.run(["curl","-s","-m","30",f"https://api.polyhaven.com/files/{n}"],capture_output=True).stdout)
J=[]
for n in("concrete_road_barrier","modular_chainlink_fence"):
    d=f(n)["gltf"]["1k"]["gltf"];J.append((d["url"],f"m/{n}/{n}.gltf"));J+=[(v["url"],f"m/{n}/{k}") for k,v in d["include"].items()]
for n in("rusty_metal_03","green_metal_rust","rusty_painted_metal","rusty_metal_02"):
    d=f(n)
    for k in("Diffuse","Displacement","Rough"):
        if k in d:x=d[k]["2k"];x=x.get("jpg") or x["png"];J.append((x["url"],f"tx/{n}_{k[:4]}."+x["url"].split(".")[-1]))
def g(j):o=P+j[1];os.makedirs(os.path.dirname(o),exist_ok=True);subprocess.run(["curl","-s","-m","60","-o",o,j[0]]);return j[1],os.path.getsize(o)
with TP(8) as p:print(*p.map(g,J),sep="\n")
