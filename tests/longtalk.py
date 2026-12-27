"""Long comments: the old page cuts them off after about 120 letters. Replies, Reply and Like have to work on them all the same, on the right comment.
Also comments without words (a GIF), the same words twice by the same person, and all of it without the numbers the page's framework keeps.
python3 longtalk.py [other script]   with a second script file: the same for that one, to compare"""
import mock5
from nxtest9 import *
if len(sys.argv) > 1: nxtest.src = open(sys.argv[1]).read()
LONG = 'Früher gab es hier jeden Samstag einen kleinen Flohmarkt (gleich hinter dem Bahnhof), bis der Platz umgebaut wurde. Weiß jemand, wo man seitdem hingehen kann?'
SAY = {'100': LONG, '103': LONG + ' Danke!', '104': '', '105': 'Schön', '113': 'Schön'}      # 105 and 113 are by the same person
class Route:
    def __init__(self, r): self.r = r
    def __getattr__(self, k): return getattr(self.r, k)
    def fulfill(self, **k):
        c = (((k.get('json') or {}).get('data') or {}).get('comments_media') or {}).get('comments_connection')
        for e in c['edges'] if c else []:
            n = e['node']; n['text'] = SAY.get(n['pk'], n['text'])
            if n['pk'] in ('105', '113'): n['child_comment_count'] = 1
        return self.r.fulfill(**k)
nxtest.handler = lambda r: mock5.handler(Route(r))
H = mock5.mock2.mock.HTML
def R(a, b):
    global H
    assert a in H, a; H = H.replace(a, b, 1)
R("<span dir=auto>'+m.text+'</span><div role=button data-rp>", "'+cut9(m.text)+'<div role=button data-rp>")
R("window.row7=(m)=>{", """window.cut9=t=>t.length<=120?'<span dir=auto>'+t+'</span>':'<span dir=auto><span>'+t.slice(0,119)+'</span>... <div role=button>more</div></span>';
if(!/nonumbers/.test(location.search))new MutationObserver(()=>document.querySelectorAll('.cm [role=button]').forEach(b=>{b['__reactFiber$x']=b['__reactFiber$x']||{memoizedProps:{children:1},return:{memoizedProps:null,return:{memoizedProps:{commentFragment:{pk:b.closest('.cm').dataset.id}},return:null}}}})).observe(document,{childList:true,subtree:true});
document.addEventListener('click',e=>{const b=e.target.closest('.cm [role=button]');if(b)(window.hit9=window.hit9||[]).push(b.closest('.cm').dataset.id+(b.dataset.kids?' replies':b.dataset.act?' like':' reply'))},true);
window.row7=(m)=>{""")
mock5.mock2.mock.HTML = H
if __name__ == '__main__':
  with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    for path in ('/', '/?nonumbers'):
        print('== without numbers' if 'non' in path else '== with numbers')
        pg = start(b, 'early', path); B(pg, 'talk'); W(pg, 2500)
        for pk, what in (('100', 'long'), ('103', 'long, one reply'), ('101', 'short'), ('104', 'no words'), ('105', 'same words, first'), ('113', 'same words, second')):
            i = pk[-2:].lstrip('0') or '0'; row = f"r.querySelector('.sheet .com[data-c=\"{i}\"]:not(.kid)')"; out = []
            for do, name in (('kids', 'replies'), ('answer', 'reply'), ('clike', 'like')):
                if not Q(pg, f"!!{row}?.querySelector('[data-do={do}]')"): continue
                pg.evaluate('window.hit9=[]'); T(pg, f"{row}.querySelector('[data-do={do}]')"); W(pg, 700); hit = pg.evaluate('hit9.join()')
                out.append(f"{name} {'ok' if hit == pk + ' ' + name else 'WRONG (' + (hit or 'nothing') + ') ' + (toast(pg) or '')}")
            print(f'  {what:19}', ' | '.join(out), '| shown below:', Q(pg, f"r.querySelectorAll('.sheet .com.kid[data-c=\"{i}\"]').length"))
        print('  errors', pg.err); pg.context.close()
