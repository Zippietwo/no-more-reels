"""Safari's "Open in the ... app" popup, made real by the stand-in app: python3 banner.py UDID WDA

While the popup shows, the page is about 46 points less high. That is how it is noticed here, also when it only flashes."""
import sys, time, traceback
from phone import Phone, OUT

p = Phone(sys.argv[1], sys.argv[2])
bad = 0
# Every height the page had since it was loaded, and when
HEIGHTS = "return {now:innerHeight,address:location.pathname+location.search+location.hash,heights:window.__heights,errors:window.__errors}"


def ok(name, want=False):
    """want: should the popup be there?"""
    global bad
    x = p.js(HEIGHTS)
    p.use('NATIVE_APP')
    seen = 'Open in the' in p.call('GET', '/source')
    good = seen == want
    bad += not good
    p.say('   ' + ('OK' if good else '!! WRONG'), name, 'popup:', seen, x)
    p.shot(name.replace(' ', '-'))


def without():
    """Proof that the popup really exists here: a page without the interface."""
    p.open('/__banner', 2)
    ok('page without the interface', True)


def fresh():
    p.record('fresh')
    p.open('/', 5)
    p.cut()
    ok('home opened without the ending')
    p.open('/#weblink', 4)
    ok('home opened with the ending')


def top():
    """What the recordings from the phone showed: fling back to the very top, and pull there."""
    p.open('/direct/inbox/', 4)
    p.record('top')
    for _ in range(2):
        p.swipe(200, 650, 200, 250, 150)
        p.swipe(200, 250, 200, 700, 100)
    p.swipe(200, 250, 200, 330, 300)
    time.sleep(1)
    p.cut()
    ok('messages after flinging to the top')
    p.touch(60, 25)   # the clock: Safari's own way to the top
    time.sleep(1.5)
    ok('after a tap on the clock')


def around():
    for do in ('home', 'search', 'chat', 'me'):
        p.tap(f"r.querySelector('#bar [data-do={do}]')", 2)
        ok('button ' + do)
    for i in (1, 2):
        p.js('history.back();return 1')
        time.sleep(1.5)
        ok(f'back {i}')
    p.js('location.reload();return 1')
    time.sleep(4)
    ok('reloaded')
    p.open('/mara.klein/', 4)
    ok('profile opened from outside')


try:
    p.calibrate()
    for f in (without, fresh, top, around):
        p.say('\n' + f.__name__)
        try:
            f()
        except Exception as e:
            bad += 1
            p.say('   !! broke off:', str(e)[:500])
            traceback.print_exc()
            p.shot(f.__name__ + '-broken')
finally:
    p.close()
sys.exit(1 if bad else 0)
