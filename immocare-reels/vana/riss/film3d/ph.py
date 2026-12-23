import json,os,sys,urllib.request,concurrent.futures as cf
R=sys.argv[1];jobs=[]
def get(u):
    r=urllib.request.Request(u,headers={"User-Agent":"asset-fetch"});return urllib.request.urlopen(r,timeout=60).read()
def add(u,p):
    if not os.path.exists(p): jobs.append((u,p))
for a in sys.argv[2:]:
    n,res=a.split(":");d=json.loads(get(f"https://api.polyhaven.com/files/{n}"))
    if "blend" in d and "hdri" not in d:
        b=d["blend"].get(res) or list(d["blend"].values())[0];b=b["blend"];add(b["url"],f"{R}/{n}/{n}.blend")
        for k,v in b["include"].items(): add(v["url"],f"{R}/{n}/{k}")
    elif "hdri" in d: add(d["hdri"][res]["hdr"]["url"],f"{R}/{n}.hdr")
def dl(j):
    os.makedirs(os.path.dirname(j[1]),exist_ok=True);x=get(j[0]);open(j[1],"wb").write(x);return len(x)
with cf.ThreadPoolExecutor(6) as e:print(sum(e.map(dl,jobs))/1e6,"MB",len(jobs))
