import glob,os,sys
from PIL import Image
f=sorted(glob.glob(sys.argv[1]+'/*.jpg'));n=int(sys.argv[2]);w=int(sys.argv[3]);h=w*16//9;s=Image.new('RGB',(w*min(n,len(f)),h*-(-len(f)//n)))
for i,p in enumerate(f):s.paste(Image.open(p).resize((w,h),Image.LANCZOS),(w*(i%n),h*(i//n)))
s.save('v.jpg',quality=92)
