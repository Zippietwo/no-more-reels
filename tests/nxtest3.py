from nxtest import *
import nxtest
LOW="""(()=>{const P=HTMLMediaElement.prototype,play=P.play,load=P.load,a=()=>navigator.userActivation.isActive;P.load=function(){if(a())this.__ok=1;return load.call(this)};P.play=function(){if(a())this.__ok=1;if(!this.__ok)return Promise.reject(new DOMException('low power','NotAllowedError'));return play.call(this)}})()"""
def startlow(b,low):
    c=b.new_context(viewport={'width':402,'height':754},device_scale_factor=2,has_touch=True,is_mobile=True,color_scheme='dark');c.route('**/*',handler)
    if low:c.add_init_script(LOW)
    pg=c.new_page();pg.err=[];pg.on('pageerror',lambda e:pg.err.append(str(e)));pg.on('console',lambda m:pg.err.append(m.text) if 'new ui' in m.text else None);cdp=c.new_cdp_session(pg);cdp.send('Page.enable');pg.cdp=cdp
    pg.goto('https://www.instagram.com/');pg.wait_for_timeout(300);fid=cdp.send('Page.getFrameTree')['frameTree']['frame']['id'];w=cdp.send('Page.createIsolatedWorld',{'frameId':fid,'worldName':'us'})['executionContextId'];r=cdp.send('Runtime.evaluate',{'expression':src,'contextId':w})
    if 'exceptionDetails' in r:print(r['exceptionDetails'])
    pg.wait_for_timeout(2500);return pg
F="(()=>{const v=document.querySelector('#nx').shadowRoot.querySelector('.look video');return [!!v,!!v&&!v.paused&&v.currentTime>0]})()"
X="document.querySelector('#nx').shadowRoot.querySelector('.look .x').click()"
V="""()=>{const r=document.querySelector('#nx').shadowRoot,v=[...r.querySelectorAll('.slide video')];return {players:v.length,playing:v.filter(x=>!x.paused&&x.currentTime>0).map(x=>x.closest('.post').dataset.code+(x.parentElement.classList.contains('playing')?'':'!')),loaded:v.map(x=>x.closest('.post').dataset.code+':'+x.readyState),bar:r.getElementById('bar').className,posts:r.querySelectorAll('#feed .post').length,y:nx.shadowRoot.querySelector(`#app`).scrollTop}}"""
def swipe(pg,y0,y1,n=10):
    pg.cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':200,'y':y0}]})
    for i in range(1,n+1):pg.cdp.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':200,'y':y0+(y1-y0)*i/n}]});pg.wait_for_timeout(16)
    pg.cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]});pg.wait_for_timeout(700)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
    if 'low' in sys.argv:pg=None
    pg=startlow(b,False);print('start',pg.evaluate(V))
    k=pg.evaluate(f"(()=>{{const c=[...{S}.querySelectorAll('#feed .post')];return [c.length,c.filter(x=>x.querySelector('.slide img').complete&&x.querySelector('.slide img').naturalWidth).length]}})()");print('ready without scrolling: posts, pictures',k)
    for i in range(6):swipe(pg,620,120);print('down',pg.evaluate(V))
    pg.screenshot(path='n_vid.png')
    swipe(pg,300,420);print('up',pg.evaluate(V)['bar'])
    # tap to pause / play, sound
    y=pg.evaluate(f"(()=>{{const v=[...{S}.querySelectorAll('.slide video')].find(x=>!x.paused);if(!v)return 0;const b=v.getBoundingClientRect();return Math.max(b.top,60)+60}})()");print('video at',y)
    if y:
        pg.touchscreen.tap(200,y);pg.wait_for_timeout(700);print('tapped: full screen, plays',pg.evaluate(F));pg.touchscreen.tap(200,y);pg.wait_for_timeout(700);print('again: paused',pg.evaluate(F));pg.touchscreen.tap(200,y);pg.wait_for_timeout(500);pg.evaluate(X);pg.wait_for_timeout(700);print('closed',pg.evaluate(V)['playing'])
    print('err',pg.err)
    pg=startlow(b,True)
    for i in range(2):swipe(pg,620,120)
    print('LOW before tap',pg.evaluate(V)['playing'],pg.evaluate(V)['loaded']);print('  at tap',pg.evaluate(f"(()=>{{const e={S}.elementFromPoint(200,420);return e.nodeName+'.'+e.className+' '+e.closest('.post')?.dataset.code}})()"));pg.touchscreen.tap(*pg.evaluate(f"(()=>{{for(let y=100;y<650;y+=15)if({S}.elementFromPoint(200,y)?.nodeName==='IMG')return [200,y];return [390,300]}})()"));pg.wait_for_timeout(900);print('   sheet',st(pg)['over'],st(pg)['path']);print('LOW after one tap',pg.evaluate(V)['playing'])
    print('LOW full screen plays',pg.evaluate(F));pg.evaluate(X);pg.wait_for_timeout(5500);print('  closed',pg.evaluate(V)['playing'])
    for i in range(5):swipe(pg,620,120);print('  scroll on',pg.evaluate(V)['playing'])
    pg.evaluate('nx.shadowRoot.querySelector(`#app`).scrollTop=0');pg.wait_for_timeout(500);pg.touchscreen.tap(140,100);pg.wait_for_timeout(1200)
    T=f"(()=>{{const v={S}.querySelector('.story video');return [location.pathname,!!v,v&&!v.paused,v&&v.currentTime>0,{S}.getElementById('bar').className].join(' ')}})()"
    print('LOW story',pg.evaluate(T));pg.wait_for_timeout(5000);print('  auto next (video)',pg.evaluate(T));pg.wait_for_timeout(3500);print('  after video',pg.evaluate(T),pg.err)
