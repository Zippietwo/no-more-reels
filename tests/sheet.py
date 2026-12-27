# Comments: profile pictures at the name, nothing behind the text field (it has no background on the real page), pulling the sheet down closes it.
import mock5
from nxtest9 import *
if len(sys.argv)>1:nxtest.src=open(sys.argv[1]).read()
mock5.mock2.mock.HTML=mock5.mock2.mock.HTML.replace("box-sizing:border-box;background:#0c1014\"><form>","box-sizing:border-box\"><form>")
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg=start(b,'early');cdp=pg.context.new_cdp_session(pg)
    touch=lambda t,x=0,y=0:cdp.send('Input.dispatchTouchEvent',{'type':t,'touchPoints':[] if t in('touchEnd','touchCancel') else [{'x':x,'y':y}]})
    def move(y0,y1,n=12,end=True,x=200,gap=16,hold=0):
        touch('touchStart',x,y0)
        for i in range(1,n+1):touch('touchMove',x,y0+(y1-y0)*i/n);W(pg,gap)
        if hold:W(pg,hold)
        if end:touch('touchEnd')
    def opn():
        if 'comments' not in pg.evaluate('location.pathname'):B(pg,'talk');W(pg,2200)
    I=lambda:Q(pg,"(()=>{const s=r.querySelector('.sheet');if(!s)return 'closed, '+location.pathname;const q=x=>Math.round(x.getBoundingClientRect().top),f=document.querySelector('[data-nx-field]');return {sheet:q(s),field:f?q(f):null,listEnds:Math.round(s.querySelector('.in').getBoundingClientRect().bottom),scrolled:s.querySelector('.in').scrollTop|0}})()")
    opn();print('open',I());print('pictures next to the names, distance',Q(pg,"[...r.querySelectorAll('.sheet .com')].slice(0,5).map(c=>Math.round(c.querySelector('.ava').getBoundingClientRect().top-c.getBoundingClientRect().top))"));pg.screenshot(path='sheet.png')
    move(300,360,hold=150,end=False);print('pulled a bit',I());touch('touchEnd');W(pg,700);print('  let go: back',I())
    move(600,300);W(pg,600);print('list scrolled',I());move(300,360);W(pg,500);print('  pulled down in the middle of the list: only scrolls',I());Q(pg,"r.querySelector('.sheet .in').scrollTop=0");W(pg,200)
    move(300,480,hold=150);W(pg,900);print('pulled far by the list:',I());opn()
    move(115,300,hold=150);W(pg,900);print('pulled by the header:',I());opn()
    move(300,380,n=3,gap=8);W(pg,900);print('quick flick:',I());opn()
    move(300,480,end=False);touch('touchCancel');W(pg,900);print('interrupted: stays',I());print('open again, list scrolls',end=' ');move(600,300);W(pg,500);print(I());B(pg,'back',0,'.sheet');W(pg,900);print('x:',I())
    pg.evaluate("(()=>{const x=nx.shadowRoot.querySelectorAll('#feed .post')[9],a=nx.shadowRoot.querySelector('#app');a.scrollTop+=x.getBoundingClientRect().top-150})()");W(pg,900)
    pg.evaluate("nx.shadowRoot.querySelectorAll('#feed .post')[9].querySelector('[data-do=talk]').click()");W(pg,2500);far=I();print('a post far down:',far,'field in its place' if far['field']==674 and far['listEnds']==674 else 'WRONG');B(pg,'back',0,'.sheet');W(pg,900)
    print('left over',pg.evaluate("document.documentElement.style.cssText"),'feed scrolls',end=' ');move(600,300);W(pg,500);print(Q(pg,"r.getElementById('app').scrollTop|0"),pg.err)
