from PIL import Image
import glob,os
os.makedirs('web',exist_ok=True);T=0
for f in glob.glob('web/*'):os.remove(f)
for f in sorted(glob.glob('out/*.png')):
    n=os.path.basename(f)[:-4];im=Image.open(f)
    if n[0]=='f' and n[1:].isdigit():continue
    if n.startswith('s_'):im=im.convert('RGB');im=im.resize((1500,844) if n=='s_title' else (900,375),Image.LANCZOS);q=76
    else:
        bb=im.getchannel('A').point(lambda v:255 if v>14 else 0).getbbox();im=im.crop((max(0,bb[0]-3),max(0,bb[1]-3),min(im.width,bb[2]+3),min(im.height,bb[3]+3)));im.thumbnail((150,150) if n.startswith('i_') else (360,250),Image.LANCZOS);q=84
    im.save(f'web/{n}.webp',quality=q,method=6);T+=os.path.getsize(f'web/{n}.webp')
F=Image.new('RGB',(8*132,2*154))
for i in range(16):F.paste(Image.open(f'out/f{i:02d}.png').convert('RGB').resize((132,154),Image.LANCZOS),(i%8*132,i//8*154))
F.save('web/faces.webp',quality=82);Image.open('flags.png').save('web/flags.webp',quality=86,method=6);print(T/1e3,'KB',len(os.listdir('web')))
