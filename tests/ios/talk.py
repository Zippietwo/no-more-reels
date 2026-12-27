"""Comments over a video in real Safari: it has to stop, keep its last frame and go on from there. python3 talk.py UDID WDA [old]
With `old`, first the same with the script that is in main, to compare (wrong lines don't count there)."""
import os, subprocess, sys, time, traceback
from phone import Phone

APP = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'no-more-reels.user.js')
p = Phone(sys.argv[1], sys.argv[2])
bad, counts = 0, True
SPY = """window.__v=[];window.__me=[...r.querySelectorAll('.slide video')].find(v=>!v.paused&&v.closest('section').offsetParent!==null);if(!__me)return null;
for(const n of ['play','pause','emptied','loadstart','seeking'])__me.addEventListener(n,()=>__v.push(Math.round(performance.now())+' '+n+' '+__me.currentTime.toFixed(2)));return __me.closest('[data-code]').dataset.code"""
LOOK = """const x=__me.closest('.slide');return {at:+__me.currentTime.toFixed(2),runs:!__me.paused,seen:+getComputedStyle(__me).opacity,code:x&&x.closest('[data-code]').dataset.code,sheet:!!r.querySelector('.sheet'),log:__v.splice(0),errors:window.__errors||null}"""
FIELD = "[...document.querySelectorAll('[contenteditable=true],textarea')].find(e=>e.getBoundingClientRect().width)"


def ok(name, good, x):
    global bad
    bad += counts and not good
    p.say('   ' + ('OK' if good else '!! WRONG'), name, x)


def still(s, at=None):
    """Stopped, with its frame visible, and at the same spot as before."""
    return not s['runs'] and s['seen'] == 1 and s['at'] > 0 and (at is None or s['at'] == at)


def round_(name, box, keyboard=False):
    code = p.js(SPY)
    if not code:
        return ok(name + ': a video plays', False, '')
    p.shot(name + '-before')
    p.tap(f"r.querySelector('{box} [data-code=\"{code}\"] .acts [data-do=talk]')", 1.5)
    s = p.js(LOOK); at = s['at']; ok(name + ': comments open, it stopped and its frame stays', s['sheet'] and still(s), s); p.shot(name + '-open')
    p.js("r.getElementById('over').style.opacity=0;return 1"); time.sleep(.3); p.shot(name + '-behind')   # the picture behind the comments
    p.js("r.getElementById('over').style.opacity='';return 1")
    if keyboard:
        p.tap(FIELD, 2)
        s = p.js(LOOK); ok(name + ': keyboard open, still the same frame', still(s, at), s); p.shot(name + '-keyboard')
        p.js('document.activeElement.blur();return 1'); time.sleep(1)
    p.tap("r.querySelector('.sheet [aria-label=Close]')", 1.5)
    # Safari reports the time up to 0.15 s late
    s = p.js(LOOK); on = [float(x.split()[-1]) for x in s['log'] if ' play ' in x]
    ok(name + ': closed, the same video goes on from there', not s['sheet'] and s['runs'] and s['seen'] == 1 and s['code'] == code and len(on) == 1 and -.1 < on[0] - at < .3 and not any(' emptied ' in x for x in s['log']), s); p.shot(name + '-closed')


def feed(tag):
    p.open('/')
    p.wait("r&&r.querySelector('#feed .slide[data-video]')")
    p.swipe(200, 600, 200, 350); time.sleep(1)
    p.js("const x=r.querySelector('#feed .slide[data-video]'),a=r.querySelector('#app');a.scrollTop+=x.getBoundingClientRect().top-150;return 1")
    time.sleep(1.5)
    p.record('feed' + tag); round_('feed' + tag, '#feed', True); p.cut()


def chat(tag):
    p.open('/direct/inbox/')
    p.wait("r&&r.querySelector('#inbox [data-thread]')")
    p.tap("r.querySelector('#inbox [data-thread]')", 2.5)
    p.js("r.querySelector('[data-m=\"x1\"]').scrollIntoView({block:'center'});return 1"); time.sleep(.5)
    p.tap("r.querySelector('[data-m=\"x1\"] .tile')", 2.5)
    round_('chat' + tag, '#post')


def both(tag):
    for f in (feed, chat):
        p.say('\n' + f.__name__ + tag)
        try:
            f(tag)
        except Exception as e:
            global bad
            bad += counts
            p.say('   !! broke off:', str(e)[:500]); traceback.print_exc(); p.shot(f.__name__ + '-broken')


try:
    p.calibrate()
    if 'old' in sys.argv[3:]:
        with open(APP, 'rb') as f:
            new = f.read()
        subprocess.run(['git', 'fetch', '-q', '--depth', '1', 'origin', 'main'], check=True)
        try:
            with open(APP, 'wb') as f:
                f.write(subprocess.run(['git', 'show', 'FETCH_HEAD:no-more-reels.user.js'], check=True, capture_output=True).stdout)
            counts = False
            both('-old')
        finally:
            with open(APP, 'wb') as f:
                f.write(new)
            counts = True
    both('')
finally:
    p.close()
sys.exit(1 if bad else 0)
