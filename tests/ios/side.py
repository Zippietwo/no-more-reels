"""Swiping back from anywhere, in real Safari: started at the very edge (Safari's own swipe) and further inside, always exactly one step.
python3 side.py UDID WDA"""
import sys, time, traceback
from phone import Phone

p = Phone(sys.argv[1], sys.argv[2])
bad = 0
I, C = '/direct/inbox/', '/direct/t/70001/'
LOOK = "if(!r)return {path:location.pathname,view:'NOT OUR PAGE'};const s=[...r.querySelectorAll('section,.look')].filter(e=>/translateX\\([1-9]/.test(e.style.transform)).length;return {path:location.pathname,view:__nxTest.route().view,same:!!window.__here,over:r.getElementById('over').innerHTML.length>0,aside:s,pops:window.__pops,errors:window.__errors}"
ROW = "r.querySelector('#inbox [data-thread=\"70001\"]')"
TILE = "r.querySelector('#thread [data-m=x1] .tile')"


def ok(name, view, path, pops=None):
    global bad
    q = p.js(LOOK)
    if 'same' not in q:
        raise RuntimeError(f'{name}: went back too far, to ' + q['path'])
    good = q['view'] == view and q['path'] == path and q['same'] and not q['over'] and not q['aside'] and (pops is None or q['pops'] == pops)
    bad += not good
    p.say('   ' + ('OK' if good else '!! WRONG'), name, q)
    if not good:
        p.say('       what the page saw of the finger:', p.js('return window.__seen'))
    return good


def mark():
    p.js("if(!window.__here){window.__here=1;addEventListener('popstate',()=>window.__pops++,true);for(const n of ['touchstart','touchmove','touchend','touchcancel'])addEventListener(n,e=>window.__seen.push(n.slice(5)+' '+Math.round((e.touches[0]||e.changedTouches[0]||{}).clientX)),{passive:true,capture:true})}window.__pops=0;window.__seen=[];return 1")


def chat():
    if p.js('return location.pathname') != C:
        p.wait(ROW)
        p.tap(ROW, 1)
        # Swiping before the chat is there would leave the list instead
        if not p.wait(f"location.pathname==='{C}'&&__nxTest.route().view==='thread'&&r.querySelector('#thread .m')"):
            raise RuntimeError('the chat did not open: ' + str(p.js('return location.pathname')))
        time.sleep(1)
    mark()


try:
    p.calibrate()
    p.open(I, 5)
    mark()
    p.say('CHAT, one step each')
    # Near the edge Safari and the app both want the finger: often, to find a rare miss
    for x in 1, 8, 16, 24, 40, 100, 200, 4, 8, 12, 8, 16, 8, 20, 8:
        chat()
        p.swipe(x, 400, x + 180, 406, 250)
        time.sleep(1.8)
        ok(f'started at {x}', 'inbox', I, 1)
        p.say('       ', ' '.join(p.js('return [__seen[0],__seen.length,__seen.at(-1)].map(String)')))
    chat()
    p.swipe(150, 400, 215, 402, 90)
    time.sleep(1.5)
    ok('short and quick', 'inbox', I, 1)
    chat()
    p.swipe(120, 400, 300, 420, 1200)
    time.sleep(1.5)
    ok('slow', 'inbox', I, 1)
    chat()
    p.swipe(150, 400, 190, 402, 900)
    time.sleep(1)
    ok('too short: stays', 'thread', C, 0)
    y = p.js("return r.getElementById('thread').scrollTop")
    p.swipe(200, 300, 230, 600, 300)
    time.sleep(1.5)
    z = p.js("return r.getElementById('thread').scrollTop")
    bad += not z < y - 100
    p.say('   scrolls up' if z < y - 100 else '   !! does not scroll', y, z)
    ok('scrolling: stays', 'thread', C, 0)
    p.say('KEYBOARD OPEN')
    p.tap("document.querySelector('[data-nx-field] [contenteditable], [data-nx-field] textarea')", 2)
    p.say('   keyboard', p.keyboard())
    p.swipe(120, 300, 300, 304, 250)
    time.sleep(2)
    ok('back', 'inbox', I, 1)
    p.shot('after-keyboard')
    p.say('REEL FROM A CHAT')
    chat()
    p.js(f"{TILE}.scrollIntoView({{block:'center'}});return 1")
    time.sleep(1)
    p.tap(TILE, 1)
    p.wait("__nxTest.route().view==='post'&&r.querySelector('#post .slide')", 20)  # a slow Mac needs a while
    time.sleep(1)
    p.tap("r.querySelector('#post .slide')", 1.5)
    p.say('   full screen', p.js("return !!r.querySelector('.look')"))
    p.swipe(120, 400, 300, 404, 250)
    time.sleep(1.5)
    ok('full screen closes', 'post', C)
    p.swipe(120, 400, 300, 404, 250)
    time.sleep(2)
    ok('back in the chat', 'thread', C)
    p.say('ONTO ANOTHER PAGE, which Safari loads anew or brings back from its memory')
    p.open('/mara.klein/', 4)
    where = "return {path:location.pathname,view:__nxTest.route().view,born:Math.round(performance.timeOrigin%1e7),aside:[...r.querySelectorAll('*')].filter(e=>/translateX\\([1-9]/.test(e.style.transform)||e.classList.contains('aside')).map(e=>e.nodeName+'#'+e.id+' '+e.style.transform),x:[...r.querySelectorAll('section:not([hidden])')].map(e=>[e.id,Math.round(e.getBoundingClientRect().left)])}"
    p.say('   before', p.js(where))
    p.swipe(120, 400, 300, 404, 250)
    for i in range(4):
        time.sleep(1.2)
        q = p.js(where)
        p.say('   back', q)
    bad += bool(q['aside']) or q['x'][0][1] != 0
    p.shot('other-page')
    p.js('history.forward();return 1')
    for i in range(3):
        time.sleep(1)
        q = p.js(where)
        p.say('   forward', q)
    bad += bool(q['aside']) or q['x'][0][1] != 0
    p.shot('forward')
    p.say('POST OF A PROFILE')
    p.open('/mara.klein/', 4)
    p.js('window.__here=0;return 1')
    mark()
    for i in 0, 1, 2:
        p.tap(f"r.querySelectorAll('#profile .grid button')[{i}]", 2)
        n = p.js("const e=r.querySelector('#post .slides');return e?e.children.length:0")
        p.js('window.__pops=0;return 1')
        p.swipe(120, 400, 300, 404, 250)
        time.sleep(2)
        ok(f'back from a post with {n} pictures', 'profile', '/mara.klein/', 1)
        if p.js("return location.pathname!=='/mara.klein/'"):
            p.js('history.back();return 1')
            time.sleep(1.5)
except Exception:
    bad += 1
    p.say('!! stopped', traceback.format_exc())
    p.shot('stopped')
p.close()
sys.exit(bool(bad))
