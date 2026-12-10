#!/usr/bin/env python3
"""آزمونِ کشفِ عمومیِ مدل (تعریف ۶۱، ۱۰ دسامبر ۲۰۲۶).

پنج چیز سنجیده می‌شود:
  ۱) پرووایدرِ تازه فقط با یک بلوکِ TOML ردیف می‌گیرد (بی تغییرِ کد)
  ۲) فیلدِ ناموجود (قیمت/افورت) خالی می‌ماند — هیچ عددِ ساختگی
  ۳) کشفِ زنده، دادهٔ اعلام‌شدهٔ TOML را فقط جای خالی می‌گذارد
  ۴) خرابیِ منبع، کشِ قبلی را نگه می‌دارد (منو خالی نمی‌شود)
  ۵) فهرستِ خالی/خراب ⇒ هیچ ردیفی ساخته نمی‌شود

خرابکاریِ عمدی (ثبت‌شده در گزارش): حذفِ `catalog_url` ⇒ آزمونِ ۱ قرمز؛
گذاشتنِ `price_in = 0` پیش‌فرض در `_catalog_row` ⇒ آزمونِ ۲ قرمز.
"""
import http.server
import json
import os
from pathlib import Path
import socketserver
import sys
import tempfile
import threading

RISHE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RISHE / 'abzar/darvaze/scripts'))

OK, FAIL = 0, 0


def sanj(nom, shar):
    global OK, FAIL
    if shar:
        OK += 1
        print(f'PASS {nom}')
    else:
        FAIL += 1
        print(f'FAIL {nom}')


def server(payload, code=200):
    class Handler(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            body = json.dumps(payload).encode()
            self.send_response(code)
            self.send_header('Content-Length', str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *a):
            pass
    srv = socketserver.TCPServer(('127.0.0.1', 0), Handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, f'http://127.0.0.1:{srv.server_address[1]}/models'


def blok(url, extra=''):
    return f'''[testprov]
noe = "anthropic"
base = "http://127.0.0.1"
pishvand = ""
label = "Test Prov"
catalog_url = "{url}"
catalog_format = "openai"
catalog_prefix = "testprov/"
panel = true
{extra}
'''


tmp = Path(tempfile.mkdtemp(prefix='auto-model-'))
os.environ['OPENCODE_PROVIDERS_FILE'] = str(tmp / 'providers.toml')

catalog = {'object': 'list', 'data': [
    {'id': 'm-one', 'max_model_len': 1000, 'max_output_tokens': 100},
]}
srv1, url1 = server(catalog)
Path(os.environ['OPENCODE_PROVIDERS_FILE']).write_text(blok(url1), encoding='utf8')

import opencode_gateway as g  # noqa: E402

g.RUNTIME = tmp
g.MERGED_CACHE = tmp / 'merged.json'

pish = g.pishfarz_ha()
sanj('بلوکِ تست خوانده می‌شود', 'testprov' in pish)
blok_t = pish['testprov']
rows = g.provider_rows('testprov', blok_t)
sanj('پرووایدرِ تازه یک ردیف می‌دهد', len(rows) == 1)
sanj('شناسه پیشوندِ اعلام‌شده را دارد', rows and rows[0]['id'] == 'testprov/m-one')
sanj('کانتکست از منبعِ زنده می‌آید', rows and rows[0]['context'] == 1000)
sanj('قیمتِ نبوده None است (نه صفرِ ساختگی)', rows and rows[0]['price_in'] is None)
sanj('افورتِ نبوده خالی است', rows and rows[0]['effort'] == [])

# ۳) دادهٔ اعلام‌شده فقط جای خالی را پر می‌کند
extra = '''[testprov.models."m-one"]
name = "M One"
price_in = 1.5
price_out = 2.5
price_cache = 0.1
effort = ["low", "max"]
'''
Path(os.environ['OPENCODE_PROVIDERS_FILE']).write_text(blok(url1, extra), encoding='utf8')
import importlib  # noqa: E402
importlib.reload(g)
g.RUNTIME = tmp
rows = g.provider_rows('testprov', g.pishfarz_ha()['testprov'])
sanj('قیمتِ اعلام‌شده اضافه می‌شود', rows and rows[0]['price_in'] == 1.5)
sanj('افورتِ اعلام‌شده اضافه می‌شود', rows and rows[0]['effort'] == ['low', 'max'])
sanj('کانتکستِ زنده دست‌نخورده می‌ماند', rows and rows[0]['context'] == 1000)

# ۴) خرابیِ منبع ⇒ کشِ قبلی
cache = tmp / 'testprov-models.json'
sanj('کش ساخته شد', cache.exists())
os.utime(cache, (0, 0))
srv404, url404 = server({'detail': 'no'}, 404)
Path(os.environ['OPENCODE_PROVIDERS_FILE']).write_text(blok(url404, extra), encoding='utf8')
importlib.reload(g)
g.RUNTIME = tmp
rows, how = g.live_catalogue('testprov', g.pishfarz_ha()['testprov'])
sanj('خرابی ⇒ how=stale', how == 'stale')
sanj('خرابی ⇒ ردیفِ قبلی می‌ماند', len(rows) == 1 and rows[0]['id'] == 'testprov/m-one')

# ۵) فهرستِ خالی ⇒ هیچ ردیفِ ساختگی
srv_empty, url_empty = server({'object': 'list', 'data': []})
Path(os.environ['OPENCODE_PROVIDERS_FILE']).write_text(blok(url_empty), encoding='utf8')
importlib.reload(g)
g.RUNTIME = tmp
for stale in tmp.glob('*-models.json'):
    stale.unlink()
rows, how = g.live_catalogue('testprov', g.pishfarz_ha()['testprov'])
sanj('فهرستِ خالی ⇒ unavailable', how == 'unavailable')
sanj('فهرستِ خالی ⇒ بی ردیف', rows == [])

srv1.shutdown(); srv404.shutdown(); srv_empty.shutdown()
print(f'جمع: {OK} PASS · {FAIL} FAIL')
sys.exit(1 if FAIL else 0)
