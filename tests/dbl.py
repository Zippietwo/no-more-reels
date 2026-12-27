from nxtest9 import *
import sys
if len(sys.argv)>1:nxtest.src=open(sys.argv[1]).read()
def openchat(b):
    pg=start(b,'early','/direct/inbox/');W(pg,1000);T(pg,"r.querySelector('#inbox [data-thread]')");W(pg,2500);return pg
def dbl(pg,x,y,gap):
    pg.touchscreen.tap(x,y);W(pg,gap);pg.touchscreen.tap(x,y)
if __name__=='__main__':
  with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome');pg=openchat(b)
    ids=pg.evaluate("[...__nxTest.db.threads.values()].find(t=>t.list.length>5).list.map(m=>[m.id,m.kind,m.own||''])")
    for gap in (180,):
      print('gap',gap)
      for i,k,own in ids:
        q=Q(pg,f"(()=>{{const m=[...r.querySelectorAll('.m')].find(x=>x.dataset.m==='{i}');const e=m&&m.querySelector('.bb');if(!e)return null;e.scrollIntoView({{block:'center'}});const q=e.getBoundingClientRect();return [q.x+q.width*.45,Math.min(700,Math.max(70,q.y+q.height*.45))]}})()")
        if not q:print('  ',i,k,'no bubble');continue
        W(pg,250);n0=len(st(pg)['clicks']);own0=pg.evaluate(f"[...__nxTest.db.threads.values()].find(t=>t.list.length>5).list.find(m=>m.id==='{i}')?.own")
        dbl(pg,*q,gap);W(pg,2600);s=st(pg)
        own1=pg.evaluate(f"[...__nxTest.db.threads.values()].find(t=>t.list.length>5)?.list.find(m=>m.id==='{i}')?.own")
        moved=s['path']!='/direct/t/70001/' or s['over'] or 'thread' not in s['vis'] or s['mode']!='new'
        print('  ',i,k,repr(own0),'->',repr(own1),'HEART' if own1!=own0 else '-- nothing','| opened: '+s['path']+' '+','.join(s['vis'])+' '+s['over']+' '+s['mode'] if moved else '',toast(pg),pg.evaluate("document.getElementById('ms')?.scrollTop|0"),flush=True)
        if moved or len(pg.context.pages)>1:pg.context.close();pg=openchat(b)
    print('blocked because off screen',pg.evaluate('offscreen7'),pg.err)
