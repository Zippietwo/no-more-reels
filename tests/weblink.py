# Does every address keep the ending #weblink, which stops Safari's "Open in the Instagram app" popup. python3 weblink.py
from nxtest9 import *
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
    for start in ('/','/#weblink','/direct/inbox/','/#new'):
        c=b.new_context(viewport={'width':402,'height':754},has_touch=True,is_mobile=True);c.route('**/*',nxtest.handler)
        c.add_init_script("window.__a=[];for(const n of ['pushState','replaceState']){const f=History.prototype[n];History.prototype[n]=function(){const r=f.apply(this,arguments);__a.push(n[0]+' '+location.pathname+location.search+location.hash);return r}}")
        pg=c.new_page();err=[];pg.on('pageerror',lambda e:err.append(str(e)));cdp=c.new_cdp_session(pg);cdp.send('Page.enable');cdp.send('Page.addScriptToEvaluateOnNewDocument',{'source':nxtest.src,'worldName':'us'})
        pg.goto('https://www.instagram.com'+start);pg.wait_for_timeout(3500)
        at=lambda:pg.evaluate('location.pathname+location.search+location.hash')
        tap=lambda s:Q(pg,f"r.querySelector('{s}').click()")
        print('\nopened',start,'->',at())
        for what,do in [('messages',lambda:tap('#bar [data-do=chat]')),('home',lambda:tap('#bar [data-do=home]')),('search',lambda:tap('#bar [data-do=search]')),('back',lambda:pg.go_back()),('back',lambda:pg.go_back()),('forward',lambda:pg.go_forward()),('reload',lambda:pg.reload())]:
            try:do();pg.wait_for_timeout(1500);print('  ',what,at(),'' if at().endswith('#weblink') else '!! ending lost')
            except Exception as e:print('  ',what,'!!',str(e)[:200])
        print('   addresses set since the reload:',pg.evaluate('__a'),'errors',err);c.close()
