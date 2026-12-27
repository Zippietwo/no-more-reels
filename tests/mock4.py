import mock3, json
from mock3 import *
H=mock3.mock2.mock.HTML
def R(a,b,n=1):
    global H
    assert H.count(a)>=1,a[:90];H=H.replace(a,b,n)
# posts: likes, repost, share, more
R("+svg((liked[m.code]??m.has_liked)?'Unlike':'Like')+svg('Comment')+svg('Save');","+svg('More options')+svg((liked[m.code]??m.has_liked)?'Unlike':'Like')+'<div role=button data-likers>'+(m.like_count>999?'1,204':m.like_count)+'</div>'+svg('Comment')+svg('Repost')+svg('Share')+svg('Save');")
# home header and feeds
R("if(p==='/'){main.innerHTML='<ul","""if(p==='/'){let V=new URLSearchParams(location.search).get('variant')||'';if(V==='home')V='';if(window.V7===undefined)window.V7='';if(V!==window.V7){window.V7=V;Efeed=[];H=[];more=true;page=1;busy=true;get('/graphql?variant='+(V||'home')).then(o=>{busy=false;add(o.data[Object.keys(o.data)[0]]);render()})}
main.innerHTML='<div style="display:flex">'+(V?'<a href="/?variant=home"><svg aria-label=Back width=20 height=20></svg></a>'+V:'<div role=button data-fy><svg aria-label="Down chevron icon" width=12 height=12><title>Down chevron icon</title></svg><span>For you</span></div>')+'<a href="#"><svg aria-label=Create width=20 height=20></svg></a></div><ul""")
R("const post=m=>","window.win7=(h,css)=>{const d=document.createElement('div');d.className='port7';d.style.cssText='position:relative;z-index:3';d.innerHTML='<div><div><div role=presentation style=\"position:fixed;inset:0;background:rgba(0,0,0,.5)\"><div style=\"position:absolute;background:#262626;color:#fff;border-radius:14px;'+(css||'left:0;right:0;bottom:0')+'\">'+h+'</div></div></div></div>';d.querySelector('[role=presentation]').onclick=e=>{if(e.target===e.currentTarget){d.remove();old.clicks.push('WINCLOSE')}};document.body.append(d);return d};window.menu7=(l,tag)=>{const d=win7(l.map(x=>'<div role=button data-it7=\"'+x+'\" style=\"padding:15px 20px\">'+x+'</div>').join(''));d.onclick=e=>{const b=e.target.closest('[data-it7]');if(b){old.clicks.push(tag+':'+b.dataset.it7);d.remove();if(d.pick)d.pick(b.dataset.it7)}};return d};const post=m=>")
# profile header
R("main.innerHTML='<h2>'+n+'</h2><button data-fol=","main.innerHTML='<header><div role=button data-face7=\"'+n+'\" style=\"width:80px;height:80px\"><img alt=\"'+n+' profile picture\" src=\"https://x.cdninstagram.com/ava_'+n+'.jpg\" width=80 height=80></div>'+(n==='ida.b'?'<div role=button data-swap7><span>ida.b</span><svg aria-label=\"Down chevron icon\" width=12 height=12><title>Down chevron icon</title></svg></div>':svg('Options'))+'</header><a href=\"/'+n+'/\">P</a><a href=\"/'+n+'/reposts/\">R</a><a href=\"/'+n+'/tagged/\">T</a><a href=\"/'+n+'/saved/\">S</a><h2>'+n+'</h2><button data-fol=")
H=H.replace('function go(){const p=location.pathname;','''function go(){const p=location.pathname;const SQ=p.match(/^\\/stories\\/([\\w.]+)\\/(\\d+)/);if(SQ&&SQ[1]!=='highlights'){const it=reelsData.find(r=>r.user.username===SQ[1]).items;story(SQ[1],Math.max(0,it.findIndex(x=>x.pk==SQ[2])));return}''',1)
i=H.index("function go(){const p=location.pathname;")+len("function go(){const p=location.pathname;")
H=H[:i]+"""{const t=p.match(/^\\/([\\w.]+)\\/(tagged|reposts|saved)\\/$/);if(t){main.innerHTML=['','reposts/','tagged/','saved/'].map(x=>'<a href="/'+t[1]+'/'+x+'">'+x+'</a>').join('')+svg('Options')+'<div id=g></div>';get('/graphql?tab='+t[2]+'.'+t[1]).then(o=>{const f=x=>{if(!x||typeof x!=='object')return[];if(x.code)return[x];return Object.values(x).flatMap(f)};window.grid=f(o);g.innerHTML=grid.map(m=>'<a href="/'+m.user.username+'/p/'+m.code+'/">x</a>').join('')});return}
if(/^\\/(accounts|archive|your_activity|create)|^\\/direct\\/(new|requests)|^\\/explore\\/tags/.test(p)){main.innerHTML='<h2 style="padding:20px;color:#fff">OLD PAGE '+p+'</h2><div style="height:1500px"></div>';return}}"""+H[i:]
# story: reply line and menu
R("<div role=button data-act=closeStory","<div role=button data-smenu style=\"position:fixed;top:5px;right:55px;width:40px;height:40px\"><svg aria-label=Menu width=20 height=20></svg></div><a href=\"/'+u+'/\" style=\"position:fixed;top:5px;left:60px\">'+u+'</a><div style=\"position:fixed;left:8px;right:8px;bottom:0;height:150px\"><div style=\"position:absolute;left:8px;right:8px;bottom:12px;height:44px;display:flex;gap:10px;color:#fff\" class=sline><div style=\"flex:1;border:1px solid #fff;border-radius:22px\"><textarea placeholder=\"Send message\" style=\"width:240px;height:26px;margin:8px 14px;background:none;border:0;color:#fff\"></textarea></div><div role=button data-slike><svg aria-label=Like width=24 height=24></svg></div><div role=button data-ssend><svg aria-label=Direct width=24 height=24></svg></div></div></div><div role=button data-act=closeStory")
R("stTimer=setTimeout(()=>{if(location.pathname.startsWith('/stories/'))stNext()},5000);","window.stBusy=()=>document.activeElement.nodeName==='TEXTAREA'||document.querySelector('.port7');clearInterval(stTimer);window.stLeft=5000;stTimer=setInterval(()=>{if(!location.pathname.startsWith('/stories/')){clearInterval(stTimer);return}if(stBusy())return;stLeft-=100;if(stLeft<=0){clearInterval(stTimer);stNext()}},100);")
R("main.querySelector('[data-z]').removeAttribute('id');","main.querySelector('[data-z]').removeAttribute('id');main.querySelector('[role=presentation]>div').addEventListener('pointerup',()=>{old.clicks.push('PREV');if(stI)story(stU,stI-1)});")
R("const d=document.createElement('div');d.className='fmenu';d.style.cssText='position:fixed;bottom:0';d.innerHTML='<div role=button>Mute</div><div role=button data-un>Unfollow</div>';document.body.append(d);","const d=win7('<div role=button style=\"padding:15px\">Close friends</div><div role=button style=\"padding:15px\">Mute</div><div role=button data-un style=\"padding:15px\">Unfollow</div>');")
R("main.innerHTML='<div id=cs","main.innerHTML='<div role=button id=srt7 style=\"height:30px;width:120px\"><span>For you</span><svg aria-label=\"Down chevron icon\" width=12 height=12><title>Down chevron icon</title></svg></div><div id=cs")
# lists with buttons
R("fl.insertAdjacentHTML('beforeend',o.users.map(x=>'<a href=\"/'+x.username+'/\" style=\"display:block;height:60px\">'+x.username+'</a>').join(''))","fl.insertAdjacentHTML('beforeend',o.users.map(x=>'<div class=pr7 style=\"height:60px;display:flex\"><a href=\"/'+x.username+'/\">'+x.username+'</a><button data-rel7>'+(p.includes('ida.b/followers')?'Remove':x.pk%2?'Following':'Follow')+'</button></div>').join(''));get('/graphql?rel='+o.users.map(x=>x.pk).join('_'))")
R("main.innerHTML='<div id=fl style=\"height:600px;overflow-y:auto\"></div>'","main.innerHTML='<input type=text placeholder=Search><div id=fl style=\"height:600px;overflow-y:auto\"></div>'")
# inbox search
R("<div id=ib style=\"height:600px;overflow-y:auto\"></div>'","<div><svg aria-label=Back width=20 height=20></svg></div><input type=text placeholder=Search id=iq><div id=ib style=\"height:600px;overflow-y:auto\"></div>';get('/graphql?bubbles=1');iq.oninput=()=>{const q=iq.value;if(!q){go();return}get('/graphql?found='+q).then(o=>{const f=x=>{if(!x||typeof x!=='object')return[];if(x.username)return[x];return Object.values(x).flatMap(f)};ib.innerHTML=f(o).map(u=>'<div role=button data-st7=\"'+u.username+'\" style=\"height:60px;display:flex\"><img src=\"'+u.profile_pic_url+'\" width=44><span>'+u.full_name+'</span><span>'+u.username+'</span></div>').join('')})}")if H.count("<div id=ib style=\"height:600px;overflow-y:auto\"></div>'")==1 else print('ib?')
# chat info
R("<div style=\"height:60px\"><svg aria-label=Back></svg></div>","<div style=\"height:60px\"><svg aria-label=Back></svg><div role=button data-info7 style=\"width:30px;height:30px\"><svg aria-label=\"Conversation information\" width=24 height=24></svg></div></div>")
JS=r"""
document.addEventListener('click',e=>{const c=s=>e.target.closest(s);const L=x=>old.clicks.push(x);let b;
 if(c('[data-fy]')){win7('<a href="/?variant=following" style="display:block;padding:15px">Following</a><a href="/?variant=favorites" style="display:block;padding:15px">Favorites</a>','left:10px;top:50px;width:200px').onclick=x=>{const a=x.target.closest('a');if(a){x.preventDefault();x.currentTarget.remove();history.pushState({},'',a.getAttribute('href'));go()}};return}
 if((b=c('a[href="#"]'))&&b.querySelector('[aria-label=Create]')){e.preventDefault();const d=menu7(['Post','Story'],'CREATE');d.pick=()=>{history.pushState({},'','/create/style/');go()};return}
 if(c('[data-likers]')){L('LIKERS');get('/graphql?likers=1').then(()=>{const d=win7('<div role=button aria-label=Close data-xl>Close</div>'+Array(30).fill('<div>person</div>').join(''),'inset:0');d.querySelector('[data-xl]').onclick=()=>{d.remove();L('LIKERS CLOSED')}});return}
 if((b=c('[data-act="More options"]'))){menu7(['Report','Unfollow','Add to favorites','Copy link'],'POSTMENU');return}
 if((b=c('[data-act="Options"]'))){menu7(['Block','Restrict','Report','About this account'],'USERMENU');return}
 if((b=c('[data-act="Repost"]'))){if(window.deadRepost)return;window.rp7=!window.rp7;get('/graphql?repost='+(window.rp7?'on':'off'));return}
 if(c('[data-swap7]')){menu7(['zweites.profil','Add account'],'SWAP');return}
 if((b=c('[data-face7]'))){const n=b.dataset.face7;if(order.includes(n)){history.pushState({},'','/stories/');story(n,0)}return}
 if(c('[data-smenu]')){menu7(['Report inappropriate','About this account'],'STORYMENU');return}
 if((b=c('[data-slike]'))){L('STORYLIKE '+location.pathname);b.querySelector('svg').setAttribute('aria-label','Unlike');return}
 if(c('[data-ssend]')){portal7('<div role=dialog aria-label=Share style="position:fixed;inset:0;background:#202327;color:#fff;padding:20px"><div role=button data-xs>Close</div><input placeholder=Search><div role=button data-who style="padding:20px">Mara</div></div>');return}
 if((b=c('[data-rel7]'))){const w=b.textContent;L('REL '+w+' '+b.previousSibling.textContent);if(w==='Follow')setTimeout(()=>b.textContent='Following',200);else{const d=win7('<p>Sure?</p><div role=button data-ok7 style="padding:15px">'+(w==='Remove'?'Remove':'Unfollow')+'</div><div role=button data-no7 style="padding:15px">Cancel</div>');d.onclick=x=>{if(x.target.closest('[data-ok7]')){L('REL OK');if(w==='Remove')b.parentElement.remove();else b.textContent='Follow';d.remove()}else if(x.target.closest('[data-no7]'))d.remove()}}return}
 if((b=c('[data-st7]'))){L('START '+b.dataset.st7);setTimeout(()=>{history.pushState({},'','/direct/t/70012/');go()},300);return}
 if(c('[data-info7]')){const l=document.getElementById('ms').parentElement,p=document.createElement('div');p.style.cssText='position:absolute;inset:0;background:#111;color:#fff';p.innerHTML='<div role=button data-ib><svg aria-label=Back width=24 height=24></svg></div><input type=checkbox><div role=button style="padding:15px">Nicknames</div><div role=button style="padding:15px">Delete chat</div>';l.parentElement.append(p);p.querySelector('[data-ib]').onclick=()=>{p.remove();L('INFO CLOSED')};L('INFO');return}
 if((b=c('[data-drop7]'))){e.preventDefault();e.stopImmediatePropagation();const n=b.dataset.drop7;get('/graphql?wipe='+n).then(o=>{if(Object.values(o.data)[0].success){L('DROPPED '+n);recent7=recent7.filter(x=>x!==n);rec7(true)}});return}
 if(c('[data-clr7]')){const d=win7('<p>Clear search history?</p><div role=button data-ok7 style="padding:15px">Clear all</div><div role=button data-no7 style="padding:15px">Not now</div>');d.onclick=x=>{if(x.target.closest('[data-no7]')){d.remove();return}if(!x.target.closest('[data-ok7]'))return;d.remove();get('/graphql?wipe=all').then(o=>{if(Object.values(o.data)[0].success){L('CLEARED');recent7=[];rec7(true)}})}}
 if((b=c('[data-who]'))&&0)return;
},true);
document.addEventListener('keydown',e=>{if(e.key==='Enter'&&e.target.closest('.sline textarea')){e.preventDefault();old.clicks.push('STORYREPLY '+e.target.value+' '+location.pathname);e.target.value=''}});
"""
JS+=r'''
window.offscreen7=0;document.addEventListener('click',e=>{const b=e.target.closest&&e.target.closest('#ms [role=button][aria-label^="React"],#ms button[aria-label^="React"]');if(!b)return;const q=b.getBoundingClientRect(),v=document.getElementById('ms').getBoundingClientRect();if(q.top<v.top||q.bottom>v.bottom){offscreen7++;e.stopImmediatePropagation()}},true);

document.addEventListener('click',e=>{const b=e.target.closest('#srt7');if(!b)return;const d=document.createElement('div');d.setAttribute('role','dialog');d.style.cssText='position:absolute;left:12px;top:60px;width:200px;background:#262626;color:#fff';d.innerHTML=['For you','Most recent','Meta Verified'].map(x=>'<div role=button style="padding:14px"><span>'+x+'</span></div>').join('');const m=document.querySelector('[id^=mount_]');m.append(d);const out=x=>{if(!d.contains(x.target)){d.remove();m.removeEventListener('pointerdown',out)}};setTimeout(()=>m.addEventListener('pointerdown',out),50);d.onclick=x=>{const o=x.target.closest('[role=button]').textContent;d.remove();m.removeEventListener('pointerdown',out);b.querySelector('span').textContent=o;window.got7??={'For you':1};if(!got7[o]){got7[o]=1;get('/graphql?sorted='+encodeURIComponent(o))}}});

window.pin7=t=>{let b=document.getElementById('pin7');if(b)b.remove();if(!t)return;b=document.createElement('div');b.id='pin7';b.setAttribute('role','button');b.innerHTML='<svg aria-label="Pinned message icon" width=16 height=16><title>Pinned message icon</title></svg><span>'+t+'</span>';document.getElementById('ms').parentElement.prepend(b)};
'''
i=H.index('function go(){');H=H[:i]+JS+H[i:]
R("main.innerHTML='<input placeholder=Search><div id=res></div>';","main.innerHTML='<input placeholder=Search><div id=rc7></div><div id=res></div>';")
R("const a=e.target.closest('a[href]');if(a){e.preventDefault();","const a=e.target.closest('a[href]');if(a){e.preventDefault();if(a.getAttribute('href')==='#')return;")
# a picture of a story counts as watched once it stayed for 0.8 s: then the page reports it
R("const story=(u,i)=>{stU=u;stI=i;","const story=(u,i)=>{stU=u;stI=i;clearTimeout(window.tell7);window.tell7=setTimeout(()=>{const r=reelsData.find(r=>r.user.username===u);if(!location.pathname.startsWith('/stories/'+u+'/'))return;const x=new XMLHttpRequest();x.open('POST','/graphql/query');x.send(new URLSearchParams({fb_api_req_friendly_name:'PolarisStoriesV3SeenMutation',variables:JSON.stringify({reelId:u,reelMediaId:r.items[i].pk,reelMediaOwnerId:String(r.user.pk||r.user.id||''),reelMediaTakenAt:r.items[i].taken_at,who:u})}).toString())},800);")
mock3.mock2.mock.HTML=H
b4=mock3.handler
for e in E_:
    m=e['node'].get('media')
    if m and m['code'] in('C0005x','C0006x'):m['usertags']={'in':[{'user':u('jonas_w'),'position':[.4,.5]},{'user':u('berg.zeit'),'position':[.7,.3]}]}
    if m:m['media_repost_count']=12
F=mock.F if hasattr(mock,'F') else 'xdt_api__v1__feed__timeline__connection'
def handler(r):
    url=r.request.url
    if url.endswith('/graphql/query'):return r.fulfill(json={'data':{}})
    if '/graphql?' in url:
        k,v=url.split('?')[1].split('=')[:2];d=None
        if k=='variant':
            base={'following':300,'favorites':340}.get(v)
            nodes=[{'node':{'media':media(base+i,names[i%5])}} for i in range(6)] if base else E_[:6]
            d={'xdt_api__v1__feed__timeline__connection':{'edges':nodes,'page_info':{'has_next_page':False}}}
        if k=='reels':
            import time;time.sleep(.25);q=reel(v,3 if names.index(v)%2 else 2)
            q['items'][0]['story_link_stickers']=[{'x':.5,'y':.7,'width':.4,'height':.07,'rotation':0,'story_link':{'url':'https://l.instagram.com/?u=https%3A%2F%2Fwww.beispiel.de%2F&e=1'}}]
            q['items'][0]['story_bloks_stickers']=[{'x':.3,'y':.3,'width':.3,'height':.06,'bloks_sticker':{'sticker_data':{'ig_mention':{'username':'berg.zeit'}}}}]
            q['items'][0]['story_feed_media']=[{'x':.7,'y':.5,'width':.3,'height':.2,'media_code':'C0005x'}]
            d={'xdt_api__v1__feed__reels_media__connection':{'edges':[{'node':q}]}}
        if k=='list':return r.fulfill(json={'users':[{**u(names[(int(v)*20+i)%8]),'pk':str(int(v)*20+i+1),'username':f'{names[(int(v)*20+i)%8]}{int(v)*20+i}'} for i in range(20)],'has_more':int(v)<2,'status':'ok','page_size':20})
        if k=='sorted':d={'comments_media':{'comments_connection':{'edges':[{'node':dict(user=u(names[i]),pk=str(900+i),text=v.replace('%20',' ')+f' {i}',created_at=now-60*i,comment_like_count=0,child_comment_count=0)} for i in range(5)],'page_info':{'has_next_page':False}}}}
        if k=='likers':d={'fetch__XDTMediaDict':{'likers_connection':{'edges':[{'node':{**u(n),'pk':str(500+i),'friendship_status':{'following':i%2==0}}} for i,n in enumerate(names)]}}}
        if k=='repost':d={'xdt_create_media_note_v2':{'ok':1,'pad':'x'*200}} if v=='on' else {'xig_delete_repost':{'ok':1,'pad':'x'*200}}
        if k=='tab':
            t,n=v.split('.',1);ms=[media({'tagged':400,'reposts':430,'saved':460}[t]+i,names[(i+3)%8]) for i in range(7)]
            for m in ms:m.pop('taken_at',None) if t!='x' else 0
            d={'xdt_api__v1__usertags__user_id__feed_connection':{'edges':[{'node':m} for m in ms],'page_info':{'has_next_page':False}}} if t=='tagged' else {'viewer':{'saved_media':{'edges':[{'node':m} for m in ms],'page_info':{'has_next_page':False}}}} if t=='saved' else {'fetch__XDTUserDict':{'user_reposts_timeline':{'repost_grid_items':[{'media':m} for m in ms],'repost_more_available':False}}}
        if k=='rel':return r.fulfill(json={'friendship_statuses':{i:{'following':bool(int(i)%2),'outgoing_request':False,'followed_by':int(i)%4==0} for i in v.split('_') if i},'status':'ok','pad':'x'*200})
        if k=='bubbles':d={'xdt_get_inbox_tray_items':{'inbox_tray_items':[{'inbox_tray_item_type':'note','user':u('mara.klein'),'note_dict':{'id':'1','text':'Schnee bis runter ins Tal'}},{'user':u('jonas_w'),'note_dict':{'id':'2','text':'wer kommt mit?'}}]}}
        if k=='found':d={'get_paginated_ig_share_sheet_ranking_query_for_web':{'ranked_items':[{'user':u(n)} for n in names if v.lower() in n]+[{'user':{'username':'neue.person','full_name':'Neue Person','profile_pic_url':'https://x.cdninstagram.com/ava_neu.jpg','pk':'77'}}]}}
        if k=='user':d={'user':dict(u(v),pk='9'+str(len(v)),follower_count=12840,following_count=312,media_count=24,biography='Fotos, Räder, Berge.\n@jonas_w #alpen',external_url='https://www.beispiel.de/',bio_links=[{'url':'https://www.beispiel.de/','title':'Meine Seite'},{'url':'https://shop.beispiel.de/karten','title':''}],mutual_followers_count=5,profile_context_facepile_users=[u('jonas_w'),u('berg.zeit')],category='Photographer',should_show_category=True,pronouns=['she','her'],friendship_status={'following':v!='studio_nord'})}
        if d is not None:return r.fulfill(json={'data':d})
    return b4(r)
