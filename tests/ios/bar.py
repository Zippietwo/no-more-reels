"""What makes Safari shrink its address bar, and what makes it grow again: python3 bar.py UDID WDA [script finger longer length grab own]. An empty page, not the interface."""
import sys, time, traceback
from phone import Phone

p = Phone(sys.argv[1], sys.argv[2])
PAGE = """document.body.style.cssText='margin:0;height:auto;background:#fff';
document.body.innerHTML='<div id=room style="height:calc(100lvh + 92px)"></div><div id=app style="position:absolute;top:1px;left:0;right:0;height:calc(100lvh + 90px);overflow-y:auto;overscroll-behavior:contain"><input id=q style="font-size:16px;margin:300px 20px 0">'+[...Array(90)].map((_,i)=>'<p style="height:40px;margin:0;border-bottom:1px solid #ccc">'+i+'</p>').join('')+'</div><div style="position:fixed;left:40px;right:40px;bottom:12px;height:54px;background:#36c"></div>';
scrollTo(0,1);return 1"""


def say(name, wait=1.2):
    time.sleep(wait)
    q = p.js("return [innerHeight,Math.round(visualViewport.height),Math.round(scrollY),Math.round(document.querySelector('#app')?.scrollTop||0)]")
    p.say('  ', 'SMALL' if q[0] > 730 else 'large', name, '| inner, visual, page, box', q)
    return q[0] > 730


def fresh(name):
    p.say('\n' + name)
    p.open('/__blank', 2)
    p.js(PAGE)
    return say('start')


loose = "app.style.overflowY='hidden';return 1"
box = "app.style.overflowY='auto';return 1"


def script():
    fresh('Only by script')
    p.js('scrollTo(0,90);return 1'); say('scrollTo 90')
    p.js('scrollTo({top:1,behavior:"smooth"});return 1'); say('smooth to 1')
    p.js('scrollTo({top:90,behavior:"smooth"});return 1'); say('smooth to 90')
    p.js("let i=0;scrollTo(0,1);const f=()=>{scrollTo(0,1+i*3);if(i++<30)requestAnimationFrame(f)};f();return 1"); say('small steps')
    p.js("addEventListener('touchend',()=>scrollTo({top:scrollY>40?1:90,behavior:'smooth'}));return 1"); p.touch(200, 500); say('smooth, during a tap'); p.touch(200, 500); say('and again')


def finger():
    fresh('A finger moves the page by at most 90 points')
    p.swipe(200, 600, 200, 400); say('finger in the box')
    p.js(loose)
    p.swipe(200, 600, 200, 570); say('finger on the page, 30 points')
    p.swipe(200, 600, 200, 400); say('finger on the page, 200 points')
    for y in (40, 1, 0):
        p.js(f'scrollTo(0,{y});return 1'); say(f'script puts the page to {y}')
    p.js('scrollTo(0,1);return 1'); p.js(box); say('box again', .5)
    p.swipe(200, 650, 200, 250); say('finger in the box, down')
    p.swipe(200, 300, 200, 500); say('finger in the box, up')
    p.swipe(200, 250, 200, 700, 150); p.swipe(200, 250, 200, 700, 150); p.swipe(200, 250, 200, 700, 150); say('up to the top')
    p.swipe(200, 300, 200, 600); say('pulling at the top')
    p.js("history.pushState({},'','/other/');return 1"); say('new address')
    p.js("app.scrollTop=0;return 1"); p.touch(120, 62 + 312); say('keyboard open', 2.5)
    p.js("document.activeElement.blur();return 1"); say('keyboard closed', 2)
    p.js('history.back();return 1'); say('back')


def longer():
    fresh('The whole list scrolls the page once, then the box takes over')
    p.js("app.style.height='auto';app.style.overflow='visible';room.style.height='0';return 1")
    p.swipe(200, 600, 200, 450); say('finger on the page')
    p.js("const y=scrollY;room.style.height='calc(100lvh + 92px)';app.style.height='calc(100lvh + 90px)';app.style.overflow='hidden auto';app.scrollTop=y-1;scrollTo(0,1);return 1"); say('box takes over')
    p.shot('taken-over')
    p.swipe(200, 300, 200, 500); say('finger in the box, up')
    p.touch(200, 832); say('tap on the small bar'); p.shot('tapped-bar')
    p.js(loose); p.swipe(200, 600, 200, 400); say('finger on the page again')
    p.js("location.href='/__blank?2';return 1"); time.sleep(2); p.js(PAGE); say('another page loaded')


def length():
    p.say('\nHow much longer than the screen must the page be?')
    for n in (150, 200, 260, 340, 440, 600):
        fresh(f'{n} points longer')
        p.js(f"app.style.overflow='visible';app.style.height='calc(100lvh + {n}px)';app.style.overflow='hidden';room.style.height='calc(100lvh + {n}px)';return 1")
        p.swipe(200, 600, 200, 400); say('200 points')
        p.swipe(200, 650, 200, 250, 200); say('400 points, quick')


GRAB = """document.body.style.cssText='margin:0;background:#fff';
document.body.innerHTML='<div id=host><div id=app>'+[...Array(200)].map((_,i)=>'<p style="height:40px;margin:0;border-bottom:1px solid #ccc">'+i+'</p>').join('')+'</div></div>';
const html=document.documentElement,how='HOW';let done=0,y0=0,b0=0;window.__k=[];let last='';
const note=x=>{const s=x+innerHeight+' page '+Math.round(scrollY)+' box '+Math.round(app.scrollTop);if(x||s!==last)__k.push(Math.round(performance.now())+' '+s);last=s};
setInterval(()=>note(''),70);
addEventListener('touchstart',e=>{note('START ');y0=e.touches[0].clientY;b0=app.scrollTop},{passive:!how.includes('start')});
if(how.includes('start'))addEventListener('touchstart',e=>{if(done){note(e.cancelable?'stopped ':'not stoppable ');e.preventDefault()}},{passive:false});
let first=0;addEventListener('touchmove',e=>{if(!done)return;if(first!==y0){first=y0;note(e.cancelable?'move, stoppable ':'move, not stoppable ')}if(how.includes('move')){if(e.cancelable)e.preventDefault();app.scrollTop=b0+y0-e.touches[0].clientY}},{passive:!how.includes('move')});
const take=()=>{if(done||innerHeight<720)return;done=1;const y=scrollY,h=html.scrollHeight;host.style.height=h+'px';app.style.cssText='position:sticky;top:0;height:calc(100lvh + 90px);overflow-y:auto;overscroll-behavior:contain';app.scrollTop=y;
if(how.includes('hidden'))html.style.overflow='hidden';if(how.includes('fixed')){document.body.style.cssText+=';position:fixed;left:0;right:0;top:0'}note('TAKEN ')};
let down=0;addEventListener('touchstart',()=>{down=1},{passive:true});addEventListener('touchend',()=>{down=0;note('END ');take()});addEventListener('resize',()=>{if(!down)take()});
scrollTo(0,1);return 1"""


def grab():
    """Down, then up twice before the page has come to rest. Who gets the second finger, the page or the box?"""
    for how, gap in (('plain', 0), ('hidden', 0), ('move', 0), ('hidden move', 0)):
        p.say(f'\n{how}, {gap} ms more between the swipes')
        p.open('/__blank', 1.5); p.js(GRAB.replace('HOW', how)); time.sleep(.5)
        p.flicks((650, 350), (300, 600), (300, 600), gap=gap); time.sleep(1.5)
        p.say(*['\n     ' + x for x in p.js('return __k')])
        say('at the end', 0)



OWN = """document.body.style.cssText='margin:0;background:#fff';
document.body.innerHTML='<div id=app>'+[...Array(200)].map((_,i)=>'<p style="height:40px;margin:0;border-bottom:1px solid #ccc">'+i+'</p>').join('')+'</div>';
const how='HOW',html=document.documentElement;let on=0,last='',grip=null,raf=0;window.__k=[];
const note=x=>{const s=x+innerHeight+' page '+Math.round(scrollY);if(x||s!==last)__k.push(Math.round(performance.now())+' '+s);last=s};
setInterval(()=>{note('');if(!on&&innerHeight>=753){on=1;note('SMALL ');if(how.includes('action'))app.style.touchAction='pan-x';if(how.includes('hidden'))html.style.overflow='hidden'}},16);
addEventListener('touchstart',e=>{cancelAnimationFrame(raf);note('START ');grip=on?{y:e.touches[0].clientY,at:null,t:e.timeStamp,v:0}:null},{passive:true});
addEventListener('touchmove',e=>{if(!grip)return;const y=e.touches[0].clientY;if(grip.at===null){note(e.cancelable?'move, stoppable ':'move, not stoppable ');grip.at=scrollY;grip.y=y}if(e.cancelable)e.preventDefault();
 const dt=e.timeStamp-grip.t;if(dt>0)grip.v=(grip.last-y)/dt||0;grip.t=e.timeStamp;grip.last=y;scrollTo(0,grip.at+grip.y-y)},{passive:false});
addEventListener('touchend',()=>{note('END ');if(!grip)return;let v=grip.v,y=scrollY,was=performance.now();grip=null;const f=n=>{const k=Math.pow(.998,Math.max(0,n-was));was=n;y+=v*(1-k)/.002;v*=k;scrollTo(0,y);if(Math.abs(v)>.02&&y>0)raf=requestAnimationFrame(f)};raf=requestAnimationFrame(f)});
scrollTo(0,1);return 1"""


def own():
    """The page stays long and rolls by itself; from the moment the bar is small the script moves it for the next fingers. Does Safari let it?"""
    for how in ('action', 'action hidden', 'hidden', 'nothing'):
        p.say('\n' + how)
        p.open('/__blank', 1.5); p.js(OWN.replace('HOW', how)); time.sleep(.5)
        p.flicks((650, 350), (650, 350), (300, 600), (300, 500)); time.sleep(1.5)
        k = p.js('return __k'); p.say(*['\n     ' + x for i, x in enumerate(k) if i % 6 == 0 or not x.split()[1].isdigit()])
        say('at the end', 0)


try:
    p.calibrate()
    for f in [globals()[n] for n in sys.argv[3:]] or (script, finger, longer, length):
        try:
            f()
        except Exception as e:
            p.say('   !! broke off:', str(e)[:500]); traceback.print_exc()
finally:
    p.close()
