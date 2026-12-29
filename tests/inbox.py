# The list of chats when Instagram's answer is late, never comes, or says that there are none: python3 inbox.py [other script]
import sys;OTHER=sys.argv[1:];sys.argv=sys.argv[:1]
from nxtest9 import *
if OTHER:nxtest.src=open(OTHER[0]).read()
import json
BAD=[]
def ok(n,c,x=''):
    print('  ','OK   ' if c else 'WRONG',n,x)
    if not c:BAD.append(n)
SAY="[r.querySelectorAll('#inbox [data-thread]').length,!!r.querySelector('#inbox .spin'),r.querySelector('#inbox .note')?.innerText.replace(/\\s+/g,' ')||'']"
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
    def visit(answer):
        c=b.new_context(viewport={'width':402,'height':754},has_touch=True,is_mobile=True);held=[]
        def h(r):
            if 'inbox=1' in r.request.url:
                if answer=='empty':return r.fulfill(json={'data':{'get_slide_mailbox_for_iris_subscription':{'threads_by_folder':{'edges':[],'page_info':{}}}}})
                held.append(r);return
            nxtest.handler(r)
        c.route('**/*',h);pg=c.new_page();pg.err=[];pg.on('pageerror',lambda e:pg.err.append(str(e)))
        cdp=c.new_cdp_session(pg);cdp.send('Page.enable');cdp.send('Page.addScriptToEvaluateOnNewDocument',{'source':nxtest.src,'worldName':'us'})
        pg.goto('https://www.instagram.com/');W(pg,2000);T(pg,"r.querySelector('#bar [data-do=chat]')");return pg,held
    pg,_=visit('empty');W(pg,2500);s=Q(pg,SAY);ok('no chats: says so',s[0]==0 and 'No messages yet' in s[2],s);ok('no errors',not pg.err,pg.err)
    pg,held=visit('late');W(pg,4000);s=Q(pg,SAY);ok('4 s without an answer: the circle',s==[0,True,''],s)
    W(pg,6500);s=Q(pg,SAY);ok('10 s: not loaded, never "no messages"',s[0]==0 and "haven't loaded" in s[2] and 'No messages' not in s[2],s);pg.screenshot(path='/tmp/inbox.png')
    for r in held:nxtest.handler(r)
    W(pg,1200);s=Q(pg,SAY);ok('the answer comes after all: the chats',s[0]>0 and s[2]=='',s);ok('no errors',not pg.err,pg.err)
    print('ALL RIGHT' if not BAD else BAD);b.close()
