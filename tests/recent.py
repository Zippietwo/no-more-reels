# Recent searches right after opening the search, with a field of Instagram's that comes late or doesn't listen yet.
# With a script file as argument: the same for that one, to compare
import sys
from nxtest9 import *
import mock2
if len(sys.argv)>1:nxtest.src=open(sys.argv[1]).read()
# `dead`: how long the field ignores taps, `late`: how long it is missing
SLOW="""([dead,late])=>{const born=new WeakMap();document.addEventListener('click',e=>{if(e.target.nodeName!=='INPUT'||e.target.closest('#nx'))return;if(!born.has(e.target))born.set(e.target,performance.now());if(performance.now()-born.get(e.target)<dead){e.stopImmediatePropagation();e.preventDefault()}},true);
if(late){const real=window.go;window.go=()=>{real();const m=document.querySelector('main'),i=m.querySelector('input');if(i&&location.pathname==='/explore/'){const p=i.parentNode,n=i.nextSibling;i.remove();setTimeout(()=>{if(p.contains(n))p.insertBefore(i,n)},late)}}}}"""
def opened(pg,wait=6000):
    pg.evaluate("""()=>{const r=nx.shadowRoot,t=performance.now();window.log=[];const n=setInterval(()=>{const f=r.getElementById('found'),s=r.getElementById('search').hidden?'-':f.querySelector('.spin')?'circle':f.querySelector('.pair')?'list '+f.querySelectorAll('.pair').length:'Find people';if(!log.length||log.at(-1)[1]!==s)log.push([Math.round(performance.now()-t),s])},10)}""")
    B(pg,'search',0,'#bar');W(pg,wait);return ' > '.join(f'{t} ms {s}' for t,s in pg.evaluate('log') if s!='-')
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
    for name,how in (('normal',[0,0]),('field deaf 500 ms',[500,0]),('field 600 ms late',[0,600])):
        mock2.recent[:]=mock2.RECENT;pg=start(b,'early');pg.evaluate(SLOW,how);print(f'{name:18} first time |',opened(pg),vis(pg))
        pg.goto('https://www.instagram.com/');W(pg,1500);pg.evaluate(SLOW,how);mock2.recent[:]=['jonas_w'];print(f'{"":18} next visit |',opened(pg),pg.err or '')
    mock2.recent[:]=[];pg=start(b,'early');print('no searches at all |',opened(pg))
    mock2.recent[:]=mock2.RECENT;pg=start(b,'early');pg.evaluate(SLOW,[0,600]);B(pg,'search',0,'#bar');W(pg,150);T(pg,"r.getElementById('q')");pg.keyboard.type('ber');W(pg,2500);print('typed at once      |',Q(pg,"r.querySelector('#found').innerText.replace(/\\s*\\n+/g,' | ').slice(0,60)"),'old field:',pg.evaluate("document.querySelector('main input').value"))
    pg=start(b,'early');pg.evaluate(SLOW,[0,900]);B(pg,'search',0,'#bar');W(pg,200);B(pg,'home',0,'#bar');W(pg,2500);print('left at once       |',vis(pg),pg.err or '')
