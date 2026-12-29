import re,json,time
import mock
from mock import *
S1=mock.HTML
def rep(a,b,n=1):
    global S1
    assert S1.count(a)>=1,a[:80];S1=S1.replace(a,b)
ME='900';me=u('ida.b')
def msg(tid,i,who,text,mins,**k):return dict(__typename='SlideMessage',id=f'm{tid}{i}',message_id=f'm{tid}{i}',thread_fbid=tid,sender_fbid=who,timestamp_ms=str((now-mins*60)*1000),text_body=text,content_type='TEXT',content={'__typename':'SlideMessageText','text_body':text},reactions=[],**k)
def fb(n):return str(1000+names.index(n))
def usr(n):return {**u(n),'interop_messaging_user_fbid':fb(n)}
T1='70001';talk=[('mara.klein','Morgen um 9 am Parkplatz?'),(0,'Passt'),(0,'Ich bring Kaffee mit ☕️'),('mara.klein','Perfekt 😍'),('mara.klein','Nimm die Stöcke mit, oben liegt Schnee'),(0,'Mach ich. Wie lange brauchen wir ungefähr bis zur Hütte, wenn wir den längeren Weg nehmen?')]
old=[('mara.klein' if i%3 else 0,f'Ältere Nachricht {i}') for i in range(30)]
seqm=old+talk*3
allm=[msg(T1,i,fb(w) if w else ME,t,(len(seqm)-i)*(7 if i>len(seqm)-8 else 95)+3) for i,(w,t) in enumerate(seqm)]
allm[-4]['reactions']=[{'reaction':'❤️','sender_fbid':ME}]
allm.insert(-3,dict(__typename='SlideMessage',id='mpic',message_id='mpic',thread_fbid=T1,sender_fbid=fb('mara.klein'),timestamp_ms=str((now-20*60)*1000),content_type='IMAGE',content={'__typename':'SlideMessageImageContent','image':{'preview_url':'https://x.cdninstagram.com/dm_720x900.jpg'}},reactions=[]))
def thread(tid,title,users,msgs,seen,more=False,**k):return dict(thread_key=tid,thread_fbid=tid,id=tid,thread_title=title,users=users,viewer={'interop_messaging_user_fbid':ME},system_folder='INBOX',last_activity_timestamp_ms=msgs[-1]['timestamp_ms'],slide_read_receipts=[{'participant_fbid':ME,'watermark_timestamp_ms':seen}],slide_messages={'edges':[{'node':m} for m in msgs[::-1]],'page_info':{'has_next_page':more,'end_cursor':'x' if more else None}},**k)
threads=[thread(T1,'Mara Klein',[usr('mara.klein')],allm[-3:],str(now*1000))]
threads.append(thread('70002','Wandergruppe',[usr('jonas_w'),usr('berg.zeit')],[msg('70002',1,fb('jonas_w'),'Samstag steht!',55)],'0'))
for i,n in enumerate(names[2:]):threads.append(thread(str(70010+i),n.replace('.',' ').title(),[usr(n)],[msg(str(70010+i),1,ME if i%2 else fb(n),['Danke dir!','Bis später','Schau mal rein'][i%3],600+i*900)],str(now*1000)))
notes=[dict(args=dict(rich_text='{mara.klein|000000|1|user?id=1} liked your photo.',timestamp=now-400,profile_image=u('mara.klein')['profile_pic_url'],profile_name='mara.klein',media=[{'id':'9000000000000000001_1','image':'https://x.cdninstagram.com/n1_200x200.jpg'}],destination='media?id=9000000000000000001_1')),dict(args=dict(rich_text='{studio_nord|000000|1|user?id=1} started following you.',timestamp=now-9000,profile_image=u('studio_nord')['profile_pic_url'],profile_name='studio_nord',destination='user?username=studio_nord')),dict(args=dict(text="Someone's trying to log in.",rich_text="Someone's trying to log in.",timestamp=now-200000,icon_url='https://x.cdninstagram.com/ic_200x200.jpg',destination='x'))]
# pages of the old site
rep("else if(/^\\/(explore|direct|notifications)/.test(p)){","""else if(/^\\/explore\\/(search\\/)?$/.test(p)){nav.style.display='';main.innerHTML='<input placeholder=Search><div id=res></div>';const i=main.querySelector('input');i.onclick=()=>{if(location.pathname!=='/explore/search/'){history.pushState({},'','/explore/search/');get('/graphql?recent=1').then(o=>{recent7=Object.values(o.data)[0].recent_searches.map(x=>x.user.username);document.querySelector('main input')&&rec7(!document.querySelector('main input').value)});go()}};window.memo7=window.memo7||{};i.oninput=()=>{rec7(!i.value);if(!i.value){res.innerHTML='';return}const q=i.value,show=c=>{if(i.value!==q)return;res.innerHTML=c.users.map(x=>'<a href="/'+x.user.username+'/" style="display:block;height:60px"><img src="'+x.user.profile_pic_url+'" width=44><span>'+x.user.username+'</span><span>'+x.user.full_name+'</span></a>').join('')+c.hashtags.map(x=>'<a href="/explore/tags/'+x.hashtag.name+'/">#'+x.hashtag.name+'</a>').join('')};
if(memo7[q]){show(memo7[q]);return}const x=new XMLHttpRequest();x.open('POST','/graphql/query');x.send(new URLSearchParams({fb_api_req_friendly_name:'PolarisSearchBoxRefetchableQuery',variables:JSON.stringify({data:{query:q}})}).toString());get('/graphql?search='+q).then(o=>{show(memo7[q]=Object.values(o.data)[0])})};
window.rec7=on=>{const b=document.getElementById('rc7');if(!b)return;const l=window.recent7||[];b.innerHTML=on&&l.length&&location.pathname==='/explore/search/'?'<h4>Recent</h4><div role=button data-clr7>Clear all</div>'+l.map(n=>'<a href="/'+n+'/" style="display:block;height:60px"><img width=44><span>'+n+'</span><div role=button data-drop7="'+n+'"><svg aria-label="Close" width=16 height=16></svg></div></a>').join(''):''};rec7(!i.value)}
else if(p==='/notifications/'){main.innerHTML='<div>notes</div><a href="/studio_nord/">studio</a><a href="/p/'+NOTE+'/">p</a>';get('/graphql?notes=1')}
else if(p==='/direct/inbox/'){nav.style.display='none';main.innerHTML='<div role=button data-act=New><svg aria-label="New message" width=20 height=20></svg></div><div id=ib style="height:600px;overflow-y:auto"></div>';get('/graphql?inbox=1').then(o=>{window.TH=Object.values(o.data)[0].threads_by_folder.edges.map(e=>e.node.as_ig_direct_thread);ib.innerHTML=TH.map(t=>'<div role=button data-th="'+t.thread_key+'" style="height:72px;display:flex"><img src="'+t.users[0].profile_pic_url+'" width=50><span>'+t.thread_title+'</span><span>x</span></div>').join('')})}
else if(/^\\/direct\\/t\\//.test(p)){nav.style.display='none';const k=p.split('/')[3];main.innerHTML='<div style="position:fixed;inset:0;display:flex;flex-direction:column"><div style="height:60px"><svg aria-label=Back></svg></div><div id=ms style="flex:1;overflow-y:auto"></div><div style="height:78px;padding:16px;box-sizing:border-box;background:#0c1014"><div role=textbox contenteditable=true aria-label=Message style="border:1px solid #444;border-radius:22px;padding:10px 16px;min-height:20px;color:#fff"></div></div></div>';window.MS=[];window.off=0;
window.bub=(t,mine)=>'<div style="display:flex;justify-content:'+(mine?'flex-end':'flex-start')+'"><div style="border-radius:18px;background:'+(mine?'#37f':'#333')+';padding:8px 12px;max-width:70%%;height:40px"><div dir=auto>'+t+'</div></div></div>';
const load=()=>get('/graphql?thread='+k+'.'+off).then(o=>{const t=o.data.get_slide_thread_nullable.as_ig_direct_thread,e=t.slide_messages.edges.map(x=>x.node).reverse();if(!window.ms)return;window.moreM=t.slide_messages.page_info.has_next_page;off+=e.length;const h=ms.scrollHeight;MS=[...e,...MS];ms.innerHTML=MS.map(m=>bub(m.text_body||'',m.sender_fbid==='900')).join('');ms.scrollTop=off>20?ms.scrollHeight-h:ms.scrollHeight});load();let bz=0;ms.onscroll=()=>{if(ms.scrollTop<150&&moreM&&!bz){bz=1;load().then(()=>bz=0)}};
main.querySelector('[role=textbox]').onkeydown=e=>{if(e.key==='Enter'){e.preventDefault();const t=e.target.textContent;old.clicks.push('SENT '+t);e.target.textContent='';ms.insertAdjacentHTML('beforeend',bub(t,1));ms.scrollTop=1e6}}}
else if(/\\/(followers|following)\\/(mutualOnly)?$/.test(p)){main.innerHTML='<div id=fl style="height:600px;overflow-y:auto"></div>';let n=0,b=0;const ld=()=>get('/graphql?'+(/mutual/.test(p)?'mutual=':'list=')+n).then(o=>{n++;window.hm=o.has_more||o.next_max_id;fl.insertAdjacentHTML('beforeend',o.users.map(x=>'<a href="/'+x.username+'/" style="display:block;height:60px">'+x.username+'</a>').join(''))});ld();fl.onscroll=()=>{if(hm&&!b&&fl.scrollTop+fl.clientHeight>fl.scrollHeight-100){b=1;ld().then(()=>b=0)}}}
else if(/^\\/(explore|direct|notifications)/.test(p)){""")
rep("""main.innerHTML='<textarea placeholder="Add a comment…"></textarea>'+order.map(n=>'<a href="/'+n+'/">'+n+'</a>').join('');get('/graphql?comments=1')""","""main.innerHTML='<div id=cs style="height:500px;overflow-y:auto"></div><div style="height:80px;padding:14px;box-sizing:border-box;background:#0c1014"><form><textarea placeholder="Add a comment…" style="width:270px;height:34px"></textarea><button>Post</button></form></div>';let n=0,b=0,hm=1;const ld=()=>get('/graphql?comments='+n).then(o=>{n++;const c=o.data.comments_media.comments_connection;hm=c.page_info.has_next_page;cs.insertAdjacentHTML('beforeend',c.edges.map(({node:m})=>'<div class=cm data-id="'+m.pk+'" style="min-height:70px"><a href="/'+m.user.username+'/">'+m.user.username+'</a><span dir=auto>'+m.text+'</span><div role=button data-rp>Reply</div><div role=button data-act="cLike"><svg aria-label="Like" width=20 height=20></svg></div>'+(m.child_comment_count?'<div role=button data-kids="'+m.pk+'">View all '+m.child_comment_count+' replies</div>':'')+'</div>').join(''))});ld();cs.onscroll=()=>{if(hm&&!b&&cs.scrollTop+cs.clientHeight>cs.scrollHeight-60){b=1;ld().then(()=>b=0)}}""")
rep("main.innerHTML='<h2>'+n+'</h2><div id=g></div>';","""nav.style.display='';window.fol??={};fol[n]??=(n!=='studio_nord');main.innerHTML='<h2>'+n+'</h2><button data-fol="'+n+'">'+(fol[n]?'Following':'Follow')+'</button><button data-msg>Message</button><a href="/'+n+'/followers/">f</a><a href="/'+n+'/following/">g</a><a href="/stories/highlights/18001/">h</a><div id=g></div>';get('/graphql?high='+n);""")
rep("function go(){const p=location.pathname;","function go(){const p=location.pathname;const HL=p.match(/^\\/stories\\/highlights\\/(\\d+)/);if(HL){clearTimeout(stTimer);get('/graphql?hl='+HL[1]);main.innerHTML='<div role=presentation><div style=position:absolute;top:0;height:700px;width:300px;left:100px class=stz></div></div><div role=button data-act=closeHl><svg aria-label=Close width=20 height=20></svg></div>';return}",1) if 'data-act=closeHl' not in S1 else None
rep("function go(){const p=location.pathname;","function go(){const p=location.pathname;document.querySelector('.fmenu')?.remove();if(p==='/')nav.style.display='';")
rep("const b=e.target.closest('[data-act]');if(!b)return;","""const th=e.target.closest('[data-th]');if(th){history.pushState({},'','/direct/t/'+th.dataset.th+'/');go();return}
const fo=e.target.closest('[data-fol]');if(fo){const n=fo.dataset.fol;old.clicks.push('follow-btn '+n);if(window.deadFollow)return;if(fol[n]){const d=document.createElement('div');d.className='fmenu';d.style.cssText='position:fixed;bottom:0';d.innerHTML='<div role=button>Mute</div><div role=button data-un>Unfollow</div>';document.body.append(d);d.querySelector('[data-un]').onclick=()=>{old.clicks.push('unfollow '+n);fol[n]=false;fo.textContent='Follow';d.remove()}}else setTimeout(()=>{fol[n]=true;fo.textContent='Following'},200);return}
if(e.target.closest('[data-msg]')){history.pushState({},'','/direct/t/70001/');go();return}
const kd=e.target.closest('[data-kids]');if(kd){get('/graphql?kids='+kd.dataset.kids);kd.remove();return}
if(e.target.closest('[data-rp]')){document.querySelector('textarea').value='@'+e.target.closest('.cm').querySelector('a').textContent+' ';return}
const b=e.target.closest('[data-act]');if(!b)return;if(b.dataset.act==='closeHl'){history.back();return}if(b.dataset.act==='cLike'){old.clicks.push('cLike '+b.closest('.cm').dataset.id);return}""")
rep("const story=(u,i)=>{stU=u;stI=i;","const story=(u,i)=>{stU=u;stI=i;clearTimeout(stTimer);stTimer=setTimeout(()=>{if(location.pathname.startsWith('/stories/'))stNext()},5000);")
rep("if(b.dataset.act==='closeStory'){history.replaceState({},'','/');go()}","if(b.dataset.act==='closeStory'){clearTimeout(stTimer);setTimeout(()=>{history.replaceState({},'','/');go()},180)}")
A='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_';n=9000000000000000001;c=''
while n:c=A[n%64]+c;n//=64
rep("function go(){","document.addEventListener('submit',e=>{e.preventDefault();const t=e.target.firstChild;old.clicks.push('COMMENT '+t.value);t.value=''});const NOTE='"+c+"';function go(){")
mock.HTML=S1
base=mock.handler
RECENT=['berg.zeit','studio_nord','jonas_w'];recent=list(RECENT);wipe=dict(ok=True,wait=.25)   # recent searches: kept by the server, `ok` False refuses to delete
def handler2(r):
    url=r.request.url
    if '/graphql' in url:
        k,v=url.split('?')[1].split('=');d=None
        if k=='reels':time.sleep(.35)
        if k=='recent':d={'xig_recent_searches':{'recent_searches':[{'user':u(n)} for n in recent]}}
        if k=='wipe':
            time.sleep(wipe['wait'])
            if wipe['ok']:recent[:]=[n for n in recent if v!='all' and n!=v]
            d={'xig_clear_search_history' if v=='all' else 'xdt_fbsearch_hide_search_entities':{'success':wipe['ok']}}
        if k=='search':d={'xdt_api__v1__fbsearch__topsearch_connection':{'users':[{'position':i,'user':{**u(n),'search_social_context':'Followed by jonas_w' if i==0 else ''}} for i,n in enumerate(n for n in names if v.lower() in n)],'hashtags':[{'hashtag':{'name':v+'liebe','media_count':48200}}],'places':[]}}
        if k=='notes':d={'xdt_activity_inbox':{'new_stories':notes[:1],'old_stories':notes[1:],'partition':{'time_bucket':{'headers':['Today','Earlier'],'indices':[0,2]}}},'xdt_api__v1__friendships__pending':{'users':[{'username':'x'}]}}
        if k=='inbox':d={'get_slide_mailbox_for_iris_subscription':{'threads_by_folder':{'edges':[{'node':{'as_ig_direct_thread':t}} for t in threads],'page_info':{}}}}
        if k=='thread':
            t,o=v.split('.');o=int(o);src=next(x for x in threads if x['thread_key']==t);ms=allm if t==T1 else [e['node'] for e in src['slide_messages']['edges']][::-1];end=len(ms)-o;part=ms[max(0,end-20):end]
            d={'get_slide_thread_nullable':{'as_ig_direct_thread':{**src,'slide_messages':{'edges':[{'node':m} for m in part[::-1]],'page_info':{'has_next_page':end>20,'end_cursor':'c' if end>20 else None}}}}}
        if k=='list':return r.fulfill(json={'users':[{**u(names[(int(v)*20+i)%8]),'username':f'{names[(int(v)*20+i)%8]}{int(v)*20+i}'} for i in range(20)],'has_more':int(v)<2,'status':'ok','page_size':20})
        if k=='high':d={'highlights':{'edges':[{'node':{'id':f'highlight:1800{i}','title':t,'cover_media':{'cropped_image_version':{'url':f'https://x.cdninstagram.com/hl{i}_200x200.jpg'}},'user':{'username':v}}} for i,t in enumerate(['Alpen','Rad','Küche','2025'],1)]}}
        if k=='user':d={'user':dict(u(v),follower_count=12840,following_count=312,media_count=24,biography='Fotos, Räder, Berge.\n📍 Musterstadt',external_url='https://www.beispiel.de/',friendship_status={'following':v!='studio_nord'})}
        if k=='comments':
            n=int(v);tx=['Wow, wo ist das genau?','So good 😍','@mara.klein das müssen wir auch mal machen','Love the light in this one.']
            d={'comments_media':{'comments_connection':{'edges':[{'node':dict(user=u(names[i%8]),pk=str(100+i),text=tx[i%4]+(f' ({i})' if i>3 else ''),created_at=now-900*i,comment_like_count=[3,0,41,1][i%4],child_comment_count=[2,0,0,1][i%4])} for i in range(n*15,n*15+15)],'page_info':{'has_next_page':n<2}}}}
        if k=='hl':d={'xdt_api__v1__feed__reels_media__connection':{'edges':[{'node':{'id':'highlight:'+v,'title':'Alpen','user':u('studio_nord'),'items':[{'pk':str(9000+i),'taken_at':now-9e5,'image_versions2':{'candidates':[{'url':f'https://x.cdninstagram.com/hs{i}_720x1280.jpg','width':720,'height':1280}]},'original_width':720,'original_height':1280} for i in range(3)]}}]}}
        if k=='kids':d={'fetch__XIGComment':{'id':'x','child_comments_connection':{'edges':[{'node':dict(user=u(names[(int(v)+j)%8]),pk=f'k{v}{j}',parent_comment_id=v,text=['Am Fellhorn!','Danke!'][j],created_at=now-300,comment_like_count=0,child_comment_count=0)} for j in range(2)],'page_info':{}}}}
        if d is not None:return r.fulfill(json={'data':d})
    return base(r)
mock.handler=handler2;handler=handler2
