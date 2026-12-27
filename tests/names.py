"""Posts by several accounts: every name opens its own profile, "2 others" shows the list. Real taps in the middle of each name."""
from playwright.sync_api import sync_playwright
import nxtest9
from nxtest9 import start, S
def tap(pg, code, sel):
    q = pg.evaluate(f"""([c, s]) => {{ const r = {S}, app = r.querySelector('#app'), b = r.querySelector((c ? `#feed .post[data-code="${{c}}"] ` : '') + s); app.scrollTop += b.getBoundingClientRect().top - 300; const q = b.getBoundingClientRect(); return [q.x + q.width / 2, q.y + q.height / 2, b.textContent] }}""", [code, sel])
    pg.wait_for_timeout(500); q2 = pg.evaluate(f"([c, s]) => {{ const q = {S}.querySelector((c ? `#feed .post[data-code=\"${{c}}\"] ` : '') + s).getBoundingClientRect(); return [q.x + q.width / 2, q.y + q.height / 2] }}", [code, sel])
    pg.mouse.click(*q2); pg.wait_for_timeout(2500); return q[2].strip()
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    def go(say, code, *sels):
        pg = start(b); pg.evaluate('window.stay = 1'); hits = [tap(pg, code if i == 0 else '', s) for i, s in enumerate(sels)]
        print(f'{say:22}', hits, '->', pg.evaluate('location.pathname'), '' if pg.evaluate('window.stay') else 'PAGE RELOADED', pg.err or ''); return pg
    for code in ('C0003x', 'C0009x'):
        pg = start(b); print(code, pg.evaluate(f"{S}.querySelector('#feed .post[data-code={code}] .who > div').innerText.replace(/\\n/g, ' | ')"))
        pg.evaluate(f"{S}.querySelector('#feed .post[data-code={code}]').scrollIntoView()"); pg.wait_for_timeout(300); pg.screenshot(path=f'names_{code}.png')
    go('first of two', 'C0003x', '.who b[data-user]')
    pg = go('second of two', 'C0003x', '.who b[data-user] ~ b')
    pg.go_back(); pg.wait_for_timeout(1500); print('  back', pg.evaluate('location.pathname'))
    go('place and time', 'C0003x', '.who small')
    go('one of three', 'C0009x', '.who b[data-user]')
    pg = go('others', 'C0009x', '[data-do=authors]'); print('  list', pg.evaluate(f"[...{S}.querySelectorAll('.sheet .row b')].map(x => x.textContent)")); pg.screenshot(path='names_list.png')
    go('others, third account', 'C0009x', '[data-do=authors]', '.sheet .row:nth-child(3)')
    pg = start(b); pg.evaluate("history.pushState({}, '', '/berg.zeit/p/C0003x/'); go()"); pg.wait_for_timeout(2000); print('single post', pg.evaluate('location.pathname'), pg.evaluate(f"{S}.querySelector('#post .who > div')?.innerText"))
    if pg.evaluate(f"!!{S}.querySelector('#post .who b ~ b')"): tap(pg, '', '#post .who b ~ b'); print('  second name ->', pg.evaluate('location.pathname'), pg.err)
