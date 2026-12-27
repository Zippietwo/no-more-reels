"""Videos in full screen, going back by swiping, and the keyboard in a chat: python3 film.py UDID WDA"""
import sys, time, traceback
from phone import Phone

p = Phone(sys.argv[1], sys.argv[2])
bad = 0
LOOK = """const f=r.querySelector('.look .cell video'),a=r.querySelector('#feed .slide.playing video'),b=r.querySelector('.look');
return {full:!!b,box:b&&[b.getBoundingClientRect().top,b.getBoundingClientRect().height,innerHeight],runs:!!f&&!f.paused,at:f?+f.currentTime.toFixed(2):null,muted:f&&f.muted,feed:!!a&&!a.paused,view:__nxTest.route().view,path:location.pathname,errors:window.__errors||null}"""


def back():
    """Safari's own way back: its button. (A finger from the edge of the screen doesn't reach Safari in the simulator.)"""
    p.touch(53, 814)
    time.sleep(2)


def ok(name, good, x):
    global bad
    bad += not good
    p.say('   ' + ('OK' if good else '!! WRONG'), name, x)


def look():
    return p.js(LOOK)


def feed():
    p.open('/')
    p.wait("r&&r.querySelector('#feed .slide[data-video]')")
    p.js("const x=r.querySelector('#feed .slide[data-video]'),a=r.querySelector('#app');a.scrollTop+=x.getBoundingClientRect().top-150;return 1")
    time.sleep(1.5)
    ok('plays in the feed', look()['feed'], look())
    p.record('film')
    p.touch(200, 400); time.sleep(1.5)
    s = look(); ok('tap: full screen, plays', s['full'] and s['runs'] and s['at'] > 0, s); p.shot('full')
    p.touch(200, 400); time.sleep(.8)
    s = look(); ok('tap: paused', s['full'] and not s['runs'], s); p.shot('paused')
    p.touch(200, 400); time.sleep(.8)
    s = look(); ok('tap: goes on', s['runs'], s)
    p.tap("r.querySelector('.look .vol')", .8)
    s = look(); ok('sound on, still plays', s['runs'] and s['muted'] is False, s)
    p.tap("r.querySelector('.look .line')", .8)
    s = look(); ok('line: jumped, still open', s['full'], s)
    p.swipe(200, 300, 200, 560, 300); time.sleep(1.2)
    s = look(); ok('dragged down: closed, plays in the feed', not s['full'] and s['feed'], s); p.shot('closed')
    p.touch(200, 400); time.sleep(1.5)
    back()
    s = look(); ok('back: closed, still home', not s['full'] and s['path'] == '/', s); p.shot('swiped-back')
    p.cut()


def chat():
    p.open('/direct/inbox/')
    p.wait("r&&r.querySelector('#inbox [data-thread]')")
    p.tap("r.querySelector('#inbox [data-thread]')", 2.5)
    p.js("r.querySelector('[data-m=\"x1\"]').scrollIntoView({block:'center'});return 1"); time.sleep(.5)
    p.record('chat')
    p.tap("r.querySelector('[data-m=\"x1\"] .tile')", 2.5)
    s = look(); ok('reel of the chat', s['view'] == 'post', s)
    p.touch(200, 400); time.sleep(1.5)
    s = look(); ok('tap: full screen', s['full'] and s['runs'], s); p.shot('reel-full')
    back()
    s = look(); ok('back: the reel', not s['full'] and s['view'] == 'post', s)
    back()
    s = look(); ok('back: the chat', s['view'] == 'thread', s); p.shot('chat')
    p.cut()


WATCH = """window.__k=[];const z=()=>{const v=visualViewport,h=r.querySelector('#thread .top'),f=document.querySelector('[data-nx-field]'),e=r.getElementById('edge'),a=document.activeElement,q=x=>x?Math.round(x.getBoundingClientRect().top):null,
s=['inner',innerHeight,'vis',Math.round(v.height),Math.round(v.offsetTop),Math.round(v.pageTop),'scroll',Math.round(scrollY),'header',q(h),'thread',r.getElementById('thread').style.cssText.replace(/--field[^;]*;/,''),'field',q(f),f&&f.style.getPropertyValue('--nx-dy'),'edge',q(e),a.isContentEditable||a.nodeName==='TEXTAREA'?'writing':a.nodeName].join(' ');
if(s!==window.__ks){__ks=s;__k.push(Math.round(performance.now())+' '+s)}requestAnimationFrame(z)};z();
const b=HTMLElement.prototype.blur;HTMLElement.prototype.blur=function(){__k.push(Math.round(performance.now())+' BLUR '+(new Error).stack.split('\\n').slice(0,4).join(' < '));return b.call(this)};
for(const n of ['focusin','focusout','input','touchstart'])addEventListener(n,e=>__k.push(Math.round(performance.now())+' EVENT '+n+' '+(e.target.id||e.target.nodeName)),true);return 1"""


def keyboard():
    field = "[...document.querySelectorAll('[contenteditable=true],textarea')].find(e=>e.getBoundingClientRect().width)"
    p.open('/direct/inbox/')
    p.wait("r&&r.querySelector('#inbox [data-thread]')")
    p.tap("r.querySelector('#inbox [data-thread]')", 2.5)
    p.js(WATCH)

    def see(name):
        p.shot(name)
        for line in p.js('return __k.splice(0)'):
            p.say('      ', line)
        q = p.js("const h=r.querySelector('#thread .top').getBoundingClientRect(),v=visualViewport,f=document.querySelector('[data-nx-field]').getBoundingClientRect();return {header:Math.round(h.top-v.offsetTop),field:Math.round(f.bottom-v.offsetTop),room:Math.round(v.height)}")
        ok(name + ': header at the top, field at the lower edge', abs(q['header']) < 3 and -2 < q['room'] - q['field'] < 40, q)
    p.record('keyboard')
    for n in ('first', 'second', 'third'):
        p.tap(field, 2.5); see(n + '-open')
        p.type('h'); time.sleep(1.5); see(n + '-typed')
        p.js('document.activeElement.blur();return 1'); time.sleep(1.5); see(n + '-closed')
    p.cut()


try:
    p.calibrate()
    for f in (feed, chat, keyboard):
        p.say('\n' + f.__name__)
        try:
            f()
        except Exception as e:
            bad += 1
            p.say('   !! broke off:', str(e)[:500]); traceback.print_exc(); p.shot(f.__name__ + '-broken')
finally:
    p.close()
sys.exit(1 if bad else 0)
