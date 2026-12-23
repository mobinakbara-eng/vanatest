"""grandmother for the window: base mesh G + poses gz (looks at the ball), op (hands on the sill), bl (leans out, blows over the sill), wv"""
s=open("/tmp/claude-0/s/744028979632/scratchpad/kom/src/people2.py").read()
s=s.replace("scratchpad/kom/","scratchpad/ball/")
a=s.index("POSE=dict(");b=s.index("for a in sys.argv[1:]:")
s=s[:a]+'''POSE=dict(
 st=arm("L",2,10)+arm("R",-4,4),
 gz=arm("L",-20,-52)+arm("R",-24,-58)+[("spine03",X,3),("head",Z,-16),("head",X,-6)],
 op=arm("L",-26,-30)+arm("R",-26,-30)+[("spine03",X,8),("head",X,-10)],
 ob=arm("L",-26,-30)+arm("R",-26,-30)+[("spine03",X,16),("spine02",X,6),("head",X,4),("head",Z,8)],
 bl=arm("L",-26,-34)+arm("R",-34,-78,lz=26)+[("spine03",X,20),("spine02",X,10),("head",X,14)],
 wa=arm("L",-24,-34)+raise_("R",118,26)+[up,("spine03",X,8)],
 wb=arm("L",-24,-34)+raise_("R",108,66)+[up,("spine03",X,8),("head",Y,6)])
'''+s[b:]
import sys;exec(compile(s,"p3","exec"))
