"""The buttons of a post when the old page isn't ready: they come late, only once the post is on screen, or the old page already counts the post as liked.
python3 late.py [other script]   with a second script file: the same for that one, to compare"""
import sys, os
from playwright.sync_api import sync_playwright
import nxtest9 as t
from nxtest9 import start, tap, S
if len(sys.argv) > 1: t.src = t.nxtest.src = open(sys.argv[1]).read()
# Takes the buttons out of every post the old page builds, and puts them back later
LATE = """([ms, seen]) => { window.lateOff && lateOff(); const out = new Map();
 const strip = a => { if (a.nodeName !== 'ARTICLE' || out.has(a)) return; const l = [...a.querySelectorAll('[data-act],[data-likers]')].map(b => { const c = document.createComment(''); b.replaceWith(c); return [c, b]; }); out.set(a, 1);
  const back = () => l.forEach(([c, b]) => c.replaceWith(b));
  if (!seen) return setTimeout(back, ms);
  const n = setInterval(() => { if (!a.isConnected) return clearInterval(n); const r = a.getBoundingClientRect(); if (r.top < innerHeight * .6 && r.bottom > innerHeight * .2) { clearInterval(n); setTimeout(back, ms); } }, 30); };
 const o = new MutationObserver(l => l.forEach(m => m.addedNodes.forEach(strip))); o.observe(document.getElementById('list'), { childList: true }); window.lateOff = () => o.disconnect(); }"""
# Like the real page: after a jump it takes a while until the posts there are built, and another jump starts that anew
SLOW = "ms => { const real = render; let t = 0; window.render = () => { clearTimeout(t); t = setTimeout(real, ms) } }"
def fresh(b, late=None):
    pg = start(b)
    for _ in range(14): pg.evaluate(f"{S}.querySelector('#app').scrollTop += 500"); pg.wait_for_timeout(120)
    pg.wait_for_timeout(1500)
    if isinstance(late, int): pg.evaluate(SLOW, late)
    elif late: pg.evaluate(LATE, late)
    return pg
def state(pg, code): return pg.evaluate("c => { const m = __nxTest.db.media.get(c); return { liked: m.liked, likes: m.likes, saved: m.saved, reposted: !!m.reposted } }", code)
def press(pg, code, do): pg.evaluate(f"([c, d]) => {S}.querySelector(`#feed .post[data-code=\"${{c}}\"] [data-do=${{d}}]`).click()", [code, do])
def error(pg): return pg.evaluate(f"!document.querySelector('#nx') ? 'PAGE RELOADED' : [...{S}.querySelectorAll('.toast')].map(t => t.textContent).join(' / ')")
NAMES = sys.argv[2:]
if __name__ == '__main__':
  with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    for name, late in (('ready', None), ('built after 600', 600), ('400 ms late', [400, False]), ('1200 ms late', [1200, False]), ('only on screen', [200, True])):
        if NAMES and not any(n in name for n in NAMES): continue
        for do in ('like', 'save', 'repost', 'likers', 'talk', 'share', 'postmenu'):
            pg = fresh(b, late); code = pg.evaluate("__nxTest.db.feed.slice(8).find(c => !__nxTest.db.media.get(c).liked)"); was = state(pg, code); pg.evaluate('old.clicks.length = 0')
            press(pg, code, do); says = ''
            for _ in range(16): pg.wait_for_timeout(250); says = says or error(pg)
            print(f'{name:15} {do:9}', was, '->', state(pg, code), '|', pg.evaluate("old.clicks.join('; ')"), '|', says, '|', pg.evaluate('location.pathname'), pg.err or ''); pg.context.close()
    # Liked on the old page, but the new one doesn't know
    pg = fresh(b); code = pg.evaluate("__nxTest.db.feed.slice(8).find(c => !__nxTest.db.media.get(c).liked)")
    press(pg, code, 'like'); pg.wait_for_timeout(2500); pg.evaluate("c => { const m = __nxTest.db.media.get(c); m.liked = false; m.likes-- }", code); pg.evaluate('old.clicks.length = 0')
    was = state(pg, code); press(pg, code, 'like'); pg.wait_for_timeout(2500); print('already liked  ', was, '->', state(pg, code), '|', pg.evaluate("old.clicks.join('; ')"), '|', error(pg))
    # Unlike, and a button that does nothing
    press(pg, code, 'like'); pg.wait_for_timeout(2500); print('unlike         ', state(pg, code), '|', pg.evaluate("old.clicks.join('; ')"), '|', error(pg))
    pg.evaluate('window.deadLike = 1'); press(pg, code, 'like'); pg.wait_for_timeout(4500); print('dead button    ', state(pg, code), '|', error(pg))
