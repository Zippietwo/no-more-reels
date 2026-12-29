# Several new messages in one chat: each one counts, on the Messages button and in the list of chats.
# python3 several.py [other version of the script] [shot.png]
from number import *
SET="""([key,seen,rows,more])=>{const t=__nxTest.db.threads.get(key),n=Date.now(),at=x=>String(n-x*6e4);t.list=[];t.likes=[];t.seen=0;t.at=0;t.more=undefined;
 JSON.parse(JSON.stringify({data:{x:{thread_key:key,thread_fbid:t.fbid,last_activity_timestamp_ms:at(Math.min(...rows.map(r=>r[0]-(r[2]==='liked')))),slide_read_receipts:[{participant_fbid:t.me,watermark_timestamp_ms:at(seen)}],slide_messages:{edges:rows.map(([ago,who,kind],i)=>({node:{__typename:'SlideMessage',id:key+'s'+ago,message_id:key+'s'+ago,thread_fbid:t.fbid,sender_fbid:who?t.users[0].id:t.me,timestamp_ms:at(ago),reactions:kind==='liked'?[{log_message_id:'l'+ago,reaction:'❤',reaction_timestamp_ms:at(ago-1),sender_fbid:t.users[0].id}]:[],content:REEL(kind)}})),page_info:{has_next_page:!!more,end_cursor:more?'x':null}}}}}))}"""
KIND="window.REEL=k=>k==='note'?{__typename:'SlideMessageAdminText',is_reaction_action_log:false,text_fragments:[{plaintext:'Renamed the chat'}]}:k==='text'||k==='liked'?{__typename:'SlideMessageText',text_body:'Hallo'}:{__typename:'SlideMessageXMAContent'}"
LIVE="""key=>{const t=__nxTest.db.threads.get(key);JSON.parse(JSON.stringify({data:{slide_delta_processor:[{__typename:'SlideUQPPNewMessage',message:{__typename:'SlideMessage',id:'live'+Date.now(),message_id:'live'+Date.now(),thread_fbid:t.fbid,sender_fbid:t.users[0].id,timestamp_ms:String(Date.now()),reactions:[],content:{__typename:'SlideMessageXMAContent'}}}]}}))}"""
ROW="(()=>{const u=r.querySelector('#inbox [data-thread=\"%s\"] u');if(!u)return '';const q=u.getBoundingClientRect(),c=getComputedStyle(u);return (q.width<5||c.opacity<1||c.visibility!=='visible'?'unseen ':'')+(u.textContent||'dot')})()"
ROW2="r.querySelector('#inbox [data-thread=\"%s\"] small').textContent"
if __name__=='__main__':
  with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome');bad=0
    pg=start(b,'early','/');W(pg,1500);pg.evaluate(GONE);pg.evaluate(KIND)
    def check(name,num,row=None,key=A):
        global bad;W(pg,500);got=[Q(pg,NUM)]+([Q(pg,ROW%key)] if row is not None else []);want=[num]+([row] if row is not None else []);bad+=got!=want;print('  ','OK   ' if got==want else 'WRONG',name,got,'' if got==want else f'instead of {want}',flush=True)
    chat=lambda key,seen,rows,more=False:pg.evaluate(SET,[key,seen,rows,more])
    four=[[m,1,'reel'] for m in (2,3,4,5)]
    pg.evaluate(OLD,1);W(pg,1700);T(pg,"r.querySelector('[data-do=\"chat\"]')");W(pg,1200)
    for i in range(12):pg.evaluate("k=>{const t=__nxTest.db.threads.get(k);if(t){t.seen=Date.now();t.more=false}}",str(70010+i))
    chat(B,0,[[90,0,'text']]);chat(A,60,four+[[70,0,'text']]);check('four reels, one chat','4','4')
    if len(sys.argv)>2:chat(B,60,[[7,1,'text']]);W(pg,400);pg.screenshot(path=sys.argv[2]);chat(B,0,[[90,0,'text']])
    chat(A,60,four,True);check('all we know are new, there are more','4+','4+')
    chat(A,60,four[:1]+[[70,0,'text']]);check('one reel: a dot','1','dot')
    chat(A,60,[[2,1,'reel'],[3,1,'reel'],[4,0,'text'],[5,1,'reel'],[70,0,'text']]);check('answered in between','2','2')
    chat(A,60,[[2,1,'reel'],[3,1,'note'],[70,0,'text']]);check('a note is no message','1','dot')
    chat(A,60,[[3,0,'liked']]);check('a like only','1','dot')
    chat(A,60,four+[[70,0,'text']]);chat(B,60,[[7,1,'text'],[8,1,'text'],[70,0,'text']]);check('two chats, 4 and 2','6','4');check('  the other row','6','2',B)
    W(pg,1100);pg.evaluate(LIVE,B);check('one more comes in','7','3',B)
    pg.evaluate(READ,A);check('the first chat read','3','',A);pg.evaluate(READ,B);check('both read','','',B)
    chat(A,60,four+[[70,0,'text']]);T(pg,"r.querySelector('[data-do=\"home\"]')");W(pg,300);pg.evaluate(OLD,1);W(pg,6500);check('home: Instagram says 1 chat','4')
    pg.evaluate(OLD,3);W(pg,1700);check('home: 3 chats, only one known','6')
    pg.evaluate(OLD,0);W(pg,1700);check('home: Instagram says none','')
    # The form the real page sends for its list: contents named but empty, and a like's log known only by its type
    T(pg,"r.querySelector('[data-do=\"chat\"]')");W(pg,1200);pg.evaluate(READ,B)
    REAL="""([key,seen,rows])=>{const t=__nxTest.db.threads.get(key),n=Date.now(),at=x=>String(n-x*6e4);t.list=[];t.likes=[];t.seen=0;t.at=0;
     JSON.parse(JSON.stringify({data:{x:{thread_key:key,thread_fbid:t.fbid,thread_title:t.title,is_muted:false,last_activity_timestamp_ms:at(rows[0][0]),slide_read_receipts:[{participant_fbid:t.me,watermark_timestamp_ms:at(seen)}],slide_messages:{edges:rows.map(([ago,mine,type,name,snip])=>({node:{__typename:'SlideMessage',id:'r'+ago,message_id:'r'+ago,thread_fbid:t.fbid,sender_fbid:mine?t.me:t.users[0].id,timestamp_ms:at(ago),content_type:type,igd_snippet:snip,content:{__typename:name}}})),page_info:{has_next_page:true,end_cursor:'x'}}}}}))}"""
    share=['MESSAGE_INLINE_SHARE','SlideMessageXMAContent','x sent an attachment.'];like=[0,'REACTION_LOG_XMAT','SlideMessageAdminText','Liked a message'];mine=[30,1,'TEXT','SlideMessageText','You: Hallo']
    pg.evaluate(REAL,[A,19,[[2,0]+share,[3,0]+share,[4,0]+share,[20]+like,mine]]);check('real form: three reels after a like','3','3')
    pg.evaluate(REAL,[A,25,[[20]+like,mine]]);check('real form: only the like','1','dot');got=Q(pg,ROW2%A);ok=got.startswith('Liked a message');bad+=not ok;print('  ','OK   ' if ok else 'WRONG','  its line',repr(got))
    print('   errors',pg.err);print('ALL RIGHT' if not bad else f'{bad} WRONG')
