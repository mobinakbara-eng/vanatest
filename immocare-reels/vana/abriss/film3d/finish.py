"""python finish.py DIR STEP N OUT.mp4 [stills f,f] : dust volume, grade, halation, grain, sound"""
import sys,cv2,numpy as np,subprocess,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));os.environ.setdefault('THR','3');import staub;from zeit import TI,TS,DT
D="/tmp/claude-0/s/744028979632/scratchpad/ball/";src,st,NF,O=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4];W,H=(1080,1920) if st==1 or len(sys.argv)>5 else (540,960);g=np.random.default_rng(5);cv2.setNumThreads(3);k0=W/1080
yy,xx=np.mgrid[0:H,0:W];VG=(1-.22*np.clip(((xx/W-.5)**2*1.5+(yy/H-.5)**2*1.25)*2.0,0,1)**1.2)[...,None].astype(np.float32)
GR=[cv2.GaussianBlur(g.normal(size=(H,W,3)).astype(np.float32),(0,0),.8) for _ in range(7)];GR=[(q*.35+q.mean(2,keepdims=True)*1.1)/q.std() for q in GR];xs=np.linspace(0,1,1024);cur=np.interp(xs,[0,.05,.20,.45,.70,.88,1],[.010,.040,.190,.475,.770,.940,.994]).astype(np.float32)
sm=lambda a,b,x:(lambda k:k*k*(3-2*k))(min(1,max(0,(x-a)/(b-a))))
def grade(im,f):
    x=cv2.resize(im,(W,H),interpolation=cv2.INTER_LANCZOS4 if W>=im.shape[1] else cv2.INTER_AREA).astype(np.float32)/255;x=np.clip(x,0,1);b=cv2.GaussianBlur(x,(0,0),1.1);x=np.clip(x+.45*(x-b),0,1);w=sm(TS+.2,8.6,f/24)
    x=cur[(x*1023).astype(np.int32)];l=x.mean(2,keepdims=True);x=l+(x-l)*(1.02+.20*w)
    hi=np.clip((l-.40)/.5,0,1);x*=1+w*(hi*np.array([-.055,.004,.045],np.float32)+(1-hi)*np.array([.035,.006,-.030],np.float32))
    s=cv2.resize(x,(W//4,H//4),interpolation=cv2.INTER_AREA);h=cv2.GaussianBlur(np.clip(s-.74,0,1),(0,0),13*k0);x=x+cv2.resize(h,(W,H))*np.array([.14,.30,.55],np.float32)*(.35+.65*w)
    nw=sm(9.8+DT,12.+DT,f/24)
    if nw>0:h=cv2.GaussianBlur(np.clip(s-.62,0,1)**1.2,(0,0),34*k0);x=x+cv2.resize(h,(W,H))*np.array([.20,.46,.80],np.float32)*nw*1.1
    q=np.roll(GR[f%7],(int(f*137%H),int(f*91%W)),(0,1));x=x*VG+q*(.0125*(1.15-l));return (np.clip(x,0,1)*255+.5).astype(np.uint8)
rd=lambda f:staub.frame(f,cv2.imread(f"{src}/{f:04d}.png"),np.load(f"{src}/{f:04d}.z.npy").astype(np.float32))
if len(sys.argv)>5:cv2.imwrite(O,np.hstack([cv2.resize(grade(rd(int(f)),int(f)),(540,960),interpolation=cv2.INTER_AREA) for f in sys.argv[5].split(",")]));sys.exit()
F=[f for f in range(0,NF,st)];miss=[f for f in F if not os.path.exists(f"{src}/{f:04d}.png")];assert not miss,("missing",miss[:9],len(miss))
p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s",f"{W}x{H}","-r",str(24/st),"-i","-","-i",D+"snd/mix.wav","-c:v","libx264","-preset","medium","-crf","18","-maxrate","18M","-bufsize","26M","-pix_fmt","yuv420p","-r","24","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-c:a","aac","-b:a","256k","-movflags","+faststart","-shortest",O],stdin=subprocess.PIPE)
for f in F:p.stdin.write(grade(rd(f),f).tobytes())
p.stdin.close();p.wait();print("ok",len(F),os.path.getsize(O)/1e6)
