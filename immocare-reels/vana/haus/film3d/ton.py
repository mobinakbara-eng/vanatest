# dump the lamp times that haus.py draws, so that sound and picture agree
import sys,json;sys.argv=["x","/tmp/none","9","9","1",""]
src=open("/tmp/claude-0/s/744028979632/scratchpad/haus/src/haus.py").read();cut=src.index("# ================= roof\n");exec(compile(src[:cut],"haus","exec"))
json.dump(dict(win=[[round(c,4),round(a,4),round(t,3)] for c,a,b,t in WIN],bal=[[round(e.location.x,4),round(e.location.z,4),round(t,3)] for e,t,_ in BAL],awn=[round(t,3) for _,t in AWN]),open("/tmp/claude-0/s/744028979632/scratchpad/haus/ton.json","w"));print("ok")
