# Likes on my messages in the list of chats: preview, time, order and unread mark, as in Instagram's own list.
# python3 liked.py [other version of the script]
from nxtest9 import *
if len(sys.argv)>1:nxtest.src=open(sys.argv[1]).read()
# Sends a chat again. `o`: minutes ago of the last message (m), last activity (a), last read (r); by whom; likes on that message; a log of a like
SEND="""o=>{const t=__nxTest.db.threads.get(o.key),n=Date.now(),at=x=>String(Math.round(n-(x-.5)*6e4)),who=t.users[0].id,node=(id,from,x,c,k)=>({node:{__typename:'SlideMessage',id,message_id:id,thread_fbid:t.fbid,sender_fbid:from,timestamp_ms:at(x),content:c,reactions:[],...k}});
 if(o.fresh){t.list=[];if(t.likes)t.likes=[];t.at=0;t.seen=0}
 const e=[node('q1',o.mine?t.me:who,o.m,{__typename:'SlideMessageText',text_body:'Bis morgen'},{text_body:'Bis morgen',reactions:(o.likes||[]).map(([x,r])=>({log_message_id:'log'+x,reaction:r,reaction_timestamp_ms:at(x),sender_fbid:who}))})];
 if(o.log!==undefined)e.unshift(node('log'+o.log,o.own?t.me:who,o.log,{__typename:'SlideMessageAdminText',is_reaction_action_log:true,text_fragments:[]},{igd_snippet:'jonas_w liked a message'}));
 JSON.parse(JSON.stringify({data:{x:{thread_key:o.key,thread_fbid:t.fbid,last_activity_timestamp_ms:at(o.a),marked_as_unread:!!o.marked,slide_read_receipts:[{participant_fbid:t.me,watermark_timestamp_ms:at(o.r)}],slide_messages:{edges:e,page_info:{}}}}}))}"""
LIVE="""([key,kind,x])=>{const t=__nxTest.db.threads.get(key);JSON.parse(JSON.stringify({data:{slide_delta_processor:[{__typename:kind,thread_fbid:t.fbid,message_id:'q1',reacted_to_message_sender_fbid:x.other?'777':t.me,...x.more,reaction:x.e?{log_message_id:'live1',reaction:x.e,reaction_timestamp_ms:String(Date.now()),sender_fbid:x.own?t.me:t.users[0].id}:undefined}]}}))}"""
ROW="(()=>{const b=r.querySelector('#inbox [data-thread=\"%s\"]');return [b.querySelector('small').textContent,!!b.querySelector('u'),[...r.querySelectorAll('#inbox [data-thread]')].indexOf(b)]})()"
G,ONE='70002','70001'
if __name__=='__main__':
  with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome');bad=0
    pg=start(b,'early','/direct/inbox/');W(pg,1000)
    def check(name,key,text,new,first=None):
        global bad;W(pg,400);got=Q(pg,ROW%key);ok=got[0]==text and got[1]==new and (first is None or (got[2]==0)==first);bad+=not ok;print('  ','OK   ' if ok else 'WRONG',name,got,flush=True)
    send=lambda key,**o:pg.evaluate(SEND,dict(key=key,fresh=True,**o))
    live=lambda key,kind,**x:pg.evaluate(LIVE,[key,kind,x])
    send(G,mine=1,m=181,a=3,r=170,likes=[[3,'❤']]);check('group: liked, not seen',G,'jonas_w liked your message · 3m',True,True)
    send(G,mine=1,m=181,a=3,r=1,likes=[[3,'❤']]);check('group: liked, seen',G,'jonas_w liked your message · 3m',False,True)
    send(G,mine=1,m=181,a=3,r=170,log=3);check('group: only the log of the like',G,'jonas_w liked a message · 3m',True)
    send(G,mine=1,m=181,a=3,r=170,log=3,likes=[[3,'❤️']]);check('group: log and like are one',G,'jonas_w liked your message · 3m',True)
    send(G,mine=0,m=181,a=181,r=170,likes=[[3,'❤']]);check('like on somebody else\'s message',G,'Bis morgen · 3h',False)
    send(G,mine=1,m=181,a=181,r=170,log=3,own=1);check('my own like',G,'You: Bis morgen · 3h',False)
    send(G,mine=0,m=181,a=3,r=170);check('news without a known reason',G,'Bis morgen · 3h',True)
    send(G,mine=0,m=181,a=181,r=170,marked=1);check('marked as unread',G,'Bis morgen · 3h',True)
    send(G,mine=1,m=5,a=5,r=170,likes=[]);check('I wrote last',G,'You: Bis morgen · 5m',False)
    send(G,mine=0,m=5,a=5,r=170);check('normal new message',G,'Bis morgen · 5m',True)
    send(ONE,mine=1,m=181,a=2,r=170,likes=[[9,'❤'],[2,'😂']]);check('chat of two: newest reaction',ONE,'Reacted 😂 to your message · 2m',True)
    send(G,mine=1,m=181,a=181,r=170)
    live(G,'SlideUQPPCreateReaction',e='❤',other=1);check('live: like on somebody else\'s',G,'You: Bis morgen · 3h',False)
    live(G,'SlideUQPPCreateReaction',e='❤');check('live: liked',G,'jonas_w liked your message · 1m',True,True)
    live(G,'SlideUQPPReadReceipt',more=dict(read_receipt=dict(participant_fbid='900',watermark_timestamp_ms='9999999999999')));check('live: seen',G,'jonas_w liked your message · 1m',False)
    send(G,mine=1,m=181,a=3,r=170,likes=[[3,'❤']]);live(G,'SlideUQPPMarkRead',more=dict(read_timestamp_ms='9999999999999'));check('live: read on another device',G,'jonas_w liked your message · 3m',False)
    send(G,mine=1,m=181,a=181,r=170);live(G,'SlideUQPPCreateReaction',e='❤')
    live(G,'SlideUQPPDeleteReaction',e='❤');check('live: like taken back',G,'You: Bis morgen · 3h',False)
    # Opening the chat: the old page reports it as read
    send(G,mine=1,m=181,a=3,r=170,likes=[[3,'❤']]);W(pg,300);T(pg,"r.querySelector('#inbox [data-thread=\"70002\"]')");W(pg,1500)
    print('   in the chat:',Q(pg,"[...r.querySelectorAll('#thread .m')].slice(-2).map(m=>m.innerText.replace(/\\s+/g,' '))"))
    pg.evaluate("()=>{const t=__nxTest.db.threads.get('70002');JSON.parse(JSON.stringify({data:{xig_direct_item_seen_mutation_with_slide_messaging_response:{participant_eimu_id:'900',watermark_timestamp_ms:String(t.at)}}}))}")
    W(pg,200);pg.go_back();W(pg,1200);got=Q(pg,ROW%G);ok=not got[1];bad+=not ok;print('  ','OK   ' if ok else 'WRONG','opened and back: read',got)
    print('   errors',pg.err);print('ALL RIGHT' if not bad else f'{bad} WRONG')
