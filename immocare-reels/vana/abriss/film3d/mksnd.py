"""builds sound.py of this film: helpers and the ending come from film 1, everything up to the evening is new"""
S="/tmp/claude-0/s/744028979632/scratchpad/";L=open(S+"haus/src/sound.py").read().split("\n");f=lambda k:next(i for i,l in enumerate(L) if l.startswith(k))
head="\n".join(L[1:f("# ---- roller")]).replace(";from tim import roll,T1,T2,T3",";sys.path.insert(0,'"+S+"ball/src');from zeit import TI,TL,TS,DT,ball,tau,ZEV\n").replace("scratchpad/haus/\";sys.path.insert(0,D+\"src\")","scratchpad/ball/\"")
head=head.replace("op=sm(3.4,7.0)","op=sm(TS+.9,8.6)")
hlp="\n".join(l for l in L if l.startswith("def thud(") or l.startswith("def whoosh("));i=f("def whoosh(");k_=next(j for j in range(i,len(L)) if L[j].startswith("thud("));hlp=L[f("def thud(")]+"\n"+"\n".join(L[i:k_])
i=f("def note(");nt="\n".join(L[i:f("for i,(x,z,T) in enumerate(W)")]);i=f("def pad(");pd="\n".join(L[i:next(j for j in range(i,len(L)) if L[j].startswith("P=pad("))])
i=f("if LEN>12:");j=f("# ---- places");end=L[i:j]
end="\n".join(end).replace("TA,ON,OFF,TB,TBON,TW=10.55,11.50,13.45,13.62,14.22,(14.62,14.98,15.34)","TA,ON,OFF,TB,TBON,TW=[a+DT if not isinstance(a,tuple) else tuple(b+DT for b in a) for a in(10.55,11.50,13.45,13.62,14.22,(14.62,14.98,15.34))]").replace("strike(10.15,","strike(10.15+DT,").replace("strike(10.47,","strike(10.47+DT,").replace("(62,66,69,74,76,78,81,83,86)","(62,66,69,74,76,78,81,83)")
mid=open(S+"ball/src/snd_part.py").read();a=f("mix=mix[:N];k=int(")
tail="\n".join(L[a:]).replace("mix[:480]*","mix[:960]*").replace("linspace(0,1,480)","linspace(0,1,960)")
open(S+"ball/src/sound.py","w").write('"""sound of the wrecking ball film. recordings: CC0 (Red Library, SSE Library on archive.org), the rest is synthesised"""\n'+head+"\n"+hlp+"\n"+nt+"\n"+pd+"\n"+mid+"\n"+end+"\nif LEN>12:mix[:N]*=db(-2*sm(TS,TS+.2)+11*sm(7.6,9.6))[:,None]                                  # after the avalanche the ear needs more\n"+tail)
