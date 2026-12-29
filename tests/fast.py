# The chat, tapped at different speeds with real touches: open, back, another chat, reels, photos, hearts, menus, sending. The old page is quick, slow, or slow and keeps showing what was there before.
# python3 fast.py [part of a name] [other version of the script]
import mock5,sys,time
from nxtest9 import *
import nxtest
ARG=[a for a in sys.argv[1:] if not a.endswith('.js')];JSF=[a for a in sys.argv[1:] if a.endswith('.js')]
if JSF:nxtest.src=open(JSF[0]).read()
H=mock5.mock2.mock.HTML
a="function go(){"
assert a in H
# slow7: how long the old page needs to build a page of its messages. stale7: until then it still shows the one before
H=H.replace(a,"function go(){clearTimeout(window.goT7);if(window.slow7&&!window.now7&&/^\\/direct\\//.test(location.pathname)){if(!window.stale7)main.innerHTML='';window.goT7=setTimeout(()=>{window.now7=1;try{go()}finally{window.now7=0}},slow7);return}",1)
a="if(b.dataset.x7==='React to'){";assert a in H
H=H.replace(a,"if(b.dataset.x7==='React to'&&!b.late7){b.late7=1;setTimeout(()=>{if(b.isConnected)b.click();b.late7=0},400);return}"+a,1)
# slowReel7: the player of a reel opens empty, with only its closing button, and is filled that much later (seen on the real page)
a="LOG('CARD');if(window.deadCard)return;";assert a in H
H=H.replace(a,a+"if(window.slowReel7&&!c.late7){main.insertAdjacentHTML('beforeend','<div class=\"play7 shell7\" style=\"position:fixed;inset:0;background:#000\"><div role=button data-pc style=\"position:fixed;left:16px;top:33px\"><svg aria-label=Close width=24 height=24></svg></div></div>');setTimeout(()=>{const s=document.querySelector('.shell7');if(!s)return;c.late7=1;c.click();c.late7=0;setTimeout(()=>s.remove(),700)},slowReel7);return}",1)
mock5.mock2.mock.HTML=H
GAPS=(60,150,300,700);BAD=[];N=[0]
A,B2='70001','70002'
class Chat:
    def __init__(s,b,slow,stale,at='/direct/inbox/'):
        s.slow=slow;s.pg=pg=start(b,'early',at);W(pg,900);pg.evaluate(f"window.slow7={slow};window.stale7={int(stale)};window.here7=1")
        s.toasts=[];pg.evaluate("window.toasts7=[];new MutationObserver(l=>l.forEach(x=>x.addedNodes.forEach(n=>n.className==='toast'&&toasts7.push(n.textContent)))).observe(nx.shadowRoot,{childList:true,subtree:true})")
        pg.evaluate("window.seen7=[];setInterval(()=>{const m=document.documentElement.dataset.nxMode;if(m!=='new'&&seen7.at(-1)!==m)seen7.push(m);if([...document.querySelectorAll('.lay7')].some(e=>getComputedStyle(e).visibility==='visible')&&!window.may7)window.flash7=1},16)")
    def at(s,js):return Q(s.pg,f"(()=>{{const e={js};if(!e)return null;const q=e.getBoundingClientRect();return [q.x+q.width/2,q.y+q.height/2]}})()")
    def tap(s,js):
        q=s.at(js) if isinstance(js,str) else js
        if not q:return None
        s.pg.touchscreen.tap(*q);return q
    def row(s,k):return s.tap(f"r.querySelector('#inbox [data-thread=\"{k}\"]')")
    def back(s):return s.tap("r.querySelector('#thread [data-do=back]')")
    def msg(s,i,sel='.bb'):return f"r.querySelector('#thread [data-m=\"{i}\"] {sel}')"
    def show(s,i):Q(s.pg,f"(()=>{{const e=r.querySelector('#thread [data-m=\"{i}\"]');if(e)e.scrollIntoView({{block:'center'}})}})()");W(s.pg,60)
    def till(s,js,ms=6000):
        t=time.time()
        while time.time()-t<ms/1000:
            try:
                if s.pg.evaluate(f"()=>{{const r=nx.shadowRoot,T=__nxTest;return !!({js})}}"):return True
            except Exception:pass
            W(s.pg,30)
        return False
    def open(s,k=A):s.row(k);s.till(f"location.pathname.includes('{k}')&&r.querySelector('#thread .m')");W(s.pg,s.slow+700)
    def state(s):
        try:return s.pg.evaluate("()=>{const r=nx.shadowRoot;return {view:__nxTest.route().view,path:location.pathname,same:!!window.here7,mode:document.documentElement.dataset.nxMode,over:r.getElementById('over').innerHTML.length>0,toasts:window.toasts7||[],classic:window.seen7||[],flash:!!window.flash7,title:r.querySelector('#thread h1')?.textContent,play:document.querySelectorAll('.play7').length,clicks:old.clicks.filter(c=>/REACT|SENT|REPLY|CARD|INFO|UNSENT/.test(c))}}")
        except Exception as e:return {'broken':str(e)[:90]}
def clean(z,path,**k):
    q=z.state();bad=[]
    if 'broken' in q:return q
    if q['path']!=path:bad.append('at '+q['path'])
    if not q['same']:bad.append('PAGE RELOADED')
    if q['mode']!='new' or q['classic']:bad.append('old page shown')
    if q['over']!=k.get('over',False):bad.append('something lies on top' if q['over'] else 'nothing on top')
    if q['play']:bad.append('player left open')
    if q['toasts']!=k.get('toasts',[]):bad.append(str(q['toasts']))
    if q['flash']:bad.append("Instagram's own menu flashed")
    if z.pg.err:bad.append(str(z.pg.err)[:200])
    if 'clicks' in k and q['clicks']!=k['clicks']:bad.append(str(q['clicks']))
    if 'title' in k and q['title']!=k['title']:bad.append('title '+str(q['title']))
    return bad
I,TA,TB='/direct/inbox/','/direct/t/70001/','/direct/t/70002/'
T_={}
def test(f):T_[f.__name__.replace('_',' ')]=f;return f
@test
def row_tapped_twice_then_back(z,g):
    if g>300:return []          # by then the chat is there, and a tap means what lies under the finger
    q=z.row(A);W(z.pg,g);z.pg.touchscreen.tap(*q);z.till("r.querySelector('#thread .chat')");W(z.pg,1500+z.slow);r=clean(z,TA);
    if r:return r
    z.back();W(z.pg,1200+z.slow);return clean(z,I)
@test
def chat_tapped_twice_on_a_busy_phone(z,g):
    # the page is busy for 0.9 s once the chat is painted: the second tap comes early, but is only handled long after
    if g>300:return []
    Q(z.pg,"new MutationObserver((l,o)=>{if(!r.querySelector('#thread .m'))return;o.disconnect();const t=performance.now();while(performance.now()-t<900);}).observe(r.getElementById('thread'),{childList:true,subtree:true})")
    q=z.at(f"r.querySelector('#inbox [data-thread=\"{A}\"]')");c=z.pg.context.new_cdp_session(z.pg);t=time.time()
    for at in (t,t+.03+g/1000):                                # with the time of the finger: Chrome takes the second one only once the page answers again
        for kind,when,pts in (('touchStart',at,[{'x':q[0],'y':q[1]}]),('touchEnd',at+.03,[])):c.send('Input.dispatchTouchEvent',{'type':kind,'touchPoints':pts,'timestamp':when})
    W(z.pg,2500+z.slow);r=clean(z,TA,clicks=[])
    return r+(['zoomed'] if z.pg.evaluate('visualViewport.scale')!=1 else [])
@test
def something_wide_under_the_finger(z,g):
    # Safari zooms in on what lies under the second tap unless that is as wide as the screen. A tap beside the first one still counts
    if g>150:return []
    q=z.row(A);z.till("!r.getElementById('thread').hidden");w=lambda:Q(z.pg,f"r.elementFromPoint({q[0]},{q[1]}).getBoundingClientRect().width/innerWidth")
    a=w();W(z.pg,900);b=Q(z.pg,"!r.getElementById('cover').hidden");W(z.pg,1500+z.slow)
    p=z.back();z.till("!r.getElementById('inbox').hidden");W(z.pg,g);z.pg.touchscreen.tap(p[0]+330,p[1]);W(z.pg,600)
    c=z.state();return ([] if a==1 and not b else [f'wide {a}, still there {b}'])+([] if c['clicks'] or c['path']!=I or c['toasts'] or c['over'] else ['the tap beside it was lost'])
@test
def something_wide_under_back_and_the_bar(z,g):
    # these buttons are narrow themselves, so there it has to lie at once. Tapping the next button of the bar right away still works
    if g>150:return []
    w=lambda q:Q(z.pg,f"r.elementFromPoint({q[0]},{q[1]}).getBoundingClientRect().width/innerWidth");z.open();bad=[]
    q=z.back();a=w(q);z.till("!r.getElementById('inbox').hidden");W(z.pg,1200+z.slow)
    if a!=1:bad.append(f'back {a}')
    q=z.tap("r.querySelector('#bar [data-do=home]')");a=w(q);W(z.pg,1500+z.slow)
    if a!=1 or z.state()['view']!='home':bad.append(f'home {a}')
    p=z.at("r.querySelector('#bar [data-do=home]')");z.tap("r.querySelector('#bar [data-do=search]')");W(z.pg,g);z.pg.touchscreen.tap(*p);W(z.pg,1500+z.slow)
    if z.state()['view']!='home':bad.append('the next button was lost')
    return bad+(z.pg.err and [str(z.pg.err)[:200]] or [])
@test
def two_chats_tapped(z,g):
    p=z.at(f"r.querySelector('#inbox [data-thread=\"{B2}\"]')");z.row(A);W(z.pg,g);
    if g<200:z.pg.touchscreen.tap(*p)
    W(z.pg,2500+z.slow);q=z.state()
    if q.get('view')!='thread':return q
    z.back();W(z.pg,1200+z.slow);return clean(z,I)
@test
def in_and_out_and_into_another(z,g):
    for k in (A,B2,A,B2):
        p=z.at(f"r.querySelector('#inbox [data-thread=\"{k}\"]')")
        if not p:return ['no list',z.state()]
        z.pg.touchscreen.tap(*p)
        if not z.till("r.querySelector('#thread:not([hidden]) .chat')&&location.pathname.includes('"+k+"')"):return ['chat did not open',z.state()]
        W(z.pg,g);z.back()
        if not z.till("!r.getElementById('inbox').hidden"):return ['back did nothing',z.state()]
        W(z.pg,g)
    z.row(A);W(z.pg,2500+z.slow);return clean(z,TA,title='Mara Klein')
@test
def back_tapped_twice(z,g):
    if g>300:return []
    z.open();q=z.back();W(z.pg,g);z.pg.touchscreen.tap(*q);W(z.pg,1500+z.slow);return clean(z,I)
@test
def info_tapped_twice(z,g):
    z.open(B2);q=z.tap("r.querySelector('#thread .top button[data-do=chatinfo]')");W(z.pg,g);z.pg.touchscreen.tap(*q);W(z.pg,1500);q=z.state()
    return [x for x in clean(z,TB) if x!='player left open']+([] if 'INFO' in q['clicks'] else ['info not opened'])
@test
def info_right_after_opening(z,g):
    z.row(B2);z.till("r.querySelector('#thread:not([hidden]) .chat')");W(z.pg,g);z.tap("r.querySelector('#thread .top button[data-do=chatinfo]')");W(z.pg,2000+z.slow);return clean(z,TB,clicks=['INFO'])
@test
def reel_right_after_opening(z,g):
    z.row(A);z.till("r.querySelector('#thread:not([hidden]) [data-m=x20] .tile')");W(z.pg,g+230);z.tap(z.msg('x20','.tile'));W(z.pg,3500+z.slow);q=z.state()
    return [] if q.get('same') and q['view']=='post' and q['path']==TA and not q['toasts'] else [q]
@test
def reel_then_back_before_it_opens(z,g):
    z.open();z.show('x20');z.tap(z.msg('x20','.tile'));W(z.pg,360+g);
    if z.state()['view']!='thread':return []
    z.back();W(z.pg,4500)
    return clean(z,I)
@test
def reel_on_a_slow_connection(z,g):
    if g>60:return []
    z.open();z.pg.evaluate('window.slowReel7=5500');z.show('x20');z.tap(z.msg('x20','.tile'))
    if not z.till("T.route().view==='post'",9000):return ['reel did not open',z.state()]
    if z.pg.evaluate("!window.here7"):return ['PAGE RELOADED']
    W(z.pg,400);z.tap("r.querySelector('#post [data-do=back]')");W(z.pg,2500);r=clean(z,TA)
    if r:return r
    z.tap(z.msg('x20','.tile'));W(z.pg,3500);z.back();W(z.pg,4000);return clean(z,I)
@test
def reel_then_back_twice(z,g):
    z.open();z.show('x20');q=z.at("r.querySelector('#thread [data-do=back]')");z.tap(z.msg('x20','.tile'));W(z.pg,420);z.pg.touchscreen.tap(*q);W(z.pg,max(g,400));z.pg.touchscreen.tap(*q);W(z.pg,5000);return clean(z,I)
@test
def reel_open_close_again(z,g):
    z.open();z.show('x20')
    for i in range(3):
        z.tap(z.msg('x20','.tile'))
        if not z.till("T.route().view==='post'",9000):return ['reel did not open',i,z.state()]
        W(z.pg,g);z.tap("r.querySelector('#post [data-do=back]')")
        if not z.till("T.route().view==='thread'",1500):return ['reel did not close',i,z.state()]
        W(z.pg,g)
    W(z.pg,2500);r=clean(z,TA)
    if r:return r
    z.back();W(z.pg,1300+z.slow);return clean(z,I)
@test
def reel_back_tapped_twice(z,g):
    if g>300:return []
    z.open();z.show('x20');z.tap(z.msg('x20','.tile'));z.till("T.route().view==='post'",9000);W(z.pg,300);q=z.tap("r.querySelector('#post [data-do=back]')");W(z.pg,g);z.pg.touchscreen.tap(*q);W(z.pg,3000);return clean(z,TA)
@test
def photo_open_close_then_back(z,g):
    z.open();z.show('x3');z.tap(z.msg('x3','button'));z.till("r.querySelector('.look')");W(z.pg,g);z.tap("r.querySelector('.look .x')");W(z.pg,g);z.back();W(z.pg,1500+z.slow);q=z.state()
    return clean(z,I)
@test
def photo_x_tapped_twice(z,g):
    if g>300:return []
    z.open();z.show('x3');z.tap(z.msg('x3','button'));z.till("r.querySelector('.look')");W(z.pg,350);q=z.tap("r.querySelector('.look .x')");W(z.pg,g);z.pg.touchscreen.tap(*q);W(z.pg,1500);return clean(z,TA)
def hold(z,i):
    q=z.at(z.msg(i));c=getattr(z,'cdp',None) or z.pg.context.new_cdp_session(z.pg);z.cdp=c
    c.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':q[0],'y':q[1]}]});W(z.pg,430);c.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]})
@test
def hearts_on_several(z,g):
    z.open();z.show('x14');want=[]
    for i in ('x11','x12','x14'):
        q=z.at(z.msg(i))
        if not q or not 60<q[1]<680:continue
        z.pg.touchscreen.tap(*q);W(z.pg,70);z.pg.touchscreen.tap(*q);W(z.pg,g);want.append('REACT \u2764 '+i)
    W(z.pg,5500);return clean(z,TA,clicks=want)
@test
def heart_then_back(z,g):
    z.open();z.show('x14');q=z.at(z.msg('x14'));z.pg.touchscreen.tap(*q);W(z.pg,70);z.pg.touchscreen.tap(*q);W(z.pg,g);z.back();W(z.pg,3500+z.slow);return clean(z,I,clicks=['REACT \u2764 x14'])
@test
def heart_right_after_opening(z,g):
    z.row(B2);z.till("r.querySelector('#thread:not([hidden]) [data-m=g56]')");W(z.pg,g+230);q=z.at(z.msg('g56'));z.pg.touchscreen.tap(*q);W(z.pg,70);z.pg.touchscreen.tap(*q);W(z.pg,5000+z.slow);return clean(z,TB,clicks=['REACT \u2764 g56'])
@test
def hold_close_hold_again(z,g):
    z.open();z.show('x14')
    for i in range(3):
        hold(z,'x14')
        if not z.till("r.querySelector('.picks')",600):return ['menu did not open',i]
        W(z.pg,g);z.pg.touchscreen.tap(20,400);W(z.pg,g)
        if z.state()['over']:return ['menu did not close',i]
    return clean(z,TA)
@test
def own_menu_cancelled_then_hold(z,g):
    z.open();z.show('x14');hold(z,'x14');W(z.pg,150);z.pg.evaluate('window.may7=1');z.tap("r.querySelector('[data-do=moremsg]')");W(z.pg,g);z.pg.touchscreen.tap(20,400);W(z.pg,g);z.pg.evaluate('window.may7=0')
    if z.state()['over']:W(z.pg,600)
    hold(z,'x14');W(z.pg,1500);return clean(z,TA,over=True) if Q(z.pg,"!!r.querySelector('.picks')") else ['the new menu vanished',z.state()]
@test
def reply_right_after_opening(z,g):
    z.row(B2);z.till("r.querySelector('#thread:not([hidden]) [data-m=g56]')");W(z.pg,g+230);hold(z,'g56');W(z.pg,120);z.tap("r.querySelector('[data-do=answermsg]')");W(z.pg,1500+z.slow);return clean(z,TB,clicks=['REPLYTO g56'])
@test
def sending_fast(z,g):
    z.open();f=z.pg.locator('[role=textbox]');f.click()
    for t in ('ja','ja','nein','ja'):z.pg.keyboard.type(t);z.pg.keyboard.press('Enter');W(z.pg,g)
    W(z.pg,3500);l=z.pg.evaluate("__nxTest.db.threads.get('70001').list.slice(-5).map(m=>m.text)");return ([] if l[1:]==['ja','ja','nein','ja'] and l[0]!='ja' else [l])+clean(z,TA)
@test
def chats_do_not_mix(z,g):
    z.open(A);z.back();z.till("!r.getElementById('inbox').hidden");W(z.pg,g);z.row(B2);W(z.pg,4500+z.slow)
    l=z.pg.evaluate("[...__nxTest.db.threads.values()].flatMap(t=>t.list.filter(m=>m.draft).map(m=>t.title+': '+m.text.slice(0,30)))");m=z.pg.evaluate("__nxTest.db.threads.get('70002').list.length");return (['wrong messages',l] if l else [])+clean(z,TB,title='Wandergruppe')
@test
def bar_tapped_wildly(z,g):
    z.pg.evaluate("localStorage.setItem('nx-tab','home')");z.pg.goto('https://www.instagram.com/');W(z.pg,2500);z.pg.evaluate(f"window.slow7={z.slow};window.here7=1")
    for k in ('chat','chat'):z.tap(f"r.querySelector('#bar [data-do={k}]')");W(z.pg,g)
    z.till("r.querySelector('#inbox [data-thread]')");W(z.pg,g);z.row(A);z.till("r.querySelector('#thread:not([hidden]) .chat')");W(z.pg,g+100);z.back();z.till("!r.getElementById('inbox').hidden");W(z.pg,500);z.pg.go_back();W(z.pg,900);return clean(z,'/')
# Taps around at random, 40 to 600 ms apart, and then looks whether everything still works
WILD="#inbox:not([hidden]) [data-thread],#thread:not([hidden]) [data-do=back],#thread:not([hidden]) .chat .bb,#post:not([hidden]) [data-do=back],#post:not([hidden]) [data-do=like],.look .x,.picks [data-react],[data-do=answermsg],.shade"
def wild(b,seed,slow,stale,taps=70):
    import random
    k=random.Random(seed);z=Chat(b,slow,stale);did=[]
    for i in range(taps):
        q=z.pg.evaluate("([s,u])=>{const r=window.nx&&nx.shadowRoot;if(!r)return 'gone';const l=[...r.querySelectorAll(s)].map(e=>{const q=e.getBoundingClientRect(),x=q.x+q.width/2,y=q.y+Math.min(q.height/2,300);return [e,x,y]}).filter(([e,x,y])=>e.nodeName!=='A'&&x>0&&x<402&&y>5&&y<660&&(h=>h&&(h===e||e.contains(h)))(r.elementFromPoint(x,y)));if(!l.length)return null;const [e,x,y]=l[Math.floor(u*l.length)];return [x,y,(e.dataset.do||e.dataset.thread||e.className)+'']}",[WILD,k.random()])
        if q=='gone':return z,['PAGE RELOADED after',did[-6:]]
        if q and k.random()<.25 and q[2].startswith('bb'):hold_(z,q)
        elif q:z.pg.touchscreen.tap(q[0],q[1])
        did.append(q and q[2]);W(z.pg,k.choice((40,80,120,200,350,600)))
        if not z.pg.evaluate("!!window.here7"):return z,['PAGE RELOADED after',did[-6:]]
    W(z.pg,5000)
    for i in range(6):                                     # and out again, one calm step at a time
        v=z.state()
        if v.get('view')=='inbox':break
        if v.get('over'):z.tap("r.querySelector('.look .x')||r.querySelector('.shade')")
        else:z.tap("r.querySelector('#post:not([hidden]) [data-do=back],#thread:not([hidden]) [data-do=back]')")
        W(z.pg,1500+slow)
    z.row(B2);W(z.pg,2500+slow);q=z.state();q['toasts']=0;return z,[x for x in clean(z,TB,title='Wandergruppe') if not x.startswith('[')]+[str(t) for t in z.pg.evaluate('toasts7') if 'You left the chat' not in t]
def hold_(z,q):
    c=getattr(z,'cdp',None) or z.pg.context.new_cdp_session(z.pg);z.cdp=c
    c.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':q[0],'y':q[1]}]});W(z.pg,430);c.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]})
if __name__=='__main__':
  want=ARG[0] if ARG else '';quick=len(ARG)>1
  with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
    for name,f in T_.items():
        if want and want not in name:continue
        for mode,slow,stale in (('quick',0,0),('slow',900,0),('stale',900,1)):
            for g in GAPS:
                if g==700 and slow:continue
                z=None;N[0]+=1
                try:z=Chat(b,slow,stale);r=f(z,g)
                except Exception as e:r=['test broke: '+str(e)[:160]]
                if r:BAD.append((name,mode,g));print('WRONG',name,'| old page',mode,'|',g,'ms |',r,flush=True)
                if z:z.pg.context.close()
        print('   ',name,'done',flush=True)
    for seed in range(12) if not want or want=='wild' or want.startswith('wild ') else ():
        if want.startswith('wild ') and seed%4!=int(want[5:]):continue
        for mode,slow,stale in (('quick',0,0),('slow',900,0),('stale',900,1)):
            z=None;N[0]+=1
            try:z,r=wild(b,seed,slow,stale)
            except Exception as e:r=['test broke: '+str(e)[:160]]
            if r:BAD.append(seed);print('WRONG wild',seed,'| old page',mode,'|',r,flush=True)
            if z:z.pg.context.close()
    print('ALL RIGHT' if not BAD else f'{len(BAD)} WRONG','of',N[0])
