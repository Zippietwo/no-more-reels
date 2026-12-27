from nxtest9 import *
import sys
part=sys.argv[1:] or ['p','l','s','i']
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
    if 'p' in part:
        pg=start(b,'early','/mara.klein/');W(pg,1500);print('== PROFILE',vis(pg));pg.screenshot(path='p1.png')
        print('text',Q(pg,"r.querySelector('#profile .bio').innerText.replace(/\\n/g,' / ')"),'links',Q(pg,"[...r.querySelectorAll('#profile .bio a')].map(a=>a.href).join()"))
        T(pg,"r.querySelector('#profile .face')");W(pg,2200);print('face -> story',vis(pg));T(pg,"r.querySelector('.story [data-do=shut], .story [aria-label=Close]')");W(pg,1500);print('  closed',vis(pg))
        if '/mara.klein/' not in vis(pg):pg.goto('https://www.instagram.com/mara.klein/');W(pg,2500)
        for i,t in ((1,'reposts'),(2,'tagged'),(0,'posts')):
            T(pg,f"r.querySelectorAll('.tabs button')[{i}]");W(pg,1700);print('tab',t,vis(pg),'on:',Q(pg,"r.querySelector('.tabs .on')?.ariaLabel"),'grid',Q(pg,"r.querySelectorAll('#profile .grid button').length"),Q(pg,"r.querySelector('#profile .grid button')?.dataset.open"),'spin',Q(pg,"!!r.querySelector('#profile .spin')"))
        T(pg,"r.querySelectorAll('.tabs button')[2]");W(pg,1500);T(pg,"r.querySelectorAll('#profile .grid button')[1]");W(pg,1700);print('open tagged post',vis(pg));B(pg,'back',0,'#post');W(pg,1500);print('  back',vis(pg));B(pg,'back',0,'#profile');W(pg,1500);print('  back from profile',vis(pg))
        pg.goto('https://www.instagram.com/mara.klein/');W(pg,2500)
        B(pg,'usermenu');W(pg,800);pg.screenshot(path='p2.png');print('user menu',top(pg));pickwin(pg,'About this account');W(pg,900);print('  picked',last(pg,30),top(pg))
        print('follow label',Q(pg,"r.querySelector('[data-do=follow]').innerText"));B(pg,'follow');W(pg,1200);pg.screenshot(path='p3.png');print('  menu',top(pg),last(pg,40),Q(pg,"r.querySelector('.menu')?.innerText"));pickwin(pg,'Unfollow');W(pg,1200);print('  unfollowed',last(pg,30),Q(pg,"r.querySelector('[data-do=follow]').innerText"),Q(pg,"r.querySelector('.stat').innerText.replace(/\\n+/g,' ')"));B(pg,'follow');W(pg,1200);print('  followed again',Q(pg,"r.querySelector('[data-do=follow]').innerText"));B(pg,'follow');W(pg,1000);pg.mouse.click(200,200);W(pg,1000);print('  closed by tapping beside',top(pg),Q(pg,"r.querySelector('[data-do=follow]').innerText"))
        pg.goto('https://www.instagram.com/studio_nord/');W(pg,2500);print('not followed: label',Q(pg,"r.querySelector('[data-do=follow]').innerText"),'face',Q(pg,"r.querySelector('#profile .face').outerHTML.slice(0,90)"))
        pg.goto('https://www.instagram.com/ida.b/');W(pg,2500);pg.screenshot(path='p4.png');print('== OWN',vis(pg),'tabs',Q(pg,"[...r.querySelectorAll('.tabs button')].map(x=>x.ariaLabel).join()"))
        T(pg,"r.querySelectorAll('.tabs button')[1]");W(pg,1700);print('saved',vis(pg),Q(pg,"r.querySelectorAll('#profile .grid button').length"))
        B(pg,'ownmenu');W(pg,400);pg.screenshot(path='p5.png');print('own menu',Q(pg,"r.querySelector('.menu').innerText.replace(/\\n+/g,' | ')"))
        for d in ('settings','activity','archive','swap'):
            pg.goto('https://www.instagram.com/ida.b/');W(pg,2200);B(pg,'ownmenu');W(pg,300);B(pg,d,0,'.menu');W(pg,3000);print('  ',d,vis(pg),top(pg))
            if d!='swap':T(pg,"r.getElementById('home2')");W(pg,2800);print('     back',vis(pg))
        pg.goto('https://www.instagram.com/ida.b/');W(pg,2200);B(pg,'editme');W(pg,3000);print('edit',vis(pg));print(pg.err or '')
    if 'l' in part:
        pg=start(b,'early','/mara.klein/followers/');W(pg,1500);print('== FOLLOWERS',vis(pg));pg.screenshot(path='l1.png')
        print('rows',Q(pg,"[...r.querySelectorAll('#people .row')].slice(0,6).map(x=>x.innerText.replace(/\\n/g,'/')).join(' | ')"))
        print('buttons',Q(pg,"[...r.querySelectorAll('#people [data-rel]')].slice(0,6).map(x=>x.innerText).join()"))
        T(pg,"[...r.querySelectorAll('#people [data-rel]')].find(x=>x.innerText=='Follow')");W(pg,1200);print('  follow',last(pg,40),Q(pg,"[...r.querySelectorAll('#people [data-rel]')].slice(0,6).map(x=>x.innerText).join()"),toast(pg))
        T(pg,"[...r.querySelectorAll('#people [data-rel]')].find(x=>x.innerText=='Following')");W(pg,900);print('  unfollow asks',top(pg));pg.screenshot(path='l2.png')
        if pg.locator('.port7').count():pg.locator('.port7').get_by_text('Unfollow',exact=True).click();W(pg,900)
        print('  ',last(pg,60),Q(pg,"[...r.querySelectorAll('#people [data-rel]')].slice(0,6).map(x=>x.innerText).join()"),vis(pg))
        T(pg,"r.querySelector('#people input')");pg.keyboard.type('jonas');W(pg,900);print('search',Q(pg,"[...r.querySelectorAll('#people .row')].map(x=>x.innerText.split('\\n')[0]).join()"),Q(pg,"r.activeElement?.value"))
        pg.goto('https://www.instagram.com/ida.b/followers/');W(pg,2500);print('own followers',Q(pg,"[...r.querySelectorAll('#people [data-rel]')].slice(0,4).map(x=>x.innerText).join()"));n=Q(pg,"r.querySelectorAll('#people .row').length");T(pg,"r.querySelector('#people [data-rel]')");W(pg,900);print('  remove asks',top(pg));pg.locator('.port7').get_by_text('Remove',exact=True).click();W(pg,900);print('  ',last(pg,40),n,'->',Q(pg,"r.querySelectorAll('#people .row').length"));print(pg.err or '')
    if 's' in part:
        pg=start(b,'early','/explore/');W(pg,1500);print('== SEARCH',vis(pg));pg.screenshot(path='s1.png');print('recent',Q(pg,"r.querySelector('#found').innerText.replace(/\\n+/g,' | ').slice(0,200)"));B(pg,'forget');W(pg,500);B(pg,'wipe');W(pg,1500);print('cleared',last(pg,30),Q(pg,"r.querySelector('#found').innerText.slice(0,200)"))
        T(pg,"r.getElementById('q')");pg.keyboard.type('ber');W(pg,1500);print('found',Q(pg,"r.querySelector('#found').innerText.replace(/\\n+/g,' | ').slice(0,300)"));pg.screenshot(path='s2.png');print(pg.err or '')
    if 'i' in part:
        pg=start(b,'early','/direct/inbox/');W(pg,1800);print('== INBOX',vis(pg));pg.screenshot(path='i1.png');print('notes',Q(pg,"r.querySelector('#inbox .notes')?.innerText.replace(/\\n+/g,' | ')"))
        T(pg,"r.querySelector('#inbox input')");pg.keyboard.type('jon');W(pg,500);print('own chats',Q(pg,"r.querySelector('#inbox').innerText.replace(/\\n+/g,' | ').slice(0,300)"));B(pg,'everyone');W(pg,2000);print('everyone',Q(pg,"r.querySelector('#inbox').innerText.replace(/\\n+/g,' | ').slice(0,300)"));pg.screenshot(path='i2.png')
        T(pg,"r.querySelector('[data-begin]')");W(pg,2500);print('begin',last(pg,30),vis(pg))
        pg.goto('https://www.instagram.com/direct/inbox/');W(pg,2200);B(pg,'inboxmenu');W(pg,400);pg.screenshot(path='i3.png');print('menu',Q(pg,"r.querySelector('.menu').innerText.replace(/\\n+/g,' | ')"))
        for d in ('requests','group','classic'):
            pg.goto('https://www.instagram.com/direct/inbox/');W(pg,2200);B(pg,'inboxmenu');W(pg,300);B(pg,d,0,'.menu');W(pg,2500);print('  ',d,vis(pg));T(pg,"r.getElementById('home2')");W(pg,2500);print('     back',vis(pg))
        T(pg,"r.querySelector('#inbox [data-thread]')");W(pg,2500);print('chat',vis(pg));B(pg,'chatinfo');W(pg,1200);pg.screenshot(path='i4.png');print('info',last(pg,20),pg.evaluate("document.querySelectorAll('[data-nx-show],[data-nx-top]').length"));pg.locator('[data-ib]').click();W(pg,900);pg.screenshot(path='i5.png');print('  closed',last(pg,20),vis(pg));print(pg.err or '')
