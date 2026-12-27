import nxtest,mock2
from nxtest import *
mock2.mock.HTML=mock2.mock.HTML.replace('<head>','<head><meta name="apple-itunes-app" content="app-id=389801252">',1)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
    c=b.new_context(viewport={'width':402,'height':754});c.route('**/*',handler);pg=c.new_page();cdp=c.new_cdp_session(pg);cdp.send('Page.enable')
    cdp.send('Page.addScriptToEvaluateOnNewDocument',{'source':src,'worldName':'us'})
    pg.add_init_script("document.addEventListener('DOMContentLoaded',()=>{window.__m=document.querySelectorAll('meta[name=apple-itunes-app]').length})")
    pg.goto('https://www.instagram.com/');pg.wait_for_timeout(1500);print('in html','apple-itunes-app' in mock2.mock.HTML,'| when the page is ready:',pg.evaluate('__m'))
