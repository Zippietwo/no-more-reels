import mock5
from nxtest9 import *
import sys,time
SCR={'home':'/','profile':'/mara.klein/','own':'/ida.b/','post':'POST','search':'/explore/','notes':'/notifications/','inbox':'/direct/inbox/','chat':'/direct/t/70001/','group':'/direct/t/70002/','followers':'/mara.klein/followers/','comments':'/p/C0001x/comments/','story':'STORY','menu':'MENU','share':'SHARE'}
KEY="""e=>{const d=e.dataset,p=(e.closest('#over')?'over ':'')+(e.closest('.menu')?'menu ':'');for(const k of ['do','tab','story','open','thread','list','high','tag','rel','begin','react','copy','note','user'])if(d[k]!==undefined)return p+k+(k==='do'?'='+d[k]:'')+(k==='tab'?'='+d[k]:'')+(k==='user'?'@'+e.parentElement.className.slice(0,14)+'/'+e.nodeName:'');return p+(e.nodeName==='A'?'link':e.nodeName==='INPUT'||e.nodeName==='TEXTAREA'?'field':'?'+e.nodeName+'.'+e.className+' '+e.textContent.slice(0,20))}"""
LIST="()=>{const r0=%s,o=r0.getElementById('over'),r=o.firstElementChild?o:r0,seen={},K=%s;return [...r.querySelectorAll('[data-do],[data-tab],[data-story],[data-open],[data-thread],[data-list],[data-high],[data-tag],[data-rel],[data-begin],[data-react],[data-copy],[data-note],[data-user],button,a[href],input,textarea')].filter(e=>{const q=e.getBoundingClientRect();if(!q.width||!q.height||e.closest('[hidden]')||getComputedStyle(e).visibility==='hidden')return false;const k=K(e);if(seen[k])return false;return seen[k]=1}).map(K)}"%(S,KEY)
HIT="k=>{const r=%s,K=%s;const o=r.getElementById('over');const all=[...(o.firstElementChild?o:r).querySelectorAll('[data-do],[data-tab],[data-story],[data-open],[data-thread],[data-list],[data-high],[data-tag],[data-rel],[data-begin],[data-react],[data-copy],[data-note],[data-user],button,a[href],input,textarea')].filter(e=>{const q=e.getBoundingClientRect();return q.width&&q.height&&!e.closest('[hidden]')&&getComputedStyle(e).visibility!=='hidden'&&K(e)===k});const e=all[0];if(!e)return null;const q0=e.getBoundingClientRect();if(q0.top<56||q0.bottom>innerHeight-80)e.scrollIntoView({block:'center'});const q=e.getBoundingClientRect(),x=q.x+Math.min(q.width/2,q.width-4),y=q.y+q.height/2;let h=r.elementFromPoint(x,y);const ok=h&&(e.contains(h)||h.contains(e)&&0);return [x,y,!!ok,h?h.nodeName+'.'+(h.className.baseVal??h.className)+(h.dataset?.do||''):'none',[q.width|0,q.height|0].join('x'),e.getAttribute('aria-label')||e.textContent.trim().slice(0,24)||e.placeholder||'']}"%(S,KEY)
SNAP="()=>{const r=%s;return [location.pathname+location.search,nx.shadowRoot.querySelector(`#app`).scrollTop|0,r.getElementById('over').innerHTML.replace(/width:[\\d.]+%%/g,''),[...r.querySelectorAll('section:not([hidden])')].map(s=>s.id+s.innerHTML.length).join(),r.getElementById('app').hidden,[...r.querySelectorAll('.toast')].map(x=>x.textContent).join(),old.clicks.length,document.querySelectorAll('.port7,.portal7,[data-nx-top]').length,document.activeElement.nodeName+(r.activeElement?.nodeName||''),r.querySelectorAll('.did,.on').length]}"%S
def opn(b,name):
    path=SCR[name]
    pg=start(b,'early','/')
    if path[0]=='/' and path!='/':pg.goto('https://www.instagram.com'+path);W(pg,2000)
    if path=='STORY':T(pg,"r.querySelector('#tray [data-story]')");W(pg,1500)
    if path=='MENU':B(pg,'menu');W(pg,400)
    if path=='POST':pg.goto('https://www.instagram.com/mara.klein/');W(pg,2000);T(pg,"r.querySelectorAll('#profile .grid button')[3]");W(pg,1500)
    return pg
bad=[]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
    for name in sys.argv[1:] or [k for k in SCR if k!='share']:
        pg=opn(b,name);keys=pg.evaluate(LIST);print('==',name,len(keys),'kinds',flush=True);fresh=True
        for k in keys:
            if not fresh:pg.context.close();pg=opn(b,name)
            pg.err.clear() if pg.err else 0
            q=pg.evaluate(HIT,k)
            if not q:print('   ?? gone',k);bad.append((name,k,'gone'));continue
            a=pg.evaluate(SNAP);c0=len(st(pg)['clicks']);W(pg,30);pg.mouse.click(q[0],q[1])
            try:
                W(pg,1300);z=pg.evaluate(SNAP)
            except Exception:
                try:pg.wait_for_function("document.querySelector('#nx')?.shadowRoot?.getElementById('over')",timeout=8000);W(pg,900);z=pg.evaluate(SNAP)
                except Exception as e:print('   XX no page after',k,pg.url);bad.append((name,k,'no page',pg.url));fresh=False;continue
            diff=[n for n,x,y in zip(['address','scroll','sheet','screen','old page','toast','engine','window','focus','state'],a,z) if x!=y]
            if 'screen' in diff and len(diff)==1 and name=='home':pass
            if diff==['scroll'] and not k.startswith('do=home'):diff=[]
            fresh=not diff
            size=[int(v) for v in q[4].split('x')]
            note=('' if q[2] else ' COVERED by '+q[3])+(' SMALL' if min(size)<28 else '')
            print('  ',('ok ' if diff and q[2] and not pg.err else '!! ')+k,'|',q[5].replace('\n',' '),'|',q[4]+note,'->',','.join(diff),z[0] if 'address' in diff else '',z[5],(pg.err[:1] if pg.err else ''),flush=True)
            if not diff or not q[2] or pg.err:bad.append((name,k,note,diff,pg.err[:1]))
        pg.context.close()
print('PROBLEMS',len(bad));[print('  ',x) for x in bad]
