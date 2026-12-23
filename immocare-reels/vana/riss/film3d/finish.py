"""finish.py JPGDIR OUT.mp4 STEP : titles, sound, encode"""
import sys,os,subprocess,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
src,out,step=sys.argv[1],sys.argv[2],int(sys.argv[3]);W,H=1080,1920;DUR=26.;A="/home/user/vanatest/immocare-reels/assets"
sm=lambda x:(lambda t:t*t*(3-2*t))(min(1,max(0,x)))
def line(s,sz,w,col=(23,32,46)):
    f=ImageFont.truetype(A+"/fonts/Gabarito.ttf",sz);f.set_variation_by_axes([w]);im=Image.new("RGBA",(W,sz*2));sh=im.copy();ImageDraw.Draw(sh).text((W/2,sz),s,font=f,fill=(240,244,248,190),anchor="mm");im=Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16)),im);ImageDraw.Draw(im).text((W/2,sz),s,font=f,fill=col,anchor="mm");return im
lg=Image.open(A+"/brand_vana/logo.png").convert("RGBA");L=Image.new("RGBA",lg.size,(23,32,46));L.putalpha(lg.getchannel("A"));L=L.resize((600,round(600*lg.height/lg.width)),Image.LANCZOS);L.putalpha(L.getchannel("A").filter(ImageFilter.MaxFilter(3)))
T=[(L,((W-600)//2,262),21.3,1.1),(line("Bevor es zu spät ist:",62,500),(0,482),22.1,.8),(line("Sorgen Sie vor.",118,700),(0,552),22.8,.8),(line("Mit Immobilien.",84,700,(6,93,83)),(0,724),23.5,.8)]
def titles(im,t):
    if t<21.2:return im
    im=im.convert("RGBA")
    for s,(x,y),t0,d in T:
        a=sm((t-t0)/d)
        if a>0:q=s.copy();q.putalpha(q.getchannel("A").point(lambda v:int(v*a)));im.alpha_composite(q,(x,y))
    return im.convert("RGB")
def sound(p):
    subprocess.run([sys.executable,os.path.dirname(os.path.abspath(__file__))+"/sound.py",p],check=True)
if __name__=="__main__":
    sound(out+".wav");p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(24/step),"-i","-","-i",out+".wav","-c:v","libx264","-preset","medium","-crf","19","-maxrate","14M","-bufsize","28M","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-shortest","-movflags","+faststart",out],stdin=subprocess.PIPE);last=None
    for f in range(0,624,step):
        q=f"{src}/{f:04d}.jpg";last=Image.open(q).convert("RGB") if os.path.exists(q) else last;p.stdin.write(titles(last,f/24).tobytes())
    p.stdin.close();p.wait()
