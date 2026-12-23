"""timing used by picture and sound: runs the maths part of haus.py without building the scene"""
import re,math,numpy as np
from scipy.interpolate import PchipInterpolator as PI
s=open("/tmp/claude-0/s/744028979632/scratchpad/haus/src/haus.py").read();sm=lambda x:(lambda k:k*k*k*(k*(6*k-15)+10))(min(1,max(0,x)))
a=s.index("KT=[");b=s.index("# ================= node helper");exec(s[a:b])
