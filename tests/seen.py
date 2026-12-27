# Rings of watched stories. Like the real page, the made-up one reports a picture as watched only if it stayed for 0.8 s (mock4). Here the pictures are in order of time, and after a reload the rings show what was reported.
# python3 seen.py [other version of the script]
import json,sys,mock4,nxtest
from mock4 import mock3
from nxtest import *
from urllib.parse import parse_qs
if len(sys.argv)>1:nxtest.src=open(sys.argv[1]).read()
mock=mock3.mock2.mock;now=mock.now;state={}
cnt=lambda n:3 if names.index(n)%2 else 2
def reel(n,c=None):
    c=c or cnt(n);r=mock.reel(n,c)
    for k,i in enumerate(r['items']):i['taken_at']=now-600-3600*(c-1-k)
    r['latest_reel_media']=r['items'][-1]['taken_at'];r['seen']=state.get(n,0);return r
base=mock.HTML
def swap(h,a,new):return h[:a]+json.dumps(new).replace('</','<\\/')+h[a+json.JSONDecoder().raw_decode(h[a:])[1]:]     # puts other JSON in place of the one that starts at a
def page():
    h=swap(base,base.index('reelsData=')+10,[reel(n) for n in names])
    h=swap(h,h.index('[',h.index('"%s"'%mock.T)),[{**reel(n),'items':[]} for n in names])
    return h
def handler(r):
    url=r.request.url
    if url.endswith('/graphql/query'):
        v=json.loads(parse_qs(r.request.post_data)['variables'][0]);state[v['who']]=max(state.get(v['who'],0),v['reelMediaTakenAt']);return r.fulfill(json={'data':{}})
    if '/graphql?reels=' in url:
        import time;time.sleep(.25);return r.fulfill(json={'data':{mock.R:{'edges':[{'node':reel(url.split('=')[1])}]}}})
    if 'cdninstagram' in url or '/graphql' in url or url.endswith('.mp4'):return mock4.handler(r)
    return r.fulfill(body=page(),content_type='text/html',headers={'content-security-policy':"script-src 'self' blob: 'nonce-abc'"})
nxtest.handler=handler
ring=lambda pg:pg.evaluate(f"()=>{{const r={S};return [...r.querySelectorAll('#tray [data-story]')].slice(0,4).map(b=>b.classList.contains('seen')?'seen':'NEW')}}")
tapn=lambda pg,n,gap:[(pg.mouse.click(330,400),pg.wait_for_timeout(gap)) for _ in range(n)]
if __name__=='__main__':
  with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
    def go(i=0):state.clear();pg=start(b,'early');tap(pg,'#tray [data-story]',i);pg.wait_for_timeout(1500);return pg
    def end(pg,name,want,t=3500):
        a=ring(pg);pg.wait_for_timeout(t);told={n:state.get(n,0)>=reel(n)['latest_reel_media'] for n in names[:4]}
        pg.evaluate("Object.keys(localStorage).filter(k=>k.startsWith('nx-saw')).forEach(k=>localStorage.removeItem(k))");pg.reload();pg.wait_for_timeout(1800);c=ring(pg)
        print(name,'| wanted',want,'| at once',a,'| Instagram was told',list(told.values()),'| after reload',c,pg.err)
    X=lambda pg:(tap(pg,'[data-do=taleclose]'),pg.wait_for_timeout(150))
    pg=go();tapn(pg,1,1300);X(pg);end(pg,'watched all, closed','1')
    pg=go();tapn(pg,1,120);X(pg);end(pg,'tapped fast, closed at once','1')
    pg=go();tapn(pg,1,1300);tapn(pg,1,1500);X(pg);end(pg,'watched 1, first picture of 2','1')
    pg=go();tapn(pg,1,300);tapn(pg,1,1500);tapn(pg,2,300);X(pg);end(pg,'two people, fast','1 2')
    pg=go(1);tapn(pg,1,1000);X(pg);end(pg,'only 2 of 3 pictures','none')
    # an answer with the old state arrives late; then somebody really posts something new
    pg=go();tapn(pg,1,1300);X(pg);tray=lambda add:pg.evaluate("t=>{JSON.parse(t)}",json.dumps({'data':{mock.T:{'tray':[{**reel(n),'seen':0,'items':[],'latest_reel_media':reel(n)['latest_reel_media']+add} for n in names]}},'pad':'x'*100}))
    tray(0);pg.wait_for_timeout(200);print('late old answer | wanted seen |',ring(pg)[0]);tray(3000);pg.wait_for_timeout(200);print('new story posted | wanted NEW |',ring(pg)[0])
    # a tap right after closing still works
    for sel in ('#feed [data-user]','#tray [data-story]:nth-child(4)'):
        pg=go();tapn(pg,1,100);X(pg);tap(pg,sel);pg.wait_for_timeout(2500);s=st(pg);print('tap right after closing',sel,'->',s['path'],s['vis'],s['over'],pg.err)
