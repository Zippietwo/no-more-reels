"""Back to Home from a chat in real Safari, when the page had to be loaded in between. python3 home.py UDID WDA [old [commit]]
With `old`, first the same with the script that is in main, to compare (wrong lines don't count there)."""
import os, subprocess, sys, time, traceback
from phone import Phone

APP = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'no-more-reels.user.js')
p = Phone(sys.argv[1], sys.argv[2])
bad = 0
ROW, BACK = "r.querySelector('#inbox [data-thread=\"70001\"]')", "r.querySelector('#thread [data-do=back]')"
BAR = lambda d: f"r.querySelector('#bar [data-do={d}]')"
LOOK = """return {path:location.pathname,view:window.__nxTest?__nxTest.route().view:'',mode:document.documentElement.dataset.nxMode,posts:r.querySelectorAll('#feed .post').length,
old:document.getElementById('list')?'home':document.getElementById('ib')?'messages':document.getElementById('ms')?'chat':'other',same:!!window.__here,errors:window.__errors}"""


def ok(name, good, x=''):
    global bad
    bad += not good
    p.say('   ' + ('OK' if good else '!! WRONG'), name, x)


def chat():
    p.open('/'); p.wait("r&&r.querySelectorAll('#feed .post').length")
    p.tap(BAR('chat'), 2); p.wait(ROW, 40); p.tap(ROW, 2.5); p.wait("r.querySelector('#thread .m')", 40)


def home(name):
    p.tap(BAR('home'), 2); t = time.time()
    came = p.wait("r&&r.querySelector('#feed .post')", 14); time.sleep(1); q = p.js(LOOK)
    ok(name, came and q['view'] == 'home' and q['mode'] == 'new' and q['old'] == 'home', [f'{time.time() - t:.0f} s', q])


def go(tag):
    p.say('== loaded anew in a chat, the first posts fail')
    chat(); p.js("sessionStorage.fail7=1;location.reload();return 1"); time.sleep(4); p.wait("r&&r.querySelector('#thread .m')")
    p.tap(BACK, 2); home('Home has posts'); p.shot('home-fail' + tag)
    p.say('== a reel opens as a page of its own, back, back, Home')
    p.open('/__keep', 1); chat(); p.js("window.__here=1;window.deadCard=1;r.querySelector('#thread [data-m=x20]').scrollIntoView({block:'center'});return 1"); time.sleep(.6)
    p.tap("r.querySelector('#thread [data-m=x20] .tile')", 1); p.wait("location.pathname.includes('/reel/')", 20); time.sleep(3)
    p.tap("r.querySelector('#post [data-do=back]')", 3); p.wait("r&&r.querySelector('#thread .m')"); q = p.js(LOOK)
    p.say('      Safari', 'brought the chat back from its memory' if q['same'] else 'loaded the chat anew', q)
    p.tap(BACK, 2.5); q = p.js(LOOK); ok('the hidden page comes along to the messages', q['view'] == 'inbox' and q['old'] == 'messages', q)
    home('Home has posts'); p.shot('home-kept' + tag)


def safe(tag=''):
    global bad
    try:
        go(tag)
    except Exception as e:
        bad += 1; p.say('   !! broke off:', str(e)[:500]); traceback.print_exc(); p.shot('home-broken' + tag)


try:
    p.calibrate(); p.open('/'); p.tips()
    if 'old' in sys.argv[3:]:
        ref = (sys.argv[sys.argv.index('old') + 1:] or ['main'])[0]
        with open(APP, 'rb') as f:
            new = f.read()
        subprocess.run(['git', 'fetch', '-q', '--depth', '1', 'origin', ref], check=True)
        try:
            with open(APP, 'wb') as f:
                f.write(subprocess.run(['git', 'show', 'FETCH_HEAD:no-more-reels.user.js'], check=True, capture_output=True).stdout)
            p.say('#### the script before'); safe('-old')
        finally:
            with open(APP, 'wb') as f:
                f.write(new)
        bad = 0; p.say('#### this script')
    safe()
finally:
    p.close()
sys.exit(1 if bad else 0)
