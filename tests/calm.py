# Opening and closing comments: nothing may move the page underneath. Swipes on the dark area, on the header, on a short list and right after
# closing; a log of every frame while they open and close. With a second script file: the same for that one, to compare
from nxtest9 import *
for f in sys.argv[1:]:
    if f.endswith('.js'):nxtest.src=open(f).read()
BAD=[]
def ok(n,c,x=''):
    print('  ','OK   ' if c else 'WRONG',n,x)
    if not c:BAD.append(n)
LOG="""()=>{const q=window.__q=[],r=nx.shadowRoot,a=r.getElementById('app'),t0=performance.now();let was='';const go=()=>{if(q!==window.__q)return;
 const s=r.querySelector('.sheet'),d=r.querySelector('.shade'),f=document.querySelector('[data-nx-field]'),x=[...r.querySelectorAll('#feed .post')].find(e=>e.getBoundingClientRect().bottom>200),n=e=>e?Math.round(e.getBoundingClientRect().top):null;
 const o={sheet:n(s),dark:d?+(+getComputedStyle(d).opacity).toFixed(2):null,field:f&&f.isConnected?n(f):null,page:scrollY|0,post:n(x),header:n(r.querySelector('#home .top')),box:a.scrollTop|0,cls:a.className,rows:s?s.querySelectorAll('.com').length:0,path:location.pathname},k=JSON.stringify(o);
 if(k!==was){was=k;q.push({t:Math.round(performance.now()-t0),...o})}requestAnimationFrame(go)};go()}"""
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg=start(b,'early');cdp=pg.context.new_cdp_session(pg)
    touch=lambda t,x=0,y=0:cdp.send('Input.dispatchTouchEvent',{'type':t,'touchPoints':[] if t=='touchEnd' else [{'x':x,'y':y}]})
    def move(y0,y1,n=8,x=200,hold=0):
        touch('touchStart',x,y0)
        for i in range(1,n+1):touch('touchMove',x,y0+(y1-y0)*i/n);W(pg,16)
        if hold:W(pg,hold)
        touch('touchEnd')
    here="[...nx.shadowRoot.querySelectorAll('#feed .post')].find(e=>e.getBoundingClientRect().bottom>200)"
    opn=lambda wait=2000:(pg.evaluate(here+".querySelector('[data-do=talk]').click()"),W(pg,wait))
    y=lambda:pg.evaluate("[scrollY|0,nx.shadowRoot.getElementById('app').scrollTop|0,!!nx.shadowRoot.querySelector('.sheet'),location.pathname]")
    show=lambda n:[print('     ',*x.values()) for x in pg.evaluate('__q')][:0] if 'log' in sys.argv else None
    pg.evaluate("nx.shadowRoot.getElementById('app').scrollTop=900");W(pg,900)
    pg.evaluate(LOG);opn();q=pg.evaluate('__q');show('open');ok('open: feed and page stay where they are',len({(x['page'],x['post'],x['header']) for x in q})==1)
    f=[x for x in q if x['field'] is not None and x['sheet'] is not None];end=q[-1]['sheet'];ok('open: text field never ahead of the sheet',all(x['field']-q[-1]['field']>=x['sheet']-end-3 for x in f),[(x['t'],x['sheet'],x['field']) for x in f[:3]])
    pg.evaluate(LOG);far=lambda:max(x['page'] for x in pg.evaluate('__q'))   # it is put back at once, so look at every frame
    move(60,20);W(pg,500);ok('swipe up on the dark area: page stays',far()==1,far())
    pg.evaluate(LOG);move(115,40);W(pg,500);ok('swipe up on the header: page stays',far()==1,far())
    pg.evaluate("[...nx.shadowRoot.querySelectorAll('.sheet .com')].slice(3).forEach(e=>e.remove());nx.shadowRoot.querySelectorAll('.sheet .in .spin').forEach(e=>e.remove())");pg.evaluate(LOG);move(400,200);W(pg,500);ok('swipe up on a short list: page stays',far()==1,far())
    for gap in (0,60,120,200,300,450):
        if not y()[2]:opn()
        a=y();pg.evaluate(LOG);move(300,480,hold=60);W(pg,gap);move(600,400,n=5);W(pg,1200);c=y();q=pg.evaluate('__q');show('')
        ok(f'closed, next swipe {gap} ms later: only the feed moves',max(x['page'] for x in q)==1 and not c[2] and c[1]>a[1]+50 and c[3]=='/',[a,c,max(x['page'] for x in q)])
    for name in ('x','dark'):
        opn();pg.evaluate(LOG);pg.evaluate("nx.shadowRoot.querySelector('.%s [data-do=back],.%s[data-do=back]').click()"%(('sheet',)*2 if name=='x' else ('shade',)*2));W(pg,1200);q=pg.evaluate('__q');show('')
        half=[x for x in q if x['sheet'] is not None and x['sheet']<740 and x['field'] is None];ok(name+': text field and sheet leave together',not half,half[:2]);ok(name+': slides out',len({x['sheet'] for x in q})>4 and q[-1]['sheet'] is None and q[-1]['path']=='/',[x['sheet'] for x in q][:12])
    opn();T(pg,"r.querySelector('.sheet [aria-label=Close]')");W(pg,120);pg.mouse.click(*pg.evaluate("(()=>{const q="+here+".querySelector('.acts [data-do=talk]').getBoundingClientRect();return [q.x+9,q.y+9]})()"));W(pg,1800);ok('tapped again while they leave: open again',y()[2] and 'comments' in y()[3],y());T(pg,"r.querySelector('.sheet [aria-label=Close]')");W(pg,900)
    W(pg,300);ok('nothing left behind',pg.evaluate("document.documentElement.style.cssText")=='' and not pg.err,pg.err);print('ALL RIGHT' if not BAD else BAD)
