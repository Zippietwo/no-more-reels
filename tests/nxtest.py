from playwright.sync_api import sync_playwright
from mock2 import *
import sys
import os
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','no-more-reels.user.js')).read()
def start(b,mode='late',path='/',scheme='dark'):
    c=b.new_context(viewport={'width':402,'height':754},device_scale_factor=2,has_touch=True,is_mobile=True,color_scheme=scheme);c.route('**/*',handler)
    pg=c.new_page();pg.err=[];pg.on('pageerror',lambda e:pg.err.append(str(e)+(e.stack or '')[:300]));pg.on('console',lambda m:pg.err.append(m.text) if 'new ui' in m.text else None)
    cdp=c.new_cdp_session(pg);cdp.send('Page.enable')
    if mode=='early':cdp.send('Page.addScriptToEvaluateOnNewDocument',{'source':src,'worldName':'us'})
    pg.goto('https://www.instagram.com'+path)
    if mode=='late':
        pg.wait_for_timeout(300);fid=cdp.send('Page.getFrameTree')['frameTree']['frame']['id'];w=cdp.send('Page.createIsolatedWorld',{'frameId':fid,'worldName':'us'})['executionContextId'];r=cdp.send('Runtime.evaluate',{'expression':src,'contextId':w})
        if 'exceptionDetails' in r:print(r['exceptionDetails'])
    pg.wait_for_timeout(1500);return pg
S="document.querySelector('#nx').shadowRoot"
def st(pg):return pg.evaluate(f"""()=>{{const r={S};return {{path:location.pathname,mode:document.documentElement.dataset.nxMode,vis:['home','profile','post','people','notes','inbox','thread','search'].filter(i=>!r.getElementById(i).hidden),posts:r.querySelectorAll('#feed .post').length,tray:r.querySelectorAll('#tray [data-story]').length,over:r.getElementById('over').firstElementChild?.className||'',y:Math.round(nx.shadowRoot.querySelector(`#app`).scrollTop),batches:old.batches,clicks:old.clicks.join('; '),me:__nxTest.db.feed.length,ended:__nxTest.db.ended}}}}""")
def tap(pg,sel,n=0):pg.evaluate(f"([s,n])=>{S}.querySelectorAll(s)[n].click()",[sel,n])
if __name__=='__main__':
  with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
    for mode in('early','late'):
        pg=start(b,mode);print(mode,st(pg),pg.err)
    pg.screenshot(path='n_home.png')
    for _ in range(45):pg.evaluate('nx.shadowRoot.querySelector(`#app`).scrollTop+=500');pg.wait_for_timeout(120)
    pg.wait_for_timeout(2500);print('scrolled',st(pg),'heard',pg.evaluate('old.scrollsHeard'));pg.screenshot(path='n_end.png')
    codes=pg.evaluate("__nxTest.db.feed.join()");print(codes)
    pg.evaluate('nx.shadowRoot.querySelector(`#app`).scrollTop=900');pg.wait_for_timeout(300);pg.screenshot(path='n_feed.png')
    tap(pg,'#feed [data-do=like]',0);pg.wait_for_timeout(1500);tap(pg,'#feed [data-do=like]',15);pg.wait_for_timeout(2500);tap(pg,'#feed [data-do=save]',3);pg.wait_for_timeout(2000);print('acts',st(pg)['clicks'])
    pg.evaluate('window.deadLike=1');tap(pg,'#feed [data-do=like]',5);pg.wait_for_timeout(300);a=pg.evaluate("__nxTest.db.media.get(__nxTest.db.feed[5]).liked");pg.wait_for_timeout(3500);print('dead like',a,'->',pg.evaluate("__nxTest.db.media.get(__nxTest.db.feed[5]).liked"))
    y=pg.evaluate('nx.shadowRoot.querySelector(`#app`).scrollTop');tap(pg,'#feed [data-do=talk]',2);pg.wait_for_timeout(1800);print('comments',st(pg));pg.screenshot(path='n_comments.png');tap(pg,'.sheet header [data-do=back]');pg.wait_for_timeout(900);print('closed',st(pg),'y was',y)
    tap(pg,'#feed .who [data-user]',4);pg.wait_for_timeout(1800);print('profile',st(pg));pg.screenshot(path='n_profile.png')
    tap(pg,'#profile [data-open]',3);pg.wait_for_timeout(1200);print('post',st(pg));pg.screenshot(path='n_post.png');tap(pg,'#post [data-do=back]');pg.wait_for_timeout(900);print('back',st(pg));tap(pg,'#profile [data-do=back]');pg.wait_for_timeout(900);print('home',st(pg))
    tap(pg,'#tray [data-story]',0);pg.wait_for_timeout(1500);print('story',st(pg));pg.screenshot(path='n_story.png')
    for i in range(3):pg.mouse.click(330,400);pg.wait_for_timeout(900);print(' next',pg.evaluate(f"{S}.querySelector('.story .by b')?.textContent+' '+{S}.querySelectorAll('.bars i').length"),pg.evaluate('location.pathname'))
    tap(pg,'[data-do=taleclose]');pg.wait_for_timeout(900);print('story closed',st(pg))
    tap(pg,'[data-do=search]');pg.wait_for_timeout(900);print('search',st(pg));pg.screenshot(path='n_classic.png');pg.evaluate('nx.shadowRoot.querySelector(`#app`).scrollTop+=300');pg.wait_for_timeout(200);tap(pg,'#bar [data-do=home]');pg.wait_for_timeout(1000);print('home again',st(pg))
    tap(pg,'#bar [data-do=me]');pg.wait_for_timeout(1200);print('me',st(pg));print('errors',pg.err)
    pg=start(b,'late','/','light');pg.screenshot(path='n_light.png')
