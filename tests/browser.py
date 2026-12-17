"""Plays the game in Chromium at desktop and phone size, split and offline builds.
pip install playwright && playwright install chromium;  python3 tests/browser.py"""
import asyncio,os,sys,threading,functools,http.server
from playwright.async_api import async_playwright
ROOT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..');SHOT=os.environ.get('SHOTS')
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Q,directory=ROOT));threading.Thread(target=srv.serve_forever,daemon=True).start()
URL={'split':f'http://127.0.0.1:{srv.server_port}/index.html','offline':'file://'+os.path.abspath(os.path.join(ROOT,'offline/The-Unquiet-Century.html'))}
OFF="st_.q=[];$('#modal').hidden=true;delete $('#modal').dataset.on;";fails=0
def ok(c,t):
    global fails;print(('ok    ' if c else 'FAIL  ')+t,flush=True);fails+=not c
async def play(b,kind,name,w,h,touch):
    c=await b.new_context(viewport=dict(width=w,height=h),has_touch=touch,is_mobile=touch);g=await c.new_page();errs=[];tag=f'{kind} {name}: '
    g.on('pageerror',lambda e:errs.append(str(e)+(e.stack or '')[:300]));g.on('console',lambda m:errs.append(m.text[:200]) if m.type=='error' and 'favicon' not in m.text else None)
    await g.goto(URL[kind]);await g.wait_for_selector('#start:not([hidden])',timeout=120000)
    await g.evaluate("GX.stop=1;GX.q=0;resize();window.F=()=>{for(let i=0;i<3;i++){GX.cx=GX.tx;GX.cy=GX.ty;GX.span=GX.tSpan}ut=9;st_.dirty=1;frame(performance.now()/1000,.016)};F()")
    press=(lambda s:g.tap(s,timeout=9000)) if touch else (lambda s:g.click(s,timeout=9000));tap=g.touchscreen.tap if touch else g.mouse.click
    ok(await g.evaluate("document.fonts.check('600 20px \"Barlow Condensed\"')&&Object.keys(ART).length>50"),tag+'art and fonts load')
    for f in('first-edition','second-edition'):
        await g.evaluate("s=>begin(()=>load(s))",open(os.path.join(ROOT,f'tests/saves/{f}.json')).read());await g.wait_for_timeout(700);d=await g.evaluate("(()=>{const d=G.day;for(let i=0;i<15;i++)tick();F();return G.day-d})()");ok(d==15,tag+f'{f} save opens');await g.evaluate(OFF)
    await g.evaluate("title();F()");await press('[data-g="1"]');await g.fill('#cq','viet');await press('#start [data-c]');await press('[data-s=go]');await g.wait_for_selector('#modal:not([hidden])');await press('#modal [data-o]');await g.wait_for_timeout(300)
    await press('.tn.open');await press('#ptray .act');await press('#dock [data-p=res]');await g.wait_for_timeout(300);await press('.nd.open');await press('#ptray .act');await press('#dock [data-p=build]');await g.wait_for_timeout(300);await press('[data-v="bk:civ"]');await press('#ptray .act')
    await g.evaluate("F()");xy=await g.evaluate("(()=>{const p=mine(me()).find(p=>!canBuild(me(),'civ',p)&&p!==me().cap);GX.tx=GX.cx=X[p]-(innerWidth>760?60:0);GX.ty=GX.cy=Yp[p];GX.tSpan=430;F();const q=proj(X[p],Yp[p]);return[q[0],q[1]]})()");await tap(*xy)
    ok(await g.evaluate("!!me().ag&&me().res.length===1&&me().q_.length===1"),tag+'programme, research and building by '+('touch' if touch else 'mouse'))
    await g.evaluate("close_();fly(me().cap,300);F();F()");u=await g.evaluate("GX.hits.filter(h=>h.o&&h.o.c===G.me&&!h.o.fl).map(h=>[h.x+h.w/2,h.y+h.h/2]).find(h=>h[1]<innerHeight*.6&&document.elementFromPoint(h[0],h[1])?.id==='ov')");await tap(*u);await g.evaluate("F()")
    q=await g.evaluate("(()=>{for(let y=130;y<innerHeight*.8;y+=12)for(let x=20;x<innerWidth-20;x+=12){if(document.elementFromPoint(x,y)?.id!=='ov'||GX.hits.some(h=>x>h.x&&x<h.x+h.w&&y>h.y&&y<h.y+h.h))continue;const v=provAt(x,y);if(v>=0&&v<NL&&G.P.ctl[v]===G.me&&!me()._d.some(d=>GX.selU.has(d.id)&&d.p===v))return[x,y]}})()")
    if touch:await tap(*q)
    else:await g.mouse.click(q[0],q[1],button='right')
    ok(await g.evaluate("me()._d.some(d=>GX.selU.has(d.id)&&d.path.length)"),tag+'select and move a division')
    d0=await g.evaluate("GX.selU.clear();GX.stop=0;setSpeed(4);G.day");await g.wait_for_timeout(6000);ok(await g.evaluate("G.day")>d0,tag+'the clock runs')
    await g.evaluate("setSpeed(0);GX.stop=1;"+OFF);ok(await g.evaluate("!!AC&&AC.state==='running'"),tag+'sound engine runs')
    ok(await g.evaluate("""(async()=>{const a=AC.createAnalyser();a.fftSize=2048;mg.connect(a);const b=new Float32Array(2048);let m=0;for(let i=0;i<40;i++){await new Promise(r=>setTimeout(r,100));a.getFloatTimeDomainData(b);for(const v of b)m=Math.max(m,Math.abs(v))}return m})()""")>.003,tag+'music is audible')
    await g.evaluate("Object.keys(SND).forEach(k=>snd(k));blast(0,1);burst(0,.2);whoosh(0,.2)")
    n=await g.evaluate("""(()=>{let n=0;const off=()=>{const m=document.querySelector('#modal:not([hidden]) .opts [data-o]:last-child');if(m)m.click()};me().spy=me().spy||{up:[0,0,0,0,0,0],ag:[],net:{},done:0};declare(G,me(),by('KHM'));for(let i=0;i<20;i++)tick();off();
    for(const[k,ts]of Object.entries({eco:['pol','dec','bud'],prod:['des','firm','mkt','line'],build:[0],res:['prj','tec'],ag:[0],army:['cor','doc','div'],air:['ops','win','doc'],navy:['flt','doc'],spy:[0],dip:['sub','unc','all'],world:['blo','sta','sit','mil'],menu:[0],cheat:[0]}))for(const t of ts){open_(k);if(t)st_.tab[k]=t;lastHTML='';draw();for(let j=0;j<40;j++){me().pp=600;me().cash=200;if(k==='dip'&&t==='all'&&j===3)ACT.dsel(tagI.THA);const l=[...document.querySelectorAll('#pbody [data-a]:not(:disabled)')].filter(b=>!['tab','indep','imp','exp','quit','ld'].includes(b.dataset.a));const b=l[(j*5+2)%l.length];if(b){b.click();n++}off();const y=document.querySelector('#ptray:not([hidden]) .act:not(:disabled)');if(y&&j%2){y.click();n++;off()}}if($('#pbody').scrollWidth>$('#pbody').clientWidth+1||document.documentElement.scrollWidth>innerWidth)throw Error('too wide: '+k+' '+t);st_.mode='sel';st_.bk=null;st_.tpl=null}
    for(let i=0;i<60;i++){tick();off()}F();return n})()""");ok(n>900,tag+f'{n} button presses on every panel')
    ok(await g.evaluate("(()=>{"+OFF+"const d=G.day;const r=putSave('2');for(let i=0;i<5;i++)tick();load(localStorage.getItem('uqc1-2'));return r&&G.day===d})()"),tag+'save slot works')
    await g.evaluate("for(const k in CHEATS)setCheat(k,0);open_('menu');F()");await press('[data-a=chopen]');await press('[data-v=cash]');await press('[data-v=god]');await g.evaluate("F()")
    ok(await g.evaluate("cheat('cash')&&cheat('god')&&$('#top').textContent.includes('∞')&&document.querySelectorAll('#pbody .ti.gold').length===2"),tag+'cheat switches by hand')
    if SHOT:await g.wait_for_timeout(400);await g.screenshot(path=f'{SHOT}/{kind}-{name}-cheats.png')
    await press('[data-a=chall]');await press('[data-v=army]');d0=await g.evaluate("GX.stop=0;setSpeed(5);G.day");await g.wait_for_timeout(3000);ok(await g.evaluate("setSpeed(0);GX.stop=1;G.day")>d0,tag+'turbo clock runs with every cheat on');await g.evaluate(OFF+"load(save());F()")
    if SHOT:
        await g.evaluate("close_();GX.q=2;GX.dn=false;fly(me().cap,120);for(let i=0;i<8;i++)F()");await g.screenshot(path=f'{SHOT}/{kind}-{name}.png')
    ok(not errs,tag+'no errors '+str(errs[:3] or ''));await c.close()
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--autoplay-policy=no-user-gesture-required'])
        for k in(sys.argv[1:] or ['split','offline']):
            for n,w,h,t in(('desktop',1100,700,False),('phone',390,780,True)):
                try:await play(b,k,n,w,h,t)
                except Exception as e:ok(False,f'{k} {n}: {str(e)[:500]}')
        await b.close()
asyncio.run(main());print('all passed' if not fails else f'{fails} failed');sys.exit(bool(fails))
