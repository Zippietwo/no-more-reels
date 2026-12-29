# Taps that got lost or came too late (0.7.36): a like the old page doesn't hear, a chat tapped while the messages are just closing,
# a profile opened out of the middle of a chat, and something slow that must not pull you away any more.
# python3 lost.py [other version of the script]
import sys; ARG = sys.argv[1:]; sys.argv = ['x']
import nxtest9 as t
from nxtest9 import *
if ARG: t.src = t.nxtest.src = open(ARG[0]).read()
bad = 0
def say(name, ok, more=''):
    global bad; bad += not ok; print('OK   ' if ok else 'WRONG', name, more, flush=True)
DEAF = """n => { window.heard = 0; window.addEventListener('click', e => { const b = e.target.closest && e.target.closest('[data-act="Like"],[data-act="Unlike"]'); if (!b) return; heard++; if (heard <= n) e.stopImmediatePropagation(); }, true) }"""
CHAT = lambda k: f"r.querySelector('#inbox [data-thread=\"{k}\"]')"
born = lambda pg: pg.evaluate('performance.timeOrigin')
where = lambda pg: pg.evaluate('location.pathname')
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    # ---- the heart ----
    for deaf, want, presses in ((0, True, 1), (1, True, 2), (99, False, 2)):
        pg = start(b); W(pg, 1200); pg.evaluate(DEAF, deaf)
        code = pg.evaluate("__nxTest.db.feed.find(c => !__nxTest.db.media.get(c).liked)")
        Q(pg, f"r.querySelector('#feed .post[data-code=\"{code}\"] [data-do=like]').click()"); W(pg, 4200)
        got = pg.evaluate("c => [__nxTest.db.media.get(c).liked, heard]", code)
        say(f'like, the old page misses {deaf} presses', got == [want, presses], got); pg.context.close()
    # ---- a chat tapped when the address is already the one of Home, but the list is still on the screen ----
    pg = start(b, 'early'); W(pg, 1000); T(pg, "r.querySelector('[data-do=chat]')"); W(pg, 1800); was = born(pg)
    Q(pg, "(() => { const row = %s; const now = () => { if (window.late7 || location.pathname !== '/') return; window.late7 = '/'; row.click() }, push = history.pushState; history.pushState = function () { push.apply(this, arguments); now() }; addEventListener('popstate', now, true); r.querySelector('#bar [data-do=home], [data-do=home]').click() })()" % CHAT('70002'))
    for _ in range(18): W(pg, 500)
    say('a chat tapped too late leaves Home alone', pg.evaluate('window.late7') == '/' and born(pg) == was and where(pg) == '/', (pg.evaluate('window.late7'), where(pg), born(pg) == was)); pg.context.close()
    # ---- a chat the old page can't find, and Home right after it ----
    pg = start(b, 'early'); W(pg, 1000); T(pg, "r.querySelector('[data-do=chat]')"); W(pg, 1800); was = born(pg)
    pg.evaluate("document.querySelectorAll('[data-th]').forEach(e => e.remove())"); Q(pg, CHAT('70002') + ".click()"); W(pg, 600); Q(pg, "r.querySelector('[data-do=home]').click()")
    for _ in range(18): W(pg, 500)
    say('Home wins over a chat that is still being looked for', born(pg) == was and where(pg) == '/', (where(pg), born(pg) == was)); pg.context.close()
    # ---- out of the middle of a chat to a profile and back: by its link, or loaded anew because the chat has no link to that person ----
    def middle(ask=''):
        pg = start(b, 'early', '/direct/inbox/' + ask); W(pg, 800); T(pg, CHAT('70001')); W(pg, 2500)
        for _ in range(3): pg.mouse.move(200, 300); pg.mouse.wheel(0, -5000); W(pg, 1300)
        pg.mouse.wheel(0, 900); W(pg, 500); return pg, born(pg), at(pg)
    at = lambda pg: Q(pg, "(() => { const e = [...r.querySelectorAll('#thread .m')].find(e => e.getBoundingClientRect().top > 150); return [e && e.dataset.m, e && Math.round(e.getBoundingClientRect().top), r.querySelectorAll('#thread .m').length] })()")
    def face(pg): pg.mouse.click(*Q(pg, "(() => { const q = [...r.querySelectorAll('#thread .m [data-user]')].map(e => e.getBoundingClientRect()).find(q => q.top > 150 && q.top < 600); return [q.x + 9, q.y + 9] })()"))
    pg, was, x = middle(); face(pg); W(pg, 1500); there = where(pg); pg.go_back(); W(pg, 1800); y = at(pg)
    say('back from a profile: the chat is where it was', there.strip('/') == 'mara.klein' and born(pg) == was and x[0] == y[0] and abs(x[1] - y[1]) < 3 and x[2] == y[2], (there, x, y, pg.err)); pg.context.close()
    for how in ('back', 'touched meanwhile', 'another way'):
        pg, was, x = middle('?noFace=1'); face(pg); pg.wait_for_url('**/mara.klein/**', timeout=15000); W(pg, 1800); new = born(pg) != was
        if how == 'another way': pg.goto('https://www.instagram.com/direct/t/70001/')
        else: pg.go_back()
        W(pg, 900)
        if how == 'touched meanwhile': pg.mouse.move(200, 300); pg.mouse.wheel(0, -200)
        for _ in range(16):
            W(pg, 500); y = at(pg)
            if y[0] == x[0]: break
        W(pg, 1200); y = at(pg); same = x[0] == y[0] and abs(x[1] - y[1]) < 3
        say(f'profile loaded anew, {how}: ' + ('the chat is where it was' if how == 'back' else 'the chat stays alone'), new and same == (how == 'back'), (x, y, pg.err)); pg.context.close()
print('ALL RIGHT' if not bad else f'{bad} WRONG')
