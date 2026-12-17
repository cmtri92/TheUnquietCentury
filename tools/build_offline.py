"""Pack the whole game into one HTML file that opens without a web server.
Run from the repository root:  python3 tools/build_offline.py"""
import base64,glob,os,re
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
b=lambda f:base64.b64encode(open(f,'rb').read()).decode()
h=open('index.html',encoding='utf-8').read()
def css(m):
    s=open(m[1],encoding='utf-8').read()
    return '<style>'+re.sub(r'url\(\.\./(fonts/[^)]+)\)',lambda f:f"url(data:font/woff2;base64,{b(f[1])})",s)+'</style>'
h=re.sub(r'<link rel="stylesheet" href="([^"]+)">',css,h)
files=sorted(glob.glob('img/*.webp')+glob.glob('img/map/*')+glob.glob('data/*'))
pack='<script>const PACK={'+','.join(f'"{f.replace(os.sep,"/")}":"{b(f)}"' for f in files)+'};</script>\n'
js=lambda m:'<script>'+open(m[1],encoding='utf-8').read().replace('</script','<\\/script')+'</script>'
i=h.index('<script src=');h=h[:i]+pack+re.sub(r'<script src="([^"]+)"></script>',js,h[i:])
os.makedirs('offline',exist_ok=True);open('offline/The-Unquiet-Century.html','w',encoding='utf-8').write(h);print(f'offline build: {len(h)/1e6:.2f} MB')
