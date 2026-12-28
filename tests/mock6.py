# Home like on the real page: posts come along only with a page that is loaded there. Import it after everything else that changes the page
import json,re
import mock4,mock5
M=mock5.mock2.mock;H=M.HTML
def R(a,b):
    global H
    assert a in H,a;H=H.replace(a,b,1)
# Like the real page: only a page loaded at / brings posts along. Everywhere else the first ones are asked for once Home opens, once only.
R("add(JSON.parse(emb.textContent).require[0][3][0].__bbox.result.data['%s']);"%M.F,"let asked7=emb.textContent.length>9;if(asked7)add(JSON.parse(emb.textContent).require[0][3][0].__bbox.result.data['%s']);else more=false"%M.F)
# feed7: how long that takes. fail7: how often it fails; the page then only says so and asks again when Home is opened the next time
R("function render(){","function render(){if(!asked7){asked7=true;const n=+sessionStorage.fail7||0;setTimeout(()=>{if(n){sessionStorage.fail7=n-1;asked7=false;if(list)list.outerHTML='<p>Something went wrong</p>';list=null;return}get('/graphql?feed=0').then(o=>{add(o.data['%s']);render()})},window.feed7||0)}"%M.F)
M.HTML=H
def handler(r):
    if '/graphql?feed=0' in r.request.url:return r.fulfill(json={'data':{M.F:{'edges':M.E_[:3],'page_info':{'has_next_page':True}}}})
    url=r.request.url.split('#')[0]
    if url!='https://www.instagram.com/' and '/graphql' not in url and 'cdninstagram' not in url:
        return r.fulfill(body=re.sub(r'(<script type="application/json" id=emb[^>]*>).*?</script>',r'\1{}</script>',M.HTML,flags=re.S),content_type='text/html',headers={'content-security-policy':"script-src 'self' blob: 'nonce-abc'"})
    return mock4.handler(r)
