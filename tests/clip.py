# A reel from a chat: whatever was opened on it must be gone when you are back in the chat. Comments, sharing, likes
# Parts, to run at the same time: c (closing the comments), e (closing them early), s (sharing, likes), r (the same reel again and again), p (swiping on short posts). Without any: all
from nxtest9 import *
import time
PART=sys.argv[1] if len(sys.argv)>1 else 'cesrp'
BAD=[]
def ok(n,c,x=''):
    print('  ','OK   ' if c else 'WRONG',n,x)
    if not c:BAD.append(n)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg=start(b,'early',path='/direct/inbox/');cdp=pg.context.new_cdp_session(pg);W(pg,1500)
    touch=lambda t,x=0,y=0:cdp.send('Input.dispatchTouchEvent',{'type':t,'touchPoints':[] if t=='touchEnd' else [{'x':x,'y':y}]})
    def drag(x0,y0,x1,y1,n=10):
        touch('touchStart',x0,y0)
        for i in range(1,n+1):touch('touchMove',x0+(x1-x0)*i/n,y0+(y1-y0)*i/n);W(pg,16)
        touch('touchEnd')
    T(pg,"r.querySelector('#inbox [data-thread]')");W(pg,2500);chat=pg.evaluate('location.pathname')
    v=lambda:pg.evaluate("[__nxTest.route().view,location.pathname]");wins=lambda:pg.evaluate("document.querySelectorAll('.port7').length")
    shown=lambda:pg.evaluate("[...document.querySelectorAll('.port7')].some(e=>getComputedStyle(e.querySelector('[role=dialog]')).visibility==='visible')")
    has=lambda k,since:k in pg.evaluate('old.clicks')[since:]
    n=lambda:len(pg.evaluate('old.clicks'))
    def open_():Q(pg,"r.querySelector('[data-m=\"x1\"]').scrollIntoView({block:'center'})");W(pg,300);T(pg,"r.querySelector('[data-m=\"x1\"] .tile')");W(pg,1800)
    def chatok(name):W(pg,2500);ok(name+': back in the chat, nothing lies over it',v()==['thread',chat] and not wins() and not shown(),[v(),wins(),shown()])
    ways={'x':lambda:T(pg,"r.querySelector('.sheet [aria-label=Close]')"),'dragged down':lambda:drag(200,120,205,430),'swiped back':lambda:pg.go_back()}
    for name,shut in ways.items() if 'c' in PART else ():
        print('COMMENTS CLOSED WITH',name);open_();B(pg,'talk');W(pg,1500);ok('comments are open',v()[0]=='comments' and wins()==1,[v(),wins()])
        if name=='x':
            pg.screenshot(path='cl1.png')
            q=Q(pg,"[r.querySelector('.sheet .in').getBoundingClientRect().bottom,document.querySelector('.port7 form').parentElement.getBoundingClientRect().top]");ok('the list ends where the text field begins',q[0]<=q[1]+1,q)
        shut();W(pg,1200);ok('the reel is still there',v()==['post',chat] and not wins(),[v(),wins()]);pg.go_back();chatok(name)
    for ms in (300,1200) if 'e' in PART else ():
        print('CLOSED BEFORE THE WINDOW IS THERE',ms)
        open_();pg.evaluate(f'window.slowTalk={ms}');B(pg,'talk');W(pg,120);ways['x']();W(pg,ms+1200);ok(f'{ms} ms: the reel is still there',v()==['post',chat] and not wins(),[v(),wins()]);pg.go_back();chatok(f'{ms} ms')
        open_();B(pg,'talk');W(pg,100);pg.go_back();W(pg,80);pg.go_back();W(pg,ms);chatok(f'{ms} ms, two steps back at once')
        open_();B(pg,'talk');W(pg,100);ways['x']();W(pg,150);B(pg,'talk');W(pg,ms+1500);ok('opened again at once',v()[0]=='comments' and wins()==1,[v(),wins()]);ways['x']();W(pg,900);pg.go_back();chatok('again')
    pg.evaluate('window.slowTalk=0')
    if 's' in PART:
        print('SHARING');open_();B(pg,'share',0,'#post');W(pg,1200);ok('list of people is open',shown());pg.go_back();chatok('swiped back with it open')
        open_();B(pg,'share',0,'#post');W(pg,1200);pg.evaluate("document.querySelector('.port7 [data-xs]').click()");W(pg,900);ok('closed in the window: the reel',v()==['post',chat] and not wins());pg.go_back();chatok('closed')
        print('LIKES');open_();i=n();B(pg,'likers',0,'#post');W(pg,2500);ok('the like count never reposts',not has('PREPOST',i),toast(pg));pg.go_back();chatok('likes')
        print('AND THE CHAT STILL SHOWS ITS OWN WINDOWS');ok('text field is there',pg.evaluate("document.documentElement.hasAttribute('data-nx-type')"))
    if 'r' in PART:
        print('AGAIN AND AGAIN')
        tall=lambda:pg.evaluate("document.documentElement.scrollHeight-innerHeight");head=lambda:Q(pg,"r.querySelector('#post .who').getBoundingClientRect().top|0")
        def till(view):
            t=time.time()
            while v()[0]!=view and time.time()-t<15:W(pg,30)
        def again(name,most=900):
            t=time.time();Q(pg,"r.querySelector('[data-m=\"x1\"]').scrollIntoView({block:'center'})");T(pg,"r.querySelector('[data-m=\"x1\"] .tile')")
            till('post');ms=round((time.time()-t)*1000);W(pg,300);ok(name+': opens quickly, at the top',ms<most and head()>=49,[ms,head()]);ok('  page not longer than the screen',tall()<100,tall())
        back=lambda:(pg.go_back(),till('thread'))
        again('first');back();again('at once');back();again('once more')
        for i in range(3):
            Q(pg,"r.querySelector('#app').scrollTop=60");W(pg,200)
            B(pg,'talk');W(pg,[1500,300,0][i]);pg.go_back();W(pg,300);ok('  comments closed: page not longer than the screen',tall()<100,tall());back();again('after comments and scrolling',2500)
        B(pg,'talk');W(pg,1200);pg.evaluate("document.querySelector('.port7').lost=1");pg.go_back();back();again('a window that can\'t be closed',7000);W(pg,1500);ok('  it stays away',not shown() and tall()<100,tall());back();again('  and costs no time after that');back();W(pg,1500);ok('  not over the chat',not shown() and v()==['thread',chat])
    if 'p' in PART:
        print('SWIPING FAR ON SOMETHING SHORT')
        def stays(name):
            for i in range(4):drag(200,600,200,60,5);W(pg,120)
            W(pg,700);q=Q(pg,"[...r.querySelectorAll('section:not([hidden]) .top')].map(e=>Math.round(e.getBoundingClientRect().top))[0]");y=pg.evaluate("[scrollY,document.documentElement.scrollHeight-innerHeight]");seen=Q(pg,"[...r.querySelectorAll('section:not([hidden]) .slide')].some(e=>e.getBoundingClientRect().bottom>60)")
            ok(name+': header stays, post still in view',abs(q)<2 and seen and y[1]<100,[q,y,seen])
        open_();stays('reel from a chat');B(pg,'talk');W(pg,1300);pg.go_back();W(pg,200);stays('  comments just closed');W(pg,1200);stays('  a bit later');pg.go_back();W(pg,1500)
        pg.goto('https://www.instagram.com/mara.klein/');W(pg,2000)
        for i in range(2):
            T(pg,"r.querySelectorAll('#profile .grid button')[3]");W(pg,1500);ok('post from a profile, opened at the top',Q(pg,"r.querySelector('#app').scrollTop")==0);stays('  swiped');B(pg,'talk',0,'#post');W(pg,1500);T(pg,"r.querySelector('.sheet [aria-label=Close]')");W(pg,900);stays('  comments closed');pg.go_back();W(pg,1300)
    ok('no errors',not pg.err,pg.err);print('ALL RIGHT' if not BAD else BAD)
