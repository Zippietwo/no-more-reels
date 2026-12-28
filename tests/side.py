# Swiping back from anywhere on the screen, with real touches: where it counts, where it must not, one step each time
# python3 side.py [other version of the script]
from nxtest9 import *
if len(sys.argv)>1:nxtest.src=open(sys.argv[1]).read()
BAD=[]
def ok(n,c,x=''):
    print('  ','OK   ' if c else 'WRONG',n,'' if c else x,flush=True)
    if not c:BAD.append(n)
A,I='/direct/t/70001/','/direct/inbox/'
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg=start(b,'early',path=I);cdp=pg.context.new_cdp_session(pg);W(pg,1200);org=pg.evaluate('performance.timeOrigin')
    touch=lambda t,*q:cdp.send('Input.dispatchTouchEvent',{'type':t,'touchPoints':[{'x':x,'y':y,'id':i} for i,(x,y) in enumerate(q)]})
    def drag(x0,y0,x1,y1,n=8,ms=16,mid=None,end='touchEnd'):
        touch('touchStart',(x0,y0))
        for i in range(1,n+1):touch('touchMove',(x0+(x1-x0)*i/n,y0+(y1-y0)*i/n));W(pg,ms)
        r=mid() if mid else None
        touch(end);return r
    v=lambda:pg.evaluate("[__nxTest.route().view,location.pathname]")
    clean=lambda:Q(pg,"![...r.querySelectorAll('*')].some(e=>/translateX\\([1-9]/.test(e.style.transform)||e.classList.contains('aside'))&&+getComputedStyle(r.getElementById('hint')||r.host).opacity%1===0&&!document.querySelector('[style*=\"--nx-side\"]')")
    def is_(name,*want,wait=1000):W(pg,wait);ok(name,v()==list(want) and clean() and not Q(pg,"r.querySelector('.look,.sheet')"),[v(),want,clean(),st(pg)['over']])
    def chat():T(pg,"r.querySelector('#inbox [data-thread=\"70001\"]')");W(pg,1200)
    M=lambda i:f"r.querySelector('[data-m=\"{i}\"]')"
    def reel():Q(pg,M('x1')+".scrollIntoView({block:'center'})");W(pg,300);T(pg,M('x1')+" .querySelector('.tile')");W(pg,1500)
    print('CHAT')
    for x in (3,30,100,200,300):chat();drag(x,300,min(395,x+110),310);is_(f'started at {x}','inbox',I)
    chat();drag(200,300,245,303,3,10);is_('short and quick','inbox',I)
    chat();drag(150,300,185,302,8,60);is_('short and slow: stays','thread',A)
    drag(150,300,60,300);is_('to the left: stays','thread',A)
    drag(150,300,190,520);is_('mostly down: stays','thread',A)
    drag(150,300,300,300,end='touchCancel');is_('taken over by Safari: stays','thread',A)
    drag(150,300,300,300,mid=lambda:touch('touchMove',(210,300)) or W(pg,16) or touch('touchMove',(180,300)));is_('pulled back again: stays','thread',A)
    touch('touchStart',(150,300));touch('touchMove',(260,300));touch('touchStart',(260,300),(300,500));touch('touchEnd');is_('second finger: stays','thread',A)
    q=drag(120,300,240,304,mid=lambda:(W(pg,60),pg.screenshot(path='side1.png'),Q(pg,"[Math.round(r.getElementById('thread').getBoundingClientRect().left),r.getElementById('hint').className]"))[2]);ok('the chat follows the finger',q==[120,'full'],q);is_('and goes','inbox',I)
    y=(chat(),Q(pg,"r.getElementById('thread').scrollTop"))[1];drag(200,250,205,550);W(pg,500);ok('scrolling still works',Q(pg,"r.getElementById('thread').scrollTop")<y-150)
    print('REEL FROM A CHAT')
    reel();ok('open',v()==['post',A],v());drag(200,300,330,300);is_('back in the chat','thread',A)
    reel();B(pg,'talk');W(pg,1500);drag(150,400,290,400);is_('comments close, the reel stays','post',A,wait=1500)
    T(pg,"r.querySelector('#post .slide')");W(pg,900);ok('full screen',Q(pg,"!!r.querySelector('.look')"));drag(150,300,300,300);is_('full screen closes','post',A)
    T(pg,"r.querySelector('#post .slide')");W(pg,900);q=Q(pg,"(q=>[q.x+60,q.y+q.height/2])(r.querySelector('.look .line').getBoundingClientRect())");drag(q[0],q[1],q[0]+150,q[1]);W(pg,900);ok("the video's line doesn't close it",Q(pg,"!!r.querySelector('.look')"))
    drag(150,300,300,300);W(pg,350);drag(150,300,300,300);is_('two quickly one after the other: the chat','thread',A)
    drag(150,300,300,300);is_('and the list','inbox',I)
    print('PROFILE, POST, LISTS')
    T(pg,"r.querySelector('#bar [data-do=home]')");W(pg,1500);drag(150,400,320,400);is_('Home: nothing','home','/')
    who=Q(pg,"r.querySelector('#feed .who [data-user]').dataset.user");T(pg,"r.querySelector('#feed .who [data-user]')");W(pg,1500);P=f'/{who}/';ok('profile',v()==['profile',P],v())
    T(pg,"r.querySelectorAll('#profile .grid button')[1]");W(pg,1500);ok('post',v()[0]=='post',v());drag(200,300,340,300);is_('post: the profile','profile',P)
    drag(200,560,340,560);is_('profile: Home','home','/')
    ok('Home can be used',Q(pg,"getComputedStyle(r.getElementById('home')).pointerEvents")!='none')
    print('PICTURES IN A ROW')
    s="r.querySelector('#feed .slides')"
    if Q(pg,f"!!{s}"):
        T(pg,s+".closest('article').querySelector('.who [data-user]')");W(pg,1500);n=Q(pg,"r.querySelectorAll('#profile .grid button').length");found=0
        for i in range(min(n,9)):
            T(pg,f"r.querySelectorAll('#profile .grid button')[{i}]");W(pg,1200)
            found=Q(pg,"(e=>e&&e.scrollWidth>e.clientWidth+1)(r.querySelector('#post .slides'))")
            if found:break
            pg.go_back();W(pg,900)
        ok('found some',found)
        if found:
            here=v();set_=lambda k:(Q(pg,f"(e=>e.scrollLeft=e.clientWidth*{k})(r.querySelector('#post .slides'))"),W(pg,400));left=lambda:Q(pg,"r.querySelector('#post .slides').scrollLeft")
            set_(1);drag(120,300,340,300);W(pg,900);ok('second picture: to the first',v()==here and left()<10,[v(),left()])
            drag(340,300,80,300);W(pg,900);ok('first picture, to the left: to the second',v()==here and left()>300,[v(),left()])
            drag(30,300,200,300);W(pg,1000);ok('second picture, from the left edge: back',v()[0]=='profile',v())
            T(pg,f"r.querySelectorAll('#profile .grid button')[{i}]");W(pg,1200);set_(0);drag(120,300,300,300);W(pg,1000);ok('first picture: back',v()[0]=='profile',v())
    print('COMMENTS OVER HOME');pg.goto('https://www.instagram.com/');W(pg,2500);B(pg,'talk');W(pg,1500);drag(100,500,260,500);is_('closed','home','/',wait=1800)
    ok('no errors',not pg.err,pg.err);print('ALL RIGHT' if not BAD else BAD);b.close()
