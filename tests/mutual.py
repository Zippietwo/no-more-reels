# "Followed by ..." on other people's profiles, for every form in which Instagram may send it, and from the old page's own line.
# python3 mutual.py [other version of the script]
import json
from nxtest9 import *
if len(sys.argv)>1:nxtest.src=open(sys.argv[1]).read()
F='profile_context_facepile_users';L='profile_context_links_with_user_ids';C='mutual_followers_count';E='edge_mutual_followed_by'
some=[u('jonas_w'),u('berg.zeit')]
links=[dict(start=12,end=19,id='1',username='jonas_w'),dict(start=21,end=30,id='2',username='berg.zeit')]
real=dict(face=[dict(profile_pic_url='x',id='1')],link=[dict(username='jonas_w',id=None)])   # as seen on the real page: the pictures come without names
CASES={                                                      # name: what the data says, the old page's line, what must be shown
 'as on the real page':({C:1,F:real['face'],L:real['link']},'','Followed by jonas_w'),
 'pictures and count':({C:5,F:some},'','Followed by jonas_w, berg.zeit and 3 more'),
 'links and count':({C:5,L:links},'','Followed by jonas_w, berg.zeit and 3 more'),
 'older form':({E:dict(count=1,edges=[dict(node=dict(username='jonas_w'))])},'','Followed by jonas_w'),
 'exactly two':({C:2,F:some},'','Followed by jonas_w and berg.zeit'),
 'only a count':({C:5,F:None},'','Followed by 5 people you follow'),
 'only on the old page':({},'<a href="/%s/followers/mutualOnly/"><span>Followed by <span>jonas_w</span>, <span>berg.zeit</span> + 3 more</span></a>','Followed by jonas_w, berg.zeit + 3 more'),
 'old page, no link, German':({C:None},'<div><span>Gefolgt von <span>jonas_w</span> und 2 weiteren</span></div>','Gefolgt von jonas_w und 2 weiteren'),
 'nobody':({C:0,F:[]},'',''),
}
now_=None
before=nxtest.handler
def answer(r):
    q=r.request.url.split('/graphql?')[-1]
    if q.startswith('user=') and q[5:]!='ida.b':
        return r.fulfill(json={'data':{'user':dict(u(q[5:]),pk='77',follower_count=12840,following_count=312,media_count=24,biography='Berge',friendship_status={'following':True},**now_[0])}})
    before(r)
nxtest.handler=answer
LINE="([...r.querySelectorAll('#profile .bio small')].map(x=>x.innerText.trim()).find(t=>/^(Followed by|Gefolgt)/.test(t))||'')"
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome');bad=0
    def say(name,got,want):
        global bad;bad+=got!=want;print('OK   ' if got==want else 'WRONG',name,'|',got,'' if got==want else '| wanted: '+want,flush=True)
    for name,case in CASES.items():
        now_=case;pg=start(b,'early','/mara.klein/');W(pg,300)
        if case[1]:pg.evaluate("h=>document.querySelector('main header').insertAdjacentHTML('beforeend',h)",case[1].replace('%s','mara.klein'))
        W(pg,1500);say(name,Q(pg,LINE),case[2])
        if name=='pictures and count':
            pg.screenshot(path='h_mutual.png')
            again=lambda more:(pg.evaluate("o=>JSON.parse(JSON.stringify({data:{user:o}}))",dict(u('mara.klein'),pk='77',follower_count=12841,following_count=312,media_count=24,biography='Berge',friendship_status={'following':True},**more)),W(pg,300))
            again({});say('  sent again without it',Q(pg,LINE),case[2])
            again({C:6,F:some});say('  sent again with one more',Q(pg,LINE),'Followed by jonas_w, berg.zeit and 4 more')
            T(pg,"r.querySelector('#profile .bio small [data-user]')");W(pg,1200);say('  tapping a name',pg.evaluate('location.pathname'),'/jonas_w/')
        if pg.err:bad+=1;print('errors',pg.err)
        pg.context.close()
    # The numbers come after the rest, on their own
    now_=({},'','');pg=start(b,'early','/mara.klein/');W(pg,1000)
    pg.evaluate("o=>JSON.parse(JSON.stringify({data:{user:o}}))",dict(username='mara.klein',pk='77',**{C:5,L:links}));W(pg,300);say('late, on its own',Q(pg,LINE),'Followed by jonas_w, berg.zeit and 3 more')
    now_=({C:5,F:some},'','');pg.context.close();pg=start(b,'early','/ida.b/');W(pg,1000);say('never on the own profile',Q(pg,LINE),'')
    print('ALL RIGHT' if not bad else f'{bad} WRONG');b.close()
