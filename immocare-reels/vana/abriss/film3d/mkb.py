"""mkb.py : takes the reusable parts of haus_v2.py (windows, roof, street, lamps, roof sign) and writes kugel.py, the wrecking ball film"""
S="/tmp/claude-0/s/744028979632/scratchpad/";v=open(S+"haus/src/haus_v2.py").read();mark=lambda m:v.index("# ================= "+m)
def cut(a,b=None):return v[mark(a):mark(b)] if b else v[mark(a):]
def rep(x,a,b,n=1):assert x.count(a)>=1,a[:90];return x.replace(a,b,n)
head=v[:mark("time: two strokes")].replace("scratchpad/haus/\";WD","scratchpad/haus/\";BD=\"/tmp/claude-0/s/744028979632/scratchpad/ball/\";WD")
node=cut("node helper","facade: one mesh")
win=cut("windows","people")
win=rep(win,"        frame(fw,cx,.030,z0,z1);gl.box","        if (fi,i)==(2,2):herowin(cx,z0,z1);continue\n        frame(fw,cx,.030,z0,z1);gl.box")
win=rep(win,"        if fi==3 and i==0:to=tcross(cx,z0+.022)+.10\n","")
win=rep(win,"if z1-z0>.04 else 0","if z1-z0>.04 and k!=-1 else 0");win=rep(win,"if rg.random()<.6:u=rg.uniform(x0,x1-.014)","if k!=-1 and rg.random()<.6:u=rg.uniform(x0,x1-.014)")
win=rep(win,"k=0\nfor fi,b_ in enumerate(FL):","exec(HEROSRC)\nk=0\nfor fi,b_ in enumerate(FL):")
peo=cut("people","balconies: grow");peo=peo[:peo.index("if not E(\"NOPE\"):")]+'''
if not E("NOPE"):
    for i,(fi,a,x,y) in enumerate(((3,1,.004,.020),(2,4,-.005,.024),(1,0,.003,.022),(0,3,.004,.022))):person((5,1,6,3)[i],(ax[a]+x,y,FL[fi]+.002),1.0,rg.uniform(-.5,.5))
'''
bal=cut("balconies: grow","roof")
roof=cut("roof","neighbours");roof=rep(roof,"w.m('GREATER_THAN',sx.outputs[0],0.)","1.");roof=roof.replace("T2+.10","TROOF").replace("(3.0 if cx<0 else T2+.4)","(TROOF+.2)")
nei=cut("neighbours","street");stre=cut("street","street lamps come on");stre=stre.replace("T1+.75","99").replace("T3+.7","99").replace("T3+.9","99").replace("T1+.55","99")
lam=cut("street lamps come on","sign on the roof");sig=cut("sign on the roof","roller, handle");sig=rep(sig,'open(D+"sign.json")','open(BD+"sign.json")')
lig=cut("light: grey","camera: one take");lig=rep(lig,"gold=lambda t:sm((t-3.3)/4.2)","gold=lambda t:.42*sm((t-3.3)/1.6)+.58*sm((t-7.0)/2.0)");lig=rep(lig,"night=lambda t:sm((t-9.47)/3.0)","night=lambda t:ZT.night(t)");lig=rep(lig,"dusk=lambda t:sm((t-8.3)/3.4)","dusk=lambda t:sm((t-8.3-DT)/3.4)");lig=rep(lig,"lamps(t);signs(t);","lamps(t-DT);signs(t-DT);");lig=rep(lig,"go.hide_render=t<3.3","go.hide_render=t<7.6")
main=v[v.index('if E("X"):\n'):];main=rep(main,'''        if k=="arm":[setattr(o,"hide_render",True) for o in arm]
        if k=="roller":
            for o in[nap,hd]+list(SP.children)+list(RT.children)+arm:o.hide_render=True
''','''        if k=="shell":SHOFF=True
''')
main=rep(main,"bpy.ops.render.render(write_still=True);",'''bpy.context.view_layer.use_pass_z=E("EXRZ","1")=="1";bpy.ops.render.render(write_still=True);savez(f"{out}/{f:04d}.z.npy");''')
new=open(S+"ball/src/kugel_part.py").read();A,Bb,C=new.split("#@@@\n")[1:4]
open(S+"ball/src/kugel.py","w").write(head+"sys.path.insert(0,BD+'src');import zeit as ZT;from zeit import TI,TL,TS,DT,IMP,RB,tau,itau,ball\n"+node+A+win+peo+bal+roof+nei+stre+lam+sig+Bb+lig+C+main);print("ok")
