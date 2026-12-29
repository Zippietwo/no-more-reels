# The number on the Messages button. Instagram's phone page has no button bar in the messages, so its own number is missing there.
# python3 number.py [other version of the script]
from nxtest9 import *
if len(sys.argv)>1:nxtest.src=open(sys.argv[1]).read()
OLD="n=>{const b=document.querySelector('#nav a[href=\"/direct/inbox/\"] b');b.textContent=n||''}"
# As on the real page: the bar isn't there at all in the messages
GONE="""()=>{const nav=window.nav=document.querySelector('#nav'),box=nav.parentElement,ask=nav.querySelector('a[href="/direct/inbox/"]');window.goInbox=ask;
 setInterval(()=>{const off=/^\\/direct\\//.test(location.pathname);if(off&&nav.isConnected)nav.remove();else if(!off&&!nav.isConnected)box.append(nav)},20)}"""
STATE="""rows=>{for(const [key,ago,read] of rows){const t=__nxTest.db.threads.get(key),n=Date.now(),at=String(n-ago*6e4),from=t.users[0].id;t.list=[];
 JSON.parse(JSON.stringify({data:{x:{thread_key:key,thread_fbid:t.fbid,last_activity_timestamp_ms:at,slide_read_receipts:[{participant_fbid:t.me,watermark_timestamp_ms:read?String(n):'1'}],slide_messages:{edges:[{node:{__typename:'SlideMessage',id:'n'+key+at,message_id:'n'+key+at,thread_fbid:t.fbid,sender_fbid:from,timestamp_ms:at,content:{__typename:'SlideMessageText',text_body:'Neu'},reactions:[]}}],page_info:{}}}}}))}}"""
READ="""key=>{const t=__nxTest.db.threads.get(key);JSON.parse(JSON.stringify({data:{slide_delta_processor:[{__typename:'SlideUQPPMarkRead',thread_fbid:t.fbid,read_timestamp_ms:String(Date.now()+1000)}]}}))}"""
NUM="(()=>{const e=r.querySelector('[data-do=\"chat\"] em');return e?e.textContent:''})()"
A,B='70001','70002'
if __name__=='__main__':
  with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome');bad=0
    def check(name,want,wait=300):
        global bad;W(pg,wait);got=Q(pg,NUM);bad+=got!=want;print('  ','OK   ' if got==want else 'WRONG',name,repr(got),'' if got==want else 'instead of '+repr(want),flush=True)
    pg=start(b,'early','/');W(pg,1500);pg.evaluate(GONE)
    tap=lambda s:T(pg,f"r.querySelector('{s}')")
    pg.evaluate(OLD,2);check('home: Instagram\'s number','2',1700)
    tap('[data-do="chat"]');W(pg,1200);pg.evaluate(STATE,[[A,5,0],[B,9,0]]+[[str(70010+i),900+i,1] for i in range(4)]);check('list open, two unread','2')
    pg.evaluate(READ,A);check('one read','1');pg.evaluate(READ,B);check('both read','')
    W(pg,1100);pg.evaluate(STATE,[[A,0,0]]);check('a new message','1');pg.evaluate(READ,A);check('read too','')
    # Opened with a finger; the old page reports it as read
    W(pg,1100);pg.evaluate(STATE,[[B,0,0]]);check('another one','1')
    T(pg,"r.querySelector('#inbox [data-thread=\"70002\"]')");W(pg,1000);pg.evaluate(READ,B);W(pg,300);T(pg,"r.querySelector('#thread [data-do=\"back\"]')");check('chat opened and back','',900)
    tap('[data-do="home"]');check('home, bar still says 2: ours is newer','',900)
    pg.evaluate(OLD,1);check('home, Instagram says 1','1',1700)
    pg.evaluate(OLD,0);check('home, Instagram says none','',1700)
    pg.evaluate(OLD,3);W(pg,1700);tap('[data-do="chat"]');W(pg,900);check('3, but none unread in the list: maybe further down','3')
    print('   errors',pg.err);print('ALL RIGHT' if not bad else f'{bad} WRONG')
