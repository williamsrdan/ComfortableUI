"""ComfortableUI offline helper.

Runs ComfortableUI without Claude: serves the app to a browser window on this PC and stands in for the
Claude desktop bridge (files, running programs, opening folders). Standard library only, so the Python
that comes with ComfyUI can run it.

Safety: it listens on 127.0.0.1 only, and every bridge request must carry a random key that is made fresh
each time it starts and is only ever put into the page it serves. Other websites can't use it.
"""
import base64, codecs, ctypes, http.server, json, os, platform, secrets, shutil, signal, socket, socketserver
import subprocess, sys, threading, time, urllib.parse, urllib.request, webbrowser

HERE = os.path.dirname(os.path.abspath(__file__))
HOME = os.path.expanduser('~')
CUI = os.path.join(HOME, '.comfortableui')
STATE = os.path.join(CUI, 'offline.json')
PORTS = range(47813, 47830)
WIN = os.name == 'nt'
NO_WINDOW = 0x08000000 if WIN else 0
CDN = 'https://cdn.jsdelivr.net/npm/three@0.160.0/'
TOKEN = secrets.token_urlsafe(24)
LOG = os.path.join(CUI, 'offline.log')


def log(*a):
    try:
        os.makedirs(CUI, exist_ok=True)
        with open(LOG, 'a', encoding='utf-8') as f:
            f.write(time.strftime('%Y-%m-%d %H:%M:%S ') + ' '.join(str(x) for x in a) + '\n')
    except Exception:
        pass


def app_file():
    """the newest ComfortableUI page we have: the copy the app saves for offline use, or the one next to this helper"""
    c = [os.path.join(CUI, 'offline', 'index.html'), os.path.join(HERE, 'index.html'), os.path.join(HERE, '..', 'index.html')]
    c = [p for p in c if os.path.isfile(p)]
    return max(c, key=os.path.getmtime) if c else None


SHIM = r"""<script>/* ComfortableUI offline helper: stands in for the Claude desktop bridge */
(()=>{const T=%TOKEN%;window.__CUI_OFFLINE__=true;
const call=async(op,args={})=>{const r=await fetch('/bridge',{method:'POST',headers:{'Content-Type':'application/json','X-CUI-Token':T},body:JSON.stringify({op,args})});
 let j;try{j=await r.json()}catch(e){throw new Error('The offline helper stopped — start ComfortableUI Offline again')}if(j.error){const e=new Error(j.error);e.code=j.code;throw e}return j.result};
class Em{constructor(){this.h={}}on(e,f){(this.h[e]=this.h[e]||[]).push(f);return this}once(e,f){const g=(...a)=>{this.off(e,g);f(...a)};return this.on(e,g)}off(e,f){this.h[e]=(this.h[e]||[]).filter(x=>x!==f);return this}emit(e,...a){(this.h[e]||[]).slice().forEach(f=>{try{f(...a)}catch(x){console.error(x)}})}}
function spawn(cmd,args=[],opts={}){const p=new Em();p.stdout=new Em();p.stderr=new Em();let id=null,dead=false;
 const ready=call('spawn',{cmd,args,opts}).then(r=>{id=r.id;p.pid=r.pid;loop()}).catch(e=>{dead=true;setTimeout(()=>p.emit('error',e),0)});
 p.stdin={write:async d=>{await ready;return call('proc.write',{id,data:String(d)})},end:async()=>{await ready;return call('proc.end',{id})}};
 p.kill=async()=>{await ready.catch(()=>{});if(id!=null&&!dead)return call('proc.kill',{id}).catch(()=>{})};
 async function loop(){let fails=0;while(!dead){let r;try{r=await call('proc.read',{id});fails=0}catch(e){if(++fails>20){dead=true;p.emit('error',e);return}await new Promise(s=>setTimeout(s,1000));continue}
  if(r.out)p.stdout.emit('data',r.out);if(r.err)p.stderr.emit('data',r.err);if(r.exit!=null){dead=true;p.exitCode=r.exit;p.emit('exit',r.exit);p.emit('close',r.exit)}}}
 return p}
const fileURL=p=>'/file?t='+encodeURIComponent(T)+'&p='+encodeURIComponent(p);window.__CUI_FILEURL__=fileURL;
const b64=u=>{let s='';const c=0x8000;for(let i=0;i<u.length;i+=c)s+=String.fromCharCode.apply(null,u.subarray(i,i+c));return btoa(s)};
const readFile=async(path,enc)=>{if(enc)return call('fs.readFile',{path,enc});const r=await fetch(fileURL(path));if(!r.ok){const e=new Error((await r.text())||'ENOENT');e.code='ENOENT';throw e}return new Uint8Array(await r.arrayBuffer())};
const writeFile=(path,data,enc)=>{if(data instanceof ArrayBuffer)data=new Uint8Array(data);if(ArrayBuffer.isView(data)&&!(typeof data==='string'))return call('fs.writeFile',{path,data:b64(new Uint8Array(data.buffer,data.byteOffset,data.byteLength)),enc:'base64'});return call('fs.writeFile',{path,data:String(data),enc})};
const desktop={fs:{readFile,writeFile,mkdir:(path,o)=>call('fs.mkdir',{path,o}),
  readdir:path=>call('fs.readdir',{path}),exists:path=>call('fs.exists',{path}),stat:path=>call('fs.stat',{path}),rm:(path,o)=>call('fs.rm',{path,o}),rename:(a,b)=>call('fs.rename',{a,b}),copyFile:(a,b)=>call('fs.copyFile',{a,b})},
 childProcess:{exec:(command,o={})=>call('exec',{command,o}),spawn},
 shell:{showItemInFolder:p=>call('shell.show',{path:p}),trashItem:p=>call('shell.trash',{path:p}),openPath:p=>call('shell.open',{path:p}),openExternal:u=>call('shell.open',{path:u})},
 os:{homedir:()=>call('os.homedir'),platform:()=>call('os.platform')},
 permissions:{state:async()=>'granted',request:async()=>'granted'},app:{dock:{setIcon:async()=>{}}},window:{setOptions:async()=>{}},
 Menu:{popup:async()=>{throw new Error('Offline: the app draws its own menu')}}};
window.claude={use:async n=>{if(n==='desktop')return desktop;throw new Error('Offline mode: '+n+' needs Claude')}};
setInterval(()=>call('ping').catch(()=>{}),20000);
addEventListener('pagehide',()=>{try{navigator.sendBeacon('/bye?t='+encodeURIComponent(T))}catch(e){}});})();
</script>"""


# ---------------------------------------------------------------- running programs
class Proc:
    def __init__(self, cmd, args, opts):
        opts = opts or {}
        env = dict(os.environ, **{k: str(v) for k, v in (opts.get('env') or {}).items()})
        cwd = opts.get('cwd') or None
        if opts.get('shell'):
            line = ' '.join([cmd] + [str(a) for a in args])
            self.p = subprocess.Popen(line, shell=True, cwd=cwd, env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, creationflags=NO_WINDOW)
        else:
            self.p = subprocess.Popen([cmd] + [str(a) for a in args], cwd=cwd, env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, creationflags=NO_WINDOW)
        self.out, self.err, self.exit, self.cv = [], [], None, threading.Condition()
        self.touched = time.time()
        for stream, buf in ((self.p.stdout, self.out), (self.p.stderr, self.err)):
            threading.Thread(target=self._pump, args=(stream, buf), daemon=True).start()
        threading.Thread(target=self._wait, daemon=True).start()

    def _pump(self, stream, buf):
        dec = codecs.getincrementaldecoder('utf-8')('replace')
        while True:
            chunk = stream.read1(65536) if hasattr(stream, 'read1') else stream.read(4096)
            if not chunk:
                break
            with self.cv:
                buf.append(dec.decode(chunk)); self.cv.notify_all()

    def _wait(self):
        code = self.p.wait()
        time.sleep(0.15)  # let the last output arrive first
        with self.cv:
            self.exit = code; self.cv.notify_all()

    def read(self, wait=20):
        self.touched = time.time()
        with self.cv:
            if not self.out and not self.err and self.exit is None:
                self.cv.wait(wait)
            o, e = ''.join(self.out), ''.join(self.err)
            self.out.clear(); self.err.clear()
            # output first; the exit code comes on the next read, once everything has been delivered
            return {'out': o, 'err': e, 'exit': None if (o or e) else self.exit}


PROCS, PID = {}, [0]


# ---------------------------------------------------------------- bridge operations
def P(path):
    path = str(path)
    if path.startswith('~'):
        path = HOME + path[1:]
    return os.path.normpath(path)


def trash(path):
    path = P(path)
    if WIN:
        class SHFILEOPSTRUCTW(ctypes.Structure):
            _fields_ = [('hwnd', ctypes.c_void_p), ('wFunc', ctypes.c_uint), ('pFrom', ctypes.c_wchar_p), ('pTo', ctypes.c_wchar_p),
                        ('fFlags', ctypes.c_ushort), ('fAnyOperationsAborted', ctypes.c_int), ('hNameMappings', ctypes.c_void_p), ('lpszProgressTitle', ctypes.c_wchar_p)]
        op = SHFILEOPSTRUCTW(None, 3, path + '\0', None, 0x40 | 0x10 | 0x400 | 0x4, 0, None, None)  # delete, allow undo, no confirm, no errors UI, silent
        r = ctypes.windll.shell32.SHFileOperationW(ctypes.byref(op))
        if r != 0:
            raise OSError('Could not move it to the Recycle Bin (code %d)' % r)
    elif sys.platform == 'darwin':
        subprocess.run(['osascript', '-e', 'tell application "Finder" to delete POSIX file "%s"' % path.replace('"', '\\"')], check=True, capture_output=True)
    else:
        if shutil.which('gio'):
            subprocess.run(['gio', 'trash', path], check=True, capture_output=True)
        else:
            raise OSError('No trash command found (install gio)')


def open_path(path):
    if WIN:
        os.startfile(path if '://' in path else P(path))
    elif sys.platform == 'darwin':
        subprocess.Popen(['open', path if '://' in path else P(path)])
    else:
        subprocess.Popen(['xdg-open', path if '://' in path else P(path)])


def show(path):
    path = P(path)
    if WIN:
        subprocess.Popen('explorer /select,"%s"' % path, creationflags=NO_WINDOW)
    elif sys.platform == 'darwin':
        subprocess.Popen(['open', '-R', path])
    else:
        subprocess.Popen(['xdg-open', os.path.dirname(path)])


def op_run(op, a):
    if op == 'ping':
        return 'pong'
    if op == 'os.homedir':
        return HOME
    if op == 'os.platform':
        return 'win32' if WIN else ('darwin' if sys.platform == 'darwin' else 'linux')
    if op == 'fs.readFile':
        enc = (a.get('enc') or 'utf8').lower()
        with open(P(a['path']), 'rb') as f:
            b = f.read()
        return base64.b64encode(b).decode() if enc == 'base64' else b.decode('utf-8', 'replace')
    if op == 'fs.writeFile':
        enc = (a.get('enc') or 'utf8').lower(); path = P(a['path'])
        data = base64.b64decode(a['data']) if enc == 'base64' else a['data'].encode('utf-8')
        tmp = path + '.cui-tmp'
        with open(tmp, 'wb') as f:
            f.write(data)
        os.replace(tmp, path)
        return True
    if op == 'fs.mkdir':
        os.makedirs(P(a['path']), exist_ok=True); return True
    if op == 'fs.readdir':
        out = []
        with os.scandir(P(a['path'])) as it:
            for e in it:
                try:
                    out.append({'name': e.name, 'isFile': e.is_file(), 'isDirectory': e.is_dir()})
                except OSError:
                    pass
        return out
    if op == 'fs.exists':
        return os.path.exists(P(a['path']))
    if op == 'fs.stat':
        s = os.stat(P(a['path']))
        return {'size': s.st_size, 'mtimeMs': s.st_mtime * 1000, 'mtime': s.st_mtime * 1000, 'isFile': os.path.isfile(P(a['path'])), 'isDirectory': os.path.isdir(P(a['path']))}
    if op == 'fs.rm':
        o = a.get('o') or {}; path = P(a['path'])
        if not os.path.lexists(path):
            if o.get('force'):
                return True
            raise FileNotFoundError(path)
        if os.path.isdir(path) and not os.path.islink(path):
            if not o.get('recursive'):
                raise IsADirectoryError(path)
            shutil.rmtree(path)
        else:
            os.remove(path)
        return True
    if op == 'fs.rename':
        os.replace(P(a['a']), P(a['b'])); return True
    if op == 'fs.copyFile':
        shutil.copyfile(P(a['a']), P(a['b'])); return True
    if op == 'exec':
        o = a.get('o') or {}; t = (o.get('timeout') or 0) / 1000 or None
        env = dict(os.environ, **{k: str(v) for k, v in (o.get('env') or {}).items()})
        try:
            r = subprocess.run(a['command'], shell=True, capture_output=True, timeout=t, cwd=o.get('cwd') or None, env=env, creationflags=NO_WINDOW)
            return {'stdout': r.stdout.decode('utf-8', 'replace'), 'stderr': r.stderr.decode('utf-8', 'replace'), 'code': r.returncode, 'exitCode': r.returncode}
        except subprocess.TimeoutExpired as e:
            return {'stdout': (e.stdout or b'').decode('utf-8', 'replace'), 'stderr': (e.stderr or b'').decode('utf-8', 'replace') + '\n(timed out)', 'code': -1, 'exitCode': -1, 'killed': True}
    if op == 'spawn':
        pr = Proc(a['cmd'], a.get('args') or [], a.get('opts') or {})
        PID[0] += 1; PROCS[PID[0]] = pr
        return {'id': PID[0], 'pid': pr.p.pid}
    if op == 'proc.read':
        pr = PROCS.get(a['id'])
        if not pr:
            return {'out': '', 'err': '', 'exit': -1}
        r = pr.read()
        if r['exit'] is not None:
            PROCS.pop(a['id'], None)
        return r
    if op == 'proc.write':
        pr = PROCS[a['id']]; pr.p.stdin.write(a['data'].encode('utf-8')); pr.p.stdin.flush(); return True
    if op == 'proc.end':
        PROCS[a['id']].p.stdin.close(); return True
    if op == 'proc.kill':
        pr = PROCS.get(a['id'])
        if pr:
            if WIN:
                subprocess.run(['taskkill', '/T', '/F', '/PID', str(pr.p.pid)], capture_output=True, creationflags=NO_WINDOW)
            else:
                pr.p.kill()
        return True
    if op == 'shell.trash':
        trash(a['path']); return True
    if op == 'shell.show':
        show(a['path']); return True
    if op == 'shell.open':
        open_path(a['path']); return True
    raise ValueError('Unknown request: ' + op)


# ---------------------------------------------------------------- web server
LAST = [time.time()]
BYE = [0.0]


class H(http.server.BaseHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'
    server_version = 'ComfortableUI-offline'

    def log_message(self, *a):
        pass

    def _send(self, code, body, ctype='application/json; charset=utf-8', extra=None):
        if isinstance(body, str):
            body = body.encode('utf-8')
        self.send_response(code)
        self.send_header('Content-Type', ctype)
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Content-Type-Options', 'nosniff')
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(body)

    def _local_host(self):
        host = (self.headers.get('Host') or '').split(':')[0]
        return host in ('127.0.0.1', 'localhost')

    def _same_origin(self):
        o = self.headers.get('Origin')
        return o is None or o in ('http://127.0.0.1:%d' % self.server.server_port, 'http://localhost:%d' % self.server.server_port)

    def do_GET(self):
        LAST[0] = time.time(); BYE[0] = 0
        if not self._local_host():
            return self._send(403, 'forbidden', 'text/plain')
        u = urllib.parse.urlparse(self.path); q = urllib.parse.parse_qs(u.query)
        if u.path == '/ping':
            return self._send(200, json.dumps({'app': 'ComfortableUI', 'ok': q.get('t', [''])[0] == TOKEN}))
        if u.path.startswith('/vendor/'):
            base = os.path.realpath(os.path.join(HERE, 'vendor'))
            f = os.path.realpath(os.path.join(base, urllib.parse.unquote(u.path[len('/vendor/'):])))
            if not f.startswith(base + os.sep) or not os.path.isfile(f):
                return self._send(404, 'not found', 'text/plain')
            with open(f, 'rb') as fh:
                return self._send(200, fh.read(), 'text/javascript; charset=utf-8' if f.endswith('.js') else 'application/octet-stream', {'Cache-Control': 'max-age=86400'})
        if u.path in ('/', '/index.html'):
            if q.get('t', [''])[0] != TOKEN:
                return self._send(403, '<!doctype html><meta charset="utf-8"><title>ComfortableUI</title><body style="font:16px system-ui;padding:40px;background:#111;color:#eee">Open ComfortableUI from its <b>ComfortableUI Offline</b> shortcut.</body>', 'text/html; charset=utf-8')
            f = app_file()
            if not f:
                return self._send(500, 'ComfortableUI index.html was not found next to the offline helper.', 'text/plain')
            with open(f, 'r', encoding='utf-8') as fh:
                html = fh.read()
            if os.path.isdir(os.path.join(HERE, 'vendor', 'three')):
                html = html.replace(CDN, '/vendor/three/')
            shim = SHIM.replace('%TOKEN%', json.dumps(TOKEN))
            i = html.lower().find('<head>')
            html = html[:i + 6] + shim + html[i + 6:] if i >= 0 else shim + html
            return self._send(200, html, 'text/html; charset=utf-8')
        if u.path == '/file':
            if q.get('t', [''])[0] != TOKEN:
                return self._send(403, 'forbidden', 'text/plain')
            return self._file(P(q.get('p', [''])[0]))
        if u.path == '/favicon.ico':
            return self._send(204, b'', 'image/x-icon')
        return self._send(404, 'not found', 'text/plain')

    def _file(self, path):
        if not os.path.isfile(path):
            return self._send(404, 'ENOENT: ' + path, 'text/plain')
        size = os.path.getsize(path)
        ext = os.path.splitext(path)[1].lower()
        ctype = {'.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.webp': 'image/webp', '.gif': 'image/gif', '.bmp': 'image/bmp', '.svg': 'image/svg+xml',
                 '.mp4': 'video/mp4', '.webm': 'video/webm', '.mov': 'video/quicktime', '.mkv': 'video/x-matroska', '.mp3': 'audio/mpeg', '.wav': 'audio/wav',
                 '.flac': 'audio/flac', '.ogg': 'audio/ogg', '.m4a': 'audio/mp4', '.opus': 'audio/ogg', '.glb': 'model/gltf-binary', '.json': 'application/json', '.txt': 'text/plain; charset=utf-8'}.get(ext, 'application/octet-stream')
        start, end = 0, size - 1
        rng = self.headers.get('Range')
        if rng and rng.startswith('bytes='):
            a, _, b = rng[6:].split(',')[0].partition('-')
            try:
                if a:
                    start = int(a); end = int(b) if b else size - 1
                else:
                    start = max(0, size - int(b))
            except ValueError:
                start, end = 0, size - 1
            end = min(end, size - 1)
        n = max(0, end - start + 1)
        self.send_response(206 if rng else 200)
        self.send_header('Content-Type', ctype)
        self.send_header('Content-Length', str(n))
        self.send_header('Accept-Ranges', 'bytes')
        self.send_header('Cache-Control', 'no-store')
        if rng:
            self.send_header('Content-Range', 'bytes %d-%d/%d' % (start, end, size))
        self.end_headers()
        with open(path, 'rb') as f:
            f.seek(start)
            left = n
            while left > 0:
                chunk = f.read(min(1 << 20, left))
                if not chunk:
                    break
                try:
                    self.wfile.write(chunk)
                except (BrokenPipeError, ConnectionResetError):
                    return
                left -= len(chunk)

    def do_POST(self):
        LAST[0] = time.time(); BYE[0] = 0
        u = urllib.parse.urlparse(self.path)
        if not self._local_host() or not self._same_origin():
            return self._send(403, json.dumps({'error': 'forbidden'}))
        n = int(self.headers.get('Content-Length') or 0)
        body = self.rfile.read(n) if n else b''
        if u.path == '/bye':
            if urllib.parse.parse_qs(u.query).get('t', [''])[0] == TOKEN:
                BYE[0] = time.time()
            return self._send(204, b'', 'text/plain')
        if u.path != '/bridge' or self.headers.get('X-CUI-Token') != TOKEN:
            return self._send(403, json.dumps({'error': 'forbidden'}))
        try:
            req = json.loads(body or b'{}')
            res = op_run(req.get('op'), req.get('args') or {})
            return self._send(200, json.dumps({'result': res}))
        except Exception as e:
            code = getattr(e, 'errno', None)
            return self._send(200, json.dumps({'error': '%s: %s' % (type(e).__name__, e), 'code': {2: 'ENOENT', 13: 'EACCES', 17: 'EEXIST'}.get(code, code)}))

    def do_OPTIONS(self):
        return self._send(403, '', 'text/plain')


class Server(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True
    allow_reuse_address = False


# ---------------------------------------------------------------- the window
def browsers():
    if WIN:
        pf = [os.environ.get(k, '') for k in ('ProgramFiles(x86)', 'ProgramFiles', 'LOCALAPPDATA')]
        rel = [r'Microsoft\Edge\Application\msedge.exe', r'Google\Chrome\Application\chrome.exe', r'BraveSoftware\Brave-Browser\Application\brave.exe']
        return [os.path.join(b, r) for r in rel for b in pf if b and os.path.isfile(os.path.join(b, r))]
    if sys.platform == 'darwin':
        apps = ['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', '/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge', '/Applications/Chromium.app/Contents/MacOS/Chromium', '/Applications/Brave Browser.app/Contents/MacOS/Brave Browser']
        return [a for a in apps if os.path.isfile(a)]
    return [w for w in (shutil.which(x) for x in ('google-chrome', 'google-chrome-stable', 'chromium', 'chromium-browser', 'microsoft-edge', 'brave-browser')) if w]


def open_window(url):
    prof = os.path.join(CUI, 'window')
    for b in browsers():
        try:
            subprocess.Popen([b, '--app=' + url, '--user-data-dir=' + prof, '--no-first-run', '--no-default-browser-check', '--window-size=1320,900'], creationflags=NO_WINDOW)
            return b
        except Exception as e:
            log('browser failed', b, e)
    webbrowser.open(url)
    return 'default browser'


def already_running():
    try:
        with open(STATE, encoding='utf-8') as f:
            s = json.load(f)
        r = json.load(urllib.request.urlopen('http://127.0.0.1:%d/ping?t=%s' % (s['port'], urllib.parse.quote(s['token'])), timeout=2))
        if r.get('app') == 'ComfortableUI' and r.get('ok'):
            return s
    except Exception:
        pass
    return None


def main():
    os.makedirs(CUI, exist_ok=True)
    s = already_running()
    if s:
        open_window('http://127.0.0.1:%d/?t=%s' % (s['port'], urllib.parse.quote(s['token'])))
        return
    srv = None
    for port in PORTS:
        try:
            srv = Server(('127.0.0.1', port), H); break
        except OSError:
            continue
    if not srv:
        log('no free port'); print('No free port for the offline helper.'); return
    port = srv.server_port
    with open(STATE, 'w', encoding='utf-8') as f:
        json.dump({'port': port, 'token': TOKEN, 'pid': os.getpid()}, f)
    try:
        os.chmod(STATE, 0o600)
    except Exception:
        pass
    url = 'http://127.0.0.1:%d/?t=%s' % (port, urllib.parse.quote(TOKEN))
    log('started on', port, 'serving', app_file())
    if '--no-window' not in sys.argv:
        print('ComfortableUI offline:', open_window(url))
    else:
        print(url, flush=True)

    def watch():
        # stop when the window has been closed for a while (and nothing it started is still running)
        while True:
            time.sleep(5)
            now = time.time()
            # a program only counts as busy while the window is still checking on it
            busy = any(p.exit is None and now - p.touched < 60 for p in PROCS.values())
            if BYE[0] and now - BYE[0] > 45 and not busy:
                break
            if now - LAST[0] > 6 * 3600 and not busy:
                break
        for pr in list(PROCS.values()):  # programs left behind by the closed window (like the progress watcher)
            if pr.exit is None:
                try:
                    if WIN:
                        subprocess.run(['taskkill', '/T', '/F', '/PID', str(pr.p.pid)], capture_output=True, creationflags=NO_WINDOW)
                    else:
                        pr.p.kill()
                except Exception:
                    pass
        log('stopping'); srv.shutdown()
    threading.Thread(target=watch, daemon=True).start()
    try:
        srv.serve_forever()
    finally:
        try:
            os.remove(STATE)
        except Exception:
            pass


if __name__ == '__main__':
    main()
