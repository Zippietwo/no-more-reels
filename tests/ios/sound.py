"""The kept speaker choice in real Safari, which allows sound only after a touch: does the first tap bring it back, and do the videos go on. python3 sound.py UDID WDA"""
import sys, time, traceback
from phone import Phone

p = Phone(sys.argv[1], sys.argv[2])
bad = 0
VOL = "[...r.querySelectorAll('video')].find(v=>!v.paused).closest('.post').querySelector('.vol')"
LOOK = "const on=[...r.querySelectorAll('video')].filter(v=>!v.paused),v=on[0],b=r.querySelector('.story [data-do=talevol],.look .vol')||(v&&v.closest('.post').querySelector('.vol'));return {playing:on.length,at:v?v.currentTime:-1,muted:v&&v.muted,icon:b&&(b.innerHTML.includes('m16 10 4 4')?'mute':'sound'),kept:localStorage.getItem('nx-sound'),errors:window.__errors}"


NOW = "[...r.querySelectorAll('video')].find(v=>!v.paused)"


def ok(name, muted, kept):
    """One video plays, its time really moves on, and sound, sign and memory are right"""
    global bad
    a = p.js(LOOK); time.sleep(.6); q = p.js(LOOK)
    good = q['playing'] == 1 and q['at'] != a['at'] and q['muted'] in ([True, False] if muted is None else [muted]) and q['icon'] == ('mute' if q['muted'] else 'sound') and q['kept'] == kept
    bad += not good
    p.say('   ' + ('OK' if good else '!! WRONG'), name, q)


def to(n):
    p.js(f"const a=r.querySelector('#app'),x=r.querySelectorAll('#feed .slide[data-video]')[{n}];a.scrollTop+=x.getBoundingClientRect().top-150;return 1"); time.sleep(1.5)


def story(name, muted, kept):
    p.js("r.querySelector('#app').scrollTop=0;return 1"); time.sleep(.6)
    p.tap("r.querySelectorAll('#tray [data-story]')[1]", 1.5); p.wait("r.querySelector('.story video')", 9)
    p.js("r.querySelector('.story video').loop=true;return 1")           # three seconds are too short for a slow Mac
    runs("r.querySelector('.story video')"); ok(name, muted, kept)


def runs(find):
    """Waits until the video moves on. A slow Mac may need long to load it, which is not what this looks at, but it is written down"""
    t, look = time.time(), f"const v={find};return v?{{paused:v.paused,at:v.currentTime,ready:v.readyState,network:v.networkState,error:v.error&&v.error.message}}:null"
    q = p.js(look)
    while time.time() - t < 40 and not (q and q['at'] > .1):
        time.sleep(.3); q = p.js(look)
    if time.time() - t > 3:
        p.say(f'      slow: moved after {time.time() - t:.0f} s', q, p.js("return performance.getEntriesByType('resource').filter(e=>e.duration>1500).slice(-6).map(e=>[e.name.slice(-40),Math.round(e.startTime),Math.round(e.requestStart-e.startTime),Math.round(e.duration)].join(' '))"))


def anew():
    p.open('/'); p.wait("r&&r.querySelectorAll('#feed .post').length"); p.swipe(200, 600, 200, 350); time.sleep(1); to(0); runs("r.querySelector('#feed .slide video')&&[...r.querySelectorAll('#feed video')].find(v=>!v.paused)")


try:
    try:
        p.calibrate()
    except RuntimeError:                       # the tip of a new Safari may already be in the way
        p.tips(); p.calibrate()
    p.open('/'); p.tips()
    p.js("localStorage.setItem('nx-sound','on');return 1"); anew(); story('story video: sound', False, 'on')
    p.tap("r.querySelector('.story [data-do=talevol]')", .1); ok('speaker in the story: off, kept', True, 'off')
    anew(); story('story video without sound, to compare', True, 'off')
    p.js("localStorage.removeItem('nx-sound');return 1")
    anew(); ok('first visit: silent', True, None)
    p.tap(VOL, 1); ok('speaker: sound, kept', False, 'on')
    anew(); ok('opened anew, only swiped: the sign tells the truth', None, 'on')
    p.tap(VOL, 1); ok('first tap is the speaker: sound', False, 'on')
    to(1); runs(NOW); ok('the next video has sound too', False, 'on')
    to(2); runs(NOW); ok('and the one after', False, 'on')
    anew(); p.tap("r.querySelector('#feed .slide.playing')", 1.5); ok('first tap opens full screen: sound', False, 'on')
    p.tap("r.querySelector('.look .x')", 1.5); ok('closed: goes on with sound', False, 'on')
    anew(); p.tap(VOL, 1); p.tap(VOL, 1); ok('speaker twice: off, kept', True, 'off')
except Exception:
    bad += 1; p.say('!!', traceback.format_exc()); p.shot('broken')
finally:
    p.close()
sys.exit(bool(bad))
