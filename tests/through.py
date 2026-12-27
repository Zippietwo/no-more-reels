# Does a tap in a story reach what lies under it? With real touches: a mouse click is dropped when its target disappears, a touch is not.
# python3 through.py [other version of the script]
import sys,mock4,nxtest
from nxtest import *
if len(sys.argv)>1:nxtest.src=open(sys.argv[1]).read()
nxtest.handler=mock4.handler
over=lambda pg:pg.evaluate(f"{S}.querySelector('.story')?{S}.querySelectorAll('.bars i').length:0")
now=lambda pg:pg.evaluate(f"(()=>{{const u=[...{S}.querySelectorAll('.bars u')].filter(x=>x.style.width==='100%').length;return u}})()")
under=lambda pg,x,y:pg.evaluate(f"([x,y])=>{{const e={S}.elementsFromPoint(x,y).find(n=>!n.closest('.story'));const t=e&&e.closest('[data-open],[data-do],[data-user],[data-story]');return t?JSON.stringify({{...t.dataset}}):e&&e.className}}",[x,y])
tile=lambda pg:pg.evaluate(f"(()=>{{const q={S}.querySelectorAll('#profile [data-open]')[2].getBoundingClientRect();return [q.x+q.width/2,q.y+q.height/2]}})()")      # third post of the profile
def through(pg,x,y,gap):                                     # taps until the viewer is gone
    n=0
    while over(pg) and n<25:pg.touchscreen.tap(x,y);n+=1;pg.wait_for_timeout(gap)
    return n
if __name__=='__main__':
  with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
    def high():
        pg=start(b,'early','/berg.zeit/');pg.wait_for_timeout(500);tap(pg,'#profile [data-high]');pg.wait_for_timeout(1500);return pg
    for gap in(150,900):
        pg=high();x,y=tile(pg);print('highlight | pictures',over(pg),'| under the finger',under(pg,x,y));n=through(pg,x,y,gap);pg.wait_for_timeout(4000);r=st(pg)
        print(f'  tapped {n} times, every {gap} ms | wanted /berg.zeit/ | is',r['path'],r['vis'],r['over'],pg.err)
        if r['path']=='/berg.zeit/':
            pg.touchscreen.tap(x,y);pg.wait_for_timeout(1200);print('  the next tap opens a post:',st(pg)['path'])
    pg=high();x,y=tile(pg);through(pg,x,y,60);pg.touchscreen.tap(x,y);pg.wait_for_timeout(2500);print('tapped a post right after the end | wanted a post | is',st(pg)['path'])
    pg=high();tap(pg,'[data-do=taleclose]');pg.wait_for_timeout(3500);print('X | wanted /berg.zeit/ | is',st(pg)['path'])
    # home: something to tap appears under the finger with the next picture
    pg=start(b,'early');tap(pg,'#tray [data-story]',0);pg.wait_for_timeout(1500)
    print('story | things to tap',pg.evaluate(f"[...{S}.querySelectorAll('.spots > *')].map(e=>e.ariaLabel)"))
    pg.evaluate(f"(()=>{{const box={S}.querySelector('.spots');new MutationObserver(()=>{{if(!box.querySelector('.probe'))box.insertAdjacentHTML('beforeend','<button class=probe data-do=spot data-kind=user data-val=berg.zeit style=\"left:300px;top:120px;width:80px;height:80px\"></button>')}}).observe(box,{{childList:true}})}})()")
    pg.touchscreen.tap(340,160);pg.wait_for_timeout(1500);print('next picture has a name there | wanted: story goes on | is',st(pg)['path'],'viewer open:',bool(over(pg)))
    pg.touchscreen.tap(340,160);pg.wait_for_timeout(1500);print('  tapped that name | wanted /berg.zeit/ | is',st(pg)['path'],pg.err)
    b.close()
