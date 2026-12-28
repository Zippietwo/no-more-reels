# Back to Home from chats and from reels, photos and posts opened in them: is the feed there, and does it go on loading?
# python3 home.py [part of a name] [0/4 … 3/4: a quarter of it, to run side by side] [other version of the script]
import sys,re,random
PART=[int(x) for x in ([a for a in sys.argv[1:] if re.fullmatch(r'\d/\d',a)] or ['0/1'])[0].split('/')]
WANT=[a for a in sys.argv[1:] if not a.endswith('.js') and not re.fullmatch(r'\d/\d',a)];OTHER=[a for a in sys.argv[1:] if a.endswith('.js')];sys.argv=sys.argv[:1]
import fast,nxtest,json
from fast import *
if OTHER:nxtest.src=open(OTHER[0]).read()
import mock6
from mock6 import handler
nxtest.handler=handler
KEEP="addEventListener('popstate',e=>{if(window.mute7){mute7=0;e.stopImmediatePropagation()}},true);for(const k of ['slow7','stale7','slowReel7','deadCard','feed7'])if(sessionStorage[k])window[k]=+sessionStorage[k];"
class Home(Chat):
    def __init__(s,b,slow=0,stale=0,at='/',tab='home',**k):
        s.toasts=[]
        c=b.new_context(viewport={'width':402,'height':754},has_touch=True,is_mobile=True);c.route('**/*',handler)
        s.slow=slow;s.pg=pg=c.new_page();pg.err=[];pg.on('pageerror',lambda e:pg.err.append(str(e)+(e.stack or '')[:300]));pg.on('console',lambda m:pg.err.append(m.text) if 'new ui' in m.text else None)
        pg.add_init_script("if(!sessionStorage.ok){sessionStorage.ok=1;localStorage.setItem('nx-tab','%s');Object.assign(sessionStorage,%s)}"%(tab,json.dumps(dict(slow7=slow,stale7=int(stale),**k)))+KEEP)
        cdp=c.new_cdp_session(pg);cdp.send('Page.enable');cdp.send('Page.addScriptToEvaluateOnNewDocument',{'source':nxtest.src,'worldName':'us'})
        pg.goto('https://www.instagram.com'+at);W(pg,1500+slow)
    def bar(s,d):s.tap(f"r.querySelector('#bar [data-do={d}]')")
    def swipe(s):
        try:s.pg.go_back(wait_until='commit',timeout=1500)
        except Exception:pass
    def reel(s,wait=True):
        s.show('x20');s.tap(s.msg('x20','.tile'))
        if wait:s.till("T.route().view==='post'",9000)
    # Is Home really there, new and old, and do more posts come when scrolling?
    def well(s):
        pg=s.pg
        if not s.till("location.pathname==='/'",3000):return ['not at Home',s.pg.url]
        s.till("r&&r.querySelector('#feed .post')",12000);W(pg,900+s.slow)
        look="(()=>{const T=__nxTest;return {trail:history.length,n:T.db.feed.length,cards:r.querySelectorAll('#feed .post').length,home:!r.getElementById('home').hidden,app:!r.getElementById('app').hidden,mode:document.documentElement.dataset.nxMode,old:!!document.getElementById('list'),seen:[150,300,450].filter(y=>{const e=r.elementFromPoint(200,y);return e&&e.closest('#home')}).length,pics:[...r.querySelectorAll('#feed .slide img')].filter(e=>{const q=e.getBoundingClientRect();return q.top<700&&q.bottom>0&&q.left<390&&q.right>10&&!(e.complete&&e.naturalWidth)}).length,art:document.querySelectorAll('article').length,over:r.getElementById('over').innerHTML.length>0,busy:T.engine.loading,bar:!r.getElementById('bar').classList.contains('off')}})()"
        a=Q(pg,look);bad=[]
        if not a['cards']:bad.append('NO POSTS')
        if not (a['home'] and a['app'] and a['mode']=='new'):bad.append('home not on screen')
        if a['seen']<3:bad.append('SOMETHING ELSE IS ON SCREEN')
        if a['pics']:bad.append('pictures missing')
        if not a['old'] or not a['art']:bad.append('OLD PAGE IS NOT AT HOME')
        if a['over']:bad.append('something lies on top')
        if not a['bar']:bad.append('no button bar')
        if not bad and a['n']<30:
            for _ in range(8):Q(pg,"r.getElementById('app').scrollTop=1e7");W(pg,350)
            s.till(f"T.db.feed.length>{a['n']}||T.db.ended",15000)
            if Q(pg,f"!(__nxTest.db.feed.length>{a['n']}||__nxTest.db.ended)"):bad.append('NO MORE POSTS COME')
        err=[x for x in pg.err if 'at post (' not in x]          # the made-up page doesn't know every post
        if err:bad.append(str(err)[:300])
        return bad+([a] if bad else [])
T_={}
def test(f):T_[f.__name__.replace('_',' ')]=f;return f
def out(z,g,how='tap'):                                    # from wherever it is back to Home
    for i in range(16):
        z.till("r&&T",8000);q=z.state()                     # a page may just be loading
        if q.get('path')=='/' and q.get('view')=='home':return
        if how=='swipe':z.swipe()
        elif q.get('view')=='inbox':z.bar('home')
        else:z.tap("r.querySelector('.look .x')||[...r.querySelectorAll('[data-do=back]')].find(e=>{const q=e.getBoundingClientRect();return q.width&&e.nodeName==='BUTTON'})")
        W(z.pg,max(g,60)+(900+z.slow if g>=300 or i>2 else 0))
def go(z,g,k=A):
    z.bar('chat');z.till("r.querySelector('#inbox [data-thread]')");W(z.pg,g+z.slow);z.open(k)
START=dict(home={},reopened=dict(tab='chat'),reloaded_in_chat={},reloaded_in_messages={})
def journey(name,do):
    for how in ('tap','swipe'):
        for sn,sk in START.items():
            def f(z,g,do=do,how=how,sn=sn):
                if sn=='home':go(z,g)
                elif sn=='reloaded_in_chat':go(z,g);z.pg.reload();z.till("r.querySelector('#thread .m')");W(z.pg,700+z.slow)   # pulled down, or Safari had thrown the page away
                elif sn=='reloaded_in_messages':z.bar('chat');W(z.pg,900+z.slow);z.pg.reload();z.till("r.querySelector('#inbox [data-thread]')");W(z.pg,g+z.slow);z.open()
                else:z.till("r.querySelector('#inbox [data-thread]')");W(z.pg,g);z.open()
                do(z,g);out(z,g,how)
                return z.well()
            f.start=sk;T_[f'{name}, {sn}, {how}']=f
journey('chat',lambda z,g:None)
journey('reel',lambda z,g:(z.reel(),W(z.pg,g)))
journey('reel closed',lambda z,g:(z.reel(),W(z.pg,g),z.swipe(),W(z.pg,g)))
journey('reel left early',lambda z,g:(z.reel(0),W(z.pg,g)))
def fallback(z,g):z.pg.evaluate("sessionStorage.deadCard=1;window.deadCard=1");z.reel(0);z.till("location.pathname.includes('/reel/')",9000);W(z.pg,1500)
journey('reel by its address',fallback)
def talk(z,g):z.reel();W(z.pg,300);z.tap("r.querySelector('#post [data-do=talk]')");W(z.pg,g+500)
journey('reel comments',talk)
def photo(z,g):z.show('x3');z.tap(z.msg('x3','button'));W(z.pg,g+200)
journey('photo',photo)
def author(z,g):z.reel();W(z.pg,300);z.tap("r.querySelector('#post .who [data-user]')");W(z.pg,g+900)
journey('profile from a reel',author)
# Safari keeps the page it leaves and brings it back as it was. Chrome doesn't do that in a test, so here the reel's own page never really loads (204),
# and its step in the history is taken away unseen: the same state as after coming back
def kept(how):
    def f(z,g):
        go(z,g);z.pg.route('**/reel/**',lambda r:r.fulfill(status=204));z.pg.evaluate("window.deadCard=1");z.reel(0);z.till("history.state&&history.state.nx",3000);W(z.pg,5500)
        z.pg.evaluate("window.mute7=1;history.back();setTimeout(()=>dispatchEvent(new PageTransitionEvent('pageshow',{persisted:true})),200)");W(z.pg,900)
        if how=='tap':z.back()
        else:z.swipe()
        W(z.pg,1500+z.slow);q=z.pg.evaluate("[__nxTest.route().view,!!document.getElementById('ib')]")
        if q!=['inbox',True]:return ['the old page did not come along',q]
        out(z,g,how);return z.well()
    return f
for how in ('tap','swipe'):T_[f'chat brought back by Safari, {how}']=kept(how)
def slow_feed(ms,n,how):
    def f(z,g):
        go(z,g);z.pg.reload();z.till("r&&r.querySelector('#thread .m')");W(z.pg,700+z.slow);out(z,g,how);return z.well()
    f.start=dict(feed7=ms,fail7=n);return f
for how in ('tap','swipe'):
    T_[f'posts come late, {how}']=slow_feed(4000,0,how);T_[f'posts fail once, {how}']=slow_feed(300,1,how);T_[f'posts fail three times, {how}']=slow_feed(300,3,how)
def very_late(z,g):                                        # loaded at Home itself: the old page is shown after 14 s, and the new one again once the posts are there
    if g>60 or z.slow:return []
    a=z.till("document.documentElement.dataset.nxMode==='classic'",17000);W(z.pg,6000);return z.well()+([] if a else ['the old page was never shown'])
very_late.start=dict(at='/?late=1',feed7=17500);T_['posts come after 18 seconds']=very_late
# Random trips: anything a finger can do in the messages, then back to Home by swiping or tapping
FREE="#inbox:not([hidden]) [data-thread],#thread:not([hidden]) [data-do=back],#thread:not([hidden]) .tile,#thread:not([hidden]) .chat button,#post:not([hidden]) [data-do=back],#post:not([hidden]) [data-do=talk],#post:not([hidden]) .who [data-user],#profile:not([hidden]) [data-do=back],.look .x,.sheet [data-do=back],.shade,#bar:not(.off) [data-do=home],#bar:not(.off) [data-do=chat],#bar:not(.off) [data-do=chat]"
def random_trip(seed):
    def f(z,g):
        k=random.Random(seed*10+g);did=[]
        z.bar('chat')
        for i in range(45):
            W(z.pg,k.choice((30,80,150,300,600,1200)))
            try:q=z.pg.evaluate("([s,u])=>{const r=window.nx&&nx.shadowRoot;if(!r)return null;const l=[...r.querySelectorAll(s)].map(e=>{const q=e.getBoundingClientRect(),x=q.x+q.width/2,y=q.y+Math.min(q.height/2,300);return [e,x,y]}).filter(([e,x,y])=>x>0&&x<402&&y>5&&y<750&&(h=>h&&(h===e||e.contains(h)))(r.elementFromPoint(x,y)));if(!l.length)return null;const [e,x,y]=l[Math.floor(u*l.length)];return [x,y,(e.dataset.do||e.dataset.thread||e.dataset.user||e.className)+'']}",[FREE,k.random()])
            except Exception:q=None
            u=k.random()
            if u<.18 and z.pg.url.count('/')>3 and 'direct' in z.pg.url:z.swipe();did.append('SWIPE')
            elif q:z.pg.touchscreen.tap(q[0],q[1]);did.append(q[2])
        W(z.pg,1500);out(z,300,'swipe' if seed%2 else 'tap');r=z.well();return r and r+[did[-14:]]
    return f
for i in range(16):T_[f'random {i}']=random_trip(i)
if __name__=='__main__':
  want=WANT[0] if WANT else '';BAD=0;n=0
  with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
    for i,(name,f) in enumerate(T_.items()):
        if want not in name or i%PART[1]!=PART[0]:continue
        for mode,slow,stale in (('quick',0,0),('stale',900,1)):
            for g in (60,300):
                n+=1;z=None
                try:z=Home(b,slow,stale,**getattr(f,'start',{}));r=f(z,g)
                except Exception as e:r=['test broke: '+str(e)[:200]]
                if r:BAD+=1;print('WRONG',name,'|',mode,g,'|',r,flush=True)
                if z:z.pg.context.close()
        print('   ',name,'done',flush=True)
  print('ALL RIGHT' if not BAD else f'{BAD} WRONG','of',n)
