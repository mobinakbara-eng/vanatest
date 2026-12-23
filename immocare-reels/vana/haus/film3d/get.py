import json,subprocess,sys,os
from concurrent.futures import ThreadPoolExecutor as TP
J=[]
def f(n):return json.loads(subprocess.run(["curl","-s","-m","30",f"https://api.polyhaven.com/files/{n}"],capture_output=True).stdout)
for n,res in [("rough_plaster_broken","4k"),("worn_plaster_wall","4k"),("cracked_concrete_wall","4k"),("brick_wall_006","2k"),("weathered_planks","2k"),("rusted_shutter","1k"),("cobblestone_floor_04","2k"),("concrete_pavers","2k"),("grey_roof_01","2k"),("asphalt_02","2k"),("pavement_02","2k")]:
    d=f(n)
    for k in("Diffuse","Displacement","Rough"):
        if k in d:
            u=d[k][res]["jpg" if k!="Displacement" else("png" if "png" in d[k][res] else "jpg")]["url"];J.append((u,f"{n}_{k[:4]}."+u.split(".")[-1]))
    print(n,json.load(open("T.json"))[n].get("dimensions"))
for n in("belfast_sunset_puresky","citrus_orchard_puresky","drackenstein_quarry_puresky"):
    J.append((f(n)["hdri"]["2k"]["hdr"]["url"],n+".hdr"))
def g(j):subprocess.run(["curl","-s","-m","100","-o",j[1],j[0]]);return j[1],os.path.getsize(j[1])
for r in TP(8).map(g,J):print(r)
