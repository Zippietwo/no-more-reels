# Recent searches: all, a single one, cancelled, refused by the server, and the same word searched twice
from nxtest9 import *
import mock2
say=lambda pg:Q(pg,"r.querySelector('#found').innerText.replace(/\\s*\\n+/g,' | ').slice(0,110)")+('  toast: '+toast(pg) if toast(pg) else '')
def fresh(b,ok=True,path='/explore/'):
    mock2.recent[:]=mock2.RECENT;mock2.wipe['ok']=ok;pg=start(b,'early',path);W(pg,1500);return pg
def again(pg):pg.goto('https://www.instagram.com/');W(pg,1500);B(pg,'search',0,'#bar');W(pg,2000);return say(pg)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg=fresh(b);print('list        ',say(pg));pg.screenshot(path='clear1.png')
    T(pg,"r.getElementById('q')");B(pg,'forget');W(pg,400);pg.screenshot(path='clear2.png');print('asks        ',Q(pg,"r.querySelector('.menu').innerText.replace(/\\n+/g,' | ')"));B(pg,'back',0,'.menu');W(pg,500);print('cancel      ',say(pg),'server',mock2.recent)
    B(pg,'forget');W(pg,400);B(pg,'wipe');W(pg,200);print('on its way  ',say(pg));W(pg,1500);print('clear all   ',say(pg),'server',mock2.recent,'windows left',top(pg));print('  after a reload',again(pg))
    pg=fresh(b);T(pg,"r.querySelectorAll('[data-drop]')[0]");W(pg,50);T(pg,"r.querySelectorAll('[data-drop]')[2]");W(pg,2000);print('two singles ',say(pg),'server',mock2.recent,vis(pg));print('  after a reload',again(pg))
    pg=fresh(b,False);B(pg,'forget');W(pg,400);B(pg,'wipe');W(pg,1500);print('refused all ',say(pg));T(pg,"r.querySelectorAll('[data-drop]')[0]");W(pg,1200);print('refused one ',say(pg),'faded',Q(pg,"r.querySelectorAll('.busy').length"))
    pg=fresh(b)
    for i in (1,2):
        T(pg,"r.getElementById('q')");pg.keyboard.type('ber');W(pg,2200);print('search',i,'   ',say(pg),'spinner',Q(pg,"!!r.querySelector('#found .spin')"));B(pg,'clear');W(pg,900);print('  field empty',say(pg))
    T(pg,"r.getElementById('q')");pg.keyboard.type('ber');W(pg,1500);B(pg,'clear');W(pg,350);B(pg,'forget');W(pg,500);B(pg,'wipe');W(pg,2500);print('clear right after a search',say(pg),'server',mock2.recent)
    T(pg,"r.getElementById('q')");pg.keyboard.type('mara');W(pg,1500);T(pg,"r.querySelector('#found [data-user]')");W(pg,1500);print('open result ',vis(pg));mock2.recent[:]=['mara.klein'];pg.go_back();W(pg,1500);print('back        ',vis(pg),say(pg))
    print('errors',pg.err)
