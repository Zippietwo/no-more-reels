"""Loading ahead in Safari: python3 early.py UDID WDA. Do the next pictures come before you scroll there, are messages and profile ready before the tap?"""
import sys, time, traceback
from phone import Phone

p = Phone(sys.argv[1], sys.argv[2])
bad = 0


def ok(name, good, x):
    global bad
    bad += not good
    p.say('   ' + ('OK' if good else '!! WRONG'), name, x)


try:
    p.calibrate()
    p.open('/')
    p.wait("r&&r.querySelectorAll('#feed .post').length")
    time.sleep(8)
    s = p.js("""const c=[...r.querySelectorAll('#feed .post')].slice(0,15).map(x=>x.querySelector('.slide img'));
      return {path:location.pathname,there:c.filter(x=>x.complete&&x.naturalWidth).length,of:c.length,touched:old.touched||[],clicks:old.clicks,chats:__nxTest.db.threads.size,me:__nxTest.db.grids.has('ida.b'),
        videos:[...r.querySelectorAll('.slide video')].map(v=>v.readyState)}""")
    ok('next pictures are there without scrolling', s['of'] and s['there'] == s['of'], s)
    ok('messages and profile are ready, still on home, nothing pressed', s['path'] == '/' and s['chats'] and s['me'] and not s['clicks'], s['touched'])
    p.record('early')
    p.swipe(200, 650, 200, 200)
    p.swipe(200, 650, 200, 200)
    s = p.js("""return [...r.querySelectorAll('#feed .post')].filter(x=>{const q=x.querySelector('.pic').getBoundingClientRect();return q.bottom>0&&q.top<innerHeight}).map(x=>x.querySelector('.slide img').naturalWidth)""")
    ok('pictures on screen after scrolling', s and all(s), s)
    p.swipe(200, 300, 200, 420)
    p.tap("r.querySelector('#bar [data-do=chat]')", 1)
    s = p.js("return {path:location.pathname,rows:[...r.querySelectorAll('#inbox .row')].filter(x=>x.offsetParent).length}")
    ok('messages open', s['path'] == '/direct/inbox/' and s['rows'], s)
    p.shot('early-messages')
    p.cut()
except Exception as e:
    bad += 1
    p.say('!! broke off:', str(e)[:500])
    traceback.print_exc()
    p.shot('early-broken')
finally:
    p.close()
sys.exit(1 if bad else 0)
