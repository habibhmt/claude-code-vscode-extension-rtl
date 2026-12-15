#!/usr/bin/env python3
"""آزمونِ masraf-jam روی کپیِ جدا — هیچ‌وقت به فایلِ زنده دست نمی‌زند.

هر ادعا با یک خرابکاریِ عمدی سنجیده می‌شود (قاعدهٔ CLAUDE.md: سبزِ بی‌خرابکاری حساب نیست).
دروازه و API اعتبار با سرورِ ساختگیِ محلی جای‌گزین می‌شوند تا آزمون به شبکه وابسته نباشد.
اجرا: /opt/homebrew/bin/python3 Doc/abzar/test_masraf_jam.py
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = Path(os.environ.get('MASAF_SCRIPT') or ROOT / 'abzar/darvaze/scripts/masraf_jam.py')
LIVE = ROOT / 'abzar/darvaze/.runtime/opencode-go/usage.jsonl'
PROVIDERS_FILE = None

failures = []
CREDIT = {'total_credits': 200.0, 'total_usage': 100.0}
GATEWAY_UP = {'on': True}

GATEWAY_BODY = {
    'fetched_at': '2026-11-26T02:00:00Z', 'month': '2026-11',
    'usage': {'rolling': {'percent': 1}, 'weekly': {'percent': 37},
              'monthly': {'percent': 22}},
    'per_model': {
        'deepseek-v4.1-flash': {'provider': 'opencode', 'requests': 10,
                                'list_cost': 10.0, 'monthly_cap': 200.0},
        'deepseek/deepseek-v4.1-flash-1017': {'provider': 'opencode', 'requests': 2,
                                              'list_cost': 0.0},
        'google/gemini-2.5-flash': {'provider': 'openrouter', 'requests': 3,
                                    'list_cost': 0.5},
    },
    'honesty': {'unpriced_requests': 0}, 'caps': {'deepseek-v4.1-flash': 200.0},
}


def check(name, condition, detail=''):
    if condition:
        print(f'  ✅ {name}')
    else:
        failures.append(name)
        print(f'  ❌ {name} {detail}')


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):                                  # noqa: N802 — نامِ stdlib
        if self.path.startswith('/local/usage.json'):
            if not GATEWAY_UP['on']:
                self.send_response(503)
                self.end_headers()
                return
            body = json.dumps(GATEWAY_BODY).encode()
        elif self.path.startswith('/activity'):
            body = json.dumps({'data': [
                {'date': '2026-11-25 00:00:00', 'model_permaslug': 'deepseek/deepseek-v4.1-flash',
                 'usage': 0.5, 'requests': 10},
                {'date': '2026-11-25 00:00:00', 'model_permaslug': 'google/gemini-2.5-flash',
                 'usage': 0.25, 'requests': 2},
                {'date': '2026-11-24 00:00:00', 'model_permaslug': 'deepseek/deepseek-v4.1-flash',
                 'usage': 0.125, 'requests': 1},
            ]}).encode()
        elif self.path.startswith('/credits'):
            body = json.dumps({'data': CREDIT}).encode()
        else:
            self.send_response(404)
            self.end_headers()
            return
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


def serve():
    server = HTTPServer(('127.0.0.1', 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server, f'http://127.0.0.1:{server.server_port}'


def run(usage, out, env_file, base, env_extra=None):
    env = dict(os.environ, MASAF_USAGE=str(usage), MASAF_OUT=str(out),
               MASAF_ENV=str(env_file), MASAF_GATEWAY=base,
               MASAF_PROVIDERS=str(PROVIDERS_FILE),
               MASAF_CREDITS_URL=base + '/credits',
               MASAF_ACTIVITY_URL=base + '/activity',
               MASAF_SESSIONS=str(out / 'no-sessions'),
               MASAF_PROJECTS=str(out / 'no-projects'),
               MASAF_DSH_SESSIONS=str(out / 'no-dsh-sessions'),
               MASAF_DSH_STATE=str(out / 'dsh-state.json'),
               MASAF_PRICING=str(out / 'no-pricing.json'))
    env.update(env_extra or {})
    return subprocess.run([sys.executable, str(SCRIPT)], env=env,
                          capture_output=True, text=True, timeout=180)


def rows(path):
    if not path.exists():
        return []
    return [json.loads(l) for l in path.read_text(encoding='utf-8').splitlines() if l.strip()]


def summary(out):
    return json.loads((out / 'truth-summary.json').read_text(encoding='utf-8'))


def main():
    global PROVIDERS_FILE
    tmp = Path(tempfile.mkdtemp(prefix='masraf-test-'))
    server, base = serve()
    try:
        providers_file = tmp / 'providers.toml'
        providers_file.write_text('[asari]\ncredit_usd = 100.0\n', encoding='utf-8')
        PROVIDERS_FILE = providers_file
        source = [l for l in LIVE.read_text(encoding='utf-8').splitlines() if l.strip()]
        # ۲۰۰ ردیفِ اول + دو ردیفِ کاملاً یکسان (همان چیزی که کلیدِ هشی را تکراری می‌کرد)
        sample = source[:200]
        duplicate = json.loads(sample[-1])
        duplicate.pop('req_id', None)
        sample.append(json.dumps(duplicate))
        sample.append(json.dumps(duplicate))
        # یک ردیفِ واقعیِ Asari تا سبدِ سوم و مصرفش هم در همان گذر سنجیده شود.
        asari = next((l for l in source
                      if '"provider": "asari"' in l and '"status": 200' in l), None)
        asari_row = None
        if asari:
            sample.append(asari)
            asari_row = json.loads(asari)
        # یک ردیفِ واقعیِ بی‌توکن (client_gone/stream_error) تا سقفِ خوش‌بینانه سنجیده شود.
        # ردیفِ بی‌توکن کلیدِ input/output را اصلاً ندارد (نوشته نمی‌شود)؛ جست‌وجوی
        # متنیِ '"input": null' همیشه None می‌داد و assertion بعدش 0 == 0 سبز می‌شد
        # (سنجیده ۱۰ دسامبر ۲۰۲۶).
        asari_no_tokens = next((l for l in source
                                if '"provider": "asari"' in l
                                and '"status": 200' in l
                                and json.loads(l).get('input') is None
                                and json.loads(l).get('output') is None), None)
        if asari_no_tokens:
            sample.append(asari_no_tokens)
        usage = tmp / 'usage.jsonl'
        usage.write_text('\n'.join(sample) + '\n', encoding='utf-8')
        out = tmp / 'out'
        env_file = tmp / 'env'                   # کلیدِ ساختگی: سرورِ محلی مقدارش را نمی‌سنجد
        env_file.write_text('OPENROUTER_MANAGEMENT_KEY=dummy\n', encoding='utf-8')

        print('۱) اجرای اول — همهٔ ردیف‌ها یک‌بار نوشته می‌شوند')
        result = run(usage, out, env_file, base)
        truth = rows(out / 'truth.jsonl')
        check('کدِ خروج ۰', result.returncode == 0, result.stdout + result.stderr)
        check('تعداد ردیف = تعدادِ خام', len(truth) == len(sample),
              f'{len(truth)} در برابر {len(sample)}')

        print('۲) اجرای دوم — هیچ ردیفِ تکراری، حتی با ردیف‌های همسان در منبع')
        run(usage, out, env_file, base)
        truth = rows(out / 'truth.jsonl')
        check('تعداد ثابت ماند', len(truth) == len(sample), str(len(truth)))
        keys = [r['req_id'] for r in truth]
        check('کلیدها یکتا هستند (کلید = سطرِ منبع)', len(set(keys)) == len(keys),
              f'{len(keys)} ردیف، {len(set(keys))} کلید')
        check('کلید با شمارهٔ سطر می‌خواند',
              truth[0]['req_id'] == 'src:1' and truth[-1]['req_id'] == f'src:{len(sample)}',
              f"{truth[0]['req_id']} … {truth[-1]['req_id']}")

        print('۳) خلاصه — بی جمعِ کل، دو بخشِ جدا، اعتبارِ زنده')
        raw_summary = (out / 'truth-summary.json').read_text(encoding='utf-8')
        data = json.loads(raw_summary)
        # قاعدهٔ سند ۵۳: در سطحِ اول هیچ «جمعِ کل» نیست که دو منبع را قاطی کند.
        check('جمعِ کلِ ساختگی در سطحِ اول نیست',
              'total' not in data and 'sum' not in data, str(list(data)))
        check('دو بخشِ جدا هست', 'openrouter_cash' in data and 'opencode_subscription' in data)
        check('سبدِ سومِ Asari هست', 'asari_credit' in data)
        ac = data.get('asari_credit') or {}
        check('سقفِ Asari از providers.toml', ac.get('credit_total') == 100.0,
              json.dumps(ac, ensure_ascii=False)[:200])
        expected_asari = round((asari_row or {}).get('list_cost') or 0.0, 6)
        check('مصرفِ Asari از ردیفِ دروازه',
              abs((ac.get('credit_used_gateway') or 0) - expected_asari) < 1e-12,
              str(ac.get('credit_used_gateway')))
        check('مانده = ۱۰۰ − مصرف',
              abs((ac.get('credit_remaining_gateway') or 0) - (100.0 - expected_asari)) < 1e-9,
              str(ac.get('credit_remaining_gateway')))
        check('پوشش صادق است',
              ac.get('coverage') == 'gateway+dsh_session_readonly'
              and ac.get('missing_harnesses') == ['opencode', 'codex']
              and 'DSH' in (ac.get('note') or ''),
              json.dumps(ac, ensure_ascii=False)[:200])
        check('ردیفِ بی‌توکن جدا شمرده شد',
              ac.get('no_token_rows') == (1 if asari_no_tokens else 0),
              json.dumps(ac, ensure_ascii=False)[:200])
        cash = data['openrouter_cash']
        check('اعتبار از APIِ زنده', cash['credit_remaining'] == 100.0
              and cash['credit_source'] == 'live', str(cash['credit_remaining']))
        check('ساختارِ هزینهٔ هر تماس (فاز ۰٫۶) حاضر و مستند است',
              isinstance(cash['per_call_cost'], dict)
              and 'priced_rows' in cash['per_call_cost']
              and cash['per_call_note'] != '')
        check('هزینهٔ امروز از اختلافِ total_usage است',
              cash['spent_since_midnight_usd'] == 0.0 and cash['spent_source'] == 'live',
              str(cash['spent_since_midnight_usd']))
        activity = cash['activity']
        check('پولِ نقد به تفکیکِ مدل از APIِ activity',
              activity['last_date'] == '2026-11-25' and activity['last_day']['usd'] == 0.75,
              json.dumps(activity)[:200])
        check('ترتیبِ مدل‌ها گران‌ترین اول',
              list(activity['last_day']['models'])[0] == 'deepseek/deepseek-v4.1-flash')
        check('تاریخِ activity «امروز» جا زده نشود', 'today' not in activity)

        print('۳٫۱) خرابکاریِ عمدی: سقفِ Asari عوض شود')
        providers_file.write_text('[asari]\ncredit_usd = 50.0\n', encoding='utf-8')
        run(usage, out, env_file, base)
        ac = summary(out).get('asari_credit') or {}
        check('سقفِ تازه دیده شد', ac.get('credit_total') == 50.0,
              json.dumps(ac, ensure_ascii=False)[:200])
        providers_file.write_text('[asari]\n', encoding='utf-8')
        run(usage, out, env_file, base)
        ac = summary(out).get('asari_credit') or {}
        check('بی‌سقف ⇒ None با دلیل، نه صفر',
              ac.get('credit_total') is None and ac.get('credit_source') is None,
              json.dumps(ac, ensure_ascii=False)[:200])
        providers_file.write_text('[asari]\ncredit_usd = 100.0\n', encoding='utf-8')

        print('۴) عددِ کهنه نمی‌ماند: total_usage بالا می‌رود ⇒ هزینهٔ امروز بالا می‌رود')
        CREDIT['total_usage'] = 100.5
        run(usage, out, env_file, base)
        check('هزینهٔ امروز ۰٫۵ شد',
              summary(out)['openrouter_cash']['spent_since_midnight_usd'] == 0.5,
              str(summary(out)['openrouter_cash']['spent_since_midnight_usd']))

        print('۵) تبِ OpenCode از دروازه — با سقف، بی مدلِ تکراری')
        detail = summary(out)['opencode']
        check('مبدأ دروازه است', detail['source'] == 'gateway', str(detail.get('error')))
        check('مدلِ اوپن‌روتری بیرون رانده شد',
              'google/gemini-2.5-flash' not in detail['per_model'])
        deep = detail['per_model'].get('deepseek-v4.1-flash', {})
        check('اسمِ تکراری روی اصلی تا شد', 'deepseek/deepseek-v4.1-flash-1017'
              not in detail['per_model'] and deep.get('requests') == 12, json.dumps(deep))
        check('درصدِ مصرف حساب شد', deep.get('used_percent') == 5.0, str(deep.get('used_percent')))
        check('پنجره‌ها رسیدند', detail['usage']['weekly']['percent'] == 37)

        print('۶) خرابکاریِ عمدی: دروازه بخوابد ⇒ عددِ کهنه نماند')
        GATEWAY_UP['on'] = False
        result = run(usage, out, env_file, base)
        detail = summary(out)['opencode']
        check('کدِ خروج باز هم ۰ (سرویس نمی‌میرد)', result.returncode == 0, result.stdout)
        check('source تهی و خطا نوشته شد', detail['source'] is None and detail['error'],
              json.dumps(detail)[:200])
        check('per_model کهنه نماند', 'per_model' not in detail)
        GATEWAY_UP['on'] = True

        print('۷) خرابکاریِ عمدی: ردیفِ آخرِ truth پاک شود (کرشِ وسطِ نوشتن)')
        lines = (out / 'truth.jsonl').read_text(encoding='utf-8').splitlines()
        (out / 'truth.jsonl').write_text('\n'.join(lines[:-1]) + '\n', encoding='utf-8')
        run(usage, out, env_file, base)
        check('ردیفِ گم‌شده برگشت', len(rows(out / 'truth.jsonl')) == len(sample),
              f'{len(rows(out / "truth.jsonl"))} در برابر {len(sample)}')

        print('۸) خرابکاریِ عمدی: فایلِ مصرف غایب')
        usage.rename(tmp / 'usage-off.jsonl')
        result = run(usage, out, env_file, base)
        check('کدِ خروج ۱ (نه سکوت)', result.returncode == 1, result.stdout)
        check('خلاصه دست‌نخورده ماند', len(rows(out / 'truth.jsonl')) == len(sample))
        (tmp / 'usage-off.jsonl').rename(usage)

        print('۹) خرابکاریِ عمدی: JSON خراب در خلاصه')
        (out / 'truth-summary.json').write_text('{خراب', encoding='utf-8')
        run(usage, out, env_file, base)
        check('خلاصه سالم بازنویسی شد', summary(out)['writer'] == 'masraf-jam')

        print('۱۰) بی‌کلیدِ مدیریت ⇒ اعتبار «—» با دلیل، نه صفر')
        empty_env = tmp / 'no-env'
        empty_env.write_text('', encoding='utf-8')
        run(usage, out, empty_env, base)
        cash = summary(out)['openrouter_cash']
        check('اعتبار null با دلیل', cash['credit_remaining'] is None
              and cash['credit_source'] == 'no_management_key', str(cash['credit_source']))
        check('هزینهٔ امروز هم null، نه ۰ ساختگی',
              cash['spent_since_midnight_usd'] is None and cash['spent_source'] == 'credit_unavailable')

        print('۱۱) سطرِ نیمه‌نوشته گم نمی‌شود (باگِ ۲۹ نوامبر: continue ⇒ سطرِ N برای همیشه می‌رفت)')
        base_rows = rows(out / 'truth.jsonl')
        n = len(base_rows)
        good = json.loads(sample[0])
        good['session_id'] = 'half-line-probe'
        usage.write_text('\n'.join(sample) + '\n{"half": \n' + json.dumps(good) + '\n', encoding='utf-8')
        run(usage, out, env_file, base)
        written = rows(out / 'truth.jsonl')
        check('سرِ سطرِ خراب ایستاد و بعدی‌اش را ننوشت', len(written) == n,
              f'{len(written)} در برابر {n}')
        # نویسنده سطرِ نیمه‌کاره را کامل می‌کند ⇒ همان سطر و بعدی‌اش می‌آیند
        usage.write_text('\n'.join(sample) + '\n' + json.dumps(good) + '\n' + json.dumps(good) + '\n',
                         encoding='utf-8')
        run(usage, out, env_file, base)
        written = rows(out / 'truth.jsonl')
        check('سطرِ نیمه‌نوشته هم برگشت، بی فاصله', len(written) == n + 2
              and [r['req_id'] for r in written][-2:] == [f'src:{n+1}', f'src:{n+2}'],
              f'{len(written)} در برابر {n + 2}')
        usage.write_text('\n'.join(sample) + '\n', encoding='utf-8')

        print('۱۲) مرزِ ماه با ساعتِ تهران — نه با رشتهٔ UTC')
        import datetime
        TEHRAN = datetime.timezone(datetime.timedelta(hours=3, minutes=30))
        first_next = (datetime.datetime.now(datetime.timezone.utc).astimezone(TEHRAN)
                      .replace(day=1) + datetime.timedelta(days=32)).replace(day=1)
        edge = (first_next.replace(hour=1)).astimezone(datetime.timezone.utc)
        # تازه‌سازیِ truth از صفر: وگرنه src ِ ردیف‌های آزمون از شمارِ فعلی کمتر است و
        # append_new اصلاً نمی‌خواندشان (تله‌ای که همین آزمون را پوچ می‌کرد).
        (out / 'truth.jsonl').unlink()
        usage.write_text('\n'.join(sample) + '\n', encoding='utf-8')
        run(usage, out, env_file, base)
        before = summary(out)['opencode_subscription']
        probe = json.loads(sample[0])
        probe.update({'time_utc': edge.strftime('%Y-%m-%dT%H:%M:%SZ'), 'session_id': 'month-edge',
                      'provider': 'opencode', 'status': 200, 'list_cost': 5.0,
                      'model': 'deepseek-v4.1-flash'})
        # ردیفِ اوپن‌روتر باید در همین ماه باشد، وگرنه مرزِ ماه قبل از فیلترِ provider
        # آن را می‌اندازد و آزمونِ فیلتر پوچ می‌شود (همین تله اولش سبزِ دروغ داد).
        other = dict(probe, provider='openrouter', session_id='provider-probe', list_cost=7.0,
                     time_utc=datetime.datetime.now(datetime.timezone.utc)
                     .strftime('%Y-%m-%dT%H:%M:%SZ'))
        usage.write_text('\n'.join(sample) + '\n' + json.dumps(probe) + '\n' + json.dumps(other) + '\n',
                         encoding='utf-8')
        run(usage, out, env_file, base)
        after = summary(out)['opencode_subscription']
        check('ردیفِ ماهِ بعد در جمعِ این ماه نیامد',
              after['month_requests'] == before['month_requests'],
              f"{after['month_requests']} در برابر {before['month_requests']}")
        check('ردیفِ اوپن‌روتر در جمعِ اشتراک نیامد',
              after['month_cost_list'] == before['month_cost_list'],
              f"{after['month_cost_list']} در برابر {before['month_cost_list']}")
        usage.write_text('\n'.join(sample) + '\n', encoding='utf-8')

        print('۱۳) عنوانِ کش‌شدهٔ «» بعد از انقضا دوباره خوانده می‌شود')
        projects = tmp / 'projects'
        (projects / '-x').mkdir(parents=True)
        probe_sid = 'titles-probe'
        (projects / '-x' / f'{probe_sid}.jsonl').write_text(
            json.dumps({'type': 'user', 'message': {'content': 'عنوانِ تازه'}}) + '\n',
            encoding='utf-8')
        titled = json.loads(sample[0])
        titled.update({'session_id': probe_sid, 'model': 'deepseek-v4.1-flash',
                       'provider': 'opencode', 'status': 200, 'list_cost': 0.5,
                       'time_utc': datetime.datetime.now(datetime.timezone.utc)
                       .strftime('%Y-%m-%dT%H:%M:%SZ')})
        usage.write_text('\n'.join(sample) + '\n' + json.dumps(titled) + '\n', encoding='utf-8')
        (out / 'truth.jsonl').unlink()          # بازخوانیِ کامل تا ردیفِ آزمون واقعاً دیده شود
        titles = out / 'chat-titles.json'
        titles.write_text(json.dumps({'at': '2026-01-01T00:00:00+00:00',
                                      'titles': {probe_sid: ''}}), encoding='utf-8')
        run(usage, out, env_file, base, {'MASAF_PROJECTS': str(projects)})
        detail = json.loads((out / 'chat-detail.json').read_text(encoding='utf-8'))
        got = [s for s in detail['sessions'] if s['session_id'] == probe_sid]
        check('عنوانِ تهی دوباره خوانده شد', bool(got) and got[0]['title'] == 'عنوانِ تازه',
              json.dumps(got)[:160])
        # کشِ تازه هنوز باید کار کند: «» ِ تازه دوباره خوانده نمی‌شود (وگرنه هر ۳۰ ثانیه ۷۱۸ فایل)
        import time as _t
        titles.write_text(json.dumps({'at': datetime.datetime.now(datetime.timezone.utc).isoformat(),
                                      'titles': {probe_sid: ''}}), encoding='utf-8')
        (out / 'truth.jsonl').unlink()
        run(usage, out, env_file, base, {'MASAF_PROJECTS': str(projects)})
        detail = json.loads((out / 'chat-detail.json').read_text(encoding='utf-8'))
        got = [s for s in detail['sessions'] if s['session_id'] == probe_sid]
        check('کشِ تازه دست‌نخورده ماند', bool(got) and got[0]['title'] == '', json.dumps(got)[:160])

        print('۱۴) پوشهٔ چت از سرآیندِ ردیف، وقتی فایلِ سشن نیست')
        ws = json.loads(sample[0])
        ws.update({'session_id': 'ws-probe', 'masir_workspace': '/w/proj', 'model': 'deepseek-v4.1-flash',
                   'provider': 'opencode', 'status': 200, 'list_cost': 0.25,
                   'time_utc': datetime.datetime.now(datetime.timezone.utc)
                   .strftime('%Y-%m-%dT%H:%M:%SZ')})
        usage.write_text('\n'.join(sample) + '\n' + json.dumps(ws) + '\n', encoding='utf-8')
        (out / 'truth.jsonl').unlink()
        run(usage, out, env_file, base, {'MASAF_PROJECTS': str(projects)})
        detail = json.loads((out / 'chat-detail.json').read_text(encoding='utf-8'))
        got = [s for s in detail['sessions'] if s['session_id'] == 'ws-probe']
        check('cwd از سرآیندِ نوبت آمد', bool(got) and got[0]['cwd'] == '/w/proj', json.dumps(got)[:160])
        folders = {f['label'] for f in detail['folders']}
        check('پوشه هم همان مسیر شد', '/w/proj' in folders, str(folders)[:160])

        print('۱۵) فیدِ تبِ Calls و ستونِ اپ (فاز ۱ و ۴ سند ۵۳)')
        app_row = dict(ws, session_id='app-probe', app='vscode', masir_workspace='')
        usage.write_text('\n'.join(sample) + '\n' + json.dumps(ws) + '\n'
                         + json.dumps(app_row) + '\n', encoding='utf-8')
        (out / 'truth.jsonl').unlink()
        run(usage, out, env_file, base, {'MASAF_PROJECTS': str(projects)})
        feed = json.loads((out / 'calls.json').read_text(encoding='utf-8'))
        check('فید ساخته شد و کلِ ردیف‌ها را شمرد', feed['total_rows'] == len(sample) + 2,
              f"{feed['total_rows']} در برابر {len(sample) + 2}")
        check('تازه‌ترین اول', feed['rows'][0]['req_id'] == f'src:{len(sample) + 2}',
              str(feed['rows'][0]['req_id']))
        check('اپ از سرآیند ثبت شد', feed['rows'][0]['app'] == 'vscode'
              and feed['rows'][0]['attribution'] == 'app_header',
              str(feed['rows'][0].get('app')))
        check('ردیفِ بی‌اپ «before_app_header» می‌ماند',
              feed['rows'][1]['attribution'] == 'before_app_header', str(feed['rows'][1]))
        s_all = summary(out)['attribution']
        # عدد از خودِ نمونه حساب می‌شود، نه ثابتِ ۱: ردیفِ Asariِ افزوده هم ممکن
        # است app داشته باشد و آزمون را الکی قرمز کند (۱۰ دسامبر ۲۰۲۶).
        # truth در چند فازِ همین آزمون انباشته می‌شود؛ ردیفِ app‌دارِ فازهای قبل هم
        # شمرده می‌شود. مهم این است که app ثبت شود، نه عددِ ثابت (۱۰ دسامبر ۲۰۲۶).
        check('شمارندهٔ ردیف‌های دارای اپ', s_all['rows_with_app'] >= 1, json.dumps(s_all))
        check('ردیف‌های بی‌اپ هم شمرده می‌شوند', s_all['rows_before_app_header'] >= 1,
              json.dumps(s_all))
        print('۱۶) خوانندهٔ فقط‌خواندنیِ DSH: بدون دیمن، با req_id یکتا و بی‌تکرار حتی با پاک‌شدن state')
        try:
            from compression import zstd
            dsh_sessions = tmp / 'dsh-sessions'
            sp = dsh_sessions / '--w--' / 'session-dshtest' / 'session.v4.jsonl.zstd'
            sp.parent.mkdir(parents=True, exist_ok=True)
            def dsh_event(seq, inp, out, cache):
                return json.dumps({'type': 'assistant/message', 'seq': seq, 'time': 1765000000000 + seq,
                                   'data': {'message': {'role': 'assistant', 'source': {
                                       'provider': 'asari', 'model': 'deepseek-v4.1-flash-1214'}},
                                       'usage': {'inputTokens': inp, 'outputTokens': out, 'cacheReadTokens': cache}}})
            lines = [json.dumps({'type': 'session', 'id': 'session-dshtest', 'cwd': '/w/x'}),
                     dsh_event(1, 1000000, 1000000, 0),
                     dsh_event(2, 1000000, 0, 1000000)]
            sp.write_bytes(zstd.compress(('\n'.join(lines) + '\n').encode()))
            pricing_file = tmp / 'pricing.json'
            pricing_file.write_text(json.dumps({'asari': {'deepseek-v4.1-flash-1214': {'in': 0.35, 'cache': 0.007, 'out': 1.4}}}), encoding='utf-8')
            usage_empty = tmp / 'usage-dsh-empty.jsonl'
            usage_empty.write_text('', encoding='utf-8')
            out_dsh = tmp / 'out-dsh'
            env_dsh = {'MASAF_DSH_SESSIONS': str(dsh_sessions), 'MASAF_DSH_STATE': str(out_dsh / 'dsh-state.json'),
                       'MASAF_PRICING': str(pricing_file)}
            res = run(usage_empty, out_dsh, env_file, base, env_dsh)
            truth_dsh = rows(out_dsh / 'truth.jsonl')
            check('کد خروج ۰ و دو ردیف از لاگ DSH خوانده شد', res.returncode == 0 and len(truth_dsh) == 2, str(len(truth_dsh)))
            check('req_id یکتا به شکل dsh:<session>:<seq>', [r['req_id'] for r in truth_dsh] == ['dsh:session-dshtest:1', 'dsh:session-dshtest:2'], str([r.get('req_id') for r in truth_dsh]))
            check('هزینه از pricing.json حساب شد', abs(truth_dsh[0]['cost_list'] - 1.75) < 1e-9 and abs(truth_dsh[1]['cost_list'] - 0.357) < 1e-9, str([r.get('cost_list') for r in truth_dsh]))
            run(usage_empty, out_dsh, env_file, base, env_dsh)
            check('اجرای دوم ردیف تکراری نمی‌سازد', len(rows(out_dsh / 'truth.jsonl')) == 2)
            (out_dsh / 'dsh-state.json').unlink(missing_ok=True)
            run(usage_empty, out_dsh, env_file, base, env_dsh)
            check('با پاک‌شدن state هم از req_idهای truth جلوگیری از تکرار می‌شود', len(rows(out_dsh / 'truth.jsonl')) == 2)
            check('usage.jsonl دست‌نخورده ماند', usage_empty.read_text() == '')
        except Exception as e:
            check('آزمون DSH بدون خطا', False, str(e))
    finally:
        server.shutdown()
        shutil.rmtree(tmp, ignore_errors=True)

    print(f"\n{'FAILED: ' + ', '.join(failures) if failures else 'all passed'}")
    return 1 if failures else 0


if __name__ == '__main__':
    raise SystemExit(main())
