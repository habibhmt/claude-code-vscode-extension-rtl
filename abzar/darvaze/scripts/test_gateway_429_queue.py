#!/usr/bin/env python3
"""صفِ هم‌زمانی و تلاشِ مجددِ ۴۲۹ در دروازه — آزمونِ زنده با سرورِ قلابی.

سه آزمون (۱۲ دسامبر ۲۰۲۶):
  ۱) با max_concurrent = ۱، دو درخواستِ هم‌زمان نباید هم‌زمان به بالادست برسند.
  ۲) ۴۲۹ با Retry-After = ۰ ⇒ دروازه دوباره می‌زند و کلاینت ۲۰۰ می‌گیرد.
  ۳) خرابکاریِ عمدی: max_concurrent = ۲ ⇒ آزمونِ ۱ باید قرمز شود (وگرنه کور است).

اجرا: python3 test_gateway_429_queue.py
"""
import importlib.util
import json
import os
from pathlib import Path
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('gateway_under_test', HERE / 'opencode_gateway.py')
gw = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gw)

TMP = Path(tempfile.mkdtemp(prefix='gw-429-queue-'))
gw.USAGE = TMP / 'usage.jsonl'
gw.STATUS = TMP / 'status.json'
gw.KNOWN['ids'] = {'deepseek-v4.1-flash'}
gw.KNOWN['at'] = time.monotonic() + 10000
os.environ['TEST_ASARI_KEY'] = 'test-key'

MODE = {'name': 'slow'}
STATE = {'in_flight': 0, 'max': 0, 'calls': 0, '429': 0}
LOCK = threading.Lock()


class Fake(BaseHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'

    def log_message(self, *a):
        pass

    def do_POST(self):
        length = int(self.headers.get('Content-Length', '0'))
        self.rfile.read(length)
        with LOCK:
            STATE['in_flight'] += 1
            STATE['calls'] += 1
            STATE['max'] = max(STATE['max'], STATE['in_flight'])
            n = STATE['calls']
        try:
            if MODE['name'] == 'always-429' or (MODE['name'] == 'once-429' and n == 1):
                with LOCK:
                    STATE['429'] += 1
                body = json.dumps({'error': {'type': 'rate_limit_error',
                                             'code': 'concurrency_limit_exceeded',
                                             'message': 'too many'}}).encode()
                self.send_response(429)
                self.send_header('Content-Type', 'application/json')
                self.send_header('Retry-After', '0')
                self.send_header('Content-Length', str(len(body)))
                self.send_header('Connection', 'close')
                self.end_headers()
                self.wfile.write(body)
                return
            if MODE['name'] == 'slow':
                time.sleep(0.7)
            body = json.dumps({'id': 'msg_x', 'type': 'message', 'role': 'assistant',
                               'content': [{'type': 'text', 'text': 'ok'}],
                               'usage': {'input_tokens': 1, 'output_tokens': 1}}).encode()
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.send_header('X-Serving-Request-Id', 'srv-test-' + str(n))
            self.send_header('Content-Length', str(len(body)))
            self.send_header('Connection', 'close')
            self.end_headers()
            self.wfile.write(body)
        finally:
            with LOCK:
                STATE['in_flight'] -= 1


def write_toml(port, max_concurrent):
    path = TMP / f'providers-{max_concurrent}.toml'
    path.write_text(
        '[asari]\n'
        'noe = "anthropic"\n'
        f'base = "http://127.0.0.1:{port}/v1/serving/anthropic"\n'
        'masir = ""\n'
        'pishvand = "asari/"\n'
        'key_env = "TEST_ASARI_KEY"\n'
        f'max_concurrent = {max_concurrent}\n', encoding='utf-8')
    return path


def call(port, timeout=60):
    body = json.dumps({'model': 'asari/test-model', 'stream': False,
                       'messages': [{'role': 'user', 'content': 'سلام'}]}).encode()
    req = urllib.request.Request(f'http://127.0.0.1:{port}/v1/messages', data=body,
                                 headers={'content-type': 'application/json',
                                          'X-Harness': 'test-429-queue',
                                          'x-claude-code-session-id': 'test-429-queue'})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, dict(r.headers), r.read()
    except urllib.error.HTTPError as e:
        return e.code, dict(e.headers), e.read()


def reset():
    with LOCK:
        STATE.update({'in_flight': 0, 'max': 0, 'calls': 0, '429': 0})


def main():
    fake = ThreadingHTTPServer(('127.0.0.1', 0), Fake)
    threading.Thread(target=fake.serve_forever, daemon=True).start()
    fport = fake.server_address[1]
    server = ThreadingHTTPServer(('127.0.0.1', 0), gw.Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    port = server.server_address[1]
    bad = 0

    gw.PISHFARZ_FILE = write_toml(fport, 1)
    gw._SLOTS.clear()
    MODE['name'] = 'slow'
    reset()
    out = []
    threads = [threading.Thread(target=lambda: out.append(call(port))) for _ in range(2)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    ok = all(r[0] == 200 for r in out) and STATE['max'] == 1
    print(f"۱) صف با سقفِ ۱: کدها={[r[0] for r in out]} بیشینهٔ هم‌زمانیِ بالادست={STATE['max']} "
          f"{'✅' if ok else '❌'}")
    bad += not ok

    gw.PISHFARZ_FILE = write_toml(fport, 1)
    gw._SLOTS.clear()
    MODE['name'] = 'once-429'
    reset()
    status, headers, raw = call(port)
    rows = [json.loads(l) for l in open(gw.USAGE)] if gw.USAGE.exists() else []
    last = rows[-1] if rows else {}
    ok = status == 200 and STATE['429'] == 1 and last.get('attempts') == 2
    print(f"۲) ۴۲۹ سپس ۲۰۰: کد={status} تعدادِ ۴۲۹ِ بالادست={STATE['429']} "
          f"تلاش‌ها={last.get('attempts')} {'✅' if ok else '❌'}")
    bad += not ok

    gw.PISHFARZ_FILE = write_toml(fport, 1)
    gw._SLOTS.clear()
    MODE['name'] = 'always-429'
    reset()
    status, headers, raw = call(port)
    ok = status == 429 and headers.get('Retry-After') == '0'
    print(f"۳) ۴۲۹ِ پایانی: کد={status} Retry-After={headers.get('Retry-After')} "
          f"تلاش‌ها={STATE['calls']} {'✅' if ok else '❌'}")
    bad += not ok

    # خرابکاریِ عمدی: سقف ۲ شود ⇒ آزمونِ ۱ باید قرمز شود.
    gw.PISHFARZ_FILE = write_toml(fport, 2)
    gw._SLOTS.clear()
    MODE['name'] = 'slow'
    reset()
    out = []
    threads = [threading.Thread(target=lambda: out.append(call(port))) for _ in range(2)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    caught = STATE['max'] == 2
    print(f"۴) خرابکاری (سقف=۲): بیشینهٔ هم‌زمانی={STATE['max']} "
          f"{'✅ قرمز شد' if caught else '❌ کور بود'}")
    bad += not caught

    print('جمع: ' + ('سبز' if not bad else f'{bad} ❌'))
    return 1 if bad else 0


if __name__ == '__main__':
    raise SystemExit(main())
