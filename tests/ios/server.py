"""Serves the made-up Instagram over https, so that a real Safari can open it.

The addresses are Instagram's own, but only on a test machine whose /etc/hosts points them at itself.
Nothing here ever talks to the real Instagram.

python3 server.py CERT KEY [--port 443] [--plain]
--plain leaves the interface out, for when the Userscripts extension adds it instead.
"""
import argparse, json, os, re, ssl, sys, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
TESTS = os.path.dirname(HERE)
os.chdir(TESTS)
sys.path.insert(0, TESTS)
import mock4
import mock6

APP = os.path.join(TESTS, '..', 'no-more-reels.user.js')
# Touches are written down so that a test can compare where a finger landed with where it was meant to
WATCH = """window.__touches=[];window.__errors=[];window.__heights=[];
{const t0=performance.now();let h=0;setInterval(()=>{if(innerHeight!==h){h=innerHeight;__heights.push(Math.round(performance.now()-t0)+'ms '+h)}},30)}
addEventListener('touchstart',e=>{const t=e.touches[0];__touches.push([Math.round(t.clientX),Math.round(t.clientY)])},{capture:true,passive:true});
addEventListener('error',e=>__errors.push(String(e.message)+' '+(e.lineno||'')));
addEventListener('unhandledrejection',e=>__errors.push('promise: '+String(e.reason)));"""
BLANK = '<!doctype html><meta name=viewport content="width=device-width,initial-scale=1,viewport-fit=cover"><title>blank</title><script>' + WATCH + '</script><body style="height:100vh;margin:0;background:#234">'


# Which addresses belong to the stand-in app. The exceptions are the ones that matter here from Instagram's own public list
LINKS = {'applinks': {'details': [{'appIDs': ['NXTESTTEAM.test.nx.standin'], 'components': [
    {'#': 'weblink', 'exclude': True}, {'?': {'short_redirect': '?*'}, 'exclude': True}, {'/': '/about/*', 'exclude': True}, {'/': '/__blank', 'exclude': True}, {'/': '/*'}]}]}}
# A page without the interface, on which Safari shows the popup for the stand-in app
BANNER = '<!doctype html><script>' + WATCH + '</script><meta name=viewport content="width=device-width,initial-scale=1,viewport-fit=cover"><title>banner</title><body style="margin:0;height:2000px;background:#246">'


class Request:
    def __init__(self, url):
        self.url = url


class Route:
    """Looks to the made-up Instagram like the route object of Playwright."""

    def __init__(self, url):
        self.request = Request(url)
        self.answer = (404, {}, b'')

    def fulfill(self, status=200, body='', json=None, content_type=None, headers=None):
        if json is not None:
            body, content_type = dumps(json), 'application/json'
        out = dict(headers or {})
        if content_type:
            out['content-type'] = content_type + ('; charset=utf-8' if content_type.startswith('text/') else '')
        self.answer = (status, out, body.encode() if isinstance(body, str) else body)


dumps = json.dumps


class Handler(BaseHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'
    plain = keep = False

    def reply(self, status, headers, body):
        span = re.fullmatch(r'bytes=(\d+)-(\d*)', self.headers.get('range', ''))
        if status == 200 and span and body:  # Safari plays a video only if it can ask for parts of it
            a = int(span[1])
            z = min(int(span[2] or len(body) - 1), len(body) - 1)
            headers = {**headers, 'content-range': f'bytes {a}-{z}/{len(body)}'}
            status, body = 206, body[a:z + 1]
        self.send_response(status)
        for k, v in {'accept-ranges': 'bytes', 'cache-control': 'no-cache' if self.keep else 'no-store', 'access-control-allow-origin': '*', **headers, 'content-length': str(len(body))}.items():
            self.send_header(k, v)
        self.end_headers()
        if self.command != 'HEAD':
            self.wfile.write(body)

    def do_GET(self):
        t = time.time()
        try:
            self.answer()
        finally:
            if time.time() - t > 1:
                print(f'{time.strftime("%H:%M:%S")} took {time.time() - t:.1f} s: {self.path[:90]}', flush=True)

    def answer(self):
        if self.path.split('?')[0] == '/__blank':
            return self.reply(200, {'content-type': 'text/html'}, BLANK.encode())
        if self.path in ('/.well-known/apple-app-site-association', '/apple-app-site-association'):
            print('asked for the list of app addresses:', self.headers.get('user-agent'), flush=True)
            return self.reply(200, {'content-type': 'application/json'}, json.dumps(LINKS).encode())
        if self.path == '/__keep':  # from now on Safari may keep a page it leaves and bring it back as it was
            Handler.keep = True
            return self.reply(200, {'content-type': 'text/html'}, BLANK.encode())
        if self.path.startswith('/__banner'):
            return self.reply(200, {'content-type': 'text/html'}, BANNER.encode())
        if self.path == '/__app.js':
            with open(APP, 'rb') as f:
                return self.reply(200, {'content-type': 'text/javascript; charset=utf-8'}, f.read())
        route = Route(f"https://{self.headers.get('host', 'www.instagram.com')}{self.path}")
        mock6.handler(route)
        status, headers, body = route.answer
        if headers.get('content-type', '').startswith('text/html'):
            add = f'<script nonce="abc">{WATCH}</script>' + ('' if self.plain else '<script nonce="abc" src="/__app.js"></script>')
            body = body.replace(b'<head>', b'<head>' + add.encode(), 1)
        self.reply(status, headers, body)

    def do_POST(self):
        self.rfile.read(int(self.headers.get('content-length') or 0))  # left unread, it would be taken for the next request on this connection
        self.do_GET()

    do_HEAD = do_GET

    def log_message(self, *a):
        pass


class Server(ThreadingHTTPServer):
    daemon_threads = True
    request_queue_size = 128  # with the usual 5, Safari's many connections at once were turned away and came back seconds later

    def handle_error(self, request, client_address):
        if not isinstance(sys.exc_info()[1], (ConnectionError, ssl.SSLError)):
            super().handle_error(request, client_address)


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('cert')
    p.add_argument('key')
    p.add_argument('--port', type=int, default=443)
    p.add_argument('--plain', action='store_true')
    a = p.parse_args()
    Handler.plain = a.plain
    s = Server(('127.0.0.1', a.port), Handler)
    c = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    c.load_cert_chain(a.cert, a.key)
    # The handshake waits until the request's own thread, so that one stuck connection doesn't hold up the rest
    s.socket = c.wrap_socket(s.socket, server_side=True, do_handshake_on_connect=False)
    print('made-up Instagram on port', a.port, flush=True)
    s.serve_forever()
