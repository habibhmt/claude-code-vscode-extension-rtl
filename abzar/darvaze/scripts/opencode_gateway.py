#!/usr/bin/env python3
"""Local gateway in front of OpenCode Go, for the Windsurf slot.

Why it exists (measured ۲۲ نوامبر ۲۰۲۶):
  1. Claude Code's model picker can discover a gateway's models, but it keeps
     only ids that start with `claude-` — a four-model fixture of
     (x-alpha, claude-test-1, gpt-9, deepseek-x) cached exactly one entry.
     OpenCode's real ids (deepseek-v4.1-flash, glm-5.3 …) would all vanish.
     So this gateway publishes each model as `claude-oc-<id>` with the human
     name in display_name, and strips the prefix on the way back.
  2. Go exposes only aggregate windows (/v1/usage: rolling, weekly, monthly).
     Per-model spend is not published, so it is measured here from every
     response's `usage.opencode.list_cost` and written to usage.jsonl.
  3. It also drops any incoming credential and adds the bearer token itself,
     so a leftover Anthropic `x-api-key` never leaves the Mac.
"""
import http.server
import json
import os
import fcntl
from pathlib import Path
import re
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid

import ctypes

try:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import deepseek_tokens as _deepseek_tokens
except Exception:
    _deepseek_tokens = None


def local_count_tokens(body):
    """شمارشِ محلیِ توکن برای `/v1/messages/count_tokens` وقتی مدل در دروازه نیست
    (مثل پیش‌شمارش‌های داخلیِ `claude-fable-5-2` در کلود کد که ۱۴×۲ خطای ۴۰۰
    می‌ساختند — فاز ۰٫۵ سند ۵۳). هیچ درخواستی از مک بیرون نمی‌رود."""
    if _deepseek_tokens is None:
        return max(1, len(json.dumps(body, ensure_ascii=False)) // 4), False
    exact_n = _deepseek_tokens.count(body)
    if exact_n is not None:
        return exact_n, True
    return _deepseek_tokens.estimate(body), False

# خوانندهٔ TOML: از ۳٫۱۱ در کتابخانهٔ استاندارد است (`tomllib`). پایتونِ ۳٫۹ِ
# ایکسکد (که افزونهٔ VS Code با آن رَپر را صدا می‌زند) آن را ندارد و بی این
# fallback، `providers.toml` خوانده نمی‌شد و هر درخواست ۵۰۳
# `provider_opencode_base_missing` می‌گرفت (سنجیده ۲۸ نوامبر ۲۰۲۶ ۰۹:۵۰).
try:
    import tomllib
except ImportError:  # pragma: no cover - بستگی به مفسر دارد
    try:
        import importlib
        tomllib = importlib.import_module('tomli')
    except ImportError:
        tomllib = None

UPSTREAM = 'https://opencode.ai/inference/go'
PREFIX = 'claude-oc-'
SERVICE = 'habib-claude-opencode'
ACCOUNT = 'windsurf'
PORT = int(os.environ.get('OPENCODE_GATEWAY_PORT', '50990'))
RUNTIME = Path(__file__).resolve().parents[1] / '.runtime/opencode-go'
# همهٔ پرووایدرها یک‌جا (حبیب ۲۵ نوامبر ۱۹:۴۹ «چرا دروازه توش همه پرووایدر ها نیستند؟
# دروازه اوپن کد جدا، دروازه اوپن روتر جدا …»). پرووایدرِ تازه = یک بلوک در همین فایل،
# نه تغییرِ کد.
PISHFARZ_FILE = Path(os.environ.get('OPENCODE_PROVIDERS_FILE')
                     or Path(__file__).resolve().parents[3] / 'abzar' / 'darvaze' / 'providers.toml')
USAGE = RUNTIME / 'usage.jsonl'
CAPS = RUNTIME / 'model-caps.json'
GATEWAY_SESSION = 'claude-code-opencode-gateway'
DROP = {'authorization', 'x-api-key', 'host', 'content-length', 'connection',
        'accept-encoding', 'transfer-encoding'}

# --- مسیرِ دوم: OpenRouter، از راهِ پروکسیِ موجودِ ۵۰۹۶۷ -----------------------
# ناظر-۱۳۶ (۲۲ نوامبر ۱۹:۴۲): مسیرِ OpenRouter از نو ساخته نشود. همان
# `live_request_trace.py serve-accounts` کارِ چرخشِ حساب، ردیفِ requests.jsonl و
# پاسخِ محلیِ count_tokens را می‌کند؛ دروازه فقط پیام را به آن می‌دهد. پس
# هزینه در دروازه حساب نمی‌شود و ردیفِ دروازه `cost` ندارد.
TRACE_STATE = RUNTIME.parent / 'live-request-trace/vscode-accounts-v1.json'
OPENROUTER_CATALOGUE = RUNTIME / 'openrouter-models.json'
OPENCODE_CACHE = RUNTIME / 'opencode-models.json'
MERGED_CACHE = RUNTIME / 'merged-models.json'
STATUS = RUNTIME / 'status.json'
# سقفِ ۲۰ ثانیه‌ای (۲۲ نوامبر ۲۰:۰۸) در طوفانِ ۰۰:۳۲ تا ۰۱:۱۶ تهران ۲۰۴ خطای
# ۵۰۲ ساخت: OpenCode در آن ساعت کند شده بود (میانهٔ پاسخ ۱۳٬۵۳۴ms در برابر
# ۸٬۴۳۴ms ساعت‌های عادی) و ۳۲ از ۸۷ پاسخِ سالم هم بالای ۱۸ ثانیه بودند؛ پس ۲۰
# ثانیه روی لبه بود، نه بالای آن. حالا ۱۸۰ ثانیه، و شکستِ اول یک تلاشِ مجدد
# می‌خورد (نگاه `open_upstream`). count_tokens ارزان است و تایم‌اوتِ کوتاه‌ترِ
# خودش را دارد.
MESSAGE_TIMEOUT = int(os.environ.get('OPENCODE_GATEWAY_TIMEOUT', '180'))
# دو مرحله‌ای (ناظر-۱۳۶، ۲۳ نوامبر ۱۵:۱۰: «هم‌نظر شدیم، اجرا کن»): سقفِ ۱۸۰
# برای مُرده‌بودن هم اعمال می‌شد و ۲۸ ردیفِ ۵۰۴ با ۲۰۴٬۶۰۴ تا ۳۶۶٬۹۳۱ms
# ساخت؛ ولی ۲۰ ثانیهٔ قبلی روی لبه بود (۳۲ از ۸۷ پاسخِ سالم بالای ۱۸ ثانیه).
# حالا: بایتِ اول حداکثر ۴۵ ثانیه (p99 سالم ۱۸٬۴۷۹ms؛ فقط ۱ از ۶۹۴ بالای ۴۵)،
# بعد از آن استریم تا ۱۸۰ ثانیه آزاد است. count_tokens دست‌نخورده می‌ماند.
FIRST_BYTE_TIMEOUT = int(os.environ.get('OPENCODE_GATEWAY_FIRST_BYTE', '45'))
RETRY_PAUSE = float(os.environ.get('OPENCODE_GATEWAY_RETRY_PAUSE', '1.5'))
# صفِ هم‌زمانی (۱۲ دسامبر ۲۰۲۶): Asari با دو درخواستِ سنگینِ Claude Code سیر
# می‌شد و ۲۴۱ خطای ۴۲۹ در ۹۰ دقیقه داد. سقف از «max_concurrent» همان بلوکِ
# providers.toml می‌آید (عددِ ثابت در کد نداریم)؛ نبودنش ⇒ بی‌سقف، مثلِ قبل.
QUEUE_WAIT = float(os.environ.get('OPENCODE_GATEWAY_QUEUE_WAIT', '30'))
RETRY_429_MAX = int(os.environ.get('OPENCODE_GATEWAY_429_RETRIES', '2'))
RETRY_429_WAIT_MAX = float(os.environ.get('OPENCODE_GATEWAY_429_WAIT_MAX', '5'))
ALARM_STATUSES = {401, 402, 403, 429, 500, 502, 503, 504}
OPENROUTER_URL = 'https://openrouter.ai/api/v1/models?endpoints=/api/v1/messages'
CATALOGUE_TTL = 3600
# الگوی مصرفِ کالیبرهٔ شکارچیِ مدل (abzar/model-hunter/docs/DETAIL.md):
# ۳۱۰٬۹۶۰ توکنِ کش + ۲۷٬۰۴۰ ورودی + ۶۹۸ خروجی در هر درخواست.
HUNTER_PATTERN = (310960, 27040, 698)

# هدرهایی که فقط در مسیرِ OpenRouter معنا دارند.
OR_HEADERS = {'anthropic-version', 'anthropic-beta', 'content-type', 'accept',
              'user-agent', 'x-app', 'http-referer', 'x-title',
              'x-openrouter-title', 'x-openrouter-app-visibility',
              'x-session-id', 'x-openrouter-session-id'}


def read_key(svc_name=None, acct_name=None):
    """کلید از Keychain — هر پرووایدر آیتمِ خودش را دارد (نه یک کلیدِ سراسری)."""
    sec = ctypes.CDLL('/System/Library/Frameworks/Security.framework/Security')
    svc = (svc_name or SERVICE).encode()
    acct = (acct_name or ACCOUNT).encode()
    length = ctypes.c_uint32(); data = ctypes.c_void_p()
    fn = sec.SecKeychainFindGenericPassword
    fn.argtypes = [ctypes.c_void_p, ctypes.c_uint32, ctypes.c_char_p, ctypes.c_uint32,
                   ctypes.c_char_p, ctypes.POINTER(ctypes.c_uint32),
                   ctypes.POINTER(ctypes.c_void_p), ctypes.c_void_p]
    fn.restype = ctypes.c_int32
    if fn(None, len(svc), svc, len(acct), acct, ctypes.byref(length), ctypes.byref(data), None):
        return None
    try:
        return ctypes.string_at(data, length.value).decode().strip()
    finally:
        sec.SecKeychainItemFreeContent(None, data)


GATEWAY_AUTH_KEY = read_key()
# Cloudflare جلوی opencode.ai به UAِ پیش‌فرضِ urllib «error code: 1010» می‌دهد؛ پس
# همان رشته‌ای فرستاده می‌شود که خودِ کلود کد می‌فرستد.
UA_OPENCODE = 'claude-cli/2.1.328 (external, claude-vscode, agent-sdk/0.3.328)'
AUTH_HEADERS = {'Authorization': 'Bearer ' + (GATEWAY_AUTH_KEY or ''),
                'x-opencode-session': GATEWAY_SESSION,
                'user-agent': UA_OPENCODE}
OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))
LOCK = threading.Lock()


def upstream(path, body=None, method='GET'):
    # Cloudflare in front of opencode.ai answers "error code: 1010" to urllib's
    # default UA, so the client's own name is used — same string Claude Code sends.
    headers = {'Authorization': 'Bearer ' + GATEWAY_AUTH_KEY, 'x-opencode-session': GATEWAY_SESSION,
               'user-agent': 'claude-cli/2.1.328 (external, claude-vscode, agent-sdk/0.3.328)'}
    data = None
    if body is not None:
        headers['content-type'] = 'application/json'
        headers['anthropic-version'] = '2023-06-01'
        data = json.dumps(body, ensure_ascii=False).encode()
    request = urllib.request.Request(UPSTREAM + path, data=data, headers=headers, method=method)
    try:
        with OPENER.open(request, timeout=120) as response:
            return response.status, response.read()
    except urllib.error.HTTPError as error:
        with error:
            return error.code, error.read()
    except (OSError, urllib.error.URLError):
        return 502, b'{"error":"gateway transport error"}'


def redistribute(items):
    return [{**m, 'id': PREFIX + m['id']} for m in items]


def _adad(value):
    """عددِ قیمت با همان ریزه‌کاری که خودِ سرویس اعلام کرده — نه گردِ درشت."""
    if value is None:
        return None
    if value == 0:
        return '0'
    if value < 0.01:
        # شش رقم، نه چهار: قیمتِ کشِ بعضی مدل‌ها $0.0002 بر میلیون است و با
        # چهار رقم به «$0» گرد می‌شد (آزمونِ Doc/abzar/test_spec_line.py همین را گرفت).
        return ('%.6f' % value).rstrip('0').rstrip('.')
    if value < 1:
        # چهار رقم برای قیمت‌های زیرِ یک دلار: تیرِ فلکسِ Asari $0.025 و $0.245 است
        # و با دو رقم به «$0.03» و «$0.24» گرد می‌شد — یعنی خطِ مشخصات، قیمتِ
        # اعلام‌شدهٔ سرویس را غلط نشان می‌داد (سنجیده ۱۴ دسامبر ۲۰۲۶).
        return ('%.4f' % value).rstrip('0').rstrip('.')
    return ('%.2f' % value).rstrip('0').rstrip('.')


def _andaze(tokens):
    """۱٬۰۰۰٬۰۰۰ ⇒ 1M · ۳۸۴٬۰۰۰ ⇒ 384K — همان واحدی که داکیومنت رسمی می‌نویسد."""
    try:
        size = int(tokens)
    except (TypeError, ValueError):
        return None
    if size <= 0:
        return None
    if size >= 1_000_000:
        return ('%.2f' % (size / 1_000_000)).rstrip('0').rstrip('.') + 'M'
    if size >= 1000:
        return ('%.1f' % (size / 1000)).rstrip('0').rstrip('.') + 'K'
    return str(size)


def spec_line(row):
    """یک خطِ خشک از دفترچهٔ رسمیِ خودِ سرویس: قیمتِ ورودی/خروجی/کش بر میلیون
    توکن، پنجرهٔ متن، سقفِ خروجی، ابزار و ورودی/خروجیِ رسانه.

    حبیب ۲۶ نوامبر ۰۰:۵۶: «اون توضیحات مزخرف فارسی … و اون توضیحات چرت انگلیسی
    اوپن کد رو بردار به جاشون فقط قیمت کامل … با کانتکست و این چیزاشو بنویس و
    طبق داکیومنت رسمی خودشون باشه». هیچ صفتِ تبلیغاتی‌ای این‌جا ساخته نمی‌شود.
    """
    parts = []
    bein, borun, kesh = _num(row.get('price_in')), _num(row.get('price_out')), _num(row.get('price_cache'))
    # صفرِ صفر یعنی رایگان — چه پرووایدر برچسبِ free گذاشته باشد چه نگذاشته.
    if row.get('free') or (bein == 0 and borun == 0 and kesh in (None, 0)):
        parts.append('free')
    else:
        for key, label in (('price_in', 'in'), ('price_out', 'out'), ('price_cache', 'cache')):
            value = _adad(row.get(key))
            if value is not None:
                parts.append(f'{label} ${value}/M')
    size = _andaze(row.get('context'))
    if size:
        parts.append(f'ctx {size}')
    longest = _andaze(row.get('max_out'))
    if longest:
        parts.append(f'max {longest}')
    if row.get('tools'):
        parts.append('tools')
    if row.get('modality'):
        parts.append(str(row['modality']))
    if row.get('peak'):
        parts.append('peak x' + _adad(row['peak']))
    return ' · '.join(parts)


# ── دادهٔ اعلام‌شدهٔ مدل‌ها + کشفِ زندهٔ هر پرووایدر (۱۰ دسامبر ۲۰۲۶) ────────
# پیش از این، Asari یک دیکشنریِ هاردکد بود و `merged_catalogue()` سه حلقهٔ
# نام‌دار داشت؛ یعنی پرووایدرِ تازه فقط با تغییرِ کد وارد منو می‌شد. حالا:
#   · هر بلوکِ `providers.toml` می‌تواند `catalog_url` + `catalog_format` +
#     `catalog_prefix` داشته باشد؛ فهرستش زنده خوانده و کش می‌شود.
#   · جدولِ `[<provider>.models."<id>"]` فقط **اعلامِ داده** است (قیمت/افورتِ
#     مدرک‌دار) و جای هیچ فیلدِ ناموجود را با عددِ ساختگی پر نمی‌کند.
def declared_models(nom):
    """دادهٔ اعلام‌شدهٔ مدل‌های یک پرووایدر از بلوکِ خودش در providers.toml."""
    blok = (pishfarz_ha() or {}).get(nom) or {}
    models = blok.get('models') or {}
    return {k: v for k, v in models.items() if isinstance(v, dict)}


def declared_rows(nom, blok):
    """ردیف‌های منو از دادهٔ اعلام‌شده — هر فیلدِ نبوده `None`/خالی می‌ماند."""
    pref = blok.get('catalog_prefix')
    prefix = str(pref if pref is not None else (blok.get('pishvand') or '')).strip()
    rows = []
    for model, m in declared_models(nom).items():
        row = {'id': prefix + model, 'name': m.get('name') or model,
               'price_in': m.get('price_in'), 'price_out': m.get('price_out'),
               'price_cache': m.get('price_cache'), 'context': m.get('context'),
               'max_out': m.get('max_out'), 'tools': m.get('tools'),
               'effort': list(m.get('effort') or [])}
        row['description'] = spec_line(row)
        rows.append(row)
    return rows


def asari_catalogue():
    """ردیف‌های Asari — همان دادهٔ TOML؛ برای سازگاریِ آزمون‌های موجود."""
    return declared_rows('asari', (pishfarz_ha() or {}).get('asari') or {})


def catalogue():
    """The real OpenCode Go list, untouched: id and name exactly as served.

    حبیب ۲۲ نوامبر ۰۸:۰۶: «هر مدلی که از API اوپن کد می‌گیریم، با همان مشخصات
    و همان اسمِ اوپن کد» — so no `claude-oc-` prefix and no invented label here.
    """
    status, raw = upstream('/v1/models')
    if status != 200:
        return status, []
    rows = []
    for m in json.loads(raw).get('data', []):
        if not isinstance(m.get('id'), str):
            continue
        limit = m.get('limit') or {}
        cost = ((m.get('cost') or {}).get('text') or {})
        masuk = cost.get('input') or {}
        cache = masuk.get('cache') if isinstance(masuk.get('cache'), dict) else {}
        caps = m.get('capabilities') or {}
        factors = [x.get('factor') for x in (m.get('cost') or {}).get('multipliers') or []
                   if isinstance(x, dict) and _num(x.get('factor'))]
        masuk_list = (m.get('modalities') or {}).get('input') or []
        keluar_list = (m.get('modalities') or {}).get('output') or []
        if masuk_list or keluar_list:
            def kinds(names):
                out = []
                for name in names:
                    kind = str(name).split('/')[0]
                    if kind not in out:
                        out.append(kind)
                return '/'.join(out)
            modality = kinds(masuk_list) + '->' + kinds(keluar_list)
        else:
            modality = None
        row = {'id': m['id'],
               'name': m.get('name') or m.get('display_name') or m['id'],
               'price_in': _num(masuk.get('price')),
               'price_out': _num((cost.get('output') or {}).get('price')),
               'price_cache': _num(cache.get('read')),
               'context': limit.get('context'),
               'max_out': limit.get('output'),
               'tools': bool((caps.get('tools') or {}).get('supported')),
               'modality': modality,
               'effort': list((caps.get('reasoning') or {}).get('effort') or []),
               'peak': max(factors) if factors else None}
        row['description'] = spec_line(row)
        rows.append(row)
    rows.sort(key=lambda r: r['name'].lower())
    return 200, rows


def merged_catalogue():
    """یک فهرست برای همهٔ پرووایدرهای providers.toml — منبعِ واحدِ لیستِ مدل.

    ترتیب = ترتیبِ بلوک‌ها در همان فایل (opencode، openrouter، asari، …)؛
    پرووایدری که `catalog_url` دارد زنده خوانده می‌شود و پرووایدری که نه،
    فقط دادهٔ اعلام‌شدهٔ خودش را می‌آورد. شناسهٔ تکراری فقط یک بار می‌آید
    (اولی برنده است) و «Fable» هیچ‌جا نمی‌آید (حبیب ۲۲ نوامبر).
    """
    blocks = pishfarz_ha() or {}
    if not blocks:
        # رجیستریِ خراب/نبود نباید کلِ فهرست را بکشد: همان دو خطِ همیشگی از
        # کشِ خودشان می‌آیند (تعریف ۵۱ بند ۶: فایلِ خراب دروازه را نمی‌اندازد).
        blocks = {'opencode': {'noe': 'opencode'}, 'openrouter': {'noe': 'proxy'}}
    out = []
    seen = set()
    status = 0
    for nom, blok in blocks.items():
        noe = (blok.get('noe') or '').strip()
        url = (blok.get('catalog_url') or '').strip()
        if noe == 'opencode':
            status, rows = catalogue()
            if status == 200 and rows:
                # کشِ آخرین فهرستِ سالمِ اوپن‌کد: اگر یک بار /v1/models جواب نداد،
                # منو نباید بی‌صدا ۳۰ ردیفِ خودش را از دست بدهد (سنجیده: ۲۰:۳۲).
                try:
                    OPENCODE_CACHE.write_text(json.dumps(rows, ensure_ascii=False))
                except OSError:
                    pass
            else:
                try:
                    rows = json.loads(OPENCODE_CACHE.read_text())
                    status = 200
                except (OSError, ValueError):
                    rows = []
            rows = rows if status == 200 else []
        elif noe == 'proxy' and not url:
            rows = openrouter_catalogue()
        else:
            rows = provider_rows(nom, blok)
        for row in rows:
            rid = row.get('id')
            if not isinstance(rid, str) or rid in seen:
                continue
            if 'fable' in rid.lower() or 'fable' in str(row.get('name', '')).lower():
                continue
            out.append({**row, 'provider': nom})
            seen.add(rid)
    # همان فهرست برای افزونهٔ وی‌اس‌کد: پچِ `modelChoices()` (project216) این فایل را
    # می‌خواند تا منوی VS Code هم از منبعِ واحد بیاید، نه از کاتالوگِ قدیمیِ OpenRouter
    # (حبیب ۲۱:۱۳: «وی‌اس‌کد نه هنوز اپن‌روتر»).
    try:
        RUNTIME.mkdir(parents=True, exist_ok=True, mode=0o700)
        MERGED_CACHE.write_text(json.dumps(out, ensure_ascii=False))
        # برچسبِ منو و «کدام پرووایدر در تبِ پرووایدرها بیاید» هم داده است، نه کد.
        (RUNTIME / 'providers.json').write_text(json.dumps({
            k: {'label': (v.get('label') or k), 'panel': v.get('panel', True),
                'pishvand': (v.get('pishvand') or '')}
            for k, v in (pishfarz_ha() or {}).items()}, ensure_ascii=False))
    except OSError:
        pass
    return (200 if out else status), out


def models():
    """Discovery endpoint. Ids are the real ones; Claude Code's client-side
    filter drops anything without `claude`/`anthropic` in the id, so the picker
    is filled from `additionalModelOptionsCache` instead (opencode_picker.py)."""
    status, rows = merged_catalogue()
    if status != 200:
        return status, b'{"error":"models unavailable"}'
    return 200, json.dumps({'data': [{**r, 'display_name': r['name'], 'type': 'model'}
                                     for r in rows]}).encode()


KNOWN_LOCK = threading.Lock()
KNOWN = {'ids': set(), 'at': 0.0}


def known_ids():
    """Model ids Go actually serves, cached for a minute."""
    with KNOWN_LOCK:
        if time.monotonic() - KNOWN['at'] < 60 and KNOWN['ids']:
            return KNOWN['ids']
    status, raw = upstream('/v1/models')
    ids = set()
    if status == 200:
        try:
            ids = {m['id'] for m in json.loads(raw).get('data', []) if isinstance(m.get('id'), str)}
        except ValueError:
            ids = set()
    if ids:
        with KNOWN_LOCK:
            KNOWN['ids'] = ids
            KNOWN['at'] = time.monotonic()
    return ids


def _num(value):
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def openrouter_catalogue():
    """فهرستِ زندهٔ OpenRouter با کشِ یک‌ساعته — بی‌کلید، همان چیزی که اپ هم می‌بیند."""
    if OPENROUTER_CATALOGUE.exists() and time.time() - OPENROUTER_CATALOGUE.stat().st_mtime < CATALOGUE_TTL:
        try:
            return json.loads(OPENROUTER_CATALOGUE.read_text())
        except ValueError:
            pass
    rows = []
    try:
        request = urllib.request.Request(OPENROUTER_URL, headers={'user-agent': 'habib-gateway/1'})
        with OPENER.open(request, timeout=25) as response:
            raw = json.loads(response.read())
        for m in raw.get('data', []):
            if not isinstance(m, dict) or not isinstance(m.get('id'), str):
                continue
            p = m.get('pricing') or {}
            # قیمتِ API بر توکن است؛ برگه و دفترچهٔ رسمی بر میلیون می‌نویسند.
            per_million = lambda key: (lambda v: None if v is None else round(v * 1_000_000, 8))(  # noqa: E731
                _num(p.get(key)))
            top = m.get('top_provider') or {}
            row = {'id': m['id'], 'name': m.get('name') or m['id'],
                   'price_in': per_million('prompt'),
                   'price_out': per_million('completion'),
                   'price_cache': per_million('input_cache_read'),
                   'context': m.get('context_length') or top.get('context_length'),
                   'max_out': top.get('max_completion_tokens'),
                   'tools': 'tools' in (m.get('supported_parameters') or []),
                   'modality': (m.get('architecture') or {}).get('modality')}
            row['free'] = bool(row['price_in'] == 0 and row['price_out'] == 0)
            row['description'] = spec_line(row)
            rows.append(row)
        rows.sort(key=lambda r: r['id'])
    except (OSError, ValueError, urllib.error.URLError):
        rows = []
    if not rows:
        try:
            return json.loads(OPENROUTER_CATALOGUE.read_text())  # کشِ کهنه بهتر از هیچ
        except (OSError, ValueError):
            return []
    RUNTIME.mkdir(parents=True, exist_ok=True)
    try:
        OPENROUTER_CATALOGUE.write_text(json.dumps(rows, ensure_ascii=False))
    except OSError:
        pass
    return rows


def _catalog_row(item, blok):
    """یک ردیفِ منو از یک عضوِ فهرستِ زنده — بی هیچ عددِ ساختگی.

    شکل‌های رایج: OpenAI (`max_model_len`/`max_output_tokens`)، Anthropic
    (`display_name`)، OpenRouter (`pricing` بر توکن، `context_length`).
    هر فیلدی که منبع ندارد `None` می‌ماند؛ اسلایدر/قیمتِ دروغین ساخته نمی‌شود.
    """
    pref = blok.get('catalog_prefix')
    prefix = str(pref if pref is not None else (blok.get('pishvand') or '')).strip()
    mid = item['id']
    pricing = item.get('pricing') if isinstance(item.get('pricing'), dict) else {}

    def per_million(value):
        value = _num(value)
        return None if value is None else round(value * 1_000_000, 8)

    price_in = _num(item.get('price_in'))
    if price_in is None:
        price_in = per_million(pricing.get('prompt'))
    price_out = _num(item.get('price_out'))
    if price_out is None:
        price_out = per_million(pricing.get('completion'))
    price_cache = _num(item.get('price_cache'))
    if price_cache is None:
        price_cache = per_million(pricing.get('input_cache_read'))
    top = item.get('top_provider') if isinstance(item.get('top_provider'), dict) else {}
    context = item.get('context_length') or item.get('max_model_len') or item.get('context')
    max_out = (item.get('max_completion_tokens') or item.get('max_output_tokens')
               or item.get('max_out') or top.get('max_completion_tokens'))
    tools = item.get('tools')
    if tools is None and isinstance(item.get('supported_parameters'), list):
        tools = 'tools' in item['supported_parameters']
    caps = item.get('capabilities') if isinstance(item.get('capabilities'), dict) else {}
    thought = caps.get('reasoning') if isinstance(caps.get('reasoning'), dict) else {}
    effort = item.get('effort')
    if not isinstance(effort, list):
        effort = thought.get('effort') if isinstance(thought.get('effort'), list) else []
    row = {'id': prefix + mid,
           # نامِ خالی می‌ماند تا دادهٔ اعلام‌شده پرش کند؛ در آخر id جایگزین می‌شود.
           'name': item.get('display_name') or item.get('name'),
           'price_in': price_in, 'price_out': price_out, 'price_cache': price_cache,
           'context': context, 'max_out': max_out, 'tools': tools,
           'effort': [str(x) for x in effort]}
    modality = (item.get('architecture') or {}).get('modality') if isinstance(item.get('architecture'), dict) else None
    if modality:
        row['modality'] = modality
    row['description'] = spec_line(row)
    return row


def live_catalogue(nom, blok):
    """فهرستِ زندهٔ یک پرووایدر + کشِ یک‌ساعته؛ خرابی ⇒ کشِ کهنه، نه منوی خالی.

    خروجی: (rows, how) با how ∈ live|cache|stale|unavailable|no_url.
    """
    url = (blok.get('catalog_url') or '').strip()
    if not url:
        return [], 'no_url'
    cache = RUNTIME / (nom + '-models.json')
    try:
        if cache.exists() and time.time() - cache.stat().st_mtime < CATALOGUE_TTL:
            return json.loads(cache.read_text()), 'cache'
    except (OSError, ValueError):
        pass
    key = os.environ.get((blok.get('key_env') or '').strip()) or read_key(
        (blok.get('keychain') or '').strip() or None,
        (blok.get('keychain_account') or '').strip() or None)
    headers = {'user-agent': 'habib-gateway/136'}
    if key:
        headers['authorization'] = 'Bearer ' + key
    rows = []
    try:
        request = urllib.request.Request(url, headers=headers)
        with OPENER.open(request, timeout=25) as response:
            raw = json.loads(response.read())
        items = raw.get('data') if isinstance(raw, dict) else raw
        for item in items or []:
            if isinstance(item, dict) and isinstance(item.get('id'), str):
                rows.append(_catalog_row(item, blok))
        if not rows:
            raise ValueError('catalogue empty')
    except (OSError, ValueError, urllib.error.URLError):
        try:
            old = json.loads(cache.read_text())
            print(f'[catalog] {nom}: زنده نشد؛ کشِ کهنه ({len(old)} ردیف)',
                  file=sys.stderr, flush=True)
            return old, 'stale'
        except (OSError, ValueError):
            print(f'[catalog] {nom}: زنده نشد و کشی نیست', file=sys.stderr, flush=True)
            return [], 'unavailable'
    try:
        RUNTIME.mkdir(parents=True, exist_ok=True, mode=0o700)
        cache.write_text(json.dumps(rows, ensure_ascii=False))
    except OSError:
        pass
    return rows, 'live'


def provider_rows(nom, blok):
    """فهرستِ زنده + دادهٔ اعلام‌شده: زنده «چه مدل‌هایی هست»، TOML «چه می‌دانیم».

    فقط فیلدهای خالیِ ردیفِ زنده با دادهٔ اعلام‌شده پر می‌شوند (قیمت/افورتِ
    مدرک‌دار)؛ هیچ فیلدی از خودمان ساخته نمی‌شود. `model_ha` اگر پر باشد،
    مجموعه را محدود می‌کند (اعلامِ صریحِ حبیب).
    """
    declared = {r['id']: r for r in declared_rows(nom, blok)}
    live, how = live_catalogue(nom, blok)
    if not live:
        return list(declared.values())
    out = []
    for row in live:
        base = declared.get(row['id'])
        if base:
            for key, value in base.items():
                if row.get(key) in (None, '', []):
                    row[key] = value
        row['name'] = row.get('name') or row['id'].split('/', 1)[-1]
        row['description'] = spec_line(row)
        out.append(row)
    mh = blok.get('model_ha') or []
    if mh:
        allowed = {str(x) for x in mh}
        out = [r for r in out
               if r['id'] in allowed or r['id'].split('/', 1)[-1] in allowed]
    return out


def hunter_cost(row):
    """هزینهٔ هر درخواست با الگوی کالیبرهٔ شکارچیِ مدل — نه تخفیفِ اعلامی.

    از ۲۶ نوامبر ردیف‌ها قیمتِ رسمی را بر میلیون نگه می‌دارند؛ این تابع همان
    عددها را به «دلار بر میلیون» برمی‌گرداند و الگو را روی آن می‌بندد.
    """
    prompt = row.get('price_in')
    if prompt is None:
        return None
    cache = row.get('price_cache') if row.get('price_cache') is not None else prompt
    cache_t, input_t, output_t = HUNTER_PATTERN
    return cache_t * cache + input_t * prompt + output_t * (row.get('price_out') or 0)


def pishfarz_ha():
    """پرووایدرهای اعلام‌شده در `providers.toml` — هر بلوک یک پرووایدر.

    اگر فایل نبود یا خراب بود، تهی برمی‌گردد و `route()` به رفتارِ قبلی می‌افتد؛
    یک فایلِ خراب نباید دروازه را از کار بیندازد (تعریف ۵۱ بند ۶).

    نبودِ خودِ خوانندهٔ TOML اما «فایلِ خراب» نیست: مفسری که `tomllib` ندارد
    نمی‌تواند هیچ بلوکی بخواند و آن‌وقت هر خط ۵۰۳ می‌شود. این حالت باید
    صدادار باشد، نه تهی (سنجیده ۲۸ نوامبر ۲۰۲۶).
    """
    if tomllib is None:
        raise RuntimeError(
            f'خوانندهٔ TOML در دسترس نیست (پایتون {sys.version.split()[0]})؛ '
            f'`{PISHFARZ_FILE}` خوانده نشد. دروازه باید با پایتونِ ۳٫۱۱ یا بالاتر اجرا شود.')
    try:
        with open(PISHFARZ_FILE, 'rb') as f:
            d = tomllib.load(f)
    except (OSError, ValueError):
        return {}
    return {k: v for k, v in d.items() if isinstance(v, dict)}


# جدولِ اعلام‌شدهٔ Asari، برای خواننده‌هایی که نامِ تاریخیِ همین ثابت را می‌شناسند
# (برگه/شناسنامه). منبعش دیگر کد نیست: `[asari.models]` در providers.toml.
# بی TOML (مفسرِ بی‌tomllib) تهی می‌ماند و `asari_spend` همان None صدادار را می‌دهد.
try:
    ASARI_MODELS = declared_models('asari')
except RuntimeError:
    ASARI_MODELS = {}


def noe_of(provider):
    """نوعِ خطِ پرووایدر از `providers.toml` — تا رفتارِ کد به نامِ پرووایدر گره نخورد."""
    return ((pishfarz_ha().get(provider) or {}).get('noe') or '').strip()


def langar(provider, client_headers):
    """مقصد و سرآیندهای یک پرووایدر — از `providers.toml`، نه از `if/else` در کد.

    خروجی: `(target, headers)` یا `(None, دلیل)` وقتی آن خط بالا نیست.
    سه `noe` هست و هر سه همین‌جا متمرکزند:

      opencode  ⇒ بالادستِ اوپن کد + کلیدِ Keychain + بازنویسیِ مسیر (مثلِ `/anthropic/v1/`)
      proxy     ⇒ از فایلِ وضعیتِ پروکسیِ OpenRouter (چرخشِ حساب مالِ اوست)؛
                  کلید در دروازه نیست، هدرها فقط از فهرستِ مجاز می‌آیند
      anthropic ⇒ خطِ مستقیمِ API کلود با کلیدِ `x-api-key` از Keychain

    پرووایدری که `providers.toml` نمی‌شناسد ⇒ `(None, دلیل)` و دروازه ۵۰۳ صدادار
    می‌دهد، نه اینکه بی‌صدا به خطِ دیگری بفرستد.
    """
    blok = pishfarz_ha().get(provider) or {}
    noe = (blok.get('noe') or '').strip()

    if noe == 'proxy':
        base, token = proxy_state()
        if not base:
            return None, 'proxy_state_missing'
        headers = {k: v for k, v in client_headers.items() if k.lower() in OR_HEADERS}
        headers['X-Trace-Token'] = token
        headers['content-type'] = 'application/json'
        return base, headers

    base = (blok.get('base') or '').strip()
    if not base:
        return None, f'provider_{provider}_base_missing'

    if noe == 'opencode':
        headers = dict(AUTH_HEADERS)
        headers['user-agent'] = UA_OPENCODE
        headers['content-type'] = 'application/json'
        headers['anthropic-version'] = '2023-06-01'
        return base, headers

    if noe == 'anthropic':
        key = os.environ.get((blok.get('key_env') or '').strip()) or read_key(
            (blok.get('keychain') or '').strip() or None,
            (blok.get('keychain_account') or '').strip() or None)
        if not key:
            return None, f'provider_{provider}_key_missing'
        headers = {'x-api-key': key, 'anthropic-version': '2023-06-01',
                   'content-type': 'application/json', 'user-agent': 'habib-gateway/136'}
        return base, headers

    return None, f'provider_{provider}_noe_unknown'


def masir_baznevisi(provider, path):
    """بازنویسیِ مسیرِ درخواست از روی `masir` در همان بلوک؛ تهی ⇒ دست‌نخورده."""
    blok = pishfarz_ha().get(provider) or {}
    rule = (blok.get('masir') or '').strip()
    if not rule or ',' not in rule:
        return path
    az, be = rule.split(',', 1)
    return path.replace(az.strip(), be.strip(), 1)


def route(name):
    """(provider, شناسهٔ فرستادنی, mapped_from) — ترتیبِ پنج‌گانه.

    ۰) `providers.toml`: پیشوند یا شناسهٔ اعلام‌شده ⇒ همان پرووایدر (هر پرووایدری که
       بعداً اضافه شود، بی تغییرِ این تابع)
    ۱) شناسهٔ واقعیِ اوپن‌کد ⇒ اوپن‌کد
    ۲) برابرِ شناخته‌شده (املای preset/`[1m]`/vendor که به همان مدل می‌رسد) ⇒ اوپن‌کد
    ۳) شناسه‌ای که در فهرستِ OpenRouter هست و برابرِ هیچ مدلِ اوپن‌کد نیست ⇒ OpenRouter
    ۴) هیچ‌کدام ⇒ ۴۰۰ صدادار
    """
    if not isinstance(name, str) or not name:
        return None, name, None
    for nom, blok in pishfarz_ha().items():
        pv = (blok.get('pishvand') or '').strip()
        if pv and name.startswith(pv):
            return nom, name[len(pv):], None
        mh = blok.get('model_ha') or []
        if name in mh:
            return nom, name, None
    if name.startswith(PREFIX):
        return 'opencode', name[len(PREFIX):], None
    oc = known_ids()
    if name in oc:
        return 'opencode', name, None
    bare = name.split('[', 1)[0]
    if '@preset/' in bare:
        bare = bare.split('@preset/', 1)[0]
    # شناسهٔ دقیقِ OpenRouter پیش از حدسِ پیشوندیِ OpenCode: وگرنه مثلاً
    # openai/gpt-6-luna-pro (OpenRouter) به‌خاطرِ startswith('gpt-6-luna') به
    # OpenCodeٔ اشتباه می‌رفت (۱۵ دسامبر ۲۰۲۶، بازبینی Gemini).
    or_ids = {row['id'] for row in openrouter_catalogue()}
    if name in or_ids:
        return 'openrouter', name, None
    if bare in or_ids:
        return 'openrouter', bare, name
    for candidate in (bare, bare.rsplit('/', 1)[-1]):
        if candidate in oc:
            return 'opencode', candidate, name
        for known in sorted(oc, key=len, reverse=True):
            if candidate.startswith(known):
                return 'opencode', known, name
    return None, name, None


def proxy_state():
    """(base, token) پروکسیِ OpenRouter — از فایلِ وضعیتِ خودش، هر بار خوانده می‌شود."""
    try:
        state = json.loads(TRACE_STATE.read_text())
        port, token = int(state['port']), str(state['token'])
    except (OSError, ValueError, KeyError, TypeError):
        return None, None
    return f'http://127.0.0.1:{port}', token


def set_status(provider, code, message):
    """وضعیتِ قرمزِ اتمیک: tmp + fsync + rename؛ هرگز نیمه‌نوشته نمی‌ماند."""
    payload = {'state': 'down' if code not in (429,) else 'limited',
               'provider': provider, 'code': code, 'message': message,
               'at': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}
    RUNTIME.mkdir(parents=True, exist_ok=True, mode=0o700)
    tmp = STATUS.with_name(STATUS.name + '.tmp')
    try:
        with open(tmp, 'w', encoding='utf8') as out:
            json.dump(payload, out, ensure_ascii=False)
            out.flush()
            os.fsync(out.fileno())
        os.replace(tmp, STATUS)
    except OSError:
        pass


def clear_status(provider):
    """فقط همان پرووایدری که خطا داده، با اولین ۲۰۰ پاک می‌شود."""
    try:
        current = json.loads(STATUS.read_text())
    except (OSError, ValueError):
        return
    if current.get('provider') == provider:
        try:
            STATUS.unlink()
        except OSError:
            pass


def note(row):
    """نوشتنِ یک ردیفِ مصرف. هر ردیف **شناسهٔ یکتا** دارد.

    حبیب ۲۴ نوامبر ۲۰۲۶ ۰۱:۲۸: «از این به بعد جوری که هر تماس از این به بعد
    مشخص باشه». پیش از این ردیف‌ها هیچ شناسهٔ یکتایی نداشتند و جفت‌کردنشان با
    حسابِ واقعی فقط با «امضای توکن + پنجرهٔ زمانی» ممکن بود (و ابهام‌دار).
    از این پس هر ردیف سه چیز تازه دارد:
      · `req_id`  — ۳۲ رقمِ هگز یکتا؛ کلیدِ جفت‌کردن با حساب.
      · `ts_ms`   — میلی‌ثانیهٔ UTC؛ پنجرهٔ زمانی لازم نیست حدس زده شود.
      · `provider`— اگر جایی تهی مانده باشد، صریح `null` می‌نشیند، نه غایب.
    """
    row = dict(row)
    row.setdefault('req_id', uuid.uuid4().hex)
    row.setdefault('ts_ms', int(time.time() * 1000))
    row.setdefault('provider', None)
    with LOCK:
        RUNTIME.mkdir(parents=True, exist_ok=True, mode=0o700)
        # قفلِ بین‌پروسه‌ای هم لازم است تا نویسندگانِ دیگر (مثل ابزارهای مصرف) با هم قاطی نشوند
        lfd = os.open(str(USAGE) + '.lock', os.O_WRONLY | os.O_CREAT | os.O_NOFOLLOW, 0o600)
        try:
            fcntl.flock(lfd, fcntl.LOCK_EX)
            fd = os.open(USAGE, os.O_WRONLY | os.O_CREAT | os.O_APPEND | os.O_NOFOLLOW, 0o600)
            with os.fdopen(fd, 'a', encoding='utf8') as f:
                f.write(json.dumps(row, ensure_ascii=False) + '\n')
        finally:
            fcntl.flock(lfd, fcntl.LOCK_UN)
            os.close(lfd)


def is_timeout(error):
    """تایم‌اوت، حتی وقتی urllib آن را داخلِ URLError پیچیده باشد.

    خودِ `socket.timeout` همان `TimeoutError` است، ولی `http.client` هنگامِ
    نوشتنِ بدنه آن را `URLError('<urlopen error The write operation timed out>')`
    می‌کند؛ همان چیزی که در لاگِ ۲۳ نوامبر ۰۰:۳۲ تا ۰۱:۱۶ به شاخهٔ ۵۰۲ می‌افتاد و
    «کندی» را «خرابیِ دروازه» معرفی می‌کرد.
    """
    if isinstance(error, TimeoutError):
        return True
    if isinstance(getattr(error, 'reason', None), TimeoutError):
        return True
    return 'timed out' in str(error)


_SLOT_LOCK = threading.Lock()
_SLOTS = {}


def upstream_ceiling(provider):
    """سقفِ درخواست‌های هم‌زمانِ یک پرووایدر از providers.toml؛ ۰ = بی‌سقف.

    عدد در کد نیست: همان بلوکِ پرووایدر کلیدِ max_concurrent را دارد و پرووایدرِ
    تازه فقط با یک خط در TOML همان رفتار را می‌گیرد (قاعدهٔ ۲۵ نوامبر).
    """
    v = (pishfarz_ha().get(provider) or {}).get('max_concurrent')
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        return 0
    return int(v) if v > 0 else 0


def upstream_slot(provider):
    """(سمفور، سقف) — سمفورِ None یعنی این پرووایدر صف ندارد.

    سمفور به ازای (پرووایدر، سقف) کش می‌شود تا تغییرِ TOML سقفِ تازه بگیرد،
    نه سمفورِ کهنه با شمارندهٔ قبلی.
    """
    n = upstream_ceiling(provider)
    if n <= 0:
        return None, 0
    key = (provider, n)
    with _SLOT_LOCK:
        sem = _SLOTS.get(key)
        if sem is None:
            sem = threading.BoundedSemaphore(n)
            _SLOTS[key] = sem
    return sem, n


def retry_after_seconds(response, default=1.0):
    """عددِ Retry-Afterِ بالادست؛ نبود/نامعتبر ⇒ default. سقفِ منفی نداریم."""
    try:
        raw = (response.headers or {}).get('Retry-After')
    except (AttributeError, TypeError):
        raw = None
    try:
        value = float(raw)
    except (TypeError, ValueError):
        value = default
    return max(0.0, value)


class _SlotResponse:
    """پاسخِ بالادست که با بسته‌شدنش (پایانِ استریم یا خطا) جای صف آزاد می‌شود.

    فقط یک پوشش است: هر صفتی به همان پاسخِ اصلی می‌رود؛ تفاوتش این است که
    except/finallyِ سراسری لازم نیست و هیچ مسیرِ بازگشتی جای صف را جا نمی‌گذارد.
    """

    def __init__(self, response, release):
        self._response = response
        self._release = release
        self._done = False

    def __getattr__(self, name):
        return getattr(self._response, name)

    def __enter__(self):
        self._response.__enter__()
        return self

    def __exit__(self, *exc):
        try:
            return self._response.__exit__(*exc)
        finally:
            self.release()

    def release(self):
        if not self._done:
            self._done = True
            self._release()


def open_upstream(request, timeout):
    """باز کردنِ درخواست، با یک تلاشِ مجدد اگر پیش از رسیدنِ هر بایتی شکست خورد.

    تلاشِ مجدد فقط وقتی است که هیچ پاسخی نرسیده باشد؛ در آن حالت سرویس هیچ
    مصرفی ثبت نکرده، پس دوبار پول کم نمی‌شود. اگر جواب شروع شده باشد، همان جواب
    برگردانده می‌شود و تصمیم با `do_POST` است.

    خروجی: (پاسخ، تعدادِ تلاش‌ها)
    """
    last = None
    for attempt in (1, 2):
        try:
            return OPENER.open(request, timeout=timeout), attempt
        except urllib.error.HTTPError as error:
            # خطای HTTP خودش پاسخ است (۴۰۱/۴۲۹/۴۰۰…) — نه شکستِ انتقال.
            return error, attempt
        except (TimeoutError, OSError, urllib.error.URLError) as error:
            # تایم‌اوتِ بایتِ اول تلاشِ مجدد ندارد (ناظر-۱۳۶، ۲۳ نوامبر ۱۵:۲۲):
            # ۴۵ ثانیه خودش سخاوتمندانه است و مدلِ مُرده نباید ۹۰ ثانیه منتظر بماند.
            # خطای برقراری/انتقال همان تلاشِ مجددِ قبلی را دارد (درمانِ ۵۰۲های ۰۰:۳۲).
            if is_timeout(error):
                raise
            last = error
        if attempt == 1:
            time.sleep(RETRY_PAUSE)
    raise last


def relax(response, timeout):
    """سقفِ سوکت را برای ادامهٔ استریم برمی‌گرداند (بایتِ اول رسیده است).

    `open()` با سقفِ کوتاهِ بایتِ اول باز می‌شود؛ اگر همان سقف روی استریمِ
    سالم بماند، پاسخِ کندِ ولی سالم هم در ۴۵ ثانیه بریده می‌شود.
    """
    try:
        response.fp.raw._sock.settimeout(timeout)
    except (AttributeError, OSError, ValueError):
        pass


def asari_spend(model, usage):
    """هزینهٔ یک پاسخِ Asari از روی usageِ شکلِ Anthropic — list_cost نمی‌دهند.

    قیمت‌ها از `[asari.models]` در providers.toml می‌آیند (همان اعدادِ مستندات:
    ورودی 0.35 · کش 0.007 · خروجی 1.40 بر میلیون). کش‌نویسی با قیمتِ ورودی
    حساب می‌شود (طبقِ مستنداتشان `cache_control` را نادیده می‌گیرند). مدلِ
    بی‌قیمت ⇒ None، نه صفرِ دروغین.
    """
    m = None
    for nom, blok in (pishfarz_ha() or {}).items():
        found = (blok.get('models') or {}).get(str(model))
        if isinstance(found, dict):
            m = found
            break
    if not m:
        m = ASARI_MODELS.get(str(model))
    if not m or not isinstance(usage, dict):
        return None
    def n(key):
        v = usage.get(key)
        return float(v) if isinstance(v, (int, float)) else 0.0
    tin, tout = n('input_tokens'), n('output_tokens')
    khandan = n('cache_read_input_tokens')
    neveshtan = n('cache_creation_input_tokens')
    cost = (tin * m['price_in'] + khandan * m['price_cache']
            + neveshtan * m['price_in'] + tout * m['price_out']) / 1e6
    return {'model': model, 'input': int(tin), 'output': int(tout),
            'cache_read': int(khandan), 'cache_write': int(neveshtan),
            'list_cost': round(cost, 8)}


def spend_from(raw, provider=None):
    """Sum list_cost / allowance out of an Anthropic-style response body.

    OpenCode هزینه را خودش در `usage.opencode.list_cost` می‌فرستد؛ Asari
    نمی‌فرستد، پس برای آن خط از توکن‌های همان usage حساب می‌شود (`asari_spend`).
    """
    try:
        data = json.loads(raw)
    except ValueError:
        return None
    usage = data.get('usage') if isinstance(data, dict) else None
    if not isinstance(usage, dict):
        return None
    go = usage.get('opencode')
    if isinstance(go, dict):
        return {'model': data.get('model'), 'input': usage.get('input_tokens'),
                'output': usage.get('output_tokens'),
                'cache_read': usage.get('cache_read_input_tokens'),
                'cache_write': usage.get('cache_creation_input_tokens'),
                'list_cost': go.get('list_cost'), 'allowance': go.get('allowance'),
                'billing_source': go.get('billing_source')}
    if provider == 'asari':
        return asari_spend(data.get('model'), usage)
    return None


class Handler(http.server.BaseHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'

    def log_message(self, *a):
        pass

    def reply(self, status, body, ctype='application/json', headers=None):
        self.send_response(status)
        self.send_header('Content-Type', ctype)
        for name, value in (headers or {}).items():
            self.send_header(name, value)
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Connection', 'close')
        self.end_headers()
        self.wfile.write(body)
        self.close_connection = True

    def do_GET(self):
        if self.path == '/health':
            return self.reply(200, b'{"ok":true}', 'application/json')
        if self.path.rstrip('/').endswith('/v1/models') or self.path == '/v1/models':
            status, body = models()
            return self.reply(status, body)
        if self.path == '/local/usage.json':
            return self.reply(200, json.dumps(snapshot()).encode())
        if self.path == '/local/models.json':
            status, rows = merged_catalogue()
            return self.reply(status, json.dumps({'models': rows}, ensure_ascii=False).encode())
        return self.reply(404, b'{"error":"not found"}')

    def do_POST(self):
        if not self.path.startswith('/v1/'):
            return self.reply(404, b'{"error":"not found"}')
        # ثبتِ تشخیصی (شرطِ ناظر-۱۳۶، ۰۵:۱۷): فقط اندازه و زمان‌ها؛ محتوای بدنه
        # و هیچ هدرِ کلید/توکن هرگز نوشته نمی‌شود.
        t0 = time.monotonic()
        # تعریف ۴۹: ردیفِ بی‌صاحب ممنوع. اگر کلاینت شناسه نفرستاد، دروازه خودش
        # می‌سازد و `session_source` می‌گوید ساختگی است — هیچ ردیفی بی‌صاحب نمی‌ماند.
        session_id = self.headers.get('x-claude-code-session-id') or None
        if not session_id:
            session_id = 'gen-' + uuid.uuid4().hex[:16]
            session_source = 'generated'
        else:
            session_source = 'client'
        # حبیب ۲۵ نوامبر ۰۶:۲۴: «کار رو اصولی انجام بدید که کلاینت و پوشه‌اش مشخص باشه».
        # `X-Harness` و `X-Workspace` صریح‌اند؛ بی آن‌ها فقط از User-Agent و آن هم
        # قبلی، جایگزین‌شده (حبیب ۲۵ نوامبر ۲۰۲۶ ۰۶:۲۶: «اصلا اون unknown قابل قبول
        # نیست»): سرآیند اجباری است. نبودنش ⇒ ۴۰۰ با ردیفِ missing_harness_header،
        # نه ردیفی با `unknown`. نامِ اعلام‌شده هرچه باشد ثبت می‌شود (مثلاً `bogus`).
        sarayand = (self.headers.get('X-Harness') or '').strip()
        masir_workspace = (self.headers.get('X-Workspace') or '').strip()
        # فاز ۱ (سند ۵۳): اپِ صداکننده. رپر آن را از __CFBundleIdentifier درمی‌آورد و
        # با ANTHROPIC_CUSTOM_HEADERS می‌فرستد؛ نبودش ⇒ None و ردیف `before_app_header`.
        app = (self.headers.get('X-App') or '').strip().lower() or None
        # چت‌هایی که پیش از تغییرِ `claude_env.sh` باز شده‌اند سرآیند ندارند. به‌جای
        # خواباندنشان، نامِ دقیق از User-Agent درمی‌آید — ولی `unknown` ساخته نمی‌شود:
        # یا نامِ دقیق، یا رد. (ناظر-۱۳۶، ۲۵ نوامبر ۰۷:۰۲)
        if not sarayand:
            ua = (self.headers.get('User-Agent') or '').lower()
            if 'claude-cli' in ua or 'claude-code' in ua:
                sarayand = 'claude-code'
            elif 'hermes' in ua:
                sarayand = 'hermes'
            elif 'opencode' in ua:
                sarayand = 'opencode'
        agar_bedoone_sarayand = not sarayand
        client_harness = sarayand.lower() if sarayand else 'missing'
        try:
            size = int(self.headers.get('Content-Length', '-1'))
            if not 0 <= size <= 32 * 1024 * 1024:
                return self.reply(413, b'{"error":"too large"}')
            body = json.loads(self.rfile.read(size))
            if not isinstance(body, dict):
                raise ValueError
        except (ValueError, OSError):
            return self.reply(400, b'{"error":"bad json"}')
        if agar_bedoone_sarayand:
            # سرآیند اجباری: پیش از هر هزینه‌ای رد می‌شود، و رد شدنش هم ثبت می‌شود.
            note({'time_utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
                  'provider': 'none', 'provider_reason': 'missing_harness_header',
                  'work_type': 'messages', 'model': body.get('model'),
                  'requested': body.get('model'), 'status': 400,
                  'error': 'missing_harness_header', 'end_reason': 'failed',
                  'session_id': session_id, 'session_source': session_source,
                  'client_harness': 'missing', 'masir_workspace': masir_workspace,
                  'app': app,
                  'request_bytes': size})
            return self.reply(400, json.dumps({'type': 'error', 'error': {
                'type': 'invalid_request_error',
                'message': 'سرآیندِ X-Harness اجباری است: کلاینتِ صداکننده باید خودش را '
                           'معرفی کند (حبیب ۲۵ نوامبر ۲۰۲۶: «unknown قابل قبول نیست»).'}},
                ensure_ascii=False).encode())
        count_tokens_call = self.path.split('?', 1)[0].endswith('/count_tokens')
        work_type = 'count_tokens' if count_tokens_call else 'messages'
        # شناسهٔ ورودی پیش از بازنویسی نگه داشته می‌شود: `requested` باید همان
        # چیزی باشد که کلاینت فرستاد، نه آنچه دروازه فرستاد (سنجیده ۲۰:۳۶).
        original_model = body.get('model')
        provider, sent, mapped_from = route(original_model)
        # provider تهی یعنی هیچ‌کدام از دو سرویس این شناسه را ندارد؛ sent همان
        # رشتهٔ ورودی است و تهی‌بودنش ملاک نیست (ایرادِ سنجیده‌شده در ۲۰:۱۰).
        # Asari خودش count_tokensِ این مدل را نمی‌دهد (۴۰۴ با
        # `token_counting_not_available`؛ ۱۸ ردیف در ۶ دقیقهٔ اولِ استفاده،
        # ۹ دسامبر). مثلِ مدلِ ناشناخته محلی جواب می‌دهیم تا کلاینت عدد داشته
        # باشد و درخواستِ بی‌فایده به بالادست نرود.
        if provider is None or sent is None or (count_tokens_call and provider == 'asari'):
            wanted = body.get('model')
            if count_tokens_call:
                n_tok, exact = local_count_tokens(body)
                note({'time_utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
                      'provider': 'local',
                      'provider_reason': 'local_count_tokens' if exact else 'local_count_tokens_est',
                      'work_type': 'count_tokens', 'model': None, 'requested': wanted,
                      'status': 200, 'end_reason': 'ok',
                      'session_id': session_id, 'session_source': session_source,
                      'client_harness': client_harness, 'masir_workspace': masir_workspace,
                      'app': app,
                      'request_bytes': size})
                return self.reply(200, json.dumps({'input_tokens': n_tok}).encode())
            # `provider` همیشه نوشته می‌شود (تعریف ۴۹): مدل پیش از انتخابِ پرووایدر رد
            # شده، پس پرووایدر `none` است، نه تهی — تهی با «نمی‌دانیم» قاطی می‌شد.
            note({'time_utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
                  'provider': 'none', 'provider_reason': 'unknown_model',
                  'work_type': work_type, 'model': None, 'requested': wanted,
                  'status': 400, 'error': 'unknown_model', 'end_reason': 'unknown_model',
                  'session_id': session_id, 'session_source': session_source,
                  'client_harness': client_harness, 'masir_workspace': masir_workspace,
                  'app': app,
                  'request_bytes': size})
            payload = json.dumps({'type': 'error', 'error': {
                'type': 'invalid_request_error',
                'message': f'مدلِ «{wanted}» در اوپن کد نیست؛ هیچ مدلی جای آن جواب نمی‌دهد.'}},
                ensure_ascii=False).encode()
            return self.reply(400, payload)
        body['model'] = sent
        started = time.monotonic()
        or_id = None      # شناسهٔ پاسخِ OpenRouter برای خواندنِ هزینه با api/v1/generation
        upload_ms = round((started - t0) * 1000)
        # مقصد و سرآیندها از `providers.toml` می‌آیند (`langar`) — نه از if/elseِ
        # کد. پرووایدرِ تازه = یک بلوکِ تازه، نه شاخهٔ تازه (حبیب ۲۵ نوامبر ۱۹:۴۹).
        base, headers = langar(provider, self.headers)
        if base is None:
            note({'time_utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
                  'provider': provider, 'work_type': 'messages', 'model': sent,
                  'requested': original_model, 'status': 503,
                  'session_id': session_id, 'session_source': session_source,
                  'client_harness': client_harness, 'masir_workspace': masir_workspace,
                  'app': app,
                  'request_bytes': size,
                  'error': headers, 'end_reason': 'failed'})
            return self.reply(503, json.dumps({'type': 'error', 'error': {
                'type': 'api_error',
                'message': f'خطِ پرووایدرِ «{provider}» بالا نیست: {headers}'}},
                ensure_ascii=False).encode())
        target = base + masir_baznevisi(provider, self.path)
        request = urllib.request.Request(
            target, data=json.dumps(body, ensure_ascii=False).encode(),
            headers=headers, method='POST')
        # صفِ هم‌زمانی: پیش از باز کردنِ استریم، جای خالی می‌گیریم و تا پایانِ
        # همان پاسخ نگه می‌داریم. صبرِ بی‌جا ⇒ ۴۲۹ِ صدادار با Retry-After،
        # نه صفِ بی‌پایان (۱۲ دسامبر ۲۰۲۶).
        sem, ceiling = upstream_slot(provider)
        slot_released = [False]

        def release_slot():
            if sem is not None and not slot_released[0]:
                slot_released[0] = True
                sem.release()

        if sem is not None and not sem.acquire(timeout=QUEUE_WAIT):
            note({'time_utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
                  'provider': provider, 'work_type': work_type, 'model': sent,
                  'requested': original_model, 'status': 429,
                  'session_id': session_id, 'session_source': session_source,
                  'client_harness': client_harness, 'masir_workspace': masir_workspace,
                  'app': app, 'request_bytes': size,
                  'duration_ms': round((time.monotonic() - started) * 1000),
                  'attempts': 0, 'error': 'queue_wait_timeout',
                  'end_reason': 'failed'})
            set_status(provider, 429, 'صفِ همان پرووایدر پر بود')
            return self.reply(429, json.dumps({'type': 'error', 'error': {
                'type': 'rate_limit_error',
                'message': f'صفِ {provider} تا {QUEUE_WAIT:.0f} ثانیه جای خالی نداشت؛ '
                           f'دوباره تلاش کن.'}}, ensure_ascii=False).encode(),
                headers={'Retry-After': '2'})
        # دو مرحله‌ای: بایتِ اول ۴۵ ثانیه، استریمِ بعد از آن ۱۸۰. count_tokens
        # دست‌نخورده می‌ماند (شرطِ ناظر-۱۳۶، ۱۵:۱۰).
        first_byte_cap = MESSAGE_TIMEOUT if count_tokens_call else FIRST_BYTE_TIMEOUT
        try:
            response, attempts = open_upstream(request, first_byte_cap)
            if ceiling:
                # ۴۲۹ِ بالادست: تا دو بار، با همان عددی که خودشان در Retry-After
                # می‌دهند. پیش از این، پاسخِ ۴۲۹ بی‌درنگ به کلاینت می‌رفت و
                # Claude Code پشتِ‌سرهم دوباره می‌زد (۲۴۱ خطا در ۹۰ دقیقه).
                tries = 0
                while (getattr(response, 'status', None) == 429
                       and tries < RETRY_429_MAX):
                    wait_s = retry_after_seconds(response, 1.0)
                    if wait_s > RETRY_429_WAIT_MAX:
                        break
                    try:
                        response.close()
                    except OSError:
                        pass
                    time.sleep(wait_s)
                    response, attempts = open_upstream(request, first_byte_cap)
                    tries += 1
                attempts += tries
        except (TimeoutError, OSError, urllib.error.URLError) as error:
            release_slot()
            elapsed = round((time.monotonic() - started) * 1000)
            if is_timeout(error):
                # `session_id` هم نوشته می‌شود: ردیفِ تایم‌اوت هم باید بداند مالِ کدام
                # چت بود (تعریف ۴۹ — بی‌صاحبِ امروز از همین مسیر می‌آمد).
                note({'time_utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
                      'provider': provider, 'work_type': 'messages', 'model': sent,
                      'requested': original_model, 'status': 504,
                      'session_id': session_id, 'session_source': session_source,
               'client_harness': client_harness, 'masir_workspace': masir_workspace,
               'app': app,
               'request_bytes': size,
                      'duration_ms': elapsed, 'attempts': 1,
                      'error': 'timeout', 'end_reason': 'failed'})
                set_status(provider, 504, f'مدلِ «{sent}» تا {first_byte_cap} ثانیه بایتِ اول را نفرستاد')
                return self.reply(504, json.dumps({'type': 'error', 'error': {
                    'type': 'api_error',
                    'message': f'مدلِ «{sent}» تا {first_byte_cap} ثانیه بایتِ اول را نفرستاد؛ '
                               f'سرویس جواب نداد، ارتباط نشکست.'}},
                    ensure_ascii=False).encode())
            note({'time_utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
                  'provider': provider, 'work_type': 'messages', 'model': sent,
                  'requested': original_model, 'status': 502,
                  'session_id': session_id, 'session_source': session_source,
               'client_harness': client_harness, 'masir_workspace': masir_workspace,
               'app': app,
               'request_bytes': size,
                  'duration_ms': elapsed, 'attempts': 2,
                  'error': 'transport_error: ' + str(error)[:180], 'end_reason': 'failed'})
            set_status(provider, 502, 'خطای انتقال به سرویس')
            return self.reply(502, json.dumps({'type': 'error', 'error': {
                'type': 'api_error',
                'message': f'ارتباط با سرویسِ {provider} برقرار نشد (دو بار تلاش شد): '
                           f'{str(error)[:160]}'}}, ensure_ascii=False).encode())
        if sem is not None:
            # جای صف با بسته‌شدنِ همین پاسخ آزاد می‌شود (بی هیچ مسیرِ فراموش‌شده).
            response = _SlotResponse(response, release_slot)
        spend = None
        asari_usage = {}
        pending = b''
        whole = b''
        stream_error = None
        client_gone = False
        first_byte = None
        first_byte_timeout = False
        with response:
            status = response.status
            headers_sent = False
            # استریم فقط برای تشخیص/عیب‌یابی تا ۱MiB نگه داشته می‌شود؛ بدنهٔ
            # غیرِاستریم (JSON) باید کامل باشد وگرنه usage/هزینهٔ مدل‌های بزرگ گم می‌شود.
            is_stream_body = 'text/event-stream' in (response.headers.get('Content-Type') or '').lower()
            whole_cap = (1 << 20) if is_stream_body else (32 << 20)

            def send_head():
                """هدرها فقط وقتی به کلاینت می‌روند که بدانیم پاسخ واقعاً شروع شده.

                برای ۲۰۰، تا رسیدنِ بایتِ اول صبر می‌کنیم؛ وگرنه اگر بایتِ اول
                نرسد هدرِ ۲۰۰ رفته بود و ۵۰۴ دیگر قابلِ گفتن نبود (شرطِ ناظر).
                """
                nonlocal headers_sent
                if headers_sent:
                    return
                headers_sent = True
                self.send_response(status)
                self.send_header('Content-Type', response.headers.get('Content-Type', 'application/json'))
                # Retry-Afterِ بالادست را نگه می‌داریم: کلاینت (Claude Code) با
                # همان فاصله صبر می‌کند، نه با تلاشِ پشتِ‌سرهم (۱۲ دسامبر ۲۰۲۶).
                ra = response.headers.get('Retry-After')
                if ra:
                    self.send_header('Retry-After', ra)
                self.send_header('Connection', 'close')
                self.end_headers()

            if status != 200:
                # خطای سرویس (۴۰۱/۴۲۹/۵۰۰…) خودش پاسخ است و باید فوراً برود.
                send_head()
            while True:
                try:
                    chunk = response.read1(65536)
                except (TimeoutError, OSError) as error:
                    if first_byte is None and status == 200:
                        # مرحلهٔ بایتِ اول تمام شد: هیچ هدری نرفته، پس ۵۰۴ پاک است.
                        first_byte_timeout = True
                        stream_error = 'first-byte: ' + str(error)[:140]
                        break
                    # وسطِ استریم ساکت ماند: ردیف ثبت می‌شود، نه استثنای ناخوانده
                    # (قبلاً ۱۹ بار همین‌جا traceback ریخته بود و ردیفی نمانده بود).
                    stream_error = 'stream: ' + str(error)[:140]
                    break
                if not chunk:
                    break
                if first_byte is None:
                    first_byte = time.monotonic()
                    send_head()
                    # بایتِ اول رسید؛ از این‌جا سقفِ بلندِ استریم برمی‌گردد.
                    relax(response, MESSAGE_TIMEOUT)
                try:
                    self.wfile.write(chunk)
                    self.wfile.flush()
                except OSError:
                    # کلاینت خودش قطع کرد (کلود کد بی‌خیال شد) — نه خطای دروازه.
                    client_gone = True
                    break
                if noe_of(provider) == 'proxy' and or_id is None:
                    m = re.search(rb'"id"\s*:\s*"(msg_[A-Za-z0-9]+)"', chunk)
                    if m:
                        or_id = m.group(1).decode()
                if len(whole) < whole_cap:
                    whole += chunk[:max(0, whole_cap - len(whole))]
                pending += chunk
                while b'\n' in pending:
                    line, pending = pending.split(b'\n', 1)
                    if not line.startswith(b'data:'):
                        continue
                    try:
                        event = json.loads(line[5:])
                    except ValueError:
                        continue
                    if not isinstance(event, dict):
                        continue
                    # The final usage block (with opencode.list_cost) rides the
                    # last message_delta — it never appears in a plain JSON body
                    # while streaming (measured ۲۲ نوامبر ۲۰۲۶).
                    usage = event.get('usage')
                    if not isinstance(usage, dict):
                        usage = (event.get('message') or {}).get('usage')
                    if provider == 'asari' and isinstance(usage, dict):
                        # usage در استریمِ Anthropic تکه‌تکه است: message_start
                        # ورودی/کش را دارد و message_delta خروجیِ تجمعی. بیشینه
                        # نگه داشته می‌شود تا هیچ تکه‌ای تکهٔ قبلی را پاک نکند.
                        for k in ('input_tokens', 'output_tokens',
                                  'cache_read_input_tokens', 'cache_creation_input_tokens'):
                            v = usage.get(k)
                            if isinstance(v, (int, float)) and v > asari_usage.get(k, 0):
                                asari_usage[k] = v
                    found = spend_from(json.dumps({'model': sent, 'usage': usage}))
                    if found and found.get('list_cost') is not None:
                        spend = found
                if len(pending) > 1 << 20:
                    pending = b''
        # پاسخِ ۲۰۰ِ بی‌بدنه: هیچ chunk‌ای نیامد، پس send_head() هرگز صدا زده نشد و
        # کلاینت بدون هدر EOF می‌دید. هدرها را همین‌جا بفرست تا پاسخِ خالی درست بسته شود.
        if status == 200 and not headers_sent and not first_byte_timeout:
            send_head()
        if first_byte_timeout:
            elapsed = round((time.monotonic() - started) * 1000)
            note({'time_utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
                  'provider': provider, 'work_type': 'messages', 'model': sent,
                  'requested': original_model, 'status': 504,
                  'session_id': session_id, 'session_source': session_source,
               'client_harness': client_harness, 'masir_workspace': masir_workspace,
               'app': app,
               'request_bytes': size,
                  'duration_ms': elapsed, 'attempts': attempts,
                  'error': 'first_byte_timeout', 'end_reason': 'failed'})
            set_status(provider, 504, f'مدلِ «{sent}» تا {first_byte_cap} ثانیه بایتِ اول را نفرستاد')
            return self.reply(504, json.dumps({'type': 'error', 'error': {
                'type': 'api_error',
                'message': f'مدلِ «{sent}» تا {first_byte_cap} ثانیه بایتِ اول را نفرستاد؛ '
                           f'سرویس جواب نداد، ارتباط نشکست.'}},
                ensure_ascii=False).encode())
        if provider == 'asari' and spend is None and asari_usage:
            spend = asari_spend(sent, asari_usage)
        if spend is None and status == 200:
            spend = spend_from(whole, provider)
        try:
            # Asari روی ۲۰۰ هدرِ X-Serving-Request-Id می‌دهد و روی ۴۲۹ فقط
            # X-Request-Id؛ هر دو نگه داشته می‌شود تا پشتیبانی بتواند پیگیری کند.
            upstream_id = ((response.headers or {}).get('X-Serving-Request-Id')
                           or (response.headers or {}).get('X-Request-Id'))
        except AttributeError:
            upstream_id = None
        t_end = time.monotonic()
        wait_ms = round(((first_byte or t_end) - started) * 1000)
        stream_ms = round((t_end - (first_byte or t_end)) * 1000)
        row = {'time_utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
               'provider': provider,
               'work_type': work_type,
               'model': sent,
               'requested': original_model, 'status': status,
               'session_id': session_id, 'session_source': session_source,
               'client_harness': client_harness, 'masir_workspace': masir_workspace,
               'app': app,
               'request_bytes': size,
               'upload_ms': upload_ms, 'wait_ms': wait_ms, 'stream_ms': stream_ms,
               # مدتِ کل مستقل از سه جزء اندازه‌گیری می‌شود تا آزمونِ
               # «جمع = کل» واقعاً چیزی را بسنجد (خرابکاریِ اولش کور بود).
               'duration_ms': round((t_end - t0) * 1000),
               'attempts': attempts}
        # شناسهٔ درخواستِ خودِ Asari (srv-…): پشتیبانیِ آن‌ها برای پیگیری همین را
        # می‌خواهد؛ پیش از این ذخیره نمی‌شد (۱۲ دسامبر ۲۰۲۶).
        if upstream_id:
            row['upstream_request_id'] = upstream_id
        # تعریف ۴۹ حالتِ ۴: ردیفی که ۲۰۰ گرفت ولی مصرف ندارد، باید **علتِ صریح**
        # داشته باشد، نه «نامعلوم». سه فیلد، همه اندازه‌گیری‌شده — نه حدس.
        row['stream_bytes'] = len(whole)
        row['first_byte_ms'] = wait_ms
        # ۶۰ بایتِ اولِ پاسخ، تا ریشهٔ «۲۱ بایت و تمام» یک‌باره دیده شود
        # (ناظر-۱۳۶، ۲۵ نوامبر ۰۵:۰۶). قابِ کنترلی است، نه متنِ کاربر.
        if isinstance(whole, bytes) and whole:
            row['aval_byte_pasokh'] = whole[:60].decode('utf-8', 'replace')
        # تعریف ۴۹، حالتِ ۳ و ۵ — اول کدِ خطا، بعد شکلِ پاسخ (ناظر-۱۳۶، ۲۵ نوامبر
        # ۰۵:۴۸). «۲۱ بایتِ بی‌مصرف» پاسخِ count_tokens بود، نه استریمِ خالی؛ و ردیفِ
        # ۴۰۰ «failed» است، نه «usage_missing». شمارشِ توکن رایگان است ⇒ پولِ گم‌شده نبود.
        if status != 200:
            row['end_reason'] = 'failed'
        elif (row.get('aval_byte_pasokh') or '').lstrip().startswith('{"input_tokens'):
            row['end_reason'] = 'ok'
            row['work_type'] = 'count_tokens'
        elif stream_error:
            row['end_reason'] = 'stream_error'
        elif client_gone:
            row['end_reason'] = 'client_gone'
        elif isinstance(spend, dict) and spend.get('list_cost') is not None:
            row['end_reason'] = 'ok'
        elif len(whole) == 0:
            row['end_reason'] = 'empty_stream'
        else:
            row['end_reason'] = 'usage_missing'
        if stream_error:
            row['stream_error'] = stream_error
        if client_gone:
            row['client_gone'] = True
        if mapped_from and mapped_from != sent:
            row['mapped_from'] = mapped_from
        if noe_of(provider) == 'proxy' and or_id:
            row['or_response_id'] = or_id
        # پولِ OpenRouter فقط در requests.jsonlِ پروکسی شمرده می‌شود؛ ردیفِ
        # دروازه برای آن مسیر عددِ هزینه ندارد (شرطِ ناظر-۱۳۶، ۱۹:۴۲).
        # Asari هم مثل اوپن کد هزینه‌اش را در همین ردیف می‌نویسد (از توکن‌ها
        # حساب می‌شود، چون خودشان list_cost نمی‌دهند). OpenRouter همچنان فقط در
        # `requests.jsonl`ِ پروکسی شمرده می‌شود.
        if spend and provider in ('opencode', 'asari'):
            row.update({k: v for k, v in spend.items() if v is not None})
        if status >= 400:
            row['error'] = whole[:300].decode('utf8', 'replace')
        if status in ALARM_STATUSES:
            set_status(provider, status, f'پاسخِ {status} از سرویسِ {provider}')
        elif status == 200:
            clear_status(provider)
        note(row)
        self.close_connection = True


def snapshot():
    """Aggregate windows from Go plus per-model spend measured here."""
    status, raw = upstream('/v1/usage')
    usage = json.loads(raw).get('usage') if status == 200 else None
    per_model = {}
    month = time.strftime('%Y-%m', time.gmtime())
    # Every request this month that carries no list_cost, whatever its model:
    # the first gateway version wrote ۶۵ such rows (no model, no price), and a
    # future row with a model but no price must land here too instead of
    # slipping into per_model silently (شرطِ ناظر-۱۳۶، ۲۲ نوامبر).
    # count_tokens is free by nature and is excluded on purpose.
    unpriced_times = []
    if USAGE.exists():
        for line in USAGE.read_text(errors='replace').splitlines():
            try:
                row = json.loads(line)
            except ValueError:
                continue
            if not str(row.get('time_utc', '')).startswith(month):
                continue
            # بی‌قیمت فقط ردیف‌های مسیرِ اوپن‌کد: پولِ OpenRouter در
            # requests.jsonlِ پروکسی شمرده می‌شود و این‌جا عدد ندارد.
            provider = row.get('provider') or 'opencode'
            if (provider == 'opencode' and row.get('list_cost') is None
                    and row.get('work_type') != 'count_tokens'):
                unpriced_times.append(str(row.get('time_utc', '')))
            model = row.get('model')
            if not model:
                continue
            # count_tokens costs nothing; counting it as a paid request made the
            # menubar read «۸ درخواست» when six were free tokenizations
            # (ناظر-۱۳۶، ۲۲ نوامبر). Legacy rows without work_type are neither.
            acc = per_model.setdefault(model, {'requests': 0, 'count_tokens': 0,
                                               'unpriced': 0, 'list_cost': 0.0,
                                               'provider': provider})
            # Rows written before work_type existed are still classifiable: a
            # cost means it was a real message; no cost means a tokenization.
            work = row.get('work_type') or ('messages' if row.get('list_cost') is not None else None)
            if work == 'count_tokens':
                acc['count_tokens'] += 1
            elif work == 'messages':
                acc['requests'] += 1
            else:
                acc['unpriced'] += 1
            acc['list_cost'] += float(row.get('list_cost') or 0)
    caps = {}
    if CAPS.exists():
        try:
            caps = json.loads(CAPS.read_text())
        except ValueError:
            caps = {}
    for model, acc in per_model.items():
        cap = caps.get(model)
        if isinstance(cap, (int, float)) and cap > 0:
            acc['monthly_cap'] = cap
            acc['remaining'] = round(max(0.0, cap - acc['list_cost']), 6)
            acc['used_percent'] = round(100 * acc['list_cost'] / cap, 2)
        acc['list_cost'] = round(acc['list_cost'], 6)
    honesty = {'unpriced_requests': len(unpriced_times),
               'from': min(unpriced_times) if unpriced_times else None,
               'to': max(unpriced_times) if unpriced_times else None}
    return {'fetched_at': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
            'usage': usage, 'month': month, 'per_model': per_model, 'caps': caps,
            'honesty': honesty}


if __name__ == '__main__':
    if not GATEWAY_AUTH_KEY:
        raise SystemExit('کلید OpenCode Go در Keychain نیست.')
    # خطوطِ providers.toml پیش از پذیرفتنِ اولین درخواست خوانده می‌شوند؛ اگر
    # مفسر TOML نفهمد، دروازه باید همین‌جا بمیرد، نه ۵۰۳ پشتِ ۵۰۳ بدهد.
    try:
        pishfarz_ha()
    except RuntimeError as error:
        raise SystemExit(f'دروازه بالا نمی‌آید: {error}')
    RUNTIME.mkdir(parents=True, exist_ok=True, mode=0o700)
    server = http.server.ThreadingHTTPServer(('127.0.0.1', PORT), Handler)
    server.daemon_threads = True
    print(f'listening 127.0.0.1:{PORT}', flush=True)
    server.serve_forever()
