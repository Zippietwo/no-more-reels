import mock2, json
from mock2 import *
H=mock2.mock.HTML
# ---- messages of every kind ----
def X(i,who,mins,content,ct,**k):
 mins+=.4
 return dict(__typename='SlideMessage',id='x%s'%i,message_id='x%s'%i,thread_fbid=T1,sender_fbid=fb('mara.klein') if who else ME,timestamp_ms=str(int((now-mins*60)*1000)),text_body=None,content_type=ct,content=content,reactions=k.pop('reactions',[]),msg_reactions=[],replied_to_message=k.pop('replied',None),**k)
def img(n,w,h):return f'https://x.cdninstagram.com/{n}_{w}x{h}.jpg'
def xma(url,head,title,pic,w,h,deco=None,typ='SlideMessageXMAContent',**k):return {'__typename':typ,'xma_text_body':k.pop('body',None),'xma':{'__typename':'SlideMessagePortraitXMA','target_url':url,'target_id':'1','header_title_text':head,'header_icon':{'url':img('ic',50,50)},'title_text':title,'subtitle_text':None,'preview_image':{'url':img(pic,w,h),'width':w,'height':h,'preview_image_decoration_type':deco},**k}}
CAP='beispielhaus tickets im Profil // Silvester @beispielhaus // 01.01.27\n\nErst Suppe, dann Musik.\nLaut\nLeise\n#silvester'
base=[m for m in allm]
extra=[
 X(1,1,19,xma('https://www.instagram.com/reel/C0003x/?id=1_2','berg.zeit','Mountains before breakfast.','lowreel',90,160,'REEL'),'IG_MEDIA_SHARE'),
 X(2,0,18,xma('https://www.instagram.com/p/C0005x/?img_index=1','studio_nord',CAP,'lowpost',120,150),'IG_MEDIA_SHARE'),
 X(3,1,17,{'__typename':'SlideMessageImageContent','attachments':[{'__typename':'SlideImageAttachment','attachment_type':2,'attachment_cdn_url':img('dmfull',1080,1440),'preview_cdn_url':img('dmpre',120,160),'preview_width':1080,'preview_height':1440}]},'IMAGE'),
 X(4,0,16,{'__typename':'SlideMessageMultiMediaContent','ordered_photo_video_attachments':[{'__typename':'SlideImageAttachment','attachment_type':2,'attachment_cdn_url':img('a1',900,900),'preview_cdn_url':img('a1p',90,90),'preview_width':900,'preview_height':900},{'__typename':'SlideVideoAttachment','attachment_type':4,'attachment_cdn_url':'https://x.cdninstagram.com/v.mp4','preview_cdn_url':img('a2p',90,160),'preview_width':720,'preview_height':1280,'dash_manifest':'<x>'}]},'MEDIA'),
 X(5,1,15,{'__typename':'SlideMessageAudiosContent','audio_attachments':[{'attachment_cdn_url':'https://x.cdninstagram.com/v.mp4','playable_duration_ms':14000,'waveform_data':[]}]},'AUDIO'),
 X(6,1,14,{'__typename':'SlideMessageAnimatedMediaContent','animated_media':[{'attachment_webp_url':img('gif',200,150),'preview_cdn_url':img('gif',200,150),'preview_width':200,'preview_height':150,'is_sticker':False}]},'ANIMATED'),
 X(7,1,13,{'__typename':'SlideMessageAdminText','is_reaction_action_log':False,'text_fragments':[{'plaintext':'Mara Klein'},{'plaintext':' named the chat Mara.'}]},'ADMIN'),
 X(8,1,12.5,{'__typename':'SlideMessageAdminText','is_reaction_action_log':True,'text_fragments':[{'plaintext':'Reacted to your message'}]},'ADMIN'),
 X(9,1,12,{'__typename':'SlideMessageRavenImageContent','view_mode':0,'attachment':None},'RAVEN'),
 X(10,0,11,xma('https://l.instagram.com/?u=https%3A%2F%2Fwww.beispiel.de%2Fhuette&e=1','','Zur Hütte','link',300,157,body='Schau: https://www.beispiel.de/huette'),'LINK'),
 X(11,1,10,xma('https://www.instagram.com/studio_nord/','studio_nord','Studio Nord','prof',100,100),'PROFILE'),
 X(12,1,9,{'__typename':'SlideMessageText','text_body':'Ja klar!'},'TEXT',replied=dict(message_id='m700013',sender_fbid=ME,timestamp_ms='1',content={'__typename':'SlideMessageText','text_body':'Kommst du mit?'},text_body='Kommst du mit?'),reactions=[{'reaction':'😂','sender_fbid':ME},{'reaction':'❤️','sender_fbid':fb('mara.klein')}]),
 X(13,0,8,{'__typename':'SlideMessageXMAContent','xma':None,'xma_text_body':None},'XMA'),
 X(14,0,7,{'__typename':'SlideMessageText','text_body':'Zeile eins\nZeile zwei'},'TEXT'),
]
extra[-1]['text_body']='Zeile eins\nZeile zwei';extra[11]['text_body']='Ja klar!'
allm.extend(extra)
allm.append(X(20,0,1,xma('https://www.instagram.com/reel/C0777x/?id=3','berg.zeit',CAP.replace('Silvester','Neujahr'),'lowreel2',90,160,'REEL'),'IG_MEDIA_SHARE'))
allm.sort(key=lambda m:int(m['timestamp_ms']))
threads[0]['slide_messages']['edges']=[{'node':m} for m in allm[-3:][::-1]];threads[0]['last_activity_timestamp_ms']=allm[-1]['timestamp_ms']
threads[0]['slide_read_receipts'].append({'participant_fbid':fb('mara.klein'),'watermark_timestamp_ms':str(now*1000)})
# ---- the old page draws them like the real one ----
JS=r"""
window.rx='hover';window.esc7=s=>(s||'').replace(/</g,'&lt;').replace(/\n/g,'<br>');
window.row7=(m)=>{const mine=m.sender_fbid==='900',c=m.content||{},x=c.xma;let q='',in7;
 if(c.__typename==='SlideMessageAdminText')return c.is_reaction_action_log?'':'<div role=row style="text-align:center">'+c.text_fragments.map(f=>f.plaintext).join('')+'</div>';
 if(m.replied_to_message)q='<div style="border-radius:16px;padding:6px 10px;background:#222"><div dir=auto>'+esc7(m.replied_to_message.text_body)+'</div></div>';
 if(x){const code=(x.target_url.match(/\/(p|reel)\/(\w+)/)||[])[2]||'';in7='<div role=none><div role=button tabindex=0 data-card7="'+x.target_url+'"><div role=none><div style="border-radius:18px;overflow:hidden;width:235px;background:#262626"><div><img src="'+x.header_icon.url+'" width=24><span dir=auto>'+esc7(x.header_title_text)+'</span></div><img src="'+x.preview_image.url+'" width=235 height=200><div style="padding:8px"><div dir=auto><span>'+esc7(x.header_title_text)+' '+esc7(x.title_text)+'</span></div></div></div></div></div></div>'}
 else if(m.text_body)in7='<div role=none><div role=button tabindex=0><div role=none><div><div role=presentation style="border-radius:18px;background:'+(mine?'#37f':'#333')+';padding:8px 12px;max-width:260px"><span><div dir=auto>'+esc7(m.text_body)+'</div></span></div></div></div></div></div>';
 else in7='<div role=none><div role=button tabindex=0><div role=none>'+(c.audio_attachments?'<div role=slider>voice</div>':'<img src="https://x.cdninstagram.com/old_100x100.jpg" width=100 height=100>')+'</div></div></div>';
 const pills=(m.reactions||[]).map(r=>r.reaction).join('');
 in7=in7.replace('<div role=button tabindex=0','<div role=button tabindex=0 ').replace(/(<div role=button tabindex=0[^>]*>)/,'$1<span style="position:absolute;clip:rect(0 0 0 0);width:1px;height:1px;overflow:hidden">Double tap to like</span>');
 const who7=window.NAMES7[m.sender_fbid];
 return '<div class=r7 data-id="'+m.message_id+'">'+(who7?'<a href="/'+who7+'" role=link style="position:absolute;left:0;width:1px;height:1px;overflow:hidden"><img alt="'+who7+'" width=1></a>':'')+'<div role=group style="display:flex;padding:0 16px;justify-content:'+(mine?'flex-end':'flex-start')+'"><div>'+q+'<div role=article style="display:inline-block">'+in7+'</div>'+(pills?'<div class=pill7 role=button aria-label="see who reacted" style="border-radius:14px"><div dir=auto>'+pills+'</div></div>':'')+'</div><div role=group aria-label="Message actions" style="display:flex">'+[['React to','dialog'],['Reply to',''],['See more options for','menu']].map(a=>'<div role=button aria-label="'+a[0]+' message from x" data-x7="'+a[0]+'" style="width:24px;height:24px"><svg aria-label="'+a[0]+' message from x" width=16 height=16></svg></div>').join('')+'</div></div></div>'};
const layer=(html,css)=>{document.querySelectorAll('.lay7').forEach(x=>x.remove());const d=document.createElement('div');d.className='lay7';d.setAttribute('role','dialog');d.style.cssText='position:fixed;background:#262626;color:#fff;border-radius:20px;'+css;d.innerHTML=html;document.querySelector('[id^=mount_]').append(d);return d};
const LOG=x=>old.clicks.push(x);const portal7=h=>{const d=document.createElement('div');d.className='port7';d.style.cssText='position:relative;z-index:3';d.innerHTML='<div><div>'+h+'</div></div>';document.body.append(d)};
const pick7=(row,e)=>{LOG('REACT '+e+' '+row.dataset.id);const id=row.dataset.id;sock({__typename:'SlideUQPPCreateReaction',thread_fbid:'70001',message_id:id,reaction:{reaction:e,sender_fbid:'900'}});row.querySelector('.pill7')?.remove();row.querySelector('[role=article]').insertAdjacentHTML('afterend','<div class=pill7 role=button aria-label="see who reacted" style="border-radius:14px"><div dir=auto>'+e+'</div></div>')};
window.rec7=()=>{const f=main.querySelector('[role=textbox]').parentElement;window.recOld=f.innerHTML;f.innerHTML='<div style="display:flex;gap:10px;color:#fff;background:#37f;border-radius:22px;padding:10px" class=recbar><div role=button aria-label="Delete voice clip">x</div><span>0:03</span><div role=button aria-label="Send voice message" data-sendv>Send</div></div>'};
document.addEventListener('click',e=>{if(e.target.closest('[data-sendv]')){old.clicks.push('VOICE SENT');main.querySelector('.recbar').parentElement.innerHTML=recOld}});
window.sock=(...d)=>{if(window.noSock)return;JSON.parse(JSON.stringify({data:{slide_delta_processor:d}}))};
document.addEventListener('click',e=>{
 const lay=e.target.closest('.lay7');if(!lay){document.querySelectorAll('.lay7').forEach(x=>x.remove())}
 const b=e.target.closest('[data-x7]');if(b){const row=b.closest('.r7');if(rx==='none')return;
  if(b.dataset.x7==='React to'){const d=layer(['\u2764','\u{1F602}','\u{1F62E}','\u{1F622}','\u{1F621}','\u{1F44D}'].map(x=>'<div role=button tabindex=0 data-e7="'+x+'" style="width:47px;height:47px"><span>'+x+'</span></div>').join('')+'<div role=button data-plus7 aria-label="Choose an emoji" style="width:40px;height:47px"><svg aria-label="Choose an emoji"></svg></div>','left:40px;top:500px;display:flex;height:56px');d.row=row}
  if(b.dataset.x7==='Reply to'){LOG('REPLYTO '+row.dataset.id);const f=main.querySelector('[role=textbox]');if(!main.querySelector('.rb7'))f.parentElement.insertAdjacentHTML('afterbegin','<div class=rb7 style="height:59px">Replying</div>');f.parentElement.style.height='137px'}
  if(b.dataset.x7==='See more options for'){const mine=row.querySelector('[role=group]').style.justifyContent==='flex-end';const d=layer((mine?['Forward','Copy','Unsend']:['Forward','Copy','Report']).map(x=>'<div role=button data-o7="'+x+'" style="padding:10px 16px">'+x+'</div>').join(''),'left:200px;top:300px;width:180px;height:140px');d.row=row}return}
 const em=e.target.closest('[data-e7]');if(em){const row=lay.row;if(rx==='dead')return;pick7(row,em.dataset.e7);lay.remove();return}
 if(e.target.closest('[data-plus7]')){const row=lay.row;const d=layer('<div role=grid style="display:grid;grid-template-columns:repeat(6,48px);height:260px;overflow:auto">'+['\u{1F525}','\u{1F389}','\u{1F970}','\u{1F47B}','\u{1F355}','\u{1F680}','\u{1F431}'].map(x=>'<div role=button data-e7="'+x+'" style="height:48px;font-size:28px"><span>'+x+'</span></div>').join('')+'</div>','left:50px;top:320px;width:320px;height:300px;padding:14px');d.row=row;return}
 const o=e.target.closest('[data-o7]');if(o){const row=lay.row;LOG(o.dataset.o7+' '+row.dataset.id);lay.remove();if(o.dataset.o7==='Unsend'){const d=layer('<p>Unsend message?</p><div role=button data-yes7 style="padding:10px">Unsend</div>','left:60px;top:300px;width:280px;height:140px');d.row=row}return}
 if(e.target.closest('[data-yes7]')){const row=lay.row;LOG('UNSENT '+row.dataset.id);lay.remove();setTimeout(()=>{row.remove()},300);return}
 const cl=e.target.closest('[data-pc]');if(cl){document.querySelectorAll('.port7').forEach(w=>{if(w.talk7)w.lost=1});document.querySelector('.play7')?.remove();LOG('PCLOSE');return}
 const pl=e.target.closest('[data-pl]');if(pl){const i=pl.closest('.it7').dataset.i;LOG('PLIKE '+i);pl.querySelector('svg').setAttribute('aria-label','Unlike');return}
 if(e.target.closest('[data-pr]')){LOG('PREPOST');return}
 const ps=e.target.closest('[data-ps],[data-act=Share]');if(ps){LOG('SHAREWIN');portal7('<div role=dialog aria-label=Share style="position:fixed;inset:0;background:#202327;color:#fff;padding:20px"><div role=button data-xs>Close</div><input placeholder=Search><div role=button data-who style="padding:20px">Mara</div></div>');return}
 if(e.target.closest('[data-xs]')){e.target.closest('.port7').remove();return}
 if(e.target.closest('[data-who]')){e.target.closest('[role=dialog]').insertAdjacentHTML('beforeend','<div role=button data-sn style="padding:14px;background:#37f">Send</div>');return}
 if(e.target.closest('[data-sn]')){LOG('SENT TO MARA');e.target.closest('.port7').remove();return}
 const pk=e.target.closest('[data-pk]');if(pk){LOG('PCOMMENT');get('/graphql?comments=0').then(o=>{const c=o.data.comments_media.comments_connection;setTimeout(()=>{portal7('<div style="height:754px"></div><div data-dark7 style="position:fixed;inset:0;background:#0008"></div><div role=dialog aria-modal=true style="position:relative;width:0;height:0"><div role=dialog style="position:fixed;left:0;right:0;bottom:0;height:613px;background:#202327;color:#fff"><div class=cs7 style="height:447px;overflow-y:auto">'+c.edges.map(({node:m})=>'<div class=cm data-id="'+m.pk+'" style="min-height:70px"><a href="/'+m.user.username+'/">'+m.user.username+'</a><span dir=auto>'+m.text+'</span><div role=button>Reply</div><div role=button data-act="cLike"><svg aria-label="Like" width=20 height=20></svg></div></div>').join('')+'</div><div style="height:80px;position:absolute;bottom:0;left:0;right:0"><form><textarea placeholder="Add a comment…" style="width:270px;height:34px"></textarea><button>Post</button></form></div></div></div>');const w7=[...document.querySelectorAll('.port7')].pop(),d7=w7.querySelector('[role=dialog] [role=dialog]');w7.talk7=1;d7['__reactFiber$x']={type:'div',memoizedProps:{},return:{type:{displayName:'v [from IGDSBottomSheet.react]'},memoizedProps:{onClose(){if(!w7.lost)setTimeout(()=>{w7.remove();LOG('WINDOW CLOSED')},300)}},return:null}}},window.slowTalk||0)});return}
 const c=e.target.closest('[data-card7]');if(c){LOG('CARD');if(window.deadCard)return;const rl=c.dataset.card7.match(/\/reel\/(\w+)/);if(rl){get('/graphql?clip='+rl[1]).then(()=>{const it=i=>'<div class=it7 data-i="'+(i?'OTHER':rl[1])+'" role=group aria-label=Video style="position:absolute;top:'+i*684+'px;height:684px;width:402px"><video></video><div role=button data-pl style="position:absolute;right:10px;top:330px"><svg aria-label=Like width=24 height=24></svg></div><div style="position:absolute;right:10px;top:358px">4,210</div><div role=button data-pk style="position:absolute;right:10px;top:390px"><svg aria-label=Comment width=24 height=24></svg></div><div role=button data-ps style="position:absolute;right:10px;top:450px"><svg aria-label=Share width=24 height=24></svg></div><div role=button data-pr style="position:absolute;right:10px;top:510px"><svg aria-label=Repost width=24 height=24></svg></div><div role=button data-pr style="position:absolute;right:10px;top:540px">139</div></div>';main.insertAdjacentHTML('beforeend','<div class=play7 style="position:fixed;inset:0;background:#000"><div style="position:absolute;inset:0;overflow-y:auto">'+it(0)+it(1)+'</div><div role=button data-pc style="position:fixed;left:16px;top:33px"><svg aria-label=Close width=24 height=24></svg></div></div>')});return}const p=new URL(c.dataset.card7).pathname;setTimeout(()=>{history.pushState({},'',p);go()},150)}
});
"""
i=H.index('function go(){');# The comments of a reel hear neither Escape nor made-up taps, only their own `onClose`. When the player is closed first, they can't be closed any more
# The pictures next to the messages link to the profile, without a slash at the end. `noFace` leaves them out
JS='window.NAMES7=new URLSearchParams(location.search).get("noFace")?{}:'+json.dumps({fb(n):n for n in names}).replace('%','%%')+';\n'+JS
H=H[:i]+JS+H[i:]
a="window.bub=(t,mine)=>";k=H.index(a);e=H.index("const load=()=>",k);H=H[:k]+"window.bub=(t,mine)=>row7({message_id:'d'+Math.random(),sender_fbid:mine?'900':'1000',text_body:t,content:{}});\n"+H[e:]
a="MS.map(m=>bub(m.text_body||'',m.sender_fbid==='900')).join('')";assert a in H;H=H.replace(a,"MS.map(row7).join('')")
a="<div id=ms style=\"";assert a in H;H=H.replace(a,'<div id=ms data-pagelet="IGDMessagesList" style="')
a="old.clicks.push('SENT '+t);e.target.textContent='';ms.insertAdjacentHTML('beforeend',bub(t,1));ms.scrollTop=1e6";assert a in H
H=H.replace(a,"old.clicks.push('SENT '+t);e.target.textContent='';main.querySelector('.rb7')?.remove();const id7='s'+Date.now(),m7={__typename:'SlideMessage',message_id:id7,id:id7,thread_fbid:'70001',sender_fbid:'900',timestamp_ms:String(Date.now()),text_body:t,content:{__typename:'SlideMessageText',text_body:t},reactions:[]};ms.insertAdjacentHTML('beforeend',row7(m7));ms.scrollTop=1e6;setTimeout(()=>sock({__typename:'SlideUQPPNewMessage',thread_fbid:'70001',message:m7}),300)")
H=H.replace("function go(){const p=location.pathname;","function go(){const p=location.pathname;document.querySelectorAll('.lay7').forEach(x=>x.remove());",1)
mock2.mock.HTML=H
_h=mock2.mock.handler
def handler(r):
    if '/graphql?clip=' in r.request.url:
        c=r.request.url.split('=')[-1];import time;time.sleep(.4)
        m=dict(code=c,pk='77',user=u('berg.zeit'),caption={'text':'Mountains before breakfast.','pk':'1'},like_count=4210,comment_count=31,has_liked=False,taken_at=now-90000,product_type='clips',original_width=720,original_height=1280,video_versions=[{'type':101,'url':'https://x.cdninstagram.com/v3.mp4'}],like_and_view_counts_disabled=False)
        return r.fulfill(json={'data':{'get_slide_thread_nullable':{'as_ig_direct_thread':{'id':'x','media_list_connection':{'edges':[{'node':{'media':{'xma_media':m}}}]}}}}})
    if '/media/?size=l' in r.request.url:
        c=r.request.url.split('/p/')[1][:6];big.append(c)
        if c=='C0005x':return r.fulfill(status=404,body='')
        r2=type('R',(),{})();return pic(r,'big'+c,640,1136)
    return _h(r)
big=[]
def pic(r,name,w,h):
    import io,random
    from PIL import Image,ImageDraw
    rnd=random.Random(name);im=Image.new('RGB',(w,h),tuple(rnd.randrange(40,220) for _ in range(3)));d=ImageDraw.Draw(im)
    for i in range(5):x,y,s=rnd.randrange(w),rnd.randrange(h),rnd.randrange(60,300);d.ellipse((x,y,x+s,y+s),fill=tuple(rnd.randrange(256) for _ in range(3)))
    d.text((30,30),'SHARP '+name,fill='white');b=io.BytesIO();im.save(b,'JPEG',quality=80);return r.fulfill(body=b.getvalue(),content_type='image/jpeg')
mock2.mock.handler=handler
