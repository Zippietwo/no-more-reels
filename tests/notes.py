# Notifications: a long list that comes in parts, "New" and the headings, Follow back only for people who aren't followed yet,
# and that a tap on it presses the button of the right person. The old page shows suggested people below the list, like the real one.
# python3 notes.py [other version of the script]
import mock5,mock2,json
from nxtest9 import *
if len(sys.argv)>1:nxtest.src=open(sys.argv[1]).read()
D=86400
def who(n,on=False,asked=False,me=True):return dict(pk=str(names.index(n)+500),id=str(names.index(n)+500),username=n,is_verified=False,profile_pic_url=u(n)['profile_pic_url'],friendship_status=dict(following=on,outgoing_request=asked,followed_by=me))
def note(pk,ago,text,n=None,follow=None,media=None,icon=None,dest='x'):
    return dict(pk=str(pk),type=3 if follow else 13,story_type=1,args=dict(timestamp=now-ago,text=text,rich_text=('{%s|000000|1|user?id=1} '%n if n else '')+text,destination=dest,links=None,icon_url=icon,
        media=[{'id':'9000000000000000001_1','shortcode':'x','image':{'url':'https://x.cdninstagram.com/n1_200x200.jpg'}}] if media else None,users=[follow] if follow else [],
        profile_image=u(n)['profile_pic_url'] if n else None,profile_name=n,inline_follow={'user_info':{k:follow[k] for k in ('username','pk','id')}} if follow else None))
like=lambda pk,ago:note(pk,ago,'liked your photo number %s.'%pk,'lenas.kueche',media=1)
IC='https://x.cdninstagram.com/ic_200x200.jpg'
P0=[like(1,300),note(2,900,'started following you.','jonas_w',who('jonas_w')),
    note(3,8000,'started following you.','mara.klein',who('mara.klein',on=True)),note(4,9000,"Someone's trying to log in.",icon=IC),note(5,9900,'started following you.','berg.zeit',who('berg.zeit',asked=True)),
    note(6,3*D,'liked your comment: so much for lunch','jonas_w',media=1)]+[like(i,3*D+i*60) for i in range(7,24)]
P1=[like(23,3*D+23*60)]+[like(i,10*D+i*60) for i in range(24,44)]
P2=[like(i,50*D+i*60) for i in range(44,60)]
def page(i):
    if i==0:d=dict(new_stories=P0[:2],old_stories=P0[2:],partition={'time_bucket':{'headers':['Today','This week'],'indices':[0,3]}},next_max_id='1',is_last_page=False)
    else:d=dict(new_stories=[],old_stories=[P1,P2][i-1],next_max_id='2' if i==1 else None,is_last_page=i==2)
    r={'xdt_activity_inbox':d}
    if i==0:r['xdt_api__v1__friendships__pending']={'users':[]}
    return r
stuck=False
before=nxtest.handler
def answer(r):
    m=r.request.url.split('/graphql?notes=')
    if len(m)<2:return before(r)
    if stuck and m[1]!='1':return r.fulfill(json={'data':{'xdt_activity_inbox':None}})
    r.fulfill(json={'data':page(int(m[1])-1)})
nxtest.handler=answer
# the old page: rows in its own layout, the end of the list is watched, suggested people below
H=mock2.mock.HTML;a=H.index("else if(p==='/notifications/'){");z=H.index("else if(",a+10)
H=H[:a]+r"""else if(p==='/notifications/'){main.innerHTML='<div id=nl></div><div id=ns></div><div id=sg></div>';old.pages=0;
const say=t=>t.replace(/\{([^|}]*)\|[^}]*\}/g,'$1');
const rowN=n=>{const g=n.args,f=g.inline_follow,q=f&&g.users[0].friendship_status;return '<div data-pressable-container=true style="height:60px">'+(g.profile_name?'<a href="/'+g.profile_name+'/"><img width=44></a>':'<div role=button data-icon="'+n.pk+'"><img width=44></div>')+'<span>'+say(g.rich_text)+'</span>'+(f?'<div role=button data-nf="'+f.user_info.username+'">'+(q.following?'Following':q.outgoing_request?'Requested':'Follow back')+'</div>':'')+'</div>'};
const seenN=new Set(),part=async k=>{const o=await get('/graphql?notes='+k),v=o.data.xdt_activity_inbox;if(!v)return;old.pages++;for(const n of [...v.new_stories,...v.old_stories])if(!seenN.has(n.pk)){seenN.add(n.pk);nl.insertAdjacentHTML('beforeend',rowN(n))}
if(!v.is_last_page){const w=new IntersectionObserver(e=>{if(e.some(x=>x.isIntersecting)){w.disconnect();part(k+1)}},{rootMargin:'400px'});w.observe(ns)}};part(1);
sg.innerHTML=Array.from({length:40},(_,i)=>'<div style="height:64px"><a href="/tip'+i+'/">tip'+i+'</a><div role=button data-nf="tip'+i+'">Follow</div></div>').join('');
main.onclick=e=>{const c=e.target.closest('[data-icon]');if(c)old.clicks.push('icon '+c.dataset.icon);const b=e.target.closest('[data-nf]');if(b){e.stopPropagation();old.clicks.push('note-follow '+b.dataset.nf);setTimeout(()=>b.textContent='Following',250)}}}
"""+H[z:]
mock2.mock.HTML=H
rows=lambda pg:Q(pg,"[...r.querySelectorAll('#notes .pair')].length")
heads=lambda pg:Q(pg,"[...r.querySelectorAll('#notes .sec')].map(x=>x.textContent+'@'+[...r.querySelectorAll('#notes .pair')].findIndex(p=>p.previousElementSibling===x)).join(' ')")
pills=lambda pg:Q(pg,"[...r.querySelectorAll('#notes .pill')].map(x=>(x.dataset.rel||x.dataset.user)+':'+x.textContent).join(' ')")
down=lambda pg:pg.evaluate("nx.shadowRoot.querySelector('#app').scrollTop=1e6")
def check(name,got,want):print('ok ' if got==want else '!! ',name,'|',got,'' if got==want else '| wanted: '+str(want))
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg=start(b,'early','/notifications/');W(pg,1200)
    check('first part, the next one loaded ahead',rows(pg),43);check('headings',heads(pg),'New@0 Today@2 This week@5 This month@23')
    check('buttons',pills(pg),'jonas_w:Follow back mara.klein:Following berg.zeit:Requested')
    check('pictures of posts',Q(pg,"[...r.querySelectorAll('#notes img.sq')].filter(x=>/object/.test(x.src)).length"),0)
    pg.screenshot(path='n_top.png')
    T(pg,"r.querySelector('#notes [data-rel=jonas_w]')");W(pg,1200)
    check('the right button pressed',last(pg),'note-follow jonas_w');check('  shown',pills(pg).split()[0]+' '+toast(pg),'jonas_w:Following ')
    for i in range(12):down(pg);W(pg,800)
    check('all parts, nothing twice',rows(pg),59);check('headings',heads(pg),'New@0 Today@2 This week@5 This month@23 Earlier@43')
    check('ring gone',Q(pg,"!!r.querySelector('#notes .spin')"),False);pg.screenshot(path='n_end.png')
    T(pg,"[...r.querySelectorAll('#notes [data-note]')].find(x=>/log in/.test(x.textContent))");W(pg,700);check('login alert opens the real one',pg.evaluate('old.clicks.slice(-1)[0]')+' '+pg.evaluate('document.documentElement.dataset.nxMode'),'icon 4 classic')
    pg.context.close();pg=start(b,'early','/notifications/')
    T(pg,"r.querySelector('#notes [data-user=\"mara.klein\"]')");W(pg,1500);check('Following opens the profile',vis(pg),'/mara.klein/ profile');check('  nobody unfollowed',last(pg),'')
    print('errors',pg.err)
    stuck=True;pg=start(b,'early','/notifications/');W(pg,14500)
    check('part that never comes: ring ends',[rows(pg),Q(pg,"!!r.querySelector('#notes .spin')")],[23,False])
    b.close()
