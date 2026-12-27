# Opening and closing comments: the video behind them stops, keeps its last frame and goes on from there, never from the start
# Parts, to run side by side: f (feed), b (large address bar), p (Following, post from a profile), c (reel from a chat), w (another window)
# With another script file as argument: the same for that one, to compare
import nxtest,sys
PART=next((a for a in sys.argv[1:] if '.' not in a),'fbpcw');OLD=[a for a in sys.argv[1:] if '.' in a]
if OLD:nxtest.src=open(OLD[0]).read()
from nxtest9 import *
BAD=[]
def ok(n,c,x=''):
    print('  ','OK   ' if c else 'WRONG',n,x)
    if not c:BAD.append(n)
# Every change of the players since the last look, with the time in the video
LOG="""(()=>{window.__v=[];const t0=performance.now();for(const v of nx.shadowRoot.querySelectorAll('video')){if(v.__l)continue;v.__l=1;for(const e of ['play','pause','emptied','loadstart','seeking','seeked','ended'])v.addEventListener(e,()=>__v.push([Math.round(performance.now()),e,+v.currentTime.toFixed(2),v===window.__me?'ME':'other']))}})()"""
ME="(b)=>{const r=nx.shadowRoot,v=[...r.querySelectorAll(b+' .slide video')].find(v=>!v.paused);window.__me=v;if(!v)return null;return [v.closest('[data-code]').dataset.code,v.currentTime,v.duration]}"
AT="(()=>{const v=window.__me,x=v&&v.closest('.slide');return v?{at:+v.currentTime.toFixed(2),paused:v.paused,code:v.closest('[data-code]')?.dataset.code,seen:+getComputedStyle(v).opacity,ready:v.readyState,cls:x&&x.className,y:nx.shadowRoot.querySelector('#app').scrollTop|0}:null})()"
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
    def round_(name,pg,box,shut):
        W(pg,900);m=pg.evaluate(ME,box)
        if not m:ok(name+': a video plays',False);return
        pg.evaluate(LOG)
        pg.evaluate('__me.currentTime=.5');W(pg,150);a=pg.evaluate(AT);T_=f"[...r.querySelectorAll('{box} [data-code=\"{m[0]}\"] .acts [data-do=talk]')][0]"
        q=pg.evaluate(f"()=>{{const r={S};const q=({T_}).getBoundingClientRect();return [q.x+q.width/2,q.y+q.height/2]}}");pg.touchscreen.tap(*q)
        W(pg,700);o=pg.evaluate(AT);W(pg,300);o2=pg.evaluate(AT);ok(name+': stopped behind the comments, its frame stays, no cover picture',o['paused'] and o['at']>=a['at'] and o2['at']==o['at'] and o['seen']==1,[a['at'],o['at'],o2['at'],o['seen']]);ok(name+': comments open',Q(pg,"!!r.querySelector('.sheet')"));shut();W(pg,400);z=pg.evaluate(AT)
        e=[x[1:3] for x in pg.evaluate('__v.splice(0)') if x[3]=='ME'];g=[t for n,t in e if n=='play'];ok(name+': goes on where it stopped, never loaded again or jumped',len(g)==1 and abs(g[0]-o['at'])<.05 and not [n for n,t in e if n in('emptied','loadstart','seeking') and t!=.5] and z['at']>o['at'] and z['code']==m[0] and not z['paused'],[o['at'],z['at'],e])
    SHOW="(()=>{const r=nx.shadowRoot,x=r.querySelector('#feed .slide[data-video]'),a=r.querySelector('#app');a.scrollTop+=x.getBoundingClientRect().top-150})()"
    X=lambda:T(pg,"r.querySelector('.sheet [aria-label=Close]')");fine=lambda:ok('no errors',not pg.err,pg.err)
    if 'f' in PART:
        print('FEED');pg=start(b,'early');pg.evaluate(SHOW);round_('feed, x',pg,'#feed',X);round_('feed, back',pg,'#feed',lambda:pg.go_back());fine()
    if 'b' in PART:
        print('FEED, LARGE ADDRESS BAR');pg=start(b,'early');pg.evaluate(SHOW)
        for n,shut in(('x',X),('back',lambda:pg.go_back())):
            pg.evaluate("nx.shadowRoot.getElementById('tall').style.height='calc(100vh + 40px)'");W(pg,500);ok('the page scrolls',Q(pg,"r.querySelector('#app').classList.contains('long')"));round_('large bar, '+n,pg,'#feed',shut)
        fine()
    if 'p' in PART:
        print('FOLLOWING');pg=start(b,'early',path='/?variant=following');W(pg,800);pg.evaluate(SHOW);round_('following',pg,'#feed',X);fine()
        print('POST FROM A PROFILE');pg=start(b,'early',path='/mara.klein/');W(pg,1000)
        T(pg,"[...r.querySelectorAll('#profile [data-open]')].find(x=>__nxTest.db.media.get(x.dataset.open).slides[0].video)");W(pg,900);round_('post, x',pg,'#post',X);fine()
    if 'c' in PART:
        print('REEL FROM A CHAT');pg=start(b,'early',path='/direct/inbox/');W(pg,1000);T(pg,"r.querySelector('#inbox [data-thread]')");W(pg,2500)
        Q(pg,"r.querySelector('[data-m=\"x1\"]').scrollIntoView({block:'center'})");W(pg,300);T(pg,"r.querySelector('[data-m=\"x1\"] .tile')");W(pg,1000)
        round_('chat reel, x',pg,'#post',X);round_('chat reel, back',pg,'#post',lambda:pg.go_back());fine()
    if 'w' in PART:
        print('ANOTHER WINDOW: STOPS, BUT KEEPS ITS FRAME');pg=start(b,'early');pg.evaluate(SHOW);W(pg,900);pg.evaluate(ME,'#feed');pg.evaluate('__me.currentTime=1')
        code=pg.evaluate(AT)['code'];Q(pg,f"r.querySelector('#feed [data-code=\"{code}\"] [data-do=likers]').click()");W(pg,900);o=pg.evaluate(AT);ok('list of likes: stopped, frame visible',o['paused'] and o['seen']==1 and o['at']>=1,o)
        X();W(pg,500);z=pg.evaluate(AT);ok('closed: goes on from there',not z['paused'] and z['at']>=o['at'] and z['code']==code,z);fine()
    print('ALL RIGHT' if not BAD else BAD)
