import sys,mock4,nxtest
from nxtest import *
nxtest.handler=lambda r:mock4.handler(r)
Q=lambda pg,js:pg.evaluate(f"()=>{{const r={S};return {js}}}")
def T(pg,js):
    q=pg.evaluate(f"()=>{{const r={S};const e=({js});if(!e)return null;e.scrollIntoView({{block:'center'}});const q=e.getBoundingClientRect();return [q.x+q.width/2,q.y+q.height/2]}}")
    if not q:print('   !! not there:',js);return False
    pg.mouse.click(*q);return True
def B(pg,d,n=0,box=''):return T(pg,f"r.querySelectorAll('{box} [data-do={d}]')[{n}]")
last=lambda pg,n=60:st(pg)['clicks'][-n:]
toast=lambda pg:Q(pg,"[...r.querySelectorAll('.toast')].map(x=>x.textContent).join(' + ')")
W=lambda pg,t:pg.wait_for_timeout(t)
def vis(pg):s=st(pg);return s['path']+' '+','.join(s['vis'])+(' ['+s['over']+']' if s['over'] else '')+(' CLASSIC' if s['mode']!='new' else '')
top=lambda pg:pg.evaluate("[document.querySelectorAll('[data-nx-top]').length,document.querySelectorAll('.port7').length].join('/')")
def pickwin(pg,text):pg.locator('.port7').get_by_text(text,exact=True).click()
if __name__=='__main__':
  with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg=start(b,'early');print('== HOME',vis(pg),'title',Q(pg,"r.querySelector('#home h1').textContent"),'tray first',Q(pg,"r.querySelector('#tray button').textContent"));pg.screenshot(path='h_home.png')
    B(pg,'postmenu');W(pg,700);pg.screenshot(path='h_pm.png');print('post menu open',top(pg));pickwin(pg,'Copy link');W(pg,900);print('  picked',last(pg),'|',toast(pg),top(pg))
    B(pg,'likers');W(pg,1500);print('likers',Q(pg,"[...r.querySelectorAll('.sheet .row')].length"),last(pg,40),top(pg));pg.screenshot(path='h_lik.png');T(pg,"r.querySelector('.sheet .row')");W(pg,1500);print('  -> profile',vis(pg));B(pg,'back',0,'#profile');W(pg,1000)
    B(pg,'repost');W(pg,1500);print('repost',Q(pg,"r.querySelector('[data-do=repost]').className"),toast(pg));W(pg,2700);B(pg,'repost');W(pg,1500);print('  undo',Q(pg,"r.querySelector('[data-do=repost]').className+'.'"),toast(pg));W(pg,2700);pg.evaluate('window.deadRepost=1');B(pg,'repost');W(pg,5000);print('  dead',Q(pg,"r.querySelector('[data-do=repost]').className+'.'"),toast(pg))
    print('tagged button',T(pg,"r.querySelector('[data-do=tags]')"));W(pg,400);pg.screenshot(path='h_tags.png');print('  names',Q(pg,"[...r.querySelectorAll('.named .tg')].map(x=>x.textContent).join()"));T(pg,"r.querySelector('.named .tg')");W(pg,1500);print('  ->',vis(pg));B(pg,'back',0,'#profile');W(pg,900)
    T(pg,"r.querySelector('#feed .tagged')");W(pg,4500);print('hashtag',vis(pg),'way back shown',Q(pg,"!r.getElementById('home2').hidden"));pg.screenshot(path='h_tag.png');T(pg,"r.getElementById('home2')");W(pg,3500);print('  back',vis(pg))
    B(pg,'feeds');W(pg,300);pg.screenshot(path='h_feeds.png');B(pg,'feed1');W(pg,2500);print('following feed',pg.evaluate('location.href'),Q(pg,"r.querySelector('#home h1').textContent"),pg.evaluate('__nxTest.db.feed.join()'),Q(pg,"r.querySelectorAll('#feed .post').length"));
    B(pg,'feeds');W(pg,300);B(pg,'feed2');W(pg,3000);print('favorites',pg.evaluate('location.href'),pg.evaluate('__nxTest.db.feed.join()'));B(pg,'feeds');W(pg,300);B(pg,'feed0');W(pg,2500);print('for you',pg.evaluate('location.href'),pg.evaluate('__nxTest.db.feed.length'),Q(pg,"r.querySelectorAll('#feed .post').length"))
    T(pg,"r.querySelector('#tray .mine')");W(pg,900);print('own story',top(pg));pickwin(pg,'Story');W(pg,1200);print('  ',last(pg,14),vis(pg));T(pg,"r.getElementById('home2')");W(pg,1200);print('  back',vis(pg))
    if 'story' in sys.argv:pass
    print('ring on post',Q(pg,"r.querySelector('#feed .ring')?.dataset.story"));T(pg,"r.querySelector('#feed .ring')");W(pg,1700);print('  story',vis(pg));pg.screenshot(path='h_story.png')
    print('== STORY line',Q(pg,"r.querySelector('.story').className"),pg.evaluate("(()=>{const e=document.querySelector('.sline textarea'),q=e.getBoundingClientRect();return [Math.round(q.y),getComputedStyle(e).visibility,document.elementFromPoint(q.x+20,q.y+9)===e]})()"),'spots',Q(pg,"[...r.querySelectorAll('.spots > *')].map(x=>x.getAttribute('aria-label')+(x.href||'')).join()"))
    pg.locator('.sline textarea').click();W(pg,3000);a=pg.evaluate('location.pathname');pg.keyboard.type('Schön!');W(pg,3500);print('writing: stays',a==pg.evaluate('location.pathname'),Q(pg,"[...r.querySelectorAll('.bars u')].map(u=>u.style.width).join()"));pg.keyboard.press('Enter');W(pg,300);print('  sent',last(pg,45));pg.locator('.sline [data-slike]').click();W(pg,200);print('  like',last(pg,45))
    pg.mouse.click(200,300);W(pg,400);B(pg,'talemenu');W(pg,700);pg.screenshot(path='h_smenu.png');print('story menu',top(pg));pg.mouse.click(200,60);W(pg,900);print('  closed',top(pg),vis(pg))
    print('-- hold 4 s, old viewer runs ahead');pg.goto('https://www.instagram.com/');W(pg,2500);T(pg,"r.querySelector('#tray [data-story]')");W(pg,3000);pg.mouse.move(200,350);pg.mouse.down();W(pg,4500);print('  held',vis(pg),last(pg,30),Q(pg,"r.querySelector('.story').className"));pg.mouse.up();W(pg,500);print('  after',vis(pg),Q(pg,"r.querySelector('.story').className"))
    for i,n in ((0,'link'),(1,'post'),(2,'user')):
        pg.goto('https://www.instagram.com/');W(pg,2500);T(pg,"r.querySelector('#tray [data-story]')");W(pg,1500);h=Q(pg,f"r.querySelectorAll('.spots > *')[{i}]?.outerHTML.slice(0,150)");T(pg,f"r.querySelectorAll('.spots > *')[{i}]") if i else 0;W(pg,2500);print('spot',n,vis(pg),h if not i else '')
        if i:pg.go_back();W(pg,1500);print('  back',vis(pg))
    pg.err and print(pg.err)
