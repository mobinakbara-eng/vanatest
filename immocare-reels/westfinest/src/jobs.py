"""jobs.py : writes the frame lists. film 1 room, both carousels, film 2 card objects"""
import sys;sys.path.insert(0,"src");import zeit
B=zeit.B;fr=lambda b:int(round(b*B*60))
J=[]
A=dict(key=-15,phone=-12,suitcase=-25,roller=-12,helmet=-30,kelle=0,spray=-18)
def car(film,names):                          # carousel: beats 5.6-10.4, yaw sweeps
    for i,n in enumerate(names):
        y=lambda f:A.get(n,-20)-55+110*((f/60/B)-5.6)/4.8*(1 if i%2 else .8)
        J.append((f"obj:{n}",f"o3/c{film}_{n}",560,[f"{f}:{y(f):.3f}:{y(f+1)-y(f):.3f}" for f in range(fr(5.7),fr(10.3))]))
def need(a,b,st):                             # full rate during the spins, every st-th frame while it only drifts
    L=[];last=-99
    for f in range(a,b):
        v=abs(zeit.spin((f+1)/60/B)-zeit.spin(f/60/B))
        if v>.06 or f-last>=st or abs(zeit.state(f/60/B)-zeit.state((f-1)/60/B)):L.append(f);last=f
    return L
car(1,["Drill_01","roller","helmet","measuring_tape_01","kelle","cross_pein_hammer"]);car(2,["key","suitcase","bell","phone","spray","alarm"][:5]+["roller"])
E2=[12.9]+zeit.SW+[30.4]
for i,n in enumerate(["roller","phone","bell","spray","key"]):
    sp=lambda f:zeit.spin(f/60/B)+A.get(n,0);J.append((f"obj:{n}",f"o3/s_{n}",760,[f"{f}:{sp(f)%360:.3f}:{sp(f+1)-sp(f):.3f}" for f in need(fr(E2[i])-1,fr(E2[i+1])+2,3)]))
if __name__=="__main__":
    import os,subprocess
    k,n=int(sys.argv[1]),int(sys.argv[2]);L=[j for i,j in enumerate(J) if i%n==k]
    def room():
        R=need(fr(9.8),fr(30.4),4)[k::n];subprocess.run(["../venv/bin/python","-W","ignore","src/rm.py","room","o3/room","860","12",",".join(map(str,R))],stdout=open(f"t/room{k}.log","w"),stderr=subprocess.STDOUT)
    room()
    for m,o,sz,F in L:subprocess.run(["../venv/bin/python","-W","ignore","src/rm.py",m,o,str(int(sz*.8)),"12",",".join(F)],stdout=subprocess.DEVNULL,stderr=open(f"t/job{k}.err","a"))
    print("done",k)
