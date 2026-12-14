#!/usr/bin/env python3
"""سرعتِ Asari در برابر OpenCode — با استریمِ واقعی و ۵ اجرای اندازه‌گیری‌شده.

چرا ۵ اجرا: عددِ تک‌اجرا (n=1) با یک کندیِ شبکه جابه‌جا می‌شود؛ سندِ ۶۰ با دو
اجرا چهار روایتِ مختلف داشت (۲٫۶۷× تا ۹٫۹×). این‌جا ۱ اجرای گرم‌کردن دور
ریخته می‌شود و میانهٔ ۵ اجرا گزارش می‌شود، با تفکیکِ سه زمانِ خودِ دروازه:
upload_ms (اتصال) · wait_ms (انتظار تا اولین بایت) · stream_ms (تولیدِ توکن).
هزینهٔ هر اجرا از ردیفِ همان اجرا در usage.jsonl خوانده می‌شود (list_cost)،
نه تخمین.

اجرا: python3 Doc/abzar/benchmark_sorat.py
"""
import datetime
import json
import statistics
import time
import urllib.error
import urllib.request
from pathlib import Path

URL = 'http://127.0.0.1:50990/v1/messages'
MODELS = ['asari/deepseek-v4.1-flash-1017', 'deepseek-v4.1-flash']
PROMPT = ('یک متنِ روان و پیوسته دربارهٔ دریای خزر بنویس؛ دست‌کم ۲۵۰ کلمه، '
          'بی فهرست و بی تیتر.')
RUNS = 5
USAGE = Path(__file__).resolve().parents[2] / 'abzar/darvaze/.runtime/opencode-go/usage.jsonl'
HARNESS = 'benchmark-136'


def run(model):
    body = json.dumps({
        'model': model, 'max_tokens': 256, 'stream': True,
        'messages': [{'role': 'user', 'content': PROMPT}],
    }).encode()
    request = urllib.request.Request(URL, data=body, headers={
        'content-type': 'application/json',
        'anthropic-version': '2023-06-01',
        'X-Harness': HARNESS,
        'X-Workspace': '/tmp',
    })
    started = time.monotonic()
    first = None
    last = None
    output_tokens = 0
    text = []
    try:
        with urllib.request.urlopen(request, timeout=240) as response:
            for raw in response:
                line = raw.decode('utf-8', 'replace').strip()
                if not line.startswith('data:'):
                    continue
                data = line[5:].strip()
                if data == '[DONE]':
                    break
                try:
                    event = json.loads(data)
                except ValueError:
                    continue
                kind = event.get('type')
                if kind == 'content_block_delta':
                    now = time.monotonic() - started
                    if first is None:
                        first = now
                    last = now
                    delta = event.get('delta') or {}
                    if delta.get('type') == 'text_delta':
                        text.append(delta.get('text') or '')
                elif kind == 'message_start':
                    usage = (event.get('message') or {}).get('usage') or {}
                    output_tokens = usage.get('output_tokens') or output_tokens
                elif kind == 'message_delta':
                    usage = event.get('usage') or {}
                    output_tokens = usage.get('output_tokens') or output_tokens
    except urllib.error.HTTPError as error:
        return {'model': model, 'error': 'HTTP ' + str(error.code)}
    except (urllib.error.URLError, OSError) as error:
        return {'model': model, 'error': str(error)[:200]}
    total = time.monotonic() - started
    stream = (last - first) if (first is not None and last is not None) else 0.0
    if not output_tokens:
        output_tokens = max(1, len(''.join(text).split()))
    return {'model': model, 'ttft_s': round(first or 0.0, 3),
            'stream_s': round(stream, 3), 'total_s': round(total, 3),
            'output_tokens': output_tokens}


def rows_since(since_iso):
    out = []
    if not USAGE.exists():
        return out
    for line in USAGE.read_text(encoding='utf-8', errors='replace').splitlines():
        try:
            row = json.loads(line)
        except ValueError:
            continue
        if row.get('client_harness') != HARNESS:
            continue
        if str(row.get('time_utc') or '') < since_iso:
            continue
        out.append(row)
    return out


def med(values):
    values = [v for v in values if isinstance(v, (int, float))]
    return round(statistics.median(values), 3) if values else None


def main():
    since = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    for model in MODELS:            # گرم‌کردن، دور ریخته می‌شود
        warm = run(model)
        if 'error' in warm:
            print('گرم‌کردنِ ' + model + ' خطا داد: ' + warm['error'])
    for i in range(RUNS):
        for model in MODELS:
            row = run(model)
            print('  اجرا %d/%d · %s · %s' % (i + 1, RUNS, model,
                                              row.get('error') or str(row['total_s']) + 's'),
                  flush=True)
    time.sleep(2)                   # ردیف‌های دروازه بنشینند
    usage = rows_since(since)
    print()
    print('| مدل | upload (میانه) | wait (میانه) | stream (میانه) | کل (میانه) | تولید tok/s | کل tok/s | هزینهٔ ۵ اجرا |')
    print('|---|---:|---:|---:|---:|---:|---:|---:|')
    summary = {}
    for model in MODELS:
        mine = [r for r in usage if r.get('provider') ==
                ('asari' if model.startswith('asari/') else 'opencode')]
        mine = mine[-RUNS:]
        up = med([r.get('upload_ms') for r in mine])
        wait = med([r.get('wait_ms') for r in mine])
        stream = med([r.get('stream_ms') for r in mine])
        total_ms = med([r.get('duration_ms') for r in mine])
        tokens = med([r.get('output') for r in mine])
        cost = sum(float(r.get('list_cost') or 0) for r in mine)
        prod = round(tokens / (stream / 1000), 1) if stream and tokens else None
        whole = round(tokens / (total_ms / 1000), 1) if total_ms and tokens else None
        summary[model] = {'wait': wait, 'stream': stream, 'total': total_ms}
        print('| `' + model + '` | %s ms | %s ms | %s ms | %s ms | %s | %s | $%s |'
              % (up, wait, stream, total_ms, prod, whole, round(cost, 7)))
    if len(summary) == 2:
        a, o = summary[MODELS[0]], summary[MODELS[1]]
        if a['stream'] and o['stream']:
            print('\nنسبتِ تولید (stream): **%s×** · نسبتِ کل: **%s×** · اختلافِ wait: **%s ms**'
                  % (round(o['stream'] / a['stream'], 2), round(o['total'] / a['total'], 2),
                     round(o['wait'] - a['wait'])))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
