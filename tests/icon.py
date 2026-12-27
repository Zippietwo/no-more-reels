from nxtest9 import *
import sys
if len(sys.argv)>1:nxtest.src=open(sys.argv[1]).read()
nxtest.src=nxtest.src.replace('setTimeout(() => location.reload(), 260)','setTimeout(() => { window.nxReload = 1; }, 260)')
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg=start(b,'early');cdp=pg.context.new_cdp_session(pg)
    touch=lambda t,x=0,y=0:cdp.send('Input.dispatchTouchEvent',{'type':t,'touchPoints':[] if t=='touchEnd' else [{'x':x,'y':y}]})
    C=lambda:Q(pg,"(()=>{const e=r.getElementById('pull'),q=(e.querySelector('svg')||e).getBoundingClientRect(),t=r.getElementById('tray').getBoundingClientRect();return [Math.round(q.x+q.width/2),Math.round(q.y+q.height/2),+(+getComputedStyle(e).opacity).toFixed(2),'stories at',Math.round(t.top)]})()")
    touch('touchStart',200,300);out=[]
    for i in range(1,17):
        touch('touchMove',200,300+i*11);W(pg,16)
        if i in(3,6,9,12,16):out.append(C());pg.screenshot(path=f'ic{i}.png',clip={'x':0,'y':0,'width':402,'height':330})
    print('pulling',out);touch('touchEnd');out=[]
    for i in range(9):
        W(pg,90)
        try:out.append(C()[:3])
        except Exception as e:out.append('page gone')
        if i in(2,5):
            try:pg.screenshot(path=f'icgo{i}.png',clip={'x':0,'y':0,'width':402,'height':330},timeout=1500)
            except Exception:pass
    print('refreshing',out,pg.evaluate('window.nxReload'),pg.err)
    pg=start(b,'early');cdp=pg.context.new_cdp_session(pg);touch('touchStart',200,300)
    for i in range(1,9):touch('touchMove',200,300+i*10);W(pg,16)
    print('short pull',C());touch('touchEnd');W(pg,100);print('  going back',C());W(pg,400);print('  back',C(),'left over styles',Q(pg,"[...r.querySelectorAll('#home > *')].map(x=>x.getAttribute('style')||'').join('')"),pg.evaluate('window.nxReload'))
    for path in ('/direct/inbox/','/notifications/','/mara.klein/'):
        pg.goto('https://www.instagram.com'+path);W(pg,2500);touch('touchStart',200,400)
        for i in range(1,14):touch('touchMove',200,400+i*11);W(pg,16)
        pg.screenshot(path='ic_'+path.strip('/').split('/')[0]+'.png',clip={'x':0,'y':0,'width':402,'height':330});touch('touchEnd');W(pg,500);print(path,Q(pg,"r.getElementById('pull').className"),pg.evaluate('window.nxReload'),pg.err)
