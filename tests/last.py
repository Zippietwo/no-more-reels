# Opening the app anew goes back to the tab that was open last. Each visit is a new Safari tab with the same storage. python3 last.py
# `log`: what was on screen when, "wait" is the empty screen before the last tab is there
from nxtest9 import *
URL='https://www.instagram.com'
WATCH="""window.log=[];setInterval(()=>{const h=document.querySelector('#nx');if(!h)return;const r=h.shadowRoot,s=!r.getElementById('first').hidden?'wait':['home','profile','post','people','notes','inbox','thread','search'].filter(i=>!r.getElementById(i).hidden).join();if(!log.length||log.at(-1)[1]!==s)log.push([Math.round(performance.now()),s])},10);"""
# Instagram's own buttons come late, or do nothing at first
LATE="""addEventListener('DOMContentLoaded',()=>{const n=document.getElementById('nav');const p=n.parentNode,m=document.createComment('');p.replaceChild(m,n);setTimeout(()=>m.replaceWith(n),1500)});"""
DEAF="""document.addEventListener('click',e=>{if(performance.now()<1500&&!e.target.closest('#nx')){e.stopImmediatePropagation();e.preventDefault()}},true);"""
GONE="""addEventListener('DOMContentLoaded',()=>document.getElementById('nav').remove());"""
def visit(c,path='/',extra='',wait=3000,ref=None):
    pg=c.new_page();pg.err=[];pg.on('pageerror',lambda e:pg.err.append(str(e)));pg.on('console',lambda m:pg.err.append(m.text) if 'new ui' in m.text else None)
    pg.add_init_script(WATCH+extra);cdp=c.new_cdp_session(pg);cdp.send('Page.enable');cdp.send('Page.addScriptToEvaluateOnNewDocument',{'source':nxtest.src,'worldName':'us'})
    pg.goto(URL+path,referer=ref) if ref else pg.goto(URL+path);W(pg,wait);return pg
def say(what,pg,close=True):
    print(f'{what:34}',vis(pg),'| bar',Q(pg,"r.querySelector('#bar .on')?.dataset.do"),'| kept',pg.evaluate("localStorage.getItem('nx-tab')"),'|',' > '.join(f'{t} {s}' for t,s in pg.evaluate('log')),pg.err or '')
    if close:pg.close()
bar=lambda pg,d,w=1500:(tap(pg,f'#bar [data-do={d}]'),W(pg,w))
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
    c=b.new_context(viewport={'width':402,'height':754},has_touch=True,is_mobile=True);c.route('**/*',nxtest.handler)
    say('very first visit',visit(c))
    for d in ('chat','search','me','home'):
        pg=visit(c);bar(pg,'home');bar(pg,d);pg.close();say('left on '+d,visit(c))
    pg=visit(c);bar(pg,'chat')
    tap(pg,'#inbox [data-thread]');W(pg,1500);say('in a chat',pg);say('  opened anew',visit(c))
    print('-- from the reopened messages to every tab, without loading the page')
    for d in ('home','search','me'):
        pg=visit(c);pg.evaluate('window.same=1');bar(pg,d,2500);print('  same page:',pg.evaluate('!!window.same'),end=' ');say(d,pg);pg=visit(c);bar(pg,'home');bar(pg,'chat');pg.close()
    pg=visit(c);pg.go_back();W(pg,1500);say('swiped back',pg,False);pg.reload();W(pg,2500);say('  pulled to refresh',pg)
    print('-- what must not jump')
    pg=visit(c);bar(pg,'chat');pg.close()
    say('link to a post',visit(c,'/p/C0003x/'));say('link to a profile',visit(c,'/jonas_w/'));say('from a page of Instagram',visit(c,'/',ref=URL+'/accounts/login/'))
    print('-- slow Instagram')
    for name,x in (('buttons 1.5 s late',LATE),('buttons deaf for 1.5 s',DEAF)):
        pg=visit(c);bar(pg,'chat');pg.close();say(name,visit(c,extra=x,wait=4500))
    pg=visit(c,extra=LATE,wait=700);pg.screenshot(path='last_wait.png');bar(pg,'home',2500);say('Home tapped while waiting',pg)
    pg=visit(c);bar(pg,'chat');pg.close();say('no buttons at all (login page)',visit(c,extra=GONE,wait=9500))
    print('-- loaded directly on the messages (Safari brings the tab back)')
    pg=visit(c,'/direct/inbox/');bar(pg,'me',3500);say('profile tapped',pg)
