# Messages must keep their content when Instagram sends them again without it, as it can after answering in a chat.
# python3 hollow.py [other version of the script]
import json
from group import *
IDS=['g53','g54','g55','g56']
SEE="[...r.querySelectorAll('.m')].filter(m=>%s.includes(m.dataset.m)).map(m=>m.querySelector('.mb').innerText.replace(/\\s+/g,' ').trim()+(m.querySelector('.mb img')?' [picture]':''))"%json.dumps(IDS)
# The last messages once more, `how` changes their content
SEND="""([ids,how])=>{const t=__nxTest.db.threads.get('70002');JSON.parse(JSON.stringify({data:{x:{thread_key:'70002',thread_fbid:t.fbid,slide_messages:{edges:ids.map(i=>{const m=t.list.find(x=>x.id===i);
 const n={__typename:'SlideMessage',id:i,message_id:i,thread_fbid:t.fbid,sender_fbid:m.from,timestamp_ms:String(m.at),content:{null:{__typename:'SlideMessageXMAContent',xma:null,xma_text_body:null},missing:{__typename:'SlideMessageXMAContent'},bare:{__typename:'SlideMessageXMAContent',xma:{__typename:'SlideMessagePortraitXMA'}},empty:null}[how]};
 return {node:n}}),page_info:{}}}}}))}"""
if __name__=='__main__':
  with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome');bad=0
    def say(name,ok,*more):
        global bad;bad+=not ok;print('  ','OK   ' if ok else 'WRONG',name,*more,flush=True)
    pg=openg(b);was=Q(pg,SEE);print('at first:',was)
    for how in ('null','missing','bare','empty'):
        pg.evaluate(SEND,[IDS,how]);W(pg,500);now=Q(pg,SEE);say('sent again, content '+how,now==was,'' if now==was else now)
    # A quote stays too when the copy leaves it out
    pg.evaluate("()=>{__nxTest.db.threads.get('70002').list.find(m=>m.id==='g53').quote={text:'Quoted words',pic:'',mine:false,from:'1'}}")
    pg.evaluate(SEND,[['g53'],'missing']);W(pg,300);say('quote kept',pg.evaluate("(__nxTest.db.threads.get('70002').list.find(m=>m.id==='g53').quote||{}).text")=='Quoted words')
    # The other way round: hollow first, then whole. And a post that is really gone still says so.
    NEW="""c=>{const t=__nxTest.db.threads.get('70002');JSON.parse(JSON.stringify({data:{message:{__typename:'SlideMessage',id:'h1',message_id:'h1',thread_fbid:t.fbid,sender_fbid:t.users[0].id,timestamp_ms:String(t.at+(t.list.some(m=>m.id==='h1')?0:1000)),content:c}}}))}"""
    kind=lambda:pg.evaluate("__nxTest.db.threads.get('70002').list.find(m=>m.id==='h1').kind")
    pg.evaluate(NEW,{'__typename':'SlideMessageXMAContent'});W(pg,300);say('never seen whole: no claim that it is gone',kind()=='other',kind())
    pg.evaluate(NEW,{'__typename':'SlideMessageXMAContent','xma':None});W(pg,300);say('really gone',kind()=='gone',kind())
    pg.evaluate(NEW,mock5.reel(900,'mara.klein','Am See','r2'));W(pg,300);say('whole copy fills it',kind()=='share',kind())
    print('   errors',pg.err);print('ALL RIGHT' if not bad else f'{bad} WRONG')
