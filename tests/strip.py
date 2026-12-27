# Imitates Safari's strip: 49px above the page. Fixed things slide down by what is visible of it, and the page can rest there.
# 'step' is how it really behaved in a recording: while it shows, scrolling to 1 moves it by one point only.
from nxtest9 import *
FAKE="""(()=>{const H=49;window.__s={y:-H,log:[],mode:MODE,lie:0,t0:performance.now()};const real=window.scrollTo.bind(window),d=Object.getOwnPropertyDescriptor(window,'scrollY');
const out=()=>__s.y<0?-__s.y:0;
const draw=()=>{const e=document.documentElement;if(e)e.style.setProperty('transform','none');window.visualViewport.dispatchEvent(new Event('scroll'));window.dispatchEvent(new Event('scroll'))};
Object.defineProperty(window,'scrollY',{get:()=>performance.now()<__s.lie?1:__s.y<0?(__s.mode==='neg'?__s.y:0):Math.max(1,d.get.call(window))});
Object.defineProperty(visualViewport,'offsetTop',{get:()=>__s.mode==='none'?0:__s.y<0&&__s.mode==='neg'?__s.y:0});
Object.defineProperty(visualViewport,'height',{get:()=>innerHeight-(__s.mode==='size'?out():0)});
window.scrollTo=function(a,b){const t=typeof a==='object'?a.top:b;__s.log.push(typeof a==='object'?'smooth '+t:t);if(__s.mode==='step'&&__s.y<0&&typeof a!=='object'){__s.y+=t;if(__s.y>=0)__s.y=1;else __s.lie=performance.now()+150;if(__s.y>0)__s.gone=performance.now();setTimeout(draw,0)}else if(t>=0){__s.y=1;setTimeout(draw,0)}return real.apply(window,arguments)};
__s.pull=y=>{__s.y=y;draw()}})()"""
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
    for mode in ('neg','size','none','step'):
        c=b.new_context(viewport={'width':402,'height':754},device_scale_factor=2,has_touch=True,is_mobile=True,color_scheme='dark');c.route('**/*',nxtest.handler);c.add_init_script(FAKE.replace('MODE',"'"+mode+"'"))
        pg=c.new_page();pg.err=[];pg.on('pageerror',lambda e:pg.err.append(str(e)));cdp=c.new_cdp_session(pg);cdp.send('Page.enable');cdp.send('Page.addScriptToEvaluateOnNewDocument',{'source':nxtest.src,'worldName':'us'})
        pg.goto('https://www.instagram.com/');pg.wait_for_timeout(2500)
        bar=lambda:Q(pg,"Math.round(r.getElementById('bar').getBoundingClientRect().top)")
        print(mode,'after loading: strip visible',pg.evaluate('__s.y'),'scrolls',pg.evaluate('__s.log.slice(-2)'),'bar',bar())
        touch=lambda t,pts:cdp.send('Input.dispatchTouchEvent',{'type':t,'touchPoints':pts})
        touch('touchStart',[{'x':200,'y':300}]);out=[]
        for y in (-10,-30,-49,-80,-98):pg.evaluate(f'__s.pull({y})');pg.wait_for_timeout(40);out.append((y,bar()))
        pg.wait_for_timeout(500);print('   pulling down, finger on it: bar',out,'strip still there',pg.evaluate('__s.y'))
        touch('touchEnd',[]);pg.evaluate('__s.pull(-49)');t=0
        while pg.evaluate('__s.y')<0 and t<3000:pg.wait_for_timeout(30);t+=30
        pg.wait_for_timeout(100);print('   let go: strip gone after',t,'ms, bar',bar(),'real scroll',pg.evaluate('document.scrollingElement.scrollTop'),pg.err);c.close()
