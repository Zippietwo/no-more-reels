"""Safari's address bar: shrinks with the first swipe and stays small, and the keyboard afterwards: python3 small.py UDID WDA [quick top short feed chat comments large]"""
import sys, time, traceback
from phone import Phone

p = Phone(sys.argv[1], sys.argv[2])
bad = 0
WATCH = """window.__k=[];const z=()=>{const a=r.getElementById('app'),x=[...r.querySelectorAll('#feed .post')].find(e=>e.getBoundingClientRect().bottom>200),b=r.getElementById('bar').getBoundingClientRect(),h=r.querySelector('#home .top');
const s=[innerHeight,a.classList.contains('long')?'long':'box',Math.round(scrollY),Math.round(a.scrollTop),'post',x&&x.dataset.code,x&&Math.round(x.getBoundingClientRect().top),'header',Math.round(h.getBoundingClientRect().top),'bar',Math.round(b.top)].join(' ');
if(s!==window.__ks){__ks=s;__k.push(Math.round(performance.now())+' '+s)}requestAnimationFrame(z)};z();return 1"""


def ok(name, good, x=''):
    global bad
    bad += not good
    p.say('   ' + ('OK' if good else '!! WRONG'), name, x)


def now(wait=1.2):
    time.sleep(wait)
    return p.js("const a=r.getElementById('app'),b=r.getElementById('bar').getBoundingClientRect();return {small:innerHeight>730,inner:innerHeight,long:a.classList.contains('long'),page:Math.round(scrollY),box:Math.round(a.scrollTop),bar:Math.round(b.bottom),view:__nxTest.route().view,errors:window.__errors}")


def quick():
    """Impatient fingers: down and up again before the page has come to rest"""
    down, up, little = (650, 350), (300, 600), (300, 420)   # a longer pull at the top would refresh
    for name, gap, ways in (('one-swipe', 0, (down,)), ('down-up', 0, (down, up, little)), ('down-up-300', 300, (down, up, little)), ('down-up-600', 600, (down, up, little)),
                            ('down-down-up', 0, (down, down, up, down, up)), ('down-wait-up', 500, (down, up, down, little))):
        p.open('/')
        p.wait("r&&r.querySelectorAll('#feed .post').length"); time.sleep(1)
        p.js(WATCH); p.js(FINGERS)
        p.record(name); t = p.js('return Math.round(performance.now())'); a = time.time()
        p.flicks(*ways, gap=gap); p.say('   started at', t, 'took', round(time.time() - a, 2)); s = now(3.5); p.cut(); p.shot(name)
        log = p.js('return __k'); inner = [int(x.split()[1]) for x in log if ' touch' not in x]
        first = next((i for i, x in enumerate(inner) if x > 748), -1)
        ok(name + ': small after the first swipe and never large again, header in place', first > 0 and all(still(x) for x in log if ' touch' not in x) and min(inner[first:]) > 744 and s['small'] and not s['long'], s)
        say(log)


FINGERS = "for(const n of ['touchstart','touchend'])addEventListener(n,e=>__k.push(Math.round(performance.now())+' '+n),{capture:true,passive:true});return 1"


def still(x):
    """Is the header at the top? It may bounce with the list, and for one reading the page still counts from its old place (not on the screen)"""
    q = x.split(); head, page, box = int(q[q.index('header') + 1]), int(q[3]), int(q[4])
    return head == 0 or box < 0 or page + head == 1


def say(log):
    p.say(*['\n        ' + x.replace('post ', '').replace('header', 'h').replace('bar', 'b') for i, x in enumerate(log) if ' touch' in x or i % 5 == 0])


def top():
    """With the large bar all the way up, slowly and with a fling: nothing may jump once the top is reached"""
    for name, ms in (('slow', 700), ('fling', 110)):
        p.open('/'); p.wait("r&&r.querySelectorAll('#feed .post').length"); time.sleep(1)
        p.swipe(200, 650, 200, 350); now(1.6)
        p.touch(200, 832); time.sleep(1.5); p.touch(200, 300); s = now(2); p.say('   bar tapped', s)
        p.shot('top-' + name); p.js(WATCH); p.js(FINGERS); p.record('top-' + name)
        for _ in range(7):
            y = p.js('return Math.round(scrollY)')
            if y <= 2:                                          # it rests at 1, on a slow Mac at 2
                break
            p.swipe(200, 300, 200, 640 if y > 400 else 420, ms); time.sleep(.3)   # a longer pull at the top would refresh
        s = now(2); p.cut()
        log = p.js('return __k'); y = [max(int(x.split()[3]), int(x.split()[4])) for x in log if ' touch' not in x]
        at = next((i for i, v in enumerate(y) if v <= 2), -1)
        ok(name + ': the top is reached and nothing jumps', at >= 0 and max(y[at:]) <= 2, [s, max(y[at:])]); say(log)


def short():
    """The list of chats is hardly longer than the screen"""
    p.open('/direct/inbox/'); p.wait("r&&r.querySelector('#inbox [data-thread]')"); time.sleep(1)
    s = now(); ok('list of chats, large', not s['small'] and s['long'], s)
    p.js(WATCH); p.record('short'); p.swipe(200, 650, 200, 350); s = now(1.6); p.cut(); p.shot('short')
    ok('one swipe: small', s['small'] and not s['long'] and s['page'] == 1, s); say(p.js('return __k'))


def feed():
    p.open('/')
    p.wait("r&&r.querySelectorAll('#feed .post').length")
    s = now(); ok('starts large, the page is long', not s['small'] and s['long'], s)
    p.js(WATCH)
    p.record('first-swipe')
    p.swipe(200, 650, 200, 350); p.wait("!r.getElementById('app').classList.contains('long')", 8); s = now(.5); ok('first swipe: small, the box takes over', s['small'] and not s['long'] and s['page'] == 1, s)
    p.shot('after-first-swipe')
    p.swipe(200, 650, 200, 350); s = now(); ok('down: stays small', s['small'], s)
    p.swipe(200, 300, 200, 600); s = now(); ok('up: stays small', s['small'], s)
    p.cut()
    log = p.js('return __k'); at = next((i for i, x in enumerate(log) if ' box ' in x), 0)
    p.say('   the box takes over:', *['\n        ' + x for x in log[max(0, at - 6):at + 4]])
    for _ in range(9):
        if now(.6)['box'] == 0:
            break
        p.swipe(200, 300, 200, 520, 250)
    s = now(); ok('up to the top: stays small', s['small'] and s['box'] == 0, s); p.shot('top')
    p.swipe(200, 300, 200, 380); s = now(); ok('short pull: stays small', s['small'], s)
    p.tap("r.querySelector('#bar [data-do=search]')"); s = now(); ok('search', s['small'], s)
    p.tap("r.querySelector('#bar [data-do=chat]')"); s = now(); ok('messages', s['small'], s); p.shot('messages')
    p.tap("r.querySelector('#bar [data-do=me]')"); s = now(); ok('profile', s['small'], s)
    p.tap("r.querySelector('#bar [data-do=home]')"); s = now(); ok('home', s['small'], s)


def film():
    p.js("const x=r.querySelector('#feed .slide[data-video]'),a=r.querySelector('#app');a.scrollTop+=x.getBoundingClientRect().top-150;return 1"); time.sleep(1.5)
    p.touch(200, 400); s = now(1.5); ok('full screen', s['small'] and p.js("return !!r.querySelector('.look')"), s); p.shot('full')
    p.swipe(200, 300, 200, 560); s = now(); ok('closed', s['small'], s)
    p.js("[...r.querySelectorAll('#feed .post')].find(e=>e.getBoundingClientRect().bottom>200).querySelector('[data-do=talk]').click();return 1"); s = now(2); ok('comments', s['small'], s); p.shot('comments')
    p.js("r.querySelector('.sheet [data-do=back]').click();return 1"); s = now(); ok('comments closed', s['small'], s)


def click(find, wait=2):
    p.js(f'({find}).click();return 1'); time.sleep(wait)


FIELD = "[...document.querySelectorAll('[contenteditable=true],textarea')].find(e=>e.getBoundingClientRect().width)"


def field(name):
    q = p.js("const h=r.querySelector('#thread .top'),f=document.querySelector('[data-nx-field]').getBoundingClientRect(),t=r.getElementById('tall').getBoundingClientRect().top,v=visualViewport;return {header:h?Math.round(h.getBoundingClientRect().top-t-v.offsetTop):0,field:Math.round(f.bottom-t-v.offsetTop),room:Math.round(v.height),inner:innerHeight,scroll:Math.round(scrollY),shift:[Math.round(t),Math.round(v.offsetTop)]}")
    p.shot(name)
    ok(name + ': header at the top, field at the lower edge', abs(q['header']) < 3 and -2 < q['room'] - q['field'] < 40, q)


def write(name):
    for n in ('1', '2'):
        p.tap(FIELD, 2.5); field(name + '-open-' + n)
        p.type('h'); time.sleep(2); field(name + '-typed-' + n)
        p.js('document.activeElement.blur();return 1'); s = now(1.8); p.say('   keyboard closed', s); field(name + '-closed-' + n)


def chat():
    click("r.querySelector('#bar [data-do=chat]')")
    click("r.querySelector('#inbox [data-thread]')", 2.5); s = now(); ok('chat', s['small'] and s['view'] == 'thread', s)
    p.record('keyboard'); write('chat'); p.cut()
    click("r.querySelector('#thread [data-do=back]')"); s = now(); p.say('   list of chats', s)
    click("r.querySelector('#bar [data-do=home]')"); s = now(); p.say('   home', s)
    p.swipe(200, 650, 200, 350); s = now(1.6); ok('one more swipe: small', s['small'] and not s['long'], s)


def comments():
    click("[...r.querySelectorAll('#feed .post')].find(e=>e.getBoundingClientRect().bottom>200).querySelector('[data-do=talk]')", 2.5)
    write('comments')
    click("r.querySelector('.sheet [data-do=back]')"); s = now(); p.say('   closed', s)


def large():
    """Straight into a chat, with the large bar"""
    p.open('/direct/t/70001/'); p.wait("r&&r.querySelector('#thread .m')")
    p.say('   ', now()); write('large')


try:
    p.calibrate(); p.open('/'); p.tips()
    for f in [globals()[n] for n in sys.argv[3:]] or (quick, top, short, feed, chat, comments, large):
        p.say('\n' + f.__name__)
        try:
            f()
        except Exception as e:
            bad += 1
            p.say('   !! broke off:', str(e)[:500]); traceback.print_exc(); p.shot(f.__name__ + '-broken')
finally:
    p.close()
sys.exit(1 if bad else 0)
