#!/usr/bin/env python3
"""مصرفِ مستقیمِ DSH را به دفترِ مصرفِ دروازه می‌رساند.

بعد از برداشتنِ دروازه از DSH، درخواست‌های `opencode-go` و `asari` مستقیم می‌روند و
دیگر در `usage.jsonl` دروازه نیستند؛ این اسکریپت از لاگِ خودِ سشن‌های DSH
(`~/.dsh/sessions/.../session.v4.jsonl.zstd`) ردیف‌های تازهٔ `assistant/message` را
می‌خواند و به همان شکلِ ردیف‌های دروازه به `usage.jsonl` اضافه می‌کند تا
`masraf_jam` و خلاصهٔ مصرف آن‌ها را هم ببینند.

جلوگیری از تکرار: برای هر فایل mtime/size و max_seq نگه داشته می‌شود
(`~/.dsh/storages/dsh_usage_sync.json`). ردیفِ بی‌قیمت (مدلِ ناشناخته) با
`list_cost: null` می‌رود، نه صفرِ ساختگی.
"""
import fcntl
import hashlib
import json
import os
import re
import sys
import time
from pathlib import Path

try:
    from compression import zstd as _zstd
except ImportError:  # pragma: no cover
    _zstd = None

ROOT = Path(__file__).resolve().parents[2]
SESSIONS_ROOT = Path(os.environ.get('DSH_USAGE_SESSIONS') or Path.home() / '.dsh' / 'sessions')
USAGE = Path(os.environ.get('DSH_USAGE_OUT') or ROOT / 'abzar/darvaze/.runtime/opencode-go/usage.jsonl')
MERGED = Path(os.environ.get('DSH_USAGE_MERGED') or ROOT / 'abzar/darvaze/.runtime/opencode-go/merged-models.json')
PROVIDERS = ROOT / 'abzar/darvaze/providers.toml'
STATE = Path(os.environ.get('DSH_USAGE_STATE') or Path.home() / '.dsh' / 'storages' / 'dsh_usage_sync.json')

PROVIDER_MAP = {'opencode-go': 'opencode', 'asari': 'asari'}


def _num(x, d=0):
    return x if isinstance(x, (int, float)) and not isinstance(x, bool) else d


def asari_prices_from_toml(text):
    out = {}
    cur = None
    for line in str(text).splitlines():
        head = re.match(r'^\s*\[asari\.models\."([^"]+)"\]\s*$', line)
        if head:
            cur = head.group(1)
            continue
        if re.match(r'^\s*\[', line):
            cur = None
            continue
        if not cur:
            continue
        kv = re.match(r'^\s*(price_in|price_cache|price_out)\s*=\s*([0-9.eE+-]+)', line)
        if kv:
            key = {'price_in': 'in', 'price_cache': 'cache', 'price_out': 'out'}[kv.group(1)]
            out.setdefault(cur, {})[key] = float(kv.group(2))
    return out


def load_prices():
    try:
        rows = json.loads(MERGED.read_text())
        oc = {}
        for r in rows if isinstance(rows, list) else []:
            if r.get('provider') == 'opencode' and r.get('id'):
                oc[r['id']] = {'in': _num(r.get('price_in')), 'cache': _num(r.get('price_cache')), 'out': _num(r.get('price_out'))}
        return oc
    except (OSError, ValueError):
        return {}


def cost_of(provider, model, usage, oc_prices, asari_prices):
    tiers = (oc_prices.get(model) if provider == 'opencode-go' else asari_prices.get(model))
    if not tiers:
        return None
    if not all(isinstance(tiers.get(k), (int, float)) for k in ('in', 'cache', 'out')):
        return None  # قیمتِ ناقص/ناشناخته ⇒ null صدادار، نه KeyError
    inp = _num(usage.get('inputTokens'), None)
    out = _num(usage.get('outputTokens'), None)
    if inp is None and out is None:
        return None
    cached = _num(usage.get('cacheReadTokens'), 0)
    written = _num(usage.get('cacheWriteTokens'), 0)
    value = ((inp or 0) + written) * tiers['in'] + cached * tiers['cache'] + (out or 0) * tiers['out']
    return round(value / 1_000_000, 10)


def _decompress(path):
    if _zstd is None:
        raise RuntimeError('compression.zstd در دسترس نیست')
    return _zstd.decompress(path.read_bytes()).decode('utf-8', 'replace')


def _sync_locked(sessions_root=SESSIONS_ROOT, usage=USAGE, merged=MERGED, providers=PROVIDERS, state_path=STATE, now=None):
    """ردیف‌های تازهٔ assistant/message را از لاگ‌های DSH به usage اضافه می‌کند."""
    state = {}
    try:
        state = json.loads(Path(state_path).read_text())
    except (OSError, ValueError):
        state = {}
    files = state.get('files') if isinstance(state.get('files'), dict) else {}
    # نشانهٔ اجرای نیمه‌کاره: اگر اجرای قبل بین append و ذخیرهٔ state مرده باشد،
    # ردیف‌های dsh را از usage بخوان تا با همان req_id دوباره نوشته نشوند.
    pending_marker = Path(state_path).with_name(Path(state_path).name + '.pending')
    seen_req_ids = None
    if pending_marker.exists():
        seen_req_ids = set()
        try:
            with open(usage, encoding='utf-8', errors='replace') as uf:
                for ln in uf:
                    if '"req_id"' not in ln:
                        continue
                    try:
                        rid = json.loads(ln).get('req_id')
                    except ValueError:
                        continue
                    if isinstance(rid, str) and rid.startswith('dsh-'):
                        seen_req_ids.add(rid)
        except OSError:
            pass
    oc_prices = load_prices() if merged == MERGED else {}
    if merged != MERGED:
        try:
            rows = json.loads(Path(merged).read_text())
            for r in rows if isinstance(rows, list) else []:
                if r.get('provider') == 'opencode' and r.get('id'):
                    oc_prices[r['id']] = {'in': _num(r.get('price_in')), 'cache': _num(r.get('price_cache')), 'out': _num(r.get('price_out'))}
        except (OSError, ValueError):
            pass
    try:
        asari_prices = asari_prices_from_toml(Path(providers).read_text())
    except OSError:
        asari_prices = {}

    added = 0
    out_lines = []
    for path in sorted(Path(sessions_root).glob('*/session-*/session.v4.jsonl.zstd')):
        try:
            st = path.stat()
        except OSError:
            continue
        key = str(path)
        prev = files.get(key) if isinstance(files.get(key), dict) else {}
        if prev.get('mtime_ns') == st.st_mtime_ns and prev.get('size') == st.st_size:
            continue
        try:
            text = _decompress(path)
        except Exception:
            continue  # قابِ نیمه‌نوشته؛ دورِ بعد
        last = int(prev.get('max_seq') or 0)
        max_seq = last
        ws = None
        session_id = path.parent.name
        for line in text.splitlines():
            try:
                d = json.loads(line)
            except ValueError:
                continue
            typ = d.get('type')
            if typ == 'session':
                ws = d.get('cwd') or ws
                session_id = d.get('id') or session_id
                continue
            seq = int(d.get('seq') or 0)
            if seq <= last:
                continue
            if seq > max_seq:
                max_seq = seq
            if typ != 'assistant/message':
                continue
            data = d.get('data') or {}
            msg = data.get('message') or {}
            source = msg.get('source') or {}
            provider = source.get('provider')
            if provider not in PROVIDER_MAP:
                continue
            u = data.get('usage') or {}
            if _num(u.get('inputTokens'), None) is None and _num(u.get('outputTokens'), None) is None:
                continue
            response = (source.get('replayState') or {}).get('response') or {}
            model = source.get('model') or response.get('responseModel') or ''
            ts_ms = d.get('time') or (now if now is not None else int(time.time() * 1000))
            row = {
                'time_utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(ts_ms / 1000)),
                'ts_ms': ts_ms,
                'provider': PROVIDER_MAP[provider],
                'work_type': 'messages',
                'model': model,
                'requested': model,
                'status': 200,
                'session_id': session_id,
                'session_source': 'client',
                'client_harness': 'dsh',
                'masir_workspace': ws,
                'app': 'dsh',
                'input': _num(u.get('inputTokens'), None),
                'output': _num(u.get('outputTokens'), None),
                'cache_read': _num(u.get('cacheReadTokens'), 0),
                'cache_write': _num(u.get('cacheWriteTokens'), 0),
                'list_cost': cost_of(provider, model, u, oc_prices, asari_prices),
                'req_id': 'dsh-' + hashlib.sha1(f'{key}:{seq}'.encode()).hexdigest()[:32],
                'source': 'dsh_session',
            }
            if seen_req_ids is not None and row['req_id'] in seen_req_ids:
                continue  # از اجرای نیمه‌کارهٔ قبلی همین ردیف در usage هست
            out_lines.append(json.dumps(row, ensure_ascii=False))
            added += 1
        files[key] = {'mtime_ns': st.st_mtime_ns, 'size': st.st_size, 'max_seq': max_seq}

    if out_lines:
        usage = Path(usage)
        usage.parent.mkdir(parents=True, exist_ok=True)
        pending_marker.parent.mkdir(parents=True, exist_ok=True)
        pending_marker.write_text('\n'.join(out_lines) + '\n', encoding='utf-8')
        # همان قفلِ فایلِ gateway (usage.jsonl.lock) تا ردیفِ نصفه/دوباره ساخته نشود
        lfd = os.open(str(usage) + '.lock', os.O_WRONLY | os.O_CREAT | os.O_NOFOLLOW, 0o600)
        try:
            fcntl.flock(lfd, fcntl.LOCK_EX)
            fd = os.open(str(usage), os.O_WRONLY | os.O_CREAT | os.O_APPEND | os.O_NOFOLLOW, 0o600)
            with os.fdopen(fd, 'a', encoding='utf-8') as f:
                for line in out_lines:
                    f.write(line + '\n')
        finally:
            fcntl.flock(lfd, fcntl.LOCK_UN)
            os.close(lfd)
    state_path = Path(state_path)
    state_path.parent.mkdir(parents=True, exist_ok=True)
    tmp = state_path.with_name(state_path.name + '.tmp')
    tmp.write_text(json.dumps({'files': files}, ensure_ascii=False))
    os.replace(tmp, state_path)
    try:
        pending_marker.unlink()
    except OSError:
        pass
    return added


def sync(sessions_root=SESSIONS_ROOT, usage=USAGE, merged=MERGED, providers=PROVIDERS, state_path=STATE, now=None):
    """قفلِ جدا برای خودِ sync: دو اجرای هم‌زمان state/usage را قاطی نمی‌کنند."""
    lk = str(Path(state_path)) + '.sync.lock'
    lfd = os.open(lk, os.O_WRONLY | os.O_CREAT | os.O_NOFOLLOW, 0o600)
    try:
        fcntl.flock(lfd, fcntl.LOCK_EX)
        return _sync_locked(sessions_root, usage, merged, providers, state_path, now)
    finally:
        fcntl.flock(lfd, fcntl.LOCK_UN)
        os.close(lfd)


def main():
    added = sync()
    print(f'dsh-usage-sync: +{added} rows')
    return 0


if __name__ == '__main__':
    sys.exit(main())
