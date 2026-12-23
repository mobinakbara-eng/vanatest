import json,subprocess,os
from concurrent.futures import ThreadPoolExecutor as TP
def f(n):return json.loads(subprocess.run(["curl","-s","-m","30",f"https://api.polyhaven.com/files/{n}"],capture_output=True).stdout)
J=[]
for n in("street_lamp_01","street_lamp_02","covered_car","jacaranda_tree","potted_plant_01","outdoor_table_chair_set_01","painted_wooden_bench"):
    d=f(n);g=d["gltf"]["1k"]["gltf"];J.append((g["url"],f"m/{n}/{n}.gltf"))
    for k,v in g["include"].items():J.append((v["url"],f"m/{n}/{k}"))
def g(j):
    os.makedirs(os.path.dirname(j[1]),exist_ok=True);subprocess.run(["curl","-s","-m","100","-o",j[1],j[0]]);return j[1],os.path.getsize(j[1])
t=0
for r in TP(8).map(g,J):t+=r[1]
print(len(J),t/1e6,"MB")
