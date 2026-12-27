# Following and unfollowing: Instagram's own button only changes once the server has answered (1.5 s here). Ours must change at once,
# stay right when the menu is cancelled or the server refuses, and be the same on the profile, in lists and in notifications.
# python3 follow.py [other version of the script]
import mock5,mock2,json
from nxtest9 import *
if len(sys.argv)>1:nxtest.src=open(sys.argv[1]).read()
H=mock2.mock.HTML
def rep(a,b):
    global H
    assert H.count(a)==1,(H.count(a),a);H=H.replace(a,b)
rep("fol[n]=false;fo.textContent='Follow';d.remove()","d.remove();setTimeout(()=>{if(window.refuse)return;fol[n]=false;fo.textContent='Follow'},1500)")
rep("else b.textContent='Follow';d.remove()","else setTimeout(()=>{if(!window.refuse)b.textContent='Follow'},1500);d.remove()")
mock2.mock.HTML=H
before=nxtest.handler
left=False
PK=lambda n:str(500+names.index(n))
def answer(r):
    q=r.request.url.split('/graphql?')[-1]
    if q.startswith('user='):
        n=q[5:]
        return r.fulfill(json={'data':{'user':dict(u(n),pk=PK(n),follower_count=12840,following_count=312,media_count=24,biography='',friendship_status={'following':True,'followed_by':True})}})
    if q.startswith('notes='):
        n='mara.klein';f=dict(pk=PK(n),id=PK(n),username=n,friendship_status={'following':not left,'followed_by':True})
        return r.fulfill(json={'data':{'xdt_activity_inbox':dict(new_stories=[],old_stories=[dict(pk='1',type=3,args=dict(timestamp=now-9000,text='started following you.',rich_text='{%s|000000|1|user?id=1} started following you.'%n,profile_name=n,profile_image=u(n)['profile_pic_url'],users=[f],inline_follow={'user_info':dict(pk=PK(n),id=PK(n),username=n)}))],partition={'time_bucket':{'headers':['Today'],'indices':[0]}})}})
    before(r)
nxtest.handler=answer
btn=lambda pg:Q(pg,"r.querySelector('#profile [data-do=follow]').innerText.trim()+' '+(r.querySelector('#profile').innerText.match(/12[.,\\d]*K?/)||[''])[0]")
note=lambda pg:Q(pg,"r.querySelector('#notes .pill').textContent")
def check(name,got,want):print('ok ' if got==want else '!! ',name,'|',got,'' if got==want else '| wanted: '+str(want))
def menu(pg,word):B(pg,'follow');W(pg,700);pickwin(pg,word)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg=start(b,'early','/notifications/');W(pg,800);check('notifications before',note(pg),'Following')
    T(pg,"r.querySelector('#notes [data-user]')");W(pg,1500);was=btn(pg);check('profile before',was.split()[0],'Following')
    B(pg,'follow');W(pg,700);pg.mouse.click(200,20);W(pg,2200);check('closed without choosing',btn(pg),was)
    menu(pg,'Unfollow');W(pg,300);check('unfollowed, server still busy',btn(pg).split()[0],'Follow')
    W(pg,2800);check('  and after its answer',btn(pg).rsplit(' ',1)[0],'Follow back')
    left=True;pg.go_back();W(pg,900);check('notifications after',note(pg),'Follow back')
    pg.context.close();pg=start(b,'early','/mara.klein/');W(pg,600);pg.evaluate('window.refuse=1');menu(pg,'Unfollow');W(pg,8500);check('refused',btn(pg)+' | '+toast(pg)[:22],was+" | That didn't go through")
    print('errors',pg.err);pg.context.close()
    pg=start(b,'early','/jonas_w/followers/');W(pg,1200);R1="r.querySelector('#people [data-rel]')";check('list before',Q(pg,R1+".textContent"),'Following' )
    T(pg,R1);W(pg,700);pickwin(pg,'Unfollow');W(pg,300);check('list, server still busy',Q(pg,R1+".textContent"),'Follow');W(pg,2500);check('  after its answer',Q(pg,R1+".textContent"),'Follow')
    T(pg,R1);W(pg,1200);check('  followed again',Q(pg,R1+".textContent"),'Following')
    T(pg,R1);W(pg,700);pickwin(pg,'Cancel');W(pg,1800);check('  cancelled',Q(pg,R1+".textContent"),'Following');print('errors',pg.err)
    b.close()
