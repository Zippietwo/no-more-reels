import re
s=open('nxtest3.py').read();exec(s[:s.index("with sync_playwright()")])
C=f"""()=>{{const r={S};const m=[...r.querySelectorAll('#feed .slide[data-video]')].map(x=>{{const b=x.getBoundingClientRect();return [Math.abs(b.left)<200?Math.max(0,Math.min(b.bottom,innerHeight)-Math.max(b.top,50))/Math.min(b.height,innerHeight-50):0,x]}}).sort((a,b)=>b[0]-a[0])[0];const v=m&&m[1].querySelector('video');const all=[...r.querySelectorAll('.slide video')].filter(x=>!x.paused).length;return [m?+m[0].toFixed(2):0,!!v&&!v.paused&&v.currentTime>0,all]}}"""
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg=startlow(b,False);bad=[];n=t=0
    for y in list(range(0,12800,210))+list(range(12800,0,-390)):
        pg.evaluate(f'nx.shadowRoot.querySelector(`#app`).scrollTop={y}');pg.wait_for_timeout(330);see,play,cnt=pg.evaluate(C);t+=1
        if see>.55:n+=1
        if (see>.55)!=play and not .45<see<=.55 or cnt>1:bad.append((y,see,play,cnt))
    print('positions',t,'with video in view',n,'wrong',bad,pg.err)
    # scrolling smoothness: long frames while flicking
    pg.evaluate('nx.shadowRoot.querySelector(`#app`).scrollTop=0');pg.evaluate("()=>{window.L=[];let a=performance.now();const f=()=>{const n=performance.now();L.push(n-a);a=n;requestAnimationFrame(f)};requestAnimationFrame(f)}")
    for i in range(12):swipe(pg,650,80,6)
    d=pg.evaluate('L');print('frames',len(d),'slower than 40ms',sum(x>40 for x in d),'worst',round(max(d)))
