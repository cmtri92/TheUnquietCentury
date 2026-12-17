import sys,glob,os
from PIL import Image,ImageDraw
fs=[f'out/{n}.png' for n in sys.argv[2:]] if len(sys.argv)>2 else sorted(glob.glob('out/*.png'));C=8;S=200;n=len(fs)
c=Image.new('RGB',(C*S,((n-1)//C+1)*S),(44,54,58));d=ImageDraw.Draw(c)
for i,f in enumerate(fs):
    im=Image.open(f).convert('RGBA');im.thumbnail((S-8,S-20));c.paste(im,(i%C*S+(S-im.width)//2,i//C*S+(S-im.height)//2),im);d.text((i%C*S+4,i//C*S+3),os.path.basename(f)[:-4],fill=(255,255,255))
c.save(sys.argv[1],quality=92)
