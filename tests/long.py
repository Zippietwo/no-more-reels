# Safari's large address bar (imitated): the page itself scrolls until the bar is small, then the box takes over. Nothing on the screen may jump
from nxtest9 import *
BAD=[]
def ok(n,c,x=''):
    print('  ','OK   ' if c else 'WRONG',n,x)
    if not c:BAD.append(n)
V="""(()=>{const r=nx.shadowRoot,a=r.querySelector('#app'),v=['home','profile','post','people','notes','inbox','thread','search'].find(n=>!r.getElementById(n).hidden),s=r.getElementById(v),t=s.querySelector('.top'),x=[...s.querySelectorAll('.post,.row')].find(e=>e.getBoundingClientRect().bottom>200);
return {long:a.classList.contains('long'),page:scrollY|0,box:a.scrollTop|0,view:v,top:t&&Math.round(t.getBoundingClientRect().top),mark:x&&(x.dataset.code||x.dataset.thread||x.dataset.user),at:x&&Math.round(x.getBoundingClientRect().top),low:r.querySelector('#bar').classList.contains('low'),play:[...r.querySelectorAll('.slide video')].filter(v=>!v.paused).length,wide:document.documentElement.scrollWidth}})()"""
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg=start(b,'early');cdp=pg.context.new_cdp_session(pg);S=lambda:pg.evaluate(V)
    def bar(large):pg.evaluate("h=>{nx.shadowRoot.getElementById('tall').style.height=h}",'calc(100vh + 40px)' if large else '100vh');W(pg,500)
    touch=lambda t,x=0,y=0:cdp.send('Input.dispatchTouchEvent',{'type':t,'touchPoints':[] if t=='touchEnd' else [{'x':x,'y':y}]})
    def drag(x0,y0,x1,y1,n=12,wait=900):
        touch('touchStart',x0,y0)
        for i in range(1,n+1):touch('touchMove',x0+(x1-x0)*i/n,y0+(y1-y0)*i/n);W(pg,16)
        touch('touchEnd');W(pg,wait)
    same=lambda a,c:a['mark']==c['mark'] and abs(a['at']-c['at'])<2 and c['top'] in (0,None)
    ok('small bar: the box scrolls',not S()['long'],S());bar(True);s=S();ok('large bar: the page scrolls',s['long'] and s['page']==1 and s['wide']==402,s)
    drag(200,600,200,200);drag(200,600,200,200);a=S();ok('finger moves the page, header stays, task bar hides',a['page']>400 and a['box']==0 and a['top']==0 and a['low'],a);pg.screenshot(path='lo1.png')
    bar(False);c=S();ok('bar small: the box takes over, nothing jumps',not c['long'] and c['page']==1 and same(a,c),c);pg.screenshot(path='lo2.png')
    # The page still rolls after a swipe when the bar is small: it rolls on as it is. The next finger is taken over by the script and gets the box
    LOG="""()=>{const q=window.__q=[],r=nx.shadowRoot,a=r.querySelector('#app'),x=[...r.querySelectorAll('#feed .post')].find(e=>e.getBoundingClientRect().bottom>200);
      const go=()=>{if(q!==window.__q)return;q.push([q.length,a.className,scrollY|0,a.scrollTop|0,Math.round(x.getBoundingClientRect().top),Math.round(r.querySelector('#home .top').getBoundingClientRect().top)]);if(q.length<300)requestAnimationFrame(go)};go()}"""
    roll=lambda:pg.evaluate("()=>{const d=document.documentElement;let v=12;const go=()=>{d.scrollTop+=v;v*=.985;if(v>1.2&&!d.classList.contains('stop'))requestAnimationFrame(go)};go()}")
    bar(True);pg.evaluate(LOG);roll();W(pg,150);pg.evaluate("nx.shadowRoot.getElementById('tall').style.height='100vh'");W(pg,250);s=S()
    ok('bar small, page rolls on by itself, next finger is kept from it',s['long'] and pg.evaluate("document.documentElement.style.overflow")=='hidden',s)
    W(pg,3200);c=S();q=pg.evaluate('__q');steps=[q[i][4]-q[i+1][4] for i in range(len(q)-1)]
    ok('rest: the box takes over, nothing jumps',not c['long'] and c['page']==1 and all(-1<=v<=40 for v in steps) and all('roll' not in x[1] for x in q),[c,min(steps),max(steps)])
    bar(True);pg.evaluate(LOG);roll();W(pg,150);pg.evaluate("nx.shadowRoot.getElementById('tall').style.height='100vh'");W(pg,250)
    touch('touchStart',200,300)
    for i in range(1,13):touch('touchMove',200,300+i*15);W(pg,16)
    touch('touchEnd');W(pg,300);pg.evaluate("document.documentElement.classList.add('stop')");W(pg,3400);pg.evaluate("document.documentElement.classList.remove('stop')")
    q=pg.evaluate('__q');took=next(i for i,x in enumerate(q) if 'roll' in x[1]);steps=[q[i][4]-q[i+1][4] for i in range(took-1,len(q)-1)]
    ok('finger while it rolls: no jump, the list follows the finger and rolls on up',steps[0]<30 and min(steps)>-60 and sum(steps)<-100 and all(x[5]==0 for x in q),[q[took-1:took+3],steps[:16],sum(steps)])
    c=S();ok('afterwards the page is back in its place',c['page']==1 and not c['long'] and not pg.evaluate("nx.shadowRoot.querySelector('#app').classList.contains('roll')||nx.style.height"),c)
    drag(200,600,200,300);d=S();ok('the box scrolls on',d['box']>c['box'] and d['page']==1);bar(True);c=S();ok('bar large again: nothing jumps',c['long'] and same(d,c),c)
    for _ in range(8):
        if S()['play']:break
        drag(200,600,200,350)
    s=S();ok('videos play',s['play']==1,s)
    here=lambda q:pg.evaluate("q=>[...nx.shadowRoot.querySelectorAll('#feed .post')].find(e=>e.getBoundingClientRect().bottom>200).querySelector(q).click()",q)
    here('[data-do=talk]');W(pg,1500);c=S();ok('comments: the box is back, nothing jumps',not c['long'] and same(s,c),c);T(pg,"r.querySelector('.sheet [data-do=back]')");W(pg,1200);c=S();ok('closed: as before',c['long'] and same(s,c),c)
    drag(200,600,200,300);a=S()['low'];drag(200,300,200,340);c=S()['low'];drag(200,300,200,420);ok('button bar: stays away after 40 points up, comes back after 120 more',a and c and not S()['low'],[a,c,S()['low']])
    s=S();here('.who [data-user]');W(pg,1800);c=S();ok('profile starts at its top',c['view']=='profile' and c['long'] and c['page']==1,c);drag(200,600,200,200);pg.go_back();W(pg,1200);c=S();ok('back: home is where it was',same(s,c),[s,c])
    drag(200,300,200,420);T(pg,"r.querySelector('#bar [data-do=home]')");W(pg,1200);ok('home button goes to the top',S()['page']==1,S()['page'])
    drag(200,300,200,370,wait=600);ok('short pull springs back',S()['page']==1);org=pg.evaluate('performance.timeOrigin');drag(200,300,200,520,wait=2500);ok('long pull refreshes',pg.evaluate('performance.timeOrigin')!=org)
    bar(True);T(pg,"r.querySelector('#bar [data-do=chat]')");W(pg,1500);c=S();print('   inbox',c);T(pg,"r.querySelector('#inbox [data-thread]')");W(pg,2000);c=S();ok('chat has its own scroller',c['view']=='thread' and not c['long'] and c['page']==1,c)
    pg.go_back();W(pg,1200);ok('back in the list of chats',S()['view']=='inbox' and S()['page']<=1,S())
    ok('no errors',not pg.err,pg.err);print('ALL RIGHT' if not BAD else BAD)
