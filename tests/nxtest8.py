import sys,mock3
import nxtest
from nxtest import *
nxtest.handler=lambda r:mock3.handler(r)
if len(sys.argv)>1:nxtest.src=open(sys.argv[1]).read()
Q=lambda pg,js:pg.evaluate(f"()=>{{const r={S};return {js}}}")
def tapb(pg,js):
    x,y=pg.evaluate(f"()=>{{const r={S};const q=({js}).getBoundingClientRect();return [q.x+q.width/2,q.y+q.height/2]}}");pg.mouse.click(x,y)
_tap=tap
def tap(pg,sel,n=0):
    if sel.startswith(('.picks','[data-do=allemoji]','[data-do=answermsg]','[data-do=moremsg]')):tapb(pg,f"r.querySelectorAll('{sel}')[{n}]")
    else:_tap(pg,sel,n)
def M(i):return f"[...r.querySelectorAll('#thread .m')].find(m=>m.dataset.m==='{i}')"
def cen(pg,i,sel='.bb'):Q(pg,f"{M(i)}.querySelector('{sel}').scrollIntoView({{block:'center'}})");pg.wait_for_timeout(350)
def hold(pg,i):
    cen(pg,i);x,y=Q(pg,f"(()=>{{const q={M(i)}.querySelector('.bb').getBoundingClientRect();return [q.x+q.width/2,q.y+q.height/2]}})()");pg.mouse.move(x,y);pg.mouse.down();pg.wait_for_timeout(520);pg.mouse.up();pg.wait_for_timeout(200)
last=lambda pg,n=50:st(pg)['clicks'][-n:]
toast=lambda pg:Q(pg,"[...r.querySelectorAll('.toast')].map(x=>x.textContent).join()")
drafts=lambda pg:pg.evaluate("__nxTest.db.threads.get('70001').list.filter(m=>m.draft).map(m=>(m.mine?'ME ':'THEY ')+m.text.slice(0,40))")
if __name__=='__main__':
  with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg=start(b);tap(pg,'#bar [data-do=chat]');pg.wait_for_timeout(1200);print('inbox line:',Q(pg,"r.querySelector('#inbox .row small').textContent"))
    tap(pg,'#inbox .row',0);pg.wait_for_timeout(6000);print('invented messages:',drafts(pg));pg.screenshot(path='t_end.png')
    if len(sys.argv)>1:sys.exit()
    print('kinds',pg.evaluate("__nxTest.db.threads.get('70001').list.slice(-20).map(m=>m.kind).join()"),'| seen:',Q(pg,"r.querySelector('.seen')?.textContent"))
    for i,n in(('x1','reel'),('x4','many'),('x10','link')):cen(pg,i);pg.wait_for_timeout(500);pg.screenshot(path=f't_{n}.png')
    print('sharp pictures',Q(pg,"[...r.querySelectorAll('.pix')].map(x=>x.querySelectorAll('img').length+(x.querySelector('.big.in')?'sharp':'')).join()"),'asked for',mock3.big)
    # rows map to the right message
    print('row mapping wrong:',pg.evaluate("(()=>{const t=__nxTest.db.threads.get('70001');return t.list.filter(m=>m.kind!=='note').map(m=>[m.id,__nxTest.engine.line(t,m)?.parentElement.dataset.id]).filter(([a,b])=>a!==b)})()"))
    # open a reel: a player on top of the chat, only this one
    L=pg.evaluate("performance.timeOrigin");cen(pg,'x1');tapb(pg,M('x1')+".querySelector('.tile')");pg.wait_for_timeout(900);s=st(pg);print('reel ->',s['path'],s['vis'],'video',Q(pg,"(r.querySelector('#one video')||{}).src"),'text',Q(pg,"r.querySelector('#one').innerText.replace(/\\s+/g,' ').slice(0,90)"));pg.wait_for_timeout(900);pg.screenshot(path='t_open.png')
    tap(pg,'#one [data-do=like]');pg.wait_for_timeout(1500);print(' like',last(pg,20),Q(pg,"r.querySelector('#one [data-do=like]').className"))
    tap(pg,'#one [data-do=share]');pg.wait_for_timeout(1200);q=pg.evaluate("(()=>{const e=document.querySelector('[data-who]'),b=e.getBoundingClientRect();return [getComputedStyle(e).visibility,document.elementFromPoint(b.x+9,b.y+9)===e]})()");pg.screenshot(path='t_send.png');pg.locator('[data-who]').click();pg.locator('[data-sn]').click();pg.wait_for_timeout(1100);print(' send',q,last(pg,22),toast(pg),pg.evaluate("document.querySelectorAll('[data-nx-top]').length"))
    tap(pg,'#one [data-do=talk]');pg.wait_for_timeout(1700);print(' comments',Q(pg,"r.querySelectorAll('.com').length"),'field',pg.evaluate("(()=>{const e=document.querySelector('.port7 textarea'),b=e.getBoundingClientRect();return [Math.round(b.y),getComputedStyle(e).visibility,document.elementFromPoint(b.x+9,b.y+9)===e]})()"),'chat field',pg.evaluate("getComputedStyle(document.querySelector('[role=textbox]')).visibility"));pg.screenshot(path="t_talk.png");print("  old list hidden",pg.evaluate("getComputedStyle(document.querySelector(\".port7 .cm\")).visibility"))
    tap(pg,'.com [data-do=clike]',1);pg.wait_for_timeout(300);pg.locator('.port7 textarea').fill('Schön!');pg.locator('.port7 form button').click();pg.wait_for_timeout(500);print('  ',last(pg,40),'|',Q(pg,"r.querySelector('.com').innerText.replace(/\\n/g,' ')"))
    tap(pg,'.sheet header [data-do=back]');pg.wait_for_timeout(900);s=st(pg);print(' comments closed',s['vis'],s['over'],last(pg,15));tap(pg,'#post [data-do=back]');pg.wait_for_timeout(1300);s=st(pg);print(' back',s['path'],s['vis'],'player',pg.evaluate("document.querySelectorAll('.play7').length"),'reel still on screen',Q(pg,f"(()=>{{const q={M('x1')}.getBoundingClientRect();return q.top>-200&&q.top<754}})()"),'no reload',L==pg.evaluate("performance.timeOrigin"),'field',pg.evaluate("getComputedStyle(document.querySelector('[role=textbox]')).visibility"))
    tap(pg,'#thread [data-do=back]');pg.wait_for_timeout(900);print(' inbox',st(pg)['path']);tap(pg,'#inbox .row',0);pg.wait_for_timeout(1500)
    # card that does nothing: goes by address
    pg=start(b,'early');tap(pg,'#bar [data-do=chat]');pg.wait_for_timeout(1200);tap(pg,'#inbox .row',0);pg.wait_for_timeout(2500)
    pg.evaluate("window.deadCard=1;window.__loc=[]");cen(pg,'x2')
    pg.evaluate("performance.timeOrigin");L=pg.evaluate("performance.timeOrigin");tapb(pg,M('x2')+".querySelector('.tile')");pg.wait_for_timeout(4500);print('dead card -> loads',pg.evaluate("location.pathname"),'new page',L!=pg.evaluate("performance.timeOrigin"),st(pg)['vis'],'picture',Q(pg,"!!r.querySelector('#one img, #one video')"));tap(pg,'#post [data-do=back]');pg.wait_for_timeout(3500);print(' back',st(pg)['path'],st(pg)['vis'],Q(pg,"r.querySelectorAll('.m').length"))
    pg=start(b);tap(pg,'#bar [data-do=chat]');pg.wait_for_timeout(1200);tap(pg,'#inbox .row',0);pg.wait_for_timeout(2500)
    # profile, photo, video, voice, link
    cen(pg,'x11');tapb(pg,M('x11')+".querySelector('.tile')");pg.wait_for_timeout(1500);print('profile ->',st(pg)['path']);pg.evaluate('history.back()');pg.wait_for_timeout(1200)
    cen(pg,'x3');tapb(pg,M('x3')+".querySelector('button')");pg.wait_for_timeout(600);print('photo',Q(pg,"r.querySelector('.look img')?.src"));pg.screenshot(path='t_look.png');tap(pg,'.look [data-do=back]');pg.wait_for_timeout(300);print(' closed',Q(pg,"!r.querySelector('.look')"),st(pg)['path'])
    cen(pg,'x4');tapb(pg,M('x4')+".querySelectorAll('button')[1]");pg.wait_for_timeout(900);print('video plays',Q(pg,"!r.querySelector('.look video').paused"),Q(pg,"Math.round(r.querySelector('.roll').scrollLeft)"));tap(pg,'.look [data-do=back]');pg.wait_for_timeout(300)
    cen(pg,'x5');tapb(pg,M('x5')+".querySelector('button')");pg.wait_for_timeout(900);print('voice',Q(pg,f"{M('x5')}.querySelector('i').style.width"),toast(pg));print('link',Q(pg,f"{M('x10')}.querySelector('a.tile').href+' | '+{M('x10')}.querySelector('p').textContent"),'| once',Q(pg,f"{M('x9')}.innerText.replace(/\\n+/g,' ')"),'| gone',Q(pg,f"{M('x13')}.innerText.replace(/\\n+/g,' ')"),'| quote',Q(pg,f"{M('x12')}.querySelector('.quote').innerText.replace(/\\n+/g,': ')"),'| hearts',Q(pg,f"{M('x12')}.querySelector('.heart').textContent"))
    # react to every kind
    for i in('x1','x2','x3','x5','x9','x12'):
        hold(pg,i);tap(pg,'.picks button',4);pg.wait_for_timeout(1500);print('react',i,'->',last(pg,12),Q(pg,f"{M(i)}.querySelector('.heart')?.textContent"),toast(pg))
    hold(pg,'x14');pg.screenshot(path='t_menu.png');tap(pg,'[data-do=allemoji]');pg.wait_for_timeout(1500);pg.screenshot(path='t_emoji.png');pg.locator('.lay7 [data-e7]').nth(5).click();pg.wait_for_timeout(1500);print('any emoji ->',last(pg,14),Q(pg,f"{M('x14')}.querySelector('.heart')?.textContent"),'sheet gone',Q(pg,"!r.getElementById('over').firstElementChild"))
    hold(pg,'x14');tap(pg,'[data-do=allemoji]');pg.wait_for_timeout(1300);pg.mouse.click(200,150);pg.wait_for_timeout(1300);print('emoji list closed',pg.evaluate("document.querySelectorAll('.lay7').length"),Q(pg,"!r.getElementById('over').firstElementChild"))
    hold(pg,'x12');tap(pg,'[data-do=answermsg]');pg.wait_for_timeout(900);print('reply',last(pg,12),'field',Q(pg,"r.getElementById('thread').style.getPropertyValue('--field')"),pg.evaluate("document.activeElement?.getAttribute('role')"));pg.screenshot(path='t_reply.png')
    pg.keyboard.type('Ja');pg.keyboard.press('Enter');pg.wait_for_timeout(1500);print(' sent',last(pg,8),'drafts',drafts(pg),'last',Q(pg,"[...r.querySelectorAll('.m')].at(-1).innerText"))
    hold(pg,'x14');tap(pg,'[data-do=moremsg]');pg.wait_for_timeout(1200);pg.screenshot(path='t_more.png');pg.locator('[data-o7=Unsend]').click();pg.wait_for_timeout(700);pg.screenshot(path='t_unsend.png');pg.locator('[data-yes7]').click();pg.wait_for_timeout(2500);print('unsend ->',last(pg,12),'gone here',Q(pg,f"!{M('x14')}"),'sheet gone',Q(pg,"!r.getElementById('over').firstElementChild"))
    pg.evaluate("rec7()");pg.wait_for_timeout(700);pg.screenshot(path='t_rec.png');q=pg.evaluate("(()=>{const e=document.querySelector('[data-sendv]'),b=e.getBoundingClientRect(),h=document.elementFromPoint(b.x+5,b.y+5);return [Math.round(b.y),getComputedStyle(e).visibility,h===e]})()");print('recording bar',q);pg.locator('[data-sendv]').click();pg.wait_for_timeout(700);print(' voice',last(pg,10),'text field back',pg.evaluate("getComputedStyle(document.querySelector('[role=textbox]')).visibility"))
    # live
    n=lambda:Q(pg,"r.querySelectorAll('.m').length")
    n0=n();pg.evaluate("sock({__typename:'SlideUQPPNewMessage',message:{__typename:'SlideMessage',message_id:'L1',id:'L1',thread_fbid:'70001',sender_fbid:'"+mock3.fb('mara.klein')+"',timestamp_ms:String(Date.now()),text_body:'Live!',content:{__typename:'SlideMessageText',text_body:'Live!'}}})");pg.wait_for_timeout(300);print('live message',n()-n0,Q(pg,"[...r.querySelectorAll('.m')].at(-1).innerText"))
    pg.evaluate("sock({__typename:'SlideUQPPCreateReaction',message_id:'L1',reaction:{reaction:'👍',sender_fbid:'1000'}})");pg.wait_for_timeout(200);a=Q(pg,f"{M('L1')}.querySelector('.heart')?.textContent");pg.evaluate("sock({__typename:'SlideUQPPDeleteReaction',message_id:'L1',reaction:{sender_fbid:'1000'}})");pg.wait_for_timeout(200);print('live reaction',a,'->',Q(pg,f"{M('L1')}.querySelector('.heart')?.textContent"));pg.evaluate("sock({__typename:'SlideUQPPDeleteMessage',message_id:'L1'})");pg.wait_for_timeout(200);print('live unsend',n()-n0)
    pg.evaluate("window.noSock=1;ms.insertAdjacentHTML('beforeend',bub('Nur auf der Seite',0))");pg.wait_for_timeout(3500);print('page only (no data)',drafts(pg));pg.wait_for_timeout(3000);print(' not doubled',len(drafts(pg)),pg.err)
