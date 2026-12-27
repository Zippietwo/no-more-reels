"""A round through the interface in the simulator: python3 look.py UDID WDA. Pictures and log.txt end up in $OUT."""
import sys, traceback
from phone import Phone

p = Phone(sys.argv[1], sys.argv[2])
bad = 0


def part(name, steps):
    """One part failing must not cost the rest of the run."""
    global bad
    p.say('\n' + name)
    try:
        steps()
    except Exception as e:
        bad += 1
        p.say('   !! broke off:', str(e)[:500])
        traceback.print_exc()
        p.shot(name + '-broken')
        p.screens()


def home():
    p.open('/')
    p.wait("r&&r.querySelectorAll('#feed .post').length")
    p.shot('home')
    p.say(p.size(), p.js('return {agent:navigator.userAgent,videos:[...r.querySelectorAll("video")].map(v=>[v.readyState,v.paused])}'))


def scroll():
    p.record('scroll')
    p.swipe(200, 650, 200, 250)
    p.shot('scrolled-down')
    p.say('down', p.size())
    p.swipe(200, 650, 200, 250)
    p.swipe(200, 350, 200, 600)
    p.shot('scrolled-up')
    p.say('up', p.size())
    p.cut()


def pull():
    p.open('/')
    p.record('pull')
    p.swipe(200, 300, 200, 480, 500, 500)
    p.cut()
    p.shot('pulled')
    p.say(p.size())


def comments():
    p.open('/')
    p.wait("r&&r.querySelector('#feed [data-do=talk]')")
    p.js("r.querySelector('#feed [data-do=talk]').scrollIntoView({block:'center'});return 1")
    p.tap("r.querySelector('#feed [data-do=talk]')", 2.5)
    p.shot('comments')
    p.say(p.size())


def chat():
    p.open('/direct/inbox/')
    p.wait("r&&r.querySelector('#inbox [data-thread]')")
    p.shot('inbox')
    p.tap("r.querySelector('#inbox [data-thread]')", 2.5)
    p.shot('chat')
    p.say('keyboard closed', p.size())
    p.record('keyboard')
    p.tap("[...document.querySelectorAll('[contenteditable=true],textarea')].find(e=>e.getBoundingClientRect().width)", 2)
    p.shot('chat-keyboard')
    p.say('keyboard open', p.keyboard(), p.size())
    p.type('hello')
    p.shot('chat-typed')
    p.cut()
    p.say('typed', p.js('const a=document.activeElement;return a.value||a.textContent'), p.size())


def profile():
    p.open('/mara.klein/')
    p.shot('profile')
    p.say(p.size())


def story():
    p.open('/')
    p.wait("r&&r.querySelector('#tray [data-story]')")
    p.tap("r.querySelector('#tray [data-story]')", 2)
    p.shot('story')
    p.say(p.size())


try:
    p.calibrate()
    for f in (home, scroll, pull, comments, chat, profile, story):
        part(f.__name__, f)
finally:
    p.close()
sys.exit(1 if bad else 0)
