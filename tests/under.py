# The lower edge of a chat. On the iPhone, Safari's buttons float over the page: everything fixed ends above them, the page itself goes on below.
# Imitated here: whatever the page (not the fixed parts) would draw is made visible by hiding everything fixed.
# python3 under.py [other version of the script]
import mock5
from nxtest9 import *
import numpy as np,io
from PIL import Image
if len(sys.argv)>1:nxtest.src=open(sys.argv[1]).read()
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
    for scheme in ('dark','light'):
        pg=start(b,'early','/direct/inbox/',scheme);W(pg,800);T(pg,"r.querySelector('#inbox [data-thread=\"70002\"]')");W(pg,2500)
        im=lambda:np.asarray(Image.open(io.BytesIO(pg.screenshot())).convert('RGB')).astype(int)
        info=lambda:Q(pg,"(()=>{const t=r.getElementById('thread'),l=[...t.querySelectorAll('.m')].pop().getBoundingClientRect();return {page:document.scrollingElement.scrollHeight-innerHeight,own:t.scrollHeight-t.clientHeight,at:Math.round(t.scrollTop),lastBottom:Math.round(l.bottom),field:Math.round(document.querySelector('[data-nx-show]').getBoundingClientRect().top)}})()")
        print(scheme,'opened at the end',info());pg.screenshot(path=f'under_{scheme}.png')
        a=im();print('  strip around the field, colors at the left edge',{tuple(x) for x in a[-300:,2].tolist()})
        # what would show below the field on the iPhone: the page without everything fixed
        if Q(pg,"getComputedStyle(r.getElementById('thread')).position")=='fixed':pg.evaluate(f"()=>{S}.getElementById('thread').style.visibility='hidden'")
        pg.evaluate("document.querySelector('[id^=mount_]').style.setProperty('display','none','important')");c=im()
        print('  below the fixed parts: rows with something drawn',int((abs(c-c[-1,2]).max(axis=(1,2))>3).sum()),'of',len(c));pg.context.close()
    # scrolling, older messages, new messages, there and back
    pg=start(b,'early','/direct/inbox/');W(pg,800);T(pg,"r.querySelector('#inbox [data-thread=\"70001\"]')");W(pg,2500)
    at=lambda:Q(pg,"(()=>{const t=r.getElementById('thread');return [Math.round(t.scrollTop),t.scrollHeight-t.clientHeight,t.querySelectorAll('.m').length]})()")
    print('chat with older messages',at());pg.mouse.move(200,300)
    for _ in range(3):pg.mouse.wheel(0,-5000);W(pg,1500);print('  wheel up',at())
    pg.mouse.wheel(0,900);W(pg,400);x=at();T(pg,"r.querySelector('#thread .m a.tile, #thread .m [data-user]')");W(pg,2500);print('  opened',vis(pg));pg.go_back();W(pg,2500);print('  back',vis(pg),'was',x,'now',at())
    Q(pg,"r.getElementById('thread').scrollTop=1e6");W(pg,300);pg.locator('[role=textbox]').click();pg.keyboard.type('Hallo');pg.keyboard.press('Enter');W(pg,1500);print('  wrote something: at the end',at(),pg.err)
