import json,io,random
from PIL import Image,ImageDraw
F='xdt_api__v1__feed__timeline__connection';T='xdt_api__v1__feed__reels_tray';R='xdt_api__v1__feed__reels_media__connection';G='xdt_api__v1__feed__user_timeline_graphql_connection'
names=['mara.klein','jonas_w','lenas.kueche','berg.zeit','tom.fotografiert','studio_nord','ida.b','kaffee.und.rad']
now=1798303000
def u(n,**k):return dict(username=n,full_name=n.replace('.',' ').replace('_',' ').title(),profile_pic_url=f'https://x.cdninstagram.com/ava_{n}.jpg',is_verified=n=='studio_nord',**k)
def im(tag,w,h):return {'candidates':[{'url':f'https://x.cdninstagram.com/{tag}_{w}x{h}.jpg','width':w,'height':h},{'url':f'https://x.cdninstagram.com/{tag}_{w//2}x{h//2}.jpg','width':w//2,'height':h//2}]}
caps=['Erster Schnee am Pass. Um sechs los, um neun oben, und keiner da ausser uns 🏔️\n\n#berge #winter','New shelf is finally up. Took three tries and one very patient neighbour.','Zimtschnecken, die zweite Runde. Rezept gibts morgen bei @lenas.kueche','Late light.','Ride before breakfast, coffee after. In that order.']
def media(i,by=None):
    n=by or names[i%8];w,h=[(1080,1350),(1080,1080),(1080,720)][i%3]
    m=dict(code=f'C{i:04d}x',pk=str(9000+i),user=u(n),image_versions2=im(f'p{i}',w,h),original_width=w,original_height=h,caption={'text':caps[i%5]},taken_at=now-3600*(i*3+1),like_count=[48,1290,15400,307][i%4],comment_count=[4,0,87,1][i%4],has_liked=i%5==1,has_viewer_saved=False,media_type=1,coauthor_producers=[u('ida.b')] if i==2 else [u('lenas.kueche')] if i==3 else [u('mara.klein'),u('studio_nord')] if i==9 else [])
    if i%4==0:m['carousel_media']=[dict(image_versions2=im(f'p{i}s{k}',w,h),original_width=w,original_height=h) for k in range(4)]
    if i%4==2 or i%4==3:
        m['video_versions']=[dict(url=f'https://x.cdninstagram.com/v{i}.mp4',width=w,height=h,type=101)];m['media_type']=2
    if i%6==3:m['location']={'name':'Musterstadt'}
    return m
def edge(i,k):
    n=dict(media=None,ad=None,explore_story=None,suggested_users=None,end_of_feed_demarcator=None)
    n[{'m':'media','a':'ad','s':'explore_story','d':'end_of_feed_demarcator'}[k]]=media(i) if k=='m' else {'media':media(i)}
    return {'node':n,'cursor':str(i)}
seq='mmsmammsmmmmsamm'+'mmsm'*4+'d'+'s'*30
E_=[edge(i,k) for i,k in enumerate(seq)]
def reel(n,c):return dict(id=n,user=u(n),reel_type='user_reel',seen=0,latest_reel_media=now,items=[dict(**({'video_versions':[dict(url=f'https://x.cdninstagram.com/s{n}{k}.mp4',width=720,height=1280)]} if k==1 else {}),pk=str(names.index(n)*100+k+1),image_versions2=im(f'st_{n}{k}',720,1280),original_width=720,original_height=1280,taken_at=now-7200*k-600) for k in range(c)])
tray=[dict(id=n,user=u(n),reel_type='user_reel',seen=now if j>4 else 0,latest_reel_media=now) for j,n in enumerate(names)]
boot={'require':[['S','h',None,[{'__bbox':{'result':{'data':{F:{'edges':E_[:3],'page_info':{'has_next_page':True}}}}}}]],['S','h',None,[{'__bbox':{'result':{'data':{T:{'tray':tray}}}}}]]]}
HTML='''<!doctype html><html><head><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1,viewport-fit=cover"><script nonce="abc">1</script><style>*{overflow-anchor:none}html{overflow-y:scroll;background:#0c1014;color:#fff}body{margin:0}</style></head><body><div id="mount_0_0_x" style="height:900px"><section><main id=main></main>
<div id=nav style="position:fixed;bottom:0;left:0;right:0;background:#0c1014"><div style="display:flex"><span><a href="/">H</a></span><span><a href="/explore/">S</a></span><span><a href="/reels/">R</a></span><span><a href="/direct/inbox/">D<b>3</b></a></span><span><a href="/ida.b/"><img src="https://x.cdninstagram.com/ava_ida.b.jpg" width=24></a></span></div></div><a href="/notifications/" style="position:absolute;top:0">n</a></section></div>
<script type="application/json" id=emb nonce="abc">%s</script><script nonce="abc">
window.old={clicks:[],batches:0,scrollsHeard:0};let Efeed=[],H=[],more=true,busy=false,page=1,reelsData=%s;
const get=async p=>{const r=await new Promise(d=>{const x=new XMLHttpRequest;x.open('GET',p);x.onload=()=>d(x.responseText);x.send()});return JSON.parse(r)};
const add=c=>{Efeed.push(...c.edges);more=c.page_info.has_next_page};add(JSON.parse(emb.textContent).require[0][3][0].__bbox.result.data['%s']);
const liked={};const svg=(l)=>'<div role=button data-act="'+l+'"><svg aria-label="'+l+'" width=20 height=20></svg></div>';
const post=m=>'<a href="/'+m.user.username+'/">'+m.user.username+'</a>'+((m.coauthor_producers||[]).length===1?'<a href="/'+m.coauthor_producers[0].username+'/">'+m.coauthor_producers[0].username+'</a>':'')+'<a href="/'+m.user.username+'/p/'+m.code+'/">t</a><img src="'+m.image_versions2.candidates[0].url+'" height=300>'+svg((liked[m.code]??m.has_liked)?'Unlike':'Like')+svg('Comment')+svg('Save');
let list=null;
function render(){if(!list||!list.isConnected)return;const base=list.getBoundingClientRect().top;for(const a of list.children)H[a.dataset.i]=a.getBoundingClientRect().height;let y=base,na=null,nb=0;for(let i=0;i<Efeed.length;i++){const h=H[i]??800;if(y+h>=-900&&y<=innerHeight+900){na??=i;nb=i+1}y+=h}na??=0;
for(const a of [...list.children])if(+a.dataset.i<na||+a.dataset.i>=nb)a.remove();const have=new Map([...list.children].map(a=>[+a.dataset.i,a]));let prev=null;for(let i=na;i<nb;i++){let a=have.get(i);if(!a){const n=Efeed[i].node;a=document.createElement('article');a.dataset.i=i;a.style.cssText='display:block;height:'+(560+i*37%%200)+'px';a.innerHTML=n.media?post(n.media):'all caught up';a.dataset.code=n.media?.code||'';prev?prev.after(a):list.prepend(a)}prev=a}
let t=0,b=0;for(let i=0;i<na;i++)t+=H[i]??800;for(let i=nb;i<Efeed.length;i++)b+=H[i]??800;list.style.paddingTop=t+'px';list.style.paddingBottom=b+'px';
if(more&&!busy&&list.getBoundingClientRect().bottom<innerHeight+700){busy=true;get('/graphql?feed='+page++).then(o=>{old.batches++;busy=false;add(o.data['%s']);render()})}}
let stTimer=0,stU='',stI=0;const order=reelsData.map(r=>r.user.username);
const story=(u,i)=>{stU=u;stI=i;history.replaceState({},'','/stories/'+u+'/'+(reelsData.find(r=>r.user.username===u).items[i].pk)+'/');get('/graphql?reels='+u);main.innerHTML='<div role=presentation style="position:fixed;inset:0;background:#000"><div style="position:absolute;left:0;width:20%%;height:90%%"></div><div id=nx style2 data-z style="position:absolute;left:20%%;width:80%%;height:90%%"></div></div><div role=button data-act=closeStory style="position:fixed;top:5px;right:5px;width:40px;height:40px"><svg aria-label="Close" width=20 height=20></svg></div>';main.querySelector('[data-z]').removeAttribute('id');main.querySelector('[data-z]').addEventListener('pointerdown',()=>{window.dn=1});main.querySelector('[data-z]').addEventListener('pointerup',()=>{if(window.dn){dn=0;stNext()}})};
const stNext=()=>{const n=reelsData.find(r=>r.user.username===stU).items.length;if(stI+1<n)story(stU,stI+1);else{const k=order.indexOf(stU);if(order[k+1])story(order[k+1],0);else{history.replaceState({},'','/');go()}}};
function go(){const p=location.pathname;list=null;scrollTo(0,0);if(p==='/'){main.innerHTML='<ul style="display:flex;overflow-x:auto;width:390px;margin:0">'+order.map(n=>'<li style="flex:none;width:90px"><div role=button data-story="'+n+'"><canvas width=60 height=60></canvas><span>'+n+'</span></div></li>').join('')+'</ul><div id=list style="display:flex;flex-direction:column"></div>';list=document.getElementById('list');H=[];render()}
else if(p.endsWith('/comments/')){main.innerHTML='<textarea placeholder="Add a comment…"></textarea>'+order.map(n=>'<a href="/'+n+'/">'+n+'</a>').join('');get('/graphql?comments=1')}
else if(/\\/p\\//.test(p)){main.innerHTML='<div>'+post(Object.values(window.grid||{}).find(m=>p.includes(m.code))||Efeed.map(e=>e.node.media).find(m=>m&&p.includes(m.code)))+'</div>'}
else if(/^\\/(explore|direct|notifications)/.test(p)){main.innerHTML='<h2 style="padding:20px">OLD PAGE '+p+'</h2><div style="height:1500px"></div>'}
else{const n=p.split('/')[1];main.innerHTML='<h2>'+n+'</h2><div id=g></div>';get('/graphql?user='+n);get('/graphql?grid='+n).then(o=>{window.grid=o.data['%s'].edges.map(e=>e.node);g.innerHTML=grid.map(m=>'<a href="/'+n+'/p/'+m.code+'/">x</a>').join('')})}}
document.addEventListener('scroll',()=>{old.scrollsHeard++;requestAnimationFrame(render)});
document.getElementById('mount_0_0_x').addEventListener('click',e=>{const a=e.target.closest('a[href]');if(a){e.preventDefault();history.pushState({},'',a.getAttribute('href'));go();return}
const s=e.target.closest('[data-story]');if(s){history.pushState({},'','/stories/');story(s.dataset.story,0);return}
const b=e.target.closest('[data-act]');if(!b)return;const art=b.closest('article'),code=art?art.dataset.code:(location.pathname.match(/\\/p\\/(\\w+)/)||[])[1];old.clicks.push(b.dataset.act+' '+(code||''));
if(b.dataset.act==='closeStory'){history.replaceState({},'','/');go()}
if(/like/i.test(b.dataset.act)&&!window.deadLike){liked[code]=b.dataset.act==='Like';setTimeout(()=>{b.outerHTML=svg(liked[code]?'Unlike':'Like')},150)}
if(b.dataset.act==='Save')setTimeout(()=>{b.outerHTML=svg('Remove')},150);
if(b.dataset.act==='Comment'){history.pushState({},'','/p/'+code+'/comments/');go()}});
// Like the real page: a finger that touches a link already loads what is behind it, letting go opens it
document.addEventListener('mousedown',e=>{const a=e.target.closest&&e.target.closest('a[href]'),h=a&&a.getAttribute('href');if(!h)return;(old.touched=old.touched||[]).push(h);
if(h==='/direct/inbox/')get('/graphql?inbox=1');else if(/^\\/[\\w.]+\\/$/.test(h)&&!/explore|reels|notifications/.test(h)){const n=h.split('/')[1];get('/graphql?user='+n);get('/graphql?grid='+n)}});
addEventListener('popstate',go);go();</script></body></html>'''%(json.dumps(boot).replace('</','<\\/'),json.dumps([reel(n,3 if j%2 else 2) for j,n in enumerate(names)]),F,F,G)
def pic(url):
    t=url.split('/')[-1].split('.jpg')[0];random.seed(t.split('_')[0]+t.split('_')[1] if 'ava' in t or 'st_' in t else t.split('_')[0])
    w,h=(200,200) if 'ava' in t else tuple(int(x)//2 for x in t.split('_')[-1].split('x'))
    a,b=[tuple(random.randint(30,220) for _ in range(3)) for _ in range(2)];g=Image.new('RGB',(w,h));d=ImageDraw.Draw(g)
    for y in range(h):d.line([(0,y),(w,y)],fill=tuple(int(a[i]+(b[i]-a[i])*y/h) for i in range(3)))
    for _ in range(4):
        x,y,r=random.randint(0,w),random.randint(0,h),random.randint(w//10,w//3);d.ellipse([x-r,y-r,x+r,y+r],fill=tuple(random.randint(40,230) for _ in range(3)))
    o=io.BytesIO();g.save(o,'JPEG',quality=80);return o.getvalue()
MP4=open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'v.mp4'),'rb').read()
def handler(r):
    url=r.request.url
    if url.endswith('.mp4'):
        a=getattr(r.request,'headers',{}).get('range','')                 # in pieces, otherwise the browser can't jump inside a video
        if a.startswith('bytes='):
            x,y=a[6:].split('-');x=int(x or 0);y=int(y) if y else len(MP4)-1;return r.fulfill(status=206,body=MP4[x:y+1],headers={'content-type':'video/mp4','accept-ranges':'bytes','content-range':f'bytes {x}-{y}/{len(MP4)}'})
        return r.fulfill(body=MP4,content_type='video/mp4')
    if 'cdninstagram' in url:return r.fulfill(body=pic(url),content_type='image/jpeg')
    if '/graphql' in url:
        k,v=url.split('?')[1].split('=')
        if k=='feed':p=int(v);d={F:{'edges':E_[3+(p-1)*6:3+p*6],'page_info':{'has_next_page':3+p*6<len(E_)}}}
        elif k=='reels':d={R:{'edges':[{'node':reel(v,3 if names.index(v)%2 else 2)}]}}
        elif k=='user':d={'user':dict(u(v),follower_count=12840,following_count=312,media_count=24,biography='Fotos, Räder, Berge.\n📍 Musterstadt',external_url='https://www.beispiel.de/',friendship_status={'following':True})}
        elif k=='grid':d={G:{'edges':[{'node':media(100+i,v)} for i in range(24)],'page_info':{'has_next_page':False}}}
        else:d={'comments_media':{'comments_connection':{'edges':[{'node':dict(user=u(names[i%8]),pk=str(i),text=['Wow, wo ist das genau?','So good 😍','@mara.klein das müssen wir auch mal machen','Love the light in this one.'][i%4],created_at=now-900*i,comment_like_count=[3,0,41,1][i%4],child_comment_count=[2,0,0,1][i%4])} for i in range(14)],'page_info':{'has_next_page':False}}}}
        return r.fulfill(json={'data':d})
    return r.fulfill(body=HTML,content_type='text/html',headers={'content-security-policy':"script-src 'self' blob: 'nonce-abc'"})
