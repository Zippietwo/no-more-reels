# Loading ahead: in which order pictures come, what is fetched early, and that nothing gets opened by it
import sys,mock4,nxtest
from nxtest import *
if len(sys.argv)>1:nxtest.src=open(sys.argv[1]).read()       # another version of the script, to compare
seen=[]
M=mock4.mock3.mock2.mock
M.HTML=M.HTML.replace('const get=async p=>{','const get=async p=>{await new Promise(q=>setTimeout(q,600));',1)   # answers take as long as on the real page
def handler(r):
    seen.append(r.request.url.split('/')[-1].replace('_1080x','_').split('.jpg')[0])
    return mock4.handler(r)
nxtest.handler=handler
look=lambda pg:pg.evaluate(f"()=>({{path:location.pathname,len:history.length,touched:old.touched||[],clicks:old.clicks}})")
def go(pg,do,what,ms=4000):                                    # from the tap until something is there, in ms
    return pg.evaluate("""async([d,w,ms])=>{const r=document.querySelector('#nx').shadowRoot,t=performance.now();r.querySelector(`#bar [data-do=${d}]`).click();
      while(performance.now()-t<ms){const e=[...r.querySelectorAll(w)].find(x=>x.offsetParent);if(e)return Math.round(performance.now()-t);await new Promise(q=>setTimeout(q,10))}return 'never'}""",[do,what,ms])
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg=start(b)
    big=[x for x in seen if x[:1]=='p' and x[1:2].isdigit()]
    print('first pictures asked for:',big[:14])
    from mock4 import reel,names                              # the first stories came with the page
    pg.evaluate("t=>{JSON.parse(JSON.stringify({data:{xdt_api__v1__feed__reels_tray:{tray:t}}}))}",[{**reel(n,2),'seen':0} for n in names[:5]])
    pg.wait_for_timeout(9000)
    print('early:',[x for x in seen if 'inbox' in x or 'user=' in x or 'grid=' in x or x.startswith('st_')])
    print('state (path must be /, no clicks):',look(pg))
    n=len(seen);print('messages after',go(pg,'chat','#inbox .row'),'ms, first own requests:',[x for x in seen[n:] if 'graphql' in x])
    pg.wait_for_timeout(1500);print('opened chats:',[x for x in seen[n:] if 'thread' in x])
    pg.evaluate("history.back()");pg.wait_for_timeout(1500)
    print('profile after',go(pg,'me','#profile .grid button'),'ms');pg.wait_for_timeout(1200)
    print('grids:',pg.evaluate(f"{S}.querySelectorAll('#profile .grid button').length"),st(pg)['vis'])
    pg.evaluate("history.back()");pg.wait_for_timeout(1500)
    print('home again',look(pg)['path'],'errors',pg.err)
    # scrolling from the start: the next posts win, nothing else is fetched meanwhile
    seen.clear();pg=start(b)
    late=[]
    for i in range(14):
        pg.evaluate(f"{S}.querySelector('#app').scrollBy(0,500)");pg.wait_for_timeout(300)
        late.append(pg.evaluate(f"""()=>[...{S}.querySelectorAll('#feed .post')].filter(c=>{{const q=c.querySelector('.pic').getBoundingClientRect();return q.bottom>0&&q.top<innerHeight}}).filter(c=>!c.querySelector('.slide img').naturalWidth).length"""))
    print('scrolling: posts without a picture on screen, per step',late,'| early while scrolling:',[x for x in seen if 'inbox' in x or 'user=' in x],'errors',pg.err)
