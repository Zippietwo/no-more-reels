# The top line of a highlight while its pictures are still loading: its title and the picture of the profile, never its number.
# python3 title.py [other version of the script]
import sys,time,mock4,nxtest
from nxtest import *
if len(sys.argv)>1:nxtest.src=open(sys.argv[1]).read()
def slow(r):
    if '/graphql?hl=' in r.request.url:time.sleep(1.5)
    return mock4.handler(r)
nxtest.handler=slow
top=lambda pg:pg.evaluate(f"(()=>{{const b={S}.querySelector('.story .by');return b&&{{name:b.querySelector('b').textContent,face:b.querySelector('img').getAttribute('src'),loading:!!{S}.querySelector('.story .spin')}}}})()")
ok=True
def check(what,is_,want):
    global ok
    good=all(is_[k]==v for k,v in want.items());ok&=good;print('ok ' if good else 'BAD',what,'|',is_)
if __name__=='__main__':
  with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg=start(b,'early','/studio_nord/');pg.wait_for_timeout(500)
    face=pg.evaluate(f"{S}.querySelector('#profile .ava').getAttribute('src')")
    names=pg.evaluate(f"[...{S}.querySelectorAll('#profile [data-high]')].map(x=>x.textContent)");print(names)
    tap(pg,'#profile [data-high]');check('at once',top(pg),{'name':names[0],'face':face,'loading':True})
    pg.wait_for_timeout(3000);check('loaded',top(pg),{'name':names[0],'face':face,'loading':False})
    tap(pg,'[data-do=taleclose]');pg.wait_for_timeout(3500)
    tap(pg,'#profile [data-high]',2);check('another one',top(pg),{'name':names[2],'face':face,'loading':True});print('errors',pg.err)
    # by a link: nothing is known before it has loaded
    pg=start(b,'early','/stories/highlights/18001/');seen=[]
    for _ in range(30):
        t=top(pg)
        if t and t not in seen:seen.append(t)
        pg.wait_for_timeout(100)
    print('by a link',seen)
    good=bool(seen) and not any('highlight:' in t['name'] for t in seen) and seen[-1]['name']=='Alpen';ok&=good;print('ok ' if good else 'BAD','by a link','| errors',pg.err)
    b.close()
  sys.exit(not ok)
