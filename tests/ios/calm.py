"""Closing the comments and swiping on right away, in real Safari: the page must stay, the bar must stay small. python3 calm.py UDID WDA [old]
With `old`, first the same with the script of 0.7.16, to compare (wrong lines don't count there)."""
import os, subprocess, sys, time, traceback
from phone import Phone

APP = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'no-more-reels.user.js')
p = Phone(sys.argv[1], sys.argv[2])
bad, counts = 0, True
WATCH = """const k=window.__k=[];let was='';const z=()=>{if(k!==window.__k)return;const a=r.getElementById('app'),s=r.querySelector('.sheet'),f=document.querySelector('[data-nx-field]'),n=e=>e?Math.round(e.getBoundingClientRect().top):'-';
const x=[innerHeight,Math.round(scrollY),Math.round(a.scrollTop),n(s),n(f),n(r.querySelector('#home .top')),a.className].join(' ');if(x!==was){was=x;k.push(Math.round(performance.now())+' '+x)}requestAnimationFrame(z)};z();
if(!window.__f){__f=1;for(const n of ['touchstart','touchend'])addEventListener(n,()=>__k.push(Math.round(performance.now())+' '+n),{capture:true,passive:true})}return 1"""
HERE = "[...r.querySelectorAll('#feed .post')].find(e=>e.getBoundingClientRect().bottom>300&&e.querySelector('.acts').getBoundingClientRect().top<680)"


def ok(name, good, x):
    global bad
    bad += counts and not good
    p.say('   ' + ('OK' if good else '!! WRONG'), name, x)


def now():
    return p.js("return {inner:innerHeight,page:Math.round(scrollY),box:Math.round(r.getElementById('app').scrollTop),sheet:!!r.querySelector('.sheet'),long:r.getElementById('app').classList.contains('long'),path:location.pathname}")


def rows():
    return [[int(v) if v.lstrip('-').isdigit() else v for v in x.split()] for x in p.js('return __k') if ' touch' not in x]


def round_(name, act, wait=1.8):
    """Comments open, then `act`; the page may not move and Safari's bar may not grow"""
    if not p.js("return !!r.querySelector('.sheet')"):
        for _ in range(4):
            if p.js(f'return !!({HERE})'):
                break
            p.swipe(200, 600, 200, 450); time.sleep(1)
        p.js(WATCH); p.tap(HERE + ".querySelector('.acts [data-do=talk]')", 2)
        q = rows(); q = [x for x in q if x[4] != '-']; early = [x for x in q if x[4] != '-' and x[5] != '-' and x[4] - q[-1][4] > 3 and q[-1][5] != '-' and x[5] - q[-1][5] < x[4] - q[-1][4] - 3]
        ok(name + ': opened, page still, field not ahead of the comments', all(x[2] == 1 for x in q) and not early, early[:3])
    a = now(); p.js(WATCH); act(); time.sleep(wait); c = now(); q = rows()
    ok(name + ': page still, bar small', max(x[2] for x in q) == 1 and min(x[1] for x in q) >= a['inner'] - 3, [a, c, 'page', max(x[2] for x in q), 'height', min(x[1] for x in q)])
    if '!!' in name or max(x[2] for x in q) > 1 or name.startswith('close and swipe'):
        p.say(*['\n        ' + x for x in p.js('return __k')][:70])
    return a, c


def all_(tag):
    p.say('\ncomments' + tag)
    p.open('/'); p.wait("r&&r.querySelectorAll('#feed .post').length"); time.sleep(1)
    p.swipe(200, 650, 200, 350); time.sleep(2)
    p.say('   start', now()); p.record('calm' + tag)
    p.call('POST', '/appium/settings', {'settings': {'waitForIdleTimeout': 0, 'animationCoolOffTimeout': 0}})
    round_('dark area', lambda: p.swipe(200, 120, 200, 75, 120))
    round_('header', lambda: p.swipe(150, 180, 150, 90, 120))
    for i in range(3):
        a, c = round_(f'close and swipe {i + 1}', lambda: p.flicks((350, 640), (600, 400), ms=130), 2.5)
        ok('   closed, and the swipe moved the feed', not c['sheet'] and c['box'] > a['box'] + 20 and c['path'] == '/', c)
    a, c = round_('x', lambda: p.tap("r.querySelector('.sheet [aria-label=Close]')", .2)); ok('   closed', not c['sheet'], c)
    p.cut(); p.shot('calm-end' + tag)


def go(tag):
    try:
        all_(tag)
    except Exception as e:
        global bad
        bad += counts
        p.say('   !! broke off:', str(e)[:500]); traceback.print_exc(); p.shot('calm-broken')


try:
    p.calibrate()
    if 'old' in sys.argv[3:]:
        with open(APP, 'rb') as f:
            new = f.read()
        subprocess.run(['git', 'fetch', '-q', '--depth', '1', 'origin', '3e16ca120fb69db98eb1fbb0f559939f08ec4a94'], check=True)
        try:
            with open(APP, 'wb') as f:
                f.write(subprocess.run(['git', 'show', 'FETCH_HEAD:no-more-reels.user.js'], check=True, capture_output=True).stdout)
            counts = False
            go('-old')
        finally:
            with open(APP, 'wb') as f:
                f.write(new)
            counts = True
    go('')
finally:
    p.close()
sys.exit(1 if bad else 0)
