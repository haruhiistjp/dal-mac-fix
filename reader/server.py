#!/usr/bin/env python3
"""Japanese reader for DATE A LIVE: Rio Reincarnation.
Runs dal_textread.exe under Wine and shows each new dialogue line at http://127.0.0.1:6678/
Hover the text with Yomitan (browser extension) for dictionary lookups."""
import http.server, json, os, queue, subprocess, threading, socketserver

HERE = os.path.dirname(os.path.abspath(__file__))
PORT = 6678
history, clients, lock = [], [], threading.Lock()

def reader():
    env = dict(os.environ)
    cmd = ['/bin/bash', '-c', f'exec "${{WINE:-wine}}" "{HERE}/dal_textread.exe"']
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, env=env)
    for raw in p.stdout:
        line = raw.decode('utf-8', 'replace').rstrip('\r\n')
        name, _, text = line.partition('\t')
        item = {'name': name.strip(), 'text': text.replace('\\n', '\n')}
        with lock:
            history.append(item); del history[:-300]
            for q in clients: q.put(item)

PAGE = open(os.path.join(HERE, 'index.html'), 'rb').read()

class H(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_GET(self):
        if self.path == '/events':
            self.send_response(200)
            self.send_header('Content-Type', 'text/event-stream; charset=utf-8')
            self.send_header('Cache-Control', 'no-cache'); self.end_headers()
            q = queue.Queue()
            with lock:
                backlog = list(history); clients.append(q)
            try:
                for it in backlog: self._send(it)
                while True:
                    try: self._send(q.get(timeout=15))
                    except queue.Empty: self.wfile.write(b': ping\n\n'); self.wfile.flush()
            except (BrokenPipeError, ConnectionResetError): pass
            finally:
                with lock: clients.remove(q)
        else:
            self.send_response(200)
            self.send_header('Content-Type', 'text/html; charset=utf-8'); self.end_headers()
            self.wfile.write(PAGE)
    def _send(self, it):
        self.wfile.write(b'data: ' + json.dumps(it, ensure_ascii=False).encode() + b'\n\n'); self.wfile.flush()

class S(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True; allow_reuse_address = True

if __name__ == '__main__':
    threading.Thread(target=reader, daemon=True).start()
    print(f'Japanese reader running at http://127.0.0.1:{PORT}/  (close this window to stop)')
    S(('127.0.0.1', PORT), H).serve_forever()
