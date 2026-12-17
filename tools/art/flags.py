import json,cairosvg,io,os
from PIL import Image
m=json.load(open('../../data/map.json'));F=json.load(open('dl/ne_50m_admin_0_countries.json'))['features']
iso={f['properties']['ADM0_A3']:(f['properties']['ISO_A2_EH'] if f['properties']['ISO_A2_EH']!='-99' else f['properties']['ISO_A2']).lower() for f in F}
iso.update(SAH='eh',PSX='ps',TWN='tw',NOR='no',FRA='fr');C=16;W,H=64,48;t=m['tags'];im=Image.new('RGB',(C*W,((len(t)-1)//C+1)*H),(60,60,60));miss=[]
for i,a in enumerate(t):
    p=f'dl/x-flags/package/flags/4x3/{iso.get(a,"")}.svg'
    if not os.path.exists(p):miss.append((a,iso.get(a)));continue
    q=Image.open(io.BytesIO(cairosvg.svg2png(url=p,output_width=W*3,output_height=H*3))).convert('RGB').resize((W,H),Image.LANCZOS);im.paste(q,(i%C*W,i//C*H))
im.save('flags.webp',quality=86,method=6);im.save('flags.png');print(miss,im.size,os.path.getsize('flags.webp'))
