# Videos in full screen: tap opens, tap pauses, line, sound, double tap, dragging down, swiping back; reels and videos from a chat
from nxtest9 import *
import sys
BAD=[]
def ok(n,c,x=''):
    print('  ','OK   ' if c else 'WRONG',n,x)
    if not c:BAD.append(n)
V="""(()=>{const r=nx.shadowRoot,f=r.querySelector('.look .cell video'),vs=[...r.querySelectorAll('video')];return {full:!!r.querySelector('.look'),here:!!f,runs:!!f&&!f.paused&&f.readyState>1,at:f?+f.currentTime.toFixed(2):-1,muted:f&&f.muted,size:f?[f.getBoundingClientRect().width|0,f.getBoundingClientRect().height|0]:0,sign:!!r.querySelector('.look .go')&&getComputedStyle(r.querySelector('.look .go')).display!='none',feed:vs.filter(v=>!v.paused&&!v.closest('.look')).length,hist:history.length,path:location.pathname,film:document.documentElement.hasAttribute('data-nx-film'),y:r.querySelector('#app').scrollTop|0}})()"""
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg=start(b,'early');cdp=pg.context.new_cdp_session(pg);S=lambda:pg.evaluate(V)
    touch=lambda t,x=0,y=0:cdp.send('Input.dispatchTouchEvent',{'type':t,'touchPoints':[] if t=='touchEnd' else [{'x':x,'y':y}]})
    def tapat(x,y,wait=500):touch('touchStart',x,y);touch('touchEnd');W(pg,wait)
    def drag(x0,y0,x1,y1,n=10,end=True):
        touch('touchStart',x0,y0)
        for i in range(1,n+1):touch('touchMove',x0+(x1-x0)*i/n,y0+(y1-y0)*i/n);W(pg,16)
        if end:touch('touchEnd');W(pg,500)
    pg.evaluate("(()=>{const r=nx.shadowRoot,x=r.querySelector('#feed .slide[data-video]'),a=r.querySelector('#app');a.scrollTop+=x.getBoundingClientRect().top-150})()");W(pg,900)
    print('FEED');s0=S();ok('plays by itself',s0['feed']==1,s0['y'])
    tapat(200,350,900);s=S();ok('a tap opens it and it goes on playing',s['full'] and s['runs'] and s['feed']==0 and s['film'] and not s['sign'],s);ok('fills the screen',s['size']==[402,754]);pg.screenshot(path='fu1.png')
    tapat(200,350);a=S();W(pg,300);c=S();ok('a second tap pauses',not a['runs'] and a['sign'] and a['at']==c['at'],a['at']);pg.screenshot(path='fu2.png')
    tapat(200,350);s=S();ok('a third tap goes on',s['runs'] and not s['sign'])
    tapat(380,726,300);s=S();ok('sound on',s['muted'] is False and s['full'] and s['runs'],s);tapat(380,726,300);ok('sound off',S()['muted'] is True)
    tapat(200,350);d=pg.evaluate("nx.shadowRoot.querySelector('.look video').duration");drag(20,730,177,730);s=S();ok('the line can be dragged',abs(s['at']/d-.5)<.06 and s['full'],[s['at'],d]);tapat(200,350)
    code=Q(pg,"r.querySelector('#feed .slide[data-video]').closest('[data-code]').dataset.code");L=lambda:pg.evaluate("c=>__nxTest.db.media.get(c).liked",code);l0=L();tapat(200,350,60);tapat(200,350,900);s=S();ok('tapping twice is a heart and it keeps playing',L() and s['runs'],[l0,L()])
    drag(200,300,205,340);ok('a short pull springs back',S()['full'] and S()['film']);drag(200,200,205,430);s=S();ok('a long pull closes it',not s['full'] and not s['film'] and s['path']=='/' and s['y']==s0['y'],s);ok('and it plays on in the feed',s['feed']==1 and Q(pg,"!!r.querySelector('#feed .slide.playing video')"));W(pg,300);pg.screenshot(path='fu4.png')
    h=s['hist'];tapat(200,350,900);tapat(200,350);pg.go_back();W(pg,700);s=S();ok('swiping back closes it, still home',not s['full'] and s['path']=='/' and s['y']==s0['y'],s);ok('paused stays paused',s['feed']==0 and Q(pg,"!!r.querySelector('#feed .slide.held')"))
    tapat(200,350,900);ok('opens again and plays',S()['runs']);T(pg,"r.querySelector('.look .x')");W(pg,700);s=S();ok('x closes it',not s['full'] and s['feed']==1 and s['path']=='/')
    tapat(200,350,60);tapat(200,350,900);ok('tapping twice in the feed still only likes',not S()['full'])
    pg.evaluate("nx.shadowRoot.querySelector('#app').scrollTop+=2500");W(pg,900);print('   other videos go on',S()['feed'])
    print('CHAT');n=pg.evaluate('history.length');pg.goto('https://www.instagram.com/direct/inbox/');W(pg,2500);org=pg.evaluate('performance.timeOrigin');T(pg,"r.querySelector('#inbox [data-thread]')");W(pg,2500);chat=pg.evaluate('location.pathname')
    M=lambda i:f"r.querySelector('[data-m=\"{i}\"]')"
    Q(pg,M('x1')+".scrollIntoView({block:'center'})");W(pg,400);T(pg,M('x1')+".querySelector('.tile')");W(pg,1800);v=lambda:pg.evaluate("[__nxTest.route().view,location.pathname]")
    ok('reel from the chat opens',v()==['post',chat],v());tapat(200,350,1000);s=S();ok('a tap shows it in full screen',s['runs'],s);pg.go_back();W(pg,700);ok('back: the reel',not S()['full'] and v()==['post',chat],v())
    B(pg,'talk');W(pg,1500);ok('comments of the reel',v()[0]=='comments',v());pg.go_back();W(pg,900);ok('back: the reel',v()==['post',chat],v());pg.go_back();W(pg,1200);ok('back: the chat',v()==['thread',chat],v())
    T(pg,M('x1')+".querySelector('.tile')");W(pg,1800);T(pg,"r.querySelector('#post [data-do=back]')");W(pg,1200);ok('arrow: the chat',v()==['thread',chat],v())
    Q(pg,M('x4')+".scrollIntoView({block:'center'})");W(pg,300);T(pg,M('x4')+".querySelectorAll('button')[1]");W(pg,900);s=S();ok('video of the chat plays with sound',s['runs'] and not s['muted'],s);tapat(200,350);ok('a tap pauses it',S()['full'] and not S()['runs']);pg.screenshot(path='fu3.png');T(pg,"r.querySelector('.look .x')");W(pg,700);ok('x: the chat',v()==['thread',chat] and not S()['full'])
    pg.go_back();W(pg,1500);ok('one more back: the list of chats',v()==['inbox','/direct/inbox/'] and pg.evaluate('performance.timeOrigin')==org,v())
    ok('no errors',not pg.err,pg.err);print('ALL RIGHT' if not BAD else BAD)
