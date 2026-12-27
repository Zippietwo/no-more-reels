# Likes in a group chat: double tap on every message near the end and on some old ones. The old page must get the heart on exactly that message.
# python3 group.py [other version of the script]
import mock5
from nxtest9 import *
if len(sys.argv)>1:nxtest.src=open(sys.argv[1]).read()
def openg(b,nofiber=False):
    pg=start(b,'early','/direct/inbox/');W(pg,800)
    if nofiber:pg.evaluate('window.noFiber=1')
    T(pg,"r.querySelector('#inbox [data-thread=\"70002\"]')");W(pg,2500);return pg
own=lambda pg,i:pg.evaluate(f"__nxTest.db.threads.get('70002').list.find(m=>m.id==='{i}').own")
def beat(pg,i):
    q=Q(pg,f"(()=>{{const m=[...r.querySelectorAll('.m')].find(x=>x.dataset.m==='{i}');const e=m&&m.querySelector('.bb');if(!e)return null;e.scrollIntoView({{block:'center'}});const q=e.getBoundingClientRect();return [q.x+q.width*('{i}'==='g53'?.93:.45),Math.min(660,Math.max(70,q.y+q.height*.45))]}})()")
    if not q:return print('  ',i,'no bubble')
    W(pg,250);n=len(pg.evaluate('old.clicks'));pg.touchscreen.tap(*q);W(pg,120);pg.touchscreen.tap(*q)
    t=0
    while t<7000 and not any('REACT' in c for c in pg.evaluate(f'old.clicks.slice({n})')) and not toast(pg):W(pg,100);t+=100
    W(pg,500);hit=[c for c in pg.evaluate(f'old.clicks.slice({n})') if 'REACT' in c];ok=len(hit)==1 and hit[0].endswith(' '+i) and bool(own(pg,i))
    print('  ',i,'OK' if ok else 'WRONG',hit,repr(own(pg,i)),t,'ms',toast(pg),flush=True);W(pg,2600 if toast(pg) else 200);return ok
if __name__=='__main__':
  with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome');bad=0
    for nofiber in (False,True):
        pg=openg(b,nofiber);print('== rows','without ids, by what they say' if nofiber else 'with ids','| built on the old page',pg.evaluate("document.querySelectorAll('.r7').length"),'of',pg.evaluate("__nxTest.db.threads.get('70002').list.length"))
        for i in ('g56','g55','g54','g53','g52','g51','g50','g33','g12'):bad+=not beat(pg,i)
        print('   old page back at its place',pg.evaluate("ms.scrollTop"),pg.err);pg.context.close()
    print('ALL RIGHT' if not bad else f'{bad} WRONG')
