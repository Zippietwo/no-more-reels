# The speaker's last choice is kept: each visit is a new Safari tab with the same storage. python3 sound.py [other script]
from nxtest9 import *
if len(sys.argv)>1:nxtest.src=open(sys.argv[1]).read()
BAD=[]
def ok(n,c,x=''):
    print('  ','OK   ' if c else 'WRONG',n,x)
    if not c:BAD.append(n)
S2="""(()=>{const r=nx.shadowRoot,on=[...r.querySelectorAll('video')].filter(v=>!v.paused),v=on[0],b=r.querySelector('.story [data-do=talevol],.look .vol')||(v&&v.closest('.post').querySelector('.vol'));return {playing:on.length,muted:v&&v.muted,icon:b&&(b.innerHTML.includes('m16 10 4 4')?'mute':'sound'),kept:localStorage.getItem('nx-sound')}})()"""
def visit(c,**k):
    pg=c.new_page();pg.err=[];pg.on('pageerror',lambda e:pg.err.append(str(e)))
    cdp=c.new_cdp_session(pg);cdp.send('Page.enable');cdp.send('Page.addScriptToEvaluateOnNewDocument',{'source':nxtest.src,'worldName':'us'})
    pg.goto('https://www.instagram.com/');W(pg,2500)
    pg.evaluate("(()=>{const r=nx.shadowRoot,x=r.querySelector('#feed .slide[data-video]'),a=r.querySelector('#app');a.scrollTop+=x.getBoundingClientRect().top-150})()");W(pg,900);return pg
def touch(pg,js,wait=600):
    x,y=pg.evaluate(f"()=>{{const r=nx.shadowRoot,q=({js}).getBoundingClientRect();return [q.x+q.width/2,q.y+q.height/2]}}");pg.touchscreen.tap(x,y);W(pg,wait)
VOL="[...r.querySelectorAll('video')].find(v=>!v.paused).closest('.post').querySelector('.vol')"
is_=lambda pg,m,i,k:(lambda s:(s['playing']==1 and s['muted'] is m and s['icon']==i and s['kept']==k,s))(pg.evaluate(S2))
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome');c=b.new_context(viewport={'width':402,'height':754},has_touch=True,is_mobile=True);c.route('**/*',nxtest.handler)
    pg=visit(c);ok('very first visit: silent',*is_(pg,True,'mute',None))
    pg.touchscreen.tap(5,40);W(pg,600);ok('a tap elsewhere changes nothing',*is_(pg,True,'mute',None))
    touch(pg,VOL);ok('speaker: sound, and kept',*is_(pg,False,'sound','on'));pg.close()
    pg=visit(c);ok('opened anew, not touched yet: silent and says so',*is_(pg,True,'mute','on'))
    touch(pg,VOL);ok('first tap is the speaker itself: sound, not off again',*is_(pg,False,'sound','on'));W(pg,800)
    touch(pg,VOL);ok('speaker again: off, and kept',*is_(pg,True,'mute','off'));pg.close()
    pg=visit(c);touch(pg,"r.querySelector('#feed .slide.playing')",1200);ok('kept off: full screen opens silent',*is_(pg,True,'mute','off'))
    touch(pg,"r.querySelector('.look .vol')");ok('speaker in full screen: sound, kept',*is_(pg,False,'sound','on'));pg.close()
    pg=visit(c);touch(pg,"r.querySelector('#feed .slide.playing')",1200);ok('first tap opens full screen: with sound',*is_(pg,False,'sound','on'))
    touch(pg,"r.querySelector('.look .x')",900);ok('closed: goes on with sound',*is_(pg,False,'sound','on'))
    pg.evaluate("nx.shadowRoot.querySelector('#app').scrollTop+=1");pg.evaluate("(()=>{const r=nx.shadowRoot,a=r.querySelector('#app'),now=[...r.querySelectorAll('video')].find(v=>!v.paused).parentElement,l=[...r.querySelectorAll('#feed .slide[data-video]')],n=l[l.indexOf(now)+1];a.scrollTop+=n.getBoundingClientRect().top-150})()");W(pg,1200);ok('further videos too',*is_(pg,False,'sound','on'));pg.close()
    pg=visit(c);pg.evaluate("nx.shadowRoot.querySelector('#app').scrollTop=0");W(pg,400);n=0
    touch(pg,"r.querySelectorAll('#tray [data-story]')[1]",1800)
    while n<12 and not pg.evaluate("!!nx.shadowRoot.querySelector('.story video')"):pg.touchscreen.tap(385,180);W(pg,700);n+=1
    ok('story video: with sound',*is_(pg,False,'sound','on'));touch(pg,"r.querySelector('.story [data-do=talevol]')",300);ok('speaker in the story: off, kept',*is_(pg,True,'mute','off'))
    ok('no errors',not pg.err,pg.err);print('ALL RIGHT' if not BAD else BAD);b.close()
