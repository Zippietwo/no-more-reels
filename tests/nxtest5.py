from nxtest import *
b0=lambda pg:pg.evaluate(f"""()=>{{const r={S},n=r.querySelector('.story');if(!n)return 'closed '+location.pathname;const b=n.querySelectorAll('.bars i').length;return [n.querySelector('.by b').textContent,'bars',b,'at',[...n.querySelectorAll('.bars u')].filter(u=>u.style.width=='100%').length,n.querySelector('.spin')?'LOADING':'ok',location.pathname].join(' ')}}""")
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
    for name,gap,n in(('spam 60ms',60,14),('spam 150ms',150,16),('spam 300ms',300,12)):
        pg=start(b);tap(pg,'#tray [data-story]',0);pg.wait_for_timeout(900);log=[];bad=0
        for i in range(n):
            pg.mouse.click(330,400);pg.wait_for_timeout(gap);s=b0(pg);log.append(s)
            m=s.split(' ')
            if 'bars' in m and 'LOADING' not in m and m[0] in names and int(m[2])!=(3 if names.index(m[0])%2 else 2):bad+=1
            if 'LOADING' in m and m[2]!='0':bad+=1
        a=log[-1];t=0
        while 'LOADING' in b0(pg) and t<9000:pg.wait_for_timeout(200);t+=200
        print(name,'| wrong bars',bad,'| last',a,'| recovered after',t,'ms:',b0(pg));pg.wait_for_timeout(2500);print('   later',b0(pg))
        if 'closed' not in b0(pg):tap(pg,'[data-do=taleclose]');pg.wait_for_timeout(1500);print('   close ->',b0(pg),st(pg)['over'])
        tap(pg,'#tray [data-story]',3);pg.wait_for_timeout(1500);print('   reopen',b0(pg),pg.err)
