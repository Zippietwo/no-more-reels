from nxtest9 import *
import sys,io,numpy as np
from PIL import Image
if len(sys.argv)>1:nxtest.src=open(sys.argv[1]).read()
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
    for scheme in ('dark','light'):
        pg=start(b,'early','/',scheme);pg.evaluate(f"()=>{{const r={S},d=document.createElement('style');d.textContent='#feed img,#feed video{{visibility:hidden}} #feed .pic,#feed .slide{{background:#fff!important}} .post .who2,.post .dots{{visibility:hidden}}';r.append(d);nx.shadowRoot.querySelector(`#app`).scrollTop=300}}");W(pg,900);pg.evaluate(f"()=>{S}.getElementById('bar').classList.remove('low')");W(pg,500)
        shot=lambda:np.asarray(Image.open(io.BytesIO(pg.screenshot(clip={'x':0,'y':660,'width':402,'height':94}))).convert('RGB')).astype(int)
        hide=lambda v:pg.evaluate(f"v=>{{{S}.getElementById('bar').style.visibility=v}}",v)
        hide('hidden');base=shot();hide('');now=shot()
        if scheme=='dark':Image.fromarray(now.astype('uint8')).save('edge.png')
        d=abs(now-base).max(axis=(1,2));print(scheme,'at rest: difference in the last rows above the cut',d[-24:].tolist())
        worst=[]
        for low in (True,False):
            pg.evaluate(f"v=>{{const b={S}.getElementById('bar');b.classList.toggle('low',v);b.getAnimations().forEach(a=>a.pause())}}",low)
            for t in (30,60,90,120,150,180,215):
                pg.evaluate(f"t=>{S}.getElementById('bar').getAnimations().forEach(a=>a.currentTime=t)",t);worst.append(int(abs(shot()-base).max(axis=(1,2))[-2:].max()))
            pg.evaluate(f"()=>{S}.getElementById('bar').getAnimations().forEach(a=>a.finish())")
        print('   while leaving / coming back',worst,pg.err)
