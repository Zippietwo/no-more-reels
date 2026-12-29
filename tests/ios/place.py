"""A chat keeps its place when a profile had to be loaded anew, in real Safari. Tells whether Safari loaded the chat again or brought it back from its memory.
python3 place.py UDID WDA"""
import sys, time, traceback
from phone import Phone

p = Phone(sys.argv[1], sys.argv[2])
bad = 0
C = '/direct/t/70001/'
ROW = "r.querySelector('#inbox [data-thread=\"70001\"]')"
FACE = "[...r.querySelectorAll('#thread .m [data-user]')].find(e=>{const q=e.getBoundingClientRect();return q.top>160&&q.top<560})"
AT = "const e=r&&[...r.querySelectorAll('#thread .m')].find(e=>e.getBoundingClientRect().top>150);return [e&&e.dataset.m,e&&Math.round(e.getBoundingClientRect().top),r?r.querySelectorAll('#thread .m').length:0,location.pathname,performance.timeOrigin,(performance.getEntriesByType('navigation')[0]||{}).type]"

try:
    p.calibrate()
    for go in 'button', 'swipe', 'button':
        p.open('/direct/inbox/?noFace=1', 5)                # without the links on the small pictures
        p.wait(ROW)
        p.tap(ROW, 1)
        t = time.time()
        # On a slow Mac the first chat can take long. Pulling down in the list instead would load the page anew
        if not p.wait(f"location.pathname==='{C}'&&r.querySelector('#thread .m')", 45):
            raise RuntimeError('the chat did not open: ' + str(p.js("return [location.pathname,__nxTest.engine.entering,document.querySelectorAll('[data-th]').length,document.readyState,(window.__errors||[]).map(String)]")))
        p.say(f'   the chat took {time.time() - t:.0f} s')
        time.sleep(2)
        for _ in range(5):
            p.swipe(200, 300, 210, 620, 200)
            time.sleep(1.5)
        was = p.js(AT)
        p.tap(FACE, 1)
        p.wait("location.pathname.startsWith('/mara.klein')&&__nxTest.route().view==='profile'")
        time.sleep(3)
        there = p.js(AT)
        p.js('history.back()') if go == 'button' else p.swipe(150, 400, 330, 406, 250)
        p.wait(f"location.pathname==='{C}'&&r.querySelector('#thread .m')")
        now = None
        for _ in range(14):
            time.sleep(1)
            now = p.js(AT)
            if now[0] == was[0]:
                break
        time.sleep(1.5)
        now = p.js(AT)
        good = was[0] and there[4] != was[4] and now[0] == was[0] and abs(now[1] - was[1]) < 4
        bad += not good
        p.say('   ' + ('OK' if good else '!! WRONG'), go, 'before', was, 'profile', there[3:], 'after', now, '| from memory' if now[4] == was[4] else '| loaded again')
except Exception:
    bad += 1
    p.say('!! stopped', traceback.format_exc())
    p.shot('stopped')
p.say('ALL RIGHT' if not bad else f'{bad} WRONG')
p.close()
sys.exit(bool(bad))
