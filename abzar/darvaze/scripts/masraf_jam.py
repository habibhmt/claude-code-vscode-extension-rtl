#!/usr/bin/env python3
"""masraf-jam — تنها نویسندهٔ منبعِ حقیقتِ مصرف (پروپوزال ۵۳، فاز ۰ + ۳).

حبیب ۲۶ نوامبر ۲۰۲۶: «این قضیه باید یه منبع حقیقت داشته باشه که هم اون اپ هم این
پنجره فلوت … از اون منبع حقیقت بیان بیرون … تماس‌های اوپن‌روتر و اوپن‌کد ۱۰۰٪ …
با چه اپی چه هارنسی و چه مدلی … تو لیست باشه».

قاعده‌ها (سند ۵۳):
  • `truth.jsonl` فقط-افزودنی است؛ در جریانِ عادی هیچ‌جا با 'w' باز نمی‌شود
    (تنها `--rebuild` یک‌بار از نو می‌سازد و با os.replace جابه‌جا می‌کند).
  • `truth-summary.json` خلاصهٔ کوچک است و اتمیک نوشته می‌شود (tmp + replace).
    همهٔ خواننده‌ها (اپِ ClaudeUsage، پنلِ شناورِ IDE) فقط همین را می‌خوانند.
  • دو عددِ جدا، **بی جمعِ کل**: نقدِ اوپن‌روتر و معادلِ اشتراکِ اوپن‌کد.
  • عددِ ساختگی ممنوع: نبودِ منبع ⇒ null + دلیل، نه صفر.

اجرا: هر ۳۰ ثانیه با launchd (com.habib.masraf-jam). دستی هم می‌شود اجرا کرد.
"""
import datetime
import fcntl
import json
import os
import re
import urllib.error
import urllib.request
from pathlib import Path

try:
    from compression import zstd as _zstd
except ImportError:  # Python < 3.14
    _zstd = None

HOME = Path.home()
ROOT = Path(__file__).resolve().parents[1]
# مسیرها با متغیرِ محیط هم قابلِ جای‌گزینی‌اند تا آزمون بتواند روی کپیِ جدا اجرا شود
# (خرابکاریِ عمدی نباید به فایلِ زنده دست بزند).
USAGE = Path(os.environ.get('MASAF_USAGE') or ROOT / '.runtime/opencode-go/usage.jsonl')
OUT_DIR = Path(os.environ.get('MASAF_OUT')
               or HOME / 'Library/Application Support/claude-usage')
TRUTH = OUT_DIR / 'truth.jsonl'
SUMMARY = OUT_DIR / 'truth-summary.json'
ENV_FILE = Path(os.environ.get('MASAF_ENV') or HOME / '.dsh/.env')
PROVIDERS = Path(os.environ.get('MASAF_PROVIDERS') or ROOT / 'providers.toml')
SESSIONS_DIR = Path(os.environ.get('MASAF_SESSIONS') or HOME / '.claude/sessions')
PROJECTS_DIR = Path(os.environ.get('MASAF_PROJECTS') or HOME / '.claude/projects')
BASELINE = OUT_DIR / 'credit-baseline.json'
LIFETIME = Path(os.environ.get('MASAF_LIFETIME') or OUT_DIR / 'chat-lifetime.json')
CHAT_DETAIL = Path(os.environ.get('MASAF_CHAT_DETAIL') or OUT_DIR / 'chat-detail.json')
TITLES = OUT_DIR / 'chat-titles.json'
CALLS = Path(os.environ.get('MASAF_CALLS') or OUT_DIR / 'calls.json')
STATE = Path(os.environ.get('MASAF_STATE') or OUT_DIR / 'masraf-jam-state.json')
FOLDER_CACHE = Path(os.environ.get('MASAF_FOLDER_CACHE') or OUT_DIR / 'folder-map.json')
DSH_SESSIONS = Path(os.environ.get('MASAF_DSH_SESSIONS') or HOME / '.dsh/sessions')
DSH_STATE = Path(os.environ.get('MASAF_DSH_STATE') or OUT_DIR / 'dsh-sessions-state.json')
PRICING = Path(os.environ.get('MASAF_PRICING') or ROOT / 'pricing.json')
PROVIDER_MAP_DSH = {'opencode-go': 'opencode', 'asari': 'asari'}
OR_ATTR = Path(os.environ.get('MASAF_OR_ATTR')
               or ROOT / '.runtime/live-request-trace/provider-attribution.jsonl')
GATEWAY = os.environ.get('MASAF_GATEWAY') or 'http://127.0.0.1:50990'
CREDITS_URL = os.environ.get('MASAF_CREDITS_URL') or 'https://openrouter.ai/api/v1/credits'
ACTIVITY_URL = os.environ.get('MASAF_ACTIVITY_URL') or 'https://openrouter.ai/api/v1/activity'
TITLE_MAX = 60
TITLES_TTL = 300
STUCK_TRIES = 3        # چند اجرا سرِ سطرِ نیمه‌نوشته بایستیم، پیش از ردکردنش
CALLS_LIMIT = 300      # آخرین تماس‌ها برای تبِ «Calls» (فاز ۴ سند ۵۳)
CALLS_FIELDS = ('ts', 'app', 'harness', 'provider', 'model_req', 'model_sent', 'status',
                'tokens_in', 'tokens_out', 'tokens_cache', 'cost_list', 'session',
                'workspace', 'req_id', 'error', 'attribution')


def _state_read():
    try:
        return json.loads(STATE.read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return {}


def _state_write(data):
    try:
        tmp = STATE.with_suffix('.tmp')
        tmp.write_text(json.dumps(data, ensure_ascii=False), encoding='utf-8')
        os.replace(tmp, STATE)
    except OSError:
        pass

# پنجرهٔ «امروز» = نیمه‌شبِ تهران (۲۰:۳۰ UTC روزِ قبل)، همان قاعدهٔ update_truth_today
TEHRAN = datetime.timezone(datetime.timedelta(hours=3, minutes=30))


def now_utc():
    return datetime.datetime.now(datetime.timezone.utc)


def today_start_utc():
    local = now_utc().astimezone(TEHRAN)
    start = datetime.datetime.combine(local.date(), datetime.time.min, tzinfo=TEHRAN)
    return start.astimezone(datetime.timezone.utc)


def tehran_month(ts):
    """ماهِ تهرانِ یک مهرزمانِ UTC (`2026-11-30T21:00:00Z` ⇒ «2026-12»).

    باگِ ۲۹ نوامبر ۲۰۲۶: `month_prefix` با تاریخِ تهران ساخته می‌شد ولی با رشتهٔ UTC
    مقایسه می‌شد ⇒ در ۳٫۵ ساعتِ آخرِ ماه، جمعِ ماه صفر می‌شد.
    """
    text = str(ts or '').strip()
    if not text:
        return ''
    try:
        moment = datetime.datetime.fromisoformat(text.replace('Z', '+00:00'))
    except ValueError:
        return ''
    if moment.tzinfo is None:
        moment = moment.replace(tzinfo=datetime.timezone.utc)
    return moment.astimezone(TEHRAN).date().isoformat()[:7]


def management_key():
    """کلیدِ مدیریتِ OpenRouter از ~/.dsh/.env؛ هرگز چاپ نمی‌شود."""
    try:
        text = ENV_FILE.read_text(encoding='utf-8')
    except OSError:
        return None
    for raw in text.splitlines():
        line = raw.strip()
        if line.startswith('export '):
            line = line[7:].strip()
        if not line or line.startswith('#') or '=' not in line:
            continue
        name, value = line.split('=', 1)
        if name.strip() != 'OPENROUTER_MANAGEMENT_KEY':
            continue
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in '"\'':
            value = value[1:-1]
        return value or None
    return None


def live_credit():
    """(remaining, total, used, reason) از API؛ شکست ⇒ Noneها + دلیل.
    عددِ کهنه جای تازه نمی‌نشیند: خطای شبکه یعنی «—»، نه عددِ قبلی."""
    key = management_key()
    if not key:
        return None, None, None, 'no_management_key'
    try:
        req = urllib.request.Request(CREDITS_URL, headers={
            'Authorization': 'Bearer ' + key, 'User-Agent': 'masraf-jam/2'})
        with urllib.request.urlopen(req, timeout=15) as response:
            data = json.load(response).get('data', {})
        total = float(data['total_credits'])
        used = float(data['total_usage'])
        return round(total - used, 6), total, round(used, 6), 'live'
    except (urllib.error.URLError, OSError, ValueError, KeyError) as error:
        return None, None, None, type(error).__name__


def asari_credit_total():
    """سقفِ اعتبارِ Asari از `providers.toml`، نه از حافظه.

    عدد فقط «سقفِ اعلام‌شده» است؛ مصرف را `summarize()` از ردیف‌های دروازه
    می‌شمارد. اگر کلید نبود یا فایل خراب بود، None با دلیل — نه صفرِ دروغ.
    """
    try:
        import tomllib
        with PROVIDERS.open('rb') as handle:
            data = tomllib.load(handle)
        value = (data.get('asari') or {}).get('credit_usd')
        return float(value) if value is not None else None
    except (OSError, ValueError, TypeError):
        return None


def spent_since_midnight(used_total):
    """هزینهٔ نقدِ اوپن‌روتر از نیمه‌شبِ تهران = total_usage فعلی − مقدارِ اولِ امروز.

    چرا از total_usage و نه از `list_cost` ردیف‌ها: بیشترِ تماس‌های اوپن‌روتر
    از دروازه نمی‌گذرند و در usage.jsonl نیستند؛ total_usage حسابِ واقعیِ کلید است
    و هر تماس را می‌گیرد، از هر اپ و هر هارنسی (سند ۵۳، ریشهٔ «$۰٫۰۰ دروغ»).
    """
    if used_total is None:
        return None, None, 'credit_unavailable'
    day = now_utc().astimezone(TEHRAN).date().isoformat()
    try:
        base = json.loads(BASELINE.read_text(encoding='utf-8'))
    except (OSError, ValueError):
        base = None
    if not base or base.get('day') != day or used_total < (base.get('used') or 0):
        base = {'day': day, 'used': used_total,
                'at': now_utc().isoformat(timespec='seconds').replace('+00:00', 'Z')}
        tmp = BASELINE.with_suffix('.tmp')
        tmp.write_text(json.dumps(base, ensure_ascii=False), encoding='utf-8')
        os.replace(tmp, BASELINE)
    return round(used_total - base['used'], 6), base['at'], 'live'


def or_cost_map():
    """قیمتِ رسمی و اندازه‌گیری‌شدهٔ تک‌تک تماس‌های OpenRouter از `provider-attribution.jsonl`.
    کلید = پسوندِ شناسهٔ generation (`gen-<ts>-<suffix>` ←→ `msg_<suffix>` در `or_response_id`).
    هیچ تخمینی نیست: نبودنِ ردیف ⇒ None."""
    costs = {}
    try:
        with OR_ATTR.open(encoding='utf-8', errors='replace') as handle:
            for line in handle:
                line = line.strip()
                if not line:
                    continue
                try:
                    row = json.loads(line)
                except ValueError:
                    continue
                gen = str(row.get('generation') or '')
                cost = row.get('cost')
                if '-' in gen and isinstance(cost, (int, float)):
                    costs[gen.rsplit('-', 1)[-1]] = round(float(cost), 6)
    except OSError:
        return {}
    return costs


def _or_cost_for(raw, or_costs):
    """اگر تماس مالِ OpenRouter است و `or_response_id` دارد، قیمتِ واقعی‌اش را از نقشه می‌آورد."""
    if not or_costs or raw.get('provider') != 'openrouter':
        return None
    oid = str(raw.get('or_response_id') or '')
    if not oid:
        return None
    suffix = oid.split('_', 1)[-1] if '_' in oid else oid
    return or_costs.get(suffix)


def normalize(raw, src, or_costs=None):
    """ردیفِ خامِ دروازه ⇒ ۱۹ ستونِ سند ۵۳. `req_id` = سطرِ منبع (`src:n`) —
    تنها شناسه‌ای که تکراری نمی‌شود؛ ردیف‌های بی‌req_id با هشِ محتوا یکی می‌شدند
    و ۱٬۱۷۷ ردیفِ تکراری می‌ساختند (۲۶ نوامبر ۲۰۲۶)."""
    workspace = (raw.get('masir_workspace') or '').strip()
    if workspace == '-':
        workspace = ''          # هرمس دستی «-» می‌فرستد (config.yaml)
    harness = raw.get('client_harness')
    if harness in ('missing', ''):
        harness = None
    cost_list = raw.get('list_cost')
    if cost_list is None:
        cost_list = _or_cost_for(raw, or_costs)
    return {
        'ts': raw.get('time_utc'),
        'ts_ms': raw.get('ts_ms'),
        'req_id': f'src:{src}',
        'src': src,
        'gateway_req_id': raw.get('req_id'),
        'or_response_id': raw.get('or_response_id'),
        'provider': raw.get('provider'),
        'app': (raw.get('app') or None),   # فاز ۱: سرآیندِ X-App از رپر
        'profile': 'default',
        'harness': harness,
        'workspace': workspace or None,
        'session': raw.get('session_id'),
        'chat_title': None,                # در خلاصه از رونوشت پر می‌شود
        'model_req': raw.get('requested'),
        'model_sent': raw.get('model'),
        'tokens_in': raw.get('input'),
        'tokens_out': raw.get('output'),
        'tokens_cache': raw.get('cache_read'),
        'cost_list': cost_list,
        'cost_allowance': raw.get('allowance'),
        'status': raw.get('status'),
        'error': raw.get('error'),
        'attribution': 'app_header' if raw.get('app') else 'before_app_header',
    }


def last_src():
    """شمارهٔ سطرِ آخرین ردیفِ نوشته‌شده در truth.jsonl (بدون بازخوانیِ کلِ فایل).

    ردیف‌های DSH (خوانندهٔ فقط‌خواندنی) هم در همین فایل‌اند ولی src ندارند؛ پس تا
    رسیدن به ردیفِ srcدار به عقب برمی‌گردیم (پیش‌تر اگر ته فایل ردیفِ بی‌src بود،
    صفر برمی‌گشت و کل usage دوباره خوانده می‌شد)."""
    try:
        with TRUTH.open('rb') as handle:
            handle.seek(0, os.SEEK_END)
            pos = handle.tell()
            rest = b''
            while pos > 0:
                step = min(pos, 65536)
                pos -= step
                handle.seek(pos)
                chunk = handle.read(step) + rest
                lines = chunk.split(b'\n')
                rest = lines[0]
                for line in reversed(lines[1:]):
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        row = json.loads(line.decode('utf-8', 'replace'))
                    except ValueError:
                        continue
                    src = row.get('src')
                    if isinstance(src, int):
                        return src
            if rest.strip():
                try:
                    row = json.loads(rest.decode('utf-8', 'replace'))
                    src = row.get('src')
                    if isinstance(src, int):
                        return src
                except ValueError:
                    pass
    except OSError:
        return 0
    return 0


def _dsh_pricing():
    try:
        data = json.loads(PRICING.read_text(encoding='utf-8'))
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def _dsh_cost(provider, model, usage, pricing):
    tiers = (pricing.get(provider) or {}).get(model) if isinstance(pricing.get(provider), dict) else None
    if not isinstance(tiers, dict) or not all(isinstance(tiers.get(k), (int, float)) for k in ('in', 'cache', 'out')):
        return None
    inp = usage.get('inputTokens')
    out = usage.get('outputTokens')
    if not isinstance(inp, (int, float)) or not isinstance(out, (int, float)):
        return None
    cached = usage.get('cacheReadTokens') if isinstance(usage.get('cacheReadTokens'), (int, float)) else 0
    written = usage.get('cacheWriteTokens') if isinstance(usage.get('cacheWriteTokens'), (int, float)) else 0
    value = ((inp + written) * tiers['in'] + cached * tiers['cache'] + out * tiers['out']) / 1_000_000
    return round(value, 10)


def append_dsh_sessions():
    """خوانندهٔ فقط‌خواندنیِ لاگِ سشن‌های DSH (عوضِ دیمنِ dsh_usage_sync که به usage می‌نوشت).

    ردیف‌ها را مستقیم به truth.jsonl اضافه می‌کند با req_id یکتای `dsh:<session_id>:<seq>؛
    قبل از افزودن، req_idهای موجود در truth خوانده می‌شوند تا حتی با پاک‌شدنِ فایلِ state
    هم ردیف تکراری اضافه نشود.`usage.jsonl` دست‌نخورده می‌ماند.
    """
    if _zstd is None or not DSH_SESSIONS.is_dir():
        return 0
    pricing = _dsh_pricing()
    try:
        state = json.loads(DSH_STATE.read_text(encoding='utf-8'))
        files = state.get('files') if isinstance(state, dict) and isinstance(state.get('files'), dict) else {}
    except (OSError, ValueError):
        files = {}
    seen = set()
    try:
        with TRUTH.open(encoding='utf-8', errors='replace') as handle:
            for line in handle:
                if 'dsh:' not in line:
                    continue
                try:
                    rid = json.loads(line).get('req_id')
                except ValueError:
                    continue
                if isinstance(rid, str) and rid.startswith('dsh:'):
                    seen.add(rid)
    except OSError:
        seen = set()
    rows = []
    for path in sorted(DSH_SESSIONS.glob('*/session-*/session.v4.jsonl.zstd')):
        key = str(path)
        try:
            st = path.stat()
            prev = files.get(key) if isinstance(files.get(key), dict) else {}
            if prev.get('mtime_ns') == st.st_mtime_ns and prev.get('size') == st.st_size:
                continue
            text = _zstd.decompress(path.read_bytes()).decode('utf-8', 'replace')
        except Exception:
            continue
        last = int(prev.get('max_seq') or 0)
        max_seq = last
        session_id = path.parent.name
        ws = None
        for line in text.splitlines():
            try:
                event = json.loads(line)
            except ValueError:
                continue
            typ = event.get('type')
            if typ == 'session':
                ws = event.get('cwd') or ws
                session_id = event.get('id') or session_id
                continue
            if typ != 'assistant/message':
                continue
            seq = int(event.get('seq') or 0)
            if seq <= last:
                continue
            if seq > max_seq:
                max_seq = seq
            data = event.get('data') or {}
            msg = data.get('message') or {}
            source = msg.get('source') or {}
            provider = source.get('provider')
            if provider not in PROVIDER_MAP_DSH:
                continue
            u = data.get('usage') or {}
            if not isinstance(u.get('inputTokens'), (int, float)) and not isinstance(u.get('outputTokens'), (int, float)):
                continue
            response = (source.get('replayState') or {}).get('response') or {}
            model = source.get('model') or response.get('responseModel') or ''
            ts_ms = event.get('time')
            if not isinstance(ts_ms, (int, float)):
                ts_ms = int(now_utc().timestamp() * 1000)
            ts = datetime.datetime.fromtimestamp(ts_ms / 1000, tz=datetime.timezone.utc).isoformat(timespec='seconds').replace('+00:00', 'Z')
            rid = f'dsh:{session_id}:{seq}'
            if rid in seen:
                continue
            row = {
                'ts': ts, 'ts_ms': ts_ms, 'req_id': rid, 'src': None, 'gateway_req_id': None,
                'provider': PROVIDER_MAP_DSH[provider], 'app': 'dsh', 'profile': 'default',
                'harness': 'dsh', 'workspace': ws, 'session': session_id, 'chat_title': None,
                'model_req': model, 'model_sent': model,
                'tokens_in': u.get('inputTokens'), 'tokens_out': u.get('outputTokens'),
                'tokens_cache': u.get('cacheReadTokens', 0),
                'cost_list': _dsh_cost(provider, model, u, pricing), 'cost_allowance': None,
                'status': 200, 'error': None, 'attribution': 'dsh_session',
            }
            rows.append(row)
            seen.add(rid)
        files[key] = {'mtime_ns': st.st_mtime_ns, 'size': st.st_size, 'max_seq': max_seq}
    if rows:
        TRUTH.parent.mkdir(parents=True, exist_ok=True)
        with TRUTH.open('a', encoding='utf-8') as out:
            for row in rows:
                out.write(json.dumps(row, ensure_ascii=False) + '\n')
    try:
        DSH_STATE.parent.mkdir(parents=True, exist_ok=True)
        tmp = DSH_STATE.with_suffix('.tmp')
        tmp.write_text(json.dumps({'files': files}, ensure_ascii=False), encoding='utf-8')
        os.replace(tmp, DSH_STATE)
    except OSError:
        pass
    return len(rows)


def append_new():
    """سطرهای تازهٔ usage.jsonl را به truth.jsonl اضافه می‌کند؛ تعداد را برمی‌گرداند.

    باگِ ۲۹ نوامبر ۲۰۲۶: اینجا `continue` بود. اگر سطرِ N نیمه‌نوشته و N+1 سالم بود،
    `last_src()` سراغِ N+1 می‌رفت و سطرِ N برای همیشه گم می‌شد. حالا سرِ سطرِ نیمه‌نوشته
    می‌ایستد و تا ۳ اجرای بعدی همان سطر را دوباره می‌خواند؛ خرابِ ماندگار هم بعد از
    ۳ بار رد می‌شود تا بقیهٔ فایل پشتِ آن نماند.
    """
    start = last_src()
    added = 0
    state = _state_read()
    stuck = state.get('stuck_src')
    tries = int(state.get('tries') or 0)
    stopped = False
    or_costs = or_cost_map()
    with USAGE.open(encoding='utf-8', errors='replace') as handle, \
            TRUTH.open('a', encoding='utf-8') as out:
        for src, line in enumerate(handle, start=1):
            if src <= start:
                continue
            line = line.strip()
            if not line:
                continue
            try:
                raw = json.loads(line)
            except ValueError:
                if stuck == src and tries >= STUCK_TRIES:
                    stuck, tries = None, 0       # خرابِ ماندگار: رد شو، وگرنه ingestion می‌خوابد
                    _state_write({})
                    continue
                _state_write({'stuck_src': src, 'tries': (tries + 1) if stuck == src else 1})
                stopped = True
                break
            out.write(json.dumps(normalize(raw, src, or_costs), ensure_ascii=False) + '\n')
            added += 1
    if not stopped:
        _state_write({})
    return added


def rebuild():
    """یک‌بار: truth.jsonl از صفر و با کلیدِ سطرِ منبع. بعد از آن دیگر لازم نیست."""
    TRUTH.parent.mkdir(parents=True, exist_ok=True)
    tmp = TRUTH.with_suffix('.rebuild')
    count = 0
    or_costs = or_cost_map()
    with USAGE.open(encoding='utf-8', errors='replace') as handle, \
            tmp.open('w', encoding='utf-8') as out:
        for src, line in enumerate(handle, start=1):
            line = line.strip()
            if not line:
                continue
            try:
                raw = json.loads(line)
            except ValueError:
                continue
            out.write(json.dumps(normalize(raw, src, or_costs), ensure_ascii=False) + '\n')
            count += 1
    os.replace(tmp, TRUTH)
    return count


def _encode_poushe(path):
    """همان رمزگذاریِ فهرستِ رونوشت‌ها: هر نویسهٔ غیرِ حرف‌ونقش (`/`، `_`، `.`، فاصله) ⇒ یک خط‌تیره."""
    return re.sub(r'[^A-Za-z0-9]+', '-', str(path))


def _decode_poushe(name, parts=None, index=0, current=Path('/'), depth=0):
    """نامِ رمزشدهٔ پوشه ⇒ مسیرِ واقعیِ روی دیسک، با تطبیقِ بازگشتی.

    رمزگذاری یک‌طرفه است (خط‌تیره‌ها گم می‌شوند)، ولی خودِ دیسک داور است: هر تکهٔ
    ممکن را می‌آزماییم و آخرش می‌سنجیم که رمزگذاریِ مسیرِ پیداشده **عیناً** همان نام
    باشد. پس هیچ مسیرِ غلطی برنمی‌گردد؛ نبودنش «» است، نه حدس.
    """
    if parts is None:
        parts = name.lstrip('-').split('-')
    if index == len(parts):
        return str(current) if _encode_poushe(current) == name else ''
    if depth > 12:
        return ''
    for end in range(len(parts), index, -1):
        piece = '-'.join(parts[index:end])
        # `_` و `.` هم به خط‌تیره تبدیل می‌شوند، پس هر تکه با هر سه نویسه آزموده می‌شود
        for variant in (piece, piece.replace('-', '_'), piece.replace('-', '.')):
            candidate = current / variant
            try:
                if not candidate.exists():
                    continue
            except OSError:
                continue
            found = _decode_poushe(name, parts, end, candidate, depth + 1)
            if found:
                return found
    return ''


def folder_map():
    """نامِ رمزشدهٔ پوشهٔ رونوشت ⇒ مسیرِ واقعی، برای **همهٔ** پوشه‌های فهرستِ رونوشت‌ها.

    پیش از ۲۹ نوامبر ۲۰۲۶ فقط یک سطح از خانه و `1-MY-WORK` رمز می‌شد و ۱۰۰ پوشه از
    ۱۵۴ پوشه «بی‌مسیر» می‌ماند (۲۵٪ پولِ ماه بی‌صاحب). حالا نام‌ها از خودِ
    `projects` می‌آیند و روی دیسک تطبیق داده می‌شوند.
    """
    plain = {}
    try:
        names = sorted(entry.name for entry in PROJECTS_DIR.iterdir() if entry.is_dir())
    except OSError:
        names = []
    cached = {}
    try:
        data = json.loads(FOLDER_CACHE.read_text(encoding='utf-8'))
        if data.get('names') == names:
            return data.get('map') or {}
        cached = data.get('map') or {}
    except (OSError, ValueError):
        pass
    for name in names:
        if cached.get(name):
            plain[name] = cached[name]
            continue
        found = _decode_poushe(name)
        if found:
            plain[name] = found
    try:
        tmp = FOLDER_CACHE.with_suffix('.tmp')
        tmp.write_text(json.dumps({'names': names, 'map': plain}, ensure_ascii=False), encoding='utf-8')
        os.replace(tmp, FOLDER_CACHE)
    except OSError:
        pass
    return plain


def session_meta():
    """sessionId ⇒ نام و مسیر: اول از سشنِ زنده، بعد از نامِ پوشهٔ رونوشت (بی خواندنِ محتوا)."""
    meta = {}
    for path in SESSIONS_DIR.glob('*.json'):
        try:
            data = json.loads(path.read_text(encoding='utf-8'))
        except (OSError, ValueError):
            continue
        sid = data.get('sessionId') or data.get('id') or path.stem
        meta[sid] = {'name': data.get('name') or '', 'cwd': data.get('cwd') or ''}
    encoded = folder_map()
    for path in PROJECTS_DIR.glob('*/*.jsonl'):
        slot = meta.setdefault(path.stem, {'name': '', 'cwd': ''})
        if not slot.get('cwd'):
            slot['cwd'] = encoded.get(path.parent.name, '')
    return meta


def _first_user_text(path):
    """اولین پیامِ آدم در رونوشت — نامِ چت. فقط ابتدای فایل خوانده می‌شود."""
    try:
        with path.open('rb') as handle:
            chunk = handle.read(262144)
    except OSError:
        return ''
    for line in chunk.splitlines():
        try:
            row = json.loads(line)
        except ValueError:
            continue
        if row.get('type') != 'user':
            continue
        message = row.get('message') or {}
        content = message.get('content')
        text = ''
        if isinstance(content, str):
            text = content
        elif isinstance(content, list):
            for part in content:
                if isinstance(part, dict) and part.get('type') == 'text':
                    text += part.get('text') or ''
        text = ' '.join(str(text).split())
        if text and not text.startswith('<'):
            return text[:TITLE_MAX]
    return ''


def titles_for(sids):
    """sessionId ⇒ عنوانِ رونوشت، با کشِ ۵ دقیقه‌ای (۷۱۸ فایل و ۷ گیگ؛ هر ۳۰ ثانیه نه)."""
    cached = {}
    fresh = False
    try:
        mtime = TITLES.stat().st_mtime
        data = json.loads(TITLES.read_text(encoding='utf-8'))
        cached = data.get('titles') or {}
        # سن از «at» ِ داخلِ فایل، نه از mtime: هر اجرا فایل را بازنویسی می‌کند و mtime
        # همیشه تازه است ⇒ TTL هرگز نمی‌گذشت و «» ِ یک‌بار ذخیره‌شده ابدی می‌ماند.
        stamp = data.get('at')
        born = mtime
        if isinstance(stamp, str):
            try:
                born = datetime.datetime.fromisoformat(stamp).timestamp()
            except ValueError:
                pass
        fresh = now_utc().timestamp() - born < TITLES_TTL
    except (OSError, ValueError):
        pass
    # کشِ کهنه فقط «نبود»ها را نمی‌آزماید، «تهی»ها را هم: باگِ ۲۹ نوامبر این بود که هر
    # sid که یک‌بار عنوانش «» ذخیره می‌شد تا ابد «» می‌ماند و هیچ‌وقت دوباره خوانده نمی‌شد.
    missing = [sid for sid in sids
               if sid not in cached or (not cached[sid] and not fresh)]
    if fresh and not missing:
        return cached
    for sid in missing:
        found = ''
        for path in PROJECTS_DIR.glob(f'*/{sid}.jsonl'):
            found = _first_user_text(path)
            if found:
                break
        cached[sid] = found
    try:
        tmp = TITLES.with_suffix('.tmp')
        tmp.write_text(json.dumps({'at': now_utc().isoformat(timespec='seconds'),
                                   'titles': cached}, ensure_ascii=False), encoding='utf-8')
        os.replace(tmp, TITLES)
    except OSError:
        pass
    return cached


def openrouter_activity():
    """هزینهٔ واقعیِ هر روز به تفکیکِ مدل از `/api/v1/activity` اوپن‌روتر.

    این تنها منبعی است که پولِ نقد را **به مدل** می‌شکند و همهٔ تماس‌ها را می‌گیرد،
    حتی آن‌هایی که از دروازه نگذشته‌اند. کم‌وبیش با تأخیر می‌رسد، پس تاریخش هم
    برگردانده می‌شود و هیچ‌جا «امروز» جا زده نمی‌شود.
    """
    key = management_key()
    if not key:
        return None, 'no_management_key'
    try:
        req = urllib.request.Request(ACTIVITY_URL, headers={
            'Authorization': 'Bearer ' + key, 'User-Agent': 'masraf-jam/2'})
        with urllib.request.urlopen(req, timeout=20) as response:
            rows = json.load(response).get('data') or []
    except (urllib.error.URLError, OSError, ValueError) as error:
        return None, type(error).__name__
    days = {}
    for row in rows:
        day = str(row.get('date') or '')[:10]
        if not day:
            continue
        slot = days.setdefault(day, {'usd': 0.0, 'requests': 0, 'models': {}})
        usd = float(row.get('usage') or 0)
        model = row.get('model_permaslug') or row.get('model') or '?'
        slot['usd'] += usd
        slot['requests'] += int(row.get('requests') or 0)
        slot['models'][model] = round(slot['models'].get(model, 0.0) + usd, 6)
    for slot in days.values():
        slot['usd'] = round(slot['usd'], 6)
        slot['models'] = dict(sorted(slot['models'].items(), key=lambda kv: -kv[1]))
    return dict(sorted(days.items())), 'activity'


def activity_snapshot(days, reason):
    """خلاصهٔ ۱۴ روزِ آخر برای خواندنِ اپ — یک فایلِ کوچک، بازنویسیِ اتمیک."""
    if days is None:
        return {'source': None, 'error': reason}
    dates = list(days)[-14:]
    return {
        'source': 'activity',
        'last_date': dates[-1] if dates else None,
        'last_day': days[dates[-1]] if dates else None,
        'days': {d: {'usd': days[d]['usd'], 'requests': days[d]['requests'],
                     'models': dict(list(days[d]['models'].items())[:8])}
                 for d in dates},
        'note': 'تاریخِ UTC؛ همین منبع پولِ نقد را به مدل می‌شکند',
    }


def gateway_usage():
    """(payload, دلیل) از `/local/usage.json` دروازه — پنجره‌ها و سقفِ هر مدل.
    شکست ⇒ (None, دلیل): اپ عددِ کهنه نشان نمی‌دهد، «—» نشان می‌دهد."""
    try:
        with urllib.request.urlopen(GATEWAY + '/local/usage.json', timeout=10) as response:
            return json.load(response), 'gateway'
    except (urllib.error.URLError, OSError, ValueError) as error:
        return None, type(error).__name__


def fold_aliases(per_model):
    """`deepseek/deepseek-v4.1-flash-1017` را روی `deepseek-v4.1-flash` تا می‌زند
    تا جمعِ مدل‌ها با هزینهٔ چت‌ها یکی بماند (همان قاعدهٔ opencode_usage.py)."""
    merged = {}
    for name, acc in per_model.items():
        target = 'deepseek-v4.1-flash' if (
            name != 'deepseek-v4.1-flash' and 'deepseek-v4.1-flash' in name) else name
        if target == name:
            merged[name] = dict(acc)
            continue
        slot = merged.setdefault(target, {'requests': 0, 'count_tokens': 0,
                                          'unpriced': 0, 'list_cost': 0.0,
                                          'provider': acc.get('provider'),
                                          'monthly_cap': acc.get('monthly_cap')})
        for counter in ('requests', 'count_tokens', 'unpriced'):
            slot[counter] = slot.get(counter, 0) + int(acc.get(counter) or 0)
        slot['list_cost'] = slot.get('list_cost', 0.0) + float(acc.get('list_cost') or 0)
        slot.setdefault('merged_from', []).append(
            {'model': name, 'requests': acc.get('requests'),
             'list_cost': acc.get('list_cost')})
    for acc in merged.values():
        cap = acc.get('monthly_cap')
        cost = float(acc.get('list_cost') or 0)
        if isinstance(cap, (int, float)) and cap > 0:
            acc['remaining'] = round(max(0.0, cap - cost), 6)
            acc['used_percent'] = round(100 * cost / cap, 2)
        acc['list_cost'] = round(cost, 6)
    return merged


def summarize():
    """همه‌چیز در یک گذر از truth.jsonl (منبعِ واحد)، نه از usage.jsonl."""
    start = today_start_utc().isoformat().replace('+00:00', 'Z')
    day = now_utc().astimezone(TEHRAN).date().isoformat()
    month_prefix = day[:7]
    today = {'requests': 0, 'ok': 0, 'failed': 0}
    per_provider = {}
    total = {'requests': 0, 'ok': 0, 'failed': 0, 'with_app': 0, 'before_app_header': 0}
    month = {'requests': 0, 'cost_list': 0.0}
    month_sub = {'requests': 0, 'cost_list': 0.0}
    month_asari = {'requests': 0, 'cost_list': 0.0}
    asari_all = {'requests': 0, 'ok': 0, 'failed': 0, 'cost_list': 0.0,
                 'unpriced': 0, 'no_tokens': 0}
    or_per_call = {'total_rows': 0, 'ok_rows': 0, 'priced_rows': 0, 'total_usd': 0.0}
    chats, unknown = {}, {'cost': 0.0, 'requests': 0}
    or_chats, or_unknown = {}, {'cost': 0.0, 'requests': 0}
    workspaces = {}
    today_sessions = {}
    lifetime = {}
    calls = []
    calls_seen = 0
    or_costs = or_cost_map()
    try:
        handle = TRUTH.open(encoding='utf-8', errors='replace')
    except OSError:
        return None
    with handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            try:
                row = json.loads(line)
            except ValueError:
                continue
            ts = row.get('ts') or ''
            ok = row.get('status') == 200
            if row.get('provider') == 'asari':
                asari_all['requests'] += 1
                asari_all['ok' if ok else 'failed'] += 1
                asari_all['cost_list'] += row.get('cost_list') or 0
                if ok and not isinstance(row.get('cost_list'), (int, float)):
                    asari_all['unpriced'] += 1
                    # ردیف‌های truth.jsonl کلیدِ tokens_in/tokens_out دارند، نه
                    # input/output؛ پیش‌تر این شرط همیشه True بود و no_tokens همیشه
                    # با unpriced برابر می‌شد (سنجیده ۱۰ دسامبر ۲۰۲۶).
                    if row.get('tokens_in') is None and row.get('tokens_out') is None:
                        asari_all['no_tokens'] += 1
            # اگر ردیفِ OpenRouter قیمتِ تک‌تماس ندارد ولی در provider-attribution هست، همان‌جا پر شود
            if row.get('provider') == 'openrouter':
                or_per_call['total_rows'] += 1
                if ok:
                    or_per_call['ok_rows'] += 1
                if row.get('cost_list') is None:
                    found_cost = _or_cost_for(row, or_costs)
                    if found_cost is not None:
                        row['cost_list'] = found_cost
                if row.get('cost_list') is not None:
                    or_per_call['priced_rows'] += 1
                    or_per_call['total_usd'] += float(row['cost_list'])
            # تبِ Calls: فقط آخرین CALLS_LIMIT سطر نگه داشته می‌شود تا خلاصه سبک بماند.
            calls_seen += 1
            calls.append({k: row.get(k) for k in CALLS_FIELDS})
            if len(calls) > CALLS_LIMIT * 2:
                calls = calls[-CALLS_LIMIT:]
            if ts >= start:
                bucket = per_provider.setdefault(row.get('provider') or 'unknown',
                                                 {'requests': 0, 'ok': 0, 'failed': 0,
                                                  'cost_list': 0.0, 'cost_allowance': 0.0,
                                                  'sessions': set()})
                bucket['requests'] += 1
                bucket['ok' if ok else 'failed'] += 1
                bucket['cost_list'] += row.get('cost_list') or 0
                bucket['cost_allowance'] += row.get('cost_allowance') or 0
                if row.get('session'):
                    bucket['sessions'].add(row['session'])
                today['requests'] += 1
                today['ok' if ok else 'failed'] += 1
                # هزینهٔ امروز به تفکیکِ چت — همان عددی که نوارِ کنارِ چتِ IDE نشان می‌دهد
                sid = row.get('session')
                if sid:
                    cell = today_sessions.setdefault(sid, {'cost_list': 0.0, 'requests': 0,
                                                           'providers': []})
                    cell['cost_list'] += row.get('cost_list') or 0
                    cell['requests'] += 1
                    provider = row.get('provider') or 'unknown'
                    if provider not in cell['providers']:
                        cell['providers'].append(provider)
            total['requests'] += 1
            total['ok' if ok else 'failed'] += 1
            if row.get('session') and row.get('cost_list'):
                lifetime[row['session']] = lifetime.get(row['session'], 0.0) + row['cost_list']
            if row.get('session') and row.get('workspace'):
                workspaces.setdefault(row['session'], row['workspace'])
            if row.get('app'):
                total['with_app'] += 1
            if row.get('attribution') == 'before_app_header':
                total['before_app_header'] += 1
            if tehran_month(ts) != month_prefix:
                continue
            # Asari سبدِ جداست: نه در ماهِ اوپن‌کد می‌آید، نه در چت‌های او
            # (سنجیده ۱۰ دسامبر ۲۰۲۶: ردیف‌های asari در month و chats قاطی می‌شدند).
            if row.get('provider') == 'asari':
                month_asari['requests'] += 1
                month_asari['cost_list'] += row.get('cost_list') or 0
                if ok:
                    month_asari['ok'] = month_asari.get('ok', 0) + 1
                continue
            # چت‌ها و فولدرهای اوپن‌روتر جدا از اشتراکِ اوپن‌کد می‌مانند (دو واحدِ جدا)
            if row.get('provider') == 'openrouter':
                if ok and row.get('model_sent'):
                    cost = float(row.get('cost_list') or 0)
                    sid = row.get('session')
                    if not sid:
                        or_unknown['cost'] += cost
                        or_unknown['requests'] += 1
                    else:
                        slot = or_chats.setdefault(sid, {'cost': 0.0, 'requests': 0, 'models': {},
                                                         'first': None, 'last': None})
                        slot['cost'] += cost
                        slot['requests'] += 1
                        slot['models'][row['model_sent']] = round(
                            slot['models'].get(row['model_sent'], 0.0) + cost, 6)
                        if ts:
                            slot['first'] = min(slot['first'] or ts, ts)
                            slot['last'] = max(slot['last'] or ts, ts)
                continue
            month['requests'] += 1
            month['cost_list'] += row.get('cost_list') or 0
            # ماهِ «اشتراک» فقط ردیفِ سالمِ خودِ اوپن‌کد: نه خطاها، نه اوپن‌روتر
            # (باگِ ۲۹ نوامبر: month_requests برابرِ کلِ ردیف‌ها بود — ۲۷٬۸۹۷)
            if row.get('provider') == 'opencode' and ok:
                month_sub['requests'] += 1
                month_sub['cost_list'] += row.get('cost_list') or 0
            # چت‌ها: فقط ردیفِ ماهِ جاری با مدل (همان فیلترِ per_model تا جمع‌ها یکی بماند)
            if not row.get('model_sent'):
                continue
            cost = float(row.get('cost_list') or 0)
            sid = row.get('session')
            if not sid:
                unknown['cost'] += cost
                unknown['requests'] += 1
                continue
            slot = chats.setdefault(sid, {'cost': 0.0, 'requests': 0, 'models': {},
                                          'first': None, 'last': None})
            slot['cost'] += cost
            slot['requests'] += 1
            slot['models'][row['model_sent']] = round(
                slot['models'].get(row['model_sent'], 0.0) + cost, 6)
            if ts:
                slot['first'] = min(slot['first'] or ts, ts)
                slot['last'] = max(slot['last'] or ts, ts)
    for bucket in per_provider.values():
        bucket['sessions'] = len(bucket['sessions'])
        bucket['cost_list'] = round(bucket['cost_list'], 6)
        bucket['cost_allowance'] = round(bucket['cost_allowance'], 6)
    or_per_call['total_usd'] = round(or_per_call['total_usd'], 6)
    chats = build_chat_cost(chats, unknown, month_prefix, month['cost_list'], workspaces)
    or_chat_detail = build_chat_cost(or_chats, or_unknown, month_prefix,
                                     sum(s['cost'] for s in or_chats.values()) + or_unknown['cost'],
                                     workspaces)
    # برای خلاصهٔ تب OpenRouter: فولدرها با حداکثر ۵ چت در هر فولدر (سبک)
    or_by_folder = {}
    for s in or_chat_detail['sessions']:
        key = s['cwd'] or 'Unattributed (no path)'
        or_by_folder.setdefault(key, []).append({
            'session_id': s['session_id'], 'title': s['title'],
            'cost': s['cost'], 'requests': s['requests'], 'first': s['first'],
        })
    or_folders = [{**f, 'top_chats': or_by_folder.get(f['label'], [])[:5]}
                  for f in or_chat_detail['folders'][:20]]
    for cell in today_sessions.values():
        cell['cost_list'] = round(cell['cost_list'], 6)
    write_lifetime(lifetime)
    return {
        'today': today,
        'today_sessions': dict(sorted(today_sessions.items(),
                                      key=lambda kv: -kv[1]['cost_list'])),
        'today_by_provider': per_provider,
        'month': {'requests': month['requests'], 'cost_list': round(month['cost_list'], 6)},
        'month_sub': {'requests': month_sub['requests'],
                      'cost_list': round(month_sub['cost_list'], 6)},
        'month_asari': {'requests': month_asari['requests'],
                        'ok': month_asari.get('ok', 0),
                        'cost_list': round(month_asari['cost_list'], 6)},
        'asari_all': {**asari_all, 'cost_list': round(asari_all['cost_list'], 6)},
        'or_per_call': or_per_call,
        'or_folders': or_folders,
        'all_time_rows': total['requests'],
        'all_time': total,
        'chat_cost': chats,
        # تازه‌ترین اول — همان ترتیبی که تبِ Calls می‌خواهد
        'calls': list(reversed(calls[-CALLS_LIMIT:])),
        'calls_seen': calls_seen,
    }


def summary_updated():
    return now_utc().isoformat(timespec='seconds').replace('+00:00', 'Z')


def write_lifetime(lifetime):
    """هزینهٔ عمرِ هر چت در فایلِ جدا (`~۶۰ کیلوبایت`) تا خلاصهٔ ۳۰ثانیه‌ای کوچک بماند."""
    try:
        tmp = LIFETIME.with_suffix('.tmp')
        tmp.write_text(json.dumps({'units': 'USD list_cost per session',
                                   'sessions': {k: round(v, 6) for k, v in lifetime.items()
                                                if v >= 0.0005}},
                                  ensure_ascii=False), encoding='utf-8')
        os.replace(tmp, LIFETIME)
    except OSError:
        pass


def build_chat_cost(chats, unknown, month, month_total, workspaces=None):
    """چت‌ها و فولدرها از تجمیعِ بالا — با نام و مسیرِ سشن و عنوانِ رونوشت."""
    workspaces = workspaces or {}
    meta = session_meta()
    titles = titles_for(list(chats))
    sessions = []
    for sid, slot in chats.items():
        info = meta.get(sid) or {}
        sessions.append({
            'session_id': sid,
            'name': info.get('name') or '',
            'title': (info.get('name') or titles.get(sid) or '')[:TITLE_MAX],
            'cwd': info.get('cwd') or workspaces.get(sid) or '',
            'cost': round(slot['cost'], 6),
            'requests': slot['requests'],
            'models': slot['models'],
            'first': slot['first'],
            'last': slot['last'],
        })
    sessions.sort(key=lambda s: (-s['cost'], s['session_id']))
    folders = {}
    for session in sessions:
        key = session['cwd'] or 'Unattributed (no path)'
        folder = folders.setdefault(key, {'cwd': session['cwd'], 'label': key,
                                          'cost': 0.0, 'requests': 0, 'chats': 0})
        folder['cost'] += session['cost']
        folder['requests'] += session['requests']
        folder['chats'] += 1
    folder_rows = sorted(folders.values(), key=lambda f: -f['cost'])
    for folder in folder_rows:
        folder['cost'] = round(folder['cost'], 6)
    total = round(sum(s['cost'] for s in sessions) + unknown['cost'], 6)
    result = {'schema': 1, 'month': month, 'total': total,
              'requests': sum(s['requests'] for s in sessions) + unknown['requests'],
              'unknown': {'label': 'Unattributed (before tracking)',
                          'cost': round(unknown['cost'], 6),
                          'requests': unknown['requests']},
              'sessions': sessions, 'folders': folder_rows}
    # اختلافِ واقعی (ردیفِ جاافتاده یا دوبارشمرده) نباید بی‌صدا بماند (شرطِ ناظر-۱۳۶)
    if abs(month_total - total) > 1e-4:
        result['mismatch'] = round(month_total - total, 6)
    return result


def opencode_block():
    """آنچه تبِ OpenCodeِ اپ لازم دارد: پنجره‌ها، سقفِ هر مدل، و هزینهٔ ماه."""
    payload, source = gateway_usage()
    if payload is None:
        return {'source': None, 'error': source,
                'note': 'دروازه جواب نداد — عددِ کهنه جای تازه نمی‌نشیند'}
    per_model = fold_aliases({
        name: acc for name, acc in (payload.get('per_model') or {}).items()
        if (acc or {}).get('provider') == 'opencode'})
    return {
        'source': source,
        'fetched_at': payload.get('fetched_at'),
        'month': payload.get('month'),
        'usage': payload.get('usage') or {},
        'per_model': per_model,
        'honesty': payload.get('honesty') or {},
        'caps': payload.get('caps') or {},
    }


def main(argv):
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    # یک نویسنده در هر لحظه: launchd و اجرای دستی هم‌زمان نباید ردیف‌های DSH را دوبار اضافه کنند
    lock_path = OUT_DIR / 'masraf-jam.lock'
    with lock_path.open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        try:
            return _main_locked(argv)
        finally:
            fcntl.flock(lock, fcntl.LOCK_UN)


def _main_locked(argv):
    if not USAGE.exists():
        print('masraf-jam: usage.jsonl نیست ⇒ خلاصه ساخته نمی‌شود')
        return 1
    if '--rebuild' in argv:
        count = rebuild()
        print(f'masraf-jam: rebuilt {count} rows')
        try:
            DSH_STATE.unlink()
        except OSError:
            pass
    added = append_new()
    added += append_dsh_sessions()
    stats = summarize()
    if stats is None:
        print('masraf-jam: truth.jsonl خوانده نشد')
        return 1
    remaining, credit_total, credit_used, credit_source = live_credit()
    spent_today, baseline_at, spent_source = spent_since_midnight(credit_used)
    activity_days, activity_reason = openrouter_activity()
    activity = activity_snapshot(activity_days, activity_reason)
    activity_usd_today = None
    if activity_days:
        utc_today = now_utc().date().isoformat()
        activity_usd_today = activity_days.get(utc_today, {}).get('usd')
    opencode = stats['today_by_provider'].get('opencode', {})
    openrouter = stats['today_by_provider'].get('openrouter', {})
    asari = stats['today_by_provider'].get('asari', {})
    asari_total = asari_credit_total()
    asari_used = stats['asari_all']['cost_list']
    asari_remaining = round(asari_total - asari_used, 6) if asari_total is not None else None
    detail = opencode_block()
    # جزئیاتِ چت‌ها (۲۲۸۰ سشن، ~۹۰۰ کیلوبایت) جدا نوشته می‌شود تا خلاصهٔ ۳۰ثانیه‌ای
    # کوچک بماند؛ هر دو فایل تنها نویسنده‌شان همین اسکریپت است.
    try:
        chat_tmp = CHAT_DETAIL.with_suffix('.tmp')
        chat_tmp.write_text(json.dumps(stats['chat_cost'], ensure_ascii=False), encoding='utf-8')
        os.replace(chat_tmp, CHAT_DETAIL)
    except OSError:
        pass
    detail['chat_cost_path'] = CHAT_DETAIL.name
    # فیدِ تبِ Calls (فاز ۴ سند ۵۳) — فقط خواندنِ همان چیزی که summarize دید.
    try:
        calls_tmp = CALLS.with_suffix('.tmp')
        calls_tmp.write_text(json.dumps({'updated': summary_updated(),
                                         'writer': 'masraf-jam',
                                         'total_rows': stats['calls_seen'],
                                         'rows': stats['calls']}, ensure_ascii=False),
                             encoding='utf-8')
        os.replace(calls_tmp, CALLS)
    except OSError:
        pass
    summary = {
        'updated': now_utc().isoformat(timespec='seconds').replace('+00:00', 'Z'),
        'writer': 'masraf-jam',
        'rows_appended_last_run': added,
        'today': stats['today'],
        # عددِ نوارِ کنارِ هر چت در IDE (claude-host-hook.js) — همین یک نقشه را می‌خواند
        'today_sessions': stats['today_sessions'],
        # دو عددِ جدا — هیچ جمعی ساخته نمی‌شود (سند ۵۳، تعریف ۷).
        'openrouter_cash': {
            'credit_remaining': remaining,
            'credit_total': credit_total,
            'credit_used': credit_used,
            'credit_source': credit_source,
            'spent_since_midnight_usd': spent_today,
            'spent_baseline_at': baseline_at,
            'spent_source': spent_source,
            'activity_usd_today_utc': activity_usd_today,
            'today_requests': openrouter.get('requests', 0),
            'today_ok': openrouter.get('ok', 0),
            'today_failed': openrouter.get('failed', 0),
            'gateway_rows_cost_usd': openrouter.get('cost_list', 0.0),
            'spent_note': 'هزینهٔ امروز = اختلافِ total_usage از نیمه‌شبِ تهران؛ '
                          'همهٔ تماس‌های اوپن‌روتر را می‌گیرد، حتی بیرون از دروازه',
            'activity': activity,
            'per_call_cost': stats['or_per_call'],
            'per_call_note': 'قیمتِ رسمیِ تک‌تماس از provider-attribution.jsonl با تطبیقِ or_response_id',
            'folders': stats['or_folders'],
        },
        'opencode_subscription': {
            'today_requests': opencode.get('requests', 0),
            'today_ok': opencode.get('ok', 0),
            'today_failed': opencode.get('failed', 0),
            'today_sessions': opencode.get('sessions', 0),
            'today_cost_list': opencode.get('cost_list', 0.0),
            'today_cost_allowance': opencode.get('cost_allowance', 0.0),
            'month_requests': stats['month_sub']['requests'],
            'month_cost_list': stats['month_sub']['cost_list'],
            'note': 'اشتراکی — این عدد پولِ نقد نیست',
        },
        'asari_credit': {
            'credit_total': asari_total,
            'credit_used_gateway': asari_used,
            'credit_remaining_gateway': asari_remaining,
            'credit_source': ('providers.toml:[asari].credit_usd'
                              if asari_total is not None else None),
            'today_requests': asari.get('requests', 0),
            'today_ok': asari.get('ok', 0),
            'today_failed': asari.get('failed', 0),
            'today_sessions': asari.get('sessions', 0),
            'today_cost_list': asari.get('cost_list', 0.0),
            'month_requests': stats['month_asari']['requests'],
            'month_ok': stats['month_asari'].get('ok', 0),
            'month_cost_list': stats['month_asari']['cost_list'],
            'unpriced_rows': stats['asari_all']['unpriced'],
            'no_token_rows': stats['asari_all']['no_tokens'],
            'coverage': 'gateway+dsh_session_readonly',
            'missing_harnesses': ['opencode', 'codex'],
            'note': 'مصرفِ مستقیمِ DSH (opencode-go و asari) به‌صورت فقط‌خواندنی از لاگِ سشن‌های '
                    'DSH در masraf_jam خوانده می‌شود و usage.jsonl دست‌نخورده می‌ماند؛ '
                    'OpenCodeِ مستقیم (بیرون از DSH) و Codex هنوز در این عدد نیستند. '
                    'ردیف‌های بی‌توکن با $۰ حساب می‌شوند؛ مانده سقفِ خوش‌بینانه است.',
        },
        'opencode': detail,
        'attribution': {
            'rows_with_app': stats['all_time']['with_app'],
            'rows_before_app_header': stats['all_time']['before_app_header'],
            'note': 'از سرآیندِ X-App رپر پر می‌شود؛ سشن‌های پیش از ری‌استارت before_app_header می‌مانند',
        },
    }
    tmp = SUMMARY.with_suffix('.tmp')
    tmp.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding='utf-8')
    os.replace(tmp, SUMMARY)
    print(f"masraf-jam: +{added} rows | today {summary['today']['requests']} "
          f"(ok {summary['today']['ok']}) | credit {remaining} ({credit_source}) "
          f"| spent today {spent_today}")
    return 0


if __name__ == '__main__':
    try:
        raise SystemExit(main(__import__('sys').argv[1:]))
    except Exception as error:            # noqa: BLE001 — خطا باید در لاگ بنشیند، نه سکوت
        print(f'masraf-jam: {type(error).__name__}: {error}')
        raise SystemExit(1)
