import glob,sys
from PIL import Image
fs=sorted(glob.glob(f'/tmp/gd-shots/{sys.argv[1]}/tall/shot-*.jpg'),key=lambda f:float(f.split('-')[-1][:-4]))
ims=[Image.open(f).resize((270,480)) for f in fs]
c=Image.new('RGB',(5*280,((len(ims)+4)//5)*490),'white')
for i,im in enumerate(ims): c.paste(im,((i%5)*280,(i//5)*490))
c.save('/tmp/sheet.png')
