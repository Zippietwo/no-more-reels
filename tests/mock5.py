# A group chat: long, with reels, replies, a mention and a sticker, and an old page that
# only keeps the rows near the screen, scrolls upside down (0 is the newest message) and knows the id of every row, like the real one.
import mock4
from mock3 import *
from mock2 import *
G='70002';JO,BE,TO=fb('jonas_w'),fb('berg.zeit'),fb('studio_nord')
def g(i,who,mins,text=None,content=None,**k):
    return dict(__typename='SlideMessage',id='g%s'%i,message_id='g%s'%i,thread_fbid=G,sender_fbid=who,timestamp_ms=str(int((now-mins*60)*1000)),text_body=text,content_type='X',content=content or {'__typename':'SlideMessageText','text_body':text},reactions=k.pop('reactions',[]),msg_reactions=[],replied_to_message=k.pop('replied',None),**k)
reel=lambda n,who,title,pic:xma(f'https://www.instagram.com/reel/C0{n}x/?id=3',who,title,pic,90,160,'REEL')
sticker={'__typename':'SlideMessageAnimatedMediaContent','animated_media':[{'attachment_webp_url':img('gif',200,150),'preview_cdn_url':img('gif',200,150),'preview_width':200,'preview_height':150,'is_sticker':True}]}
group=[g(i,(JO,BE,TO,ME)[i%4],400-i*4,('Alte Nachricht %d'%i) if i%5 else 'ja',reactions=[{'reaction':'❤️','sender_fbid':JO}] if i%7==0 else []) for i in range(40)]
group+=[g(50,JO,30,content=reel(801,'mara.klein','Zelt','r1')),g(51,JO,29,content=sticker),
 g(52,BE,28,'Genau so und nicht anders aufgebaut damals',replied=dict(message_id='g50',sender_fbid=JO,timestamp_ms='1',content=reel(801,'mara.klein','Zelt','r1'),text_body=None),reactions=[{'reaction':'❤️','sender_fbid':JO}]),
 g(53,BE,27,'@jonas_w @studio_nord wer hat Zeit'),g(54,BE,26,'Beim nächsten Mal mit Plane ⛺'),
 g(55,BE,25,content=reel(802,'mara.klein','Am See','r2')),g(56,BE,24,content=xma('https://www.instagram.com/p/C0803x/','studio_nord','Zehn leichte Touren','p3',120,150))]
threads[1]=t=thread(G,'Wandergruppe',[usr('jonas_w'),usr('berg.zeit'),usr('studio_nord')],group[-3:],str(now*1000))
t['slide_messages']['edges']=[{'node':m} for m in group[::-1]];t['last_activity_timestamp_ms']=group[-1]['timestamp_ms']
H=mock2.mock.HTML
def R(a,b):
    global H
    assert a in H,a;H=H.replace(a,b,1)
import json
NAMES=json.dumps({JO:'jonas_w',BE:'berg.zeit',TO:'studio_nord',ME:'test_me',fb('mara.klein'):'mara.klein'})
R("window.row7=(m)=>{","window.NAME7="+NAMES+""";window.men7=h=>h.replace(/@[\\w.]+/g,'<span dir=auto><a>$&</a></span>');
// the framework's own notes on every element: which message a row belongs to
window.tag7=box=>{for(const r of box.querySelectorAll('.r7')){const own=!window.noFiber&&{memoizedProps:{children:1},return:{memoizedProps:null,return:{memoizedProps:{messageId:r.dataset.id,children:1},return:null}}};for(const e of r.querySelectorAll('*'))if(own)e.__reactFiber$mock=own;else delete e.__reactFiber$mock}};
window.virt7=()=>{if(ms.dataset.v)return;ms.dataset.v=1;ms.style.flexDirection='column-reverse';ms.style.display='flex';let keep=[];
 const lay=()=>{tag7(ms);const col=document.createElement('div');col.style.flex='none';keep=[...ms.children].map(r=>{const s=document.createElement('div');s.style.height=Math.max(20,r.getBoundingClientRect().height)+'px';s.append(r);col.append(s);return [s,r]});ms.append(col);ms.scrollTop=0;cut()};
 const cut=()=>{if(!window.ms)return;const v=ms.getBoundingClientRect();for(const [s,r] of keep){const q=s.getBoundingClientRect(),on=q.bottom>v.top-250&&q.top<v.bottom+250;if(on&&!r.isConnected)s.append(r);else if(!on&&r.isConnected)r.remove()}};ms.onscroll=()=>setTimeout(cut,30);lay()};
window.row7=(m)=>{""")
R("esc7(m.text_body)+'</div></span></div>","men7(esc7(m.text_body))+'</div></span></div>")
R("message from x\" data-x7","message from '+(NAME7[m.sender_fbid]||'x')+'\" data-x7")
R("ms.scrollTop=off>20?ms.scrollHeight-h:ms.scrollHeight}","if(k==='70002'){if(moreM)return load();virt7();return}tag7(ms);ms.scrollTop=off>20?ms.scrollHeight-h:ms.scrollHeight}")
R("esc7(m.replied_to_message.text_body)","esc7(m.replied_to_message.text_body||'Reel')")
# the question before unsending hangs on the body and lies in the flow of the page, only its dark background is fixed
R("if(o.dataset.o7==='Unsend'){const d=layer(","if(o.dataset.o7==='Unsend'){const d=ask7(")
R("window.men7=",r"""window.ask7=(h)=>{const d=layer(h,''),p=document.createElement('div');d.style.cssText='position:relative;background:#262626;color:#fff;border-radius:20px;width:300px;padding:20px';p.className='port9';p.style.cssText='position:relative;z-index:3';p.innerHTML='<div><div style="position:fixed;inset:0;background:rgba(12,16,20,.7)"></div><div class=mid9 style="position:relative;min-height:100vh;display:flex;align-items:center;justify-content:center"></div></div>';p.querySelector('.mid9').append(d);document.body.append(p);new MutationObserver(()=>{if(!d.isConnected)p.remove()}).observe(p,{childList:true,subtree:true});return d};window.men7=""")
mock2.mock.HTML=H
handler=mock4.handler
