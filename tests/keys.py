# The keyboard (imitated: the visible part gets smaller and Safari pushes it around), holding a message meanwhile, and the question before unsending.
# python3 keys.py [other version of the script]
import mock5
from nxtest9 import *
if len(sys.argv)>1:nxtest.src=open(sys.argv[1]).read()
FAKE="""(()=>{window.__k={h:0,y:0};const v=visualViewport;Object.defineProperty(v,'height',{get:()=>innerHeight-__k.h});Object.defineProperty(v,'offsetTop',{get:()=>__k.y});
__k.set=(h,y)=>{__k.h=h;__k.y=y;v.dispatchEvent(new Event('resize'));v.dispatchEvent(new Event('scroll'))}})()"""
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
    c=b.new_context(viewport={'width':402,'height':714},device_scale_factor=1,has_touch=True,is_mobile=True,color_scheme='dark');c.route('**/*',nxtest.handler);c.add_init_script(FAKE)
    pg=c.new_page();pg.err=[];pg.on('pageerror',lambda e:pg.err.append(str(e)));cdp=c.new_cdp_session(pg);cdp.send('Page.enable');cdp.send('Page.addScriptToEvaluateOnNewDocument',{'source':nxtest.src,'worldName':'us'})
    pg.goto('https://www.instagram.com/direct/inbox/');W(pg,2500);T(pg,"r.querySelector('#inbox [data-thread=\"70002\"]')");W(pg,2500)
    def look(name):
        q=Q(pg,"(()=>{const f=document.querySelector('[role=textbox]').parentElement.getBoundingClientRect(),h=r.querySelector('#thread .top').getBoundingClientRect(),l=[...r.querySelectorAll('#thread .m')].pop().getBoundingClientRect(),t=__k.y,u=__k.y+innerHeight-__k.h;return {see:[t,u],header:Math.round(h.top),lastMessage:Math.round(l.bottom),field:[Math.round(f.top),Math.round(f.bottom)]}})()")
        ok=abs(q['header']-q['see'][0])<=1 and abs(q['field'][1]-q['see'][1])<=1 and q['field'][0]-24<=q['lastMessage']<=q['field'][0]
        print('  ','OK' if ok else 'WRONG',name,q)
    look('closed');pg.locator('[role=textbox]').click();W(pg,150);pg.evaluate('__k.set(340,0)');W(pg,500);look('keyboard, page not moved')
    pg.evaluate('__k.set(340,340)');W(pg,500);look('keyboard, page pushed up');pg.evaluate('__k.set(340,430)');W(pg,500);look('keyboard, pushed too far')
    pg.keyboard.type('Hallo');pg.keyboard.press('Enter');W(pg,1200);look('sent');pg.screenshot(path='keys.png')
    pg.evaluate("document.activeElement.blur()");pg.evaluate('__k.set(0,0)');W(pg,1300);look('closed again')
    pg.locator('[role=textbox]').click();W(pg,120);q=Q(pg,"Math.round(document.querySelector('[role=textbox]').parentElement.getBoundingClientRect().bottom)");print('   second time, before the keyboard is there: field at',q,'(should be 374)');pg.evaluate('__k.set(340,0)');W(pg,400);look('second time')
    # hold a message while the keyboard is open, then the keyboard closes
    q=Q(pg,"(()=>{const q=[...r.querySelectorAll('#thread .m .bb')].pop().getBoundingClientRect();return [q.x+q.width/2,q.y+q.height/2]})()")
    cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':q[0],'y':q[1]}]});W(pg,600);cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]});W(pg,200)
    H=lambda:Q(pg,"(()=>{const l=r.querySelector('.m.lift');if(!l)return 'no menu';const n=[...r.querySelectorAll('#thread .m')].find(x=>x.dataset.m===l.dataset.of)?.querySelector('.bb');return [l.getBoundingClientRect().top|0,n?.getBoundingClientRect().top|0,r.querySelector('.menu').getBoundingClientRect().bottom|0]})()")
    print('   holding: lifted message, its place, end of menu',H());pg.evaluate("document.activeElement.blur()");pg.evaluate('__k.set(0,0)');W(pg,1300);print('   keyboard gone',H())
    # unsend
    B(pg,'moremsg');W(pg,900);pg.locator('[data-o7=Unsend]').click();W(pg,900)
    d=pg.evaluate("(()=>{const e=document.querySelector('[data-yes7]');if(!e)return 'no question';const q=e.getBoundingClientRect(),h=document.elementFromPoint(q.x+q.width/2,q.y+q.height/2);return [q.top|0,innerHeight,getComputedStyle(e).visibility,h===e]})()");print('   Unsend message? button at',d);pg.screenshot(path='unsend.png')
    if d[3] is True:pg.mouse.click(201,d[0]+10);W(pg,2500);print('   ',last(pg,60),'| sheet left open:',Q(pg,"r.getElementById('over').innerHTML.length"),'| still in the chat:',Q(pg,"r.getElementById('thread').textContent.includes('Hallo')"))
    print(pg.err)
