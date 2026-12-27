"""The chat tapped quickly in real Safari: two taps at once, and steps back right after one another.
python3 fast.py UDID WDA [extra ms between taps, e.g. 0 300 700]"""
import sys, time, traceback
from phone import Phone

p = Phone(sys.argv[1], sys.argv[2])
bad = 0
I, C = '/direct/inbox/', '/direct/t/70001/'
LOOK = "return {path:location.pathname,view:window.__nxTest?__nxTest.route().view:'',same:!!window.__here,over:r.getElementById('over').innerHTML.length>0,mode:document.documentElement.dataset.nxMode,play:document.querySelectorAll('.play7').length,steps:history.length,zoom:Math.round(visualViewport.scale*100)/100,errors:window.__errors}"
M = lambda i, s: f"r.querySelector('#thread [data-m={i}] {s}')"
ROW, BACK, CLOSE = "r.querySelector('#inbox [data-thread=\"70001\"]')", "r.querySelector('#thread [data-do=back]')", "r.querySelector('.look .x')"


def ok(name, view, path):
    global bad
    q = p.js(LOOK)
    good = q['view'] == view and q['path'] == path and q['same'] and not q['over'] and q['mode'] == 'new' and q['play'] == (view == 'post') and q['zoom'] == 1
    bad += not good
    p.say('   ' + ('OK' if good else '!! WRONG'), name, '' if good else q)
    if not good:
        p.say('      ', ', '.join(p.js('return window.__t?__t.slice(-14):[]')))
    return good


def at(find):
    q = p.js(f'const e=({find});if(!e)return null;const q=e.getBoundingClientRect();return [q.x+q.width/2,q.y+q.height/2]')
    if not q:
        raise RuntimeError('not there: ' + find)
    return q[0], q[1] + p.top


def twice(find):
    x, y = at(find)
    p.native('doubleTap', x=x, y=y)


def quick(*spots):
    """Taps the places one after the other, as fast as the driver can plus `gap`"""
    t = []
    for x, y in spots:
        if t:
            time.sleep(gap / 1000)
        t.append(time.time()); p.touch(x, y, 30)
    p.say('      between the taps', [round((b - a) * 1000) for a, b in zip(t, t[1:])], 'ms')


def show(i):
    p.js(f"r.querySelector('#thread [data-m={i}]').scrollIntoView({{block:'center'}});return 1"); time.sleep(.5)


def start():
    p.open('/'); p.wait("r&&r.querySelectorAll('#feed .post').length")
    # __late: how long after the finger the page hears of it
    p.js("window.__here=1;window.__late=[];addEventListener('pointerdown',e=>__late.push(Math.round(performance.now()-e.timeStamp)),true);r.addEventListener('pointerdown',e=>__late.push(Math.round(performance.now()-e.timeStamp)),true);return 1")
    # __t: the order of taps, clicks and changes of the screen
    p.js("""window.__t=[];const n=k=>e=>__t.push(k+(k==='end'&&e.defaultPrevented?' stopped':'')+' '+Math.round(e.timeStamp%1e5)+(Math.round(performance.now()-e.timeStamp)>40?' late':''));
        r.addEventListener('touchstart',n('start'),true);r.addEventListener('touchend',n('end'),true);r.addEventListener('click',n('click'),true);
        new MutationObserver(()=>__t.push('chat '+Math.round(performance.now()%1e5))).observe(r.getElementById('thread'),{attributes:true,attributeFilter:['hidden']});return 1""")


def zooms(rounds=8):
    """Messages, a chat and back tapped twice over and over: Safari zooms in only now and then."""
    home, chat = "r.querySelector('#bar [data-do=home]')", "r.querySelector('#bar [data-do=chat]')"
    for i in range(1, rounds + 1):
        for name, find, view, path in ('Messages', chat, 'inbox', I), ('chat', ROW, 'thread', C), ('back', BACK, 'inbox', I):
            twice(find); time.sleep(1.5)
            if not ok(f'{name} tapped twice, round {i}', view, path):
                p.shot(f'fast-zoomed-{i}-{name}'); start()
                break
        else:
            p.tap(home, 1)


def round_trip():
    twice("r.querySelector('#bar [data-do=chat]')"); time.sleep(2); ok('Messages tapped twice', 'inbox', I)
    twice(ROW); time.sleep(3); ok('chat tapped twice', 'thread', C)
    twice(BACK); time.sleep(2); ok('back tapped twice: the list, not further', 'inbox', I)
    a = at(ROW); quick(a); p.wait(f"location.pathname==='{C}'"); time.sleep(1.5)
    b = at(BACK); quick(b, a, b, a); time.sleep(3); ok('out, in, out, in', 'thread', C)
    show('x3'); p.tap(M('x3', 'button'), 1); x = at(CLOSE); twice(CLOSE); time.sleep(1.5); ok('photo, X tapped twice: still in the chat', 'thread', C)
    show('x3'); p.tap(M('x3', 'button'), 1); quick(x, b); time.sleep(2); ok('photo closed and straight back', 'inbox', I)
    quick(a); time.sleep(2.5); show('x20'); quick(at(M('x20', '.tile'))); time.sleep(2.5); ok('reel opens', 'post', C)
    twice("r.querySelector('#post [data-do=back]')"); time.sleep(3); ok('back tapped twice in the reel: the chat', 'thread', C)
    show('x20'); c = at(M('x20', '.tile')); quick(c, b); time.sleep(4.5); q = p.js(LOOK)
    ok('reel tapped, back before or after it opened', *(('inbox', I) if q['path'] == I else ('thread', C)))
    if q['path'] == C:
        quick(b); time.sleep(2); ok('   and out of the chat', 'inbox', I)
    p.say('      handled this long after the finger', p.js('return __late'), 'ms')
    p.tap("r.querySelector('#bar [data-do=home]')", 2); ok('Home still works', 'home', '/')


gap = 0
try:
    p.calibrate(); start(); p.tips()
    p.call('POST', '/appium/settings', {'settings': {'waitForIdleTimeout': 0, 'animationCoolOffTimeout': 0}})
    p.record('fast')
    try:
        zooms()
    except Exception as e:
        bad += 1; p.say('   !! broke off:', str(e)[:500]); p.shot('fast-broken-zooms'); start()
    for gap in [int(x) for x in sys.argv[3:]] or [0, 300, 700]:
        p.say('==', gap, 'ms extra between taps')
        try:
            round_trip()
        except Exception as e:      # the next speed still gets its turn
            bad += 1; p.say('   !! broke off:', str(e)[:500]); p.shot(f'fast-broken-{gap}'); start()
    p.cut(); p.shot('fast-end')
except Exception as e:
    bad += 1; p.say('   !! broke off:', str(e)[:500]); traceback.print_exc(); p.shot('fast-broken')
finally:
    p.close()
sys.exit(1 if bad else 0)
