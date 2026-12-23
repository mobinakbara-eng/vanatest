"""python finish.py STEP OUT.mp4 [stills f,f] : grade + grain + sound. STEP=1 full 24 fps, 2 = 12 fps preview"""
import sys,cv2,numpy as np,subprocess,os
D="/tmp/claude-0/s/744028979632/scratchpad/wand/";st=int(sys.argv[1]);O=sys.argv[2];W,H=1080,1920;g=np.random.default_rng(5)
cv2.setNumThreads(2)
yy,xx=np.mgrid[0:H,0:W];VG=(1-.20*np.clip(((xx/W-.5)**2*1.5+(yy/H-.5)**2*1.25)*2.0,0,1)**1.2)[...,None].astype(np.float32)
GR=[cv2.GaussianBlur(g.normal(size=(H,W,3)).astype(np.float32),(0,0),.8) for _ in range(9)];GR=[(q*.35+q.mean(2,keepdims=True)*1.1)/q.std() for q in GR]
xs=np.linspace(0,1,1024);cur=np.interp(xs,[0,.06,.22,.45,.70,.88,1],[.012,.040,.185,.455,.755,.935,.992]).astype(np.float32)
def grade(im,f):
    x=cv2.resize(im,(W,H),interpolation=cv2.INTER_LANCZOS4).astype(np.float32)/255;x=np.clip(x,0,1)
    b=cv2.GaussianBlur(x,(0,0),1.1);x=np.clip(x+.38*(x-b),0,1)
    x=cur[(x*1023).astype(np.int32)]
    l=x.mean(2,keepdims=True);x=l+(x-l)*1.10
    hi=np.clip((l-.45)/.5,0,1);x*=1+hi*np.array([-.028,.004,.026],np.float32)+(1-hi)*np.array([.018,0,-.014],np.float32)
    s=cv2.resize(x,(W//4,H//4),interpolation=cv2.INTER_AREA);h=cv2.GaussianBlur(np.clip(s-.80,0,1),(0,0),14);x=x+cv2.resize(h,(W,H))*np.array([.10,.17,.30],np.float32)
    q=GR[f%9];q=np.roll(q,(int(f*137%H),int(f*91%W)),(0,1));x=x*VG+q*(.0125*(1.15-l))
    return (np.clip(x,0,1)*255+.5).astype(np.uint8)
rd=lambda f:cv2.imread(D+f"out/{f:04d}.png")
if len(sys.argv)>3:
    cv2.imwrite(O,np.hstack([cv2.resize(grade(rd(int(f)),int(f)),(540,960),interpolation=cv2.INTER_AREA) for f in sys.argv[3].split(",")]));sys.exit()
F=[f for f in range(0,288,st)];miss=[f for f in F if not os.path.exists(D+f"out/{f:04d}.png")];assert not miss,("missing",miss[:9],len(miss))
p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s",f"{W}x{H}","-r",str(24/st),"-i","-","-i",D+"snd.wav","-c:v","libx264","-preset","medium","-crf","18","-maxrate","16M","-bufsize","24M","-pix_fmt","yuv420p","-r","24","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-c:a","aac","-b:a","256k","-movflags","+faststart","-shortest",O],stdin=subprocess.PIPE)
for f in F:p.stdin.write(grade(rd(f),f).tobytes())
p.stdin.close();p.wait();print("ok",len(F))
