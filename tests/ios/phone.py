"""Drives Safari in Apple's iPhone simulator with real touches, through Appium. Only the standard library is needed.

All positions are points on the whole screen of the phone (402 x 874), status bar and Safari's own buttons included.
"""
import json, os, subprocess, time, urllib.error, urllib.request

APPIUM = os.environ.get('APPIUM', 'http://127.0.0.1:4723')
OUT = os.environ.get('OUT', 'out')
SITE = 'https://www.instagram.com'
ROOT = "const r=document.querySelector('#nx')?.shadowRoot;"


class Phone:
    def __init__(self, udid, wda):
        os.makedirs(OUT, exist_ok=True)
        self.udid, self.shots, self.top, self.film = udid, 0, 0, None
        self.log = open(os.path.join(OUT, 'log.txt'), 'a')
        caps = {
            'platformName': 'iOS', 'browserName': 'Safari', 'appium:automationName': 'XCUITest', 'appium:udid': udid,
            'appium:usePreinstalledWDA': True, 'appium:prebuiltWDAPath': wda, 'appium:noReset': True, 'appium:isHeadless': True,
            'appium:connectHardwareKeyboard': False, 'appium:forceSimulatorSoftwareKeyboardPresence': True,
            'appium:safariInitialUrl': SITE + '/__blank', 'appium:newCommandTimeout': 300,
            'appium:wdaLaunchTimeout': 240000, 'appium:webviewConnectTimeout': 60000,
        }
        for left in 1, 0:  # on a slow Mac Safari can miss the first try
            try:
                s = self.call('POST', '/session', {'capabilities': {'alwaysMatch': caps}}, at='', timeout=420)
                break
            except RuntimeError as e:
                if not left or 'connected web applications' not in str(e):
                    raise
                self.say('Safari did not answer, trying once more')
        self.id, self.where = s['sessionId'], None
        self.web = next(c for c in self.contexts() if c != 'NATIVE_APP')

    def call(self, method, path, body=None, at=None, timeout=120):
        url = APPIUM + (f'/session/{self.id}' if at is None else at) + path
        q = urllib.request.Request(url, method=method, data=json.dumps(body or {}).encode() if method == 'POST' else None, headers={'content-type': 'application/json'})
        try:
            with urllib.request.urlopen(q, timeout=timeout) as a:
                return json.load(a)['value']
        except urllib.error.HTTPError as e:
            raise RuntimeError(f'{method} {path}: ' + e.read().decode()[:700]) from None

    def contexts(self, tries=20):
        for _ in range(tries):
            c = self.call('GET', '/contexts')
            if len(c) > 1:
                return c
            time.sleep(1)
        raise RuntimeError('Safari shows no page')

    def use(self, name):
        if self.where != name:
            self.call('POST', '/context', {'name': name})
            self.where = name

    def say(self, *a):
        line = ' '.join(x if isinstance(x, str) else json.dumps(x, ensure_ascii=False) for x in a)
        print(line, flush=True)
        self.log.write(line + '\n')
        self.log.flush()

    # The page
    def js(self, code):
        """Runs code in the page. `r` is the inside of the new interface."""
        self.use(self.web)
        return self.call('POST', '/execute/sync', {'script': ROOT + code, 'args': []})

    def open(self, path, wait=3):
        self.use(self.web)
        self.call('POST', '/url', {'url': SITE + path})
        time.sleep(wait)

    def wait(self, code, limit=15):
        """Waits until the expression is true in the page."""
        end = time.time() + limit
        while time.time() < end:
            if self.js(f'return !!({code})'):
                return True
            time.sleep(.4)
        self.say('   !! never came true:', code)
        return False

    def calibrate(self):
        """Finds out where on the screen the page begins."""
        self.open('/__blank', 2)
        for _ in range(5):  # on a slow Mac the first touch can get lost
            self.touch(201, 500)
            time.sleep(1)
            hit = self.js('return __touches.pop()||null')
            if hit:
                break
        if not hit:
            raise RuntimeError('the first touch did not reach the page')
        self.top = 500 - hit[1]
        self.say('page begins at', self.top, 'and a touch at 201 arrives at', hit[0])

    # Fingers
    def swipe(self, x0, y0, x1, y1, ms=300, hold=0):
        self.use('NATIVE_APP')
        move = lambda x, y, d: {'type': 'pointerMove', 'duration': d, 'x': round(x), 'y': round(y)}
        self.call('POST', '/actions', {'actions': [{'type': 'pointer', 'id': 'finger', 'parameters': {'pointerType': 'touch'}, 'actions': [
            move(x0, y0, 0), {'type': 'pointerDown', 'button': 0}, move(x1, y1, ms), {'type': 'pause', 'duration': hold}, {'type': 'pointerUp', 'button': 0}]}]})

    def flicks(self, *ways, x=200, ms=130, gap=0):
        """Several quick swipes, each (from, to). One call each: within one call the driver leaves out all pauses. Without its usual waiting
        for the page to come to rest, the next finger comes a few tenths of a second later, like somebody who scrolls impatiently."""
        self.call('POST', '/appium/settings', {'settings': {'waitForIdleTimeout': 0, 'animationCoolOffTimeout': 0}})
        for i, (a, b) in enumerate(ways):
            if i:
                time.sleep(gap / 1000)
            self.swipe(x, a, x, b, ms)

    def touch(self, x, y, ms=60):
        self.use('NATIVE_APP')
        self.call('POST', '/actions', {'actions': [{'type': 'pointer', 'id': 'finger', 'parameters': {'pointerType': 'touch'}, 'actions': [
            {'type': 'pointerMove', 'duration': 0, 'x': round(x), 'y': round(y)}, {'type': 'pointerDown', 'button': 0}, {'type': 'pause', 'duration': ms}, {'type': 'pointerUp', 'button': 0}]}]})

    def tap(self, find, wait=1.5, ms=60):
        """Taps the middle of what the expression finds, and checks that the finger landed there."""
        at = self.js(f'const e=({find});if(!e)return null;const q=e.getBoundingClientRect();return [q.x+q.width/2,q.y+q.height/2]')
        if not at:
            self.say('   !! not there:', find)
            return False
        self.js('window.__touches&&(__touches.length=0);return 1')
        self.touch(at[0], at[1] + self.top, ms)
        hit = self.js('return window.__touches?.at(-1)||null')
        if not hit or abs(hit[0] - at[0]) > 3 or abs(hit[1] - at[1]) > 3:
            self.say('   !! finger meant for', [round(v) for v in at], 'landed at', hit, find)
        time.sleep(wait)
        return True

    def type(self, text):
        """Types on the phone's own keyboard, key by key."""
        self.use('NATIVE_APP')
        self.call('POST', '/execute/sync', {'script': 'mobile: keys', 'args': [{'keys': list(text)}]})

    def native(self, script, **args):
        self.use('NATIVE_APP')
        return self.call('POST', '/execute/sync', {'script': 'mobile: ' + script, 'args': [args]})

    def keyboard(self):
        self.use('NATIVE_APP')
        return self.call('GET', '/appium/device/is_keyboard_shown')

    # What it looks like
    def shot(self, name):
        self.shots += 1
        f = os.path.join(OUT, f'{self.shots:02d}-{name}')
        subprocess.run(['xcrun', 'simctl', 'io', self.udid, 'screenshot', f + '.png'], check=True, capture_output=True)
        subprocess.run(['sips', '-s', 'format', 'jpeg', '-s', 'formatOptions', '80', '--resampleWidth', '603', f + '.png', '--out', f + '.jpg'], check=True, capture_output=True)
        os.remove(f + '.png')

    def record(self, name):
        self.film = subprocess.Popen(['xcrun', 'simctl', 'io', self.udid, 'recordVideo', '--codec=h264', '--force', os.path.join(OUT, name + '.mp4')], stderr=subprocess.DEVNULL)
        time.sleep(1.5)

    def cut(self):
        if self.film:
            self.film.send_signal(2)
            self.film.wait(30)
            self.film = None

    def screens(self):
        """The words on the native screen, for when something is in the way."""
        self.use('NATIVE_APP')
        with open(os.path.join(OUT, f'{self.shots:02d}-native.xml'), 'w') as f:
            f.write(self.call('GET', '/source'))

    def find(self, predicate):
        """The first thing on the native screen that fits: its label and the middle of it. None if there is none."""
        self.use('NATIVE_APP')
        for e in self.call('POST', '/elements', {'using': '-ios predicate string', 'value': predicate}):
            i = next(iter(e.values()))
            q = self.call('GET', f'/element/{i}/rect')
            return self.call('GET', f'/element/{i}/attribute/label'), q['x'] + q['width'] / 2, q['y'] + q['height'] / 2

    def tips(self, wait=12):
        """A new Safari explains its menu in a bubble ("View Bookmarks, ...") that lies over the button bar and swallows taps. Closes it."""
        tip, end = "label CONTAINS 'View Bookmarks'", time.time() + wait
        while not (at := self.find(tip)):
            if time.time() > end:
                return self.say('no Safari tip came up')
            time.sleep(1)
        x = self.find("type == 'XCUIElementTypeButton' AND visible == 1 AND (label ==[c] 'close' OR label CONTAINS[c] 'dismiss')")
        for label, *spot in filter(None, (x, ('its corner', 364, 619))):
            self.touch(*spot)
            time.sleep(1.5)
            if not self.find(tip):
                return self.say('Safari tip closed with', label)
        self.screens()
        self.shot('tip')
        self.say('   !! the Safari tip stays', at)

    def size(self):
        """Everything about sizes that differs between Safari and Chrome."""
        return self.js("""const v=visualViewport,b=r&&r.getElementById('bar').getBoundingClientRect(),f=document.activeElement,q=f&&f!==document.body&&f.getBoundingClientRect();
return {path:location.pathname,inner:[innerWidth,innerHeight],visual:[Math.round(v.height),Math.round(v.offsetTop)],scroll:Math.round(scrollY),app:r?Math.round(r.getElementById('app')?.scrollTop||0):null,bar:b&&[Math.round(b.top),Math.round(b.bottom)],field:q&&[Math.round(q.top),Math.round(q.bottom)],errors:window.__errors||null}""")

    def close(self):
        self.cut()
        try:
            self.call('DELETE', '')
        except Exception as e:
            self.say('closing:', str(e)[:200])
