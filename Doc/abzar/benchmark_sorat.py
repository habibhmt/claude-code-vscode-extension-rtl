#!/usr/bin/env python3
"""سرعتِ Asari در برابر OpenCode — با استریمِ واقعی، نه عددِ حافظه.

هر مدل یک بار با خروجیِ ۲۵۶ توکن صدا زده می‌شود؛ TTFT (زمان تا اولین
دلتا) و توکنِ خروجی بر ثانیه اندازه‌گیری می‌شود. هزینه‌اش ناچیز است
(۷۰ ورودی + ۲۵۶ خروجی: Asari ≈ $۰٫۰۰۰۳۸ · OpenCode آف‌پیک ≈ $۰٫۰۰۰۱۶
و در پیک ≈ $۰٫۰۰۰۳۳ — تعرفهٔ `peak x2` خودِ OpenCode) ولی چون شبکه و
پول درگیر است، در `test_all.sh` نیست.

عددهای سند ۶۰ از ردیف‌های `usage.jsonl` (client_harness=benchmark-136)
خوانده می‌شوند، نه از تایمرِ همین اسکریپت؛ تایمر چند ده میلی‌ثانیه تفاوت
دارد و دو معیار قاطی می‌شود.

اجرا: python3 Doc/abzar/benchmark_sorat.py
"""
import json
import time
import urllib.error
import urllib.request

URL = 'http://127.0.0.1:50990/v1/messages'
MODELS = ['asari/deepseek-v4.1-flash-1017', 'deepseek-v4.1-flash']
PROMPT = ('یک متنِ روان و پیوسته دربارهٔ دریای خزر بنویس؛ دست‌کم ۲۵۰ کلمه، '
          'بی فهرست و بی تیتر.')


def run(model):
    body = json.dumps({
        'model': model, 'max_tokens': 256, 'stream': True,
        'messages': [{'role': 'user', 'content': PROMPT}],
    }).encode()
    request = urllib.request.Request(URL, data=body, headers={
        'content-type': 'application/json',
        'anthropic-version': '2023-06-01',
        'X-Harness': 'benchmark-136',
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
        return {'model': model, 'error': f'HTTP {error.code}: {error.read()[:200]!r}'}
    except (urllib.error.URLError, OSError) as error:
        return {'model': model, 'error': str(error)[:200]}
    total = time.monotonic() - started
    stream = (last - first) if (first is not None and last is not None) else 0.0
    if not output_tokens:
        output_tokens = max(1, len(''.join(text).split()))  # تقریبِ کلمه، فقط وقتی usage نیامد
    return {
        'model': model,
        'ttft_s': round(first or 0.0, 3),
        'stream_s': round(stream, 3),
        'total_s': round(total, 3),
        'output_tokens': output_tokens,
        'tok_per_s_total': round(output_tokens / total, 1) if total else 0.0,
        'tok_per_s_stream': round(output_tokens / stream, 1) if stream > 0 else 0.0,
    }


def main():
    rows = [run(model) for model in MODELS]
    print('| مدل | TTFT | stream | کل | خروجی | کل tok/s | تولید tok/s |')
    print('|---|---:|---:|---:|---:|---:|---:|')
    for row in rows:
        if 'error' in row:
            print(f"| `{row['model']}` | — | — | — | — | — | ❌ {row['error']} |")
        else:
            print(f"| `{row['model']}` | {row['ttft_s']} | {row['stream_s']} | "
                  f"{row['total_s']} | {row['output_tokens']} | "
                  f"{row['tok_per_s_total']} | {row['tok_per_s_stream']} |")
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
