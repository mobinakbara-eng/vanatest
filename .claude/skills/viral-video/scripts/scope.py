"""scope.py IMG [x0,y0,x1,y1] : black/white points and skin check. Box = share of the frame (0-1) holding evenly lit skin.
Skin line = 123 deg on a Rec.709 Cb/Cr vectorscope. It is a guide: look for a cast, do not force every face onto it."""
import sys, numpy as np
from PIL import Image
im=np.asarray(Image.open(sys.argv[1]).convert("RGB")).astype(float)/255
Y=im@[.2126,.7152,.0722];p=np.percentile(Y,[.5,50,99.5])*100
print("luma %% : black %.0f  mid %.0f  white %.0f  | clipped %.2f%%  crushed %.2f%%"%(*p,(Y>.995).mean()*100,(Y<.005).mean()*100))
def vec(a):
    a=a.reshape(-1,3).mean(0);y=a@[.2126,.7152,.0722];cb=(a[2]-y)/1.8556;cr=(a[0]-y)/1.5748
    return np.degrees(np.arctan2(cr,cb))%360,np.hypot(cb,cr)*100,y*100
print("whole frame: hue %.0f deg, saturation %.1f, luma %.0f"%vec(im))
if len(sys.argv)>2:
    b=[float(v) for v in sys.argv[2].split(",")];h,w=Y.shape;s=im[int(b[1]*h):int(b[3]*h),int(b[0]*w):int(b[2]*w)];a,c,l=vec(s)
    print("skin: hue %.0f deg (line 123, %+.0f: %s), saturation %.1f, luma %.0f"%(a,a-123,"toward red/magenta" if a<123-8 else "toward yellow/green" if a>123+8 else "fine",c,l))
